"""Testy kontroly tajemství v pushi – `githooks/pre-push` a `githooks/leaks.py`.

Push jde přes skutečný hook (`core.hooksPath`) do lokálního bare remote, takže se
měří cesta, kterou kontrolu potká uživatel, ne volání funkce. Oba směry: zastaví
push s tajemstvím, propustí čistý push, tajemství, které na remote už leží,
výjimku z `.gitleaksignore` i mazání větve. Bez gitleaks push zastaví.

Falešný token se skládá za běhu – jako literál by ho gitleaks hlásil v tomhle
souboru.
"""

import json
import os
import random
import shutil
import string
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOKS_DIR = ROOT / "githooks"
BLOCKED_MARK = "push zastaven – gitleaks"
GITLEAKS = shutil.which("gitleaks")


def fake_token():
    rng = random.Random(7)
    return (
        "gh"
        + "p_"
        + "".join(rng.choice(string.ascii_letters + string.digits) for _ in range(36))
    )


@unittest.skipUnless(GITLEAKS or os.environ.get("CI"), "gitleaks není nainstalovaný")
class LeaksOnPush(unittest.TestCase):
    def setUp(self):
        if not GITLEAKS:
            raise AssertionError("v CI chybí gitleaks – doplň ho do `install`")
        self.tmp = Path(tempfile.mkdtemp(prefix="leaks-test-"))
        home = self.tmp / "home"
        home.mkdir()
        (self.tmp / "gitconfig").write_text("")
        self.env = {
            k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "CLIENT"))
        }
        self.env.update(
            HOME=str(home),
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=str(self.tmp / "gitconfig"),
            GIT_TERMINAL_PROMPT="0",
        )
        self.remote = self.tmp / "remote.git"
        self.git(self.tmp, "init", "-q", "--bare", "-b", "main", str(self.remote))
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.git(self.repo, "init", "-q", "-b", "main", ".")
        self.git(self.repo, "config", "user.email", "t@t")
        self.git(self.repo, "config", "user.name", "t")
        self.git(self.repo, "remote", "add", "origin", str(self.remote))
        self.commit({"readme.txt": "projekt\n"}, "init")
        self.git(self.repo, "push", "-q", "origin", "main")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def git(self, cwd, *args, check=True, env=None):
        done = subprocess.run(
            ["git", "-C", str(cwd), *args],
            capture_output=True,
            text=True,
            env=env or self.env,
            check=False,
        )
        if check and done.returncode:
            raise AssertionError(f"git {args}: {done.stderr}")
        return done

    def commit(self, files, message):
        for name, text in files.items():
            (self.repo / name).write_text(text, encoding="utf-8")
        self.git(self.repo, "add", "-A")
        self.git(self.repo, "commit", "-q", "-m", message)

    def push(self, *args, env=None):
        return self.git(
            self.repo,
            "-c",
            f"core.hooksPath={HOOKS_DIR}",
            "push",
            "origin",
            *args,
            check=False,
            env=env,
        )

    def assertBlocked(self, done):
        self.assertNotEqual(
            0, done.returncode, f"push s tajemstvím prošel: {done.stderr}"
        )
        self.assertIn(
            BLOCKED_MARK, done.stderr, f"zastavilo ho něco jiného: {done.stderr}"
        )

    def assertPassed(self, done):
        self.assertEqual(0, done.returncode, done.stderr)

    def test_clean_push_passes(self):
        self.commit({"a.txt": "nic tajného\n"}, "čisté")
        self.assertPassed(self.push("main"))

    def test_secret_is_blocked(self):
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        self.assertBlocked(self.push("main"))

    def test_secret_on_new_branch_is_blocked(self):
        self.git(self.repo, "checkout", "-q", "-b", "feature")
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        self.assertBlocked(self.push("feature"))

    def test_secret_already_on_remote_does_not_block_new_work(self):
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "staré tajemství")
        self.git(self.repo, "push", "-q", "origin", "main")
        self.commit({"a.txt": "nová práce\n"}, "čisté")
        self.assertPassed(self.push("main"))

    def test_exception_in_gitleaksignore_passes(self):
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "ukázka v článku")
        report = self.tmp / "report.json"
        subprocess.run(
            [
                GITLEAKS,
                "git",
                "--no-banner",
                "--report-format",
                "json",
                "--report-path",
                str(report),
                str(self.repo),
            ],
            capture_output=True,
            check=False,
            env=self.env,
        )
        prints = [f["Fingerprint"] for f in json.loads(report.read_text())]
        self.assertTrue(prints, "gitleaks token nenašel – test by nic neměřil")
        self.commit({".gitleaksignore": "\n".join(prints) + "\n"}, "výjimka")
        self.assertPassed(self.push("main"))

    def test_branch_deletion_passes(self):
        self.git(self.repo, "push", "-q", "origin", "main:old")
        self.assertPassed(self.push("--delete", "old"))

    def test_missing_gitleaks_blocks(self):
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        for tool in ("git", "python3"):
            (bin_dir / tool).symlink_to(shutil.which(tool))
        path = [str(bin_dir), "/usr/bin", "/bin"]
        self.assertFalse(
            any((Path(d) / "gitleaks").exists() for d in path[1:]),
            "gitleaks leží v systémovém PATH – test by nic neměřil",
        )
        env = {**self.env, "PATH": os.pathsep.join(path)}
        self.commit({"a.txt": "čisté\n"}, "čisté")
        done = self.push("main", env=env)
        self.assertBlocked(done)
        self.assertIn("brew install gitleaks", done.stderr)


if __name__ == "__main__":
    unittest.main()
