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

    def push(self, *args, env=None, remote="origin"):
        return self.git(
            self.repo,
            "-c",
            f"core.hooksPath={HOOKS_DIR}",
            "push",
            remote,
            *args,
            check=False,
            env=env,
        )

    def fake_bin(self, gitleaks=None):
        """PATH jen se systémem, `git`, `python3` a případně podvrženým gitleaks."""
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        for tool in ("git", "python3"):
            (bin_dir / tool).symlink_to(shutil.which(tool))
        if gitleaks is not None:
            (bin_dir / "gitleaks").write_text(gitleaks)
            (bin_dir / "gitleaks").chmod(0o755)
        path = [str(bin_dir), "/usr/bin", "/bin"]
        return {**self.env, "PATH": os.pathsep.join(path)}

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
        env = self.fake_bin()
        self.assertFalse(
            any((Path(d) / "gitleaks").exists() for d in ("/usr/bin", "/bin")),
            "gitleaks leží v systémovém PATH – test by nic neměřil",
        )
        self.commit({"a.txt": "čisté\n"}, "čisté")
        done = self.push("main", env=env)
        self.assertBlocked(done)
        self.assertIn("brew install gitleaks", done.stderr)

    # --- kontrola, která neproběhla celá, push zastaví --------------------

    def test_broken_remote_tracking_ref_still_scans(self):
        """Rozbitý ref pod `refs/remotes/` shodil git uvnitř gitleaks a ten skončil 0."""
        self.git(self.repo, "checkout", "-q", "-b", "feature")
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        (self.repo / ".git/refs/remotes/origin/broken").write_text("garbage\n")
        self.assertBlocked(self.push("feature"))

    def test_broken_remote_tracking_ref_clean_push_passes(self):
        self.git(self.repo, "checkout", "-q", "-b", "feature")
        self.commit({"a.txt": "čisté\n"}, "čisté")
        (self.repo / ".git/refs/remotes/origin/broken").write_text("garbage\n")
        self.assertPassed(self.push("feature"))

    def test_remote_path_with_space_is_scanned(self):
        """Gitleaks dělí `--log-opts` podle mezer; `--remotes=<cesta s mezerou>` rozbil."""
        spaced = self.tmp / "x y" / "remote.git"
        spaced.parent.mkdir()
        self.git(self.tmp, "init", "-q", "--bare", "-b", "main", str(spaced))
        self.git(self.repo, "checkout", "-q", "-b", "feature")
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        self.assertBlocked(self.push("feature", remote=str(spaced)))

    def test_blob_on_ref_blocks(self):
        loose = self.tmp / "blob.txt"
        loose.write_text(f"token = {fake_token()}\n")
        blob = self.git(self.repo, "hash-object", "-w", str(loose)).stdout.strip()
        done = self.push(f"{blob}:refs/tags/blob")
        self.assertBlocked(done)
        self.assertIn("blob", done.stderr)

    def test_incomplete_scan_blocks(self):
        """Gitleaks, který skončí 0, ale commity neprošel, se za prošlou kontrolu nevydává."""
        env = self.fake_bin("#!/bin/sh\necho 'INF 0 commits scanned.'\nexit 0\n")
        self.commit({"a.txt": "čisté\n"}, "čisté")
        done = self.push("main", env=env)
        self.assertBlocked(done)
        self.assertIn("0 z 1", done.stderr)

    def test_commits_without_readable_text_pass(self):
        """Merge, prázdný commit, binární, smazaný, prázdný či jen přejmenovaný soubor
        gitleaks nepočítá; počet prošlých commitů s nimi musí sedět, jinak falešný poplach."""
        self.git(self.repo, "checkout", "-q", "-b", "side")
        self.commit({"side.txt": "větev\n"}, "větev")
        self.git(self.repo, "checkout", "-q", "main")
        (self.repo / "bin.dat").write_bytes(b"x\x00y")
        self.commit({}, "binární")
        self.git(self.repo, "mv", "readme.txt", "README.txt")
        self.commit({}, "přejmenování")
        self.git(self.repo, "rm", "-q", "bin.dat")
        self.commit({}, "smazání")
        self.commit({"empty.txt": ""}, "prázdný soubor")
        self.git(self.repo, "commit", "-q", "--allow-empty", "-m", "prázdný commit")
        self.git(self.repo, "merge", "-q", "--no-ff", "-m", "merge", "side")
        self.assertPassed(self.push("main"))


if __name__ == "__main__":
    unittest.main()
