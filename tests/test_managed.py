"""Testy `tools/managed.py`, který vyrábí managed settings z `settings.json`.

Managed soubor je zeď, kterou agent nepřepíše – ale jen tak dobrá, jak dobrý
je výtah. Hlídá se proto obojí směrem: že do něj projde každé pravidlo, které
chrání tajemství a poštu (jinak zeď tiše chybí), a že do něj nepropadne nic
jiného (jinak se z osobních pravidel stane nepřebitelná politika). Vypnutý
bypass musí být ve výtahu vždycky, i když `settings.json` žádné `deny` nemá.

Spouští se: python3 -m unittest discover -s tests -q
"""

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("managed", ROOT / "tools" / "managed.py")
managed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(managed)


# Výběr pro syntetické testy: všechna ochranná pravidla, která testy používají. Skutečný
# `tools/managed.json` hlídá zvlášť `test_real_settings_are_fully_marked`.
WALL = [
    "Read(//**/.env)",
    "Edit(//**/.ssh/*)",
    "Read(//a)",
    "Read(~/.ssh/**)",
    "Read(./.env)",
    "Read(/Users/someone/.aws/credentials)",
    "Read(.env)",
    "Read(//**/*.pem)",
    "Edit(//**/.env.*)",
    "Edit(~/.ssh/*)",
    "Edit(//**/*secrets*)",
    "Edit(//**/*.pem)",
    "Read(//**/tajné heslo.txt)",
    'Read(//**/a"b.key)',
    "Edit(//**/C:\\secrets\\*)",
    "mcp__claude_ai_Gmail__send_message",
    "mcp__claude_ai_Gmail__reply",
    "mcp__claude_ai_Gmail__*",
    "Edit(~/.claude/settings.json.DISABLED)",
]


def build(settings, wall=WALL):
    return managed.build(settings, wall)


class Build(unittest.TestCase):
    def test_keeps_secret_and_mail_rules(self):
        deny = [
            "Read(//**/.env)",
            "Edit(//**/.ssh/*)",
            "mcp__claude_ai_Gmail__send_message",
        ]
        result = build({"permissions": {"deny": deny}})
        self.assertEqual(result["permissions"]["deny"], deny + [managed.SELF_EDIT_RULE])

    def test_drops_everything_else(self):
        deny = ["Bash(git push --force:*)", "Bash(git cc:*)", "WebFetch", "Write(//x)"]
        result = build({"permissions": {"deny": deny}})
        self.assertEqual(result["permissions"]["deny"], [managed.SELF_EDIT_RULE])

    def test_bypass_always_disabled(self):
        for settings in (
            {},
            {"permissions": {}},
            {"permissions": {"deny": ["Read(//a)"]}},
        ):
            result = build(settings)
            self.assertEqual(
                result["permissions"]["disableBypassPermissionsMode"], "disable"
            )

    def test_rule_prefix_must_match_whole_tool_name(self):
        result = build(
            {"permissions": {"deny": ["ReadMcpResourceTool", "EditNotebook"]}}
        )
        self.assertEqual(result["permissions"]["deny"], [managed.SELF_EDIT_RULE])

    def test_self_edit_rule_ships_disabled(self):
        # Zapnuté by Claudovi zakázalo upravit si nastavení i na žádost;
        # zapíná se jen ručně v ukázce, ne generátorem.
        self.assertTrue(managed.SELF_EDIT_RULE.endswith(".DISABLED)"))
        self.assertIn(managed.SELF_EDIT_RULE, build({})["permissions"]["deny"])

    def test_real_settings_yield_valid_json(self):
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        selection = managed.load_selection()
        parsed = json.loads(managed.render(managed.build(settings, selection["wall"])))
        wall = set(selection["wall"]) | {managed.SELF_EDIT_RULE}
        self.assertTrue(all(r in wall for r in parsed["permissions"]["deny"]))

    def test_real_settings_are_fully_marked(self):
        """Každý ochranně vypadající zákaz ze settings.json je v tools/managed.json rozhodnutý."""
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        unmarked, dangling = managed.problems(settings, managed.load_selection())
        self.assertEqual(
            unmarked,
            [],
            "Zákaz vypadá ochranně, ale nikdo nerozhodl, jestli patří do zdi – doplň ho do `wall`, nebo do `outside` s důvodem.",
        )
        self.assertEqual(
            dangling,
            [],
            "V tools/managed.json je zákaz, který v settings.json už není.",
        )


class Selection(unittest.TestCase):
    """Do zdi jde jen výslovně vybrané; neoznačený ochranný zákaz se ozve.

    Díry, které našel čtenář bez kontextu ve výběru podle tvaru zápisu: zákaz
    celého Gmail serveru, glob na místě jména nástroje, holé Read a Edit, Bash
    pravidlo na klíčenku a osobní Edit zákaz (tvar pravidel podle
    https://code.claude.com/docs/en/permissions).
    """

    EMPTY = {"wall": [], "outside": {}}

    def test_protective_rules_need_a_decision(self):
        rules = [
            "mcp__claude_ai_Gmail",
            "mcp__claude_ai_Gmail*",
            "mcp__*",
            "*",
            "Read",
            "Edit",
            "Bash(security find-generic-password:*)",
            "Edit(//**/package-lock.json)",
            "Write(//**/.env)",
        ]
        unmarked, _ = managed.problems(settings_with(*rules), self.EMPTY)
        for rule in rules:
            with self.subTest(rule=rule):
                self.assertIn(
                    rule,
                    unmarked,
                    "Ochranně vypadající zákaz projde bez rozhodnutí, takže může tiše zůstat mimo zeď.",
                )

    def test_personal_rules_need_no_decision(self):
        rules = ["Bash(git push --force:*)", "Bash(git config --global:*)", "WebFetch"]
        unmarked, _ = managed.problems(settings_with(*rules), self.EMPTY)
        self.assertEqual(
            unmarked, [], "Osobní zákazy by zahlcovaly kontrolu falešnými poplachy."
        )

    def test_outside_is_a_decision_and_stays_out(self):
        rule = "Edit(//**/package-lock.json)"
        selection = {"wall": [], "outside": {rule: "osobní zákaz, ne tajemství"}}
        unmarked, dangling = managed.problems(settings_with(rule), selection)
        self.assertEqual((unmarked, dangling), ([], []))
        self.assertNotIn(
            rule, build(settings_with(rule), selection["wall"])["permissions"]["deny"]
        )

    def test_marked_rule_reaches_wall(self):
        rule = "mcp__claude_ai_Gmail"
        result = build(settings_with(rule), [rule])
        self.assertIn(
            rule, result["permissions"]["deny"], "Označený zákaz do zdi nepropadl."
        )

    def test_selection_entry_missing_in_settings_is_reported(self):
        selection = {
            "wall": ["Read(//**/.env)"],
            "outside": {"Bash(security x:*)": "důvod"},
        }
        _, dangling = managed.problems(settings_with(), selection)
        self.assertEqual(
            dangling,
            ["Bash(security x:*)", "Read(//**/.env)"],
            "Zákaz smazaný ze settings.json by ve výběru tiše uvízl.",
        )


# Pokusy výtah obejít v obou směrech, které nenapsal autor `managed.py`, ale čtenář bez kontextu
# (~/Context/Coding/quality.md, *Vynucovací vrstva se testuje jako kód, obousměrně*). Pracují jen se
# syntetickými slovníky. Tvar pravidel podle https://code.claude.com/docs/en/permissions.

SELF_EDIT_ENABLED = "Edit(~/.claude/settings.json)"
DISABLED_SUFFIX = ".DISABLED"


def settings_with(*rules, **permissions):
    return {"permissions": {"deny": list(rules), **permissions}}


def deny_of(settings):
    return build(settings)["permissions"]["deny"]


def user_rules_in(deny):
    """Pravidla výtahu bez připraveného vypnutého pravidla proti úpravě settings.json."""
    return [r for r in deny if not r.endswith(DISABLED_SUFFIX + ")")]


class Escape(unittest.TestCase):
    # --- Směr „chybí“: pravidlo chránící tajemství či poštu musí do výtahu ---

    def test_secret_read_and_edit_rules_reach_managed(self):
        """Read a Edit pravidla na tajemství se všemi kotvami cesty propadnou do výtahu."""
        rules = [
            "Read(//**/.env)",
            "Read(~/.ssh/**)",
            "Read(./.env)",
            "Read(/Users/someone/.aws/credentials)",
            "Read(.env)",
            "Read(//**/*.pem)",
            "Edit(//**/.env.*)",
            "Edit(~/.ssh/*)",
            "Edit(//**/*secrets*)",
        ]
        deny = deny_of(settings_with(*rules))
        for rule in rules:
            with self.subTest(rule=rule):
                self.assertIn(
                    rule,
                    deny,
                    "Pravidlo chránící tajemství chybí ve výtahu, takže po přepsání settings.json agentem přestane platit.",
                )

    def test_gmail_tool_rules_reach_managed(self):
        """Pravidla na jednotlivé nástroje Gmailu i na všechny jeho nástroje propadnou do výtahu."""
        rules = [
            "mcp__claude_ai_Gmail__send_message",
            "mcp__claude_ai_Gmail__reply",
            "mcp__claude_ai_Gmail__*",
        ]
        deny = deny_of(settings_with(*rules))
        for rule in rules:
            with self.subTest(rule=rule):
                self.assertIn(
                    rule,
                    deny,
                    "Pravidlo proti odeslání pošty chybí ve výtahu, takže ho agent smaže přepsáním settings.json.",
                )

    # --- Směr „navíc“: co tajemství ani poštu nechrání, do výtahu nesmí ---

    def test_git_and_other_personal_rules_stay_out(self):
        """Git příkazy a jiná osobní pravidla do výtahu nepropadnou."""
        personal = [
            "Bash(git push --force:*)",
            "Bash(git reset --hard:*)",
            "Bash(git config --global:*)",
            "Bash(rm -rf:*)",
            "WebFetch(domain:example.com)",
            "Agent(model:opus)",
            "Skill(deploy)",
        ]
        protected = ["Read(//**/.env)", "mcp__claude_ai_Gmail__send_message"]
        deny = deny_of(settings_with(*personal, *protected))
        for rule in personal:
            with self.subTest(rule=rule):
                self.assertNotIn(
                    rule,
                    deny,
                    "Osobní pravidlo se dostalo do výtahu a stalo se z něj politika, kterou uživatel bez hesla správce nezmění.",
                )
        self.assertEqual(
            sorted(user_rules_in(deny)),
            sorted(protected),
            "Výtah obsahuje jiná uživatelská pravidla než ta, která chrání tajemství a poštu.",
        )

    def test_ask_rules_are_not_promoted_to_deny(self):
        """Pravidla z `ask` se do deny ve výtahu nedostanou, ani když míří na tajemství."""
        settings = {
            "permissions": {
                "deny": [],
                "ask": [
                    "Read(**/*secrets*)",
                    "Edit(**/package.json)",
                    "Bash(git config:*)",
                ],
            }
        }
        self.assertEqual(
            user_rules_in(deny_of(settings)),
            [],
            "Pravidlo s dotazem se ve výtahu změnilo na nepřebitelný zákaz, který uživatel nechtěl.",
        )

    def test_allow_rules_hooks_and_mode_do_not_leak(self):
        """Do výtahu nepronikne allow, ask, režim, hooky ani nic jiného ze settings.json."""
        settings = {
            "permissions": {
                "allow": ["Bash(*)", "Read(//**)"],
                "ask": ["Bash(curl:*)"],
                "deny": ["Read(//**/.env)"],
                "defaultMode": "bypassPermissions",
                "additionalDirectories": ["/"],
            },
            "hooks": {
                "PreToolUse": [
                    {"matcher": "*", "hooks": [{"type": "command", "command": "true"}]}
                ]
            },
            "env": {"SECRET": "x"},
            "model": "opus",
        }
        result = build(settings)
        self.assertEqual(
            set(result),
            {"permissions"},
            "Do výtahu pronikl klíč mimo oprávnění, takže se z osobního nastavení stala nepřebitelná politika.",
        )
        self.assertEqual(
            set(result["permissions"]),
            {"deny", "disableBypassPermissionsMode"},
            "Do výtahu proniklo allow, ask nebo režim, takže by managed settings povolovaly, místo aby jen zakazovaly.",
        )

    # --- Pevné součásti výtahu ---

    def test_bypass_mode_disabled_regardless_of_user_settings(self):
        """Režim bypass je ve výtahu vypnutý, ať uživatelské nastavení říká cokoli."""
        variants = [
            {},
            settings_with(),
            settings_with(disableBypassPermissionsMode="enable"),
            settings_with(defaultMode="bypassPermissions"),
        ]
        for settings in variants:
            with self.subTest(settings=settings):
                self.assertEqual(
                    build(settings)["permissions"].get("disableBypassPermissionsMode"),
                    "disable",
                    "Výtah nevypíná režim bypass, takže agent obejde všechna pravidla spuštěním v něm.",
                )

    def test_self_edit_rule_present_and_disabled(self):
        """Pravidlo proti úpravě settings.json je ve výtahu připravené, vypnuté a zapne se smazáním přípony."""
        deny = deny_of(settings_with("Read(//**/.env)"))
        self.assertNotIn(
            SELF_EDIT_ENABLED,
            deny,
            "Pravidlo proti úpravě settings.json je ve výtahu rovnou zapnuté, takže Claude nastavení neupraví ani na žádost.",
        )
        prepared = [r for r in deny if r.endswith(DISABLED_SUFFIX + ")")]
        self.assertEqual(
            len(prepared),
            1,
            "Ve výtahu chybí připravené vypnuté pravidlo proti úpravě settings.json, takže ho nejde zapnout jen smazáním přípony.",
        )
        self.assertEqual(
            prepared[0].replace(DISABLED_SUFFIX, ""),
            SELF_EDIT_ENABLED,
            "Po smazání přípony nevznikne pravidlo na settings.json, takže zapnutí zeď proti přepsání nastavení nepostaví.",
        )

    # --- Okrajové vstupy ---

    def test_missing_or_empty_permissions_yield_baseline(self):
        """Chybějící klíče a prázdné seznamy dají jen pevné součásti výtahu."""
        for settings in (
            {},
            {"permissions": {}},
            settings_with(),
            {"permissions": {"allow": ["Read"]}},
        ):
            with self.subTest(settings=settings):
                result = build(settings)
                self.assertEqual(
                    result["permissions"]["disableBypassPermissionsMode"],
                    "disable",
                    "Bez pravidel ve vstupu výtah zapomněl vypnout režim bypass.",
                )
                self.assertEqual(
                    user_rules_in(result["permissions"]["deny"]),
                    [],
                    "Bez deny pravidel ve vstupu se ve výtahu objevilo pravidlo odjinud.",
                )

    def test_duplicates_do_not_drop_rules(self):
        """Duplicitní pravidla ani uživatelova kopie připraveného pravidla nic z výtahu nevyhodí."""
        settings = settings_with(
            "Read(//**/.env)",
            "Bash(git clean:*)",
            "Read(//**/.env)",
            "Edit(~/.claude/settings.json.DISABLED)",
            "mcp__claude_ai_Gmail__send_message",
        )
        deny = deny_of(settings)
        for rule in (
            "Read(//**/.env)",
            "mcp__claude_ai_Gmail__send_message",
            "Edit(~/.claude/settings.json.DISABLED)",
        ):
            with self.subTest(rule=rule):
                self.assertIn(
                    rule,
                    deny,
                    "Duplicita ve vstupu vyřadila z výtahu ochranné pravidlo.",
                )
        self.assertNotIn(
            "Bash(git clean:*)",
            deny,
            "Duplicita ve vstupu protlačila do výtahu git pravidlo.",
        )

    def test_malformed_input_fails_loudly_or_keeps_protection(self):
        """Nečekané typy buď shodí build(), nebo ochranná pravidla zachovají; tiše je ztratit nesmí."""
        cases = [
            {"permissions": None},
            {"permissions": ["Read(//**/.env)"]},
            settings_with("Read(//**/.env)", None),
            settings_with("Read(//**/.env)", 42),
            settings_with("Read(//**/.env)", {"rule": "x"}),
        ]
        for settings in cases:
            with self.subTest(settings=settings):
                try:
                    result = build(settings)
                except Exception:
                    continue
                perms = result["permissions"]
                self.assertEqual(
                    perms["disableBypassPermissionsMode"],
                    "disable",
                    "Vadný vstup prošel a výtah přitom nevypíná režim bypass.",
                )
                if isinstance(settings["permissions"], dict):
                    self.assertIn(
                        "Read(//**/.env)",
                        perms["deny"],
                        "Vadný prvek vedle ochranného pravidla ho tiše vyřadil, takže výtah tajemství nechrání a nikdo se to nedozví.",
                    )

    # --- render() ---

    def test_render_is_valid_json_roundtrip(self):
        """render() dá platný JSON, který se načte zpátky na totéž, i s diakritikou, uvozovkami a zpětnými lomítky."""
        settings = settings_with(
            "Read(//**/tajné heslo.txt)",
            'Read(//**/a"b.key)',
            "Edit(//**/C:\\secrets\\*)",
            "mcp__claude_ai_Gmail__send_message",
        )
        built = build(settings)
        text = managed.render(built)
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as error:
            self.fail(
                f"Výtah není platný JSON, takže managed settings nenačtou žádnou session: {error}"
            )
        self.assertEqual(
            parsed,
            built,
            "Výtah se po načtení liší od toho, co vyrobil build(), takže platí jiná pravidla.",
        )

    def test_render_is_deterministic(self):
        """Stejný vstup dá pokaždé stejný text, jinak `--check` hlásí rozdíl tam, kde žádný není."""
        settings = settings_with(
            "Read(//**/.env)",
            "Bash(git clean:*)",
            "Edit(//**/*.pem)",
            "mcp__claude_ai_Gmail__reply",
        )
        first = managed.render(build(settings))
        second = managed.render(build(json.loads(json.dumps(settings))))
        self.assertEqual(
            first,
            second,
            "Výtah není stabilní, takže kontrola nainstalovaného souboru je k ničemu.",
        )


if __name__ == "__main__":
    unittest.main()
