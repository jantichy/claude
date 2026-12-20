"""Vyrobí managed settings z uživatelského `settings.json`.

Managed settings (`/Library/Application Support/ClaudeCode/managed-settings.json`
na macOS) jsou jediné nastavení, které Claude Code pod uživatelem nepřepíše:
soubor patří rootovi a mění se jen přes `sudo`. Pravidla, která mají držet,
i když agent přepíše `~/.claude/settings.json`, se proto kopírují tam.

Zdrojem zůstává `settings.json` – managed soubor je jeho výtah, aby pravidla
stála na jednom místě. Které zákazy z `permissions.deny` do výtahu jdou, se
neodvozuje z tvaru zápisu, ale stojí výslovně v `tools/managed.json`: seznam
`wall` (do zdi) a `outside` (zůstává jen v uživatelském nastavení, s důvodem).
Rozhodnutý musí být každý zákaz: nerozhodnutý zákaz, položka výběru, která v
`deny` není, nebo vadný vstup výrobu výtahu zastaví – zapomenuté rozhodnutí se
ozve, místo aby zákaz tiše zůstal venku. K tomu vždycky vypnutý režim bypass.

Navíc stojí v managed souboru připravené, ale vypnuté pravidlo proti úpravě
samotného `settings.json` (`SELF_EDIT_RULE`). Vypnuté je příponou `.DISABLED`,
takže je platné a na nic nemíří; zapne se smazáním přípony přímo v managed
souboru (`sudo nano`). Komentář místo přípony nejde – soubor je JSON a managed
settings, které nejdou načíst, nespustí žádnou session. Zapnuté pravidlo
zastaví nástroje Edit a Write, přesměrování i `sed -i`, ne skript, který
soubor otevře sám; a Claude si pak nastavení neupraví ani na žádost.
`--check` bere zapnutou i vypnutou podobu toho pravidla jako shodnou a stav jen
vypíše – jinak by zapnuté pravidlo hlásilo rozdíl pořád a skutečný by se ztratil.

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
SELF_EDIT_RULE_ENABLED = "Edit(~/.claude/settings.json)"


def load_selection(path=SELECTION):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def deny_rules(settings):
    return settings.get("permissions", {}).get("deny", [])


def errors(settings, selection):
    """Vstupy, nad kterými se výtah nesmí vyrobit – nečekaný typ se zastaví, ne propustí."""
    out = []
    deny = (
        settings.get("permissions", {}).get("deny", [])
        if isinstance(settings, dict)
        else None
    )
    if not isinstance(deny, list) or not all(isinstance(r, str) for r in deny):
        out.append("settings.json: permissions.deny musí být seznam řetězců")
    wall = selection.get("wall") if isinstance(selection, dict) else None
    outside = selection.get("outside") if isinstance(selection, dict) else None
    if not isinstance(wall, list) or not all(isinstance(r, str) for r in wall):
        out.append(f"{SELECTION.name}: `wall` musí být seznam řetězců")
        wall = []
    if not isinstance(outside, dict):
        out.append(f"{SELECTION.name}: `outside` musí být objekt zákaz → důvod")
        outside = {}
    for rule, reason in outside.items():
        if not isinstance(reason, str) or not reason.strip():
            out.append(f"{SELECTION.name}: zákaz v `outside` nemá důvod: {rule}")
        if rule in wall:
            out.append(f"{SELECTION.name}: zákaz je ve `wall` i v `outside`: {rule}")
    for rule in wall:
        if rule.startswith("!") or "(!" in rule:
            # výjimka by v managed settings oslabila ostatní zákazy ve zdi
            out.append(f"{SELECTION.name}: výjimka s `!` do zdi nepatří: {rule}")
    return out


def problems(settings, selection):
    """Nerozhodnuté zákazy a položky výběru, které v `deny` nejsou.

    Rozhodnutý musí být každý zákaz – ve `wall`, nebo v `outside` s důvodem.
    Odhad, který zákaz „vypadá ochranně“, by nepoznal každý nový druh tajemství
    ani poštovní konektor, a díru by udělal tiše.
    """
    deny = deny_rules(settings)
    marked = set(selection["wall"]) | set(selection["outside"])
    unmarked = [r for r in deny if r not in marked]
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


def as_disabled(installed):
    """Nainstalovaný výtah s pravidlem proti úpravě `settings.json` ve vypnuté podobě.

    Vrátí dvojici (výtah k porovnání, je-li pravidlo zapnuté). Zapíná se ručně
    v nainstalovaném souboru, výtah ho nese vždy vypnuté – rozdílem to není.
    """
    perms = installed.get("permissions") if isinstance(installed, dict) else None
    deny = perms.get("deny") if isinstance(perms, dict) else None
    if not isinstance(deny, list) or SELF_EDIT_RULE_ENABLED not in deny:
        return installed, False
    swapped = [SELF_EDIT_RULE if r == SELF_EDIT_RULE_ENABLED else r for r in deny]
    return {**installed, "permissions": {**perms, "deny": swapped}}, True


def check(installed_text, built):
    """Porovná nainstalovaný soubor s výtahem; vypíše výsledek a vrátí návratový kód."""
    try:
        installed = json.loads(installed_text)
    except json.JSONDecodeError as e:
        print(f"Nainstalované managed settings nejsou platný JSON: {e}")
        return 1
    if not isinstance(installed, dict):
        print("Nainstalované managed settings nejsou objekt JSON.")
        return 1
    compared, enabled = as_disabled(installed)
    state = "zapnuté" if enabled else "vypnuté"
    print(f"Pravidlo proti úpravě settings.json je {state}.")
    if compared != built:
        print("Nainstalované managed settings se liší od výtahu ze settings.json.")
        print_diff(compared, built)
        return 1
    print("Nainstalované managed settings sedí se settings.json.")
    return 0


def print_diff(installed, built):
    """Které zákazy by reinstalace ze zdi vyřadila a které přidala."""
    now = installed.get("permissions", {}).get("deny", [])
    new = built["permissions"]["deny"]
    for rule in now:
        if rule not in new:
            print(f"  ze zdi by vypadl: {rule}")
    for rule in new:
        if rule not in now:
            print(f"  do zdi by přibyl: {rule}")


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    selection = load_selection()
    failed = errors(settings, selection)
    if not failed:
        unmarked, dangling = problems(settings, selection)
        failed += [f"Zákaz není rozhodnutý ve {SELECTION.name}: {r}" for r in unmarked]
        failed += [
            f"Ve {SELECTION.name} je zákaz, který v settings.json není: {r}"
            for r in dangling
        ]
    if failed:
        print("\n".join(failed))
        print("Doplň zákaz do `wall`, nebo do `outside` s důvodem; výtah se nevyrobil.")
        return 1
    managed = render(build(settings, selection["wall"]))
    if argv[1] == "--check":
        if not INSTALLED.exists():
            print(f"Managed settings nejsou nainstalované: {INSTALLED}")
            return 1
        return check(INSTALLED.read_text(encoding="utf-8"), json.loads(managed))
    out = Path(argv[1]).resolve()
    out.write_text(managed, encoding="utf-8")
    print(f"Výtah zapsaný do {out}. Nainstaluje ho (s heslem správce):")
    print(install_command(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
