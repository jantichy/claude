#!/usr/bin/env python3
"""Zastaví push, který by na remote odnesl tajemství – gitleaks nad pushovanými commity.

CI pouští gitleaks taky, jenže až nad tím, co už na GitHubu leží; tajemství z pushe
se tam musí rotovat, smazání nepomůže. Tady se kontroluje dřív, než commit opustí
stroj, a ve všech repozitářích naráz (globální `core.hooksPath`). CI zůstává jako
nezávislá vrstva. Rozhodnutí: `docs/decisions.md`, *Gitleaks běží i před pushem*.

Prochází jen commity, které push posílá: u existující větve `<remote>..<local>`,
u nové všechno, co cílový remote nemá – podle něj samotného, ne podle lokálních
sledovaných větví (`githooks/remote.py`). Výjimky (`.gitleaksignore`,
`.gitleaks.toml`) bere z pushovaného commitu, ne z pracovního stromu – CI je
čte z commitu taky. Pracovní strom hook nepotřebuje, takže stejně funguje
push z holého repozitáře (kořen kontejneru ve worktree layoutu, `--mirror`).

Gitleaks v režimu git čte jen diffy, a u merge commitu ani ty. Popisy commitů
z rozsahu, zprávu pushovaného anotovaného tagu a řádky, které merge commit
přidal sám (v žádném rodiči nejsou), proto hook pouští zvlášť přes `gitleaks stdin`;
nález v nich otisk v `.gitleaksignore` nevyjme (nese jen pravidlo a řádek),
falešný poplach jen allowlist v `.gitleaks.toml`.

Kontrola, která tiše neproběhla, se od prošlé nepozná (`~/Context/Coding/quality.md`,
*Hlasitost hlášení se řídí tím, co se přestalo hlídat*), proto push zastaví i to,
co gitleaks prověřit nedokázal: chybějící gitleaks, rozsah, který git nespočítá,
ref na jiný objekt než commit či tag a sken, ve kterém gitleaks prošel méně
commitů, než rozsah má – selže-li git uvnitř gitleaks, gitleaks skončí kódem 0.
Rozsah proto hook skládá sám ze sha a gitleaksu ho předává hotový.

Gitleaks hledá nejdřív na pevných místech Homebrew, teprve pak v `PATH`,
a proměnné `GITLEAKS_*` mu nepředá – podvržený `PATH` nebo `GITLEAKS_CONFIG`
před `git push` by kontrolu jinak vypnul.

Vstup: řádky `<lokální ref> <lokální sha> <vzdálený ref> <vzdálený sha>` na
stdin, argumenty `<remote> <url>` – tak, jak je git předává hooku `pre-push`.
Návratový kód: 0 push smí, 1 zastaven.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# `python3 -I` adresář skriptu do cesty nepřidá; sousední modul se bere odsud.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import remote  # noqa: E402

BLOCKED = "push zastaven – gitleaks"
SCANNED = re.compile(r"(\d+) commits scanned")
EXCEPTIONS = (".gitleaksignore", ".gitleaks.toml")
# Pevná místa mají přednost před `PATH`: ten jde z Claude podvrhnout
# (`PATH=<falešný gitleaks>:$PATH git push`) a GUI klientovi z launchd Homebrew chybí.
FIXED_GITLEAKS = ("/opt/homebrew/bin/gitleaks", "/usr/local/bin/gitleaks")


class Stop(Exception):
    """Důvod zastavit push; text jde do hlášky."""


def git(*args):
    return subprocess.run(
        ["git", *args],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def checked(*args):
    """Výstup gitu; chyba push zastaví – rozsah, který git nespočítá, není prázdný."""
    done = git(*args)
    if done.returncode:
        raise Stop(f"`git {args[0]}` selhal: {done.stderr.strip()}")
    return done.stdout


def is_zero(sha):
    return set(sha) == {"0"}


def known(sha):
    return git("cat-file", "-e", f"{sha}^{{commit}}").returncode == 0


def pushed(lines):
    """(lokální sha, vzdálený sha) každého refu, který push posílá."""
    for line in lines:
        parts = line.split()
        if len(parts) == 4 and not is_zero(parts[1]):  # mazání refu nic neposílá
            yield parts[1], parts[3]


def peel(sha):
    """Commit, na který ref ukazuje; blob ani strom gitleaks v režimu git nečte."""
    done = git("rev-parse", "--verify", "-q", f"{sha}^{{commit}}")
    if done.returncode:
        kind = git("cat-file", "-t", sha).stdout.strip() or "neznámý objekt"
        raise Stop(
            f"ref ukazuje na {kind} {sha[:12]}, hook prověří jen commit nebo tag"
        )
    return done.stdout.strip()


def excluded(remote_sha, url):
    """Commity, které cílový remote už má: dosavadní stav refu, u nového refu
    všechny jeho refy (`githooks/remote.py`)."""
    if not is_zero(remote_sha) and known(remote_sha):
        return [remote_sha]
    return sorted(remote.tips(url))


def scannable(opts):
    """Kolik commitů rozsahu gitleaks projde: ne-merge s textovou změnou, která není smazání.

    Tak počítá gitleaks – merge v `git log -p` diff nemá, binární, smazaný,
    jen přejmenovaný nebo prázdný soubor nemá řádky ke čtení.
    """
    out = checked(
        "log", "--no-merges", "--diff-filter=d", "--numstat", "--format=%x00%H", *opts
    )
    return sum(1 for chunk in out.split("\x00")[1:] if has_text_change(chunk))


def has_text_change(chunk):
    """Má commit řádek `--numstat` se změnou textu? Binární soubor má `-`."""
    for line in chunk.splitlines()[1:]:
        cols = line.split("\t")
        if len(cols) >= 3 and cols[0].isdigit() and cols[1].isdigit():
            if int(cols[0]) + int(cols[1]) > 0:
                return True
    return False


def prepare(gitleaks, git_dir, commit, workdir):
    """Kontext běhů gitleaks nad jedním pushovaným commitem.

    Výjimky se berou z pushovaného commitu, ne z pracovního stromu: necommitnutá
    výjimka by push pustila a v historii po ní nezůstala stopa, výjimka
    zacommitovaná v pushované větvi naopak platí, i když je vybraná jiná.
    Gitleaks dostane repozitář přes `GIT_DIR`, jako zdroj adresář s výjimkami
    a jako pracovní adresář prázdný – `.gitleaks.toml` i `.gitleaksignore` jinak
    hledá i v něm. Pracovní strom tak nevidí a holé repozitáře fungují stejně.
    """
    exceptions, empty = workdir / "exceptions", workdir / "empty"
    exceptions.mkdir()
    empty.mkdir()
    for name in EXCEPTIONS:
        done = subprocess.run(
            ["git", "cat-file", "blob", f"{commit}:{name}"],
            capture_output=True,
            check=False,
        )
        if done.returncode == 0:
            (exceptions / name).write_bytes(done.stdout)
    config = exceptions / ".gitleaks.toml"
    config_flags = ["--config", str(config)] if config.exists() else []
    return {
        "gitleaks": gitleaks,
        "env": gitleaks_env(git_dir),
        "cwd": empty,
        "source": exceptions,
        "git": ["--gitleaks-ignore-path", str(exceptions), *config_flags],
        # Otisk textu mimo commit nese jen pravidlo a řádek, platil by pro každý
        # takový text – výjimky z `.gitleaksignore` se na něj nepoužijí.
        "stdin": ["--gitleaks-ignore-path", str(empty), *config_flags],
    }


def gitleaks_env(git_dir):
    """Prostředí bez `GITLEAKS_*` – `GITLEAKS_CONFIG` s prázdnými pravidly by
    kontrolu vypnul jedním slovem před `git push`; config platí jen z commitu."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GITLEAKS_")}
    env["GIT_DIR"] = git_dir
    return env


def run_gitleaks(ctx, mode, *args, text=None):
    done = subprocess.run(
        [
            ctx["gitleaks"],
            mode,
            "--no-banner",
            "--no-color",
            # Otisk, soubor a pravidlo do hlášky; tajemství samo ne.
            "--verbose",
            "--redact",
            *ctx[mode],
            *args,
        ],
        input=text,
        capture_output=True,
        text=True,
        cwd=ctx["cwd"],
        env=ctx["env"],
        check=False,
    )
    return done.returncode, done.stdout + done.stderr


def failed(code, output, found):
    """Nenulový kód gitleaks: nález (`found` jde do hlášky), nebo chyba."""
    sys.stderr.write(output)
    if "leaks found" in output:
        raise Stop(found)
    raise Stop(f"gitleaks skončil chybou (kód {code}), výstup výš.")


def scan(ctx, opts):
    """Pustí gitleaks nad rozsahem; nález, chyba i neúplný sken push zastaví."""
    expected = scannable(opts)
    code, output = run_gitleaks(
        ctx, "git", "--log-opts", " ".join(opts), str(ctx["source"])
    )
    if code:
        failed(
            code,
            output,
            "v pushovaných commitech je nález. Skutečné tajemství z historie "
            "odstraň a vyměň; falešný poplach zapiš otiskem do .gitleaksignore "
            "a ten commitni – hook bere výjimky z pushovaného commitu.",
        )
    scanned = SCANNED.search(output)
    if not scanned or int(scanned.group(1)) != expected:
        sys.stderr.write(output)
        got = scanned.group(1) if scanned else "?"
        raise Stop(
            f"gitleaks prošel {got} z {expected} commitů, zbytek nikdo nezkontroloval "
            "(nejspíš selhal git uvnitř gitleaks, výstup výš)."
        )


def scan_text(ctx, where, text):
    """Text, který gitleaks v režimu git nečte (popisy commitů, zpráva tagu), přes `gitleaks stdin`."""
    if not text.strip():
        return
    code, output = run_gitleaks(ctx, "stdin", text=text)
    if code:
        failed(
            code,
            output,
            f"v {where} je nález. Skutečné tajemství odstraň (`git commit --amend`, "
            "`git rebase -i`) a vyměň; otiskem v .gitleaksignore se tu vyjmout "
            "nedá, falešný poplach jen allowlistem v commitnutém .gitleaks.toml.",
        )


def merge_additions(opts):
    """Řádky, které merge commity rozsahu přidaly samy – nejsou v žádném rodiči.

    V `git log -p`, ze kterého čte gitleaks, merge diff nemá, takže tajemství
    přidané při řešení konfliktu by prošlo. Řádky, které merge převzal z větve,
    se neberou: tam je gitleaks viděl u jejich commitu, i s výjimkami.
    """
    added = []
    for merge in checked("rev-list", "--merges", *opts).split():
        diff = checked("diff-tree", "--cc", "--no-color", "--no-ext-diff", merge)
        added += added_by_all_parents(diff)
    return "\n".join(added)


def added_by_all_parents(diff):
    """Z kombinovaného diffu řádky se znaménkem `+` ve sloupci každého rodiče."""
    added, width = [], 0
    for line in diff.splitlines():
        if line.startswith("diff "):
            width = 0  # hlavička souboru až do prvního `@@@`
        elif line.startswith("@@"):
            width = len(line) - len(line.lstrip("@")) - 1
        elif width and line[:width] == "+" * width:
            added.append(line[width:])
    return added


def check_ref(gitleaks, git_dir, local, remote_sha, url):
    commit = peel(local)
    excludes = excluded(remote_sha, url)
    opts = [commit, "--not", *excludes] if excludes else [commit]
    has_commits = bool(checked("rev-list", "--max-count=1", *opts).strip())
    # Anotovaný tag na commitu, který remote už má, nese novou jen svou zprávu.
    is_tag = git("cat-file", "-t", local).stdout.strip() == "tag"
    if not (has_commits or is_tag):
        return
    with tempfile.TemporaryDirectory(prefix="leaks-") as tmp:
        ctx = prepare(gitleaks, git_dir, commit, Path(tmp))
        if has_commits:
            scan(ctx, opts)
            scan_text(ctx, "popisech commitů", checked("log", "--format=%B", *opts))
            scan_text(ctx, "řádcích, které přidal až merge", merge_additions(opts))
        if is_tag:
            scan_text(ctx, "zprávě tagu", checked("cat-file", "tag", local))


def find_gitleaks():
    """Gitleaks nejdřív na pevných místech Homebrew, teprve pak v `PATH`."""
    for path in FIXED_GITLEAKS:
        if os.access(path, os.X_OK):
            return path
    gitleaks = shutil.which("gitleaks")
    if not gitleaks:
        raise Stop(
            "gitleaks není nainstalovaný, tajemství v pushi nikdo "
            "nezkontroloval. Nainstaluj ho: brew install gitleaks"
        )
    return gitleaks


def main(argv, stdin):
    # Adresa, kam push opravdu jde (u `pushurl` ta, ne fetch URL); bez ní jméno.
    url = argv[2] if len(argv) > 2 else (argv[1] if len(argv) > 1 else "origin")
    refs = list(pushed(stdin.read().splitlines()))
    if not refs:
        return 0
    try:
        gitleaks = find_gitleaks()
        git_dir = checked(
            "rev-parse", "--path-format=absolute", "--git-common-dir"
        ).strip()
        for local, remote_sha in refs:
            check_ref(gitleaks, git_dir, local, remote_sha, url)
    except Stop as stop:
        print(f"{BLOCKED}: {stop}", file=sys.stderr)
        if remote.note(url):
            print(remote.note(url), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv, sys.stdin))
