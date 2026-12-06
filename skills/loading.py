#!/usr/bin/env python3
"""Kaskáda načítání: kdo komu dává pokyn k načtení, jak hluboko a kam nevede nic.

Pravidla, která skript hlídá, drží ~/.claude/standards/loading.md. Skript čte
hrany ze tří míst:

1. **Vstupní soubor** (kořen `~/.claude/CLAUDE.md`, projektový `CLAUDE.md`)
   a všechno, co natvrdo importuje (`@cesta`), se čte **celé** – je to
   rozcestník a import se do něj rozbalí. Hranou je každá cesta v backticku
   (`` `~/Context/Web/web.md` ``) i v markdownovém odkazu (`[…](web.md)`),
   která vede na existující `.md` nebo adresář.
2. **Soubor skillu** (každý `.md` v adresáři skillu) se čte taky celý: skill
   si soubory načítá podle svého postupu, ne podle bloku. Je to vědomé
   nadhodnocení – zmínka bez pokynu k načtení se počítá jako hrana, takže
   kontrola může přehlédnout soubor bez cesty, ale nevyrobí falešný poplach.
3. **Ostatní soubory** jen v bloku `## Kdy si co načíst` (od nadpisu po další
   nadpis úrovně 1–2). Mimo blok nesmí stát pokyn „načti si“ s cestou.

Cesta se řeší takhle: `~/…` od domovského adresáře; jinak od adresáře souboru,
a když tam nic není, od kořene domény (první adresář pod kořenem repozitáře,
ve kterém soubor leží) – tak se v `~/Context` píšou odkazy uvnitř domény.
Cesta se zástupným symbolem (`invoicing/<klient>.md`) znamená všechny `.md`
v tom adresáři. Cesta končící `/` znamená hlavní soubor adresáře
(`Analytics/` → `Analytics/analytics.md`); nemá-li adresář hlavní soubor,
všechny jeho `.md` – ale jen stojí-li na témže řádku pokyn „načti si“. Holá
zmínka adresáře v rozcestníku („znalost leží v `~/Context/`“) hranou není:
vstupní soubor a skill se čtou celé a jinak by z kořene vedla hrana na každý
soubor každého jmenovaného adresáře. Výjimkou je hlavní soubor balíčku, který
jmenuje vlastní adresář – to jsou jeho části.

**Balíček** je adresář, jehož hlavní soubor se jmenuje jako on
(`methods/kotler/kotler.md`). Hrana z hlavního souboru balíčku na soubor
uvnitř balíčku má nulovou cenu; hlavní soubor balíčku se čte celý, protože
odkazy na části nese i jeho text (u postupu jsou obsahem, ne spouštěči),
a blok nepotřebuje.

Hloubka je nejkratší cesta od kteréhokoliv vstupu (kořen, skill, předaný
vstup); import má cenu nula, ostatní hrana jedna.

Použití:
  loading.py check --entry <soubor> [--entry …] [--skills <adresář>] [--map ~/X=<adresář>] <adresář> […]
  loading.py graph --entry <soubor> [--skills <adresář>] [--map …] [--packages | --json]

`--map` přesměruje cesty `~/…` (v CI leží repozitáře jinde než v domovském
adresáři); výchozí je `~/Context` a `~/.claude` v domovském adresáři a podle
nich se počítají i kořeny domén.

`check` vypíše nálezy nad soubory `.md` v zadaných adresářích (mimo
`sources.md`, evidenci zdrojů, kterou čte jen `/learn`):
  - soubor, ke kterému nevede žádná cesta ze vstupů,
  - soubor hlouběji než MAX_DEPTH,
  - pokyn „načti si“ s cestou mimo blok,
  - blok, který není první sekcí `##` souboru.
`graph` vypíše graf ve formátu Mermaid; `--packages` sbalí každý balíček do
jednoho uzlu. `graph --json` vypíše data pro interaktivní stránku s grafem
(uzly s hloubkou a skupinou, hrany s druhem) – Mermaid je u stovek uzlů
nečitelný a stránka ho nepoužívá.

Návratový kód: 0 čisto, 1 nálezy, 2 chyba volání.
"""

import argparse
import json
import os
import re
import sys
from collections import deque
from pathlib import Path

MAX_DEPTH = 2
BLOCK = "Kdy si co načíst"
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*$")
FENCE = re.compile(r"^\s*(```|~~~)")
CODE = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\]\(([^)\s#]+\.md)(?:#[^)]*)?\)")
IMPORT = re.compile(r"(?:^|\s)@([^\s`@]+\.md)")
# Cesta, se kterou se počítá jako s hranou: bez mezer, končí `.md` nebo `/`.
# Jinak by i `git commit -m <zpráva>` udělal ze zástupného symbolu adresář.
PATH_REF = re.compile(r"[^\s]+(?:\.md|/)")
# Cesta hned za „načti si“: v backticku nebo jako markdownový odkaz.
PATH_AFTER = re.compile(r"`[^`\s]+\.md`|\[[^\]]*\]\([^)\s]+\.md")
PATH_ANY = re.compile(r"`[^`\s]+\.md`|\]\([^)\s]+\.md")
TRIGGER = re.compile(r"načti\s+si", re.IGNORECASE)
PLACEHOLDER = re.compile(r"<[^>]+>")


def placeholder_folder(base):
    """Adresář, ve kterém vzor (`invoicing/<klient>.md`) nebo cesta končící `/` hledá soubory."""
    match = PLACEHOLDER.search(str(base))
    if match is None:
        return base
    prefix = str(base)[: match.start()]
    return Path(prefix) if prefix.endswith("/") else Path(prefix).parent


def lines_outside_fences(text):
    """Vrátí (číslo řádku, řádek) mimo bloky kódu – ukázky nejsou pokyny."""
    inside = False
    for number, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            inside = not inside
            continue
        if not inside:
            yield number, line


def block_lines(text):
    """Řádky bloku spouštěčů a číslo jeho nadpisu (None, nemá-li soubor blok)."""
    start, out = None, []
    for number, line in lines_outside_fences(text):
        match = HEADING.match(line)
        if match and len(match.group(1)) <= 2:
            if start is not None:
                break
            if match.group(2) == BLOCK and len(match.group(1)) == 2:
                start = number
            continue
        if start is not None:
            out.append((number, line))
    return start, out


def first_section(text):
    for _, line in lines_outside_fences(text):
        match = HEADING.match(line)
        if match and len(match.group(1)) == 2:
            return match.group(2)
    return None


class Cascade:
    def __init__(self, home, maps):
        self.home = home
        # `~/Context` → skutečný adresář; v CI leží repozitáře jinde než v ~.
        self.maps = {prefix: target.resolve() for prefix, target in maps.items()}
        self.repos = list(self.maps.values())

    def tilde(self, ref):
        """Cesta `~/…` → skutečná cesta podle --map, jinak od domovského adresáře."""
        for prefix, target in self.maps.items():
            if ref == prefix or ref.startswith(prefix + "/"):
                return target / ref[len(prefix) :].lstrip("/")
        return self.home / ref[2:]

    def shown(self, path):
        """Skutečná cesta → `~/…`, jak ji píšou pravidla."""
        for prefix, target in self.maps.items():
            if path.is_relative_to(target):
                return f"{prefix}/{path.relative_to(target)}"
        return str(path)

    def domain_root(self, path):
        for repo in self.repos:
            if path.is_relative_to(repo) and path != repo:
                return repo / path.relative_to(repo).parts[0]
        return None

    def bases(self, source, ref):
        """Kandidátní místa cesty v pořadí přednosti (prázdné, nevede-li cesta do repozitáře)."""
        if ref.startswith("~/"):
            return [self.tilde(ref)]
        if ref.startswith(("/", "http")):
            return []
        bases = [source.parent / ref]
        if source.parent.name == ".claude":
            # Projektový `.claude/CLAUDE.md` píše cesty od kořene projektu.
            bases.insert(0, source.parent.parent / ref)
        root = self.domain_root(source)
        if root is not None:
            bases.append(root / ref)
        return bases

    def resolve(self, source, ref, line=""):
        """Cesta z backticku → seznam existujících souborů `.md` (prázdný, nevede-li nikam).

        `line` je řádek, na kterém cesta stojí – rozhoduje u adresáře bez hlavního souboru.
        """
        if not PATH_REF.fullmatch(ref):
            return []
        for base in self.bases(source, ref):
            if PLACEHOLDER.search(str(base)):
                folder = placeholder_folder(base)
                if folder.is_dir():
                    return sorted(p.resolve() for p in folder.glob("*.md"))
            elif ref.endswith("/"):
                if base.is_dir():
                    return folder_targets(base, source, line)
            elif base.suffix == ".md" and base.is_file():
                return [base.resolve()]
        return []

    def refs(self, source, lines):
        found = []
        for _, line in lines:
            for ref in CODE.findall(line) + LINK.findall(line):
                found += [
                    t for t in self.resolve(source, ref.strip(), line) if t != source
                ]
        return found

    def imports(self, source, text):
        """Importy `@~/…` i relativní `@cesta.md` (od adresáře souboru)."""
        out = []
        for _, line in lines_outside_fences(text):
            for ref in IMPORT.findall(line):
                target = (
                    self.tilde(ref) if ref.startswith("~/") else source.parent / ref
                )
                if target.is_file():
                    out.append(target.resolve())
        return out

    def edges(self, source, whole):
        """Hrany ze souboru: (cíl, druh) – druh je 'import' nebo 'link'."""
        try:
            text = source.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return []
        out = [(t, "import") for t in self.imports(source, text)]
        if whole or is_package_main(source):
            lines = list(lines_outside_fences(text))
        else:
            _, lines = block_lines(text)
        out += [(t, "link") for t in self.refs(source, lines)]
        return out


def exact_file(path):
    """Existence se shodou velikosti písmen – macOS jinak najde `Dom/Dom.md` místo `dom.md`."""
    try:
        return path.name in os.listdir(path.parent)
    except OSError:
        return False


def folder_main(folder):
    """Hlavní soubor adresáře – `X/X.md`, u domény `Analytics/analytics.md` –, nebo None."""
    for name in (folder.name, folder.name.lower()):
        if exact_file(folder / f"{name}.md"):
            return folder / f"{name}.md"
    return None


def folder_targets(folder, source, line):
    """Kam vede odkaz na adresář: hlavní soubor, části vlastního balíčku, nebo nic."""
    main = folder_main(folder)
    if main is not None and main.resolve() != source:
        return [main.resolve()]
    # Hlavní soubor balíčku jmenuje vlastní adresář – to jsou jeho části; adresář
    # bez hlavního souboru jen s pokynem „načti si“ na řádku.
    if main is not None or TRIGGER.search(line):
        return sorted(p.resolve() for p in folder.glob("*.md"))
    return []


def is_package_main(path):
    return path.stem == path.parent.name


def package_root(path):
    """Nejbližší adresář nad souborem, který je balíčkem (`X/X.md`), nebo None."""
    for parent in path.parents:
        if exact_file(parent / f"{parent.name}.md"):
            return parent
    return None


def in_package_of(source, target):
    """Hrana uvnitř jednoho balíčku – z hlavního souboru i mezi částmi – má cenu nula."""
    root = package_root(source)
    return root is not None and target.is_relative_to(root) and target != source


def walk(cascade, entries, skill_dirs):
    """Nejkratší hloubka každého dosaženého souboru a seznam hran (0-1 BFS)."""
    depth, edges, whole = {}, [], set()
    queue = deque()
    for entry in entries:
        whole.add(entry)
        depth[entry] = 0
        queue.append(entry)
    for skill in skill_dirs:
        for path in sorted(skill.rglob("*.md")):
            path = path.resolve()
            whole.add(path)
            depth[path] = 0
            queue.append(path)
    seen_edges = set()
    while queue:
        source = queue.popleft()
        for target, kind in cascade.edges(source, source in whole):
            if (source, target) not in seen_edges:
                seen_edges.add((source, target))
                edges.append((source, target, kind))
            cost = 0 if kind == "import" or in_package_of(source, target) else 1
            if kind == "import" and source in whole:
                whole.add(target)
            new = depth[source] + cost
            if target not in depth or new < depth[target]:
                depth[target] = new
                if cost == 0:
                    queue.appendleft(target)
                else:
                    queue.append(target)
    return depth, edges, whole


def checked_files(folders):
    for folder in folders:
        for path in sorted(folder.rglob("*.md")):
            if path.name != "sources.md":
                yield path.resolve()


def stray_triggers(text):
    """Řádky s pokynem „načti si“ na cestu mimo blok.

    Pokynem na cestu je „načti si `x.md`“ (cesta hned za ním) a „`x.md` … načti si
    ho“ (cesta před ním na témže řádku, tedy v témže odstavci). Úvod „načti si ho,
    když …; spouštěč stojí v `y.md`“ mluví o souboru samotném a nálezem není.
    """
    start, block = block_lines(text)
    inside = {n for n, _ in block}
    for number, line in lines_outside_fences(text):
        if number in inside or number == start:
            continue
        masked = CODE.sub(lambda m: "§" * len(m.group(0)), line)
        for match in TRIGGER.finditer(masked):
            before, after = line[: match.start()], line[match.end() :].lstrip()
            if PATH_ANY.search(before) or PATH_AFTER.match(after):
                yield number
                break


def check(cascade, depth, folders, whole):
    findings = []
    for path in checked_files(folders):
        shown = cascade.shown(path)
        if path not in depth:
            findings.append(
                f"{shown}: nevede k němu žádná cesta z kořene ani ze skillu"
            )
        elif depth[path] > MAX_DEPTH:
            findings.append(f"{shown}: hloubka {depth[path]}, mez je {MAX_DEPTH}")
        text = path.read_text(encoding="utf-8")
        # Kořen a co importuje, jsou celé rozcestník; hlavní soubor balíčku nese
        # odkazy na části v textu.
        if path not in whole and not is_package_main(path):
            for number in stray_triggers(text):
                findings.append(
                    f"{shown}:{number}: pokyn „načti si“ mimo blok `## {BLOCK}`"
                )
        start, _ = block_lines(text)
        if start is not None and first_section(text) != BLOCK:
            findings.append(
                f"{shown}:{start}: blok `## {BLOCK}` není první sekcí souboru"
            )
    return findings


def classify(source, target, kind, roots, skill_dirs, cascade):
    if kind == "import":
        return "import"
    if any(source.is_relative_to(s) for s in skill_dirs):
        return "skill"
    if source in roots:
        main = cascade.domain_root(target)
        is_main = main is not None and target == main / f"{main.name.lower()}.md"
        is_standard = target.parent.name == "standards"
        return (
            "tree"
            if is_main or is_standard or cascade.domain_root(target) is None
            else "cross"
        )
    same = cascade.domain_root(source) == cascade.domain_root(target)
    return "tree" if same else "cross"


def label(path, cascade):
    return cascade.shown(path).replace("~/Context/", "")


def graph(cascade, depth, edges, roots, skill_dirs, packages):
    def node(path):
        if packages:
            for parent in path.parents:
                main = parent / f"{parent.name}.md"
                if exact_file(main) and main != path and path.is_relative_to(parent):
                    return main.resolve()
        return path

    styles = {"import": "==>", "tree": "-->", "cross": "-.->", "skill": "-.->"}
    colors = {"import": "#000", "tree": "#333", "cross": "#bbb", "skill": "#3a7bd5"}
    out = ["flowchart LR"]
    ids, link_kinds, drawn = {}, [], set()

    def ident(path):
        if path not in ids:
            ids[path] = f"n{len(ids)}"
            suffix = " ▣" if packages and is_package_main(path) else ""
            out.append(f'  {ids[path]}["{label(path, cascade)}{suffix}"]')
        return ids[path]

    for source, target, kind in edges:
        a, b = node(source), node(target)
        if a == b or (a, b) in drawn:
            continue
        drawn.add((a, b))
        kind = classify(source, target, kind, roots, skill_dirs, cascade)
        out.append(f"  {ident(a)} {styles[kind]} {ident(b)}")
        link_kinds.append(kind)
    for index, kind in enumerate(link_kinds):
        dash = ",stroke-dasharray:6 4" if kind == "tree" else ""
        width = "3px" if kind == "import" else ("1px" if kind == "cross" else "1.5px")
        out.append(
            f"  linkStyle {index} stroke:{colors[kind]},stroke-width:{width}{dash}"
        )
    return "\n".join(out)


def group_of(path, cascade, skill_dirs):
    """Skupina uzlu pro stránku s grafem: doména `~/Context`, konfigurace, skilly."""
    if any(path.is_relative_to(s) for s in skill_dirs):
        return "Skilly"
    shown = cascade.shown(path)
    if shown.startswith("~/Context/") and shown.count("/") >= 2:
        return shown.split("/")[2]
    if shown.startswith("~/.claude/"):
        return "Konfigurace"
    return "Ostatní"


def graph_json(cascade, entries, skill_dirs):
    """Graf jako data pro interaktivní stránku: uzly a hrany se druhem.

    Skill je jeden uzel (`/jméno`), jeho vnitřní hrany se nekreslí. `depth` je
    hloubka od kořene bez skillů (importy mají nulu – co se načítá vždy, je na
    nulté úrovni), `eff` hloubka se skilly jako vstupy. Druh hrany: `import`,
    `tree` (hlavní strom), `cross` (přímý odkaz o úroveň níž nebo do jiné
    domény), `skill` a `package` (uvnitř balíčku).
    """
    depth, edges, whole = walk(cascade, entries, skill_dirs)
    depth_root, _, _ = walk(cascade, entries, [])
    roots = {p for p in whole if not any(p.is_relative_to(s) for s in skill_dirs)}

    def skill_of(path):
        return next((s for s in skill_dirs if path.is_relative_to(s)), None)

    nodes, ids = [], {}

    def node_id(path):
        if path not in ids:
            skill = skill_of(path)
            ids[path] = len(nodes)
            nodes.append(
                {
                    "id": ids[path],
                    "path": f"/{skill.name}" if skill else cascade.shown(path),
                    "group": group_of(path, cascade, skill_dirs),
                    "depth": depth_root.get(path),
                    "eff": depth.get(path),
                    "import": path in whole and path not in entries and not skill,
                    "package": is_package_main(path) and exact_file(path),
                    "skill": bool(skill),
                }
            )
        return ids[path]

    out, seen = [], set()
    for source, target, kind in edges:
        skill = skill_of(source)
        if skill and skill_of(target):
            continue
        kind = classify(source, target, kind, roots, skill_dirs, cascade)
        if in_package_of(source, target):
            kind = "package"
        if skill:
            source = skill / "SKILL.md"
        if source == target or (source, target) in seen:
            continue
        seen.add((source, target))
        out.append({"s": node_id(source), "t": node_id(target), "k": kind})
    return {"nodes": nodes, "edges": out}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Kaskáda načítání: kontrola a graf.")
    parser.add_argument("mode", choices=["check", "graph"])
    parser.add_argument(
        "folders", nargs="*", type=Path, help="adresáře, jejichž soubory se kontrolují"
    )
    parser.add_argument(
        "--entry",
        action="append",
        type=Path,
        default=[],
        help="vstupní soubor (kořen, projektový CLAUDE.md)",
    )
    parser.add_argument(
        "--skills",
        type=Path,
        help="adresář skillů – každý podadresář s SKILL.md je vstup",
    )
    parser.add_argument(
        "--map",
        action="append",
        default=[],
        help="~/Context=<adresář>: kam vedou cesty ~/… (výchozí ~/Context a ~/.claude v domovském adresáři)",
    )
    parser.add_argument(
        "--packages", action="store_true", help="graph: sbalit balíčky do jednoho uzlu"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="graph: data pro interaktivní stránku místo Mermaidu",
    )
    args = parser.parse_args(argv)

    home = Path.home()
    entries = [e.expanduser().resolve() for e in args.entry]
    if not entries or not all(e.is_file() for e in entries):
        print("Chybí vstupní soubor (--entry), nebo neexistuje.", file=sys.stderr)
        return 2
    skill_dirs = []
    if args.skills:
        skill_dirs = sorted(
            p.parent.resolve() for p in args.skills.expanduser().glob("*/SKILL.md")
        )
    folders = [f.expanduser().resolve() for f in args.folders]
    maps = {"~/Context": home / "Context", "~/.claude": home / ".claude"}
    for item in args.map:
        prefix, _, target = item.partition("=")
        if not prefix.startswith("~/") or not target:
            print(f"Špatný tvar --map: {item}", file=sys.stderr)
            return 2
        maps[prefix.rstrip("/")] = Path(target).expanduser()
    cascade = Cascade(home, maps)
    depth, edges, whole = walk(cascade, entries, skill_dirs)
    roots = {p for p in whole if not any(p.is_relative_to(s) for s in skill_dirs)}

    if args.mode == "graph" and args.json:
        data = graph_json(cascade, entries, skill_dirs)
        print(json.dumps(data, ensure_ascii=False))
        return 0
    if args.mode == "graph":
        print(graph(cascade, depth, edges, roots, skill_dirs, args.packages))
        return 0
    findings = check(cascade, depth, folders, whole)
    for finding in findings:
        print(finding)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
