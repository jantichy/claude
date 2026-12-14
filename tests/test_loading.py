"""Testy kontroly kaskády načítání (`skills/loading.py`).

Pravidla, která skript vynucuje, drží `standards/loading.md`; chování popisuje
docstring skriptu. Testy píše jeho oponent, takže hlídají **oba směry
selhání**: že kontrola propustí, co propustit nemá (soubor bez cesty, příliš
hluboký soubor, pokyn „načti si“ mimo blok), i že zastaví, co zastavit nemá
(hrana přes import, celý kořen a skill, třetí krok, ukázka v bloku kódu).

Fixtures stojí v dočasném adresáři se dvěma repozitáři – `claude` (mapovaný
jako `~/.claude`) a `ctx` (mapovaný jako `~/Context`) –, takže skutečný
domovský adresář do výsledku nemluví.

Nad tím stojí integrační test nad skutečnými standardy tohohle repozitáře –
bez něj by kontrola existovala, ale nikdo by ji nepouštěl.

Spouští se: python3 tests/run.py
"""

import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "loading.py"
SPEC = importlib.util.spec_from_file_location("loading", SCRIPT)
loading = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(loading)

ROOT_FILE = "claude/CLAUDE.md"
DOMAIN = "# Dom\n\nÚvod domény.\n\n## Kdy si co načíst\n\n"


def call(argv):
    """Zavolá `main` a vrátí (návratový kód, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = loading.main(argv)
    return code, out.getvalue(), err.getvalue()


class Fixture(unittest.TestCase):
    """Dočasný `~/.claude` a `~/Context`; kořen odkazuje na doménu `Dom`."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name).resolve()
        self.write(
            ROOT_FILE,
            "# Kořen\n\n- `~/Context/Dom/dom.md` – doména – načti si ji, když v ní pracuješ\n",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        path = self.dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def files(self, mapping):
        for rel, text in mapping.items():
            self.write(rel, text)

    def argv(self, mode, folders, entries, skills):
        argv = [mode] + [str(self.dir / f) for f in folders]
        for entry in entries:
            argv += ["--entry", str(self.dir / entry)]
        if skills:
            argv += ["--skills", str(self.dir / skills)]
        return argv + [
            "--map",
            f"~/.claude={self.dir / 'claude'}",
            "--map",
            f"~/Context={self.dir / 'ctx'}",
        ]

    def run_check(self, folders=("ctx",), entries=(ROOT_FILE,), skills=None):
        return call(self.argv("check", folders, entries, skills))

    def findings(self, **kwargs):
        code, out, _ = self.run_check(**kwargs)
        lines = [line for line in out.splitlines() if line.strip()]
        self.assertEqual(code, 1 if lines else 0, "návratový kód nesedí s výpisem")
        return lines

    def assertFinding(self, needle, **kwargs):
        lines = self.findings(**kwargs)
        self.assertTrue(
            any(needle in line for line in lines),
            f"čekal jsem nález s „{needle}“, výpis: {lines}",
        )

    def assertClean(self, **kwargs):
        self.assertEqual(self.findings(**kwargs), [], "čekal jsem čistý výsledek")


class Reachability(Fixture):
    def test_orphan_is_finding(self):
        self.files({"ctx/Dom/dom.md": DOMAIN, "ctx/Dom/orphan.md": "# Sirotek\n"})
        self.assertFinding("Dom/orphan.md: nevede k němu žádná cesta")

    def test_file_reached_from_skill_is_clean(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN,
                "ctx/Dom/tool.md": "# Nástroj\n",
                "claude/skills/demo/SKILL.md": "# Demo\n\nČte `~/Context/Dom/tool.md`.\n",
            }
        )
        self.assertClean(skills="claude/skills")

    def test_placeholder_in_command_does_not_reach_siblings(self):
        self.write(ROOT_FILE, "# Kořen\n\nCommit: `git commit -m <zpráva>`\n")
        self.write("claude/orphan.md", "# Sirotek\n")
        self.assertFinding("orphan.md: nevede k němu žádná cesta", folders=("claude",))


class Depth(Fixture):
    def chain(self, length):
        """Doména dom.md → c1.md → … → c<length>.md, každý odkaz v bloku."""
        files = {"ctx/Dom/dom.md": DOMAIN + "- `c1.md` – první\n"}
        for i in range(1, length + 1):
            nxt = f"- `c{i + 1}.md` – další\n" if i < length else ""
            files[f"ctx/Dom/c{i}.md"] = f"# C{i}\n\n## Kdy si co načíst\n\n{nxt}"
        self.files(files)

    def test_depth_three_passes(self):
        self.chain(2)
        self.assertClean()

    def test_depth_four_fails(self):
        self.chain(3)
        self.assertEqual(self.findings(), ["~/Context/Dom/c3.md: hloubka 4, mez je 3"])

    def test_depth_counts_from_skill_too(self):
        self.write(ROOT_FILE, "# Kořen\n")
        self.files(
            {
                "claude/skills/demo/SKILL.md": "Čte `~/Context/Dom/dom.md`.\n",
                "ctx/Dom/dom.md": DOMAIN + "- `a.md`\n",
                "ctx/Dom/a.md": "# A\n\n## Kdy si co načíst\n\n- `b.md`\n",
                "ctx/Dom/b.md": "# B\n\n## Kdy si co načíst\n\n- `c.md`\n",
                "ctx/Dom/c.md": "# C\n",
            }
        )
        self.assertEqual(
            self.findings(skills="claude/skills"),
            ["~/Context/Dom/c.md: hloubka 4, mez je 3"],
        )

    def test_import_costs_nothing(self):
        self.write(ROOT_FILE, "# Kořen\n\n@~/Context/Dom/dom.md\n")
        self.chain(3)
        self.write("ctx/Dom/dom.md", DOMAIN + "- `c1.md` – první, načti si ho\n")
        self.assertClean()

    def test_relative_import_costs_nothing(self):
        self.write(ROOT_FILE, "# Kořen\n\n@standards/rel.md\n")
        self.write("claude/standards/rel.md", "# Rel\n")
        self.assertClean(folders=("claude/standards",))

    def test_subfolder_main_is_ordinary_step(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `kotler/kotler.md` – postup\n",
                "ctx/Dom/kotler/kotler.md": (
                    "# Kotler\n\n## Kdy si co načíst\n\n- `step.md`\n"
                ),
                "ctx/Dom/kotler/step.md": "# Krok\n",
            }
        )
        self.assertClean()

    def test_subfolder_main_link_outside_block_is_no_edge(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `kotler/kotler.md` – postup\n",
                "ctx/Dom/kotler/kotler.md": "# Kotler\n\nKroky: `step.md`.\n",
                "ctx/Dom/kotler/step.md": "# Krok\n",
            }
        )
        self.assertFinding("kotler/step.md: nevede k němu žádná cesta")

    def test_part_linked_from_part_in_subfolder_is_fourth_step(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `kotler/kotler.md` – postup\n",
                "ctx/Dom/kotler/kotler.md": (
                    "# Kotler\n\n## Kdy si co načíst\n\n- `step.md`\n"
                ),
                "ctx/Dom/kotler/step.md": (
                    "# Krok\n\n## Kdy si co načíst\n\n- `detail.md`\n"
                ),
                "ctx/Dom/kotler/detail.md": "# Detail\n",
            }
        )
        self.assertEqual(
            self.findings(), ["~/Context/Dom/kotler/detail.md: hloubka 4, mez je 3"]
        )


class Block(Fixture):
    def test_link_outside_block_does_not_count(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `a.md`\n\n## Jiné\n\nViz `b.md`.\n",
                "ctx/Dom/a.md": "# A\n",
                "ctx/Dom/b.md": "# B\n",
            }
        )
        self.assertEqual(
            self.findings(),
            ["~/Context/Dom/b.md: nevede k němu žádná cesta z kořene ani ze skillu"],
        )

    def test_root_reads_instruction_anywhere_in_file(self):
        self.write(
            ROOT_FILE,
            "# Kořen\n\n## Cokoliv\n\nNačti si `~/Context/Dom/dom.md`, když měříš.\n",
        )
        self.write("ctx/Dom/dom.md", "# Dom\n")
        self.assertClean()

    def test_root_mention_without_instruction_is_no_edge(self):
        self.write(ROOT_FILE, "# Kořen\n\nVšechno leží v `~/Context/Dom/dom.md`.\n")
        self.write("ctx/Dom/dom.md", "# Dom\n")
        self.assertFinding("Dom/dom.md: nevede k němu žádná cesta")

    def test_root_pronoun_binds_preceding_path(self):
        self.write(
            ROOT_FILE,
            "# Kořen\n\nPravidla drží `~/Context/Dom/dom.md` – načti si ho, když měříš.\n",
        )
        self.write("ctx/Dom/dom.md", "# Dom\n")
        self.assertClean()

    def test_root_other_path_on_instruction_line_is_no_edge(self):
        self.write(
            ROOT_FILE,
            "# Kořen\n\n- `~/Context/Dom/dom.md` – doména – načti si ji, když"
            " měříš; doklady leží v `~/Context/Dom/proof.md`\n",
        )
        self.files({"ctx/Dom/dom.md": "# Dom\n", "ctx/Dom/proof.md": "# Doklad\n"})
        self.assertEqual(
            self.findings(),
            [
                "~/Context/Dom/proof.md: nevede k němu žádná cesta z kořene ani ze skillu"
            ],
        )

    def test_file_imported_into_root_reads_like_root(self):
        self.write(
            ROOT_FILE,
            "# Kořen\n\n@~/.claude/standards/rules.md\n\n- `~/Context/Dom/dom.md`"
            + " – načti si ho, když tam pracuješ"
            + "\n",
        )
        self.files(
            {
                "claude/standards/rules.md": (
                    "# Pravidla\n\nKatalog drží `~/Context/Dom/list.md`.\n"
                ),
                "ctx/Dom/dom.md": DOMAIN,
                "ctx/Dom/list.md": "# Katalog\n",
            }
        )
        self.assertFinding("Dom/list.md: nevede k němu žádná cesta")

    def test_skill_counts_whole_file(self):
        self.write(ROOT_FILE, "# Kořen\n")
        self.files(
            {
                "claude/skills/demo/SKILL.md": "# Demo\n",
                "claude/skills/demo/steps.md": (
                    "# Kroky\n\n## Postup\n\nČte `~/Context/Dom/dom.md`.\n"
                ),
                "ctx/Dom/dom.md": "# Dom\n",
            }
        )
        self.assertClean(skills="claude/skills")

    def test_block_continues_past_level_three(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `a.md`\n\n### Podskupina\n\n- `b.md`\n",
                "ctx/Dom/a.md": "# A\n",
                "ctx/Dom/b.md": "# B\n",
            }
        )
        self.assertClean()

    def test_block_ends_at_level_one(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `a.md`\n\n# Další\n\nViz `b.md`.\n",
                "ctx/Dom/a.md": "# A\n",
                "ctx/Dom/b.md": "# B\n",
            }
        )
        self.assertFinding("Dom/b.md: nevede k němu žádná cesta")


class Paths(Fixture):
    def test_placeholder_includes_folder_files(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `invoicing/<klient>.md` – klient\n",
                "ctx/Dom/invoicing/alfa.md": "# Alfa\n",
                "ctx/Dom/invoicing/beta.md": "# Beta\n",
            }
        )
        self.assertClean()

    def test_trailing_slash_with_instruction_includes_folder_files(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `trips/` – výjezdy, načti si je\n",
                "ctx/Dom/trips/alfa.md": "# Alfa\n",
                "ctx/Dom/trips/beta.md": "# Beta\n",
            }
        )
        self.assertClean()

    def test_trailing_slash_without_instruction_gives_no_edge(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `trips/` – výjezdy\n",
                "ctx/Dom/trips/alfa.md": "# Alfa\n",
                "ctx/Dom/trips/beta.md": "# Beta\n",
            }
        )
        self.assertFinding("trips/alfa.md")
        self.assertFinding("trips/beta.md")

    def test_directory_with_main_file_links_only_main(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `Sub/` – načti si podsložku\n",
                "ctx/Dom/Sub/Sub.md": "# Sub\n",
                "ctx/Dom/Sub/other.md": "# Other\n",
            }
        )
        lines = self.findings()
        self.assertTrue(any("Sub/other.md" in x for x in lines), lines)
        self.assertFalse(any("Sub/Sub.md" in x for x in lines), lines)

    def test_directory_main_file_lowercase_domain_name(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `Analytics/` – načti si\n",
                "ctx/Dom/Analytics/analytics.md": "# A\n",
                "ctx/Dom/Analytics/extra.md": "# E\n",
            }
        )
        lines = self.findings()
        self.assertTrue(any("Analytics/extra.md" in x for x in lines), lines)
        self.assertFalse(any("Analytics/analytics.md" in x for x in lines), lines)

    def test_bare_directory_mention_in_entry_gives_no_edge(self):
        self.write(
            ROOT_FILE,
            "# Kořen\n\n- `~/Context/Dom/dom.md`\n\nZnalost leží v `~/Context/Dom/trips/`.\n",
        )
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN,
                "ctx/Dom/trips/alfa.md": "# Alfa\n",
            }
        )
        self.assertFinding("trips/alfa.md")

    def test_directory_mention_with_instruction_in_entry_gives_edge(self):
        self.write(
            ROOT_FILE,
            "# Kořen\n\n- `~/Context/Dom/dom.md` – načti si ho, když tam pracuješ\n\nNačti si `~/Context/Dom/trips/`.\n",
        )
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN,
                "ctx/Dom/trips/alfa.md": "# Alfa\n",
            }
        )
        self.assertClean()

    def test_main_file_naming_own_directory_does_not_link_parts(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `doc/doc.md` – šablony\n",
                "ctx/Dom/doc/doc.md": (
                    "# Doc\n\n## Kdy si co načíst\n\n- Šablony v `doc/`.\n"
                ),
                "ctx/Dom/doc/a.md": "# A\n",
            }
        )
        self.assertFinding("doc/a.md: nevede k němu žádná cesta")

    def test_non_main_file_naming_directory_does_not_link_parts(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `doc/doc.md` – šablony\n- `doc/a.md`\n",
                "ctx/Dom/doc/doc.md": "# Doc\n",
                "ctx/Dom/doc/a.md": "# A\n\nViz `doc/`.\n",
                "ctx/Dom/doc/b.md": "# B\n",
            }
        )
        self.assertFinding("doc/b.md")

    def test_placeholder_does_not_depend_on_main_file(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `inv/<klient>.md` – klient\n",
                "ctx/Dom/inv/inv.md": "# Inv\n",
                "ctx/Dom/inv/alfa.md": "# Alfa\n",
            }
        )
        self.assertClean()

    def test_project_claude_dir_relative_path_is_from_project_root(self):
        self.write(
            "proj/.claude/CLAUDE.md",
            "# Projekt\n\n- `standards/x.md` – pravidla – načti si ho, když tam pracuješ\n",
        )
        self.write("proj/standards/x.md", "# X\n")
        self.assertClean(
            folders=("proj/standards",), entries=("proj/.claude/CLAUDE.md",)
        )

    def test_project_claude_dir_relative_path_not_from_claude_dir(self):
        self.write(
            "proj/.claude/CLAUDE.md",
            "# Projekt\n\n- `standards/x.md` – načti si ho, když tam pracuješ\n",
        )
        self.write("proj/standards/x.md", "# X\n")
        self.write("proj/.claude/standards/x.md", "# Jiný\n")
        lines = self.findings(
            folders=("proj/standards", "proj/.claude/standards"),
            entries=("proj/.claude/CLAUDE.md",),
        )
        self.assertTrue(any(".claude/standards/x.md" in x for x in lines), lines)
        self.assertEqual(len(lines), 1, lines)

    def test_markdown_link_is_edge(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- [galerie](gallery.md#tvar) – galerie\n",
                "ctx/Dom/gallery.md": "# Galerie\n",
            }
        )
        self.assertClean()

    def test_short_path_resolves_from_subfolder_and_domain_root(self):
        self.files(
            {
                ROOT_FILE: "# Kořen\n\n- `~/Context/Dom/sub/s.md` – načti si ho, když tam pracuješ\n",
                "ctx/Dom/sub/s.md": (
                    "# S\n\n## Kdy si co načíst\n\n- `near.md`\n- `other/far.md`\n"
                ),
                "ctx/Dom/sub/near.md": "# Vedle\n",
                "ctx/Dom/other/far.md": "# Od kořene domény\n",
            }
        )
        self.assertClean()


class StrayTriggers(Fixture):
    def domain(self, extra, **more):
        files = {"ctx/Dom/dom.md": DOMAIN + "- `a.md`\n\n## Jiné\n\n" + extra}
        files["ctx/Dom/a.md"] = "# A\n"
        files.update(more)
        self.files(files)

    def test_trigger_with_path_outside_block_is_finding(self):
        self.domain("Načti si `a.md`, když stavíš galerii.\n")
        self.assertEqual(
            self.findings(),
            [
                "~/Context/Dom/dom.md:11: pokyn „načti si“ mimo blok `## Kdy si co načíst`"
            ],
        )

    def test_trigger_inside_fence_is_not_finding(self):
        self.domain("```\nNačti si `a.md`, když …\n```\n")
        self.assertClean()

    def test_trigger_without_path_is_not_finding(self):
        self.domain("Načti si tu tabulku, když `měříš`.\n")
        self.assertClean()

    def test_trigger_in_subfolder_main_outside_block_is_finding(self):
        self.domain(
            "",
            **{
                "ctx/Dom/dom.md": DOMAIN + "- `a.md`\n- `kotler/kotler.md`\n",
                "ctx/Dom/kotler/kotler.md": (
                    "# Kotler\n\nNačti si `step.md`, až dojdeš ke kroku 2.\n"
                ),
                "ctx/Dom/kotler/step.md": "# Krok\n",
            },
        )
        self.assertFinding("kotler/kotler.md:3: pokyn")

    def test_trigger_with_markdown_link_outside_block_is_finding(self):
        self.domain(
            "Načti si [b](b.md), když stavíš galerii.\n", **{"ctx/Dom/b.md": "# B\n"}
        )
        self.assertFinding("dom.md:11: pokyn „načti si“ mimo blok")

    def test_root_in_checked_folder_has_no_stray_trigger(self):
        self.write(ROOT_FILE, "# Kořen\n\nNačti si `~/.claude/x.md`, když měříš.\n")
        self.write("claude/x.md", "# X\n")
        self.assertClean(folders=("claude",))

    def test_file_imported_into_root_has_no_stray_trigger(self):
        self.write(ROOT_FILE, "# Kořen\n\n- @~/.claude/standards/rules.md\n")
        self.write(
            "claude/standards/rules.md",
            "# Pravidla\n\nNačti si `~/.claude/standards/x.md`, když měříš.\n",
        )
        self.write("claude/standards/x.md", "# X\n")
        self.assertClean(folders=("claude/standards",))

    def test_intro_saying_when_file_itself_is_read_is_not_finding(self):
        self.write(
            "ctx/Dom/dom.md",
            "# Dom\n\n**Odkaz, ne import:** načti si ho, když stavíš web;"
            " spouštěč stojí v `~/.claude/CLAUDE.md`.\n",
        )
        self.assertClean()


class BlockPosition(Fixture):
    def test_block_not_first_section_is_finding(self):
        self.files(
            {
                "ctx/Dom/dom.md": "# Dom\n\n## Úvod\n\nText.\n\n## Kdy si co načíst\n\n- `a.md`\n",
                "ctx/Dom/a.md": "# A\n",
            }
        )
        self.assertEqual(
            self.findings(),
            [
                "~/Context/Dom/dom.md:7: blok `## Kdy si co načíst` není první sekcí souboru"
            ],
        )

    def test_block_as_first_section_is_clean(self):
        self.files(
            {
                "ctx/Dom/dom.md": DOMAIN + "- `a.md`\n\n## Další\n",
                "ctx/Dom/a.md": "# A\n",
            }
        )
        self.assertClean()


class Interface(Fixture):
    def test_sources_md_is_not_checked(self):
        self.files({"ctx/Dom/dom.md": DOMAIN, "ctx/Dom/sources.md": "# Zdroje\n"})
        self.assertClean()

    def test_return_codes(self):
        self.write("ctx/Dom/dom.md", DOMAIN)
        self.assertEqual(self.run_check()[0], 0, "čistý stav má vrátit 0")
        self.write("ctx/Dom/orphan.md", "# Sirotek\n")
        self.assertEqual(self.run_check()[0], 1, "nález má vrátit 1")
        missing = self.run_check(entries=("claude/neni.md",))
        self.assertEqual(missing[0], 2, "chybějící vstup má vrátit 2")
        self.assertEqual(call(["check", str(self.dir / "ctx")])[0], 2, "bez --entry 2")

    def test_bad_map_returns_two(self):
        entry = str(self.dir / ROOT_FILE)
        for bad in ("Context=/tmp", "~/Context", "~/Context="):
            with self.subTest(map=bad):
                code, _, err = call(["check", "--entry", entry, "--map", bad])
                self.assertEqual(code, 2, f"--map {bad} má vrátit 2")
                self.assertIn("Špatný tvar --map", err)


class Graph(Fixture):
    def run_graph(self, *extra):
        code, out, _ = call(self.argv("graph", (), (ROOT_FILE,), None) + list(extra))
        self.assertEqual(code, 0)
        return out.splitlines()

    def test_graph_starts_with_flowchart(self):
        self.write("ctx/Dom/dom.md", DOMAIN)
        self.assertTrue(self.run_graph()[0].startswith("flowchart"))

    def test_import_is_drawn_differently_from_link(self):
        self.write(
            ROOT_FILE,
            "# Kořen\n\n- @~/.claude/standards/rules.md\n- `~/Context/Dom/dom.md` – načti si ho, když tam pracuješ\n",
        )
        self.files(
            {"claude/standards/rules.md": "# Pravidla\n", "ctx/Dom/dom.md": DOMAIN}
        )
        lines = self.run_graph()
        imports = [line for line in lines if "==>" in line]
        links = [line for line in lines if "-->" in line or "-.->" in line]
        self.assertEqual(len(imports), 1, f"import má být jedna plná čára: {lines}")
        self.assertEqual(len(links), 1, f"odkaz má být jiná čára: {lines}")
        self.assertTrue(any("3px" in line for line in lines), "import má silnou čáru")


class Tree(Fixture):
    """Logický strom: všechny soubory podle adresářů, bez ohledu na načítání."""

    def tree(self):
        code, out, _ = call(self.argv("tree", (), (ROOT_FILE,), None))
        self.assertEqual(code, 0)
        return json.loads(out)

    def test_tree_lists_every_file_by_folder(self):
        self.write(ROOT_FILE, "# Kořen\n\n@~/.claude/standards/rules.md\n")
        self.files(
            {
                "claude/standards/rules.md": "# Pravidla\n",
                "claude/standards/loading.md": "# Kaskáda\n\nJak se načítá.\n",
                "ctx/Dom/dom.md": "# Doména\n\nÚvod domény.\n",
                "ctx/Dom/orphan.md": "# Sirotek\n",
                "ctx/Dom/kit/kit.md": "# Sada\n",
                "ctx/Dom/kit/part.md": "# Část\n",
                "ctx/Dom/notes/a.md": "# A\n",
                "ctx/Dom/.hidden/x.md": "# Skryté\n",
                "ctx/Bare/one.md": "# Jedna\n",
            }
        )
        data = self.tree()
        self.assertEqual(
            [n["path"] for n in data["core"]],
            ["~/.claude/CLAUDE.md", "~/.claude/standards/rules.md"],
        )
        self.assertEqual([n["name"] for n in data["standards"]], ["loading.md"])
        self.assertEqual(data["standards"][0]["desc"], "Jak se načítá.")
        dom, bare = sorted(data["context"], key=lambda n: n["name"])[::-1]
        self.assertEqual((dom["name"], dom["count"], dom["main"]), ("Dom", 4, True))
        self.assertEqual(dom["title"], "Doména")
        names = {c["name"]: c for c in dom["children"]}
        self.assertEqual(set(names), {"orphan.md", "kit/", "notes/"})
        self.assertEqual((names["kit/"]["count"], names["kit/"]["main"]), (1, True))
        self.assertEqual(names["notes/"]["main"], False)
        self.assertEqual(
            (bare["name"], bare["count"], bare["main"]), ("Bare", 1, False)
        )


class RepositoryStandards(unittest.TestCase):
    """Vynucení nad skutečnými standardy – bez něj kontrolu nikdo nepouští.

    `~/Context` míří do prázdného adresáře, aby výsledek byl stejný lokálně
    i v CI, kde soukromý repozitář znalostí není.
    """

    def test_standards_cascade_is_clean(self):
        with tempfile.TemporaryDirectory() as empty:
            code, out, err = call(
                [
                    "check",
                    str(ROOT / "standards"),
                    "--entry",
                    str(ROOT / "CLAUDE.md"),
                    "--entry",
                    str(ROOT / ".claude" / "CLAUDE.md"),
                    "--skills",
                    str(ROOT / "skills"),
                    "--map",
                    f"~/.claude={ROOT}",
                    "--map",
                    f"~/Context={empty}",
                ]
            )
        self.assertEqual(code, 0, f"kaskáda standardů má nálezy:\n{out}{err}")


if __name__ == "__main__":
    unittest.main()
