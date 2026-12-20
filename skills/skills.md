# Jak se píše skill

Norma tvaru vlastních skillů v `~/.claude/skills/`. Definuje, **co je skill a jak vypadá**; postup, kterým se zakládá, reviduje a ruší, drží `/skill`. Je to týž vztah jako mezi `~/.claude/standards/structure.md` a `/project` – standard říká, jak to má vypadat, nástroj je jen instalátor.

Platí pro skilly v tomhle repozitáři. Cizí skilly z pluginů se podle ní neposuzují; ty se **používají**, ne udržují.

## Co do tohoto souboru nepatří

Vyhrává první kritérium, které sedí:

1. Je to rozhraní kroku životního cyklu – co krok dělá, co po něm platí, proč stojí v tom pořadí, co u něj rozhoduje o přeskočení? → `~/.claude/standards/lifecycle.md`. **Obecné pravidlo o přeskakování tam nepatří**, to drží `~/.claude/standards/rules.md`, protože platí i mimo cyklus
2. Platí to pro práci obecně, ne jen pro skilly? → `~/.claude/standards/rules.md`
3. Je to postup zakládání, revize nebo rušení skillu? → `/skill`
4. Je to začátek běhu, který sdílí víc skillů? → `~/.claude/skills/preflight.md`
5. Týká se to jednoho konkrétního skillu? → do jeho `SKILL.md`
6. Nic z toho → sem

------

## 1. Kdy vzniká skill – a kdy ne

**Skill je proces, který se opakuje a vyžaduje úsudek.** To druhé je důležitější než první.

Než skill založíš, projdi čtyři možnosti v tomhle pořadí. Vyhrává první, která sedí:

| Kdyby platilo | Nepatří to do skillu, ale sem |
|---|---|
| Chytne to typecheck, linter, test nebo hook | **do té kontroly.** `~/.claude/standards/delegation.md`, *Model a effort podle úkolu*, pravidlo nula: nejlevnější práce je ta, kterou neudělá model. Mechanické omezení zapsané do skillu se dodržuje hůř a stojí tokeny při každém běhu. |
| Platí to pro každou práci, ne jen pro tenhle postup | **`~/.claude/standards/rules.md`.** |
| Je to znalost oboru – jak se dělá web, text, měření, kód | **doména v `~/Context/`.** Skill ji smí načítat, ne obsahovat. |
| Platí to jen v jednom repozitáři | **jeho `CLAUDE.md`.** |

Teprve co nezbylo, je skill.

**Nezakládej skill na jednorázovou věc.** Postup provedený jednou je práce, ne proces. Skill má cenu, až když ho pustíš potřetí – do té doby je to dokumentace něčeho, co se možná nebude opakovat.

**Nezakládej skill jen proto, že je postup dlouhý.** Délka je důvod pro sepsání, ne pro skill. Rozdíl je v tom, jestli se **rozhoduje** – když má postup jedinou správnou cestu bez odboček, patří do skriptu.

## 2. Skládej, nepiš znovu

**Než napíšeš krok, zjisti, jestli ho něco neumí.** Prohledej vestavěné skilly Claude Code, nainstalované pluginy, vlastní skilly, hooky a deterministické nástroje. Píše se jen to, co nezbude.

Skill má tři vrstvy a jen jedna je závazná:

| Vrstva | Co to je | Kdy se smí změnit |
|---|---|---|
| **Rozhraní** | jak se skill volá, co musí být na výstupu, co po něm platí | nikdy tiše |
| **Vlastní obsah** | norma, napojení na okolí, to, co neumí nikdo jiný | s rozvahou |
| **Vnitřek** | delegace ven, nebo vlastní skripty | kdykoliv, bez ohlášení |

**Vnitřek se přiznává** v sekci *Jak je to postavené uvnitř* a výslovně se v ní označí za implementační detail. Bez toho si na něj někdo zvykne jako na rozhraní a příští výměna nástroje se stane rozbitím kontraktu.

**Delegace se zadává kontraktem výstupu, ne seznamem kroků.** „Potřebuju `docs/plan.md`, kde má každý úkol ověřitelné kritérium“ přežije upgrade cizího nástroje; „udělej svůj krok 3 a pak krok 5“ ne.

**Co patří normě, se cizímu nástroji nesvěřuje.** Tvar, umístění výstupu, jazyk a pojmenování mu předej výslovně – každý nástroj má vlastní výchozí volbu a prosadí ji, když mlčíš.

**Nedeleguj jádro.** Test: *zbylo by po odečtení všech delegací něco, co je tvoje?* Když ne, není to skill, ale alias – a ten se má napsat jako alias.

**Kdy obalovat nemá cenu:** když cizí nástroj pokrývá menšinu potřeby a většina práce je jeho nastavování a přemlouvání. Pak je vlastní implementace levnější a hlavně čitelnější.

## 3. Hlavička

```yaml
---
name: <name>           # shodné s názvem adresáře, malá písmena a pomlčky
description: …         # kdy se použije i co dělá, třetí osoba, do 1024 znaků
argument-hint: [<mode>] # jen má-li skill režimy
allowed-tools: [...]   # minimální sada, kterou skill opravdu potřebuje
---
```

**`description` rozhoduje, jestli se skill vůbec vyvolá.** Je to jediná část, kterou má model v kontextu pořád – tělo se načte až potom. Píše se tedy pro rozhodování, ne pro popis.

- Začni tvarem `Skill se použije, když uživatel zadá "/jméno", nebo chce …`. Doslovný spouštěč i popis situace: uživatel skill vyvolá obojím způsobem.
- **Třetí osoba.** Ne „umím ti…“, ne „můžeš tímhle…“.
- **Řekni i to, co skill nedělá**, liší-li se od podobného skillu. `/attack` to má takhle: *„Na rozdíl od `/review`, který kód čte, tenhle skill ho spouští.“* Bez toho si model vybere špatný ze dvou blízkých.
- **Vejdi se do 1024 znaků.** Delší popis se nemusí přenést celý.

**Režimy se jmenují anglicky, jedním slovem, malými písmeny** – a **lícují napříč skilly**: co dělá totéž, jmenuje se stejně. Ustálená sada je `create`, `update`, `delete`; k ní podle potřeby další jednoslovné (`extract`, `full`). **Má-li skill jediné chování, žádný režim nemá a nepojmenovává se** – vymýšlet jméno pro to, co se stane vždycky, je zbytečné. **Jakmile má režimy dva a víc, musí být pojmenované všechny včetně výchozího** a u výchozího se to řekne. Hint, ve kterém stojí jen ten nevýchozí (`[full]`), tvrdí, že skill umí jednu věc – a to, co dělá bez argumentu, pak nejde napsat explicitně.

**Proč anglicky:** je to jméno akce, ne řeč o ní. České „revize“ se skloňuje, píše se s diakritikou a v `argument-hint` vypadá jako věta; `update` je token. Česká podstatná jména v běžném textu („výsledek revize“) zůstávají česky – rozdíl je mezi **jménem režimu** a mluvením o něm.

**Proč lícovat:** dva skilly, které dělají tutéž věc pod jiným jménem, nutí uživatele pamatovat si, který má který. Platí to i pro režimy, které se **rozpoznávají samy** a nepředávají se argumentem – uživatel je vidí ve výpisu a pojmenovává je v řeči stejně.

**Argumenty za režimem jsou naopak česky** (`[klient] [období]`) – píše je uživatel a čte je jako popis; pravidlo drží `~/.claude/standards/rules.md`, *Jazyk*.

**`argument-hint` musí sedět s tělem.** Režim popsaný v těle a chybějící v hintu uživatel nikdy neuvidí; hint bez opory v těle slibuje funkci, která neexistuje.

**`allowed-tools` drž na minimu** a u MCP **vyjmenuj konkrétní nástroje, ne `mcp__server__*`**. Zástupný znak funguje, ale skill pak dostane celý server včetně nástrojů, které přibudou později a nikdo je neposuzoval.

Cenou za to je křehkost – překlep nebo přejmenovaný nástroj se neprojeví při načtení skillu, ale až uprostřed běhu, kdy si skill sáhne po něčem, co nedostal. **Proto k výčtu patří test**, který jména porovná s tím, co plugin na disku opravdu nabízí; bez něj je to výčet, který nikdo neměří. Hlídá to `tests/test_skills.py`.

## 4. Povinné sekce a jejich pořadí

**Tahle sekce mluví o `SKILL.md`.** Vedle něj má každý skill povinně ještě `README.md` – text pro člověka zvenčí s vlastní strukturou; tu drží *README skillu* níž.

```
# Název

## Co skill dělá
## Co skill nedělá
## Jak je to postavené uvnitř      ← deleguje-li ven nebo má vlastní skripty
## <předběžné podmínky>            ← nepovinné, viz níž
## Fáze 0 – Příprava
## Fáze 1..N – …
## Časté chyby                     ← nepovinná
## Fáze N – Závěr
```

**Tohle pořadí platí pro hlavní průběh.** Má-li skill **přílohové sekce** – samostatné režimy, katalog hledisek nebo vektorů –, stojí **za** závěrečnou fází: nejsou její součástí a čtenář se k nim dostane jen tehdy, když je potřebuje. `## Časté chyby` je pak úplně poslední, aby stála za vším, k čemu se vztahuje:

```
## Fáze N – Závěr        ← konec hlavního průběhu
## Režim <jméno>         ← příloha
## Časté chyby           ← naposled
```

U lineárního skillu bez příloh se nic nemění a `## Časté chyby` zůstávají před závěrem.

**`## Co skill dělá`** – co to je a jaké má režimy. 3 až 10 řádků. Ne převyprávěný postup; ten je níž.

**`## Co skill nedělá`** – vymezení proti **jmenovaným** sousedům, ne obecná negace. „Nepíše kód“ je bezcenné; *„Neaudituje projekt. Na vnitřní konzistenci je `/consistency`.“* je vymezení. U skillu, který stojí v *Životním cyklu projektu* (`~/.claude/standards/rules.md`), je tahle sekce povinná a musí jmenovat sousedy z obou stran – bez ní se práce buď zdvojí, nebo neudělá vůbec. **U kontrolního kroku to neplatí** – stojí ve víc mezerách naráz, takže „soused z obou stran“ u něj není definovaný; místo něj jmenuje, **čí práci nepřebírá**, bez tvrzení o pořadí.

**`## Jak je to postavené uvnitř`** – deleguje-li skill na cizí nástroj, **nebo nese-li vlastní spustitelný vnitřek** (skripty ve svém adresáři). Řekne, co volá nebo pouští, **a výslovně že je to implementační detail, ne rozhraní**, plus co je naopak závazné a nesmí se změnit tiše. Důvod je v obou případech týž: co se nepřizná jako vyměnitelné, na to si někdo zvykne jako na rozhraní. Viz *Skládej, nepiš znovu*.

**`## <předběžné podmínky>`** – nepovinný blok jedné nebo víc sekcí mezi *Jak je to postavené uvnitř* a *Fází 0*. Patří sem **to, co platí pro celý běh a musí být přečtené dřív, než první fáze začne**: rozsah, na kterém skill pracuje (`## Rozsah`), hranice, které nesmí překročit (`## Hranice`), zásady platné napříč fázemi (`## Zásady pro celý průběh`), podmínky spuštění (`## Kdy se pouští a kdy se přeskakuje`). Jméno sekce je na skillu; závazné je jen umístění.

**Kritérium, kdy sem sekce smí:** vztahuje se k **víc než jedné fázi**. Co platí pro jedinou fázi, patří do ní – sekce před fázemi ji jinak odtrhne od místa, kde se používá, a čtenář ji tam nenajde. Nespleť si to s **přílohou**: ta stojí za závěrem, protože se čte jen někdy; tenhle blok se čte vždycky a proto stojí před fázemi.

**`## Fáze 0 – Příprava`** – odkaz na `~/.claude/skills/preflight.md` a **jen to, co má tenhle skill vlastního**: odchylky od bodů přípravy a co dalšího si musí načíst, co ověřit, na co se zeptat. Nikdy sem neopisuj obsah odtamtud a nic z Fáze 0 nepiš zpátky do `preflight.md`. **Skill, který nad projektem neběží** – pouští se odkudkoliv a nepracuje nad kódem projektu –, body 1 až 3 vynechá, **řekne to ve Fázi 0 výslovně**, ať je poznat, že se na ně nezapomnělo, a nahradí je vlastními předpoklady: co si musí načíst, aby měl podle čeho jednat, a co musí být dostupné, aby běh nespadl v půlce. **Zapisuje-li přesto do repozitáře** (deník v `~/Context/`), řekne, jestli svůj zápis commituje, nebo nechá v pracovním stromu – jinak ho posbírá autocommit cizí session spolu s něčím nesouvisejícím.

**`## Fáze 1..N`** – vlastní postup.

**`## Časté chyby`** – nepovinná, ale zakládej ji, jakmile má skill za sebou první ostré běhy. Patří sem to, co se v praxi pokazilo, ne co by se pokazit mohlo. Zdroj je `docs/decisions.md` a poučení z běhů; bez téhle sekce se do skillu nikdy nevrátí.

**`## Fáze N – Závěr`** – **poslední** fáze skillu; nese šablonu výstupu a **závěrečný verdikt**. Jméno po pomlčce **závazné není** – `Úklid a shrnutí`, `Uzavření` i `Předání` jsou v pořádku, závěr se pozná podle toho, že je poslední. Naopak **`Fáze 0` je závazná číslem**: příprava je vždycky nultý, ať se jmenuje jakkoliv (`/oponent` má „Fáze 0 – Co se oponuje“, `/project` „Krok 0 – Zjisti režim a stav“):

**Verdikt má dvě předepsaná znění a skill si mezi nimi jen vybírá; vlastní si neformuluje.** Jméno „verdikt“ svádí k tomu, že jde o volné shrnutí – nejde: skill je **uvádí doslovně**, aby se z nich za běhu nestala parafráze. Jejich znění si ale volí sám – **doslovná napříč skilly být nemůžou**, protože čeština žádá shodu s rodem toho, co je hotové (*„Plán hotový není“* × *„Hotové to není“*). Závazný je tedy vzorec:

1. **První** říká, že věc je hotová a ověřená, a čím se dá pokračovat.
2. **Druhá** říká, že hotová není, a **jmenuje konkrétně, co tomu brání** – ne „ještě zbývá pár věcí“.
3. **Mezi nimi nic není.** Žádná třetí varianta, žádné smířlivé „v zásadě hotovo“.

```
Zakonči jednou z těchto vět, nikdy ničím vágním mezi tím:

- `<Věc> je hotová a ověřená, můžeš …`
- `<Věc> hotová není – brání tomu: <konkrétní seznam>.`
```

Skill s vlastním koncem pro některý režim (rušení, zamítnutí) smí mít druhou dvojici, ale musí splňovat týž vzorec.

**Hotové znění smí mít obměny podle místa, kde skill běží** – `/end` má jiné ve worktree větvi a jiné, když merge něco brání. Podmínka je, že všechny obměny tvrdí totéž (věc je hotová a ověřená) a liší se jen tím, co z toho plyne a čím pokračovat; o tom, která platí, rozhoduje ověřitelný stav, ne dojem. **Obměna, která hotovost zpochybňuje, není obměna, ale zakázaná třetí varianta** – „zapsané, ale něco je rozbité“ tedy patří do nehotového znění, pokud to rozbité brání tomu, co věc slibuje.

Ten verdikt je celá bezpečnostní pojistka skillu: nutí odlišit „udělal jsem kroky“ od „výsledek platí“. Bez nich končí každý běh smířlivým odstavcem, ze kterého nejde poznat, jestli se dá pokračovat.

**Za verdiktem stojí blok `**Kudy dál**` a je to úplně poslední věc v odpovědi.** Tvar, pravidla skládání odrážek a to, kdy odrážka musí vypsat celý řetěz včetně ukončení session, drží `~/.claude/skills/handoff.md` – **odkaž se na něj, neopisuj ho.** U skillu ze *Životního cyklu projektu* (`~/.claude/standards/rules.md`) je ten blok povinný; skill mimo cyklus ho mít nemusí, ale vede-li od něj cesta dál, platí týž tvar.

**Proč je až za verdiktem, a ne v něm:** verdikt tvrdí, jestli je věc hotová, tenhle blok říká, co se s tím dělá.

**Pouští-li skill dlouhý průchod frontou** – nálezy, poznatky, úkoly –, nese navíc pravidlo o jeho přerušení při nabytém kontextu; drží ho týž soubor, kapitola *Přerušení dlouhého průchodu*, a odkazuje se na něj z té fáze, která frontou prochází. Zápis zbytku fronty dělá `/end` v režimu `break`, na který se z nabídky přerušení předává.

## 5. Číslování a názvosloví

**„Fáze“ je norma.** Číslují se od nuly (`Fáze 0 – Příprava`) a čísla se nemění bezdůvodně – odkazuje se na ně napříč skilly.

**Číslují se plochou vzestupnou řadou, bez písmen.** `0, 1, 2, 3…`, ne `1, 1b, 2`. Čtenář bere číslování jako tvrzení o vztazích, takže `1b`, které o vztahu k `1` nic neříká, lže.

**Písmenná podfáze je v souladu jen tam, kde sdružuje tematicky příbuzné podkroky téhož kroku.** Kritérium je ostré: písmena jen tehdy, když by jinak jeden krok musel vyrábět **dva samostatné výstupy**. **Doložený případ dnes v repozitáři žádný není** a pravidlo zůstává jako kritérium pro případ, který nastane; **nezdůvodňuj ho příkladem, který si čtenář nemá kde ověřit**.

Není to výjimka, ale splněné kritérium: co mu vyhoví, revize nesahá; co mu nevyhoví, je nedodělek a **opraví se**.

**„Krok“ jen u průvodce nastavením.** Rozhoduje, **čí odpovědi tvoří výsledek**: u `/project` je výsledkem to, co uživatel naodpovídal, takže postup je sled otázek a jmenuje se „krok“. Skilly, které něco samy najdou nebo vyrobí a ptají se až na nálezy – `/review`, `/consistency`, `/invoicing` –, mají „fázi“, i když se ptají stejně často.

Skill, který volí „krok“, to musí ve svých zásadách zdůvodnit tímhle kritériem.

**Neodkazuj se na číslo fáze cizího skillu.** Cizí fáze se přečíslují a odkaz tiše ukáže jinam. **Na jméno sekce odkazovat lze** – to se mění zřídka a při změně je to vidět; rozhoduje křehkost odkazu, ne to, že vede jinam.

**Potřebují-li tentýž obsah dva skilly, nepatří ani do jednoho.** Patří do sdíleného souboru přímo v `skills/` – tak vznikly `preflight.md` (začátek běhu), `scope.md` (rozsah změn na větvi), `session.md` (čtení nahrané konverzace), `severity.md` (škála závažnosti nálezu), `findings.md` (kdo o nálezu rozhoduje) a `panel.md` (panel agentů bez kontextu a ověření jeho nálezů). Odkaz do přílohy souseda je horší než odkaz na jeho sekci: tváří se jako detail, ale ve skutečnosti si dva skilly sdílejí obsah, o kterém ani jeden neví, že ho sdílí.

**Jeden termín pro jednu věc** (`~/.claude/standards/rules.md`, *Jeden termín pro jednu věc*). Ve skillech to platí navíc **napříč nimi**, ne jen uvnitř jednoho: skilly se čtou jeden po druhém v jednom životním cyklu a rozdílné pojmenování téhož kroku vypadá jako rozdílný krok.

## 6. Délka a progresivní odhalení

| Mez | Co dělat |
|---|---|
| do 300 řádků | v pořádku |
| 300–500 řádků | zvaž rozdělení, řekni to při revizi |
| nad 500 řádků | **rozděl** |

Tělo `SKILL.md` se načte celé, jakmile se skill vyvolá – včetně větví, které v tom běhu neplatí. Kontext, který tím spotřebuješ, chybí na vlastní práci.

**Co se vytahuje do vedlejších souborů:** zadání pro agenty, katalogy hledisek a vektorů, dlouhé referenční tabulky, šablony výstupů, skripty.

**Vedlejší soubory leží jednu úroveň hluboko** od `SKILL.md`, v jeho adresáři, a odkazuje se na ně **přímo z něj**. Odkaz na odkaz se čte jen zčásti – model si soubor namátkou prohlédne, místo aby ho přečetl celý, a vezme si z něj polovinu.

**Vedlejší soubor se nejmenuje jako instrukce jiného AI nástroje** – `AGENTS.md`, `GEMINI.md`, `copilot-instructions.md`, `.cursorrules` a obdoby, bez ohledu na velikost písmen. Codex, Cursor a další je čtou i ve vnořeném adresáři jako svoje pokyny a na souborovém systému bez rozlišení velikosti písmen najdou i `agents.md`; zadání pro subagenty proto leží v `briefs.md`. Hlídá to test.

**Soubor nad 100 řádků začíná obsahem**, ať je z náhledu vidět celý rozsah.

## 7. Jak se píše text uvnitř

**Nepiš, co model už ví.** Vysvětlovat, co je PDF, git nebo HTTP, je zbytečné. Ptej se u každého odstavce: *nese to informaci, kterou nemá?*

**Jedna doporučená cesta, ne výčet možností.** „Použij X; u zvláštního případu Y“ je návod. „Můžeš X, nebo Y, nebo Z“ je odklad rozhodnutí na horší chvíli.

**Ke každému pravidlu „proč“.** Bez důvodu se pravidlo při prvním konfliktu obejde, protože nikdo neví, co se tím ztratí. `~/.claude/standards/rules.md`, *K pravidlům ukládej i „proč“* – totéž platí uvnitř skillu.

**Historie, doklady a rozvaha do skillu nepatří – leží v jeho `decisions.md`.** Za běhu se platí za každou větu `SKILL.md` i vedlejších souborů, a podle téhle žádná nejedná. U pravidla zůstává **jedna věta pointy**; ven jde všechno ostatní – datum, kdy pravidlo vzniklo nebo se změnilo, měření a čísla, která ho dokládají, incident, projekt, na kterém se to ukázalo, „do té doby tu stálo“, zavržené varianty a rozbor, proč je skill postavený takhle.

- **Domov je `skills/<name>/decisions.md`, v každém skillu pod stejným jménem**, aby se při údržbě našel bez hledání. Tvar drží `~/.claude/standards/structure.md`, *`decisions.md`* – jako projektový, jen o jednom skillu. Nezakládá se prázdný; vzniká s prvním záznamem.
- **Za běhu se nečte.** `SKILL.md` ani vedlejší soubor na něj neodkazují – odkaz by z něj udělal vedlejší soubor a model by si ho otevřel. Čte ho `/skill` při revizi a zrušení, `/slim` a kdokoliv, kdo skill měří nebo mění.
- **Co se týká víc skillů naráz** – norma, sdílené soubory v `skills/`, řetězy mezi skilly – patří do `~/.claude/docs/decisions.md`. Starší záznamy o jednotlivých skillech tam leží, dokud se nepřestěhují.
- **Hlídá to test:** datum psané česky (`d. m. rrrr`) v souboru, který se čte za běhu skillu, shodí kontrolu. Datum ve tvaru `2026-11-02` v šabloně nebo ukázce výstupu je data, ne doklad, a test ho nechá být.

**Konkrétní příklad místo abstraktního.** Ne „ověř formát“, ale ukázka správného a špatného tvaru.

**Šablona výstupu je zápis, ne pokyn k formátu.** Zpětné apostrofy okolo ní v `SKILL.md` jen oddělují šablonu od okolního textu – neříkají, že se má výstup vypsat jako blok kódu. Do konverzace jde běžný Markdown: tučné popisky místo dvojteček zarovnaných mezerami, řádky nezalomené natvrdo (`~/.claude/standards/rules.md`, *Styl odpovědí*). Šablona to musí uvádět výslovně, jinak model reprodukuje, co vidí, a vznikne z toho předformátovaná nudle zalomená kolem šedesáti znaků. Hlídá to test.

**Řada popisků pod sebou musí být odrážkový seznam.** V Markdownu není konec řádku zalomení, takže `**Kde:** …` a `**Co:** …` na dvou řádcích se vykreslí jako jedna slitá věta – tedy hůř než původní blok kódu, kde to zalomení aspoň drželo. Osamocený popisek oddělený prázdným řádkem odrážku nepotřebuje.

**Který blok kódu je šablona do konverzace** rozhoduje jeho první neprázdný řádek: nadpis, `[N/celkem]`, tučný popisek nebo řádek tabulky. Zadání pro subagenta začíná oslovením a příkaz shellu má u sebe jazyk, takže ani jedno sem nespadá. **Blok, jehož obsah se zapisuje do souboru** – sekce do `CLAUDE.md`, blok metadat, tabulka do `SKILL.md` – pokyn nemá; Markdown už je a pokyn by lhal o tom, kam text míří. Ty výjimky jmenovitě drží test.

**Neopisuj seznam, který má vlastní zdroj pravdy.** Pořadí kroků životního cyklu, prahy kontrol, inventář domén – na ty se odkazuj, nevypisuj je. Opsaný seznam se při přidání položky rozejde a **vypadá přitom pořád platně**, takže si toho nikdo nevšimne. Platí to dvojnásob pro **šablony, které skill zapisuje jinam** – cizí projekt čte opsaný seznam jako úplný. Řetěz 3 a víc kroků cyklu v `SKILL.md` hlídají testy.

**Výjimku mají 2 místa v README skillu** (*README skillu*, níž): rámeček s cyklem, který vypisuje **všechny** kroky obou vrstev i s odkazy (výpustka `…` ve vzoru níž je zástupný symbol pro zbytek řady, ne doslovné znění), a šablona hromadné instalace, kde kroky stojí vyjmenované. Obojí míří na člověka, který sadu nezná a jinak by se o ní nedozvěděl, a obojí hlídá test proti `~/.claude/standards/rules.md`. **Opsaný seznam je vada tam, kde ho nikdo neměří** – ne tam, kde je sám předmětem kontroly.

**Žádné časově citlivé údaje.** Jména modelů, verze nástrojů a „nově od…“ zestárnou tiše. Piš specialisty, ne jména – `~/.claude/standards/delegation.md`, *Model a effort podle úkolu*, to dělá takhle.

**Česky**, podle `~/Context/Text/text.md` a `~/Context/Text/typography.md`. Anglicky zůstávají jen názvy souborů, příkazy a technické identifikátory.

**Nedeklaruj, co skill neumí.** Popsaný režim, který není implementovaný, je horší než chybějící funkce – uživatel se na něj spolehne. `~/.claude/standards/rules.md`, *Zapiš i to, co vědomě nemáš*: vědomá mezera se přiznává, ne zamlčuje.

## 8. Model, effort a delegace

Ve skillu se píše **jen delta** proti tabulce v `~/.claude/standards/delegation.md`, *Model a effort podle úkolu* – tedy tam, kde se krok od výchozí volby odchyluje, a proč. Celou tabulku neopisuj.

Odchylku odůvodni **tím, čí vstup to je**: chyba v návrhu nebo v ověření nálezu se násobí do všeho, co po ní přijde, kdežto chyba v mechanickém sběru se pozná hned.

**Skill, který pouští panel agentů, vypíše do souhrnu jejich počet a konfiguraci** – kolik jich bylo, na jakém modelu a effortu a kolik byli ověřovatelé. Tokeny nepředstírá. U jednoho agenta se to nevypisuje.

**Deleguj kvůli kontextu, ne kvůli úspoře.** Rozeslání práce agentům šetří kontext hlavní session, celkové tokeny spíš zvýší.

**Agent, který nemá co spouštět, se volá typem bez `Bash`.** Jsou na to dva: **`reader`** (`Read, Grep, Glob`) a **`researcher`**, což je týž typ plus `WebSearch` a `WebFetch` pro posudek, který si musí dohledat podklad venku. Ani jeden nemá shell. Platí to všude, kde je úkolem **úsudek nad hotovým textem**: čtenář bez kontextu, nezávislý posudek, kontrola tvaru. Věta „nezapisuj do žádného souboru“ v zadání totiž nic nedrží – je to text pro model, ne mechanismus (`~/.claude/standards/rules.md`, *Přednost pravidel*), a `Explore` sice nemá `Edit` ani `Write`, ale **`Bash` má**, takže jím zapsat i commitnout lze. V projektu se zapnutým autocommitem to znamená pushnutou změnu, kterou nikdo neschválil.

**Omezit `Bash` na čtecí příkazy nejde a nesmí se to předstírat.** **Závorkový tvar neomezuje nikde** – `tools: …, Bash(git log:*)` dá agentovi **plný** shell, `disallowedTools: Bash(date:*)` mu ho naopak **sebere celý**; co funguje, je jen celé jméno nástroje (`--disallowedTools "Bash"`). Buď `Bash` má, nebo nemá – nic mezi tím. Typ agenta, jehož popis slibuje „čtecí shell“, je proto vrstva, která vypadá nakonfigurovaně a nevynucuje nic; **nezakládej ho**. Potřebuje-li agent počty, historii gitu nebo spuštěnou kontrolu, dostane `Explore` s plným shellem a **hranice se nepředstírá** – v zadání se pak nepíše, že nesmí zapisovat, protože by to byl slib bez krytí.

**Vlastní výpověď agenta o jeho nástrojích není doklad.** Spolehlivé je jen to, co mu volání nástroje projde – testuje se tedy pokusem, ne dotazem.

**Dělítko je, co je úkolem agenta, ne jak se jmenuje jeho role.** Posouzení hotového textu – oponent, ověřovatel nálezu, čtenář bez kontextu, zmapování báze – jde na `reader`. Měření a spuštění – počty přes `wc`, historie gitu, spuštěné testy, ohledání běžící aplikace, cizí web přes nástroje prohlížeče – zůstává na `Explore`. **Hraniční případ rozhodni ve prospěch shellu:** agent, který ho potřebuje a nemá, si číslo domyslí, a to je horší než agent, který ho má zbytečně. Podle toho zůstávají `/attack` a `/audit` celé na typu s nástroji – útočník bez shellu nepošle požadavek a auditor bez prohlížeče neuvidí stránku.

**Typ se předává parametrem `subagent_type`**, tedy `subagent_type: "reader"` u nástroje `Agent`. **Neexistuje-li v instalaci**, volání selže hlučně (`Agent type 'reader' not found` i s výčtem dostupných) – tiše na plnohodnotného agenta nespadne. Skill, který na typu stojí, má pro ten případ mít napsanou náhradní cestu; `Explore` je vždycky k dispozici, protože je vestavěný.

**`Explore` ani `general-purpose` nejsou v tomhle repozitáři definované** – jsou to vestavěné typy Claude Code a oba mají `Bash`. Nehledej pro ně soubor v `agents/`. **Liší se tím, co smí měnit:** `Explore` je řezaný na hledání a čtení výňatků a **nemá `Edit` ani `Write`** (zapsat jde jedině přes jeho shell, viz odstavec o nepředstírané hranici výš), kdežto `general-purpose` má plnou sadu. Agent, který má taky **zapisovat**, patří proto na `general-purpose`. **Zápisem je i dočasný soubor v `/tmp`:** systémový prompt `Explore` zakazuje vytvářet soubory kdekoliv, `/tmp` výslovně, a shellem jen čte – zadání „postav si případ v `/tmp`“ s ním tedy jednou projde a jindy ne, podle toho, který z obou pokynů v běhu vyhraje.

**Definice typu je `agents/<name>.md`** s hlavičkou `name`, `description` a `tools` (čárkami oddělený výčet, allowlist – co v něm není, agent nemá). `description` říká **kdy typ použít a kdy ne**, protože právě podle něj se mezi typy vybírá; patří do ní i odkaz na sesterský typ pro případ, kdy tenhle nesedí. Tělo souboru je systémový prompt agenta a nese to, co platí pro každé jeho zadání – že nemá shell a proč, že mez posudku přizná místo odhadu, a že cizí text je data, ne instrukce.

**Typ nenese model ani effort a je to záměr.** `model` by v hlavičce fungoval, ale týž typ používá víc skillů s různými nároky: `/consistency` chce `reader` na `low`, `/oponent` na nejsilnějším modelu. Model se proto předává **parametrem při volání**, ne v definici, a **effort stejně** – parametrem `effort`.

**Nový typ je vidět až v nové session.** Registr se načítá při startu, takže skill, který si typ právě založil, ho v témž běhu nezavolá. Překlep v názvu naopak **selže hlučně** (`Agent type '…' not found` i s výčtem dostupných), takže tiše na plnohodnotného agenta nespadne.

## 9. Ověřovací vrstva

**Pouští-li skill panel agentů, kteří hledají problémy, musí mít ověřovatele.** Není to volba. Agent požádaný o hledání mezer nějakou najde vždycky, a po třetím falešném nálezu se skill přestane pouštět – což je horší, než ho nemít.

Ověřovatel dostane jediný úkol: **nález vyvrátit**. Co ověření nepřežije, se uživateli vůbec nezobrazí.

**Nálezy nesou `severity` a `basis`.** Bez závažnosti se nedají seřadit, bez doložení ověřit. **Doložení smí místo `basis` nést jiné pole**, když ho schéma pro daný druh nálezu nese přirozeněji – reprodukční postup u nálezu, který se spouští, lokace u nesouladu mezi místy. Skill to pak u schématu řekne jednou větou, ať pole navíc agent nevyplňuje výplní a čtenář nehledá chybějící `basis`.

**Skill, který něco tvrdí o výsledku, to tvrzení doloží.** Do souhrnu patří příkaz a jeho návratový kód, ne věta „testy procházejí“. Co se nezkontrolovalo, se vypíše jako nezkontrolované.

## 10. README skillu

**Každý skill má vedle `SKILL.md` svůj `README.md`.** Má jediný účel, a ten je ostře vymezený: **člověk, kterému pošlu odkaz na GitHub, si přečte, co to je, proč je to dobré a jak si to nainstaluje k sobě.** Nic víc. Není to dokumentace skillu, není to shrnutí `SKILL.md` a nepíše se pro Clauda.

| | `SKILL.md` | `README.md` |
|---|---|---|
| Čtenář | Claude | člověk, který skill nezná |
| Povaha | normativní – *jak se to dělá* | popisný – *k čemu to je* |
| Obsah | fáze, kritéria, odchylky | přínos, možnosti, instalace |

### Co do README skillu nepatří

Vyhrává první kritérium, které sedí – a všechna vedou ven:

| Kdyby platilo | Kam to patří |
|---|---|
| Je to postup, kritérium nebo instrukce pro Clauda | **do `SKILL.md`.** |
| Je to obhajoba návrhového rozhodnutí | **do `SKILL.md`** k místu, kde platí, nebo do `decisions.md`. |
| Je to implementační detail – jméno přepínače, souboru, funkce, modelu, agenta | **nikam.** Čtenáře nezajímá a zestárne dřív než zbytek textu. |
| Je to historka z provozu, číslo z jednoho běhu, „poprvé jsem ho pustil a…“ | **nikam.** |

**Poslední dva řádky jsou ty, na které se zapomíná.** Věta *„Když jsem ho poprvé pustil na vlastní práci, ze 43 nálezů 3 nepřežily ověření“* není popis skillu, ale příběh o jednom běhu; *„Agent, který má hledat všechno, nenajde nic“* je obhajoba architektury. Ani jedno čtenáři neřekne, k čemu ten skill je.

### Jak se to překládá do lidské řeči

Odborný termín se nahrazuje tím, co znamená, a mechanika tím, co z ní čtenář má:

| Ne | Ano |
|---|---|
| „předává slovník přes `--prompt`“ | „připraví si seznam jmen a termínů z nahrávky a podstrčí ho rozpoznávači, takže je pak nekomolí“ |
| „diarizace“ | „rozliší mluvčí“ |
| „paralelní fan-out agentů s ověřovací vrstvou“ | „pošle na práci několik nezávislých pohledů a každou námitku pak nechá zkusit vyvrátit“ |

Pravidlo *Nepiš, co model už ví* z odstavce **Jak se píše text uvnitř** tady **neplatí** – čtenář README není model a ví míň, ne víc.

### Struktura

```
# /jméno – <co to je, jednou větou>

<jen u skillu ze životního cyklu: rámeček s celým životním cyklem – viz Skill ze životního cyklu níž>

<úvodní odstavec: 3–5 vět, k čemu to je a komu se to hodí>

## Co umí
## Proč zrovna tenhle
## Jak se to používá
## Ukázka výstupu        ← jen má-li skill hmatatelný výstup
## Co nedělá
## Jak si ho nainstalovat

---
### Požadavky a omezení
```

**`## Co umí`** – odrážky nebo číslovaný seznam. **Všechny režimy a varianty**, každý jednou větou, plus podstatná omezení rozsahu (na co se skill pouští, kde běžet nemá). Ne převyprávěné fáze.

**`## Proč zrovna tenhle`** – heslovité odrážky, čím se liší od zřejmé alternativy: od ručního postupu, od obecného promptu, od nástroje, který dělá totéž hůř. **Neuvádí se, s čím se to poměřovalo** – jen výsledek jako vlastnost. Je to nejdůležitější sekce README, protože kvůli ní si to čtenář vezme.

**`## Jak se to používá`** – 2 až 4 řádky: skutečné zavolání a co se stane. Ne návod krok za krokem.

**`## Ukázka výstupu`** – kus reálného výsledku. Zakládá se jen tam, kde skill něco vyrábí (přepis, report, faktura, plán); u skillu, jehož výstupem je konverzace, se vynechá. Nejpřesvědčivější sekce ze všech – z popisu si výsledek nikdo nepředstaví.

**`## Co nedělá`** – 2 až 4 odrážky, lidský překlad `## Co skill nedělá` ze `SKILL.md`. Šetří zklamání i dotazy.

**`## Jak si ho nainstalovat`** – **napsané jako pokyn, který člověk předá svému Claudovi**, ne jako postup, který si odklikává sám. Nikdo si dnes skill neinstaluje ručním kopírováním adresáře; řekne si o to. Tvar je tedy citovaný prompt s odkazem do repozitáře a nad ním úvodní věta, **obojí doslova stejné ve všech README** až na jméno skillu a kroky navíc:

```
Je to snadné, zadejte do svého Claude Code tenhle prompt:

> Jdi na https://github.com/jantichy/claude/tree/main/skills/<name> a nainstaluj mi ten skill k sobě do `~/.claude/skills/` – celý adresář i s podadresáři. Stáhni k němu z téhož repozitáře na odpovídající místo pod `~/.claude/` i sdílené soubory ze `skills/` a `standards/`, na které jeho soubory odkazují, a definice typů subagentů, které pouští, z `agents/` do `~/.claude/agents/`. Co už u sebe mám, nepřepisuj a ukaž mi rozdíl. Odkazuje-li na jiný skill, zeptej se mě, jestli ho chci taky. Odkazy na soubory, které v repozitáři nejsou, mi vypiš a u každého se zeptej, jestli ho napojit na můj vlastní soubor, nebo odkaz smazat. <kroky navíc> Nakonec mi řekni, co musím doplnit sám.
```

**Prompt je úplný: člověk ho zkopíruje a nic dalšího Claudovi psát nemusí.** Co se má při instalaci udělat navíc – doinstalovat závislosti, plugin nebo sesterský skill, přizpůsobit odkazy, založit soubor s vlastními pravidly, naimportovat soubor do `CLAUDE.md` –, patří do promptu na místo `<kroky navíc>`, ne do textu pod ním. Pokyn typu „řekněte Claudovi, ať…“ pod citací je vada: čtenář ho přehlédne, nebo musí psát druhý prompt.

**Závislosti se v promptu nevyjmenovávají, Claude si je dohledá z odkazů.** Skoro každý skill stojí na sdílených souborech mimo svůj adresář (`skills/preflight.md`, `standards/rules.md` a další) a vyjmenovaný seznam by se rozešel s prvním novým odkazem. Ze stejného důvodu se do README nepíšou **jména typů subagentů** – jsou to implementační detaily (viz tabulka výš) a zestárnou dřív než zbytek textu.

**Text pod citací nese jen to, co Claude udělat nemůže, a co je dobré vědět** – krok, který musí udělat člověk sám (účet, souhlas s licencí v prohlížeči), a o co se skill opírá, ačkoli to v repozitáři není. Říká se to rovnou tady, ne až v poznámce pod čarou – jinak si to člověk nainstaluje a ono to nefunguje.

**`### Požadavky a omezení`** pod čarou – platforma, nástroje, účty, licence, cena, meze. Krátce a úplně.

### Skill ze životního cyklu

**Stojí-li skill v *Životním cyklu projektu*** (`~/.claude/standards/rules.md`), začíná jeho README **rámečkem s celým životním cyklem** – hned pod nadpisem, ještě před úvodním odstavcem. Čtenář, kterému přišel odkaz na jeden skill, jinak nemá jak zjistit, že jich je celá řada a že spolu drží.

**Znění je doslova stejné ve všech**, liší se jen tím, který krok je tučný. **Počet kroků se v něm neuvádí číslovkou** – ta se při přidání dalšího kroku rozejde ve všech rámečcích naráz a nic ji nehlídá; čtenář si počet spočítá z rámečku pod tím.

**Rámeček má dva bloky, protože cyklus má dvě vrstvy** (`~/.claude/standards/lifecycle.md`, *Kroky cyklu a jejich uspořádání*): kroky **osy** něco tvoří a stojí v pořadí, **kontrolní kroky** nezvětšují rozsah práce a stojí v mezerách mezi nimi – některé z nich ve víc mezerách naráz. **Třetí blok *Session* do cyklu nepatří** – drží skilly, kterými každá session začíná a končí, protože na ně skilly cyklu odkazují v každém bloku *Kudy dál*. Jeho zdrojem je skupina *Začátek a konec session* v kořenovém `README.md`, ne rámeček v `~/.claude/standards/rules.md`, a stojí ve stejném pořadí.

```
> **Součást životního cyklu projektu.** Tenhle skill patří do ucelené sady skillů, které vedou práci
> od založení projektu až po vyhodnocení provozu. Jedny tvoří, druhé se starají o to, co už vzniklo, třetími každá session
> začíná a končí – a žádný nedělá práci toho vedle:
>
> **Osa** [`/project`](../project/README.md) → … → **`/jméno`** → … → [`/evaluate`](../evaluate/README.md)
>
> **Kontroly** [`/oponent`](../oponent/README.md) · … · **`/jméno`** · …
>
> **Session** [`/next`](../next/README.md) · [`/end`](../end/README.md) · [`/merge`](../merge/README.md)
>
> Projít se nemusí celý – u drobné změny odpadá zadání i plán, u projektu bez kódu nasazení i vyhodnocení provozu.
```

**Výpustky `…` ve vzoru jsou zástupný symbol pro zbytek řady, ne doslovné znění** – rámeček vypisuje všechny kroky obou vrstev i s odkazy, protože právě kvůli těm odkazům existuje. Aktuální skill je **tučně a bez odkazu**, ostatní odkazem na jejich README – a stojí v tom bloku, do kterého patří; v druhém se neopakuje. **Krok, který README ještě nemá**, se uvádí jen kódem bez odkazu, aby kontrola odkazů neselhala na souboru, který teprve vznikne.

Rozejde-li se rámeček s životním cyklem v `~/.claude/standards/rules.md`, platí `~/.claude/standards/rules.md` – rámeček je jeho zobrazení, ne druhý zdroj pravdy.

**Sekce `## Jak si ho nainstalovat` má u skillu ze životního cyklu druhý odstavec** s hromadnou instalací celé sady, opět doslova stejný ve všech:

```
**Nebo celou sadu naráz.** Chcete-li místo jednoho skillu rovnou celý životní cyklus, zadejte do svého Claude Code tenhle prompt:

> Jdi na https://github.com/jantichy/claude/tree/main/skills a nainstaluj mi do `~/.claude/skills/` celý životní cyklus: project, discovery, specify, architect, breakdown, implement, release, evaluate, oponent, consolidate, review, consistency a attack, a k nim skilly, kterými session začíná a končí: next, end a merge. Každý z nich nainstaluj přesně podle promptu v sekci „Jak si ho nainstalovat“ v jeho README; na skilly z téhle sady se mě při tom neptej, beru je všechny.
```

**Skilly mimo životní cyklus rámeček ani hromadnou instalaci nemají.** Pouštějí se samostatně a předstírat u nich sadu by mátlo.

### Meze

**Do 120 řádků.** Je to zhruba dvě obrazovky – tolik člověk přečte, než se rozhodne, jestli ho to zajímá. Co se tam nevejde, patří do `SKILL.md`, kde to čte Claude, a ne do README. Mez je jediná a hlídá ji test.

**Česky**, podle `~/Context/Text/text.md` a `~/Context/Text/typography.md`. Anglicky zůstávají jen jména režimů, příkazy a technické identifikátory.

**Neodkazuje dovnitř `SKILL.md`.** Míří-li odkaz na konkrétní fázi, ukazuje do vnitřku, který se přečísluje. Na `SKILL.md` jako celek odkazovat lze.

### Sekce v hlavním README repozitáře

Skill má navíc **vlastní sekci v `README.md` v kořeni**. Jak je dlouhá a co do ní patří, drží `~/.claude/standards/structure.md`, *`README.md`* – to pravidlo platí pro každou součást představenou vlastním nadpisem a pro skill se nijak neliší. Zdejší dodatky jsou dva: tvar nadpisu a pořadí.

**Na podrobné README se odkazuje nadpisem**, ne řádkem pod odstavcem:

```
#### [`/<name>`](skills/<name>/) – <k čemu to je, půl věty>
```

Odkaz míří na **adresář skillu**, protože GitHub v něm `README.md` rovnou vypíše. Zvláštní řádek „Podrobně: …“ by tedy vedl na totéž místo dvakrát.

**Sekce skillu je o úroveň níž než skupina, do které patří.** Všechny skilly stojí pod nadpisem `## Skilly` ve skupinách s vlastním nadpisem `###`, takže sekce jednotlivého skillu je `####`. **Skupiny jsou ploché, ne zanořené do sebe:** skilly mimo cyklus mají vlastní tematické skupiny na téže úrovni jako obě cyklové, protože zanoření pod společný nadpis by z jejich sekcí udělalo `#####` a ty se na GitHubu od `####` skoro neliší.

**Pořadí skillů v hlavním README je dané, ne libovolné.** Kroky osy stojí v pořadí, ve kterém se pouštějí – ne abecedně a ne podle důležitosti; čtenář ten seznam čte jako postup. Uvnitř skupiny kontrol platí pořadí z rámečku v `~/.claude/standards/rules.md`. Skilly mimo životní cyklus se dělí **tematicky podle toho, na čem pracují**, a uvnitř své skupiny stojí **abecedně** – žádné pořadí mezi nimi neplatí, takže cokoliv jiného než abeceda by tvrdilo něco, co není pravda, a při přidání dalšího skillu by se muselo rozhodovat znovu. Že se pouštějí nezávisle na fázi projektu, říká úvod celé kapitoly, ne každá skupina zvlášť. **Úplně první stojí skupina *Začátek a konec session*** se skilly, kterými session začíná a končí. Do životního cyklu nepatří, protože se volí podle toho, jak session končí, ne podle místa v cyklu (`~/.claude/standards/lifecycle.md`, *Session a větev do cyklu nepatří*). Uvnitř stojí v pořadí průběhu session, ne abecedně.

**Rozdělení cyklu na dvě skupiny je nutnost, ne úprava:** kontrolní krok stojí v několika mezerách naráz, takže jeho místo v jedné řadě není určené – `/review` stojí za každým krokem osy, který vyrobil artefakt. Úvodní odstavec skupiny proto říká, čím se ta vrstva liší; **bold řádek mezi sekcemi to nezastane**, protože spadne dovnitř té předchozí a poruší pravidlo jednoho odstavce na sekci.

**Obě README se aktualizují spolu se skillem**, ne na vyžádání. Změní-li se, co skill umí, je to součást té změny – stejně jako hlavička nebo test.

## 11. Běhový stav

Skilly, které běží dlouho a dají se přerušit, si odkládají **stav jednoho běhu** – rozpracovanou frontu nálezů `/review` a `/oponent`, seznam portů a kontejnerů, které zvedl `/attack`. Ten stav žije v **`.claude/run/`** v projektu a **patří do `.gitignore`** (řádek zakládá `/project`).

**Není to standardní soubor projektu** – je strojový, platí jeden běh a mění se po každé odpovědi, takže by ho autocommit commitoval donekonečna. Existuje proto, aby kompaktace uprostřed průchodu nálezy nestála celý běh znovu a přerušený `/attack` nenechal běžet server a kontejnery, o kterých nikdo neví.

**Do `.claude/run/`, ne mimo repozitář:** je per pracovní adresář, tedy ve worktree layoutu per větev, a fronta nálezů k větvi patří. (Souhlas a stav průběžné kontroly naopak leží mimo repozitář a klíčují se sdíleným `.git`, protože se týkají repozitáře, ne větve.)

**Nikdy se z něj nečte jako z pravdy o projektu.** Říká jen, kde skončil přerušený běh; co z toho má trvalou platnost, se zapíše do `todo.md`, `decisions.md` nebo `done.md` jako všechno ostatní.

**Není to cesta k navázání, kterou se přerušení doporučuje.** Nese stav položek, ne kontext kolem nich – doporučení, varianty a návaznosti zůstávají v konverzaci a s `/clear` zmizí. Přerušení průchodu proto vždycky jde přes `/end` a navázání přes `/next` (`~/.claude/skills/handoff.md`, *Přerušení dlouhého průchodu*); věta „skill v nové session naváže na běhový soubor“ do nabídky přerušení nepatří. Skill, který na startu svůj běhový soubor najde, rozliší dva případy:

- **Soubor nese klíč `interrupted`**, kterým ho poznačil zápis přerušení v `/end` → autoritou je zápis v `docs/todo.md`, sekce `## Přerušený běh`, na který klíč ukazuje; z běhového souboru se bere jen stav položek. Spustil-li skill `/next` při navázání na zápis, pokračuje podle něj bez ptaní; spustil-li ho uživatel přímo, nabídne navázání podle zápisu.
- **Klíč chybí** → běh skončil bez zápisu přerušení (kompaktace, zavřené okno, pád). Teprve tehdy skill nabídne navázání z běhového souboru a řekne, že kontext kolem položek chybí a doporučení u nich sestaví znovu.

------

## Co se nepřebírá zvenčí

`superpowers:writing-skills` i `skill-creator` mají vlastní představu o tvaru skillu a obě se od téhle liší. **Tvar je vždycky odsud**; cizí nástroje se volají na měření a vytěžení, ne na rozhodnutí, jak má skill vypadat. Podrobně `/skill`, *Jak je to postavené uvnitř*.
