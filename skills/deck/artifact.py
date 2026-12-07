# /// script
# requires-python = ">=3.11"
# dependencies = ["segno>=1.6", "pillow>=10"]
# ///
"""Převede zdroj Prezentace.md (format.md) na deck na claude.ai: slajdy a index ve stromu project/… k publikaci.

    uv run ~/.claude/skills/deck/artifact.py <Prezentace.md> <výstup> [--draft]

Značení slajdů je to ze vzorových slajdů startovního decku (~/Context/Brand/design/starter/slides/),
zápis decku a sazbu nezlomitelných mezer dělá slides.py.

Vedle zdroje leží artifact.json, údaje decku na claude.ai, do kterého se zdroj publikuje:
  url      adresa decku (zapíše se po jeho založení z typu Slides),
  created  čas založení, který index decku nese po celý život; chybí-li, převod ho zapíše sám,
  assets   {"<cesta ze src=>": "/_blob/<id>"} – obrázky nahrané do decku jako asset.
Bez url nebo s obrázkem bez adresy převod skončí a řekne, co chybí. --draft místo toho vloží
obrázky jako data a čas založení nezapíše – jen pro lokální kontrolu (check.py), nikdy k publikaci. Kresba <typ>.py vedle zdroje nese pro
deck funkci html(args), která vrátí obsah těla slajdu pod nadpisem.
"""

import argparse
import base64
import html
import importlib.util
import json
import re
import sys
from pathlib import Path

from slides import head, nb, write_deck  # noqa: E402
from source import parse  # noqa: E402

BODY_W, BODY_H = (
    1720,
    558,
)  # plocha těla slajdu pod nadpisem (layout.css: okraje, výška hlavičky, linka)
IMG_BORDER = 2  # rámeček .jt-img v layout.css, přičítá se k rozměru obrázku
NUM_CLS = ' class="is-num"'
NUM = re.compile(r"^[\s\d.,%+−\-–×/:]+(?:\s*(?:Kč|mil\.|tis\.|px|%|h|min|dní|let))?$")


def text(line, table=False):
    """Řádek zdroje do HTML: escapování, `kód` tučně (Slides neumí v řádku přepnout písmo), `|` zalomení, nezlomitelné mezery."""
    out = html.escape(line, quote=False)
    if not table:
        out = re.sub(r"`([^`]+)`", r"<b>\1</b>", out).replace("|", "<br>")
    return nb(out)


def title(s):
    return "\n".join(s["title"])


def lines(items):
    return "<br>".join(text(t) for _, t in items)


def sub(s, cls="jt-sub subtitle"):
    return f'<p class="{cls}">{lines(s["body"])}</p>\n' if s["body"] else ""


def notes(s):
    # prohlížeč decku slévá konce řádků v poznámkách do mezer, zalomení drží jen <br>
    return (
        "<aside>"
        + "<br>\n".join(html.escape(n, quote=False) for n in s["notes"])
        + "</aside>\n"
        if s["notes"]
        else ""
    )


def mixed(items, list_cls, text_cls):
    """Odrážky jdou do jednoho ul, běžné řádky mezi nimi jako odstavce, v pořadí zdroje."""
    out, open_list = "", False
    for kind, t in items:
        if kind == "bullet" and not open_list:
            out, open_list = out + f'<ul class="jt-list {list_cls}">\n', True
        if kind != "bullet" and open_list:
            out, open_list = out + "</ul>\n", False
        out += (
            f"<li>{text(t)}</li>\n"
            if kind == "bullet"
            else f'<p class="{text_cls}">{text(t)}</p>\n'
        )
    return out + ("</ul>\n" if open_list else "")


def frame(sid, s, body, cls="jt-slide"):
    return (
        f'<section id="{sid}" class="{cls}">\n'
        + head(html.escape(title(s), quote=False))
        + '<div class="jt-body">\n'
        + body
        + "</div>\n"
        + notes(s)
        + "</section>\n"
    )


def opening(sid, s, cls, tag, title_cls, sub_html):
    return (
        f'<section id="{sid}" class="jt-slide {cls}">\n<div class="jt-head">\n<{tag} class="{title_cls}">'
        + text(title(s)).replace("\n", "<br>")
        + f'</{tag}>\n</div>\n<div class="jt-rule"></div>\n{sub_html}{notes(s)}</section>\n'
    )


def qr_svg(url):
    import segno

    qr = segno.make(url, error="m")
    svg = qr.svg_inline(
        scale=1, border=2, dark="#1f3a51", light="#ffffff", omitsize=True
    )
    return (
        '<div class="jt-qr">'
        + svg.replace(
            "<svg ",
            f'<svg width="365" height="365" aria-label="QR kód na {html.escape(url)}" ',
            1,
        )
        + "</div>\n"
    )


def blocks(s, count, kind):
    if len(s["blocks"]) != count:
        sys.exit(
            f"slajd {kind} „{title(s)}“ má {len(s['blocks'])} bloků ###, chce právě {count}"
        )
    return s["blocks"]


def table(s):
    rows = [[c.strip() for c in t.split("|")] for _, t in s["body"]]
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    nums = {
        i for i in range(1, width) if all(NUM.match(r[i]) for r in rows[1:] if r[i])
    }

    def row(r, tag, cls=""):
        cells = "".join(
            f"<{tag}{NUM_CLS if i in nums else ''}>{text(c, table=True)}</{tag}>"
            for i, c in enumerate(r)
        )
        return f"<tr{cls}>{cells}</tr>\n"

    return (
        '<table class="jt-table">\n'
        + row(rows[0], "th")
        + "".join(row(r, "td", ' class="jt-row"') for r in rows[1:])
        + "</table>\n"
    )


def image(s, base, assets, draft):
    src = next((a[4:] for a in s["args"] if a.startswith("src=")), None)
    path = base / (src or "")
    if not src or not path.is_file():
        sys.exit(f"slajd image „{title(s)}“: obrázek {src} neexistuje")
    from PIL import Image

    with Image.open(path) as im:
        w, h = im.size
    k = min((BODY_W - 2 * IMG_BORDER) / w, (BODY_H - 2 * IMG_BORDER) / h)
    url = assets.get(src)
    dims = f'width="{round(w * k)}" height="{round(h * k)}" style="width:{round(w * k)}px; height:{round(h * k)}px"'
    if not url:
        if not draft:
            return None, src
        mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
        url = f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()
    alt = html.escape(" ".join(s["title"]))
    return (
        f'<div class="jt-figure"><img class="jt-img" src="{url}" {dims} alt="{alt}"></div>\n',
        src,
    )


def drawing(s, base, kind):
    path = base / f"{kind}.py"
    if not path.is_file():
        sys.exit(f"neznámý typ slajdu {kind} a kresba {path.name} vedle zdroje není")
    # Kresba pro .pptx importuje python-pptx, který tu není: funkci html se hledá v textu, ne importem.
    if not re.search(r"^def html\(", path.read_text(encoding="utf-8"), re.M):
        sys.exit(
            f"kresba {path.name} umí jen .pptx – pro deck na claude.ai potřebuje funkci html(args)"
        )
    spec = importlib.util.spec_from_file_location(kind, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.html(s["args"])


def subsection(sid, s):
    """`## subsection <nadřazená sekce>` a `#` nadpis: tišší předěl na světlém, nad nadpisem název sekce."""
    eyebrow = (
        f'<p class="eyebrow">{text(" ".join(s["args"]))}</p>\n' if s["args"] else ""
    )
    return (
        f'<section id="{sid}" class="jt-slide is-tint jt-divider">\n<div class="jt-head">\n{eyebrow}<h2 class="subsection-title">'
        + text(title(s)).replace("\n", "<br>")
        + f'</h2>\n</div>\n<div class="jt-rule"></div>\n{notes(s)}</section>\n'
    )


def invite(sid, s):
    """`## invite qr=<adresa> <řádek> | <řádek> | <výzva>` a `#` nadpis: řádky pod linku, poslední je výzva dole, adresa www. tučně."""
    qr = next((a[3:] for a in s["args"] if a.startswith("qr=")), None)
    parts = [
        p.strip()
        for p in " ".join(a for a in s["args"] if not a.startswith("qr=")).split("|")
    ]
    detail, cta = parts[:-1], parts[-1] if parts and parts[-1] else ""
    cta_html = re.sub(r"(www\.\S+)", r"<b>\1</b>", text(cta)) if cta else ""
    sub_html = (
        (
            f'<p class="jt-sub is-narrow subtitle">{"<br>".join(text(d) for d in detail)}</p>\n'
            if detail
            else ""
        )
        + (f'<p class="jt-cta cta">{cta_html}</p>\n' if cta else "")
        + (qr_svg(qr) if qr else "")
    )
    return opening(sid, s, "is-dark jt-divider", "h2", "section-title", sub_html)


def deck_record(base, draft):
    """artifact.json vedle zdroje: adresa decku, čas založení a nahrané obrázky."""
    path = base / "artifact.json"
    record = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    if draft:
        return record, record.get("created", "1970-01-01T00:00:00Z")
    if not record.get("url"):
        sys.exit(
            f'{path} nemá url decku – založ deck z typu Slides a jeho adresu zapiš jako "url"'
        )
    if not record.get("created"):
        from datetime import datetime, timezone

        record["created"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        path.write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return record, record["created"]


def banner_line(s, cls):
    return (
        f'<p class="{cls}">{lines([("text", t) for t in s["banner"]])}</p>\n'
        if s["banner"]
        else ""
    )


def card(blk, cls):
    return (
        f'<div class="{cls}">\n<h3 class="card-head">{text(blk["head"])}</h3>\n'
        + mixed(blk["items"], "body", "body")
        + "</div>\n"
    )


def r_title(sid, s, ctx):
    # figure=<kresba> přidá vpravo kresbu ze složky zdroje; ostatní argumenty dostane kresba
    fig = next((a[7:] for a in s["args"] if a.startswith("figure=")), None)
    if not fig:
        return opening(sid, s, "is-dark jt-opening", "h1", "display-title", sub(s))
    rest = dict(s, args=[a for a in s["args"] if not a.startswith("figure=")])
    body = drawing(rest, ctx["base"], fig)
    return opening(
        sid,
        s,
        "is-dark jt-opening has-figure",
        "h1",
        "display-title",
        sub(s) + f'<div class="jt-cover-figure">\n{body}</div>\n',
    )


def r_section(sid, s, ctx):
    qr = next((a[3:] for a in s["args"] if a.startswith("qr=")), None)
    cls = "jt-sub is-narrow subtitle" if qr else "jt-sub subtitle"
    ctx["sections"][f"c{len(ctx['sections']) + 1}"] = {
        "description": " ".join(s["title"]),
        "start": sid,
    }
    return opening(
        sid,
        s,
        "is-dark jt-divider",
        "h2",
        "section-title",
        sub(s, cls) + (qr_svg(qr) if qr else ""),
    )


def r_claim(sid, s, ctx):
    return opening(sid, s, "jt-statement", "h2", "claim", sub(s))


def r_end(sid, s, ctx):
    return opening(
        sid,
        s,
        "is-dark jt-closing",
        "h2",
        "display-end",
        sub(s, "jt-sub jt-links contact"),
    )


def r_bullets(sid, s, ctx):
    return frame(
        sid, s, mixed(s["body"], "list", "list") + banner_line(s, "jt-point card-head")
    )


def r_cards(sid, s, ctx):
    a, b = blocks(s, 2, "cards")
    return frame(
        sid,
        s,
        '<div class="jt-cards">\n'
        + card(a, "jt-card")
        + card(b, "jt-card is-dark")
        + "</div>\n",
    )


def r_grid(sid, s, ctx):
    quotes = "".join(
        f'<div class="jt-quote"><p class="quote">{text(b["head"])}</p></div>\n'
        for b in blocks(s, 4, "grid")
    )
    return frame(
        sid,
        s,
        '<div class="jt-quotes">\n'
        + quotes
        + "</div>\n"
        + banner_line(s, "jt-point point"),
    )


def r_numbers(sid, s, ctx):
    nums = "".join(
        f'<div><p class="number-big">{text(b["head"])}</p><p class="caption">{lines(b["items"])}</p></div>\n'
        for b in blocks(s, 2, "numbers")
    )
    return frame(
        sid,
        s,
        '<div class="jt-numbers">\n'
        + nums
        + "</div>\n"
        + banner_line(s, "jt-banner banner"),
    )


def r_table(sid, s, ctx):
    return frame(sid, s, table(s))


def r_image(sid, s, ctx):
    body, path = image(s, ctx["base"], ctx["assets"], ctx["draft"])
    if body is None:
        ctx["upload"].append(path)
        return None
    return frame(sid, s, body)


RENDER = {
    "title": r_title,
    "section": r_section,
    "subsection": lambda sid, s, ctx: subsection(sid, s),
    "invite": lambda sid, s, ctx: invite(sid, s),
    "claim": r_claim,
    "end": r_end,
    "bullets": r_bullets,
    "cards": r_cards,
    "grid": r_grid,
    "numbers": r_numbers,
    "table": r_table,
    "image": r_image,
}


def convert(src, draft):
    """Slajdy zdroje v pořadí; typ mimo RENDER je kresba <typ>.py vedle zdroje."""
    record, created = deck_record(src.parent, draft)
    ctx = {
        "base": src.parent,
        "assets": record.get("assets", {}),
        "draft": draft,
        "sections": {},
        "upload": [],
    }
    order, out = [], {}
    for n, s in enumerate(parse(src), 1):
        sid = f"s{n:02d}"
        render = RENDER.get(
            s["type"],
            lambda sid, s, ctx: frame(sid, s, drawing(s, ctx["base"], s["type"])),
        )
        html_ = render(sid, s, ctx)
        if html_ is not None:
            order.append(sid)
            out[sid] = html_
    upload, sections = ctx["upload"], ctx["sections"]
    if upload:
        sys.exit(
            'Obrázky bez adresy v artifact.json – nahraj je do decku jako asset a adresu zapiš do "assets":\n- '
            + "\n- ".join(upload)
        )
    if not sections or sections[next(iter(sections))]["start"] != order[0]:
        sections = {"c0": {"description": "Úvod", "start": order[0]}, **sections}
    return order, out, sections, created


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()
    # titul decku je jméno adresáře zdroje; z relativní cesty by vyšel prázdný
    args.source = args.source.resolve()
    order, slides_, sections, created = convert(args.source, args.draft)
    write_deck(
        args.out,
        args.source.parent.name,
        order,
        slides_,
        sections,
        created=created,
        cover=order[0],
    )
    print(
        f"{len(order)} slajdů → {args.out / 'project'}"
        + (" (návrh s vloženými obrázky, nepublikovat)" if args.draft else "")
    )


if __name__ == "__main__":
    main()
