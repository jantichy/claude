"""Regresní testy měřicího skriptu `/slim`.

Skript rozhoduje, co se počítá do paušálu, takže chyba v něm se promítne do
každého návrhu. Hlídají se oba směry: import v bloku kódu nebo v apostrofech
Claude Code nevyhodnotí a počítat se nesmí, skutečný import naopak ano – včetně
relativní cesty, rekurze a toho, že se tentýž soubor nezapočítá dvakrát.
"""

import importlib.util
import subprocess
import tempfile
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location(
    "measure", ROOT / "skills/slim/scripts/measure.py"
)
measure = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(measure)


class Imports(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        for name in ("a.md", "b.md", "c.md"):
            (self.dir / name).write_text(name, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def found(self, text):
        return [p.name for p in measure.imports(text, self.dir)]

    def test_plain_import_counts(self):
        self.assertEqual(self.found("- @a.md – popis\n@b.md"), ["a.md", "b.md"])

    def test_code_span_is_not_import(self):
        self.assertEqual(
            self.found("ukázka `@a.md`, `` `@b.md` `` a `viz @c.md tady`"), []
        )

    def test_fenced_block_is_not_import(self):
        self.assertEqual(self.found("```\n@a.md\n```\n@c.md"), ["c.md"])

    def test_missing_file_is_not_import(self):
        self.assertEqual(self.found("@neni.md a e-mail jan@example.cz"), [])

    def test_trailing_punctuation_is_stripped(self):
        self.assertEqual(self.found("viz @a.md."), ["a.md"])


class Walk(unittest.TestCase):
    def test_shortest_depth_and_dedupe(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp).resolve() / "project"
            (project / "docs").mkdir(parents=True)
            (project / "CLAUDE.md").write_text(
                "@docs/x.md\n@docs/y.md", encoding="utf-8"
            )
            (project / "docs/x.md").write_text("@y.md", encoding="utf-8")
            (project / "docs/y.md").write_text("list", encoding="utf-8")
            rows = [
                (d, p.name) for d, p, _ in measure.walk(project) if project in p.parents
            ]
            # y.md je importovaný přímo i přes x.md; platí kratší hloubka a jen jednou.
            self.assertEqual(rows, [(0, "CLAUDE.md"), (1, "x.md"), (1, "y.md")])


class Rules(unittest.TestCase):
    """Rules bez `paths` jsou paušál, s `paths` jen podmíněné načítání."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name).resolve() / "project"
        rules = self.project / ".claude/rules"
        (rules / "frontend").mkdir(parents=True)
        (self.project / "docs").mkdir()
        (rules / "always.md").write_text(
            "---\ndescription: x\n---\nvždy @../../docs/x.md", encoding="utf-8"
        )
        (rules / "frontend/nested.md").write_text("vnořené", encoding="utf-8")
        (rules / "scoped.md").write_text(
            '---\npaths:\n  - "src/**/*.ts"\n---\njen nad TS', encoding="utf-8"
        )
        (self.project / "docs/x.md").write_text("import z rule", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def local(self, paths):
        return sorted(p.name for p in paths if self.project in p.parents)

    def test_split_by_paths(self):
        always, conditional = measure.rules(self.project)
        self.assertEqual(self.local(always), ["always.md", "nested.md"])
        self.assertEqual(self.local(conditional), ["scoped.md"])

    def test_rules_from_parent_directory(self):
        sub = self.project / "sub"
        sub.mkdir()
        always, _ = measure.rules(sub)
        self.assertEqual(self.local(always), ["always.md", "nested.md"])

    def test_walk_counts_rule_and_its_import(self):
        rows = {
            p.name: (d, parent)
            for d, p, parent in measure.walk(self.project)
            if self.project in p.parents
        }
        self.assertEqual(rows["always.md"], (0, "rules"))
        self.assertEqual(rows["x.md"][0], 1)
        self.assertNotIn("scoped.md", rows)

    def test_frontmatter_is_not_counted(self):
        path = self.project / ".claude/rules/always.md"
        self.assertEqual(measure.size(path, True), len("vždy @../../docs/x.md"))


class Sections(unittest.TestCase):
    def test_markers_are_counted(self):
        body = "## A\nDoloženo 6. 9. 2026.\n**Proč:** protože.\n## B\nnic"
        counts = [
            len(p.findall(body.split("## B")[0])) for p in measure.MARKERS.values()
        ]
        self.assertEqual(counts, [1, 1, 1, 0])

    def test_heading_in_fence_is_not_section(self):
        text = "## A\n```markdown\n### Šablona\n```\n## B\n"
        self.assertEqual([m.group(2) for m in measure.headings(text)], ["A", "B"])


class Loads(unittest.TestCase):
    """Graf `refs` stojí na tom, co je pokyn k načtení a co jen zmínka."""

    def test_instruction_to_load_counts(self):
        text = "Načti si `~/a.md`, než zapíšeš.\nSkill si načítá `~/b.md` v přípravě."
        self.assertEqual(measure.loads(text), ["~/a.md", "~/b.md"])

    def test_plain_mention_does_not_count(self):
        self.assertEqual(measure.loads("Pravidlo drží `~/a.md`, *Sekce*."), [])


class History(unittest.TestCase):
    def test_follows_rename(self):
        """Po přesunu souboru se počítají i commity pod starým jménem."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp).resolve()

            def git(*args):
                subprocess.run(
                    [
                        "git",
                        "-C",
                        str(repo),
                        "-c",
                        "user.name=t",
                        "-c",
                        "user.email=t@t",
                    ]
                    + list(args),
                    check=True,
                    capture_output=True,
                )

            git("init", "-q")
            (repo / "rules").mkdir()
            (repo / "rules/a.md").write_text("první verze\n" * 20, encoding="utf-8")
            git("add", "rules/a.md")
            git("commit", "-q", "-m", "a")
            (repo / "standards").mkdir()
            git("mv", "rules/a.md", "standards/a.md")
            git("commit", "-q", "-m", "b")
            names = [n for _, _, n in measure.revisions(repo / "standards/a.md")]
            self.assertEqual(names, ["standards/a.md", "rules/a.md"])


class Limits(unittest.TestCase):
    """Mez ze vzorce a západka: `--write` mez sníží, zvýší jen s `--raise`."""

    def setUp(self):
        self.home = Path(tempfile.mkdtemp()).resolve()
        (self.home / ".claude/tests").mkdir(parents=True)
        self.doc = self.home / ".claude/a.md"
        self.json = self.home / ".claude/tests/size.json"

    def write(self, size, limit, allow_raise=False):
        self.doc.write_text("x" * size, encoding="utf-8")
        found = {".claude": (self.json, {"a.md": limit})}
        with (
            mock.patch.object(measure.Path, "home", return_value=self.home),
            mock.patch("sys.stdout"),
        ):
            status = measure.write_limits(found, [str(self.doc)], allow_raise)
        return status, found[".claude"][1]["a.md"]

    def test_formula_rounds_up_to_2500(self):
        self.assertEqual(measure.limit_for(2_345), 5_000)
        self.assertEqual(measure.limit_for(12_491), 15_000)
        self.assertEqual(measure.limit_for(22_727), 25_000)  # 25 000 přesně
        self.assertEqual(measure.limit_for(22_728), 27_500)

    def test_write_lowers_limit(self):
        self.assertEqual(self.write(5_000, 20_000), (0, 7_500))

    def test_write_refuses_raise(self):
        with mock.patch("sys.stderr"):
            self.assertEqual(self.write(20_000, 10_000), (1, 10_000))

    def test_raise_is_explicit(self):
        self.assertEqual(self.write(20_000, 10_000, allow_raise=True), (0, 22_500))


if __name__ == "__main__":
    unittest.main()
