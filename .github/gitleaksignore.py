#!/usr/bin/env python3
"""Ověří, že každá výjimka v `.gitleaksignore` ukazuje na místo, které existuje.

Výjimka gitleaks je otisk nálezu: `commit:soubor:pravidlo:řádek` (sken historie),
nebo `soubor:pravidlo:řádek` (sken bez gitu). Cesta v otisku z historie je cesta
**v tom commitu**, ne na dnešním disku – přejmenování adresáře ji nemění, a kdo ji
při přejmenování přepíše, výjimku tiše rozbije: gitleaks pak nález znovu hlásí
a CI zčervená až po pushi. Tahle kontrola to chytí v průběžné kontrole, dřív.

Hlídá u každého otisku:

1. tvar – commit (40 hex), cesta, pravidlo, kladné číslo řádku,
2. že commit existuje a cesta v něm je – u otisku bez commitu, že je v pracovním stromu,
3. že soubor má aspoň tolik řádků, kolik otisk jmenuje.

Projekt ji pouští ze svého testu, lokálně z `~/.claude`, v CI z klonu připnutého
commitu (`CLAUDE_CONFIG`) – stejně jako `caller.py`. Repozitář bez `.gitleaksignore`
projde: není co kontrolovat.

Použití: gitleaksignore.py <kořen repozitáře>
Návratový kód: 0 v pořádku, 1 nálezy, 2 chyba volání.
"""

import re
import subprocess
import sys
from pathlib import Path

SHA = re.compile(r"^[0-9a-f]{40}$")


def blob(root, commit, path):
    """Obsah souboru v commitu, nebo None, když tam není."""
    done = subprocess.run(
        ["git", "-C", str(root), "show", f"{commit}:{path}"],
        capture_output=True,
        check=False,
    )
    return done.stdout if done.returncode == 0 else None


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


def check(root):
    ignore = root / ".gitleaksignore"
    if not ignore.is_file():
        return []
    findings = []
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
            content = blob(root, commit, path)
            if content is None:
                findings.append(
                    f"{where}: v commitu {commit[:7]} není `{path}` – cesta v otisku "
                    "je cesta v tom commitu, přejmenování ji nemění; vrať ji, nebo "
                    "otisky přegeneruj `gitleaks detect --report-format json`"
                )
                continue
        else:
            file = root / path
            if not file.is_file():
                findings.append(f"{where}: v pracovním stromu není `{path}`")
                continue
            content = file.read_bytes()
        if content.count(b"\n") + (not content.endswith(b"\n")) < line:
            findings.append(f"{where}: `{path}` nemá řádek {line}")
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
