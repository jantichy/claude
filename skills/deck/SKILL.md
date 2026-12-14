---
name: deck
description: Skill se použije, když uživatel zadá "/deck" (volitelně s přednáškou, školením, webinářem nebo akcí), nebo chce napsat, upravit či sestavit prezentaci k přednášce, školení nebo webináři v ~/Speaking – připravit slajdy z popisu přednášky, školení či webináře, didaktiky a látky ve znalostní bázi, předělat existující slajdy, opravit přetékající text nebo vyrobit deck na claude.ai na design systému nebo .pptx v autorově šabloně. Napíše nebo upraví zdroj Prezentace.md, převede ho na deck na claude.ai a sestaví z něj zálohu v PowerPointu, vykreslí náhledy a zkontroluje je. Pro prezentace v ~/Speaking má přednost před obecnou prací se soubory .pptx. Látku si nevymýšlí – co v podkladech chybí, jde nejdřív přes /learn. Na rozdíl od /compose nepíše souvislý text autorovým hlasem a na rozdíl od /proofread nedělá korekturu hotového textu; prezentaci, jejímž originálem je Google Slides, nestaví a do hotového .pptx nesahá.
argument-hint: [přednáška, školení, webinář nebo akce]
allowed-tools: [Read, Write, Edit, Glob, Grep, Bash, AskUserQuestion]
---

# Deck

## Co skill dělá

Napíše nebo upraví prezentaci přednášky, školení, webináře či akce v `~/Speaking` a dotáhne ji do hotového decku na claude.ai; `.pptx` a PDF se z něj stahují přímo. Zdrojem pravdy je `Prezentace.md` vedle popisu přednášky, školení, webináře nebo akce: skill ho napíše z jejich popisu, didaktiky tématu a látky z domén, převede ho na deck na claude.ai (*Deck na claude.ai*), vykreslí náhledy a zkontroluje je proti pravidlům slajdů. Co na náhledu nesedí, opraví ve zdroji a sestaví znovu.

Režimy nemá. Jestli se prezentace píše nově, nebo upravuje, pozná podle toho, jestli `Prezentace.md` už existuje.

## Co skill nedělá

- **Nevymýšlí látku.** Co v doménách chybí, jde nejdřív přes `/learn` do `~/Context` a na slajd až odtamtud.
- **Nepíše souvislý text autorovým hlasem.** Článek, anotaci nebo pozvánku píše `/compose`.
- **Nedělá korekturu hotového textu.** Na tu je `/proofread`; tenhle skill drží sazbu jen na slajdech, které sám píše.
- **Nestaví v Google Slides.** Postup pro ně drží `~/Context/Design/google-slides.md`, ne skill.
- **Nepřepisuje nahrávky.** Přepis akce dělá `/transcript`.
- **Nerozhoduje, co přednáška, školení nebo webinář obsahuje.** Výběr modulů, cílovka a délka stojí v jejich popisu; skill z nich prezentaci staví, ne je mění.

## Jak je to postavené uvnitř

| Krok | Kdo | Proč zrovna on |
|---|---|---|
| Psaní a úprava `Prezentace.md` | vlastní | výběr z látky a didaktiky pro jedno publikum neumí nikdo jiný |
| Sestavení `.pptx` | `build.py` v adresáři skillu | klonuje vzorové slajdy šablony, takže okraje, písma a odrážky sedí se šablonou |
| Náhled | `preview.sh` v adresáři skillu | sestaví prezentaci, vykreslí ji v LibreOffice s písmy šablony a složí přehled |
| Kontrola náhledů | vlastní | posuzuje slajd proti `~/Context/Design/slides.md`, což skript nezměří |
| Čtení zdroje `Prezentace.md` | `source.py` v adresáři skillu | jeden parser pro `.pptx` i deck na claude.ai, aby se formát nerozešel |
| Soubory design systému a startovního decku na claude.ai | `design.py` v adresáři skillu | ze zdroje `~/Context/Brand/design/` vyrobí `deck.css`, `bundle.css` a náhledy komponent k publikaci |
| Deck na claude.ai ze zdroje | `artifact.py` v adresáři skillu | převede `Prezentace.md` na slajdy se značením startovního decku a index `deck.json` (*Deck na claude.ai*) |
| Značení slajdů a zápis decku | `slides.py` v adresáři skillu | funkce slajdů, grafů, nezlomitelných mezer a `write_deck()` sdílí převodník i ručně psaný generátor decku – změna stavby typu se dělá jednou pro všechny decky |
| Kontrola přetečení decku na claude.ai | `check.py` v adresáři skillu | složí náhled z rozvržení a písem v gitu a v Chromu bez okna najde přetečení plátna, text širší než box a nadpis přes dva řádky a `div` s víc než 24 připnutými prvky, který typ Slides skryje (i po zploštění nevyplněných vrstev) |
| Úprava staženého `.pptx` z decku | `localize.py` v adresáři skillu | jazyk `cs-CZ` a odstavce poznámek řečníka tam, kde je export slil; přímé stažení z claude.ai je při posledním ověření zachovávalo (doklad v hlavičce `localize.py`) |

`document-skills:pptx` se nepoužije: neklonuje vzorové slajdy šablony a nezná její písma.

**Publikace výstupu `design.py` a decků na claude.ai nástrojem Artifact má tři pasti**. Na každou nástroj odpoví chybou a nic nepublikuje, takže se volání skládá předem takhle:

- **Před první publikací do artefaktu v session ho přečti celý** – `read` jen s `url`, bez `path`, `paths` a `out_dir`, které `read` s `url` odmítne. Čtení jednotlivých souborů přes `path` nebo `paths` se jako přečtení artefaktu nepočítá. Po vlastní publikaci v téže session se znovu číst nemusí. Celé čtení vrací i instrukce typu (kolem 40 kB), takže jednou na artefakt a session, hned na začátku a paralelně.
- **Každá publikace do artefaktu z typu potřebuje `file_path` s vlastním datovým souborem** a `root` na adresář, ve kterém leží jako `project/…`. Samotné `files`, i s kopiemi ze serveru `{"artifact", "path"}`, nástroj odmítne. Mění-li se v decku jen kopie (`deck.css`, tokeny, písma), jde jako `file_path` beze změny stažený `project/deck.json` – server ho jako shodný přeskočí.
- **K ověření otiskem stačí hlavička výsledku `read` s `path`** (sha256). Text CSS nebo HTML se ale vypíše celý do kontextu, JSON ne; ověřuj proto jen soubory, na kterých záleží.

**Změna řetězu vzhledu se ověří nanečisto neškodnou změnou**, dřív než ostrou – bez zkoušky je „přegeneruj vše“ jen slib. Změň jeden token (barvu) v kopii zdroje `~/Context/Brand/design/`, ať se vracená změna necommituje, a ověř, že `design.py` změnil přesně očekávané soubory, deck převzal změnu beze změny slajdů, publikovaly se jen ty a otisky stažených souborů sedí s výstupem skriptu; pak změnu vrať stejnou cestou a ověř původní otisk. Předem ověř, že živý deck stojí přesně na zdroji z gitu.

**Skripty jsou implementační detail**, smí se vyměnit kdykoliv. Závazné je: formát zdroje v `format.md`, šablona v `~/Context/Brand/template.pptx`, výstup `<adresář zdroje>.pptx` vedle zdroje a to, že prezentace se dá kdykoliv znovu sestavit ze zdroje.

## Hranice

Platí ve všech fázích a pod tlakem termínu taky:

- **Do `.pptx` se nesahá, ani ve spěchu a ani na výslovné „oprav to rovnou v `.pptx`“.** Každá úprava jde do `Prezentace.md` a prezentace se sestaví znovu – ruční zásah do `.pptx` příští sestavení tiše smaže. Spěch na tom nic nemění: sestavení trvá vteřiny a je rychlejší než rozbalovat a přebalovat soubor. **Spěch smí zkrátit jen kontrolu náhledů** – pak ji přeskoč, řekni to a skonči nehotovým verdiktem. Uživateli řekni jednou větou, že oprava šla přes zdroj, protože je to rychlejší a nic se neztratí.
- **Existující `.pptx` bez `Prezentace.md` vedle se nepřepisuje.** Je to originál odjinud, ne výstup skillu; sestavení by ho zničilo. Zeptej se, co s ním.
- **Látka se nevymýšlí.** Údaj, který v podkladech není, nepíšeš jako fakt: buď ho zapíše `/learn`, nebo zůstane v poznámkách jako `DOHLEDAT:`. Věta bez opory v podkladech na slajdu je chyba, kterou publikum nepozná a řečník ji odříká.
- **Prezentace s originálem v Google Slides se nestaví.** Popis akce to říká řádkem o originálu; sestavený `.pptx` by se rozešel s tím, co se opravdu promítá.

## Fáze 0 – Příprava

Společný začátek je v `~/.claude/skills/preflight.md`. Odchylky:

1. **Kořenem je `~/Speaking`**, i když session stojí jinde – přednášky, školení, webináře i akce leží tam. Jejich pojmenování drží jeho `CLAUDE.md`.
2. **Kontrola závislostí:** `uv`, `soffice`, `pdftoppm` a `magick` (`command -v`) a šablona `~/Context/Brand/template.pptx`. Chybí-li náhledové nástroje, sestavit jde, ale kontrola náhledů odpadá – řekni to a zapiš do závěru jako nezkontrolované. Chybí-li `uv` nebo šablona, skonči.
3. **Načti domény:** `~/Context/Design/slides.md`, `~/Context/Design/design.md`, `~/Context/Brand/visual.md`, `~/Context/Text/typography.md`, `~/Context/Training/training.md`, a jde-li v poznámkách o souvislý text, `~/Context/Text/text.md`. Didaktiku tématu načti až ve *Fázi 2*, kdy je jasné, o jaké téma jde.
4. **Načti `format.md`** z adresáře skillu – bez něj nevíš, co který typ slajdu nese.

## Fáze 1 – Přednáška, školení, webinář nebo akce

Najdi v `~/Speaking` adresář podle argumentu. Bez argumentu, nebo sedí-li víc adresářů, se zeptej přes `AskUserQuestion` s přednáškami, školeními, webináři a akcemi jako variantami.

- **Přednáška, školení nebo webinář** má `<název>.md` a `Prezentace.md` je jeho hlavní prezentace.
- **Akce** má `<akce>.md`. Vlastní `Prezentace.md` dostane, jen když se pro ni generuje vlastní prezentace; jinak se promítá prezentace přednášky, školení nebo webináře, pod kterou akce leží. Říká-li popis akce, že originálem je Google Slides, skonči podle *Hranic*.

Existuje-li `Prezentace.md`, jde o úpravu: přečti ho celý a měň jen to, co zadání žádá. Neexistuje-li, píše se nová.

**Na slajd se odkazuje nadpisem, ne číslem** – v poznámkách, ve frontě úkolů i v odpovědi. Každé vložení, smazání nebo přesun přečísluje všechno za ním, takže číslo tiše ukáže jinam; připomínky uživatele s čísly platí jen ke stavu, ke kterému je psal.

**Staví-li se existující prezentace znovu podle nové osnovy**, porovnej starou verzi slajd po slajdu s novou a vypiš, co v nové chybí – roztříděné na *čeká na téma*, *patří jinam* (jiné téma, záložní slajdy) a *nemá místo*; o zbytku rozhodne uživatel. Přestavba bere obsah z osnovy, takže co do ní nikdo nezapsal, tiše zmizí. Leží-li v adresáři `.pptx` bez `Prezentace.md`, zastav se podle *Hranic*.

## Fáze 2 – Podklady

Přečti popis přednášky, školení nebo webináře (u akce i popis akce s odchylkami od něj). Z něj plyne cílovka, délka a moduly v pořadí. Pak načti didaktiku tématu `~/Context/Training/<téma>.md` a látku z domén, na kterou moduly vedou.

**Chybí-li látka k modulu**, nepiš ho. Vypiš, co chybí, a navrhni `/learn` se zdrojem, je-li nějaký známý. Zbytek prezentace psát smíš, chybějící modul zůstane jako mezislajd s poznámkou `DOHLEDAT:`.

## Fáze 3 – Zdroj prezentace

Piš nebo uprav `Prezentace.md` podle `format.md` a pravidel `~/Context/Design/slides.md` – rozsah a tempo z délky přednášky, školení nebo webináře, nadpis jako tvrzení, jedna myšlenka na slajd. Co řečník řekne, patří do poznámek `>`, ne na slajd. Česká sazba podle `typography.md` platí i na slajdu.

**Kresba** – schéma, které se z typů slajdů poskládat nedá – vzniká jako `<typ>.py` vedle zdroje podle `format.md`, *Kresba jedné prezentace*. Napřed zkus vestavěný typ; kresba je kód, který se s každou úpravou šablony musí ověřit znovu.

**U každého slajdu s odrážkami, kartami nebo tabulkou zvaž, jestli by věc líp neukázala kresba** – postup a jeho rozcestí, stav před a po, stavba z vrstev, hranice mezi tím, co smí stroj a co člověk, skutečné poměry a rozměry. Slajd jen s textem má být výjimka (`~/Context/Design/slides.md`, *Vizuál místo textu*), a proto se o kresbách rozhoduje už při psaní zdroje, ne až na upozornění řečníka. **Kresba ale jen tehdy, když nese sdělení nadpisu** – obrázek, který nic neukazuje a je tam jen proto, aby slajd nebyl prázdný, nepatří nikam. Vzor pro deck na claude.ai: `diagram.py` u prvního běhu školení *Online marketing s Claude Code* v `~/Speaking`, jeden modul s variantami volanými argumentem.

## Fáze 4 – Sestavení a náhled

```bash
bash ~/.claude/skills/deck/preview.sh "<adresář>/Prezentace.md"
```

Vypíše adresář s náhledy a počet slajdů. Skončí-li chybou, oprav zdroj podle hlášky (typ slajdu, počet bloků, chybějící obrázek) a pusť znovu.

## Fáze 5 – Kontrola náhledů

Prohlédni přehled `sheet.png`, pak jednotlivé slajdy `p-*.png` tam, kde je na přehledu něco podezřelého, a u nově napsaných slajdů vždycky. Na každém hledej:

- **přetékání** – text, který se dotkne okraje karty nebo vyjede z plochy,
- **kontrast a čitelnost** podle `~/Context/Design/design.md`,
- **test odolnosti** – obě otázky z `~/Context/Design/slides.md`, *Test odolnosti*,
- body *Checklistu před odevzdáním* tamtéž, které jdou na náhledu posoudit.

Nález oprav ve `Prezentace.md` a vrať se do *Fáze 4*. Kontrola končí, až poslední kolo nenajde nic.

Pak sestav výsledek vedle zdroje – **jen u prezentace, která ještě nemá deck na claude.ai** (bez `artifact.json` vedle zdroje); převedená prezentace žádný `.pptx` z `build.py` nemá, ani jako zálohu (*Deck na claude.ai*):

```bash
uv run ~/.claude/skills/deck/build.py "<adresář>/Prezentace.md"
```

Vypíše cestu k `<adresář>.pptx`. Commit se řídí pravidly projektu.

## Deck na claude.ai

Výchozí výstup z téhož zdroje: deck typu Slides na design systému „Jan Tichý“, originál prezentace, který se ladí a promítá na claude.ai (`decisions.md` skillu, *Deck na claude.ai je výchozí výstup*). **Je jediným výstupem:** `.pptx` z *Fáze 4* a *5* se u převedené prezentace nestaví ani jako záloha a `.pptx` nebo PDF je export z claude.ai (bod 7 postupu níž) – stará cesta se po přechodu ruší (`~/Context/Design/slides.md`, *Deck se staví jedinou cestou*). Kontrolu náhledů *Fáze 5* tu dělá bod 4 postupu. Prezentace, jejíž popis akce jmenuje jako originál PowerPoint nebo Google Slides, deck nedostane, dokud se o převodu nerozhodne. Kresba `<typ>.py` nese oba výstupy z jednoho kreslení – `render()` pro `.pptx` a `html()` pro deck se stejnými souřadnicemi, `python-pptx` importovaný jen tam, kde je (vzor: `schema.py` webináře *Bezpečnost dat v AI a v Claude* v `~/Speaking`). *Fáze 0* až *3* platí beze změny, ze závislostí stačí `uv` a Google Chrome. Chování platformy, na kterém postup stojí, drží `~/Context/Design/claude-slides.md`.

**Vedle zdroje leží `artifact.json`** – `url` decku, `created` (čas založení, který index nese po celý život; převodník ho zapíše sám) a `assets` (`{"<cesta ze src=>": "/_blob/<id>"}`). Výstup převodu je strom `project/…` ve scratchpadu, do gitu nepatří – postaví se kdykoliv znovu ze zdroje.

1. **Založení, jednou:** Artifact `publish` s `type_url` `https://claude.ai/artifact/8jTsAFQMFDb2oA8MsPJ2eL` (Slides), `title` = jméno adresáře zdroje a `auto_open: "after_first_write"`; vrácenou adresu zapiš do `artifact.json` jako `url`.
2. **Obrázky:** každý `src=` ze zdroje nahraj do decku (`publish` s `url`, `file_path`, `asset: true`) a vrácené `/_blob/…` zapiš do `assets`. Bez toho převod skončí výčtem.
3. **Převod:** `uv run ~/.claude/skills/deck/artifact.py "<adresář>/Prezentace.md" <scratchpad>/deck`.
4. **Kontrola:** `uv run ~/.claude/skills/deck/check.py <scratchpad>/deck --html <scratchpad>/deck.html`. Nález oprav ve zdroji a vrať se ke kroku 3. Pak náhled vyfoť (`Google Chrome --headless=new --screenshot --window-size=1920,<1100 × slajdů>`) a prohlédni ho jako *Fázi 5* – kontrola přetečení nevidí, jestli slajd vypadá dobře. Rychlou kontrolu bez nahraných obrázků dá `--draft` u převodu, nikdy se ale nepublikuje.
5. **První publikace:** `url`, `root` = `<scratchpad>/deck`, `file_path` = `<root>/project/deck.json` a `files` s obálkou a kopiemi ze serveru – `project/slides/s01.html`, `project/deck.css` z `{"artifact": "https://claude.ai/artifact/NpfvtNuiZxQUDN7Lp7JRHi", "path": "project/deck.css"}`, `project/ds/jantichy/tokens.json` z `{"artifact": "https://claude.ai/artifact/Bh1v7u2ikt54CM52MxGESW", "path": "project/tokens.json"}` a tři písma `project/ds/jantichy/fonts/<soubor>` z téhož design systému s `path` `project/fonts/<soubor>` (`Roboto.woff2`, `RobotoMono.woff2`, `PlayfairDisplay.ttf`). Hned potom zbylé slajdy jedním voláním (`file_path` jeden slajd, `files` ostatní).
6. **Další publikace:** jen změněné slajdy, ověřené proti otiskům živého decku; index jen při změně pořadí, titulu nebo oddílů. Převod čísluje slajdy `s01`, `s02`… podle pořadí, takže nový slajd uprostřed přejmenuje všechny za ním – pošli pak index i všechny slajdy a smaž ty, které v pořadí už nejsou (`"project/slides/<id>.html": null`). **V session, která deck ještě nečetla, server publikaci odmítne** („You haven't viewed the latest version“): nejdřív vypiš soubory decku (`list` se `scope: "files"`) a přečti jeho vstupní stránku (`read` bez `paths`) – typ Slides to chce před každým dalším voláním a samotné čtení slajdů nestačí –, pak přečti index a všechny slajdy, které pošleš (`read` s `paths`), zkopíruj na ně převedené soubory do složky, kam je čtení uložilo, a publikuj s `root` na ni. **Hlásí-li čtení nebo publikace verzi uloženou ze stránky**, mohl deck někdo upravit přímo na claude.ai: porovnej živé slajdy s vlastní poslední publikací (převod zdroje z jejího commitu) a rozdíl převeď do zdroje dřív, než ho přepíšeš – jinak se úprava ze stránky tiše ztratí.
7. **Ven:** deck se promítá na claude.ai, `.pptx` a PDF se stahují přímo z něj (Export) a do Google Slides jde deck jen na vyžádání. **Poznámky řečníka zůstávají v decku, v `.pptx` i v Google Slides a kvůli rozeslání se nemažou ani se na to neptej** – účastníci akce v `~/Speaking` dostávají jen PDF, které je nemá; kdy se co stahuje, drží `~/Context/Training/workflow.md`, kroky *Připravit prezentaci* a *Doladit prezentaci*. Jde-li deck s poznámkami ven jinak – sdílený odkaz klientovi, `.pptx` pořadateli –, platí `format.md`, *Poznámky, které jdou s deckem ven*. Každý stažený `.pptx`, přímo i přes Google Slides, uprav `python3 -I ~/.claude/skills/deck/localize.py <soubor>` – export značí češtinu jako angličtinu.

**Typy:** převodník umí typy z `format.md` a navíc `subsection` a `invite` v zápisu, jakým je dnes nesou kresby přednášek. Ostatní typy design systému (škála, dlaždice, proces, strom, kód, graf) a schémata jsou kresba `<typ>.py` s funkcí `html(args)`, která vrátí tělo slajdu pod nadpisem ve značení startovního decku; kresba jen pro `.pptx` převod zastaví a řekne to.

## Časté chyby

- **Spěšná oprava přímo v `.pptx`.** Na „za deset minut začínám, oprav to rovnou v `.pptx`“ se nabízí `.pptx` rozbalit, přepsat text v XML a zabalit zpátky – vypadá to jako nejrychlejší cesta. Zdroj vedle přitom zůstane s chybou a příští sestavení ji do prezentace vrátí. Správně je opravit `Prezentace.md` a sestavit znovu, i ve spěchu (*Hranice*).
- **„Opraveno“ podle toho, že se soubor dá otevřít.** Platný ZIP a nalezený text ještě neznamenají, že slajd vypadá dobře. Bez prohlédnutého náhledu je to nehotový verdikt, i když šlo o dvě písmena.

## Fáze 6 – Závěr

```
## Prezentace

- **Zdroj:** <cesta>/Prezentace.md – <N> slajdů
- **Prezentace:** <cesta>/<adresář>.pptx
- **Náhledy:** <adresář s náhledy>

**Kontrola**
- Sestavení: <příkaz a návratový kód>
- Náhledy: <kolik kol, co se opravilo, nebo „bez nálezu“>
- Otevřené `DOHLEDAT:` <počet a u kterých slajdů, nebo „žádné“>

**Nezkontrolováno**
- <co a proč, nebo „nic“>
```

Vypisuj to jako **Markdown, ne jako blok kódu**, a řádky nezalamuj natvrdo – `~/.claude/standards/rules.md`, *Styl odpovědí*. Cesty piš celé od kořene disku.

Zakonči jednou z těchto vět, nikdy ničím vágním mezi tím:

- `Prezentace je hotová a zkontrolovaná, můžeš ji promítnout: <cesta k .pptx>.`
- `Prezentace hotová není – brání tomu: <konkrétní seznam>.`

Otevřené `DOHLEDAT:`, přeskočená kontrola náhledů i modul bez látky patří do druhé věty.
