"""Co cílový remote pushe už má – společné pro kontroly v `pre-push` (`leaks.py`, `clients.py`).

U nového refu se z kontroly vylučují jen commity, které má **cílový** remote.
Lokální sledované větve (`--remotes=<jméno>`) to neříkají: po `git remote set-url`
nebo s `pushurl` mířícím jinam tvrdí, že remote má historii, kterou nemá, a ta by
odešla bez kontroly; u pushe na adresu místo jména naopak žádné nejsou.
"""

import functools
import subprocess


@functools.lru_cache(maxsize=None)
def tips(url):
    """Commity, na které ukazují refy cílového remote a které jsou i lokálně.

    Ptá se remote samotného (`git ls-remote`), jednou za push. Nedá-li se zeptat,
    vrátí prázdnou množinu: zkontroluje se celá historie, což je přísnější směr.
    """
    done = subprocess.run(
        ["git", "ls-remote", "--", url],
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode:
        return frozenset()
    shas = {line.split("\t")[0] for line in done.stdout.splitlines() if "\t" in line}
    return local_commits(shas)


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
