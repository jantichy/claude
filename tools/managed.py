"""Vyrobí managed settings z uživatelského `settings.json`.

Managed settings (`/Library/Application Support/ClaudeCode/managed-settings.json`
na macOS) jsou jediné nastavení, které Claude Code pod uživatelem nepřepíše:
soubor patří rootovi a mění se jen přes `sudo`. Pravidla, která mají držet,
i když agent přepíše `~/.claude/settings.json`, se proto kopírují tam.

Zdrojem zůstává `settings.json` – managed soubor je jeho výtah, aby pravidla
stála na jednom místě. Které zákazy z `permissions.deny` do výtahu jdou, se
neodvozuje z tvaru zápisu, ale stojí výslovně v `tools/managed.json`: seznam
`wall` (do zdi) a `outside` (vypadá ochranně, ale zůstává jen v uživatelském
nastavení, s důvodem). Zákaz, který vypadá ochranně (`looks_protective`) a
není ani v jednom, nebo položka seznamu, která v `deny` není, zastaví výrobu
výtahu i `--check` – zapomenutá značka se ozve, místo aby zákaz tiše zůstal
venku. K tomu vždycky vypnutý režim bypass.

Navíc stojí v managed souboru připravené, ale vypnuté pravidlo proti úpravě
samotného `settings.json` (`SELF_EDIT_RULE`). Vypnuté je příponou `.DISABLED`,
takže je platné a na nic nemíří; zapne se smazáním přípony přímo v managed
souboru (`sudo nano`). Komentář místo přípony nejde – soubor je JSON a managed
settings, které nejdou načíst, nespustí žádnou session. Zapnuté pravidlo
zastaví nástroje Edit a Write, přesměrování i `sed -i`, ne skript, který
soubor otevře sám; a Claude si pak nastavení neupraví ani na žádost.

Použití:
  python3 tools/managed.py OUT        zapíše výtah do souboru OUT
  python3 tools/managed.py --check    porovná výtah s nainstalovaným souborem

Instalace výtahu potřebuje heslo správce, takže ji pouští člověk, ne agent;
příkaz vypíše skript po zápisu.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ROOT / "settings.json"
INSTALLED = Path("/Library/Application Support/ClaudeCode/managed-settings.json")
SELECTION = ROOT / "tools" / "managed.json"
SELF_EDIT_RULE = "Edit(~/.claude/settings.json.DISABLED)"

# Co vypadá jako ochrana tajemství nebo pošty. Rozhoduje se jen o tom, jestli si
# zákaz někdo prohlédl – do zdi ho pošle až zápis do `wall`, ne tahle shoda.
SECRET_WORDS = (
    ".env",
    "credential",
    "secret",
    ".pem",
    ".key",
    ".ssh",
    "id_rsa",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    ".aws",
    ".kube",
    ".docker",
    ".npmrc",
    ".pypirc",
    ".netrc",
    ".git-credentials",
    "auth.json",
    "master.key",
    ".jks",
    ".htpasswd",
    ".p12",
    ".pfx",
    ".keystore",
    "keychain",
    "security find-",
    "security dump-",
)


def looks_protective(rule):
    """Zákaz, o kterém se musí rozhodnout, jestli patří do zdi."""
    tool = rule.split("(", 1)[0]
    if tool in ("Read", "Edit", "Write") or "gmail" in rule.lower():
        return True
    if tool.startswith("mcp__") and "*" in tool or tool == "*":
        return True  # glob na místě jména nástroje může zakrýt i poštu
    return any(word in rule.lower() for word in SECRET_WORDS)


def load_selection(path=SELECTION):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def deny_rules(settings):
    return settings.get("permissions", {}).get("deny", [])


def problems(settings, selection):
    """Neoznačené ochranné zákazy a položky výběru, které v `deny` nejsou."""
    deny = deny_rules(settings)
    marked = set(selection["wall"]) | set(selection["outside"])
    unmarked = [r for r in deny if looks_protective(r) and r not in marked]
    dangling = [r for r in sorted(marked) if r not in deny]
    return unmarked, dangling


def build(settings, wall=None):
    wall = set(load_selection()["wall"] if wall is None else wall)
    return {
        "permissions": {
            "deny": [rule for rule in deny_rules(settings) if rule in wall]
            + [SELF_EDIT_RULE],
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
    settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    selection = load_selection()
    unmarked, dangling = problems(settings, selection)
    for rule in unmarked:
        print(f"Zákaz vypadá ochranně, ale v {SELECTION.name} není: {rule}")
    for rule in dangling:
        print(f"V {SELECTION.name} je zákaz, který v settings.json není: {rule}")
    if unmarked or dangling:
        print("Doplň ho do `wall`, nebo do `outside` s důvodem; výtah se nevyrobil.")
        return 1
    managed = render(build(settings, selection["wall"]))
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
