"""Testy `.github/semgrep.py` a zámku `.github/semgrep.lock` – připnuté sady pravidel semgrepu.

Režim `args` pouští CI, takže se měří spuštěním proti klonu v tempu, oběma směry:
propustí klon na připnutém commitu se všemi soubory, odmítne jiný commit, chybějící
soubor i rozbitý zámek. Výběr pravidel pro `update` (`plan`) je čistá funkce a měří
se nad slovníky – PyYAML a síť potřebuje jen ruční posun sady.
"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".github" / "semgrep.py"
spec = importlib.util.spec_from_file_location("semgrep_lock", SCRIPT)
semgrep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(semgrep)


def git(cwd, *args):
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=True,
        env={
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@example.com",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@example.com",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "PATH": "/usr/bin:/bin:/opt/homebrew/bin:/usr/local/bin",
        },
    ).stdout.strip()


class OwnLock(unittest.TestCase):
    def test_own_lock_is_readable(self):
        ruleset, commit, configs, _ = semgrep.read_lock(
            semgrep.LOCK.read_text(encoding="utf-8")
        )
        self.assertEqual("p/owasp-top-ten", ruleset)
        self.assertEqual(40, len(commit))
        self.assertTrue(all(c.endswith((".yaml", ".yml")) for c in configs))

    def test_lock_is_written_by_the_script(self):
        """Zámek se needituje ručně: přepis týmž kódem ho nezmění."""
        text = semgrep.LOCK.read_text(encoding="utf-8")
        ruleset, commit, configs, excludes = semgrep.read_lock(text)
        self.assertEqual(text, semgrep.write_lock(ruleset, commit, configs, excludes))


class ReadLock(unittest.TestCase):
    GOOD = (
        "# x\nruleset p/x\ncommit "
        + "a" * 40
        + "\nconfig python/a.yaml\nexclude python.b\n"
    )

    def test_good_lock(self):
        self.assertEqual(
            ("p/x", "a" * 40, ["python/a.yaml"], ["python.b"]),
            semgrep.read_lock(self.GOOD),
        )

    def test_broken_locks_are_rejected(self):
        cases = {
            "bez commitu": self.GOOD.replace("commit " + "a" * 40 + "\n", ""),
            "krátký commit": self.GOOD.replace("a" * 40, "abc"),
            "bez configu": self.GOOD.replace("config python/a.yaml\n", ""),
            "absolutní cesta": self.GOOD.replace("python/a.yaml", "/etc/a.yaml"),
            "cesta ven": self.GOOD.replace("python/a.yaml", "../a.yaml"),
            "mezera v cestě": self.GOOD.replace("python/a.yaml", "python/a b.yaml"),
            "neznámý klíč": self.GOOD + "include x\n",
            # CI commit předává `git fetch` jako argument.
            "přepínač místo commitu": self.GOOD.replace(
                "a" * 40, ("--upload-pack=touch${IFS}pwned;#" + "x" * 40)[:40]
            ),
            "commit velkými písmeny": self.GOOD.replace("a" * 40, "A" * 40),
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                with self.assertRaises(semgrep.LockError):
                    semgrep.read_lock(text)


class Args(unittest.TestCase):
    """`args` proti skutečnému klonu, tou cestou, kterou ho volá CI."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.clone = Path(self.tmp.name) / "rules"
        (self.clone / "python").mkdir(parents=True)
        (self.clone / "python" / "a.yaml").write_text("rules: []\n")
        git(self.clone, "init", "-q")
        git(self.clone, "add", ".")
        git(self.clone, "commit", "-q", "-m", "a")
        self.commit = git(self.clone, "rev-parse", "HEAD")
        self.target = Path(self.tmp.name) / "config"
        self.lock = Path(self.tmp.name) / "semgrep.lock"
        self.real_lock = semgrep.LOCK
        semgrep.LOCK = self.lock

    def tearDown(self):
        semgrep.LOCK = self.real_lock
        self.tmp.cleanup()

    def write(self, commit, config="python/a.yaml"):
        self.lock.write_text(semgrep.write_lock("p/x", commit, [config], ["python.b"]))

    def test_pinned_clone_passes(self):
        self.write(self.commit)
        self.assertEqual(
            ["--config", "python/a/rule.yaml", "--exclude-rule", "python.b"],
            semgrep.args(self.clone, self.target),
        )
        self.assertTrue((self.target / "python" / "a" / "rule.yaml").is_file())

    def test_other_commit_is_rejected(self):
        self.write("b" * 40)
        with self.assertRaises(semgrep.LockError):
            semgrep.args(self.clone, self.target)

    def test_missing_file_is_rejected(self):
        self.write(self.commit, "python/gone.yaml")
        with self.assertRaises(semgrep.LockError):
            semgrep.args(self.clone, self.target)

    def commit_files(self, files):
        """Přidá do klonu soubory (cesta → obsah, nebo `Path` pro symlink)."""
        for name, content in files.items():
            path = self.clone / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, Path):
                path.symlink_to(content)
            else:
                path.write_text(content)
        git(self.clone, "add", ".")
        git(self.clone, "commit", "-q", "-m", "b")
        self.commit = git(self.clone, "rev-parse", "HEAD")

    def test_changed_working_tree_is_rejected(self):
        """Klon na připnutém commitu s podvrženým obsahem pravidel."""
        self.write(self.commit)
        (self.clone / "python" / "a.yaml").write_text("rules: [podvrh]\n")
        with self.assertRaisesRegex(semgrep.LockError, "pracovní strom"):
            semgrep.args(self.clone, self.target)
        self.assertFalse(self.target.exists(), "podvržený obsah se zkopíroval")

    def test_symlinked_rules_are_rejected(self):
        """Symlink souboru i adresáře nad ním – commitnutý i jen v pracovním stromu."""
        outside = Path(self.tmp.name) / "outside.yaml"
        outside.write_text("rules: []\n")
        self.commit_files({"python/b.yaml": outside, "go": Path("python")})
        for config in ("python/b.yaml", "go/a.yaml"):
            with self.subTest(config=config):
                self.write(self.commit, config)
                with self.assertRaisesRegex(semgrep.LockError, "symlink"):
                    semgrep.args(self.clone, self.target)
        self.write(self.commit)
        (self.clone / "python" / "a.yaml").unlink()
        (self.clone / "python" / "a.yaml").symlink_to(outside)
        with self.assertRaises(semgrep.LockError):
            semgrep.args(self.clone, self.target)

    def test_colliding_layouts_are_rejected(self):
        """`a/Foo.yaml` a `a/foo.yml` se rozloží na tutéž cestu a jeden by zmizel."""
        self.commit_files({"python/Foo.yaml": "rules: []\n", "python/foo.yml": "x"})
        self.lock.write_text(
            semgrep.write_lock(
                "p/x", self.commit, ["python/Foo.yaml", "python/foo.yml"], []
            )
        )
        with self.assertRaisesRegex(semgrep.LockError, "tutéž cestu"):
            semgrep.args(self.clone, self.target)

    def test_distinct_layouts_pass(self):
        """Druhý směr: soubory ze dvou adresářů se stejným jménem kolizí nejsou."""
        self.commit_files({"go/a.yaml": "rules: []\n"})
        self.lock.write_text(
            semgrep.write_lock("p/x", self.commit, ["python/a.yaml", "go/a.yaml"], [])
        )
        self.assertEqual(
            ["--config", "go/a/rule.yaml", "--config", "python/a/rule.yaml"],
            semgrep.args(self.clone, self.target),
        )

    def test_cli_errors_without_traceback(self):
        """Chybějící zámek a nezapisovatelný cíl skončí hláškou s kódem."""
        copy = Path(self.tmp.name) / "copy"
        copy.mkdir()
        shutil.copyfile(SCRIPT, copy / "semgrep.py")
        run = lambda *a: subprocess.run(  # noqa: E731
            [sys.executable, str(copy / "semgrep.py"), *a],
            capture_output=True,
            text=True,
            check=False,
        )
        cases = {"chybí zámek": (("commit",), 1)}
        blocker = Path(self.tmp.name) / "file"
        blocker.write_text("")
        for name, (argv, code) in cases.items():
            with self.subTest(case=name):
                done = run(*argv)
                self.assertEqual(code, done.returncode, done.stderr)
                self.assertNotIn("Traceback", done.stderr)
        (copy / "semgrep.lock").write_text(
            semgrep.write_lock("p/x", self.commit, ["python/a.yaml"], [])
        )
        for name, (target, code) in {
            "cíl pod souborem": (blocker / "config", 2),
            "zapisovatelný cíl": (self.target, 0),
        }.items():
            with self.subTest(case=name):
                done = run("args", str(self.clone), str(target))
                self.assertEqual(code, done.returncode, done.stderr)
                self.assertNotIn("Traceback", done.stderr)

    def test_cli_exit_codes(self):
        self.write(self.commit)
        run = lambda *a: subprocess.run(  # noqa: E731
            [sys.executable, str(SCRIPT), *a],
            capture_output=True,
            text=True,
            check=False,
        )
        # CLI čte zámek vedle sebe, tedy skutečný: jiný klon než připnutý odmítne.
        self.assertEqual(1, run("args", str(self.clone), str(self.target)).returncode)
        self.assertEqual(2, run("nic").returncode)
        own = run("commit")
        self.assertEqual(0, own.returncode, own.stderr)
        self.assertEqual(40, len(own.stdout.strip()))


class Plan(unittest.TestCase):
    """Výběr souborů klonu pro pravidla sady z registru."""

    REPO = {
        "python/lang/audit/sub.yaml": [
            {"id": "sub", "pattern": "x"},
            {"id": "extra", "pattern": "y"},
        ],
        "generic/vf/UseSRI.yaml": [{"id": "use-SRI", "pattern": "z"}],
        "go/other.yaml": [{"id": "other", "pattern": "w"}],
    }

    def test_selects_files_and_excludes_extras(self):
        registry = [
            {"id": "python.lang.audit.sub.sub", "pattern": "x", "metadata": {"a": 1}},
            # Registr jméno souboru převádí na malá písmena.
            {"id": "generic.vf.usesri.use-SRI", "pattern": "z"},
        ]
        configs, excludes, problems = semgrep.plan(registry, self.REPO)
        self.assertEqual([], problems)
        self.assertEqual(
            ["generic/vf/UseSRI.yaml", "python/lang/audit/sub.yaml"], configs
        )
        # ID ve tvaru registru – soubor je rozložený do adresáře podle jména.
        self.assertEqual(["python.lang.audit.sub.extra"], excludes)

    def test_missing_and_changed_rules_are_problems(self):
        registry = [
            {"id": "python.lang.audit.sub.sub", "pattern": "JINÝ"},
            {"id": "python.lang.audit.gone.gone", "pattern": "x"},
        ]
        _, _, problems = semgrep.plan(registry, self.REPO)
        self.assertEqual(2, len(problems), problems)


SEMGREP = shutil.which("semgrep")


@unittest.skipUnless(SEMGREP or os.environ.get("CI"), "semgrep není nainstalovaný")
class RegistryIds(unittest.TestCase):
    """Semgrep nad rozloženými pravidly hlásí ID jako registr, takže v projektech
    sedí `# nosemgrep: <id registru>`. Měří se skutečným semgrepem."""

    RULE = (
        "rules:\n- id: no-eval\n  pattern: eval(...)\n  message: eval\n"
        "  languages: [python]\n  severity: ERROR\n"
    )

    def run_semgrep(self, source):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            clone = tmp / "rules"
            (clone / "python" / "lang").mkdir(parents=True)
            (clone / "python" / "lang" / "Eval-Use.yaml").write_text(self.RULE)
            git(clone, "init", "-q")
            git(clone, "add", ".")
            git(clone, "commit", "-q", "-m", "a")
            lock = tmp / "semgrep.lock"
            lock.write_text(
                semgrep.write_lock(
                    "p/x",
                    git(clone, "rev-parse", "HEAD"),
                    ["python/lang/Eval-Use.yaml"],
                    [],
                )
            )
            real, semgrep.LOCK = semgrep.LOCK, lock
            try:
                config = tmp / "config"
                arguments = semgrep.args(clone, config)
            finally:
                semgrep.LOCK = real
            project = tmp / "project"
            project.mkdir()
            (project / "a.py").write_text(source)
            done = subprocess.run(
                [
                    SEMGREP or "semgrep",
                    *arguments,
                    "--metrics=off",
                    "--json",
                    str(project),
                ],
                cwd=config,
                capture_output=True,
                text=True,
                check=False,
            )
            return [r["check_id"] for r in json.loads(done.stdout)["results"]]

    def test_reported_id_is_registry_form(self):
        self.assertEqual(
            ["python.lang.eval-use.no-eval"], self.run_semgrep("eval(input())\n")
        )

    def test_nosemgrep_with_registry_id_applies(self):
        source = "eval(input())  # nosemgrep: python.lang.eval-use.no-eval\n"
        self.assertEqual([], self.run_semgrep(source))


if __name__ == "__main__":
    unittest.main()
