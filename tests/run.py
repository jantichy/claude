"""Pustí testovací moduly souběžně, každý ve vlastním procesu.

Sada za sebou trvá přes strop průběžné kontroly (90 s na příkaz), takže by
kontrola v tomhle repozitáři nedoběhla nikdy. Moduly si staví vlastní dočasné
adresáře a přesměrovaný HOME, takže souběh nemění, co měří.

Každý modul se pouští přes `discover -p`, ne jako `tests.<modul>`: importy pak
platí stejně jako u `python3 -m unittest discover -s tests`, které jde dál pustit
ručně. Výstup se vypisuje jen u modulu, který neprošel.

Skripty skillů adresují sousedy přes `~/.claude/…` (cesta z `__file__` je
zakázaná, viz `test_skills.py`). Leží-li testovaný strom jinde – v CI, ve
zkušebním klonu –, dostanou moduly dočasný HOME, ve kterém `.claude` ukazuje
na testovaný strom; jinak by testy prověřovaly nainstalovanou konfiguraci,
nebo na runneru nic. Lokálně v `~/.claude` se nemění nic.

Spouští se: python3 tests/run.py
"""

import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_env(tmp):
    """Prostředí modulů: HOME přesměrovaný, jen když `~/.claude` není ROOT."""
    if (Path.home() / ".claude").resolve() == ROOT:
        return None
    home = Path(tmp) / "home"
    home.mkdir()
    (home / ".claude").symlink_to(ROOT)
    env = dict(os.environ, HOME=str(home))
    # Ve worktree na tomtéž stroji platí dál skutečná git konfigurace, stejně jako
    # při běhu v `~/.claude` – jinak test nasazení globálních hooků hlásí nenasazený
    # hook, který nasazený je. CI zůstává s čistou konfigurací runneru.
    gitconfig = Path.home() / ".gitconfig"
    if not os.environ.get("CI") and gitconfig.is_file():
        env["GIT_CONFIG_GLOBAL"] = str(gitconfig)
    return env


def run(module, env=None):
    r = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", module],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    return module, r.returncode, r.stdout + r.stderr


def main():
    modules = sorted(p.name for p in (ROOT / "tests").glob("test_*.py"))
    if not modules:
        print("V tests/ není žádný test_*.py – nespustil jsem nic.")
        return 1
    with (
        tempfile.TemporaryDirectory() as tmp,
        ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as pool,
    ):
        env = test_env(tmp)
        results = list(pool.map(lambda m: run(m, env), modules))
    failed = [r for r in results if r[1] != 0]
    for module, code, output in failed:
        print(f"--- {module} (exit {code}) ---\n{output}")
    total = sum(
        int(m.group(1))
        for _, _, output in results
        for m in re.finditer(r"^Ran (\d+) tests?", output, re.M)
    )
    print(f"Testů: {total}, modulů: {len(modules)}, neprošlo modulů: {len(failed)}.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
