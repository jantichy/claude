"""Čtení zdroje prezentace Prezentace.md ve formátu format.md – společné pro sestavení .pptx (build.py) i decku na claude.ai (artifact.py).

Oba převodníky čtou zdroj touž funkcí, aby se formát nerozešel: co jeden zná, zná i druhý.
"""

from pathlib import Path


def parse(path):
    """Slajd začíná `## typ argumenty`; `#` řádky nadpisu, `###` blok, `-` odrážka, `=` pruh nebo pointa, `>` poznámky."""
    slides = []
    for raw in Path(path).read_text().splitlines():
        line = raw.rstrip()
        if line.startswith("## "):
            kind, *args = line[3:].split()
            slides.append(
                {
                    "type": kind,
                    "args": args,
                    "title": [],
                    "body": [],
                    "blocks": [],
                    "banner": [],
                    "notes": [],
                }
            )
            continue
        if not line or not slides:
            continue
        s = slides[-1]
        if line.startswith("> ") or line == ">":
            s["notes"].append(line[2:])
        elif line.startswith("### "):
            s["blocks"].append({"head": line[4:], "items": []})
        elif line.startswith("# "):
            s["title"].append(line[2:])
        elif line.startswith("= "):
            s["banner"].append(line[2:])
        else:
            item = ("bullet", line[2:]) if line.startswith("- ") else ("text", line)
            (s["blocks"][-1]["items"] if s["blocks"] else s["body"]).append(item)
    return slides
