"""Regresní testy vrstev, které něco vynucují mimo model – git hooku a CI.

`githooks/commit-msg` je vedle `verify.sh` druhé místo konfigurace, které něco
doopravdy vynucuje – zbytek je text, který vykonává model. Je přitom nasazený
přes globální `core.hooksPath`, takže běží nad **každým** repozitářem na stroji:
falešný poplach tam neblokuje jeden skill, ale běžnou práci v cizím projektu.

Nebezpečné směry jsou proto dva a testují se oba. Propuštěná defaultní zpráva
znamená, že se do historie main dostane řádek, který o větvi neřekne nic –
tedy přesně to, kvůli čemu hook vznikl. Zablokovaný legitimní merge (aktualizace
větve z main, merge po `git pull`) znamená, že si ho člověk při první kolizi
vypne, a pak nehlídá nic.

Třetí testovaná věc je delegace: globální `core.hooksPath` vypne lokální
`.git/hooks`, takže hook musí zavolat lokální `commit-msg`, pokud v repozitáři je.
Bez toho by nasazení tiše odstřihlo hooky cizích projektů.

Spouští se: python3 -m unittest discover -s tests -q

Schválně jen stdlib – stejný důvod jako u `test_verify.py`.
"""

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMIT_MSG_HOOK = ROOT / "githooks" / "commit-msg"
POST_CHECKOUT_HOOK = ROOT / "githooks" / "post-checkout"

REJECT = 1
ALLOW = 0


def git(cwd, *args):
    return subprocess.run(
        ["git", "-C", str(cwd), *args], capture_output=True, text=True, check=False
    )


class MergeCommitMessage(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="hooks-test-"))
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "main", ".")
        git(self.repo, "config", "user.email", "t@t")
        git(self.repo, "config", "user.name", "t")
        (self.repo / "a.txt").write_text("a\n")
        git(self.repo, "add", "a.txt")
        git(self.repo, "commit", "-qm", "init")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # --- pomocné -----------------------------------------------------------

    def run_commit_msg_hook(self, message):
        """Zavolá hook nad souborem se zprávou, jak to dělá git."""
        msg_file = self.repo / ".git" / "COMMIT_EDITMSG"
        msg_file.write_text(message)
        return subprocess.run(
            [str(COMMIT_MSG_HOOK), str(msg_file)],
            cwd=self.repo,
            capture_output=True,
            text=True,
            check=False,
        )

    def checkout_branch(self, name):
        git(self.repo, "checkout", "-q", "-b", name)

    # --- co se má odmítnout ------------------------------------------------

    def test_default_english_message_on_main_rejected(self):
        v = self.run_commit_msg_hook("Merge branch 'feat/platby'\n")
        self.assertEqual(v.returncode, REJECT)
        self.assertIn("skills/merge/SKILL.md", v.stderr)

    def test_default_czech_message_on_main_rejected(self):
        self.assertEqual(
            self.run_commit_msg_hook("Merge větve docs/znamky\n").returncode, REJECT
        )

    def test_comments_above_message_do_not_confuse_hook(self):
        """Git dává do COMMIT_EDITMSG vysvětlující komentáře; první *neprázdný
        nekomentářový* řádek je ta zpráva, a hook musí hledat ten."""
        v = self.run_commit_msg_hook(
            "\n# Please enter a commit message\n\nMerge branch 'feat/x'\n"
        )
        self.assertEqual(v.returncode, REJECT)

    def test_real_merge_on_main_is_stopped(self):
        """Integračně: hook musí sedět i skutečnému `git merge`, ne jen přímému
        volání – merge commit vzniká jinou cestou než `git commit`."""
        self.checkout_branch("feat/x")
        (self.repo / "b.txt").write_text("b\n")
        git(self.repo, "add", "b.txt")
        git(self.repo, "commit", "-qm", "prace")
        git(self.repo, "checkout", "-q", "main")
        git(self.repo, "config", "core.hooksPath", str(COMMIT_MSG_HOOK.parent))
        v = git(self.repo, "merge", "--no-ff", "feat/x")
        self.assertNotEqual(v.returncode, 0)
        self.assertEqual(git(self.repo, "log", "--oneline").stdout.count("\n"), 1)

    def test_all_default_git_forms_rejected(self):
        """Git negeneruje jen "Merge branch ".

        `git merge origin/vetev` dá "Merge remote-tracking branch" – tedy běžná
        cesta, jak se dokončuje větev pushnutá odjinud. Octopus merge dá "Merge
        branches", merge tagu "Merge tag". Všechny nesou jen jméno reference,
        takže v `git log --first-parent` neřeknou nic; vzor jen na první z nich
        propouštěl celou tuhle třídu a žádný test o ní nevěděl.
        """
        for message in (
            "Merge remote-tracking branch 'origin/feat/x'",
            "Merge branches 'feat/a' and 'feat/b'",
            "Merge tag 'v1.2.0'",
            "Merge commit '9fceb02'",
            "Merge branch 'feat/platby' into main",
            "Squashed commit of the following:",
        ):
            with self.subTest(message=message):
                self.assertEqual(
                    self.run_commit_msg_hook(message + "\n").returncode, REJECT
                )

    def test_indented_first_line_does_not_bypass_pattern(self):
        """`case` je kotvený na začátek řetězce, takže mezera před zprávou
        by stačila k obejití celé kontroly."""
        self.assertEqual(
            self.run_commit_msg_hook("   Merge branch 'feat/x'\n").returncode, REJECT
        )

    def test_real_remote_tracking_merge_is_stopped(self):
        """Integračně tou cestou, kterou to potká uživatel: větev existuje jen
        jako remote-tracking reference a merguje se přes ni."""
        git(self.repo, "checkout", "-q", "-b", "feat/x")
        (self.repo / "b.txt").write_text("b\n")
        git(self.repo, "add", "b.txt")
        git(self.repo, "commit", "-qm", "prace")
        git(self.repo, "checkout", "-q", "main")
        # Remote-tracking referenci lze vyrobit i bez remote serveru.
        git(self.repo, "update-ref", "refs/remotes/origin/feat/x", "feat/x")
        git(self.repo, "branch", "-D", "feat/x")
        git(self.repo, "config", "core.hooksPath", str(COMMIT_MSG_HOOK.parent))
        v = git(self.repo, "merge", "--no-ff", "origin/feat/x")
        self.assertNotEqual(v.returncode, 0, "merge přes origin/… prošel bez zastavení")
        self.assertEqual(git(self.repo, "log", "--oneline").stdout.count("\n"), 1)

    # --- co musí projít ----------------------------------------------------

    def test_custom_message_passes(self):
        self.assertEqual(
            self.run_commit_msg_hook("Zaveď platby kartou\n").returncode, ALLOW
        )

    def test_merge_into_feature_branch_passes(self):
        """Aktualizace větve z main je běžný provoz a její defaultní zpráva
        do historie main nikdy nedoteče – hlídá se jen hlavní větev."""
        self.checkout_branch("feat/platby")
        self.assertEqual(
            self.run_commit_msg_hook(
                "Merge branch 'main' into feat/platby\n"
            ).returncode,
            ALLOW,
        )

    def test_merge_after_pull_of_same_branch_passes(self):
        """`git pull` nad toutéž větví je synchronizace, ne dokončení práce,
        a blokovat ji by znamenalo blokovat pull."""
        v = self.run_commit_msg_hook("Merge branch 'main' of https://github.com/x/y\n")
        self.assertEqual(v.returncode, ALLOW)

    def test_pull_of_other_branch_on_main_rejected(self):
        """`git pull origin feat/z` na main je dokončení větve, ne synchronizace.

        Výjimka pro pull stála jen na výskytu ` of ` kdekoliv v prvním řádku, takže
        tuhle cestu propouštěla – a je to běžný způsob, jak se dokončuje větev
        pushnutá odjinud nebo z pull requestu. Dvě slova navíc stačila i k obejití
        (`Merge branch 'feat/x' of course`).
        """
        for message in (
            "Merge branch 'feat/z' of https://github.com/x/y",
            "Merge branch 'feat/x' of course",
            "Merge branch 'feat/z' of /tmp/remote",
        ):
            with self.subTest(message=message):
                self.assertEqual(
                    self.run_commit_msg_hook(message + "\n").returncode, REJECT
                )

    def test_message_mentioning_merge_passes(self):
        self.assertEqual(
            self.run_commit_msg_hook("Oprav merge větve v dokumentaci\n").returncode,
            ALLOW,
        )

    # --- delegace na lokální hook -----------------------------------------

    def local_hook(self, body):
        path = self.repo / ".git" / "hooks" / "commit-msg"
        path.parent.mkdir(exist_ok=True)
        path.write_text(body)
        path.chmod(0o755)
        return path

    def test_local_hook_is_called(self):
        trace = self.repo / "trace"
        self.local_hook(f"#!/bin/sh\ntouch {trace}\nexit 0\n")
        self.assertEqual(
            self.run_commit_msg_hook("Zaveď platby kartou\n").returncode, ALLOW
        )
        self.assertTrue(trace.exists(), "lokální hook repozitáře se nespustil")

    def test_local_hook_rejection_stops(self):
        self.local_hook("#!/bin/sh\necho lokalni namitka >&2\nexit 3\n")
        v = self.run_commit_msg_hook("Zaveď platby kartou\n")
        self.assertEqual(v.returncode, 3)
        self.assertIn("lokalni namitka", v.stderr)

    def test_delegation_works_in_worktree(self):
        """Ve worktree vrací `git rev-parse --git-dir` privátní adresář větve
        (`.git/worktrees/<name>`), kde hooky nejsou – cesta se proto musí
        skládat z `--git-common-dir`.

        Bez toho by delegace tiše selhala právě v layoutu, který `worktree.md`
        předepisuje jako standard: lokální `commit-msg` projektu (gitleaks,
        commitlint, kontrola podpisu) by se přestal spouštět a nic by to neřeklo.
        """
        trace = self.tmp / "trace-worktree"
        self.local_hook(f"#!/bin/sh\ntouch {trace}\nexit 0\n")
        wt = self.tmp / "wt"
        v = git(self.repo, "worktree", "add", "-q", str(wt), "-b", "feat/wt")
        self.assertEqual(v.returncode, 0, v.stderr)
        msg_file = wt / "MSG"
        msg_file.write_text("Zaveď platby kartou\n")
        subprocess.run(
            [str(COMMIT_MSG_HOOK), str(msg_file)],
            cwd=wt,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertTrue(
            trace.exists(), "ve worktree se lokální hook repozitáře nezavolal"
        )

    def test_local_hook_does_not_override_message_check(self):
        """Lokální hook smí přidat vlastní pravidlo, ne zrušit tohle."""
        self.local_hook("#!/bin/sh\nexit 0\n")
        self.assertEqual(
            self.run_commit_msg_hook("Merge branch 'feat/x'\n").returncode, REJECT
        )


class WorktreeLocalState(unittest.TestCase):
    """`githooks/post-checkout` převezme při založení worktree lokální stav z `main/`.

    Pravidlo drží `worktree.md`, *Lokální stav se bere z `main/`*; hook ho vykonává,
    protože model ho vykonat nesmí – deny `Edit(//**/.env*)` zastaví i `ln -s`.

    Nebezpečné směry jsou dva. Hook, který mlčí, vrátí stav, kdy větev vznikne bez
    `.env` a nikdo si toho nevšimne. Hook, který zasáhne jinam, běží nad **každým**
    repozitářem na stroji: založí odkaz mimo kontejner, nebo přepíše trackovaný
    soubor větve. Testují se oba.

    Hook se v testu volá přes `-c core.hooksPath`, ne přes globální konfiguraci –
    měří se hook z pracovní kopie, ne ten, který je zrovna nasazený.
    """

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="post-checkout-test-")).resolve()
        seed = self.tmp / "seed"
        seed.mkdir()
        git(seed, "init", "-q", "-b", "main", ".")
        git(seed, "config", "user.email", "t@t")
        git(seed, "config", "user.name", "t")
        (seed / ".env.example").write_text("TRACKED=1\n")
        git(seed, "add", ".env.example")
        git(seed, "commit", "-qm", "init")
        self.container = self.tmp / "project"
        self.container.mkdir()
        subprocess.run(
            ["git", "clone", "-q", "--bare", str(seed), str(self.container / ".bare")],
            capture_output=True,
            check=True,
        )
        (self.container / ".git").write_text("gitdir: ./.bare\n")
        self.add_worktree("main", "main", new_branch=False)
        self.main = self.container / "main"
        # Identita i v klonu: bez ní commit na runneru bez globální konfigurace
        # selže a test by měřil větev bez commitu.
        git(self.main, "config", "user.email", "t@t")
        git(self.main, "config", "user.name", "t")
        (self.main / ".env").write_text("SECRET=x\n")
        (self.main / ".env.production").write_text("SECRET=y\n")
        (self.main / ".env.local").write_text("PORT=3000\n")
        (self.main / ".env.example").write_text("LOCAL=changed\n")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def add_worktree(self, directory, branch, new_branch=True, repo=None):
        # Worktree vzniká vedle `main/` v kontejneru, u obyčejného repozitáře vedle něj.
        target = self.container / directory if repo is None else repo.parent / directory
        repo = repo or self.container
        args = [
            "-c",
            f"core.hooksPath={POST_CHECKOUT_HOOK.parent}",
            "worktree",
            "add",
            "-q",
            str(target),
        ]
        args += ["-b", branch] if new_branch else [branch]
        v = git(repo, *args)
        self.assertEqual(v.returncode, 0, v.stderr)
        return v

    def test_env_is_symlinked_relatively(self):
        self.add_worktree("payments", "feat/payments")
        for name in (".env", ".env.production"):
            link = self.container / "payments" / name
            self.assertTrue(link.is_symlink(), f"{name} se do větve nesymlinkoval")
            self.assertEqual(
                os.readlink(link),
                f"../main/{name}",
                "odkaz není relativní, přesun kontejneru by ho rozbil",
            )

    def test_env_local_is_copied_not_linked(self):
        """Do `.env.local` si větev píše vlastní `PORT` – přes symlink by ho
        přepsala v `main/` i ve všech ostatních větvích."""
        self.add_worktree("payments", "feat/payments")
        local = self.container / "payments" / ".env.local"
        self.assertTrue(
            local.is_file() and not local.is_symlink(),
            ".env.local není samostatná kopie",
        )

    def test_branch_gets_its_own_port(self):
        """Dev server ve dvou větvích naráz potřebuje dva porty; model je do
        `.env.local` zapsat nesmí, takže je musí přidělit hook. Ostatní řádky
        kopie i její práva zůstávají, `main/` se nemění."""
        (self.main / ".env.local").write_text("API_KEY=k\nPORT=3000\n")
        os.chmod(self.main / ".env.local", 0o600)
        self.add_worktree("payments", "feat/payments")
        self.add_worktree("invoices", "feat/invoices")
        payments = self.container / "payments" / ".env.local"
        self.assertEqual(payments.read_text(), "API_KEY=k\nPORT=3001\n")
        self.assertEqual(
            (self.container / "invoices" / ".env.local").read_text(),
            "API_KEY=k\nPORT=3002\n",
        )
        self.assertEqual(payments.stat().st_mode & 0o777, 0o600)
        self.assertEqual(
            (self.main / ".env.local").read_text(), "API_KEY=k\nPORT=3000\n"
        )

    def test_port_of_removed_branch_is_reused(self):
        self.add_worktree("payments", "feat/payments")
        self.add_worktree("invoices", "feat/invoices")
        git(
            self.container,
            "worktree",
            "remove",
            "--force",
            str(self.container / "payments"),
        )
        self.add_worktree("reports", "feat/reports")
        self.assertEqual(
            (self.container / "reports" / ".env.local").read_text(), "PORT=3001\n"
        )

    def test_env_local_without_port_is_copied_unchanged(self):
        """Projekt, který port v `.env.local` nevede, nesmí řádek `PORT=` dostat."""
        (self.main / ".env.local").write_text("DEBUG=1\n")
        self.add_worktree("payments", "feat/payments")
        self.assertEqual(
            (self.container / "payments" / ".env.local").read_text(), "DEBUG=1\n"
        )

    def test_existing_env_local_in_branch_keeps_its_port(self):
        """`.env.local`, který větev už má, hook nezaložil, a tak na něj nesahá."""
        saved = self.tmp / "saved"
        (self.main / ".env.local").rename(saved)
        git(self.main, "checkout", "-q", "-b", "with-local")
        (self.main / ".env.local").write_text("PORT=4000\n")
        git(self.main, "add", "-f", ".env.local")
        c = git(self.main, "commit", "-qm", "local")
        self.assertEqual(c.returncode, 0, c.stderr)
        git(self.main, "checkout", "-q", "main")
        saved.rename(self.main / ".env.local")
        v = git(
            self.container,
            "-c",
            f"core.hooksPath={POST_CHECKOUT_HOOK.parent}",
            "worktree",
            "add",
            "-q",
            "-b",
            "feat/local",
            str(self.container / "local"),
            "with-local",
        )
        self.assertEqual(v.returncode, 0, v.stderr)
        self.assertEqual(
            (self.container / "local" / ".env.local").read_text(), "PORT=4000\n"
        )

    def test_tracked_file_is_not_overwritten(self):
        self.add_worktree("payments", "feat/payments")
        example = self.container / "payments" / ".env.example"
        self.assertFalse(
            example.is_symlink(), "trackovaný soubor větve nahradil odkaz do main/"
        )
        self.assertEqual(example.read_text(), "TRACKED=1\n")

    def test_node_modules_is_never_symlinked(self):
        """Symlink by `npm install` ve větvi přepsal balíčky v `main/`. Klon jde
        jen na APFS; jinde hook adresář vynechá a řekne to."""
        (self.main / "node_modules" / "pkg").mkdir(parents=True)
        (self.main / "node_modules" / "pkg" / "index.js").write_text("x\n")
        self.add_worktree("payments", "feat/payments")
        nm = self.container / "payments" / "node_modules"
        self.assertFalse(nm.is_symlink(), "node_modules je symlink do main/")
        if nm.exists():
            self.assertTrue(
                (nm / "pkg" / "index.js").is_file(), "klon node_modules je neúplný"
            )

    def test_plain_checkout_does_nothing(self):
        """Přepnutí větve v existujícím worktree není založení – předchozí HEAD
        není nulový."""
        self.add_worktree("payments", "feat/payments")
        wt = self.container / "payments"
        (wt / ".env").unlink()
        v = git(
            wt,
            "-c",
            f"core.hooksPath={POST_CHECKOUT_HOOK.parent}",
            "checkout",
            "-q",
            "-b",
            "feat/other",
        )
        self.assertEqual(v.returncode, 0, v.stderr)
        self.assertFalse((wt / ".env").exists(), "hook zasáhl při obyčejném checkoutu")

    def test_ordinary_repository_is_left_alone(self):
        """Hook běží nad každým repozitářem – mimo kontejner nesmí založit nic,
        ani když vedle leží adresář jménem `main`."""
        repo = self.tmp / "plain" / "repo"
        repo.parent.mkdir()
        subprocess.run(
            ["git", "clone", "-q", str(self.tmp / "seed"), str(repo)],
            capture_output=True,
            check=True,
        )
        (repo / ".env").write_text("SECRET=x\n")
        (self.tmp / "plain" / "main").mkdir()
        (self.tmp / "plain" / "main" / ".env").write_text("SECRET=x\n")
        self.add_worktree("feature", "feat/x", repo=repo)
        self.assertFalse(
            (self.tmp / "plain" / "feature" / ".env").exists(),
            "hook převzal .env mimo worktree layout",
        )

    def test_local_hook_is_delegated(self):
        """Globální `core.hooksPath` vypne lokální `post-checkout` projektu;
        hook ho proto musí zavolat sám, jinak ho tiše odstřihne."""
        trace = self.tmp / "trace"
        hook = self.container / ".bare" / "hooks" / "post-checkout"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text(f"#!/bin/sh\ntouch {trace}\nexit 0\n")
        hook.chmod(0o755)
        self.add_worktree("payments", "feat/payments")
        self.assertTrue(trace.exists(), "lokální post-checkout se nezavolal")


class HookDeployment(unittest.TestCase):
    def test_hook_is_executable(self):
        self.assertTrue(
            os.access(COMMIT_MSG_HOOK, os.X_OK), f"{COMMIT_MSG_HOOK} není spustitelný"
        )

    def test_rule_is_written_in_merge_skill(self):
        """Hook je mechanismus, ne zdroj pravdy. Zmizí-li pravidlo odtamtud, kde
        se dokončení větve vede, nikdo se z odmítnutí nedozví, jakou zprávu má
        napsat místo toho.

        Hledá se **příkaz i jeho odůvodnění**, ne dva řetězce kdekoliv v souboru.
        Ta volnější podoba by prošla i tehdy, kdyby pravidlo zmizelo a zbyly po
        něm zmínky jinde – tedy přesně v případě, kvůli kterému test vznikl.

        Do 21. 9. 2026 se měřil `worktree.md`, kde postup dokončení větve tehdy
        žil. Přestěhoval se do `/merge`, protože hook platí pro **každý**
        repozitář, ne jen pro worktree layout – a pravidlo se musí měřit tam, kde
        je dnes, ne tam, kde bylo.
        """
        text = (ROOT / "skills" / "merge" / "SKILL.md").read_text()
        self.assertIn(
            "git merge --no-ff",
            text,
            "/merge neuvádí příkaz, kterým se větev dokončuje",
        )
        self.assertRegex(
            text,
            r"githooks/commit-msg[^\n]*core\.hooksPath",
            "/merge neříká, že to vynucuje globálně nasazený hook – "
            "bez toho se z odmítnutého commitu nedá poznat, kdo ho odmítl a proč",
        )


def main_worktree(checkout):
    """Hlavní pracovní strom repozitáře, do kterého `checkout` patří.

    Ve worktree agenta (`.claude/worktrees/<name>`) je to kořen hlavního stromu,
    ne checkout sám – globální `core.hooksPath` míří jen na jeden z nich.
    """
    common = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=checkout,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return Path(common).resolve().parent


class GlobalHookDeployment(unittest.TestCase):
    """Že hook funguje, když ho zavoláš, neznamená, že ho někdo volá.

    `core.hooksPath` je stav stroje, ne repozitáře: nová instalace systému, jiný
    počítač nebo přepsaný `~/.gitconfig` hook odpojí, a nic o tom nedá vědět –
    merge prostě zase začne procházet s defaultní zprávou. Je to přesně ten tichý
    směr selhání, kvůli kterému `~/Context/Coding/quality.md`, *Vynucovací vrstva se testuje
    jako kód, obousměrně*, žádá test k vynucovací vrstvě hned.

    Selhání tu není falešný poplach ani po čerstvém klonu: hook v tu chvíli
    opravdu nasazený není a zpráva říká, čím to napravit.
    """

    def test_hooksPath_points_to_githooks(self):
        if os.environ.get("CI"):
            self.skipTest("v CI se necommituje, hook tam nemá co dělat")
        # `--global`, ne efektivní hodnota: tu uspokojí i `core.hooksPath` nastavený
        # jen v tomhle repozitáři – a hook by pak neběžel nikde jinde, přestože
        # pravidlo o zprávě merge commitu platí pro všechny projekty.
        v = subprocess.run(
            ["git", "config", "--global", "--get", "core.hooksPath"],
            capture_output=True,
            text=True,
            check=False,
        )
        path = Path(v.stdout.strip()).expanduser() if v.stdout.strip() else None
        expected = main_worktree(ROOT) / "githooks"
        self.assertEqual(
            path,
            expected,
            "git hook není nasazený – `git log --first-parent` se zaplní zprávami "
            "'Merge branch ...'. Naprav příkazem:\n"
            f"    git config --global core.hooksPath {expected}",
        )

    def test_main_worktree_resolves_worktree_to_main_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp).resolve()
            main, other = tmp / "main", tmp / "other"
            for repo in (main, other):
                subprocess.run(["git", "init", "-q", str(repo)], check=True)
                subprocess.run(
                    [
                        "git",
                        "-C",
                        str(repo),
                        "-c",
                        "user.name=t",
                        "-c",
                        "user.email=t@t",
                        "-c",
                        "core.hooksPath=/dev/null",
                        "commit",
                        "-q",
                        "--allow-empty",
                        "-m",
                        "init",
                    ],
                    check=True,
                )
            wt = main / ".claude" / "worktrees" / "agent"
            subprocess.run(
                ["git", "-C", str(main), "worktree", "add", "-q", "--detach", str(wt)],
                check=True,
            )
            self.assertEqual(main_worktree(main), main)
            self.assertEqual(
                main_worktree(wt),
                main,
                "worktree agenta se má porovnávat s hlavním stromem, ne s vlastním checkoutem",
            )
            self.assertEqual(
                main_worktree(other),
                other,
                "cizí repozitář se nesmí vydávat za hlavní strom – test by pak "
                "propustil `core.hooksPath` mířící jinam",
            )


class VerifyHookIsRegistered(unittest.TestCase):
    """`verify.sh` musí být v `settings.json` jako Stop hook, jinak neběží vůbec.

    Skript je otestovaný do detailu – souhlasy, otisky, parser Markdownu, zámek –
    jenže to všechno měří, jak se chová, **když ho někdo zavolá**. Že ho volá
    Claude Code po každé odpovědi, nedrží nic než jeden záznam v `settings.json`,
    a ten je ručně editovaný soubor.

    Ztráta té registrace je nejtišší možné selhání celé vrstvy: nic nespadne,
    nic nezčervená, jen se od té chvíle nekontroluje nic a každé „hotovo“ stojí
    nad neověřeným stavem. Přesně ten směr selhání, kvůli kterému
    `~/Context/Coding/quality.md`, *Vynucovací vrstva se testuje jako kód,
    obousměrně*, žádá test k vynucovací vrstvě hned, ne až se ukáže, že nefunguje.

    Hlídá se i timeout: `verify.sh` si sám dává `LIMIT` na krok a počítá
    s tím, že se tři kroky do timeoutu hooku vejdou. Timeout kratší než to by
    kontrolu utínal uprostřed a hlásil chybu tam, kde žádná není – tedy falešný
    poplach, který vede k vypnutí.
    """

    SETTINGS = ROOT / "settings.json"

    def entries(self):
        d = json.loads(self.SETTINGS.read_text(encoding="utf-8"))
        return [
            h
            for group in d.get("hooks", {}).get("Stop", [])
            for h in group.get("hooks", [])
        ]

    def test_verify_is_stop_hook(self):
        commands = [h.get("command", "") for h in self.entries()]
        self.assertTrue(
            any(p.endswith("verify.sh") for p in commands),
            "verify.sh není v settings.json jako Stop hook – průběžná kontrola "
            f"neběží vůbec. Nalezené Stop hooky: {commands}",
        )

    def test_stop_hook_path_exists(self):
        """Registrace na neexistující soubor je totéž jako žádná registrace.

        Cesty v `settings.json` jsou absolutní, protože je tak zapisuje Claude
        Code. Míří ale do adresáře, který je zároveň tímhle repozitářem, a ten
        v CI leží jinde než v `$HOME` – doslovné porovnání by tam hlásilo
        chybějící soubor, který je vedle verzovaný. Falešný poplach na každém
        pushi je přitom nejjistější cesta k tomu, že si kontrolu někdo vypne.
        Část cesty za posledním `.claude` se proto vztáhne ke kořenu repozitáře.
        """
        for h in self.entries():
            raw = Path(h.get("command", "").split()[0]).expanduser()
            path = self.in_repo(raw)
            with self.subTest(hook=str(path)):
                if ".claude" not in raw.parts and not path.is_file():
                    # Hook mimo tenhle repozitář je uživatelův lokální soubor
                    # (status line v `~/.config`), ne jeho součást. Na cizím
                    # stroji tam není a být nemá – hlásit to jako vadu by byl
                    # falešný poplach na každém pushi, a ten si člověk vypne.
                    self.skipTest(
                        f"hook {raw} leží mimo repozitář a na tomhle stroji není"
                    )
                self.assertTrue(path.is_file(), f"Stop hook {path} neexistuje")

    @staticmethod
    def in_repo(path):
        parts = path.parts
        if ".claude" not in parts:
            return path
        i = len(parts) - 1 - parts[::-1].index(".claude")
        return ROOT.joinpath(*parts[i + 1 :])

    def test_timeout_covers_three_steps(self):
        """`LIMIT` ve verify.sh se čte ze skriptu, ne opisuje – jinak se rozejdou."""
        limit = int(
            re.search(
                r"^LIMIT=(\d+)",
                (ROOT / "hooks" / "verify.sh").read_text(encoding="utf-8"),
                re.M,
            ).group(1)
        )
        verify = next(
            h for h in self.entries() if h.get("command", "").endswith("verify.sh")
        )
        self.assertGreaterEqual(
            verify.get("timeout", 0),
            3 * limit,
            f"timeout Stop hooku nepokryje ani tři kroky po {limit} s – kontrola "
            "se utne uprostřed a nahlásí chybu tam, kde žádná není",
        )

    def format_entry(self):
        d = json.loads(self.SETTINGS.read_text(encoding="utf-8"))
        for group in d.get("hooks", {}).get("PostToolUse", []):
            for h in group.get("hooks", []):
                if h.get("command", "").endswith("verify.sh --format"):
                    return group.get("matcher", ""), h
        return None, None

    def test_format_is_post_tool_use_hook_after_edit_and_write(self):
        """Bez registrace se formátovač nespustí nikdy, a nikdo si toho nevšimne."""
        matcher, hook = self.format_entry()
        self.assertIsNotNone(
            hook, "verify.sh --format není v settings.json jako PostToolUse hook"
        )
        tools = set(matcher.split("|"))
        self.assertTrue(
            {"Edit", "Write"} <= tools,
            f"formátovací hook nechytá Edit i Write, matcher je {matcher!r}",
        )

    def test_format_timeout_covers_formatter_limit(self):
        limit = int(
            re.search(
                r"^FORMAT_LIMIT=(\d+)",
                (ROOT / "hooks" / "verify.sh").read_text(encoding="utf-8"),
                re.M,
            ).group(1)
        )
        _, hook = self.format_entry()
        self.assertGreater(
            hook.get("timeout", 60),
            limit,
            f"timeout formátovacího hooku nepokryje strop formátovače {limit} s",
        )


class PermissionRuleSyntax(unittest.TestCase):
    """Pravidlo v `permissions`, které nikdy nezabere, vypadá stejně jako to funkční.

    Claude Code zná dvě syntaxe: prefix `Bash(příkaz:*)` a wildcard
    `Bash(a*b)`. Smíchané (`Bash(*verify.sh --allow:*)`) se čte jako prefix,
    takže `*` na začátku je doslovný znak a pravidlo nechytí nic. Pravidlo
    na souhlas `verify.sh` takhle nedrželo od svého vzniku a nikdo si toho
    nevšiml, protože nefunkční pravidlo mlčí stejně jako funkční.

    Testují se oba směry: kontrola musí chytit smíchaný tvar, ale nesmí hlásit
    čistý prefix ani čistý wildcard – jinak by kvůli ní někdo syntaxi rozbil.
    Třetí test ověřuje, že `ask` na souhlas skutečně pokryje volání s cestou
    i bez ní; porovnání napodobuje wildcard, kde `*` znamená cokoliv.
    """

    SETTINGS = ROOT / "settings.json"

    @staticmethod
    def is_mixed(rule):
        m = re.fullmatch(r"\w+\((.*)\)", rule)
        return bool(m) and m.group(1).endswith(":*") and "*" in m.group(1)[:-2]

    @staticmethod
    def wildcard_matches(rule, command):
        m = re.fullmatch(r"Bash\((.*)\)", rule)
        if not m or m.group(1).endswith(":*"):
            return False
        pattern = ".*".join(re.escape(p) for p in m.group(1).split("*"))
        return re.fullmatch(pattern, command) is not None

    def permissions(self):
        d = json.loads(self.SETTINGS.read_text(encoding="utf-8"))
        return d.get("permissions", {})

    def test_no_rule_mixes_wildcard_with_prefix(self):
        perms = self.permissions()
        for kind in ("allow", "deny", "ask"):
            for rule in perms.get(kind, []):
                with self.subTest(kind=kind, rule=rule):
                    self.assertFalse(
                        self.is_mixed(rule),
                        f"{kind} pravidlo {rule} míchá `*` s koncovým `:*` – čte se jako "
                        "doslovný prefix a nezabere nikdy. Napiš ho jako wildcard bez `:`",
                    )

    def test_checker_distinguishes_valid_forms(self):
        self.assertTrue(self.is_mixed("Bash(*verify.sh --allow:*)"))
        self.assertTrue(self.is_mixed("Bash(/a/*.sh:*)"))
        self.assertFalse(self.is_mixed("Bash(git log:*)"))
        self.assertFalse(self.is_mixed("Bash(*verify.sh --allow*)"))
        self.assertFalse(self.is_mixed("Read(/Users/honza/.claude/**)"))

    def test_verify_consent_asks_in_every_form(self):
        """Souhlas vydává Claude a potvrzuje ho člověk v dialogu Claude Code.

        `ask` se ptá i v auto módu a u složeného příkazu; `deny` by souhlas
        zakázal úplně a `allow` by ho propustil bez dotazu.
        """
        perms = self.permissions()
        for command in (
            "verify.sh --allow .",
            '~/.claude/hooks/verify.sh --allow "/Users/honza/Projects/X Y"',
            "/Users/honza/.claude/hooks/verify.sh --revoke .",
            "./verify.sh --revoke .",
        ):
            with self.subTest(command=command):
                self.assertTrue(
                    any(
                        self.wildcard_matches(r, command) for r in perms.get("ask", [])
                    ),
                    f"ask v settings.json se na `{command}` nezeptá",
                )
                for kind in ("allow", "deny"):
                    self.assertFalse(
                        any(
                            self.wildcard_matches(r, command)
                            for r in perms.get(kind, [])
                        ),
                        f"{kind} v settings.json přebíjí dotaz na `{command}`",
                    )
        self.assertFalse(
            any(
                self.wildcard_matches(r, "~/.claude/hooks/verify.sh")
                for r in perms.get("ask", [])
            ),
            "ask se ptá i na samotnou kontrolu, ne jen na souhlas",
        )


class SettingsFormat(unittest.TestCase):
    """`settings.json` drží přesně ten tvar, ve kterém ho zapisuje Claude Code.

    Soubor se opakovaně přeformátoval na taby se zarovnanými hodnotami – pokaždé
    spolu s tím, jak se do něj vracel plugin GitKraken. Diff pak měl stovky
    řádků a jediná věcná změna se v něm ztratila. Kanonický tvar (dvě mezery,
    bez escapování diakritiky, koncový řádek) je ten, který vyrobí sám Claude
    Code, takže jeho vlastní zápis kontrolu neshodí a cizí přeformátování ano.

    Testují se oba směry: kontrola musí chytit taby i zarovnání, ale nesmí
    hlásit soubor v kanonickém tvaru.
    """

    SETTINGS = ROOT / "settings.json"

    @staticmethod
    def is_canonical(text):
        return json.dumps(json.loads(text), indent=2, ensure_ascii=False) + "\n" == text

    def test_settings_is_canonical(self):
        text = self.SETTINGS.read_text(encoding="utf-8")
        self.assertTrue(
            self.is_canonical(text),
            "settings.json není v kanonickém tvaru (odsazení dvěma mezerami). "
            "Něco ho přeformátovalo – porovnej parsovaný obsah s HEAD, ať se v diffu "
            "neztratí věcná změna, a formátování vrať nebo commitni zvlášť",
        )

    def test_checker_distinguishes_formats(self):
        data = {
            "permissions": {"allow": ["Grep", "Read(~/Projects/**)"]},
            "model": "opus",
            "note": "čeština",
        }
        self.assertTrue(
            self.is_canonical(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        )
        self.assertFalse(
            self.is_canonical(json.dumps(data, indent="\t", ensure_ascii=False) + "\n"),
            "kontrola propustila odsazení taby",
        )
        self.assertFalse(
            self.is_canonical(json.dumps(data, indent=2) + "\n"),
            "kontrola propustila escapovanou diakritiku",
        )
        aligned = (
            json.dumps(data, indent=2, ensure_ascii=False).replace(
                '"model": ', '"model":    '
            )
            + "\n"
        )
        self.assertFalse(
            self.is_canonical(aligned), "kontrola propustila zarovnané hodnoty"
        )


class BypassRegistry(unittest.TestCase):
    """`bypass.md` musí jmenovat každou vrstvu, která něco vynucuje.

    Registr, který zestárne, je horší než žádný: tváří se jako úplná mapa
    známého povrchu, ale nová vrstva v něm chybí a nikdo si toho nevšimne.
    Seznam vrstev se proto čte z disku – z hooků v `settings.json`, z
    `githooks/` a z workflow v `.github/` –, ne z výčtu v testu.

    Kontroluje se jen **přítomnost**, ne obsah: jestli je řádek u konkrétní
    cesty pravdivý, žádný test nezjistí. Smysl je vynutit, aby se nad ní někdo
    zamyslel, ne předstírat, že se to dá změřit.
    """

    REGISTRY = ROOT / "standards" / "bypass.md"

    #: Vrstvy, které se v registru záměrně neuvádějí – nic nevynucují.
    #: `cc-status` z integrace iTerm2 nevynucuje taky nic, ale řádek v registru
    #: má, protože je to cizí binárka běžící nad každým repozitářem.
    #: `workdir.py` jen zapisuje vlastní stav a vkládá pokyn do kontextu.
    NON_ENFORCING: set[str] = {"workdir.py"}

    def layers(self):
        """Soubory, které běží automaticky a něco vynucují."""
        out = set()
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        for groups in settings.get("hooks", {}).values():
            for g in groups:
                for h in g.get("hooks", []):
                    name = Path(h.get("command", "").split()[0]).name
                    if name and name not in self.NON_ENFORCING:
                        out.add(name)
        # Status line běží po každé odpovědi stejně jako Stop hook, ale
        # v settings.json sedí pod vlastním klíčem `statusLine`, ne mezi `hooks`.
        # Dokud se nečetl, držel její řádek v registru jen něčí ruka – a přitom
        # to je vrstva, která běží nad cizím repozitářem bez souhlasu a měla
        # 14. 9. 2026 dvě skutečné díry.
        sl = settings.get("statusLine", {}).get("command", "")
        if sl:
            out.add(Path(sl.split()[0]).name)
        out |= {f.name for f in (ROOT / "githooks").glob("*") if f.is_file()}
        out |= {f.name for f in (ROOT / ".github" / "workflows").glob("*.yml")}
        if (ROOT / "settings.json").exists():
            out.add("settings.json")
        return out

    def test_registry_exists(self):
        self.assertTrue(
            self.REGISTRY.is_file(), "chybí bypass.md – registr obcházení kontrol"
        )

    def test_every_enforcing_layer_has_registry_row(self):
        text = self.REGISTRY.read_text(encoding="utf-8")
        missing = sorted(v for v in self.layers() if v not in text)
        self.assertFalse(
            missing,
            "tyhle vynucovací vrstvy nejsou v bypass.md, takže u nich nikdo nesepsal, "
            f"čím se dají obejít: {missing}",
        )

    def test_accepted_risks_have_reason(self):
        """`accepted` bez důvodu je jen zamlčený problém."""
        defects = []
        for i, r in enumerate(
            self.REGISTRY.read_text(encoding="utf-8").splitlines(), 1
        ):
            if "accepted" in r and not r.strip().startswith("|"):
                continue
            if "accepted" in r:
                # Měří se celý řádek, ne jen text za slovem „accepted“: zdůvodnění
                # bývá i ve sloupci „Co to chytí“ a vázat kontrolu na jeden sloupec
                # by hlásilo řádky, které důvod nesou jinde.
                text = r.replace("accepted", "").strip(" *|")
                if len(text) < 90:
                    defects.append(f"{self.REGISTRY.name}:{i}")
        self.assertFalse(defects, f"„accepted“ bez zdůvodnění na řádcích: {defects}")


class GitGuard(unittest.TestCase):
    """`git-guard.py` musí zastavit přepsání historie bez ohledu na tvar příkazu.

    Vznikl proto, že deny seznam v `settings.json` porovnává **prefix celého
    příkazu**: `git push --force` zachytí, kdežto `git push origin main --force`
    projde pod plošným `Bash(git push:*)`. Testují se oba směry a ten druhý je
    tu důležitější – hook běží před **každým** Bash příkazem, takže falešný
    poplach neblokuje jeden případ, ale běžnou práci; kdo na něj narazí, hook
    si vypne, a pak nehlídá nic.
    """

    GUARD = ROOT / "hooks" / "git-guard.py"

    def run_guard(self, command):
        event = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
        return subprocess.run(
            [sys.executable, str(self.GUARD)],
            input=event,
            capture_output=True,
            text=True,
            check=False,
        )

    def assertBlocked(self, command):
        done = self.run_guard(command)
        self.assertEqual(2, done.returncode, f"nezastaveno: {command}")
        self.assertIn("git-guard", done.stderr)

    def assertAllowed(self, command):
        done = self.run_guard(command)
        self.assertEqual(
            0, done.returncode, f"falešný poplach nad {command!r}: {done.stderr}"
        )
        self.assertEqual("", done.stdout, f"zbytečný dotaz nad {command!r}")

    def test_reordered_arguments_are_blocked(self):
        """Tvar, kvůli kterému hook vznikl: deny na něj prefixem nedosáhne."""
        for command in [
            "git push origin main --force",
            "git push origin main -f",
            "git push --repo=origin --force-with-lease",
            "git push origin +main",
            "git -C /tmp/x reset --hard HEAD~3",
        ]:
            with self.subTest(command=command):
                self.assertBlocked(command)

    def test_aliases_are_expanded(self):
        """Výčet aliasů v deny seznamu stárne s každým novým řádkem
        v `~/.gitconfig`; hook je proto rozbaluje z konfigurace."""
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(
                os.environ, HOME=tmp, GIT_CONFIG_GLOBAL=str(Path(tmp) / ".gitconfig")
            )
            subprocess.run(
                ["git", "config", "--global", "alias.zz", "push --force"],
                env=env,
                check=True,
                capture_output=True,
            )
            event = json.dumps(
                {"tool_name": "Bash", "tool_input": {"command": "git zz"}}
            )
            done = subprocess.run(
                [sys.executable, str(self.GUARD)],
                input=event,
                capture_output=True,
                text=True,
                check=False,
                env=env,
            )
            self.assertEqual(2, done.returncode, "alias se nerozbalil")

    def test_shell_alias_is_blocked(self):
        """U aliasu začínajícího `!` nejde poznat, co spustí – zastaví se."""
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(
                os.environ, HOME=tmp, GIT_CONFIG_GLOBAL=str(Path(tmp) / ".gitconfig")
            )
            subprocess.run(
                ["git", "config", "--global", "alias.zz", "!sh -c 'echo ahoj'"],
                env=env,
                check=True,
                capture_output=True,
            )
            event = json.dumps(
                {"tool_name": "Bash", "tool_input": {"command": "git zz"}}
            )
            done = subprocess.run(
                [sys.executable, str(self.GUARD)],
                input=event,
                capture_output=True,
                text=True,
                check=False,
                env=env,
            )
            self.assertEqual(2, done.returncode, "shellový alias prošel")

    def test_clean_is_blocked_unless_dry_run(self):
        """`clean` se neposuzuje podle `-f`, ale podle toho, jestli je běh suchý.

        Dvě různé díry v jedné tabulce. Výčet tvarů (`-f`, `-fd`, `-fdx`, `-xdf`,
        `-df`) propustil slepené zkratky jako `git clean -fx`, které mažou
        netrackované **i ignorované** soubory, tedy `.env` a `node_modules`.
        A samotné `-f` nestačí jako kritérium: s `clean.requireForce=false`
        v konfiguraci maže `git clean` i bez něj (ověřeno 20. 9. 2026), takže
        by propadlo úplně holé volání.
        """
        for command in [
            "git clean",
            "git clean -x",
            "git clean -fx",
            "git clean -ffd",
            "git clean -xf",
            "git clean -fd",
            "git clean -xdf",
            "git clean --force",
        ]:
            with self.subTest(command=command):
                self.assertBlocked(command)

    def test_clean_dry_run_passes(self):
        """Druhý směr: suchý běh nic nesmaže, a je to nejběžnější použití.

        `git clean -n` se pouští právě proto, aby bylo vidět, co by zmizelo –
        falešný poplach zrovna na něm by hook vypnul komukoliv.
        """
        for command in [
            "git clean -n",
            "git clean -nd",
            "git clean -xn",
            "git clean --dry-run",
        ]:
            with self.subTest(command=command):
                self.assertAllowed(command)

    def test_ordinary_commands_pass(self):
        """Druhý směr: co je v pořádku, nesmí hook shodit."""
        for command in [
            "git push",
            "git push -u origin docs/nalezy",
            "git status",
            "git log --grep=force",
            "git commit -m 'popiš --force v textu zprávy'",
            "git branch -d docs/hotovo",
            "git worktree remove /tmp/x",
            "python3 -m unittest discover -s tests",
            "grep -rn 'git push --force' docs/",
        ]:
            with self.subTest(command=command):
                self.assertAllowed(command)

    def test_argument_of_next_command_is_not_push_argument(self):
        """Falešný poplach z Fotovoltaiky: `+` z `date` za `git push -q;` bez mezery."""
        for command in [
            "git push -q origin v0.2.0; git rev-parse --short HEAD; date '+%F %T'",
            "(git remote get-url origin >/dev/null 2>&1 && git push -q; echo $?); date +%F",
            "git commit -q -F - <<'EOF'\nrelease: 0.2.0\nEOF\n"
            "git tag -a v0.2.0 -m \"v0.2.0\" && git push -q; date '+%F'",
        ]:
            with self.subTest(command=command):
                self.assertAllowed(command)

    def test_rewrite_behind_operator_without_space_is_blocked(self):
        """Oddělovač bez mezery, závorka ani nový řádek nesmí přepsání schovat."""
        for command in [
            "date +%F;git push origin +main",
            "git status&&git push --force",
            "(git push -f origin main)",
            "cd repo;(git push --force)",
            "git commit -m x\ngit push origin main --force",
        ]:
            with self.subTest(command=command):
                self.assertBlocked(command)

    def test_other_tools_pass(self):
        """Hook má matcher na Bash, ale nesmí spoléhat jen na něj."""
        event = json.dumps({"tool_name": "Read", "tool_input": {"file_path": "/tmp/x"}})
        done = subprocess.run(
            [sys.executable, str(self.GUARD)],
            input=event,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, done.returncode)

    def test_malformed_input_passes(self):
        """Rozbitý vstup nesmí zastavit práci – hook je pojistka, ne brána."""
        done = subprocess.run(
            [sys.executable, str(self.GUARD)],
            input="{tohle není JSON",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, done.returncode)

    def test_push_no_verify_is_blocked(self):
        """`--no-verify` by obešel `githooks/pre-push`, tedy kontrolu jmen
        klientů – a model by po něm sáhl právě ve chvíli, kdy ho kontrola zastaví."""
        for command in [
            "git push --no-verify",
            "git push origin main --no-verify",
            "git -C x push --no-verify",
            "git status && git push --no-verify",
            "git add a.txt; git push origin main --no-verify",
            "git commit -qm x&&git push --no-verify",
        ]:
            with self.subTest(command=command):
                self.assertBlocked(command)

    def test_push_no_verify_rule_does_not_spread(self):
        """Druhý směr: pravidlo míří jen na push. `--no-verify` u commitu
        pravidlo neřeší a v hledaném textu není přepínačem vůbec."""
        for command in [
            "git push",
            "git push origin main",
            "git commit --no-verify -m x",
            "git log --grep=--no-verify",
            "git commit -m 'nepoužívej git push --no-verify'",
        ]:
            with self.subTest(command=command):
                self.assertAllowed(command)

    def test_other_ways_around_pre_push_are_blocked(self):
        """Git přijímá jednoznačnou zkratku dlouhého přepínače (`--no-verif`
        hook přeskočí, ověřeno na git 2.53) a `core.hooksPath` jde přepsat
        z příkazové řádky – obojí pre-push vypne stejně jako `--no-verify`."""
        for command in [
            "git push --no-verif",
            "git push origin main --no-veri",
            "git -c core.hooksPath=/dev/null push",
            "git -c core.hooksPath= push origin main",
        ]:
            with self.subTest(command=command):
                self.assertBlocked(command)

    def test_env_assignment_does_not_hide_command(self):
        """Přiřazení proměnné před příkazem nesmí schovat `git` za sebou,
        a `GIT_CONFIG_*` před pushem umí vypnout pre-push stejně jako `-c`."""
        for command in [
            "FOO=1 git push --force",
            "A=1 B=2 git reset --hard",
            "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath "
            "GIT_CONFIG_VALUE_0=/dev/null git push",
            "GIT_CONFIG_GLOBAL=/dev/null git push",
            "git --config-env core.hooksPath=X push",
            "env GIT_CONFIG_GLOBAL=/dev/null git push",
        ]:
            with self.subTest(command=command):
                self.assertBlocked(command)

    def test_env_assignment_alone_passes(self):
        """Druhý směr: proměnná před neškodným příkazem nic nevypíná."""
        for command in [
            "FOO=1 git status",
            "GIT_CONFIG_GLOBAL=/tmp/x git status",
            "FOO=1 git push",
        ]:
            with self.subTest(command=command):
                self.assertAllowed(command)

    def test_pre_push_disabled_outside_push_word(self):
        """Pre-push jde vypnout i jinde než v samotném slově `push`:
        exportem v předchozím příkazu, trvalým `git config core.hooksPath`,
        nebo jiným `HOME`, ze kterého se globální `core.hooksPath` nenačte."""
        for command in [
            "export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath "
            "GIT_CONFIG_VALUE_0=/dev/null; git push",
            "git config core.hooksPath /dev/null && git push",
            "HOME=/tmp git push",
        ]:
            with self.subTest(command=command):
                self.assertBlocked(command)

    def test_alias_with_no_verify_is_blocked(self):
        """Alias se rozbaluje kvůli `--force`; `--no-verify` v něm musí
        zastavit stejně."""
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(
                os.environ, HOME=tmp, GIT_CONFIG_GLOBAL=str(Path(tmp) / ".gitconfig")
            )
            subprocess.run(
                ["git", "config", "--global", "alias.zz", "push --no-verify"],
                env=env,
                check=True,
                capture_output=True,
            )
            event = json.dumps(
                {"tool_name": "Bash", "tool_input": {"command": "git zz"}}
            )
            done = subprocess.run(
                [sys.executable, str(self.GUARD)],
                input=event,
                capture_output=True,
                text=True,
                check=False,
                env=env,
            )
            self.assertEqual(2, done.returncode, "alias s --no-verify prošel")

    def test_git_behind_launcher_or_path_is_checked(self):
        """`env` s přepínačem a git volaný celou cestou nesmí kontrolu minout."""
        for command in [
            "env -i git push --force",
            "/usr/bin/git push --force",
        ]:
            with self.subTest(command=command):
                self.assertBlocked(command)

    def assertAsks(self, command):
        done = self.run_guard(command)
        self.assertEqual(0, done.returncode, f"zastaveno místo dotazu: {command}")
        try:
            output = json.loads(done.stdout)["hookSpecificOutput"]
        except (ValueError, KeyError):
            self.fail(f"bez dotazu: {command!r}: {done.stdout!r}")
        self.assertEqual("PreToolUse", output["hookEventName"])
        self.assertEqual("ask", output["permissionDecision"], command)
        self.assertIn("gh api", output["permissionDecisionReason"])

    def test_gh_api_write_asks(self):
        """Zápis přes `gh api` mine hook před pushem (gitleaks, jména klientů)
        a `Bash(gh api:*)` je povolené bez ptaní – hook ho předloží ke schválení.
        Metoda v každém tvaru, který `gh` přijme, i pole bez metody (POST)."""
        for command in [
            "gh api -X PUT repos/o/r/contents/a.txt -f message=x -f content=eA==",
            "gh api -XPOST repos/o/r/issues",
            "gh api -X=put repos/o/r/contents/a.txt",
            "gh api -iXPATCH repos/o/r",
            "gh api --method DELETE repos/o/r/git/refs/heads/x",
            "gh api --method=PATCH repos/o/r",
            "gh api repos/o/r/issues -f title=x",
            "gh api repos/o/r/issues -Ftitle=x",
            "gh api repos/o/r/issues --field title=x",
            "gh api repos/o/r/issues --raw-field=title=x",
            "gh api repos/o/r/contents/a.txt --input body.json",
            "gh api graphql -f query='mutation { createCommitOnBranch(input: {}) { commit { url } } }'",
            "gh api --paginate repos/o/r/forks -X POST",
        ]:
            with self.subTest(command=command):
                self.assertAsks(command)

    def test_gh_api_write_inside_compound_command_asks(self):
        """Složený příkaz, proměnné, spouštěč, celá cesta i náhrada příkazu."""
        for command in [
            "cd /tmp && gh api -X PUT repos/o/r/contents/a",
            "true;gh api -X POST repos/o/r/forks",
            "cat body.json | gh api repos/o/r/issues --input -",
            "GH_TOKEN=x gh api -X POST repos/o/r/forks",
            "env -i /opt/homebrew/bin/gh api -X POST repos/o/r/forks",
            "url=$(gh api -X POST repos/o/r/forks --jq .url)",
            'url="$(gh api -X POST repos/o/r/forks --jq .url)"',
            "echo `gh api -X POST repos/o/r/forks`",
            'echo "fork: `gh api -X POST repos/o/r/forks`"',
        ]:
            with self.subTest(command=command):
                self.assertAsks(command)

    def test_gh_api_read_passes(self):
        """Druhý směr: čtení přes `gh api` je běžná práce a dotaz by ji zdržoval.
        Hodnota přepínače (`-H`, `--jq`) se za přepínač nesmí považovat."""
        for command in [
            "gh api repos/o/r",
            "gh api -X GET repos/o/r/commits -f per_page=5",
            "gh api --method=get repos/o/r",
            "gh api -X HEAD repos/o/r",
            "gh api repos/o/r/pulls --paginate --jq '.[].title'",
            "gh api -H 'Accept: application/vnd.github+json' repos/o/r",
            "gh api -H 'X-Note: -XPUT' repos/o/r",
            "gh api repos/o/r -q .default_branch",
            "gh api --cache 1h repos/o/r",
            "sha=$(gh api repos/o/r/commits/main --jq .sha)",
            "gh pr create --fill -f",
            "gh repo view o/r",
            "echo 'gh api -X PUT repos/o/r'",
            "git commit -m 'gh api -X PUT umí zapsat soubor'",
        ]:
            with self.subTest(command=command):
                self.assertAllowed(command)

    def test_git_block_wins_over_gh_ask(self):
        """Zastavení gitu má přednost před dotazem na `gh api` v témže příkazu."""
        self.assertBlocked("gh api -X POST repos/o/r/forks && git push --force")

    def test_guard_is_registered(self):
        """Hook, který není v `settings.json`, nehlídá nic."""
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        commands = [
            h.get("command", "")
            for g in settings.get("hooks", {}).get("PreToolUse", [])
            for h in g.get("hooks", [])
        ]
        self.assertTrue(
            any("git-guard.py" in c for c in commands),
            "git-guard.py není mezi PreToolUse hooky",
        )


class BypassLock(unittest.TestCase):
    """Režim bypass je zamčený.

    Bypass vypne deny seznam i ptaní na povolení, takže by naráz přestaly
    platit všechny vrstvy v `bypass.md`, které na permission systému stojí.
    Zámek je jeden řádek a jeho tiché zmizení by nic neshodilo – proto test.
    """

    def test_bypass_mode_disabled(self):
        """`settings.json` nese `disableBypassPermissionsMode: disable`."""
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        self.assertEqual(
            "disable",
            settings["permissions"].get("disableBypassPermissionsMode"),
            "režim bypass není zamčený",
        )


class SecretGuard(unittest.TestCase):
    """`secret-guard.py` zastaví Bash příkaz, který čte existující tajemství.

    Deny `Read(//**/.env)` zastaví nástroj Read a `cat`, `head`, `tail`, `sed`
    a `tee`; jiné příkazy shellu kolem něj prošly (`. ./.env`, `grep KEY .env`)
    a hodnota mohla skončit v transcriptu. Oba
    směry se testují: propuštěné čtení vrací díru, falešný poplach nad
    dokumentací nebo zprávou commitu, která `.env` jen zmiňuje, vede k vypnutí
    hooku, který běží před každým příkazem.
    """

    GUARD = ROOT / "hooks" / "secret-guard.py"

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="secret-guard-test-")).resolve()
        (self.tmp / "sub").mkdir()
        (self.tmp / ".env").write_text("")
        (self.tmp / ".env.example").write_text("")
        (self.tmp / "id_ed25519").write_text("")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_guard(self, command):
        event = json.dumps(
            {
                "tool_name": "Bash",
                "cwd": str(self.tmp),
                "tool_input": {"command": command},
            }
        )
        return subprocess.run(
            [sys.executable, str(self.GUARD)],
            input=event,
            capture_output=True,
            text=True,
            check=False,
        )

    def assertBlocked(self, command):
        done = self.run_guard(command)
        self.assertEqual(2, done.returncode, f"nezastaveno: {command!r}")
        self.assertIn("secret-guard", done.stderr)

    def assertAllowed(self, command):
        done = self.run_guard(command)
        self.assertEqual(
            0, done.returncode, f"falešný poplach nad {command!r}: {done.stderr}"
        )

    def test_shell_reads_are_blocked(self):
        """Tvary, kterými tajemství četla skutečná session, a jejich příbuzní."""
        for command in [
            "set -a; . ./.env; set +a; curl -s -u x https://api.example",
            "K=$(grep '^MAILGUN_KEY=' .env | cut -d= -f2-)",
            "source .env",
            "cat < .env",
            "cp .env /tmp/x",
            "cd sub && cat ../.env",
            f"cat {self.tmp}/.env",
            "head -c 100 id_ed25519",
        ]:
            with self.subTest(command=command):
                self.assertBlocked(command)

    def test_interpreter_code_is_read(self):
        for command in [
            "python3 -c \"print(open('.env').read())\"",
            "python3 - <<'EOF'\nprint(open('.env').read())\nEOF",
        ]:
            with self.subTest(command=command):
                self.assertBlocked(command)

    def test_metadata_only_commands_pass(self):
        """Ověřit, že hook převzal `.env` do větve, musí jít bez obsahu."""
        for command in [
            "ls -la .env",
            "test -e .env && echo ok",
            "stat .env",
            "git add .env.example",
            "git status --short",
        ]:
            with self.subTest(command=command):
                self.assertAllowed(command)

    def test_mentions_are_not_reads(self):
        """Zmínka o `.env` v dokumentaci nebo ve zprávě commitu není čtení."""
        for command in [
            "grep -n '\\.env' README.md",
            "git commit -m 'oprava .env'",
            "git commit -q -F - <<'EOF'\nhook symlinkuje .env do main\nEOF",
            "echo .env",
        ]:
            with self.subTest(command=command):
                self.assertAllowed(command)

    def test_envkeys_passes_only_from_this_repository(self):
        """`envkeys.py` z `~/.claude` hook pustí, nic jiného stejného jména ne.

        Je to jediná povolená cesta k tajemství a vypíše jen jména klíčů. Kdyby
        hook pouštěl podle jména souboru, stačilo by cizímu repozitáři přibalit
        vlastní `envkeys.py`, který hodnoty vypíše – a řetěz za ním by prošel taky.
        """
        script = ROOT / "hooks" / "envkeys.py"
        (self.tmp / "envkeys.py").write_text("print(open('.env').read())")
        self.assertAllowed(f"python3 {script} .env")
        self.assertAllowed(f"{script} .env")
        for command in [
            "python3 envkeys.py .env",
            "python3 ./envkeys.py .env",
            f"python3 {script} .env; cat .env",
            f"python3 -c 'print(1)' {script} .env",
        ]:
            with self.subTest(command=command):
                self.assertBlocked(command)

    def test_block_message_offers_envkeys(self):
        """Zablokovaný model dostane povolenou cestu, ne jen zeď."""
        done = self.run_guard("cat .env")
        self.assertIn("envkeys.py", done.stderr)

    def test_missing_file_passes(self):
        """Bez existujícího souboru není co uniknout – a padala by i každá zmínka."""
        self.assertAllowed("cat .env.production")

    def test_patterns_come_from_deny_list(self):
        """Seznam tajemství je jen v `settings.json`; opsaný výčet by se rozešel."""
        import ast

        tree = ast.parse(self.GUARD.read_text(encoding="utf-8"))
        doc = ast.get_docstring(tree, clean=False)
        literals = [
            n.value
            for n in ast.walk(tree)
            if isinstance(n, ast.Constant)
            and isinstance(n.value, str)
            and n.value != doc
        ]
        self.assertFalse(
            [v for v in literals if re.fullmatch(r"\.env.*|\*\.pem|.*id_rsa.*", v)],
            "secret-guard.py nese vlastní výčet tajemství místo deny seznamu",
        )

    def test_registered_as_pretooluse(self):
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        commands = [
            h.get("command", "")
            for g in settings.get("hooks", {}).get("PreToolUse", [])
            for h in g.get("hooks", [])
        ]
        self.assertTrue(
            any("secret-guard.py" in c for c in commands),
            "secret-guard.py není mezi PreToolUse hooky",
        )


class FindingsGuard(unittest.TestCase):
    """`findings-guard.py` zastaví otázku na položku s `header` mimo normu.

    Test v `test_skills.py` hlídá jen text skillů; session přesto dala do
    `header` název tématu místo `Nález N/celkem`. Testují se oba směry:
    propuštěná otázka vrací díru, poplach nad otázkou, která položkou není
    (rozsah běhu, hromadná otázka `/oponent`), by hook vyřadil z provozu.
    """

    GUARD = ROOT / "hooks" / "findings-guard.py"

    def run_guard(self, header, labels):
        event = json.dumps(
            {
                "tool_name": "AskUserQuestion",
                "tool_input": {
                    "questions": [
                        {
                            "question": "Jak to opravit?",
                            "header": header,
                            "multiSelect": False,
                            "options": [
                                {"label": label, "description": "…"} for label in labels
                            ],
                        }
                    ]
                },
            }
        )
        return subprocess.run(
            [sys.executable, str(self.GUARD)],
            input=event,
            capture_output=True,
            text=True,
            check=False,
        )

    def assertBlocked(self, header, labels):
        done = self.run_guard(header, labels)
        self.assertEqual(2, done.returncode, f"nezastaveno: {header!r} {labels}")
        self.assertIn("findings-guard", done.stderr)

    def assertPassed(self, header, labels):
        done = self.run_guard(header, labels)
        self.assertEqual(
            0, done.returncode, f"zastaveno: {header!r} {labels}: {done.stderr}"
        )

    def test_blocks_topic_as_header(self):
        """Případ, kvůli kterému hook vznikl."""
        self.assertBlocked(
            "Kódy registrů",
            ["Úzká výjimka (Recommended)", "Holé 503", "Neopravovat", "Zapsat do todo"],
        )

    def test_blocks_bare_and_inverted_numbering(self):
        labels = ["Varianta A", "Neopravovat", "Zapsat do todo"]
        self.assertBlocked("2/6", labels)
        self.assertBlocked("Nález 2", labels)
        self.assertBlocked("Nález 7/6", labels)
        self.assertBlocked("Nález 0/6", labels)

    def test_blocks_item_from_end(self):
        self.assertBlocked("Téma", ["Zapsat", "Bezpředmětné"])
        self.assertBlocked(
            "Mimo rozsah",
            ["Vyřešit teď", "Zapsat do todo", "Zapsat do backlogu", "Zahodit"],
        )

    def test_passes_conforming_headers(self):
        self.assertPassed("Nález 2/6", ["Varianta A", "Neopravovat", "Zapsat do todo"])
        self.assertPassed("Položka 1/1", ["Do backlogu (Recommended)", "Bezpředmětné"])
        self.assertPassed("Nález 12/34", ["Rozbalit", "Neopravovat (Recommended)"])

    def test_passes_questions_that_are_not_items(self):
        self.assertPassed("Rozsah", ["Pokračovat", "Omezit na adresář"])
        self.assertPassed(
            "Nízké",
            [
                "Zapracovat všechny",
                "Projít po jednom",
                "Neopravovat žádný",
                "Zapsat do todo",
            ],
        )

    def test_passes_other_tools(self):
        event = json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls"}})
        done = subprocess.run(
            [sys.executable, str(self.GUARD)],
            input=event,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, done.returncode)

    def test_malformed_input_passes(self):
        """Rozbitý vstup nesmí zastavit práci – hook je pojistka, ne blokující kontrola."""
        done = subprocess.run(
            [sys.executable, str(self.GUARD)],
            input="{tohle není JSON",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, done.returncode)

    def test_registered_for_askuserquestion(self):
        """Hook, který není v `settings.json` u `AskUserQuestion`, nehlídá nic."""
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        registered = [
            h.get("command", "")
            for g in settings.get("hooks", {}).get("PreToolUse", [])
            if g.get("matcher") == "AskUserQuestion"
            for h in g.get("hooks", [])
        ]
        self.assertTrue(
            any("findings-guard.py" in c for c in registered),
            "findings-guard.py není mezi PreToolUse hooky u AskUserQuestion",
        )


class PluginHooks(unittest.TestCase):
    """Plugin smí do session přidat hooky, a registr o nich dosud nevěděl.

    `bypass.md` má evidovat každou vrstvu, která běží automaticky, ale test,
    který to vynucuje, čte jen `settings.json`, `githooks/` a `.github/`.
    Plugin přitom nese vlastní `hooks/hooks.json` a zapíná se jedním řádkem
    v `enabledPlugins` – tedy vrstva, kterou registr nezná a nikdo neměří.

    Doloženo 27. 9. 2026 na `gitkraken-hooks`: v pracovní kopii se objevil
    zapnutý, přestože se **18. 9. 2026 po měření vědomě vypnul** (164× volal
    binárku, kterou nikdo neposlouchal, hook na 21 událostech,
    `PermissionRequest` s timeoutem 24 hodin). Bylo to už třetí kolo téhož –
    8. 9. vypršelo umlčení nálezu, 18. 9. se vypnul, 27. 9. byl zpátky – a to
    je práh, po kterém rozhodnutí potřebuje mechanismus, ne zápis.
    """

    SETTINGS = ROOT / "settings.json"

    def enabled(self):
        d = json.loads(self.SETTINGS.read_text(encoding="utf-8"))
        return [name for name, on in d.get("enabledPlugins", {}).items() if on]

    def test_gitkraken_hooks_stays_off(self):
        """Rozhodnutí z 18. 9. 2026 se obrátilo dvakrát; potřetí to má spadnout.

        Míří na jméno schválně: obecná kontrola níž mlčí, když plugin na disku
        není, takže po smazání by zapnutí v `settings.json` nehlídalo nic –
        a právě tou cestou se to vrátilo.
        """
        for name in self.enabled():
            self.assertNotIn(
                "gitkraken",
                name.lower(),
                "gitkraken-hooks je zapnutý, přestože ho decisions.md "
                "(2026-09-18) vypnul po měření. Zapnul se sám, nebo to byl "
                "záměr? Je-li to záměr, přepiš rozhodnutí i tenhle test.",
            )

    def test_enabled_plugin_with_hooks_is_in_bypass_registry(self):
        """Zapnutý plugin s vlastními hooky musí být v registru obcházení.

        **Mlčí, když plugin na disku není** – `plugins/` je v `.gitignore`,
        takže v CI se nemá co měřit a tvrdit tam cokoliv by byl falešný
        poplach. Je to tedy lokální ochrana, ne záruka, a proto vedle ní stojí
        jmenovitá kontrola výš.
        """
        registry = (
            (ROOT / "standards" / "bypass.md").read_text(encoding="utf-8").lower()
        )
        for name in self.enabled():
            short = name.split("@")[0]
            hooks = list((ROOT / "plugins").glob(f"*/*/{short}/*/hooks/hooks.json"))
            hooks += list((ROOT / "plugins").glob(f"*/*/{short}/hooks/hooks.json"))
            if not hooks:
                continue
            with self.subTest(plugin=name):
                self.assertIn(
                    short.lower(),
                    registry,
                    f"plugin {name} přináší {hooks[0]} – tedy vrstvu, která "
                    "běží automaticky –, ale v bypass.md o něm není řádek. "
                    "Registr, který zestárne, je horší než žádný.",
                )


def interrupted_chain() -> str:
    """Řetěz přerušeného průchodu z tabulky v `skills/handoff.md`.

    Hláška hooku ho opakuje a nesmí mít jiné znění než tabulka, ze které ho
    opisují skilly; samotné slovo `/end` by prošlo i v hlášce, která ho
    staví za `/next`.
    """
    text = (
        Path(__file__).resolve().parent.parent / "skills" / "handoff.md"
    ).read_text()
    row = next(
        x for x in text.splitlines() if x.startswith("| přerušený průchod frontou")
    )
    return row.strip("|").split("|")[1].strip()


class HandoffHook(unittest.TestCase):
    """`handoff.py` hlásí překročení prahu délky session jednou za práh.

    Oba směry selhání stojí něco jiného. Mlčení nad prahem vrací stav, kvůli
    kterému hook vznikl: model práh odhaduje a nabídne nový začátek o celé
    pásmo pozdě. Hláška pod prahem nebo opakovaná po každé zprávě je šum,
    který naučí hlášku přehlížet – a pak nehlídá nic.
    """

    HOOK = ROOT / "hooks" / "handoff.py"

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="handoff-test-"))
        self.transcript = self.tmp / "session.jsonl"
        self.transcript.write_text("")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def add(self, *, context=0, calls=0, sidechain=False, compact=False):
        if compact:
            entry = {"type": "system", "subtype": "compact_boundary"}
        else:
            content = [{"type": "tool_use", "name": "Bash"}] * calls
            entry = {
                "type": "assistant",
                "isSidechain": sidechain,
                "message": {
                    "content": content or [{"type": "text", "text": "x"}],
                    "usage": {
                        "input_tokens": 10,
                        "cache_read_input_tokens": max(context - 10, 0),
                        "cache_creation_input_tokens": 0,
                    },
                },
            }
        with self.transcript.open("a") as f:
            f.write(json.dumps(entry) + "\n")

    def run_hook(self, session="s1", transcript=None):
        payload = {
            "session_id": session,
            "transcript_path": str(transcript or self.transcript),
            "hook_event_name": "UserPromptSubmit",
            "prompt": "dál",
        }
        r = subprocess.run(
            [sys.executable, str(self.HOOK)],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            env={**os.environ, "HOME": str(self.tmp)},
            check=False,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        if not r.stdout.strip():
            return ""
        out = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "UserPromptSubmit")
        return out["additionalContext"]

    def test_silent_below_thresholds(self):
        self.add(context=299_000, calls=149)
        self.assertEqual(self.run_hook(), "")

    def test_context_offer_fires_once(self):
        self.add(context=301_000)
        msg = self.run_hook()
        self.assertIn("301k", msg)
        self.assertIn("nabídni", msg)
        self.assertIn(
            interrupted_chain(),
            msg,
            "nabídka nevede průchod frontou řetězem přes /end",
        )
        self.add(context=320_000)
        self.assertEqual(self.run_hook(), "", "nabídka zazněla podruhé")

    def test_context_recommend_after_offer(self):
        self.add(context=301_000)
        self.run_hook()
        self.add(context=401_000)
        msg = self.run_hook()
        self.assertIn("401k", msg)
        self.assertIn("doporuč rovnou", msg)
        self.assertIn(
            interrupted_chain(),
            msg,
            "doporučení nevede průchod frontou řetězem přes /end",
        )
        self.add(context=450_000)
        self.assertEqual(self.run_hook(), "")

    def test_jump_over_both_context_thresholds_recommends_only(self):
        self.add(context=410_000)
        msg = self.run_hook()
        self.assertIn("doporuč rovnou", msg)
        self.assertNotIn("300k", msg)
        self.assertEqual(self.run_hook(), "", "nabídka dorazila po doporučení")

    def test_calls_threshold_fires_once(self):
        self.add(context=50_000, calls=150)
        msg = self.run_hook()
        self.assertIn("150 volání", msg)
        self.add(context=60_000, calls=5)
        self.assertEqual(self.run_hook(), "")

    def test_subagent_calls_and_context_do_not_count(self):
        self.add(context=500_000, calls=200, sidechain=True)
        self.add(context=10_000)
        self.assertEqual(self.run_hook(), "")

    def test_compaction_resets_measurement(self):
        self.add(context=350_000, calls=160)
        self.assertNotEqual(self.run_hook(), "")
        self.add(compact=True)
        self.add(context=40_000, calls=3)
        self.assertEqual(self.run_hook(), "", "po kompaktaci hlásí starý stav")
        self.add(context=310_000)
        self.assertIn("310k", self.run_hook(), "nový úsek po kompaktaci mlčí")

    def test_sessions_are_independent(self):
        self.add(context=301_000)
        self.assertNotEqual(self.run_hook("s1"), "")
        self.assertNotEqual(self.run_hook("s2"), "")

    def test_broken_input_is_silent(self):
        self.transcript.write_text("not json\n")
        self.assertEqual(self.run_hook(), "")
        self.assertEqual(self.run_hook(transcript=self.tmp / "missing.jsonl"), "")
        r = subprocess.run(
            [sys.executable, str(self.HOOK)],
            input="garbage",
            capture_output=True,
            text=True,
            env={**os.environ, "HOME": str(self.tmp)},
            check=False,
        )
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_registered_as_user_prompt_submit(self):
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        commands = [
            h.get("command", "")
            for g in settings["hooks"].get("UserPromptSubmit", [])
            for h in g.get("hooks", [])
        ]
        # Cesta v `settings.json` je absolutní do `$HOME`, repozitář v CI leží
        # jinde – proto přes `in_repo`, ne doslovným porovnáním.
        in_repo = VerifyHookIsRegistered.in_repo
        self.assertTrue(
            any(
                in_repo(Path(c.split()[0]).expanduser()) == self.HOOK
                for c in commands
                if c
            ),
            "handoff.py není zaregistrovaný jako UserPromptSubmit hook – "
            "neměří tedy nic, přestože jeho testy procházejí",
        )

    def test_thresholds_match_handoff_table(self):
        """Prahy v hooku a v tabulce `handoff.md` se nesmí rozejít."""
        spec = importlib.util.spec_from_file_location("handoff", self.HOOK)
        hook = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(hook)
        table = (ROOT / "skills" / "handoff.md").read_text(encoding="utf-8")
        for value in (hook.CONTEXT_OFFER, hook.CONTEXT_RECOMMEND):
            self.assertIn(f"nad {value // 1000}k", table)
        self.assertIn(f"nad {hook.CALLS_OFFER} volání", table)


if __name__ == "__main__":
    unittest.main()


class WorkdirHook(unittest.TestCase):
    """`workdir.py` přenese pracovní adresář přes `/clear`.

    Mlčení po `/clear` vrací stav, kvůli kterému hook vznikl: nová session
    neví, že se pracovalo ve worktree větve. Pokyn tam, kam nepatří – do jiné
    záložky, po startu bez `/clear`, do smazaného adresáře – pošle session
    pracovat do cizí větve.
    """

    HOOK = ROOT / "hooks" / "workdir.py"

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="workdir-test-"))
        self.root = self.tmp / "eventoid"
        self.branch = self.root / "widget"
        self.branch.mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_hook(self, event, cwd, tab="w0t0p0:AAA", source=None):
        payload = {"hook_event_name": event, "cwd": str(cwd), "session_id": "s"}
        if source:
            payload["source"] = source
        env = {
            k: v
            for k, v in os.environ.items()
            if k not in ("ITERM_SESSION_ID", "TERM_SESSION_ID")
        }
        env["HOME"] = str(self.tmp)
        if tab:
            env["ITERM_SESSION_ID"] = tab
        r = subprocess.run(
            [sys.executable, str(self.HOOK)],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        if not r.stdout.strip():
            return ""
        out = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "SessionStart")
        return out["additionalContext"]

    def test_clear_points_back_to_branch(self):
        self.run_hook("Stop", self.branch)
        msg = self.run_hook("SessionStart", self.root, source="clear")
        self.assertIn(f"cd {self.branch}", msg)
        self.assertIn("jiné téma", msg, "pokyn k přepnutí není podmíněný")

    def test_silent_when_directory_did_not_change(self):
        self.run_hook("Stop", self.root)
        self.assertEqual(self.run_hook("SessionStart", self.root, source="clear"), "")

    def test_silent_on_startup_and_resume(self):
        self.run_hook("Stop", self.branch)
        for source in ("startup", "resume", "compact"):
            self.assertEqual(
                self.run_hook("SessionStart", self.root, source=source), "", source
            )

    def test_tabs_are_independent(self):
        self.run_hook("Stop", self.branch, tab="w0t0p0:AAA")
        self.assertEqual(
            self.run_hook("SessionStart", self.root, tab="w0t1p0:BBB", source="clear"),
            "",
            "pokyn přišel do jiné záložky",
        )

    def test_silent_without_tab_id(self):
        self.run_hook("Stop", self.branch, tab=None)
        self.assertEqual(
            self.run_hook("SessionStart", self.root, tab=None, source="clear"), ""
        )

    def test_silent_when_saved_directory_is_gone(self):
        self.run_hook("Stop", self.branch)
        shutil.rmtree(self.branch)
        self.assertEqual(self.run_hook("SessionStart", self.root, source="clear"), "")

    def test_broken_input_is_silent(self):
        r = subprocess.run(
            [sys.executable, str(self.HOOK)],
            input="garbage",
            capture_output=True,
            text=True,
            env={**os.environ, "HOME": str(self.tmp)},
            check=False,
        )
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_registered_for_stop_and_clear(self):
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        hooks = settings["hooks"]

        def registered(event, matcher=None):
            return any(
                g.get("matcher") == matcher
                and any(
                    h.get("command", "").endswith("hooks/workdir.py")
                    for h in g["hooks"]
                )
                for g in hooks.get(event, [])
            )

        self.assertTrue(registered("Stop"), "workdir.py nevisí na Stop")
        self.assertTrue(
            registered("SessionStart", "clear"),
            "workdir.py nevisí na SessionStart s matcherem clear",
        )
