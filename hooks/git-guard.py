#!/usr/bin/env python3
"""PreToolUse hook: zastaví git příkaz, který nevratně přepisuje historii.

Deny seznam v `settings.json` porovnává **prefix celého příkazu**, takže
`git push --force` zachytí, ale `git push origin main --force` ne – a přitom
je to tvar, který člověk napíše častěji. Týž problém mají aliasy: `git cc`
deny seznam nevidí, protože v něm není řetězec `push`.

Tenhle hook proto čte **celý příkaz**, rozloží ho na slova, přeskočí globální
přepínače (`-C <cesta>`, `-c k=v`) a teprve pak se ptá, co se volá a s čím.
Alias rozbalí z konfigurace gitu, takže nový alias nepotřebuje zápis nikam.

Oba směry selhání jsou nebezpečné a testuje je `tests/test_hooks.py`:
propuštěné přepsání historie znamená ztracenou práci cizí session, kdežto
falešný poplach nad běžným příkazem znamená, že si hook někdo vypne – a pak
nehlídá nic. Přepínač se poznává jako **celé slovo** a ne podřetězec: `git log --grep=force`
ani commit se slovem „--force“ ve zprávě nesmí spadnout. **Výjimkou je `clean`**,
kde se krátké přepínače slepují (`-fx`, `-xdf`) a rozhoduje tedy písmeno uvnitř;
tam se navíc neptáme na `-f`, ale na to, jestli je běh suchý.

Jedno pravidlo nehlídá historii, ale jinou kontrolu: `git push --no-verify`
by obešel `githooks/pre-push`, který zastaví jméno klienta mířící do veřejného
repozitáře, a model by po něm sáhl právě ve chvíli, kdy ho hook zastaví.

Druhé pravidlo mimo historii se neptá na git, ale na `gh api`: zápis přes API
(`-X PUT …/contents/…`, `graphql` s mutací) dá soubor rovnou do repozitáře na
GitHubu a mine tak `githooks/pre-push` celý – gitleaks i jména klientů. Takové
volání se nezastavuje, ale **předkládá ke schválení** (rozhodnutí `ask`), protože
legitimní zápis má projít kliknutím člověka; čtení zůstává bez ptaní. `gh api`
se hledá i v obsahu `$(…)` a zpětných apostrofů uvnitř slova (`"$(gh api …)"`),
takže stejně zapsaný příklad v textu heredocu se zeptá také – u dialogu je to
levnější omyl než propuštěný zápis.

Zastavení vrací 2 a důvod na stderr; dotaz vrací 0 a rozhodnutí v JSON na stdout.
"""

import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

BLOCK = 2
PASS = 0

# Operátory shellu, které začínají nový příkaz. Lexer je vrací jako samostatná
# slova i bez mezery (`main;`, `);`), takže `date '+%F'` za `git push -q;`
# nezůstane argumentem pushe a závorka nezakryje `git`, který za ní stojí.
OPERATORS = ";&|()\n"

# podpříkaz → (přepínače, které zastavují, věta pro člověka)
FORBIDDEN = {
    "push": (
        {"--force", "-f", "--force-with-lease", "--force-if-includes"},
        "přepsal by vzdálenou historii, na které může stát jiná session",
    ),
    "reset": ({"--hard"}, "zahodil by necommitnuté změny, včetně cizích"),
    "filter-branch": (None, "přepisuje celou historii větve"),
    # U `clean` se krátké přepínače slepují (`-fx`, `-ffd`, `-xdf`), takže výčet
    # tvarů je vždycky děravý – rozhoduje proto **obsah** přepínače, viz níž.
    "clean": ({"--force"}, "smaže netrackované soubory, které nikde jinde nejsou"),
}

# podpříkaz + první argument → věta
FORBIDDEN_PAIRS = {
    ("branch", "-D"): "smaže větev bez ohledu na to, jestli je přimergovaná",
    ("update-ref", "-d"): "smaže referenci, a tím i poslední cestu k commitům",
    ("update-ref", "--delete"): "smaže referenci, a tím i poslední cestu k commitům",
    ("reflog", "expire"): "zahodí reflog, tedy záchrannou síť pro obnovu commitů",
    ("stash", "clear"): "smaže celý zásobník, který je sdílený mezi worktree",
    ("stash", "drop"): "smaže položku zásobníku, kterou mohla odložit jiná session",
}

GLOBAL_WITH_VALUE = {
    "-C",
    "-c",
    "--git-dir",
    "--work-tree",
    "--namespace",
    "--exec-path",
    "--config-env",
}

#: Hlášení pro všechny cesty, jak vypnout `githooks/pre-push`.
NO_PRE_PUSH = "obešel by kontrolu jmen klientů v githooks/pre-push"

# Přiřazení proměnné prostředí před příkazem (`FOO=1 git push`).
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")

#: Proč se zápis přes `gh api` předkládá ke schválení.
GH_WRITE = (
    "`gh api` tímhle voláním zapisuje na GitHub (metoda jiná než GET, nebo pole, "
    "která ji mění na POST) – zápis rovnou do repozitáře mine hook před pushem, "
    "tedy gitleaks i kontrolu jmen klientů. Schval ho, jen když víš, co zapisuje."
)
#: Přepínače `gh api`, které berou hodnotu (krátký tvar a dlouhý).
GH_VALUE_SHORT = set("XFfHpqt")
GH_VALUE_LONG = {
    "--cache",
    "--field",
    "--header",
    "--hostname",
    "--input",
    "--jq",
    "--method",
    "--preview",
    "--raw-field",
    "--template",
}
#: Pole a tělo požadavku – bez výslovné metody z GET udělají POST.
GH_FIELDS = {"--field", "--raw-field", "--input", "-f", "-F"}
GH_READ = {"GET", "HEAD"}
# Obsah náhrady příkazu uvnitř slova: `$(…)` nebo zpětné apostrofy.
SUBSTITUTION = re.compile(r"\$\(|`")


def split_words(command):
    """Rozloží příkaz na slova; operátory shellu jsou samostatná slova."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=OPERATORS)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    return list(lexer)


def segments(words):
    """Rozdělí příkaz na části oddělené operátory shellu."""
    out, cur = [], []
    for w in words:
        if w and all(ch in OPERATORS for ch in w):
            if cur:
                out.append(cur)
            cur = []
        else:
            cur.append(w)
    if cur:
        out.append(cur)
    return out


def strip_global(words):
    """Odstraní globální přepínače gitu a vrátí zbytek od podpříkazu dál."""
    i = 0
    while i < len(words):
        w = words[i]
        if w in GLOBAL_WITH_VALUE:
            i += 2
        elif w.startswith("-"):
            i += 1
        else:
            return words[i:]
    return []


def expand_alias(name):
    done = subprocess.run(
        ["git", "config", "--get", f"alias.{name}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        return None
    value = done.stdout.strip()
    if not value or value.startswith("!"):
        # Shellový alias rozebírat neumíme; radši ho zastavíme, než pustíme naslepo.
        return ["opaque.alias"] if value else None
    try:
        return shlex.split(value)
    except ValueError:
        return None


def short_flag_has(arg, letter):
    """Je `arg` jednopomlkový přepínač obsahující `letter`?

    `-fx` i `-xdf` znamenají totéž co `-f`, ale jako řetězec se neshodují
    s ničím. Dvojitá pomlčka se schválně vylučuje: `--foo` písmeno `f` obsahuje
    a přepínačem s `-f` není.
    """
    return arg.startswith("-") and not arg.startswith("--") and letter in arg[1:]


def table_verdict(sub, args):
    """Podpříkaz proti tabulkám `FORBIDDEN` a `FORBIDDEN_PAIRS`."""
    if sub in FORBIDDEN:
        flags, reason = FORBIDDEN[sub]
        if flags is None:
            return reason
        if flags & set(args):
            return reason
        if sub == "push" and any(len(a) > 1 and a.startswith("+") for a in args):
            return "refspec s `+` přepíše vzdálenou větev stejně jako `--force`"
        # `clean` se neposuzuje podle `-f`, ale podle toho, jestli jde o suchý
        # běh: s `clean.requireForce=false` v konfiguraci maže i bez `-f`
        # (ověřeno 20. 9. 2026) a výčet přepínačů by tu cestu propustil.
        if sub == "clean" and not any(
            short_flag_has(a, "n") or a == "--dry-run" for a in args
        ):
            return reason

    for (s, a), reason in FORBIDDEN_PAIRS.items():
        if sub == s and a in args:
            return reason
    return None


def combo_verdict(sub, args):
    """Kombinace, které se do tabulky zapsat nedají – teprve dvě slova dohromady škodí."""
    if (
        sub == "branch"
        and {"--delete", "-d"} & set(args)
        and {"--force", "-f"} & set(args)
    ):
        return "smaže větev bez ohledu na to, jestli je přimergovaná"
    if sub == "worktree" and "remove" in args and {"--force", "-f"} & set(args):
        return "smaže worktree i s neuloženým obsahem"
    if sub == "gc" and any(a == "--prune" or a.startswith("--prune=") for a in args):
        return "nenávratně zahodí commity, na které nevede reference"
    return None


def disables_pre_push(words, env):
    """Vypíná push `githooks/pre-push`?

    Hook se nehlídá kvůli historii, ale proto, že zastaví jméno klienta mířící
    do veřejného repozitáře – a model by po zastavení sáhl po obchvatu. Git
    přijme i jednoznačnou zkratku (`--no-verif`), a hook vypne stejně jako
    `--no-verify` přepsaný `core.hooksPath` (`-c`, `--config-env`) nebo
    konfigurace z proměnných `GIT_CONFIG_*`.
    """
    rest = strip_global(words)
    if not rest:
        return False
    head = words[: len(words) - len(rest)]
    if rest[0] == "config":
        # Trvalé vypnutí: zápis i smazání klíče, čtení (`--get`, `get`) projde.
        reads = {"--get", "--get-all", "--get-regexp", "get", "-l", "--list", "list"}
        return any(a.lower() == "core.hookspath" for a in rest[1:]) and not reads & set(
            rest[1:]
        )
    if rest[0] != "push":
        expanded = expand_alias(rest[0])
        return (
            bool(expanded)
            and expanded[0] == "push"
            and disables_pre_push(head + expanded + rest[1:], env)
        )
    if any(len(a) > len("--no-") and "--no-verify".startswith(a) for a in rest[1:]):
        return True
    # Jiný HOME nebo XDG_CONFIG_HOME nenačte globální konfiguraci s core.hooksPath.
    if any(
        e.split("=", 1)[0].upper().startswith(("GIT_CONFIG", "HOME", "XDG_CONFIG_HOME"))
        for e in env
    ):
        return True
    return any("core.hookspath" in w.lower() for w in head)


def verdict(words, depth=0):
    """Vrátí důvod zastavení, nebo None.

    Rozhodování je rozdělené do tří funkcí, ne kvůli eleganci: dokud bylo
    v jedné, měla složitost 14 proti prahu 10 z *Kontraktu příkazů*, a práh
    se nesnižuje. Pořadí vyhodnocení zůstává, na kterém stojí
    `tests/test_hooks.py`.
    """
    rest = strip_global(words)
    if not rest:
        return None
    sub, args = rest[0], rest[1:]

    if sub == "opaque.alias":
        return "je to shellový alias, u kterého nejde poznat, co spustí"

    if depth < 3:
        expanded = expand_alias(sub)
        if expanded is not None:
            return verdict(expanded + args, depth + 1)

    return table_verdict(sub, args) or combo_verdict(sub, args)


def gh_short(arg, rest):
    """Shluk krátkých přepínačů `gh api` (`-iXPUT`, `-X=PUT`, `-f k=v`).

    Vrátí (písmeno s hodnotou, hodnota, spotřeboval-li další slovo), nebo None.
    """
    for j, letter in enumerate(arg[1:], 2):
        if letter in GH_VALUE_SHORT:
            value = arg[j:]
            if value:
                return letter, value.removeprefix("="), False
            return letter, rest[0] if rest else "", True
    return None


def gh_api_flags(args):
    """Výslovná metoda (nebo None) a jestli volání nese pole či tělo."""
    method, fields, i = None, False, 0
    while i < len(args):
        arg, i = args[i], i + 1
        if arg.startswith("--"):
            name, eq, value = arg.partition("=")
            if name in GH_VALUE_LONG and not eq:
                value, i = (args[i] if i < len(args) else ""), i + 1
            method = value if name == "--method" else method
            fields = fields or name in GH_FIELDS
        elif arg.startswith("-") and len(arg) > 1:
            short = gh_short(arg, args[i:])
            if short:
                letter, value, used = short
                i += used
                method = value if letter == "X" else method
                fields = fields or f"-{letter}" in GH_FIELDS
    return method, fields


def gh_writes(args):
    """Zapisuje `gh` s argumenty `args` přes API?

    Metoda jiná než GET (či HEAD) zapisuje; bez výslovné metody udělají POST
    pole a tělo požadavku (`-f`, `-F`, `--field`, `--raw-field`, `--input`),
    i u `graphql`. S výslovným GET jsou pole jen parametry dotazu.
    """
    if not args or args[0] != "api":
        return False
    method, fields = gh_api_flags(args[1:])
    if method is not None:
        return method.upper() not in GH_READ
    return fields


def launcher(part):
    """Odstraní spouštěč (`sudo`, `env -i`, `nohup`…) a přiřazení proměnných před příkazem.

    Vrátí (přiřazení, zbytek). Přepínače spouštěče (`env -i`, `sudo -u x`) se
    přeskakují, jinak by úsek nezačínal slovem `git` a nekontroloval se vůbec.
    """
    env = []
    launchers = {"sudo", "command", "env", "time", "nohup"}
    in_launcher = False
    while part:
        w = part[0]
        if w in launchers:
            in_launcher = True
        elif ASSIGNMENT.match(w):
            env.append(w)
        elif not (in_launcher and w.startswith("-")):
            break
        part = part[1:]
    return env, part


def git_reason(words):
    """Důvod zastavení prvního úseku s gitem, který ho má, nebo None."""
    exported = []
    for part in segments(words):
        if part[0] == "export":
            exported += [w for w in part[1:] if ASSIGNMENT.match(w)]
            continue
        env, part = launcher(part)
        if not part or Path(part[0]).name != "git":
            continue
        env += exported
        reason = NO_PRE_PUSH if disables_pre_push(part[1:], env) else verdict(part[1:])
        if reason:
            return reason
    return None


def gh_asks(words, depth=0):
    """Zapisuje některý úsek přes `gh api`, i uvnitř `$(…)` a zpětných apostrofů?"""
    for part in segments(words):
        _, part = launcher(part)
        if part and Path(part[0]).name == "gh" and gh_writes(part[1:]):
            return True
    if depth >= 2:
        return False
    for word in words:
        if not SUBSTITUTION.search(word):
            continue
        try:
            inner = split_words(SUBSTITUTION.sub(";", word))
        except ValueError:
            continue
        if gh_asks(inner, depth + 1):
            return True
    return False


def main():
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return PASS
    if event.get("tool_name") != "Bash":
        return PASS
    command = (event.get("tool_input") or {}).get("command") or ""
    has_git = re.search(r"\bgit\b", command)
    has_gh = re.search(r"\bgh\b", command)
    if not (has_git or has_gh):
        return PASS
    try:
        words = split_words(command)
    except ValueError:
        return PASS

    reason = git_reason(words) if has_git else None
    if reason:
        sys.stderr.write(
            f"Zastaveno hookem `git-guard.py`: {reason}.\n"
            "Deny seznam v settings.json tenhle tvar nezachytí, protože porovnává prefix "
            "celého příkazu. Potřebuje-li to situace opravdu, musí to spustit člověk "
            "z terminálu.\n"
        )
        return BLOCK
    # Zpětný apostrof mimo uvozovky začíná nový příkaz; lexer ho tak nebere,
    # proto za něj dostane oddělovač. V uvozovkách zůstane uvnitř slova.
    if has_gh and gh_asks(split_words(command.replace("`", "`;"))):
        decision = {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"git-guard.py: {GH_WRITE}",
        }
        print(json.dumps({"hookSpecificOutput": decision}, ensure_ascii=False))
    return PASS


if __name__ == "__main__":
    sys.exit(main())
