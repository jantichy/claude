# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Kontrola přetečení a lokální náhled decku na claude.ai, bez otevřeného prohlížeče.

Deck je adresář se stromem tak, jak se publikuje: <deck>/project/deck.json (pořadí)
a <deck>/project/slides/<id>.html – vyrábí ho write_deck() ze slides.py. Rozvržení
(deck.css) a písma bere ze zdroje design systému v gitu přes design.py, tedy přesně
to, co deck dostane kopií ze startovního decku a z design systému.

    uv run ~/.claude/skills/deck/check.py <deck> [--html <náhled.html>] [--source <zdroj design systému>]

Vypíše slajdy s nálezy kontroly CHECK_JS (přetečení plátna, text širší než box, nadpis
přes dva řádky nebo zalomený jinde, než chce zdroj) a skončí kódem 1; bez nálezů 0.
--html uloží náhled všech slajdů pod sebou do jednoho souboru s vloženými písmy.
"""

import argparse
import base64
import contextlib
import html
import io
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import design  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# Plátno 1920 × 1080 px jako na claude.ai, poznámky skryté; výchozí styly prvků jako ve formátu Slides.
VIEWER = """* { margin: 0 }
body { font: 32px/1.2 sans-serif; background:#888 }
body > section { width: 1920px !important; height: 1080px !important; overflow: hidden !important; box-sizing: border-box !important; position: relative; isolation: isolate; margin-bottom: 20px }
section[hidden], aside, noscript, #check-result { display: none !important }
h1 { font-size: 96px; font-weight: 600 } h2 { font-size: 64px; font-weight: 600 } h3 { font-size: 44px; font-weight: 600 }
p, li, h1, h2, h3, td, th { overflow-wrap: break-word; text-wrap: pretty }
table { width: 100%; border-collapse: separate; border-spacing: 0; border: solid #0003; border-width: 2px 0 0 2px }
th, td { padding: .35em .6em; text-align: left; border: solid #0003; border-width: 0 2px 2px 0 }
x-shape, x-icon, x-embed { display: block }"""
# Kontrola v prohlížeči: vrací slajdy s nálezy. Meze plátna 1822 × 972 px jsou okraje decku, nadpis nejvýš na dva řádky (~/Context/Design/slides.md).
CHECK_JS = """async () => {
  await document.fonts.ready;
  const out = [];
  for (const s of document.querySelectorAll('body > section')) {
    const sr = s.getBoundingClientRect();
    const issues = [];
    const head = s.querySelector('.jt-head');
    if (head) {
      const kids = [...head.children];
      const top = Math.min(...kids.map(k => k.getBoundingClientRect().top)) - sr.top;
      if (top < 115) issues.push('nadpis přetéká nahoru: top ' + Math.round(top));
    }
    for (const el of s.querySelectorAll('*')) {
      if (el.closest('aside') || el.closest('svg') && el.tagName !== 'svg') continue;
      const r = el.getBoundingClientRect();
      if (r.width === 0 && r.height === 0) continue;
      const pinnedOK = el.closest('.jt-qr') || el.closest('.jt-cta');
      const right = r.right - sr.left, bottom = r.bottom - sr.top;
      if (!pinnedOK && (right > 1822 || bottom > 972)) issues.push(`${el.tagName}.${el.className} right ${Math.round(right)} bottom ${Math.round(bottom)}`);
      if (/^(P|LI|H1|H2|H3|TD|TH)$/.test(el.tagName) && el.scrollWidth > el.clientWidth + 1) issues.push(`${el.tagName}.${el.className} text širší než box: ${el.textContent.slice(0,40)}`);
      if (/^(P|LI|H2|H3|TD)$/.test(el.tagName)) {
        const lh = parseFloat(getComputedStyle(el).lineHeight); 
      }
    }
    // typ Slides skryje div s víc než 24 připnutými prvky a připnutý div bez výplně a bez obsahu
    // v toku zploští do nadřazeného (~/Context/Design/claude-slides.md, Co formát nevykreslí)
    const isPinned = k => getComputedStyle(k).position === 'absolute';
    const flattened = k => {
      if (k.tagName !== 'DIV' || !isPinned(k)) return false;
      const cs = getComputedStyle(k);
      const painted = cs.backgroundColor !== 'rgba(0, 0, 0, 0)' || parseFloat(cs.borderTopWidth) > 0;
      return !painted && [...k.children].every(isPinned);
    };
    const pinnedCount = d => [...d.children].filter(isPinned)
      .reduce((n, k) => n + (flattened(k) ? pinnedCount(k) : 1), 0);
    for (const d of s.querySelectorAll('div')) {
      if (flattened(d)) continue;
      const pinned = pinnedCount(d);
      if (pinned > 24) issues.push(`DIV.${d.className} má ${pinned} připnutých prvků, Slides ho nad 24 skryje`);
    }
    // počet řádků nadpisu
    const h = s.querySelector('.jt-head h1, .jt-head h2');
    const lines = h ? Math.round(h.getBoundingClientRect().height / parseFloat(getComputedStyle(h).lineHeight)) : 0;
    const brs = h ? h.querySelectorAll('br').length + 1 : 0;
    if (h && lines > brs) issues.push(`nadpis se láme sám: ${lines} řádků, ${brs} zamýšlené`);
    if (h && Math.max(lines, brs) > 2) issues.push(`nadpis má ${Math.max(lines, brs)} řádky, nejvýš 2 (slides.md)`);
    out.push({ id: s.id, issues: [...new Set(issues)].slice(0, 6) });
  }
  return out.filter(o => o.issues.length);
}
"""
MIME = {
    ".woff2": "font/woff2",
    ".woff": "font/woff",
    ".ttf": "font/ttf",
    ".otf": "font/otf",
}


def page(deck, starter, script=""):
    index = json.loads((deck / "project/deck.json").read_text(encoding="utf-8"))
    css = (starter / "project/deck.css").read_text(encoding="utf-8")
    fonts = ""
    for face in index["faces"].values():
        path = starter / face["src"]
        data = base64.b64encode(path.read_bytes()).decode()
        fonts += f'@font-face {{ font-family: "{face["family"]}"; src: url("data:{MIME[path.suffix]};base64,{data}"); font-weight: 100 900 }}\n'
    slides = "".join(
        (deck / f"project/slides/{sid}.html").read_text(encoding="utf-8")
        for sid in index["order"]
    )
    return (
        f'<!doctype html><html lang="cs"><head><meta charset="utf-8"><title>{html.escape(index["title"])}</title>'
        f"<style>{fonts}{VIEWER}</style><style>{css}</style></head><body>{slides}{script}</body></html>"
    ), len(index["order"])


def run_check(text, tmp):
    target = tmp / "check.html"
    target.write_text(text, encoding="utf-8")
    dom = subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--virtual-time-budget=15000",
            "--dump-dom",
            target.as_uri(),
        ],
        capture_output=True,
        text=True,
        timeout=120,
    ).stdout
    found = re.search(r'<pre id="check-result">(.*?)</pre>', dom, re.S)
    if not found or not found.group(1).strip():
        sys.exit("Kontrola v Chromu nedoběhla – výsledek ve stránce chybí.")
    return json.loads(html.unescape(found.group(1)))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("deck", type=Path)
    parser.add_argument("--html", type=Path)
    parser.add_argument(
        "--source", type=Path, default=Path.home() / "Context/Brand/design"
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as name:
        tmp = Path(name)
        with contextlib.redirect_stdout(io.StringIO()):
            design.build(args.source, tmp / "design")
        starter = tmp / "design/starter"
        if args.html:
            args.html.write_text(page(args.deck, starter)[0], encoding="utf-8")
            print(f"náhled: {args.html}")
        check = CHECK_JS
        script = (
            '<pre id="check-result"></pre><script>window.addEventListener("load", async () => {'
            f"const r = await ({check})();"
            'document.getElementById("check-result").textContent = JSON.stringify(r); });</script>'
        )
        text, count = page(args.deck, starter, script)
        issues = run_check(text, tmp)
    for item in issues:
        print(f"{item['id']}: " + "; ".join(item["issues"]))
    print(f"{count} slajdů, s nálezem {len(issues)}")
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
