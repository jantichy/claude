"""Testy kontroly tajemství v pushi – `githooks/pre-push` a `githooks/leaks.py`.

Push jde přes skutečný hook (`core.hooksPath`) do lokálního bare remote, takže se
měří cesta, kterou kontrolu potká uživatel, ne volání funkce. Oba směry: co
zastavit má (tajemství v diffu, popisu, tagu i merge, necommitnutá výjimka,
podvržené prostředí, neúplný sken) i co propustit má (čistý push, co remote
už má, výjimka z pushovaného commitu, holý repozitář, mazání větve).
Výčet případů drží `tests/README.md`.

Falešný token se skládá za běhu – jako literál by ho gitleaks hlásil v tomhle
souboru.
"""

import hashlib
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
HOMEBREW_GITLEAKS = any(
    os.access(p, os.X_OK)
    for p in ("/opt/homebrew/bin/gitleaks", "/usr/local/bin/gitleaks")
)
# Allowlist, který pustí všechno v `config.txt` – výjimka v `.gitleaks.toml`.
# Config bez jediného použitelného pravidla – podvržený, kontrolu by vypnul.
NOOP_CONFIG = "[[rules]]\nid = 'none'\nregex = '''Q{40}'''\n"
ALLOW_CONFIG = (
    "[extend]\nuseDefault = true\n[allowlist]\npaths = ['''config\\.txt''']\n"
)


UNREACHABLE_MARK = "Stav cílového remote se zjistit nepodařilo"


def unreachable_queries(git, repo, remote, tmp):
    """Remote `origin`, do kterého push projde, ale `git ls-remote` na něj ne.

    Push jde přes `pushInsteadOf` na skutečný bare repozitář a hook dostane jeho
    adresu. Dotaz v hooku na tutéž adresu přepíše `insteadOf` na neexistující
    cestu – tak se chová remote, který na dotaz neodpoví (výpadek, časový limit).
    Přepsanou push adresu `insteadOf` už znovu nepřepisuje.
    """
    alias = "unreachable:remote"
    git(repo, "remote", "set-url", "origin", alias)
    git(repo, "config", f"url.{remote}.pushInsteadOf", alias)
    git(repo, "config", f"url.{tmp / 'missing.git'}.insteadOf", str(remote))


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

    def push(self, *args, env=None, remote="origin", hooks=HOOKS_DIR):
        return self.git(
            self.repo,
            "-c",
            f"core.hooksPath={hooks}",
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

    def hooks_with_gitleaks_in(self, fixed_dir):
        """Kopie hooků, která gitleaks hledá jen v `fixed_dir` a v PATH.

        Pevná místa Homebrew mají přednost před PATH, takže chybějící nebo
        podvržený gitleaks se jinak než přes kopii hooku nasimulovat nedá.
        """
        hooks = self.tmp / "hooks"
        shutil.copytree(HOOKS_DIR, hooks)
        leaks = hooks / "leaks.py"
        text = leaks.read_text(encoding="utf-8")
        line = next(
            (x for x in text.splitlines() if x.startswith("FIXED_GITLEAKS = ")), None
        )
        self.assertIsNotNone(line, "leaks.py nemá FIXED_GITLEAKS – test nic neměří")
        fixed = f"FIXED_GITLEAKS = ({str(Path(fixed_dir) / 'gitleaks')!r},)"
        leaks.write_text(text.replace(line, fixed), encoding="utf-8")
        return hooks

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

    def test_finding_shows_fingerprint_but_not_secret(self):
        """Hláška radí zapsat otisk – musí ho ukázat; tajemství samo do výstupu nesmí."""
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        done = self.push("main")
        self.assertBlocked(done)
        sha = self.git(self.repo, "rev-parse", "HEAD").stdout.strip()
        self.assertIn(f"Fingerprint: {sha}:config.txt:", done.stderr)
        self.assertNotIn(fake_token(), done.stderr)

    def test_secret_on_new_branch_is_blocked(self):
        self.git(self.repo, "checkout", "-q", "-b", "feature")
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        self.assertBlocked(self.push("feature"))

    def test_secret_already_on_remote_does_not_block_new_work(self):
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "staré tajemství")
        self.git(self.repo, "push", "-q", "origin", "main")
        self.commit({"a.txt": "nová práce\n"}, "čisté")
        self.assertPassed(self.push("main"))

    def fingerprints(self):
        """Otisky nálezů v historii repozitáře – obsah `.gitleaksignore`."""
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
        return "\n".join(prints) + "\n"

    def test_exception_in_gitleaksignore_passes(self):
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "ukázka v článku")
        self.commit({".gitleaksignore": self.fingerprints()}, "výjimka")
        self.assertPassed(self.push("main"))

    def test_allowlist_in_committed_config_passes(self):
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "ukázka v článku")
        self.commit({".gitleaks.toml": ALLOW_CONFIG}, "výjimka")
        self.assertPassed(self.push("main"))

    # --- nový ref: vylučuje se jen to, co má cílový remote ----------------

    def old_secret_and_new_remote(self):
        """Tajemství leží jen ve starém remote; vrátí cestu k novému, prázdnému."""
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "staré tajemství")
        self.git(self.repo, "push", "-q", "origin", "main")
        new = self.tmp / "new.git"
        self.git(self.tmp, "init", "-q", "--bare", "-b", "main", str(new))
        return new

    def test_set_url_to_new_remote_scans_history(self):
        """Sledované větve starého remote netvrdí nic o novém."""
        new = self.old_secret_and_new_remote()
        self.git(self.repo, "remote", "set-url", "origin", str(new))
        self.assertBlocked(self.push("main"))

    def test_pushurl_elsewhere_scans_history(self):
        new = self.old_secret_and_new_remote()
        self.git(self.repo, "config", "remote.origin.pushurl", str(new))
        self.assertBlocked(self.push("main"))

    def test_push_by_path_skips_what_remote_has(self):
        """Push na adresu místo jména nesmí znovu hlásit, co remote už má."""
        self.old_secret_and_new_remote()
        self.git(self.repo, "checkout", "-q", "-b", "feature")
        self.commit({"a.txt": "nová práce\n"}, "čisté")
        self.assertPassed(self.push("feature", remote=str(self.remote)))

    def test_unreachable_remote_scans_history_and_says_why(self):
        """Selže-li `git ls-remote`, kontroluje se celá historie – staré tajemství
        push zastaví a hláška řekne, že příčinou je nezjištěný stav remote."""
        self.old_secret_and_new_remote()
        self.git(self.repo, "checkout", "-q", "-b", "feature")
        self.commit({"a.txt": "nová práce\n"}, "čisté")
        unreachable_queries(self.git, self.repo, self.remote, self.tmp)
        done = self.push("feature")
        self.assertBlocked(done)
        self.assertIn(UNREACHABLE_MARK, done.stderr)

    def test_remote_answer_from_environment_is_ignored(self):
        """Podvržená odpověď remote (`PUSH_REMOTE_CACHE`), že historii už má,
        kontrolu nevypne – adresář zakládá `pre-push` sám."""
        self.git(self.repo, "checkout", "-q", "-b", "feature")
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        head = self.git(self.repo, "rev-parse", "HEAD").stdout.strip()
        fake = self.tmp / "fake-cache"
        fake.mkdir()
        name = hashlib.sha256(str(self.remote).encode()).hexdigest()
        (fake / name).write_text(f"ok\n{head}\n", encoding="utf-8")
        env = {**self.env, "PUSH_REMOTE_CACHE": str(fake)}
        self.assertBlocked(self.push("feature", env=env))

    def test_reachable_remote_finding_has_no_remote_note(self):
        self.git(self.repo, "checkout", "-q", "-b", "feature")
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        done = self.push("feature")
        self.assertBlocked(done)
        self.assertNotIn(UNREACHABLE_MARK, done.stderr)

    # --- výjimky platí z pushovaného commitu, ne z pracovního stromu ------

    def test_uncommitted_gitleaksignore_does_not_pass(self):
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        (self.repo / ".gitleaksignore").write_text(self.fingerprints())
        done = self.push("main")
        self.assertBlocked(done)
        self.assertIn("commitni", done.stderr)

    def test_untracked_config_does_not_pass(self):
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        (self.repo / ".gitleaks.toml").write_text(ALLOW_CONFIG)
        self.assertBlocked(self.push("main"))

    def test_exception_committed_in_pushed_branch_passes(self):
        """Push jiné než vybrané větve čte výjimku z té větve, ne z pracovního stromu."""
        self.git(self.repo, "checkout", "-q", "-b", "feature")
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "ukázka v článku")
        self.commit({".gitleaksignore": self.fingerprints()}, "výjimka")
        self.git(self.repo, "checkout", "-q", "main")
        self.assertPassed(self.push("feature"))

    def test_exception_only_in_checked_out_branch_does_not_pass(self):
        self.git(self.repo, "checkout", "-q", "-b", "feature")
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        prints = self.fingerprints()
        self.git(self.repo, "checkout", "-q", "main")
        self.commit({".gitleaksignore": prints}, "výjimka jinde")
        self.assertBlocked(self.push("feature"))

    # --- holý repozitář ----------------------------------------------------

    def bare_container(self):
        """Kořen kontejneru ve worktree layoutu: holý repozitář s worktree vedle."""
        container = self.tmp / "container" / ".bare"
        self.git(self.tmp, "clone", "-q", "--bare", str(self.remote), str(container))
        self.git(container, "config", "user.email", "t@t")
        self.git(container, "config", "user.name", "t")
        work = self.tmp / "container" / "feature"
        self.git(container, "worktree", "add", "-q", "-b", "feature", str(work))
        return container, work

    def push_from(self, cwd, *args):
        return self.git(
            cwd, "-c", f"core.hooksPath={HOOKS_DIR}", "push", *args, check=False
        )

    def test_clean_push_from_bare_repository_passes(self):
        container, work = self.bare_container()
        (work / "a.txt").write_text("čisté\n")
        self.git(work, "add", "a.txt")
        self.git(work, "commit", "-q", "-m", "čisté")
        self.assertPassed(self.push_from(container, "origin", "feature"))

    def test_secret_pushed_from_bare_repository_is_blocked(self):
        container, work = self.bare_container()
        (work / "config.txt").write_text(f"token = {fake_token()}\n")
        self.git(work, "add", "config.txt")
        self.git(work, "commit", "-q", "-m", "tajemství")
        self.assertBlocked(self.push_from(container, "origin", "feature"))

    def test_branch_deletion_passes(self):
        self.git(self.repo, "push", "-q", "origin", "main:old")
        self.assertPassed(self.push("--delete", "old"))

    def test_missing_gitleaks_blocks(self):
        env = self.fake_bin()
        self.assertFalse(
            any((Path(d) / "gitleaks").exists() for d in ("/usr/bin", "/bin")),
            "gitleaks leží v systémovém PATH – test by nic neměřil",
        )
        hooks = self.hooks_with_gitleaks_in(self.tmp / "nowhere")
        self.commit({"a.txt": "čisté\n"}, "čisté")
        done = self.push("main", env=env, hooks=hooks)
        self.assertBlocked(done)
        self.assertIn("brew install gitleaks", done.stderr)

    # --- tajemství mimo diff: popis commitu, zpráva tagu --------------------

    def test_secret_in_commit_message_is_blocked(self):
        self.commit({"a.txt": "čisté\n"}, f"nastavení, token {fake_token()}")
        done = self.push("main")
        self.assertBlocked(done)
        self.assertIn("popisech commitů", done.stderr)

    def test_secret_in_annotated_tag_message_is_blocked(self):
        """Tag na commitu, který remote už má – nová je jen jeho zpráva."""
        self.git(self.repo, "tag", "-a", "v1", "-m", f"vydání, token {fake_token()}")
        done = self.push("v1")
        self.assertBlocked(done)
        self.assertIn("zprávě tagu", done.stderr)

    def test_clean_annotated_tag_passes(self):
        self.git(self.repo, "tag", "-a", "v1", "-m", "vydání 1")
        self.assertPassed(self.push("v1"))

    # --- merge commit: jen řádky, které přidal sám --------------------------

    def start_merge(self, branch_files):
        """Větev `side` s `branch_files`, souběžná změna v `main` a merge bez commitu."""
        self.git(self.repo, "checkout", "-q", "-b", "side")
        self.commit(branch_files, "větev")
        self.git(self.repo, "checkout", "-q", "main")
        self.commit({"main.txt": "hlavní\n"}, "hlavní")
        self.git(self.repo, "merge", "-q", "--no-ff", "--no-commit", "side")

    def test_secret_added_only_by_merge_is_blocked(self):
        """Zlý merge: soubor, který nemá žádný rodič."""
        self.start_merge({"side.txt": "větev\n"})
        (self.repo / "config.txt").write_text(f"token = {fake_token()}\n")
        self.commit({}, "merge")
        done = self.push("main")
        self.assertBlocked(done)
        self.assertIn("přidal až merge", done.stderr)

    def test_secret_in_conflict_resolution_is_blocked(self):
        """Řádek dopsaný při merge do souboru, který větev mění – soubor je
        v kombinovaném diffu i se řádky převzatými z větve."""
        self.start_merge({"readme.txt": "projekt\nvětev\n"})
        (self.repo / "readme.txt").write_text(
            f"projekt\nvětev\ntoken = {fake_token()}\n"
        )
        self.commit({}, "merge")
        self.assertBlocked(self.push("main"))

    def test_merge_of_branch_with_excepted_secret_passes(self):
        """Tajemství vyjmuté otiskem ve větvi pod merge commitem znovu nevyskočí,
        ani v konfliktu, kde ho kombinovaný diff ukáže vedle řádku z `main`."""
        self.commit({"doc.txt": "začátek\nkonec\n"}, "dokument")
        self.git(self.repo, "checkout", "-q", "-b", "side")
        secret = f"token = {fake_token()}\n"
        self.commit({"doc.txt": f"začátek\n{secret}konec\n"}, "ukázka v článku")
        self.commit({".gitleaksignore": self.fingerprints()}, "výjimka")
        self.git(self.repo, "checkout", "-q", "main")
        self.commit({"doc.txt": "začátek\nhlavní\nkonec\n"}, "hlavní")
        self.git(self.repo, "merge", "-q", "side", check=False)  # konflikt
        self.commit({"doc.txt": f"začátek\nhlavní\n{secret}konec\n"}, "merge")
        diff = self.git(self.repo, "diff-tree", "--cc", "HEAD").stdout
        self.assertIn(
            "\n+ token",
            diff,
            "řádek z větve v kombinovaném diffu není – test nic neměří",
        )
        self.assertPassed(self.push("main"))

    def test_untracked_config_does_not_silence_message_scan(self):
        """`gitleaks stdin` hledá `.gitleaks.toml` v pracovním adresáři."""
        self.commit({"a.txt": "čisté\n"}, f"nastavení, token {fake_token()}")
        (self.repo / ".gitleaks.toml").write_text(NOOP_CONFIG)
        self.assertBlocked(self.push("main"))

    # --- hook nejde vypnout proměnnou prostředí ----------------------------

    @unittest.skipUnless(HOMEBREW_GITLEAKS, "gitleaks neleží na pevném místě Homebrew")
    def test_fake_gitleaks_in_path_is_ignored(self):
        # Podvrh, který počet prošlých commitů trefí – zastavit ho musí pevná cesta.
        env = self.fake_bin("#!/bin/sh\necho 'INF 1 commits scanned.'\nexit 0\n")
        env["PATH"] += os.pathsep + self.env["PATH"]
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        self.assertBlocked(self.push("main", env=env))

    def test_gitleaks_config_from_environment_is_ignored(self):
        noop = NOOP_CONFIG
        (self.tmp / "noop.toml").write_text(noop)
        env = {
            **self.env,
            "GITLEAKS_CONFIG": str(self.tmp / "noop.toml"),
            "GITLEAKS_CONFIG_TOML": noop,
        }
        self.commit({"config.txt": f"token = {fake_token()}\n"}, "tajemství")
        self.assertBlocked(self.push("main", env=env))

    @unittest.skipUnless(HOMEBREW_GITLEAKS, "gitleaks neleží na pevném místě Homebrew")
    def test_launchd_path_finds_homebrew_gitleaks(self):
        """GUI klient spuštěný z launchd má PATH bez Homebrew."""
        env = {**self.env, "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"}
        self.commit({"a.txt": "čisté\n"}, "čisté")
        self.assertPassed(self.push("main", env=env))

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
        hooks = self.hooks_with_gitleaks_in(self.tmp / "bin")
        self.commit({"a.txt": "čisté\n"}, "čisté")
        done = self.push("main", env=env, hooks=hooks)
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
