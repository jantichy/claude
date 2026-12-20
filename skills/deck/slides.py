# Společná knihovna převodu obsahu na HTML slajdy decku na claude.ai – třídy jt-* ze stejného zdroje, ze kterého design.py vyrábí deck.css.
# Generátor decku se spouští přes python3 -I, takže si cestu sem přidává sám:
#   sys.path.insert(0, str(pathlib.Path.home() / '.claude/skills/deck')); from slides import *
# Grafy s měřítkem a popisky jednoho decku sem nepatří, zůstávají v jeho generátoru; patří sem jen to, co dostane všechno parametrem.
import re, html, json, pathlib

SEP = "———"  # oddělovač řeči řečníka od zdroje v poznámkách slajdu

__all__ = [
    "SEP",
    "BIND_WORDS",
    "nb",
    "nb_text",
    "notes",
    "head",
    "ul",
    "bullets",
    "section",
    "table",
    "slide",
    "seg",
    "pair",
    "pair_abs",
    "write_deck",
]


# Víceslovná jména značek, produktů a služeb se nedělí (~/Context/Text/typography.md, Mezery);
# delší jméno stojí před kratším, které obsahuje, aby se vázalo celé. Chybí-li jméno, doplň ho sem.
BRANDS = (
    "Google Tag Manager",
    "Google Analytics",
    "Google Ads",
    "Google Slides",
    "Microsoft Ads",
    "Meta Ads",
    "Merchant Center",
    "Search Console",
    "Looker Studio",
    "Tag Manager",
    "Performance Max",
    "Enhanced Conversions",
    "Claude Code",
)


# Slova, která nesmí zůstat na konci řádku a váží se k následujícímu (Honzova volba pro vlastní výstupy,
# ~/Context/Text/typography.md, Mezery): předložky a spojky o jednom až třech písmenech a vztažné zájmeno,
# které uvozuje vedlejší větu. Jediný seznam pro oba výstupy – build.py ho bere odsud.
SHORT = "k s v z o u a i na do od po za ze ve se ke ku pro při pod nad bez než ale ani aby či jak že"
RELATIVE = (
    "který která které kterého kterému kterým kterou kterých kterými kteří jenž jež což"
)
BIND_WORDS = "|".join((SHORT + " " + RELATIVE).split())
BIND = re.compile(r"(?<![\w\u00a0])(" + BIND_WORDS + r") ", re.IGNORECASE)


# Nezlomitelné mezery v textu slajdu (~/Context/Text/typography.md, Mezery); nb() nechává značky HTML beze změny.
def nb_text(t):
    for name in BRANDS:
        t = t.replace(name, name.replace(" ", "\u00a0"))
    t = BIND.sub("\\1\u00a0", t)  # krátké předložky, spojky a vztažná zájmena
    t = re.sub(r"(\d) (?=\d{3}(?!\d))", "\\1\u00a0", t)  # řády
    t = re.sub(r"(\d\.) (?=\d)", "\\1\u00a0", t)  # data 2. 4. 2026
    t = re.sub(
        r"(\d) (?=[%‰]|Kč|mil\.|tis\.|px|s\b|dní|týdn|měsíc|zakáz|objedn|nákup|relac|prokl|verz|záznam|prohlíž|transakc|ze\b|z\b|proti\b)",
        "\\1\u00a0",
        t,
    )
    t = re.sub(r"(mil\.|tis\.) (?=Kč)", "\\1\u00a0", t)
    t = t.replace("→ ", "→\u00a0")  # šipka drží s následujícím slovem
    return t


# Řádek, který je celý jen adresou webu, se sází světle modře: adresa uprostřed věty ani jméno
# souboru (settings.local.json) se nebarví, proto celý řádek a jen běžné koncovky domén.
ADDRESS = re.compile(
    r"(?:https?://)?(?:[a-z0-9-]+\.)+(?:cz|sk|com|ai|org|io|dev|net|eu|de)(?:/[^\s<>\"]*)?",
    re.IGNORECASE,
)


# Slovo se spojovníkem se na konci řádku nedělí (~/Context/Text/typography.md, Mezery): v HTML ho drží
# white-space:nowrap, ne nezlomitelný spojovník, který by v exportu bez zaručeného písma vykreslilo náhradní.
# Adresy a identifikátory se neváží: slovo, které sousedí s tečkou, lomítkem, zavináčem, dvojtečkou nebo
# podtržítkem, je kus adresy, cesty nebo jména souboru; obsah <code> a <pre> se nechává, jak je.
HYPHENATED = re.compile(r"(?<![\w./@:-])[^\W_]+(?:-[^\W_]+)+(?![\w/@:-]|\.\w)")
NOWRAP = '<span style="white-space:nowrap">'
VERBATIM = re.compile(r"<(/?)(code|pre)\b", re.IGNORECASE)


def nowrap(text):
    return HYPHENATED.sub(lambda m: NOWRAP + m.group(0) + "</span>", text)


def nb(html):
    if ADDRESS.fullmatch(html.strip()):
        # prostý text, ne odkaz: claude.ai odkaz vždy podtrhne barvou odstavce (decisions.md)
        return f'<span style="color:#6EB5E7">{html.strip()}</span>'
    out, verbatim, prev = [], 0, ""
    for p in re.split(r"(<[^>]+>)", html):
        if p.startswith("<"):
            tag = VERBATIM.match(p)
            if tag:
                verbatim = max(verbatim + (-1 if tag.group(1) else 1), 0)
            out.append(p)
        elif verbatim or prev == NOWRAP:  # už vázané slovo se nebalí podruhé
            out.append(p)
        else:
            out.append(nowrap(nb_text(p)))
        prev = p
    return "".join(out).replace("\u00a0", "&nbsp;")


# Kostra slajdu: poznámky řečníka, nadpis, odrážky a celé slajdy podle typu.
def notes(speaker, source, extra=""):
    t = (
        (speaker.strip() + "\n" if speaker else "")
        + SEP
        + "\nZdroj: "
        + source
        + (("\n" + extra) if extra else "")
    )
    return "<aside>" + html.escape(t, quote=False) + "</aside>"


def head(title):
    return (
        '<div class="jt-head">\n<h2 class="slide-title">'
        + nb(title).replace("\n", "<br>")
        + '</h2>\n</div>\n<div class="jt-rule"></div>\n'
    )


def ul(items, cls="jt-list list"):
    return (
        '<ul class="'
        + cls
        + '">\n'
        + "".join("<li>" + nb(i) + "</li>\n" for i in items)
        + "</ul>\n"
    )


def bullets(sid, title, items, speaker, source):
    return (
        f'<section id="{sid}" class="jt-slide">\n'
        + head(title)
        + '<div class="jt-body">\n'
        + ul(items)
        + "</div>\n"
        + notes(speaker, source)
        + "\n</section>\n"
    )


def section(sid, title, sub, note):
    return (
        f'<section id="{sid}" class="jt-slide is-dark jt-divider">\n<div class="jt-head">\n<h2 class="section-title">'
        + nb(title).replace("\n", "<br>")
        + '</h2>\n</div>\n<div class="jt-rule"></div>\n<p class="jt-sub subtitle">'
        + nb(sub)
        + "</p>\n<aside>"
        + html.escape(note, quote=False)
        + "</aside>\n</section>\n"
    )


def table(sid, title, header, rows, num_cols, speaker, source, first_w="980px"):
    def cell(tag, i, v, extra=""):
        cls = ' class="is-num"' if i in num_cols else ""
        st = f' style="width:{first_w}"' if (tag == "th" and i == 0) else ""
        return f"<{tag}{cls}{st}>{nb(v)}</{tag}>"

    t = (
        '<table class="jt-table">\n<tr>'
        + "".join(cell("th", i, v) for i, v in enumerate(header))
        + "</tr>\n"
    )
    for r in rows:
        t += (
            '<tr class="jt-row">'
            + "".join(cell("td", i, v) for i, v in enumerate(r))
            + "</tr>\n"
        )
    t += "</table>\n"
    return (
        f'<section id="{sid}" class="jt-slide">\n'
        + head(title)
        + '<div class="jt-body">\n'
        + t
        + "</div>\n"
        + notes(speaker, source)
        + "\n</section>\n"
    )


def slide(sid, title, body, speaker, source, extra=""):
    return (
        f'<section id="{sid}" class="jt-slide">\n'
        + head(title)
        + '<div class="jt-body">\n'
        + body
        + "</div>\n"
        + notes(speaker, source, extra)
        + "\n</section>\n"
    )


# Grafy z HTML bloků; výšku v px počítá volající z vlastního měřítka.
def seg(h, text, focus):
    cls = "jt-seg is-focus" if focus else "jt-seg"
    st = f"height:{h}px" + (
        "" if focus else ";background:var(--dim-line);color:var(--navy)"
    )
    return (
        f'<div class="{cls}" style="{st}"><p class="label">' + nb(text) + "</p></div>"
    )


def pair(cat, a, b, scale):
    ha, hb = round(a * scale), round(b * scale)
    fa, fb = f"{a:.1f}".replace(".", ","), f"{b:.1f}".replace(".", ",")
    return (
        '<div class="jt-group">'
        f'<div class="jt-col"><p class="label"><b>{fa}</b></p><div class="jt-bar" style="height:{ha}px"></div></div>'
        f'<div class="jt-col"><p class="label"><b>{fb}</b></p><div class="jt-bar is-focus" style="height:{hb}px"></div></div></div>\n'
    )


def pair_abs(a, b, scale, la, lb):
    return (
        '<div class="jt-group">'
        f'<div class="jt-col"><p class="label"><b>{nb(la)}</b></p><div class="jt-bar" style="height:{max(round(a * scale), 4)}px"></div></div>'
        f'<div class="jt-col"><p class="label"><b>{nb(lb)}</b></p><div class="jt-bar is-focus" style="height:{max(round(b * scale), 4)}px"></div></div></div>\n'
    )


# Zápis decku: slajdy do <root>/project/slides/<id>.html a index <root>/project/deck.json.
# Hlavičku indexu (formát, písma, záznam design systému) bere ze zdroje startovního decku v gitu přes design.py,
# vlastní jsou jen titul, pořadí, oddíly, obálka a čas založení decku (created, RFC 3339). Kopie deck.css, tokenů a písem se při publikaci berou
# ze serveru (brand book, Jak vzniká nový deck), do <root> se nezapisují.
def write_deck(
    root, title, order, slides, sections, *, created, cover="title", source=None
):
    from design import deck_json  # leží vedle, cestu sem už generátor přidal

    src = (
        pathlib.Path(source) if source else pathlib.Path.home() / "Context/Brand/design"
    )
    tokens = json.loads((src / "tokens.json").read_text(encoding="utf-8"))
    head = json.loads((src / "starter/deck.json").read_text(encoding="utf-8"))
    missing = [i for i in order if i not in slides]
    if missing:
        raise SystemExit("pořadí jmenuje slajdy, které nejsou: " + ", ".join(missing))
    starts = [s["start"] for s in sections.values() if s["start"] not in order]
    if starts or cover not in order:
        raise SystemExit(
            "oddíl nebo obálka začíná slajdem mimo pořadí: "
            + ", ".join(starts + ([cover] if cover not in order else []))
        )
    # Čas založení decku drží deck po celý život (instrukce typu Slides): bere ho volající, nikdy „teď“ při přegenerování.
    head.update(
        createdOnFiles={"v": 1, "at": created},
        title=title,
        order=list(order),
        sections=sections,
        cover=cover,
    )
    out = pathlib.Path(root) / "project"
    (out / "slides").mkdir(parents=True, exist_ok=True)
    for sid in order:
        (out / "slides" / f"{sid}.html").write_text(slides[sid], encoding="utf-8")
    for f in (out / "slides").glob(
        "*.html"
    ):  # slajd, který už v pořadí není, z výstupu zmizí
        if f.stem not in order:
            f.unlink()
    (out / "deck.json").write_text(deck_json(head, tokens), encoding="utf-8")
