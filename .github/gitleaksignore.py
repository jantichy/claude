#!/usr/bin/env python3
"""Ověří, že každá výjimka v `.gitleaksignore` ukazuje na místo, které existuje.

Výjimka gitleaks je otisk nálezu: `commit:soubor:pravidlo:řádek` (sken historie),
nebo `soubor:pravidlo:řádek` (sken bez gitu – gitleaks ho ale v režimu git uplatní
na celou historii). Cesta v otisku z historie je cesta **v tom commitu**, ne na
dnešním disku – přejmenování adresáře ji nemění, a kdo ji při přejmenování
přepíše, výjimku tiše rozbije: gitleaks pak nález znovu hlásí a CI zčervená až po
pushi. Tahle kontrola to chytí v průběžné kontrole, dřív.

Hlídá u každého otisku:

1. tvar – commit (40 nebo 64 hex, SHA-1 i SHA-256), cesta, pravidlo, kladné
   číslo řádku,
2. že commit leží v živé historii – dosažitelný z `HEAD`, z větve, sledované
   větve nebo značky; commit, který zmizel po `--amend` nebo rebase, gitleaks
   neprojde a nález hlásí znovu pod novým commitem,
3. že cesta v tom commitu je a má aspoň tolik řádků, kolik otisk jmenuje;
   u otisku bez commitu stačí pracovní strom, nebo kterýkoli commit živé historie.

Jméno pravidla se neověřuje – chtělo by to pustit gitleaks nad celou historií
a kontrola má zůstat rychlá a bez něj.

Projekt ji pouští ze svého testu z `~/.claude` – v CI tam leží klon připnutého
commitu –, stejně jako `caller.py`. Repozitář bez `.gitleaksignore`
projde: není co kontrolovat.

Použití: gitleaksignore.py <kořen repozitáře>
Návratový kód: 0 v pořádku, 1 nálezy, 2 chyba volání.
"""

import re
import subprocess
import sys
from pathlib import Path

SHA = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
# Živá historie: co dostane i klon v CI (větve, značky, HEAD), ne reflog ani stash.
LIVE = ["--ignore-missing", "HEAD", "--branches", "--remotes", "--tags"]


def git(root, *args):
    """Výstup gitu v bajtech, nebo None, když git selže."""
    done = subprocess.run(
        ["git", "--literal-pathspecs", "-C", str(root), *args],
        capture_output=True,
        check=False,
    )
    return done.stdout if done.returncode == 0 else None


def blob(root, commit, path):
    """Obsah souboru v commitu, nebo None, když tam není."""
    return git(root, "show", f"{commit}:{path}")


def lines(content):
    return content.count(b"\n") + (not content.endswith(b"\n"))


def live(root):
    """Množina commitů živé historie."""
    out = git(root, "rev-list", *LIVE) or b""
    return set(out.decode("ascii", "replace").split())


def in_history(root, path, line):
    """Má `path` aspoň `line` řádků v některém commitu živé historie?"""
    out = git(root, "log", "--full-history", "--format=%H", *LIVE, "--", path)
    for commit in (out or b"").decode("ascii", "replace").split():
        content = blob(root, commit, path)
        if content is not None and lines(content) >= line:
            return True
    return False


def parse(entry):
    """Rozloží otisk na (commit|None, cesta, pravidlo, řádek), nebo vrátí None."""
    head, sep, rest = entry.partition(":")
    commit = head if sep and SHA.match(head) else None
    body = rest if commit else entry
    parts = body.rsplit(":", 2)
    if len(parts) != 3 or not all(parts) or not parts[2].isdigit():
        return None
    path, rule, line = parts
    if int(line) < 1:
        return None
    return commit, path, rule, int(line)


def check_commit(root, reachable, commit, path, line):
    """Nález u otisku s commitem, nebo None."""
    if commit not in reachable:
        return (
            f"commit {commit[:7]} není v historii žádné větve, značky ani HEAD "
            "(zmizel po `--amend` nebo rebase?) – gitleaks nález hlásí znovu pod "
            "novým commitem; otisk přegeneruj `gitleaks git --report-format json`"
        )
    content = blob(root, commit, path)
    if content is None:
        return (
            f"v commitu {commit[:7]} není `{path}` – cesta v otisku je cesta "
            "v tom commitu, přejmenování ji nemění; vrať ji, nebo otisky "
            "přegeneruj `gitleaks git --report-format json`"
        )
    if lines(content) < line:
        return f"`{path}` nemá řádek {line}"
    return None


def check_bare(root, path, line):
    """Nález u otisku bez commitu, nebo None."""
    file = root / path
    if file.is_file() and lines(file.read_bytes()) >= line:
        return None
    if in_history(root, path, line):
        return None
    return (
        f"`{path}` s řádkem {line} není v pracovním stromu ani v žádném commitu "
        "živé historie"
    )


def check(root):
    ignore = root / ".gitleaksignore"
    if not ignore.is_file():
        return []
    findings = []
    reachable = None
    for number, raw in enumerate(ignore.read_text(encoding="utf-8").splitlines(), 1):
        entry = raw.strip()
        if not entry or entry.startswith("#"):
            continue
        parsed = parse(entry)
        where = f".gitleaksignore:{number}"
        if parsed is None:
            findings.append(f"{where}: nečitelný otisk: {entry}")
            continue
        commit, path, _, line = parsed
        if commit:
            if reachable is None:
                reachable = live(root)
            problem = check_commit(root, reachable, commit, path, line)
        else:
            problem = check_bare(root, path, line)
        if problem:
            findings.append(f"{where}: {problem}")
    return findings


def main(argv):
    if len(argv) != 2 or not Path(argv[1]).is_dir():
        print("použití: gitleaksignore.py <kořen repozitáře>", file=sys.stderr)
        return 2
    findings = check(Path(argv[1]))
    for finding in findings:
        print(finding)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
