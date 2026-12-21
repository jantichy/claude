"""Co cílový remote pushe už má – společné pro kontroly v `pre-push` (`leaks.py`, `clients.py`).

U nového refu se z kontroly vylučují jen commity, které má **cílový** remote.
Lokální sledované větve (`--remotes=<jméno>`) to neříkají: po `git remote set-url`
nebo s `pushurl` mířícím jinam tvrdí, že remote má historii, kterou nemá, a ta by
odešla bez kontroly; u pushe na adresu místo jména naopak žádné nejsou.

Odpověď remote si kontroly předávají přes adresář v `PUSH_REMOTE_CACHE`, takže se
na push ptá jen jednou. Adresář zakládá `pre-push` sám pro každý push a proměnnou
z prostředí přepíše – podvržená odpověď by jinak vyloučila historii z kontroly.
"""

import hashlib
import os
import subprocess
from pathlib import Path

CACHE = "PUSH_REMOTE_CACHE"
NOTE = (
    "Stav cílového remote se zjistit nepodařilo (`git ls-remote` selhal), proto se "
    "kontrolovala celá historie nové větve – nález může ležet i v commitech, které "
    "remote už má. Ověř, že je remote dostupný, a pushni znovu."
)

# url -> (odpověděl, commity) – jen to, na co se ptala tahle kontrola.
_answers = {}


def tips(url):
    """Commity, na které ukazují refy cílového remote a které jsou i lokálně.

    Ptá se remote samotného (`git ls-remote`), jednou za push. Nedá-li se zeptat,
    vrátí prázdnou množinu: zkontroluje se celá historie, což je přísnější směr,
    a `note` to pak do hlášky vysvětlí.
    """
    if url not in _answers:
        ok, shas = _cached(url) or _query(url)
        _answers[url] = (ok, local_commits(shas) if ok else frozenset())
    return _answers[url][1]


def note(url):
    """Vysvětlení do hlášky, když se tahle kontrola remote ptala a dotaz selhal; jinak ''."""
    answer = _answers.get(url)
    return NOTE if answer and not answer[0] else ""


def _cache_file(url):
    folder = os.environ.get(CACHE)
    if not folder or not os.path.isdir(folder):
        return None
    return Path(folder) / hashlib.sha256(url.encode()).hexdigest()


def _cached(url):
    """Odpověď, kterou při tomtéž pushi dostala dřívější kontrola; jinak None."""
    path = _cache_file(url)
    if not path or not path.is_file():
        return None
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        return None
    return lines[0] == "ok", set(lines[1:])


def _query(url):
    done = subprocess.run(
        ["git", "ls-remote", "--", url],
        capture_output=True,
        text=True,
        check=False,
    )
    ok = done.returncode == 0
    shas = (
        {line.split("\t")[0] for line in done.stdout.splitlines() if "\t" in line}
        if ok
        else set()
    )
    path = _cache_file(url)
    if path:
        path.write_text(
            "\n".join(["ok" if ok else "failed", *sorted(shas)]) + "\n",
            encoding="utf-8",
        )
    return ok, shas


def local_commits(shas):
    """Z daných sha jen ty, které jsou lokálně dostupné jako commit (tag se rozbalí)."""
    if not shas:
        return frozenset()
    done = subprocess.run(
        ["git", "cat-file", "--batch-check=%(objectname)"],
        input="".join(f"{sha}^{{commit}}\n" for sha in sorted(shas)),
        capture_output=True,
        text=True,
        check=False,
    )
    return frozenset(
        line for line in done.stdout.splitlines() if line and " " not in line
    )
