"""Testy `hooks/managed.py`, který vyrábí managed settings z `settings.json`.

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
spec = importlib.util.spec_from_file_location("managed", ROOT / "hooks" / "managed.py")
managed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(managed)


class Build(unittest.TestCase):
    def test_keeps_secret_and_mail_rules(self):
        deny = [
            "Read(//**/.env)",
            "Edit(//**/.ssh/*)",
            "mcp__claude_ai_Gmail__send_message",
        ]
        result = managed.build({"permissions": {"deny": deny}})
        self.assertEqual(result["permissions"]["deny"], deny + [managed.SELF_EDIT_RULE])

    def test_drops_everything_else(self):
        deny = ["Bash(git push --force:*)", "Bash(git cc:*)", "WebFetch", "Write(//x)"]
        result = managed.build({"permissions": {"deny": deny}})
        self.assertEqual(result["permissions"]["deny"], [managed.SELF_EDIT_RULE])

    def test_bypass_always_disabled(self):
        for settings in (
            {},
            {"permissions": {}},
            {"permissions": {"deny": ["Read(//a)"]}},
        ):
            result = managed.build(settings)
            self.assertEqual(
                result["permissions"]["disableBypassPermissionsMode"], "disable"
            )

    def test_rule_prefix_must_match_whole_tool_name(self):
        result = managed.build(
            {"permissions": {"deny": ["ReadMcpResourceTool", "EditNotebook"]}}
        )
        self.assertEqual(result["permissions"]["deny"], [managed.SELF_EDIT_RULE])

    def test_self_edit_rule_ships_disabled(self):
        # Zapnuté by Claudovi zakázalo upravit si nastavení i na žádost;
        # zapíná se jen ručně v ukázce, ne generátorem.
        self.assertTrue(managed.SELF_EDIT_RULE.endswith(".DISABLED)"))
        self.assertIn(managed.SELF_EDIT_RULE, managed.build({})["permissions"]["deny"])

    def test_real_settings_yield_valid_json(self):
        settings = json.loads((ROOT / "settings.json").read_text(encoding="utf-8"))
        rendered = managed.render(managed.build(settings))
        parsed = json.loads(rendered)
        self.assertTrue(
            all(managed.is_protected(r) for r in parsed["permissions"]["deny"])
        )


if __name__ == "__main__":
    unittest.main()
