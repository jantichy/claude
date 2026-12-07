"""Vyrobí managed settings z uživatelského `settings.json`.

Managed settings (`/Library/Application Support/ClaudeCode/managed-settings.json`
na macOS) jsou jediné nastavení, které Claude Code pod uživatelem nepřepíše:
soubor patří rootovi a mění se jen přes `sudo`. Pravidla, která mají držet,
i když agent přepíše `~/.claude/settings.json`, se proto kopírují tam.

Zdrojem zůstává `settings.json` – managed soubor je jeho výtah, aby pravidla
stála na jednom místě. Výtah bere z `permissions.deny` jen pravidla, která
chrání tajemství a poštu (`Read`, `Edit` a nástroje Gmailu); git příkazy
zůstávají jen v uživatelském nastavení, protože hlídají historii, ne únik.
K tomu vždycky vypnutý režim bypass.

Navíc stojí v managed souboru připravené, ale vypnuté pravidlo proti úpravě
samotného `settings.json` (`SELF_EDIT_RULE`). Vypnuté je příponou `.DISABLED`,
takže je platné a na nic nemíří; zapne se smazáním přípony přímo v managed
souboru (`sudo nano`). Komentář místo přípony nejde – soubor je JSON a managed
settings, které nejdou načíst, nespustí žádnou session. Zapnuté pravidlo
zastaví nástroje Edit a Write, přesměrování i `sed -i`, ne skript, který
soubor otevře sám; a Claude si pak nastavení neupraví ani na žádost.

Použití:
  python3 hooks/managed.py OUT        zapíše výtah do souboru OUT
  python3 hooks/managed.py --check    porovná výtah s nainstalovaným souborem

Instalace výtahu potřebuje heslo správce, takže ji pouští člověk, ne agent;
příkaz vypíše skript po zápisu.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ROOT / "settings.json"
INSTALLED = Path("/Library/Application Support/ClaudeCode/managed-settings.json")
PROTECTED_TOOLS = ("Read(", "Edit(")
PROTECTED_PREFIXES = ("mcp__claude_ai_Gmail__",)
SELF_EDIT_RULE = "Edit(~/.claude/settings.json.DISABLED)"


def is_protected(rule):
    return rule.startswith(PROTECTED_TOOLS) or rule.startswith(PROTECTED_PREFIXES)


def build(settings):
    deny = settings.get("permissions", {}).get("deny", [])
    return {
        "permissions": {
            "deny": [rule for rule in deny if is_protected(rule)] + [SELF_EDIT_RULE],
            "disableBypassPermissionsMode": "disable",
        }
    }


def render(managed):
    return json.dumps(managed, ensure_ascii=False, indent=2) + "\n"


def install_command(out):
    target = str(INSTALLED)
    script = (
        f'mkdir -p \\"{INSTALLED.parent}\\" && '
        f'cp \\"{out}\\" \\"{target}\\" && chmod 644 \\"{target}\\"'
    )
    return f"osascript -e 'do shell script \"{script}\" with administrator privileges'"


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    managed = render(build(json.loads(SETTINGS.read_text(encoding="utf-8"))))
    if argv[1] == "--check":
        if not INSTALLED.exists():
            print(f"Managed settings nejsou nainstalované: {INSTALLED}")
            return 1
        if INSTALLED.read_text(encoding="utf-8") != managed:
            print("Nainstalované managed settings se liší od výtahu ze settings.json.")
            return 1
        print("Nainstalované managed settings sedí se settings.json.")
        return 0
    out = Path(argv[1]).resolve()
    out.write_text(managed, encoding="utf-8")
    print(f"Výtah zapsaný do {out}. Nainstaluje ho (s heslem správce):")
    print(install_command(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
