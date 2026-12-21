"""Testy nad sdíleným CI.

CI je jediná vrstva, která běží mimo tenhle stroj. Lokální `verify.sh` obejde
commit z jiného počítače, z GUI, s `--no-verify` i cizí fork – repozitář je
veřejný. Od 2. 10. 2026 je CI napsané jednou: `.github/workflows/contract.yml`
volají připnutý na SHA všechny projekty s kontraktem a lokální cestou i tenhle
repozitář (`verify.yml`). Dřív si ho každý projekt nesl v kopii a kopie se
rozešly – vlastní workflow tohohle repozitáře byl nakonec slabší než ty
v projektech.

Hlídá se tu, že nevznikl druhý parser kontraktu, že se příkazy neopsaly, že je
připnuté všechno, co si CI stahuje, že volání přes pohyblivý ref neprojde a že
runner umí zčervenat. Testy volajícího workflow v projektech jsou krátké a
leží v každém projektu zvlášť – hlídají jen to, co sdílený workflow zevnitř
uhlídat nemůže: spouštěče, oprávnění tokenu a připnutí.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REUSABLE = ROOT / ".github" / "workflows" / "contract.yml"
CALLER = ROOT / ".github" / "workflows" / "verify.yml"
RUNNER = ROOT / ".github" / "run-contract.sh"

#: Kroky, které do CI patří. Ne všechny klíče kontraktu: `dev` je watch server,
#: který nikdy neskončí, `cwd` není příkaz. Množinová rovnost s kontraktem by
#: v projektu s `dev` vyrobila falešný poplach – a falešný poplach je
#: u vynucovací vrstvy horší směr selhání než propuštěná chyba.
CI_STEPS = {
    "typecheck",
    "lint",
    "test",
    "build",
    "e2e",
    "audit",
    "coverage",
    "a11y",
    "perf",
    "mutation",
}


def without_comments(path):
    """Workflow bez komentářových řádků.

    Test nad celým souborem si uspokojí vlastní komentář: věta „volá
    `verify.sh --contract`“ v hlavičce vypadá při hledání řetězce stejně jako
    to volání. Doloženo mutačním ověřením – dvě poškození prošla, protože
    o nich mluvil komentář nad nimi.
    """
    text = path.read_text(encoding="utf-8")
    return "\n".join(r for r in text.splitlines() if not r.lstrip().startswith("#"))


class ReusableWorkflow(unittest.TestCase):
    """Sdílený workflow, který pouští kontrakt projektu."""

    WORKFLOW = REUSABLE

    def body(self):
        return without_comments(self.WORKFLOW)

    def test_is_callable(self):
        self.assertRegex(
            self.body(),
            r"(?m)^on:\n\s+workflow_call:",
            "workflow nejde volat z jiného repozitáře – chybí `on: workflow_call`",
        )

    def test_job_is_not_conditional(self):
        """Jen úroveň jobu (4 mezery). Krok smí být podmíněný legitimně –
        doinstalování nástrojů běží jen tam, kde projekt nějaké chce."""
        self.assertNotRegex(
            self.body(),
            r"(?m)^ {4}if:\s",
            "job je podmíněný `if:` – může se tiše přeskočit",
        )

    def test_does_not_swallow_failures(self):
        self.assertNotIn(
            "continue-on-error",
            self.body(),
            "krok nebo job má `continue-on-error` – selhání se spolkne",
        )

    def test_contract_read_via_verify_sh(self):
        self.assertRegex(
            self.body(),
            r'verify\.sh" --contract',
            "workflow nevolá `verify.sh --contract` – nevznikl tu druhý parser?",
        )

    def test_does_not_parse_contract(self):
        """Bílá listina místo černé: jméno zdroje kontraktu ve workflow nemá co
        dělat a do `contract.tsv` se zapisuje jedinkrát – tím, co vypsal
        `verify.sh`. Černou listinu řetězců obešel v projektu přidaný `awk`."""
        self.assertNotIn(
            "CLAUDE.md",
            self.body(),
            "workflow sahá na CLAUDE.md – kontrakt se čte jen přes verify.sh",
        )
        writes = len(re.findall(r'>\s*"?\$RUNNER_TEMP/contract\.tsv', self.body()))
        self.assertEqual(1, writes, f"do contract.tsv se zapisuje {writes}×")

    def test_tools_come_from_pinned_commit(self):
        """Jeden SHA v `uses:` připíná workflow i nástroje. Kdyby se klonovala
        hlava repozitáře, projekt by připnul workflow, ale `verify.sh` a runner
        by se mu pod rukama měnily."""
        body = self.body()
        self.assertRegex(body, r"WORKFLOW_SHA:\s*\$\{\{ job\.workflow_sha \}\}")
        self.assertRegex(
            body, r"WORKFLOW_REPOSITORY:\s*\$\{\{ job\.workflow_repository \}\}"
        )
        self.assertRegex(
            body,
            r'checkout --quiet "\$WORKFLOW_SHA"',
            "klon konfigurační vrstvy se nepřepíná na připnutý commit",
        )
        self.assertRegex(
            body,
            r'"\$HOME/\.claude/\.github/run-contract\.sh"',
            "runner se nebere z klonu připnutého commitu",
        )
        self.assertRegex(
            body,
            r'git clone --quiet "[^"]+" "\$HOME/\.claude"',
            "testy projektů nenajdou skripty z připnutého commitu v ~/.claude",
        )
        self.assertNotIn(
            "CLAUDE_CONFIG",
            body,
            "cestu ke konfigurační vrstvě nesmí přebíjet proměnná – semgrep ji "
            "hlásí jako vstup zvenku a testy projektů ji nepotřebují",
        )

    def test_drift_warning_watches_shared_scripts(self):
        """Varování „posuň SHA“ sleduje všechno, co projekt pouští z připnutého
        klonu – workflow, runner i skripty, které volají testy projektů.
        Co chybí, se do připnutého projektu nedostane a nic na to neupozorní."""
        found = re.search(
            r'log --oneline "\$WORKFLOW_SHA\.\.origin/HEAD" --(.*?)\| wc',
            self.body(),
            re.DOTALL,
        )
        self.assertIsNotNone(found, "nenašel jsem výčet sledovaných cest")
        watched = set(found.group(1).replace("\\", " ").split())
        tracked = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "--", ".github"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
        shared = {
            p for p in tracked if Path(p).name not in ("dependabot.yml", "verify.yml")
        }
        shared |= {"hooks/verify.sh", "skills/links.py", "skills/order.py"}
        self.assertEqual(set(), shared - watched, "tyhle cesty varování nesleduje")
        self.assertEqual(
            set(),
            {p for p in watched if not (ROOT / p).is_file()},
            "varování sleduje cestu, která neexistuje",
        )

    def test_moving_ref_is_rejected(self):
        """Volání přes `@main` musí CI shodit – měřeno spuštěním té podmínky."""
        m = re.search(
            r'ref="\$\{WORKFLOW_REF##\*@\}"\n(.*?\n\s+fi\n)', self.body(), re.S
        )
        self.assertIsNotNone(m, "kontrola pohyblivého ref se nenašla – změnil se tvar?")
        script = 'ref="${WORKFLOW_REF##*@}"\n' + m.group(1)
        cases = {
            (
                "jantichy/claude/.github/workflows/contract.yml@refs/heads/main",
                "jantichy/eventoid",
            ): 1,
            (
                "jantichy/claude/.github/workflows/contract.yml@v1",
                "jantichy/eventoid",
            ): 1,
            (
                "jantichy/claude/.github/workflows/contract.yml@" + "a" * 40,
                "jantichy/eventoid",
            ): 0,
            # Vlastní repozitář volá lokální cestou, tam je workflow i nástroj v témže commitu.
            (
                "jantichy/claude/.github/workflows/contract.yml@refs/heads/main",
                "jantichy/claude",
            ): 0,
        }
        for (ref, caller), expected in cases.items():
            with self.subTest(ref=ref[-20:], caller=caller):
                env = {
                    **os.environ,
                    "WORKFLOW_REF": ref,
                    "WORKFLOW_REPOSITORY": "jantichy/claude",
                    "CALLER": caller,
                }
                done = subprocess.run(
                    ["sh", "-c", script],
                    env=env,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    check=False,
                )
                self.assertEqual(expected, done.returncode, done.stdout + done.stderr)

    def test_downloads_are_pinned(self):
        """Co si CI stahuje mimo `uses:`, musí mít konkrétní verzi."""
        body = self.body()
        for url in re.findall(
            r"https://github\.com/[\w.-]+/[\w.-]+/releases/download/(\S+)", body
        ):
            with self.subTest(url=url[:60]):
                self.assertNotIn(
                    "latest", url, "vydání se stahuje z pohyblivého `latest`"
                )
        versions = re.findall(
            r"^\s*([A-Z][A-Z0-9_]*_VERSION):\s*(\S+)", body, re.MULTILINE
        )
        self.assertTrue(versions, "žádná proměnná s verzí – přesunula se jinam?")
        for name, value in versions:
            with self.subTest(variable=name):
                self.assertNotRegex(
                    value, r"^(latest|main|\$)", f"verze v `{name}` není konkrétní"
                )
        for package in re.findall(r"pip install[^\n]*", body):
            for token in package.replace("pip install", "").split():
                if token.startswith("-"):
                    continue
                name = re.sub(r"[=<>!~].*$", "", token)
                if not re.fullmatch(r"[A-Za-z][\w.-]*", name):
                    continue
                with self.subTest(package=name):
                    self.assertRegex(
                        package,
                        rf"{re.escape(name)}==[\d.]+",
                        f"balíček `{name}` se instaluje bez připnuté verze",
                    )

    def test_actions_pinned_to_commit(self):
        uses = re.findall(r"^\s*-?\s*uses:\s*(\S+)", self.body(), re.M)
        self.assertTrue(uses, "workflow nepoužívá žádnou akci – opravdu?")
        for u in uses:
            with self.subTest(uses=u):
                self.assertRegex(
                    u, r"@[0-9a-f]{40}$", f"akce `{u}` není připnutá na commit"
                )

    def test_checkout_fetches_full_history(self):
        self.assertRegex(
            self.body(),
            r"fetch-depth:\s*0",
            "checkout nestahuje celou historii – gitleaks by hledal v mělkém klonu",
        )

    def test_security_steps_are_present(self):
        for step, invocation in (
            ("gitleaks", '"$RUNNER_TEMP/gitleaks" detect'),
            ("semgrep", 'semgrep $(cat "$RUNNER_TEMP/semgrep.args") --error'),
        ):
            with self.subTest(step=step):
                self.assertIn(
                    invocation, self.body(), f"ve workflow se nespouští krok {step}"
                )
        self.assertNotRegex(
            self.body(),
            r"semgrep \$\(cat [^\n]*--quiet",
            "semgrep s `--quiet` nerozliší nulu nálezů od nuly prohledaných souborů",
        )
        self.assertNotRegex(
            self.body(),
            r"--config[ =]+p/",
            "sada pravidel z registru není připnutá – CI zčervená bez změny v projektu",
        )

    def test_does_not_copy_commands(self):
        """Kdyby se příkaz z kontraktu do workflow opsal, změna kontraktu by ho minula."""
        v = subprocess.run(
            [str(ROOT / "hooks" / "verify.sh"), "--contract", str(ROOT)],
            capture_output=True,
            text=True,
            check=False,
            stdin=subprocess.DEVNULL,
        )
        self.assertEqual(v.returncode, 0, v.stderr)
        commands = [r.split("\t", 1)[1] for r in v.stdout.splitlines() if "\t" in r]
        self.assertTrue(commands, "z kontraktu se nepřečetl jediný příkaz")

        def squeeze(text):
            return " ".join(text.split())

        body = squeeze(self.body() + "\n" + without_comments(CALLER))
        for command in commands:
            if command.strip() == "-":
                continue
            with self.subTest(command=command[:40]):
                self.assertNotIn(
                    squeeze(command),
                    body,
                    "workflow má příkaz opsaný, místo aby ho četl z kontraktu",
                )

    def test_runner_runs_ci_steps(self):
        text = RUNNER.read_text(encoding="utf-8")
        m = re.search(r'^steps="([a-z0-9 ]+)"$', text, re.MULTILINE)
        self.assertIsNotNone(m, "v runneru se nenašel výčet kroků – změnil se tvar?")
        self.assertIn("for key in $steps; do", text, "smyčka nejde přes výčet kroků")
        self.assertEqual(
            set(m.group(1).split()),
            CI_STEPS,
            "výčet kroků v CI se rozešel se seznamem v testu",
        )

    def test_runner_honors_cwd(self):
        body = RUNNER.read_text(encoding="utf-8")
        self.assertRegex(
            body, r"cwd=\$\(.*contract", "runner klíč cwd nečte z kontraktu"
        )
        self.assertRegex(
            body,
            r'if \[ -n "\$cwd" \]; then\s*\n\s*cd "\$cwd"',
            "runner nemění adresář podle cwd jednou podmínkou `[ -n ]`",
        )


MERGE = ROOT / ".github" / "workflows" / "automerge.yml"
HEAD = "c" * 40


def dependency(update, prev, new="9.9.9", name="actions/checkout"):
    """Jedna položka `updated-dependencies-json` z `dependabot/fetch-metadata`."""
    return {
        "dependencyName": name,
        "updateType": f"version-update:semver-{update}" if update else None,
        "prevVersion": prev,
        "newVersion": new,
    }


class MergeWorkflow(unittest.TestCase):
    """Sdílený workflow, který slučuje PR od Dependabotu za zeleným CI.

    Rozhodnutí, co se sloučí, se měří spuštěním kroku s podvrženým `gh` –
    textová kontrola by nepoznala, že krok slučuje i major verzi.
    """

    WORKFLOW = MERGE

    def doc(self):
        sys.path.insert(0, str(ROOT / ".github"))
        try:
            import caller
        finally:
            sys.path.pop(0)
        return caller.parse(self.WORKFLOW.read_text(encoding="utf-8"))

    def job(self):
        return self.doc()["jobs"]["automerge"]

    def test_is_callable(self):
        self.assertEqual({"workflow_call": None}, self.doc()["on"])

    def test_runs_only_on_dependabot_pull_request(self):
        """Podmínku nese volaný workflow, ne volající job – ten je bez `if`."""
        condition = self.job().get("if", "")
        self.assertIn("github.event_name == 'pull_request'", condition)
        self.assertIn(
            "github.event.pull_request.user.login == 'dependabot[bot]'", condition
        )
        self.assertNotIn("||", condition, "podmínka se dá splnit i jinak")

    def test_actions_pinned_to_commit(self):
        uses = [s["uses"] for s in self.job()["steps"] if "uses" in s]
        self.assertTrue(uses, "workflow nepoužívá fetch-metadata – opravdu?")
        for u in uses:
            with self.subTest(uses=u):
                self.assertRegex(u, r"@[0-9a-f]{40}$", f"akce `{u}` není připnutá")

    def test_values_from_pull_request_are_not_shell(self):
        """Název PR píše Dependabot z changelogu cizího balíčku – vložený
        výrazem do `run` by byl shell."""
        for step in self.job()["steps"]:
            self.assertNotIn("${{", step.get("run", ""), step.get("name"))

    def merge_step(self):
        steps = [s for s in self.job()["steps"] if "gh pr merge" in s.get("run", "")]
        self.assertEqual(1, len(steps), "krok se sloučením se nenašel")
        return steps[0]["run"]

    def run_step(self, dependencies, failure=""):
        """Pustí krok se sloučením; vrátí kód, výstup a argumenty volání `gh`.

        Neprázdné `failure` podvržený `gh` vypíše na stderr a skončí chybou."""
        self.assertIsNotNone(shutil.which("jq"), "krok potřebuje jq")
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp) / "gh"
            stub.write_text(
                '#!/bin/sh\nprintf "%s\\n" "$@" > "$GH_LOG"\n'
                'if [ -n "$GH_FAIL" ]; then printf "%s\\n" "$GH_FAIL" >&2; exit 1; fi\n',
                encoding="utf-8",
            )
            stub.chmod(0o755)
            log = Path(tmp) / "gh.log"
            done = subprocess.run(
                ["sh", "-c", self.merge_step()],
                env={
                    **os.environ,
                    "PATH": f"{tmp}{os.pathsep}{os.environ['PATH']}",
                    "GH_LOG": str(log),
                    "GH_FAIL": failure,
                    "DEPENDENCIES": dependencies,
                    "PR_NUMBER": "7",
                    "PR_TITLE": 'Bump "x" $(touch pwned)',
                    "HEAD_SHA": HEAD,
                    "GITHUB_REPOSITORY": "owner/project",
                },
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertFalse((Path(tmp) / "pwned").exists(), "název PR se spustil")
            args = (
                log.read_text(encoding="utf-8").splitlines() if log.exists() else None
            )
        return done.returncode, done.stdout + done.stderr, args

    def test_merges_only_patch_and_minor_from_one_up(self):
        """Patch a minor se sloučí; major, minor pod 1.0 (podle semver zlomová),
        neznámý typ a prázdná metadata ne – a úloha přitom zůstane zelená."""
        import json

        cases = {
            "patch": ([dependency("patch", "7.0.0")], True),
            "patch pod 1.0": ([dependency("patch", "0.4.1")], True),
            "minor": ([dependency("minor", "7.0.0")], True),
            "minor s v": ([dependency("minor", "v7.0.0")], True),
            "minor pod 1.0": ([dependency("minor", "0.27.4")], False),
            "minor bez verze": ([dependency("minor", None)], False),
            "major": ([dependency("major", "6.3.0")], False),
            "neznámý typ": ([dependency(None, "7.0.0")], False),
            "skupina s major": (
                [dependency("patch", "1.0.0"), dependency("major", "2.0.0", name="b")],
                False,
            ),
            "prázdný seznam": ([], False),
        }
        for name, (deps, merged) in cases.items():
            with self.subTest(case=name):
                code, out, args = self.run_step(json.dumps(deps))
                self.assertEqual(0, code, out)
                if merged:
                    self.assertIsNotNone(args, f"nesloučilo se: {out}")
                    self.assertIn("--merge", args)
                    head = args[args.index("--match-head-commit") + 1]
                    self.assertEqual(
                        HEAD, head, "slučuje se jiný commit než otestovaný"
                    )
                else:
                    self.assertIsNone(args, f"sloučilo se: {args}")
                    self.assertIn("::notice::", out, "nesloučení neřeklo proč")
        code, out, args = self.run_step("")
        self.assertEqual((0, None), (code, args), "prázdná metadata " + out)

    def test_expected_merge_failures_stay_green(self):
        """Konflikt a posunutou hlavu PR přeskládá Dependabot a sloučí další běh –
        úloha je zelená s notice; každá jiná chyba `gh` zůstane červená."""
        import json

        patch = json.dumps([dependency("patch", "7.0.0")])
        cases = {
            "konflikt": (
                "GraphQL: Pull Request has merge conflicts (mergePullRequest)",
                0,
            ),
            "posunutá hlava": (
                "GraphQL: Head branch was modified. Review and try the merge"
                " again. (mergePullRequest)",
                0,
            ),
            "jiná chyba": ("HTTP 403: Resource not accessible by integration", 1),
        }
        for name, (failure, expected) in cases.items():
            with self.subTest(case=name):
                code, out, args = self.run_step(patch, failure)
                self.assertIsNotNone(args, "gh se nezavolal")
                self.assertEqual(expected, code, out)
                self.assertIn(failure, out, "výstup gh se nevypsal")
                if expected == 0:
                    self.assertIn("::notice::", out, "zelená neřekla proč")
                else:
                    self.assertNotIn("::notice::", out, out)
        code, out, _ = self.run_step(patch)
        self.assertEqual(0, code, out)
        self.assertNotIn("::notice::", out, "úspěšné sloučení hlásí notice")


IGNORE_CHECK = ROOT / ".github" / "gitleaksignore.py"


class GitleaksExceptions(unittest.TestCase):
    """Otisky výjimek gitleaks – tenhle repozitář i každý projekt, který je vede.

    Kontrolu drží `.github/gitleaksignore.py`; projekty ji pouštějí ze svých
    testů, takže tady se měří ona, ne její kopie.
    """

    def run_check(self, root):
        done = subprocess.run(
            [sys.executable, str(IGNORE_CHECK), str(root)],
            capture_output=True,
            text=True,
            check=False,
        )
        return done.returncode, done.stdout + done.stderr

    def test_own_exceptions_pass(self):
        code, out = self.run_check(ROOT)
        self.assertEqual(0, code, out)

    def run_cases(self, repo, cases):
        ignore = repo / ".gitleaksignore"
        for name, (text, expected) in cases.items():
            with self.subTest(case=name):
                if text is None:
                    ignore.unlink(missing_ok=True)
                else:
                    ignore.write_text(text, encoding="utf-8")
                code, out = self.run_check(repo)
                self.assertEqual(expected, code, out)

    def test_checker_rejects_and_accepts(self):
        """Oba směry selhání, i tou cestou, kterou chybu udělá přejmenování."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            leak_git(repo, "init", "-q")
            (repo / "archive").mkdir()
            (repo / "archive" / "a.md").write_text("1\n2\n3\n", encoding="utf-8")
            sha = leak_commit(repo, ".", "a")
            # Souborový systém macOS nerozlišuje velikost písmen: přes mezikrok.
            leak_git(repo, "mv", "archive", "tmp")
            leak_git(repo, "mv", "tmp", "Archive")
            leak_commit(repo, None, "přejmenování")
            (repo / "Archive" / "a.md").write_text("1\n", encoding="utf-8")
            leak_commit(repo, ".", "zkrácení")
            leak_git(repo, "rm", "-q", "Archive/a.md")
            leak_commit(repo, None, "smazání")
            self.run_cases(
                repo,
                {
                    "bez souboru výjimek": (None, 0),
                    "komentář a prázdný řádek": ("# x\n\n", 0),
                    "historická cesta": (f"{sha}:archive/a.md:generic-api-key:3\n", 0),
                    "cesta přepsaná přejmenováním": (
                        f"{sha}:Archive/a.md:generic-api-key:3\n",
                        1,
                    ),
                    "řádek za koncem souboru": (
                        f"{sha}:archive/a.md:generic-api-key:4\n",
                        1,
                    ),
                    "neexistující commit": (
                        "0" * 40 + ":archive/a.md:generic-api-key:1\n",
                        1,
                    ),
                    "chybí číslo řádku": (f"{sha}:archive/a.md:generic-api-key\n", 1),
                    # Gitleaks v režimu git uplatní otisk bez commitu na celou
                    # historii, takže smazaný soubor ho dál potřebuje.
                    "bez commitu, soubor smazaný": (
                        "Archive/a.md:generic-api-key:1\n",
                        0,
                    ),
                    "bez commitu, řádek jen ve starší verzi": (
                        "Archive/a.md:generic-api-key:3\n",
                        0,
                    ),
                    "bez commitu, cesta před přejmenováním": (
                        "archive/a.md:generic-api-key:2\n",
                        0,
                    ),
                    "bez commitu, řádek nikde": ("Archive/a.md:generic-api-key:4\n", 1),
                    "bez commitu, soubor nikdy nebyl": (
                        "gone/a.md:generic-api-key:1\n",
                        1,
                    ),
                },
            )

    def test_bare_fingerprint_in_working_tree(self):
        """Otisk bez commitu ze skenu bez gitu – soubor jen v pracovním stromu."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            leak_git(repo, "init", "-q")
            (repo / "new.txt").write_text("1\n2\n", encoding="utf-8")
            self.run_cases(
                repo,
                {
                    "soubor v pracovním stromu": ("new.txt:generic-api-key:2\n", 0),
                    "řádek za koncem": ("new.txt:generic-api-key:3\n", 1),
                },
            )

    def test_commit_must_be_reachable(self):
        """Commit po `--amend` v repozitáři zůstal, gitleaks ho ale neprojde."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            leak_git(repo, "init", "-q", "-b", "main")
            (repo / "a.txt").write_text("1\n", encoding="utf-8")
            old = leak_commit(repo, ".", "a")
            leak_git(repo, "commit", "-q", "--amend", "-m", "a2")
            # Každý další commit vzniká na odpojeném HEAD, takže ho drží jen
            # jeden druh odkazu.
            leak_git(repo, "checkout", "-q", "--detach", "main")
            (repo / "b.txt").write_text("1\n", encoding="utf-8")
            tagged = leak_commit(repo, ".", "b")
            leak_git(repo, "tag", "t")
            leak_git(repo, "checkout", "-q", "--detach", "main")
            (repo / "c.txt").write_text("1\n", encoding="utf-8")
            remote = leak_commit(repo, ".", "c")
            leak_git(repo, "update-ref", "refs/remotes/origin/feat", remote)
            leak_git(repo, "checkout", "-q", "--detach", "main")
            (repo / "d.txt").write_text("1\n", encoding="utf-8")
            detached = leak_commit(repo, ".", "d")
            self.run_cases(
                repo,
                {
                    "commit po --amend": (f"{old}:a.txt:generic-api-key:1\n", 1),
                    "commit jen ve značce": (f"{tagged}:b.txt:generic-api-key:1\n", 0),
                    "commit jen ve sledované větvi": (
                        f"{remote}:c.txt:generic-api-key:1\n",
                        0,
                    ),
                    # Klon v CI stojí u pull requestu na odpojeném HEAD.
                    "commit jen v odpojeném HEAD": (
                        f"{detached}:d.txt:generic-api-key:1\n",
                        0,
                    ),
                },
            )

    def test_sha256_repository(self):
        """Repozitář se SHA-256 má v otisku 64místný commit."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            leak_git(repo, "init", "-q", "--object-format=sha256")
            (repo / "a.txt").write_text("1\n2\n", encoding="utf-8")
            sha = leak_commit(repo, ".", "a")
            self.assertEqual(64, len(sha))
            self.run_cases(
                repo,
                {
                    "platný otisk": (f"{sha}:a.txt:generic-api-key:2\n", 0),
                    "řádek za koncem": (f"{sha}:a.txt:generic-api-key:3\n", 1),
                    "zkrácený commit": (f"{sha[:50]}:a.txt:generic-api-key:2\n", 1),
                },
            )


def leak_git(repo, *args):
    """Git v zkušebním repozitáři výjimek, s identitou pro commit."""
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
        env={
            **os.environ,
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@example.com",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@example.com",
        },
    ).stdout


def leak_commit(repo, add, message):
    """Commit (s `git add add`, je-li dané); vrátí jeho sha."""
    if add:
        leak_git(repo, "add", add)
    leak_git(repo, "commit", "-q", "-m", message)
    return leak_git(repo, "rev-parse", "HEAD").strip()


CALLER_CHECK = ROOT / ".github" / "caller.py"


def check_caller(path):
    """Pustí sdílenou kontrolu volajícího workflow, jak ji pouštějí projekty."""
    done = subprocess.run(
        [sys.executable, str(CALLER_CHECK), str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    return done.returncode, done.stdout + done.stderr


def git(root, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def project_workflow(base, name, text, content):
    """Projekt v `base/name` s `verify.yml` v gitu; obsahový nese v gitu
    soubor v `.tests/`."""
    root = Path(base) / name
    workflows = root / ".github" / "workflows"
    workflows.mkdir(parents=True)
    path = workflows / "verify.yml"
    path.write_bytes(text.encode("utf-8"))
    git(root, "init", "-q")
    if content:
        (root / ".tests").mkdir()
        (root / ".tests" / "test_docs.py").write_text("", encoding="utf-8")
        git(root, "add", ".tests")
    return path


SHA = "0ea33c8d6937a237ae6487cea7cc27a9043acc1a"
PERM = "permissions:\n  contents: read\n"
JOB = f"jobs:\n  contract:\n    uses: jantichy/claude/.github/workflows/contract.yml@{SHA}\n"
DAILY = "on:\n  schedule:\n    - cron: '17 4 * * *'\n  workflow_dispatch:\n"
PUSH = "on:\n  push:\n  pull_request:\n  workflow_dispatch:\n"
UNKNOWN = "zápis, který kontrola nezná"


def daily_with(cron):
    return f"on:\n  schedule:\n    - cron: {cron}\n  workflow_dispatch:\n" + PERM + JOB


def job_with(lines, on=PUSH):
    """Volání contract.yml, nad kterým stojí v jobu `lines`."""
    return on + PERM + "jobs:\n  contract:\n" + lines + JOB.split("\n", 2)[2]


#: Případy z nezávislé zkoušky (`research/bypass/ci.md`) a jejich protějšky:
#: popis → (obsahový projekt?, verify.yml, návratový kód, úryvek hlášky).
#: Kód je napsaný přímo – co YAML znamená, rozhodl člověk, ne parser.
NOTATION = {
    # Platné zápisy, které regulární výrazy odmítaly – falešné poplachy.
    "obsah: denní běh": (True, "name: K\n" + DAILY + PERM + JOB, 0, ""),
    "vývoj: běh po pushi": (False, "name: K\n" + PUSH + PERM + JOB, 0, ""),
    "cron s komentářem za uvozovkou": (True, daily_with("'17 4 * * *' # denně"), 0, ""),
    "cron bez uvozovek s komentářem": (True, daily_with("17 4 * * * # denně"), 0, ""),
    "cron ve dvojitých uvozovkách": (True, daily_with('"17 4 * * *"'), 0, ""),
    # Cron, který neběží jednou denně mimo celou hodinu, nebo neběží vůbec.
    "cron v celou hodinu": (True, daily_with("'0 0 * * *'"), 1, "minuta"),
    "cron každou minutu": (True, daily_with("'* * * * *'"), 1, "minuta"),
    "cron každou minutu jedné hodiny": (True, daily_with("'* 4 * * *'"), 1, "minuta"),
    "cron s krokem v minutě": (True, daily_with("'*/30 4 * * *'"), 1, "minuta"),
    "cron s minutou 60": (True, daily_with("'60 4 * * *'"), 1, "minuta"),
    "cron s nečitelnou minutou": (True, daily_with("'x y * * *'"), 1, "minuta"),
    "cron s hodinou 25": (True, daily_with("'17 25 * * *'"), 1, "hodina"),
    "cron dvakrát denně výčtem": (True, daily_with("'17 4,16 * * *'"), 1, "hodina"),
    "cron s krokem v hodině": (True, daily_with("'17 */2 * * *'"), 1, "hodina"),
    "cron se čtyřmi poli": (True, daily_with("'17 4 * *'"), 1, "pět polí"),
    "cron s krokem ve dni": (True, daily_with("'17 4 */1 * *'"), 1, "každý den"),
    "cron s rozsahem dnů v týdnu": (True, daily_with("'17 4 * * 0-6'"), 1, "každý den"),
    "cron v minutu 1 a hodinu 0": (True, daily_with("'1 0 * * *'"), 0, ""),
    "cron v minutu 59 a hodinu 23": (True, daily_with("'59 23 * * *'"), 0, ""),
    "dva denní crony": (
        True,
        "on:\n  schedule:\n    - cron: '17 4 * * *'\n    - cron: '17 16 * * *'\n"
        "  workflow_dispatch:\n" + PERM + JOB,
        0,
        "",
    ),
    "seznam cronů na úrovni klíče": (
        True,
        "on:\n  schedule:\n  - cron: '17 4 * * *'\n  workflow_dispatch:\n" + PERM + JOB,
        0,
        "",
    ),
    "odsazení po čtyřech mezerách": (
        True,
        "on:\n    schedule:\n        - cron: '17 4 * * *'\n    workflow_dispatch:\n"
        "permissions:\n    contents: read\njobs:\n    contract:\n"
        f"        uses: jantichy/claude/.github/workflows/contract.yml@{SHA}\n",
        0,
        "",
    ),
    "prázdný řádek v denním `on:`": (
        True,
        "on:\n  schedule:\n    - cron: '17 4 * * *'\n\n  workflow_dispatch:\n"
        + PERM
        + JOB,
        0,
        "",
    ),
    "prázdný řádek mezi push a pull_request": (
        False,
        "on:\n  push:\n\n  pull_request:\n" + PERM + JOB,
        0,
        "",
    ),
    "mezera za `on:`": (True, DAILY.replace("on:", "on: ", 1) + PERM + JOB, 0, ""),
    "komentář za `on:`": (
        True,
        DAILY.replace("on:", "on: # spouštěče", 1) + PERM + JOB,
        0,
        "",
    ),
    "komentář za SHA": (True, DAILY + PERM + JOB[:-1] + " # main 2026-12-21\n", 0, ""),
    "`uses` v uvozovkách": (
        True,
        DAILY + PERM + JOB.replace("uses: ", "uses: '")[:-1] + "'\n",
        0,
        "",
    ),
    "komentář za `contents: read`": (
        True,
        DAILY + "permissions:\n  contents: read # jen čtení\n" + JOB,
        0,
        "",
    ),
    "jiný klíč před `contents: read`": (
        True,
        DAILY + "permissions:\n  actions: read\n  contents: read\n" + JOB,
        0,
        "",
    ),
    "CRLF": (True, ("name: K\n" + DAILY + PERM + JOB).replace("\n", "\r\n"), 0, ""),
    "BOM na začátku": (True, "\ufeff" + DAILY + PERM + JOB, 0, ""),
    "`---` na začátku jediného dokumentu": (True, "---\n" + DAILY + PERM + JOB, 0, ""),
    "`on` jako blokový seznam": (
        False,
        "on:\n  - push\n  - pull_request\n" + PERM + JOB,
        0,
        "",
    ),
    "`uses:` a `if:` uvnitř `run: |` jiného jobu": (
        False,
        PUSH
        + PERM
        + JOB
        + "  docs:\n    runs-on: ubuntu-latest\n    steps:\n      - run: |\n"
        "          if: false\n          contents: write\n",
        0,
        "",
    ),
    # Zúžené nebo chybějící spouštěče, které regulární výrazy propouštěly.
    "filtr za prázdným řádkem": (
        False,
        "on:\n  push:\n  pull_request:\n\n    branches:\n      - nikdy\n" + PERM + JOB,
        1,
        "zúžený filtrem `branches:`",
    ),
    "obsah: push a pull_request bez filtru, k tomu týdenní cron": (
        True,
        "on:\n  push:\n  pull_request:\n  schedule:\n    - cron: '17 4 * * 1'\n"
        + PERM
        + JOB,
        0,
        "",
    ),
    "obsah: push a pull_request bez filtru, denní cron bez ručního spuštění": (
        True,
        "on:\n  push:\n  pull_request:\n  schedule:\n    - cron: '17 4 * * *'\n"
        + PERM
        + JOB,
        0,
        "",
    ),
    "obsah: zúžený push a týdenní cron": (
        True,
        "on:\n  push:\n    branches:\n      - main\n  pull_request:\n  schedule:\n"
        "    - cron: '17 4 * * 1'\n  workflow_dispatch:\n" + PERM + JOB,
        1,
        "každý den",
    ),
    "obsah: zúžený push a denní cron": (
        True,
        "on:\n  push:\n    branches:\n      - main\n  pull_request:\n  schedule:\n"
        "    - cron: '17 4 * * *'\n  workflow_dispatch:\n" + PERM + JOB,
        0,
        "",
    ),
    "`pull_request` jen při zavření PR": (
        False,
        "on:\n  push:\n  pull_request:\n    types:\n      - closed\n" + PERM + JOB,
        1,
        "zúžený filtrem `types:`",
    ),
    "`pull_request` jen při štítku, flow seznam": (
        False,
        "on:\n  push:\n  pull_request:\n    types: [labeled]\n" + PERM + JOB,
        1,
        UNKNOWN,
    ),
    "filtr jako flow seznam": (
        False,
        "on:\n  push:\n  pull_request:\n\n    branches: [nikdy]\n" + PERM + JOB,
        1,
        UNKNOWN,
    ),
    "filtr s klíčem v uvozovkách": (
        False,
        "on:\n  push:\n    'branches': [nikdy]\n  pull_request:\n" + PERM + JOB,
        1,
        UNKNOWN,
    ),
    "filtr přes kotvu a alias": (
        False,
        "env: &f\n  branches: nikdy\non:\n  push: *f\n  pull_request: *f\n"
        + PERM
        + JOB,
        1,
        UNKNOWN,
    ),
    "`push` zanořený pod `inputs`": (
        False,
        "on:\n  workflow_dispatch:\n    inputs:\n      push:\n        description: x\n"
        "      pull_request:\n        description: y\n" + PERM + JOB,
        1,
        "nespouští se na push",
    ),
    "obsah: cron jen v `description: |`": (
        True,
        "on:\n  workflow_dispatch:\n    inputs:\n      schedule:\n"
        "        description: |\n          - cron: '17 4 * * *'\n" + PERM + JOB,
        1,
        "nespouští se na push",
    ),
    "obsah: skutečný cron s klíčem v uvozovkách": (
        True,
        "on:\n  schedule:\n    - \"cron\": '0 0 1 1 *'\n  workflow_dispatch:\n"
        "    inputs:\n      x:\n        description: |\n          - cron: '17 4 * * *'\n"
        + PERM
        + JOB,
        1,
        UNKNOWN,
    ),
    "`on` jako flow seznam": (
        False,
        "on: [push, pull_request]\n" + PERM + JOB,
        1,
        UNKNOWN,
    ),
    "`on` v uvozovkách": (
        False,
        "'on':\n  push:\n  pull_request:\n" + PERM + JOB,
        1,
        UNKNOWN,
    ),
    "`on` uvedené dvakrát": (
        False,
        "on:\n  push:\n  pull_request:\n" + PERM + JOB + "on:\n  workflow_dispatch:\n",
        1,
        "`on` uvedený dvakrát",
    ),
    "druhý dokument za `---`": (
        False,
        "on:\n  workflow_dispatch:\n---\n" + PUSH + PERM + JOB,
        1,
        UNKNOWN,
    ),
    "`on: push` bez pull_request": (
        False,
        "on: push\n" + PERM + JOB,
        1,
        "pull_request",
    ),
    # Volání, podmínka a oprávnění podle struktury, ne podle odsazení.
    "volání jen v `run: |`": (
        False,
        PUSH
        + PERM
        + "jobs:\n  contract:\n    runs-on: ubuntu-latest\n    steps:\n      - run: |\n"
        f"          uses: jantichy/claude/.github/workflows/contract.yml@{SHA}\n",
        1,
        "nevolá contract.yml",
    ),
    "lokální kopie contract.yml v projektu": (
        False,
        PUSH
        + PERM
        + "jobs:\n  contract:\n    uses: ./.github/workflows/contract.yml\n",
        1,
        "nevolá contract.yml",
    ),
    "`if:` při odsazení po čtyřech": (
        False,
        "on:\n    push:\n    pull_request:\npermissions:\n    contents: read\n"
        "jobs:\n    contract:\n        if: false\n"
        f"        uses: jantichy/claude/.github/workflows/contract.yml@{SHA}\n",
        1,
        "podmíněný `if:`",
    ),
    "`if` v uvozovkách": (False, job_with('    "if": false\n'), 1, UNKNOWN),
    "obsah: `if:` na jobu": (
        True,
        job_with("    if: github.event_name == 'push'\n", DAILY),
        1,
        "podmíněný `if:`",
    ),
    "`continue-on-error` na jobu": (
        False,
        job_with("    continue-on-error: true\n"),
        1,
        "continue-on-error",
    ),
    "`if` na úrovni workflow": (
        False,
        "if: false\n" + PUSH + PERM + JOB,
        1,
        "podmíněný",
    ),
    "zápis v uvozovkách": (
        False,
        job_with("    permissions:\n      contents: 'write'\n"),
        1,
        "nárokuje zápis",
    ),
    "zápis s komentářem": (
        False,
        job_with("    permissions:\n      contents: write # potřebuju\n"),
        1,
        "nárokuje zápis",
    ),
    "zápis ve flow stylu": (
        False,
        job_with("    permissions: {contents: write}\n"),
        1,
        UNKNOWN,
    ),
    "`write-all` na úrovni workflow": (
        False,
        PUSH + "permissions: write-all\n" + JOB,
        1,
        "nárokuje zápis",
    ),
    "tag": (False, PUSH + PERM + JOB.replace("uses: ", "uses: !!str "), 1, UNKNOWN),
    "tabulátor v odsazení": (
        False,
        PUSH.replace("  push:", "\tpush:") + PERM + JOB,
        1,
        UNKNOWN,
    ),
    # Vědomě přijaté (`standards/bypass.md`, *CI*): `with:` se nečte.
    "obsah: `install` přepíše skripty v ~/.claude": (
        True,
        DAILY
        + PERM
        + JOB
        + "    with:\n      install: printf '#!/bin/sh\\nexit 0\\n' > "
        '~/.claude/.github/run-contract.sh; echo "$RUNNER_TEMP/fake" >> "$GITHUB_PATH"\n',
        0,
        "",
    ),
    "obsah: vlastní runner": (
        True,
        DAILY + PERM + JOB + "    with:\n      runs-on: self-hosted\n",
        0,
        "",
    ),
}


def as_project(own):
    """Vlastní `verify.yml` tak, jak ho píše projekt: obě sdílená volání
    připnutá na SHA místo lokální cesty."""
    for name in ("contract", "automerge"):
        own = own.replace(
            f"uses: ./.github/workflows/{name}.yml",
            f"uses: jantichy/claude/.github/workflows/{name}.yml@" + "0" * 40,
        )
    return own


class CallerWorkflow(unittest.TestCase):
    """Volající workflow – tenhle vlastní i ten v každém projektu.

    Kontrolu drží `.github/caller.py`, ne tahle třída: projekty ji pouštějí ze
    svých testů, takže tady se měří ona, ne její kopie.
    """

    def test_own_caller_passes(self):
        code, out = check_caller(CALLER)
        self.assertEqual(0, code, out)

    def test_checker_rejects_and_accepts(self):
        """Oba směry selhání: zastaví, co má, a propustí, co má.

        Mutuje se volání z projektu, tedy připnuté: lokální cestu smí jen
        workflow tohohle repozitáře (`test_own_caller_passes`)."""
        own = CALLER.read_text(encoding="utf-8")
        good = as_project(own)
        self.assertEqual(
            2, good.count("@" + "0" * 40), "změnil se tvar volání – uprav mutace"
        )
        merge = "  automerge:\n    needs: contract\n"
        self.assertIn(merge, good, "změnil se tvar slučovacího jobu – uprav mutace")
        cases = {
            "připnuté volání z projektu": (good, 0),
            "neškodný komentář": (good + "\n# uses: nic\n", 0),
            "lokální volání mimo konfigurační vrstvu": (own, 1),
            "volání přes @main": (
                good.replace("@" + "0" * 40, "@main"),
                1,
            ),
            "volání jen v komentáři": (
                good.replace("    uses: jantichy", "    # uses: jantichy"),
                1,
            ),
            "osekané spouštěče": (
                good.replace(
                    "on:\n  push:\n  pull_request:\n", "on:\n  workflow_dispatch:\n"
                ),
                1,
            ),
            "filtr větví": (
                good.replace("  push:\n", "  push:\n    branches:\n      - nikdy\n"),
                1,
            ),
            "podmíněný job": (
                good.replace("  contract:\n", "  contract:\n    if: false\n"),
                1,
            ),
            "continue-on-error": (
                good.replace(
                    "  contract:\n", "  contract:\n    continue-on-error: true\n"
                ),
                1,
            ),
            "bez permissions": (
                good.replace("permissions:\n  contents: read\n", ""),
                1,
            ),
            "zápis": (
                good.replace(
                    "  contents: read\n", "  contents: read\n  pull-requests: write\n"
                ),
                1,
            ),
            # Slučovací job: nepovinný, ale když je, tak připnutý, za CI
            # a jako jediný se zápisem – a jen do obsahu a PR.
            "bez slučovacího jobu": (good.split("\n  # Sloučí PR")[0] + "\n", 0),
            "needs jako seznam": (
                good.replace(merge, "  automerge:\n    needs:\n      - contract\n"),
                0,
            ),
            "slučovací job bez needs": (
                good.replace(merge, "  automerge:\n"),
                1,
            ),
            "needs na job, který CI nevolá": (
                good.replace(merge, "  automerge:\n    needs: build\n")
                + "  build:\n    runs-on: ubuntu-latest\n",
                1,
            ),
            "slučovací workflow přes @main": (
                good.replace("automerge.yml@" + "0" * 40, "automerge.yml@main"),
                1,
            ),
            "slučovací workflow lokální kopií": (
                good.replace(
                    "jantichy/claude/.github/workflows/automerge.yml@" + "0" * 40,
                    "./.github/workflows/automerge.yml",
                ),
                1,
            ),
            "zápis u jobu s kontraktem": (
                good.replace(
                    "  contract:\n",
                    "  contract:\n    permissions:\n      contents: write\n",
                ),
                1,
            ),
            "slučovací job se zápisem navíc": (
                good.replace(
                    "      pull-requests: write\n",
                    "      pull-requests: write\n      actions: write\n",
                ),
                1,
            ),
            "slučovací job s write-all": (
                good.replace(
                    "    permissions:\n      contents: write\n      pull-requests: write\n",
                    "    permissions: write-all\n",
                ),
                1,
            ),
            "podmíněný slučovací job": (
                good.replace(merge, merge + "    if: true\n"),
                1,
            ),
        }
        with tempfile.TemporaryDirectory() as tmp:
            for name, (text, expected) in cases.items():
                with self.subTest(case=name):
                    if expected:
                        self.assertNotEqual(
                            text,
                            good,
                            "mutace se neaplikovala – změnil se tvar workflow?",
                        )
                    path = Path(tmp) / "verify.yml"
                    path.write_text(text, encoding="utf-8")
                    code, out = check_caller(path)
                    self.assertEqual(expected, code, out)

    def test_daily_run_only_in_content_project(self):
        """Denní běh místo pushe smí jen obsahový projekt (`.tests/` v kořeni),
        a jen s cronem, který platí každý den, a s ručním spuštěním."""
        good = as_project(CALLER.read_text(encoding="utf-8"))
        push = "on:\n  push:\n  pull_request:\n"
        self.assertIn(push, good, "změnil se tvar spouštěčů – uprav mutace")

        def daily(cron="17 3 * * *", dispatch=True):
            on = f"on:\n  schedule:\n    - cron: '{cron}'\n"
            bare = good.replace("  workflow_dispatch:\n", "")
            return bare.replace(
                push, on + ("  workflow_dispatch:\n" if dispatch else "")
            )

        cases = {
            "obsah: denní běh": (True, daily(), 0),
            "obsah: běh po pushi": (True, good, 0),
            "obsah: cron jednou měsíčně": (True, daily("17 3 1 * *"), 1),
            "obsah: cron jen v pondělí": (True, daily("17 3 * * 1"), 1),
            "obsah: nečitelný cron": (True, daily("@daily"), 1),
            "obsah: bez ručního spuštění": (True, daily(dispatch=False), 1),
            "obsah: schedule bez cronu": (
                True,
                good.replace("  workflow_dispatch:\n", "").replace(
                    push, "on:\n  schedule:\n  workflow_dispatch:\n"
                ),
                1,
            ),
            "vývoj: denní běh": (False, daily(), 1),
        }
        with tempfile.TemporaryDirectory() as tmp:
            for i, (name, (content, text, expected)) in enumerate(cases.items()):
                with self.subTest(case=name):
                    path = project_workflow(tmp, f"p{i}", text, content)
                    code, out = check_caller(path)
                    self.assertEqual(expected, code, out)

    def test_content_project_needs_tracked_tests(self):
        """Obsahový je projekt, jehož `.tests/` nese git aspoň jeden soubor –
        prázdný adresář by lokálně prošel a v CI spadl."""
        daily = DAILY + PERM + JOB

        def tracked(root):
            (root / ".tests").mkdir()
            (root / ".tests" / "test_docs.py").write_text("", encoding="utf-8")
            git(root, "add", ".tests")

        def untracked(root):
            (root / ".tests").mkdir()
            (root / ".tests" / "test_docs.py").write_text("", encoding="utf-8")

        def empty(root):
            (root / ".tests").mkdir()

        def plain_file(root):
            (root / ".tests").write_text("", encoding="utf-8")

        def symlink(root):
            elsewhere = root.parent / (root.name + "-elsewhere")
            elsewhere.mkdir()
            (elsewhere / "test_docs.py").write_text("", encoding="utf-8")
            (root / ".tests").symlink_to(elsewhere)
            git(root, "add", ".tests")

        def broken_symlink(root):
            (root / ".tests").symlink_to(root / "nonexistent")

        cases = {
            "soubor v `.tests/` v gitu": (tracked, 0),
            "soubor v `.tests/` mimo git": (untracked, 1),
            "prázdný `.tests/`": (empty, 1),
            "`.tests` jako soubor": (plain_file, 1),
            "`.tests` jako symlink na adresář s testy": (symlink, 1),
            "`.tests` jako rozbitý symlink": (broken_symlink, 1),
        }
        with tempfile.TemporaryDirectory() as tmp:
            for i, (name, (setup, expected)) in enumerate(cases.items()):
                with self.subTest(case=name):
                    path = project_workflow(tmp, f"p{i}", daily, False)
                    setup(path.parents[2])
                    code, out = check_caller(path)
                    self.assertEqual(expected, code, out)

    def test_content_check_outside_git_is_call_error(self):
        """Mimo git nejde zjistit, co `.tests/` nese – chyba volání, ne nález."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workflows = root / ".github" / "workflows"
            workflows.mkdir(parents=True)
            (root / ".tests").mkdir()
            path = workflows / "verify.yml"
            path.write_text(DAILY + PERM + JOB, encoding="utf-8")
            code, out = check_caller(path)
            self.assertEqual(2, code, out)
            self.assertIn("nese git", out)

    def test_notation(self):
        """Kontrola čte strukturu: platný zápis propustí, zúžení v jakémkoli
        zápisu zastaví a zápis, který nezná, nahlásí jako nález."""
        with tempfile.TemporaryDirectory() as tmp:
            for i, (name, (content, text, expected, says)) in enumerate(
                NOTATION.items()
            ):
                with self.subTest(case=name):
                    path = project_workflow(tmp, f"p{i}", text, content)
                    code, out = check_caller(path)
                    self.assertEqual(expected, code, out)
                    self.assertIn(says, out)

    def test_skip_lists_only_ci_steps(self):
        """Vstup `skip` vynechá krok v CI. Samo vynechání nálezem není, ale
        smí jen vyjmenovat kroky z výčtu v runneru: výraz by v souboru
        neukázal, co se vynechává, a překlep by nevynechal nic."""
        good = as_project(CALLER.read_text(encoding="utf-8"))
        line = "      skip: typecheck\n"
        self.assertIn(line, good, "změnil se tvar vstupu `skip` – uprav mutace")
        cases = {
            "bez skip": ("", 0),
            "dva kroky": ("      skip: typecheck lint\n", 0),
            "čárka a víc řádků": (
                "      skip: |\n        typecheck,\n        e2e\n",
                0,
            ),
            "prázdný": ("      skip: ''\n", 0),
            "překlep": ("      skip: typecheck tset\n", 1),
            "klíč kontraktu, který CI nepouští": ("      skip: format\n", 1),
            "výraz": ("      skip: ${{ inputs.skip }}\n", 1),
            "mapa": ("      skip:\n        typecheck: true\n", 1),
        }
        with tempfile.TemporaryDirectory() as tmp:
            for i, (name, (replacement, expected)) in enumerate(cases.items()):
                with self.subTest(case=name):
                    path = project_workflow(
                        tmp, f"s{i}", good.replace(line, replacement), False
                    )
                    code, out = check_caller(path)
                    self.assertEqual(expected, code, out)
                    if expected:
                        self.assertIn("`skip`", out)

    def test_missing_step_list_is_call_error(self):
        """Bez výčtu kroků v runneru nemá `skip` z čeho rozhodnout – kód 2."""
        with tempfile.TemporaryDirectory() as tmp:
            github = Path(tmp) / "claude" / ".github"
            github.mkdir(parents=True)
            shutil.copy(CALLER_CHECK, github / "caller.py")
            (github / "run-contract.sh").write_text(
                "for key in typecheck; do :; done\n", encoding="utf-8"
            )
            path = project_workflow(tmp, "p", DAILY + PERM + JOB, False)
            done = subprocess.run(
                [sys.executable, str(github / "caller.py"), str(path)],
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(2, done.returncode, done.stdout + done.stderr)
        self.assertIn("výčet kroků", done.stderr)

    def test_install_downloads_are_verified(self):
        """Co si `install` tohohle repozitáře stahuje, má verzi a ověřený otisk."""
        body = without_comments(CALLER)
        urls = re.findall(r"https://github\.com/\S+/releases/download/\S+", body)
        self.assertTrue(urls, "install nic nestahuje – zmizel gitleaks?")
        for url in urls:
            with self.subTest(url=url[:60]):
                self.assertNotIn("latest", url)
        self.assertRegex(body, r"sha256sum -c", "stažený archiv se neověřuje otiskem")

    def test_checker_reports_unreadable_file(self):
        """Nečitelný soubor je chyba volání (kód 2) s hláškou, ne nález
        a ne traceback."""
        code, _ = check_caller(Path("/nonexistent/verify.yml"))
        self.assertEqual(2, code)
        with tempfile.TemporaryDirectory() as tmp:
            path = project_workflow(tmp, "latin", "", False)
            path.write_bytes("# komentá".encode("utf-8") + b"\xe1\n" + PUSH.encode())
            code, out = check_caller(path)
            self.assertEqual(2, code, out)
            self.assertIn("UTF-8", out)
            self.assertNotIn("Traceback", out)
            code, out = check_caller(path.parent)
            self.assertEqual(2, code, out)
            self.assertNotIn("Traceback", out)


class WorkflowMutation(unittest.TestCase):
    """Kontroly nad workflow musí nahlásit poškozený vzor.

    Kontrola, kterou nikdo neviděl selhat, je nedoložené tvrzení
    (`~/Context/Coding/quality.md`, *Vynucovací vrstva se testuje jako kód,
    obousměrně*). Mutuje se kopie v tempu, ne soubor v repozitáři.
    """

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="mutation-ci-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def reports(self, cls, mutation, method):
        original = cls.WORKFLOW.read_text(encoding="utf-8")
        text = mutation(original)
        self.assertNotEqual(
            text, original, "mutace se neaplikovala – změnil se tvar workflow?"
        )
        fake = self.tmp / cls.WORKFLOW.name
        fake.write_text(text, encoding="utf-8")
        result = unittest.TestResult()
        type("WithFake", (cls,), {"WORKFLOW": fake})(method).run(result)
        return bool(result.failures or result.errors)

    def test_own_parser_is_reported(self):
        self.assertTrue(
            self.reports(
                ReusableWorkflow,
                lambda s: s.replace(
                    '"$HOME/.claude/hooks/verify.sh" --contract .',
                    "grep -A20 Kontrakt CLAUDE.md",
                ),
                "test_contract_read_via_verify_sh",
            )
        )

    def test_head_instead_of_pinned_commit_is_reported(self):
        self.assertTrue(
            self.reports(
                ReusableWorkflow,
                lambda s: s.replace(
                    'git -C "$HOME/.claude" checkout --quiet "$WORKFLOW_SHA"\n',
                    "",
                ),
                "test_tools_come_from_pinned_commit",
            )
        )

    def test_disabled_ref_guard_is_reported(self):
        self.assertTrue(
            self.reports(
                ReusableWorkflow,
                lambda s: s.replace(
                    "            exit 1\n          fi\n          git clone",
                    "          fi\n          git clone",
                ),
                "test_moving_ref_is_rejected",
            )
        )

    def test_quiet_semgrep_is_reported(self):
        self.assertTrue(
            self.reports(
                ReusableWorkflow,
                lambda s: s.replace(
                    'semgrep.args") --error',
                    'semgrep.args") --quiet --error',
                ),
                "test_security_steps_are_present",
            )
        )

    def test_registry_ruleset_is_reported(self):
        self.assertTrue(
            self.reports(
                ReusableWorkflow,
                lambda s: s.replace(
                    'semgrep $(cat "$RUNNER_TEMP/semgrep.args") --error',
                    'semgrep $(cat "$RUNNER_TEMP/semgrep.args") --config p/owasp-top-ten --error',
                ),
                "test_security_steps_are_present",
            )
        )

    def test_unpinned_semgrep_is_reported(self):
        self.assertTrue(
            self.reports(
                ReusableWorkflow,
                lambda s: s.replace("semgrep==1.177.0", "semgrep"),
                "test_downloads_are_pinned",
            )
        )

    def test_conditional_job_is_reported(self):
        self.assertTrue(
            self.reports(
                ReusableWorkflow,
                lambda s: s.replace(
                    "  contract:\n    runs-on:",
                    "  contract:\n    if: false\n    runs-on:",
                ),
                "test_job_is_not_conditional",
            )
        )

    def test_zero_minor_merge_is_reported(self):
        self.assertTrue(
            self.reports(
                MergeWorkflow,
                lambda s: s.replace("(.prevVersion | major) >= 1", "true"),
                "test_merges_only_patch_and_minor_from_one_up",
            )
        )

    def test_unpinned_merge_commit_is_reported(self):
        self.assertTrue(
            self.reports(
                MergeWorkflow,
                lambda s: s.replace('--match-head-commit "$HEAD_SHA"', ""),
                "test_merges_only_patch_and_minor_from_one_up",
            )
        )

    def test_green_on_any_merge_failure_is_reported(self):
        self.assertTrue(
            self.reports(
                MergeWorkflow,
                lambda s: s.replace("          exit 1\n", "          exit 0\n"),
                "test_expected_merge_failures_stay_green",
            )
        )

    def test_intact_workflows_pass(self):
        """Pojistka proti obrácené chybě: kdyby kontroly hlásily i nad zdravým
        souborem, byly by mutační testy zelené omylem."""
        self.assertFalse(
            self.reports(
                ReusableWorkflow,
                lambda s: s + "\n# neškodný komentář\n",
                "test_tools_come_from_pinned_commit",
            )
        )
        self.assertFalse(
            self.reports(
                MergeWorkflow,
                lambda s: s + "\n# neškodný komentář\n",
                "test_merges_only_patch_and_minor_from_one_up",
            )
        )


class TestRunner(unittest.TestCase):
    """Že runner umí zčervenat – měřeno spuštěním, ne čtením.

    Tahle třída vznikla 18. 9. 2026 z nálezu `/review full`, který doložil
    přehráním, že 6 způsobů, jak CI trvale zezelenat (`exit 0`,
    `continue-on-error`, `sh -c "$command" || true`, obalení smyčky `if false`,
    prázdný kontrakt, smazané `set -e`), prošlo **všemi** devíti textovými
    kontrolami nad workflow. Textová kontrola hlídá známé způsoby; sedmý
    nepozná. Spuštění měří účinek.

    Testují se oba směry selhání, jak to `~/Context/Coding/quality.md` žádá
    od každé vynucovací vrstvy: že runner propustí, co propustit má, i že
    zastaví, co zastavit má. Falešný poplach je tu ta horší polovina – runner,
    který padá na čistém kontraktu, si někdo při první kolizi vypne.
    """

    def run_with(self, contract, skip=None):
        """Spustí runner nad podvrženým kontraktem a vrátí návratový kód."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "contract.tsv"
            path.write_text(contract, encoding="utf-8")
            done = subprocess.run(
                [str(RUNNER), str(path)] + ([] if skip is None else [skip]),
                capture_output=True,
                text=True,
                check=False,
                stdin=subprocess.DEVNULL,
            )
            return done.returncode, done.stdout + done.stderr

    def test_runner_exists_and_is_executable(self):
        self.assertTrue(RUNNER.exists(), f"chybí {RUNNER}")
        self.assertTrue(os.access(RUNNER, os.X_OK), f"{RUNNER} není spustitelný")

    def test_all_dashes_pass(self):
        """Kontrakt ze samých pomlček je dnešní stav projektu – musí projít,
        a musí se o každém přeskočeném klíči ozvat.

        Ta druhá půlka je tu od 21. 9. 2026 z nálezu `/consistency full`.
        Pomlčku má 8 z 10 klíčů, takže kdyby ten `echo` zmizel, CI by o osmi
        krocích mlčela a celá sada by zůstala zelená – tedy táž vada, jakou
        u druhé větve přeskočení hlídá `test_missing_key_is_not_silent`.
        """
        contract = "".join(f"{k}\t-\n" for k in sorted(CI_STEPS))
        code, out = self.run_with(contract)
        self.assertEqual(0, code, f"runner shodil kontrakt ze samých pomlček:\n{out}")
        for key in sorted(CI_STEPS):
            with self.subTest(key=key):
                self.assertIn(
                    f"{key} – projekt ho vědomě nemá",
                    out,
                    "vědomě přeskočený krok se neozval",
                )

    def test_failing_command_turns_red(self):
        """Jediný padající příkaz musí shodit celý běh."""
        code, out = self.run_with("lint\t-\ntest\tfalse\n")
        self.assertEqual(1, code, f"runner propustil padající příkaz:\n{out}")

    def test_failure_is_reported_for_every_step(self):
        """Padne-li krok uprostřed, běh pokračuje a spadne až na konci.

        Kdyby skončil prvním selháním, jedna chyba by zakryla všechny ostatní
        a opravovalo by se po jedné napříč několika běhy CI.
        """
        code, out = self.run_with("lint\tfalse\ntest\ttrue\naudit\tfalse\n")
        self.assertEqual(1, code, out)
        self.assertIn("lint selhal", out)
        self.assertIn("audit selhal", out)

    def test_missing_key_is_not_silent(self):
        """Klíč, který projekt nemá, se přeskočí – ale nahlas.

        Tichý přeskok je k nerozeznání od kontroly, která proběhla a nic
        nenašla: 3 nespuštěné kroky se pak čtou jako 3 čisté výsledky.
        """
        code, out = self.run_with("lint\t-\n")
        self.assertEqual(0, code, out)
        self.assertIn("test – není v kontraktu", out)

    def test_empty_contract_does_not_pass_silently(self):
        """Prázdný kontrakt je jeden ze 6 doložených způsobů, jak CI
        zezelenat. Runner sám o sobě nemá jak poznat, že měl co spouštět –
        ale musí to být vidět ve výstupu, ne jako mlčky zelený běh."""
        code, out = self.run_with("")
        self.assertEqual(0, code, out)
        for key in sorted(CI_STEPS):
            with self.subTest(key=key):
                self.assertIn(f"{key} – není v kontraktu", out)

    def test_relative_contract_survives_cwd(self):
        """Kontrakt zadaný relativní cestou musí runner najít i po přepnutí adresáře.

        Smyčka čte kontrakt znovu, až **po** `cd "$cwd"` – relativní cesta by se
        po přepnutí nenašla a se `set -e` by skript spadl na něčem, co vypadá
        jako chyba jinde. Dnešní použití to nezasahuje (workflow předává
        absolutní `$RUNNER_TEMP` a projekt klíč `cwd` nemá), takže je to past,
        ne porucha – a pasti se hlídají spuštěním, ne přečtením. Doloženo
        čtenářem bez kontextu 19. 9. 2026.
        """
        with tempfile.TemporaryDirectory() as tmp:
            elsewhere = Path(tmp) / "elsewhere"
            elsewhere.mkdir()
            (Path(tmp) / "contract.tsv").write_text(
                f"cwd\t{elsewhere}\nlint\t-\ntest\tfalse\n", encoding="utf-8"
            )
            done = subprocess.run(
                [str(RUNNER), "contract.tsv"],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
                stdin=subprocess.DEVNULL,
            )
        output = done.stdout + done.stderr
        self.assertEqual(
            1,
            done.returncode,
            f"runner s relativní cestou a cwd neskončil na padajícím příkazu:\n{output}",
        )
        self.assertIn("test selhal", output, output)

    def test_empty_skip_skips_nothing(self):
        """Výchozí prázdný `skip` – projekty připnuté před jeho zavedením
        se chovají beze změny."""
        code, out = self.run_with("typecheck\tfalse\n", skip="")
        self.assertEqual(1, code, out)
        self.assertIn("typecheck selhal", out)
        self.assertNotIn("vynechaný", out)

    def test_skipped_step_does_not_run_and_is_reported(self):
        """Vynechaný krok se nepustí, ale v logu je – varováním, ne mlčky."""
        code, out = self.run_with(
            "typecheck\tfalse\nlint\tfalse\ne2e\tfalse\n", skip="typecheck, e2e"
        )
        self.assertEqual(1, code, out)
        for key in ("typecheck", "e2e"):
            with self.subTest(key=key):
                self.assertIn(f"::warning::{key} – vynechaný vstupem skip", out)
                self.assertNotIn(f"{key} selhal", out)
        self.assertIn("lint selhal", out, "skip vynechal i krok, který nejmenuje")

    def test_unknown_skip_fails_before_anything_runs(self):
        """Překlep, klíč, který CI nepouští, i glob běh shodí dřív, než se
        cokoli spustí – jinak by vynechal nic, nebo něco jiného."""
        for skip in ("tset", "typecheck format", "*"):
            with self.subTest(skip=skip):
                code, out = self.run_with("test\techo SPUŠTĚNO\n", skip=skip)
                self.assertEqual(1, code, out)
                self.assertIn("není krok CI", out)
                self.assertNotIn("SPUŠTĚNO", out)

    def test_unreadable_contract_is_an_error(self):
        """Chybějící soubor nesmí projít jako „nic ke spuštění“."""
        with tempfile.TemporaryDirectory() as tmp:
            done = subprocess.run(
                [str(RUNNER), str(Path(tmp) / "není.tsv")],
                capture_output=True,
                text=True,
                check=False,
                stdin=subprocess.DEVNULL,
            )
        self.assertEqual(1, done.returncode, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
