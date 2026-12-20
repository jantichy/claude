"""Hlídá velikost souborů, které se načítají do každé session nebo se čtou skoro pořád.

Pravidlo v textu růst nezastavilo – `~/.claude/standards/rules.md` za dvacet dní
zdvojnásobil velikost –, proto je mez tady. Každý hlídaný soubor má vlastní mez
v `tests/size.json`; společná mez pro skupinu by velké soubory hned shodila
a malým dala zbytečnou volnost (`docs/decisions.md`, *Meze velikosti podle
úrovní načítání a vlastní mez každého souboru*).

Mez musí mít povinně paušál (uživatelský i projektový `CLAUDE.md` s jejich
`@` importy), všechno ve `standards/` a každý sdílený `skills/*.md`; soubory
čtené v aspoň 5 % session vyjmenovává `size.json` navíc a pokrytí kontroluje
`skills/slim/scripts/measure.py limits` nad transcripty, ne tenhle test.
Spadne-li, uvolni místo (`/slim`) nebo pravidlo přesuň do podmíněně načítaného
souboru; mez se nezvedá mimochodem.
"""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIMITS = json.loads((ROOT / "tests/size.json").read_text(encoding="utf-8"))

#: Součet všeho, co jde do každé session: uživatelský `CLAUDE.md` a jeho `@` importy.
ALWAYS_LOADED_LIMIT = 50_000

#: Sdílené soubory, které musí mít mez celé: každý `.md` přímo v adresáři.
REQUIRED_DIRS = ["standards", "skills"]

#: Soubory s `@` importy, které jdou do každé session (uživatelský, projektový).
PAUSAL_ROOTS = ["CLAUDE.md", ".claude/CLAUDE.md"]


def chars(name: str) -> int:
    """Počítají se znaky, ne bajty – stejně jako limit v Claude Code."""
    return len((ROOT / name).read_text(encoding="utf-8"))


def imports(name: str) -> set:
    """Soubory tohohle repozitáře, které `name` importuje řádkem `- @~/.claude/…`."""
    text = (ROOT / name).read_text(encoding="utf-8")
    return {
        line.lstrip("- ").split()[0][len("@~/.claude/") :]
        for line in text.splitlines()
        if line.lstrip("- ").startswith("@~/.claude/")
    }


def required() -> set:
    """Soubory, které musí mít mez: paušál a celé sdílené adresáře."""
    files = set(PAUSAL_ROOTS)
    for root in PAUSAL_ROOTS:
        files |= imports(root)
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
        names = {"CLAUDE.md"} | imports("CLAUDE.md")
        sizes = {name: chars(name) for name in names}
        total = sum(sizes.values())
        self.assertLessEqual(
            total,
            ALWAYS_LOADED_LIMIT,
            f"Paušálně načítané soubory mají dohromady {total} znaků, mez je "
            f"{ALWAYS_LOADED_LIMIT}: {sizes}",
        )

    def test_imports_are_found(self):
        """Čtení importů musí najít `rules.md`, jinak by paušál z povinných tiše vypadl."""
        self.assertIn("standards/rules.md", imports("CLAUDE.md"))
        self.assertIn("skills/autocommit/autocommit.md", imports(".claude/CLAUDE.md"))


if __name__ == "__main__":
    unittest.main()
