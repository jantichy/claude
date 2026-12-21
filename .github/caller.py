#!/usr/bin/env python3
"""Ověří workflow, kterým projekt volá sdílené CI (`contract.yml`, `automerge.yml`).

Sdílený workflow uhlídá skoro všechno zevnitř – jen ne to, jestli se vůbec
spustí a s jakým tokenem. To rozhoduje volající soubor v projektu, a kdyby si
každý projekt tyhle kontroly nesl v kopii, rozešly by se jako dřív celé CI.
Projekt proto pouští tenhle skript ze svého testu, lokálně z `~/.claude`,
v CI z klonu připnutého commitu, který workflow uloží do `~/.claude` na runneru.

Soubor se čte přísným parserem do struktury a kontroly běží nad ní, ne nad
řádky textu. Parser zná blokové YAML: mapy, seznamy, skaláry v uvozovkách
i bez nich, víceřádkové hodnoty `|` a `>`, komentáře včetně komentáře na
konci řádku, prázdné řádky, CRLF a BOM. Flow styl (`{`, `[`), kotvy a aliasy,
klíče v uvozovkách, tagy, víc dokumentů a klíč uvedený dvakrát jsou nález
„zápis, který kontrola nezná“ – kontrola, která by je odhadovala, by se dala
obejít právě jimi. Klíč `on` je řetězec, jak ho čte GitHub.

Hlídá:

1. volání `contract.yml` jako hodnotu `uses` některého jobu – připnuté na
   40místný SHA; lokální cestou jen workflow tohohle repozitáře (leží
   v témže stromu jako tenhle skript), v projektu je to kopie sdíleného CI,
   kterou má volání vyloučit,
2. spouštěče `push` a `pull_request` přímo pod `on` bez zužujícího filtru –
   osekané `on:` vypne CI tiše a soubor dál vypadá platně. **Obsahový
   projekt** (testy ve skrytém `.tests/` v kořeni, `~/Context/Coding/quality.md`;
   pozná se podle toho, že v `.tests/` leží aspoň jeden soubor, který nese git)
   smí místo nich běžet jednou denně: `on.schedule` s cronem, jehož minuta
   je jedno číslo 1–59 (v celou hodinu GitHub plánované běhy zdržuje),
   hodina jedno číslo 0–23 a den v měsíci, měsíc i den v týdnu `*`, a k tomu
   `workflow_dispatch`; běží-li vedle něj `push` i `pull_request` bez
   filtru, je `schedule` jen navíc a neposuzuje se.
   Nic se z obsahového projektu nenasazuje a testy běží lokálně po každé
   odpovědi, takže den zpoždění nic nerozbije a ušetří minuty Actions,
   které se počítají po každém pushi,
3. workflow ani job bez `if` a bez `continue-on-error`,
4. `permissions: contents: read` na úrovni workflow a právo k zápisu
   (`write`, `write-all`) jen u jobu, který volá `automerge.yml`, a jen
   `contents` a `pull-requests` – volaný workflow oprávnění dědí, takže tady
   se rozhoduje o tokenu celého běhu, a zápis jinde by dostal i kód z PR,
5. vstup `skip` (kroky kontraktu, které CI vynechá) jen jako vyjmenovaná
   jména kroků z výčtu v `run-contract.sh` – ne výraz `${{ }}`, který by
   v souboru neukázal, co se vynechává, a ne překlep, který by nevynechal
   nic a krok by v CI dál padal. Vynechání samo nálezem není: je to vědomé
   oslabení zapsané v souboru a běh ho ohlásí varováním,
6. volání `automerge.yml` (nepovinné) připnuté stejně jako `contract.yml`
   a s `needs` na job, který volá `contract.yml` – bez něj by se PR od
   Dependabotu sloučil, i když CI neprošlo.

Použití: caller.py <workflow.yml>
Návratový kód: 0 v pořádku, 1 nálezy, 2 chyba volání (soubor nejde
přečíst, není v UTF-8, u `.tests/` nejde zjistit, co nese git, nebo
v `run-contract.sh` chybí výčet kroků).
"""

import re
import subprocess
import sys
from pathlib import Path

PINNED = re.compile(r"jantichy/claude/\.github/workflows/contract\.yml@[0-9a-f]{40}")
LOCAL = "./.github/workflows/contract.yml"
MERGE_PINNED = re.compile(
    r"jantichy/claude/\.github/workflows/automerge\.yml@[0-9a-f]{40}"
)
MERGE_LOCAL = "./.github/workflows/automerge.yml"
#: Oprávnění, která slučovací job potřebuje k zápisu; jiné mu nepatří.
MERGE_WRITE = ("contents", "pull-requests")
#: Klíče, které spouštěč zúží. `types` u `pull_request` pustí kontrolu jen
#: na vyjmenované akce – `types: [closed]` až po zavření PR.
NARROWING = ("branches", "branches-ignore", "paths", "paths-ignore", "tags", "types")
WRITE = ("write", "write-all")
#: Výčet kroků CI žije v runneru vedle tohohle skriptu – druhá kopie by se rozešla.
RUNNER = Path(__file__).resolve().parent / "run-contract.sh"
STEPS = re.compile(r'^steps="([a-z0-9 ]+)"$', re.MULTILINE)

KEY = re.compile(r"([A-Za-z0-9_][A-Za-z0-9_.-]*):(?:[ \t]+|$)")
QUOTED_KEY = re.compile(r"""(?:'[^']*'|"(?:[^"\\]|\\.)*")[ \t]*:(?:[ \t]|$)""")
BLOCK = re.compile(r"[|>](?:[1-9][+-]?|[+-][1-9]?)?")
DOCUMENT = re.compile(r"(?:---|\.\.\.)(?:[ \t].*)?")
#: Znak na začátku hodnoty, kterým začíná zápis mimo blokové YAML.
FOREIGN = {
    "{": "flow styl `{`",
    "[": "flow styl `[`",
    "&": "kotva `&`",
    "*": "alias `*`",
    "!": "tag `!`",
    "%": "direktiva `%`",
    "@": "vyhrazený znak `@`",
    "`": "vyhrazený znak `` ` ``",
    "?": "složitý klíč `?`",
}


class Unknown(Exception):
    """Zápis, který kontrola nezná – nález, ne chyba volání."""


class Reader:
    """Řádky dokumentu a ukazatel na ten, který se právě čte."""

    def __init__(self, text):
        self.lines = text.split("\n")
        self.i = 0

    def fail(self, what):
        raise Unknown(f"zápis, který kontrola nezná: {what} (řádek {self.i + 1})")

    def peek(self):
        """Další významný řádek jako (odsazení, obsah); prázdné a komentáře přeskočí."""
        while self.i < len(self.lines):
            raw = self.lines[self.i]
            text = raw.lstrip(" ")
            if not text.strip() or text.startswith("#"):
                self.i += 1
                continue
            if text[0] == "\t":
                self.fail("tabulátor v odsazení")
            if DOCUMENT.fullmatch(text):
                self.fail("víc dokumentů v souboru (`---`)")
            return len(raw) - len(text), text
        return -1, ""


def is_item(text):
    return text == "-" or text.startswith(("- ", "-\t"))


def is_key(r, text):
    """Je řádek `klíč: …`? Klíč, který kontrola nezná, je nález."""
    if KEY.match(text):
        return True
    if QUOTED_KEY.match(text):
        r.fail("klíč v uvozovkách")
    if text.startswith(("? ", "<<")):
        r.fail("složitý nebo slučovací klíč")
    return False


def strip_comment(text):
    """Odřízne komentář na konci řádku – `#` za mezerou, ne uvnitř slova."""
    if text.startswith("#"):
        return ""
    return re.split(r"[ \t]#", text, maxsplit=1)[0].rstrip()


def quoted(r, text):
    """Skalár v uvozovkách na jednom řádku; za ním smí být jen komentář."""
    mark, value, i = text[0], [], 1
    while i < len(text):
        c = text[i]
        if c == mark and mark == "'" and text[i + 1 : i + 2] == "'":
            value.append("'")
            i += 2
            continue
        if c == mark:
            if strip_comment(text[i + 1 :].lstrip(" \t")):
                r.fail("text za uzavírací uvozovkou")
            return "".join(value)
        if c == "\\" and mark == '"':
            i += 1
            c = text[i : i + 1]
        value.append(c)
        i += 1
    r.fail("hodnota v uvozovkách přes víc řádků")


def plain(r, text, parent):
    """Skalár bez uvozovek, i pokračující na dalších, víc odsazených řádcích."""
    parts = [strip_comment(text)]
    while True:
        n, more = r.peek()
        if n <= parent:
            break
        parts.append(strip_comment(more))
        r.i += 1
    value = " ".join(parts)
    if ": " in value or value.endswith(":"):
        r.fail("dvojtečka s mezerou uvnitř hodnoty bez uvozovek")
    return value


def block(r, parent):
    """Víceřádková hodnota `|` nebo `>`: řádky odsazené víc než rodič."""
    lines = []
    while r.i < len(r.lines):
        raw = r.lines[r.i]
        if raw.strip() and len(raw) - len(raw.lstrip(" ")) <= parent:
            break
        lines.append(raw)
        r.i += 1
    while lines and not lines[-1].strip():
        lines.pop()
    margin = min((len(x) - len(x.lstrip(" ")) for x in lines if x.strip()), default=0)
    return "\n".join(x[margin:] for x in lines)


def scalar(r, text, parent):
    """Hodnota na řádku (už přečteném): skalár, nebo začátek `|`/`>`."""
    if text[0] in FOREIGN:
        r.fail(FOREIGN[text[0]])
    if is_item(text):
        r.fail("položka seznamu za dvojtečkou na témže řádku")
    head = text.split(None, 1)
    if BLOCK.fullmatch(head[0]) and not strip_comment(" " + "".join(head[1:])):
        return block(r, parent)
    if text[0] in "'\"":
        value = quoted(r, text)
        if r.peek()[0] > parent:
            r.fail("pokračování za hodnotou v uvozovkách")
        return value
    return plain(r, text, parent)


def node(r, parent):
    """Uzel odsazený víc než rodič; None, když tam žádný není."""
    n, text = r.peek()
    if n <= parent:
        return None
    if is_item(text):
        return sequence(r, n)
    if is_key(r, text):
        return mapping(r, n)
    r.i += 1
    return scalar(r, text, parent)


def value(r, rest, indent):
    """Hodnota za `klíč:` – na témže řádku, nebo odsazená pod ním."""
    if not strip_comment(rest):
        n, text = r.peek()
        if n == indent and is_item(text):
            return sequence(r, indent)
        return node(r, indent)
    return scalar(r, rest, indent)


def mapping(r, indent):
    result = {}
    while True:
        n, text = r.peek()
        if n < indent:
            return result
        if n > indent:
            r.fail("odsazení, které nepatří k žádnému klíči")
        if not is_key(r, text):
            r.fail("řádek, který není `klíč: hodnota`")
        m = KEY.match(text)
        key = m.group(1)
        if key in result:
            r.fail(f"klíč `{key}` uvedený dvakrát")
        r.i += 1
        result[key] = value(r, text[m.end() :], indent)


def item(r, indent, text):
    """Jedna položka seznamu; obsah za `- ` se čte jako uzel na jeho sloupci."""
    rest = text[1:]
    inner = rest.lstrip(" ")
    if not strip_comment(inner):
        r.i += 1
        return node(r, indent)
    column = indent + 1 + len(rest) - len(inner)
    if is_item(inner) or is_key(r, inner):
        r.lines[r.i] = " " * column + inner
        return node(r, indent)
    r.i += 1
    return scalar(r, inner, indent)


def sequence(r, indent):
    result = []
    while True:
        n, text = r.peek()
        if n < indent or (n == indent and not is_item(text)):
            return result
        if n > indent:
            r.fail("odsazení, které nepatří k žádné položce")
        result.append(item(r, indent, text))


def parse(text):
    """Blokové YAML do slovníků, seznamů a řetězců; neznámý zápis je `Unknown`."""
    text = text.removeprefix("\ufeff").replace("\r\n", "\n")
    r = Reader(text)
    first = next((i for i, x in enumerate(r.lines) if strip_comment(x.strip())), None)
    if first is not None and DOCUMENT.fullmatch(r.lines[first]):
        if r.lines[first].startswith("...") or strip_comment(
            r.lines[first][3:].lstrip(" \t")
        ):
            r.i = first
            r.fail("obsah na řádku `---`")
        r.lines[first] = ""
    doc = node(r, -1)
    if r.peek()[0] != -1:
        r.fail("řádek mimo strukturu dokumentu")
    if not isinstance(doc, dict):
        raise Unknown("zápis, který kontrola nezná: dokument není mapa")
    return doc


def jobs(doc):
    found = doc.get("jobs")
    if not isinstance(found, dict):
        return {}
    return {k: v for k, v in found.items() if isinstance(v, dict)}


def scopes(doc):
    """Workflow a každý job – místa, kde smí stát `if`, `permissions` a spol."""
    return [("workflow", doc)] + [(f"job `{k}`", v) for k, v in jobs(doc).items()]


def is_own(path):
    """Workflow tohohle repozitáře (`<kořen>/.github/workflows/<soubor>` vedle `<kořen>/.github/caller.py`)."""
    parents = path.resolve().parents
    return len(parents) > 2 and parents[2] == Path(__file__).resolve().parents[1]


def calls_contract(job, own):
    """Lokální cesta platí jen tady – v projektu je to kopie, kterou má volání vyloučit."""
    uses = job.get("uses")
    return isinstance(uses, str) and (
        PINNED.fullmatch(uses) is not None or (own and uses == LOCAL)
    )


def calls_merge(job, own):
    uses = job.get("uses")
    return isinstance(uses, str) and (
        MERGE_PINNED.fullmatch(uses) is not None or (own and uses == MERGE_LOCAL)
    )


def call_problems(doc, own=False):
    if any(calls_contract(job, own) for job in jobs(doc).values()):
        return []
    return ["nevolá contract.yml – nebo ho volá bez připnutí na 40místný SHA"]


def merge_problems(doc, own=False):
    """Slučovací job: připnutý jako `contract.yml` a za ním přes `needs`."""
    found = []
    ci = {name for name, job in jobs(doc).items() if calls_contract(job, own)}
    for name, job in jobs(doc).items():
        uses = job.get("uses")
        if not (isinstance(uses, str) and "automerge.yml" in uses):
            continue
        if not calls_merge(job, own):
            found.append(
                f"job `{name}` volá automerge.yml bez připnutí na 40místný SHA"
                " (lokální cestou jen v konfigurační vrstvě)"
            )
        needs = job.get("needs")
        needs = [needs] if isinstance(needs, str) else needs
        if not (isinstance(needs, list) and ci.intersection(needs)):
            found.append(
                f"job `{name}` nemá `needs` na job, který volá contract.yml –"
                " sloučilo by se i bez zeleného CI"
            )
    return found


def events(doc):
    """Spouštěče jako mapa událost → nastavení; řetězec a seznam jsou zkratky."""
    on = doc.get("on")
    if isinstance(on, str):
        return {on: None}
    if isinstance(on, list) and all(isinstance(e, str) for e in on):
        return dict.fromkeys(on)
    return on if isinstance(on, dict) else {}


def number(field, low, high):
    """Pole cronu je jedno číslo v mezích – ne `*`, výčet, rozsah ani krok."""
    return re.fullmatch(r"[0-9]{1,2}", field) is not None and low <= int(field) <= high


def cron_problems(cron):
    """Jednou denně: minuta 1–59 (v celou hodinu GitHub plánované běhy
    zdržuje), hodina 0–23, den v měsíci, měsíc i den v týdnu `*`."""
    fields = cron.split()
    if len(fields) != 5:
        return [f"cron `{cron}` nemá pět polí – GitHub ho nespustí"]
    found = []
    if not number(fields[0], 1, 59):
        found.append(f"cron `{cron}`: minuta má být jedno číslo 1–59")
    if not number(fields[1], 0, 23):
        found.append(f"cron `{cron}`: hodina má být jedno číslo 0–23")
    if fields[2:] != ["*", "*", "*"]:
        found.append(
            f"cron `{cron}`: den v měsíci, měsíc i den v týdnu mají být `*` – každý den"
        )
    return found


def daily_problems(on):
    """Denní běh obsahového projektu: každý cron platí každý den, plus ruční spuštění."""
    schedule = on.get("schedule")
    entries = schedule if isinstance(schedule, list) else []
    crons = [e.get("cron") for e in entries if isinstance(e, dict)]
    found = [] if crons else ["`schedule` nemá žádný cron – CI se nespouští"]
    for cron in crons:
        if not isinstance(cron, str):
            found.append("položka `schedule` bez cronu")
            continue
        found += cron_problems(cron)
    if "workflow_dispatch" not in on:
        found.append("chybí `workflow_dispatch` – denní běh nejde spustit ručně")
    return found


def narrowing(on):
    found = []
    for event in ("push", "pull_request"):
        config = on.get(event)
        if isinstance(config, dict):
            found += [
                f"spouštěč `{event}` je zúžený filtrem `{n}:`"
                for n in NARROWING
                if n in config
            ]
        elif config is not None:
            found.append(f"spouštěč `{event}` má nastavení, které kontrola nezná")
    return found


def trigger_problems(doc, content=False):
    on = events(doc)
    if not on:
        return ["chybí blok `on:` – CI se nespouští"]
    found = narrowing(on) + [
        f"nespouští se na {t}" for t in ("push", "pull_request") if t not in on
    ]
    # Běží-li `push` i `pull_request` bez filtru, je `schedule` jen navíc;
    # denní běh se posuzuje, až když má obsahový projekt nahradit je.
    if found and content and "schedule" in on:
        return daily_problems(on)
    return found


def claims_write(permissions, allowed=()):
    """Nárokuje si `permissions` zápis mimo `allowed`? `write-all` vždy."""
    if isinstance(permissions, dict):
        return any(v in WRITE and k not in allowed for k, v in permissions.items())
    return permissions in WRITE


def scope_problems(doc, own=False):
    found = []
    merging = {f"job `{k}`" for k, v in jobs(doc).items() if calls_merge(v, own)}
    for where, scope in scopes(doc):
        if "if" in scope:
            found.append(f"{where} je podmíněný `if:` – může se tiše přeskočit")
        if "continue-on-error" in scope:
            found.append(f"{where}: `continue-on-error` spolkne selhání")
        allowed = MERGE_WRITE if where in merging else ()
        if claims_write(scope.get("permissions"), allowed):
            beyond = " mimo `contents` a `pull-requests`" if allowed else ""
            found.append(f"{where} si nárokuje zápis{beyond}")
    permissions = doc.get("permissions")
    if not isinstance(permissions, dict) or permissions.get("contents") != "read":
        found.append("chybí `permissions: contents: read`")
    return found


def skip_problems(doc, steps):
    """Vstup `skip` smí jen vyjmenovat kroky CI – jména z `run-contract.sh`."""
    found = []
    for name, job in jobs(doc).items():
        given = job.get("with")
        skip = given.get("skip") if isinstance(given, dict) else None
        if skip is None:
            continue
        if not isinstance(skip, str):
            found.append(f"job `{name}`: `skip` má být řetězec jmen kroků")
            continue
        if "${{" in skip:
            found.append(
                f"job `{name}`: `skip` je výraz `${{{{ }}}}` – vyjmenuj kroky,"
                " ať je v souboru vidět, co CI vynechává"
            )
            continue
        known = " ".join(sorted(steps))
        found += [
            f"job `{name}`: `skip` – „{word}“ není krok CI (znám jen: {known})"
            for word in re.split(r"[\s,]+", skip)
            if word and word not in steps
        ]
    return found


class CallError(Exception):
    """Chyba volání – kontrola nemá z čeho rozhodnout, kód 2."""


def ci_steps():
    """Kroky CI z výčtu `steps="…"` v `run-contract.sh`."""
    try:
        text = RUNNER.read_text(encoding="utf-8")
    except OSError as e:
        raise CallError(f"nelze přečíst výčet kroků CI – {e}") from e
    m = STEPS.search(text)
    if not m:
        raise CallError(f'v {RUNNER} chybí výčet kroků `steps="…"`')
    return frozenset(m.group(1).split())


def is_content(path):
    """Obsahový projekt nese v gitu aspoň jeden soubor ve skrytém `.tests/`
    v kořeni (`<kořen>/.github/workflows/<soubor>`). Prázdný adresář git
    nenese, takže by lokálně prošel a v CI spadl; symlink testy projektu
    v gitu nenese."""
    parents = path.resolve().parents
    if len(parents) <= 2:
        return False
    root = parents[2]
    tests = root / ".tests"
    if tests.is_symlink() or not tests.is_dir():
        return False
    done = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--", ".tests/"],
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode:
        raise CallError(
            f"nelze zjistit, co v `.tests/` nese git – {done.stderr.strip()}"
        )
    return bool(done.stdout)


def problems(text, steps, content=False, own=False):
    try:
        doc = parse(text)
    except Unknown as e:
        return [str(e)]
    return (
        call_problems(doc, own)
        + merge_problems(doc, own)
        + trigger_problems(doc, content)
        + scope_problems(doc, own)
        + skip_problems(doc, steps)
    )


def main(argv):
    if len(argv) != 2:
        usage = [r for r in __doc__.splitlines() if r.startswith("Použití:")]
        print(usage[0], file=sys.stderr)
        return 2
    path = Path(argv[1])
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        print(f"{path}: nelze přečíst – {e}", file=sys.stderr)
        return 2
    except UnicodeDecodeError as e:
        print(f"{path}: není v UTF-8 – bajt {e.start}", file=sys.stderr)
        return 2
    try:
        content = is_content(path)
        steps = ci_steps()
    except CallError as e:
        print(f"{path}: {e}", file=sys.stderr)
        return 2
    found = problems(text, steps, content, is_own(path))
    for p in found:
        print(f"{path}: {p}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
