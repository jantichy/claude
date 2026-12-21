"""Regresní testy kontroly jmen klientů v pushi – `githooks/pre-push` a `githooks/clients.py`.

Vrstva stojí na hranici, přes kterou nejde vzít nic zpátky: co jednou odejde
do veřejného repozitáře, zůstane ve forcích i v záznamu událostí GitHubu.
Nebezpečné směry jsou proto dva a testují se oba. Propuštěné jméno je únik,
kvůli kterému vrstva vznikla. Zastavený čistý push znamená, že si ho člověk
při první kolizi obejde `--no-verify`, a pak vrstva nehlídá nic.

End-to-end testy jedou přes skutečný `git push` do dočasného bare repozitáře
s `core.hooksPath` na `githooks/`, tedy přes sh obal, delegaci i Python.
Zdroje jmen míří vždy do dočasných adresářů (`CLIENTS_DIR`, `ORGANIZATIONS_DIR`,
`CLIENT_NAMES_FILE`), globální konfigurace gitu je odstřižená a kontrola je
vynucená `CLIENT_CHECK_FORCE=1`, protože remote není na GitHubu. Síť se
nepoužívá nikde – `visibility` dostává podvržené `urlopen`.

**Všechna jména jsou vymyšlená** (`Acmecorp`, `Globex`, `acme-labs`, `Initech`,
`Umbra`, `Fabrik`, `Žabokor`). Repozitář je veřejný a skutečné jméno klienta
v testu by byl přesně ten únik, kterému vrstva brání.

Spouští se: python3 tests/run.py
"""

import http.client
import importlib.util
import io
import os
import shutil
import subprocess
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from test_leaks import UNREACHABLE_MARK, unreachable_queries

ROOT = Path(__file__).resolve().parent.parent
HOOKS_DIR = ROOT / "githooks"
CLIENTS = ROOT / "githooks" / "clients.py"

spec = importlib.util.spec_from_file_location("clients", CLIENTS)
clients = importlib.util.module_from_spec(spec)
spec.loader.exec_module(clients)

BLOCKED_MARK = "Push zastaven"

# Soukromý seznam pro všechny end-to-end testy: přidané jméno, přesné jméno,
# výjimka a vyřazená položka.
NAMES_FILE = """\
# soukromý seznam jmen – jen vymyšlená
initech
=Fabrik
!umbrella
-access
"""


class PushFixture(unittest.TestCase):
    """Pracovní repozitář s remote `origin` (bare) a izolovaným prostředím."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="clients-test-"))
        home = self.tmp / "home"
        home.mkdir()
        (self.tmp / "gitconfig").write_text("")
        self.clients_dir = self.tmp / "Clients"
        self.orgs_dir = self.tmp / "Organizations"
        self.names_file = self.tmp / "names.txt"
        for name in ("Acmecorp", "acme-labs", "Umbra", "Žabokor"):
            (self.clients_dir / name).mkdir(parents=True)
        self.orgs_dir.mkdir()
        (self.orgs_dir / "Globex.md").write_text("profil\n")
        (self.orgs_dir / "access.md").write_text("přístupy\n")
        self.names_file.write_text(NAMES_FILE, encoding="utf-8")

        self.env = {
            k: v
            for k, v in os.environ.items()
            if not k.startswith(("GIT_", "CLIENT")) and k != "ORGANIZATIONS_DIR"
        }
        self.env.update(
            HOME=str(home),
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=str(self.tmp / "gitconfig"),
            GIT_TERMINAL_PROMPT="0",
            CLIENTS_DIR=str(self.clients_dir),
            ORGANIZATIONS_DIR=str(self.orgs_dir),
            CLIENT_NAMES_FILE=str(self.names_file),
            CLIENT_CHECK_FORCE="1",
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
        self.plain_push("main")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # --- pomocné -----------------------------------------------------------

    def git(self, cwd, *args, check=True):
        done = subprocess.run(
            ["git", "-C", str(cwd), *args],
            capture_output=True,
            text=True,
            check=False,
            env=self.env,
        )
        if check and done.returncode != 0:
            self.fail(f"git {' '.join(args)} selhal: {done.stderr}")
        return done

    def commit(self, files, message="změna", cwd=None):
        """Zapíše soubory (text nebo bytes; None smaže) a commitne je."""
        cwd = cwd or self.repo
        for name, content in files.items():
            path = cwd / name
            if content is None:
                path.unlink()
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                path.write_bytes(content)
            else:
                path.write_text(content, encoding="utf-8")
        self.git(cwd, "add", "-A")
        self.git(cwd, "commit", "-q", "--allow-empty", "-m", message)
        return self.head(cwd)

    def head(self, cwd=None):
        return self.git(cwd or self.repo, "rev-parse", "HEAD").stdout.strip()

    def undo(self):
        self.git(self.repo, "reset", "-q", "--hard", "HEAD~1")

    def plain_push(self, *args, remote="origin"):
        """Push bez hooků – příprava stavu, který už na remote je."""
        self.git(self.repo, "push", "-q", remote, *args)

    def push(self, *args, cwd=None, remote="origin"):
        """Push přes skutečný `githooks/pre-push`."""
        return self.git(
            cwd or self.repo,
            "-c",
            f"core.hooksPath={HOOKS_DIR}",
            "push",
            remote,
            *args,
            check=False,
        )

    def remote_sha(self, ref):
        done = self.git(
            self.tmp,
            "--git-dir",
            str(self.remote),
            "rev-parse",
            "--verify",
            "-q",
            ref,
            check=False,
        )
        return done.stdout.strip() or None

    def assertBlocked(self, done, hit=None):
        self.assertNotEqual(
            0, done.returncode, f"push se jménem klienta prošel: {done.stderr}"
        )
        self.assertIn(
            BLOCKED_MARK, done.stderr, f"zastavilo ho něco jiného: {done.stderr}"
        )
        if hit:
            self.assertIn(hit, done.stderr, "nález nejmenuje, co našel")

    def assertPassed(self, done):
        self.assertEqual(
            0, done.returncode, f"falešný poplach nad čistým pushem: {done.stderr}"
        )
        self.assertNotIn(BLOCKED_MARK, done.stderr)

    def assertBlockedLine(self, line, hit):
        """Přidaný řádek s `line` push zastaví a remote se nezmění."""
        before = self.remote_sha("main")
        self.commit({"notes.md": line + "\n"})
        self.assertBlocked(self.push("main"), hit)
        self.assertEqual(before, self.remote_sha("main"), "remote se změnil")
        self.undo()


class MustBlock(PushFixture):
    """Co push zastavit musí."""

    def test_name_in_added_line(self):
        self.assertBlockedLine("Schůzka s Acmecorp ve středu", "Acmecorp")

    def test_declined_form(self):
        self.assertBlockedLine("Domluveno s Acmecorpem", "Acmecorpem")

    def test_other_letter_case(self):
        for line, hit in (("ACMECORP", "ACMECORP"), ("acmecorp", "acmecorp")):
            with self.subTest(line=line):
                self.assertBlockedLine(line, hit)

    def test_name_from_organizations_profile(self):
        self.assertBlockedLine("Podklady od Globexu", "Globexu")

    def test_name_in_commit_message(self):
        self.commit({"notes.md": "čistý obsah\n"}, "Úprava pro Acmecorp")
        self.assertBlocked(self.push("main"), "popis commitu")

    def test_name_in_path_of_new_file(self):
        self.commit({"docs/acmecorp/plan.md": "čistý obsah\n"})
        self.assertBlocked(self.push("main"), "cesta souboru")

    def test_name_in_middle_of_range(self):
        """Hledá se v celém odcházejícím rozsahu, ne jen ve vrcholu."""
        leaking = self.commit({"a.md": "Acmecorp\n"})
        self.commit({"b.md": "čisté\n"})
        self.commit({"c.md": "taky čisté\n"})
        done = self.push("main")
        self.assertBlocked(done, "Acmecorp")
        short = self.git(self.repo, "rev-parse", "--short", leaking).stdout.strip()
        self.assertIn(short, done.stderr, "nález neukazuje na commit, který jméno nese")

    def test_new_branch(self):
        self.git(self.repo, "checkout", "-q", "-b", "feat/x")
        self.commit({"a.md": "pro Initech\n"})
        self.assertBlocked(self.push("feat/x"), "Initech")
        self.assertIsNone(self.remote_sha("feat/x"))

    def test_force_push_of_rewritten_history(self):
        self.commit({"a.md": "čisté\n"})
        self.plain_push("main")
        self.git(self.repo, "commit", "-q", "--amend", "-m", "oprava pro Acmecorp")
        self.assertBlocked(self.push("--force", "main"), "Acmecorp")

    def test_tag_push(self):
        self.commit({"a.md": "Globex\n"})
        self.git(self.repo, "tag", "v1.0")
        self.assertBlocked(self.push("v1.0"), "Globex")
        self.assertIsNone(self.remote_sha("refs/tags/v1.0"))

    def test_slug_with_space_or_without_hyphen(self):
        for line, hit in (
            ("Acme Labs", "Acme Labs"),
            ("acme-labs", "acme-labs"),
            ("AcmeLabs", "AcmeLabs"),
        ):
            with self.subTest(line=line):
                self.assertBlockedLine(line, hit)

    def test_exact_entry_in_its_letter_case(self):
        self.assertBlockedLine("Smlouva s Fabrik", "Fabrik")

    def test_name_only_in_private_list(self):
        self.assertBlockedLine("initech", "initech")

    def test_one_dirty_ref_among_clean_ones(self):
        """Push víc refů naráz: stačí jeden se jménem."""
        self.git(self.repo, "checkout", "-q", "-b", "clean")
        self.commit({"a.md": "čisté\n"})
        self.git(self.repo, "checkout", "-q", "main")
        self.commit({"b.md": "Umbra\n"})
        self.assertBlocked(self.push("clean", "main"), "Umbra")

    def test_unreachable_remote_scans_history_and_says_why(self):
        """Selže-li `git ls-remote`, kontroluje se celá historie – jméno, které
        remote už má, push zastaví a hláška řekne, že příčinou je nezjištěný stav remote."""
        self.commit({"notes.md": "Acmecorp\n"}, "Acmecorp")
        self.plain_push("main")
        self.git(self.repo, "checkout", "-q", "-b", "feat/u")
        self.commit({"a.md": "čisté\n"})
        unreachable_queries(self.git, self.repo, self.remote, self.tmp)
        done = self.push("feat/u")
        self.assertBlocked(done, "Acmecorp")
        self.assertIn(UNREACHABLE_MARK, done.stderr)

    def test_reachable_remote_finding_has_no_remote_note(self):
        self.git(self.repo, "checkout", "-q", "-b", "feat/r")
        self.commit({"a.md": "Acmecorp\n"})
        done = self.push("feat/r")
        self.assertBlocked(done, "Acmecorp")
        self.assertNotIn(UNREACHABLE_MARK, done.stderr)


class MustPass(PushFixture):
    """Co push propustit musí."""

    def assertPassedLine(self, line):
        self.commit({"notes.md": line + "\n"})
        done = self.push("main")
        self.assertPassed(done)
        self.assertEqual(self.head(), self.remote_sha("main"), "push nedoběhl")

    def test_commit_without_names(self):
        self.assertPassedLine("Úprava dokumentace a oprava překlepu")

    def test_exception_word(self):
        """`!umbrella`: výjimka platí, i když slovo jméno `Umbra` obsahuje."""
        self.assertPassedLine("Vezmi si umbrella, prší")

    def test_exact_entry_in_lowercase(self):
        """`=Fabrik` je zároveň běžné slovo – v malých písmenech se nehlásí."""
        self.assertPassedLine("fabrik = make_fabrik()")

    def test_dropped_entry(self):
        """`-access` vyřadí profil `access.md`, který jménem klienta není."""
        self.assertPassedLine("Kontrola access logu")

    def test_word_containing_name_not_at_start(self):
        """Jméno se hledá na začátku slova; `megaacmecorp` je jiné slovo."""
        self.assertPassedLine("megaacmecorp")

    def test_commit_only_removing_name(self):
        self.commit({"notes.md": "Acmecorp\nzbytek\n", "acmecorp.md": "x\n"})
        self.plain_push("main")
        self.commit({"notes.md": "zbytek\n", "acmecorp.md": None}, "úklid")
        self.assertPassed(self.push("main"))

    def test_one_remote_query_per_push(self):
        """Na stav cílového remote se ptá jen jednou za push, i když ho potřebuje
        kontrola tajemství i jmen – odpověď si předávají (`githooks/remote.py`)."""
        self.git(self.repo, "checkout", "-q", "-b", "feat/q")
        self.commit({"a.md": "čisté\n"})
        trace = self.tmp / "trace.log"
        self.env["GIT_TRACE"] = str(trace)
        try:
            self.assertPassed(self.push("feat/q"))
        finally:
            del self.env["GIT_TRACE"]
        queries = [
            line
            for line in trace.read_text(encoding="utf-8").splitlines()
            # `--get-url` volá gitleaks a ke spojení nevede, počítají se dotazy hooku.
            if "built-in: git ls-remote -- " in line
        ]
        self.assertEqual(1, len(queries), "\n".join(queries))

    def test_name_already_on_remote(self):
        self.commit({"notes.md": "Acmecorp\n"}, "Acmecorp")
        self.plain_push("main")
        self.assertPassedLine("další čistý řádek")

    def test_new_branch_pushed_by_path_skips_what_remote_has(self):
        """Push na adresu místo jména nemá sledované větve; co remote má, se
        přesto nehlásí – ptá se remote samotného."""
        self.commit({"notes.md": "Acmecorp\n"}, "Acmecorp")
        self.plain_push("main")
        self.git(self.repo, "checkout", "-q", "-b", "feat/p")
        self.commit({"a.md": "čisté\n"})
        self.assertPassed(self.push("feat/p", remote=str(self.remote)))

    def test_delete_remote_branch(self):
        self.git(self.repo, "checkout", "-q", "-b", "feat/old")
        self.commit({"a.md": "Acmecorp\n"}, "Acmecorp")
        self.plain_push("feat/old")
        self.git(self.repo, "checkout", "-q", "main")
        self.git(self.repo, "branch", "-q", "-D", "feat/old")
        self.assertPassed(self.push("--delete", "feat/old"))
        self.assertIsNone(self.remote_sha("feat/old"))

    def test_remote_outside_github_without_force(self):
        """Bez `CLIENT_CHECK_FORCE` se nad remote mimo GitHub kontrola nespustí."""
        del self.env["CLIENT_CHECK_FORCE"]
        self.assertPassedLine("Acmecorp")

    def test_all_name_sources_missing(self):
        missing = self.tmp / "nic"
        self.env.update(
            CLIENTS_DIR=str(missing / "Clients"),
            ORGANIZATIONS_DIR=str(missing / "Organizations"),
            CLIENT_NAMES_FILE=str(missing / "names.txt"),
        )
        self.assertPassedLine("Acmecorp")


class KnownGaps(PushFixture):
    """Obchvaty, které vrstva propouští nebo kterými padá – testy ukazují chybu.

    Každý test popisuje skutečný únik nebo falešný poplach a padá, dokud se
    `githooks/clients.py` neopraví.
    """

    def test_name_in_path_of_empty_new_file(self):
        """Prázdný nový soubor nemá v diffu řádek `+++`, jen `diff --git`."""
        self.commit({"acmecorp.md": ""})
        self.assertBlocked(self.push("main"), "acmecorp")

    def test_name_in_path_of_binary_file(self):
        """Binární soubor má místo `+++` řádek `Binary files … differ`."""
        self.commit({"acmecorp.png": b"\x89PNG\x00\x01\x02"})
        self.assertBlocked(self.push("main"), "acmecorp")

    def test_name_in_path_of_pure_rename(self):
        """Přejmenování beze změny obsahu má jen `rename to`, žádné `+++`."""
        self.commit({"notes.md": "čistý obsah dost dlouhý na detekci\n"})
        self.plain_push("main")
        self.git(self.repo, "mv", "notes.md", "acmecorp.md")
        self.git(self.repo, "commit", "-q", "-m", "přesun")
        self.assertBlocked(self.push("main"), "acmecorp")

    def test_name_with_diacritics_in_path(self):
        """`core.quotePath` zapíše `ž` v cestě jako `\\305\\276`."""
        self.commit({"žabokor.md": "čistý obsah\n"})
        self.assertBlocked(self.push("main"), "abokor")

    def test_name_added_only_in_merge_resolution(self):
        """`git log -p` u merge commitu diff neukazuje (zlý merge)."""
        self.git(self.repo, "checkout", "-q", "-b", "feat/m")
        self.commit({"a.md": "větev\n"})
        self.git(self.repo, "checkout", "-q", "main")
        self.commit({"b.md": "hlavní\n"})
        self.plain_push("main")
        self.plain_push("feat/m")
        self.git(self.repo, "merge", "-q", "--no-ff", "--no-commit", "feat/m")
        (self.repo / "b.md").write_text("hlavní\nAcmecorp\n", encoding="utf-8")
        self.git(self.repo, "add", "b.md")
        self.git(self.repo, "commit", "-q", "-m", "merge")
        self.assertBlocked(self.push("main"), "Acmecorp")

    def test_commits_known_from_other_remote(self):
        """`--not --remotes` vyloučí i commity, které jsou jen na jiném
        (soukromém) remote – do veřejného `origin` pak odejdou bez kontroly."""
        backup = self.tmp / "backup.git"
        self.git(self.tmp, "init", "-q", "--bare", "-b", "main", str(backup))
        self.git(self.repo, "remote", "add", "backup", str(backup))
        self.git(self.repo, "checkout", "-q", "-b", "feat/b")
        self.commit({"a.md": "Acmecorp\n"})
        self.plain_push("feat/b", remote="backup")
        self.assertBlocked(self.push("feat/b"), "Acmecorp")

    def test_set_url_to_new_remote(self):
        """Sledované větve starého (soukromého) remote po `set-url` netvrdí nic
        o novém – historie se jménem by do něj odešla bez kontroly."""
        self.commit({"a.md": "Acmecorp\n"})
        self.plain_push("main")
        public = self.tmp / "public.git"
        self.git(self.tmp, "init", "-q", "--bare", "-b", "main", str(public))
        self.git(self.repo, "remote", "set-url", "origin", str(public))
        self.assertBlocked(self.push("main"), "Acmecorp")

    def test_annotated_tag_message(self):
        """Zpráva anotovaného tagu je na GitHubu veřejná stejně jako popis commitu."""
        self.git(self.repo, "tag", "-a", "v2.0", "-m", "Vydání pro Acmecorp")
        self.assertBlocked(self.push("v2.0"), "Acmecorp")

    def test_name_in_branch_name(self):
        """Jméno větve je na GitHubu vidět, i když commity jsou čisté."""
        self.git(self.repo, "checkout", "-q", "-b", "acmecorp-fix")
        self.commit({"a.md": "čisté\n"})
        self.assertBlocked(self.push("acmecorp-fix"), "acmecorp")

    def test_name_followed_by_underscore(self):
        """`_` je pro regex písmeno, takže `ACMECORP_API_KEY` jméno nenese."""
        self.assertBlockedLine("ACMECORP_API_KEY = 'x'", "ACMECORP")

    def test_non_utf8_content_does_not_crash(self):
        """Textový soubor v cp1250 nebo latin-1 shodí dekódování výstupu gitu
        a push bez jediného jména se zastaví tracebackem."""
        self.commit({"data.csv": b"jm\xe9no;cena\nk\xe1va;45\n"})
        self.assertPassed(self.push("main"))


class Delegation(PushFixture):
    """Globální `core.hooksPath` vypne `.git/hooks`; obal musí lokální hook zavolat."""

    def local_hook(self, body):
        path = self.repo / ".git" / "hooks" / "pre-push"
        path.parent.mkdir(exist_ok=True)
        path.write_text(body)
        path.chmod(0o755)

    def test_local_hook_gets_stdin(self):
        trace = self.tmp / "trace"
        self.local_hook(f"#!/bin/sh\ncat > {trace}\nexit 0\n")
        self.commit({"a.md": "čisté\n"})
        self.assertPassed(self.push("main"))
        self.assertTrue(trace.exists(), "lokální hook se nespustil")
        self.assertIn(
            f"refs/heads/main {self.head()} refs/heads/main",
            trace.read_text(),
            "lokální hook nedostal seznam refů",
        )

    def test_local_hook_failure_stops_push(self):
        self.local_hook("#!/bin/sh\necho lokalni namitka >&2\nexit 3\n")
        self.commit({"a.md": "čisté\n"})
        done = self.push("main")
        self.assertNotEqual(
            0, done.returncode, "neúspěch lokálního hooku push nezastavil"
        )
        self.assertIn("lokalni namitka", done.stderr)
        self.assertNotEqual(self.head(), self.remote_sha("main"))

    def test_local_hook_does_not_override_check(self):
        """Lokální hook smí přidat vlastní pravidlo, ne zrušit tohle."""
        self.local_hook("#!/bin/sh\nexit 0\n")
        self.assertBlockedLine("Acmecorp", "Acmecorp")

    def test_delegation_works_in_worktree(self):
        """Ve worktree leží lokální hooky ve společném git adresáři."""
        trace = self.tmp / "trace-worktree"
        self.local_hook(f"#!/bin/sh\ncat > {trace}\nexit 0\n")
        wt = self.tmp / "wt"
        self.git(self.repo, "worktree", "add", "-q", str(wt), "-b", "feat/wt")
        self.commit({"a.md": "čisté\n"}, cwd=wt)
        self.assertPassed(self.push("feat/wt", cwd=wt))
        self.assertTrue(trace.exists(), "ve worktree se lokální hook nezavolal")
        self.assertIn("refs/heads/feat/wt", trace.read_text())

    def test_check_runs_in_worktree(self):
        wt = self.tmp / "wt"
        self.git(self.repo, "worktree", "add", "-q", str(wt), "-b", "feat/wt")
        self.commit({"a.md": "Acmecorp\n"}, cwd=wt)
        self.assertBlocked(self.push("feat/wt", cwd=wt), "Acmecorp")


class GithubRepo(unittest.TestCase):
    def test_github_urls(self):
        for url in (
            "git@github.com:owner/repo.git",
            "git@github.com:owner/repo",
            "https://github.com/owner/repo.git",
            "https://github.com/owner/repo",
            "https://github.com/owner/repo.git/",
            "ssh://git@github.com/owner/repo.git",
            "ssh://git@github.com/owner/repo",
        ):
            with self.subTest(url=url):
                self.assertEqual(("owner", "repo"), clients.github_repo(url))

    def test_other_hosts(self):
        for url in (
            "git@gitlab.com:owner/repo.git",
            "https://gitlab.com/owner/repo.git",
            "/tmp/remote.git",
            "",
            None,
        ):
            with self.subTest(url=url):
                self.assertIsNone(clients.github_repo(url))

    def test_github_url_variants(self):
        """GitHub přes SSH na portu 443 (doporučený obchvat firewallu) a host
        ve velkých písmenech jsou pořád GitHub; `None` znamená žádnou kontrolu."""
        for url in (
            "ssh://git@ssh.github.com:443/owner/repo.git",
            "ssh://git@github.com:22/owner/repo.git",
            "https://GitHub.com/owner/repo.git",
        ):
            with self.subTest(url=url):
                self.assertEqual(("owner", "repo"), clients.github_repo(url))


def http_error(code):
    return urllib.error.HTTPError("https://github.com/x", code, "x", {}, io.BytesIO())


class Visibility(unittest.TestCase):
    def visibility_with(self, **urlopen):
        with mock.patch.object(clients.urllib.request, "urlopen", **urlopen) as m:
            result = clients.visibility("owner", "repo")
        return result, m

    def test_200_is_public(self):
        response = mock.MagicMock(status=200)
        response.__enter__.return_value = response
        result, m = self.visibility_with(return_value=response)
        self.assertEqual("public", result)
        url = m.call_args.args[0]
        self.assertEqual(
            "https://github.com/owner/repo.git/info/refs?service=git-upload-pack", url
        )

    def test_auth_errors_are_private(self):
        for code in (401, 403, 404):
            with self.subTest(code=code):
                result, _ = self.visibility_with(side_effect=http_error(code))
                self.assertEqual("private", result)

    def test_server_error_is_unknown(self):
        result, _ = self.visibility_with(side_effect=http_error(500))
        self.assertEqual("unknown", result)

    def test_network_errors_are_unknown(self):
        for error in (
            urllib.error.URLError("down"),
            TimeoutError("timeout"),
            ConnectionResetError("reset"),
        ):
            with self.subTest(error=type(error).__name__):
                result, _ = self.visibility_with(side_effect=error)
                self.assertEqual("unknown", result)

    def test_protocol_error_is_unknown(self):
        """Rozbitá odpověď (captive portal, proxy) je `HTTPException`, ne
        `OSError` – bez zachycení spadne skript a zastaví každý push."""
        result, _ = self.visibility_with(side_effect=http.client.BadStatusLine("x"))
        self.assertEqual("unknown", result)


class ShouldCheck(unittest.TestCase):
    URL = "git@github.com:owner/repo.git"

    def should_check(self, url, visibility=None, force=None):
        with mock.patch.dict(os.environ):
            os.environ.pop("CLIENT_CHECK_FORCE", None)
            if force:
                os.environ["CLIENT_CHECK_FORCE"] = force
            with mock.patch.object(clients, "visibility", return_value=visibility) as m:
                return clients.should_check(url), m

    def test_unknown_is_checked(self):
        """Když dotaz na GitHub selže, kontroluje se – výpadek nesmí otevřít únik."""
        self.assertTrue(self.should_check(self.URL, "unknown")[0])

    def test_public_is_checked(self):
        self.assertTrue(self.should_check(self.URL, "public")[0])

    def test_private_is_skipped(self):
        self.assertFalse(self.should_check(self.URL, "private")[0])

    def test_other_host_is_skipped_without_query(self):
        result, m = self.should_check("git@gitlab.com:owner/repo.git", "public")
        self.assertFalse(result)
        m.assert_not_called()

    def test_force_checks_other_host(self):
        self.assertTrue(self.should_check("/tmp/remote.git", force="1")[0])


if __name__ == "__main__":
    unittest.main()
