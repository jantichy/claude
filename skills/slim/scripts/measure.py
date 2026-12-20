#!/usr/bin/env python3
"""Změří, co se v projektu načítá do každé session, a kde v tom leží místo.

Šest režimů:

- `tree [adresář]` – strom načítání: uživatelský `CLAUDE.md`, projektové
  `CLAUDE.md` z adresáře a všech nad ním, rules bez `paths` v hlavičce
  (`~/.claude/rules/` a `.claude/rules/` téhož adresáře a všech nad ním,
  rekurzivně) a rekurzivně jejich `@` importy. U každého souboru znaky,
  hloubku a to, kdo ho importuje; součet proti limitu. Rules s `paths` se
  načítají jen nad odpovídajícím souborem, do součtu nejdou a vypíšou se
  zvlášť jako podmíněné. Nakonec druhá řada: popisy vlastních skillů, které
  jdou do kontextu taky.
- `sections <soubor>` – rozpad souboru po nadpisech `##` a `###` se znaky
  a počtem značek dokladů (data, „Doloženo“, „Proč:“, „Zrádné“).
- `history <soubor>` – velikost souboru v gitu po dnech, ať je vidět, jak rychle roste.
- `refs [soubor ...]` – graf načítání odkazem: které soubory se nenačítají
  importem, ale pokynem „načti si `cesta`“, a kdo ten pokyn dává. Počet
  načítajících je vodítko, jak často se soubor čte; dvojice načítající → cíl
  jsou hrany rodič → podmíněné dítě, nad kterými se hledají duplicity.
- `limits [--write soubor ...] [--raise]` – meze velikosti z `tests/size.json`
  v `~/.claude` a `.tests/size.json` v `~/Context` proti dnešní velikosti
  a proti vzorci (velikost + 10 %, nahoru na násobek 2 500). Z transcriptů
  posledních třiceti dní najde soubory čtené v aspoň 5 % session a v projektech
  soubory korpusu importované natvrdo (repozitáře podle odrážky *Všechny
  repozitáře* v `~/.claude/CLAUDE.md`), které mez nemají, a skončí kódem 1. `--write` přepíše mez souboru na hodnotu ze
  vzorce, jen dolů – zvýšení chce `--raise`, protože mez se nezvedá mimochodem.
- `reads [soubor ...] [--days N]` – kolik se ze souboru opravdu přečetlo:
  z transcriptů session i jejich subagentů (subagent se počítá k session,
  která ho pustila) součet znaků, které vrátil nástroj Read, počet session,
  medián na session a kolik session přečetlo přes 80 %, 30–80 % a nejvýš 30 %
  řádků souboru. Rozlišuje soubor, který čtenáři potřebují celý, od souboru
  čteného po sekcích – dělení podle čtenáře pomůže jen tomu druhému. Bez
  argumentu soubory s mezí velikosti, seřazené podle přečtených znaků. Mez:
  počítá jen nástroj Read, ne `sed` a `grep` v shellu ani nástroj Grep, a podíl
  řádků měří proti dnešní délce souboru, i když se za tu dobu měnil.

Počítají se **znaky, ne bajty** – limit Claude Code je ve znacích a u češtiny
dělá rozdíl kolem deseti procent. Import uvnitř bloku kódu nebo v apostrofech
se nepočítá, protože ho Claude Code nevyhodnotí.
"""

import argparse
import json
import shlex
import re
import statistics
import time
import subprocess
import sys
from collections import Counter, deque
from pathlib import Path

LIMIT = 150_000
MAX_DEPTH = 5
PROJECT_FILES = ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md")
FENCE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.S | re.M)
CODE_SPAN = re.compile(r"(`+)(?:(?!\1).)+?\1", re.S)
IMPORT = re.compile(r"(?<![\w`@])@([^\s`)\]>\"']+)")
FRONTMATTER = re.compile(r"\A---\n(.*?)^---[ \t]*\n?", re.S | re.M)
PATHS = re.compile(r"^paths[ \t]*:", re.M)
HEADING = re.compile(r"^(#{2,3}) (.+)$", re.M)
LOAD = re.compile(r"[Nn]a(?:čti|čte|čítá|čtou)\b[^\n]{0,240}?")
MD_PATH = re.compile(r"`(~/[^`\s]+\.md)`")
CORPUS = (".claude", "Context")
SKIP = ("/projects/", "/plugins/", "/node_modules/", "/archive/", "superpowers/")
# Záznamy o práci pokyn k načtení jen citují, nedávají ho.
RECORDS = ("decisions.md", "done.md", "todo.md", "backlog.md")
# Kde leží meze velikosti každého repozitáře korpusu.
LIMIT_FILES = {".claude": "tests/size.json", "Context": ".tests/size.json"}
READ_SHARE = 0.05
READ_DAYS = 30
READ_LINES = 2000  # kolik řádků vrátí nástroj Read bez `limit`
LINE_PREFIX = re.compile(r"^ *\d+\t", re.M)
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
RESULT_ID = re.compile(r'"tool_use_id":\s*"([^"]+)"')
REPOS_LINE = re.compile(r"^- \*\*Všechny repozitáře:\*\*(.*)$", re.M)
HOME_PATH = re.compile(r"`(~/[^`\s]+)`")
# Příkazy, jejichž argument `.md` se čte; `ls` nebo `wc` soubor jen vypíšou.
READERS = {"cat", "sed", "head", "tail", "less", "awk", "grep", "bat"}
SEGMENT = re.compile(r"&&|\|\||[;|\n]")
MARKERS = {
    "datum": re.compile(r"\b\d{1,2}\. ?\d{1,2}\. ?20\d\d\b"),
    "doloženo": re.compile(r"Doložen[oa]"),
    "proč": re.compile(r"\*\*Proč\b"),
    "zrádné": re.compile(r"Zrádn[éý]"),
}


def short(path: Path) -> str:
    return str(path).replace(str(Path.home()), "~", 1)


def read(path: Path) -> str:
    # `newline=""` – konec řádku CRLF jsou dva znaky, ne jeden.
    with path.open(encoding="utf-8", newline="") as handle:
        return handle.read()


def imports(text: str, base: Path) -> list:
    """Cesty `@` importů, které Claude Code opravdu načte – mimo kód a existující."""
    text = CODE_SPAN.sub("", FENCE.sub("", text))
    found = []
    for raw in IMPORT.findall(text):
        target = Path(raw.rstrip(".,;:")).expanduser()
        if not target.is_absolute():
            target = base / target
        if target.is_file():
            found.append(target.resolve())
    return found


def roots(start: Path) -> list:
    """Soubory, které Claude Code načte sám: uživatelský a projektové CLAUDE.md."""
    result = [Path.home() / ".claude" / "CLAUDE.md"]
    for directory in [start, *start.parents]:
        result += [directory / name for name in PROJECT_FILES]
    return [p.resolve() for p in result if p.is_file()]


def frontmatter(text: str) -> tuple:
    """(hlavička, text bez ní) – Claude Code hlavičku rule před načtením odřízne."""
    match = FRONTMATTER.match(text)
    return (match.group(1), text[match.end() :]) if match else ("", text)


def rules(start: Path) -> tuple:
    """(paušální, podmíněné) soubory rules, které Claude Code najde sám.

    Uživatelské `~/.claude/rules/` a projektové `.claude/rules/` v adresáři
    a všech nad ním, každé rekurzivně. Rule s klíčem `paths` v hlavičce se
    načte jen nad souborem, který odpovídá vzoru, takže do paušálu nejde.
    """
    dirs = [Path.home() / ".claude" / "rules"]
    dirs += [d / ".claude" / "rules" for d in [start, *start.parents]]
    always, conditional, seen = [], [], set()
    for directory in dirs:
        for path in sorted(directory.rglob("*.md")) if directory.is_dir() else []:
            path = path.resolve()
            if path in seen or not path.is_file():
                continue
            seen.add(path)
            head, _ = frontmatter(read(path))
            (conditional if PATHS.search(head) else always).append(path)
    return always, conditional


def size(path: Path, rule: bool) -> int:
    """Znaky, které jdou do kontextu – u rule bez hlavičky."""
    text = read(path)
    return len(frontmatter(text)[1] if rule else text)


def walk(start: Path) -> list:
    """(hloubka, soubor, kdo ho importuje) pro celý strom, bez opakování.

    Prochází se do šířky, takže soubor importovaný přímo i oklikou dostane
    kratší z obou hloubek – ta rozhoduje, jak daleko od paušálu je.
    """
    seen, rows = set(), []
    queue = deque((0, path, "start") for path in roots(start))
    queue.extend((0, path, "rules") for path in rules(start)[0])
    while queue:
        depth, path, parent = queue.popleft()
        if path in seen or depth > MAX_DEPTH:
            continue
        seen.add(path)
        rows.append((depth, path, parent))
        queue.extend(
            (depth + 1, child, short(path))
            for child in imports(read(path), path.parent)
        )
    return rows


def skill_descriptions() -> tuple:
    """Počet vlastních skillů a součet znaků jejich `description`."""
    total, count = 0, 0
    for skill in (Path.home() / ".claude" / "skills").glob("*/SKILL.md"):
        match = re.search(r"^description: (.+)$", read(skill), re.M)
        if match:
            total, count = total + len(match.group(1)), count + 1
    return count, total


def cmd_tree(args) -> int:
    start = Path(args.path).resolve()
    rows = walk(start)
    total = 0
    print(f"{'hloubka':>7} {'znaků':>8} {'součet':>8}  soubor  ← importuje")
    for depth, path, parent in rows:
        chars = size(path, parent == "rules")
        total += chars
        print(f"{depth:>7} {chars:>8} {total:>8}  {short(path)}  ← {parent}")
    state = "NAD LIMITEM" if total > args.limit else "pod limitem"
    print(
        f"\ncelkem {total} znaků v {len(rows)} souborech · limit {args.limit} · {state}"
    )
    conditional = rules(start)[1]
    if conditional:
        chars = sum(size(path, True) for path in conditional)
        print(
            f"podmíněně: {len(conditional)} rules s `paths` {chars} znaků "
            "(načtou se jen nad odpovídajícím souborem, do součtu nejdou)"
        )
        for path in conditional:
            print(f"{size(path, True):>8}  {short(path)}")
    count, chars = skill_descriptions()
    print(
        f"druhá řada: popisy {count} vlastních skillů {chars} znaků "
        "(pluginy, MCP a systémový prompt ukáže /context)"
    )
    return 1 if total > args.limit else 0


def headings(text: str) -> list:
    """Nadpisy `##` a `###` mimo bloky kódu – nadpis v šabloně není sekce."""
    fences = [m.span() for m in FENCE.finditer(text)]
    return [
        m
        for m in HEADING.finditer(text)
        if not any(a <= m.start() < b for a, b in fences)
    ]


def loads(text: str) -> list:
    """Cesty, které text výslovně velí načíst („načti si `~/x.md`“)."""
    found = []
    for line in text.splitlines():
        for match in LOAD.finditer(line):
            tail = line[match.start() : match.start() + 260]
            found += MD_PATH.findall(tail)
    return sorted(set(found))


def corpus() -> list:
    home = Path.home()
    files = []
    for base in CORPUS:
        files += [
            p
            for p in (home / base).rglob("*.md")
            if not any(s in str(p) for s in SKIP) and p.name not in RECORDS
        ]
    return files


def cmd_refs(args) -> int:
    graph = {}
    for path in corpus():
        for target in loads(read(path)):
            graph.setdefault(target, set()).add(short(path))
    wanted = [short(Path(f).expanduser().resolve()) for f in args.files]
    print(f"{'znaků':>7} {'načítá':>6}  soubor  ← kdo velí načíst")
    for target in sorted(graph, key=lambda t: -len(graph[t])):
        if wanted and target not in wanted:
            continue
        path = Path(target).expanduser()
        size = len(read(path)) if path.is_file() else 0
        who = ", ".join(sorted(graph[target]))
        print(f"{size:>7} {len(graph[target]):>6}  {target}  ← {who}")
    return 0


def limit_for(size: int) -> int:
    """Mez ze vzorce: velikost + 10 %, nahoru na násobek 2 500."""
    return -(-size * 11 // 25_000) * 2_500


def limit_files() -> dict:
    """Repozitář → (cesta k `size.json`, jeho obsah)."""
    home = Path.home()
    found = {}
    for repo, rel in LIMIT_FILES.items():
        path = home / repo / rel
        if path.is_file():
            found[repo] = (path, json.loads(read(path)))
    return found


def shell_reads(command: str, cwd: Path) -> list:
    """Soubory `.md`, které příkaz shellu čte: argumenty čtecích příkazů.

    Relativní cesta se počítá od `cd` v témže příkazu, jinak od `cwd`
    session; `~` a `$HOME` se rozvinou.
    """
    home = str(Path.home())
    found = []
    for segment in SEGMENT.split(command):
        try:
            words = shlex.split(segment.replace("$HOME", home))
        except ValueError:
            continue
        if not words:
            continue
        if words[0] == "cd" and len(words) > 1:
            cwd = cwd / Path(words[1]).expanduser()
        elif words[0] in READERS:
            found += [
                cwd / Path(w).expanduser() for w in words[1:] if w.endswith(".md")
            ]
    return found


def tool_paths(item: dict, cwd: Path) -> list:
    """Cesty souborů, které jedno volání nástroje přečetlo."""
    inp = item.get("input") or {}
    if item.get("name") == "Read":
        return [cwd / Path(inp.get("file_path", "")).expanduser()]
    if item.get("name") == "Bash":
        return shell_reads(inp.get("command", ""), cwd)
    return []


def session_reads(transcript: Path) -> set:
    """Soubory korpusu, které session aspoň jednou přečetla."""
    home = Path.home().resolve()
    seen = set()
    for line in transcript.open(encoding="utf-8", errors="ignore"):
        if '"tool_use"' not in line:
            continue
        try:
            entry = json.loads(line)
            content = (entry.get("message") or {}).get("content")
        except (ValueError, AttributeError):
            continue
        cwd = Path(entry.get("cwd") or home)
        for item in content if isinstance(content, list) else []:
            if isinstance(item, dict) and item.get("type") == "tool_use":
                seen.update(p.resolve() for p in tool_paths(item, cwd))
    return {p for p in seen if any(p.is_relative_to(home / b) for b in CORPUS)}


def read_shares(days: int) -> tuple:
    """Počet session za posledních `days` dní a v kolika z nich se který soubor četl."""
    cut = time.time() - days * 86_400
    transcripts = [
        t
        for t in (Path.home() / ".claude/projects").glob("*/*.jsonl")
        if t.stat().st_mtime > cut
    ]
    counts = Counter()
    for transcript in transcripts:
        counts.update(session_reads(transcript))
    return len(transcripts), counts


def recent_transcripts(days: int) -> list:
    """Transcripty session i jejich subagentů změněné za posledních `days` dní."""
    cut = time.time() - days * 86_400
    found = []
    for transcript in (Path.home() / ".claude/projects").glob("**/*.jsonl"):
        try:
            if transcript.stat().st_mtime > cut:
                found.append(transcript)
        except OSError:
            continue  # mezitím smazaný transcript subagenta
    return found


def session_of(transcript: Path) -> str:
    """Session, ke které transcript patří – subagent se počítá k té, která ho pustila."""
    if transcript.parent.name == "subagents":
        return transcript.parent.parent.name
    return transcript.stem


def result_text(content) -> str:
    """Text výsledku nástroje bez čísel řádků a připojených systémových poznámek."""
    if isinstance(content, list):
        content = "".join(c.get("text", "") for c in content if isinstance(c, dict))
    return LINE_PREFIX.sub("", REMINDER.sub("", content or ""))


def transcript_volumes(transcript: Path, wanted: set) -> dict:
    """Co z hledaných souborů vrátil nástroj Read: {cesta: [znaky, {čísla řádků}]}.

    Řádky se připíšou až s úspěšným výsledkem – odmítnuté čtení (soubor
    přes limit nástroje) nepřečetlo nic.
    """
    pending, out = {}, {}
    for line in transcript.open(encoding="utf-8", errors="ignore"):
        is_call = '"Read"' in line and '"tool_use"' in line
        if not is_call and not (
            pending and any(i in pending for i in RESULT_ID.findall(line))
        ):
            continue
        try:
            entry = json.loads(line)
            content = (entry.get("message") or {}).get("content")
        except (ValueError, AttributeError):
            continue
        cwd = Path(entry.get("cwd") or Path.home())
        for item in content if isinstance(content, list) else []:
            if not isinstance(item, dict):
                continue
            if item.get("type") == "tool_use" and item.get("name") == "Read":
                inp = item.get("input") or {}
                path = (cwd / Path(inp.get("file_path", "")).expanduser()).resolve()
                if path in wanted:
                    start = max(int(inp.get("offset") or 1), 1)
                    stop = start + int(inp.get("limit") or READ_LINES)
                    pending[item.get("id")] = (path, range(start, stop))
            elif (
                item.get("type") == "tool_result" and item.get("tool_use_id") in pending
            ):
                path, lines = pending.pop(item["tool_use_id"])
                if item.get("is_error"):
                    continue
                volume = out.setdefault(path, [0, set()])
                volume[0] += len(result_text(item.get("content")))
                volume[1].update(lines)
    return out


def read_volumes(days: int, wanted: set) -> dict:
    """Za posledních `days` dní: {cesta: {session: [znaky, {čísla řádků}]}}."""
    found = {}
    for transcript in recent_transcripts(days):
        session = session_of(transcript)
        for path, (chars, lines) in transcript_volumes(transcript, wanted).items():
            volume = found.setdefault(path, {}).setdefault(session, [0, set()])
            volume[0] += chars
            volume[1] |= lines
    return found


def cmd_reads(args) -> int:
    if args.files:
        wanted = {Path(f).expanduser().resolve() for f in args.files}
    else:
        wanted = {
            (Path.home() / repo / rel).resolve()
            for repo, (_, limits) in limit_files().items()
            for rel in limits
        }
    volumes = read_volumes(args.days, wanted)
    rows = []
    for path in wanted:
        sessions = volumes.get(path, {})
        if not sessions and not args.files:
            continue
        text = read(path) if path.is_file() else ""
        count = text.count("\n") + 1
        shares = [
            len(v[1] & set(range(1, count + 1))) / count for v in sessions.values()
        ]
        chars = [v[0] for v in sessions.values()]
        rows.append(
            (
                sum(chars),
                len(chars),
                int(statistics.median(chars)) if chars else 0,
                sum(s > 0.8 for s in shares),
                sum(0.3 < s <= 0.8 for s in shares),
                sum(s <= 0.3 for s in shares),
                len(text),
                short(path),
            )
        )
    print(
        f"{'přečteno':>9} {'session':>7} {'medián':>7} {'>80 %':>6} "
        f"{'30–80 %':>7} {'≤30 %':>6} {'znaků':>7}  soubor"
    )
    for r in sorted(rows, reverse=True):
        print(
            f"{r[0]:>9} {r[1]:>7} {r[2]:>7} {r[3]:>6} {r[4]:>7} {r[5]:>6} {r[6]:>7}  {r[7]}"
        )
    return 0


def repo_of(path: Path) -> tuple:
    """Repozitář korpusu a cesta souboru v něm."""
    home = Path.home().resolve()
    for repo in CORPUS:
        if path.is_relative_to(home / repo):
            return repo, str(path.relative_to(home / repo))
    return None, None


def often_read_without_limit(found: dict, days: int) -> list:
    """Soubory čtené v aspoň `READ_SHARE` session, které nemají mez."""
    total, counts = read_shares(days)
    missing = []
    for path, count in counts.most_common():
        if not total or count / total < READ_SHARE:
            break
        repo, rel = repo_of(path)
        if any(s in str(path) for s in SKIP) or path.name in RECORDS:
            continue
        if path.is_file() and rel not in found.get(repo, (None, {}))[1]:
            missing.append((count / total, short(path)))
    return missing


def project_files(root: Path, depth: int = 4) -> list:
    """Projektové `CLAUDE.md` pod kořenem, nanejvýš `depth` adresářů hluboko."""
    found = []
    for path in root.rglob("CLAUDE*.md"):
        rel = path.relative_to(root)
        if len(rel.parts) <= depth + 1 and not any(s in str(path) for s in SKIP):
            found.append(path)
    return found


def repo_roots() -> list:
    """Kořeny repozitářů z odrážky *Všechny repozitáře* v `~/.claude/CLAUDE.md`."""
    line = REPOS_LINE.search(read(Path.home() / ".claude/CLAUDE.md"))
    if not line:
        raise SystemExit(
            "V ~/.claude/CLAUDE.md chybí odrážka „Všechny repozitáře“ – "
            "natvrdo importované soubory nejde zkontrolovat."
        )
    return [Path(root).expanduser() for root in HOME_PATH.findall(line.group(1))]


def imported_without_limit(found: dict) -> list:
    """Soubory korpusu, které některý projekt načítá natvrdo, a mez nemají.

    Strom se bere stejně jako u `tree` – importy kdekoli v textu, vnořené,
    relativní, bez bloků kódu.
    """
    targets = set()
    for root in repo_roots():
        for path in project_files(root) if root.is_dir() else []:
            targets |= {row[1] for row in walk(path.parent)}
    missing = set()
    for path in targets:
        repo, rel = repo_of(path)
        known = {k.lower() for k in found.get(repo, (None, {}))[1]}
        # Disk na macOS nerozlišuje velikost písmen, import `coding/` platí jako `Coding/`.
        if repo and rel.lower() not in known:
            missing.add(short(path))
    return sorted(missing)


def committed_limits(path: Path) -> dict:
    """Meze z posledního commitu – západka nesmí obejít smazaný klíč."""
    result = subprocess.run(
        ["git", "-C", str(path.parent), "show", f"HEAD:./{path.name}"],
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout) if result.returncode == 0 else {}


def current_limit(limits: dict, committed: dict, rel: str):
    """Nejnižší známá mez souboru, klíč bez ohledu na velikost písmen."""
    known = [
        v for d in (limits, committed) for k, v in d.items() if k.lower() == rel.lower()
    ]
    return min(known) if known else None


def write_limits(found: dict, files: list, allow_raise: bool) -> int:
    """Přepíše meze vyjmenovaných souborů na hodnotu ze vzorce."""
    status = 0
    for name in files:
        repo, rel = repo_of(Path(name).expanduser().resolve())
        if repo not in found or not (Path.home() / repo / rel).is_file():
            print(f"{name}: není soubor v repozitáři s mezemi", file=sys.stderr)
            status = 1
            continue
        path, limits = found[repo]
        new = limit_for(len(read(Path.home() / repo / rel)))
        old = current_limit(limits, committed_limits(path), rel)
        rel = next((k for k in limits if k.lower() == rel.lower()), rel)
        if old is not None and new > old and not allow_raise:
            print(
                f"{rel}: vzorec dává {new} nad dnešní mez {old}; zvýšení chce --raise",
                file=sys.stderr,
            )
            status = 1
            continue
        limits[rel] = new
        path.write_text(
            json.dumps(dict(sorted(limits.items())), ensure_ascii=False, indent=2)
            + "\n",
            encoding="utf-8",
        )
        print(f"{repo}/{rel}: {old} → {new}")
    return status


def cmd_limits(args) -> int:
    found = limit_files()
    if args.write:
        return write_limits(found, args.write, args.raise_)
    print(f"{'znaků':>7} {'mez':>7} {'vzorec':>7}  soubor")
    for repo, (_, limits) in found.items():
        for rel, limit in limits.items():
            path = Path.home() / repo / rel
            size = len(read(path)) if path.is_file() else 0
            print(f"{size:>7} {limit:>7} {limit_for(size):>7}  ~/{repo}/{rel}")
    often = often_read_without_limit(found, args.days)
    for share, name in often:
        print(f"bez meze, čten v {share:.1%} session: {name}")
    imported = imported_without_limit(found)
    for name in imported:
        print(f"bez meze, projekt ho importuje natvrdo: {name}")
    return 1 if often or imported else 0


def cmd_sections(args) -> int:
    text = read(Path(args.file))
    marks = headings(text)
    starts = [0] + [m.start() for m in marks]
    names = ["(úvod)"] + [f"{m.group(1)} {m.group(2)}" for m in marks]
    print(f"celkem {len(text)} znaků")
    print(f"{'znaků':>7} {'data':>5} {'dolož':>5} {'proč':>5} {'zrád':>5}  sekce")
    for i, name in enumerate(names):
        end = starts[i + 1] if i + 1 < len(starts) else len(text)
        body = text[starts[i] : end]
        counts = [len(p.findall(body)) for p in MARKERS.values()]
        print(f"{len(body):>7} " + " ".join(f"{c:>5}" for c in counts) + f"  {name}")
    return 0


def revisions(path: Path) -> list:
    """Commity souboru i přes přejmenování: (den, commit, cesta v tom commitu).

    S `--follow` má soubor ve starších commitech jinou cestu, proto se čte
    z `--name-only` u každého commitu zvlášť, ne ze dnešního jména.
    """
    log = subprocess.run(
        ["git", "-C", str(path.parent), "log", "--follow", "--name-only"]
        + ["--format=@%h %ad", "--date=short", "--", path.name],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    rows = []
    for line in filter(None, log.split("\n")):
        if line.startswith("@"):
            commit, day = line[1:].split()
        else:
            rows.append((day, commit, line))
    return rows


def cmd_history(args) -> int:
    path = Path(args.file).resolve()
    days = {}
    for day, commit, name in revisions(path):
        days.setdefault(day, (commit, name))
    for day, (commit, name) in sorted(days.items())[-args.days :]:
        show = subprocess.run(
            ["git", "-C", str(path.parent), "show", f"{commit}:{name}"],
            capture_output=True,
            text=True,
        )
        print(f"{day} {commit} {len(show.stdout):>8}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    tree = sub.add_parser("tree")
    tree.add_argument("path", nargs="?", default=".")
    tree.add_argument("--limit", type=int, default=LIMIT)
    sections = sub.add_parser("sections")
    sections.add_argument("file")
    history = sub.add_parser("history")
    history.add_argument("file")
    history.add_argument("--days", type=int, default=30)
    refs = sub.add_parser("refs")
    refs.add_argument("files", nargs="*")
    limits = sub.add_parser("limits")
    limits.add_argument("--write", nargs="+", metavar="soubor")
    limits.add_argument("--raise", dest="raise_", action="store_true")
    limits.add_argument("--days", type=int, default=READ_DAYS)
    reads = sub.add_parser("reads")
    reads.add_argument("files", nargs="*")
    reads.add_argument("--days", type=int, default=READ_DAYS)
    args = parser.parse_args()
    return {
        "tree": cmd_tree,
        "sections": cmd_sections,
        "history": cmd_history,
        "refs": cmd_refs,
        "limits": cmd_limits,
        "reads": cmd_reads,
    }[args.mode](args)


if __name__ == "__main__":
    sys.exit(main())
