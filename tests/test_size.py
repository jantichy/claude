"""Hlídá velikost souborů, které se načítají do každé session nebo se čtou skoro pořád.

Pravidlo v textu růst nezastavilo – `~/.claude/standards/rules.md` za dvacet dní
zdvojnásobil velikost –, proto je mez tady. Každý hlídaný soubor má vlastní mez
v `tests/size.json`; společná mez pro skupinu by velké soubory hned shodila
a malým dala zbytečnou volnost (`docs/decisions.md`, *Meze velikosti podle
úrovní načítání a vlastní mez každého souboru*).

Mez musí mít povinně paušál (uživatelský i projektový `CLAUDE.md`, rules a
rekurzivně jejich `@` importy, stejně jako je počítá `measure.py tree`), všechno ve `standards/` a každý sdílený `skills/*.md`; soubory
čtené v aspoň 5 % session vyjmenovává `size.json` navíc a pokrytí kontroluje
`skills/slim/scripts/measure.py limits` nad transcripty, ne tenhle test.
Spadne-li, uvolni místo (`/slim`) nebo pravidlo přesuň do podmíněně načítaného
souboru; mez se nezvedá mimochodem.
"""

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
LIMITS = json.loads((ROOT / "tests/size.json").read_text(encoding="utf-8"))
SPEC = importlib.util.spec_from_file_location(
    "measure", ROOT / "skills/slim/scripts/measure.py"
)
measure = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(measure)

#: Součet všeho, co jde do každé session: uživatelský `CLAUDE.md`, rules a importy.
#: Pevná mez, rozhodnutá uživatelem: po `/slim` se nesnižuje – západka platí jen
#: pro vlastní meze souborů v `size.json`.
ALWAYS_LOADED_LIMIT = 45_000

#: Sdílené soubory, které musí mít mez celé: každý `.md` přímo v adresáři.
REQUIRED_DIRS = ["standards", "skills"]


def home() -> Path:
    """Domov, ve kterém `~/.claude` míří na tenhle checkout – i v CI, kde chybí."""
    if (Path.home() / ".claude").resolve() == ROOT:
        return Path.home()
    fake = Path(tempfile.mkdtemp())
    (fake / ".claude").symlink_to(ROOT)
    return fake


HOME = home()


def tree(start: Path) -> list:
    """Co Claude Code načte do session v `start`, stejně jako `measure.py tree`:
    uživatelský a projektové `CLAUDE.md`, rules bez `paths` a rekurzivně
    importy kdekoli v textu, bez bloků kódu."""
    # `expanduser` čte proměnnou HOME, `Path.home()` taky – podvrhnout je třeba obojí.
    with mock.patch.dict(os.environ, {"HOME": str(HOME)}):
        return [row[1] for row in measure.walk(start)]


def chars(name: str) -> int:
    """Znaky, ne bajty – stejně jako limit v Claude Code; CRLF jsou dva."""
    return len(measure.read(ROOT / name))


def own(paths: list) -> set:
    """Cesty z `paths`, které leží v tomhle repozitáři, relativně k němu."""
    return {str(p.relative_to(ROOT)) for p in paths if p.is_relative_to(ROOT)}


def required() -> set:
    """Soubory, které musí mít mez: paušál session v repozitáři a sdílené adresáře."""
    files = own(tree(ROOT))
    for directory in REQUIRED_DIRS:
        files |= {str(p.relative_to(ROOT)) for p in (ROOT / directory).glob("*.md")}
    return files


class InstructionSize(unittest.TestCase):
    def test_every_file_within_its_limit(self):
        """Žádný hlídaný soubor nesmí přerůst svou mez."""
        for name, limit in LIMITS.items():
            if not (ROOT / name).is_file():
                continue  # hlásí test_no_limit_for_missing_file
            with self.subTest(name=name):
                self.assertIs(type(limit), int, f"{name}: mez musí být celé číslo")
                size = chars(name)
                self.assertLessEqual(
                    size,
                    limit,
                    f"{name} má {size} znaků, mez je {limit}. Zkrať ho (`/slim`) "
                    "nebo přesuň část do souboru, který čte jen ten, kdo ji potřebuje.",
                )

    def test_required_files_have_limit(self):
        """Paušál, `standards/` a sdílené skilly mají mez všechny – i nový soubor."""
        missing = sorted(required() - set(LIMITS))
        self.assertEqual(
            missing,
            [],
            "Soubor bez meze v tests/size.json. Doplň ji příkazem "
            "`python3 skills/slim/scripts/measure.py limits --write <soubor>`.",
        )

    def test_no_limit_for_missing_file(self):
        """Mez přejmenovaného nebo smazaného souboru by tiše nehlídala nic."""
        stale = sorted(name for name in LIMITS if not (ROOT / name).is_file())
        self.assertEqual(
            stale, [], "Mez v tests/size.json pro soubor, který neexistuje."
        )

    def test_always_loaded_within_limit(self):
        """Součet všeho, co jde do každé session, nesmí přerůst mez."""
        with tempfile.TemporaryDirectory() as neutral:
            paths = tree(Path(neutral))
        sizes = {measure.short(p): len(measure.read(p)) for p in paths}
        total = sum(sizes.values())
        self.assertLessEqual(
            total,
            ALWAYS_LOADED_LIMIT,
            f"Paušálně načítané soubory mají dohromady {total} znaků, mez je "
            f"{ALWAYS_LOADED_LIMIT}: {sizes}",
        )

    def test_tree_finds_pausal(self):
        """Strom musí najít aspoň uživatelský `CLAUDE.md`, jinak by povinná skupina tiše zmizela."""
        self.assertIn("CLAUDE.md", own(tree(ROOT)))


if __name__ == "__main__":
    unittest.main()
