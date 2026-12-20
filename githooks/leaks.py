#!/usr/bin/env python3
"""Zastaví push, který by na remote odnesl tajemství – gitleaks nad pushovanými commity.

CI pouští gitleaks taky, jenže až nad tím, co už na GitHubu leží; tajemství z pushe
se tam musí rotovat, smazání nepomůže. Tady se kontroluje dřív, než commit opustí
stroj, a ve všech repozitářích naráz (globální `core.hooksPath`). CI zůstává jako
nezávislá vrstva. Rozhodnutí: `docs/decisions.md`, *Gitleaks běží i před pushem*.

Prochází jen commity, které push posílá: u existující větve `<remote>..<local>`,
u nové všechno, co není na žádné větvi remote. Výjimky bere gitleaks
z `.gitleaksignore` v kořeni repozitáře, stejně jako v CI.

Bez gitleaks push zastaví – kontrola tajemství, která tiše neproběhla, se od
prošlé nepozná (`~/Context/Coding/quality.md`, *Hlasitost hlášení se řídí tím,
co se přestalo hlídat*).

Vstup: řádky `<lokální ref> <lokální sha> <vzdálený ref> <vzdálený sha>` na
stdin, argumenty `<remote> <url>` – tak, jak je git předává hooku `pre-push`.
Návratový kód: 0 push smí, 1 zastaven.
"""

import shutil
import subprocess
import sys

BLOCKED = "push zastaven – gitleaks"


def is_zero(sha):
    return set(sha) == {"0"}


def known(sha):
    return (
        subprocess.run(
            ["git", "cat-file", "-e", f"{sha}^{{commit}}"],
            capture_output=True,
            check=False,
        ).returncode
        == 0
    )


def ranges(lines, remote):
    """Rozsahy commitů pro `git log`, jeden za každý pushovaný ref."""
    for line in lines:
        parts = line.split()
        if len(parts) != 4:
            continue
        _, local, _, remote_sha = parts
        if is_zero(local):
            continue  # mazání refu nic neposílá
        if is_zero(remote_sha) or not known(remote_sha):
            yield f"{local} --not --remotes={remote}"
        else:
            yield f"{remote_sha}..{local}"


def main(argv, stdin):
    remote = argv[1] if len(argv) > 1 else "origin"
    todo = list(ranges(stdin.read().splitlines(), remote))
    if not todo:
        return 0
    gitleaks = shutil.which("gitleaks")
    if not gitleaks:
        print(
            f"{BLOCKED}: gitleaks není nainstalovaný, tajemství v pushi nikdo "
            "nezkontroloval. Nainstaluj ho: brew install gitleaks",
            file=sys.stderr,
        )
        return 1
    root = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    for log_opts in todo:
        done = subprocess.run(
            [gitleaks, "git", "--no-banner", "--redact", "--log-opts", log_opts, root],
            capture_output=True,
            text=True,
            check=False,
        )
        if done.returncode != 0:
            sys.stderr.write(done.stdout + done.stderr)
            print(
                f"{BLOCKED}: v pushovaných commitech ({log_opts}) je nález. "
                "Skutečné tajemství z historie odstraň a vyměň; falešný poplach "
                "zapiš otiskem do .gitleaksignore.",
                file=sys.stderr,
            )
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv, sys.stdin))
