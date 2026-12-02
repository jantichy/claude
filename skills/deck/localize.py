# Úprava staženého .pptx decku z claude.ai (přímo, nebo přes Google Slides): jazyk textu a odstavce poznámek řečníka.
# Spuštění: python3 -I ~/.claude/skills/deck/localize.py <soubor.pptx> [další.pptx …]; soubor se přepíše na místě.
#
# 1. Jazyk: každý běh textu, konec odstavce a výchozí styl dostane lang="cs-CZ". Export nese všude en-US,
#    takže PowerPoint kontroluje češtinu anglickým slovníkem a podtrhne skoro každé slovo.
# 2. Poznámky: export slije řádky poznámky do jednoho odstavce. Poznámky decků mají tvar
#    „řeč řečníka / ——— / Zdroj: …“, takže se odstavec rozdělí znovu na oddělovači ———.
#    Zalomení uvnitř řeči řečníka a za zdrojem se obnovit nedá, ve staženém souboru už není.
#    Přímé stažení .pptx z claude.ai (ověřeno 2. 12. 2026) řádky nezahazuje: nese je jako CR LF uvnitř
#    textu a PowerPoint je vykreslí jako zalomení, takže se tam opravuje jen jazyk.
import os, re, sys, tempfile, zipfile

LANG = 'cs-CZ'
SEP = '———'
TEXT_PARTS = re.compile(r'ppt/(slides|notesSlides|slideLayouts|slideMasters|notesMasters)/[^/]+\.xml$')
RUN_PROPS = re.compile(r'<a:(rPr|endParaRPr|defRPr)\b([^>]*?)(/?)>')


def set_lang(xml):
    def repl(m):
        tag, attrs, close = m.groups()
        attrs = re.sub(r'\slang="[^"]*"', '', attrs)
        return f'<a:{tag} lang="{LANG}"{attrs}{close}>'
    return RUN_PROPS.subn(repl, xml)


def split_notes(xml):
    """Odstavec s jediným během, který obsahuje oddělovač, rozdělí na tři: řeč, oddělovač, zbytek."""
    count = 0
    def repl(m):
        nonlocal count
        para = m.group(0)
        runs = re.findall(r'<a:r>.*?</a:r>', para, re.S)
        if len(runs) != 1:
            return para
        text = re.search(r'<a:t>(.*?)</a:t>', runs[0], re.S).group(1)
        if SEP not in text or text.strip() == SEP:
            return para
        before, after = (s.strip() for s in text.split(SEP, 1))
        parts = [p for p in (before, SEP, after) if p]
        count += 1
        return ''.join(para.replace(runs[0], runs[0].replace(f'<a:t>{text}</a:t>', f'<a:t>{p}</a:t>')) for p in parts)
    return re.sub(r'<a:p>.*?</a:p>', repl, xml, flags=re.S), count


def check_depth(xml, name):
    """Průběžná hloubka značek – zápis, který by XML rozbil, skončí chybou."""
    depth = 0
    for m in re.finditer(r'<(/?)[A-Za-z][^>]*?(/?)>', xml):
        if m.group(0).startswith('<?'):
            continue
        depth += -1 if m.group(1) else (0 if m.group(2) else 1)
        if depth < 0:
            sys.exit(f'{name}: hloubka značek pod nulou')
    if depth != 0:
        sys.exit(f'{name}: hloubka značek na konci {depth}')


def process(path):
    changed_lang = split = 0
    with zipfile.ZipFile(path) as src:
        entries = [(info, src.read(info)) for info in src.infolist()]
    out = []
    for info, data in entries:
        if TEXT_PARTS.match(info.filename):
            xml = data.decode('utf-8')
            if info.filename.startswith('ppt/notesSlides/'):
                xml, n = split_notes(xml)
                split += n
            xml, n = set_lang(xml)
            changed_lang += n
            check_depth(xml, info.filename)
            data = xml.encode('utf-8')
        out.append((info, data))
    fd, tmp = tempfile.mkstemp(suffix='.pptx', dir=os.path.dirname(os.path.abspath(path)))
    os.close(fd)
    with zipfile.ZipFile(tmp, 'w') as dst:
        for info, data in out:
            dst.writestr(info, data, compress_type=info.compress_type)
    os.replace(tmp, path)
    # zpětná kontrola: v souboru nezůstal jiný jazyk a každý text má cs-CZ
    with zipfile.ZipFile(path) as z:
        rest = sum(len(re.findall(r'lang="(?!' + LANG + ')[^"]*"', z.read(n).decode('utf-8')))
                   for n in z.namelist() if TEXT_PARTS.match(n))
    if rest:
        sys.exit(f'{path}: zůstalo {rest} jiných jazyků')
    print(f'{os.path.basename(path)}: jazyk {LANG} u {changed_lang} prvků, rozdělené poznámky {split}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('použití: python3 -I deck/pptx.py <soubor.pptx> …')
    for p in sys.argv[1:]:
        process(p)
