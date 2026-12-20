"""Testy `tools/managed.py`, který vyrábí managed settings z `settings.json`.

Managed soubor je zeď, kterou agent nepřepíše – ale jen tak dobrá, jak dobrý
je výtah. Hlídá se proto obojí směrem: že do něj projde každé pravidlo, které
chrání tajemství a poštu (jinak zeď tiše chybí), a že do něj nepropadne nic
jiného (jinak se z osobních pravidel stane nepřebitelná politika). Vypnutý
bypass musí být ve výtahu vždycky, i když `settings.json` žádné `deny` nemá.

Spouští se: python3 -m unittest discover -s tests -q
"""

import contextlib
import importlib.util
import io
import json
import unicodedata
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

    def test_every_rule_needs_a_decision(self):
        """I osobní zákaz musí být rozhodnutý – odhad „vypadá ochranně“ by nový druh tajemství minul."""
        rules = ["Bash(git push --force:*)", "Bash(git config --global:*)", "WebFetch"]
        unmarked, _ = managed.problems(settings_with(*rules), self.EMPTY)
        self.assertEqual(unmarked, rules, "Nerozhodnutý zákaz by tiše zůstal mimo zeď.")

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
        """Stejný vstup dá pokaždé stejný text, jinak se vyrobený výtah mění bez věcné změny a reinstalace nejde porovnat se zdrojem."""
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
            "Výtah není stabilní, takže dvě výroby z téhož zdroje dají jiný soubor.",
        )


# Druhé kolo pokusů o obejití od čtenáře bez kontextu, nad výslovným výběrem v
# `tools/managed.json`. Tvar pravidel podle https://code.claude.com/docs/en/permissions
# (#tool-name-wildcards, #mcp, #wildcard-patterns, #special-characters-and--negation).

EMPTY = {"wall": [], "outside": {}}


def unmarked(rule):
    """Nahlásí `problems()` zákaz `rule`, když o něm nikdo nerozhodl?"""
    found, _ = managed.problems(settings_with(rule), EMPTY)
    return rule in found


def blocks(settings, selection):
    """Zastaví `main()` výrobu výtahu? Výjimka zastaví také."""
    try:
        if managed.errors(settings, selection):
            return True
        found, dangling = managed.problems(settings, selection)
    except Exception:
        return True
    return bool(found or dangling)


def wall_of(settings, wall):
    return managed.build(settings, wall)["permissions"]["deny"]


class Escape2(unittest.TestCase):
    # --- Skutečné soubory -------------------------------------------------

    def test_real_files_have_no_problems(self):
        """Na skutečném settings.json a managed.json kontrola nic nehlásí."""
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        selection = managed.load_selection(ROOT / "tools" / "managed.json")
        self.assertEqual(
            managed.problems(settings, selection),
            ([], []),
            "Kontrola hlásí problém na skutečných souborech, takže výtah dnes nejde vyrobit vůbec.",
        )

    def test_real_wall_is_complete(self):
        """Každá položka skutečného `wall` skončí ve výtahu."""
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        selection = managed.load_selection(ROOT / "tools" / "managed.json")
        out = wall_of(settings, selection["wall"])
        missing = [r for r in selection["wall"] if r not in out]
        self.assertEqual(
            missing, [], "Zákaz označený do zdi ve výtahu chybí, takže zeď ho nedrží."
        )

    # --- Pevné části výtahu ----------------------------------------------

    def test_bypass_always_disabled_and_self_edit_rule_disabled(self):
        """Režim bypass je vypnutý vždy a pravidlo proti úpravě settings.json je připravené vypnuté."""
        hostile = {
            "permissions": {
                "deny": [],
                "allow": ["Read(//**/.env)"],
                "defaultMode": "bypassPermissions",
                "disableBypassPermissionsMode": None,
            }
        }
        for settings in ({}, {"permissions": {}}, hostile):
            with self.subTest(settings=settings):
                perms = managed.build(settings, [])["permissions"]
                self.assertEqual(
                    perms["disableBypassPermissionsMode"],
                    "disable",
                    "Výtah nevypíná bypass, takže agent v režimu bypass obejde i zeď.",
                )
                self.assertEqual(
                    set(perms),
                    {"deny", "disableBypassPermissionsMode"},
                    "Do výtahu proniklo jiné nastavení ze settings.json, třeba allow nebo defaultMode.",
                )
                self.assertEqual(
                    perms["deny"][-1],
                    managed.SELF_EDIT_RULE,
                    "Chybí připravené pravidlo proti úpravě settings.json.",
                )
        self.assertTrue(
            managed.SELF_EDIT_RULE.endswith(".DISABLED)")
            and managed.SELF_EDIT_RULE != "Edit(~/.claude/settings.json)",
            "Pravidlo proti úpravě settings.json je zapnuté, takže si Claude nastavení neupraví ani na žádost.",
        )

    def test_render_roundtrip(self):
        """Vyrenderovaný výtah je platný JSON se stejným obsahem."""
        built = managed.build(settings_with("Read(//**/.env)"), ["Read(//**/.env)"])
        self.assertEqual(
            json.loads(managed.render(built)),
            built,
            "Výtah se nedá načíst zpátky, a managed settings, které nejdou načíst, nespustí žádnou session.",
        )

    # --- Výběr: co jde do zdi ---------------------------------------------

    def test_only_wall_rules_enter(self):
        """Do zdi jde jen to, co je ve `wall`; neoznačené, `outside`, allow ani ask ne."""
        settings = {
            "permissions": {
                "deny": ["Read(//**/.env)", "Read(//**/.npmrc)", "Bash(git clean:*)"],
                "allow": ["Read(//**/.pypirc)"],
                "ask": ["Read(**/*token*)"],
            }
        }
        out = wall_of(settings, ["Read(//**/.env)"])
        self.assertEqual(
            out,
            ["Read(//**/.env)", managed.SELF_EDIT_RULE],
            "Do zdi se dostalo pravidlo, o kterém nikdo nerozhodl, že tam patří.",
        )

    def test_wall_rule_missing_in_deny_is_reported(self):
        """Položka `wall`, která v deny chybí, se nahlásí a výtah se nevyrobí."""
        rule = "mcp__claude_ai_Gmail__send_message"
        settings = settings_with("Bash(git clean:*)")
        self.assertNotIn(rule, wall_of(settings, [rule]))
        _, dangling = managed.problems(settings, {"wall": [rule], "outside": {}})
        self.assertIn(
            rule,
            dangling,
            "Zákaz smazaný ze settings.json by tiše vypadl i ze zdi.",
        )

    def test_outside_rule_missing_in_deny_is_reported(self):
        """I položka `outside`, která v deny chybí, se nahlásí."""
        rule = "Read(//**/.netrc)"
        _, dangling = managed.problems(
            settings_with(), {"wall": [], "outside": {rule: "důvod"}}
        )
        self.assertIn(
            rule,
            dangling,
            "Zastaralé rozhodnutí v `outside` by zůstalo viset bez povšimnutí.",
        )

    def test_rule_in_wall_and_outside_still_enters_wall(self):
        """Pravidlo ve `wall` i v `outside` skončí ve zdi – rozpor se řeší v bezpečném směru."""
        rule = "Read(//**/.env)"
        out = wall_of(settings_with(rule), [rule])
        self.assertIn(rule, out, "Rozporné označení by zákaz vyřadilo ze zdi.")
        # Rozporné označení výrobu zastaví – i to je bezpečný směr.
        self.assertTrue(
            blocks(settings_with(rule), {"wall": [rule], "outside": {rule: "x"}})
        )

    def test_deny_order_and_duplicates(self):
        """Výtah drží pořadí z deny a duplicita nic neodstraní."""
        deny = ["Read(//**/.npmrc)", "Read(//**/.env)", "Read(//**/.env)"]
        out = wall_of(settings_with(*deny), ["Read(//**/.env)", "Read(//**/.npmrc)"])
        self.assertEqual(
            out[:-1],
            deny,
            "Výtah mění pořadí nebo ztrácí zákaz, a u negací v deny na pořadí záleží.",
        )

    def test_whitespace_and_unicode_variants_are_reported(self):
        """Zákaz v deny zapsaný jinak než ve `wall` (mezera, Unicode) kontrola zastaví."""
        gmail = "mcp__claude_ai_Gmail__send_message"
        path = unicodedata.normalize("NFC", "Read(//Users/x/účty/hesla.txt)")
        cases = [
            ("Read(//**/.env) ", "Read(//**/.env)"),
            (" " + gmail, gmail),
            (gmail.replace("i", "\u0456"), gmail),  # cyrilské і
            (unicodedata.normalize("NFD", path), path),
        ]
        for deny_rule, wall_rule in cases:
            with self.subTest(deny=deny_rule):
                self.assertTrue(
                    blocks(
                        settings_with(deny_rule), {"wall": [wall_rule], "outside": {}}
                    ),
                    "Varianta zápisu by tiše vyřadila zákaz ze zdi.",
                )

    def test_malformed_selection_fails_closed(self):
        """Poškozený managed.json výrobu zastaví, místo aby zeď vyprázdnil."""
        settings = settings_with("Read(//**/.env)")
        for selection in (
            {"wall": ["Read(//**/.env)"]},
            {"outside": {}},
            {"wall": "Read(//**/.env)", "outside": {}},
            {"wall": ["Read(//**/.env)"], "outside": None},
            {},
        ):
            with self.subTest(selection=selection):
                self.assertTrue(
                    blocks(settings, selection),
                    "Poškozený výběr by prošel a výtah by vznikl bez rozhodnutí o zákazech.",
                )

    def test_malformed_deny_entries_fail_closed(self):
        """Zákaz, který není řetězec, výrobu zastaví."""
        for bad in (None, 1, True, ["Read(//**/.env)"], {"rule": "Read(//**/.env)"}):
            with self.subTest(entry=bad):
                self.assertTrue(
                    blocks(settings_with(bad), {"wall": [1], "outside": {}}),
                    "Nesmyslná položka deny by prošla kontrolou a mohla skončit ve zdi.",
                )

    # --- Co musí projít rozhodnutím ---------------------------------------

    def test_gmail_variants_are_flagged(self):
        """Gmail v jakémkoli zápisu a glob přes MCP se nahlásí."""
        for rule in (
            "mcp__claude_ai_Gmail__send_message",
            "mcp__claude_ai_GMAIL__forward",
            "mcp__claude_ai_Gmail",
            "mcp__claude_ai_Gmail__*",
            "mcp__*",
            "mcp__*__send_message",
            "*",
            "mcp__plugin_google_gmail__send",
            "Bash(gog gmail send:*)",
            "WebFetch(domain:gmail.googleapis.com)",
        ):
            with self.subTest(rule=rule):
                self.assertTrue(
                    unmarked(rule), "Zákaz chránící poštu by prošel bez rozhodnutí."
                )

    def test_file_tool_rules_are_always_flagged(self):
        """Každé pravidlo Read/Edit/Write se nahlásí, i pro druh tajemství mimo seznam slov.

        Záměrné přiblížení shora: cenou je, že i osobní pravidlo jako
        `Edit(**/package-lock.json)` musí do `outside` s důvodem.
        """
        for rule in (
            "Read(//**/.gnupg/**)",
            "Edit(~/.pgpass)",
            "Write(//**/.vault-token)",
            "Read",
            "Edit",
            "Read(~/Library/Keychains/**)",
        ):
            with self.subTest(rule=rule):
                self.assertTrue(
                    unmarked(rule),
                    "Zákaz souborového nástroje by prošel bez rozhodnutí.",
                )

    def test_known_secret_words_are_flagged(self):
        """Známé druhy tajemství v jiných nástrojích a v jiné velikosti písmen se nahlásí."""
        for rule in (
            "Bash(cat ~/.ssh/id_rsa)",
            "Bash(CAT ~/.SSH/ID_ED25519)",
            "Bash(security find-generic-password:*)",
            "Bash(security dump-keychain:*)",
            "Bash(security unlock-keychain:*)",
            "Bash(cat .env)",
            "Bash(aws configure export-credentials:*)",
            "Bash(gpg --export-secret-keys:*)",
            "NotebookEdit(//**/.env)",
            "Grep(//**/secrets/**)",
            "PowerShell(Get-Content *id_rsa*)",
        ):
            with self.subTest(rule=rule):
                self.assertTrue(
                    unmarked(rule), "Zákaz chránící tajemství by prošel bez rozhodnutí."
                )

    # --- Druhy zákazů, které by odhad podle tvaru zápisu nepoznal ---------------

    def test_tool_name_glob_covering_mail_is_flagged(self):
        """Glob na místě jména nástroje, který pokryje odeslání mailu, se nahlásí."""
        for rule in ("*__send_message", "*__forward", "mcp_*", "m*"):
            with self.subTest(rule=rule):
                self.assertTrue(
                    unmarked(rule),
                    "Deny glob pokrývající odeslání či přeposlání mailu by zůstal mimo zeď bez rozhodnutí.",
                )

    def test_other_mail_connector_is_flagged(self):
        """Zákaz odeslání či smazání mailu přes jiný poštovní konektor než Gmail se nahlásí."""
        for rule in (
            "mcp__fastmail__send_email",
            "mcp__outlook__send_mail",
            "mcp__claude_ai_Outlook__delete_message",
            "mcp__apple_mail",
        ):
            with self.subTest(rule=rule):
                self.assertTrue(
                    unmarked(rule),
                    "Zákaz odeslání mailu přes jiný konektor by zůstal mimo zeď bez rozhodnutí.",
                )

    def test_cli_mail_sending_is_flagged(self):
        """Zákaz odeslání mailu z příkazové řádky se nahlásí."""
        for rule in (
            "Bash(sendmail:*)",
            "Bash(msmtp:*)",
            "Bash(himalaya message send:*)",
        ):
            with self.subTest(rule=rule):
                self.assertTrue(
                    unmarked(rule),
                    "Zákaz odeslání mailu přes shell by zůstal mimo zeď bez rozhodnutí.",
                )

    def test_whole_keychain_cli_is_flagged(self):
        """Zákaz celého nástroje `security` (klíčenka macOS) se nahlásí."""
        for rule in ("Bash(security:*)", "Bash(security *)", "Bash(security export:*)"):
            with self.subTest(rule=rule):
                self.assertTrue(
                    unmarked(rule),
                    "Zákaz přístupu ke klíčence by zůstal mimo zeď bez rozhodnutí.",
                )

    def test_token_cli_is_flagged(self):
        """Zákaz příkazu, který vypíše token nebo heslo ze správce hesel, se nahlásí."""
        for rule in (
            "Bash(gh auth token:*)",
            "Bash(op read:*)",
            "Bash(gcloud auth print-access-token:*)",
            "Bash(pass show:*)",
        ):
            with self.subTest(rule=rule):
                self.assertTrue(
                    unmarked(rule),
                    "Zákaz vypsání tokenu by zůstal mimo zeď bez rozhodnutí.",
                )

    def test_secret_files_outside_word_list_in_bash_are_flagged(self):
        """Bash zákaz čtení souboru s tajemstvím mimo seznam slov se nahlásí.

        `.config/gh/hosts.yml` je ve `wall` jako tajemství, ve SECRET_WORDS ale chybí.
        """
        for rule in (
            "Bash(cat ~/.config/gh/hosts.yml)",
            "Bash(cat ~/.pgpass)",
            "Bash(cat ~/.gnupg/*)",
            "Bash(cat ~/.vault-token)",
        ):
            with self.subTest(rule=rule):
                self.assertTrue(
                    unmarked(rule),
                    "Zákaz čtení souboru s tajemstvím přes shell by zůstal mimo zeď bez rozhodnutí.",
                )

    # --- Díry: falešný poplach --------------------------------------------

    # --- Díry: obejití výběru ---------------------------------------------

    def test_string_deny_cannot_silently_empty_wall(self):
        """Deny zapsané jako řetězec místo seznamu nesmí tiše vyprázdnit zeď."""
        rule = "mcp__claude_ai_Gmail__send_message"
        settings = {"permissions": {"deny": rule}}
        selection = {"wall": [rule], "outside": {}}
        self.assertTrue(
            rule in wall_of(settings, [rule]) or blocks(settings, selection),
            "Přepis deny na řetězec projde kontrolou (`in` na řetězci hledá podřetězec) a výtah vyjde bez zákazu odeslání mailu.",
        )

    def test_negation_never_enters_wall(self):
        """Negace `!` se do zdi nedostane, protože ve zdi vyřízne cesty z jiných zákazů zdi."""
        deny = ["Read(*.env)", "Read(!sample.env)"]
        settings = settings_with(*deny)
        out = wall_of(settings, deny)
        negations = [r for r in out if "(!" in r]
        self.assertTrue(
            not negations or blocks(settings, {"wall": deny, "outside": {}}),
            "Negace ve zdi otevře soubory, které jiný zákaz zdi zavírá, a kontrola na to neupozorní.",
        )

    def test_outside_requires_reason(self):
        """Zákaz v `outside` bez důvodu se nahlásí."""
        rule = "mcp__claude_ai_Gmail__send_message"
        for outside in ([rule], {rule: ""}, {rule: None}, {rule: "   "}):
            with self.subTest(outside=outside):
                self.assertTrue(
                    blocks(settings_with(rule), {"wall": [], "outside": outside}),
                    "Zákaz odeslání mailu jde ze zdi vyřadit bez jediného slova důvodu.",
                )


class Check(unittest.TestCase):
    """`--check`: zapnuté pravidlo proti úpravě `settings.json` rozdílem není, skutečný rozdíl ano."""

    SETTINGS = {
        "permissions": {"deny": ["Read(//**/.env)", "mcp__claude_ai_Gmail__reply"]}
    }

    def run_check(self, installed):
        built = build(self.SETTINGS)
        text = installed if isinstance(installed, str) else managed.render(installed)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = managed.check(text, built)
        return code, out.getvalue()

    def enabled(self, deny):
        return [
            managed.SELF_EDIT_RULE_ENABLED if r == managed.SELF_EDIT_RULE else r
            for r in deny
        ]

    def test_enabled_form_is_the_disabled_one_without_suffix(self):
        self.assertEqual(
            managed.SELF_EDIT_RULE.replace(".DISABLED", ""),
            managed.SELF_EDIT_RULE_ENABLED,
        )
        self.assertNotEqual(managed.SELF_EDIT_RULE, managed.SELF_EDIT_RULE_ENABLED)

    def test_disabled_rule_matches(self):
        code, out = self.run_check(build(self.SETTINGS))
        self.assertEqual(code, 0, out)
        self.assertIn("je vypnuté", out)

    def test_enabled_rule_matches_and_is_reported(self):
        installed = build(self.SETTINGS)
        installed["permissions"]["deny"] = self.enabled(
            installed["permissions"]["deny"]
        )
        code, out = self.run_check(installed)
        self.assertEqual(code, 0, out)
        self.assertIn("je zapnuté", out)
        self.assertNotIn("vypadl", out)

    def test_real_difference_shows_with_enabled_rule(self):
        installed = build({"permissions": {"deny": ["Read(//**/.env)"]}})
        installed["permissions"]["deny"] = self.enabled(
            installed["permissions"]["deny"]
        )
        code, out = self.run_check(installed)
        self.assertEqual(code, 1, out)
        self.assertIn("do zdi by přibyl: mcp__claude_ai_Gmail__reply", out)
        self.assertNotIn("settings.json)", out.split("liší")[1])

    def test_both_forms_at_once_are_a_difference(self):
        installed = build(self.SETTINGS)
        installed["permissions"]["deny"].append(managed.SELF_EDIT_RULE_ENABLED)
        code, out = self.run_check(installed)
        self.assertEqual(code, 1, out)

    def test_invalid_installed_file_fails(self):
        for text in ("{", "[]"):
            with self.subTest(text=text):
                code, _ = self.run_check(text)
                self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
