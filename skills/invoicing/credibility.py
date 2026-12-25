# Příznaky věrohodnosti výkazu: označí časy, které by čtenáře výkazu zarazily.
# Použití: python3 -I credibility.py <time-entries.json> [<projectId>] > entries.txt
# Vstup je JSON pole záznamů ve tvaru Clockify time-entries ({timeInterval: {start, end}, description, projectId}).
# Záznamy z jiného systému se do tohoto tvaru převedou dřív, než se sem pošlou.
import json, sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

PRAGUE = ZoneInfo("Europe/Prague")
DAYS = ["po", "út", "st", "čt", "pá", "so", "ne"]
LONG_MINUTES = 240  # blok od čtyř hodin výš se čtenáři zdá dlouhý
NIGHT_START = 6  # začátek před 6:00
NIGHT_END = 23  # konec po 23:00 nebo přes půlnoc


def easter(year):
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return date(year, month, day)


def holidays(year):
    """České státní svátky a ostatní svátky, kdy se nepracuje."""
    fixed = [
        (1, 1),
        (5, 1),
        (5, 8),
        (7, 5),
        (7, 6),
        (9, 28),
        (10, 28),
        (11, 17),
        (12, 24),
        (12, 25),
        (12, 26),
    ]
    sunday = easter(year)
    return {date(year, m, d) for m, d in fixed} | {
        sunday - timedelta(days=2),
        sunday + timedelta(days=1),
    }


def parse(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(PRAGUE)


entries = json.load(open(sys.argv[1], encoding="utf-8"))
if len(sys.argv) > 2:
    entries = [e for e in entries if e.get("projectId") == sys.argv[2]]
entries = sorted(entries, key=lambda e: e["timeInterval"]["start"])

rows, seen, counts = [], {}, {}
previous_end = None
for e in entries:
    start, end = parse(e["timeInterval"]["start"]), parse(e["timeInterval"]["end"])
    minutes = round((end - start).total_seconds() / 60)
    text = (e.get("description") or "").strip()
    flags = []
    if start.weekday() >= 5:
        flags.append("VÍKEND")
    if start.date() in holidays(start.year) or end.date() in holidays(end.year):
        flags.append("SVÁTEK")
    if (
        start.hour < NIGHT_START
        or end.date() > start.date()
        or (end.hour, end.minute) > (NIGHT_END, 0)
    ):
        flags.append("NOC")
    if minutes >= LONG_MINUTES:
        flags.append("DLOUHÝ")
    if previous_end and start < previous_end:
        flags.append("PŘEKRYV")
    if minutes % 15 == 0 and start.minute % 15 == 0:
        flags.append("KULATÉ")
    key = (start.date(), text)
    if key in seen:
        flags.append("DUPLICITA")
        if "DUPLICITA" not in rows[seen[key]][1]:
            rows[seen[key]][1].append("DUPLICITA")
    seen[key] = len(rows)
    previous_end = max(previous_end, end) if previous_end else end
    rows.append(
        [
            f"{DAYS[start.weekday()]} {start:%d.%m.%Y} {start:%H:%M}–{end:%H:%M} {minutes // 60}:{minutes % 60:02d}",
            flags,
            text,
        ]
    )

for head, flags, text in rows:
    for f in flags:
        counts[f] = counts.get(f, 0) + 1
    print(f"{head}  {' '.join(flags) or '-':22} {text}")
total = sum(
    round(
        (
            parse(e["timeInterval"]["end"]) - parse(e["timeInterval"]["start"])
        ).total_seconds()
        / 60
    )
    for e in entries
)
print(
    f"\nZáznamů: {len(rows)}, celkem {total // 60}:{total % 60:02d}. Příznaky: "
    + (", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "žádné")
)
