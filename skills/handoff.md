# Předání dál

Čím každý běh skončí a co se stane, když práce nedojde do konce, protože kontext nabyl. Sdílené pravidlo pro skilly životního cyklu – obě vrstvy, osu i kontroly (`~/.claude/standards/rules.md`, *Životní cyklus projektu*).

Řeší dvě vady, které mají týž původ: **běh skončí a není vidět, co dál**, a **běh se vleče do kontextu, ve kterém už nemá běžet**. Obojí stojí na jednom prahu, proto to drží jeden soubor, ne dva.

- [Blok Kudy dál](#blok-kudy-dál)
- [Řetěz, který nepatří do téhle session](#řetěz-který-nepatří-do-téhle-session)
- [Prompt pro novou session](#prompt-pro-novou-session)
- [Práh kontextu](#práh-kontextu)
- [Přerušení dlouhého průchodu](#přerušení-dlouhého-průchodu)

## Co do tohoto souboru nepatří

Vyhrává první kritérium, které sedí:

1. Je to rozhraní kroku cyklu – co krok dělá, co po něm platí, který soused stojí kde? → `~/.claude/standards/lifecycle.md`
2. Rozhoduje to o **jednom nálezu** – kdo o něm rozhoduje, jak se předkládá, jaké má volby? → `~/.claude/skills/findings.md`
3. Platí to pro práci obecně, ne jen pro konec běhu? → `~/.claude/standards/rules.md`
4. Nic z toho → sem

------

## Blok Kudy dál

**Každý běh skončí blokem `**Kudy dál**` a ten je úplně poslední věc v odpovědi** – stojí **za** závěrečným verdiktem. Verdikt tvrdí, jestli je věc hotová; tenhle blok říká, co se s tím dělá. Jsou to dvě různé věci a slévat je do jedné věty znamená, že navigace zůstane u jednoduchých případů a u složitých se vypustí.

**Tvar:** popisek `**Kudy dál**`, pod ním odrážky, **jedna cesta jedna odrážka na samostatném řádku**. Úsečně, bez odůvodňujících odstavců.

```
**Kudy dál**

- <nejpravděpodobnější a nejpotřebnější další krok>
- <volitelně před tím: krok, který smí předcházet, ale nezbytný není>
- <další rovnocenná cesta, existuje-li>
```

**Pravidla, podle kterých se ten seznam skládá:**

- **První odrážka je ta jedna nejpotřebnější cesta**, ne výčet. Vede-li dál jediný rozumný krok, ať je v bloku jediná odrážka.
- **Rovnocenné možnosti vypiš všechny**, každou vlastní odrážkou. Nevybírej za uživatele tam, kde se vybrat nedá.
- **Volitelný předkrok stojí pod tím nezbytným**, ne nad ním, a je označený jako volitelný. Typicky `/oponent` nad rozsáhlým dokumentem: smí předcházet, ale nezbytný není, a kdyby stál první, vypadá jako povinnost.
- **Odrážka smí nést pod sebou prompt k vložení do nové session** – viz *Prompt pro novou session* níž.
- **Blok nikdy není prázdný.** Nevede-li dál nic, řekne se to i s důvodem – „tady osa cyklu v tomhle projektu končí, protože se nenasazuje“ je platná odrážka, mlčení ne.
- **Neptej se na to přes `AskUserQuestion`.** Je to doporučení, ne rozhodnutí, které by běh potřeboval, aby mohl skončit – a otázka na konci hotového běhu nutí uživatele kliknout, i když chtěl jen vidět, že je hotovo. Kde otázka na konci dnes je, zruší se.

------

## Řetěz, který nepatří do téhle session

**Odrážka, jejíž krok nemá běžet v téhle session, nesmí být jen jméno skillu.** Vypíše se celý řetěz včetně ukončení session, jinak si ho uživatel spustí tady – a přesně to je chyba, kterou to má odchytit.

**Každý odchod ze session vede přes jeden ze dvou uzavíracích skillů a uživatel volí jen mezi nimi.** Odchodem je `/clear`, `/compact`, nová session i zavření okna; odrážka, která kterýkoliv z nich jmenuje, jmenuje uzavírací skill před ním. Volí se podle stavu práce:

- **`/end`** – větev pokračuje, nebo se pracuje bez větví; končí-li session uprostřed rozdělané práce, uloží ji sám k navázání přes `/next`
- **`/merge`** – větev je hotová; úklid session pouští sám na začátku, takže do hlavní větve jde i to, co úklid zapsal

**Úklid session (`/end`) tedy proběhne v obou a před `/merge` se nepíše** – řetěz, který si má uživatel pamatovat, by se mu rozpadl přesně na konci session, kdy už myslí jinde. **Nepodmiňuj uzavírací skill tím, jestli „zbylo něco nezapsaného“** – právě to zjišťuje až `/end` a skill, který se na to ptá sám sebe, odpoví „ne“ a session zahodí i s tím, co nezapsal. **Mezi uzavíracím skillem a odchodem nesmí stát jiná práce**, jinak ji zase nikdo nezapíše.

Úplný výčet řetězů – jiná pořadí nedávají smysl. **Bez větví `/merge` odpadá**: pracuje se rovnou v hlavní větvi a do ní práci dostane commit a push, které dělá `/end` sám. Řádky, které se liší jen mergem, tam proto splývají:

| Situace | S větví | Bez větví |
|---|---|---|
| další krok patří do téhle session | `/X` | `/X` |
| další krok v nové session, práce na věci pokračuje | `/end` → `/clear` → `/X` | `/end` → `/clear` → `/X` |
| věc je hotová a dál se nic nedělá | `/merge` | `/end` |
| věc je hotová a další krok běží nad hlavní větví | `/merge` → `/clear` → `/X` | `/end` → `/clear` → `/X` |
| ještě musí v nové session proběhnout kontrola | `/end` → `/clear` → `/X`, merge až v té session | `/end` → `/clear` → `/X` |
| přerušený průchod frontou | `/end` → `/clear` → `/next` | `/end` → `/clear` → `/next` |
| rozdělaná úvaha, která se zapsat nedá | `/end` → `/compact` | `/end` → `/compact` |
| konec práce | `/end` → zavřít okno; je-li větev hotová, `/merge` místo něj | `/end` → zavřít okno |

**Který sloupec platí, rozhoduje ověřitelný stav, ne dojem:** stojí-li session na jiné než hlavní větvi (`git branch --show-current`), platí *S větví*. Odrážka ve skillu, která jmenuje `/merge`, ho proto vždy podmiňuje tím, že práce na větvi stojí.

```
- `/end`, pak `/clear`, a `/consistency` až v nové session – kontext je na <N>k
- `/merge` – větev je hotová
- `/merge`, pak `/clear`, a `/next` až v nové session v `<container>/main` – větev je hotová
```

**Kdy krok do téhle session nepatří** – stačí jedno:

| Důvod | Proč |
|---|---|
| **Kontext je nad prahem** | viz *Práh kontextu* níž |
| **Je to posudek toho, co tahle session právě vyrobila** | session, která návrh obhajovala, je na něj zaujatá a nález odmítne snáz (`~/.claude/standards/rules.md`, *Dlouhá session je dražší než dvě krátké*). Tenhle důvod platí vždy, nezávisle na běhu – `/oponent` nad dokumentem, který krok osy právě napsal, nebo `/review` za `/implement` –, takže ho skill píše do své odrážky rovnou celým řetězem |
| **Krok potřebuje čerstvý start** | ověří se až v nové session, protože instrukce, registr agentů nebo nastavení se načítají jen při startu – `/context` po `/slim` |

**Že krok nestaví na ničem, co se tu rozmyslelo, důvod není.** Pod prahem se pouští tady: `/clear` a nová session uživatele zdrží a nic nezachrání, kontext na ně ještě nedošel.

**Řekni, kde ta práce leží.** `/clear` vyprázdní konverzaci v běžící session, ale **neukončí ji** – pracovní adresář zůstane ten samý, takže po něm nikam přecházet netřeba a odrážka to nemá komplikovat. Co odrážka **má** nést, je jméno adresáře, kde práce leží, stojí-li projekt ve worktree layoutu (`~/.claude/standards/worktree.md`): jeden pracovní adresář na větev znamená, že v jiném okně je session jinde, a `cd` do správného worktree je pak jediná věc, kterou nová session nemá odkud zjistit. **Po `/merge` je to `<container>/main`**, protože merge pracovní adresář větve smaže a práce nad sloučeným stavem leží v hlavní větvi.

```
- `/end`, pak `/clear`, a `/consistency` až v nové session – zůstáváš v `<cesta k worktree>`, clear adresář nemění
```

**Neprodlužuj to, když krok patří sem.** Řetěz `/end → /clear → nová session` u kroku, kterému nebrání žádný důvod z tabulky, je zbytečná režie: start session stojí načtení `CLAUDE.md` a všech jeho importů a uživatele zdrží. Odrážka pak je jen jméno skillu s argumentem – `/learn <přepis>`, ne „nejlépe v nové session“. Kontrolní krok nad malou změnou v čerstvé session se pouští tady.

------

## Prompt pro novou session

Prompt stojí v bloku *Kudy dál* v odrážce, která má **vždycky tohle znění** – po přerušení i u pokračování, v `/end` i v `/merge` –, a sám je na samostatném řádku pod ní:

```
**Kudy dál**

- `/clear` a v nové session `/next` nebo prompt:

  `<prompt: celý v tomhle jednom páru zpětných apostrofů, uvnitř žádné další – cesty holé, nadpisy v českých uvozovkách>`
```

Vypisuj to jako **Markdown, ne jako blok kódu**, a prompt nikdy jako citace (`>`).

**Šablona stojí doslova i v `/end` a `/merge`**, u jejich bloku *Kudy dál*: závěr se píše podle toho, co má skill před očima, a odkaz sem si při psaní závěru nikdo neotevřel. Shodu všech tří kopií hlídá `tests/test_skills.py`, takže se mění jen naráz. Uživatel si prompt před `/clear` zkopíruje a po něm vloží místo `/next`, a ušetří si tak nabídku. Vypisuje ho uzavírací skill – `/end`, respektive `/merge` –, protože jen on stojí těsně před `/clear`.

- **Odrážka patří jen do `/end` a `/merge`.** Nechybí v ní uzavírací skill, protože ten už v tu chvíli doběhl. Jiný skill, jehož další krok do téhle session nepatří (*Řetěz, který nepatří do téhle session* výš), ji nepřebírá. Píše řetěz `` `/end`, pak `/clear`, a `/X` až v nové session `` a prompt nechá na `/end`, který ho vypíše sám.
- **Znění odrážky se nemění.** Žádné „vlož tenhle prompt“, „`/clear`: …“ ani jiné obměny – uživatel má odrážku poznat na první pohled, a volné znění se pokaždé poskládá jinak a jindy nedává smysl. Nic dalšího za dvojtečku ani pod prompt nepatří; co by odrážka jinak nesla (kde práce leží), nese sám prompt.
- **Prompt stojí na vlastním řádku jako jeden kód v řádku** – celý mezi jedním párem zpětných apostrofů, odsazený o dvě mezery, aby byl druhým odstavcem téže odrážky. Terminál ho tak vykreslí celý jednou barvou a odliší od textu kolem. **Jiný tvar není:** ne uprostřed věty ani jen v uvozovkách, kde splývá s odrážkou; **ne jako citace** (`>`), kterou terminál vykreslí se svislou čarou a kurzívou, a ta se zkopíruje s promptem; ne jako blok kódu, který terminál vykreslí jinak než kód v řádku.
- **Uvnitř promptu nejsou zpětné apostrofy – ani u cest, sekcí a příkazů, které by jinde dostaly.** Ukončily by kód v řádku uprostřed a rozpadl by se na kusy různé barvy; právě tahle chyba svádí k únikové citaci. Cesty, příkazy a jména souborů se v promptu píšou holé (docs/todo.md, git status), nadpisy sekcí a jména položek v českých uvozovkách („Celý repozitář“) – bez `##`.
- **Kdy:** vždycky po zápisu přerušeného běhu – za každý blok, který tahle session zapsala, jeden. Mimo přerušení jen tehdy, když z práce session vede do nové session **jediná** konkrétní práce: další kolo, zbytek rozdělené změny, kontrolní krok nad tím, co session vyrobila, úkol, který session založila jako svůj další krok. Jsou-li cesty rovnocenné, nebo nevede-li dál nic, prompt nevzniká – vybírat má uživatel, a na to je `/next`.
- **Stojí jen na souborech.** Nová session konverzaci nemá, takže prompt neopisuje kontext ani neříká „jak jsme se domluvili“ – jmenuje práci a odkáže na místo, kde je zapsaná. **Potřebuje-li kontext, který v souborech není, je to nezapsaná povinnost:** zapiš ji, typicky jako úkol do `todo.md`, a prompt odkaž na ni – proto ho uzavírací skill sestaví dřív, než commitne, ne až při psaní závěru.
- **U přerušení** jmenuje nadpis bloku a soubor, kde leží, a řekne, ať se blok přečte celý, nejdřív se udělá, co podle něj musí předcházet, a pokračuje se podle *Jak pokračovat* – i s jeho první akcí, ať uživatel vidí, co se spustí: `Naváž na přerušenou práci „/review branch – přerušeno 2026-11-24“ v sekci „Přerušený běh“ v docs/todo.md: přečti blok celý, udělej nejdřív, co podle něj musí předcházet, a pokračuj podle jeho „Jak pokračovat“ – začíná se položkou Volba objednatele po zrušení akce.` Postup tím kopíruje navázání v `/next`, včetně toho, že blok smaže jen práce, která frontu dojde.
- **U pokračování** je to skill s přesným argumentem, nebo úkol jménem položky v `todo.md` – třeba `Pusť se do úkolu „Import faktur přes nové API“ v docs/todo.md – jeho první polovinu, export, dodělala předchozí session.`
- **Krátký:** jedna až dvě věty, cesty relativně k pracovnímu adresáři session, protože `/clear` ho nemění. **Leží-li práce jinde** – po mergi ve worktree layoutu v `<container>/main`, protože merge adresář větve smaže –, začíná prompt tou cestou („V ~/Projects/eventoid/main: …“) a ostatní cesty se počítají od ní.

------

## Práh kontextu

Rozhoduje **absolutní velikost kontextu**, ne to, kolik z něj sežral start projektu – na cenu i na to, jak spolehlivě model vidí pravidla z první poloviny okna, se velký startovní kontext nezohledňuje. V projektu, který startuje na 200k, má proto session prostě kratší život.

| Session | Co s tím |
|---|---|
| **do 300k a do 150 volání** | komfortní pásmo, neřeší se nic |
| **nad 300k** nebo **nad 150 volání** | **nabídni přerušení** – dlouhý průchod nedokončuj, nové velké téma neotevírej; průchod frontou přerušuje `/end` v režimu `break` (*Přerušení dlouhého průchodu* níž) |
| **nad 400k** | přerušení už **nenabízej, doporuč ho rovnou** i s řetězem – u průchodu frontou začíná `/end` v režimu `break` (*Přerušení dlouhého průchodu* níž); pokračování tady je volba uživatele, ne výchozí stav |

Volání se počítají jen v hlavní session, ne v subagentech, a obojí se měří od poslední kompaktace.

**Překročení prahu ti ohlásí hook `~/.claude/hooks/handoff.py`** – při odeslání zprávy uživatelem vloží do kontextu naměřený údaj, a to u každého prahu jednou. Na jeho hlášku nabídni, respektive doporuč, přerušení hned v té odpovědi, i mimo skill. **Bez hlášky velikost nehádej:** běží-li dlouhý průchod uvnitř jedné odpovědi, kde hook nemá kdy změřit, opři rozhodnutí o délku běhu – panel specialistů s ověřováním a průchod přes dvacet nálezů se do 300k nevejde – a řekni, že je to odhad z rozsahu, ne měřený údaj (`~/.claude/standards/rules.md`, *Hodnotu ani výpočet nepiš z hlavy*).

**`/compact` nedoporučuj jako první volbu.** Rozhoduje v něm model, co si zapamatuje, a zahodí právě to, co nikdo nezapsal do souboru. Správná cesta je `/end` → `/clear`, protože po úklidu je pravda v souborech a nová session si ji načte celou. `/compact` zbývá na případ, kdy je rozdělaná jedna úvaha, která se zapsat nedá.

------

## Přerušení dlouhého průchodu

Platí pro každý běh, který **prochází frontu jedna položka po druhé** – nálezy `/review`, `/consistency`, `/attack`, `/oponent`, `/consolidate`, poznatky `/evaluate`, frontu rozhodnutí `/end`, úkoly `/implement`, sporné nálezy `/audit`.

Dva skilly s vlastní frontou tu vědomě **nejsou** – ten, který rozpouští nový zdroj do znalostní báze, a ten, který vytahuje scénáře ze starých konverzací. Jejich fronta bývá krátká a pravidlo, které se nikdy neuplatní, je jen text k údržbě.

**`/autopilot` tu taky není, ale z jiného důvodu:** jeho fronta žije v `todo.md` a běh končí na hranici úkolu, takže zapisovat není co. Přerušení nenabízí – uživatel u něj není – a na prahu doporučení skončí sám řetězem `/end` → `/clear` → `/autopilot`. Práh si měří vlastním skriptem, protože hook výš se v autonomním běhu neozve.

**Nabídni přerušení, jakmile kontext překročí práh a ve frontě zbývají aspoň dvě položky.** Ne po každé položce – **jednou za práh**, jinak se z připomínky stane šum a přestane se čítat.

Jednou odrážkou, ne otázkou přes `AskUserQuestion`: kolik položek zbývá, kde kontext je, a že zbytek se uloží celý. Souhlas je uživatelův.

**U průchodu po kolech** (`~/.claude/skills/findings.md`, *Průchod jde po kolech*) **se přerušení nabízí jen při ptaní**, nejpozději na hranici kol před první otázkou dalšího kola. **Zapracování se kvůli kontextu nepřerušuje nikdy:** uživatel u něj není, takže nabídka by ho jen zastavila do jeho návratu, a automatickou kompaktaci kryje zápis `## Rozhodnuto k zapracování` i commit za každou položku.

### Kdo zápis dělá

**Řekne-li uživatel ano, pusť [`/end`](end/SKILL.md) nástrojem `Skill` v režimu `break`** – zbytek fronty uloží do `## Přerušený běh`, uklidí session a běh tím končí. Co se zapisuje, kam, jak se zápis ověří a čím odpověď skončí, drží on (`~/.claude/skills/end/break.md`) – tady zůstává jen to, **kdy** se přerušení nabízí. Přerušený skill pak vlastní závěr nevydává: hotový není a závěr `/end` ho nahrazuje.
