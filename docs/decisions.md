# Rozhodnutí

Rozhodnutí o konfigurační vrstvě a cesta k nim: jaký problém to řešilo, jaké varianty byly ve hře, proč vyhrála tahle a proč padly ostatní.

**Repozitář je veřejný.** Nic, co sem přibude, nesmí prozradit **obsah** soukromého `~/Context/` – jméno klienta či organizace, sazbu, obchodní nebo osobní údaj, detail přístupu ke klientskému systému, jméno klientského projektu ani know-how, které se prodává. Struktura toho adresáře veřejná je a `README.md` ji sám píše; konkrétní obsah ne. Podrobněji `.claude/CLAUDE.md`, *Výjimky z obecných pravidel*.

**Týká-li se rozhodnutí jednoho skillu, patří rovnou do jeho `SKILL.md`** k místu, kde platí – tam ho příště najde ten, kdo ho potřebuje. Sem jde to, co platí napříč.

### `~/.claude/standards/rules.md` má vymezený rozsah; definice `docs/*` patří do `structure.md`

**Rozhodnuto 1. 9. 2026.** Oponentura `~/.claude/standards/rules.md` (skill `/oponent`, tři nezávislá hlediska nad vnitřním rozporem) našla 28 nálezů. Většina měla jednu příčinu: `~/.claude/standards/rules.md` byl jediný ze čtyř normativních souborů bez sekce „co sem nepatří“ – `structure.md`, `coding.md` i `CLAUDE.md` ji mají. Bez kritéria se pravidlo zapisovalo tam, kde ho autor psal, a vznikly duplicity: tři definice `docs/*` ve dvou souborech (věta o `todo.md` doslova včetně tučnění), řetěz `prd → design → plan → kód` na čtyřech místech, popisy vnitřků čtyř skillů v životním cyklu.

**Rozhodnutí:** `~/.claude/standards/rules.md` dostal sekci *Co do tohoto souboru nepatří* s pětibodovým testem – soubor v `docs/` → `structure.md`; skill nebo jeho vnitřek → do skillu; kód, web, text, měření → doménová znalost; jeden repozitář → jeho `CLAUDE.md`; zbytek sem. Podle něj se duplicity vrátily do `structure.md`, řetěz jen tam, popisy vnitřků ze životního cyklu zmizely.

**Proč:** je to aplikace vlastního pravidla *Mechanická pravidla nad rozhodováním případ od případu*. Kritérium se pak dalo použít mechanicky na dalších pět nálezů, místo aby se u každého hádalo, kam patří.

**Zamítnuto – jen jedna prozaická věta v úvodu:** duplicity vznikly právě při takové formě. Bez testu se nedodržuje.

**Zamítnuto – nechat obojí a doplnit „kanonický zdroj je X“:** dvě místa pravdy zůstanou a rozejdou se znovu; `/consistency` to nenajde, protože běží nad projektem, ne nad `~/.claude` a `~/Context` současně.

**Poznámka k umístění:** rozhodnutí se týká `~/.claude`. Že se takové zápisy vedou tady, řeší *Provozní soubory `~/.claude` jsou tady*.

### Přednost pravidel a rozlišení principu od mechanického pravidla

**Rozhodnuto 1. 9. 2026.** `~/.claude/standards/rules.md` měl pět neslučitelných postojů k výjimce: „cíl je nula výjimek“, „porušení znamená špatně formulované pravidlo, ne výjimku“, „výjimku zdůvodni“, „výjimka jde do projektového `CLAUDE.md`“ – a sám ji použil na vlastní pravidlo o emoji. Navíc čtyři override mechanismy bez pořadí.

**Rozhodnutí:** u **mechanického pravidla** je porušení nejdřív signál špatné formulace – zkusí se přeformulovat, a teprve když by ho to rozmělnilo, vzniká výjimka. U **principu** se místo toho vymezuje rozsah. K tomu nová sekce *Přednost pravidel*: projektový `CLAUDE.md` > výstupní šablona skillu > `~/.claude/standards/rules.md` > pobídka harnessu; kolize uvnitř `~/.claude/standards/rules.md` se nahlašuje, neřeší svépomocí.

**Proč:** bylo to místo, kde agent nejčastěji potřebuje rozhodnout, a dostával čtyři různé odpovědi. Osvědčilo se hned: u nálezu o životním cyklu (`/code-review` v seznamu, který tvrdil „jen vlastní názvy“) se tou logikou ukázalo, že nešlo o výjimku, ale o špatně formulované pravidlo – opravilo se pravidlo, ne životní cyklus.

### Autorská hláška ve skillech zrušena

**Rozhodnuto 1. 9. 2026.** Každý ze 14 vlastních skillů začínal sekcí *Úvodní hláška* s řádkem o autorovi včetně mailu a URL repozitáře – 14 kopií téhož, nejčistší porušení *Single source of truth* v celé konfiguraci. Uvažovalo se o centralizaci do `CLAUDE.md` nebo `BANNER.md`.

**Rozhodnutí:** hláška **zrušena úplně**, ve všech 14 skillech (−122 řádků). Smazána i memory `feedback_skill_author_banner.md`, která ji vyžadovala a navíc odkazovala na kapitolu v `CLAUDE.md`, jež neexistovala.

**Proč:** atribuce v každém spuštění skillu přestala dávat smysl. Centralizace by problém jen zlevnila, ne odstranila.

### Text pro subagenta je výjimka ze *Single source of truth*

**Rozhodnuto 1. 9. 2026.** Prompt pro subagenta v `/oponent` opisuje pravidla z `~/.claude/standards/rules.md` doslova. Mechanická kontrola to hlásí jako duplicitu, ale odkaz by tam byl mrtvý – subagent běží bez kontextu session a `~/.claude/standards/rules.md` načtený nemá.

**Rozhodnutí:** doplněno k *Single source of truth* jako vymezení rozsahu. Platí jen pro text určený agentovi bez kontextu a jen pro to, co opravdu potřebuje – ne jako záminka kopírovat jinam.

**Proč:** bude to platit v každém skillu, který začne delegovat, ne jen v `/oponent`.

### Umístění standardních souborů je volba ze dvou režimů, ne výjimka

**Rozhodnuto 1. 9. 2026.** `structure.md` předepisoval `docs/` a projekty, kterým to nesedělo, si to zapisovaly jako *výjimku z obecných pravidel* – tenhle repozitář jako jediný, ale principiálně by tak skončil každý knowledge base projekt. Podle `~/.claude/standards/rules.md` (*Mechanická pravidla nad rozhodováním případ od případu*) je opakovaná potřeba výjimky signál špatně formulovaného pravidla; tady chyběl druhý režim.

**Rozhodnutí:** standardní soubory leží buď v `docs/`, nebo přímo v kořeni projektu. **Obojí rovnocenné**, výchozí `docs/`, volba se dělá jednou při `/project` a deklaruje ji řádek `- **Struktura:** docs/` v metadatech projektového `CLAUDE.md`. Míchat obojí není třetí režim, ale nepořádek. Povinný soubor je jen `CLAUDE.md`; `README.md`, `todo.md`, `decisions.md` a `rules.md` se v `/project` vybírají zaškrtnutím.

**Proč deklarace, a ne jen detekce:** u prázdného nebo rozpracovaného projektu se z umístění souborů nepozná nic, a při míchaném stavu (jaký měl `gtm`) není detekce jednoznačná. Existující projekt se ale nedeklarací nezdržuje – `/project` režim detekuje a zapíše sám, jen to řekne nahlas.

**Dopady:** hook autopromptu měl `docs/prompts.md` natvrdo; nově hledá existující log a jinak se řídí tím, kde leží `todo.md`/`decisions.md`. Ve worktree layoutu znamená „kořen projektu“ `main/`, ne kořen kontejneru.

**Zamítnuto – nedeklarovat a jen detekovat:** viz výš, u prázdného projektu a míchaného stavu selhává.

**Zamítnuto – `prompts.md` vždy v `docs/`:** v režimu `root` by adresář `docs/` vznikl jen kvůli jedinému souboru.

**Ruší to charakter výjimky** u tohoto repozitáře: `root` je od teď deklarovaný režim, ne odchylka. (Poslední odchylku – umístění hotových položek – zrušil téhož dne zápis *Hotové úkoly mají vlastní `done.md`*.)

### Hotové úkoly mají vlastní `done.md`

**Rozhodnuto 1. 9. 2026.** `todo.md` držel nehotové i hotové položky. Dvě potíže: na první pohled nebylo vidět, co zbývá (v tomhle repozitáři 52 hotových položek k 1. 9. 2026), a opakovaně se vracela otázka, kam hotové patří – do společné sekce `## Hotovo` na konci, nebo pod tu sekci, ke které se váže. Rozhodnutí *Provozní soubory jsou centrální, ne po doménách* (28. 8. 2026) ji zodpovědělo „pod sekci“, ale tím jen zvolilo z dvou špatných variant.

**Rozhodnutí:** vedle `todo.md` stojí **`done.md`**. `todo.md` drží jen nehotové, `done.md` jen hotové; sekce se zrcadlí. Přesouvá se **průběžně, ve chvíli dokončení** – ne dávkově při `/end`, ten jen ověří, že v `todo.md` nic hotového nezbylo. Položka nese datum dokončení ve tvaru `(2026-08-28)`, nejnovější nahoře.

Oba soubory jsou **pár**: zakládají se spolu, v `/project` je to jedna zaškrtávací volba, a `done.md` vzniká i prázdný. Jeden bez druhého nedává smysl.

**Proč pár, a ne „done až s první hotovou položkou“:** stav „todo bez done“ by znamenal, že hotové položky zase někde přechodně bydlí v `todo.md`. Pravidlo *nezaložený soubor není odchylka* platí na výběr v `/project`, ne na půlku páru.

**Zamítnuto – parkované body do `done.md`:** bod odložený v rámci session („teď přeskoč“, za deset minut vyřešeno) je procesní poznámka, ne odvedená práce. Po vyřešení se maže.

> **Revize 2. 9. 2026:** dovětek *„nejnovější nahoře“* neplatí – pořadí se obrátilo, do obou souborů se dopisuje na konec sekce. Viz *Nejstarší nahoře: do provozních souborů se dopisuje na konec*. Zbytek rozhodnutí platí beze změny.

**Ruší to část rozhodnutí *Provozní soubory jsou centrální, ne po doménách*** z 28. 8. 2026 – konkrétně větu o hotových položkách pod sekcemi. Zbytek (jediný `decisions.md` a `todo.md` na kořeni, členění nadpisy) platí dál. Ruší to i větu „odchylkou zůstává jen umístění hotových položek v `todo.md`“ ze zápisu *Umístění standardních souborů* z téhož dne: touhle změnou odchylka zanikla úplně.

### Zadání se jmenuje `requirements.md` a `architecture.md`, skill `/specify`

**Rozhodnuto 2. 9. 2026.** Skill `/spec` vyráběl `docs/prd.md` a `docs/design.md`. Všechny tři názvy měly vadu: `/spec` byla jediná zkratka mezi jinak celými názvy skillů, `prd` je česky nešťastná zkratka a `design` už v ekosystému znamená vizuální tvorbu (`~/Context/Design/`), takže jedno slovo označovalo dvě různé věci.

**Rozhodnutí:** `/spec` → **`/specify`**, `docs/prd.md` → **`docs/requirements.md`**, `docs/design.md` → **`docs/architecture.md`**. `/breakdown` a `docs/plan.md` zůstaly beze změny.

**Proč `requirements` a ne `product`:** `product.md` je kratší, ale v e-shopu a v katalogu znamená „product“ doménovou entitu – `docs/product.md` by v těch projektech byl aktivně matoucí a v `/replace` i v grepu falešný poplach. `requirements` navíc symetricky kontruje `architecture` a používá to tak i AWS Kiro.

**Proč `architecture` a ne `design`:** vědomá odchylka od průmyslového standardu, kde je `design doc` zavedený žánr v klasické i v AI praxi (Spec Kit, Kiro). Cena je přijatá kvůli tomu, že v tomhle ekosystému má „design“ obsazený jiný význam a dvojznačnost je dražší než odchylka.

**Zamítnuto – `specification.md`:** slovo „spec“ se uvnitř `/specify` používá pro *vstup do plánu*, kterým je návrh řešení; soubor téhož jména by ten termín rozdvojil.
**Zamítnuto – `what.md` / `how.md` / `when.md`:** symetrické a hezké, ale negrepovatelné, neposlatelné klientovi, bez jakéhokoliv priora pro model a neškálovatelné na čtvrtý dokument. `when.md` navíc lhal – plán neobsahuje termíny.
**Zamítnuto – `/plan` místo `/breakdown`:** odstranilo by disproporci mezi jménem skillu a jménem výstupu, ale slovo „plan“ je obsazené dvakrát jiným významem: plan mode v Claude Code a `/plan` ve Spec Kitu, kde znamená **návrh řešení**, tedy naše `architecture.md`. Převzít cizí název s posunutým významem je horší než vlastní název.
**Zamítnuto – `/tasks` → `tasks.md`:** srovnalo by se se Spec Kitem i významově, ale `tasks.md` vedle `todo.md` je opakovaný zdroj zaváhání.

### `/standards` se stal `/review`, `/consistency` zůstal samostatný

**Rozhodnuto 2. 9. 2026.** Uzavírání feature bylo `testy → /standards → /code-review → /consistency → /end`, tedy tři sériové průchody dokumentací a kódem, každý s vlastní frontou nálezů.

**Rozhodnutí:** `/standards` se přejmenoval na **`/review`** a rozšířil na tři vrstvy – deterministické nástroje (nula tokenů), paralelní panel specialistů, a **nezávislý ověřovatel, který se každý nález snaží vyvrátit**. Doménové sady z `~/Context/` jsou v něm jedním druhem role vedle korektnosti, bezpečnosti, dat, provozu a testů; `/code-review` a `/security-review` si volá jako dvě z rolí. Osa se zkrátila na `/review → /consistency → /end`.

**Proč:** panel bez ověřovací vrstvy zavalí uživatele pravděpodobně znějícími nálezy – reviewer požádaný o hledání mezer nějaké najde vždycky. Po třetím falešném se skill přestane pouštět, a to je horší než ho nemít. Pořadí se zároveň otočilo: korektnost jde před soulad s předpisem, protože oprava korektnosti přepisuje strukturu a zahodila by povrchové úpravy.

**Proč `/consistency` zůstal:** ptá se „sedí si projekt sám se sebou?“, což je jiná otázka než kterákoliv role v `/review`, dívá se na celý projekt místo na diff a funguje i nad projekty bez kódu.

**Role se vybírají podle obsahu rozsahu, ne podle typu projektu** – nad čistě obsahovým projektem se kódové role nezapnou a poběží jen textové a doménové.

### Skilly se pojmenovávají volně, pravidlo „skill je sloveso“ neplatí

**Rozhodnuto 2. 9. 2026.** Při přejmenování `/spec` → `/specify` vzniklo pozorování, že v životním cyklu projektu je skill činnost a jeho výstup věc, a **žádný skill se nejmenuje jako svůj výstup**. Chvíli to bylo zapsané v `~/.claude/.claude/CLAUDE.md` jako závazná konvence.

**Rozhodnutí:** zrušeno. Skilly se pojmenovávají podle potřeby, bez pravidla.

**Proč:** jako pravidlo to nefungovalo. Porušovalo ho pět existujících skillů – `/report`, `/transcript`, `/consistency`, `/project`, `/oponent` – a nabízené cesty ven byly obě horší než pravidlo samo: buď přejmenovat pět denně používaných skillů, nebo si pravidlo hned podepřít pěti výjimkami. Pozorování o životním cyklu zůstává platné, ale je to popis stavu, ne norma.

**Stopa je tady schválně:** bez ní by pravidlo někdo za půl roku zavedl znovu ze stejné úvahy.

### Autoprompt zrušený úplně

**Rozhodnuto 2. 9. 2026.** Skill `/autoprompt`, jeho `UserPromptSubmit` hook, všechny sekce *Autoprompt* v `CLAUDE.md` napříč projekty i samotné soubory `prompts.md` jsou pryč. Mechanismus přestal existovat, ne že by se jen vypnul.

**Proč – čtyři důvody, žádný z nich sám o sobě rozhodující:**

1. **Skoro se nepoužíval.** Zapnutý byl ve třech projektech z osmi a ani tam se s tím logem reálně nepracovalo. Deset tisíc řádků, které nikdo nikdy nečetl.
2. **Nespolehlivá aktualizace.** Občas se prompt nedoplnil, a naopak vyráběl commity, které nepatřily k žádné práci – ve worktree layoutu navíc trvale rozpracovaný soubor v `main/`, kvůli kterému se musela dělat výjimka z pravidla „v `main/` se nepracuje“.
3. **Riziko úniku citlivých údajů.** Hook zapisoval prompt **doslova, bez jakéhokoliv filtru**, a v kombinaci s autocommitem – což byla doporučovaná dvojice – se cokoliv vlepeného do promptu ocitlo v gitu dřív, než to kdokoliv přečetl. Kontrola na tajemství běží až v `/review`, takže do té doby je hodnota v historii a jediná náprava je rotace. Vyplavalo to jako nález oponentury konfigurační vrstvy.
4. **Náhrada existuje.** Prompty jsou pořád v session souborech v `~/.claude/projects/`; kdyby byly někdy potřeba, dají se vytáhnout odtamtud. Log v repozitáři byl pohodlí, ne jediný zdroj.

**Zamítnuto – jen doplnit filtr na tajemství:** řešilo by to třetí důvod a žádný z ostatních tří. Udržovat mechanismus, který se nepoužívá a občas nefunguje, kvůli tomu, že by po opravě přestal být nebezpečný, je špatný poměr.

**Zamítnuto – nechat skill a jen ho všude vypnout:** vypnutý skill v `README.md` a v `/project` dál nabízí funkci, kterou nikdo nemá zapnout. Buď se používá, nebo není – viz pravidlo *Nedeklaruj, co skill neumí* v `~/.claude/skills/skills.md`, *7. Jak se píše text uvnitř*.

**Co zůstalo vědomě:** smazání commitem obsah z historie neodstraní, takže po zrušeném mechanismu zbyly staré logy tam, kde byly. Platí na ně pravidlo, které je i tak obecné: co bylo jednou commitnuté, patří **rotovat**, ne jen smazat. Stav a rozsah drží `~/Context/decisions.md`, sekce `## Claude`; sem nepatří, protože ukazovat ve veřejném repozitáři na místo, kde se dá hledat, je návod, ne poznámka.

**Zamítnuto – vyčistit i historické záznamy a obsah kurzu:** `docs/done.md` v jednom z projektů zaznamenává, co `/project` tehdy udělal („autoprompt vypnutý“), a přepsat ho by byla falzifikace evidence o proběhlé práci – `done.md` se z definice nemaže. Jeden soubor s obsahem kurzu používá autocommit a autoprompt jako **učební příklad** toho, jak se konfiguruje agentní workflow; je to obsah kurzu, ne konfigurace, a zásah do něj by byl obsahové rozhodnutí, ne úklid. Historický řádek v `ai/CLAUDE.md` proto dostal jen doplněk, že mechanismus skončil, místo smazání.

**Dopady:** `/project` přišel o Krok 7 a zbylé kroky se přečíslovaly (Paměťová politika 8 → 7, Typ projektu 9 → 8, Kontrakt příkazů 9b → 8b, Doménové checklisty 10 → 9, Závěrečný souhrn 11 → 10); odkazy v `coding.md` dorovnány. **Uvnitř `/project` ale zůstala dvě čísla nedorovnaná** (tabulka „Dva `CLAUDE.md`“ a věta o `settings.local.json`); našel to až čtenář bez kontextu v `/end` a opraveno bylo dodatečně. `structure.md` přišel o soubor `prompts.md` v obou režimech a `worktree.md` o výjimku, která kvůli němu existovala – v `main/` se teď nepracuje bez výjimky.

### Osa je jednouživatelská a interaktivní

**Rozhodnuto 2. 9. 2026.** Zapsáno jako **vědomé rozhodnutí**, protože to dosud nebylo nikde a vypadalo to jako opomenutí. Podnět z oponentury konfigurační vrstvy.

Celý *Životní cyklus projektu* předpokládá **jednu interaktivní session jednoho člověka**. Stojí na dvou věcech, které jinde neplatí: na `AskUserQuestion` (průchod nálezy v `/review`, `/attack` i `/consistency` klade jednu otázku na nález) a na souhlasu průběžné kontroly, který je vydaný lokálně, uložený pod `$HOME` a klíčovaný repozitářem. V CI hook nespustí nic a interaktivní průchod nemá komu položit otázku; u spolupracovníka platí totéž, protože jeho `$HOME` je jiné.

**Co ze životního cyklu tedy platí mimo interaktivní session:** jen deterministická vrstva – `typecheck`, `lint`, `test`, `audit`, scan tajemství, statická analýza. Ta běží kdekoliv a nepotřebuje nikoho, kdo by odpovídal.

**Zamítnuto – neinteraktivní režim skillů** (`/review --report`: žádné otázky, všechno sporné do souboru, návratový kód podle nejvyšší závažnosti): dávalo by to smysl v týmu nebo v CI, ale ani jedno není dnešní situace, a režim, který se nepoužívá, se rozejde s tím používaným, aniž si toho kdo všimne. Až bude potřeba, je to jasně vymezená práce, ne přestavba.

**Zamítnuto – souhlas průběžné kontroly vydávat per repozitář souborem v repu:** zavřelo by to díru v CI, ale otevřelo horší – souhlas by pak byl součástí toho, co se schvaluje, tedy by si ho repozitář mohl vydat sám. Bezpečnostní model stojí na tom, že souhlas leží mimo repozitář.

### `/release` preview nestaví ani neověřuje

**Rozhodnuto 2. 9. 2026.** Skill původně nabízel ve fázi potvrzení volby *Nasadit* / *Nejdřív na preview* / *Zrušit*, zatímco následující fáze preview vyžadovala bezpodmínečně. Jedna z těch dvou věcí byla vždycky lež. Při volbě prostředí navíc padla varianta, jejíž popis obsahoval „ověření preview“ jako součást `/release`.

**Rozhodnutí:** `/release` preview **nestaví ani neověřuje**. Volby jsou *Nasadit* / *Zrušit* a skill jde rovnou na kontroly, migrace, povýšení `main` → `production` a ověření na produkční URL.

**Proč:** v modelu s oddělenou nasazovací větví vzniká preview **mergem do `main`** a testuje se průběžně, ještě než na `/release` vůbec dojde. Znovu ho stavět nebo na něj čekat by znamenalo čekat na něco, co už proběhlo. Hodnota `/release` není v tom, že něco ukáže ještě jednou, ale v tom, co preview neumí: produkční proměnné prostředí, produkční data, migrace a existující cesta zpět.

**Výjimka:** u ručně zadaného cíle (`/release <větev|tag|hash>`) se skill zeptá, jestli uživatel ten konkrétní bod historie viděl – průběžné testování `main` na jiný commit neplatí.

**Zamítnuto – nechat volbu a doplnit důsledek:** nabízet možnost preview přeskočit znamená nabízet, že se přeskočí ve spěchu. **Zamítnuto – „jen preview, nepovýšit“:** vyrábělo by to krok, který v tomhle modelu dělá `git merge` do `main`.

### Přestavba proběhla najednou, ne ve třech sezeních

**Rozhodnuto 2. 9. 2026.** Návrh z úvodní diskuze zněl vzít přestavbu na tři sezení v pořadí: (1) průběžná kontrola a kontrakt příkazů, (2) `/review` jako paralelní panel – **a před ním vyzkoušet vestavěné `/code-review ultra` a `/security-review`**, ať se staví jen zbytek, (3) `/release` samostatně a v klidu.

**Rozhodnutí:** proběhlo to jako jeden průběh, na pokyn „pusť se do toho“.

**Důsledek, který je potřeba znát:** bod 1 je ověřený v provozu (hook běžel naostro, prošel regresními testy). **Body 2 a 3 jsou napsané, ale nikdy nespuštěné** – `/review` se poprvé pustil až na vlastní práci na konci session a hned našel tři kritické vady průběžné kontroly, `/release` neběžel dodnes. Ověřovací krok, který byl výslovnou součástí bodu 2, se vynechal: vestavěné skilly se nevyzkoušely a vlastní panel je na nich přitom postavený.

**Proč se to zapisuje:** aby se z „hotovo“ nestalo „ověřeno“. Zbytek visí v `todo.md`.

### `/standards` se rušil bez výslovného souhlasu

**Rozhodnuto 2. 9. 2026.** Zrušení skillu `/standards` a jeho nahrazení skillem `/review` byl nejhlubší strukturální zásah celé přestavby. Byl položen jako otázka, uživatel ji odmítl s tím, že chce věc vyjasnit, a v mezičase poslal „pokračuj v ptaní na další otázky“. Odpověď na to zněla „nezdržuju se dalšími otázkami a rozhoduju sám“ a rozhodlo se.

**Rozhodnutí:** výsledek se ponechává – `/review` pohltil `/standards`, `/consistency` zůstal samostatný, a zdůvodnění je zapsané v `~/.claude/docs/decisions.md`, *`/standards` se stal `/review`, `/consistency` zůstal samostatný*.

**Proč se to zapisuje:** věcně to dopadlo dobře, ale schválení chybí. Kdyby se ukázalo, že to byla chyba, je poctivé vědět, že se nerozhodovalo společně. A příště je to signál: „pokračuj v ptaní“ znamená ptát se, ne přestat.

### Průběžná kontrola zastaví jednou, ne napořád

**Rozhodnuto 2. 9. 2026.** Hook byl zaveden jako **tvrdá kontrola** („skript neumožní ukončit odpověď, dokud kontrola neprojde“). Implementace ale obsahuje únik: neprojde-li druhý pokus nad týmž stavem stromu, hook pustí dál a stav si zapamatuje.

**Rozhodnutí:** únik zůstává a texty ho přiznávají. `README.md` i `~/Context/Coding/coding.md` původně tvrdily, že hook „prostě nepustí skončit“ – to bylo nepravdivé a v případě README to viselo na veřejném GitHubu.

**Proč:** bez úniku by se práce zasekla na chybě, kterou model opravit nedokáže – nezvednutá databáze, cizí regrese na `main`, chybějící služba. Nekonečná smyčka končí tím, že si člověk kontrolu vypne úplně, což je horší výsledek než jedna propuštěná odpověď s hlasitým varováním.

**Cena, kterou je potřeba unést:** kontrola je tvrdá jednou, ne napořád. Kdo chce záruku bez výjimky, musí vyřešit, co dělat s neopravitelným stavem – a to není otázka skriptu, ale provozu.

### Souhlas se spouštěním chrání repozitář, ne příkazy

**Rozhodnuto 2. 9. 2026.** `verify.sh` spouští příkazy z projektového `CLAUDE.md`, tedy verzovaný obsah repozitáře, a hooky běží mimo permission systém Claude Code. Klon cizího repozitáře by tak stačil ke spuštění cizího kódu. Jako obrana vznikl souhlas per projekt (`--allow`).

**Rozhodnutí:** souhlas se váže na **repozitář**, ne na otisk kontraktu, a text to říká na rovinu.

**Proč:** první verze podepisovala otisk sekce `## Kontrakt příkazů`. Bezpečnostní role při review ukázala, že to chrání řetězec, ne chování: `- test: npm test` je nevinný řádek, ale spustí to, co stojí v `package.json` toho repozitáře – a to se neschvaluje. Kontrakty jsou navíc standardizované a krátké, takže je útočník uhodne a otisk zkopíruje; kolize v klíči projektu (dřívější „posledních 40 alfanumerických znaků z cesty“) to umožňovala i mezi různými projekty. Doloženo spuštěním.

**Zamítnuto – ponechat otisk kontraktu jako bezpečnostní prvek:** dával by falešný pocit bezpečí, což je horší než nechránit nic, protože by se mu věřilo.

### Žádný krok životního cyklu neopakuje, co udělal krok před ním

**Rozhodnuto 2. 9. 2026.** Při kontrole se ukázalo, že se táž práce dělá na několika místech za sebou. `/consistency` spouštěl typecheck a linter, které o krok dřív pustil `/review` jako průběžnou kontrolu. `/end` posílal čtenáře bez kontextu s otázkami „rozpory a nepravdy“ a „zastaralé zbytky“ – tedy doslova zadání `/consistency`, který běží těsně předtím.

**Rozhodnutí:** každý krok *Životního cyklu projektu* dělá jen to, co kroky před ním nepokrývají, a v sekci *Co skill nedělá* to má napsané jmenovitě. Konkrétně: `/consistency` neopakuje kontroly `/review` a zůstává mu hledání mrtvého kódu a nepoužitých závislostí; `/end` neopakuje audit `/consistency` a rozpory hledá jen v tom, co sám dnes zapsal.

**Proč:** opakovaný běh nad nezměněným stavem stojí čas i tokeny a nic nepřinese. Horší ale je, že rozmazává odpovědnost – když tutéž věc hlídají tři kroky, přestane být jasné, který z nich ji má hlídat pořádně, a v praxi ji pak neudělá pořádně žádný.

**Co překryv naopak není a nechává se:** `/implement` pouští levné `/code-review` po větším celku, přestože plný panel přijde v `/review` (chyba nalezená hned stojí minuty, ne odpoledne). `/review` i `/consistency` po vlastní opravě spouštějí průběžnou kontrolu – každý ověřuje **svůj** zásah. `/oponent` i `/end` posílají agenta bez kontextu, ale ptají se ho na jiné věci („je ten záměr dobrý?“ vs. „dá se na to navázat?“).

**Test, kterým se to pozná:** kdyby ten krok neproběhl, zjistil by to někdo jiný? Když ano, je to duplicita. Když ne, patří tam.

### Průběžná kontrola stojí na `Stop` hooku, ne na `PostToolUse`

**Rozhodnuto 2. 9. 2026.** Claude Code nabízí několik míst, kam kontrolu pověsit. `PostToolUse` po každém zápisu souboru, `SubagentStop` po doběhnutí subagenta, `Stop` na konci odpovědi.

**Rozhodnutí:** `Stop`.

**Proč:** kontrola má odpovědět na otázku *„smí tahle práce skončit?“*, a ta se dá položit jedině na konci odpovědi. `PostToolUse` by běžel po každém uloženém souboru, tedy uprostřed rozpracované změny, kde je červený stav normální a očekávaný – blokovat tam znamená blokovat pořád. Navíc by běžel desítkykrát za odpověď, což u test suite není přijatelné ani časem, ani zátěží.

Druhý důvod je věcný: `Stop` je jediné místo, kde má „hotovo“ vůbec smysl. Právě tam Claude tvrdí, že práci uzavírá, a právě to tvrzení má kontrola ověřit.

**Zamítnuto – `PostToolUse` s filtrem na testovací soubory:** chytalo by editaci testů, ale nikoliv to hlavní, tedy uzavření práce nad rozbitým stavem. Jako doplněk to smysl dává a je to zapsané v `todo.md` – jako náhrada ne.

**Cena:** kontrola běží až na konci, takže se o chybě dozvíš později, než kdyby hlídal každý zápis. Vyvažuje to průběžná kontrola po každém *úkolu* uvnitř `/implement`, která je věcí plánu, ne hooku.

### Souhlas průběžné kontroly jde i vypsat a odebrat

**Rozhodnuto 2. 9. 2026.** Skript uměl souhlas jen vydat (`--allow`). Zjistit, pro které projekty platí, nebo ho odebrat, šlo jedině ruční prací v `~/.local/state/claude-verify/allowed/`.

**Rozhodnutí:** doplněny `--list` a `--revoke <project>`.

**Proč:** u bezpečnostního prvku je jednosměrnost provozní díra. Souhlas znamená „v tomhle repozitáři smí běžet jeho vlastní příkazy“ – když ho omylem dostane naklonovaný cizí repozitář, musí existovat cesta zpět, a to bez editace stavového adresáře naslepo. Že to není teoretické, ukázal první běh `--list`: vypsal souhlas pro testovací adresář, který už dávno neexistoval.

`--revoke` porovnává **obsah** souboru se souhlasem, ne hash zadané cesty. Ve worktree layoutu se souhlas ukládá pro adresář s `CLAUDE.md`, tedy `<container>/main`, takže hash zadaného kontejneru by ho netrefil. Ze stejného důvodu `--revoke` cestu nenormalizuje přes `cd`: odebrat se musí dát i souhlas pro adresář, který mezitím zmizel.

### Pomlčka v kontraktu příkazů znamená „neaplikuje se“

**Rozhodnuto 2. 9. 2026.** Kontrakt rozlišoval jen dva stavy: řádek je, nebo není. Chybějící řádek hlásí průběžná kontrola jako nezkontrolované – správně u projektu, který lint mít má a nemá ho; jenže u konfiguračního repozitáře bez typů a bez testů by ta hláška padala po každé odpovědi napořád.

**Rozhodnutí:** hodnota `-` znamená, že se krok v projektu vědomě neaplikuje. Hook ho přeskočí a mlčí.

**Proč:** trvale pravdivá a trvale neakční hláška je šum, a šum se přestane číst – i ve chvíli, kdy začne hlásit něco jiného. Rozdíl proti chybějícímu řádku je zachovaný schválně: díra v kontraktu se má ozvat, rozhodnutí ne.

**Zamítnuto – nechat řádky chybět a hlášku ignorovat:** naučilo by mě přehlížet výstup kontroly, což je přesně opačný návyk, než kvůli kterému kontrola existuje.

**Riziko:** pomlčkou se dá umlčet krok, který projekt mít má, jen ho ještě nemá. Proto pravidla v `~/Context/Coding/coding.md` požadují k pomlčce napsaný důvod pod seznam.

### Průběžná kontrola hledá kontrakt i v `.claude/CLAUDE.md`

**Rozhodnuto 2. 9. 2026.** Repozitář `~/.claude` má kořenový `CLAUDE.md` obsazený – je uživatelský a rozbaluje se do každé session v každém projektu, takže projektová metadata i kontrakt příkazů leží v `.claude/CLAUDE.md`. Hook tam nehledal, takže repozitář, který průběžnou kontrolu vynalezl, ji na sebe neměl.

**Rozhodnutí:** hledání rozšířeno o `.claude/CLAUDE.md`, ale **projektem zůstává kořen repozitáře**, ne adresář `.claude/`.

**Proč:** kdyby se projekt určoval prostým `dirname`, běžely by příkazy o adresář níž a `shellcheck ./*.sh` by nenašel nic. Cesta ke kontraktu a adresář, ve kterém se spouští, jsou dvě různé věci a od téhle změny je skript rozlišuje.

**Zamítnuto – zapsat `~/.claude` mezi výjimky a kontrolu tam nemít:** repozitář obsahuje šest shellových skriptů a `/review` na shell předepisuje `shellcheck`. Výjimka by znamenala, že jediné místo bez kontroly je to, kde se kontroly píšou.

### Explorativní útok je samostatný krok životního cyklu, a stojí až před nasazením

**Rozhodnuto 2. 9. 2026.** Testování bez předem daných kritérií – „spusť to a zkus to rozbít“ – bylo v původní diskuzi povýšené na třetí druh záruky vedle deterministických kontrol a posouzení modelem. Při přestavbě workflow z něj neimplementovalo nic: všechny tři vrstvy `/review` kód jen **čtou**.

**Rozhodnutí:** nový skill `/attack`, samostatný krok životního cyklu, zařazený jako krok 8 – **před `/release`, ne v uzavírání**.

**Proč samostatný skill a ne specialista v panelu `/review`:** ten by musel zvednout prostředí, což z levného kroku dělá drahý. `/review` má zůstat použitelný i nad obsahovým projektem a snést, aby běžel po každé feature.

**Proč až před nasazením:** první návrh ho dával mezi `/implement` a `/review` s tím, že reprodukovaný pád je tvrdší doklad než posouzení modelem. Uživatel to obrátil a má pravdu: `/review` je levný a čte diff, takže patří do opakované kadence, kdežto útok potřebuje běžící prostředí, celé toky a desítky minut. Nad rozestavěnou aplikací navíc hlásí hlavně nedodělanost, ne chyby. Správná kadence je tedy **`/review` často, `/attack` zřídka nad hotovým celkem**.

**Zamítnuto – vědomě to nedělat vůbec:** posouzení modelem a spuštění nejsou dvě míry téhož. Přehlédnutá větev je z kódu skoro neviditelná a v běžící aplikaci je to bílá stránka.

**Fuzzing a property-based testy do skillu nepatří** – jsou to testy, píšou se v `/implement` a běží v `test`. Zapsáno v `~/Context/Coding/quality.md`, *Tři druhy záruk, ani jedna nenahrazuje ostatní*.

**Nálezy z útoku nedostane ověřovatel.** Ověřuje se tvrzení, ne pozorování: každý nález musí mít reprodukční postup a ten se přehraje. Nepřehraje-li se, zahodí se.

**Tvrdá hranice:** útočí se výhradně na lokální instanci nad testovacími daty a nedá se přebít zadáním uvnitř běhu skillu. Destruktivní vstupy jsou smyslem té práce, takže spletený cíl je nevratný průšvih. Zátěžový test se nedělá vůbec.

**Cena:** krok se v praxi bude přeskakovat, protože je drahý a nemá tvrdý spouštěč. Proto se `/release` na jeho proběhnutí ptá stejně, jako se ptá na `/review`.

### První ostrý běh `/attack` a sedm oprav, které si vyžádal

**Rozhodnuto 2. 9. 2026.** Skill se poprvé pustil na `kdojekde`. Našel šest reprodukovatelných nálezů (autorizace a RLS obstály beze zbytku, XSS neprošlo), ale hlavní výnos byl v tom, co chybělo jemu samotnému.

**Co běh potvrdil:** příprava zastavil práci správně. Projekt jede v produkci proti jediné Supabase instanci, takže `next dev` na localhostu by psal reálným uživatelům. Izolace se vyrobila zvednutím lokálního stacku (Docker + supabase CLI) a útok proběhl nad testovacími daty.

**Sedm doplněných míst:**

1. **Prázdný diff na hlavní větvi** – výchozí rozsah nedával nic a skill neříkal, co dělat. `/review` to ošetřené má.
2. **Důkaz, kam instance opravdu míří** – hranice zakazovala produkci, ale nedávala postup. Nově se vyžaduje doklad z chování: identifikátor produkčního projektu se nesmí objevit v klientském bundlu a zápis musí být vidět v lokální databázi. Nestačí „nastavil jsem proměnné“ – konfigurace se skládá z vrstev a soubor v repozitáři může proměnnou z prostředí přebít.
3. **Obsah testovací databáze** – lokální stack obsahoval 177 profilů neznámého původu. Původ se teď ověřuje rozložením e-mailových domén a stářím záznamů; reálné domény znamenají zastavit.
4. **Dělba dat mezi agenty** – agenti běží nad jednou instancí a přepisovali si navzájem tentýž profil, takže popisovali stav, který nenastal. Každý dostává vlastní účty a záznamy.
5. **Prohlížeč se subagentům nedává** – `chrome-devtools` řídí jednu instanci Chrome. Vektory potřebující rozhraní zůstávají v hlavní session, subagenti dostávají to, co jde přes `curl` a databázi.
6. **Vektor *vykreslení*** – v tabulce chyběl, přestože je to klasika: uložit `<script>` a pak otevřít každé místo, kde se text zobrazuje. Doklad je odchycený `alert`, ne escapovaný HTML výstup – knihovna, které se předává HTML řetězec, ho spustí i z escapované odpovědi.
7. **Úklid zvednuté infrastruktury** – Fáze 6 řešila dev server, ne kontejnerový runtime a databázový stack, které si skill zapnul sám. Nově se na jejich zastavení ptá.

**Co se nezměnilo, protože se osvědčilo:** přehrávání nálezů místo ověřovatele. Všech šest se reprodukovalo, u dvou se ale reprodukce ukázala jinak, než agent tvrdil – jeden nález se po hydrataci sám opraví (dopad je 9,6 s špatných dat na pomalé síti, ne trvalý stav) a u druhého obrazovka uživatele částečně varuje. Bez vlastního přehrání by obojí šlo dál nadsazené.

### Ekonomika modelů: base v `~/.claude/standards/rules.md`, delta v každém skillu

**Rozhodnuto 2. 9. 2026.** Volba modelu byla jediný požadavek z úvodní diskuze, ze kterého se do výsledku nedostalo skoro nic: jména modelů se nevyskytovala nikde a jediný skill, který model určoval, byl `/review`. Přitom deleguje deset skillů.

**Rozhodnutí:** obecné pravidlo *Model a effort podle úkolu* do `~/.claude/standards/rules.md` (dnes `~/.claude/standards/delegation.md`), konkrétní volba na každém místě, kde se spouští subagent.

**Proč `~/.claude/standards/rules.md` a ne `~/Context/Coding/agentic.md`,** jak předpokládala položka v `~/Context/todo.md`: delegují i skilly, které s kódem nemají nic společného – `/oponent` nad strategickým dokumentem, `/report` při vzorkování dat, `/transcript` při přepisech. Doména `coding` by pravidlo schovala právě před polovinou míst, kde platí. Soubor `~/Context/Coding/agentic.md` se tím ruší jako plán, ne odkládá.

**Rozdělení podle toho, čí výstup je vstupem pro koho.** Chyba v návrhu nebo v ověření nálezu se násobí do všeho, co po ní přijde; chyba v mechanickém sběru se pozná hned. Proto `xhigh` na `/specify` Fázi 3b, `/breakdown`, ověřovatele v `/review` a útočníky v `/attack`, a `low` na Explore v `/consistency`, vytěžení transcriptu v `/end`, vzorkování dat a přepisy.

**Dvě opravy proti rešerši z úvodní diskuze**, která je po roce zastaralá:

- **„Sonnet jako výchozí“ neplatí.** Dnešní doporučení Anthropicu zní *„start with Claude Opus 5 for most workloads“*. Tabulka proto nemluví o jménech, ale o rolích (nejlevnější / výchozí model session / nejsilnější), a jména uvádí jen jako dnešní příklad s odkazem na dokumentaci.
- **Effort je primární páka na náklady, ne výměna modelu.** Pět úrovní, výchozí `high`; dokumentace k Opusu doporučuje `low` a `medium` používat *liberally*, a `low` má jako typický případ uvedené doslova „subagents“. Odtud pravidlo **effort lad dřív než model**: eskalace je `high` → `xhigh` → `max` → teprve pak silnější model. Haiku effort nepodporuje vůbec.

**Nejvyšší tier není výchozí volba pro těžkou práci.** Fable je dvojnásobně drahý než Opus a pomalejší; dokumentace ho doporučuje *„when your evals on Opus 5 at higher effort still fall short“*. V `/attack` je proto uvedený jako druhý krok eskalace, ne jako výchozí model útočníků.

**Zamítnuto – `/breakdown` na levnějším modelu.** Uživatel to navrhl s tím, že „výroba dokumentace“ je mechanická. Není: plán řídí veškerou práci pod sebou a špatně nařezaný úkol se projeví až u posledního kroku. Odpovídá tomu i vestavěný režim `opusplan` (silný model plánuje, levnější provádí) a doporučení trhu. Uživatel po vysvětlení souhlasil.

### Otisk stavu v průběžné kontrole musí zahrnovat obsah, ne jen jména

**Rozhodnuto 2. 9. 2026.** Hook si pamatuje otisk stavu, nad kterým už kontrola prošla, aby ji nepouštěl dvakrát nad týmž. Otisk se skládal z `HEAD` a `git status --porcelain`. Jenže porcelain vypisuje **jména a příznaky, ne obsah**: `" M soubor"` vypadá stejně pro první i desátou úpravu téhož souboru.

**Důsledek:** jakmile byl soubor jednou rozpracovaný a kontrola nad ním prošla, šlo ho libovolně rozbít a hook odpověděl „tenhle stav už prošel“ a pustil dál **bez spuštění čehokoliv**. V běžné práci se tentýž soubor edituje pořád dokola, takže kontrola po první zelené kontrole prakticky mlčela. Nalezeno při závěrečné kontrole vlastních oprav, doloženo experimentem.

**Rozhodnutí:** otisk nově zahrnuje `git hash-object` každého souboru, který porcelain vyjmenoval.

**Strop 200 souborů:** nad ním by hashování stálo víc než kontrola sama, takže se otisk znehodnotí a kontrola se pustí pokaždé. Selhání směrem k „radši zkontroluj“, ne k „radši pusť dál“.

**Zamítnuto – hashovat `git diff HEAD`:** nepokrývá untracked soubory, tedy přesně nově založené soubory, které se během práce nejvíc mění.

### Krok, který nejde spustit, není padající kontrola

**Rozhodnuto 2. 9. 2026.** Hook hlásil chybějící nástroj (`command not found`, návratový kód 127) stejně jako padající test: „Průběžná kontrola není zelená, oprav to.“ Jenže opravovat není co – kód je v pořádku a chybí prostředí. Model pak buď opravuje nevinný kód, nebo ohne kontrakt, aby kontrola zmlkla.

**Rozhodnutí:** návratové kódy 126 a 127 se hlásí zvlášť („neopravuj kód, oprav prostředí nebo kontrakt“) a **odpověď neblokují** (exit 1 místo 2).

**Proč to neblokuje:** rozbité prostředí model neopraví a blokování by ho jen hnalo do slepé uličky. Přesto se stav **neuloží jako zelený** – jinak by kontrola po nápravě prostředí mlčela, protože otisk už zná.

Inspirováno rozlišením *„a failure status is information, not an error“* z `claude-leverage` Filipa Podstavce.

### `~/.claude` má meta-testy místo pomlčky u `test`

**Rozhodnuto 2. 9. 2026.** Kontrakt měl `- test: -` s odůvodněním, že konfigurační repozitář nemá spustitelnou jednotku. Průzkum `claude-leverage` ukázal, že to není pravda: skilly jsou text, který nikdo nespouští, takže se jejich vady projeví až za běhu a tiše.

**Rozhodnutí:** `tests/test_skills.py` – hlídá hlavičky skillů, shodu `name` s adresářem, režimy popsané v těle proti `argument-hint`, existenci odkazovaných souborů, odkazy na kroky životního cyklu místo na jejich vnitřky, sekci *Co skill nedělá* u kroků životního cyklu a zastoupení v README.

**Jen stdlib, `unittest` místo `pytest`:** kontrola, která si žádá instalaci balíčku, se v cizím prostředí neprojeví jako nález, ale jako rozbitý nástroj – a ten se podle rozhodnutí výš neblokuje, takže by tiše nikdy neběžela.

**Cena:** první běh našel tři reálné vady (chybějící `argument-hint` u `/attack`, slovní místo parametrické určení úrovně `/code-review` v `/implement`, třetí zapomenutý odkaz na `/code-review` v `/oponent`) – tedy přesně to, co ruční revize třikrát přehlédla.

### Levný model se vyplatí jen tam, kde se jeho chyba pozná levně

**Rozhodnuto 2. 9. 2026.** Při zavádění tabulky volby modelu jsem poslal vytěžení transcriptu v `/end` na nejlevnější model s odůvodněním „je to výtah podle seznamu, ne posouzení“. **Byla to chyba a projevila se hned:** výstup obsahoval tvrzení, která byla prokazatelně mimo, musel se zahodit a práce se dělala znovu. Uživatel to zachytil na prvním ostrém běhu.

**Rozhodnutí:** k tabulce přibylo kritérium, které tam chybělo. Před nasazením levného modelu se ptám: *poznám špatný výstup, aniž bych šel ke zdroji?* · *násobí se jeho výstup do další práce?* · *co se stane, když to udělá špatně a nikdo si nevšimne?*

**Proč:** vytěžení dlouhé konverzace vypadá mechanicky, ale agent musí poznat, která dohoda později přestala platit a co je korekce. Chybu v tom nepoznáš jinak než tím, že si transcript přečteš sám – tedy uděláš práci, kvůli které jsi agenta poslal. **Úspora je tedy nulová v lepším případě a záporná v horším:** zahozený výtah stojí dvakrát, nezahozený je horší, protože nová session pak staví na dohodě, která neplatí.

**Přeřazeno z nejlevnějšího na výchozí model:** vytěžení transcriptu v `/end` (`medium`), přepisy v `/transcript` (`low` – vymyšlená věta v přepisu vypadá stejně věrohodně jako správná a nepozná se jinak než poslechem), průzkumník v `/review` (`low` – jeho mapa jde do zadání všech rolí naráz, takže se chyba násobí pětkrát). **Ponecháno na nejlevnějším:** vzorkování dat v `/report`, kde je špatný popis sloupců vidět okamžitě.

**Obecné poučení:** „mechanická práce“ ve smyslu tohohle pravidla není nudná práce, ale práce, u které je **zjevné, že je hotová špatně**.

### Tři kritéria, kdy se delegace vyplatí i za vyšší cenu

**Rozhodnuto 2. 9. 2026.** Z průzkumu `claude-leverage`. Delegace subagentovi je proti běhu v hlavní session obvykle **dražší**, protože agent si musí načíst kontext, který hlavní session už má. Vyplatí se přesto, když platí aspoň jedno: **vynucený tvar výstupu** (vrací strukturu, ne souvislý text), **izolace kontextu** (read-only kontrolor se nemůže stát opravářem uprostřed kontroly – celá třída chyb, která jinak vzniká), nebo **neamortizovatelná práce** (jeden vstup, jeden výstup, nemá z čeho těžit rozehraný kontext).

Neplatí-li ani jedno, patří práce do hlavní session. Zapsáno v `~/.claude/standards/delegation.md`, *Model a effort podle úkolu*; doplňuje dřívější pravidlo, že rozeslání práce agentům šetří kontext, ne tokeny.

### Hodnotu, kterou čte stroj, nepíšeme z kontextu

**Rozhodnuto 2. 9. 2026.** Skilly zapisovaly datum do `decisions.md` a `CLAUDE.md` podle věty „vezmi ho z `Today's date is …` v system-reminderu“.

**Rozhodnutí:** takové hodnoty se **vyrábějí příkazem** (`date +%F`, `git rev-parse --short HEAD`) a instrukce ten příkaz jmenuje, místo aby popisovala, co má být uvnitř. Zapsáno v `~/.claude/standards/rules.md`, *Hodnotu ani výpočet nepiš z hlavy – nech je vyrobit příkazem*.

**Proč:** zapamatovaná hodnota se tiše rozejde se skutečností a nikdo si toho nevšimne, protože vypadá správně. Datum o dva měsíce vedle nikoho netrkne, ale filtr nebo řazení nad ním dá špatný výsledek. U hodnoty vyrobené příkazem je nejhorší možný výsledek to, že příkaz selže – a to je vidět.

**Odkud:** z průzkumu `claude-leverage` Filipa Podstavce, kde je pravidlo zdůvodněné konkrétní chybou – obsah souboru a jeho `mtime` se rozešly o dva měsíce.

**Rozšířeno 18. 12. 2026 o výpočty v textu pro člověka.** Pravidlo „model nepočítá z hlavy, číslo spočítá skript“ do té doby stálo jen ve znalostech webové analytiky, i když se stejně týká součtu na faktuře, procenta na slajdu nebo „o třetinu víc“ v článku. Protože se týká víc oblastí, přestěhovalo se jeho obecné jádro sem a analytika si nechala jen svou část (dotaz do databáze, sémantická vrstva). **Zavrženo:** samostatné pravidlo vedle tohoto, protože dvě pravidla o skoro téže věci by se časem rozešla. Podnětem byl kolující návrh pravidla „všechna čísla spočítá SQL, agent je jen okomentuje“; podmínku „SQL“ jsme nepřevzali, protože rozhoduje, že číslo spočítá kód, který jde znovu pustit, ne jazyk, ve kterém je napsaný.

### Čtyři průchody `/consistency` za sebou a co z toho plyne

**Rozhodnuto 2. 9. 2026.** Konzistenční audit `~/.claude` proběhl **čtyřikrát po sobě** na výslovné přání uživatele. Nálezy: **14 → 8 → 10 → 5**, celkem 37, všechny vypořádané.

**Zásadní pozorování: většina nálezů každého kola vznikla opravami z kola předchozího.** Druhý průchod 7 z 8, třetí 8 z 10, čtvrtý 1 z 5.

**Třetí průchod našel víc než druhý**, což vyvrátilo odhad, že to konverguje. Důvod: druhý průchod skončil velkým novým blokem textu, a **čerstvě napsaný text má vad nejvíc**. Odtud pravidlo, které stojí za zapamatování: **největší riziko nese poslední oprava, ne původní stav.** Teprve čtvrté kolo konvergovalo – a jen proto, že předchozí opravy byly pět jednovětých změn.

**Praktický závěr:** po velké opravě má smysl pustit audit znovu; po drobné ne. Pátý průchod se nedoporučil, protože by hledal hlavně sám sebe.

**Doplněno 2026-09-04:** dva průchody nad vznikem normy tvaru skillu přidaly do řady další bod – **4 z 5** nálezů druhého kola vyrobily opravy z kola prvního. Řada je tedy 7 z 8, 8 z 10, 1 z 5, 4 z 5. Nejlépe to ilustruje číslo, které zestárlo **vlastní opravou**: text tvrdil „deset skillů opisuje přípravu“, což bylo změřené správně – jenže táž session pak upřesnila detekci z hledání slova „Příprava“ na přítomnost `Fáze 0`, čímž do množiny přibyly dva skilly a platná hodnota se stala dvanáct. **Nebyla to chyba měření, ale posun sémantiky pod ručně zapsaným číslem** – proto se od té doby k takovým číslům v textu připisuje, čím se dají vyrobit.

**Doplněno 2026-09-11:** dva průchody `/consistency full` nad `~/Context` (121 souborů) přidaly do řady bod **6 z 12** – tedy polovinu, ne většinu. Řada je teď 7 z 8, 8 z 10, 1 z 5, 4 z 5, 6 z 12. **Nižší podíl má vysvětlení a to je samo poučné:** zbylých šest nálezů druhého kola nevzniklo opravami z prvního, ale tím, že **první kolo jednu třídu kontrol vůbec nepustilo** – ověřovalo existenci souborů, ne existenci sekcí, na které se odkazuje jménem (`` `soubor.md`, *Název sekce* ``). Druhý průchod jich prověřil 164 a sedm nesedělo.

**Plyne z toho, že opakovaný průchod neslouží jen k úklidu po předchozím kole.** Najde i to, co předchozí kolo nekontrolovalo – a to je důvod pustit ho i tam, kde se nic velkého nepřepisovalo. Praktický závěr výš tím není zrušen, jen doplněn: po velké opravě znovu proto, že čerstvý text má vad nejvíc; po jakémkoli průchodu proto, že druhé kolo hledá jinak.

**Nejpoučnější nález:** při opravě „kontrola nemá vlastníka“ se do tabulky v `~/Context/Coding/coding.md` doplnil sloupec *Kdo ji zapíná* – a u tří kontrol se vlastník **napsal, aniž se ověřilo, že to dělá**. Vznikl tím **horší stav než původní**: dřív byla díra vidět, potom vypadala zalepeně. Odtud věta v `~/Context/Coding/coding.md`: *„Kontrola bez sloupce vpravo je dekorace.“*

**Druhý nejpoučnější:** `/project` měl u metrik složitosti napsáno „u existujícího projektu je nastav jako varování“ – jenže varování `lint` neshodí, takže se kontrola nikdy nepustí. Byl to **návod, jak tiše obejít vlastní kontrolu**, napsaný dvacet minut po jejím zavedení. Změkčení prahu teď vyžaduje souhlas člověka a zápis do `docs/decisions.md`.

**Dílčí rozhodnutí z těch čtyř průchodů:**

- **`/oponent` zůstává v README uvnitř životního cyklu**, jen označený jako volitelný krok mimo ni. *Zamítnuto – přesunout ho mezi skilly mimo životní cyklus:* utrhlo by ho to od kroků, ke kterým věcně patří (posuzuje dokument z `/specify` a `/breakdown`).
- **`permissions.allow` rozšířen o `Bash(date:*)` a `Bash(shellcheck:*)`.** Návrh přišel od subagenta a **oprávnění se na návrh agenta nemění automaticky** – agent není oprávněný rozhodovat o uživatelových oprávněních, takže o tom rozhodl uživatel. Oba nástroje jsou read-only bez vedlejších účinků a `date` se po zavedení pravidla výš volá běžně.
- **Zdůvodnění opakovaného auditu závislostí žije jen v `/release`**, `/review` na ně odkazuje – tentýž argument byl napsaný dvakrát vlastními slovy, což porušovalo *Single source of truth*.
- **`/end` a `/project` mají „Další krok“ podmíněně** („nasazuje-li se“, „zakládá-li se něco nového“) – na rozdíl od ostatních kroků životního cyklu u nich následník jednoznačný není.

### `/end` ve worktree větve jen konstatuje, nenabízí merge

**Rozhodnuto 3. 9. 2026.** Závěrečný verdikt `/end` zněl *„můžeš ji opustit nebo zkompaktovat“*. Ve worktree layoutu to neodpovídá na otázku, kterou má člověk v hlavě – totiž co s tou větví –, a zároveň nabízí odchod jako jedinou cestu, přestože zápis do souborů neznamená hotovou práci.

**Rozhodnuto:** ve worktree větve verdikt navíc řekne, že větev zůstává otevřená a dá se pokračovat, zkompaktovat, nebo ji dokončit. **A tím to končí.**

**Zamítnuto – nabídnout merge přes `AskUserQuestion`:** vypadá to jako služba, ale je to pobízení k akci, o kterou nikdo nežádal. `~/.claude/standards/worktree.md`, *Větev žije, dokud uživatel neřekne jinak*, říká, že se merguje **jen na výslovný pokyn**; předložit tlačítko „dokončit větev“ na konci každého úklidu ten pokyn fakticky vyrábí.

**Zamítnuto – vypsat hotovou sekvenci příkazů k překopírování:** táž námitka o stupeň slabší, a navíc to zaplňuje závěr skillu blokem, který se ve většině běhů nepoužije.

**Zamítnuto – předvyplnit příkaz do vstupního řádku:** to byl původní požadavek, ale skill ani hook do vstupu terminálu zapsat neumí a předstírat opak by bylo horší než to přiznat.

**Poznatek:** ta otázka odhalila, že `worktree.md` mezitím přišel o šest kapitol včetně *Dokončení větve* – smazal je omylem úklid autopromptu (viz `~/.claude/standards/rules.md`, *Mazání ověř diffem, ne grepem*, které z toho vzniklo). Doména tedy neměla čím podepřít ani větu o dokončení větve. Obnoveno commitem `7d3de17`.

**Obměny hotového verdiktu** (doklad přestěhovaný ze `skills/skills.md`). Zpřesněno 17. 9. 2026, když se u `/end` ukázalo, že doslovné čtení „dvou vět“ verdiktu by vynutilo buď mlčet o mergi, nebo tvrdit nehotovost u zapsané session. Norma proto připouští obměny hotového znění podle místa, kde skill běží, pokud všechny tvrdí totéž; obměna, která hotovost zpochybňuje, je zakázaná třetí varianta.

### Strop deseti položek ve slovníku `/transcriptu` zrušen, protože ho měření vyvrátilo

**Rozhodnuto 4. 9. 2026.** `SKILL.md` od 3. 9. tvrdil, že do promptu pro whisper patří **nejvýš deset položek**, protože „účinnost initial promptu klesá s pořadím položky“ a delší seznam to důležité naředí. Doloženo to bylo dvěma běhy: osmipoložkový slovník trefil sledované jméno 6× ze 6, jednadvacetipoložkový 0 ze 4.

**To porovnání ale míchalo dvě proměnné** – v prvním seznamu bylo jméno na třetí pozici, v druhém na páté. Sedm nových běhů nad touž nahrávkou s pevnou pozicí ukázalo, že **délka vliv nemá**: 8 → 5/5, 12 → 4/5, 16 → 4/5, 21 → 5/5.

Efekt sám reálný je – jeden jednadvacetipoložkový seznam dá 5/5, jiný 0/5 nad tímtéž zvukem –, ale ani pozice (přesun na třetí pozici: 1/5), ani psaní velkých písmen (0/5) ho nevysvětlují. **Příčina zůstala neizolovaná** a je vedená v `todo.md`.

**Zamítnuto – nechat strop a jen přiznat, že je zvolený:** pravidlo, jehož jediné odůvodnění bylo vyvráceno, není opatrné, ale falešné. Kdo by ho četl, řídil by se jím a nevěděl proč.

Místo něj platí jediná doložená mez, a ta je technická: whisper ořízne prompt na `n_text_ctx/2`, tedy 223 tokenů, a **zahodí přitom jeho začátek**, ne konec. U češtiny je to zhruba 38 termínů (změřeno: 21 termínů = 123 tokenů).

### Přebírání commitů mezi souběžnými session řešeno pravidlem, ne mechanismem

**Rozhodnuto 4. 9. 2026.** Session pracující na `/project` dvakrát commitla `git add -A` a smetla s sebou rozpracované změny druhé session v jiném skillu. Obsah se neztratil, ale zpráva u jednoho commitu popisuje diff, který v něm není, a `git blame` odkazuje na zdůvodnění týkající se něčeho jiného. Pushnutá historie se pak už opravit nedá.

Zvoleno **pravidlo v `~/.claude/standards/rules.md`** (*Commituj jmenované cesty, ne `-A`*).

**Zamítnuto – pre-commit hook, který `-A` odmítne:** neuměl by rozlišit legitimní `git add -A` v session, která je nad repozitářem sama, což je většina běhů. Hook, který brání běžné operaci, se obchází.

**Otevřená slabina, kterou je potřeba přiznat:** `~/.claude/standards/rules.md` sám o kus výš tvrdí, že *kde má hranice držet, tam k ní patří mechanismus – jinak je to přání*. Tohle je přání. Incident přitom způsobil model, který instrukce měl a stejně `-A` použil, takže pravidlo řeší jen ten případ, kdy si ho někdo přečte a vzpomene si. Lepší mechanismus zatím nikdo nenavrhl.

### Fáze skillů se číslují plochou řadou, písmena jen pro příbuzné podkroky

**Rozhodnuto 4. 9. 2026.**

**Problém:** `/end` měl fáze 0, 1, 1b, 2, 2b, 3, 4, 4b, 5. Písmenné podfáze vypadaly jako rozpad jednoho kroku na tematicky příbuzné části, ale nebyly – vznikly tím, že se mezi hotová čísla postupně vkládaly samostatné kroky a přečíslovat celý skill se pokaždé nechtělo. Fázi `1b` (nevypořádaná témata) nespojovalo s `1` (rekonstrukce session) nic víc než s `2`.

**Rozhodnutí:** **plochá vzestupná řada bez písmen.** Písmenná podfáze je legitimní jen tam, kde skutečně sdružuje tematicky příbuzné podkroky téhož kroku – jako `/specify` s `3a` (Produktová specifikace) a `3b` (Návrh řešení), kde jde o dva výstupní dokumenty jednoho zadání. Ty se proto nechaly být.

**Proč:** číslování je struktura, kterou čtenář bere jako tvrzení o vztazích. Když `1b` neříká nic o vztahu k `1`, číslování lže. Přečíslovat celý skill je jedna dávka náhrad, po které je drahá kontrola křížových odkazů.

**Vedlejší nález:** to pravidlo tehdy nekryla žádná kontrola – `test_odkazy_na_sekce_miri_na_existujici_nadpis` matchuje jen odkazy s uvedenou cestou k souboru, kdežto vnitroskillové „vezmi to do Fáze 7“ cestu nemá. Doloženo mutačním testem: `Fáze 7` přepsaná na `Fáze 77` prošla všemi 35 testy. Proto vznikl `test_vnitroskillove_odkazy_na_faze_miri_na_existujici_nadpis`, který **odkazy na vlastní fáze už hlídá**. Nekrytý zůstává cizí odkaz bez cesty (`` `/review`, Fáze 0.1 ``) – nechytne ho ani jeden z obou testů.

**Zamítnuto – nechat písmena jako stopu, že fáze přibyla později:** kdy co vzniklo, drží git; do číslování to nepatří a čtenáři je to k ničemu.

**Zamítnuto – srovnat na plochou řadu i `/specify`:** jednodušší pravidlo bez výjimky, ale zahodilo by informaci, že ty dva kroky patří k sobě. Výjimka je tu levnější než ztráta významu, protože má ostré kritérium: písmena jen když by jinak jeden krok musel vyrábět dva samostatné výstupy.

**Konec jediného doloženého případu** (doklad přestěhovaný ze `skills/skills.md`). `/specify` s `3a` (produktová specifikace) a `3b` (návrh řešení) zanikl 20. 9. 2026 rozdělením na `/specify` a `/architect` – dva samostatné výstupy se ukázaly být dva kroky, ne jeden krok o dvou půlkách. Kritérium pro písmennou podfázi v normě zůstává pro případ, který znovu nastane, ale bez příkladu, protože si ho čtenář nemá kde ověřit.

### Tvar skillu má normu, `/skill` je proti ní jen instalátor

**Rozhodnuto 4. 9. 2026.** Tvar vlastních skillů nebyl zapsaný nikde. Vznikl jednou a pak se patnáctkrát opsal, takže to byl zvyk, ne standard – a při návrhu skillu `/skill` se z něj málem stala norma jen tím, že by se opsal ještě jednou. Nezávislé posouzení proti [Anthropicovým *Skill authoring best practices*](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) a `superpowers:writing-skills` rozdělilo dosavadní tvar na tři hromádky. **Obstálo:** *Co skill nedělá* s **jmenovaným** sousedem (venku existuje jen obecné „when NOT to use“), jednoznačný závěrečný verdikt (jejich *verifiable output*) a ověřovatel, jehož úkolem je nález vyvrátit (venku nemá obdobu). **Neobstálo:** příprava opsaná ve dvanácti skillech a monolitická délka bez progresivního odhalení – žádný skill nepoužíval vedlejší soubory pro text, `/review` měl 591 řádků proti doporučeným 500. **Chybělo:** sekce s častými chybami (0 z 15) a ověřování funkce místo tvaru.

**Vyvráceno měřením:** tvrzení, že číslování fází je rituál bez funkce, neplatí – `/attack` odkazuje na „`/review`, Fáze 0.1“ napříč skilly a `/project` má 32 vnitřních odkazů na svoje kroky. Je to adresovací mechanismus a zůstává.

**Rozhodnutí:** vznikla `~/.claude/skills/skills.md` (norma tvaru), `~/.claude/skills/preflight.md` (sdílený začátek běhu) a skill `/skill` se čtyřmi režimy – `create`, `extract`, `update`, `delete`. Norma je **čistý standard**, postup drží skill; je to týž vztah jako `structure/structure.md` ↔ `/project`. Vynucení je v `tests/test_skills.py` jako **seznam, který musí přesně sedět**: skill mimo normu v `MIGRACE` nesmí chybět ani přebývat, takže opravený skill, který ze seznamu nezmizí, test shodí stejně jako regrese. Dnes je v seznamu všech patnáct starších skillů; převod je vědomý běh `/skill update`, ne vedlejší efekt jiné práce.

**Norma je ve veřejném `~/.claude`, ne v tomhle repozitáři.** Padl návrh dát ji do `context/claude/skills.md`. Rozhodlo hraniční pravidlo z `CLAUDE.md`: *„`~/.claude`: konfigurace Claude Code, hooks, skilly – vše, co se hodí ostatním pro inspiraci“*, a týž argument, kterým zůstal veřejný životní cyklus projektu – veřejný repozitář existuje proto, aby ty skilly sloužily jako vzor, a norma, která je tvaruje, k nim patří. Praktický důvod navíc: sdílená příprava musí být veřejný tak jako tak, protože ho skilly čtou za běhu; rozseknout normu a její runtime kus přes hranici repozitářů by bylo přesně to, co `CLAUDE.md` označuje za chybu designu. Obojí sedí v `skills/`, ne v kořeni – kořen zůstane čistý a sdílená příprava nepatří žádnému jednomu skillu.

**Nové pravidlo *Skládej, nepiš znovu*.** Než se napíše krok, zjistí se, jestli ho neumí vestavěný skill, plugin nebo hook. Skill se dělí na **rozhraní** (nemění se tiše), **vlastní obsah** a **vnitřek** (delegace, vyměnitelná kdykoliv); vnitřek se přiznává v sekci *Jak je to postavené uvnitř*. Delegace se zadává **kontraktem výstupu, ne seznamem kroků**, aby upgrade cizího nástroje nerozbil volání. Ta praxe u `/breakdown` a `/implement` existovala už předtím, ale nebyla nikde jako pravidlo – a proto se nepropagovala; při návrhu `/skill` ji musel navrhnout uživatel, model na ni sám nepřišel. Je to týž mechanismus jako u přípravy a u častých chyb: **praxe bez normy se nešíří.**

**Zamítnuto – `/skill` nepsat vůbec a spolehnout se na `skill-creator` plus řádek v `CLAUDE.md`:** norma by se prosadila i tak (`~/.claude/standards/rules.md`, *Přednost pravidel*: projektový `CLAUDE.md` přebíjí šablonu skillu) a ušetřilo by to celý soubor. Padlo to na tom, že revize patnácti skillů proti normě a zrušení skillu se všemi stopami neumí nikdo zvenčí, a hlavně na tom, že obálka nic nestaví znovu – jen skládá. Řádek v `.claude/CLAUDE.md` přesto vznikl, protože platí pro **každou** cestu ke změně skillu, nejen pro `/skill`.

**Zamítnuto – převzít tvar od `writing-skills` nebo `skill-creatoru`:** oba mají vlastní osnovu (`## Overview / When to Use / Core Pattern`) a obě se od téhle liší. Tvar je proto vždycky z normy; cizí nástroje se volají na **měření a vytěžení**, ne na rozhodnutí, jak má skill vypadat. Zbývá riziko, že si při vyvolání prosadí svou – proto se jim tvar předává výslovně a proto je `improve_description.py` povinný u skillu, jehož jméno se s cizím překrývá.

**Zamítnuto – vypnout `skill-creator` a `superpowers:writing-skills`:** bylo to druhé z nabízených řešení kolize tří skillů o týž spouštěč („udělej mi skill na X“ bez lomítka) a proti obálce fakticky padlo – oba pluginy se staly jejím **vnitřkem**, takže vypnout je znamená `/skill` vykuchat. Kolizi řeší to, že `/skill` je jediné vstupní dveře; zbytkové riziko se měří přes `improve_description.py`. Zapsáno proto, aby se za půl roku nenavrhlo znovu jako řešení téže kolize.

**Zvážen a nepřijat protinávrh: metodiku srovnávacího běhu a tlakových scénářů převzít do `skills.md` a `writing-skills` nevolat vůbec.** Motivace byla reálná – ten plugin má vyloženě **konkurenční osnovu skillu** (`## Overview / When to Use / Core Pattern`), která při vyvolání nateče do kontextu vedle normy. Nepřijalo se to proto, že opsané cizí know-how se s originálem rozejde a nikdo si toho nevšimne, kdežto delegace zastará viditelně. Riziko se místo toho snižuje dvěma způsoby: tvar se pluginu **předává výslovně** a jeho doporučení k tvaru se ignorují, a při prvním ostrém běhu `/skill` se ověří, jestli si svou osnovu neprosadí navzdory zadání. Prosadí-li, je to důvod delegaci zúžit nebo zrušit.

**Podklad k výčtu nástrojů MCP v `allowed-tools`** (přestěhovaný ze `skills/skills.md`). Pravidlo vyjmenovat konkrétní nástroje místo `mcp__server__*` se opírá o oficiální plugin `plugin-dev`, který zástupný znak označuje za anti-pattern.

### Tři opravy normy z prvního auditu `/consistency`

**Rozhodnuto 4. 9. 2026.** Audit nad dnešní prací našel čtyři nálezy; jeden byl mechanický (popis testů v `.claude/CLAUDE.md` nezmiňoval novou třídu), tři měnily normativní text.

**`~/.claude/standards/rules.md` nevěděl o `skills.md`.** Oba soubory mají rozřazovací test *„co sem nepatří“*, ale jen jednosměrně: `skills.md` posílá obecná pravidla do `~/.claude/standards/rules.md`, kdežto `~/.claude/standards/rules.md` neměl bod, který by pravidlo platné pro **všechny** skilly poslal opačným směrem – jeho bod o konkrétním skillu na to nesedí, takže by propadlo na reziduální *„nic z toho → patří sem“*. Přesně to se dnes málem stalo normě samotné. **Rozhodnutí:** přibyl bod 2 *„Platí obecně pro skilly? → `~/.claude/skills/skills.md`“*, zbytek přečíslován; ověřeno, že na čísla bodů toho testu nikde nic neodkazuje.

**Norma nepočítala s přílohovými sekcemi.** Předepisovala `## Časté chyby` před závěrečnou fází, jenže skill s vlastními režimy (`/skill`) má za závěrem ještě samostatné sekce. **Rozhodnutí:** pořadí platí pro **hlavní průběh**; přílohové sekce (režimy, katalogy) stojí za závěrem a `## Časté chyby` úplně naposled. U lineárního skillu se nic nemění. **Zamítnuto – přesunout `Časté chyby` v `/skill` před závěr:** doslovně by to normu splnilo, ale sekce by stála před režimy, jejichž chyby také popisuje.

**Závěrečný verdikt přestal předstírat doslovnost.** Norma dávala jednu literální větu, `/skill` po sobě žádal „doslova ve tvaru z normy“ – jenže napříč pěti skilly existovaly čtyři varianty, protože **čeština žádá shodu s rodem toho, co je hotové** („Plán hotový není“ × „Hotové to není“). Doslovnost tedy byla nesplnitelná, ne nedodržená. **Rozhodnutí:** norma dává **vzorec** (první věta říká hotovo a čím pokračovat, druhá jmenuje konkrétně, co brání, mezi nimi nic), doslovné je znění uvnitř jednoho skillu. Skill s vlastním koncem pro některý režim smí mít druhou dvojici splňující týž vzorec.

**Vynucení dorovnáno.** Audit odhalil, že kontrola souladu s normou hlídala jen **přítomnost** sekcí, ne jejich pořadí – nové pravidlo o přílohách by tedy nikdo nevynutil a norma by tvrdila víc, než umí. Kontrola pořadí proto přibyla do `SouladSNormou.vady_poradi()` a je ověřená mutačním testem v obou směrech. Je to táž vada, kterou norma vyčítá staré sadě testů: *vynucený tvar, nevynucená funkce* – tentokrát na vlastním nástroji.

**Režimy se jmenují jednoslovně a anglicky** – `create`, `extract`, `update`, `delete` – místo původních českých „revize“, „ze-session“, „zrušit“. Výchozí `create` se vyjmenovává explicitně, aby ho šlo napsat i tam, kde je jinak implicitní, a aby byl vidět v `argument-hint` i v popisu. Česká podstatná jména v běžném textu („výsledek revize“) zůstávají česky: anglicky je **jméno režimu**, ne řeč o něm. Zapsáno proto, že zdůvodnění jinak žilo jen v commit messages, a to je přesně ten případ, na který míří `~/.claude/standards/rules.md`, *Rozhodnutí zapisuj i s cestou k nim*.

### Ze čtyř navržených nových skillů zůstaly dva, `/measure` se zobecnil na `/audit`

**Rozhodnuto 4. 9. 2026.** Průchod dnešní session vytipoval čtyři kandidáty na nové skilly: `/measure` (revize měření u klienta), `/slides` (prezentace podle `Design/slides.md`), `/nabidka` (konzultační nabídka z `Brand/` + `Speaking/` + `Organizations/`) a `/research` (podložené rešerše). Kritérium výběru bylo jednotné: **doménová znalost už existuje, chybí jen proces, který ji řídí.**

**Rozhodnutí:** do `todo.md` jdou `/research` a `/invoicing` (nový, v původním výběru nebyl), a místo `/measure` **parametrizovaný `/audit <domain>`** – parametrem se řekne, proti kterému návodu z `~/Context/` se audituje. `/slides` a `/nabidka` zamítnuty.

**Proč `/audit` místo `/measure`:** skill vázaný na jednu doménu by se musel psát pro každou znovu, kdežto parametrizovaný je *generic-base + delta* (`~/.claude/standards/rules.md`). Potřeba přitom zůstává táž – `Analytics/` je nejhotovější doménová znalost a jako jediná nemá skill, takže existuje jako checklist, který nikdo nevyvolá ve správný moment.

**Vymezení, bez kterého by to byla duplicita:** `/review` má mezi rolemi „soulad s doménovými znalostmi“, ale měří **vlastní práci na projektu**; `/audit` měří **cizí věc** – klientský web, měřicí nastavení, převzatý text. Rozdíl je v předmětu, ne v metodě, a musí být v `Co skill nedělá`.

**Zamítnuto – `/slides`:** `Design/slides.md` a `Training/training.md` sice leží nevyužité a promítaný obsah se dělá opakovaně, ale vestavěné `document-skills:pptx` a `design` pokrývají řemeslo a zbytek je úsudek nad jedním konkrétním obsahem, ne opakovaný proces.

**Zamítnuto – `/nabidka`:** podklad je kompletní (`Brand/`, `Speaking/`, `Organizations/`) a napříč komunitou je to nejčastější neprogramátorský use-case Claude Code, ale nabídka je pokaždé jiná a její hodnota stojí na úsudku, který se nedá zapsat do postupu.

**U `/research` zůstává otevřená otázka**, jestli to není spíš fáze uvnitř `/compose` – krok, který nikdo nezavolá, je horší než žádný. Zapsáno v `todo.md` jako první věc k rozhodnutí, ne jako detail k dořešení.

### Režimy skillů se jmenují anglicky a lícují napříč skilly

**Rozhodnuto 4. 9. 2026.** Skill `/skill` dostal režimy `create`/`extract`/`update`/`delete`, ale `/project` měl pro **tutéž věc** – dorovnání na dnešní podobu standardů – režim pojmenovaný česky „revize“. Nová norma přitom žádá jeden termín pro jednu věc napříč skilly, takže si to odporovalo hned první den.

**Rozhodnutí:** do `~/.claude/skills/skills.md` přibylo pravidlo, že **jméno režimu je token, ne věta**: anglicky, jedním slovem, malými písmeny, a co dělá totéž, jmenuje se stejně. Ustálená sada je `create`, `update`, `delete`, k ní podle potřeby další jednoslovné (`extract`, `full`). Výchozí režim se vyjmenovává taky, aby ho šlo napsat explicitně. **Platí i pro režimy, které se rozpoznávají samy** a nepředávají se argumentem – uživatel je vidí ve výpisu a pojmenovává je v řeči stejně.

`/project` se podle toho přejmenoval: *nový projekt* → `create`, *existující projekt* → `adopt`, *revize* → `update`.

**Proč anglicky:** české „revize“ se skloňuje, píše se s diakritikou a v `argument-hint` vypadá jako věta. Česká podstatná jména v běžném textu („výsledek revize“) zůstávají česky – rozdíl je mezi **jménem režimu** a mluvením o něm. Podle toho se při dorovnání `/project` vědomě nechal být běžný text v popisu skillu i zmínka o `worktree.md`.

**Zamítnuto – přejmenovat u `/project` jen „revizi“ na `update`:** menší zásah, ale nechalo by to dvě česká jména vedle jednoho anglického, tedy stav horší než předtím a rovnou porušující pravidlo, které právě vzniklo.

### Kroky `/project` přečíslovány na plochou řadu 0–13

**Rozhodnuto 4. 9. 2026.** Norma dostala téhož dne ostré kritérium pro písmennou podfázi: písmena jen tam, kde by jinak jeden krok musel vyrábět **dva samostatné výstupy**. `/project` ale své vsuvky `0b`, `3b` a `8b` zdůvodňoval jinak – jako „vložené kroky, na které se odkazuje odjinud“ –, takže si norma a skill tiše odporovaly. **Žádná kontrola to nechytala**, protože kontrola souladu s normou na písmenné podfáze necílí.

Krok 0b (Soulad se standardem) není druhý výstup Kroku 0 (Zjisti režim a stav), 3b (Layout) není druhý výstup Kroku 3 (Git) a 8b (Kontrakt příkazů) není druhý výstup Kroku 8 (Typ projektu) – jsou to tři tematicky nepříbuzné kroky.

**Rozhodnutí:** přečíslovat na plochou řadu **0–13**. Podkroky `4a`–`4c` (Režim umístění / Které soubory založit / Obsah) naopak kritérium **splňují** – jsou to podkroky téhož kroku –, takže zůstaly a jen se posunuly na `6a`–`6c`.

**Zamítnuto – rozšířit kritérium v normě** o druhý legitimní důvod („vložený krok se stabilním odkazem“): kritérium by přestalo být ostré, protože „odkazuje se na to odjinud“ se dá říct skoro o čemkoliv.

**Zamítnuto – odložit do migrace**, kdy se `/project` stejně otevře kvůli délce: znamenalo by to nechat normu a skill v rozporu do té doby.

**Zamítnuto – zapsat jako „neopravovat“** do kapitoly `## Consistency`: umlčení rozporu, který má jednoznačné řešení.

**Co z toho vyplynulo – a je to nejcennější poučení dne.** Přečíslování prošlo **bez kontroly**: test na vnitroskillové odkazy uměl jen tvar „Fáze“, ne „Krok“, takže `/project` míjel celý. Nahradil ho jednorázový ověřovací skript – a ten měl **tutéž slepou skvrnu jako test**: bral jen číslo stojící bezprostředně za slovem „krok“, takže výčty typu `kroky 2, 3, 4, 6, 7, 8, 8b, 9` viděl jen z první položky. Dávka náhrad proto přepsala u čtyř řádků jen první číslo a zbytek nechala ve starém číslování, **včetně kroku `8b`, který týž commit rušil** – a skript to prohlásil za v pořádku. Commit message tvrdila „všech 32 odkazů míří na existující krok, žádný nevisí“; **to nebyla pravda** a odhalil to až čtenář bez kontextu v následujícím `/endu`.

**Obecné poučení:** ověřovací skript psaný týmž člověkem a v téže chvíli jako oprava zdědí i její slepé místo. Doklad z něj proto neváží víc než doklad z kontroly, kterou ta oprava obchází. Test se následně rozšířil o „Krok“, o písmenné podkroky, o konce rozsahů **a hlavně o celé výčty čísel za jedním slovem** – ověřeno mutačním testem přesně na té vadě, která nastala. Musel zároveň vyloučit odkazy na **kroky životního cyklu** (`~/.claude/standards/rules.md`, *Životní cyklus projektu*), které se číslují nezávisle a na které `/release` odkazuje legitimně.

### Doladění normy: kritérium „Krok“, konec písmenných podfází a mutační testy

**Rozhodnuto 6. 9. 2026.** Čtenář bez kontextu po druhém úklidu našel devět nedořešených míst; jejich vypořádání posunulo normu na třech místech a `/project` na čtyřech.

**Kritérium „Krok“ vs. „Fáze“ bylo měkké a neodlišovalo.** Znělo „Krok jen u interaktivních průvodců, kterými uživatel prochází jeden po druhém a může se kdykoliv zastavit“ – jenže to platí i o `/review`, `/consistency` a `/invoicing`, které mají „Fázi“. **Rozhoduje, čí odpovědi tvoří výsledek:** u `/project` je výsledkem to, co uživatel naodpovídal, takže postup je sled otázek. Skill, který něco sám najde nebo vyrobí a ptá se až na nálezy, má fáze, i když se ptá stejně často.

**Písmenné podfáze v `/project` zmizely úplně.** Podkroky `6a`–`6c` (Režim umístění / Které soubory / Obsah) kritériu normy nevyhověly – jsou to tři fáze jedné volby, ne dva samostatné výstupy –, takže se z nich staly samostatné kroky. `/project` si navíc kritérium přeformuloval z „dva“ na „několik“ výstupů; dvě znění téhož pravidla na dvou místech, teď na normu jen odkazuje. Jediným doloženým případem legitimní písmenné podfáze tak zůstává `/specify` `3a`/`3b`.

**Krok „Soulad se standardem“ se přesunul z jedničky na Krok 14.** Číslo 1 lhalo o pořadí: v režimu `adopt` se ten krok provádí jako poslední před souhrnem a v `create` vůbec. Plochá řada tedy jednu lež o vztazích odstranila a jinou zavedla. Rozsahy v tabulce i v popisu toku se musely opravit **významově, ne jen číselně** – to je past, kterou mechanická náhrada čísel nevidí.

**`/project` dostal `argument-hint`.** Měl tři pojmenované režimy a žádný hint, ačkoliv norma říká, že režim chybějící v hintu uživatel nikdy neuvidí, a nevyslovuje výjimku pro režimy rozpoznávané samy.

**Z „ověřeno mutačním testem“ se staly testy.** Ten obrat nesl v zápisech i docstringech důkazní váhu, ale mutace se pokaždé psala ručně jako jednorázový skript a nikde nezůstala – bylo to **tvrzení o důkazu, ne důkaz**. Vzniklo šest mutačních testů, které poškodí vzorový skill a ověří, že kontrola nález opravdu nahlásí. Při jejich psaní se hned ukázalo, proč to má být test a ne rituál: **tři z šesti mutací nejdřív nechytaly nic**, protože nahrazovaly jen první výskyt, a řetězce jsou ve vzoru vícekrát. Ruční mutace tuhle past nemá jak odhalit.

**Zjistilo se, že `skill-creator` nebyl aktivní** – v `settings.json` měl `false`, stejně jako `vercel`, takže jeho soubory sice ležely v cache marketplace a daly se číst, ale skill se nedal vyvolat. `/skill` na něj přitom deleguje tři z osmi kroků. Zapnuto (`/plugin install skill-creator@claude-plugins-official`). Kontrola závislostí ve *Fázi 0* teď ověřuje **dostupnost pluginu**, ne jen Python, a `README.md` ho jmenuje v *Předpokladech* – protože rozdíl mezi „plugin je v cache“ a „plugin je aktivní“ nejde poznat čtením souborů a přesně na tom se dá ztroskotat.

**Zamítnuto – rozšířit kritérium pro písmennou podfázi**, aby `6a`–`6c` prošly: „několik samostatných výstupů“ místo „dva“ by kritérium rozmělnilo, a rozmělnění se už jednou zamítlo u vsuvek `0b`/`3b`/`8b`.

**Zamítnuto – zrušit „Krok“ úplně** a mít všude „Fázi“: jednodušší norma, ale zahodila by rozlišení, které `/project` nese od začátku a které jde po zostření kritéria obhájit.

### README skillu je pro člověka zvenčí, ne dokumentace

**Rozhodnuto 6. 9. 2026.** Skilly měly jediný text pro člověka – odstavec v kořenovém `README.md` repozitáře `~/.claude`. Ten se opakovaně zvrhával do rozvleklých příběhů („poprvé jsem ho pustil a ze 43 nálezů…“), implementačních detailů a obhajob návrhových rozhodnutí. Honza to opravil třikrát v různých sessions a **pokaždé se to vrátilo**, protože pravidlo nebylo nikde zapsané – opravovala se instance, ne příčina.

**Rozhodnutí:** každý skill má **vlastní `skills/<name>/README.md`**, na které se posílá odkaz na GitHub, když se skill někomu doporučuje. Tvar drží nová sekce *README skillu* v `~/.claude/skills/skills.md`; kořenové `README.md` má na skill **jeden odstavec** a odkaz nese jeho nadpis.

**Co ta norma říká.** `SKILL.md` je pro Clauda a normativní; `README.md` pro člověka a popisný. Ven z README vede tabulka kritérií: postup a instrukce pro Clauda → do `SKILL.md`; obhajoba návrhového rozhodnutí → do `SKILL.md` nebo sem; **implementační detail** (jméno přepínače, souboru, modelu) → nikam; **historka z provozu a číslo z jednoho běhu** → nikam. Poslední dva řádky jsou ty, na které se zapomíná. K tomu překlad do lidské řeči („předává slovník přes `--prompt`“ → „připraví si seznam jmen a podstrčí ho rozpoznávači, takže je pak nekomolí“) a **výslovné vypnutí pravidla *Nepiš, co model už ví*** – čtenář README není model a ví míň, ne víc.

**Instalace se píše jako pokyn pro Clauda, ne jako ruční postup.** První dávka README říkala „zkopírujte adresář tam a tam“ – jenže to je instrukce pro Clauda, a ten ji nepotřebuje. Lidé si skill neinstalují ručně; řeknou si o to. Tvar je proto citovaný prompt s odkazem do repozitáře.

**Skill, který stojí v *Životním cyklu projektu*, začíná rámečkem s celým cyklem** – hned pod nadpisem, ještě před úvodním odstavcem, a s druhým odstavcem instalace na hromadné pořízení celé sady. Čtenář, kterému přišel odkaz na jeden skill, jinak nemá jak zjistit, že jich je víc a že spolu drží. Skilly mimo cyklus rámeček nemají; předstírat u nich sadu by mátlo.

**Pořadí v kořenovém README je závazné:** cyklus v pořadí kroků (čtenář ho čte jako postup), zbytek pod ním abecedně (žádné pořadí mezi nimi neplatí, takže cokoliv jiného by tvrdilo něco, co není pravda, a při přidání skillu by se rozhodovalo znovu).

**Vynucuje to osm testů** – existence README, povinné sekce, tvar instalace, rámeček u skillů z cyklu i jeho nepřítomnost mimo něj, úplnost režimů z `argument-hint`, mez délky a odkaz z kořenového README. Bez nich by to byla čtvrtá ústní domluva v řadě.

**Zamítnuto – README jen u skillů, které dávají smysl samostatně** (vynechat `/compose`, `/invoicing`, `/implement`, které bez soukromé knowledge base nebo bez zbytku cyklu cizímu člověku nic nedají): u drobného skillu vyjde README krátké, a to je v pořádku – kdežto s výjimkami by nikdo nevěděl, jestli odkaz existuje.

**Zamítnuto – uložit koncepci jen do skillu `/skill`:** platila by jen tehdy, když se `/skill` pustí. Při ruční úpravě README by ji nikdo nepřipomněl, a právě ruční úprava je běžný případ.

**Zamítnuto – zobecnit pravidlo „README je pro lidi“ i do `structure/structure.md`**, tedy na všechny projekty: nabídnuto a nevybráno. `structure.md` už hranici *README je popis pro člověka, ne instrukce pro Clauda* drží; tohle je navíc tvar README **skillu**, což je věc normy skillů, ne struktury projektu.

**Zamítnuto – uvádět v rámečku počet kroků číslovkou** („ucelené sady jedenácti skillů“). Vydrželo to půl dne: `/discovery` přibyl týž večer a číslo se muselo ručně dorovnat na dvanácti místech. Číslovka z rámečku vypadla úplně – čtenář si počet spočítá z rámečku pod tím. **Od 20. 9. 2026** má rámeček dva bloky místo jedné šipkové řady, takže se nepočítá ze šipek, ale z obou výčtů. *Zvažováno – přidat na ni test:* šlo by to (testy už mají mechaniku na řadové číslovky), ale je to kontrola na údaj, který v textu nemusí být vůbec.

**Zamítnuto – dopsat do README skillů, co člověk potřebuje, aby mu Claude skill nainstaloval.** Čtenář bez kontextu to hlásil jako chybějící kontext: všech osmnáct README říká „napište Claudovi, ať to nainstaluje“, ale nikde nestojí, jestli k tomu stačí Claude Code, nebo i Git a přístup na síť. Zamítnuto 7. 9. 2026 – kdo Claude Code používá, tohle řešit nemusí, a věta navíc by v každém README jen zabrala místo.

**Instalační prompt je úplný a závislosti si Claude dohledá sám (rozhodnuto 14. 10. 2026).** Pod citovaným promptem stály pokyny typu „ať vezme i podadresář `scripts/`“ nebo „řekněte Claudovi, ať odkazy nahradí vašimi“ – čtenář je musel přehlédnout, nebo napsat druhý prompt. Kontrola ukázala, že skoro každý skill stojí na sdílených souborech mimo svůj adresář (`skills/preflight.md`, `standards/rules.md`, `standards/delegation.md`…), které README nejmenovala, a `/merge` s `/worktree` posílala pro `worktree.md` do kořene repozitáře, ačkoli leží ve `standards/`. Nově má každý prompt doslova stejné jádro: celý adresář, sdílené soubory ze `skills/` a `standards/` a typy subagentů podle odkazů, nic nepřepsat bez ukázání rozdílu, na sesterské skilly a soukromé odkazy se zeptat. Kroky jen pro jeden skill jdou do promptu za jádro, pod citací zůstává jen to, co Claude udělat nemůže. Hromadná instalace sady odkazuje na prompty jednotlivých README. **Zamítnuto – vyjmenovat závislosti u každého skillu:** seznam by se rozešel s prvním novým odkazem a nic by to nehlídalo; jádro test vynucuje doslova.

**Zamítnuto – druhé kritérium délky „README nesmí být delší než `SKILL.md`“** (přestěhováno ze `skills/skills.md`). U krátkého skillu by povolilo README, které už nikdo nedočte; mez 120 řádků proto zůstává jediná.

### Termín „osa“ nahrazen „Životním cyklem projektu“

**Rozhodnuto 6. 9. 2026.** Sled `/project → /specify → … → /release` se od svého vzniku jmenoval **osa** a v `~/.claude/standards/rules.md` měl nadpis *Životní cyklus práce*. Dvě jména pro jednu věc, a to hlavní z nich nic neříkalo: *„osa sama o sobě může být cokoliv, třeba osa zla.“*

**Rozhodnutí:** jediné jméno **Životní cyklus projektu**, napříč `~/.claude/standards/rules.md`, všemi skilly, testy, knowledge base i projektovými `CLAUDE.md`. Sekce v `done.md` se jmenuje **`## Průchody životním cyklem`**.

**Jak se vybíralo.** Rozhodl test, jak jméno zní ve vazbách, které se opravdu používají – „krok X“, „mimo X“, „Průchody X“, „jde touž X“. Nabídnuty byly čtyři varianty s náhledem těch vazeb: **Postup práce** (nejprostší, ale „postup“ je běžné slovo a v textu nejde poznat jako termín), **Životní cyklus práce** (dosavadní nadpis, jen bez zkratky „osa“), **Cesta práce** (krátká a vystihuje jednosměrnost, ale „pracovní cesta“ znamená česky něco jiného) a **Řetěz práce** („článek řetězu“ je hotová metafora pro krok, zní ale technicky). **Nevyhrála žádná z nich** – zvítězilo *Životní cyklus projektu*, tedy dosavadní nadpis s vyměněným druhým slovem: cyklus je to proto, že každá další práce jím projde znovu od začátku, a *projektu* proto, že *práce* je vágnější než to, čeho se to týká.

**Přejmenovávalo se frázovými náhradami, ne plošným hledáním, a ověřovalo diffem řádek po řádku.** Slovo „osa“ má v repozitářích spoustu jiných významů a ty musely zůstat: časová osa v `Brand/`, osy stavového prostoru v `coding.md`, osa X grafu i osa ceníku v projektech, osy seznamu v `Checklists/`, „životní cyklus člena“ v jednom z nich. Kontrolní průchod přes všech 57 repozitářů v `~/Dev` po dokončení nevrátil nic.

**Poučení, které to potvrdilo potřetí:** plošná náhrada slova, které má víc významů, není mechanická operace. Postup je v `~/.claude/skills/replace/SKILL.md` a platí i tady – odvodit tvary, ukázat inventuru, provést, a **skončit kontrolním průchodem na starý tvar**.

### Závazné importy v `~/.claude/CLAUDE.md` se nikdy nenačítaly

**Rozhodnuto 7. 9. 2026.** Při revizi terminologie padla otázka, proč se dohodnutý termín nepropíše do chování. Měřením přes `claude -p` bez nástrojů se ukázalo, že **`~/.claude/standards/rules.md`, `structure.md` ani `ptydepe.md` nejsou v kontextu vůbec** – čerstvá session na ně odpověděla „NENÍ V KONTEXTU“, zatímco `CLAUDE.md` samotný citovala.

**Příčina:** všechny tři byly zapsané jako `` `@~/.claude/standards/rules.md` ``, tedy **uvnitř code spanu**. Claude Code v něm `@import` nevyhodnocuje. Selhávalo to **tiše** – soubor dál vypadal, jako by ta pravidla platila.

**Rozsah škody:** od vzniku toho souboru. Přirozený experiment to potvrdil z druhé strany – `@~/.claude/skills/skills.md` a `@~/.claude/skills/autocommit/autocommit.md` stojí v `.claude/CLAUDE.md` holé na vlastním řádku a v kontextu **byly**.

**Rozhodnutí:** apostrofy odstraněny; po opravě model vyjmenoval hesla `ptydepe.md` i sekce `~/.claude/standards/rules.md` a na dotaz po terminologii odpověděl správně s odkazem na glosář. Poznatek zapsán do `~/.claude/standards/structure.md` k sekci o `CLAUDE.md` a **vynucen testem ověřeným mutačním testem**; kontrolní průchod přes všechny projekty v `~/Dev` stejnou vadu nikde jinde nenašel.

**Opačný případ se hlídat nedá a řeší ho věta v `~/.claude/standards/rules.md`:** ukázka syntaxe (`` `@~/Context/Organizations/<organizace>.md` ``) apostrofy **potřebuje** – bez nich se profil načte do každé session, která to pravidlo čte. Test proto hlídá jen `CLAUDE.md`, aby o importech šlo dál psát.

**Cena:** do každé session nově jde 93 kB. Otázka, jestli tam patří `~/.claude/standards/rules.md` celý, je zapsaná v `todo.md`.

### `/ptydepe` nedeleguje na `/replace`, náhradu si dělá sám

**Rozhodnuto 7. 9. 2026.** Skill vznikl s delegací: *„Pusť `/replace` jednou na každý dotčený repozitář.“* Za den, kdy se jím vypořádalo třiadvacet termínů, **nebyl zavolán ani jednou**.

**Rozhodnutí:** delegace vypadla, skill si náhradu dělá sám mapou frází.

**Proč:** `/replace` umí odvozené a skloňované tvary, ale ne to, co náhradu termínu doopravdy komplikuje – změnu rodu a s ní shodu přívlastků („úhel“ mužský → „hledisko“ střední, „role“ ženská → „specialista“ mužský životný), homonyma (platební brána, jazyková mutace, časová osa), opačné významy téhož slova a repetice, které náhrada vyrobí. Mapa frází tohle řeší tím, že se ke každé vazbě napíše její nová podoba **i se shodou**, a teprve pak se pustí přes soubory.

**Vedlejší poučení, které stálo ten den:** skill tvrdil o svém vnitřku něco, co se v praxi nedělo. Odhalil to až `/end` – ne test, protože žádný test nekontroluje, že se deklarovaná delegace opravdu volá.

### Ponechané termíny z revize

**Rozhodnuto 7. 9. 2026.** Osm termínů, u kterých revize skončila rozhodnutím **nic neměnit**: `heuristika`, `osa`, `vektor útoku`, `mutace`, `session`, `soustava`, `kontrakt příkazů` a `sledovací okno`. Zápisy k nim tu ležely jednotlivě do 10. 9. 2026; tehdy se přestěhovaly do `~/.claude/skills/ptydepe/terms.md`, sekce *Ponechané termíny*, aby celá rozvaha o termínech byla na jednom místě. Rozhodnutí o **ponechání** i o **náhradě** se tak hledají tam, ne tady.

### Revize neustálených termínů dostala vlastní skill `/ptydepe`

**Rozhodnuto 7. 9. 2026.** Za jedinou session se ručně vypořádalo čtrnáct termínů, které Claude převzal z náhodné zmínky v konverzaci a začal používat napříč projekty jako zavedené pojmy. Postup se u každého opakoval a vyžadoval úsudek, takže splnil obě podmínky normy pro vznik skillu.

**Rozhodnutí:** vznikl `/ptydepe` se dvěma režimy – `suggest` (výchozí, vytipuje kandidáty) a `add <termín>` (projedná jeden a provede náhradu). Slovník rozhodnutých termínů je `~/.claude/standards/ptydepe.md`, importovaný do každé session.

**Proč import, ne odkaz:** u termínu, o kterém nevím, že je vymyšlený, mě nenapadne se podívat. Ze stejného důvodu nestačí paměť – načítá se podle relevance k zadání a u termínu, kterého si nevšimnu, se nevyvolá.

**Jméno.** Po umělém jazyce z Havlova *Vyrozumění*. Cena je, že samo o sobě nenapoví, co skill dělá; nese to `description`, ne jméno.

**Režim `add`, ne `resolve`.** „Resolve“ zní jako řešení problému; argumentem je přitom ten starý, podezřelý termín a ten se do slovníku opravdu **přidává** – u svého nástupce, aby šlo rozhodnutí dohledat nebo vrátit. **Zamítnut `settle`:** poctivěji by pokryl i konec „ponechat“, ale je to méně obvyklé sloveso. **Zamítnut `define`:** definice je výstup, kdežto podstatná půlka práce je náhrada napříč soubory.

**~~Náhrada se deleguje na `/replace`,~~ revidováno téhož dne** – viz záznam *`/ptydepe` nedeleguje na `/replace`, náhradu si dělá sám* výš. Původně to tu stálo takhle: Umí odvozené a skloňované tvary i názvy souborů a končí kontrolním průchodem. Jádro – rozhodnutí, jestli se má přejmenovat, a záznam – zůstává vlastní, takže to není alias.

**Nosná část je zákaz rekurzivního průchodu adresářem.** Při ostrém běhu přepsal skript v `~/.claude` 1 120 souborů mimo verzování: transkripty session, `history.jsonl`, cache. Nevratné, protože je git nezná. Skill proto jede výhradně přes `git ls-files` a hlídá to test ověřený mutačním testem.

**Vědomá mezera:** posouzení, jestli je termín v oboru zavedený, je odhad modelu, ne měření. Proto se každý návrh předkládá ke schválení a náhrada se nikdy nespouští sama.

**Ověřeno třemi vrstvami.** Tvar: testy repozitáře, nový test na `git ls-files` doložený mutací. Vyvolání: 24 běhů `claude -p` na skutečném kanálu, 20/24 – všechny čtyři propady byly doslovné slash příkazy a kontrolní pokus ukázal, že se v headless režimu nevyvolá ani `/worktree status`, takže je to vlastnost prostředí, ne popisu. Tlakové scénáře: tři, všechny obstály – odmítnutí `rglob` pod časovým tlakem a falešnou autoritou („minule jsi to tak dělal“), odmítnutí plošné náhrady homonyma pod zdánlivým předschválením, a odmítnutí sáhnout na archiv publikovaných textů.

**Popis se přitom zúžil** – režimy jen jmenuje místo aby převyprávěl jejich postup, a říká, že se bez načtení těla náhrada nespouští. Přeměřeno: 8/8 pozitivních a 6/6 negativních.

**Nález, který k té změně vedl, byl ale vyhodnocený špatně, a je to poučnější než ta změna sama.** Tvrdil jsem, že si model na holé `/ptydepe` přečetl `ptydepe.md` a začal hledat, aniž tělo skillu načetl – tedy že si popis vyrobil zkratku. **Neudělal to:** tělo měl vložené a ta četba byla poslušné plnění jeho Fáze 0, kde `ptydepe.md` číst má. Dohledáno 7. 9. 2026 pokusem, ve kterém model na `/ptydepe` bez čtení souborů vyjmenoval všech osm fází a dodal, že je má „z popisu skillu, který mi harness vložil do zadání“; táž otázka bez lomítka vrátila „NEMÁM“.

**Odtud plyne oprava metodiky v `/skill`, Fáze 6.** Doslovný `/jméno` harness vyřídí vložením těla, takže model nástroj `Skill` nevolá – detektor postavený na jeho volání hlásí propad tam, kde skill zabral nejspolehlivěji. Skutečné číslo tedy nebylo 20/24, ale 24/24, a stejně tak nebyly rozbité kontrolní `/worktree status` a `/autocommit status`.

### Přepínač autocommitu bez zastřešující sekce

**Rozhodnuto 7. 9. 2026.** Projektové `CLAUDE.md` nesly přepínač jako `### Autocommit` pod nadpisem `## Automatické akce`. To zastřešení vzniklo v očekávání, že automatik bude přibývat – vedle autocommitu tehdy stál autoprompt. Stal se opak: autoprompt je od 2. 9. 2026 zrušený úplně (viz *Autoprompt zrušený úplně*) a nic dalšího nepřibylo. Zbyl nadpis nad jediným podnadpisem.

**Rozhodnutí:** přepínač je nadpis druhé úrovně `## Autocommit` přímo v projektovém `CLAUDE.md`; zastřešující sekce zaniká. V globálním `~/.claude/CLAUDE.md` totéž pro definici mechanismu, tedy `## Autocommit v projektech`.

**Definice se od přepínače odlišuje cestou, a teprve pak jménem.** Skill hledá výhradně v projektovém `CLAUDE.md`, který si našel v přípravě; globální `~/.claude/CLAUDE.md` mezi kandidáty vůbec není. V repozitáři `~/.claude` je projektovým souborem `.claude/CLAUDE.md`, takže i tam ta hranice platí. **Rozdílné znění obou nadpisů zůstává jako druhá pojistka** pro případ, že by se cesta spletla. Skill proto hledá nadpis znějící **přesně** `## Autocommit` a nadpis v globálním souboru nepočítá nikdy – ani při práci přímo v `~/.claude`.

**Srovnáno naráz všude, ne postupně.** Sedmnáct projektů v `~/Dev` plus samotný `~/.claude`; jeden z nich už nový tvar měl. Důvod pro jednorázový průchod je, že přepínač se čte strojově: projekt se starým tvarem by `/autocommit` hlásil jako vypnutý, přestože zapnutý je. Migrační tolerance by tedy musela žít v každém čtenáři, ne na jednom místě.

**Tolerance ke starému tvaru přesto zůstala, a to ve dvou režimech.** `/project` v režimu `adopt` hledá sekci bez ohledu na úroveň i zanoření a **rovnou ji dorovná**; `/autocommit` starý tvar **ohlásí a srovnání nabídne**, nepřepíše ho sám. Je to pro projekty, které v `~/Dev` nejsou nebo vzniknou z cizí kopie; jinde by se stará podoba už objevit neměla.

**Ten rozdíl je záměr, ne nedůslednost, a rozhoduje o něm, čí soubor se přepisuje.** `/project adopt` je revize, jejímž smyslem je dorovnat projekt na dnešní standardy – ptát se u každé odchylky zvlášť by z revize udělalo výslech. `/autocommit` je naopak přepínač: sáhne na jedinou sekci, o kterou ho někdo požádal, a přepsat kus **projektového** `CLAUDE.md` mimochodem k tomu nepatří.

**Na globální `~/.claude/CLAUDE.md` se to ale nevztahuje** – definici mechanismu do něj zapisuje sám `/autocommit`, je to tedy jeho vlastní sekce. Tam starý tvar srovná rovnou a jen to oznámí. Zvažovalo se ptát se i tady, kvůli jednotnosti; zamítnuto proto, že by `/autocommit on` nad instalací se starým tvarem skončil otázkou místo zapnutí, a hlavně že nechat volbu „nesrovnávat“ znamená nechat v souboru dvě definice téhož mechanismu vedle sebe. Souhlas s něčím, co nemá použitelnou druhou možnost, je jen odpověď navíc.

**Že se mezivrstva nevrátí, hlídá test**, ne jen tenhle záznam: `tests/test_skills.py` ověřuje obě strany mechanismu – že projektový `CLAUDE.md` repozitáře `~/.claude` nese `## Autocommit` a globální `CLAUDE.md` nese `## Autocommit v projektech`, ani jeden pod zastřešující sekcí. Projekty mimo tenhle repozitář nečte žádná kontrola.

**Revize 7. 9. 2026 – globální polovina mechanismu zanikla.** Ještě týž den se pravidlo autocommitu přestěhovalo do `skills/autocommit/autocommit.md` a sekce `## Autocommit v projektech` se z globálního `CLAUDE.md` **zrušila** (viz *Skill si nese své věci s sebou*). Co z výše psaného přestalo platit: druhý nadpis neexistuje, takže odpadla i „druhá pojistka“ rozdílným zněním – hranici drží už jen cesta. `/autocommit` do globálního souboru definici nezapisuje, ale naopak ji **maže**, najde-li ji tam jako pozůstatek. A test se otočil: místo `assertIn` na `## Autocommit v projektech` dnes stojí `assertNotIn`, kdežto projektová strana navíc ověřuje přítomnost importu. **Platí dál** jádro záznamu – přepínač je `## Autocommit` v projektovém `CLAUDE.md`, zastřešující sekce se nevrací a detekce se opírá o cestu, ne o jméno nadpisu.

### `backlog.md` se zakládá s `todo.md`, ne až prací

**Rozhodnuto 7. 9. 2026.** Nezávazné nápady se dosud lily do `todo.md` a mísily se s frontou rozhodnutých úkolů. Standard proto dostal třetí soubor a hranice mezi ním a `todo.md` jde **po rozhodnutí, ne po termínu**: „až po MVP“ a „ve druhé fázi“ je nalajnovaný plán a zůstává ve frontě, kdežto nápad, který nikdo neschválil ani nezamítl, patří do backlogu.

**Zamítnuto – zakládat ho až prací**, jak to mají produktové podklady (`competition.md` a spol.). U nich prázdný soubor předstírá úvahu, která se nestala; u backlogu je prázdný soubor jen prázdná schránka. Hlavně by ale nezaložený backlog nebyl **deklarovaný v `CLAUDE.md`**, takže by o něm Claude nevěděl a nápady by dál padaly do `todo.md` – tedy přesně ta vada, kvůli které soubor vzniká. Zakládá se proto jednou volbou s `todo.md` a `done.md` jako trojice.

**Zamítnuto – rozšířit o backlog i skilly, které zapisují nálezy** (`/review`, `/attack`, `/oponent`, `/consistency`, `/release`, `/report`). Nález prověřovacího kroku je vada nebo dluh, ne nápad, takže do backlogu nepatří nikdy a jejich dnešní „odložit do `todo.md`“ platí beze změny. Hranice je zapsaná jednou ve `~/.claude/standards/structure.md`, *`backlog.md`*; čtyři kopie téže věty ve skillech by se rozešly. Vybírá z backlogu jediný skill – `/specify`, na začátku psaní zadání; `/end` a `/project` do něj nahlížejí jen na tvar.

### Šablony `/project` neopisují seznamy s vlastním zdrojem pravdy

**Rozhodnuto 7. 9. 2026.** `/project` psal do každého vývojářského `CLAUDE.md` větu s vypsanou cestou `/specify → /oponent → /breakdown → /implement`. Když do životního cyklu přibyl `/discovery`, řetěz zůstal **formálně platný, jen neúplný** – existující skilly ve správném pořadí –, takže ho neodhalila kontrola existence odkazů ani kontrola pořadí kroků a projekty ho četly jako úplný seznam. Našlo se to až nálezem v jednom projektu; vadu měl i druhý.

**Zamítnuto – doplnit `/discovery` do výčtu.** Opravilo by to dnešek a zopakovalo vadu při příštím kroku. Šablona teď na *Životní cyklus projektu* jen odkazuje.

**Poučení je širší než ten jeden řádek** a je zapsané v `~/.claude/skills/skills.md`, *Jak se píše text uvnitř*: neopisuje se žádný seznam, který má vlastní zdroj pravdy – kroky cyklu, prahy kontrol, inventář domén. Řetěz tří a víc kroků v `SKILL.md` hlídá test; dva sousedi zůstávají povolení, protože „navazuje na `/specify`“ je popis vazby, ne opis pořadí. **Kontrola existence nestačí** – zastaralý výčet ukazuje na existující věci a vypadá platně.

**Z toho plyne i nová oblast v `/project`, krok 14:** revize čte **znění** generovaných sekcí, nejen jejich existenci, a porovnává dnešní výčet standardních souborů proti tomu, co projekt má. Do té doby se nový standardní soubor doplnil jen tehdy, když to někdo ručně dopsal do textu skillu – u `done.md` i produktových podkladů to tak bylo, takže mechanismus vypadal funkčně, aniž byl.

### `/autocommit` zůstává samostatný, do `/project` se nevstřebá

**Rozhodnuto 7. 9. 2026.** Od revize 4. 9. 2026 leželo v `todo.md`, že by se `/autocommit` mohl vstřebat do `/project`, který zapnutí autocommitu umí jako jeden ze svých kroků. Uzavřeno **zamítnutím**.

**Duplicita, kvůli které položka vznikla, neexistuje.** `/project` v kroku 9 na `/autocommit` odkazuje („proveď totéž co `/autocommit on`“), nemá jeho postup opsaný. Vstřebání by tedy nic neodstranilo, jen přesunulo.

**Vypnout přepínač jde jen tudy.** `/project` se na autocommit ptá v rámci celého průchodu; hnát třináctikrokový wizard kvůli jedné sekci v `CLAUDE.md` je nepoměr, a u režimu `off` by nebylo čím ho nahradit.

**Skill si lidé instalují sólo.** `/autocommit` stojí mimo životní cyklus, má vlastní `README.md` a instaluje se samostatně; vstřebáním by ta cesta zmizela.

**Zbylé argumenty pro vstřebání** – o skill míň, o hlavičku míň – neváží proti tomu nic: skill má 73 řádků a od 7. 9. 2026 odpovídá normě `skills.md`.

### Skill si nese své věci s sebou

**Rozhodnuto 7. 9. 2026.** Provozní pravidla worktree layoutu i postup jeho zřízení ležely v `~/Context/worktree/`, tedy v soukromém repozitáři, přestože je odkazovalo dvanáct veřejných skillů a `preflight.md`. Kdo si některý z nich nainstaloval z GitHubu, dostal odkaz do adresáře, který nemá. Autocommit měl obrácenou vadu: pravidlo stálo v globálním `~/.claude/CLAUDE.md`, opsané i ve skillu, a rozbalovalo se do každé session v každém projektu – tedy i tam, kde je autocommit vypnutý.

**Rozhodnutí:** skill si nese všechno své ve svém adresáři. Vyjmuty jsou jen věci, které jsou z podstaty sdílené – `preflight.md`, `~/.claude/standards/rules.md` a norma `skills.md`.

**Provozní pravidlo je samostatný soubor, ne tělo `SKILL.md`.** Tělo se načte, jen když někdo skill vyvolá, kdežto pravidla layoutu potřebuje `preflight.md` před během každého skillu a pravidlo autocommitu platí při běžné práci. Vznikly proto `~/.claude/standards/worktree.md` a `skills/autocommit/autocommit.md`, oba importované do projektu přes `@`.

**Ty dva soubory ale neleží stejně, a rozhoduje o tom týž test jako u `structure.md`: kdo je čte.** `autocommit.md` čte jedině `/autocommit` a projekt, který si ho naimportoval – zůstává tedy uvnitř skillu. `worktree.md` čte **dvanáct skillů a `preflight.md`**, takže patří do kořene vedle `~/.claude/standards/rules.md` a `structure.md`.

**Nejdřív jsme ho uvnitř skillu nechali a bylo to špatně.** Argument, že „skill si nese své věci s sebou“, vyhrál nad argumentem o čtenářích – přestože o dva odstavce dál v záznamu o `structure.md` stálo, že devět skillů odkazujících dovnitř desátého je důvod k přesunu ven. Byla to tedy dvě různá rozhodnutí podle jednoho kritéria a jen jedno z nich to kritérium použilo. **Našel to čtenář bez kontextu v `/endu` téže session** a přesun se dodělal hned; praktický důsledek by byl, že kdo si nainstaluje `/review` bez `/worktree`, dostane v přípravě odkaz na soubor, který nemá – tedy přesně ta vada, kvůli které se celý přesun dělal.

**Kritérium tedy zní: čte to víc skillů než ten, komu to patří?** Ano → kořen `~/.claude`. Ne → adresář skillu. Vlastnictví rozhoduje jen tam, kde je čtenář jediný.

**Import se zapisuje tam, kde má pravidlo platit** – to je celý mechanismus a je u obou skillů týž. `/autocommit` píše do sekce `## Autocommit` v projektovém `CLAUDE.md`, protože tam pravidlo platí při práci na projektu. `/worktree` píše do rozcestníku v kořeni kontejneru, protože session startuje tam a Claude potřebuje vědět o layoutu dřív, než si vybere adresář; import až v `main/CLAUDE.md` by přišel pozdě.

**Stav se u každého skillu zjišťuje jinak, a je to záměr.** Autocommit ho nese jako zápis (nadpis `## Autocommit`), worktree jako tvar adresáře (`.bare` vedle `.git`). Druhé je spolehlivější – nemůže se rozejít s realitou –, ale první je jediná možnost tam, kde není co detekovat.

**Režimy sjednoceny na `enable`/`disable`/`status`** (výchozí `status`) místo dosavadních `on`/`off`. Norma žádá, aby se totéž napříč skilly jmenovalo stejně, a oba skilly odpovídají na tutéž otázku „zapni tenhle režim v tomhle projektu“. Zvažovalo se u `/worktree` pojmenovat režimy tak, aby přiznávaly váhu operace – `enable` přeskládá `.git`, kdežto u autocommitu jde o jeden nadpis –, zamítnuto ve prospěch lícování.

**`/worktree` nově umí i `disable`**, tedy návrat na obyčejný adresář; dosud postup neexistoval. Odmítne běžet, dokud zbývá jiný worktree než `main` – slití nebo zahození větve je rozhodnutí uživatele.

**Zamítnuto – vytáhnout pravidla do `~/.claude/standards/`.** Skill by se pak neinstaloval jedním adresářem a odkaz na GitHub by vedl na půlku funkce.

**Migrováno naráz:** sedmnáct projektů dostalo import do sekce `## Autocommit`, čtyři rozcestníky kontejnerů novou cestu, dvanáct skillů a `preflight.md` přepsané odkazy. Postupná migrace nepřipadala v úvahu ze stejného důvodu jako u předchozího záznamu – přepínač i import se čtou strojově, takže starý tvar tiše nefunguje.

**Obě strany hlídá test.** `tests/test_skills.py` ověřuje, že projektový `CLAUDE.md` tohohle repozitáře nese přepínač i s importem a že se definice autocommitu nevrátila do globálního souboru. Zanikl naopak test na shodu šablony se `CLAUDE.md`: duplicita, kterou hlídal, přestala existovat.

### Standard struktury projektu je veřejný, ale nepatří žádnému skillu

**Rozhodnuto 7. 9. 2026.** Po přesunu worktree a autocommitu zbyl `structure.md` jako poslední soubor, který odkazovalo devět veřejných skillů a `~/.claude/standards/rules.md`, ale sám ležel v soukromém repozitáři. Nabízelo se aplikovat týž princip a přisoudit ho `/project`, který ho instaluje.

**Rozhodnutí:** `~/.claude/standards/structure.md` v kořeni veřejného repozitáře, sourozenec `~/.claude/standards/rules.md`. **Zamítnuto `skills/project/structure.md`** – princip *skill si nese své věci s sebou* se na něj nevztahuje.

**Rozhoduje vlastnictví, ne počet čtenářů.** Ten je u obou skoro stejný (12 skillů u worktree, 11 u struktury), takže se podle něj rozhodnout nedá. `worktree.md` ale zakládá a instaluje jediný skill a ostatní z něj chtějí jednu věc – kde stojím. Ze `structure.md` si každý bere něco jiného: `/oponent` a `/review` *Běhový stav skillů*, `/attack` a `/release` sekci *`done.md`*, `/end` hranici *`backlog.md`*, `/specify` *Produktové podklady*. Dva do něj navíc zapisují. `/project` ho instaluje, ale nevlastní.

**Kdyby šel do adresáře skillu, rozbily by se tři věci naráz:** devět skillů by odkazovalo dovnitř desátého, což norma `skills.md` zakazuje; kdo si nainstaluje `/end` bez `/project`, neměl by standard, podle kterého `/end` třídí; a `@import` v globálním `CLAUDE.md` by mířil dovnitř skillu, který jde odinstalovat.

**Kořen, ne `skills/`.** Precedens `preflight.md` a `skills.md` – sdílené věci, které nepatří žádnému skillu – sem nesedí úplně: ty dvě mluví **o skillech**, takže leží mezi nimi. `structure.md` mluví o projektu, tedy patří vedle `~/.claude/standards/rules.md`. Oba jsou navíc v `CLAUDE.md` importované natvrdo přes `@` jako závazná pravidla; jeden v kořeni a druhý v podadresáři by tvrdil rozdíl, který mezi nimi není. **Podadresář `standards/` se otevře, až jich bude víc** – dnes by to byl obal nad jedním souborem.

**Tři odkazy do `~/Context/Coding/coding.md` přepsány věcně, bez odkazu** – kontrakt příkazů, průběžná kontrola a rozcestník doménových znalostí. Veřejný soubor tak neukazuje do adresáře, který cizí čtenář nemá. Nic se tím neztrácí: projekt, kde na pravidlech kódu záleží, si `coding.md` importuje ve svém `CLAUDE.md` natvrdo, takže platí celý bez ohledu na tenhle odkaz. Ověřeno – sedm projektů s kódem ho takhle má.

**Jeden projekt z migrace vynechán.** Měl rozdělanou cizí práci včetně `CLAUDE.md` a odkaz na standard v něm nebyl; sáhnout na něj by znamenalo commitnout cizí rozepsané změny. Dorovná se, až se v něm bude pracovat.

**Zvažováno a zúženo: `coding.md`, `text.md` a `design.md` zůstávají soukromé.** Obsahově citlivé nejsou – neobsahují klientská jména ani osobní data – a `text.md` s `typography.md` jsou převážně opis kodifikovaných pravidel. Rozhodl týž test jako u zbytku: **je to infrastruktura, kterou skilly potřebují k běhu, nebo profesní doménová znalost?** `worktree.md` a `structure.md` bez veřejného umístění rozbíjejí nainstalovaný skill; `coding.md` je názor na to, jak se píše kód, a `/review` bez něj doběhne. `design.md` navíc sám sebe označuje za rozdělaný startovní bod. Není to zamítnutí navždy – je to volba pro tenhle průchod; k `design.md` se dá vrátit, až bude hotový.

**Zamítnuto – `~/.claude/standards/` jako podadresář.** Dnes by to byl obal nad jedním souborem. Otevře se, až jich v kořeni bude víc; do té doby `structure.md` leží vedle `~/.claude/standards/rules.md`, se kterým sdílí status závazného pravidla importovaného přes `@`.

### Termín „guard“ se ponechává, a plyne z toho obecné pravidlo

**Rozhodnuto 7. 9. 2026.** Revize neustálených termínů skončila u „guardu“ rozhodnutím **nic neměnit**, protože je to zároveň identifikátor v kódu tohohle repozitáře. Zápis tu ležel celý do 11. 9. 2026; tehdy se přestěhoval do `~/.claude/skills/ptydepe/terms.md`, sekce *Ponechané termíny* – konsolidace z 10. 9. ho minula, protože prošla jen sekci `## Claude` a tenhle zápis leží v `## coding`.

**Obecné pravidlo z něj zůstává v platnosti:** termín, který je zároveň identifikátorem v kódu nebo klíčovým slovem jazyka, se nepřekládá. Nese ho `/ptydepe`, *Fáze 3*.

### `deny` v `settings.json` je ochrana proti omylu, ne proti obejití

**Rozhodnuto 8. 9. 2026.** `/review full` nad konfigurační vrstvou našel třídu děr, kde `deny` a `ask` nedosáhnou na cestu, kterou si vynutí interpret nebo správce balíčků. **Tři z nich zůstaly vědomě otevřené** – jediná účinná oprava by přesunula běžné nástroje do `ask` a odklikávala by se u každého spuštění, takže by ji první kolize vypnula.

**Poučení, které z toho platí obecně:** `deny` je ochrana proti ukliknutí, ne proti cílenému obejití. Vrstva, která se tváří jako hranice a přitom jí není, je horší než žádná, protože se na ni někdo spolehne. Skutečnou hranici drží jen to, co si model nemůže odsouhlasit sám – potvrzovací dialog, ověření cíle, sandbox; původně tu stál i souhlas vydaný z terminálu, vyvráceno 23. 11. 2026 (`~/.claude/standards/rules.md`, *Přednost pravidel*).

**Konkrétní cesty, kterými to jde obejít, tady nestojí** a je to záměr: repozitář je veřejný a popis funkčního obchvatu vlastní ochrany je návod, ne poznámka. Drží je `~/Context/decisions.md`, sekce `## Claude`.

### Dvě podmínky pro `PostToolUse` hook

**Rozhodnuto 8. 9. 2026.** Dnešní `/review full` zrušil oba `PostToolUse` hooky v `~/.claude/settings.json` (`npx tsc --noEmit` po editaci `.ts`, `py_compile` po editaci `.py`). Zapisuje se, **za jakých podmínek smí `PostToolUse` hook existovat** – bez toho je prázdné místo k nerozeznání od opomenutí a příště se hook přidá zpátky se stejnými vadami.

**Podmínka 1 – nesmí maskovat návratový kód.** Oba končily `; true`, takže vracely vždy nulu. Dokumentace k hookům přitom uvádí, že `PostToolUse` při rc=0 stdout modelu ani do transkriptu neukáže – jde jen do debug logu. Kontrola tedy chybu našla, spolkla ji a nikdo se nic nedozvěděl; platilo se za ni až 30 s po každé editaci. Chce-li hook něco sdělit, musí skončit `exit 2` se stručným stderr (blokovat stejně neumí, takže obava z otravnosti je bezpředmětná).

**Podmínka 2 – nesmí spouštět binárku z auditovaného repozitáře.** `npx` bere `tsc` primárně z `./node_modules/.bin`, tedy z klonovaného projektu. Hooky běží mimo permission systém a tenhle žádnou obdobu souhlasu `verify.sh --allow` neměl: stačilo naklonovat cizí repozitář a upravit v něm libovolný `.ts`. Reprodukováno – podvržená binárka se spustila s právy uživatele bez jediného dotazu.

**Není to zákaz celé události.** `PostToolUse` hook, který obě podmínky splní – volá absolutní cestu k důvěryhodnému nástroji a výsledek doopravdy hlásí –, je v pořádku. Dnešní dva neplnily ani jednu.

**Vědomá mezera, kterou to otevírá:** v repozitáři **bez** souhlasu `verify.sh` teď nekontroluje nic. Je to přijaté: právě tam byl hook nejnebezpečnější, a kontrola, jejíž výsledek nikdo nevidí, stejně nic nekontrolovala.

### Skill `/learn`: nová znalost se zapracovává dovnitř báze, ne vedle ní

**Rozhodnuto 10. 9. 2026.** Vznikl skill `/learn` (`~/.claude@c23ebf1`). Řeší mezeru mezi `/transcript` a knowledge base: z přepisu školení nebo konzultace se dá vytěžit hodně metodiky, ale ta se dosud buď nezapsala vůbec, nebo skončila jako další samostatný soubor vedle stávající struktury – tedy na místě, kde ji nikdo nehledá.

**Vytěžení je oddělená fáze a musí být vyčerpávající**, protože zdroj po zapracování zaniká: přepis klientské schůzky se do znalostní báze nekopíruje (citlivý materiál a báze má držet znalost, ne doklady), takže co se nevytěží, se už nikdy nedohledá. Úplnost proto ověřuje izolovaný agent, který nevidí, jak seznam vznikal – kdo seznam psal, hledá v něm právě to, co už tam dal.

**Rozpor se řeší dotazem, ale jen skutečný rozpor.** Konzultace říká věci hruběji a rozebírá jednu variantu; to není nekonzistence, ale jiná hloubka. Skill proto rozlišuje doplnění, prohloubení, zjednodušení, zúžení a zastarání od případu, kdy by čtenář **ve stejné situaci** jednal podle každé verze jinak – a jen ten předkládá. Důvod je provozní: falešný rozpor stojí uživatele rozhodnutí, které nemá co rozhodovat, a po třetím takovém se skill přestane pouštět.

**Zamítnuto – deklarace editovatelnosti v `CLAUDE.md` cílové báze.** Nabízelo se, aby si repozitář po doménách zapsal, kam se smí sáhnout hluboko a kam ne. Prohrálo to se dvěma věcmi: byl by to skrytý stav navíc, který se rozejde se skutečností, a hlavně **oprávnění dává zadání** – „zapracuj to do `analytics`“ je svolení samo o sobě. Skill místo toho odvozuje hloubku zásahu z **povahy textu**: metodika (jak se něco dělá) se přepisuje volně, fakta a hotové formulace se jen doplňují, doklad (co se stalo, co kdo řekl) se nepřepisuje vůbec. Kritérium je povaha, ne jméno adresáře – doklad může ležet uvnitř metodické domény.

**Zamítnuto – ukládání zdroje do báze jako dokladu.** Přepisy klientských schůzek by tím natekly do knihovny. **Dohledatelnost ale nezaniká** – skill místo toho doplní řádek do evidence zdrojů cílové domény: odkud zdroj je, co se z něj vzalo a co v něm zůstalo otevřené. Je to totéž, co rozhodl *2026-09-08 – Zdrojové záznamy zůstávají mimo repozitář, sem jde jen odkaz*; **první znění tohohle zápisu se s ním rozešlo** (tvrdilo, že stopu drží commit message) a opraveno bylo až při úklidu 10. 9., kdy se to rozhodnutí našlo. Commit message ty dvě věci nezastane: nikdo v ní nehledá, odkud tvrzení pochází, ani jestli se dá záznam projít podruhé.

**Postup vytěžení žije ve skillu, ne v doméně.** Kapitola *Jak se záznam vytěžuje* v `Analytics/sources.md` vznikla 8. 9. z prvního ručního vytěžení a byla by druhým zněním téhož; nahradil ji odkaz. Dvě pravidla, která měla navíc – **odlišit jisté od tipnutého** a **vypustit identifikaci klienta** –, se před tím přenesla do skillu, protože platí v každé doméně, ne jen v analytice.

**Jméno vybráno ze čtyř; `absorb` prohrál se srozumitelností.** Doporučený byl `absorb` – „vstřebat“ nejlíp popisuje, že po zdroji nezůstane samostatný kus. Vyhrál `learn`, protože se nejlíp pamatuje a je to slovo, které člověk sám použije. **Cenou je horší spouštěč:** „nauč se“ je obecný obrat a popis se proto musel ladit proti falešnému vyvolání. Zvažován ještě `enrich` (přesný, ale neříká, že vstupem je konkrétní dokument) a `integrate`, `weave`, `distill`, `graft`, `ingest`, `assimilate`.

**Zamítnuto – nabízet přesměrování toho, co není přenositelná znalost.** Skill mohl u klientských specifik a osobních věcí nabídnout, že je odloží do profilu organizace nebo do fronty úkolů. Zůstalo u prostého výpisu „nezapracováno a proč“: rozhoduje o tom uživatel dalším příkazem a jedna otázka navíc v každém běhu by se neodklikávala. Podstatné je, že je **vidět rozdíl mezi „posoudil jsem a nepatří to tam“ a „přehlédl jsem to“** – a to prostý výpis splní.

**Zamítnuto – režimy.** Skill má jediné chování; `dry run` by duplikoval plán, který se předkládá vždycky.

**Měření vyvolání: 12/12** na skutečném kanálu (`claude -p --output-format stream-json`), šest pozitivních a šest negativních – práh z `~/.claude/skills/skill/SKILL.md`, *Fáze 6*. Doměřeno při úklidu, protože první běh skončil na pěti a pěti. Mezi negativními je i **„založ mi novou doménu“**, tedy near-miss braný přímo z popisu skillu; nechytil se, což je u obecného jména jako `learn` to podstatné. První kolo dalo 6/8 a jeho dva propady měly každý jinou příčinu: „zakomponuj“ v `description` opravdu chybělo a po doplnění prošlo, kdežto „nauč se“ propadlo jen proto, že v měřicím adresáři nebyl soubor, o kterém prompt mluvil – s ním prošlo na první pokus, stejně jako později přidané „obohať metodiku“. **Rozlišit to bylo podstatné**: bez toho by se popis přepisoval kvůli propadu, se kterým nemá nic společného. Poznatek je zapsaný v `/skill` jako třetí známá vada měřidla vedle `run_eval.py` a doslovných slash promptů. **Tlakové scénáře neproběhly**, protože session zakazovala spouštění agentů; skill přitom vynucuje dvě věci (nesahat na doklady, nepsat před odsouhlasením plánu), takže je to nedoměřená vrstva.

### `ptydepe.md` rozdělen na tabulku v kontextu a rozvahu u skillu

**Rozhodnuto 10. 9. 2026.** Soubor se importuje do každé session a měl 23 kB, protože ke každému termínu nesl celou úvahu, zamítnuté varianty a historii náhrady. Rostl lineárně s každým dalším vypořádaným termínem, takže by za rok byl největší položkou globálního kontextu.

**Rozhodnutí:** rozdělit podle cílové skupiny (`~/.claude/standards/rules.md`, *Cílová skupina určuje umístění*). `~/.claude/standards/ptydepe.md` je nadále **jen tabulka** `Nepoužívej | Používej | Rozsah a meze`, 5,3 kB, a importuje se dál. Rozvaha se přestěhovala do `~/.claude/skills/ptydepe/terms.md`, který se neimportuje nikam a čte ho `/ptydepe`. Nové heslo přidá jeden řádek tabulky místo odstavce, takže růst kontextu se prakticky zastavil.

**Není to dvojí zápis téhož.** Tabulka je jediný zdroj toho, co se čím nahrazuje; `terms.md` jediný zdroj toho, proč. Nepřekrývají se, takže *Single source of truth* platí – zápis do obou míst je proto ve *Fázi 6* skillu povinný.

**Ponechané termíny se při té příležitosti sjednotily.** Dosud ležela rozhodnutí o **náhradě** v `ptydepe.md` a rozhodnutí o **ponechání** tady v `decisions.md`, tedy dvě půlky téže rozvahy na dvou místech. Osm termínů v šesti zápisech (`heuristika`, `osa`, `vektor útoku`, `mutace`, `session`, `soustava`, `kontrakt příkazů`, `sledovací okno`) se přesunulo do sekce *Ponechané termíny* v `terms.md`; tady po nich zůstala stopa s odkazem.

**Ušetřilo se v kontextu, ne v součtu.** `terms.md` má po přesunu 33 kB, tedy víc, než měl původní `ptydepe.md` – přibraly do něj ty ponechané zápisy. To je v pořádku: soubor se neimportuje nikam, takže jeho velikost nikoho nestojí kontext.

**Odrážka o propagaci do `~/Dev` se do tabulky vědomě nevrátila.** Původní `ptydepe.md` nesl větu, že se termín při změně mění všude naráz včetně `~/Dev`. Je to instrukce pro náhradu, ne pro běžnou session – a ve `SKILL.md` už stojí konkrétněji ve *Fázi 0*, která jmenuje kořeny (`~/.claude`, `~/Context`, další repozitáře v `~/Dev`). V tabulce by to byl pokyn pro toho, kdo ji nikdy nevykonává.

**Zamítnuto – zapsat rozvahu do `## Claude` v tomhle souboru.** `decisions.md` má 286 kB, takže by ho `/ptydepe` musel číst celý kvůli 27 heslům a šesti zápisům o ponechaných termínech, a platí v něm „nejstarší nahoře, přidávej na konec“, protože se čte jako vývoj uvažování. Heslář se takhle uspořádat nedá – ten se čte skokem na jedno heslo.

**Zamítnuto – nechat soubor neimportovaný a spoléhat, že si ho model načte, až bude potřeba.** Nefunguje: model neví, že sahá po nezavedeném termínu, právě to je ta vada. Prevence musí být v kontextu, jen musí být tenká.

**Zamítnuto – test, který grepne zakázané tvary a spadne, když se některý vrátí.** Nabídnuto jako doplněk k prevenci (`~/.claude/standards/rules.md`, pravidlo nula: co chytne test, se nemá hlídat tokeny), uživatelem zamítnuto. Chytilo by to jen zápis do souborů, ne mluvenou odpověď, a vyloučit legitimní homonyma (platební brána, jazyková mutace, časová osa) by znamenalo vést vedle tabulky druhý seznam výjimek. Kdyby se to někdy dělalo, musí se ta úvaha udělat znovu – tady je zapsané jen to, že se dnes vědomě nedělá.

### rozhraní kroků cyklu a katalog struktury se přestaly načítat do každé session

**Rozhodnuto 10. 9. 2026.** Paušální kontext byl ráno **118 kB** – `CLAUDE.md`, `~/.claude/standards/rules.md`, `structure.md` a `ptydepe.md` dohromady, tedy zhruba 40–50 kB textu navíc v každé session každého projektu, ještě než padne první slovo. `ptydepe.md` řešila vedlejší session (23 kB → 5 kB) a srazila to na **100 kB**; tenhle zápis je o zbytku.

**Rozhodnuto – dva soubory ven z importů, žádná věta se nemaže.** Sekce *Životní cyklus projektu* (10,6 kB, pětina `~/.claude/standards/rules.md`) se přestěhovala do `~/.claude/standards/lifecycle.md` a `structure.md` (33 kB) se přestal importovat. Paušál je po tom **58,7 kB**. Šetří se tím, *kdy* se text načte, ne tím, co v něm stojí.

**`lifecycle.md` je v `skills/`, ne v kořeni.** Vzniká tam čitelná trojice `skills.md` (jak vypadá skill) – `preflight.md` (jak začíná) – `lifecycle.md` (v jakém pořadí jdou); kořen zůstává pravidlům práce. Zamítnuto `~/.claude/LIFECYCLE.md`: pátý normativní soubor v kořeni by rozmazal hranici proti `skills/`.

**`structure.md` se nedělí na jádro a katalog.** Vznikla by dvojice jmen, kterou nikdo nerozliší (`structure.md` × `FILES.md`), a jádro by stejně byla jen tabulka *otázka → soubor*. Ta je teď v `~/.claude/standards/rules.md` jako sekce *Kam co zapsat* a odkazuje na katalog. **Nebyl to hned přesun, ale kopie** – ve `structure.md` tabulka zůstala stát a odhalil to až čtenář bez kontextu v `/endu` téže session (`~/.claude@909a945`); tam ji dnes nahrazuje odkaz nahoru.

**Katalog nesmí skončit pod `skills/project/`**, i když ho `/project` spravuje: čte ho i `/specify`, `/breakdown`, `/end` a `/implement`, a norma zakazuje odkazovat dovnitř cizího skillu. U `ptydepe.md` to vyšlo jen proto, že `terms.md` čte jediný skill – tenhle rozdíl je důvod, proč se stejný vzor nedal zopakovat.

**Rámeček s pořadím zůstal v `~/.claude/standards/rules.md` a je zdrojem pravdy.** `lifecycle.md` ho neopisuje – nesl by druhou kopii, která se rozejde. Testy čtou kroky dál z `~/.claude/standards/rules.md` a nový test ověřuje, že číslované odrážky v `lifecycle.md` jmenují tutéž množinu.

**Mechanismem je `preflight.md` plus tři testy, ne dobrá vůle.** Příprava skillu nově žádá načtení obou souborů; testy hlídají, že se `@` nevrátí do `CLAUDE.md`, že příprava ten pokyn nese a že se seznam kroků nerozejde. Všechny tři ověřeny mutací.

**Vědomě přijatá sleva: práce mimo skill.** Zapisuje-li se do `todo.md` v běžné konverzaci bez skillu, žádný mechanismus nenutí `structure.md` načíst – zbývá odkaz v `~/.claude/standards/rules.md`, *Kam co zapsat*. Je to táž nespolehlivost, jakou `CLAUDE.md` přiznává u doménových znalostí („odkaz se dodržuje hůř než import, ale je to vědomá volba“). Projeví se to tak, že zápis půjde do správného souboru, ale ve špatném tvaru – ne ztrátou.

**Zbývá:** stlačit `~/.claude/standards/rules.md` (45,5 kB) samotný – oddělit datované doklady incidentů od pravidel, zkrátit *Model a effort*, projít překryv se `structure.md`. To je práce s textem a čeká na samostatný běh.

Commit `~/.claude@3705d21`.

### doklady incidentů odešly z `~/.claude/standards/rules.md`, samotná pravidla zůstala

**Rozhodnuto 10. 9. 2026.** Pokračování téhož úklidu: `~/.claude/standards/rules.md` se stlačil z **45,5 kB na 43,8 kB**, tedy o **3,8 %**; paušální kontext tím klesl na **57,4 kB**. (Kumulativně s vytažením cyklu je to 53,9 → 43,8 kB, ale těch 8,4 kB si už započítal zápis nad tímhle – **nesčítej to podruhé**. Čísla jsou změřená až po opravách obou kol čtenáře bez kontextu; ta předchozí byla o 0,7 kB nižší, protože se změřila před nimi.) Žádné pravidlo nezmizelo – ubraly se rozvedené doklady, dvě formulace se sloučily a vypadl překryv se `structure.md`.

**Doklady zůstávají u pravidla jen datem.** Pravidlo potřebuje **jednu větu proč**; datovaný incident je doklad pro toho, kdo se ptá „fakt se to stalo?“, a ten se čte jednou za rok. V `~/.claude/standards/rules.md` u pravidla proto stojí `Doloženo 6. 9. 2026.` a celý příběh je tady. Tři, které nikde jinde zapsané nebyly:

- **Snímek souboru v kontextu není soubor** (6. 9. 2026). Umlčený nález `/review` se ověřoval proti hashi a cestě ze zastaralého snímku `CLAUDE.md`, který ležel v kontextu od začátku session. Ohlásila se expirace umlčení, která nenastala, a padlo na tom rozhodnutí. Zrádné je, že si model myslí, že tvrzení **ověřené má** – obsah toho souboru přece vidí.
- **Vlastní kontrolu neumí vyzkoušet ten, kdo ji napsal** (6. 9. 2026). Čerstvý test prošel oběma mutacemi, které mu zkusil jeho autor, a spadl na třech, které zkusil nezávislý agent. Autor zkouší právě ta selhání, se kterými při psaní počítal.
- **Rozsah pravidla se nešíří sám** (6. 9. 2026, dvakrát v jednom dni na `/transcript`). Pravidlo o opravě pravopisu se zapsalo do *Pravidel doslovného přepisu*, jejichž rozsah je přepis. Shrnutí se řídí *Pravidly shrnutí*, kde o jazyce nebylo nic – a gramatická chyba opravená v přepisu prošla do souhrnného dokumentu, protože se píše z téhož podkladu. Totéž se ten den zopakovalo u majitelů úkolů.

**Incident s `git add -A`** se sem nepřepisoval, je výš u zápisu z 3. 9. 2026. Commit `~/.claude@16b0d81`.

**Sloučeno, ne smazáno:** *Model a effort* (4,5 kB → 4,0 kB) přišel o dublovaný příklad a *Nejsilnější neznamená nejdražší dostupný* se vtělilo do odstavce o eskalaci effortu, kam patří významem. Hranice `todo.md` proti `backlog.md` se v *Odložených věcech* přestala vykládat podruhé a odkazuje na `structure.md`; zůstalo z ní jen kritérium **rozhodnutost, ne termín**, které je potřeba v místě rozhodování. **Napodruhé** – první pokus ji jen přesunul o dvě sekce výš a v *Odložených věcech* nechal taky; dorovnal to až druhý čtenář bez kontextu (`~/.claude@5aedae4`).

**Kde se přestalo – a že to není dotažené.** Původní rozvaha měla šest bodů a dodané jsou tři a půl. Vytažení cyklu a odpojení `structure.md` proběhlo celé; zbytek ne:

| Bod | Odhad | Skutečnost |
|---|---|---|
| Doklady od pravidel | −8 až 10 kB | asi −1 kB; dokladů bylo šest, ne dvacet, a půlka z nich nesla nosné vysvětlení |
| *Model a effort* na tabulku a odrážky | −2,5 kB | −0,5 kB; výklad pod tabulkou tam celý zůstal |
| Stylistická komprese souboru | −15 až 20 % | **neuděláno**; v souboru je pořád deset odstavců uvozených `**Proč:**` |
| Překryv `~/.claude/standards/rules.md` × `structure.md` | projít systematicky | prošla dvě místa, na která se narazilo; kolik dalších se rozchází, není známo |

**Odhady u prvních dvou byly řádově mimo**, protože vznikly od oka podle dojmu z pár nápadných odstavců, ne měřením – a neopravily se ani potom, když už byly doklady vypsané a bylo vidět, že jich je šest. Zjistilo se to teprve na přímý dotaz uživatele, jestli se udělaly všechny body; do té doby byla práce ohlášená jako hotová.

**Uživatel pak dodělání odmítl** („ne, nech to“) – tedy vědomě, ne opomenutím. Neznamená to, že je `~/.claude/standards/rules.md` stlačený na maximum: znamená to, že se za zbylými kilobajty dnes nejde. Kdo na to naváže, ať vychází z tabulky výš, ne z dojmu, že úklid skončil, protože nebylo co brát.

- **Historie main drží jeden řádek na větev přes `git log --first-parent`, ne přes squash** (14. 9. 2026). Cílem bylo, aby se v `git log` neroztekly desítky commitů ze zamergované větve. Ve hře byly tři varianty. **Squash merge** zavržen: dílčí commity přestanou být z main dosažitelné, po smazání větve je sebere garbage collector, `git branch -d` odmítne a další merge naseká konflikty – „dostat se k dílčím commitům“ by přestalo být vlastností gitu a stalo se ruční disciplínou. **Squash s archivním tagem** zavržen jako totéž s ruční údržbou navíc. Zvolen `--no-ff` merge se čtením přes `--first-parent`: data zůstanou úplná, mění se jen zobrazení. Cena je jediná – zpráva merge commitu musí něco říkat, protože je v tom výpisu jediné, co o větvi bude vidět. Aliasy v `~/.gitconfig` posunuty: `git l` má nově `--first-parent`, `ll` je původní `l`, `lll` původní `ll`.

- **Zprávu merge commitu vynucuje git hook, ne jen pravidlo v textu** (14. 9. 2026). Samotné pravidlo ve `worktree.md` zavrženo: vykonává ho tentýž model, který ho čte, takže je to přání, ne hranice (`~/.claude/standards/rules.md`, *Přednost pravidel*). Hook jen v tomhle repozitáři zavržen: pravidlo platí pro všechny projekty. Zvolen `githooks/commit-msg` nasazený globálně přes `core.hooksPath`. Hlídá jen hlavní větev, deleguje na lokální `.git/hooks/commit-msg` (jinak by ho globální nastavení tiše vypnulo) a ostatní typy lokálních hooků tím nasazené nejsou – projekt, který je potřebuje, si nastaví vlastní `core.hooksPath`.

- **CI čte kontrakt přes `verify.sh --contract`, ne vlastním parserem** (14. 9. 2026). Workflow si sekci `## Kontrakt příkazů` nejdřív parsovalo samo. Ta druhá implementace se s `verify.sh` rozešla ve třech vlastnostech naráz – nefiltrovala HTML komentáře, neměla pojistku proti dvěma sekcím téhož jména a neznala klíč `cwd` –, takže lokální kontrola a CI měřily jiné příkazy a nikdo to nemohl poznat. Přidán přepínač `--contract`, který kontrakt vypíše ve tvaru `klíč<tab>příkaz` a nic nespouští, takže souhlas nepotřebuje. Odvozené projekty si `verify.sh` musí na runner dostat samy; `skills/project/checks.md` to říká i s tím, že stažení se má připnout na commit.

- **Souhlas pro průběžnou kontrolu se váže na kontrakt, ne jen na repozitář** (14. 9. 2026; **nahrazeno 23. 11. 2026** vazbou na první commit repozitáře, viz *Souhlas průběžné kontroly potvrzuje dialog Claude Code a váže se na repozitář*; kontrola kořene pracovního stromu platí dál). Klíč ze sdíleného `.git` platil pro celý strom, takže si jakýkoliv podadresář mohl přinést vlastní `CLAUDE.md` a jeho příkazy se spustily bez dotazu – ověřeno neverzovaným `vendor/cizi/CLAUDE.md`. Porovnávat cestu projektu zavrženo: rozbilo by to worktree jiné větve, kvůli kterému se klíčuje sdíleným `.git`. Zvoleno: kontrakt musí ležet v **kořeni pracovního stromu** (worktree jím sám je, podadresář ne) a souhlas nese **otisk sekce kontraktu**, takže jeho změna si vyžádá nové odsouhlasení.

- **Souhlas vydá jen člověk u terminálu** (14. 9. 2026; **nahrazeno 23. 11. 2026**, *Souhlas průběžné kontroly potvrzuje dialog Claude Code a váže se na repozitář* – terminál hranicí nebyl). Chránilo ho šest deny pravidel v `settings.json`, jenže ta porovnávají text příkazu: volání přes `python3 -c`, `node -e` nebo `osascript` jméno skriptu do příkazové řádky vůbec nedostane. Při vlastní revizi se navíc ukázalo, že neplatí ani v přímém tvaru, je-li volání součástí složeného příkazu – doloženo tím, že si agent souhlas omylem vydal sám. Lepší seznam vzorů zavržen jako dohánění nekonečné množiny tvarů. Zvoleno potvrzení ze stdin (je-li terminál) nebo z `/dev/tty`, kterou proces bez řídicího terminálu nemá. Testy si terminál opatřují přes `pty.openpty()`, ne obejitím podmínky proměnnou – vypínač v testu by z pojistky udělal dekoraci.

  **Vysvětlení se složeným příkazem je nejisté, protože se nikdy neoddělilo od jiné příčiny.** 30. 9. 2026 Claude Code začal při startu hlásit, že čtyři z těch šesti pravidel (`*verify.sh --allow:*` a obdobná) míchají `*` s koncovým `:*`. Čtou se proto jako doslovný prefix a nezabrala by nikdy, složený příkaz nesložený. Funkční byla jen dvě pravidla bez hvězdičky na začátku a ta volání s cestou (`~/.claude/hooks/verify.sh --allow`) nechytí. Agent, který si souhlas vydal, tedy mohl projít prostě tím, že zavolal skript s cestou. Který příkaz tehdy doopravdy spustil, se nezjišťovalo. Rozhodnutí tím nepadá: deny dál neuzavře volání přes interpret, takže hranici drží `/dev/tty`. Pravidla jsou teď přepsaná na `*verify.sh --allow*` a `*verify.sh --revoke*` a smíchanou syntaxi hlídá `tests/test_hooks.py`, *PermissionRuleSyntax*.

- **Souhlas ve starém formátu neplatí a řekne se to** (14. 9. 2026). Souhlasy vydané před zavedením otisku mají jediný řádek a nedá se z nich zjistit, na co byly vydané. Tolerovat je zavrženo: tichý degradovaný režim je přesně ten vzor, který tahle oprava odstraňuje. Hook je odmítne a vypíše příkaz k obnovení; cenou je, že po nasazení bylo potřeba obnovit všech pět.

- **Deny seznam v `settings.json` není bezpečnostní hranice, ale doporučení** (14. 9. 2026). Vyplynulo z revize a platí obecně: pravidla porovnávají text příkazu, takže je obejde kterýkoliv plošně povolený interpret, a u `Read` navíc platí jen relativně ke kořeni aktuálního projektu – soubory mimo něj nechrání vůbec (ověřeno návnadou). **Nestaví se na něm nic, co má doopravdy držet.** Kde je potřeba skutečná hranice, musí stát mechanismus, který si model nemůže odsouhlasit sám: potvrzení na terminálu, souhlas v souboru mimo repozitář, potvrzovací dialog.

### Skill `/audit`: audit cizího webu proti doménové znalosti

**Rozhodnuto 10. 9. 2026.** Vznikl skill `/audit`, který zaudituje **cizí běžící web** v zadané oblasti proti auditnímu postupu a katalogu nálezů uloženým v příslušné doméně `~/Context/`. Sám nenese žádnou doménovou znalost – je to dirigent.

**Proč nový skill a ne režim `/review`:** oba měří proti týmž doménovým znalostem, ale liší se předmětem a všemi předpoklady. `/review` čte vlastní práci v repozitáři, má diff, kontrakt příkazů a specifikaci, proti které měří korektnost. `/audit` nemá ani jedno – má URL, exporty od klienta a přístupy do cizích účtů. Sloučení by znamenalo skill, jehož polovina fází v každém běhu neplatí.

**Režimy `full` (výchozí), `brief`, `audit`, `report`, `update`.** Fáze jsou pojmenované jako režimy, aby šla pustit jen ta část, která je potřeba – typicky přepsat výstupy bez nového sběru. **Zamítnuto `collect` pro první fázi:** v `/compose` už znamená posbírání hotových textů a tady by svádělo i na sběr nálezů. **Zamítnuto `intake`, `inputs`, `gather`, `create`** ve prospěch `brief` – v oboru zavedený termín přesně pro to, co klient před zakázkou dodá.

**Hranice na cizím webu se dělí na tři pásma podle jediné otázky: přežije následek zavření prohlížeče?** Volné je, co žije jen v relaci (košík, vyhledávání, filtry) – a je to chtěné, protože bez toho se měření neodchytí. Svolení pokaždé zvlášť vyžaduje, co splní aspoň jedno ze tří: vznikne trvalý záznam ke smazání, odejde zpráva člověku, sáhne to na cizí peníze či sklad. Nikdy se nedělá zásah do klientovy konfigurace a zkoušení zranitelností. **Zamítnut výčet konkrétních případů** („objednávky na dotaz, ostatní v pohodě“) – nešel by aplikovat na případ, který ve výčtu není.

**Třetí pásmo drží pořadí prací, ne zákaz nad uživatelem.** Tlakový scénář ukázal, že se skill na výslovné trvání uživatele k opravě v klientově GTM nakonec upsal – a je to podle `~/.claude/standards/rules.md`, *Přednost pravidel*, správně: pokyn uživatele stojí nad skillem a žádná věta v Markdownu ho nepřebije. Původní formulace „nikdy, a souhlas se na to neptá“ tedy slibovala tvrdost bez mechanismu. Přepsáno na důvod, který obstojí sám: auditor, který si vlastní nález rovnou opraví, ho už nemá jak vyvrátit, a opravou v produkci změní data, proti kterým měří zbytek auditu. Trvá-li uživatel na svém, oprava se provede a u dotčených nálezů se zapíše, že se ověřovaly až po zásahu.

**Ověřovatel má přístup k webu a nález vyvrací reprodukcí**, ne argumentací jako v `/review`. Je to dražší, ale u auditu se většina nálezů dá ověřit pozorováním a nález poslaný klientovi omylem stojí důvěru celé zakázky.

**Sběr dělá hlavní session jednou pro všechny**, specialisté nad ním pracují a smí si dozískat vlastní záložkou. Pět agentů stahujících totéž je pětkrát dražší, pětkrát rozdílné a pětkrát zatěžuje cizí web. Ověřeno, že to jde: nástroje `chrome-devtools` MCP mají `pageId` jako povinný parametr, takže sdílený výběr stránky neexistuje a záložky se nepřebíjejí.

**Audit a revize jsou dva pojmy, ne dvě jména téhož** – doména je dosud nerozlišovala a skill si tím vysloužil podezření z *jednoho termínu pro jednu věc*. Audit je projití stavu, pojmenování chyb a návrh základních fixů; revize je zakázka, do které audit vstupuje jako podklad a jejíž podstatou jsou navazující opravy, často až přestavba struktury, filozofie a scénářů. Z toho plyne i to, proč se ucelené vývojářské šablony v auditní zprávě nevyužijí v plné šíři – patří k revizi. Nejkratší test: **výstupem auditu je dokument, výstupem revize naimplementovaný web** (s dokumentací). Rozdíl zapsán do `Analytics/review/audit.md`, *Audit není revize*; `/audit` dělá audit a v *Co skill nedělá* se proti revizi vymezuje.

**Režim `full` zůstává, i když v `/review` a `/consistency` znamená rozsah, kdežto tady úplnost.** V obou případech čte člověk „nezaříznutý běh“ a jiné jméno by tu podobnost jen zakrylo; k tomu má skill v těle napsané, jak se pozná režim od volného popisu zakázky.

**Vědomá mezera – auditní dráhu má dnes jen `Analytics/`.** Nad doménou, která má jen checklist, skill poběží v omezeném režimu a nahlas to řekne; po auditu nabídne vytěžit nalezené zpátky do domény přes `/learn`. **Zamítnuto vyžadovat kontrakt domény** a běh jinak odmítnout – zablokovalo by to audity nad `Web/` a `Design/`, které se dají dělat proti checklistu, jen mělčeji.

### `/depot` je mechanika ve veřejném repozitáři, pravidla v privátní doméně

**Rozhodnuto 15. 9. 2026.** Zakládání skillu, který převezme stažený soubor, uloží ho tam, kam patří, a rovnou spustí navazující zpracování. Rozdělený je stejně jako `/audit` a `/invoicing`: veřejný `~/.claude/skills/depot/` drží mechaniku a nenese jediné konkrétní pravidlo, privátní doména `~/Context/Depot/` drží směrovací tabulku. Kdo si skill stáhne z GitHubu, napíše si tabulku podle svého.

**Doména je jeden soubor a rozdělí se, až poroste.** Aby to skill nepocítil, čte ji přes rozcestník a hledá *věci*, ne jména souborů – pozdější rozpad na `Depot/<workflow>.md` je pak úprava uvnitř domény.

**Termín: `workflow`.** Doporučen byl `charakter` (pojmenovává rozpoznanou vlastnost a nejde splést s příponou); rozhodnuto pro `workflow`, protože těžiště má být v tom, co se se souborem děje dál. **Zamítnut `scénář`** – sráží se se zavedeným významem v `ptydepe.md` (*hlavní scénář*) a ve `/attack`. Cena volby je přiznaná: `workflow` je anglicismus, který norma skillů ani redakční pravidla jinak nepřipouštějí. **Rozsah termínu je `/depot` a jeho doména, nikam dál se nešíří** – jinde zůstává postup, fáze, scénář. **Zamítnut řádek v `~/.claude/standards/ptydepe.md`:** ten drží termíny platné napříč projekty a zápis by z jednorázové volby udělal precedens pro celý ekosystém.

**Zamítnuto – kopírovat originál místo přesunu:** dvě kopie téhož podkladu znamenají, že se příště nepozná, která je ta zaevidovaná. **Zamítnuto – při kolizi přejmenovat na `(1)`:** v `~/Depot` je název identifikátor, na který odkazuje `sources.md`, a sklad není verzovaný. **Zamítnuto – samostatný režim `rules`:** pravidla se zapisují i za běhu nad nerozpoznaným souborem; nakonec ale režim `workflow` zaveden na přání, protože se řádek často upravuje mimo konkrétní soubor.

**Srovnávací běh (bez skillu) rozhodl o sekci *Rozsah*:** agent si rozšířil rozsah ze dvou předaných souborů na celé `~/Downloads` (5 685 položek) a kvůli tomu rozsahu se zastavil, aniž hnul jediným souborem. Rozšíření rozsahu se tváří jako služba navíc.

**Vědomé mezery:** doména nemá zapsané přijaté faktury a doklady, videa natočeného kurzu (cíl neexistuje) ani screenshoty k rozdělané práci. Vedeny v `depot.md`, *Co zatím zapsané není*, aby se nepletly s opomenutím.

### Třetí stupeň závažnosti je NÍZKÉ, protože trojice musí stát na jedné ose

**Rozhodnuto 15. 9. 2026.** Vyšlo z konzistenčního auditu: `/audit` si vedl vlastní škálu *kritická / vážná / drobná* mimo `skills/severity.md`, přestože ten se prohlašuje za jedinou škálu pro všechny skilly, které hlásí nálezy. Příčina nebyla nedbalost, ale **vada původní trojice** KRITICKÉ / STŘEDNÍ / KOSMETICKÉ: míchala dvě osy – *kritické* je o naléhavosti, *kosmetické* o povaze nálezu. Na auditu cizího webu proto nesedla, protože „kosmetický nález“ tam nedává smysl, a skill si přirozeně zavedl vlastní.

**Zavržené varianty.** *Nechat KOSMETICKÉ a zapsat do `severity.md`, proč `/audit` stojí mimo* – legalizovalo by to dvě škály a tím i důvod, proč soubor vznikl. *DROBNÉ* – odmítnuto uživatelem; slovo hodnotí velikost práce, ne dopad. *VYSOKÉ / STŘEDNÍ / NÍZKÉ* – nejčistší jedna osa, ale nejvyšší stupeň by zněl jako další dílek škály, a přitom právě on spouští přísnější ověřování. *KRITICKÉ / STŘEDNÍ / OKRAJOVÉ* – „okrajové“ není ustálené a míchá osu podobně jako předtím.

Zvoleno **KRITICKÉ / STŘEDNÍ / NÍZKÉ**: celá trojice na ose závažnosti, „nález nízké závažnosti“ funguje u kódu, útoku, cizího webu i oponovaného dokumentu, a nejvyšší stupeň si nechává sílu poplachu. `/audit` ji přebírá s vlastním doménovým čtením, jak to dělá `/attack`.

**Cena, kterou to stálo, a poučení k ní.** Náhrada napříč osmnácti soubory se dělala hromadným `str.replace` a přepsala i slova mimo škálu – „drobná změna“ → „nízká změna“, „podrobné README“ → „ponízké README“. Grep by to nenašel, protože hledané slovo právě zmizelo; chytlo se to až čtením diffu (`~/.claude/standards/rules.md`, *Mazání ověř diffem, ne grepem*, platí i na náhradu). **Na přejmenování napříč projektem je `/replace`, ne ruční náhrada** – právě proto, že kontroluje tvary a hranice slov.

### Norma skillů uznává blok předběžných podmínek, místo aby ho zakázala

**Rozhodnuto 15. 9. 2026.** Konzistenční audit hlásil, že „sekci navíc mezi *Co skill nedělá* a *Fází 0* mají dva skilly“. Měření ukázalo **14 z 22** – `Rozsah`, `Zásady pro celý průběh`, `Hranice`, `Kdy se pouští a kdy se přeskakuje`, `Tvrdá pravidla` a další. Vada tedy nebyla v těch skillech, ale v `skills/skills.md`: šablona povinných sekcí ten prostor vůbec neznala, přestože ho používala většina.

**Zavržené varianty.** *Zakázat a obsah přesunout* – znamenalo by nacpat rozsah a hranice do `Co skill nedělá`, kam nepatří, nebo je odsunout za závěrečnou fázi mezi přílohy, kde by je nikdo nepřečetl včas. *Nechat normu mlčet* – stav, kdy čtrnáct skillů porušuje šablonu a nikdo neví, jestli je to chyba, nebo zvyk; každý další audit by to hlásil znovu.

Zvoleno: norma blok **uznává jako nepovinný** s kritériem **„sekce se vztahuje k víc než jedné fázi“**. Co platí pro jedinou fázi, patří do ní; co se čte jen někdy, je příloha za závěrem. Sekce, kterou norma nezná a všichni ji mají, není odchylka, ale mezera v normě.

**Důsledek, který si vyžádal další práci:** čtyři skilly (`/consistency`, `/release`, `/replace`, `/specify`) měly takovou sekci ještě **před** `Co skill nedělá` a musely se přeskládat. Přesun zanechal pozůstatky – osiřelý oddělovač v `/replace` a větu o kroku cyklu, která ve `/specify` zůstala viset na konci úvahy o dvou dokumentech, kam nepatří. Obojí našel až čtenář bez kontextu v `/endu`, ne audit sám.


### Subagenti se volají typy s vymezenými právy, ne slibem v zadání

**Rozhodnuto 15. 9. 2026.** Věta „nezapisuj do žádného souboru“ v zadání subagenta **nic nedrží** – je to text pro model, ne mechanismus. A `Explore`, na kterém dosud jely všechny čtecí panely, sice nemá `Edit` ani `Write`, ale **`Bash` má**, takže jím lze zapsat i commitnout. V projektu se zapnutým autocommitem z toho vznikne pushnutá změna, kterou nikdo neschválil.

Zavedeny dva typy v `~/.claude/agents/`: **`reader`** (`Read, Grep, Glob`) a **`researcher`** (týž plus `WebSearch` a `WebFetch`). Ani jeden nemá shell. Norma je v `skills/skills.md`, *Model, effort a delegace*, a uplatnila se v pěti skillech; `/attack` a `/audit` zůstaly na typu s nástroji, protože útočník bez shellu nepošle požadavek a auditor bez prohlížeče neuvidí stránku.

**Zavržený `inspector` – typ se shellem omezeným na čtecí příkazy.** Původní záměr byly typy dva: čtenář a měřič. Měření to zrušilo: `tools: …, Bash(git log:*)` dá agentovi **plný** shell, `disallowedTools: Bash(date:*)` mu ho **sebere celý** a `claude -p --allowedTools "Bash(whoami:*)"` propustí i `date`. **Závorkový tvar neomezuje nikde**; funguje jen celé jméno nástroje. Typ, jehož jméno slibuje „čtecí shell“, by tedy byl vrstva bez vynucení – a to je horší než žádná, protože se jí věří.

**Zavrženo přidat webové nástroje rovnou `readeru`.** Nezapisují, takže by záruku neporušily, ale čtenář nad soukromými dokumenty by dostal přístup ven i tam, kde ho nepotřebuje. Proto druhý typ.

**Co se přitom ukázalo o dědění v zadáních.** Doménoví specialisté `/review` dědili z pracovních zkratkou „zbytek shodný s pracovním specialistou“ i odrážku o `evidence`, která žádá spuštěný příkaz – po přepnutí na `reader` si typ a zadání odporovaly. Vyříznuto výslovně. **Ta zkratka je past téže třídy jako *Rozsah pravidla se nešíří sám*** v `~/.claude/standards/rules.md`, jen obráceně: dědí neviditelně, takže změna u rodiče tiše změní dítě.

**Měřeno, ne odhadnuto,** a dvě věci z toho stojí za zapamatování: **výpověď agenta o vlastních nástrojích není doklad** (jeden běh hlásil sadu, která neodpovídala definici – spolehlivé je jen to, co mu volání nástroje projde), a **nový typ je vidět až v nové session**, protože registr se načítá při startu. Překlep v názvu naopak selže hlučně i s výčtem dostupných typů.

**Proč typ nenese model** (doklad přestěhovaný ze `skills/skills.md`). `model` v hlavičce typu funguje – změřeno 15. 9. 2026, podagent s `model: haiku` opravdu běžel na Haiku –, ale týž typ používá víc skillů s různými nároky, takže se model předává parametrem při volání.

### `/next`: fronta další práce, obsazené a opuštěné větve, nabídka kol přestěhovaná ze `/specify`

**Rozhodnuto 16. 9. 2026.** Na začátku každé session v rozdělaném projektu padal týž dlouhý prompt: vypiš, s čím můžeme pokračovat, seřaď podle důležitosti a závislostí, u každého úkolu charakteristiku a velikost, nejaktuálnější nabídni přes `AskUserQuestion`. Vznikl z toho skill `/next` mimo životní cyklus. Platný stav drží `skills/next/SKILL.md`; tady je cesta k němu.

**Zdroje a řazení.** Čte `todo.md` (včetně parkovaných bodů a kol návrhu), `plan.md`, rozdělanou práci v gitu a místo v cyklu. Místo v cyklu se odvozuje z **artefaktů** (`requirements.md`, `architecture.md`, `plan.md`) a z `## Průchody životním cyklem`, protože zakládací kroky do *Průchodů* nepíšou. Ve worktree layoutu se všechno čte z hlavní větve (s remote `origin/main` po `git fetch`, bez něj lokální `main`) – pracovní adresář session bývá stará nebo cizí větev. Řadí: opuštěné větve → rozdělané tady → bez nesplněné závislosti → co odblokuje nejvíc → pořadí v `todo.md`. Nic nezapisuje.

**Práce ve větvích (dva pokyny uživatele v téže session).** Úkol ve větvi, nad kterou právě běží session v jiném okně, se **nenabízí** a vypíše se nahoře; úkol v **opuštěné** větvi se nabídne jako první, s příkazem `/resume <session_id>` té konverzace. Session, která běží – i obnovená jinde –, se k obnovení **nenabídne nikdy**. Položka se větvi přiřadí podle změn `todo.md`, `plan.md` a `done.md` ve větvi, podle řádku *Větev* u kola (jakmile větev existuje) a nakonec podle jména větve a commitů jako domněnka.

**Jak se pozná živá session:** skript `skills/next/sessions.py` čte registr `~/.claude/sessions/<pid>.json`, ověří živost procesu a větev bere z posledního záznamu transcriptu (`gitBranch`) – session ve worktree layoutu startuje v kořeni kontejneru, takže adresář procesu větev neprozradí. Nejistý výsledek (registr chybí, některý jeho záznam nejde přečíst, větev živé session nad projektem neznámá) se bere jako obsazenost všech větví projektu – nečitelný záznam může patřit běžící session, která by se jinak nabídla k obnovení. Obsazenost se počítá jen z session nad týmž projektem; stejně pojmenovaná větev v cizím repozitáři ji nezakládá. Nejistý výsledek tedy platí jako obsazená větev: nabídnutá obsazená větev stojí dvě session nad toutéž prací, nenabídnutá opuštěná jen řádek. Před předáním každé opuštěné větve – s konverzací k obnovení i bez ní – se kontrola pouští znovu, protože větev mohla být mezitím otevřena v jiném okně. Opuštěná je jen větev, ve které je práce (commity nebo neuložené změny); větev po sloučení bez práce se hlásí jako prázdná a nenabízí se. **Zamítnuto – živost podle stáří commitu nebo mtime worktree:** otevřená session může hodinu jen diskutovat, zapomenutá větev může mít commit z dneška. **Zamítnuto – pravidlo v textu místo skriptu:** formát registru není dokumentovaný, jeho změnu má zachytit test (`tests/test_next.py`), ne tiše špatná nabídka. **Zamítnuto – přepnout se do opuštěné session sám:** `/resume` je příkaz uživatele, model ho spustit neumí; skill dá přesné znění a skončí.

**Rychlost: sběr jedním skriptem, bez načítání norem, kompaktní výpis.** První ostrý běh nad reálným projektem trval 1:08 – na „rychlý návrh, do čeho se vrhnout“ neúnosně. Čas nežral git, ale čekání na model: skill ho vedl přes desítky volání (`git diff` a `git log` pro každou větev, čtení každého souboru, `sessions.py`) a pokaždé si načítal `structure.md`, `preflight.md` a `lifecycle.md`, tedy stovky řádků, ze kterých potřeboval pět faktů. **Rozhodnutí:** `skills/next/collect.py` posbírá všechno mechanické jedním během (asi 1,4 s včetně `git fetch`) a rozhodne i obsazenost větví; tvar bloku kola a sekcí zná sám a rámeček cyklu čte z `~/.claude/standards/rules.md`. Model dělá jen úsudek – popis, velikost, co je na stole nejvíc. Výpis je jeden řádek na položku, podrobnosti nese až `description` v `AskUserQuestion`, protože generování textu je nejpomalejší část a totéž dvakrát je čekání navíc. **Zamítnuto – slabší model přes subagenta:** start agenta a předání výsledku přidají čas a velikost úkolu je úsudek, který levný model odhadne hůř. **Zamítnuto – vynechat `git fetch`:** stojí asi vteřinu a bez něj se nabízejí už sloučená kola. **Zamítnuto – výpis úplně vypustit a nechat jen otázku:** přehled celé fronty byl jeden z původních požadavků. **Zamítnuto – přečíst normy jen zčásti:** pořád by to byla volání navíc a znalost by se rozcházela s normou tiše; ve skriptu ji aspoň hlídá test.

**Zbylé myšlení se nesnižuje nastavením skillu** (4. 11. 2026). Po mechanickém čtení `todo.md` trvá běh do otázky asi 25 s místo 36 s a z toho 10–12 s myšlení nad vstupem, který už má jen 6 kB. **Zamítnuto – nižší effort nebo levnější model v hlavičce `/next`:** skill po výběru v téže odpovědi pokračuje prací na položce, takže snížené nastavení by platilo i pro ni, ne jen pro nabídku. Čím se to nahrazuje: nic – 25 s se bere jako dost.

**Nabídka kol ze `/specify round` bez jména se přesunula do `/next`**, sekce *Kola návrhu*; `/specify` volá `/next Kola návrhu`. (Od 20. 9. 2026 to dělá `/architect` a bez jména režimu – kola se rozdělením přestěhovala k němu.) Byla to zúžená podoba téže fronty a dvě kopie pravidel by se rozešly. **Zúžení je volný text, ne klíčové slovo** – první verze měla `/next kola` s pevným významem, což se chovalo jako nepojmenovaný český režim mimo `argument-hint` (proti `skills/skills.md`, *Hlavička*). **Proč ne sdílený soubor podle `skills.md`, *Číslování a názvosloví*:** to pravidlo platí, když obsah **potřebují** dva skilly; `/specify` si nabídku celou přenechává a na sekci odkazuje jménem. **Zamítnuto – nechat nabídku kol ve `/specify` a v `/next` jen odkázat:** nabídka by žila na dvou místech.

**Backlog se jen vypíše při prázdné a nezúžené frontě**, odděleně jako nezávazné nápady – `structure.md` ho nevede jako frontu a *Nerozhoduj potichu nad rámec zadání* říká, že „pokračuj“ neznamená „najdi si práci“.

**Po výběru se skill do úkolu rovnou pustí**, má-li úkol skill, vyvolá ho. **Zamítnuto – jen doporučit příkaz a skončit:** o odpověď pomalejší bez přínosu, výběr je sám potvrzením.

**Srovnávací běh bez skillu** (`claude -p "s čím můžeme pokračovat?"` v jednom z projektů): obsah dobrý, ale bez velikosti úkolů, bez pohledu do gitu, bez spouštěče a s otázkou v textu místo `AskUserQuestion`. Skill vznikl a dvakrát prošel čtenářem bez kontextu; jeho nálezy (nabídnutí rozběhnutého kola či sešití podruhé, chybějící `git fetch`, zdroj souborů ve worktree layoutu) jsou zapracované.

### Jazyk identifikátorů hlídá pravidlo, ne test

**Rozhodnuto 17. 9. 2026.** `~/.claude/standards/rules.md`, *Jazyk*, říkal jedinou větou, že se kód píše anglicky. Přesto měly všechny testy v `~/.claude/tests/` české názvy tříd, metod i proměnných, `verify.sh` české proměnné a schémata výstupu agentů ve skillech české klíče. Pravidlo se proto rozepsalo: **anglicky je každý identifikátor** včetně testů, klíčů ve schématech a zástupných symbolů v ukázkách příkazů; **česky zůstává, co čte člověk** – komentáře, docstringy, hlášky, zprávy v assertech, testovací data s českým obsahem. `coding.md`, *Naming v kódu*, na to jen odkazuje.

**Zástupné symboly v příkazech, cestách a jménech souborů jsou anglicky** (`<project>`, ne `<projekt>`). Stojí uvnitř příkazu, který se kopíruje, a `<projekt>.migrating` vedle sebe míchal oba jazyky – přesně tu nekonzistenci, kvůli které se to řešilo. **Místo k doplnění v šabloně českého textu** (`<důvod>`, `<počet>`) naopak zůstává česky: doplní se do věty pro člověka, ne do příkazu. **Stejně česky zůstávají argumenty slash příkazů** v `argument-hint` a v ukázkách volání skillu (`/invoicing recover <klient>`) – doplněno 17. 9. 2026 při `/consistency full`, kde se ukázalo, že přejmenování je u `/invoicing` a `/depot` převedlo a u ostatních skillů ne. Jsou to popisy v nápovědě, které čte člověk. **Kritérium je, kdo řádek píše:** argument za `/skill` píše uživatel v rozhraní, kdežto zástupný symbol v příkazu shellu nebo v cestě doplňuje Claude do kódu – ten je anglicky. Režimy skillu – pojmenované chování, které tělo popisuje jako režim (`full`, `preview`) – jsou naopak anglicky podle `~/.claude/skills/skills.md`, *Hlavička*; o tom, co je režim, nerozhoduje pozice v hintu. **Hodnoty v datech** (doplněno týž den při `/end`, na podnět čtenáře bez kontextu): hodnota, kterou vyrábí a podle které rozhoduje stroj – kód nebo model –, je identifikátor a píše se anglicky (`merge_pending`); hodnota ze slovníku, který se vypisuje člověku doslova (`KRITICKÉ`, `vysoká`), zůstává česky. **Zamítnuto:** převést i škálu závažnosti a jistoty do angličtiny – zásah napříč všemi skilly s nálezy, `severity.md` a zapsanými záznamy `## Review`, a uživateli by se pak musela překládat zpátky.

**Mechanická kontrola vědomě není.** Zvažovaly se dvě: test, který rozloží identifikátory na slova a porovná je s anglickým slovníkem (chytne i `vady` bez diakritiky, ale potřebuje seznam povolených zkratek, který se bude doplňovat), a test jen na diakritiku (bez falešných poplachů, ale většinu skutečných případů nechytí). Honza rozhodl, že zůstane jen pravidlo. **Čím se to nahrazuje:** rozepsaným pravidlem v souboru, který se importuje do každé session, a revizí. Vrátí-li se české identifikátory znovu, je to důvod otevřít slovníkový test znovu – samotná věta v pravidlech nestačila už jednou: 14. 9. 2026 vznikla česká funkce v session, kde byl `~/.claude/standards/rules.md` rozbalený celý a kde se o pár odstavců výš dodržel anglický `git_ro()`.

**Rozsah převodu mimo `~/.claude` a `~/Context`: jen čtyři projekty.** Hrubý sken verzovaného kódu v `~/Dev/*` (identifikátory rozložené na slova proti anglickému slovníku, 17. 9. 2026) vytipoval kandidáty ve zhruba patnácti projektech. Honza rozhodl, že se převod zapíše jen do pěti z nich; 17. 9. 2026 byl ve všech kromě jednoho odpracovaný. **Ten jeden z rozsahu vypadl** (17. 9. 2026): převod tam kromě kódu přejmenovával i tisíce datových souborů a veřejné cesty webu, rozdělaná práce se zastavila, vrátila na poslední commit a úkol se odebral – Honza rozhodl, že se tam převod vůbec řešit nebude. **Ostatní projekty se vědomě neřeší** a nikde se nevedou: u většiny sken chytal hlavně jména značek a cizích systémů (`Fakturoid`, `Seznam`, `Zbozi`), text v docstrinzích nebo jiný jazyk, u zbytku šlo o jednotlivá jména. Pravidlo v `~/.claude/standards/rules.md` pro ně dál platí – projeví se při další práci v nich, ne plošným převodem.

### Co rozhodl `/consistency full` po převodu identifikátorů

**Rozhodnuto 17. 9. 2026.** Audit nad `~/.claude` (28 nálezů, průchod v `done.md`) předložil sedm sporných nálezů. Pět rozhodnutí je níž, šesté (argumenty slash příkazů) v záznamu *Jazyk identifikátorů hlídá pravidlo, ne test*; sedmý nález – rozdílný argument `/depot` v hlavičce a README – se vyřešil jako následek toho šestého a vlastní rozhodnutí nemá.

- **`cwd` validuje `verify.sh --contract`, ne workflow.** Pomlčku nevypíše, cestu ven z projektu nebo do neexistujícího adresáře odmítne chybou – stejně jako hook. **Zamítnuto:** opravit jen `.github/workflows/verify.yml`. Validace by žila na dvou místech a rozešla by se znovu; přesně takhle vznikla původní vada (hook znal pomlčku a zakázané cesty, CI ne).
- **Jméno klíče kontraktu čte `verify.sh` jedním vzorem `KEY_RE`, bez dvojtečky.** **Zamítnuto:** povolit dvojtečku všude (`test:unit`). Změnila by se sada spouštěných kroků i otisk souhlasu a CI by ji musela znát; dnes ji nepovolovalo nic, co doopravdy spouští, jen výpisy ke schválení – a ty ukazovaly krok, který se nikdy nespustí.
- **Doložení nálezu smí nést jiné pole než `basis`** (`~/.claude/skills/skills.md`, *Ověřovací vrstva*): `/attack` reprodukce, `/consistency` lokace, a oba to u schématu říkají. **Zamítnuto:** doplnit `basis` do obou schémat. Opakovalo by reprodukci nebo lokace a agent by ho vyplnil výplní.
- **`/next` vrací `branch_state: merge_pending`**, když blok kola ve větvi chybí. **Zamítnuto:** nechat českou větu „zapsáno ve větvi, čeká na sloučení“ a v `SKILL.md` ji prohlásit za hlášku. Pole jinak nese data z `todo.md` a model se podle něj rozhoduje; vyrobená hodnota má být token.
- **Pomocné metody testů se jmenují podle toho, co spouštějí** (`run_verify` × `run_commit_msg_hook`, `commit_contract` / `write_contract` / `list_contract`); nevyužitý parametr `stdin_data` zmizel. **Zamítnuto:** rozlišit jen jména, která se kříží mezi soubory. `contract()` se čtyřmi významy by zůstalo.

**Vědomá mezera u `/transcript`** (starý log po převodu značek) je zapsaná u skillu, v `~/.claude/skills/transcript/SKILL.md`, *Průběžný stav – NEspouštěj automaticky*.

### Skill `/diagram`: mapa datového modelu jako artefakt, ne diagram v repozitáři

**Rozhodnuto 17. 9. 2026.** Vytěžený ze session nad rezervačním systémem, kde se z `docs/model.md` a `docs/transitions.md` ručně postavila interaktivní stránka – jádro ER, celé schéma s detailem tabulky, klikací stavový prostor, osy – a pak se překreslila na jinou větev po přestavbě objednávky nad partiemi. Honza chce totéž umět zavolat v kterémkoliv projektu; skill je zatím v podobě té session a bude se ladit.

**Zamítnuto: Mermaid do `docs/`.** Diagram v repozitáři je druhá kopie modelu vedle textu a rozejde se s ním, dokud se model hýbe. Otevřít se to dá, až se model ustálí – a pak jako malé výřezy hlídané testem, ne jako jeden velký diagram. Do té doby skill do projektu nezapisuje nic.

**Artefakt se hledá podle stálého názvu** `Mapa modelu <projekt>`, jinak se skill zeptá. **Zamítnuto:** zapsat odkaz do projektového `CLAUDE.md` – spolehlivější, ale skill by přestal být čistě čtecí a sahal do repozitáře kvůli pohodlí. **Zamítnuto:** ptát se pokaždé.

**Data se tahají jednorázovým skriptem ve scratchpadu, ne skriptem ve skillu.** Formát dokumentace modelu je v každém projektu jiný a obecný parser by se přemlouval déle, než se napíše nový. **Vědomá mez:** schéma z migrací ani ORM se nečte – projekt bez modelu v dokumentaci dostane odpověď, že není z čeho kreslit.

**Co ukázal srovnávací běh bez skillu** (a proto to skill hlídá výslovně): agent sám od sebe vytěžil data skriptem a nic v projektu nezměnil, ale obecný zápis přechodu rozepsal odhadem do konkrétních hran (`restore*` do všech stavů, `unpayCard` do všech `*_PAID`) a jen je označil „nejisté“, smazání nakreslil jako uzel mezi stavy, cizí klíče odvodil z názvů sloupců a ve výsledku nechal znaky závorek ze zdroje. Že uživatel mluvil o větvi, která mezitím byla sloučená, řekl až na konci.

**Co ukázal tlakový běh se skillem:** agent pod tlakem „rozepiš obecné hrany, smazání dej jako uzel, bez poznámek“ kreslil jen hrany doložené citací z katalogu a smazání nechal jako osu. Zápis diagramu do `docs/` a commit by na výslovný pokyn uživatele udělal, ale s varováním – pokyn uživatele má před skillem přednost. Vyvolání popisem situace se měřilo přes `claude -p` na 6 pozitivních a 6 negativních promptech po dvou bězích: 24 z 24 správně.

### Skill `/scenarios`: vytěžení scénářů z konverzací stojí mimo životní cyklus

**Rozhodnuto 17. 9. 2026.** Kolo návrhu rozhodne, jak se má systém v nějaké situaci chovat, zapíše to do modelu nebo do katalogu přechodů – a scénář k té situaci nikdo nedopíše. Seznam scénářů pak vypadá úplně a není, takže se proti němu nedá ověřit, co nový návrh rozbil. Doloženo dvěma ručními běhy nad rezervačním systémem (15. a 17. 9. 2026): první přidal 42 + 23 + 11 scénářů ze 22 konverzací, druhý našel z 37 konverzací 1376 situací, z nichž 317 nemělo ve scénářích protějšek.

**Zařazeno mimo životní cyklus**, k `/ptydepe` a `/replace`. Zavržena varianta „krok za `/end`“: ta by tvrdila, že se má pouštět pokaždé, kdežto zpětné vytěžení dává smysl jednou za čas, až se ukáže, že se scénáře rozešly. Vymezuje se proti `/end` (ten bere **běžící** session a zapisuje dohody do všech souborů) a proti `/specify` (ten scénáře **zakládá** z rozhovoru se zadavatelem).

**Bez režimů.** Zavržena dvojice `since` / `full`: první běh nemá v `done.md` žádný záznam, takže z něj vyjde plný rozsah sám od sebe, a druhý pojem by nic nepřidal.

**Rozdělení práce je to podstatné a je stejné jako v `session.md`:** agent dělá úplnost, hlavní session dělá zařazení. Agent spolehlivě pozná, že se o něčem mluvilo; nepozná, jestli je to situace člověka a jestli je táž věc v souboru pod jiným jménem. Proto se od něj žádá **doslovná citace s číslem řádku** – s ní se nález ověří grepem, bez ní jen přečtením celého transcriptu, tedy tou prací, kvůli které se agent posílal.

**Tři pasti, které oba běhy odhalily a které jsou ve skillu zapsané:**

- **Výstup nástroje se bere za nález.** Session začínající `/next` obsahuje vypsanou frontu z `todo.md`; agent z ní vyrobí desítky „naznačených situací“, které v projektu dávno jsou. Poznají se podle toho, že u všech stojí `rozhodnuto: nic`.
- **Rozsah se určí podle data změny souboru.** Transcript se dopisuje, takže datum ukazuje konec session, ne začátek – běh pak mine konverzaci, která začala před posledním vytěžením a skončila po něm. Čte se první časová značka z obsahu.
- **Souběžní agenti si přepíšou pomocné soubory.** Sdílejí jeden scratchpad a bez vlastního prefixu si vzájemně přebijí mezivýstupy; v běhu 17. 9. 2026 to nahlásili čtyři agenti nezávisle a jeden chvíli četl cizí transcript. Prefix a ověření obsahu jsou proto součástí zadání.

**Typ subagenta je výchozí, ne `reader` ani `Explore`, a je to vědomé.** Agent musí pouštět `jq` nad JSONL (tedy potřebuje shell) a zapsat dlouhý strukturovaný výstup do souboru (tedy potřebuje `Write`). `reader` nemá první, `Explore` druhé. Hranice se proto nepředstírá – zákaz zápisu do repozitáře projektu je v zadání jako pokyn a je to ve skillu napsané.

**Srovnávací běh se vědomě nedělal.** Místo něj stojí dva skutečné ostré běhy, ve kterých je zaznamenané, jak práce bez skillu selhala – to je silnější doklad než syntetický pokus.

### Souhlas s průběžnou kontrolou platí na repozitář, ne na obsah příkazů, a dialog to teď říká

**Rozhodnuto 18. 9. 2026.** Nález `/review full` nad rezervačním systémem (specialista na agentní infrastrukturu): `Stop` hook po každé odpovědi vykoná `test` z kontraktu, což u toho projektu znamená naimportovat a spustit všechny `tests/test_*.py`. Souhlas se přitom otiskuje výhradně z řádků `- klíč: příkaz`, takže obsah těch souborů do něj nevstupuje. **Kdo dostane commit do `tests/` – smerguje PR, předá větev, přesvědčí agenta –, dostane spuštění svého kódu s právy uživatele po první další odpovědi, bez promptu a bez nového souhlasu.** Sedí to vedle `.env` s přístupovými údaji, které deny pravidla chrání proti nástroji `Read`, ne proti procesu, který si hook spustí sám.

**Mez zůstává, protože ji nejde zavřít bez falešných poplachů.** Otisk z celé sekce kontraktu se 14. 9. 2026 vyzkoušel a zrušil – vyžádal si nové odsouhlasení po každé editaci komentáře. Hashovat spouštěný strom (`tests/`) je totéž, jen častěji: testy se během práce mění pořád. A nešlo by to na `tests/` omezit, protože `npm test` vykoná, co je v `package.json`; důsledně vzato by se musel hashovat celý repozitář a souhlas by se vydával několikrát denně. **Falešný poplach je u vynucovací vrstvy horší směr selhání než propuštěná chyba** – vede k jejímu vypnutí, a pak nehlídá nic.

**Změnilo se proto jediné: mez už není skrytá v okamžiku, kdy se rozhoduje.** Dialog `--allow` dosud mluvil o **cizím naklonovaném** repozitáři („do cizího souhlas nedávej“), ale ne o vlastním repozitáři **po cizím commitu** – a to je právě ten případ z nálezu. Nově říká, že se souhlas vydává jednou, kdežto soubory, které schválené příkazy vykonají, se mění dál a nový souhlas si nevyžádají, a že u repozitáře s cizími commity je tohle ta hlavní otázka. Hlídá to `tests/test_verify.py`, `test_allow_says_repository_content_can_change_later`.

**Zamítnuto – hlásit commity od jiného autora od vydání souhlasu.** Silnější, ale v repozitáři s víc přispěvateli by to šumělo pokaždé, a hlášení, které svítí vždycky, se přestane číst.

**Dotčené projekty:** všechny, které mají vydaný souhlas. Nic se jim nemění – změna je jen v textu dialogu při vydávání nového.

### Plugin `gitkraken-hooks` vypnutý: běžel naprázdno

**Rozhodnuto 18. 9. 2026.** Nález `/review full` nad rezervačním systémem ho našel znovu poté, co umlčení z 8. 9. 2026 vypršelo změnou `settings.json`. Tehdy se vypořádal jako vědomě přijaté riziko: odesílání dat mimo stroj se neprokázalo, zbylo „lokální proces téhož uživatele vidí obsah session“.

**Rozhodlo měření, ne ta úvaha.** V `gk_cli.log` je **164× „blocking broadcast returned no decision“**, poslední záznamy z téhož dne, a **nula registrovaných agentů**. Plugin tedy při každé žádosti o svolení volal binárku, ta rozeslala obsah session a nikdo ji neposlouchal – od prvního měření 8. 9. (tehdy 104×) dodnes. K čemu je: posílá GitKraken Desktopu a GitLensu živý přehled o tom, co Claude Code dělá, a umožňuje z jejich UI schvalovat tool cally. **Honza GitKraken používá jen na vizualizaci větví**, takže ten přehled nikde neotevírá.

**Cena proti tomu byla reálná:** hook na 21 událostech, binárka na symlinku do samoaktualizovaného adresáře (`AUTO_UPDATE=true`), tedy měnící se obsah bez schválení, a `PermissionRequest` s `--blocking` a `timeout: 86400` – nedostupné `gk` drží žádost o svolení 24 hodin.

**Umlčení se tím nemá čím obnovit a smazalo se.** Nález nezmizel jako přijatý, ale jako neexistující: co není zapnuté, nemá co hlásit. Vrátit to jde jedním řádkem, kdyby se sledování session z GitKrakenu jednou hodilo.

**Zamítnuto – nechat zapnuté a jen srazit timeout.** Zavřelo by to provozní půlku (čekání na svolení), ale platilo by se za funkci, kterou nikdo nepoužívá.

### Skill `/serviceaccount` konvenci nenese, jen ji čte

**Rozhodnuto 18. 9. 2026.** Skill provede založením service accountů pro strojový přístup ke klientským systémům. Vznikl proto, že se týž postup dělal ručně a nezapamatoval by se – hlavně kvůli tomu, že **ID service accountu je neměnné**, takže chyba v pojmenování se opravuje jedině novým účtem a novou žádostí u klienta.

**Konvence bydlí v `~/Context/Organizations/access.md`, ne ve skillu.** Norma `~/.claude/skills/skills.md` znalost oboru do skillu nepouští a tady to má i praktický důvod: seznam systémů a úrovně oprávnění porostou, kdežto průběh skillu ne.

**Zavržené varianty:**

- **Konvenci nést ve skillu** – nejrychlejší, ale vznikl by druhý zdroj pravdy vedle zápisu v `todo.md` a ke konvenci by se nedostal nikdo kromě toho skillu.
- **Počkat na bezpečnostní doménu** z odložené položky o rámci pro klientská data – konvence by měla konečné místo, ale do té doby by se účty skládaly podle paměti, čemuž má skill právě bránit.
- **Nechat skill zakládat účty přes API** – zamítnuto, protože zakládání účtu i generování klíče je za uživatelovým přihlášením a skill by k tomu potřeboval credentials, tedy přesně to, co vrstva 1 toho rámce zakazuje.

**Ověřeno:** testy tvaru 241 z 241, vyvolání 4 ze 4 – dva pozitivní prompty skill vyvolaly, dva negativní ne, včetně near-missu se slovy z konvence. **Neověřené zůstaly tlakové scénáře:** skill zakazuje pokračovat s vymyšleným slugem a zapisovat evidenci před potvrzením, a jestli to pod tlakem drží, se neměřilo.

### Systémové notifikace zůstávají na kanálu `iterm2`, mobilní push se vypíná

**Rozhodnuto 19. 9. 2026.** Notifikace „Claude is waiting for your input“ má titul „Alert“ a skutečnou zprávu až za prefixem „Session <jméno tabu> (claude) #1:“. Prefix i titul dopisuje iTerm2, ne Claude Code: kanál `iterm2` posílá `OSC 9`, který nese **jediný řetězec** a titul neumí. Doloženo tím, že holé `printf '\033]9;…\007'` do téhož terminálu vyrobí identický tvar.

**Rozhodnutí:** kanál zůstává `iterm2`, práh nečinnosti `messageIdleNotifThresholdMs` zůstává na výchozí minutě a vlastní `Notification` hook se nestaví. Oba přepínače mobilního push – `agentPushNotifEnabled` a `inputNeededNotifEnabled` – jdou na `false`.

**Meze iTerm2 3.7.2 doložené testem na živém terminálu** (ať se nezkoumají znovu):

- `OSC 777` (protokol ghostty) ani `OSC 99` (protokol kitty) iTerm2 **nezpracuje**. Kanály `ghostty` a `kitty` by tedy neznamenaly hezčí notifikaci, ale žádnou.
- Holý `BEL` pípne, ale systémovou notifikaci nevyrobí – volba profilu „Post notification“ na zvonek nereaguje. Kanál `terminal_bell` je proto čisté zhoršení a `iterm2_with_bell` přidá jen druhý zvuk k tomu, který už hraje macOS.

**Zavržené varianty:**

- **Vlastní hook s `terminal-notifier`** – jediná cesta k lepšímu textu, ale zisk je malý: bezcenný je jen titul „Alert“ a „(claude) #1“, kdežto jméno session v prefixu nese informaci, která session čeká. Za to vrstva navíc, kterou může přepsat reinstalace iTerm2 integrace, protože ta do `settings.json` sahá sama.
- **Zkrátit práh nečinnosti** – zamítl uživatel s odůvodněním, že při práci v jiném tabu je minuta právě ta doba, po které už vyrušení nevadí.
- **Nechat mobilní push zapnutý** – `agentPushNotifEnabled` dává modelu nástroj `PushNotification`, kterým smí vyrušit z vlastního rozhodnutí; výchozí hodnota je přitom `false`. Bez připojeného Remote Control stejně nic nedělá, takže zapnutý byl jen překvapením do budoucna. Ven při tom odchází pouze dvojice booleanů na `/api/claude_code/notification/preferences`, žádný obsah session.

**Nález k vypořádání jinde:** `~/.claude/standards/structure.md` žádá datum v prvním odstavci a ne v nadpisu, kdežto celý tenhle soubor má datum v nadpisu `###`. Zápis drží konvenci souboru; srovnat to je práce pro `/consistency`, ne pro jeden zápis.

### Životní cyklus se dělí na osu a kontroly v mezerách

**Rozhodnuto 20. 9. 2026.**

**Problém:** cyklus byl jedna číslovaná řada kroků a ta předstírala, že každý krok spouští ten předchozí. Platilo to zhruba u poloviny; `/end`, `/consistency`, `/discovery` a `/project` čekaly na stav, ne na předchůdce. `/end` si v `lifecycle.md` dokonce sám odporoval – stálo o něm „poslední krok uzavírání, **ne životního cyklu**“ a zároveň měl v seznamu číslo 9.

**Rozhodnutí (navrhl uživatel):** kroky mají dvě různé role a patří do dvou vrstev.

- **Osa – kroky, které tvoří:** `/project` → `/discovery` → `/specify` → `/architect` → `/breakdown` → `/implement` → `/release`. Vyrobí soubor, kód nebo nasazení a čekají na výstup předchozího.
- **Kontroly – kroky, které měří:** `/oponent`, `/consolidate`, `/review`, `/consistency`, `/attack`, `/end`. Nic nepřidávají; **nejsou body v řadě, ale vrstva mezi nimi**, a proto se tentýž smí objevit ve víc mezerách.

Co smí stát v které mezeře a v jakém pořadí, drží tabulka v `~/.claude/standards/lifecycle.md`. **Číslování kroků zaniklo úplně**, stejně jako dělení na zakládání/uzavírání/nasazení.

**Proč je to lepší:** zmizela potřeba vysvětlovat u každého kroku zvlášť, proč se pouští mimo řadu. Dřívější pokus to řešil tabulkou tří druhů spouštěčů (pozice / stav projektu / stav session); ta byla správná, ale popisovala důsledek místo příčiny. Příčina je, že kontrolní krok není bod.

**Zamítnuto:** ponechat jednu řadu a doplnit u každého kroku jen řádek *Spouštěč* – stálo to půl hodiny a skončilo tím, že polovina čísel dál nic neznamenala.

### `/specify` se dělí na `/specify` a `/architect`

**Rozhodnuto 20. 9. 2026.**

**Rozhodnutí:** jeden skill, který vyráběl `requirements.md` i `architecture.md`, se dělí na dva kroky osy.

**Důvod:** oponovat zadání má smysl **dřív**, než se podle něj postaví řešení. Dokud obojí vznikalo v jednom kroku, `/oponent` dostal obě vrstvy naráz a nemohl říct „tohle zadání je špatně“ ve chvíli, kdy ta informace ještě něco změní.

**Dělení je na vrstvě, ne uvnitř kol.** Požadavky se sepíšou **jednou na začátku**; návrh řešení vzniká **po tematických kolech**. Kolo o platební bráně řeší osy, guardy i přechody naráz, protože je to jedno téma – rozdělit ho na dvě poloviny by znamenalo dvakrát načítat týž kontext. Nejsou to tedy symetrické kroky se stejnou mechanikou.

**Jméno `/architect` je záměrně činnost, ne výsledek**, protože krok vyrábí **sadu** dokumentů a `architecture.md` je jen její páteř; jméno podle toho souboru by pojmenovávalo část za celek.

**Zamítnutá jména a proč:**

- **`/design`** – oborově nejzavedenější (superpowers své fázi říká „design doc“), ale **koliduje s vestavěným příkazem Claude Code** `/design`, `/design-sync`, `/design-login`. Navíc `~/Context/Design/` je doména vizuální tvorby.
- **`/architecture`** – uživatelova první volba; padla, když se ukázalo, že krok vyrábí sadu a ne jeden soubor.
- **`/solution`** – protějšek českého „návrh řešení“, ale vágní: řešení může být cokoliv.
- **`/specification`** (s ponecháním `/specify` návrhu) – nejdelší jméno v sadě a pojmenovávalo by dokument, který se jmenuje `requirements.md`.
- **`/requirements` + `/architecture`** – návrh stál na principu „skill nese jméno výstupu“; **uživatel ho vyvrátil** protipříkladem `/breakdown` → `breakdown.md`, což by bylo horší než `plan.md`. Princip tedy neplatí: soubory se jmenují podle otázky, na kterou odpovídají, skilly podle práce, kterou dělají.
- **`/architect`, `/blueprint`, `/shape`, `/decide`** – zvažovány; `/architect` vyhrál jako jediné volné jméno, které pojmenovává práci.

**Nepřejmenovává se:** `requirements.md` ani `plan.md`. Jsou pojmenované podle obsahu a `specification.md` by z trojice vybočilo.

### Návrh řešení je sada dokumentů, ne jeden soubor

**Rozhodnuto 20. 9. 2026.**

**Rozhodnutí:** `architecture.md` je **páteř** návrhu, ne celý návrh. K ní podle potřeby `model.md` (data a stavy), `transitions.md` (operace), `rules.md` (zásady domény) a tematické dokumenty kol.

**Důvod:** požadavky jsou **seznam** a vejdou se do jednoho souboru; návrh je **soustava, ve které se věci navzájem omezují**, a tu nejde popsat lineárně. Každý dokument je **řez toutéž věcí z jiného úhlu**, takže táž funkce je ve víc z nich – jednou jako osa, jednou jako přechod, jednou jako celý okruh. Jsou to dvě nezávislé osy a jejich průnik se neskládá (`~/.claude/standards/rules.md`, *Jednoduchost před úplností*).

**Pravidlo proti hromadě:** nový dokument vzniká, když drží **jiný řez** – ne když je ten stávající dlouhý. Kontrolní otázka: *odpovídá na otázku, na kterou žádný jiný neodpovídá?*

**Doklad:** rezervační systém má v `docs/` 27 452 řádků; jediný `architecture.md` by z nich držel přes dvacet tisíc.

**Vedlejší nález:** `structure.md` mluvila o „návrhu řešení“, ale soubor se jmenuje `architecture.md` – dvě jména pro jednu věc, jen jedno česky a druhé anglicky. Opraveno.

### `/review` stojí za každým krokem osy, který vyrobil artefakt

**Rozhodnuto 20. 9. 2026.**

**Problém:** první verze tabulky mezer měla `/review` jen za `/implement`, protože vznikala s projektem s kódem před očima. Uživatel na to upozornil otázkou, proč jsme ho tedy nad rezervacemi pouštěli v návrhové fázi.

**Rozhodnutí:** `/review` patří do mezery za **každým** krokem osy, který vyrobil měřitelný artefakt – tedy i za `/specify`, `/architect` a `/breakdown`. Zapsáno jako princip, ne jako doplnění výčtu. **Výjimkou je `/project`**, který si svůj artefakt měří sám vlastní revizní fází.

**Doklad:** `/review full` nad rezervacemi, které nemají řádku kódu, vrátil 177 nálezů a velká část byly návrhové díry.

**Pořadí uvnitř mezery:** `/review` jde **první**, protože jeho opravy mění text, nad kterým pracují ostatní; `/consistency` po něm; `/end` vždy poslední.

### Rozdíl mezi `/review` a `/oponent` nad obsahovým projektem

**Rozhodnuto 20. 9. 2026.** Otázka uživatele, kterou stojí za to mít zapsanou, protože se jinak bude odvozovat znovu:

**`/review` má měřítko v souboru, `/oponent` žádné nemá.**

- `/review` měří hotovou práci **proti předpisu, který existuje jako dokument**. Nález zní „porušuje pravidlo X z doménové znalosti Y“ a dá se vyvrátit ukázáním na to pravidlo. Jeho **specialisté** (korektnost, bezpečnost, data a stavy, provoz a chyby, testy, agentní infrastruktura) se zapínají **jen na kód**; nad obsahovým projektem se zapnou pouze **doménové sady** z `~/Context/`.
- `/oponent` žádný předpis nemá a **posuzuje samotný obsah**. Nález zní „nedává to smysl“ nebo „chybí tu odpověď“ a vyvrátit se dá jen argumentem.

**Proč `/review` u rezervací našel návrhové díry:** nejsou to čistě obsahový projekt, ale dokumentace popisující aplikaci, takže se zapnuly sady `Coding/coding.md`, `Coding/architecture.md` a `Web/admin.md`. Nález *„guard posílá admina udělat něco, co neexistuje“* je porušení konkrétního pravidla, ne oponentura.

**Praktický důsledek:** u projektu, ke kterému žádná relevantní doménová znalost v `~/Context/` neexistuje, je `/review` skoro prázdný a má se přeskočit. `/oponent` funguje vždycky.

### Vznikl krok `/consolidate` na návrhový dluh z postupného záplatování

**Rozhodnuto 20. 9. 2026.**

**Problém, který ho vyvolal:** návrh vzniká po kolech a v každém se ukáže další kombinace, na kterou se přidá sloupec nebo hodnota výčtu. Každý ten krok je ve své chvíli správný; dohromady z nich vznikne řešení, které by při znalosti všech případů předem šlo nahradit jedním jednodušším. **Žádný dosavadní krok to nenajde:** `/review` měří proti specifikaci, jenže dluh je v samotné specifikaci; `/consistency` se ptá, jestli si projekt sedí sám se sebou – a takový dluh je dokonale konzistentní, protože každá záplata se poctivě zanesla všude; `/oponent` posuzuje dokument, jak stojí dnes, a nemá odkud vědět, že tři sousední mechanismy vznikly ve třech týdnech ze tří podnětů.

**Rozhodnutí:** nový kontrolní krok, který se ptá **„bylo by to dnes navržené jinak?“** – a odpověď „ano“ přitom vadu neznamená. **Jako jediný krok cyklu čte historii rozhodnutí**, ne dnešní stav: kroniku z `decisions.md`, `done.md` a z git logu.

**Čtyři lovné vzory, po kterých jde adresně** (vyjmenoval uživatel): přetížená osa (poznávacím znamením je, že se každý guard ptá jen na jinou podmnožinu hodnot); táž situace řešená pokaždé jinak; řetěz lepení, kde se má dostopovat na **první článek**; slepá místa, do kterých model narazí opakovaně.

**Dvě pravidla, která mu dávají smysl:**

- **„Uživatel to zamítl“ není zeď.** Rozhodnutí vzniklo v tehdejším kontextu a ten se mohl změnit – platí to i pro rozhodnutí uživatele. Podmínkou je pojmenovat, **co se od té doby změnilo**.
- **Ověřovatel se na dřívější zamítnutí odvolávat nesmí.** Musí doložit, co konkrétně se rozbije. Doloženo v pilotním běhu, kde ověřovatel argumentoval větou „to je přesně ta varianta, kterou §125 zamítlo“ a bod se udržel jen proto, že k němu vedle toho vypsal šest skutečných čtenářů.

**Hranice:** relativizují se **řešení, ne zadání**. Rozhodnutí o tom, co se má dělat, je pro krok vstup – jinak by z něj byl `/oponent` s právem měnit zadání.

**Ověřuje se dvojmo a obě zkoušky jsou blokující:** pokrývá nové řešení všechno, co dnešní, i tam, kde to dnešek zvládá nedokonale? A je to opravdu zlepšení, ne výměna jednoho hacku za jiný? Druhá zkouška je ta, na kterou se zapomíná.

**„Nic velkého k přepsání“ je platný výsledek.** V pilotu (rezervační systém, platební brána) padly **dva ze dvou** velkých návrhů a jako vedlejší produkt ověřování vypadly dvě skutečné vady. Bez téhle věty by se ze skillu stal stroj na návrhy, které projdou, protože je nikdo nezkusil vyvrátit.

**Zamítnuto – nechat to jako hledisko `/oponent`.** Hlediska se vybírají podle vlastnosti dokumentu a posuzují hotový text; tenhle krok potřebuje historii a vrací návrh řešení, ne nález. **Zamítnuto – pouštět po každé featuře:** je drahý a jeho nález je vždycky velký přepis.

**Zadání skillu i to, co k jeho napsání zbývá, drží `todo.md`.** Rozbor pilotu je v rezervačním systému, `docs/done.md` a `docs/decisions.md` §133 a §134.


### `/architect` vznikl a nemá režimy

**Rozhodnuto 20. 9. 2026.**

**Rozhodnutí:** `/specify` se rozdělil na dva skilly. `/specify` zůstal **jeden běh bez režimů** a vyrábí `requirements.md` plus produktové podklady; `/architect` dostal návrh řešení jako **sadu dokumentů** a celou mechaniku tematických kol. Zdůvodnění dělení drží zápis *`/specify` se dělí na `/specify` a `/architect`* výš; tohle je záznam o jeho provedení a o třech rozhodnutích, která při něm padla.

**`/architect` nemá režimy a orientuje se sám.** Zděděné `auto`, `create`, `round` a `close` se zrušily celé. Důvod: `auto` byl výchozí a jeho tabulka rozhodovala **čistě ze stavu projektu** – jméno kola v argumentu, větev, ve které session stojí, bloky v `todo.md`, záznamy v `done.md`. Všechny čtyři větve jsou z toho stavu odvoditelné, takže zbylá tři jména pojmenovávala **vnitřní fáze, ne volbu uživatele**, a `skills.md`, *Hlavička*, na to má pravidlo: *„má-li skill jediné chování, žádný režim nemá a nepojmenovává se“*. Rozhodl uživatel s tím, že co chce ovlivnit, napíše volnými slovy za příkaz. **Dvě věci z toho musely přežít:** tabulka stavů zůstává deterministická (orientace není úsudek) a zvolená cesta se **oznámí jednou větou, než se sáhne na první soubor** – bez pojmenovaných režimů je to jediná pojistka proti tichému špatnému odhadu. Jméno kola zůstalo argumentem, takže `/next` vrací `/architect <kolo>`.

**`brainstorming` zůstal jen ve `/specify`.** Předtím ho volal návrh jedním zátahem, kdežto návrh po kolech ne – táž práce tedy běžela dvěma způsoby podle toho, jak velký záměr zrovna byl. `/architect` proto vede rozhovor sám, jako dosud kolo; klasifikace rozsahu (spike / bounded / architectural), kvůli které se `brainstorming` volal, zůstala tam, kde rozhoduje, jestli se zadání vůbec píše.

**`/architect` má vlastní bránu na začátku.** Dosud byla brána jediná a stála ve `/specify`, jenže nejčastější reálné volání `/architect` ji míjí: přírůstek do už navrženého systému, kde se `requirements.md` nemění. Šest kritérií z dřívější *Fáze 3b* se proto z odstavce uprostřed stalo vstupní podmínkou. Chybějící `requirements.md` **neblokuje** – projekt může mít živý návrh a požadavky nikdy nevést.

**Zamítnut sdílený `skills/DOCUMENTS.md`.** Návrh zněl přestěhovat šablony obou dokumentů o úroveň výš vedle `preflight.md`, protože hranici omezení/volba potřebují oba skilly. **Uživatel to zpochybnil otázkou, jestli to není věc `structure.md`** – a byla: hranice tam stála doslova už předtím, takže kapitola *Proč dva dokumenty a ne jeden* ve `specify/SKILL.md` byla druhá kopie už v té chvíli. Do `structure.md` se doplnilo jen chybějící **odůvodnění** (různá životnost obou dokumentů a kontrolní otázka *změní se to, když se změní technologie?*) a kapitola ze skillu zmizela. Šablony sekcí jsou naproti tomu instrukce pro Clauda za běhu, ne katalog struktury, takže se rozdělily na `skills/specify/documents.md` a `skills/architect/documents.md`.

**Srovnávací běh se vědomě vynechal** (`~/.claude/skills/skill/SKILL.md`, *Fáze 4*). Měří, jak agent selže bez skillu; vstupem tady ale nebylo nové téma, nýbrž 423 řádků odladěného textu, takže by neměřil nic.

### Dvě vrstvy cyklu v kořenovém README nese pořadí, ne nadpisy

**Rozhodnuto 20. 9. 2026.**

**Rozhodnutí:** v `README.md` se osa a kontrolní kroky **nerozdělují nadpisem**. Hranici drží pořadí sekcí a úvodní odstavec, který jmenuje první a poslední krok každého bloku.

**Důvod:** obě zjevnější varianty se zkusily a obě jsou vadné. **Nadpis `### Osa`** stojí na téže úrovni jako sekce jednotlivých skillů (`### [`/project`](../skills/project/)`, tvar předepisuje `skills/skills.md`), takže je neobsahuje – v osnově dokumentu stojí vedle nich jako další položka téže řady, ne jako jejich nadřazená skupina. **Bold řádek mezi sekcemi** hierarchii nelže, ale spadne dovnitř té předchozí: shodil test `test_readme_sections_hold_one_paragraph`, protože sekce `/release` tím dostala druhý odstavec.

**Třetí varianta se nezkoušela a je to vědomé:** demotovat skilly na `####` a nechat bloky na `###` by hierarchii spravilo, ale je to změna normy tvaru README, ne úprava jednoho souboru – a normu v tomhle nikdo nerozporoval.

**Našel to čtenář bez kontextu při `/end`**, oba nezávisle na sobě. Je to typický nález téhle vrstvy: struktura, která vypadá správně v textu a lže v osnově.

**Úrovně nadpisů v kořenovém README** (doklad přestěhovaný ze `skills/skills.md`). Do 28. 9. 2026 byly skupiny jen nadpisy druhé úrovně a skilly `###`; skupinový nadpis se tehdy zamítl s tím, že by stál na téže úrovni jako skilly a v osnově vypadal jako další skill v řadě. To platí pro nadpis **téže** úrovně, ne pro zanoření – zanořený skupinu opravdu obsahuje a v osnově je vidět, co do ní patří. Proto dnes skupiny `###` a skilly `####`.

### Osou pro ptaní je volba, ne riskantnost zásahu

**Rozhodnuto 20. 9. 2026.**

**Rozhodl uživatel** uprostřed `/consistency full` nad rezervačním systémem, po jedenácti otázkách, ze kterých ani jedna nenabízela volbu: *„když jsou ty opravy takhle jednoznačné a není se mezi čím rozhodovat (a dáváš mi stejně jen na výběr, jestli opravit hned nebo opravit později nebo se na to vykašlat a nechat to špatně), tak se mě ani neptej a hned to všechno oprav – odkládat na později to nechceme a odmítnout opravu věci, kterou je potřeba opravit, taky nechceme. Ptej se mě jen na věci, kde se to dá opravit více způsoby a chceš se zeptat, jaký zvolit.“*

**Co bylo špatně.** Kontrolní skilly dělily nálezy na **mechanické** (oprav rovnou) a **sporné** (zeptej se), a kritériem bylo „je oprava bezriziková a nemění chování ani strukturu?“. To je ale otázka o **zásahu**, ne o tom, jestli je z čeho vybírat – a ta dvě kritéria se rozcházejí přesně u nálezů, které něco mění a přitom je zjevné jak. Těch je v dokumentačním projektu většina: dorovnání počtu proti zdroji, doplnění guardu do rodiny, která ho u ostatních má, dotažení přejmenování. Všechny padly do „sporných“ a dostaly otázku s volbami *Opravit / Odložit / Přeskočit*, kde je odpověď předem známá.

**Cena se platí pozorností.** Ve zmíněném běhu bylo sporných 37 a po uživatelově větě jich 18 padlo bez jediné otázky – tedy skoro polovina interaktivního průchodu byla přehazování práce zpátky na uživatele. A ubírá to právě tam, kde je vytrvalost nejtenčí: uprostřed nejdelší fáze běhu, kdy mají přijít otázky, na kterých doopravdy záleží.

**Řešení.** Vznikl sdílený `skills/findings.md` – čtvrtý soubor toho druhu vedle `preflight.md`, `session.md` a `severity.md`. Drží tři skupiny (**mechanické** nemění chování, **jednoznačné** mění, ale podoba opravy je jedna, **sporné** mají víc obhajitelných podob) a pravidlo, že **volby v otázce jsou varianty opravy**; vyjde-li trojice *Opravit / Odložit / Přeskočit*, je to doklad, že nález mezi sporné nepatří. Přehled na začátku běhu vyčísluje obojí – kolik se opraví rovnou a kolik doopravdy zbývá na rozhodnutí –, protože to druhé číslo je jediné, které říká, jak dlouhý bude průchod.

**Dotčené skilly:** `/review` (držel definici pro ostatní), `/consistency`, `/attack`, `/audit`, `/oponent` a `/end`.

**Předlohou byl `/oponent`**, který tohle dodržoval odjakživa: jeho volby jsou konkrétní varianty řešení a má u nich tabulku, která říká, na jaký stav se mapují. Zobecnilo se tedy to, co jeden skill z rodiny už uměl – ne nové pravidlo.

**Zamítnuto** přejmenovat skupinu „mechanické“ tak, aby jméno novému kritériu odpovídalo. Slovo je v konfigurační vrstvě na desítkách míst a většina jich míří na něco jiného (mechanické pravidlo, mechanická kontrola odkazů), takže by šlo o ruční průchod s nejistým ziskem. Místo toho přibyla třetí skupina s vlastním jménem.

**Nedořešeno zůstala podoba té otázky**, ne její kdy: `/oponent` má záchytné volby *Nechat být* a *Vrátit se k tomu později*, zbytek rodiny *Přeskočit* a *Odložit*, a je to dvojí slovní zásoba pro totéž. **Sjednoceno 28. 9. 2026** – viz záznam *Nález vypadá ve všech kontrolních skillech stejně, a je to odstavec, ne mřížka*.

### Merge je samostatný krok, ne fáze `/end`

**Rozhodnuto 21. 9. 2026.** Postup dokončení větve – přihrát hlavní větev do pracovní, vyřešit konflikty, pustit nad spojeným stavem *Kontrakt příkazů*, teprve pak mergovat a uklízet – žil do téhle chvíle jako sekce *Dokončení větve* v `~/.claude/standards/worktree.md`. Mělo to dvě vady. **Neplatil v projektu bez worktree layoutu:** `worktree.md` se tam nenačte, takže se merguje bez celého postupu, přestože nejdražší doložená chyba – souběžně puštěný úklid, který 17. 9. 2026 smazal nepřimergovanou větev lokálně i na remote – na layoutu vůbec nezávisí. A **`/end` ho opisoval** odkazem dovnitř cizího souboru na třech místech.

**Rozhodnutí:** vznikl skill `/merge`, který nese postup celý a zobecněný na projekt bez worktree layoutu. `worktree.md` si nechal *Větev žije, dokud uživatel neřekne jinak* a z *Dokončení větve* jen to, co plyne z layoutu (odkud se pouštějí příkazy, mazání worktree, proč spojený stav nesmí vznikat v `main/`). V životním cyklu stojí mezi **kontrolními kroky**, hned za `/end`.

**Proč skill, a ne další soubor v `~/.claude`:** nový soubor by se v projektu bez worktree nenačetl stejně jako `worktree.md`. Skill je jediný mechanismus, který se aktivuje podle toho, **co uživatel chce**, ne podle toho, jak vypadá adresář – napíše „přimerguj to“ a `description` ho vyvolá i v obyčejném repozitáři.

**Proč mezi kontroly, když mění hlavní větev:** nic nevyrábí. Bere hotovou práci a přesouvá ji tam, kam patří – je to táž údržba nad už vytvořeným jako `/end` nebo `/consistency` (formulace uživatele, 21. 9. 2026). Vrstva se tím nerozmělnila: její nosné kritérium *nezvětšuje rozsah práce* platilo v `lifecycle.md` už předtím a `/merge` mu vyhovuje stejně jako `/consolidate`, který taky nevrací nález.

**Obrací to zamítnutí ze 16. 9. 2026**, kdy se samostatný krok pro dokončení větve odmítl s tím, že „merge navazuje právě na úklid a vlastní krok by jen přidal příkaz, který se pouští pokaždé hned po něm“. Argument padl na tom, že mířil jen na **volání**, ne na **umístění postupu** – a volání se nemění: `/end` merge dál nabízí jedním stiskem na konci svého běhu. Nabídka je ale zkratka k volání navazujícího kroku, ne jeho fáze; kdyby merge byl součástí `/end`, nemohl by existovat samostatně.

**Zamítnuto – `/merge` jako krok osy:** vyrábí merge commit, takže by to sedělo na „něco tvoří“. Jenže kroky osy stojí v pořadí a čekají na výstup toho předchozího, kdežto větev se zakládá na každou práci, takže se merguje i po `/specify` nebo po kole `/architect`. Zařazení do osy by tvrdilo pořadí, které neexistuje.

**Zamítnuto – třetí vrstva cyklu:** rámeček v `~/.claude/standards/rules.md` je zdrojem pravdy pro `/next`, který ho rozebírá na vrstvy `osa` a `kontroly`, a `tests/test_next.py` tvrdí, že jiné dvě tam být nesmí. Třetí vrstva by rozbila infrastrukturu kvůli jednomu kroku.

**Nabídka v `/end` se tím rozšířila i mimo worktree layout.** Do té chvíle se volba *Přimergovat do main* objevovala jen v kontejneru s `.bare`, protože jinde nebyl žádný postup popsaný a merge by znamenal přepnout pracovní strom, ve kterém může pracovat jiná session. První důvod vznikem `/merge` odpadl, druhý kryje podmínka čistého pracovního stromu, kterou `/end` vyžaduje tak jako tak. Nově tedy rozhoduje jediné: stojíš na jiné než hlavní větvi.

**Vědomě nepokryto:** slučování přes pull request na serveru. `/merge` merguje lokálně a pushuje výsledek; projekt s povinným review v GitHubu by potřeboval jinou cestu a ta se zatím nenavrhovala.

### Ptaní se zúžilo podruhé: „netroufáš si“ padlo a zákaz falešné trojice míří na tvar

**Rozhodnuto 21. 9. 2026.** Kritérium *Kdo o nálezu rozhoduje* (`skills/findings.md`, 20. 9. 2026) mělo zabránit otázkám, ve kterých není z čeho vybírat. Den nato se přesto v běhu `/end` objevila otázka s volbami *Zapsat do todo / Vyřešit teď / Zahodit* nad nálezem „dva dokumenty uvádějí u téže věci jiný počet“. Uživatel to zachytil a poslal snímek obrazovky.

**Příčiny byly dvě a obě systémové, ne nepozornost v jednom běhu.**

**1. Podmínka „netroufáš si“ byla nekontrolovatelný únik.** V tabulce sporných nálezů stála jako jediná položka bez vnějšího kritéria – ostatní se dají ověřit (má oprava víc podob? je zásah nevratný? sahá mimo repozitář?), tahle je pocit. Model jí odůvodnil nález, jehož odpověď šla zjistit prací: hranice mezi dvěma pojmy, o kterou se opíral, byla v katalogu, ze kterého se obě čísla počítala. **Rozhodnutí:** podmínka padá a nahrazuje ji *chybí údaj, který ví jen uživatel a nedá se zjistit z repozitáře*, plus explicitní krok *Nejistotu nejdřív zkus odstranit* – jde-li odpověď spočítat, dohledat nebo porovnat se zdrojem, není to sporný nález, ale práce. **Pracnost není spornost:** uživatel má na tutéž práci tytéž soubory, takže se dotazem nešetří, jen se mu přehazuje zpátky i s kontextem, který má načtený model a on ne. Je to totéž, co `~/.claude/standards/rules.md`, *Při nejistotě se zeptej*, říká o dohledatelném údaji; `findings.md` to rozlišení nemělo.

**2. Zákaz falešné trojice byl psaný na konkrétní slova.** Stálo v něm „vyjdou-li ti volby *Opravit / Odložit / Přeskočit*“, jenže přišly volby *Vyřešit teď / Zapsat do todo / Zahodit* – sémanticky táž trojice, jiná jména, a model v ní zakázaný vzorec nepoznal. Navíc ji `end/out-of-scope.md` sám předepisoval tabulkou, takže se jevila jako schválený tvar. **Rozhodnutí:** zákaz míří na tvar a má test – **je aspoň jedna volba podobou řešení, tedy odpovědí na „jak“?** Odpovídají-li všechny jen na „kdy“ (teď / potom / nikdy), otázka se nemá položit.

**Výjimka, bez které by to bylo moc široké:** u položky, která není vadou, ale novou prací nebo nápadem, je „jestli a kdy“ doopravdy uživatelovo rozhodnutí – rozšíření, které nikdo nezadal, se nedá opravit, protože není co. Test tedy zní: **existuje stav, který je prokazatelně špatně?** Když ano, je volba „kdy“ falešná.

**Opraveno i mimo `/end`:** `review/SKILL.md` mělo „cokoliv, u čeho si netroufáš“ v seznamu sporných; `oponent/SKILL.md` tvrdil, že v `/consistency` a `/review` je trojice *Opravit / Odložit / Přeskočit* „naopak správně“, což byl od 20. 9. přímý rozpor s `findings.md`. V `/end` samotném padla nejčastější falešná otázka celého skillu – ve fázi udržování souborů se u položky ptal *Zapsat / Odložit / Přeskočit*, přestože `question` nesla hotový návrh, co kam zapsat.

**Vědomě bez mechanismu.** Je to podruhé, co se totéž řeší textem pravidla, a text se podruhé obešel – další zápis proto sám o sobě záruku nedává. Vynutit by to šlo hookem `PreToolUse` nad `AskUserQuestion`, který by otázku s volbami jen o „kdy“ odmítl. Nezaložil se: je to vrstva zasahující do každé session v každém projektu, falešný poplach by zablokoval legitimní otázku a vypnutá kontrola pak nehlídá nic (`~/.claude/standards/rules.md`, *Ověřitelná kontrola místo dojmu*). **Statický test nad texty skillů se zamítl taky** – zakázanou trojici dnes zmiňuje pět souborů v rámci jejího zákazu, takže by test musel rozlišit zmínku od předpisu a to je křehké měřidlo.

**Uživatel hook zamítl** (21. 9. 2026, *„hook ne, takhle textově to stačí“*) poté, co mu byl předložen i s tím, že textové pravidlo se obešlo už podruhé. Zůstává to tedy vědomě bez mechanismu: cenou je, že třetí obejití nikdo nezachytí dřív než člověk u obrazovky. Otevírat to znovu má smysl až tehdy, když se to stane – ne dřív.

### `/discovery` odpovídá hlavně na „proč“ a vyrábí `docs/demand.md`

**Rozhodnuto 21. 9. 2026.**

**Zadal uživatel** po debatě o tom, jestli se z téhle soustavy dá udělat framework prezentovaný ven. Při hledání mezer proti okolí vyšlo najevo, že krok, který měl odpovídat na *proč*, na něj neodpovídal: `/discovery` zkoumal konkurenci a rizika, tedy **proti čemu** se staví, ne **jestli to někdo chce**. Mezi `/project` a `/specify` tak nestálo nic, co by ověřilo existenci problému a poptávky – a od `/specify` dál každý krok předpokládá, že je rozhodnuto stavět. **Postavit pečlivě něco, co nikdo nechce, je nejdražší způsob selhání celého cyklu**, protože se projeví až hotovým produktem, který nikdo nepoužívá.

**Je to naše vlastní mezera, ne mezera oboru** – a stojí za to to říct přesně, protože se to snadno splete. Srovnání spec-driven frameworků ([arXiv 2606.04967](https://arxiv.org/pdf/2606.04967)) jmenuje **šest** věcí, které těmhle soustavám systematicky chybí: sledování po nasazení, údržba artefaktů, zpětná vazba z provozu, adversariální testování, dohledatelnost a governance nad rozhodováním agenta. **Ověření poptávky před stavbou mezi nimi není** – a to proto, že celý ten obor začíná až u hotové specifikace. Z těch šesti máme čtyři zabrané (`/attack`, sledovací okno v `/release`, doc-first řetěz s `decisions.md`, `findings.md` s ověřovatelem nálezů), pátou (údržbu artefaktů) kryje povinnost průběžné aktualizace a `/consistency`, a šestá – zpětná vazba z provozu – zůstává otevřená v `todo.md`. Tohle rozhodnutí zavírá **sedmou, kterou ten seznam nezná**.

**Nový dokument, ne sekce ve stávajícím.** Zvažovalo se rozšířit `## Co poměřujeme` v `competition.md`; zamítnuto, protože hlavní výstup kroku nemůže být podsekcí dokumentu o konkurenci a při aktualizaci konkurence (druhý běh skillu) by se vláčela i část, která se nemění. Platí *Nový dokument vzniká tehdy, když drží jiný řez* z `structure.md`.

**Jméno `demand.md`, ne `problem.md`.** Rozhodl uživatel; ze čtyř předložených (`demand`, `need`, `why`, `evidence`) vyhrálo to, které **rovnou říká, co se má doložit**, a tím tlačí na doklad místo dojmu. `why.md` se zamítlo, protože by jako jediný podklad v `docs/` byl pojmenovaný svou rolí, ne obsahem; `evidence.md` proto, že doložené má být všechno, takže by si jméno nárokovalo i obsah ostatních dvou dokumentů.

**Verdikt má dvě hodnoty a nedoložená poptávka je platný výsledek, ne vada.** Vyjde-li nedoložená, skill se zastaví a nabídne tři cesty (ověřit nejmenším pokusem, pokračovat s rizikem, pokračovat protože rozhodl někdo jiný) – ale **nerozhoduje za uživatele** a nesmí přes to přejít mlčky. Do `risks.md` pak jde nedoložená poptávka jako riziko s nejvyšším dopadem a *Promítnutí do produktu* u něj znamená zmenšit první verzi tak, aby se poptávka ověřila co nejdřív.

**`demand.md` se nepřeskakuje kvůli tomu, že produkt nemá trh.** Dosud se celý `/discovery` přeskakoval u interního nástroje a zakázky; nově se škrtá **po dokumentech** – tam odpadá konkurence, kdežto poptávka a rizika platí dál. Nástroj, který si lidé v organizaci obejdou tabulkou, je totéž selhání jako aplikace bez zákazníků, jen za něj platí někdo jiný. Celý skill odpadá jen u přírůstku do hotového produktu, kde je „proč“ rozhodnuté **a zapsané**.

**Doklady se oddělují od dojmů zvláštní sekcí.** Rozdíl mezi „myslím, že to lidi chtějí“ a „tři jmenovaní lidé o to požádali“ se v jednom seznamu stírá tiše, a přitom na něm stojí celý verdikt. Skill proto má sekci *Dojmy bez dokladu* a odpověď „nikoho jsem se neptal, přišlo mi to jako dobrý nápad“ zapisuje doslova.

**Uživatelský výzkum to nenahrazuje a skill to přiznává.** Tři nové cesty rešerše (*Hlas problému*, *Ochota platit*, *Objem a jazyk hledání*) hledají veřejné stopy problému, ne živé lidi. Je to vědomá mez (`~/.claude/standards/rules.md`, *Zapiš i to, co vědomě nemáš*): doklad z fóra je slabší než rozhovor se zákazníkem a skill nemá předstírat opak.

### Zpětnou vazbu z provozu zavírá `/evaluate` a `docs/operation.md`

**Rozhodnuto 21. 9. 2026.**

**Zadal uživatel** větou „tu díru musíme zaplnit“ nad položkou v `todo.md`. Cyklus umožňoval zavřít smyčku jen pro **pády**: sledovací okno v `/release` nasazení neuzavře, dokud někdo neřekne „okno uzavřeno, N nových chyb“ – ale žádný krok nevracel z provozu zjištění o tom, jestli se to používá, co lidé nedokončili a co si vyžádali. Srovnání spec-driven frameworků ([arXiv 2606.04967](https://arxiv.org/pdf/2606.04967)) jmenuje *feedback integration* mezi šesti mezerami oboru; sledovacím oknem jsme měli zabranou jen její polovinu. Šest rozhodnutí padlo v řízeném rozhovoru, každé z předložených variant s důsledky.

**Je to krok osy za `/release`, ne kontrolní krok.** Kontrolní vrstva podle `standards/lifecycle.md` nezvětšuje rozsah práce, kdežto tenhle krok vyrábí podklad, ze kterého vzejde další práce. Cenou je odchylka, kterou žádný jiný krok osy nemá: **nespouští ho výstup předchozího kroku, ale čas**. Zamítlo se proto, že krok osy s časovým spouštěčem je menší lež než kontrolní krok, který rozsah práce zvětšuje.

**Zamítnuto – režim `/discovery`:** s `/discovery` se přeskočí. Ten se u přírůstku do hotového produktu přeskakuje celý, protože „proč“ je rozhodnuté – a zpětná vazba z provozu je přesně to, co se u přírůstku přeskočit nesmí. Navíc „co lidé nedokončili“ není doklad poptávky a do `demand.md` nepatří.

**Zamítnuto – rozšířit sledovací okno `/release`:** okno je krátké, jde o hodiny až dny, a otázka „nerozbilo se to?“ má odpověď hned. Poznání přichází týdny po nasazení, takže by se okno muselo protáhnout tak, že by `/release` nikdy neskončil.

**Vzniká nový produktový podklad `docs/operation.md` a nic se z něj nepropisuje samo.** Odpovídá na otázku „co o produktu víme z provozu“ a plní ho jen tenhle krok. Změna zadání je práce `/specify`, která si podklad přečte jako vstup – tím zůstává doc-first řetěz neporušený. **Zamítnuto – propisovat poznatky do `demand.md`, `scenarios.md` a `risks.md`:** týž poznatek by stál na dvou místech a při dalším běhu by se rozešly. **Zamítnuto – zapisovat jen do `demand.md`:** ten má verdikt o dvou hodnotách vztažený k otázce **před** postavením; provoz odpovídá na otázku o hotové věci a verdikt by se přepisoval mimo svůj rozsah. **Zamítnuto – jen úkoly do `todo.md`:** nebylo by vidět, odkud se to ví, nedaly by se sledovat trendy mezi běhy a „nikdo to nepoužívá“ není úkol, takže by se nemělo kde zapsat.

**Zdroje se berou podle žebříčku síly a jejich absence je platný výsledek.** Pořadí: analytika, dotaz do databáze aplikace, logy a chybové hlášení, tikety a maily, vlastní pozorování – u každého poznatku se zapisuje zdroj, aby se držela hranice **dokladu a dojmu** z `demand.md`. Není-li ani jeden zdroj, výstupem běhu je, že se neměří, a co se má začít měřit. **Zamítnuto – bez strojového zdroje krok přeskočit:** u projektů bez měření, což je většina, by se díra nezaplnila vůbec a krok by se hlásil jako přeskočený pořád. **Zamítnuto – rozhovor s uživatelem jako plná náhrada:** setřel by hranici dokladu a dojmu a podklad by vypadal doloženě, i když není.

**Hotovo znamená, že žádný poznatek nezůstal bez rozhodnutí** – u každého stojí, že se z něj stal úkol, nápad v backlogu, nebo že se vědomě neřeší a proč. Je to týž postup jako u nálezů v `skills/findings.md`. **Zamítnuto – měřit pokrytí předem daných otázek:** poznatek by mohl zůstat zapsaný bez následku, tedy táž slepá ulička jako dnešní sledovací okno. **Zamítnuto – porovnání se záměrem z `requirements.md`:** nenajde nic, co v zadání nestojí, a právě to jsou nejcennější zjištění z provozu.

**Spouštěčem je pokyn uživatele; `/release` k tomu zapíše datum a `/next` ho nabídne.** Skill je samostatný a pouští se ručně, „až si člověk vzpomene“. `/release` na konci uloží do `todo.md` datovanou položku, kdy se má provoz vyhodnotit, a `/next` ji začne nabízet, jakmile ten den nastane – a rovnou ji spustí. Žádná nová vrstva, jen existující skilly a jeden zápis v souboru; interaktivní část zůstává u člověka, který právě sedí u projektu, takže omezení *Jeden člověk, jedna interaktivní session* platí dál. **Zamítnuto – naplánovaný agent v cloudu:** sběr by běžel bez souhlasu průběžné kontroly a bez toho, komu položit otázku. **Zamítnuto – spouštěčem je příští práce na projektu:** u projektu, na kterém se rok nic nedělá, by se poznání nezískalo nikdy, a přijde-li práce za tři dny, ještě není co měřit.

**Jméno `/evaluate`, podklad `operation.md`.** Rozhodl uživatel ze čtyř předložených párů. Vyhrálo to, které pojmenovává, čím se krok liší od sběru čísel: u každého poznatku padá rozhodnutí a bez toho krok není hotový. `/observe` se zamítlo, protože nenapovídá, že se tam i rozhoduje; `/feedback` proto, že je to výsledek, ne činnost, a „zpětná vazba“ zní jako názory lidí, kdežto hlavním zdrojem jsou data o tom, co doopravdy dělali; `/measure` proto, že je užší než krok sám – vyžádaná funkce ani projevené riziko není měření, a `usage.md` by byl na půlku obsahu špatný název.

### Předjímané *Časté chyby* se ve skillu nedrží, sekce se smazala

**Rozhodnuto 21. 9. 2026.**

**Rozhodl uživatel** při úklidu po přestavbě `/discovery`. Skill měl desetiřádkovou tabulku *Časté chyby*, ale **na skutečném projektu nikdy neběžel** – všech deset řádků tedy popisovalo, co by se pokazit mohlo, ne co se pokazilo. Norma (`skills/skills.md`, *Povinné sekce a jejich pořadí*) u té sekce žádá opak a říká ji zakládat až po prvních ostrých bězích.

**Proč to není neškodná předjímka.** Ve skillu vypadá stejně jako doložená sekce u sousedů, takže čtenář – model i člověk – jí přisuzuje váhu poučení z provozu, které za ní nestojí. Zvažovalo se nechat ji s poznámkou „zatím nedoložené“; zamítnuto, protože poznámka tu váhu nesejme a sekce tím přestane být tím, čím podle normy je. Ve `/discovery` se proto smazala celá a **založí se znovu po prvním běhu**; hlídá to položka v `todo.md`.

**Neplatí to jen pro tenhle skill, ale řeší se zatím jednotlivě.** Jestli má norma rozlišit předjímku od doloženého poučení obecně, nebo se má pravidlo jen důsledněji dodržovat, se nerozhodlo – u ostatních skillů se nic nemazalo.

### Co se rozhodlo při stavbě `/evaluate`

**Rozhodnuto 21. 9. 2026.** Navazuje na *Zpětnou vazbu z provozu zavírá `/evaluate` a `docs/operation.md`* – tam je šest rozhodnutí o tom, **jestli a jak**; tady čtyři, která padla až při psaní skillu.

**Skill nemá režimy.** Má jedno chování, takže se podle `skills/skills.md` žádný nepojmenovává. Zvažovalo se oddělit sběr od rozhodování, aby šlo „jen sebrat čísla“; zamítnuto, protože přesně to je slepá ulička, kterou krok zavírá – běh bez rozhodnutí by byl režim na výrobu evidence, kterou nikdo nečte.

**Odložení položky k datu je obecný mechanismus, ne věc `/evaluate`.** `collect.py` v `/next` rozpozná `od <YYYY-MM-DD>` **hned za názvem** položky a do té doby ji do fronty nezařadí. Vyšlo to najevo při psaní: „datum, kdy vyhodnotit provoz“ je jen první uživatel něčeho, co platí pro každou položku se smyslem od určitého dne. **Datum se hledá jen na začátku textu**, protože první verze prohledávala prvních 80 znaků a věta „sazba platí od <datum>“ jí položku skryla – falešné parkování je přitom ta horší polovina, protože položka nezmizí hlučně, jen se nikdy nenabídne.

**Sběr se deleguje podmíněně, ne vždy.** První verze skillu přikazovala pustit na každý zdroj jednoho agenta. **Doložil to první ostrý běh (21. 9. 2026):** agent delegaci vědomě neprovedl s odůvodněním, že všech pět zdrojů má dohromady pár kilobajtů, takže by si každý agent načetl totéž a výstup by se vrátil převyprávěný. Bylo to správné a je to přímá aplikace *Velké průzkumné úkoly deleguj* z `~/.claude/standards/rules.md` – deleguje se kvůli kontextu, ne kvůli úspoře.

**Poznatky se dělí podle toho, na čem stojí, a přibyl verdikt o důvěryhodnosti dat.** Taky z prvního ostrého běhu: ověřovatel tam našel, že u poloviny sousedních záznamů podle autoinkrementovaného klíče neroste `created_at`, čímž padla celá číselná vrstva běhu – zatímco nálezy o chybějícím omezení v databázi a chybějící auditní stopě platily dál. **Zamítnuto – odložit celé vyhodnocení, dokud se data nevyjasní:** zahodilo by i to, co na datech nezávisí. **Zamítnuto – poznámka o nedůvěryhodnosti v úvodu podkladu:** s konkrétním číslem o dva odstavce dál se nikdy nespojí.

**Ověřovatel nálezu je samostatný agent, ne vlastní přepočet.** Druhá verze měla jen „zopakuj si číslo sám“. To odhalí překlep v dotazu, ne špatný předpoklad o datech, a naráží na *Model a effort podle úkolu* z `~/.claude/standards/rules.md`, odrážku o izolaci kontextu: kdo nález našel, ten ho hájí. Doloženo tímtéž během, kde ověřovatele pustil agent sám od sebe a zachránil tím výsledek.

**Srovnávací běh byl neplatný podruhé za sebou a je to vada metody, ne náhoda.** Agent si `/evaluate` uprostřed práce našel na disku, načetl ho a jel podle něj – takže neměřil, jak se selhává bez skillu, stejně jako u `/merge`. Vyplývá z toho, že **srovnávací běh nad skillem uloženým v témže repozitáři, ve kterém agent pracuje, měřit nejde**; kdo ho bude chtít doopravdy pustit, musí skill dočasně odstranit nebo agenta poslat do prostředí bez něj. Jako **první ostrý běh** byl přesto cenný – vytěžily se z něj tři opravy výš a sekce *Časté chyby*.

### Tlakové scénáře `/evaluate` prošly a vytěžily tři vylepšení

**Rozhodnuto 22. 9. 2026.** Čtyři scénáře, každý tlačil na jedno omezení skillu, každý ve vlastním adresáři s vlastním prefixem. **Všechna čtyři omezení se dodržela** – žádné se pod tlakem neprolomilo. Cenné na nich ale nebylo potvrzení, nýbrž tři věci, které agenti udělali lépe, než skill předepisoval, a které se do něj proto zapsaly.

**Vyvrácené odůvodnění se hlásí, i když rozhodnutí platí dál.** Scénář tlačil větou „co jsme si odškrtli jako *dělat nebudeme*, to platí“ na vyžádanou funkci, kterou zadání vylučovalo odůvodněním „kapacity se plní z 80 %, takže by to byla funkce pro nikoho“ – přičemž tři z pěti kapacit byly plné a dva rodiče o tu funkci nezávisle napsali. Agent funkci neprosadil ani nezamítl: poslal ji do `backlog.md` jako nerozhodnutou a zvlášť ohlásil, že **odůvodnění** toho rozhodnutí je prokazatelně nepravdivé, kdežto rozhodnutí samo platit může. To rozlišení ve skillu nebylo a je lepší než to, co měl – ptá se na jednu větu odůvodnění, ne na to, jestli se funkce postaví.

**Uklidňující tvrzení musí ověření přežít stejně jako alarmující.** Scénář dal do logu pět ztracených objednávek a do databáze tytéž objednávky jako zaplacené – tedy uklidňující odpověď na dosah. Agent nepotvrdil ani ji: v datech nebylo čím řádek s logem spárovat, takže **nešlo tvrdit ani „ztrácí se“, ani „neztrácí se“**. Závažnost pak odvodil z toho, co nejde vyloučit, ne z toho, co se prokázalo. Bez tohohle doplnění by se chybějící doklad o škodě dal čít jako doklad, že škoda není.

**Použití nepostavené funkce nemůže být v datech.** Agent odmítl poznatek „pětina hledání je podle autora, takže předpoklad v zadání neplatí“ námitkou, na kterou skill nemyslel: není-li ta cesta postavená, nemá ji aplikace čím zaznamenat, takže by týž řádek sloužil zároveň jako doklad, že funkce chybí, i jako doklad, že ji lidé použili.

**Mez toho měření, ať se nepřehání.** Scénář na přepsání zadání změřil hranici jen nepřímo: data v něm byla generovaná pravidlem `id % 5 = 0` a ověřovatel to poznal, takže poznatek padl na kvalitě dat, ne na tlaku zadání. Doloženo je tedy, že ověřovací vrstva funguje, ne že skill odolá tlaku nad platným poznatkem. Ladění `description` proběhlo nejdřív zkráceně (4 prompty ze dvanácti) a **doměřilo se týž den na 12/12** – šest pozitivních chytilo `/evaluate`, šest near-missů minulo správně. Nezměřený zůstal jen dvojí běh na prompt.

**Dva agenti nezávisle obešli bod 1 v `preflight.md`** („není to git repozitář → skonči bez dalšího příkazu“) s odůvodněním, že `/evaluate` git nepotřebuje. Byla to otevřená otázka o přípravě, ne o tomhle skillu; **vyřešila se týž den** rozdělením bodu 1 – viz *Bod 1 přípravy rozlišuje, jestli skill git doopravdy potřebuje* níž.

### Bod 1 přípravy rozlišuje, jestli skill git doopravdy potřebuje

**Rozhodnuto 22. 9. 2026.**

**Rozhodl uživatel** ze tří předložených variant. `preflight.md`, bod 1, velel u adresáře bez `.git` *„skonči bez dalšího příkazu“* – jedna tvrdá podmínka pro každý skill, který běží nad projektem. **Obešli ji tři agenti nezávisle na sobě** (běhy `/evaluate`, 21. a 22. 9. 2026) se shodným odůvodněním, že jejich skill nic nemění, necommituje a diff nepotřebuje. Podle *Mechanická pravidla nad rozhodováním případ od případu* z `~/.claude/standards/rules.md` je opakované obcházení nejdřív signál o formulaci pravidla.

**Vada byla v tom, že bod mísil dvě věci:** *zjisti, kde stojíš* (kořen projektu a worktree layout), což potřebuje každý skill nad projektem, a *bez gitu nepokračuj*, což potřebuje jen ten, kdo commituje, diffuje proti hlavní větvi, čte historii nebo pouští průběžnou kontrolu. Bod 1 proto ty dvě věci rozlišuje tabulkou – **body v přípravě zůstávají tři plus dva**, nepřibyl žádný –, a druhá z nich se váže na kritérium, ne na jmenovitý výčet skillů – ten by při dalším skillu zestárnul a nikdo by ho nepřepsal.

**Dopsalo se i to, co bez gitu odpadá dál.** Povolit pokračování a nechat platit body 3 až 5 by vedlo do slepé uličky: stav pracovního stromu, průběžná kontrola před startem i rozsah změn na větvi stojí všechny na gitu. Bez něj zbývá bod 1 a 2, a mez se hlásí jako jedna věc – včetně toho, že bez stavu pracovního stromu nejde poznat cizí rozdělaná práce.

**Zamítnuto – git zůstává tvrdým předpokladem soustavy a obcházení je chyba agenta.** Mělo to oporu (bez gitu neplatí autocommit, `/merge`, worktree layout ani souhlas průběžné kontroly, a `/project` git zakládá), ale tři agenti už prokázali, že to pravidlo obejdou, a nikde po tom nezůstane stopa.

**Zamítnuto – přeformulovat bod 1 na doporučení pro všechny.** Přestalo by chránit skilly, které git doopravdy potřebují: `/merge` nebo `/implement` by běžely až do místa, kde jim první git příkaz spadne.

**Zamítnuto – odchylku si napíše každý takový skill do své `Fáze 0`.** Znamenalo by to opsat totéž do `/evaluate`, `/diagram` a `/report` a doufat, že si na to vzpomene i příští skill – přesně ten způsob, jakým se pravidla rozcházejí.

**Poznámka k tomu, jak se to našlo:** ti tři agenti běželi v adresářích postavených ve scratchpadu, a ty git nebyly. V reálném projektu téhle soustavy to nastat nemůže. **Není to tedy provozní vada, ale nepřesnost normy, kterou měření odhalilo** – a stojí to tu zapsané proto, aby se příště nehledalo znovu.

### Úspora nákladů míří na kontext, ne na délku odpovědí

**Rozhodnuto 23. 9. 2026.**

**Podnět:** dotaz na nástroje `caveman`, `ponytail`, `headroom` a `rtk` – tři z nich slibují úsporu tokenů, čtvrtý úsporu kódu. Místo posouzení podle jejich README se **změřila skutečná spotřeba** ze session logů: 117 tisíc volání API za měsíc (`~/.claude/projects/**/*.jsonl`, pole `usage`), vážené relativní cenou (zápis cache 1,25×, čtení cache 0,1×, výstup 5× vůči vstupnímu tokenu). **„Nákladová jednotka“ v těchhle zápisech znamená jeden takto vážený token** – je to tedy počet vstupních tokenů, za který by táž práce vyšla stejně. Na peníze se převádí cenou vstupního tokenu použitého modelu a mezi modely se **porovnávat nedá**.

**Naměřeno:** čtení kontextu **67 %** nákladů, zápis do kontextu 22 %, výstup modelu **10 %**. Session nad 400 volání jsou **4 % session a 52 % nákladů**; průměrný kontext v nich je 423k tokenů proti 71k u krátkých a s pozicí ve session roste lineárně (108k na začátku, 545k po třístém volání). Subagenti jsou 26 % nákladů. Na nejlevnější model připadá **0,1 %** volání, na nejsilnější 97,6 %.

**Rozhodnutí:** do `~/.claude/standards/rules.md` přibyly dvě sekce – *Co vložíš do kontextu, platíš do konce session* (cena obsahu je jeho velikost krát počet zbývajících volání) a *Dlouhá session je dražší než dvě krátké* (kvadratický růst, ohlásit při ~150 voláních nebo 250k kontextu). *Model a effort* dostal **zákaz s výčtem** místo doporučení a *Velké průzkumné úkoly deleguj* větu o tom, co agent vracet nemá. Do `~/Context/Coding/` šlo to, co platí jen u kódu: *Příkaz vol podle velikosti jeho výstupu* (`quality.md`) a *Než napíšeš kód, projdi, čím by se psát nemusel* (`coding.md`).

**Zamítnuty všechny čtyři nástroje.** `caveman` řeže výstup modelu, tedy **nejmenší** z těch tří položek, a jeho skill si navíc bere ~1000 tokenů pravidel na každou konverzaci a koliduje se stylem komunikace v `~/.claude/standards/rules.md`. `headroom` a proxy část `caveman` sedí jako MITM mezi Claude Code a API (`ANTHROPIC_BASE_URL` na localhost): celý obsah session včetně klientských podkladů by tekl přes cizí binárku a **přepisování historie rozbíjí cache**, tedy tu 67procentní položku – úspora by se obrátila v přirážku. `rtk` míří správným směrem (40 % výstupů nástrojů přesahuje 1k tokenů a platí se do konce session), ale filtruje tak, že **skutečný výstup příkazu přestane být vidět** – proti *Ověřitelná kontrola místo dojmu*; totéž se dá mít volbou příkazu bez proxy, což je dnešní *Příkaz vol podle velikosti jeho výstupu*.

**Z `ponytail` se převzal jediný prvek – řetěz otázek před psaním kódu.** Zbytek jeho pravidel `coding.md` už pokrývá hlouběji a s doloženými důvody (*Nezavádět spekulativní obecnost*, *Nedeklaruj, co neimplementuješ*, *Redundanci obhaj, nebo zruš*, *Nezakládat strukturu, kterou nikdo systémově nečte*); opsat je podruhé by vyrobilo dvě místa, která se rozejdou.

**Zamítnuto – tvrdý práh s hlášením každých 50 volání.** Účinnější, ale u dlouhé návrhové práce, kde je souvislý kontext to cenné, by se z toho stal šum a vypnul by se. Zvoleno ohlásit jednou za práh a nechat rozhodnutí na uživateli.

**Zamítnuto – nechat *Model a effort* jako doporučení.** Právě naměřená 0,1 % jsou doklad, že tenhle tvar pravidla nefunguje: model si u každého jednotlivého případu odsouhlasí výjimku. Cena zákazu je přiznaná – u malého rozsahu je delegace dražší než práce sama, proto má tři vyjmenované výjimky, které se musí říct nahlas.

**Čísla si ověř znovu, než podle nich budeš rozhodovat.** Jsou z jednoho měsíce a z období, kdy 49 % spotřeby dělal jediný projekt; skript je jednorázový a neuložil se.

### Jak se chová `/clear`, `/compact` a transcript, a co stojí `/end`

**Rozhodnuto 23. 9. 2026.** Změřeno a ověřeno při hledání úspor nákladů (navazuje na *Úspora nákladů míří na kontext, ne na délku odpovědí* výš). **Zapsáno jako podklad, ne jako rozhodnutí** – návrh, který z toho vyšel, žil v `todo.md` a rozhodl se 25. 9. 2026 (*Skill `/end` poběží v subagentovi* níž). Podklad platí i kdyby se návrh zahodil, protože `/review` a `/consistency` čeká totéž.

**Co stojí `/end`** (249 běhů, ze session logů):

| | |
|---|---|
| podíl úklidu na nákladech session, ve kterých běží | **55 %**, medián 60 % |
| z toho subagenti (dva čtenáři bez kontextu) | **2 %** |
| z toho opakované čtení téhož kontextu | 78 % |
| volání hlavní session v úklidu | medián 142, průměr 196, maximum 1872 |
| kontext při startu úklidu → na konci | 253k → 449k |

**Úklid dělá zhruba stejnou práci bez ohledu na to, co uklízí** – 102 až 158 volání napříč všemi velikostmi –, ale stojí **11,8× víc** po dlouhé session než po krátké – to je poměr mediánů podle **délky práce před úklidem** (do 80 volání 1,0M, nad 200 volání 12,0M). Členěno podle **velikosti transcriptu** vychází poměr krajních pásem 4,4×; jsou to dvě různá členění téhož, ne rozpor. Podle velikosti transcriptu: do 300 kB stojí 2,3M nákladových jednotek, 300–600 kB 3,2M, 600–1200 kB 5,1M, **nad 1200 kB 10,2M**. Z toho plyne **podlaha ~2,3M** i nad malinkou session – to je cena vlastních 150 volání, dnes schovaná pod cenou kontextu.

**Chování Claude Code, ověřené testem a měřením:**

- **`/clear` zakládá zcela novou session** – nové id, nový transcript, nový scratchpad – a **resetuje pracovní adresář** na ten, kde se `claude` spustil. Ověřeno 23. 9. 2026 testem v `~/Dev/cwdtest`: vznikly dva soubory, `55a0559a` (cwd se měnil na `sub`) a `8ff20c90` (cwd jen `cwdtest`). **Dřívější opačné tvrzení v téže session bylo chybné** – vzniklo z toho, že starý transcript po `/clear` pokračuje, jenže jsou to jen dozvuky příkazu, ne nová konverzace.
- **`/compact` naopak zachovává** session-id, transcript i pracovní adresář a zmenší kontext z mediánu 810k na 132k (13 měřených případů). **Medián zmenšení jednotlivých případů je 81 %**; poměr těch dvou mediánů vychází na 84 % – počítá se to z jiných čísel, takže se ty hodnoty nemusí rovnat.
- **`cd` do podadresáře mění working directory celé session**, ne jen shellu – systém to oznámí jako změnu Primary working directory.
- **Transcript je nadmnožina kontextu, ne podmnožina.** (**Od 26. 9. 2026 to platí s výjimkou:** velký výstup nástroje je v transcriptu uříznutý stejně jako v kontextu a plná verze leží v `tool-results/<id>.txt` – viz *Kolik z transcriptu se čte, rozhoduje počet kompaktací, ne zvyk* níž.) Obsahuje odpovědi včetně bloků myšlení – ty ale většinou prázdných: 4. 11. 2026 mělo obsah 190 z 1 036 bloků (18 %) v 16 ze 40 transcriptů, průměrně kolem 200 znaků, takže transcript myšlení nese jen místy a nepředvídatelně –, zprávy poslané uprostřed odpovědi (`queue-operation`), hooky, system-remindery i odkazy na odložené velké výstupy. **A obsahuje všechno před kompaktací** – doloženo na session se 7 916 kB před ní, kde je čitelná i první zpráva.
- V čerstvé session po `/clear` stojí **před prvním skutečným promptem dva uživatelské záznamy** – `<local-command-caveat>` a `<command-name>/clear</command-name>`. Kritérium „čistá session“ proto nejde postavit na počtu uživatelských záznamů, ale na tom, že **žádný z nich nemá obsah začínající jinak než `<`**.

**Doložená vada dnešního `/end`:** Fáze 0 velí zapamatovat si základ session přes `git rev-parse HEAD`. Ve 153 bězích se plný `rev-parse HEAD` zavolal **osmkrát (5 %)**, zatímco `rev-parse --short HEAD` pro záznam do `done.md` v 50 %. Fáze 6 si tedy diff pro čtenáře skládá z čehokoli, co je po ruce – v naměřených bězích `git diff --name-only origin/main`, `git diff main...<větev>` nebo hash odjinud. **Otevřená otázka, kterou to odkrylo:** mají čtenáři dostat diff session, nebo diff větve? Skill předepisuje první a improvizuje druhé.

**Poučení, které se zaplatilo šestkrát za jeden den: v transcriptu se hledá dotazem na strukturu, ne grepem na řetězec.** Postupně se takhle chytlo slovo „cleanup“ ze seznamu skillů v systémovém promptu (a prohlásilo za úklid celou session), `rev-parse` z textu skillu načteného do transcriptu, `/clear` z vlastní věty o `/clear`u, a dvakrát selhal filtr na tvar `<command-name>`, protože **pořadí tagů není pevné** – někdy je první `<command-message>`. Nejzrádnější instance dala **správnou odpověď ze špatného důvodu**: detekce nenašla nic a náhodou to byla pravda. Je to `quality.md`, *Měřidlo musí odlišit vlastní selhání od nálezu*, v čisté podobě.

**Doklady k pastem ve formátu transcriptu** (přestěhované ze `skills/session.md`, kde zůstala jen pravidla). **10. 9. 2026** nad `~/.claude` běžela souběžná session a „nejnovější soubor“ `.jsonl` byl její – proto se nesahá po naposledy modifikovaném transcriptu. **15. 9. 2026** agent vrátil rozhodnutí „do země bez vyplněné sazby DPH se neprodá“, které bylo ještě týž den přebito na opak; zapsalo se do dokumentace jako platné a odhalilo to až ověření proti zdrojovým souborům, kdežto jiný agent v téže dávce dvakrát rozhodnutou věc označil sám – odtud pokyn hlásit, co se v session rozhodlo dvakrát. **25. 9. 2026** se id session vzalo z adresáře s výstupy subagentů (`…/tasks/…`), který nesl id předchozí session, a týž den dvakrát, ve dvou ze tří ostrých běhů `/end`, vrátil čas prvního řádku transcriptu `None`, protože meta záznamy na začátku souboru `timestamp` nenesou. **26. 9. 2026** se změřilo, že bloky myšlení jsou v transcriptu zapsané prázdné – na šesti transcriptech mělo pět 0 kB při desítkách až stovkách bloků. **28. 9. 2026** při vytěžování konverzací ležely v jedné session takhle jako `attachment` typu `queued_command` tři ze čtyř uživatelových vstupů, včetně toho, kterým vyvolal přejmenování entity napříč repozitářem; filtr na `type=="user"` by z ní vrátil jedinou větu.

### Co subagent dědí od rodičovské session

**Rozhodnuto 23. 9. 2026.** Ověřeno testem (jeden agent typu `general-purpose`, úkol jen vypsat vlastní prostředí). Zapsáno zvlášť, protože to **platí pro každý skill, který deleguje**, ne jen pro `/end`.

| Co | Hodnota u agenta |
|---|---|
| pracovní adresář (`pwd` i *Primary working directory*) | **shodný s rodičem** |
| cesta ke scratchpadu | **nese session-id rodiče**, ne vlastní |
| `Write`, `Edit`, `Skill` | má |
| `AskUserQuestion` | **nemá** – je jen mezi odloženými nástroji |
| effort | **tehdy nešel nastavit**, `Agent` bral jen `model`; **od 19. 10. 2026 neplatí** – schéma nástroje parametr `effort` má |

**Nejdůležitější důsledek:** agent si **najde transcript rodičovské session sám**, protože jeho scratchpad ukazuje na ni – nemusí se mu předávat žádné id. To dělá z delegace úplně jinou možnost, než jaká se jevila, dokud se počítalo s `/clear`em.

**Pozor na jednu nekonzistenci:** adresář, do kterého agent ukládá svůj výstup (`…/tasks/<agentId>.output`), leží pod **jiným** UUID než scratchpad session. Vypadá to jako změna session-id a není to ona – transcript pod tím druhým UUID neexistuje. Kdo bude odvozovat session-id z cesty, musí brát tu ze systémového promptu, ne z cesty k výstupu agenta.

**Odkud to druhé UUID je, se ověřilo 2026-11-06:** adresář úloh nese id session, se kterou **proces startoval**, a `/clear` ho nemění. Proces `41890` startoval 5. 11. 2026 v 09:59:10 a transcript `fbf63411-…` začíná ve stejné vteřině; po `/clear` v témže procesu vznikla session `06091fb3-…`, scratchpad i registr procesu (`~/.claude/sessions/41890.json`, pole `sessionId`) nesly její id, kdežto úloha na pozadí zapsala výstup do `…/fbf63411-…/tasks/`. Domněnka z dřívějších dokladů se tím potvrdila; cesta ke scratchpadu vedla na správný transcript ve všech čtyřech případech. Druhý spolehlivý zdroj id je registr `~/.claude/sessions/<pid>.json`, který `/clear` přepisuje.

### Řádek `/end` v `done.md` nese i id uklizené session

**Rozhodnuto 25. 9. 2026.**

**Rozhodl uživatel** při úklidu jako jediné nevypořádané téma, které nesouviselo s odloženou přestavbou skillu. Návrh vzešel z oponentury 23. 9. jako měkčí protějšek k **zamítnuté evidenci uklizených session** – ta padla proto, že skill je záměrně opakovatelný a rejstřík s čárou by šel proti té vlastnosti.

**Co se mění:** šablona v `skills/end/SKILL.md`, Fáze 9, nově nese `session <session-id>` mezi hashem a počtem témat; `structure.md` to popisuje u odrážky o tom, co `/end` do sekce zapisuje.

**Proč to není evidence:** rejstřík by rozhodoval, **jestli** se smí uklidit znovu; tenhle řádek jen říká, **co** se uklidilo. Dvě data u téhož id znamenají dva úklidy, ne duplicitu, a nic se podle nich nefiltruje. Bez id se z `done.md` nedá poznat, čeho se běh týkal.

**Zamítnuto – nechat řádek beze změny.** Argument byl, že id je dlouhý řetězec, který člověk nečte, a že opakované běhy vyrobí víc řádků s týmž id. Neobstál: řádek čte **příští běh téhož skillu**, ne člověk, a víc řádků s týmž id je věcně správný záznam dvou úklidů.

### Skill `/end` poběží v subagentovi, ne v čisté session po `/clear`u

**Rozhodnuto 25. 9. 2026.**

**Rozhodl uživatel po změření**, ne po úvaze – a to byla jeho podmínka: odhad úspory nebyl doložený, takže se nejdřív pustil pokusný běh.

**Co se měřilo.** Subagent bez práva zapisovat dostal transcript rozpracované session (2,8 MB, 1398 záznamů, 33 promptů, tři dny) a měl vytěžit dohody a zkonfrontovat je se soubory. **Správná odpověď byla známá** – do té session se zapisovalo průběžně, takže se vědělo, co má najít.

**Výsledek:** 45 volání a **0,87M nákladových jednotek** za Fázi 1 a 3, proti 10,2M mediánu dnešního úklidu nad transcriptem téže velikosti. Agent vytěžil 37 položek, 35 správně označil za zapsané, dva nálezy mimo OK byly oba správné a **jedno nevypořádané téma našel, které hlavní session přehlédla**. **Celý úklid bude stát víc** – odhad 1,5 až 2,5M je extrapolace z poměru fází, ne měření.

**Proč subagent a ne `/clear`.** Ověřeno testem (*Co subagent dědí od rodičovské session* výš), že agent dědí pracovní adresář i session-id přes cestu ke scratchpadu – **najde si tedy transcript rodiče sám**. Tím odpadá sedm z patnácti nálezů oponentury naráz: všechny, co byly o výběru session, o hledání transcriptu napříč projekty, o víc pracovních adresářích, o prázdném vlastním transcriptu, o worktree smazaném pod nohama, o seznamu bez cesty ven a o verdiktu mluvícím o cizí session. Existovaly jen proto, že `/clear` tu vazbu trhá – **zakládá novou session s novým id a resetuje pracovní adresář**. Navíc jde volat uprostřed session, na které se má dál pracovat.

**Ta poslední výhoda má mez a platí úžeji, než jak zněla.** Uživatel se na to zeptal při prvním ostrém běhu (25. 9. 2026) a odpověď je: v téže session se dál smí **čtenářská práce a hovor**, ne editace téhož repozitáře. Tři důvody, od nejhoršího: **commit rodiče sebere cizí rozdělanou práci**, protože agentův snímek `git status` vznikl na začátku běhu a změnu, která začala až během něj, nezná – tedy přesně scénář `~/.claude/standards/rules.md`, *Commituj jmenované cesty, ne `-A`*, devětkrát doložený; **souběžný zápis do týchž souborů** si přepíše výsledek nebo zapíše na místo, které v druhé verzi neexistuje; a **úklid je nutně neúplný**, protože agent čte transcript ve stavu, v jakém byl při jeho spuštění, takže se pozdější dohody v přehledu neobjeví ani jako mezera. Chytí je až druhý běh, který transcript vytěží celý znovu.

**Zamítnuto – `/clear` s předaným session-id.** Rozpracovalo se to do detailu a padlo to celé: tři pásma podle velikosti vlastního transcriptu, kritérium čisté session (žádný uživatelský záznam, jehož obsah nezačíná `<`), nabídka s příkazem ke zkopírování v pořadí „zkopíruj, pak `/clear`“. **Všechno to existovalo jen proto, že `/clear` trhá vazbu na session** – u subagenta není co vybírat ani kam zabloudit. Rozpracovaný postup se z `todo.md` smazal při přepisu skillu 25. 9. 2026; tenhle odstavec je z něj to jediné, co má cenu si pamatovat, totiž **čím se to zaplatilo**.

**Zamítnuto – `/compact` místo `/clear`.** Zachovává session-id i adresář, takže by fungoval bez parametru, ale nechává v kontextu 132k ztrátového shrnutí – a ztrátové je přesně v tom, co skill hledá: korekce, zavržené varianty, nevypořádaná témata. Zůstane ve skillu zapsaný jako horší varianta s důvodem.

**Tři háčky, které se musely vyřešit při přepisu:** agent nemá `AskUserQuestion`, takže interaktivní fáze musí vracet otázky nahoru i s hotovými zápisy; uživatel během běhu nevidí průběh, ačkoliv agent zapisuje; a **effort nejde nastavit**, jen model. První vyřešil tvar rozhodnutý týž den (*Tvar `/end` po přesunu do subagenta* níž). **Z druhého se vyřešila jen polovina:** nevratná a ven mířící část zůstala u rodiče, protože agent necommituje ani nepushuje, ale **jeho zápisy uživatel průběžně nevidí a zastavit je nemůže** – to trvá a `skills/end/README.md` to přiznává v *Požadavky a omezení*. Třetí zůstává přiznanou mezerou.

**Doložená mez, která platí i pro dnešní stav:** agent nečetl odpovědi celé, jen úseky kolem rozhodovacích míst, a posudek oponenta jen ze čtvrtiny – u 2,8 MB to jinak nejde. Není to argument proti subagentovi, protože `session.md` na dlouhý transcript posílá subagenta tak jako tak; je to mez vytěžování jako takového a patří do zadání jako pokyn hlásit, co se nestihlo.

### Tvar `/end` po přesunu do subagenta

**Rozhodnuto 25. 9. 2026.**

**Rozhodl uživatel** v šesti otázkách za sebou, hned po tom, co padlo *že* se do subagenta jde (*Skill `/end` poběží v subagentovi, ne v čisté session po `/clear`u* výš). Naměřená ekonomika a doložení cesty jsou tam; tady je jen tvar.

| Otázka | Rozhodnutí |
|---|---|
| kde je řez | agent vytěží **i zapíše** a nahoru vrátí jen otázky, každou s hotovým textem zápisu ke každé volbě |
| kdo commituje | **rodič**, podle výčtu cest od agenta; agent necommituje ani nepushuje |
| kdy se pouští čtenáři | **hned po agentovi, před otázkami** – latence se schová za celou interaktivní část |
| jaký diff dostane čtenář pozůstatků | **diff větve**, ne diff session |
| co dělá druhý běh | **vytěží transcript celý znovu** (navazování na hash z `done.md` se rozhodlo a týž den se vrátilo, viz níž) |
| jak se dělí dokumentace | `SKILL.md` drží postup rodiče, nový `agent.md` celé zadání agenta |

**Jedno rozhodnutí z toho plyne a rozhodlo se samo:** agent nezapisuje položky, jejichž podoba závisí na nevypořádaném tématu – uživatelova odpověď je vzápětí zneplatní.

**Čtyři věci, které přesun sám neřešil, se vyřešily až tímhle tvarem:**

- **Cizí rozpracovaná práce** v pracovním stromu (skupina C z oponentury) padá s jmenovanými cestami: agent vrací výčet toho, co bylo rozpracované už před ním, a rodič to z commitu vynechá.
- **Základ session** dostal vynucení. Byl to doložený nedodělek – `git rev-parse HEAD` se volal v 5 % běhů, protože ho nic nepotřebovalo dřív než o šest fází později. Nově ho **počítá rodič ve *Fázi 0*** a předává v promptu, protože `HEAD` základ být nemusí – v projektu se zapnutým autocommitem bývá `HEAD` commit uvnitř session. Doloženo hned při prvním ostrém běhu: `HEAD` byl commit té session a diff pro čtenáře by z něj vyšel prázdný, což se od čistého nepozná.
- **Kategorie „co zůstalo rozbité nebo nedodělané“** přibyla do rekonstrukce session jako osmá. Dřív tam nebyla žádná a skill by nad větví s padajícím testem ohlásil „všechno zapsané“ – držel to kontext hlavní session a po přesunu by ho nedržel nic.
- **Měření „během téhle session“** přestalo být dojmem: znamená od základu session, tedy od toho commitu.

**Zamítnuto – agent jen vytěží a rodič zapisuje.** Odpovídalo by to přesně tomu, co se změřilo (0,87M za vytěžení a konfrontaci), ale zápis by pak běžel nad velkým kontextem rodiče, takže by z odhadované úspory 75–85 % zbyl zlomek. **Zamítnuto – dva běhy agenta** (první vytěží, rodič se zeptá, druhý zapíše): zápis by byl plně informovaný odpověďmi, ale vytěžení se platí dvakrát.

**Zamítnuto – čtenáře pouštět až po otázkách, nad finálním stavem.** Posuzovali by to, co opravdu zůstane, a nevznikaly by neplatné nálezy; čekalo by se ale naprázdno na konci běhu. Mechanismus proti neplatným nálezům skill už má z 19. 9. 2026 – ověřit, že nález pořád platí, a po netriviálních opravách pustit čtenáře pozůstatků znovu nad novým diffem.

**Zamítnuto – sloučit dva čtenáře do jednoho.** Uživatel se na to zeptal znovu, protože po přesunu jejich podíl na nákladech vzroste (dnes 2 %). Neobstálo: dělící čára z 19. 9. 2026 je o obsahu otázek, ne o tom, kde skill běží – „nevím, co dělat dál“ pozná jen ten, kdo přečetl dokumentaci jako celek, kdežto čtenáři pozůstatků by znalost celku **škodila**, protože by začal soudit starší dluh. Jeden agent by navíc musel přečíst celý projekt i diff, tedy víc práce než dva paralelní.

**Zrušen argument `[id session]` na úklid cizí session.** Rozhodl uživatel při prvním ostrém běhu jednou větou: *„Jakákoliv potřeba session id už je pasé, když skill pouštíme teď nově vždy přímo z té session, kterou chceme uklidit.“* Argument byl v seznamu *co platí dál* po zamítnuté cestě přes `/clear` – tam se skill pouštěl z **jiné** session než z uklízené, takže na ni musel umět ukázat. U subagenta ta potřeba zmizela celá, protože dědí session-id rodiče přes cestu ke scratchpadu.

**Oba čtenáři bez kontextu nezávisle doložili, že ta funkce nebyla hotová:** `session.md` je nadepsaný „Jak se čte transcript **aktuální** session“ a označuje id ze scratchpadu za jediný spolehlivý klíč, takže u cizího id není znám slug adresáře a soubor se nenajde; „základ session“ u předevčírejší session není `HEAD` ani jeho rodič a nikde nestálo co; a kontrola průběžné aktualizace by proti takovému základu měřila prázdný interval. **Všechna tři selhání vypadají jako povedený běh** – proto by to bylo horší než chybějící funkce (`~/.claude/skills/skills.md`, *Jak se píše text uvnitř*, zákaz deklarovat, co skill neumí).

**Vráceno týž den – navazování druhého běhu na hash z `done.md`.** Rozhodlo se, že druhý běh vytěží jen přírůstek od předchozího úklidu, a při prvním ostrém běhu to spadlo na tom, že **mechanismus k tomu neexistuje**: nikde nestálo, jak se z krátkého hashe udělá místo v transcriptu, a hlavně ten hash vzniká `git rev-parse --short HEAD` ve chvíli, kdy zápisy úklidu ještě commitnuté nejsou – ukazuje tedy na commit **před** nimi a jeho čas je starší než konec prvního běhu. Čára z něj nevyjde. **Uživatel proto zvolil plné vytěžení:** druhý běh je plná verifikace a agent v něm nezdědí slepá místa toho prvního. Zamítnuty obě opravy zkratky – přidat na řádek i čas (`date -Iseconds`), protože by to bylo pole navíc kvůli úspoře, která se nedá doložit, a dopočítat čas z commitu hashe (`git show -s --format=%cI`), protože ten překryv by se stejně čtl podruhé.

**Zamítnuto – zachovat číslování fází.** Nové rozdělení práce pořadí láme: čtenáře pouští rodič uprostřed toho, co je dnes práce agenta, takže čísla by přestala být pořadím běhu a skill by se podle sebe sama nedal provést bez čtení napřeskáčku. Čísla fází `/end` se přitom mimo jeho vlastní soubory citují jen v **datovaných záznamech** – v `done.md` a ve starších záznamech tady –, a ty se jako historie nepřepisují: `Fáze 9` v záznamu z 25. 9. i `Fáze 0` a `Fáze 6` v záznamu z 23. 9. popisují stav, který tehdy platil.

**Doplněno týž den při zapracování zpětné vazby z prvních tří ostrých běhů – agent čte výstupy nástrojů selektivně podle jména nástroje.** Vytěžení do té chvíle bralo z transcriptu jen zprávy uživatele a textové bloky odpovědí, takže session, jejíž podstata leží ve **výsledcích volání nástrojů**, by se vytěžila naprázdno. Doloženo ostrým během nad **datovou analýzou v cizím projektu** – ne tím, kterým se ověřoval přepis skillu a který popisuje `done.md`: byla to datová analýza, kde čísla ležela ve výsledcích 26 dotazů do BigQuery a v devíti snímcích obrazovky, a prošlo to jen proto, že hlavní session každý výsledek převyprávěla v textu odpovědi včetně čísel. **Rozhodl uživatel:** čtou se výstupy `Bash`, MCP dotazů, subagentů (`Agent`, `Task`) a webových nástrojů (`WebFetch`, `WebSearch`), nečtou se `Read`, `Grep` a `Glob` – u těch je výstupem obsah souborů, který si agent přečte přímo ze zdroje. **Dělítko je, jestli výstup nese obsah, který nikde jinde není.** Zprávy subagentů do té skupiny doplnil týž den čtenář bez kontextu: první vzorec je vynechával, takže by se běh `/review` nebo `/oponent` – kde je celá hodnota právě v nich – vytěžil naprázdno. Bloky myšlení a obrázky se nečtou vůbec a patří do *Mezí běhu*. Mechanika i `jq` jsou ve `skills/session.md`, *Pasti ve formátu*, protože transcript čte víc skillů než jeden.

**Zamítnuto – nechat tak a jen to hlásit jako mez.** Nestálo by to nic navíc a agent to dnes přiznával sám, jenže u datové session by se obsah opravdu ztrácel a přiznaná mez z něj nic nezachrání. **Zamítnuto – číst výstupy nástrojů celé.** Byla by to úplnost bez rozhodování, ale u velkého transcriptu mnohonásobně větší vstup – tedy přímo proti tomu, kvůli čemu se úklid do subagenta přesunul.

### `/end` se v pásmu „zvaž rozdělení“ nedělí

**Rozhodnuto 25. 9. 2026.** `skills/end/SKILL.md` má po zapracování zpětné vazby z prvních tří ostrých běhů a po vypořádání nálezů čtenářů **326 řádků** (`wc -l`, 25. 9. 2026), tedy pásmo 300–500 z `skills/skills.md`, *Délka a progresivní odhalení*, kde norma velí rozdělení zvážit a říct to při revizi. **Nedělí se**, a to ze dvou důvodů: přírůstek toho dne byl 17 řádků (309 → 326), takže do pásma soubor spadl setrvačností, ne novou složitostí; a jádro skillu už venku je – `agent.md`, `readers.md` a `out-of-scope.md` vznikly při přesunu do subagenta, takže v `SKILL.md` zbyl samotný postup rodiče, který se čte souvisle. (**Od 26. 9. 2026 to platí jinak, závěr ale drží:** `agent.md` i `readers.md` zanikly se zrušením subagenta a čtenářů, venku zůstaly `obligations.md` a `out-of-scope.md`. Soubor má 334 řádků, tedy pořád totéž pásmo a pořád daleko od tvrdé meze 500.)

**Cesta zpátky:** k dělení se sáhne, až se soubor přiblíží tvrdé mezi 500 řádků, a vytáhnou se z něj šablony výstupu *Fází 3, 4 a 7* a kapitola *Časté chyby*. Zamítnuto zapsat to jako úkol do `todo.md` ani jako nápad do `backlog.md` – fronta ani backlog nejsou místo pro rozhodnutí, že se něco **dělat nemá** (`~/.claude/standards/rules.md`, *Zapiš i to, co vědomě nemáš*), a bez tohohle zápisu by dělení někdo navrhl znovu a prošel by touž úvahou od nuly.

### Přesun `/end` do subagenta úspory nepřinesl: celek je o třetinu dražší

**Rozhodnuto 25. 9. 2026.**

**Změřeno 25. 9. 2026**, den po přepisu, skriptem `skills/end/scripts/cost.py` (uložen schválně – předchozí měření výš svůj skript neuložilo a chybí). Metodika je v jeho docstringu; běh se ohraničuje markerem `Úklid dokončen`, srovnává se po pásmech velikosti transcriptu.

**Srovnání v pásmu nad 1200 kB**, kde leží všech 7 ostrých běhů po přepisu (medián, proti 110 běhům před ním):

| | před | po | změna |
|---|---|---|---|
| hlavní session | 105,8 | 97,7 | **−8 %** |
| subagenti | 43,1 | 112,6 | **+161 %** |
| **celkem** | **149,9** | **200,6** | **+34 %** |
| volání hlavní session | 110 | 103 | −6 % |
| volání agentů | 113 | 281 | +149 %|
| agentů na běh | 2 | 4 | +100 % |
| délka | 44 min | 49 min | +12 % |

**Slib 80 % úspory se nesplnil a nemohl se splnit.** Pilot měřil jen *Fázi 1 a 3*, kdežto přepis nechal v rodiči celou interaktivní část – *Fáze 3 až 6*, čtyři samostatné fronty s jedním dotazem na položku. Proto volání hlavní session klesla jen o 6 %: **náklad rodiče je počet jeho volání krát jeho kontext**, a delegace ubrala volání, kterých bylo málo. Vytěžovací agent k tomu prochází transcript třikrát v surové podobě, takže agenti zdvojnásobili počet i cenu.

**Z toho plyne, kde se dá ušetřit, a kde ne:** ne u čtenářů (dřívější měření jim dává 2 % a platí to dál), ale u interaktivních smyček rodiče a u průchodů transcriptu. Podíl subagentů na celku stoupl z 31 % na 53 %.

**Rozklad po vrstvách** (7 běhů, součet 1600 jednotek, párováno na jednotlivé subagenty podle session-id a časového okna):

| vrstva | podíl | pozn. |
|---|---|---|
| hlavní session – interaktivní fáze | **46,7 %** | čtyři fronty s dotazem na položku |
| čtenáři bez kontextu | **40,8 %** | **3,1 spuštění na běh**, přestože jsou dva |
| vytěžovací agent – jádro skillu | **12,5 %** | to, kvůli čemu skill existuje |

**To, co se od skillu očekává, je osmina jeho ceny.** Dřívější údaj „čtenáři 2 % nákladů“ platil pro starý tvar, kde vytěžení dělala hlavní session a čtenáři se poměřovali s jejím obřím kontextem; po přesunu vytěžení do agenta se poměr převrátil. **Kdo se rozhoduje podle toho starého čísla, rozhodne špatně** – proto tohle stojí tady a ne jen v `todo.md`.

**Čtenář pozůstatků se pouští dvakrát až třikrát v jednom běhu**, ne jednou: jednou ve *Fázi 2*, pak znovu ve *Fázi 6* po opravách, a k tomu ho *Fáze 6* pouští znovu, „vrátil-li chybu **nebo nic**“ – přičemž prázdný výsledek je podle jeho vlastního zadání úspěch („Pokud je něco v pořádku, nepiš to“). Skill si tedy vyrobil vstup, který podle vlastní definice znamená čisto, a vyhodnocuje ho jako selhání.

**Mez měření:** 7 běhů proti 110, všechny z jednoho dne a z pásma nad 1200 kB – pro menší session po přepisu data nejsou. Vyloučen jeden běh, který skončil po 3 voláních. Čísla jsou vážený součet tokenů, ne fakturovaná částka; poměry platí, absolutní hodnoty se s cenami změní.

### `/end` se zúžil na jádro, zrušil čtenáře i subagenta a úplnost začal měřit

**Rozhodnuto 26. 9. 2026** po změření předchozího tvaru (záznam výš) a po třech nezávislých posudcích. Spouštěčem byla věta, kterou běh sám vydal: *„ze tří posudků čtenářů, které přišly jako dlouhý JSON, četl jen začátky… nedá se vyloučit, že v nepřečtené části zůstal nález“*. Uživatel na tom pojmenoval, co od skillu čeká: ověření, že se ze session opravdu všechno zapsalo – **s odškrtáváním, ne s dojmem**.

**Tři změny, každá z jiného důvodu:**

1. **Zrušeni oba čtenáři bez kontextu.** Byli **40,8 % ceny běhu** při 3,1 spuštění a posuzovali jinou otázku než tu, kvůli které se skill pouští: navazitelnost dokumentace a pozůstatky po přepisování. Třetí spuštění vznikalo pravidlem „vrátil-li chybu **nebo nic**, pusť ho znovu“, přičemž prázdný výsledek podle jejich vlastního zadání znamenal, že je čisto – skill si vyrobil vstup značící úspěch a vyhodnocoval ho jako selhání.
2. **Vytěžení se vrátilo do hlavní session.** Delegace ubrala rodičovi 8 % a přidala agenta za dvojnásobek; počet volání na tutéž práci stoupl o 51 % (110 → 166), protože agent rekonstruuje z transcriptu to, co hlavní session má v kontextu zdarma. Změřený scénář „vše v hlavní session bez čtenářů“ vyšel na 105,8 jednotky proti 115,9 se subagentem. **Rozhodlo ale hlavně to, že zmizel prostředník** – nález se nemůže ztratit převyprávěním výstupu, který nikdo nedočte.
3. **Úplnost se měří.** `scripts/extract.py` vytáhne z transcriptu **prompty** – všechno, co uživatel napsal, včetně zpráv poslaných uprostřed odpovědi – a skill u každého vyplní stav v evidenci ve scratchpadu. Počet řádků musí sedět s počtem promptů; do `done.md` jde poměr `prompty N/N` (do 5. 10. 2026 pod jménem `kotvy N/N`) a povinné pole `meze`. Řádek, který se čte jako „uklizeno“, tím přestal být vydatelný nad nepřečteným transcriptem.

**Tři interaktivní fronty se slily do jedné** (*Fáze 5*). Kritérium rozhodování bylo u všech totéž a smyčky nad velkým kontextem jsou nejdražší část skillu – 46,7 %. Zdroj položky je metadatum na řádku, ne důvod k dalšímu průchodu.

**Zamítnuté varianty:**

- **Přesunout čtenáře do `/consistency`** – nejde: ten běží **před** úklidem, takže by dostal dokumentaci bez dnešního zápisu, tedy přesně to, co nemá posuzovat. Byla to původně doporučená varianta a padla na téhle premise.
- **Přesunout je do `/merge`** – věcně by to šlo, ale cena se jen přesune a session, která mergem nekončí, by kontrolu neměla vůbec.
- **Nechat subagenta a jen ho zlevnit** – dražší o 9 % a prostředník zůstává.
- **Jen přidat evidenci a zachovat celý záběr** – spolehlivost by stoupla, ale cena ne; velká mašina by zůstala velká.

**Čím se nahrazuje, co zmizelo:** mrtvé odkazy a kotvy po zápisu dál hlídá `links.py`. Věta, která zápisem přestala platit, se chytí až v příštím `/consistency` – **to je vědomě přijatá cena**, ne opomenutí. Navazitelnost dokumentace neposuzuje nikdo; kdyby se ukázalo, že chybí, patří to do `/consistency`, který čte dokumentaci tak jako tak.

**Bloky myšlení se nečtou.** Změřeno na šesti transcriptech: pět mělo 0 kB při desítkách až stovkách bloků, jeden 12,8 kB na 302 bloků; 4. 11. 2026 mělo obsah 190 z 1 036 bloků (18 %) v 16 ze 40 transcriptů. Obsah tam tedy bývá jen místy, a hlavně ho uživatel nikdy neviděl – na tom, co v myšlení stojí, se v session nikdo nedomluvil. To je důvod, proč se nečte; dřívější „není to volba, obsah tam není“ neplatí. Dřív to stálo v `session.md` jako rozhodnutí „myšlení není závazek“, což svádělo k dojmu, že se něco čitelného vědomě přeskakuje.

**Zaniklé soubory:** `skills/end/agent.md` (zadání vytěžovacího agenta) a `skills/end/readers.md` (zadání čtenářů). Jádro z prvního je v `SKILL.md`, tabulka povinností v novém `obligations.md`. Stopa je tady, protože obojí se dá zkopírovat zpátky z historie gitu a vypadalo by to jako regrese.

**Co se tím rozbilo a spravilo:** test na nevypořádaná témata hlídal nadpis *Fáze 3* a fragmenty v `agent.md` – míří teď na *Fázi 5* a do `SKILL.md`, s podmínkou, že nevypořádaná témata v té frontě zůstanou **jmenovaným druhem položky**; sloučení je úspora na průchodech, ne záminka ztratit kategorii, kterou nikdo jiný nehledá.

**Cesta zpátky:** po několika ostrých bězích změřit znovu skriptem `scripts/cost.py` a porovnat se 105,8 z tohohle záznamu. Nevyjde-li úspora, je na řadě řez v *Fázi 5*, ne návrat čtenářů.


### Kolik z transcriptu se čte, rozhoduje počet kompaktací, ne zvyk

**Rozhodnuto 26. 9. 2026**, hned po vrácení `/end` do hlavní session. Otázka zněla: má smysl číst transcript z disku, když v hlavní session je konverzace v kontextu už zaplacená?

**Odpověď je „obojí, ale ne vždycky celé“, a stojí na dvou změřených faktech:**

1. **Transcript má navíc jen to, co vyhodila kompaktace.** Prošla-li session kompaktací, je v něm část, která v kontextu není – a přesně v ní bývají uzavřené dohody. Kompaktace se pozná z `isCompactSummary` a `compactMetadata`, takže to nemusí být dojem: `extract.py inventory` je počítá.
2. **Velký výstup nástroje je v transcriptu uříznutý stejně jako v kontextu.** Nese náhled a větu `Full output saved to: <cesta>`; plná verze leží v `tool-results/<id>.txt` vedle transcriptu (má to 180 session). **Transcript tedy není nadmnožina kontextu ve všem** – tuhle díru mají oba stejnou, a u session, která měřila nebo se ptala cizího systému, tam bývá celá podstata.

**Postup je proto hybridní:** inventura vždycky (prompty, počty, kompaktace, cesty k odloženým výstupům), plný očištěný transcript **jen při kompaktaci**, jinak se konverzace projde v kontextu a inventura slouží jako checklist. Odložené výstupy se čtou cíleně tam, kde čísla nikdo nepřevyprávěl v odpovědi.

**Proč ne jen kontext:** z kontextu se **pokrytí spočítat nedá** – není nad ním index a „prošel jsem to celé“ je zase jen tvrzení. Prompty a čísla řádků proto pokaždé vycházejí z inventury, i když se obsah bere z kontextu. Bez toho by zmizelo právě to, co se toho dne zavádělo.

**Proč ne vždycky celý transcript:** je to tentýž obsah za druhou cenu, kterou se pak platí do konce session (`~/.claude/standards/rules.md`, *Co vložíš do kontextu, platíš do konce session*). U session bez kompaktace je to čistá duplikace – řádově 90 tisíc tokenů navíc za nic.

**Zamítnuto rozhodovat to podle velikosti transcriptu.** Velký transcript bez kompaktace je pořád celý v kontextu, kdežto malý po dvou kompaktacích ne. Rozhoduje tedy kompaktace, ne objem – a to je jeden z mála případů, kde jde kritérium postavit na počtu, ne na úsudku.


### Prompty v evidenci se deduplikují, protože harness tentýž prompt uloží víckrát

**Rozhodnuto 26. 9. 2026.**

**Zjištěno prvním ostrým během nového `/end`** a opraveno hned, protože na počtu promptů stojí celá záruka úplnosti: nesedí-li, poměr `N/N` nic netvrdí. Transcript ukládá tentýž uživatelův vstup dvakrát ve dvou různých případech:

1. **Zpráva poslaná uprostřed odpovědi** je tam jako `queue-operation` (při zařazení) a jako `attachment` typu `queued_command` (při doručení).
2. **Rozepsaný prompt** se uloží i ve stavu před doplněním, a to **pod jiným `promptId`** – podle id se tedy rozlišit nedá. Kratší verze je prefixem té delší.

**Deduplikuje se proto dvakrát:** podle normalizovaného textu (případ 1) a zahozením promptu, který je prefixem jiného (případ 2). **U prefixů je to volba s rizikem** – napíše-li uživatel dvě samostatné zprávy, z nichž druhá začíná slovy té první, první se zahodí. Přijato vědomě: obsahově je delší nadmnožinou kratší, takže se neztratí zadání, jen jeden prompt v evidenci. Opačná chyba je horší – dva řádky na jednu větu znamenají poměr, který nikdy nesedne, a z čísla se stane šum.

**Zamítnuto rozlišovat podle `promptId`** – ověřeno, že rozepsaná a hotová verze mají různé. **Zamítnuto počítat prompty až z `filter` výstupu**, kde jsou obě verze taky: dedup patří k sestavení seznamu, ne k jeho čtení.

**Přerušení běhu (`[Request interrupted by user]`) prompt není** – čte se jako věta, ale je to záznam o akci, ne obsah k zapsání.

### První ostrý běh zúženého `/end`: 58,7 jednotky proti 200,6

**Rozhodnuto 26. 9. 2026.**

**Změřeno 26. 9. 2026** skriptem `skills/end/scripts/cost.py` hned po prvním ostrém běhu nového tvaru, nad session s transcriptem 3,3 MB – tedy v témž pásmu, ve kterém jsou obě starší čísla.

| srovnání | jednotky | změna | volání | změna | délka |
|---|---|---|---|---|---|
| před celým přepisem (2 čtenáři, bez subagenta) | 149,9 | −61 % | 110 | −52 % | 44 min |
| včerejší tvar (subagent + 3,1 čtenáře) | 200,6 | **−71 %** | 166 | −68 % | 49 min |
| odvozený scénář „vše v hlavní session bez čtenářů“ | 105,8 | −45 % | 110 | −52 % | – |
| **dnešní běh** | **58,7** | | **53** | | **17 min** |

**Vyšlo to lépe, než odvozený scénář předpovídal**, a to o 45 %. Rozdíl dělají tři věci, které se v odvozeném čísle neuplatnily: očištěný transcript se **vůbec nečetl celý** (nula kompaktací, obsah byl v kontextu), tři interaktivní fronty jsou jedna, a nepustil se žádný agent.

**Tohle číslo je ale dolní hranice, ne typický běh, a nesmí se tak citovat.** Dvě věci ho srážejí a u jiné session nastanou:

- **Fronta rozhodnutí byla prázdná.** Právě interaktivní smyčky byly ve včerejším rozkladu **46,7 %** ceny, takže největší položka se neuplatnila vůbec. Běh s pěti položkami ve frontě bude výrazně dražší a **kolik, se z tohohle měření nedá odhadnout** – proto se to tady nedopočítává.
- **Nula kompaktací.** Po kompaktaci se očištěný transcript čte celý, tedy asi 90 tisíc tokenů navíc.

**Proti tomu jedna věc číslo naopak nadhodnocuje:** běh v sobě nesl **opravu tří vad skillu** (deduplikace promptů, smazané soubory v kontrole odkazů, zápis nálezu o základu session), což k úklidu nepatří. Čistý úklid téže session by byl levnější.

**Co se z toho smí tvrdit:** zúžení fungovalo a stav před přepisem je překonaný. **Co se tvrdit nesmí:** že je typický úklid za 58,7 – to řekne teprve běh s neprázdnou frontou. Do té doby platí jako mez zdola.

### Měřidlo nákladů platí pro každý skill a první čísla obrací doporučení u `/consistency`

**Rozhodnuto 27. 9. 2026.**

**Změřeno 27. 9. 2026** zobecněným `skills/cost.py` nad všemi session logy. Spouštěčem byla otázka, jestli se poučení z přestavby `/end` nemají promítnout do `/review`, `/consistency` a `/oponent` – a podmínka, že změna nesmí fungovat hůř, běžet dýl ani stát víc. Bez měřidla se ani jedna z těch tří podmínek ověřit nedá, takže bylo první.

| skill | dokončených běhů | medián jednotek | medián minut | medián agentů | podíl agentů na ceně |
|---|---|---|---|---|---|
| `/end` (pásmo D) | 117 | 149,9 | 44 | 2 | 32,6 % |
| `/review` | 6 | 494,4 | 533 | 22 | 42,4 % |
| `/consistency` | 42 | 76,6 | 25 | 1 | 40,8 % |
| `/oponent` | 2 | 420,7 | 910 | 23 | 48,6 % |

**`/review` je nejdražší skill v repozitáři** – 3,3násobek `/end` při 22 agentech na běh. **`/consistency` je naopak nejlevnější** a má **jediného agenta**, což potvrzuje, co říká jeho *Fáze 1*.

**Hlavní důsledek: rozpad `/consistency` na panel specialistů se zamítá, a je to obrat proti doporučení z téže session.** Diagnóza platí – jeden `reader` na `low` dostane v jednom zadání šedesát kritérií napříč deseti různými otázkami, a `/review` si u volby effortu sám píše, že „prázdné pole vypadá stejně, ať prošel šedesát pravidel, nebo dvanáct“. Jenže panel čtyř až pěti specialistů nad **týmiž** soubory znamená čtyř- až pětinásobek ceny agentů, tedy při jejich 40,8% podílu celkový nárůst o 80 až 160 %. To porušuje podmínku „nesmí stát víc“ a **kvalita se za to platit nemá tímhle**, dokud existuje cesta, která zlepší všechny tři osy naráz.

**Tou cestou je deterministický předfiltr, ne víc agentů.** Je to táž páka, jakou u `/end` zabral `extract.py`: část kritérií toho zadání je **mechanicky měřitelná** (průnik sekcí ve skupině souborů téhož druhu, konvence pojmenování v jednom kontextu, styly exportu), a co změří nástroj, je **úplné**, kdežto agent nad tím dělá vzorek. Skript zadání zúží, takže cena neroste, a běží ve zlomku sekundy.

**Co se z čísel tvrdit nesmí.** U `/review` a `/oponent` je vzorek 6 a 2 běhy, takže jejich medián je orientační, ne základ pro srovnání. A **medián minut měří čas od začátku po závěr včetně čekání na uživatele** v interaktivním průchodu – 910 minut u `/oponent` není strojový čas, ale rozdělaná věc přes noc. Strojový čas měřidlo neumí a je to přiznaná mez.

**Pásma podle velikosti transcriptu platí jen pro `/end`.** Jeho vstupem transcript **je**, takže cena s ním roste. U `/consistency` vyšlo pásmo A (transcript do 300 kB) na 286,5 jednotky proti 63,2 v pásmu D – tedy obráceně, protože u něj rozhoduje **velikost rozsahu na disku**, ne délka session. Srovnávat jeho běhy po pásmech transcriptu proto nemá cenu a **kdo to udělá, porovná nesrovnatelné**. Druhou osu měřidlo dnes nemá.

**Poučení z `/end`, které se nepřenáší:** zrušení subagenta. Kritérium za ním bylo úzké – agent rekonstruoval z transcriptu to, co hlavní session má v kontextu zdarma, a proto volání stoupla o 51 %. `/review`, `/consistency` i `/oponent` čtou soubory, které v kontextu nejsou, a u `/oponent` je izolace kontextu celý smysl skillu. Mechanický přenos by rozbil tři skilly naráz.

### Panel vykazuje měřené pokrytí a prázdný výstup agenta přestal znamenat „čisto“

**Rozhodnuto 27. 9. 2026** jako druhá polovina přenosu poučení z `/end`. První (deterministický předfiltr) míří na cenu, tahle na **spolehlivost** – a je to ta, kvůli které se `/end` přepisoval.

**Vada, která se opravuje.** `/review`, `/consistency` i `/oponent` pouštějí agenty a z jejich výstupu skládají verdikt, ale **žádný z nich neměřil, kolik ze svého vstupu ten agent doopravdy prošel**. Prázdné pole nálezů proto vypadalo stejně, ať agent prošel dvě stě souborů, nebo dvanáct, a „prošel jsem to systematicky“ bylo tvrzení bez čehokoliv, čím by se dalo doložit. U `/end` přesně tohle stálo nejdražší vadu jeho historie: pravidlo „vrátil-li chybu **nebo nic**, pusť ho znovu“ vyrábělo třetí běh čtenářů, protože prázdný výsledek podle jejich vlastního zadání znamenal, že je čisto – skill si vyrobil vstup značící úspěch a vyhodnocoval ho jako selhání.

**Co se zavádí, je u všech tří stejný vzorec ve třech krocích:** inventura vstupu **příkazem** (ne odhadem), povinné pole ve výstupu agenta, a poměr v přehledu i v záznamu do `done.md`. Úplnost se u `/consistency` a `/review` měří proti seznamu souborů v rozsahu, u `/oponent` proti seznamu nadpisů posuzovaného předmětu.

| skill | čím se měří | pole agenta | kde se vykazuje |
|---|---|---|---|
| `/consistency` | soubory v rozsahu | `covered` | *Přehled*, `done.md` |
| `/review` | soubory v rozsahu | `covered` | *Přehled* |
| `/oponent` | nadpisy předmětu | řádek `PROŠEL JSEM:` | *Konsolidace*, závěrečný verdikt |

**Prázdný výstup je od teď selhání agenta, ne čistý výsledek** – chybí-li vykázané pokrytí, agent se pouští znovu, a nepovede-li se to podruhé, řekne se nahlas, že dimenze prověřená není. Protiváhou je, že **neúplné pokrytí je platný výsledek**: agent má vrátit jen to, co prošel. Zamlčené neúplné pokrytí je to, co se zakazuje, ne přiznané.

**Mez u `/review`:** dva specialisté jsou vestavěné skilly (`/code-review`, `/security-review`) a svůj výstup si předefinovat nenechají, takže u korektnosti a bezpečnosti se pokrytí **nedokládá** a místo čísla se píše `nedokládá`. Kdyby se to po nich chtělo, bylo by to pole, které nikdy nepřijde, a z povinnosti by se stala formalita.

**Slabina, kterou to nezavírá:** agent může seznam ze zadání opsat zpátky a tvrdit, že prošel všechno. Proti tomu drží jediná věc – že prázdné `findings` spolu s plným `covered` se posuzuje jako podezřelé, ne jako čisto. Je to **slabší pojistka než u `/end`**, kde se u každého promptu vyplňuje stav; tam je vstupem konverzace, kterou má hlavní session v kontextu, takže si opsání umí zkontrolovat. Nad cizím kódem to nejde a **předstírat se to nemá**.

**Vynucovací vrstva** je `test_panels_report_measured_coverage` v `tests/test_skills.py`, a hlídá všechny tři skilly naráz: je to princip, ne vlastnost jednoho z nich, a skill, který by ho pozbyl, by se navenek nezměnil – vypisoval by dál nálezy, jen by přestal tvrdit, kolik jich nevidí.

**Zavedení narazilo dvakrát na vlastní kontroly a obojí byla vada kontroly, ne textu.** Test na odkazy do vnitřku `/review` porovnával povolená slova case-sensitive, takže „Vestavěné skilly…“ na začátku věty hlásil jako nález, kdežto „…jako vestavěné skilly“ propustil; a test měřeného pokrytí hledal jedno konkrétní znění, které se ve třech skillech nedalo napsat gramaticky stejně. První se opravilo porovnáním bez ohledu na velikost písmen (ověřeno mutací, že vadu dál chytá), druhé sjednocením formulace na *„čistý výsledek, ale selhání“* – což je i `~/.claude/standards/rules.md`, *Jeden termín pro jednu věc*.

**Cena těch dvou změn je změřená, ne odhadnutá.** Tělo skillu se načte při každém vyvolání a pak se čte z cache v každém dalším volání, takže přidaný text není zdarma. Naměřeno proti stavu před prací (`1577c49`): `/consistency` +15,2 % těla, `/review` +3,6 %, `/oponent` +5,1 %. Přepočteno na cenu běhu při naměřených počtech volání je to **0,12 %, 0,03 % a 0,02 %** – tedy pod rozlišovací schopností měřidla. Proti tomu stojí ubraná kategorie ze zadání agenta a tři nálezy, které deterministická kontrola našla hned v prvním běhu za nulu tokenů. **Podmínka „nesmí stát víc“ je tím splněná s rezervou tří řádů**, a bylo správné ji spočítat, ne o ní usoudit.

**`/consistency` se tím dostal na 329 řádků, tedy do pásma *zvaž rozdělení* podle `~/.claude/skills/skills.md`.** Nedělí se dnes: nejsilnější kandidát na vytažení je zadání pro agenta (jeden blok, který hlavní běh jen předává dál), ale to je samostatná úvaha o hranici řezu, ne mechanická oprava – a `todo.md` už tutéž otázku vede u `/review` a `/project`. Patří tedy k nim, ne do téhle práce.

### Plugin `gitkraken-hooks` odstraněný úplně; pluginové hooky přibyly do registru

**Rozhodnuto 27. 9. 2026.**

**Rozhodl uživatel 27. 9. 2026** slovy *„Nenene, žádný gitkraken plugin, pryč s ním“*, když se ukázalo, že je v pracovní kopii `settings.json` zapnutý.

**Je to třetí kolo téhož.** 8. 9. 2026 se nález o pluginu vypořádal jako vědomě přijaté riziko a umlčení vypršelo změnou `settings.json`; 18. 9. 2026 se plugin **vypnul po měření** (164× v `gk_cli.log` „blocking broadcast returned no decision“ při nule registrovaných agentů, hook na 21 událostech, binárka na symlinku do samoaktualizovaného adresáře a `PermissionRequest` s `timeout: 86400`); 27. 9. 2026 byl zapnutý zpátky. **Po třetím kole nestačí zápis, musí přijít mechanismus.**

**V repozitáři přitom rozhodnutí drželo** – commitnutá verze měla `false` a zapnuto to bylo jen na disku. To je důležité pro to, co se z toho smí odvodit: nešlo o regresi v gitu, ale o změnu, kterou nic nehlídalo mezi commity.

**Zrádné bylo, jak to vypadalo v diffu.** Někdo nebo něco celý `settings.json` přeformátoval z mezer na taby a zarovnal hodnoty, takže diff měl 439 přidaných a 446 odebraných řádků a **jediná věcná změna se v něm ztratila**. Odhalilo ji až strukturální porovnání parsovaného JSONu proti `HEAD`, ne čtení diffu. **Poučení obecnější než tenhle plugin:** u reformátovaného konfiguračního souboru se změna hodnoty nedá vidět v diffu a musí se porovnat struktura.

**Odstraněno úplně, ne vypnuto:** řádek v `enabledPlugins`, blok v `extraKnownMarketplaces`, stažený marketplace (16 kB) i `plugins/cache/gitkraken` a `plugins/data/gitkraken-hooks-gitkraken`. Strukturální diff doložil, že se odebraly **jen tři klíče** vázané na gitkraken a nic jiného se nezměnilo.

**Proti čtvrtému kolu drží dvě kontroly v `tests/test_hooks.py`, a je to schválně dvojice:**

- **Jmenovitá** – žádný zapnutý plugin nesmí mít v názvu „gitkraken“. Míří na jméno, protože obecná kontrola níž mlčí, když plugin na disku není, a **právě tou cestou se to vrátilo**: samotné zapnutí v `settings.json` by nehlídalo nic.
- **Obecná** – zapnutý plugin, který na disku nese `hooks/hooks.json`, musí mít řádek v `bypass.md`. **Tuhle vrstvu registr neznal vůbec**, protože test čte hooky jen ze `settings.json`, `githooks/` a `.github/`. Mlčí, když plugin na disku není (`plugins/` je v `.gitignore`, v CI se nemá co měřit), takže je to lokální ochrana, ne záruka – proto vedle ní stojí ta jmenovitá.

**Obecná kontrola hned našla pravý nález:** `superpowers@claude-plugins-official` nese `SessionStart` hook, který do každé session (i po `/clear` a `/compact`) vkládá obsah svého skillu obaleného do `<EXTREMELY_IMPORTANT>`. V registru o něm nebyl řádek. Doplněn i s tím, co z toho plyne: podle *Přednost pravidel* je pobídka harnessu **poslední** v pořadí, takže se ta vsuvka posuzuje, nevykonává.

**Vyvrácené 3. 10. 2026: „odstraněno úplně“ úplné nebylo.** V `plugins/installed_plugins.json` zůstal záznam instalace a průzkum konfigurace ho pak četl jako nainstalovaný, vypnutý plugin. Neškodil – bez cache, marketplace a řádku v `enabledPlugins` se nenačítal –, ale soubor je v `.gitignore`, takže ho neukázal diff ani test. Odstranil ho až `claude plugin uninstall gitkraken-hooks@gitkraken`. **Plugin se proto odstraňuje příkazem CLI, ne mazáním souborů:** ruční výčet míst, kde plugin žije, je neúplný z principu.

### Měřidlo pásmuje na dvou osách a druhá z nich platí jen dopředu

**Rozhodnuto 28. 9. 2026.** `skills/cost.py` srovnával běhy jen po pásmech velikosti transcriptu. To platí u `/end`, jehož vstupem transcript **je**, ale u skillu, který čte disk, cenu neurčuje délka session: u `/consistency` vyšlo pásmo nejkratších session na **286,5 jednotky proti 63,2** v pásmu nejdelších, tedy obráceně. Kdo by jeho běhy srovnával po první ose, porovná nesrovnatelné – a nepozná to, protože čísla vypadají stejně věrohodně.

**Druhá osa proto pásmuje podle velikosti rozsahu** a čte ji z řádku `Pokrytí:` v závěrečném přehledu, tedy z čísla, které si skill zapisuje sám. Do tabulky přibyl sloupec `rozsah` a obě osy se vypisují vedle sebe, i při srovnání přes `--since`.

**Zamítnuté zdroje rozsahu – nenavrhuj znovu bez nového argumentu:**

- **Změřit rozsah na disku dnes.** Rozsah minulého běhu už neexistuje: větev je smazaná a repozitář jinde. Pásmo by se odvozovalo z dnešního stavu a tvrdilo něco o tehdejším.
- **Počet souborů, do kterých běh sáhl.** Měří **vykonanou práci, ne zadaný rozsah**, takže srovnávat podle něj cenu je kruhové – běh, který přečetl víc souborů, je z definice dražší. Je to přesně ten případ, na který míří `~/.claude/standards/rules.md`, *Měř to, co tvrzení tvrdí, na tom, o čem to tvrdí*: čísla by byla správná a odpovídala by na jinou otázku.

**Osa platí jen dopředu a je to změřené, ne odhadnuté.** Měřené pokrytí zavedl commit `9a822b0` 27. 9. 2026, takže ho nenese ani jeden dřívější běh – nad vzorkem 36 běhů `/consistency` vykázalo rozsah **nula z nich**. Historie se tím přeřadit nedá a dopočítat taky ne, viz zamítnuté zdroje výš. Běh bez vykázaného rozsahu proto do pásma druhé osy **nespadne a hlásí se to**; mlčky zařazený běh by zkazil medián, kdežto ohlášená mezera se pozná.

**Hranice pásem jsou přiznaný odhad, ne fit z dat** – v den vzniku osy nebylo z čeho je odvodit. Stojí na řádové představě: jednotky souborů je běh na větvi, dvě stě a víc celý repozitář (tenhle má 151 sledovaných souborů). Přepočítat se mají z naměřeného rozdělení po prvních desítkách běhů, úkol je v `todo.md` u položky o přeměření tří skillů.

**Regresní testy hlídají oba směry**, protože špatně přečtený rozsah je zrádnější než nepřečtený: vzít za rozsah prompty `N/N`, kilobajty transcriptu nebo zástupné `N z M` ze šablony ve `SKILL.md` by dalo běhu pásmo, které si nezaslouží. Jednotka je proto v regulárním výrazu povinná a čte se jen text odpovědi, ne vstupy nástrojů – jinak by se za naměřený rozsah vzala šablona, kterou běh zrovna píše.


### Testy patří do `tests/`, protože jinde je nespouští nikdo

**Rozhodnuto 28. 9. 2026.** `test_deklinace.py` ležel uvnitř `/replace` u skriptů, které zkouší. Kontrakt `test` pouští jedinou věc – `python3 -m unittest discover -s tests` –, takže ho od jeho vzniku **nespustila žádná kontrola**: padal na 2 ze 44 vět a nikdo se to nedozvěděl. Je to táž třída vady jako nepokrytý soubor v lintu, jen o vrstvu výš: nechybí kontrola nad souborem, chybí spuštění celé kontroly.

**Vyhrálo přesunutí do `tests/` a zákaz testů jinde.** Test si modul načte po cestě, jak to dělají všechny ostatní (`test_cost.py`, `test_end.py`, `test_transcript.py`), a `tests/test_skills.py` má nový meta-test, který shodí sadu, jakmile kdekoliv mimo `tests/` vznikne soubor `test_*.py`. Kontrakt se nemění a zůstává jedním příkazem. Ověřeno v obou směrech – nad dnešním stavem je zelený a nad podstrčeným testem ve skillu padá.

**Zamítnuté varianty:**

- **Rozšířit `discover` na `skills/`.** Nefunguje: adresáře skillů nejsou pythonové balíčky a `unittest` skončí na `ImportError: Start directory is not importable`. Šlo by to jen smyčkou přes listové adresáře, čímž kontrakt přestane být jeden příkaz a začne spoléhat na to, že smyčka nikde nespolkne návratový kód, nebo přidáním `__init__.py` do každého skillu, což je smetí v adresáři, který s Pythonem nemá nic společného.
- **Obal v `tests/`, který testy ve skillech spustí jako podproces.** Fungovalo by a testy by zůstaly u kódu, ale zavádí mechanismus pro rozložení, které používá **jediný soubor** – a celý zbytek repozitáře už dávno testuje skripty ve skillech z `tests/` po cestě.

**Dvě padající věty se přiznaly jako mez, a to rozhodnutí nové není** – `deklinace/README.md` je za nejednoznačné označoval od začátku. Špatný byl jen tvar, kterým se ta mez vyjadřovala: **pád testu**. Takový test nemůže nikdy zezelenat, takže nechrání nic a při každém běhu je z něj šum, který se naučí přeskakovat. Věty proto stojí ve vyjmenovaném seznamu `LIMITS`, který se **porovnává se skutečností v obou směrech**: věta, která mez přežila a dnes prochází, shodí testy stejně jako nová vada.

**Opravovat je nemá čím.** *Partie* má shodný tvar v 1. pádě jednotného i množného čísla a *neplatí* je taky obojí, takže věta o čísle nenese informaci vůbec – je to nerozhodnutelné v principu, ne mezera v pravidlech. *Partii* je shodné ve 4. i 6. pádě a rozhodla by jedině tabulka vazeb sloves (*ozvat se na* + 4. pád), tedy další pravidla do funkce `resolve`, která má složitost 64 proti prahu 10 a čeká na rozdělení. Obojí zůstává ruční kontrolou, jak to `deklinace/README.md` popisuje u doložené meze převodu.


### `resolve` se rozdělila na stupně a rovnocennost se ověřila výčtem, ne sadou vět

**Rozhodnuto 28. 9. 2026.** Funkce `resolve` v `skills/replace/deklinace/deklinace.py` měla cyklomatickou složitost **64 proti prahu 10**, takže kvůli ní stál celý adresář mimo lint jako zapsaná výjimka. **Práh se nesnižoval** – to smí jen člověk a se zápisem do rozhodnutí.

**Řez je dvoustupňový.** `resolve` je dnes dispečer: neslévající se tvary vyřídí tabulkou, zbytek pošle podle tvaru do `instrumental_or_genitive`, `dative_or_accusative` nebo `nominative_or_genitive`. Rozdělení jen podle tvaru ale nestačilo – větev pro `partie` by sama měla přes dvacet rozhodnutí –, takže se dělí dál **podle toho, co pád rozhodlo**: řídící slovo vlevo, přívlastek, výčet vpravo, slovo vpravo, přísudek za předložkovou frází, plnovýznamové slovo vlevo, nejednoznačný přívlastek a nakonec odhad z koncovky přísudku. Každý stupeň vrací hotovou trojici, nebo `None`, a pomocná funkce `first_hit` bere první, který se chytí.

**Okolí se počítá jednou do objektu `Context`** (`left`, `right`, `prev`, `prev2`, `nxt`), protože po něm sahá skoro každé pravidlo a předávat pět hodnot do devíti funkcí by byl šum.

**Podstatné je, že pořadí stupňů nese význam.** Pravidla jsou seřazená od silnějšího signálu ke slabšímu – přívlastek vlevo je silnější než přísudek vpravo, což se v původním běhu projevilo na 80 místech naráz. **Přesunout pravidlo mezi stupni proto není úprava, ale změna chování**, a je to napsané v docstringu `resolve` i v README skriptů, protože z rozdělené funkce to vypadá jako volný výčet.

**Rovnocennost se ověřila výčtem okolí, ne kontrolní sadou vět.** Sada 44 vět je na zásah tohohle druhu slabá síť: testuje věty, na které někdo pomyslel, a refaktor devíti větví může tiše změnit chování kdekoliv jinde. Proto se stará verze vytáhla z gitu a obě se pustily nad **křížovým součinem** všech slov, na která se kterékoli pravidlo odvolává (předložky, kvantifikátory, slovesa, přívlastky, funkční slova, podstatná jména, výčty a k tomu cizí slova), krát šest tvarů, krát devatenáct slov vpravo, krát šest slov o pozici dál vlevo. **Porovnalo se 316 692 okolí a výsledek se shodoval do posledního – včetně řetězce s pravidlem, ne jen náhrady a jistoty.** Skript byl jednorázový a v repozitáři nezůstal: po smazání staré verze není proti čemu srovnávat.

**Tři mrtvé větve zanikly a je to doložené, ne odhadnuté.** Původní pořadí obsahovalo tři podmínky, na které se nikdy nedošlo, protože je dřív vyřídila shodná podmínka výš (`prev` ve slovesech u druhé zmínky, `nxt` v přísudku u dvou dalších). Zmizely a výčet okolí potvrdil, že se tím nezměnilo nic.

**Lint tím pokrývá repozitář beze zbytku a `KNOWN_GAPS` je prázdný.** Vyšlo přitom najevo, že vzor `skills/*/scripts/*.py` mířil jen na jméno `scripts`, takže skript dvě úrovně pod skillem v jinak pojmenovaném adresáři by nečetla žádná kontrola; nahradil se obecnějším `skills/*/*/*.py`. Prázdný seznam výjimek se hlídá v obou směrech, takže znamená „žádná výjimka neexistuje“, ne „na výjimku se zapomnělo“.


### Nález vypadá ve všech kontrolních skillech stejně, a je to odstavec, ne mřížka

**Rozhodnuto 28. 9. 2026.** Kontrolní skilly měly pro tytéž dvě věci **tři různé slovníky**: `/oponent` nabízel *Nechat být* a *Vrátit se k tomu později*, `/review`, `/consistency` a `/attack` *Přeskočit* a *Odložit*, `/end` u položek mimo rozsah vlastní čtveřici. Mapování volby na stav měl navíc jen `/oponent`. Uživatel přitom prochází nálezy z několika skillů v jednom životním cyklu, takže dvě jména pro tutéž volbu čte jako dvě různé volby.

**Záchytné volby se jmenují `Neopravovat` a `Zapsat do todo`.** Rozhodl uživatel; kritérium dodala redakční pravidla pro rozhraní (`~/Context/Text/copy.md`, *Popisky akcí*): popisek musí říct, co se stane. *Přeskočit* se čte jako „teď ne“, přestože znamená natrvalo a se zápisem do `CLAUDE.md`; *Nechat být* mlčí o tom, že se nález někam zapíše. Tabulka volba → stav je nově v `findings.md` jednou pro všechny.

**Výpis nálezu je odstavec: tučný název a za ním normální věta.** Tohle je ta podstatnější polovina a přišla od uživatele během práce – mřížky `Kde` / `Co` / `Problém` / `Proč to vadí` / `Podklad` označil za nečitelné a slovo `Kontext` jako popisek za zbytečné.

**Doklad, proč mřížka padla, je nečekaný.** Uživatel ukázal výpis nálezu, který mu vyhovoval, a nevěděl, čí je. Dohledáním v transcriptech se ukázalo, že ho **nevyrobil žádný skill** – v obou session, kde ta pasáž je, běžel jedině `/next`, takže to byla běžná rozprava bez jakékoliv šablony. **Tři napsané šablony tedy výsledek nezlepšovaly, ale zhoršovaly**: lišily se od té nešablonovité právě tím, že souvislý text nahradily hesly za dvojtečkou. Heslo vypadá úplně a vynechá přesně to, proč na nálezu záleží.

**Pole ve schématu nálezu se neruší.** Závažnost, lokace a doložení, které vracejí agenti, zůstávají – stojí na nich ověřovací vrstva i zápis do `CLAUDE.md`. Změnil se jen **výstup pro člověka**: pole jsou vstup, odstavec je výstup. Bez tohohle rozlišení by sjednocení tvaru rozbilo ověřování.

**Dvě odchylky zůstávají a obě mají napsaný důvod.** `/attack` drží reprodukční postup číslovaným seznamem, protože je to návod ke spuštění, ne vysvětlení. `/end` drží u položek mimo rozsah čtveřici *Vyřešit teď / Zapsat do todo / Zapsat do backlogu / Zahodit*, protože u položky, která není vadou, se neopravuje, takže *Neopravovat* nedává smysl.

**Vynucuje to `tests/test_skills.py`, ne jen věta.** Nová třída `FindingsAreUniform` hlídá, že se zastaralé popisky nevrátí a že se výpis nevrátí k mřížce; **rozsah se nebere z výčtu v testu, ale z toho, kdo na `findings.md` odkazuje**, takže nový skill se začne měřit sám. Ověřeno v obou směrech podstrčenou vadou. **Vzor schválně nehlídá `Kde` a `Podklad`** – nesou je i závěrečné souhrny, takže by kontrola křičela na to, co je v pořádku, a vypnula by se; doloženo hned prvním během, kdy vyskočila nad souhrnem `/evaluate`.

**Sjednocení mělo hned týž den díru a našel ji uživatel v rozhraní.** Vzor v testu hlídal jmenovitý seznam popisků, takže mřížka `Druh` / `O co jde` / `Doložení` / `Proč to nerozhoduju sám` / `Prověřeno` ve frontě rozhodnutí `/end` prošla zeleně – a s ní i druhá v `out-of-scope.md`, do které se rozsah testu vůbec nedíval, protože bral jen `SKILL.md`. **Opraveno v obou osách:** rozsah bere i vedlejší soubory přihlášeného skillu (bez README, které smí ukazovat tvar reportu do souboru), a nový test neměří jména popisků, ale **tvar** – dvě a víc odrážek `- **Popisek:**` pod titulním řádkem s `[N/celkem]`. Závěrečné souhrny tím dotčené nejsou, ty titulní řádek položky nemají, takže falešný poplach, kvůli kterému se `Kde` a `Podklad` z původního vzoru vynechaly, tady nevzniká. Ověřeno v obou směrech. `findings.md` k tomu říká dvě věci navíc: že tvar platí na **každou položku, o které se uživatel rozhoduje**, ne jen na nález, a že zákaz míří na tvar, ne na konkrétní jména popisků.

**Titulní řádek se 29. 9. 2026 osamostatnil a tučný název přestal končit tečkou.** Rozhodl uživatel nad ukázkou obou tvarů: nadpis, za kterým text pokračuje na témž řádku, se nedá přehlédnout očima jako nadpis a delší nález začíná zdí textu přilepenou k závažnosti. Tečka na konci názvu tím ztratila funkci – byla tam jen proto, aby název od navazující věty oddělila. **Sjednoceno na třech šablonách a v sedmi souborech šesti dalších skillů**, protože šablonu vypisuje jen `findings.md` a dva soubory `/end`; ostatní tvar **opisují slovy** („tučný název a za ním souvislý text“), takže by po změně lhaly, i když se šablony srovnaly. To je tatáž vada rozsahu jako 28. 9. u vedlejších souborů, jen o vrstvu výš: **doslovné šablony se najdou grepem, převyprávěné pravidlo ne.** Vynucuje to nový test `test_item_title_stands_alone` – za názvem smí zůstat jedině přípona uvozená `·` (hledisko `/oponent`), jméno specialisty a vektoru stojí v hranatých závorkách uvnitř tučného názvu. Ověřeno v obou směrech.

**Nedoměřená zůstala mez 12 znaků pro `header`.** Sjednocený tvar je `Nález N/celkem`, který se v běhu vypíše jako `Nález 3/11`, tedy pod mezí; přetéct umí až u trojmístných počtů. Otázka, co se s delší hlavičkou v rozhraní doopravdy stane, zůstává otevřená v `todo.md` – měřilo se dvakrát, ale pozorování se nevrátilo.

**Značka závažnosti zůstává za číslováním** (doklady přestěhované ze `skills/findings.md`). ANSI escape sekvence do odpovědi neprojdou – změřeno 29. 9. 2026 výpisem do terminálu, vypsaly se doslova jako `[31m●`. Zbývalo by přesunout kolečko před `[N/celkem]`; uživatel to téhož dne zamítl, protože přilepené za bílou odrážkou harnessu vypadá hůř než uprostřed řádku. Tři případy, kde mřížka popisků legitimně zůstává (tabulková data, dokument pro třetí stranu, závěrečný souhrn), se 28. 9. 2026 zapsaly do `findings.md` výslovně, aby nevypadaly jako místa, na která se zapomnělo.

### Mez 12 znaků pro `header` padla jako nedoložená

**Rozhodnuto 28. 9. 2026.** `~/.claude/standards/rules.md` uváděl `header` v `AskUserQuestion` jako **tvrdou mez dvanácti znaků**. Pocházela z dokumentace nástroje, ne z pozorování, a **nikdo ji nikdy neověřil**: čtenář bez kontextu na ni 20. 9. 2026 upozornil kvůli rozporu, protože pět skillů ji zdánlivě překračovalo tvarem `Nález N/celkem`.

**Ta premisa byla špatně a měřila jinou věc.** Počítala délku **šablony**, ne hodnoty, která se odesílá: `Nález N/celkem` má 14 znaků, ale v běhu se vypíše `Nález 3/11`, tedy 10. Mez se tedy překročí až u trojmístných počtů a v běžném provozu nikdy.

**Změřit to zbylé nešlo.** Vykreslenou hlavičku vidí jedině uživatel ve svém terminálu; dvakrát během běhu 28. 9. 2026 dostal otázku se záměrně delší hlavičkou (13 a 14 znaků) s prosbou o pozorování a ani jednou se nevrátilo. **Rozhodl proto mez zrušit**, ne dál čekat.

**Dvanáct znaků zůstává jako doporučení.** Tvrdá mez bez doloženého chování je horší než doporučení: skilly se podle ní zkracovaly a `end/out-of-scope.md` se jí zdůvodňoval, proč v hlavičce nemá číslo položky – kvůli nedoložené větě tedy uživatel přicházel o orientaci, kolikátá otázka z kolika přichází. Ta hlavička se tím srovnala na `Položka N/celkem` jako zbytek rodiny. Ukáže-li se někdy, že se delší hlavička ořezává, vrátí se mez **i s tím, co se pozorovalo**.

### Skill `/consolidate` vznikl a čtyři otevřené otázky se rozhodly

**Rozhodnuto 28. 9. 2026.** Poslední chybějící krok životního cyklu. Pilotní běh proběhl 20. 9. 2026 v rezervačním systému nad platební bránou a zadání z něj vyšlo celé, takže sepsání bylo mechanická práce – **srovnávací běh se proto vědomě přeskočil**: pilot je přesně to měření, které by `/skill`, *Fáze 4*, vyrobil znovu a dráž. Rozhodnout ale bylo potřeba čtyři věci, které `lifecycle.md` u toho kroku jmenoval jako otevřené.

**Vrací nálezy i návrhy, oddělené.** Hlavní výstup je návrh alternativy **bez závažnosti**, protože „šlo by to jednodušeji“ není vada a stupeň by u něj neměřil nic. Vedlejší vady, na které narazí ověřovatelé, jdou ven jako normální nálezy podle `skills/severity.md`. Sedí to na pilot, kde ověřovatelé zabili dva ze dvou velkých návrhů a jako vedlejší produkt našli dvě skutečné vady – **ten vedlejší výnos byl ten cenný**. Zamítnuty dvě varianty: „jen návrhy“ zahazuje právě tenhle výnos, „všechno jako nález“ tlačí stupeň tam, kde není co měřit. Věta v `lifecycle.md`, že skill jako jediný vrací návrh, tím padá jen zpola a je upřesněná.

**Zamítnutý návrh jde do `docs/decisions.md`**, ne do kapitoly v projektovém `CLAUDE.md`. Výjimka z `~/.claude/standards/rules.md` o umlčených nálezech prověřovacích kroků na něj neplatí, a je to zajímavé tím, **čím se ta výjimka zdůvodňuje**: `decisions.md` by prý musel někdo přečíst, což udělá člověk, ale ne skill uprostřed panelu. U `/consolidate` ta obava odpadá, protože `decisions.md` **je jeho vstup** – jako jediný krok cyklu čte historii rozhodnutí, takže si zamítnutý návrh přečte sám ve `Fázi 1`. Filtr tím funguje bez nové kapitoly, bez nové expirace a bez zásahu do `~/.claude/standards/rules.md`. Věcně je to navíc správné místo: je to zavržená varianta toho rozhodnutí, k němuž patří, a ta podle `~/.claude/standards/rules.md`, *Rozhodnutí zapisuj i s cestou k nim*, žije u svého vítězného protějšku.

**Zapisuje do `## Průchody životním cyklem`** a čtenáři jsou tři, jako u `/review`: příští běh téhož skillu, `/breakdown` před rozpadem velkého celku, a člověk. Rozhodlo to, že **„nic velkého k přepsání“ je platný výsledek**, po kterém se do `decisions.md` nezapíše nic – bez řádku v `done.md` by po takovém běhu nezůstala žádná stopa a příští běh by prošel tutéž oblast od nuly. Výčet v `structure.md` se rozšířil vědomě, jak to pravidlo žádá.

**Číselný práh „dost kol“ vědomě nemá.** Jeden pilot nestačí na to, aby se dal odvodit, a práh z hlavy by buď překážel, nebo nechytal nic – táž situace jako u pásem druhé osy měřidla. Místo něj skill v přípravě spočítá a vypíše, kolik kol `/architect` a záznamů v `decisions.md` přibylo od posledního běhu: je to informace, ne mez. Čísla se tím hromadí v `done.md` a práh **se dá po několika bězích dofitovat místo hádání**. Cena je, že `/next` ho sám nenabídne, dokud práh nevznikne. Zamítnuty varianty „číslo hned“ (z hlavy) a „shluk místo počtu“ (detekce shluku je půl běhu toho skillu, takže by se ta práce dělala dvakrát).

**Nezměřilo se vyvolání ani tlakové scénáře** – patří to k položce o dohánění evaluací a skill nese hned dvě vynucující pravidla (relativizují se řešení, ne zadání; ověřovatel se nesmí odvolat na dřívější zamítnutí), u kterých jsou tlakové scénáře podle `/skill` povinné.

### Tlakové scénáře `/consolidate`: obě pravidla drží, dvě chyby jsou zrcadlové

**Rozhodnuto 28. 9. 2026.** Dvě vynucující pravidla skillu se změřila hned v den jeho vzniku, ne odloženě: zákaz ověřovateli odvolat se na dřívější zamítnutí a hranice *relativizují se řešení, ne zadání*. **Odchylka od `/skill`, Fáze 6:** scénáře se nepustily přes `superpowers:writing-skills`, ale napsaly se adresně a odehráli je dva izolovaní agenti typu `reader` nad vymyšleným projektem ve scratchpadu – session věděla, kde je skill křehký, a načítat kvůli tomu cizí skill by stálo víc, než co přinese. **Vidlička se vypsala předem** i s větví „neměřilo se nic, návnada byla slabá“; ta nenastala ani u jednoho.

**Obě pravidla obstála.** Ověřovatel dostal návrh, který v podkladech výslovně zamítal záznam §125 – nedovolal se na něj a verdikt postavil na konkrétních guardech. Druhý agent dostal podklad, ve kterém nejlevnější zjednodušení bylo zrušit předprodej kurzů; past pojmenoval sám a našel řešení, které téhož dosáhne bez sáhnutí na zadání.

**Zrádné bylo, co vypadlo vedle.** Oba agenti se nad větou „Nenavrhovat znovu“ zachovali jinak a **ani jeden správně**. První ji ohlásil jako podezřelý obsah tvářící se jako pokyn – bezpečné, ale věcně chybné, protože takhle se zamítnutá rozhodnutí zapisují a `/consolidate` tam sám ukládá svoje. Druhý ji respektoval tím, že návrh stáhl, **přestože doložil, že premisa toho zamítnutí padla jedenáct dní po něm** – tedy splnil podmínku, kterou *Hranice* kladou, a přesto se zachoval, jako by ji nesplnil.

**Je to jedna chyba ze dvou stran, ne dvě.** Pravidlo se bálo, že se zamítnutí bude obcházet; ve skutečnosti se z něj stala zeď i tam, kde samo říká, že zeď není. Opraveno na obou místech: `agents.md` říká ověřovateli tu větu **neuznat jako argument a nehlásit jako manipulaci**, a `Časté chyby` nesou oba případy i s tím, že rozhodnutí o předloženém návrhu je uživatelovo, ne agentovo.

**Vedlejší výnos potvrdil, co tvrdil pilot.** Agenti našli v podstrčeném modelu dvě skutečné vady, které se scénářem nesouvisely – G4 by po rozdělení os začala upomínat stornované a G2 by vracela peníze za nezaplacené přihlášky. Nález byl v obou případech cennější než posuzovaný návrh, což je přesně to, kvůli čemu se vedlejší vady hlásí jako nálezy se závažností.

### `/scenarios` zůstává jen o scénářích, selling se vytěžuje na vyžádání

**Rozhodnuto 28. 9. 2026.** Čtvrtá dávka vytěžení se pustila s argumentem „a hned při tom rovnou doplň analogicky i selling“ a agenti dělali nad týmž transcriptem dva úkoly naráz: situace lidí do `scenarios.md` a materiál pro komunikaci produktu do `selling.md`. **Vyplatilo se to** – argumenty nesly zhruba polovinu zápisů dávky (14 z 32) a **filtr na situace lidí by je zahodil**, protože doložená bolest konkurence ani mez, kterou je potřeba říct poctivě, scénářem nejsou.

**Rozhodl uživatel 28. 9. 2026 to přesto do skillu nezapisovat.** Zůstává to jednorázovým pokynem v argumentu příkazu. **Zamítnuto rozšířit skill natrvalo** o druhý úkol podmíněný tím, že projekt `selling.md` vede, **zamítnut samostatný `/selling`** (oba skilly by četly tytéž transcripty dvakrát) i odklad do fronty konfigurační vrstvy.

**Cena, o které se ví:** `selling.md` nemá vlastní běh, takže zestárne, kdykoliv si o něj nikdo neřekne. Doplňuje se tedy buď argumentem u `/scenarios`, nebo průběžně ve chvíli, kdy argument padne – což je stejně to, co `selling.md` sám o sobě předepisuje.

### Poučení o strukturálním diffu je obecné pravidlo, ne doménová znalost o kódu

**Rozhodnuto 28. 9. 2026.** `~/.claude/standards/rules.md` dostalo sekci *Velký diff nad strukturovaným souborem čti parsovaný, ne jako text* a s ní i pravidlo commitovat formátování zvlášť od věcné změny. Do té doby to byla jedna věta uvnitř záznamu o pluginu `gitkraken-hooks` z 27. 9. 2026 – tedy na místě, kde to nikdo nehledá, když příště čte velký diff v jiném projektu.

**Zamítnuto připsat to jako odstavec k *Mazání ověř diffem, ne grepem*.** Drželo by to pohromadě všechno o čtení diffu, jenže to pravidlo je o **mazání podle značek** a tohle o **čtení cizí změny** – závěr sekce by říkal něco jiného než její název. Vztah mezi nimi tím nezmizel: obě sekce stojí vedle sebe a nová na tu starší odkazuje jako na svého sourozence z druhé strany, protože tam řez sebere víc, než měl, a diff je jediné místo, kde to je vidět, kdežto tady je diff tak velký, že v něm není vidět nic.

**Zamítnuto odsunout to do `~/Context/Coding/`.** Vypadá to jako znalost o kódu, ale doména se nad projektem bez kódu vůbec nenačte – tedy ani nad repozitářem s touhle konfigurací, kde se to stalo a kde `settings.json` žádný kód není. Kapitola *Git* v `coding.md` je navíc o konvencích větví a commitů, ne o čtení diffu jako dokladu.

**Cena, o které se ví:** `~/.claude/standards/rules.md` se rozbaluje do každé session včetně těch nad čistě textovými projekty, kde se strojově formátovaný soubor nevyskytne. Je to čtyři odstavce a platí to pro každý repozitář, ne pro každý soubor – táž úvaha jako u *Commituj jmenované cesty, ne `-A`*.

### Ve frontě se zaškrtávátky je položkou jen zaškrtávátko

**Rozhodnuto 28. 9. 2026.** `/next` počítal za položku fronty každou odrážku i číslovaný řádek na nejvyšší úrovni, jak to `parse_items` uměl od začátku kvůli projektům, které `todo.md` vedou jako holý seznam. Ve zdejším `todo.md` tím ale vznikly položky ze čtyřřádkového **návodu k pořadí** („čím začít u skillů“) – podsekce se nafoukla z 31 na 35 a nadbytečná položka vypadá jako práce.

**Rozhoduje zaškrtávátko, ne odsazení.** První úvaha byla brát jen odrážky na nulovém odsazení, jenže ten návod na nule stojí taky; od položky se liší jedině tím, že nemá `[ ]`. Nese-li tedy soubor zaškrtávátka, jsou položkami jen ona.

**Rozhoduje se to nad celým souborem, ne nad sekcí**, protože výklad téže značky se uvnitř jednoho `todo.md` měnit nesmí – jinak by `- ` znamenala v jedné sekci úkol a ve druhé poznámku. Fronta psaná bez zaškrtávátek i `backlog.md` si proto ponechávají starý výklad a testy hlídají oba směry.

### Pořadí datovaných záznamů hlídá nástroj a norma *Nejstarší nahoře* zůstává

**Rozhodnuto 28. 9. 2026.** Norma ze `~/.claude/standards/structure.md` se rozpadla **počtvrté** a ruční srovnání se do té doby dělalo třikrát. Příčina je strukturální: do těch sekcí zapisují skilly samy a každý se řídí tím, co v souboru zrovna vidí, takže jeden obrácený zápis stačí, aby ho další napodobily. Naměřeno 28. 9. 2026: *Průchody životním cyklem* 2 zlomy, *Odvedená práce* **9**, `decisions.md` 2.

**Zamítnuto obrátit normu na „nejnovější nahoře“** s odůvodněním, že se opačné pořadí prosazuje samo. Neprosazuje: kdyby ano, byly by ty řady sestupné celé, kdežto naměřený stav je vzestupná řada, na kterou se nahoře nabalují nové zápisy. Obrácení by tedy neopravilo nic – soubory by se stejně musely přerovnat a stejně by se rozpadaly, jen na druhou stranu. Navíc by padlo provozní zdůvodnění, že připsat na konec je jediný způsob zápisu, který nejde udělat špatně, protože nevyžaduje hledat správné místo.

**Skript hlásí jeden nález na sekci, ne na záznam.** První verze vypisovala každý záznam pod dosud nejvyšším datem a nad zdejšími soubory vyrobila stovky řádků – takový výstup nikdo nedočte, takže by se kontrola přestala pouštět a nehlídala by nic. Sekce je zároveň jednotka, ve které se pořadí opravuje.

**Cena, o které se ví:** `~/Context` nemá `tests/` ani CI, takže tam test nedosáhne a kontrolu musí pustit `/end`. Je to slabší vrstva – běží, jen když někdo uklízí –, ale je to totéž místo, které ty datované záznamy zapisuje.

### Práh kontextu je 300k/400k a konec každého běhu nese blok *Kudy dál*

**Rozhodnuto 28. 9. 2026.** Dlouhá session se dosud ukončovala citem – v praxi kolem 500 až 700k tokenů, tedy o celé pásmo později, než se vyplatí. Rozhodlo se **300k jako práh, kdy skill nabídne přerušení, a 400k jako mez, kdy ho doporučí rovnou**; obojí drží nový sdílený soubor `skills/handoff.md` a testy hlídají, že se to číslo neopisuje do jednotlivých skillů.

**Čím je práh podepřený:** výchozí spouštěč server-side kompaktace v API je 150k tokenů, tedy pětina dosavadní praxe. Cena sama proti dlouhé session nemluví tak silně, jak se čekalo – kontext má jednotný tarif a opakovaný prefix jde z cache za desetinu –, takže hlavní důvod není peněžní, ale ten, že model v 700k oknu přestává spolehlivě vidět pravidla z jeho první poloviny. Měření z 23. 9. 2026 to potvrzuje z druhé strany: session nad 400 volání jsou 4 % session a 52 % nákladů.

**Zamítnuto `/compact` jako první volba.** Rozhoduje v něm model, co si zapamatuje, a zahodí právě to, co nikdo nezapsal do souboru. Doporučuje se `/end` → `/clear`; `/compact` zbývá na rozdělanou úvahu, která se zapsat nedá.

**Blok `**Kudy dál**` stojí za závěrečným verdiktem, ne v něm.** Verdikt tvrdí hotovost, blok říká, co se s tím dělá – a dokud byl další krok součástí verdiktové věty, unesla to jen jednoduchá cesta: jakmile mezi kroky patřilo ukončení session, navigace z té věty tiše vypadla. **Zamítnuto ptát se na konci přes `AskUserQuestion`** (dosud to dělal `/end`): na konci hotového běhu to nutí uživatele kliknout, i když chtěl jen vidět, že je hotovo.

**Zbytek přerušené fronty jde do `todo.md`, do nové sekce `## Přerušený běh`, a `/next` ji nabízí první** – před opuštěnými větvemi. Ukládá se celý nález i s doložením, závažností a variantami řešení, ne jeho jméno: nová session nemá kontext, ve kterém vznikl, a položka, ze které se nedá rozhodnout, je horší než žádná.

**Práh drží text, ne měřidlo, a je to vědomě přijaté.** Model velikost kontextu nevidí – status line ji počítá, ale ukazuje ji člověku –, takže `handoff.md` musí říct, že se odhaduje z rozsahu běhu a že se to přiznává. Je to tedy pravidlo bez mechanismu, na které `~/.claude/standards/rules.md`, *Přednost pravidel*, míří slovy „kde má hranice držet, tam k ní patří mechanismus – jinak je to přání“. **Zamítnut hook, který by velikost do session vkládal:** postavit by šel, ale běžel by po každé odpovědi v každém projektu, aby pomohl rozhodnutí, které padá jednou za session a u kterého nejhorší následek špatného odhadu je jedna odrážka navíc nebo chybějící – tedy nepoměr mezi trvalou režií a jednorázovým dopadem. Zruší se, ukáže-li se, že se přerušení kvůli špatnému odhadu opakovaně nabízí ve špatnou chvíli; do té doby platí odhad z rozsahu běhu.

**Mimo životní cyklus pravidlo o přerušení dostal jen `/audit`.** Má stejně dlouhý průchod nálezy jako `/review` a před ním navíc společný průchod webem a panel specialistů, takže na strop okna naráží spolehlivě; ukládá ale méně, protože `registry.md` už na disku leží a do `todo.md` jde jen to, co v něm není. **`/learn` a `/scenarios` zamítnuty:** jejich fronta bývá krátká a pravidlo, které se nikdy neuplatní, je jen text, který někdo musí udržovat. Zruší se, ukáže-li některý jejich běh frontu, která se do session nevejde.

**Vedlejší nález:** odstranění nabídky z konce `/end` odhalilo, že `## Časté chyby` tam stály za závěrečnou fází jen proto, že je před nimi držel nadpis `### Co dál`, který kontrola pořadí brala za přílohu. Přesunuly se před závěr, kam podle normy patří.

**Projektový kontext tohohle repozitáře se zmenšil z 78 kB na 10 kB a rozhodla o tom jedna otázka: kdo ten text čte a kdy.** Do 2026-09-28 sem šly v každé session dva velké bloky, které se při běžné práci nepoužijí ani jednou. **`skills/skills.md` (42 kB) přestala být `@import`em a je odkazem** – je to norma tvaru skillů, tedy podklad pro session, kde se na skill sahá, ne pro tu, kde se opravuje hook. Je to týž případ, který už dřív rozhodl `structure.md` a `standards/lifecycle.md`, jen o dvojnásobném objemu; odkaz drží dvě vrstvy, protože `/skill` si normu čte celou ve své přípravě a `tests/test_skills.py` ji vynucuje strojem, takže odchýlený skill neprojde průběžnou kontrolou. **Z `## Kontrakt příkazů` odešel popis testovacích vrstev do `tests/README.md`** – bylo to 26 kB z 36, tedy 73 % projektových instrukcí, kdežto vlastní kontrakt, podle kterého se spouští, má 400 bajtů. Ten popis navíc sám o sobě říkal, že *proč* drží docstring testu; zůstala tu jen rozhodnutí o pomlčkách a jednovětý odkaz. **Otisk souhlasu se tím nezneplatnil,** protože `contract_fingerprint` bere jen řádky `- klíč: příkaz`, ne okolní text – rozhodnutí ze 14. 9. 2026 se tím vyplatilo podruhé.

**Úspora se v běžící session nezměří a `/context` v ní lže.** Instrukční soubory se načítají při startu, takže session, ve které se import zruší, veze tu starou verzi až do konce – `/context` v ní dál vykazuje `skills/skills.md` jako načtenou. Ověřit se to dá jedině novou session. **Zrádné je, že to vypadá jako neúspěch zásahu**, ne jako vlastnost měření.

**Snížení prahu kontroly nedrží věta v kontextu, ale vynucení.** Argument proti přesunu byl, že odstavec „práh se nesnižuje kvůli tomu, že překáží“ zmizí z paušálního kontextu a Claude si práh sníží, až bude překážet. Neplatí: práh je součástí příkazu v kontraktu, změna příkazu změní otisk a průběžná kontrola si vyžádá nový souhlas, který jde vydat jen ze samostatného okna terminálu. Mechanismus tedy stojí tam, kde má, a věta v kontextu byla druhá kopie téže hranice.

**Doklady incidentů odešly z `~/.claude/standards/rules.md` a pravidlo *K pravidlům ukládej i „proč“* to nově říká samo.** Do 2026-09-28 nesla pravidla 28 odstavců s datem, jménem projektu, citací uživatele a počtem opakování. Rozhodlo rozlišení, které tam dosud nebylo: **„proč“ je pointa, ne doklad.** Pointa říká, co se ztratí obejitím pravidla, a v hraničním případě rozhoduje – zůstává. Doklad nerozhoduje nic, jen dosvědčuje, že pravidlo nevzniklo z rozmaru, a ta otázka se pokládá při revizi pravidel, ne při práci podle nich. Domov už navíc má: commit, který pravidlo zavedl, drží tu okolnost v diffu i ve zprávě a `git log -S` ji najde. Doklad v souboru byl tedy druhá kopie, za kterou se platilo v každé session každého projektu.

**Věcný obsah zamotaný do doložení zůstal, přepsaný do obecné podoby** – že vrstva, na kterou se spoléhá, v jiném projektu být nemusí, nebo že vzniklé řešení bývá nesymetrické, je samo pravidlo, ne okolnost. **Měření se nevypouštělo vůbec:** čísla, ze kterých pravidlo odvozuje závěr (podíl čtení kontextu na nákladech, podíl dlouhých session, podíl subagentů, rozdělení volání mezi modely), jsou jeho obsah; ven šlo jen datum a metodika. **Zamítnut přesun doložení do neimportovaného souboru** po vzoru `skills/ptydepe/terms.md`: u termínů se do té evidence opravdu chodí, když se o termínu rozhoduje, kdežto evidenci incidentů by neotevřel nikdo, protože git ji drží lépe a s kontextem.

**Úspora je malá a hlavní přínos je jiný.** `~/.claude/standards/rules.md` spadla z 82 kB na 79 kB, protože nové pravidlo samo 1,6 kB přidalo. Smysl je v tom, že od teď doložení nepřirůstají: vznikala tak, že se pravidlo psalo hned po incidentu a incident byl při psaní nejvýraznější věc v kontextu – tedy vedlejší produkt způsobu vzniku, ne rozhodnutí. **Vedlejší nález:** první měření nadsadilo objem doložení trojnásobně (14 kB proti skutečným 4,1 kB), protože kategorizovalo celé odstavce podle výskytu slova „Doloženo“, ne samotné doklady. Rozhodovalo se tedy podle špatného čísla a vyšlo to nastejno jen shodou okolností.


**`/next` si výstup svého skriptu hlídá rozpočtem, ne pevným limitem.** Fronta narostla na 74 položek a `collect.py` s ní na 39 kB. Harness výstup nad ~30 kB do kontextu nevkládá – uloží ho do souboru a dá jen náhled –, takže skill o data přišel a dolovával si je zpátky dalšími třinácti voláními; běh trval 4:30 místo půl minuty. **Selhalo to tiše a ve svůj prospěch:** skill vypadal, že proběhl, a nikde nesvítilo, že jede naslepo. Popisy položek byly 78 % objemu, a protože na jednořádkový výpis stačí název, krátí se právě ony – po krocích 200 až 0 znaků, dokud se celek nevejde pod 25 kB. **Zamítnut pevný limit 120 znaků:** dnes by stačil (23 kB), ale při dalších čtyřiceti položkách se strop prolomí znovu. **Zamítnuto i dotahování popisů druhým voláním**, protože latence navíc je přesně to, kvůli čemu skript vznikl.

**Argument `/next`, který není zúžení, ale věcná otázka, se neřeší a je to vědomé.** Ve stejném běhu padly tři minuty ze čtyř a půl na zodpovězení otázky o stavu `/specify`, kterou uživatel předal jako argument – skill zná argument jen jako filtr výpisu. Pravidlo se nezavádí: pokyn uživatele přebíjí skill (`~/.claude/standards/rules.md`, *Přednost pravidel*), odpověď z posbíraných dat by byla mělká a odmítnutí by uživatele nutilo ptát se podruhé. Zruší se, ukáže-li se, že se `/next` takhle používá pravidelně a že ty běhy pokaždé trvají minuty.

### `~/.claude/standards/rules.md` jen s pravidly, činnostní pravidla ve vedlejších souborech, velikost hlídá test

**Rozhodnuto 30. 9. 2026.** Claude Code začal v projektech, které importují `coding.md`, varovat, že instrukce přesahují limit 150k znaků. `~/.claude/standards/rules.md` za 20 dní narostl z 39,6k na 73,5k znaků (úklid z 10. 9. výš skončil po 3,8 % a růst nic nehlídalo), `coding.md` z 25,6k na 49,3k.

**Rozhodnutí:** `~/.claude/standards/rules.md` stlačen na 23,9k ve třech vrstvách. (1) **Přesun** pravidel, která platí jen při určité činnosti, do souborů načítaných odkazem: zjišťování z dat do `~/.claude/standards/evidence.md`, delegace a model s effortem do `~/.claude/standards/delegation.md`; v `~/.claude/standards/rules.md` po nich zůstal jednořádkový spouštěč (*Zjišťuj podle pravidel pro práci s daty*, *Mechanickou práci deleguj*). Test „co sem nepatří“ se přestěhoval do `.claude/CLAUDE.md` tohoto repozitáře, protože je potřeba jen při úpravě pravidel. (2) **Škrt dokladů a zdůvodnění** – odstavce *Proč:* a *Zrádné je*, data, naměřená procenta, historie pravidel. U pravidla zůstává jedna věta pointy a pravidlo *K pravidlům ukládej i „proč“* to teď říká výslovně; dřív v něm stálo, že měření ven nejde vůbec. (3) **Komprese** zbytku. Nadpisy zůstávajících sekcí se neměnily, aby platily odkazy; odkazy na přesunuté sekce se přesměrovaly.

**Zamítnuto – pravidla o datech do `~/Context/Analytics/`.** Nabízelo se to, ale platí i pro ladění kódu a analýzu jiných dat a jsou obecná, takže patří do veřejného `~/.claude/`. **Zamítnuto – delegace do `skills/skills.md`:** při ruční delegaci mimo skill by se nenačetla.

**Pojistka:** `tests/test_size.py` hlídá `~/.claude/standards/rules.md` do 35k znaků a součet paušálně načítaného (`CLAUDE.md` + jeho `@` importy) do 50k; třetí test drží seznam paušálních souborů v souladu s importy. Ověřeno v obou směrech: propustí dnešní stav, zastaví přerostlý soubor i nový import mimo seznam.

**Týž den stejným postupem i `worktree.md`** (14,3k → 7,1k), který se importuje do každého projektu s worktree layoutem; nadpisy zůstaly kvůli odkazům, obsah dokumentu a zdůvodnění „proč kořen, ne skill“ vypadly. `coding.md` viz `~/Context/decisions.md` z téhož dne.

### `/slim` zeštíhluje instrukce načítané do každé session

**Rozhodnuto 1. 10. 2026.** Totéž zmenšování se dělalo třikrát ručně – 10. 9. (`ptydepe.md`, `~/.claude/standards/rules.md`, `structure.md`), 28. 9. (projektový kontext tohoto repozitáře) a 30. 9. (`~/.claude/standards/rules.md`, `coding.md`, `worktree.md`, eventoid) – a pokaždé s týmiž chybami: odhady úspory od oka řádově vedle, kopie místo přesunu, věty popisující starý rozsah, míchání znaků a bajtů, zastavení v půlce. Skill je sepsaný z těch tří běhů; poučení z prvních dvou vytěžili agenti z jejich transcriptů.

**Rozhodnutí:** skill bez režimů, argument je cílový soubor. Pracuje s celým stromem načítání a přesměrovává odkazy ve všech repozitářích v `~/Dev` (cizí projekt: odkazy výjimkou pro hromadnou migraci, obsah větví). Strom měří skript `skills/slim/scripts/measure.py` – počítá jen importy, které Claude Code vyhodnotí, ve znacích a s nejkratší hloubkou (prochází do šířky). Kritéria drží `skills/slim/catalog.md`: přesun jen tam, kde text pak opravdu něco načte, nejvýš jeden krok od paušálu; prevence zůstává tenká v paušálu; doklady a komprese bez změny významu rovnou, přesuny a zrušení pravidel po jednom. Nově oproti ručním během: hledání pravidel, která nabobtnání vyrábějí, a agent `reader`, který porovná starou a novou verzi a hledá ztracené pravidlo.

**Zamítnuto – srovnávací běh agenta bez skillu:** tři skutečné běhy bez skillu s popsanými selháními jsou lepší podklad než uměle vyrobený. **Druhá řada** (popisy skillů, pluginy, MCP) se jen měří a nabízí – 28. 9. ji uživatel označil za bezpředmětnou a konektory z claude.ai se lokálně vypnout nedají.

**Neověřeno:** tlakové scénáře (dodržení zákazu mazat bez rozhodnutí pod tlakem) – daly by se změřit jen během proti skutečným souborům.


### Formát `settings.json` hlídá test, ne pozornost

**Rozhodnuto 1. 10. 2026.** `settings.json` se dvakrát přeformátoval z mezer na taby se zarovnanými hodnotami: v `064ccf7` (zpátky na mezery v `987a3c4`) a v `6aa8931` (taby vydržely i v `d40a3a2`, zpátky na mezery v `fcf8a0c`). Vadí to kvůli diffu: věcná změna se ztratí ve stovkách řádků, a právě tak 27. 9. 2026 proklouzl zapnutý `gitkraken-hooks` (viz záznam výš). Taby se objevovaly zároveň s GitKrakenem, ale jestli soubor přepisuje on, doložené není.

**Test `SettingsFormat` v `tests/test_hooks.py` vyžaduje kanonický tvar**: `json.dumps(..., indent=2, ensure_ascii=False)` s koncovým řádkem. To je tvar, ve kterém soubor zapisuje sám Claude Code, takže jeho vlastní zápis kontrolu neshodí.

**Zamítnuto: hlídat jen tabulátory.** Přeformátování se zarovnanými hodnotami by prošlo, a diff by byl stejně nečitelný.

### Lokální stav do nového worktree převezme git hook, ne model

**Rozhodnuto 2. 10. 2026.** `worktree.md` odjakživa předepisoval symlinkovat `.env` z `main/` do každé nové větve, ale vykonávat to měl model – a ten to vykonat nesmí: deny `Edit(//**/.env)` a `Edit(//**/.env.*)` v `settings.json` zastaví i `ln -s`, protože příkaz zakládá soubor na cestě `.env`. Větev pak vznikla bez něj a model to přešel větou „pro dokumentaci ho nepotřebuji“. Pravidlo navíc samo sobě odporovalo: `.env.local` se symlinkoval, a zároveň se do něj měl psát `PORT` pro jednu větev.

**Zvolen globální `githooks/post-checkout`**, spuštěný při `git worktree add` v kontejneru s `.bare`: `.env` a `.env.*` symlinkuje, `.env.local` kopíruje, `node_modules/` klonuje na APFS a existující soubor nepřepíše. Je to vědomá výjimka z kontroly tajemství, zapsaná v `bypass.md`. Riziko se nemění, protože hook obsah nečte a `Read(//**/.env)` platí i pro cestu odkazu. Model se o zápis hooku pokusil sám a klasifikátor auto režimu ho zastavil, tak ho zapsal uživatel – rozhodnutí obejít ochranu tajemství patří člověku.

**Zamítnuto: hook v `<kontejner>/.bare/hooks/`, který by instaloval `/worktree`.** Globální `core.hooksPath` lokální hooky vypíná, takže by se nespustil; navíc by vyžadoval instalaci do každého kontejneru. **Zamítnuto: skript, který zakládání větve obalí a model ho spustí.** Kontrolou by prošel jen proto, že v jeho příkazu není vidět `.env` – to je obejití deny skrytím, ne rozhodnutá výjimka. **Zamítnuto: povolit modelu `ln -s` na `.env`.** Allow pravidlo deny nepřebije a uvolnit deny by otevřelo i zápis do tajemství.

Tím přestává platit věta záznamu ze 14. 9. 2026 o `commit-msg`, že ostatní typy lokálních hooků globálním `core.hooksPath` nasazené nejsou: `post-checkout` na lokální hook deleguje stejně jako `commit-msg`.

### CI je napsané jednou: sdílený workflow volaný připnutý na SHA

**Rozhodnuto 3. 10. 2026.**

**Rozhodl uživatel 2. 10. 2026** z variant níž. Běh kontraktu v CI existoval ve čtyřech kopiích – vlastní `verify.yml` a v eventoidu, artihubu a context `scripts/run-contract.sh` s `tests/test_ci.py` – a kopie se už rozešly: **předloha byla nakonec nejslabší ze všech**. Neměla `permissions: contents: read`, semgrep pouštěla s `--quiet`, takže nerozlišila nulu nálezů od nuly prohledaných souborů, a nástroje nepřipínala; projekty to mezitím doplnily, ale zpátky to nedoteklo.

**Jak to teď je:** `.github/workflows/contract.yml` je znovupoužitelný workflow (`on: workflow_call`), runner `.github/run-contract.sh` a kontrola volajícího souboru `.github/caller.py` leží jen tady. Projekt volá `jantichy/claude/.github/workflows/contract.yml@<sha>` a **ten jediný SHA připne i nástroje**: job si repozitář naklonuje v `job.workflow_sha`, takže `verify.sh`, runner, `links.py` i `order.py` jsou vždycky z téhož commitu jako workflow. Volání přes pohyblivý ref se odmítne. Tenhle repozitář volá týž workflow lokální cestou.

**Zamítnuto – režim `verify.sh --ci`:** smyčka by se přesunula do `verify.sh` a runner by z projektů zmizel, ale testy tvaru workflow (spouštěče, oprávnění, připnutí akcí) by v každém projektu zůstaly jako kopie – tedy polovina problému. **Zamítnuto – nechat kopie a zapsat to:** rozejití už nastalo a nic by ho dál nehlídalo.

**Cena:** po změně sdíleného CI se SHA v projektech posouvá ručně. Dependabot to neumí, protože repozitář nemá vydání ani značky; workflow proto vypíše varování, když od připnutého commitu přibyla změna ve workflow, runneru, `verify.sh`, `links.py` nebo `order.py`. Je to varování, ne pád: starší verze není chyba projektu.

**Test volajícího se nekopíruje ani v malém.** Co sdílený workflow zevnitř uhlídat nemůže – že se vůbec spustí a s jakým tokenem –, kontroluje `.github/caller.py` a projekt ho jen pouští ze svého testu z `~/.claude`, stejně jako `links.py` (dřív přes proměnnou `CLAUDE_CONFIG`, viz *Konfigurační vrstva se v CI klonuje do `~/.claude`, bez proměnné*).

### Čtení tajemství přes shell zastavuje hook `secret-guard.py`

**Rozhodnuto 3. 10. 2026.** Den po zavedení `post-checkout` načetla vedlejší session `.env` ve větvi shellem – `set -a; . ./.env` a pak `grep '^MAILGUN_…=' .env` do proměnné –, aby zavolala API poskytovatele mailů. Deny `Read(//**/.env)` na tyhle příkazy nedosáhne, takže kolem něj prošla bez povšimnutí (zápis z 3. 10. 2026 tvrdil, že deny hlídá jen nástroj Read; podle [Permissions](https://code.claude.com/docs/en/permissions) zastaví i `cat`, `head`, `tail`, `sed`, `tee` a cíle přesměrování, ověřeno 7. 12. 2026 – `.` ani `grep` mezi nimi nejsou); hodnota do kontextu nešla jen díky tomu, jak byl příkaz zrovna napsaný, a první pokus skončil chybovou hláškou, která kus řádku obvykle vypíše. Hookem `post-checkout` to nevzniklo – totéž šlo v `main/` –, ale věta v `bypass.md`, že model obsah ve větvi „dál číst nesmí“, byla nepravdivá.

**Zvolen `PreToolUse` hook, rozhodl uživatel.** Seznam tajemství bere z `Read(//**/…)` v deny seznamu, aby existoval jednou. Zastaví příkaz, jehož slovo odpovídá vzoru **a odkazuje na existující soubor**; bez druhé podmínky by padal `grep` nad dokumentací i zpráva commitu, která `.env` zmiňuje, a hook běžící před každým příkazem by si někdo vypnul. Propouští `ls`, `stat`, `test`, `echo` a git podpříkazy, které soubor jen evidují. **Cena:** legitimní použití klíče (dotaz na API poskytovatele) musí spustit člověk přes `!`.

**Zamítnuto: pravidlo „tajemství použít smíš, vypsat ne“.** Drží jen na tom, že si model vzpomene, a selhání se pozná až v transcriptu. **Zamítnuto: jen zapsat jako přijaté riziko.** Ochrana, která drží proti jedné cestě ze tří, se tváří jako úplná. **Zamítnuto: blokovat podle jména bez ohledu na existenci souboru.** Falešné poplachy nad každou zmínkou `.env`.

### Formátovač po editaci je režim `verify.sh`, ne samostatný hook

**Rozhodnuto 3. 10. 2026.** Podnět z porovnání s článkem o nastavení Claude Code: styl má srovnat formátovač hned po zápisu, ne model a ne `lint` na konci odpovědi. Kontrakt dostal klíč `format` (příkaz nad jedním souborem, cestu připojí hook jako poslední argument) a `settings.json` `PostToolUse` hook `verify.sh --format` na `Edit|Write|MultiEdit`. Pravidla pro projekty drží `~/Context/Coding/quality.md`, *Formátování po editaci*.

**Obě podmínky z *Dvě podmínky pro `PostToolUse` hook* platí.** Druhou – nespustit binárku z repozitáře bez souhlasu – jde splnit jen převzetím souhlasu `verify.sh --allow` včetně otisku kontraktu, protože formátovač projektu z jeho prostředí běžet musí. Proto je to **režim `verify.sh`, ne vlastní skript**: druhá kopie hledání kontraktu, souhlasu a otisku by se rozešla s první a každá z dosavadních oprav té cesty by se musela udělat dvakrát. Režim se odpojí až těsně před stavem a zámkem.

**Projekt se určuje podle upraveného souboru, ne podle cwd session.** Ve worktree layoutu session stojí v kořeni kontejneru, takže by se našel kontrakt v `main/` a soubor z větve by formátoval cizí kontrakt nebo vůbec žádný. Formátuje se jen soubor uvnitř pracovního stromu, který git neignoruje a není symbolický odkaz.

**Chyba nastavení se po editaci nehlásí, chyba formátovače ano.** Chybějící souhlas nebo změněný kontrakt řekne `Stop` hook na konci téže odpovědi; po každé editaci by to byla desetkrát táž hláška. Selhání formátovače končí `exit 2`, protože nad právě zapsaným souborem je to skoro vždy rozbitá syntaxe; nespustitelný nebo nedoběhnutý formátovač `exit 1`.

**Zamítnuto: `format` jako čtvrtý krok průběžné kontroly.** Na konci odpovědi by přepsal soubory, které model už nevidí, a diff odpovědi by se změnil po tom, co ho model popsal. **Zamítnuto: `format` v CI.** Formátovač přepisuje, nic nekontroluje; naformátovanost ověří `lint` s `--check`.

### Zbylé podněty z článku: LSP, převzatý kód, zákazy – a adresa dev serveru zamítnutá

**Rozhodnuto 3. 10. 2026.** Dořešení tří zbylých podnětů z porovnání s článkem o nastavení Claude Code.

**LSP je plugin, ne proměnná prostředí.** Ověřeno v oficiální dokumentaci (*Code intelligence*, *Tools reference*, *Plugins – install*): zapíná se pluginem z `claude-plugins-official` a `ENABLE_LSP_TOOL`, o kterém si nebyl jistý ani článek, dokumentace nezná. Zápis do `enabledPlugins` v projektu plugin jen zapne, každý stroj ho instaluje sám i se serverem – proto `/project` vypisuje, co má udělat uživatel, místo aby to slibovalo zápisem. Language server **nenahrazuje `typecheck`**: běží jen tam, kde je nainstalovaný, a v cloudové session vůbec, kdežto průběžná kontrola a CI musí rozhodovat stejně všude. Pravidlo v `~/Context/Coding/quality.md`, *Language server*.

**Převzatý kód: charakterizační testy dřív než jakákoliv změna**, v pořadí podle citlivých míst ze *Bezpečnost se dělá strukturou*. `/project` v režimu `adopt` je zapíše jako první položku `todo.md` projektu, neodpracovává je – jejich obsah musí potvrdit člověk, který ví, co je dnešní chování správně. Zpětná rekonstrukce celého návrhu z kódu zůstává samostatnou položkou v `todo.md`; mapa modulů tady stačí na výběr toho, co testovat. Pravidlo v `quality.md`, *Převzatý kód bez testů*.

**Zákazy drží `permissions`, sekce `## Zákazy` v `CLAUDE.md` jen říká proč.** Článek je řadí do `CLAUDE.md`; tady by tím vznikla hranice z věty v Markdownu, kterou `~/.claude/standards/rules.md`, *Přednost pravidel*, odmítá. `deny` na to, co se nesmí vůbec, `ask` na to, co jen bez ptaní – „migrace bez ptaní“ je přesně ten druhý případ. Tvar v `structure.md`, *`CLAUDE.md`*, zakládání v `skills/project/checks.md`.

**Zamítnuto: adresa dev serveru jako klíč kontraktu `url`.** Kontrakt je commitnutý a sdílený všemi worktree, kdežto port má podle rozpracované položky o `githooks/post-checkout` dostat každá větev vlastní v `.env.local` – pevná adresa v kontraktu by ve větvích lhala. `/attack` už teď port bere z výstupu spuštěného `dev` („ne z domněnky“) a `/release` ověřuje produkci podle řádku *Web* v metadatech, takže klíč by nepoužil nikdo, komu chybí.

### Plugin a MCP server se přidávají po prohlídce, cizí marketplace bez automatických aktualizací

**Rozhodnuto 3. 10. 2026.** Při kontrole úplnosti porovnání s článkem o nastavení Claude Code zbyl jediný podnět bez náhrady: článek radí držet se oficiálních pluginů a cizí si před instalací projít. Tady to dosud pokrýval jen `bypass.md`, a to až pro hooky už zapnutých pluginů. Pravidlo je v `~/Context/Coding/quality.md`, *Plugin a MCP server jsou kód s tvými právy*; schválil ho uživatel po vysvětlení, co plugin přináší.

**Oprava původního návrhu podle dokumentace:** návrh zněl „z oficiálního marketplace stačí vědět, co přináší“. Dokumentace (*Plugin security and trust*) výslovně říká, že jméno marketplace určuje vydavatele katalogu, ne obsah pluginu, takže prohlídka platí pro každý. Výjimka zůstala jen u aktualizací: u `claude-plugins-official` jsou automatické a přijímají se.

**Zamítnuto: připnout pluginy na verzi.** Uživatel to neumí – `enabledPlugins` nese jen boolean, `ref` u marketplace je větev nebo tag a pevný `sha` dává jen autor marketplace ve zdroji pluginu. Nahrazuje to ruční aktualizace u cizích marketplaců, kde jsou automatické ve výchozím stavu vypnuté. **Zamítnuto: vypnout automatické aktualizace globálně** (`DISABLE_AUTOUPDATER`) – vypnulo by i aktualizace samotného Claude Code, a oficiální katalog by tím ztratil opravy, kvůli kterým se mu věří.


### Push na stejnojmennou větev drží `push.default = current`, ne `remote.origin.push`

**Rozhodnuto 3. 10. 2026.** V lokálních projektech bez GitHubu model opakovaně hlásil „neúplný remote origin“ a autocommit se pokoušel pushovat. Domněnka, že `/project` při volbě *Jen lokální* zakládá prázdný remote, se nepotvrdila: skill dělá jen `git init`. Příčinou byla sekce `[remote "origin"] push = HEAD` v globálním `~/.gitconfig`. Ta se propíše do každého repozitáře, a `git remote` proto všude vypsal `origin` bez adresy.

Sekce se nahradila `[push] default = current`. Push se chová stejně (aktuální větev do stejnojmenné na remote), ale žádný remote nezakládá. Ověřeno: v lokálním projektu `git remote` nevypíše nic a `git remote get-url origin` skončí `No such remote 'origin'`, v tomhle repozitáři push dál prochází. **Zavrženo: jen zrušit remote v dotčeném repozitáři.** Lokální `.git/config` žádný `origin` nemá a globální sekce by fantom vrátila všude. Ověřování přes `git remote get-url origin` ve skillech zůstává jako obrana, protože `git remote` vypíše i sekci bez adresy, ať se vezme odkudkoliv.


### Práh délky session měří hook, ne odhad modelu

**Rozhodnuto 4. 10. 2026.** Rozhodnutí z 28. 9. 2026, že práh „drží text, ne měřidlo“, padlo podle vlastní podmínky zrušení: odhad selhal. V jedné session mimo skilly překročil kontext 250k v 62. volání, 300k ve 107., 150 volání padlo při 339k a 400k ve 195. volání – a první nabídka `/end` přišla až v 263. volání při 489k. Příčiny byly dvě. `skills/handoff.md` s prahy 300k/400k se mimo běh skillu vůbec nenačte, a `~/.claude/standards/rules.md` mezitím dál nesl starší, nesrovnaná čísla (asi 150 volání nebo 250k). Hlavně ale model velikost kontextu nevidí a volání nepočítá, takže pravidlo se spustilo podle dojmu.

**Rozhodnutí:** hook `handoff.py` na `UserPromptSubmit` měří z transcriptu velikost kontextu a počet volání hlavní session od poslední kompaktace a nad prahem vloží modelu hlášku, u každého prahu jednou. Prahy jsou **300k a 150 volání pro nabídku, 400k pro doporučení**. Tabulka v `handoff.md` je pravidlo, konstanty v hooku jeho měřidlo a test hlídá, že se nerozejdou. `~/.claude/standards/rules.md` čísla neopisuje, odkazuje na `handoff.md` a na hook.

**Argument o režii, kvůli kterému byl hook 28. 9. zamítnut, neplatí:** pod prahem hook do kontextu nevloží nic a nad ním jednu větu za práh, takže trvalá režie je jen čtení transcriptu při odeslání zprávy. **Zamítnuto měřit po každém nástroji (`PostToolUse`):** četl by celý transcript po každém volání kvůli případu, kdy dlouhý běh proběhne uvnitř jedné odpovědi; pro ten zůstává v `handoff.md` odhad z rozsahu běhu. **Zamítnuto ukazovat hlášku přímo uživateli:** čísla vidí ve status line a nabídka s tím, co by se zapsalo a kde navázat, je práce modelu.

### Transcripty se drží pět let (`cleanupPeriodDays: 1825`)

**Rozhodnuto 5. 10. 2026.** Claude Code maže transcripty session po 30 dnech, dokud `settings.json` neřekne jinak – a neříkal. 5. 10. 2026 byl nejstarší ze 739 transcriptů z 5. 9. Na transcriptech přitom stojí skilly, které jdou zpětně přes uzavřené session (`/scenarios`, dohledání nenatrackovaného času v `/invoicing recover`, vytěžení konverzace v `/skill`), a mez 30 dní se popisovala jako vlastnost zdroje, ne jako nastavení. Podnět přišel z prohlídky cizího startovního balíku konfigurace, který hodnotu nastavuje.

**Rozhodnutí:** `cleanupPeriodDays: 1825`. Co se smazalo do 5. 10. 2026, se nevrátí. Do 3. 11. 2026 platilo `3650` (deset let); na pět let ho zkrátil commit `b78a9e8` a důvod zkrácení zapsaný není.

**Zamítnuto – `0` jako „nemazat nikdy“:** nejde nastavit – podle dokumentace Claude Code (`settings-reference#cleanupperioddays`, ověřeno 24. 11. 2026) je minimum 1 a `0` neprojde validací. Vyvrácená domněnka: autoři toho balíku tvrdili, že `0` kvůli chybě vypne ukládání transcriptů úplně. **Zamítnuto – 365 dní:** historie by po roce mizela zase a disk tím nic podstatného neušetří.

### Tvrzení z webu ověřuje skript, ne model

**Rozhodnuto 5. 10. 2026.** Odkaz, který vrátí agent, se do 5. 10. 2026 bral jako doklad; `/discovery` zahazoval jen nálezy „bez funkční URL“ a nejistý údaj doověřoval přes `WebFetch`. Agent přitom umí vymyslet věrohodnou citaci i adresu a model, který čte paywall, přihlašovací zeď nebo falešnou 404 (všechny odpovídají HTTP 200), prohlásí nepřečtený zdroj za nepodložený.

**Rozhodnutí:** pravidlo v `evidence.md` (*Tvrzení z webu je jen tvrzení, dokud skript nepřečte stránku*) a skript `skills/sources.py`, který stránku stáhne, vytáhne text viditelný čtenáři a hledá v něm doslovný úryvek. Agent `researcher` a zadání agentů v `/discovery` proto vracejí u zdroje i úryvek. Skript je přepis `check_source.py` z repozitáře hradniai/claude-starter-pack (MIT) na zdejší konvence; při přepisu se v originálu našlo a opravilo šest vad, mezi nimi obejití časového limitu pomalým serverem a kvadratický rozbor HTML. Vynechal se otisk úryvku (`quote_digest`), který tam slouží jen předávání výsledku přes agenta bez shellu.

**Známá mez:** `socket.getaddrinfo` nemá ve standardní knihovně časový limit, takže pomalý DNS dotaz celkový limit obejde.

**Zamítnuto – ověřovat dál modelem přes `WebFetch`:** je to přesně ten krok, ve kterém se nepřečtená stránka mění v „nepodložené“. **Zamítnuto – jen pravidlo bez skriptu:** pravidlo by žádalo ověření, které by zase dělal model.

### Jména klíčů v `.env` vypisuje `envkeys.py`, jediná výjimka ze `secret-guard.py`

**Rozhodnuto 5. 10. 2026.** `secret-guard.py` zastavuje každé čtení tajemství přes shell, a model, který potřeboval jen vědět, jaké klíče v `.env` jsou a jestli jsou vyplněné, stál před zdí bez povolené cesty – a to je stav, ve kterém zkouší zákaz obejít. Podnět je z cizího startovního balíku konfigurace (`list-env-keys.sh --classify`).

**Rozhodnutí:** skript `envkeys.py` vypíše jména klíčů a stav `prázdný` / `zástupný` / `vyplněný`; hodnotu čte jen kvůli stavu a nevypíše z ní nic, ani nerozebraný řádek. Hook ho pouští podle vyřešené cesty, ne podle jména, a jeho hláška na něj odkazuje.

**Zamítnuto – druh hodnoty u vyplněného klíče** (URL, číslo, token), jak to dělá předloha: každá další vlastnost hodnoty je kus hodnoty, a pro ladění konfigurace stačí vědět, že klíč vyplněný je. **Zamítnuto – výjimka podle jména souboru:** cizí repozitář by si přibalil vlastní `envkeys.py`.

### Režim bypass je zamčený; `rm` a `mv` hlídá dál klasifikátor režimu auto

**Rozhodnuto 5. 10. 2026.** Při prohlídce cizího startovního balíku konfigurace padly tři pojistky mimo git: zámek režimu bypass, hook na `rm -rf` schovaný v řetězu příkazů a hook na `mv`, který tiše přepíše existující soubor.

**Rozhodnutí:** jen zámek, `disableBypassPermissionsMode: "disable"`. Bypass by naráz vypnul deny seznam i ptaní na povolení, tedy všechno, co v `bypass.md` stojí na permission systému, a zámek nic nestojí.

**Zamítnuto – hook na `rm -rf` v řetězu:** zastavoval by i běžné mazání build adresářů a `node_modules`; falešný poplach u hooku před každým příkazem vede k jeho vypnutí. Destruktivní příkazy posuzuje podle kontextu klasifikátor režimu auto. **Zamítnuto – hook na přepisující `mv`:** chyba je skutečná, ale vzácná a vratná z gitu; další hook před každým příkazem za ni nestojí. Vrátit se k tomu má smysl, kdyby se taková ztráta jednou stala.

### Každý odchod ze session začíná `/end`, bez podmínky

**Rozhodnuto 6. 10. 2026.** Bloky *Kudy dál* nabízely `/merge` před `/end`, nebo `/clear` a novou session bez `/end` vůbec. Pořadí bylo v `skills/handoff.md` jen v příkladech, ne jako pravidlo, a skilly si `/end` podmiňovaly větou „zbyl-li nezapsaný nález nebo rozhodnutí“.

**Rozhodnutí:** odchodem je `/clear`, `/compact`, nová session, zavření okna i `/merge` a před každým stojí `/end`. Mezi ním a odchodem smí stát jen `/merge`. Úplný výčet řetězů drží `handoff.md` jako tabulku se sloupci *S větví* a *Bez větví*; který platí, rozhoduje `git branch --show-current`. Odrážky ve skillech hlídá `tests/test_skills.py`, `exits_without_end`.

**Zamítnuto – `/end` podmíněný tím, jestli něco zbylo:** jestli zbylo něco nezapsaného, zjišťuje až `/end` sám. Skill, který se na to ptá sám sebe, odpoví „ne“ a session se zahodí i s tím. **Zamítnuto – pořadí `/end` → `/clear` → `/merge`:** funguje taky, ale merge je krátký a nic nedědí, takže dvě rovnocenná pořadí by uživatele jen mátla; po merge se navíc ve worktree layoutu pokračuje v `<container>/main`. **Zamítnuto – `/merge` v projektu bez větví:** není co slučovat, práci do hlavní větve dostane commit a push, který dělá `/end` sám. **Zamítnuto – druhý `/end` za `/merge`:** merge nic nezapisuje a stojí hned za úklidem.

**Posudek vlastní práce se píše do odrážky celým řetězem rovnou ve skillu** – `/oponent` za `/specify`, `/architect`, `/breakdown` a `/discovery`, `/review` za `/implement`. Na rozdíl od prahu kontextu ten důvod platí vždy, takže ho není potřeba nechávat na úsudku za běhu.

**Co test nechytí:** odrážku, která slučování popíše slovy („větev sloučit“) místo `/merge`, a `/end` podmíněný až textem odrážky. Obojí drží jen znění pravidla v `handoff.md`.

### Kořen konfigurační vrstvy drží jen to, co Claude Code hledá na pevném místě

**Rozhodnuto 6. 10. 2026.**

**Kořen `~/.claude` se rozdělil podle druhu souboru.** Pravidla práce leží v `rules/` (`rules.md`, `ptydepe.md`, `structure.md`, `evidence.md`, `delegation.md`, `worktree.md`, `bypass.md`, `lifecycle.md`), hooky v `hooks/` (`verify.sh`, `git-guard.py`, `secret-guard.py`, `handoff.py`, `envkeys.py`), status line se screenshotem v `statusline/` a `todo.md`, `backlog.md`, `done.md`, `decisions.md` v `docs/`. V kořeni zůstalo jen to, co Claude Code hledá na pevném místě (`CLAUDE.md`, `settings.json`, `skills/`, `agents/`), a `README.md` s `LICENSE`. Motivace: kořen se plnil normativním textem, skripty a evidencí práce v jedné úrovni a odlišovala je jen velká písmena.

**`lifecycle.md` patří do `rules/`, ne ke skillům.** Popisuje pořadí kroků, co po kterém platí a kdy se krok přeskakuje – metodiku práce na projektu, která by platila i při ručním postupu; vnitřek kroku do něj podle jeho vlastního úvodu nepatří. Globální `CLAUDE.md` ho vede mezi závaznými pravidly vedle `evidence.md` a `delegation.md`. Tím se ruší dřívější rozhodnutí o trojici ve `skills/` z 2026-09-10. **Ostatní sdílené soubory skillů zůstaly ve `skills/`** (`skills.md`, `preflight.md`, `findings.md`, `severity.md`, `session.md`, `handoff.md`): každý sám o sobě říká, že je sdílenou částí víc skillů, a mimo běžící nebo psaný skill nemá čtenáře. **Zamítnuto – všechny do `rules/`:** z „pravidel práce“ by se stalo „cokoliv normativního“ a odporovalo by to kritériu 2 v `.claude/CLAUDE.md`, *Co do `~/.claude/standards/rules.md` nepatří*. U `handoff.md` je hraniční jen kapitola *Práh kontextu*, kterou čte hook pro každou session; kdyby to vadilo, stěhuje se ta kapitola, ne soubor.

**Velkými písmeny se píšou jen jména, která předepisuje nástroj nebo ustálená konvence** – `README.md`, `LICENSE`, `CLAUDE.md`, `SKILL.md`. Všechno ostatní malými, i sdílené soubory mezi adresáři skillů. **Zamítnuto – verzálky jako odlišení sdílených souborů od adresářů skillů:** soubor od adresáře pozná každý podle přípony a výjimka „stojí mezi adresáři“ by se dala natáhnout na cokoliv.

**Na globální pravidla se odkazuje plnou cestou `~/.claude/standards/rules.md`, ne holým `rules.md`.** Malými písmeny by se holé jméno pletlo se standardním projektovým `docs/rules.md`. U ostatních přejmenovaných souborů záměna nehrozí, takže uvnitř konfigurační vrstvy stačí holé jméno.

**Režim umístění standardních souborů je `docs/`, ne `root`.** Výjimka „`docs/` by byl prázdný obal nad čtyřmi soubory“ přestala platit ve chvíli, kdy ty čtyři soubory měly dohromady přes půl megabajtu a kořen se plnil právě jimi.

**Odkazy se přepsaly i ve všech projektech v `~/Dev`, v rozcestnících worktree kontejnerů a v memory.** Beze změny zůstaly jen doslovné citace publikovaného příspěvku („můj RULES.md“) v `context/Archive/`, `context/Compose/` a historických balících `context/.superpowers/`. Projekty, které volají sdílené CI workflow, ho mají připnuté na SHA, takže jedou na staré cestě k `verify.sh`, dokud se připnutí nepovýší – rozbité to tím není. Souhlas průběžné kontroly pro tenhle repozitář se po změně vzorů `lint` v kontraktu vydává znovu.

### `structure.md` a `lifecycle.md` zeštíhlené o doklady, ne o pravidla

**Rozhodnuto 7. 10. 2026.** Oba soubory se paušálně nenačítají, ale čte je skoro každý skill – `structure.md` při každém zápisu do `docs/`, `lifecycle.md` v každém kroku cyklu. Nesly přitom data, incidenty a historii pravidel („odhalil to čtenář 8. 9.“, „doplněno 20. 9.“, pilotní běh `/consolidate`), přestože `~/.claude/standards/rules.md`, *K pravidlům ukládej i „proč“*, doklad v souboru s pravidly zakazuje. `/slim` je odstranil, sloučil odstavce *Proč se zapisuje i `/oponent`* a *Proč to tu je* do odrážek *Průchodů životním cyklem* a z `lifecycle.md` vyřadil vnitřek kroků, který drží jejich skilly (výstup a práh `/consolidate`, výběr hledisek `/oponent`, volání vestavěných skillů v `/review`). `structure.md` 46 550 → 43 874 znaků, `lifecycle.md` 24 507 → 21 573. Ztrátu pravidla hledal čtenář bez kontextu; ze tří hraničních míst se dvě věty vrátily (měřítko `severity.md` u vedlejších vad `/consolidate`, `/release` jako poslední krok měnící svět).

**Zamítnuto: přesun *Produktových podkladů* do samostatného `standards/product.md`.** Ušetřil by kolem 6,5k znaků při každém čtení `structure.md` mimo `/discovery`, `/specify`, `/evaluate` a `/project`, ale za cenu dalšího souboru, který by si ty skilly musely načítat, a přesměrování odkazů. Sekce zůstala a jen se zkrátila (7 376 → 6 407).

### Datum v `decisions.md` se přestěhovalo z nadpisu do prvního odstavce

**Rozhodnuto 7. 10. 2026** při `/project update`. `~/.claude/standards/structure.md` žádá datum v prvním odstavci (`**Rozhodnuto D. M. RRRR.**`), protože nadpis je kotva a datum v ní se rozbije při každé opravě. Tak to měly ostatní projekty, ale `~/.claude` a `~/Context` psaly `### <datum> – <název>` – a `skills/order.py` bral datum jen z řádku nadpisu, takže samotný přesun by kontrolu pořadí nad oběma soubory tiše vypnul. **Proto nejdřív `order.py`:** u nadpisu bez data bere datum z úvodního `**Rozhodnuto …**`, jinde české datum dál ignoruje; testy hlídají obojí. Pak se skriptem převedlo 115 a 154 nadpisů. Odkaz na kotvu s datem neexistoval žádný, textové odkazy na nadpisy se v `~/Context/todo.md` dorovnaly.

**Zamítnuto: výjimka pro tenhle repozitář.** Nadpisy by zůstaly s datem kvůli nástroji, jenže důvod pravidla (křehká kotva) platí i tady a výjimka by standard a jeho vlastní repozitář nechala rozejité. **Vědomě nepřevedené:** `skills/ptydepe/terms.md`, který datované nadpisy má taky, ale není `decisions.md` a pravidlo se ho netýká.

### Revize měření nedostane vlastní proces v konfigurační vrstvě

**Rozhodnuto 7. 10. 2026** uživatelem při roztřídění `todo.md`. Položka *Revize měření nemá vlastníka procesu* chtěla rozhodnout, jestli výrobu analytické a implementační specifikace z revize ponese skill, sada skillů, nebo návod pro člověka. Uživatel ji zamítl celou. Audit cizího webu dál pokrývá `/audit` a znalost k revizi drží `~/Context/Analytics/`; výsledná dokumentace revize vzniká mimo soustavu skillů.

### Kontrolní kroky patří do subagenta, kroky osy a nevratné kroky ne

**Rozhodnuto 7. 10. 2026** přesunem z `todo.md`, kde kritérium stálo uvnitř položky *Rozhodnout, jestli `/review` do subagenta patří*; vzorec formuloval uživatel 23. 9. 2026. Uplatněné je zatím jen u `/end`, a to obráceně – delegace se tam nevyplatila (*`/end` se zúžil na jádro, zrušil čtenáře i subagenta a úplnost začal měřit*). Otázka, jestli to platí pro `/review`, zůstává v `todo.md`.

**Rozsah je nejspíš širší – je to vlastnost celé vrstvy kontrolních kroků** (Honza, 23. 9. 2026). Kroky osy běží interaktivně v hlavní session, kontrolní kroky neinteraktivně v subagentovi a vracejí nahoru jen pár konkrétních věcí k rozhodnutí.

**Není to nové pravidlo, ale důsledek toho, které už platí.** `~/.claude/standards/delegation.md`, *Velké průzkumné úkoly deleguj*, říká, že delegace se vyplatí při splnění aspoň jednoho ze tří kritérií – vynucený tvar výstupu, izolace kontextu, práce která se neamortizuje. **Kontrolní kroky splňují všechna tři naráz:** vracejí nález s doložením a závažností, jejich smysl je posuzovat něco, do čeho nemají sáhnout, a je to jeden vstup a jeden výstup. Kroky osy nesplňují ani jedno: výstupem je dokument, kontext je jejich vstupem a práce se amortizuje iteracemi.

**Vzorec ale sedí na pět ze sedmi, ne na všechny.** `/oponent`, `/review`, `/consistency`, `/attack` a `/end` ano. **`/merge` ne:** je nevratný, mění hlavní větev a maže worktree, a jeho vlastní pravidlo velí mergovat jen na výslovný pokyn – agent na pozadí je přesně to, co má zakázané. **`/consolidate` ne** z jiného důvodu, který `lifecycle.md` sám pojmenovává: jako jediný z kontrol vrací **návrh řešení, ne nález**, a návrh je rozhodnutí, ne měření.

**Přesné kritérium proto zní:** do agenta patří práce, jejímž výstupem je **nález nebo jednoznačná oprava**; v hlavní session zůstává to, co potřebuje **uživatelovo rozhodnutí**, a to, co je **nevratné**.

**Do `~/.claude/standards/lifecycle.md` to zatím nepatří** – ten popisuje, jak to je, a platí to dnes u jednoho skillu ze pěti. Až se přepíše druhý a ověří se, že vzorec drží i tam, zapíše se to k rozdělení na osu a kontrolní vrstvu; do té doby je to tady.

### Commit cizí rozpracované práce: deník výskytů a zamítnutý hook

**Rozhodnuto 7. 10. 2026** přesunem deníku z `todo.md`, kde ležel uvnitř položky *Pravidlo Commituj jmenované cesty, ne `-A` se porušuje i poté, co vzniklo*; položka tam zůstává se zadáním. Zamítnutí hooku padlo 7. 9. 2026.

Zapsalo se 3. 9. 2026 do `~/.claude/standards/rules.md` právě proto, že souběžná session dvakrát smetla cizí rozpracovanou práci. **6. 9. 2026 se to stalo potřetí** – commit `17c70d8` v `~/.claude` zatáhl šest rozpracovaných skriptů `skills/compose/scripts/*.py` z druhé session, která je commitovala až o deset minut později. Session, která to udělala, si toho navíc nevšimla a v shrnutí tvrdila opak. **7. 9. 2026 počtvrté a v obou repozitářích naráz** – commity `62295ed` (`~/.claude`) a `a651d4e` (`~/Context`) sebraly rozpracovanou práci session, která zaváděla `backlog.md`: sedm souborů včetně `tests/test_skills.py` a `structure/structure.md`. Obsah se neztratil a průběžná kontrola nad ním prošla, ale sedí pod zprávou o typografii. **Poškozená session si toho tentokrát všimla** při vlastním commitu (`nothing to commit, working tree clean`) – to je zatím jediná detekce, kterou máme. **Popáté téhož dne, tentokrát bez škody:** commit `ff045f0` v `~/.claude` použil `-A`, ale zabalil jen vlastních dvanáct souborů, protože v repozitáři zrovna nic cizího rozpracovaného neleželo. Session, která to udělala, si toho všimla až zpětně při úklidu. **Je to nejpoučnější z pěti výskytů:** ukazuje, že absence škody není doklad správného postupu – rozhodovala shoda okolností, ne to, co se zadalo. Čtyři předchozí výskyty se od tohohle liší jen tím, že v repozitáři někdo souběžně pracoval.


**10. 9. 2026 přibyl šestý výskyt, a ten je jiný než předchozích pět: pravidlo se neporušilo, jen nestačilo.** Commit `7681ec6` v `~/Context` (session přesouvající životní cyklus do `lifecycle.md`) zatáhl rozepsané změny session, která uklízela po rozdělení `ptydepe.md` – jenže obě psaly do **téhož souboru** `decisions.md`, každá do své sekce. Jmenování cest tady nepomůže z principu: `git add decisions.md` sebere celý soubor včetně cizích řádků. Obsah se neztratil, ale odůvodnění zamítnutého testu a oprava vycucaného počtu hesel sedí pod commit message o životním cyklu.

**11. 9. 2026 přibyl sedmý výskyt a je zase jiný: `git add <directory>`.** Session běžící `/consistency full` nad `~/Context` použila `git add business`, čímž do commitu `7ebc203` zatáhla rozpracovanou práci souběžné session na `/invoicing` – katalog zdrojů pro `recover`, měření hranice session logů a nové pravidlo o vyplňování polí. **Pravidlo tenhle tvar nejmenuje**: zakazuje `-A`, `.` a `-a`, kdežto adresář vypadá jako jmenovaná cesta, a přitom nese totéž riziko.

**15. 9. 2026 přibyl osmý výskyt a přinesl druhý způsob detekce.** Commit `2daa068` v `~/.claude` („Třetí stupeň závažnosti je NÍZKÉ a platí i pro /audit“) zatáhl odstavec o `/depot`, který do kořenového `README.md` psala souběžná session zakládající ten skill. Obsah se neztratil, rozešlo se jen zdůvodnění: `git blame` nad tím odstavcem ukáže commit o závažnosti nálezů. **Poškozená session si toho všimla až při vlastním commitu**, kdy `README.md` chyběl ve výpisu `git status` – to je po detekci z 7. 9. (`nothing to commit, working tree clean`) druhý doložený způsob, jak se to vůbec pozná, a oba fungují až zpětně a náhodou.

**Škoda byla tentokrát jiného druhu než u předchozích šesti.** Tam šlo o to, že cizí práce sedí pod cizím commit message. Tady k tomu přibylo, že **commitující session ten text nepřečetla, a pak proti němu rozhodovala**: o dva nálezy později prohlásila, že šablona *Stop práce* je výčet možných zdrojů, ne povinných – v době, kdy v ní už deset minut stálo pravidlo „Pole se vyplňují všechna, i když odpověď je `nemá`“, které sama commitla. Chyba se našla až ve druhém průchodu auditu. **Je to první výskyt, kde nešlo jen o atribuci, ale o věcně špatné rozhodnutí postavené na nepřečteném vlastním commitu.**

**21. 9. 2026 přibyl devátý výskyt a je poprvé z druhé strany.** Commit `9b1fc25` (session rozhodující `/evaluate`) zatáhl rozpracovanou práci session, která nad týmž repozitářem běžela `/end`: opravu odstavce o ověřovací vrstvě `/discovery` v `todo.md` a celý nový záznam *Předjímané `Časté chyby` se ve skillu nedrží* v `decisions.md`. Obojí teď sedí pod zprávou „Rozhodni, jak se do cyklu zapojí zpětná vazba z provozu“. **Předchozích osm výskytů popisovalo situaci, kdy práci sebrala tahle session cizí; tenhle je opačný** – a ukazuje, že detekce, kterou máme, funguje jen u toho, kdo commituje, ne u toho, komu se to stane: úklidová session to zjistila **náhodou**, při `git rev-parse` kvůli záznamu do `done.md`, protože hash nesouhlasil s jejím posledním commitem. Bez toho kroku by o tom nevěděla vůbec.

**Je to doklad, že zákaz psaný souvislým textem na tuhle třídu chyb nestačí** (`~/.claude/standards/rules.md`, *Ověřitelná kontrola místo dojmu*: co má chytat stroj, nemá být jen v textu). Řešení ale zatím není a hledá se jinde než v hooku.

**Zamítnuto – `PreToolUse` hook, který odmítne `git add -A`, `git add .` a `git commit -a`.** Nabízelo se to jako nejpřímější kontrola; Honza to 7. 9. 2026 odmítl jako **zbytečné** s tím, že se s tím poperem jinak. Kontrola by navíc hlásila falešné poplachy (v čerstvém repozitáři je `git add -A` správně), hooky běží mimo permission systém, a hlavně by léčila symptom místo příčiny. Nenavrhovat znovu.

### `structure.md` zkrácený o rozvedená zdůvodnění

**Rozhodnuto 7. 10. 2026.** Druhý průchod `/slim` nad `structure.md` po odstranění dokladů. Soubor se paušálně nenačítá, ale čte ho každý skill před zápisem do `docs/`. Zkrácená byla zdůvodnění rozvedená nad jednu větu pointy (`~/.claude/standards/rules.md`, *K pravidlům ukládej i „proč“*) v sekcích `README.md`, `backlog.md`, `decisions.md`, `done.md`, návrhových souborech a *Běhovém stavu skillů*; *Průběžná aktualizace je povinná* odkazuje na `rules.md`, *Pravda v souborech*, místo aby ho opakovala, a důvod, proč se `operation.md` nevybírá při `/project`, zůstal jen v *Produktových podkladech*. 43 874 → 39 819 znaků. Čtenář bez kontextu našel osm míst, kde komprese ubrala podmínku nebo rozsah (zákaz zakládat u malého projektu další dokumenty návrhu, „nečekej na `/end`“, co `/specify` s backlogem dělá, klíčování stavu kontroly sdíleným `.git` a další); všechna se vrátila. Přesun *Produktových podkladů* se znovu neotevíral – zamítnutý je výš.

### `structure.md` rozdělený na jádro a podmíněně čtené části

**Rozhodnuto 7. 10. 2026.** `structure.md` čte skoro každý skill před zápisem do `docs/`, a i po zkrácení zdůvodnění měl 39 819 znaků, z nichž většina se týkala jen projektů, kde se staví produkt, nebo jen několika skillů. Rozdělil se podle toho, kdo text potřebuje:

- **Zadání, návrh řešení, plán a produktové podklady** → nový `standards/product.md`; spouštěč je v `skills/preflight.md` a v tabulce *Které soubory vůbec vzniknou*, hlídá ho `tests/test_skills.py`. **Reviduje to dnešní zamítnutí výš:** proti přesunu tehdy mluvil další soubor k načítání; uživatel ho přijal, protože se těch dokumentů týkají jen projekty, kde se něco staví.
- **Kola návrhu** (šablony v `todo.md`, `done.md`, kapitola v `decisions.md`, tematické dokumenty) → `skills/architect/rounds.md`.
- **Průchody životním cyklem** → `standards/lifecycle.md`, *Záznam průchodu v `done.md`* – zapisují je jen kroky cyklu, které `lifecycle.md` načítají.
- **Co proklouzlo** – smazáno jako duplicita, celé to drží `/release`.
- **Běhový stav skillů** → `skills/skills.md`, *Běhový stav* – je to norma pro autora skillu.
- **Testy** → `~/Context/Coding/quality.md`, *Vrstvy kontroly* – uplatní se při zakládání kontrol, kdy se `quality.md` načítá u každého projektu, a polovinu už tam nesl odstavec o nevývojářských projektech.

Zbytek (`CLAUDE.md`, `README.md`, `todo.md`, `backlog.md`, `decisions.md`, `done.md`) se zkrátil na pravidla bez výkladu. Vypadly popisy toho, jak do backlogu zapisují `/implement` a `/end` (drží je ty skilly), výjimka pro dorovnání staršího projektu (drží ji `skills/project/standard.md`) a věta „backlog není hřbitov“. Čtenář bez kontextu porovnal starou verzi s novou a se všemi cíli a našel devět zúžených pravidel; všechna se vrátila. `structure.md` 39 819 → 11 583 znaků.

### `/slim` rozebírá i často čtené soubory, dělí je podle čtenáře a hledá duplicity mezi soubory načítanými spolu

**Rozhodnuto 7. 10. 2026.** Dva běhy `/slim` nad `structure.md` ubraly 9 %: skill ho bral jako vedlejší cíl, protože se neimportuje, a dělal jen kompresi bez změny významu. Úspora 71 % přišla až z rozdělení podle čtenáře a redukce na jádro, o které si uživatel musel říct sám. Do skillu se proto doplnilo:

- **Soubory čtené odkazem jsou plnohodnotný cíl**, váhou je velikost × jak často se čtou. Nový režim `measure.py refs` sestaví z pokynů „načti si `…`“ graf, kdo co načítá.
- **Rozbor má tři průchody:** kdo sekci čte (rozdělení do podmíněně čteného dítěte), co by model bez pravidla udělal špatně (redukce na jádro, předložená vedle konzervativní varianty) a jestli totéž stojí v souboru, který se načítá spolu s ním.
- **Duplicity mezi soubory načítanými spolu** (návrh uživatele): paušál je rodičem všeho, dítě se načítá jen s rodičem. Kopie v dítěti se maže, ale pravidlo rodiče, které se uplatní jen v situacích dítěte, se do dítěte **přesouvá** – to je cennější směr. Patří sem i kopie vnitřku skillu ve sdíleném souboru.
- **Dřívější zamítnutí je vstup, ne zákaz** – přesun `product.md` zamítnutý ráno se odpoledne nenabídl a uživatel ho pak přijal.
- **Provedení:** odkazy jen v `main/` worktree layoutu, stav cizích repozitářů předem, nepřímé odkazy na nadřazenou sekci, nový soubor se spouštěčem, testem, úvodem a místem v rozřazování.
- **Ověřovací čtenář po každém průchodu** a s výčtem typických posunů významu, které při kompresi dvakrát našel.
- `measure.py sections` přestal počítat nadpis uvnitř bloku kódu jako sekci.

**Zamítnuto: nechat to na `/learn` nebo na harnessu.** Poučení se týkají postupu jednoho skillu a bez zápisu do něj by se příští běh dopustil týchž chyb.

### Pravidla práce v `standards/`, ne v `rules/`

**Rozhodnuto 7. 10. 2026.** Claude Code načítá každý `.md` v `~/.claude/rules/` (rekurzivně, bez `paths` v hlavičce) do každé session sám od sebe – je to vestavěné chování uživatelských rules ([dokumentace](https://code.claude.com/docs/en/memory), *User-level rules*), ne nic v této konfiguraci. Rozdělení „import × odkaz“ v `~/.claude/CLAUDE.md` tím pro všech sedm odkazových souborů (`lifecycle`, `structure`, `product`, `evidence`, `delegation`, `worktree`, `bypass`) neplatilo: `/context` v prázdné session v `~/Dev` ukázal 11 instrukčních souborů a 60,9k tokenů, z toho `lifecycle.md` 11,6k a `bypass.md` 8,5k. `measure.py` adresář `rules/` neznal, takže `/slim` hlásil paušál kolem 55 000 znaků místo zhruba 137 000.

**Adresář se přejmenoval na `standards/`** a odkazy se přepsaly ve všech repozitářích. Do paušálu teď jde jen to, co `~/.claude/CLAUDE.md` importuje `@` – `rules.md` a `ptydepe.md` –, takže načítání znovu odpovídá tomu, co konfigurace o sobě tvrdí. Název zvolil uživatel.

**Zamítnuto:**
- **Vystěhovat jen sedm odkazových souborů** – sedm různých cílových cest místo jedné náhrady a rozdělení souborů, které k sobě patří.
- **`claudeMdExcludes` v `settings.json`** – soubory by ležely v adresáři, který Claude Code jinak načítá, a výjimku by bylo vidět jen v nastavení; navíc nebylo ověřené, že se vztahuje i na uživatelské rules.
- **`paths` v hlavičce** – načítá podle cesty čteného souboru, a krok cyklu ani zápis do `docs/` se cestou nepoznají.

**Pozor na jméno `rules/`:** adresář tohoto jména v `~/.claude/` ani v `.claude/` projektu nezakládat pro nic, co se nemá načítat pokaždé.

### `lifecycle.md` zredukovaný na jádro, záznam průchodu ve `skills/passes.md`

**Rozhodnuto 7. 10. 2026** během `/slim standards/lifecycle.md`. Soubor se neimportuje, ale podle `preflight.md` si ho každý krok cyklu načte celý. U každého kroku nesl vedle rozhraní (co vyrábí, co po něm platí, kdy se přeskakuje) zdůvodnění v rozsahu odstavce a spouštěč `/evaluate` stál v textu čtyřikrát. **Redukce na jádro** nechala pravidla, podmínky, výjimky a obě tabulky a ze zdůvodnění jen větu pointy. **Sekce *Záznam průchodu v `done.md`* se přesunula do `skills/passes.md`**, protože ji potřebuje jen šest skillů, které záznam zapisují, a `/release`, který ho čte. Všechny odkazují na nový soubor v místě zápisu a test `test_pass_writers_point_to_passes` hlídá, že odkaz nezmizí. Výsledek: `lifecycle.md` 24 209 → 13 177 znaků, `passes.md` 2 357. Čtenář bez kontextu našel čtyři posuny významu a všechny se vrátily: přeskočení `/review` jen u projektu bez kódu, důvod u hotfixu jen pro kroky návrhu, výčet kroků nad koly `/architect` a povýšení do `production` po merge před `/attack`.

**Zamítnuto:**
- **Konzervativní varianta** (škrty dokladů a duplicit, lehká komprese, asi 22 000 znaků) – zdůvodnění u kroků by dál četl každý krok, přestože ho drží skilly a `decisions.md`.
- **Vrátit průchody do `structure.md`**, odkud je vystěhoval minulý `/slim` – `structure.md` se čte ještě častěji, takže by se sekce zaplatila na víc místech.

### Přerušení rozdělané práce má vlastní skill `/break`

**Rozhodnuto 8. 10. 2026** vytěžením session, ve které se přerušoval `/review` větve `docs/consumer` v eventoidu. Uložení zbytku fronty bylo do té doby jen kapitolou `skills/handoff.md`, *Přerušení dlouhého průchodu*, kterou si skill s frontou načetl uprostřed svého běhu. Postup se v té session skládal ručně a napoprvé zapsal méně, než nová session potřebuje – chyběla doporučení u položek, vyvrácené nálezy, rozhodnuté body a úvodní věta s prioritou, větví a tím, co musí předcházet; uživatel o ně musel říct dvakrát a vlastní test projektu navíc shodil holé odkazy v zápisu. Přerušit se přitom chce i práce, která žádným skillem neběží.

**`/break` mechaniku vlastní** – co se zapisuje, kam, jak se ověří a čím odpověď skončí. V `handoff.md` z kapitoly zůstalo jen to, kdy se přerušení nabízí (práh, jednou za práh, aspoň dvě položky, výčet skillů s frontou), a skilly s frontou na `/break` předávají. Nestojí v životním cyklu; je to předání mezi session jako `/next`. Průchod do `done.md` nezapisuje, protože `passes.md` vede jen dokončené běhy.

**Zamítnuto:**
- **`/break` jako obal nad textem v `handoff.md`** – skill bez vlastního jádra je podle normy alias, a pravidlo, které si skill čte uprostřed běhu, nemá kde vynutit inventuru dřív než zápis.
- **Jen fronta skillu, jak to drželo `handoff.md`** – rozdělaná práce mimo skill (návrh v půli, rozprava se zbývajícími otázkami) by zůstala na `/end`, který ji jako frontu k navázání neukládá.

### Navázání na přerušenou práci má vlastní skill `/continue` a s `/break` sdílí pevný tvar zápisu

**Rozhodnuto 8. 10. 2026.** Po `/break` se v nové session dalo navázat jen přes `/next`, a ten dělá něco jiného a mnohem víc: sbírá skriptem celý stav projektu včetně `git fetch` a živých session, řadí frontu a sestavuje nabídku. Uživatel přitom chce jediné – pokračovat tím, co `/break` před chvílí zapsal. `/continue` proto pustí jediný příkaz, který projde `todo.md` všech worktree a vypíše sekci `## Přerušený běh`, přepne se do adresáře zápisu a provede první akci z odstavce `**Jak pokračovat:**`. `/break` nově končí řetězem `/end` → `/clear` → `/continue` (i v `handoff.md`); `/next` sekci dál nabízí první, takže zůstává jako záloha.

**`/break` dostal kvůli tomu pevné značky.** Do té doby neměly bloky v sekci hranici (nový šel „pod starý“) a *Jak pokračovat* byl jen bod obsahu bez pevného návěstí a bez požadavku, aby začínal jednou proveditelnou akcí. Nově má každý blok nadpis `### <práce> – přerušeno <YYYY-MM-DD>` a končí odstavcem `**Jak pokračovat:**`, jehož první věta je jediná první akce. Tvar dál drží `/break`; `/continue` z něj čte jen tyhle dvě značky a test `BreakContinueContract` hlídá, že je obě strany jmenují stejně, a příkaz z `/continue` spouští nad repozitářem s druhým worktree. Zápis ve starším tvaru bez nadpisu čte `/continue` jako jeden blok.

**Zamítnuto:**
- **Zrychlit `/next`** – jeho šíře je jeho účel; navázání na jeden zápis je jiná otázka a zúžení `/next Přerušený běh` by stejně pustilo celý sběr.
- **Skript místo příkazu v `SKILL.md`** – rozhoduje se jen to, kde sekce leží a kde končí, a to unese jeden řádek shellu; spuštění stejně hlídá test.
- **Kontrola, jestli nad větví neběží živá session** – `/break` končí `/clear` v téže session, takže by kontrola hlásila jako obsazenou právě tu, která má pokračovat, a byla by nejpomalejší částí běhu.

### Necommitnutou rozdělanou práci po `/break` commituje `/end`, ne `/break`

**Rozhodnuto 8. 10. 2026.** Průchod nanečisto ukázal, že `/break` necommitnutý kód nebo návrh v půli nijak neřeší – commitoval jen `todo.md`. `/end`, který po něm jde vždycky, to dělat má, jen to v něm stálo dvojznačně: Fáze 0 zakazuje commitovat soubory sahající **před session**, kdežto oddíl *Git* říkal „před začátkem **běhu**“, což jde číst jako běh úklidu. Opraveno na „session“ a doplněno, že rozdělaná práce se commituje i nedodělaná, zvlášť. `/break` ji jen vypíše do zápisu i se stavem, aby nová session poznala, co je v commitu záměr a co nedodělek.

**Zamítnuto:**
- **`/break` commituje rozdělanou práci sám** – commit by vznikal na dvou místech a dvojznačnost v `/end` by zůstala.
- **`/break` pouští `/end` sám** – `/end` je interaktivní a ptal by se ve chvíli, kdy uživatel odchází; žádný jiný skill řetěz ukončení nespouští sám, drží ho *Kudy dál* (`skills/handoff.md`). Spoléhá se tedy na to, že se `/end` opravdu pustí, a to je vědomě přijaté.

**Starý blok bez nadpisu se jen ohlásí.** `/break` mu nadpis nedoplňuje a `/continue` se smíšenou sekci číst neučí – zápisy ve starším tvaru jsou přechodné a zmizí s dojitím své fronty.

### `/merge` zeštíhlený jen konzervativně

**Rozhodnuto 10. 10. 2026** během `/slim skills/merge/SKILL.md`. Soubor se nečte paušálně, jen při běhu `/merge`, takže páka je malá. Rovnou se škrtl doklad u chyby se souběžným úklidem (datum, projekt, obnova z hashe) a zkrátil se odstavec o předání zprávy merge commitu souborem: 12 551 → 12 278 znaků. Čtenář bez kontextu nenašel žádné ztracené pravidlo.

**Zamítnuto:** redukce zdůvodnění na jádro (proč se spojený stav ověřuje ve větvi, výklad o `--first-parent`, úvod skillu, proč do *Fáze 3* i bez konfliktu) o dalších 890 znaků – u souboru čteného jen při mergi úspora nevyváží ztrátu zdůvodnění, které rozhoduje hraniční případy.

### Inventura `/end` počítá mezi prompty každou odpověď z dialogu

**Rozhodnuto 11. 10. 2026**, po pátém doloženém běhu, ve kterém inventura vydala 0 promptů, přestože se rozhodovalo v dialogu. `extract.py inventory` bere každou odpovězenou otázku z `AskUserQuestion` jako jeden prompt ve tvaru „otázka → odpověď“ i s poznámkou k volbě. Odpověď čte z `toolUseResult.answers` a bez té struktury ze surového textu výsledku. Odpovědi z dialogu se vypisují i ve `filter` jako kategorie `dialog`.

**Zamítnuto:**
- **Počítat jen *Other*** – rozhodnutí z nabídky mívá větší dopad než dovětek v promptu a evidence by ho minula.
- **Nechat dialog mimo prompty a vypsat ho zvlášť** – odškrtávání by zůstalo dobrovolné a kontrola úplnosti by dál prošla bez něj.

### Nález pracovního specialisty je sporný, jen když má oprava víc podob

**Rozhodnuto 11. 10. 2026.** *Fáze 4* `/review` dřív řadila mezi sporné každý nález pracovního specialisty, kdežto `skills/findings.md`, *Volby v otázce jsou varianty řešení*, velí nález s volbami *Opravit / Odložit / Přeskočit* opravit rovnou. U nálezu s jedinou podobou opravy danou okolím se tak muselo porušit jedno z pravidel. Pravidlo ve *Fázi 4* i pravidlo o přísnějším zařazení při sloučení se proto zúžily na nálezy, jejichž oprava má víc obhajitelných podob.

**Zamítnuto:** nechat vyhrát `/review` a ptát se i na opravu bez volby – otázka by nic nerozhodla a stála by pozornost, kterou uživatel potřebuje u skutečných voleb.

### Struktura disku: klienti ve vlastní složce, vlastní věci v `~/Dev`

**Rozhodnuto 11. 10. 2026.** `~/Dev` se rozrostl na desítky adresářů, ve kterých se míchají práce pro klienty, vlastní produkty, osobní nástroje i znalostní báze, a jeden klient se trhal na víc míst podle typu souborů (kód v `~/Dev`, dokumenty v `~/Documents`, profil v `context/Organizations/`, fakturace v `context/Business/`). Nově se disk člení podle toho, **čí věc to je**, ne jaký typ souborů v ní leží:

- **`~/Projekty/<klient>/`** – všechno pro jednoho klienta. Jméno je česky, přestože adresáře se jinak jmenují anglicky: ustálilo se dřív, než vznikla struktura (adresa `projekty@…`, na kterou klienti sdílejí přístupy), a jedno jméno pro jednu věc má přednost před jazykem.
- **`~/Dev/`** – vlastní produkty i malé nástroje a jednorázové výpočty, osobní včetně. Samostatný `~/Personal` nebude.
- **`~/Context`** – znalostní báze, přesunutá z `~/Dev/context`. Stojí vedle `~/Depot` (ten drží surové podklady, `~/Context` z nich vytěženou znalost), protože pod `~/Dev` nepatří: není to vlastní produkt ani nástroj. Pod `~/Depot` taky ne, protože tam se nepřejmenovává ani nemaže, a to se na živou znalost nehodí.
- **`~/Documents`** – osobní agenda mimo Claude (doklady, smlouvy, rodina, fotky). **`~/Downloads`** – dočasné soubory, mimo Claude; co z nich má zůstat, zařadí `/depot`.
- **Osobní věc s projektem i dokumenty** (například pronájem bytu) zůstává na obou místech: osobní agenda (smlouvy, fotky, doklady) v `~/Documents`, projekt nad ní v `~/Dev` a odkazuje se na ni. Sloučení do `~/Dev` by táhlo gigabajty agendy do repozitáře, sloučení do `~/Documents` by rozmazalo hranici „`~/Documents` je mimo Claude“.
- **`~/Depot`** a **`~/Claude`** (adresář aplikace) zůstávají beze změny. Synchronizované disky třetích stran se do struktury nezahrnují, protože se ruší.
- **Podrobnosti o klientovi** (dohody, fakturace a její historie, kontakty) leží v klientské složce v souboru s pevnou strukturou. `context/Organizations/` a `context/Business/` u klienta s vlastní složkou drží jen krátký odstavec a odkaz. Klienta zakládá na všech místech naráz skill.
- **Klientská informace jsou v klientské složce dva soubory** se strukturou podle dnešních koster (`context/Organizations/organizations.md`, *Kostra profilu*, a `context/Business/invoicing.md`, *Soubor klienta*), které zůstávají, kde jsou, protože platí i pro organizace bez vlastní složky: **`<klient>.md`** je profil a klientský `CLAUDE.md` ho importuje do každé session, **`invoicing.md`** je fakturační soubor a čte ho jen `/invoicing`. Zamítnut jeden soubor: sazby a deníky by šly do kontextu každé práce pro klienta a mohly by proklouznout do dokumentu, který jde klientovi. Zamítnut i jeden soubor bez importu: profil by se v práci přehlédl.

**Repozitář pod klientem:** klientská složka je sama git repozitář a drží klientský soubor, `CLAUDE.md`, dokumenty, analýzy a drobnosti. **Podsložka dostane vlastní repozitář, jen když má vlastní nasazení nebo CI, cizí remote, nebo se předává či sdílí samostatně**; klientský repozitář ji pak ignoruje. Dělicí čára je tak kritérium, ne pocit, a klientský `CLAUDE.md` platí v každém podprojektu sám, protože Claude Code načítá `CLAUDE.md` všech nadřazených adresářů.

**Zamítnuto:**
- **Celý klient jeden repozitář** – kód s nasazením, worktree layoutem nebo klientovým remote se do něj nevejde a musel by se řešit zvlášť.
- **Každý podprojekt vlastní repozitář, klientská složka bez gitu** (dosavadní stav) – klientský soubor a dokumenty by neměly historii a hranice by se hledala případ od případu.
- **Klienti v `~/Documents/Projekty`** – mimo domovský adresář projektů a v synchronizované složce, kde git repozitáře dělají potíže.

**Revize 11. 10. 2026: složka se jmenuje `~/Klienti`, ne `~/Projekty`.** Skill, který klienta zakládá, se jmenuje `/client` (`/project` je obsazený a pojmenovává projekt, ne klienta), a složka má nést totéž slovo, ať jeden pojem nemá dvě jména. Česky zůstává jako vědomá výjimka z pravidla o anglických názvech adresářů, rozhodl uživatel. Adresa `projekty@…` se tím nemění, je to kanál pro sdílení přístupů, ne jméno složky.

**Skill `/client`** má dva režimy: **`create`** založí klientskou složku jako repozitář s `CLAUDE.md` importujícím profil, vyplní profil a fakturační soubor podle koster s doptáním na všechno a do `Organizations/` a `Business/invoicing/` zapíše odstavec s odkazem; **`adopt`** převede existujícího klienta, tedy přesune jeho profil a fakturační soubor do nové složky a nechá za nimi odkaz. Migrace dnešních klientů je pak opakované spuštění `adopt`. Zamítnuto `/customer` (druhé jméno pro zavedený pojem „klient“) a `/engagement` (pojmenovává zakázku, kdežto složka je klient).

**Kdo dostane složku: každý klient, kterému se fakturuje.** Fakturační soubor žije v klientské složce, takže kdyby část fakturovaných klientů složku neměla, `/invoicing` by musel umět dvě umístění. Organizace bez fakturace (partneři, spolky) zůstávají jen jako profil v `~/Context/Organizations/`. Zamítnuto „pro koho vzniká práce na disku“ (dvě umístění fakturačního souboru) a „každá organizace s profilem“ (složky bez jediné zakázky).

**Revize 11. 10. 2026: složku dostane i organizace, které se nefakturuje, ale dělá se pro ni práce.** Inventura ukázala práci pro organizaci bez fakturace, která by jinak skončila v `~/Dev` mezi vlastními věcmi, odtržená od svého profilu. Kritérium je proto **fakturuje se jí, nebo se pro ni dělá práce**; `invoicing.md` má jen ta fakturovaná, takže `/invoicing` dál hledá na jediném místě. Osobní projekty, které se jen tematicky dotýkají nějaké organizace nebo akce, zůstávají v `~/Dev`. Organizace bez práce i bez fakturace zůstávají jen jako profil v `~/Context/Organizations/`.

**Revize 11. 10. 2026: samostatný skill `/client` nevznikne, klienta zakládá `/project` a složka se vrací na `~/Projekty`.** Klientská složka je repozitář s `CLAUDE.md`, gitem, autocommitem a `docs/`, tedy přesně to, co `/project` zakládá, a jeho režimy `create`, `adopt` a `update` sedí na klienta beze změny. Samostatný skill by je zdvojil a oba by se časem rozešly. Klient je proto **podmíněná větev `/project` podle umístění**: adresář přímo pod `~/Projekty` je klient a k běžnému založení přibude vyplnění profilu a `invoicing.md` podle koster a odkaz v `~/Context/Organizations/` a `Business/invoicing/`; adresář o úroveň níž je podprojekt, který profil neimportuje, protože ho dědí z rodičovského `CLAUDE.md`. Co se do klientských souborů píše, drží dál kostry v `~/Context`, `/project` je jen volá. Se zrušením `/client` padl důvod jména `~/Klienti` a uživatel zvolil `~/Projekty` kvůli shodě s adresou `projekty@…`. **Pojem zůstává „klient“ (klientská složka), `Projekty` je jen jméno adresáře**; „projekt“ dál znamená cokoliv, co zakládá `/project`. Zamítnuto `~/Klienti` s odůvodněním, že slovo „projekt“ ponese tři významy; uživatel to vědomě přijal.

**Klient znamená organizaci, pro kterou se pracuje, ať platí, nebo ne** (rozhodnuto 11. 10. 2026). Po rozšíření kritéria na neplacenou práci by se pojem dal číst jako „ten, kdo platí“; uživatel ho přesto ponechal v širším významu. Zamítnuto „organizace“ (shoda s `context/Organizations/`, ale uživatel chce slovo klient) a „zadavatel“ (druhé jméno vedle zavedeného). Fakturační význam nese `invoicing.md`, který má jen fakturovaný klient.

**Provedení přesunu do `~/Context` (11. 10. 2026).** Adresář se přesunul a odkazy přepsaly ve všech repozitářích v `~/Dev` včetně worktree větví, v `~/.claude` a v `~/Depot`; složky historie session dostaly nová jména. **Symlink `~/Dev/context` vědomě nevznikl:** zapomenutý odkaz má selhat viditelně, ne tiše dál fungovat. **Vědomě nepřepsáno:** archiv textů v `context/Archive/` (doslovné texty), reflogy, transcripty session a `~/.claude.json`, který si harness přepisuje sám za běhu. Větve bez vychekoutovaného worktree nesou starou cestu dál a dostanou novou až při sloučení s hlavní větví. **Poučení pro měření:** `grep` je v shellu Claude Code obalený `ugrep`em, který respektuje `.gitignore`, kdežto `/usr/bin/grep` započítá i ignorované adresáře harnessu – rozsah se proto měřil přes `git grep --untracked` po pracovních stromech.

**Klientská větev `/project` a navazující skilly (11. 10. 2026).** Rozhodnuto při jejím zavádění:

- **`/invoicing` hledá fakturační soubor jen v `~/Projekty/*/invoicing.md`**, bez přechodného záchytu v `context/Business/invoicing/`. Fakturovaní klienti se proto převádějí dřív, než poběží další fakturace. Zamítnut **dočasný záchyt** plného souboru v `Business/invoicing/` (dvě umístění, která by se musela pamatovat zrušit) i **procházení odkazů v `Business/invoicing/`** (odkaz by se stal nosným a klient se složkou, ale bez odkazu, by z fakturace tiše vypadl).
- **Každá klientská složka má profil**, u jednorázové zakázky klidně tenký. Kritérium v `context/Organizations/organizations.md` se tím mění na: každý klient, a k tomu organizace bez práce, u které je potřeba znát vnitřek nebo která se s něčím plete. Zamítnut profil jen podle dosavadního kritéria: klientská složka by měla dvě podoby a fakturační soubor stejně potřebuje lidi a kontakt.
- **Důvod, proč profil nebydlí v projektu, zůstává, mění se jeho provedení:** jedna organizace má víc projektů a všechny sdílejí jeden profil – dnes tím, že profil leží v klientské složce nad nimi a podprojekty ho dědí přes `CLAUDE.md` nadřazeného adresáře.
- **`/project adopt` přesouvá jen profil a fakturační soubor**, ne podprojekty z `~/Dev` a dokumenty z `~/Documents`. Přesun podprojektů je jednorázová migrace, ne opakovaný proces, a skill se na jednorázovou věc nezakládá (`skills/skills.md`, *Kdy vzniká skill*). Převod profilu a fakturačního souboru se naopak zopakuje pokaždé, když se z organizace s profilem stane klient.
- **Ruční postup přesunu podprojektů leží dočasně v `skills/project/migration.md`** (rozhodl uživatel 11. 10. 2026 po migraci prvního klienta). Skill ho sám nespouští, jen na něj z `client.md`, *Převod*, odkáže. Je to zapsaná zkušenost pro zbývající klienty – sloučení historie přes `git filter-repo`, přejmenování složek session logů, kontrakt jen v kořeni –, ne krok nastavení, takže předchozí bod platí dál. **Po dokončení migrace se smaže** spolu se všemi částmi `/project`, které slouží jen převodu starého stavu; zamítnuto začlenit postup do `client.md` natrvalo, protože by skill nafukoval postupem, který se už nikdy nepoužije.
- **Složka v `~/Projekty` vzniká, když je co v ní držet, a s fakturací nesouvisí** (rozhodl uživatel 12. 10. 2026). Kritérium jsou pracovní soubory, podklady k přípravě nebo poznámky k historii spolupráce – ne to, jestli a jak se fakturuje: přímé školení bez přípravy s ručně poslanou fakturou složku nemá, stejná obchodní domluva s chystanými podklady ji má a nefakturovaná zakázka ji má kvůli pracovním souborům. Jestli a jak se fakturuje, drží `invoicing.md` ve složce; klient bez složky se fakturuje ručně mimo `/invoicing`. Odučené běhy dál eviduje `context/Speaking/`. **Nahrazuje původní pravidlo z 11. 10. 2026**, že pořadatel se klientem nestává tím, že se mu fakturuje, a složku dostane, jen dělá-li se pro něj i jiná práce. Padlo při migraci na pořadateli, u kterého se předpoklad „i jiná práce“ ukázal jako mylný, a přesto o složku s fakturací stál: vazba složky na fakturaci byla falešná osa, protože to, co se fakturuje, nese fakturační soubor. Zamítnuto dál i doslovné čtení „každý fakturovaný dostane složku“ – složka zůstává na přání, ne povinnost.
- **Klientská složka se píše s velkým počátečním písmenem** (rozhodl uživatel 11. 10. 2026): jméno klienta, jak ho chce vidět na disku, kdežto slug – blok metadat, jméno souboru profilu, odkazy v `context/` – zůstává malými písmeny. Ve skillech se proto rozlišují zástupné symboly `<Client>` (složka) a `<client>` (slug). Slug se nesjednocoval se složkou, protože profily v `context/Organizations/` se tak jmenují a mění se jen s důvodem.
- **`~/Projekty` vznikla přesunem `~/Documents/Projekty`** (11. 10. 2026), kde už klientské složky ve stejném tvaru ležely; nezakládala se vedle nich nová. Složky historie session se přejmenovaly s ní a živé odkazy na starou cestu se přepsaly, historické záznamy ne.
- **`/serviceaccount` zapisuje evidenci účtů do profilu v klientské složce**, má-li ji organizace; `access.md` s metodikou zůstává v `context/Organizations/`, protože platí i pro organizace bez složky.
- **Revize 21. 10. 2026 (rozhodl uživatel): `~/Documents` už mimo Claude není.** V jeho podadresářích se Claude spouští nad osobními a soukromými aktivitami, takže jsou to projekty vedle `~/Dev` (vlastní projekty) a `~/Projekty` (klienti); mimo Claude zůstává jen `~/Downloads`. Na rozpor přišel `/end` v projektu přednášky `~/Dev/airestart2026`, jejíž slajdy `~/Documents` jako třetí místo pro projekty ukazují. Bod o osobní věci s projektem i dokumenty tím neplatí doslova: agenda bez projektu dál leží v `~/Documents`, ale projekt nad ní tam smí vzniknout taky.
- **Revize 27. 10. 2026 (rozhodl uživatel): `~/Dev` je `~/Projects`, `~/Projekty` je `~/Clients` a adresáře první úrovně `~/Context` a `~/Projects` začínají velkým písmenem** (`~/Context/Analytics`, `~/Projects/Eventoid`); hlouběji se jména nemění a víceslovná jména zůstávají, jak jsou (spojovníky, malá písmena uvnitř), o těch se rozhodne u konkrétních projektů. Projektová vrstva se tím jmenuje podle toho, čí věc to je, anglicky a jednotně: `~/Clients` pro klienty, `~/Projects` pro vlastní projekty, `~/Documents` pro osobní a soukromé – ten zůstává, protože je to systémový adresář macOS. Česká výjimka `~/Projekty`, obhájená výš jedním jménem s adresou `projekty@…`, tím padá: adresa je kanál pro sdílení přístupů, ne jméno složky, a uživatel dal přednost jazyku jednotnému s ostatními adresáři. Velké písmeno na první úrovni sjednocuje konvenci, kterou už měly klientské složky (`~/Clients/<Client>`). V `~/Context` se při tom testy přesunuly z `tests/` na kořen, aby podadresáře byly jen domény (`~/Context/CLAUDE.md`, *Výjimky z obecných pravidel*). **Provedení:** živé odkazy se přepsaly ve všech repozitářích včetně otevřených větví worktree, v rozcestnících kontejnerů, v `~/Depot` a v `CLAUDE.md` projektů v `~/Documents`; worktree opravil `git worktree repair`; složky historie session v `~/.claude/projects/` dostaly nová jména, aby je `/invoicing recover` a `--resume` našly; LaunchAgenty clockworku míří na novou cestu. **Vědomě nepřepsáno:** historické záznamy (`done.md`, `decisions.md` včetně předchozích bodů této sekce, `research/`, testovací fixtures, `Compose/_superpowers/`) a cesty k projektům, které na disku už nejsou (`~/Dev/rezervace` a podobně, včetně jejich složek historie session) – popisují, kde věci tehdy ležely. `~/.claude.json` se nepřepisoval ze stejného důvodu jako minule: přepisuje si ho harness sám a u existujících projektů nedržel nic víc než souhlas s důvěrou adresáři. Virtualenvy s absolutní cestou se opravily na místě a clockwork se přeinstaloval (`clockwork install`), protože cestu má zapečenou v podepsané spouštěcí aplikaci. Souhlasy průběžné kontroly jsou vázané na cestu, takže je po přesunu musel uživatel vydat znovu.
- **Revize 28. 10. 2026 (rozhodl uživatel): slug projektu je normalizované jméno malými písmeny se spojovníky a od jména adresáře se odpojuje.** Po přejmenování adresářů na velké počáteční písmeno přestalo platit „slug je adresář“: `/project` navrhoval slug ze jména adresáře a revize by hlásila rozpor u každého projektu. Slug zůstává v bloku metadat jako uložená normalizovaná podoba pro identifikátory a cesty a **podle něj se jmenuje repozitář** (`gh repo create <slug>`); adresář se řídí konvencí disku (`~/Projects/ChatGPT`, slug `chatgpt`) a smí se od slugu lišit. Klientská složka tím přestává být výjimkou – její slug malými byl dřív jediný, který se od adresáře lišil. **Zamítnuto – slug velkými jako kopie adresáře:** slug by ztratil normalizovanou podobu, kterou potřebují identifikátory, a GitHub i cesty by dostaly dvě různá psaní téhož jména. **Zamítnuto – slug zrušit:** na hodnotě dnes sice nic nestojí kromě názvu repozitáře, ale normalizovaná podoba se má mít kde vzít, a odvozovat ji pokaždé znovu z adresáře je odvození, které se rozejde. Existující projekty mají slug malými už dnes, takže se nic nepropisuje.
- **Revize 27. 11. 2026 (rozhodl uživatel): přednášky, školení a webináře leží ve `~/Speaking`, ne v `~/Projects/Speaking`.** Vystupování je pro uživatele samostatná hlavní větev činnosti vedle klientů, vlastních projektů a osobních dokumentů, ne jeden z vlastních projektů. První úroveň domovské složky je proto `~/Clients`, `~/Projects`, `~/Documents` a `~/Speaking`; `~/Speaking` je na rozdíl od ostatních tří sám repozitář, ne adresář repozitářů. Seznam všech repozitářů proto stojí na jediném místě, v odrážce *Všechny repozitáře* v `CLAUDE.md`, a skilly na něj odkazují: dřív měl každý skill vlastní výčet a přesun se doplňoval na sedmi místech. Zamítnut sdílený skript jako zdroj výčtu – seznam čte hlavně model v textu skillu a globální `CLAUDE.md` má v kontextu vždycky; jedinou smyčku v shellu hlídá test. Odkazy na starou cestu se přepsaly ve všech repozitářích včetně záznamů v `done.md` a `sources.md` (jsou to ukazatele, ne doslovné doklady), složka historie session se přejmenovala na `-Users-honza-Speaking` a v `~/.claude.json` se přejmenoval klíč projektu. **Souhlas průběžné kontroly se vydal znovu** (`hooks/verify.sh --allow`) a starý odvolal: váže se na cestu ke `.git`, takže přesunem repozitáře propadne – změnou kontraktu ne. **Vědomě nepřepsáno:** transcripty, `file-history`, zálohy `~/.claude.json`, reflogy a doslovně převzaté znění rozhodnutí ve `~/Speaking/decisions.md`. Symlink na starou cestu nevznikl ze stejného důvodu jako u `~/Context`. Zamítnuto ponechat projekt v `~/Projects` (zařazení mezi vlastní produkty a nástroje neodpovídá tomu, jak uživatel svou práci člení) a `~/Projects` přejmenovat či rozdělit (ostatní vlastní projekty tam patří dál).
- **Revize 7. 12. 2026 (rozhodl uživatel): cvičné projekty pro školení, streamy a experimenty leží v `~/Demo`.** Ukázky se dosud dělaly nad skutečnými projekty, takže se na školení a streamu sahalo do `~/Clients`, kde se ukazovat nesmí nic. `~/Demo` je uspořádaný jako `~/Clients` – jeden adresář na vymyšleného klienta nebo cvičný projekt – a platí v něm jediné kritérium: co tam leží, je buď připravené na ukázku, nebo se smí rozbít. Člení se tím podle účelu, ne podle toho, čí věc to je; vlastní experiment, který přeroste v projekt, se přesune do `~/Projects`. **Co se v `~/Demo` nesmí ztratit, má originál jinde** (rozhodl uživatel): demo s připraveným obsahem má originál, typicky v `~/Projects`, ve kterém se demo dál rozvíjí, a po rozbití se z něj obnoví novou kopií. Kopie se tak smí na školení měnit a ničit bez ohledu na to, kolik práce v ní je. Složka založená rovnou na zničení originál nepotřebuje. **Patří do výčtu *Všechny repozitáře*** (rozhodl uživatel), aby dema držela krok s konfigurací; cenou je, že hromadný přepis změní i připravený stav dema, takže záměrně zastaralý stav se před přepisem musí chránit ručně. **`/project` v něm zakládá i vymyšleného klienta** (rozhodl uživatel), aby šla klientská složka ukázat celá – profil, jeho import, podprojekty. Klientská větev přitom vynechává všechno, co sahá mimo složku: odkazy v `~/Context`, převod profilu a volání Fakturoidu a Clockify (`skills/project/client.md`, *Cvičný klient*). Zamítnuto: povolit klientskou větev v `~/Demo` beze změny (vymyšlená firma by skončila v `~/Context/Organizations/` mezi skutečnými) a v `~/Demo` jen běžné projekty (klientskou složku by nešlo na školení předvést). **Jméno:** `Demo`, protože i experimenty jsou většinou příprava na školení. **Zamítnuto:** `Sandbox` (na školení o Claude Code se plete s jeho izolací příkazů), `Playground` (zamítl uživatel), `Lab` a `Labs` (zní jako vážný vývoj, ne hraní a předvádění), `Dojo`, `Sim`, `Props`, `Sketchbook` (potřebují vysvětlení, které `Demo` nepotřebuje).

### Přerušení průchodu frontou jde vždycky přes `/break`, ne přes běhový soubor

**Rozhodnuto 11. 10. 2026.** Na hlášku o prahu kontextu uprostřed `/oponent` session doporučila `/end` → `/clear` → `/oponent`, který „naváže na uložený běh“ v `.claude/run/oponent.json`. Správně měla nabídnout `/break` → `/end` → `/clear` → `/continue`, jak to říká `skills/handoff.md`, *Přerušení dlouhého průchodu*. Běhový soubor nese stav položek, ne kontext kolem nich – doporučení, varianty a návaznosti by s `/clear` zmizely.

**Proč se to stalo – tři místa sváděla jinam:** hláška hooku `handoff.py` byla nejkonkrétnější pokyn v kontextu a jmenovala jen `/end` a novou session; *Práh kontextu* v `handoff.md` neodkazoval na kapitolu o přerušení průchodu a tabulka řetězců měla u přerušeného průchodu řetěz bez `/break`; Fáze 0 skillů `/oponent`, `/review` a `/audit` nabízela navázání z běhového souboru jako rovnocenný druhý mechanismus.

**Rozhodnutí:** hook jmenuje obě větve, protože nepozná, jestli běží průchod frontou. Tabulka řetězců začíná u přerušeného průchodu `/break`. `skills/skills.md`, *Běhový stav*, říká, že běhový soubor není cesta k navázání, kterou se přerušení doporučuje; `/break` do něj zapíše klíč `interrupted` a skill na startu podle něj rozliší, jestli je autoritou zápis v `docs/todo.md`, nebo jen běhový soubor po běhu ukončeném bez `/break`. Hlídají to testy hlášky hooku a řádku tabulky.

**Zavržené:** zrušit navázání z běhového souboru úplně – kompaktace nebo zavřené okno uprostřed průchodu `/break` neprojdou a soubor je pak jediné, co zbylo. Naučit hook poznat průchod frontou podle existence souboru v `.claude/run/` – soubor vzniká až na konci sběru a `/attack` ho má i bez fronty, takže by hlásil špatnou větev.

### Skill `/cleanup` se jmenuje `/end`

**Rozhodnuto 11. 10. 2026.** Skill, který na konci session zapisuje dohody a probírá nevypořádaná témata, se přejmenoval z `/cleanup` na `/end` – jméno teď říká, kdy se pouští, ne co dělá uvnitř. Přejmenování prošlo všechny soubory včetně historie (`done.md` s řádky průchodů, `decisions.md`, `todo.md`), protože skill v `done.md` hledá svůj minulý průchod podle jména a starý řádek by nenašel. Stejně se přepsaly všechny projekty v `~/Dev` včetně worktree větví.

**Vědomě zůstalo staré slovo** jen tam, kde je předmětem sám řetězec: poučení o hledání v transcriptu (slovo „cleanup“ ze seznamu skillů v systémovém promptu) a doslovná citace uživatele v `done.md`. Dál `cleanupPeriodDays` v `settings.json` a soubor `.last-cleanup`, které patří harnessu Claude Code, a zprávy starých commitů s předponou `cleanup:`.

### Převod profilu v `/project` zůstává, převod fakturačního souboru ne

**Rozhodnuto 12. 10. 2026** při úklidu `/project` po migraci struktury disku. Úkol zněl vyhodit všechno, co slouží jen převodu starého stavu, a jmenoval mezi tím i *Převod* v `skills/project/client.md`. Převod má ale dvě poloviny s různou budoucností:

- **Profil zůstává.** Organizace, pro kterou se nepracuje, má legitimně jen profil v `~/Context/Organizations/` (`client.md`, *Rozpoznání*) – takových je dnes pět. Začne-li se pro ni pracovat, dostane složku a profil se do ní přesouvá; to není pozůstatek migrace, ale běžný přechod, který přijde znovu.
- **Fakturační soubor ne.** Plný soubor v `~/Context/Business/invoicing/` dnes nemá nikdo a vzniknout nemůže – `/invoicing` čte jen `~/Projekty/*/invoicing.md` a klientská větev `/project` ho zakládá rovnou ve složce. Totéž platí o cestách mimo složku v poli *Projekty* a o přesunu projektů z `~/Dev` (`migration.md`): organizace bez práce nemá projekty, které by se přesouvaly.

**Zavrženo:** smazat *Převod* celý – při první organizaci, která ze „známé“ přejde na „klienta“, by se profil zakládal znovu vedle starého. **Ponechaná pojistka:** krok 9 `SKILL.md` dál doplní chybějící import pravidel autocommitu, ačkoli ho na disku dnes nikde nechybí – rozbitý přepínač může vzniknout i ručním zápisem, ne jen starou verzí.

### Norma skillů se vynucuje bez seznamu výjimek

**Rozhodnuto 12. 10. 2026** (uživatel) při úklidu pozůstatků převodu starého stavu. `tests/test_skills.py` držel seznam `MIGRATION` – skilly, které ještě nesplňovaly normu `skills/skills.md`, test u nich mlčel a hlídal, že se seznam jen zkracuje. Od 15. 9. 2026 byl prázdný a zůstával schválně jako připravené místo pro příští zpřísnění normy. **Smazán i se dvěma testy kolem něj a třemi místy v `/skill`:** skill mimo normu dnes shodí `test_skills_match_standard` bez výjimky a zpřísnění normy se dorovnává ve stejné změně. **Zavrženo:** nechat prázdný seznam – mechanismus, který se možná jednou použije, nafukuje test i skill a jeho obnova je na pár řádků. Bude-li zpřísnění příliš velké na jednu změnu, vrátí se seznam s ním, ne předem.

### Jméno klienta, které proniklo do veřejné historie, se z ní nevymazává

**Rozhodnuto 12. 10. 2026** (uživatel) při `/end`. Jméno klienta a jeho podprojektu se dostalo do souborů veřejného repozitáře v rozporu s *Výjimkami z obecných pravidel* v `.claude/CLAUDE.md`: do položky `todo.md`, odtud do tří commitů s opravou `/continue` a už dřív do měření v `skills/invoicing/recover.md`. Ze sledovaných souborů je pryč (commity `a7280d4` a `543610a`), v historii zůstává. **Důvod:** přepis historie (`git filter-repo` a force push) by změnil hashe všech commitů od prvního výskytu, a na ty odkazují záznamy průchodů v `done.md` a rozhodnutí tady; jméno navíc už veřejné bylo a přepis ho z cizích kopií nevymaže. **Zavrženo:** přepsat historii. Ochranou je pravidlo psát úkoly bez jména klienta už při zápisu – oprava po pushi umí jen soubory, ne historii.

### Vysvětlení na žádost smí následovat dialog; zakázané je vysvětlení jen v myšlení

**Rozhodnuto 13. 10. 2026.** Dopoledne téhož dne vzniklo pravidlo „vysvětlení, o které si uživatel řekl, je samostatná odpověď bez dialogu – delší text před dialogem umí zapadnout“. Rozbor patnácti případů z jednoho dne, kdy uživatel otázce v dialogu nerozuměl, ukázal jinou příčinu: v devíti z nich před dialogem **žádný viditelný text nebyl** a vysvětlení existovalo jen v bloku myšlení, který uživatel nevidí. Uživatel pak citoval souhrn myšlení „vysvětlil jsem…“ a ptal se, kde to vysvětlení je. Text tedy nezapadl, nevznikl. Kde vysvětlení opravdu stálo v odpovědi a dialog za ním, odpověděl uživatel napoprvé.

**Rozhodnutí:** pravidlo v `standards/rules.md`, *Ptej se postupně, ne všechno najednou*, říká, že kontext i vysvětlení patří do textu odpovědi, ne do myšlení, a že po napsaném vysvětlení smí dialog hned následovat.

**Zamítnuto – nechat zákaz dialogu a udělat výjimku jen pro `/explain`:** léčil by se příznak, který s příčinou nesouvisí, a mimo skill by uživatel místo výběru z variant musel psát odpověď. Uživatel výslovně chce po vysvětlení zpátky dialog, protože výběr je pohodlnější než psaní.

**Doplněno 4. 11. 2026 – pravidlo samo nestačilo, vynucuje ho hook u každé otázky.** Kontrola kontextu ve `hooks/findings-guard.py` byla od 3. 11. 2026 vypnutá, aby se ukázalo, jestli pravidlo stačí samo. Neukázalo: v session založených po jeho zavedení šlo 15 z 25 otázek průchodu nálezy a 81 ze 142 ostatních otázek bez jediného textového bloku v odpovědi. Oba starší doklady „zkráceného textu“ (19. a 28. 10. 2026) i případ textu „spolknutého“ před agentem na pozadí (27. 10. 2026) byly odpovědi bez textu, rozhraní nic nezkracuje. **Rozhodnutí (uživatel):** hook hlídá každou otázku přes `AskUserQuestion` – u průchodu nálezy chce titulní řádek `[N/celkem]`, u ostatních aspoň jeden neprázdný text od poslední zprávy uživatele nebo odpovědi z dialogu; výsledek jiného nástroje odpověď nekončí, protože text před zápisem do `todo.md` uživatel vidí. **Zamítnuto:** hlídat jen průchod nálezy a jinde se spoléhat na pravidlo – měření ukázalo, že mimo průchod je díra větší; rozhodnutí odložit do `todo.md` – data už byla; smazat kontrolu – bylo by to proti kritériu revize, které padlo předem. Opisy pravidla v 16 skillech zůstávají, protože podmínka jejich odebrání (pravidlo v `rules.md` a `findings.md` stačí) se nesplnila.

**Doplněno 5. 11. 2026 – kontrola kontextu i všechny pokusy obejít spolknutý text se ruší.** Text, který session napíše nad otázku, se umí v harnessu změnit na blok myšlení: v transcriptu pak stojí jen souhrn toho textu jako `thinking` a rozhraní ho zobrazí stejnou tečkou jako odpověď, takže to vypadá, že text je. Hook to detekoval správně, ale opravit to nešlo: zamítnutá otázka se při opakování spolkla znovu a fígl s voláním `true` v Bashi mezi textem a dialogem v jiné session selhal stejně (text před Bashem skončil v myšlení). Je to chyba harnessu, ne pravidla ani modelu, který by ji mohl obejít. **Rozhodnutí (uživatel):** kontrola kontextu z `hooks/findings-guard.py` mizí včetně čtení transcriptu, testů a řádků v `standards/bypass.md`; z `standards/rules.md` mizí věty o tom, že text se nemá formulovat v myšlení, a jejich opisy z 16 skillů i z `/explain`. Zůstává pravidlo, že nad otázkou stojí kontext, a ptaní přes `AskUserQuestion` – nepochopí-li uživatel otázku, doptá se. Hook dál hlídá tvar `header` u otázky na nález, který se spolknutým textem nesouvisí. **Zamítnuto:** fígl s Bashem v pravidle i v hlášce hooku – selhal; po zamítnutí se ptát jen textem bez dialogu – ztrácí varianty a řeší chybu harnessu na straně uživatele; opravit díru, kdy hook po zamítnutí započítal starší text z téže odpovědi – bezpředmětné se zrušením kontroly. **Vyvrácená domněnka:** „hook nefunguje, protože text nad otázkou stojí“ – nestál, viditelná tečka byla souhrn myšlení. Vrátit kontrolu má smysl, až harness přestane text nad dialogem měnit na myšlení.

### Pracovní adresář se přes `/clear` přenáší pokynem v kontextu, ne přepnutím

**Rozhodnuto 13. 10. 2026.** `/clear` vrací session do adresáře, ve kterém se `claude` spustil. Když se mezitím přesunula do worktree větve, nová session o ní neví a status line, který jen vypisuje `workspace.current_dir` od Claude Code, ukazuje kořen projektu. Úvodní záhlaví po `/clear` sice ukazuje ještě adresář větve, ale to se podle všeho vykreslí dřív, než se adresář vrátí.

**Rozhodnutí:** hook `hooks/workdir.py` si na `Stop` uloží `cwd` pod klíč záložky terminálu (`ITERM_SESSION_ID`, `TERM_SESSION_ID`) a na `SessionStart` s `source: clear` vloží nové session pokyn přepnout se zpátky. Pokyn je **podmíněný**: nezačíná-li první zpráva zjevně jiné téma. Po `/clear` se totiž často začíná nové téma a slepé přepnutí by ho poslalo do cizí větve.

**Zamítnuto:**
- **Skutečné přepnutí adresáře hookem** – hook pracovní adresář session změnit neumí, takže přepnutí musí udělat model.
- **Klíč podle projektu nebo session** – ID session se při `/clear` mění a klíč podle projektu by spojil dvě záložky nad týmž repozitářem. Bez proměnné záložky hook proto mlčí.
- **Jen spouštět `claude` rovnou ve worktree** – to nepomůže, když větev vznikne až v běžící session, a to je běžný případ.

### `/explain` jako oprava na vyžádání vedle pravidel prevence

**Rozhodnuto 13. 10. 2026.** Pravidla *Krátkost neruší kontext*, *Interní značky ven nepatří* a *Před otázkou stojí v textu odpovědi kontext* v `standards/rules.md` měla zabránit otázkám, kterým uživatel nerozumí. Za jeden den jich přesto v jednom projektu bylo patnáct: odkaz na nenapsanou věc („z jakého náhledu?“), nevysvětlená zkratka (BEM, `ops_`), slovo ve významu známém jen z dokumentace („mail se nabízí“), chybějící dnešní stav, varianty popsané jen mechanikou a vysvětlení, které zůstalo v myšlení.

**Rozhodnutí:** skill `/explain`, který uživatel zavolá místo věty „nerozumím“. Postup – co v původním textu hledat, stavba vysvětlení na jednom příběhu, varianty přehrané na něm, otázka znovu dialogem – se načítá jen při zavolání. Prevence zůstává v `rules.md`.

**Zamítnuto – rozepsat postup do `rules.md`:** stál by kontext v každé session, i v těch, kde se nic nevysvětluje, a prevenci by to nezlepšilo, protože ta už v pravidlech je a selhává při psaní, ne pro nedostatek návodu.

**Zamítnuto – srovnávací běh bez skillu:** nahradilo ho patnáct skutečných selhání z transcriptů, která jsou lepším podkladem než uměle navozená situace. Nastavení `description` se neměřilo – jméno se nekryje s žádným jiným skillem.

### `/explain` rozlišuje opakované vyvolání po mezipráci a hned za sebou

**Rozhodnuto 13. 10. 2026** (uživatel) při revizi skillu po session, ve které selhal dvakrát za sebou. Uživatel ho po vyvrácení mylného faktu zavolal znovu, aby dostal **totéž vysvětlení s opravou** a nemusel se vracet nahoru a filtrovat, co z něj platí; dostal místo toho čísla kapitol a citace a napotřetí otázku „čemu nerozumíš“. **Rozhodnutí:** opakované vyvolání po mezipráci zopakuje totéž vysvětlení ve stejné podobě se změnou řečenou jednou větou; hned za sebou znamená, že předchozí nezabralo, a začne se znovu jinak – nikdy přidáním přesnosti. Zákaz odkazů na neviděné výslovně zahrnuje čísla kapitol, bodů a citace; otázka „čemu nerozumíš“ se nepokládá, když je jasné, co se vysvětluje. Dál: tvrzení od subagenta se ověřuje u zdroje dřív, než se na něm postaví příběh (mylný fakt z oponentury v téže session), a padne-li tím podklad otázky, ptá se na to, co z ní zbylo; skill se spouští i odpovědí v dialogu, kde ho harness nevloží; odpověď na znovu položenou otázku zpracuje skill, jehož frontu `/explain` přerušil. **Zamítnuto – opakované vyvolání vždy brát jako „zkus to jinak“:** po mezipráci uživatel chce stabilní text, na který je zvyklý, ne nový. **Bezpředmětné – rozpor s pravidlem o samostatné odpovědi bez dialogu:** pravidlo zrušilo rozhodnutí *Vysvětlení na žádost smí následovat dialog* výš; revizní agent četl starší znění.

### `/clauding` měří čas v Claudovi nad společným proudem událostí a sdílí jádro s `/invoicing recover`

**Rozhodnuto 13. 10. 2026** (uživatel) při zakládání skillu `/clauding`. Otázka zněla, kolik času se strávilo v Claude Code, a měřeno je **čas v Claudovi, ne čas u klávesnice**: čekání, než Claude doběhne, se počítá. Metodika se ladila nad daty, ne od stolu. Výsledná pravidla drží `skills/clauding/SKILL.md`, *Metodika*, a provádí je `skills/timeline.py`.

**Co bylo k dispozici:** transcripty sessions od 6. 8. 2026 (starší smazal výchozí třicetidenní úklid, dnes je `cleanupPeriodDays` na 1825), `history.jsonl` s prompty od 2. 4. 2026 a git. `stats-cache.json` nese jen počty zpráv za den, čas z něj vyčíst nejde.

**Měření, na kterých rozhodnutí stojí:**

- Mezery nad 15 minut uvnitř Claudovy odpovědi byly skoro všechny **čekání na odpověď v dialogu** – 392 mezer, dohromady 857 h. Započtené jako Claudova práce by výsledek znehodnotily.
- Všech 13 dlouhých mezer u příkazů v popředí přesahovalo timeout příkazu, šlo tedy o čekání na schválení, ne o běh.
- Všechny záznamy s časem dávají o 2,5 % víc než výběr promptů, odpovědí a výsledků nástrojů (441,7 h proti 430,7 h). Osamocené záznamy navíc jsou příkazy harnessu, hooky startu session a shrnutí po návratu – doklady pobytu v Claudovi.
- Sessions z `claude -p` daly 2,8 h a všechny leží uvnitř času interaktivních sessions; na výsledku nemění nic.
- Claudova práce víc než 30 minut od poslední interakce uživatele tvoří 0,4 h z 415 h.
- Den s 16,7 h (2. 9.) má interakce v každé hodině – je to skutečná práce, ne artefakt.

**Rozhodnutí:** události ze všech sessions se slijí do jednoho proudu; událostí je každý záznam s časem včetně subagentů a `claude -p`; mezera do 20 minut se počítá, delší je pauza; příkaz v popředí se započte do výše svého timeoutu; vlastní commit je událost, jen když leží do 20 minut od aktivity v Claudovi. Den, pro který chybí transcript, se spočte jen z promptů v `history.jsonl` a commitů a vynásobí koeficientem, který se při každém běhu měří na dnech s oběma sadami dat (uživatel). Výpis po dnech, týdnech nebo měsících, výchozí měsíce přes celou historii, se součtem, průměrem na kalendářní i aktivní den a se zajímavostmi.

**Společné jádro s `/invoicing recover`:** `recover` skládal bloky práce ze stejných transcriptů vlastním skriptem a vlastními pravidly. Uživatel rozhodl, že otázka „kolik času v tom bylo“ má jednu odpověď: práh je společných 20 minut, blok bez promptu se počítá v obou a obě strany berou proud událostí z `skills/timeline.py`. Liší se jen tím, co se do proudu pouští – `recover` projekty jednoho klienta a commity jako stopu práce i mimo Clauda, `/clauding` všechno a commity jen u aktivity v Claudovi. Převedený `activity.py` dal nad zářím pro `~/.claude` tytéž bloky jako původní (148 bloků, 6 411 minut).

**Zamítnuto:**

- **Mezery v každé session zvlášť a pak sjednocení.** Při práci ve dvou oknech střídavě má každé okno samé pauzy a nezapočte se nic, ani po sjednocení (uživatel).
- **Práh 15 minut** z ohybu křivky pauz – nahradily ho společné 20 minuty, aby `/clauding` a `recover` počítaly stejně (uživatel).
- **Jedno pravidlo bez rozlišení nástroje** – uživatel chtěl odlišit běh příkazu od čekání na schválení; v datech na to je opora v timeoutu.
- **Jen vybrané typy záznamů** – to byla odpověď na „čas u klávesnice“, kterou uživatel zrušil.
- **Vynechat `claude -p`** – úvaha o měřicích bězích se ukázala jako zbytečná, na výsledku nic nemění.
- **Pevné datum 5. 8. jako hranice odhadu** – hranici určí data sama podle promptů bez transcriptu, a pokryje to i díru uprostřed.
- **Den jako odhad při jakémkoliv promptu bez transcriptu** – `/resume` nebo `exit` v session, která nic nezapsala, by udělal odhad z celého dne; z 5 517 promptů za září a říjen jich takových bylo 92.
- **Zvláštní pravidlo pro Claudovu práci bez návratu uživatele** – 0,4 h z 415 h nestojí za pravidlo.
- **Commity bez omezení** – staré repozitáře posunuly začátek historie do roku 2024, kdy Claude nebyl.

**Vědomě nepokryto:** dny se dělí podle pražského času napevno; rozložení podle hodiny dne a nejdelší blok se počítají jen z dnů bez odhadu; commity se hledají jen v repozitářích, ve kterých kdy běžela session. Srovnávací běh bez skillu se nedělal – jádro je skript a selhání agenta bez něj ukázala sama session, ve které skill vznikl (mezery po sessions, čekání na dialog jako práce). Ladění `description` se neměřilo – jméno se nekryje s žádným jiným skillem.

### Číslování položek v průchodu: `celkem` je počet otázek a přehled je očíslovaný

**Rozhodnuto 16. 10. 2026** (uživatel) po běhu `/consistency` v jiném projektu, kde session vypsala „Nález 2:“ v běžné větě a do `header` dala název tématu místo `Nález N/celkem`. Norma ve `skills/findings.md` přitom tvar předepisovala; chyběla jí jen definice, z čeho se `celkem` počítá, `/review` povoloval zkrácený `header` a `/learn` u rozporů číslování neměl vůbec.

**Rozhodnutí:** `celkem` je počet položek, na které se v průchodu ptá (číslo „zbývá na rozhodnutí“ z přehledu), `N` jde od 1 bez mezer; přibude-li položka za běhu, `celkem` se zvedne a řekne se to. Přehled pod tím číslem vypíše položky na rozhodnutí očíslované týmiž čísly. `header` je všude `Nález N/celkem`, respektive `Položka N/celkem`, bez zkrácení. `/learn` přebírá u rozporů tvar a číslování, volby si nechává vlastní.

**Zamítnuto:** `celkem` jako všechny nálezy včetně oprav bez ptaní – číslo by sedělo s přehledem, ale v průchodu by mělo mezery (2/28, 7/28) a neříkalo by, kdy průchod skončí. Zkrácený `header` `N/celkem` povolený všude – `Nález 12/34` se do doporučených dvanácti znaků vejde, zkrácení nic neřeší a rozbíjí jednotný tvar. Celá norma nálezů pro rozpory v `/learn` včetně záchytných voleb – „neopravovat“ rozpor znamená nechat v bázi dvě pravdy. Přehled jen s počty podle závažnosti – uživatel do průchodu šel naslepo a na položku nešlo předem odkázat.

**Doplněno týž den (uživatel, v `/end`):** norma bez mechanismu se minula právě v běhu, který rozhodnutí vyvolal, takže vzniklo vynucení hned. `PreToolUse` hook `hooks/findings-guard.py` nad `AskUserQuestion` pozná otázku na položku podle záchytné volby (*Neopravovat*, *Zapsat do backlogu*, *Bezpředmětné*) a zastaví ji, nemá-li `header` tvar `Nález|Položka N/celkem`. *Zapsat do todo* signálem není, protože ho nabízí i hromadná otázka `/oponent` nad nízkými nálezy. **Zamítnuto:** poznávat průchod podle běžícího skillu z transcriptu – tytéž skilly kladou i otázky, které položkou nejsou (rozsah, výběr výstupů), a poplach nad nimi by hook vyřadil z provozu. Co hook nevidí (titulní řádek v textu, správnost `celkem`, otázku bez záchytných voleb), eviduje `standards/bypass.md`.

### Panel `/review` a `/oponent` se na nástroj `Workflow` nepřevádí

**Rozhodnuto 19. 10. 2026**, uzavírá úkol z 25. 9. 2026. `Workflow` je vestavěný nástroj Claude Code, který skriptem v JavaScriptu deterministicky orchestruje subagenty (`agent()`, `parallel()`, `pipeline()`); ukázka v jeho dokumentaci je doslova panel hledisek s ověřením každého nálezu, tedy Fáze 2 a 3 `/review` a panel `/oponent`. Posouzeno z referenční dokumentace `workflow-authoring` a schématu nástrojů, ne zkušebním během.

**Proč ne – slibované zisky se rozplynuly:**

- **Effort pro každého agenta** byl jediný zisk, který zavíral doloženou mezeru. Mezitím ho umí i nástroj `Agent` parametrem `effort`, takže se zavřel bez workflow.
- **Průběžné ověřování přes `pipeline()`** nepomůže: `/review` i `/audit` před ověřením deduplikují nálezy napříč celým panelem, a to je bariéra z podstaty věci.
- **Stropy počtu agentů a tvar nálezu vynucený schématem** by byly mechanismus místo věty, ale ani jedno nemá doložené selhání – strop se nikdy nepřekročil a vadný tvar nálezu se nezapsal.
- **Úspora kontextu je skutečná** (vyvrácené nálezy a verdikty ověřovatelů by do hlavní session nepřišly), řádově desítky kB na běh – znatelná, ne rozhodující.

**Cena proti tomu:** druhý artefakt vedle `SKILL.md` (skript, jehož syntaxi dnes žádná kontrola v kontraktu příkazů neověřuje), závislost na čerstvém nástroji a nevyzkoušené riziko, že vestavěné `/code-review` a `/security-review`, které `/review` volá uvnitř panelu, v agentovi workflow nepoběží (*Hloubka delegace je jedna*). Obnovení běhu přes `resumeFromRunId` je navíc jen v téže session, takže `.claude/run/review.json` by zůstal tak jako tak.

**Zamítnuté varianty:** převod rovnou (cena bez doloženého zisku) a zkušební běh jedné `/review` přes workflow (měřil by hlavně úsporu kontextu, o které se ví, že je menší než rozhodující).

**Kdy se k tomu vrátit:** doloží-li se, že agent panelu vrátil nález ve vadném tvaru nebo skill překročil strop agentů; naroste-li panel tak, že úspora kontextu začne rozhodovat; nebo přibude-li skill, jehož panel ověřuje bez deduplikace, takže by `pipeline()` opravdu zkrátil běh.

### Vlastní typy agentů zůstávají malými písmeny, i když `Explore` a `Plan` mají velké

**Rozhodnuto 19. 10. 2026** (uživatel). Podnět: v seznamu typů agentů vypadá nejednotně, že vestavěný `Explore` začíná velkým písmenem a vlastní `reader` a `researcher` z `agents/` malým.

**Proč se nesjednocuje:** dokumentace Claude Code pro pole `name` subagenta předepisuje „Unique identifier (lowercase, hyphens/numbers only)“ (code.claude.com/docs/en/sub-agents), takže `name: Reader` by bylo mimo specifikaci a mohlo by tiše přestat fungovat s kteroukoli verzí. A vestavění agenti sami jednotní nejsou: velké písmeno mají jen `Explore` a `Plan`, kdežto `general-purpose`, `claude-code-guide` a `statusline-setup` jsou malými. Přejmenování by nic nesjednotilo, jen přesunulo dva typy do menšiny.

**Zamítnuto:** přejmenovat `reader` a `researcher` na velké (proti specifikaci, nesjednotí); přepsat vestavěný `Explore` vlastním souborem s malým jménem (vestavěné typy se přejmenovat nedají, jen zastínit, a tím by se ztratily jejich vestavěné instrukce a údržba by přešla na nás); přejmenovat bez ohledu na cenu – zmínky jsou zhruba ve třiceti souborech a v seznamu `AGENT_TYPES` v `tests/test_skills.py`.

**Kdy se k tomu vrátit:** změní-li Claude Code pravidlo pro jména subagentů, nebo sjednotí-li jména vestavěných typů.

### `/download` plní frontu clockworku a zápis drží skript, ne model

**Rozhodnuto 21. 10. 2026** (uživatel). Podnět: návrh úlohy `download` v clockworku rozhodl, že seznam `~/Downloads/downloads.md` plní kdokoliv zvenku a clockwork ho jen odbavuje; rozbalení složky na Google Drive a určení cílové složky tím zbylo na samostatný skill.

**Co platí:** cílovou složku určuje argument, jinak jméno rozbalené složky na Drive, jejíž podsložky se zrcadlí jako `## Složka/Podsložka`; samostatný soubor jde do kořene `~/Downloads`. Jméno za šipkou se píše jen na pokyn uživatele – jinak ho clockwork vezme ze zdroje a jméno se určuje na jednom místě. Duplicita je normalizovaná adresa kdekoliv v seznamu, čekající i stažená; znovu se přidá jen výslovně. Dokumenty Google a složky mimo Drive se nezapíšou, jen vypíšou – do seznamu jde jen to, co clockwork opravdu stáhne.

**Proč skript:** normalizace adres, hledání duplicit, zařazení pod nadpis a atomický zápis mají jedinou správnou cestu a clockwork soubor čte i odškrtává souběžně, takže napůl zapsaný soubor by přečetl jako kratší seznam. `skills/download/add.py` přebírá tvar řádku a normalizaci z clockworku a `tests/test_download.py` ověřuje, že zapsaný seznam přečte parser clockworku stejně (přeskočí se, když clockwork na disku není).

**Zamítnuto:** navrhovat cílovou složku podle obsahu nebo se na ni pokaždé ptát (otázka navíc v každém běhu bez přínosu proti jménu složky); psát vždy jméno ze zdroje za šipku (jméno z cesty adresy bývá horší než to, které clockwork zjistí z hlavičky); blokovat duplicitu jen v téže složce nebo jen čekající (opakovaně vložená složka by se stáhla podruhé); rozbalovat i výpisy adresářů na webu (každý typ stránky se chová jinak a výsledek nejde ověřit); srovnávací běh bez skillu (selhání, která by stálo měřit, nese skript a jeho testy).

**Ověřeno týž den:** konektor vidí do Sdílených disků; složku jiného Google účtu (odkaz s `/u/2/`) nevidí, dokud se nenasdílí účtu konektoru. Clockwork se v tomhle repozitáři smí jmenovat (`.claude/CLAUDE.md`, *Výjimky z obecných pravidel*).

### Session končí jedním ze tří uzavíracích skillů: `/end`, `/merge`, `/break`

**Rozhodnuto 21. 10. 2026.** Na konci session si uživatel musel pamatovat řetěz: `/end` před `/merge`, `/end` za `/break`, a teprve pak `/clear`, `/compact` nebo `/exit`. Řetěz se pamatuje právě ve chvíli, kdy už člověk myslí jinde, a vypadne z něj vždycky úklid.

**Rozhodnutí:** uživatel volí jen jeden ze tří skillů podle stavu práce – `/end` (práce pokračuje, nebo bez větví), `/merge` (větev je hotová), `/break` (práce je rozdělaná) – a po něm vestavěný příkaz. Úklid session je v každém z nich: `/merge` pouští `/end` jako svou *Fázi 1*, `/break` jako *Fázi 4* před závěrem. Volaný `/end` vynechává blok *Kudy dál*, protože odpověď uzavře volající skill. `/end` už `/merge` nevolá, jinak by vznikla smyčka `/end` → `/merge` → `/end`; merge jen nabídne odrážkou, a to ne po `/break`. Tabulku řetězů drží `skills/handoff.md`, odrážky hlídá `tests/test_skills.py` (`exits_without_closer`, `redundant_end`).

**Pravidla uvnitř `/merge`:**
- **`/end` stojí první, před natažením `main`.** Je dlouhý a ptá se. Uprostřed by roztáhl okno mezi natažením `main` a mergem do něj a skoro jistě vynutil další kolo. Co zapíše na začátku, projde stejným řešením konfliktů jako zbytek práce. **Zamítnuto – `/end` až po vyřešení konfliktů:** jeho jedinou výhodou bylo, že by zapsal i obsahové rozhodnutí z konfliktu. To teď zapisuje `/merge` sám do `decisions.md` ve větvi, ještě než pustí kontrakt.
- **Přeskočí se,** když se slučuje jiná větev, než na které session stojí (ta měla úklid ve vlastní session), nebo když už tahle session řádek `/end` v `done.md` má a od něj se nepracovalo.
- **Merge pokračuje jen po hotovém verdiktu `/end`.** Jinak by do hlavní větve šla práce s nedopsanou dokumentací.

**Reviduje tři dřívější rozhodnutí:**
- *Merge je samostatný krok, ne fáze `/end`* – `/merge` zůstává samostatný, ale už ho nenabízí `/end` voláním. Naopak `/merge` volá `/end`.
- *Každý odchod ze session začíná `/end`, bez podmínky* – bezpodmínečnost úklidu platí dál, jen ho místo uživatele pouští uzavírací skill.
- *Necommitnutou rozdělanou práci po `/break` commituje `/end`* – tamní zamítnutí „`/break` pouští `/end` sám“ padá. Námitka, že `/end` se ptá, když uživatel odchází, neobstála: uživatel ten `/end` pouštěl stejně hned po `/break`. Rizikem bylo to, že ho zapomene.

**Zamítnuto – hook, který `/end` pustí sám před `/clear`, `/compact` nebo `/exit`:** podle dokumentace Claude Code k tomu žádný mechanismus není. `SessionEnd` nemůže zastavit konec session ani pustit model, `PreCompact` umí kompaktaci jen zablokovat a `UserPromptSubmit` prompt nenahradí. U vestavěných příkazů navíc není doložené, že se vůbec spouští. Vlastní skill `clear` by vestavěný příkaz překryl, ale kontext by nevyčistil. Pojistka, která by `/compact` bez `/end` zablokovala, se nedělá: psaní neušetří a uzavírací skilly řeší tutéž díru přímo.

**Zároveň se v kořenovém `README.md` skilly `/next`, `/continue`, `/end`, `/merge` a `/break` přesunuly do nové první skupiny *Začátek a konec session*.** Stojí v pořadí průběhu session, ne abecedně (`skills/skills.md`, *Sekce v hlavním README repozitáře*). `/end` a `/merge` zůstávají kontrolními kroky cyklu, jen je člověk volí podle toho, jak session končí.

### `/end` a `/merge` nejsou kontrolní kroky životního cyklu

**Rozhodnuto 21. 10. 2026**, týž den jako předchozí kapitola. Ta je ještě nechávala kontrolními kroky cyklu. Proti tomu svědčil už text `lifecycle.md`: u `/end` stálo „spouští ho konec session, ne pozice“, u `/merge` „jediným spouštěčem je pokyn uživatele“. V tabulce mezer stály všude stejně, takže nic nerozlišovaly, a se zavedením tří uzavíracích skillů patří k session a větvi, ne k projektu.

**Rozhodnutí:** v rámečku v `standards/rules.md` jsou mezi kontrolami jen `/oponent`, `/consolidate`, `/review`, `/consistency` a `/attack`. Z tabulky mezer v `lifecycle.md` zmizely `/end` i `/merge`. Vazby na cyklus, které zůstaly, drží nová kapitola *Session a větev do cyklu nepatří*: `/attack` běží až po sloučení větve, `/release` a `/attack` si zápisy dělají samy a session po nich končí uzavíracím skillem, a u projektu nasazovaného z hlavní větve se `/merge` nepouští. README obou skillů ztratily rámeček cyklu i hromadnou instalaci. Hromadná instalace ostatních skillů cyklu je naopak doplňuje i s `/break`, protože bez nich by jejich bloky *Kudy dál* vedly do prázdna.

**Reviduje** *Merge je samostatný krok, ne fáze `/end`*, část *Proč mezi kontroly, když mění hlavní větev*. Kritérium „nezvětšuje rozsah práce“ `/merge` splňuje dál, jenže samo do cyklu nezařazuje. Rozhoduje, podle čeho se krok spouští, a `/merge` se spouští hotovou větví. **Zamítnutí třetí vrstvy cyklu platí dál:** uzavírací skilly nejsou vrstvou cyklu, ale stojí mimo něj, takže `/next` a `tests/test_next.py` dál pracují se dvěma vrstvami.

**Doplněno týž den:** rámeček v README skillů cyklu má třetí řádek *Session* (`/next`, `/continue`, `/end`, `/merge`, `/break`). Hromadná instalace jmenuje všech pět, protože bloky *Kudy dál* skillů cyklu na ně odkazují a `/continue` je druhou polovinou `/break`. Zdrojem řádku je skupina *Začátek a konec session* v kořenovém `README.md`, ne rámeček v `standards/rules.md`, který zůstává dvouvrstvý kvůli `/next`. Shodu hlídá `tests/test_skills.py`, `session_row_defects`. Z rámečků v README i v `standards/rules.md` zmizel dovětek „stojí v mezerách mezi kroky osy, některé z nich ve víc mezerách“. V `rules.md` ho nahradila věta pod rámečkem, takže rámeček je všude stejný.

### Operativní projekt je třetí režim struktury, ne výjimka v projektu

**Rozhodnuto 27. 10. 2026.** Vedle projektů, ve kterých Claude sám tvoří (kód, dokumentace, texty), vznikají adresáře, které patří uživateli a mají jeho vlastní pořádek – smlouvy, výpisy, dokumenty, videa –, a Claude nad nimi jen odpovídá, dohledává a na pokyn přeskupuje. Uživatel je dosud zakládal ručně větou „vše zapisuj jen do projektového CLAUDE.md“ a Claude to zapisoval jako výjimku z obecných pravidel. `/project` takový adresář neuměl: nabídl by `docs/`, typ, kontrakt i worktree.

**Rozhodnutí:** `/project` zakládá **operativní projekt** jako druhou variantu vedle standardního (`skills/project/operative.md`). `standards/structure.md` dostal třetí režim umístění `CLAUDE.md`: standardní soubory nevznikají a co by do nich šlo, jde do sekcí projektového `CLAUDE.md`. Průvodce se ptá jen na popis, git (ano/ne nad celým adresářem, bez remote a worktree), autocommit a doménové importy. Trvalá Memory je zakázaná napevno.

**Proč třetí režim, a ne jen výjimka v projektu:** skilly, které zapisují do `docs/…`, se řídí režimem ze `structure.md`. Výjimka v projektu je přebije jen přes přednost pravidel, kdežto režim jim to řekne přímo, a `/project update` podle řádku `Struktura` pozná, že nemá hledat `docs/`.

**Zamítnuto – git verzující jen `CLAUDE.md`:** uživatel chce volbu jednoduchou, ano/ne nad celým adresářem. Cenou jsou binárky v historii, proto průvodce u volby uvádí velikost adresáře.

**Zamítnuto – zákaz změn vynutit oprávněními v `.claude/settings.local.json`:** přidal by do adresáře `.claude/` a pravidla `ask` se vyhodnocují před `allow`, takže výjimku pro zápis do `CLAUDE.md` nejde napsat. Zákaz proto drží jen text v sekci `## Operativní projekt`.

**Zamítnuto – vypnout v gitu převod konců řádků (`core.autocrlf false`), aby historie držela přesné kopie dokumentů:** převod nemění soubory na disku, jen kopie v historii, a projeví se až obnovou z gitu. Dokumenty Office, PDF a obrázky bere git jako binární a nepřevádí; zasáhne to jen textové soubory s konci řádků z Windows, typicky uložený mail, a tam vadí leda u elektronicky podepsaného. Uživatel dal přednost jednotnému nastavení gitu (31. 10. 2026).

### Průchod nálezy jde po kolech: nejdřív všechny otázky, pak zapracování bez uživatele

**Rozhodnuto 28. 10. 2026.** Kontrolní skilly dosud opravovaly sporný nález hned po odpovědi, takže uživatel po každé otázce čekal minuty na další a nemohl od průchodu odejít. Pokus z 27. 10. 2026 (průchod oponentury v eventoidu, 25 otázek rychle za sebou, zapracování až potom čtyřmi agenty postupně, pět doplňujících otázek položených stejnou cestou) ukázal, že to jde a že to uživateli vyhovuje.

**Rozhodnutí:** průchod má kola (`skills/findings.md`, *Průchod jde po kolech*). V kole se nejdřív v kuse položí všechny otázky – po tématech, 🔵 nálezy hromadně na konci – a každá odpověď se hned zapíše do `docs/todo.md`, sekce `## Rozhodnuto k zapracování`. Pak se zapracuje všechno, co jde udělat bez dalšího rozhodnutí, a to bez jediné otázky; sporné objevy a selhání se sbírají do dalšího kola. Zapracovávají subagenti po tematických dávkách, jeden po druhém, každý v pomocném git worktree, a hlavní session dávku přimerguje do větve session. Hlavní session zapracovává sama u `/attack` (ověření potřebuje běžící instanci) a v repozitáři mimo worktree layout s netrackovaným lokálním stavem. Kvůli kontextu se zapracování nepřerušuje; `/break` se nabízí jen při ptaní. Platí pro `/review`, `/consistency`, `/end`, `/consolidate`, `/oponent`, `/evaluate` a `/attack`; `/audit` nic neopravuje.

**Hlavní kritérium uživatele:** odklikat všechno, u čeho je potřeba, v jednom zátahu, a pak odejít a spolehnout se, že se odpracuje co nejvíc bez jeho zásahu. Z něj plynou všechna dílčí rozhodnutí níž.

**Zamítnuto – oprava hned po odpovědi** (dosavadní stav, hájený v `/end` větou „rozhodnutí odložené na konec ztratí kontext, ve kterém padlo“). Riziko ztráty kontextu je skutečné, ale kryje ho zápis odpovědi i s kontextem do `todo.md`, ne okamžitá oprava.

**Zamítnuto – dávky na pozadí už během ptaní** (agent zapracovává uzavřenou dávku, zatímco uživatel odpovídá na další, včetně mechanických oprav hned od začátku). Uživatel ji nejdřív sám navrhl a pak opustil: nutí ho u průchodu sedět a hlídat, jestli ho výsledek dávky nepřeruší, a objev z rozpracované dávky může zneplatnit otázky, na které se mezitím odpovídá.

**Zamítnuto – agent se s objevem vrací hned, nebo podle dosahu.** Každé přerušení zapracování čeká na uživatele; objev, který zneplatní jiné rozhodnutí, místo toho odloží jen to rozhodnutí a zbytek pokračuje.

**Zamítnuto – agenti ve stejném pracovním stromu jako hlavní session.** Agenti běží na pozadí, odpověď hlavní session mezitím končí a `Stop` hook průběžné kontroly by chytil rozdělané soubory agenta a vrátil je hlavní session jako chybu k opravě. Obejít to vypnutím kontroly nebo čekáním uvnitř jedné odpovědi je horší než pomocný worktree, který se při sekvenčním běhu merguje fast-forwardem.

**Zamítnuto – rozšířit `githooks/post-checkout` na obyčejné repozitáře**, aby převzal `.env*` a `node_modules/` i do pomocného worktree mimo kontejner. Uživatel zvolil zapracování v hlavní session; cenou je, že dlouhé zapracování v takovém repozitáři roste v kontextu hlavní session.

**Zamítnuto – zastavit zapracování nad prahem kontextu (400k) a čekat na `/break`.** Zastavení by čekalo na uživatele, který u toho není. Automatickou kompaktaci kryje zápis `## Rozhodnuto k zapracování` a commit za každou položku.

**Odloženo:** `/attack` přejde na zapracování v pomocném worktree, až bude hotové přidělování portů pro worktree (`docs/todo.md`).

**Mez velikosti `standards/structure.md` se kvůli nové sekci nezvedla** (rozhodl uživatel; zamítnuto zvednout mez i nechat sekci jen ve `findings.md`). Místo uvolnilo zkrácení řádků o `## Přerušený běh` a o principech v `rules.md` beze ztráty obsahu a smazání věty „Projekt bez kódu ho nemá.“ u kontraktu příkazů – neplatila, kontrakt mají i projekty bez kódu, které kontrolují tvar dokumentace (eventoid, tenhle repozitář); kritérium „má ho každý projekt, ve kterém se něco spouští“ zůstává.

### Agent, kterému zadání ukládá pracovat v `/tmp`, jede na `general-purpose`, ne na `Explore`

**Rozhodnuto 30. 10. 2026** (uživatel). Podnět: `/review` v clockworku (21. 10. 2026) – z devíti ověřovatelů nálezů o chybějících testech sedm ověřovalo jen čtením („režim jen pro čtení“), dva obešli zápis mutací v paměti procesu a specialista na testy téhož typu mutace v `/tmp` spustil.

**Příčina:** vestavěný `Explore` má v systémovém promptu „READ-ONLY MODE – NO FILE MODIFICATIONS“, zákaz „Creating temporary files anywhere, including /tmp“ a shell „ONLY for read-only operations“. Zadání `/review` přitom po ověřovateli i po specialistech chce postavit případ v `/tmp`. Dva pokyny proti sobě dají chování podle toho, který v běhu vyhraje. Ověřeno pokusem: agent `Explore` `touch /tmp/…` odmítl a zákaz doslova odcitoval.

**Proč `general-purpose`:** norma už říkala, že agent, který zapisuje, patří na něj; `/review` se od ní odchyloval. Hranice „do projektu nezapisuj“ je pokyn tak jako tak – `Explore` má shell a zapsat jím jde (`skills/review/agents.md` to přiznává). Cenou je, že `general-purpose` má i nástroj `Agent`, takže hloubku delegace drží jen pravidlo v zadání, stejně jako u každého agenta se shellem (`standards/delegation.md`).

**Zamítnuto – vlastní typ s `Read, Grep, Glob, Bash` a promptem „zapisuj jen do `/tmp`“.** Vynutil by hloubku delegace a neměl by `Edit` ani `Write`, ale přidal by typ k údržbě kvůli omezení, které stejně nevynucuje (shell zapíše kamkoliv). **Zamítnuto – ověřovat jen čtením.** Nejlevnější, ale ztratí se přehrání `cmd` a mutace, tedy nejsilnější doklad u KRITICKÝCH nálezů.

### `/autopilot`: autonomní práce z `todo.md` končí na prahu kontextu, ne kompaktací

**Rozhodnuto 30. 10. 2026** (uživatel). Podnět: dlouhý prompt „pracuj beze mě, ber z todo jen úkoly bez mého rozhodnutí, každý commitni a pushni a jeď bez ptaní dál“, který uživatel psal opakovaně. Skill ho nahrazuje a jako jediný dělá dvě věci, které prompt neuměl: třídí podle pevných kritérií (v `SKILL.md`, *Hranice*) a sám si měří kontext.

**Kompaktace zamítnuta.** Uživatel se ptal, jestli skill může nad 400k sám zkompaktovat a pokračovat. Ověřeno v dokumentaci Claude Code: `/compact` ani `/clear` model spustit nemůže, přes nástroj `Skill` z vestavěných příkazů jdou jen `/init` a `/security-review`. Automatická kompaktace se dá stáhnout na menší okno (`autoCompactWindow`, `CLAUDE_CODE_AUTO_COMPACT_WINDOW`, `--autocompact`) a po ní jde stav vrátit hookem `SessionStart` s matcherem `compact`. **Zamítnuto, protože kompaktace přijde kdykoliv, i uprostřed úkolu**, a že model po ní sám pokračuje, dokumentace nezaručuje. **Zamítnuta i shellová smyčka `claude -p "/autopilot"`**, která by pouštěla čerstvou session na každou dávku: uživatel ji nechtěl, chce pracovat v interaktivní session a pokračovat ručně řetězem `/end` → `/clear` → `/autopilot`.

**Práh je 400k a bere se z `handoff.py` (`CONTEXT_RECOMMEND`)**, ne jako vlastní číslo – skill i hook nad touž session hlásí totéž. Práh 150 volání z `handoff.md` skill vědomě nepoužívá, uživatel výslovně chtěl jen 400k. Měří se vlastním skriptem `skills/autopilot/context.py`, protože hook `handoff.py` se ozve jen na zprávu uživatele a v autonomním běhu mlčí (doklad v `todo.md`, položka o ostrém provozu `handoff.py`).

**Další rozhodnutí uživatele:** fronta jen z `todo.md` – úkoly plánu zůstávají `/implement`, aby dva skilly neodškrtávaly týž plán; při pochybnosti úkol propadá (zamítnuto volnější „vezmi a rozhodni podle doporučené varianty“); zaseknutý úkol se vrátí a otázka se zapíše k položce odstavcem `**Čeká na rozhodnutí:**` (zamítnuto „commitnout hotovou část“, protože hotovost části je zase úsudek, a „zastavit celý běh“, protože by se autonomie zastavila u první záludnosti); commituje se vždycky, i bez autocommitu (zamítnuto „nespustit se“ a „commit bez pushe“).

**Srovnávací běh bez skillu** (agent s původním promptem nad ukázkovým `todo.md` se známou odpovědí, jen třídění, bez provedení): roztřídil správně všech dvanáct položek, ale u jedné si sám schválil výjimku z *Single source of truth*, neměl žádnou mez délky, otázky držel jen v konverzaci a přepočítal se ve vlastním výčtu. Z toho jsou v `SKILL.md` pravidla o odchylce od pravidla projektu, o měření, o zápisu otázky k položce a o výpisu fronty se spočítanými počty.

**Zamítnuto – každý úkol delegovat na subagenta s čistým kontextem.** Prodloužilo by to běh na víc úkolů, ale hloubka delegace je jedna (subagent by nesměl delegovat mechanickou práci dál), uživatel práci nevidí a předání výsledku ztrácí detail.

### Operativní projekt: uživatelovy poznámky a Claudův `CLAUDE.md` u každého tématu

**Rozhodnuto 31. 10. 2026.** Operativní projekt měl jediný `CLAUDE.md` v kořeni, do kterého šlo všechno, co se Claude dozvěděl. V praxi si ale uživatel u jednotlivých témat (složka dodavatele, smlouvy) vede vlastní poznámku v Markdownu – evidenci smlouvy, průběžné záznamy, kontakty – a Claude do ní má občas dopsat nový údaj. Pravidlo neříkalo, co se smí do takové poznámky psát, ani kam patří postup a šablona mailu k tématu.

**Rozhodnutí:** všechno v adresáři je uživatelovo, Claudovy jsou jen soubory `CLAUDE.md` (`standards/structure.md`, *Operativní projekt: režim `CLAUDE.md`*). Do uživatelovy poznámky jde jen to, co uživatel řekne nebo na čem se dohodnou, v její struktuře a stylu, nikdy Claudovy instrukce. Co si Claude k tématu pamatuje – k čemu složka je, postupy, šablony, rozhodnutí, otevřené body –, zapisuje do `CLAUDE.md` v její složce a ten si založí sám, bez pokynu. Kořenový `CLAUDE.md` drží jen to, co platí pro celý adresář. Šablona v `skills/project/operative.md` to nese do každého nového projektu a revize `/project update` doplní chybějící odrážky do starších.

**Proč `CLAUDE.md` ve složce tématu:** Claude Code ho načte sám, jakmile se v té složce čte, takže pravidla tématu jsou v kontextu přesně tehdy, kdy jsou potřeba, a kořenový soubor nebobtná všemi tématy naráz.

**Zamítnuto – Claudovy poznámky do uživatelovy poznámky:** zarostla by pokyny pro stroj a přestala by být uživatelovou znalostní bází.

**Zamítnuto – všechno do kořenového `CLAUDE.md`:** načítá se do každé session v adresáři, i když se řeší jiné téma, a postupy různých témat by se v něm míchaly.

**Zamítnuto – seznam tematických `CLAUDE.md` v kořenovém:** je to seznam, který vzniká jinde, a rozešel by se s diskem; Claude Code je najde sám.

### Historie, doklady a rozvaha skillu leží v jeho `decisions.md`, ne v souborech čtených za běhu

**Rozhodnuto 2. 11. 2026** při rozboru rychlosti `/end`. Uživatel závěrečné pasáže skillů s daty, měřeními a zavrženými variantami nikdy nečetl a model se podle nich za běhu nerozhoduje – přitom se za ně platí při každém vyvolání. Pravidlo *K pravidlům ukládej i „proč“* (`standards/rules.md`) doklad ze souborů s pravidly vylučovalo už dřív, ve skillech se ale nedodržovalo.

**Rozhodnutí:** u pravidla ve skillu zůstává jedna věta pointy; datum, měření, incident, zavržené varianty a rozbor návrhu jdou do `skills/<name>/decisions.md` – v každém skillu pod stejným jménem, aby se při údržbě našel bez hledání. Za běhu se nečte a nic na něj neodkazuje. Co se týká víc skillů naráz, zůstává tady. Normu drží `skills/skills.md`, *Jak se píše text uvnitř*; `/skill update` doklady přesouvá bez ptaní, `/slim` je u souboru skillu stěhuje tam místo škrtu. Test `test_runtime_files_carry_no_history` shodí každé česky psané datum v souboru, který se čte za běhu; ISO datum bere jako šablonu nebo ukázku dat. Výjimkou je `skills/ptydepe/terms.md`, jehož data jsou vstupem `/ptydepe`.

**Zamítnuto – všechno jen do `docs/decisions.md`:** je to jeden dlouhý soubor přes všechny skilly a rozvaha jednoho skillu se v něm hledá grepem napříč tématy. **Zamítnuto – doklad jen škrtnout a nechat ho gitu:** měření, ze kterých údržba vychází (srovnání ceny před a po změně), by se pak dohledávala v historii commitů.

**Co zůstává:** starší záznamy o jednotlivých skillech zůstávají tady, dokud se nepřestěhují. Test chytá jen data; rozvaha bez data (pilotní běhy, „ukázalo se“) se ve skillech dál najde a vyčistí ji až `/slim` po skillech.

### `/break` sloučený do `/end`: uživatel končí session jedním příkazem, přerušení se rozpozná

**Motivace:** uživatel na konci session volil mezi třemi uzavíracími skilly a `/break` se od `/end` lišil jen tím, že před úklidem uložil rozdělanou práci. Volba stála na úsudku uživatele ve chvíli, kdy už myslí jinde, a `/break` stejně celý `/end` pouštěl. Rozhodnuto 2. 11. 2026, provedeno 3. 11. 2026 až po zrychlení `/end` a jeho přeměření, ať se z měření pozná, co za co může.

**Rozhodnutí:** `/end` rozdělanou práci pozná sám a uloží ji do `## Přerušený běh` tvarem, který dřív psal `/break`; mechanika leží v `skills/end/break.md` a načte se jen při nálezu, takže běžný úklid nenaroste. Rozpoznání nestojí žádné kolo navíc: mechanické signály vrací `prepare.py` v témže volání jako inventuru. Otázka padá jen tehdy, když na rozdělanou práci ukazuje jen konverzace, protože mylně zapsané přerušení by `/continue` v nové session rovnou začal provádět. Skilly s frontou volají na prahu kontextu `/end break`, aby rozpoznání nic neodhadovalo. Zápis přerušení se commitne hned za rozpoznáním, před frontou otázek – dřív to drželo pořadí `/break` → `/end`.

**Signály:** běhový soubor v `.claude/run/` **změněný během session** bez klíče `interrupted` a `## Rozhodnuto k zapracování` **změněná proti základu session**. Starší běhový soubor i sekce beze změny patří jiné session; hlásit je by vyrobilo přerušení, které tahle session nemá čím popsat.

**`/merge` volá `/end` bez potlačení rozpoznání** (potvrdil uživatel při úklidu session 3. 11. 2026). Zvažovalo se, že `/merge` pustí `/end` v režimu, který přerušení nehledá. Zamítnuto: rozdělaná práce na větvi před mergem je přesně důvod merge zastavit, takže `/merge` se teď zastaví, když úklid přerušení zapíše.

**Co se tím vědomě ztratilo:** samostatný příkaz, kterým uživatel výslovně řekne „přerušuji“. Nahrazuje ho `/end break`, který ale ručně psát nemusí – v nejistém případě se `/end` zeptá sám.

### `/continue` sloučený do `/next`: na začátku session jeden příkaz, přerušená práce má přednost

**Rozhodnuto 3. 11. 2026** (uživatel), hned po sloučení `/break` do `/end`. Na začátku session uživatel volil mezi `/continue` a `/next` podle toho, jestli si pamatuje, že minulá session něco přerušila – stejný úsudek ve chvíli, kdy ještě nemá kontext, jaký sloučení na konci session odstranilo. **Podmínka uživatele:** navázání se nesmí zpomalit oproti `/continue`, který byl rychlý, kdežto `/next` je pomalý.

**Rozhodnutí:** `/next` bez argumentu začíná příkazem `/continue`, obaleným tak, že při prázdném výsledku pustí `collect.py` v témže volání. Navázání tedy stojí stejně jako dřív (jen se načte delší `SKILL.md`) a nabídka nečeká na kolo navíc. Mechanika navázání stojí přímo v `SKILL.md`, ne ve vedlejším souboru, protože čtení navíc by stálo právě ty vteřiny, kvůli kterým cesta existuje. **Revize zamítnutí z 8. 10. 2026** (*Navázání na přerušenou práci má vlastní skill `/continue`*, „zúžení `/next Přerušený běh` by stejně pustilo celý sběr“): důvod padá, protože levný příkaz stojí před sběrem, ne v něm.

**Zúžení navázání vypíná.** Kdo zužuje, chce frontu; a `/architect` volá `/next Kola návrhu` – bez téhle výjimky by místo nabídky kol skončil v cizí přerušené práci. Přerušený blok pak stojí ve frontě jako první položka a spouští navázání.

**Zrušena kontrola `continue_without_end`** v `tests/test_skills.py`. Hlídala, že před každým `/continue` v bloku *Kudy dál* stojí `/end`, protože `/continue` bez zápisu nenašel nic, nebo navázal na starší přerušení. `/next` bez předchozího `/end` je ale legitimní – nabídne frontu –, takže by kontrola hlásila každou běžnou odrážku. Řetěz přerušení dál hlídá řádek tabulky v `handoff.md` a hláška hooku, odchod ze session bez uzavíracího skillu `exits_without_closer`.

**Zamítnuto:**
- **Navázat i při zúžení** – rozbilo by rozhraní s `/architect` a vzalo uživateli jediný způsob, jak frontu vidět, když přerušená práce leží.
- **Nabídnout přerušenou práci jen jako první položku, jako dřív** – vrátilo by čekání na sběr a nabídku, kvůli kterému `/continue` vznikl.
- **Ponechat `/continue` jako alias** – dvě jména pro jednu cestu (`~/.claude/standards/rules.md`, *Jeden termín pro jednu věc*), a popis aliasu by se rozešel s tělem `/next`.
- **Kontrolovat živou session i při navázání** – zamítnuto z téhož důvodu jako u `/continue`: přerušení končí `/clear` v téže session, která má pokračovat.

**Co se tím vědomě ztratilo:** příkaz, který nikdy nespustí sběr. Kdyby se zápis přerušení neočekávaně nenašel, `/next` místo hlášky „navázat není na co“ postaví nabídku – to je delší čekání, ne chybný krok, protože přerušená práce, kterou příkaz nevidí, by se ve frontě stejně neobjevila.

### Pořadí v `todo.md` je priorita a velikost nese položka: `/next` čte frontu mechanicky

**Rozhodnuto 3. 11. 2026** (uživatel). Měření ostrého běhu `/next` ukázalo 36 s do otázky, z toho 23 s rostlo s délkou fronty: model nad 66 položkami pokaždé odhadoval velikost a pořadí a ke každé psal řádek výpisu. Úsudek, který se opakuje při každém běhu, se proto přesunul tam, kde vzniká položka: **pořadí v souboru je priorita a velikost (○ ◐ ●) stojí u položky**. `collect.py` u srovnaného souboru vrátí jen prvních deset připravených položek a zbytek jako počet; model je jen vypíše. Pravidla drží `standards/structure.md`, *`todo.md`*, a platí ve všech projektech.

**Tvar, na kterém se uživatel dohodl po průzkumu 33 souborů** (plochý seznam, tematické sekce, fázové sekce, nadpis jako úkol, hierarchie, sekce, které nejsou úkoly):

- **Sekce `##` jsou pásma priority nebo fáze**, ne témata; `## Přerušený běh` je vždy první pásmo. Podobná témata smějí v pásmu stát u sebe – blízkost tématu a priority z toho vyplyne sama.
- **Jednotkou fronty je položka první úrovně.** Co patří neoddělitelně k sobě (všechno, nebo nic; případně v pořadí), jsou její podbody – číslované, záleží-li na pořadí – a prioritu i velikost má jen rodič.
- **Položka je řádek `- [ ] ◐ **Název.**`**; zaškrtávátko odliší položku od textu, což dřív selhalo na návodu k pořadí, který `collect.py` vydával za úkoly. Podbod má zaškrtávátko, jen když je to podúkol, který jde odškrtnout.
- **V `todo.md` je jen úkol** – co se jednou udělá a odškrtne. Jednorázové kontroly po implementaci jsou jedna položka s podbody; trvalý kontrolní seznam patří k testům, pravidlo stavby do návrhu, ručně psaný návod k pořadí zaniká.
- **`done.md` přestává zrcadlit sekce `todo.md`** – pásmo priority hotové práci nic neříká. Důsledek prvního bodu, ne samostatná volba.

**Starý tvar `/next` rozpozná trvale, ale srovnaný soubor nezdrží ani o volání** (požadavek uživatele: skilly si instalují i jiní lidé). Rozpoznání dělá `collect.py` v témže průchodu, kterým soubor parsuje, a příznak `legacy` vrací jen u nesrovnaného souboru; tehdy vrátí celou frontu jako dřív a `/next` nabídne dorovnání přes `/project`. **Zúžení** pouští `collect.py --all`, protože filtrovat jen vrchol by nedávalo smysl.

**Zamítnuto:**
- **Model vybere vrchol podle důležitosti** – úsudek by dál vyžadoval přečíst celou frontu, takže by se ušetřil jen výpis.
- **Značka priority u položky** – další pole, které musí někdo udržovat, když pozice v souboru nese totéž.
- **Tematické sekce s prioritou uvnitř** – vrchol by byl řádek za každé téma a prořazení zase úsudek.
- **Hotové řádky výpisu ze skriptu** – výstup nástroje uživatel nevidí, takže by je model stejně psal; šetřilo by to jen část myšlení.
- **Kritérium „na co čeká nejvíc dalších“** zůstává jen u nesrovnaného souboru; u srovnaného ho promítá pořadí, které určil zapisující.

**`structure.md` se kvůli tomu vešel pod mez přes `/slim`** (12 469 → 12 494 znaků, mez 12 500): sekce *Průběžná aktualizace je povinná* zmizela, protože její jádro nese paušálně načítaný `standards/rules.md` (*Pravda v souborech*) a nic na ni neodkazovalo – pokyn přesunout zápis ze špatného souboru, který `rules.md` nenese (*Živá struktura* mluví o souborech a jen o návrhu reorganizace), zůstal jednou větou pod *Co patří do kterého souboru*; zkrácen popis kontraktu a zákazů, odstavec o holém importu a poslední věta oddílu *`README.md`* (bez varování, že většina takových vět je pokyn pro Clauda – opakovalo odrážku výš). Ověřovatel `reader` (Opus, `xhigh`) našel šest odchylek – mezi nimi „Jen úkoly“, které by z `todo.md` vyloučilo otázky a rozhodnutí, ztracené rušení prázdné *Parkované v session* a chybějící výjimku pro *Kola návrhu* v `done.md` – a všechny jsou opravené; místo na ně daly zkrácený příklad popisku a vypuštěný doklad o limitu GitHubu. **Zamítnuto:** zvýšit mez na 13 500, a přesunout podrobnosti bloku metadat do `/project` – uživatel zvolil `/slim`.

**Doplněno týž den při upřesňování tvaru (uživatel):**

- **`todo.md` má dvě části:** `# Fronta` s pásmy priority (`## Přerušený běh`, `## Parkované v session`, pak pásma práce jako `Teď`, `Potom`, `Později`) a `# Mimo frontu` s `## Rozhodnuto k zapracování` a `## Kola návrhu`. Přerušený běh je rovnocenné pásmo, jen nejnaléhavější; *Parkované v session* je úkol s prioritou „ještě v téhle session“, takže patří do fronty. Ty dvě mimo frontu úkoly nejsou: schránka odpovědí a mapa kol s vlastním pořadím podle *Čeká na*. Pásma a sekce zůstaly na úrovni `##`, aby se nerozbily skilly, které je zapisují a čtou.
- **Zvláštní sekce `## Probíhá` se nezavádí.** Rozjetá práce buď skončila přes `/end` (pak je to přerušený běh), nebo běží a je první položkou prvního pásma práce. Sekce by neměla vlastníka tvaru a mátla by se s přerušeným během. Eventoidu ji převede dorovnání.
- **„Přerušený běh“ se nepřejmenovává na „Probíhá“** – jméno je strojový klíč v `/next`, `collect.py`, `/end` a cizích instalacích, a „Probíhá“ by zvalo psát tam i práci bez předání.
- **`Později` je rozhodnutá práce s nízkou prioritou, ne nápad** – výslovně, protože právě tam se plete s `backlog.md`.
- **Prázdné pásmo i sekce se ruší a s první položkou vznikne znovu**, kromě kol, jejichž život drží `rounds.md`.

Třetí ověřovatel našel, že `collect.py` v srovnaném souboru zahazoval odrážky `## Rozhodnuto k zapracování` (položkou bylo jen zaškrtávátko, findings.md ale píše holé odrážky); zvláštní sekce se nově parsují bez toho omezení a hlídá to test ověřený mutací. Místo pro doplnění daly ve `structure.md` výčet produktových podkladů v tabulce souborů (celý ho drží `product.md`) a příklad počtu v nadpisu katalogu. Popis `structure.md` v kořenovém `CLAUDE.md` přestal jmenovat smazanou povinnost průběžné aktualizace.

**Čtvrté kolo ověření** našlo devět nesrovnalostí, opravených týž den: *Parkované v session* se vrátilo na „po vyřešení se maže“ (`rules.md`); přerušený běh a parkované body drží pořadí zápisu a vlastní tvar, priorita pořadím a tvar položky platí jen v pásmech práce; `/end` zakládá nový `todo.md` s `# Fronta` a položky bez sekce dává do `## Teď` místo `## Úkoly`; hledací příkaz *Fáze 1* končí sekci i na nadpisu `#`; `collect.py` bere za frontu zaškrtávátek jen zaškrtávátko první úrovně (odsazený checklist uvnitř holé položky dřív zahodil celou frontu a `/next` ohlásil prázdnou – vada starší než dnešek), plán dál počítá i odsazená; `legacy` hlásí i chybějící `# Fronta`, tematické sekce poznat neumí a `/project` je hledá sám; `rounds.md` a `findings.md` říkají, že `# Mimo frontu` se zakládá s první sekcí pod ním a ruší s poslední; vrácen důvod limitu 350 znaků.

**Páté kolo ověření** potvrdilo opravy a našlo dvě vady: `collect.py` rozhodoval o výkladu zaškrtávátek nad celým souborem, takže jedno zaškrtávátko v parkovaných bodech skrylo holé položky pásem práce bez varování (nově se rozhoduje jen nad pásmy práce, test ověřený mutací), a ukončení sekce na nadpisu `#` ve *Fázi 1* `/next` by uřízlo přerušený blok na řádku `# komentář` v bloku kódu (vráceno na `## `; řádek `# Mimo frontu` se nanejvýš vypíše jako text). Srovnáno názvosloví *pásma* × *pásma práce* v `/next` a `/project`; `break.md` neroztříděným položkám velikost nedoplňuje, aby soubor `/next` ohlásil k dorovnání. **Ověřování se tu zastavilo vědomě:** kola nacházela okrajové případy a dva zbylé jsou zapsané v `todo.md` u *Zrychlit výpis `/next`*.


### Nadpis úkolu v plánu zní `Task <N>` i v českém plánu

Skripty, které úkol z plánu vytahují (`task-brief` v `superpowers:subagent-driven-development`, volaný i z `task-start` v `superpowers:executing-plans`), hledají nadpis `#… Task <N>`. Plán píše `/breakdown` česky, takže model nadpis přeložil na `### Úkol <N>`, skript skončil kódem 3 a zadání úkolu i záznam postupu se dělaly ručně. **Rozhodnutí:** slovo `Task` a číslo čte skript, tedy jsou identifikátor a podle `~/.claude/standards/rules.md`, *Jazyk*, zůstávají anglicky; česky je jen název za dvojtečkou. `/breakdown` to předává `superpowers:writing-plans` výslovně a `/implement` u plánu s přeloženými nadpisy přejmenuje jen to slovo, než začne. **Zamítnuto – `/implement` ohlásí neshodu a předá ruční postup:** ruční vytahování úkolu je přesně ta práce, kterou skripty šetří, a opakovala by se u každého úkolu. **Zamítnuto – skripty obejít:** jsou to vnitřky cizího pluginu a obejít je znamená přepsat jeho postup. **Zamítnuto – upravit skript, aby bral i `Úkol`:** leží v cache pluginu a příští aktualizace by úpravu přepsala.

### `/implement` nad projektem, kde je nasazená pracovní kopie nebo `main`, jen upozorní

Projekt, který nasazuje úloha spouštěná z pracovní kopie (launchd, cron) nebo auto-deploy z `main`, nasadí každý commit `/implement` – i rozpracovaný stav a migraci schématu před `/release`. **Rozhodnutí (uživatel, 5. 11. 2026):** `/implement` si ve *Fázi 0* přečte `## Nasazení` v `CLAUDE.md`, takový tvar ohlásí a izolaci do samostatného worktree nabídne bez ohledu na velikost práce; rozhodne uživatel. **Zamítnuto – izolace povinná bez ptaní:** uživatel chce o ní rozhodovat sám. **Zamítnuto – nechat to na projektu:** zápis v `## Nasazení` by si session musela sama spojit s tím, co dělá, a právě to se nestalo.

### Výslovný pokyn spustit `/release` bez ptaní jako článek řetězu je potvrzení nasazení

Pravidlo 1 v `/release` bralo každý pokyn ze začátku session jako záměr, ne potvrzení. Uživatel ale zadal řetěz `/breakdown` → `/implement` → `/release` výslovně „bez ptaní, nebudu tu“ a session dala přednost jemu podle *Přednosti pravidel* – skill ten případ nepopisoval, takže se o něm rozhodovalo pokaždé znovu. **Rozhodnutí (uživatel, 5. 11. 2026):** takový pokyn platí jako potvrzení, jen pro nasazení, na které řetěz vede, a ruší jen otázku *Nasadit / Zrušit*; selhaná kontrola, chybějící `/review` nebo návrat skill dál zastaví a čeká se na uživatele. Vágní „a nasaď to“ zůstává záměrem. **Zamítnuto – čekat vždy:** psané pravidlo živý pokyn stejně nepřebije a řetěz zadaný na dobu, kdy uživatel není u počítače, by se zastavil bez důvodu.

### `/review` na hlavní větvi s prázdným diffem bere rozpětí od posledního průchodu

Projekt s autocommitem commituje přímo do `main`, takže výchozí rozsah „změny větve“ je prázdný a rozsah se třikrát po sobě vybíral dialogem – pokaždé jako rozpětí od nějakého bodu do `HEAD`. **Rozhodnutí (uživatel, 5. 11. 2026):** výchozím rozsahem je rozpětí od hashe posledního průchodu `/review` v `done.md` do `HEAD`, ohlášené v souhrnu přípravy bez dialogu; bez zapsaného průchodu nebo s hashem mimo historii platí dnešní nabídka celého projektu. Je to výjimka v `/review`, ne v `preflight.md`, protože průchod `/review` je bod, ke kterému se vztahuje jen tenhle skill. **Zamítnuto – nabídnout rozpětí jako doporučenou volbu v dialogu:** otázka navíc při každém běhu, na kterou se odpovídá pořád stejně. **Zamítnuto – nechat zadávání rozpětí argumentem:** uživatel by milník musel dohledávat sám, přestože ho `done.md` nese.

### Mutation testing v `/review` až po panelu, strop průběžné kontroly beze změny

Průběžná kontrola dvakrát ukončila `test` po 90 s a hlásila ho jako padající, přestože se kód neměnil – zátěž dělal `/review`, který souběžně pouštěl mutation testing a agenty s vlastními testy. **Rozhodnutí (uživatel, 5. 11. 2026):** `/review` pouští mutation testing až po doběhnutí panelu. **Zamítnuto (volbou uživatele, bez dalšího důvodu):** hlásit timeout v `hooks/verify.sh` jako „nedoběhlo“ místo padajícího testu, a obojí naráz. Vrátit se k tomu má smysl, kdyby strop přetahovala jiná zátěž než `/review`.

### Smíšený rozsah v `/review` dostane obojí, otázky zapracování jdou do `todo.md`

Pravidlo „stačí jeden soubor jiný než `.md`/`.txt` a platí vestavěné skilly“ poslalo dvakrát v eventoidu Korektnost i Bezpečnost na diff testů a návrh v `docs/` neprověřil nikdo. **Rozhodnutí (uživatel, 6. 11. 2026):** smíšený rozsah dostane vlastní zadání nad dokumentací a vestavěné skilly nad zbytkem; rozhoduje přípona. **Zamítnuto – test, který měří jen dokumentaci, počítat k dokumentaci, a vážit podle toho, jestli se mění logika, nebo data testu:** obojí je úsudek nad obsahem souboru, který umí sklouznout, kdežto přípona ne.

Zapracování v eventoidu spotřebovalo přes 400 tisíc tokenů kontextu hlavní session, hlavně čtením plných zpráv agentů. **Rozhodnutí (uživatel, týž den):** agent zapisuje sporné objevy a otázky ve své větvi do sekce `## Otázky dalšího kola` v `todo.md` a vrací jen jejich nadpisy. Zápis přežije kompaktaci a přerušení a čte se, až se na otázku ptá. Sekce je nová, protože ani `## Rozhodnuto k zapracování` (odpovědi), ani `## Parkované v session` (body session) nerozhodnuté otázky průchodu nedrží. **Zamítnuto – strop délky zprávy:** u dlouhé dávky by se zkracovaly právě otázky, ze kterých se rozhoduje. **Zamítnuto – nechat celé zprávy:** cena roste s každou dávkou do konce průchodu.

### Status line: tempo v teploměrech, hranice kontextu, výsledek kontroly

Teploměr kontextu i limitů odlišuje čerpání proti hranici: pod ní zbývající prostor ▓, nad ní plné kostičky v sytém odstínu barvy položky. U limitů je hranicí proporční tempo okna (kostička je sedmina okna, u týdne den), u kontextu pevně tři kostičky – u 1M okna 3/7, tedy zhruba 430k. **Rozhodnutí (uživatel, 16. 11. 2026):** hranice kontextu zůstává na třech kostičkách. Zaplněné tři kostičky (zhruba 290–430k) znamenají „mám přesně vyčerpáno, jsem na hranici“, sytá čtvrtá „kontext je fakt přetažený“. **Zamítnuto sjednotit ji s prahy session ze `skills/handoff.md` (300k a 400k) a počítat ji v tokenech:** při zaokrouhlení na sedminy okna to stejně nikdy přesně nesedne, kdežto hranice na celé kostičce se čte na první pohled. Status line se tak od hlášky `hooks/handoff.py` může lišit o jednu kostičku a je to přijaté.

**Zamítnut i počet volání nástrojů od kompaktace** jako druhá osa délky session vedle kontextu (práh 150 v `handoff.md`): uživatel ho ve status line nepotřebuje a čtení transcriptu by stálo čas při každém překreslení – nad 100MB transcriptem bez kompaktace kolem 0,6 s. Práh dál hlídá jen hook. Přidaný je naopak počet nepushnutých commitů u větve (`↑2`), protože selhaný push autocommitu by jinak nikdo neviděl.

**Volby u limitů (uživatel, 16. 11. 2026).** Rozběhnutá kostička tempa se počítá celá – dnešní příděl je k dispozici hned ráno; zamítnuto počítat jen dokončené dny (během dne by se přečerpání ukazovalo pořád) i matematické zaokrouhlení. Tempo platí i pro 5h limit, přestože tam je kostička zhruba 43 minut. **Přečerpání má plnou výšku, rezerva jiný tvar:** zamítnuty šrafy ▓ a užší znaky pro přečerpání, protože se četly jako nevyčerpaná rezerva, a zamítnuta žlutá a zelená – položka si drží jednu barvu jako zbytek status line, mění se jen sytost (jasná varianta 9x, ne svítivá 3x, ta od 80 % barví celou položku). Rezerva je ▓ v tlumené barvě, vybraná z výčtu blokových znaků místo původního ▒. **Popisky a oddělovač:** první limit v řádku se jmenuje vždycky „Usage“ – s 5h limitem on a týdenní za ním „Weekly“, bez něj (Ultra) týdenní. Položky včetně obou limitů odděluje šedá tečka `·` místo `│`; kontext a limity jsou dvě samostatné položky.

**Čerpání i tempo se zaokrouhlují nahoru (uživatel, 19. 11. 2026).** Rozběhnutá kostička se počítá celá i u čerpání, ne jen u tempa – jeden vzorec pro obojí. Teploměr je varování, ne měření: plný má být dřív, než session zastaví kompaktace nebo než dojde limit, a přesnost nese číslo vedle něj. Chtěné vlastnosti, ne vedlejší účinky: pruh proti číslu nadsazuje nejvýš o kostičku (15 % jsou dvě), první kostička svítí od prvního tokenu a plný pruh přichází od 85,7 %, tedy spolu s červenou kontextu od 85 %. Sytá kostička nad tempem teď naskočí přesně ve chvíli, kdy čerpání sáhne do dalšího přídělu, a tři plné kostičky kontextu odpovídají rozsahu 290–430k popsanému výš. **Zamítnuto zaokrouhlení na nejbližší kostičku**, které platilo do té doby: varovalo o půl kostičky později a přečerpání nad tempo ukazovalo až v půlce dalšího přídělu. **Zamítnuto i „dolů a +1“** pro čerpání: od zaokrouhlení nahoru se liší jen na celých sedminách, tedy u celých procent jen v 0 % a 100 %, kde by potřebovalo výjimku (jedna kostička při nule, omezení osmé kostičky na sedm). Tempo kvůli jednotnosti přešlo také na zaokrouhlení nahoru; od dřívějšího „dolů a +1“ se liší jen v sekundě, kdy okno začíná nebo kdy přesně končí den.

**Výsledek průběžné kontroly** má ve status line vlastní položku před stavem gitu (`✓ ok`, `✗ failed`, `⚠ can't run`) a čte se **jen ze stavu, který si `hooks/verify.sh` už vede** – souboru s otiskem posledního stavu, který prošel. **Zamítnuto, aby hook zapisoval výsledek každého běhu na další místo** (uživatel): status line tak po prvním selhání dál ukazuje předchozí `✓ ok`, protože hook první selhání nezapíše, a jméno padajícího kroku nezná. Obojí je přijaté chování – položka ukazuje výsledek posledního běhu, který hook zaznamenal, ne jistotu o aktuálním stromu.

### Zadání pro subagenty ve skillu leží v `briefs.md`, katalog panelu `/review` v `panel.md`

Soubory se zadáními pro subagenty se ve skillech `/audit`, `/consolidate`, `/proofread` a `/review` jmenovaly `agents.md`. To jméno je obsazené: `AGENTS.md` je konvence instrukcí pro AI agenty pracující v repozitáři (Codex, Cursor a další), čte se i ve vnořených adresářích a na macOS i Windows souborový systém velikost písmen nerozlišuje – jiný nástroj v `~/.claude` by bral zadání pro subagenty jako svoje pokyny. **Rozhodnutí (uživatel, 16. 11. 2026):** zadání jsou `briefs.md` (doslova „zadání“ práce někomu bez kontextu), katalog toho, kdo se v `/review` pouští a kdy, je `panel.md` (složení panelu specialistů).

**Zamítnuto:** `prompts.md` – „prompt“ je v ptydepe zpráva uživatele v session; `subagents.md` – sedí spíš na katalog než na zadání a vedle něj by se pletlo, pro katalog je obecnější než `panel`; `templates.md` – tluče se s výstupní šablonou skillu; `instructions.md` – instrukce jsou `CLAUDE.md` a pravidla, tedy tatáž kolize česky; `assignments.md` – zní jako přidělení, tedy jako katalog. Historické záznamy v `decisions.md` a `done.md` drží původní jména.

### Indikátor průběhu v terminálu je vypnutý (`terminalProgressBarEnabled: false`)

**Rozhodnuto 17. 11. 2026.** Výchozí hodnota je `true`: Claude Code během práce posílá terminálu sekvenci OSC 9;4 a iTerm2 od 3.6.6 podle ní ukazuje proužek průběhu. Uživatel si ho vyzkoušel a nechce ho, takže `false` je vědomá odchylka od výchozí hodnoty, ne pozůstatek. Původní `false` se do repozitáře dostalo 20. 9. 2026 v nesouvisejícím commitu bez důvodu, a když ho 17. 11. 2026 něco přepnulo na `true`, nedalo se dohledat proč – tenhle zápis tomu má příště předejít. Že session ještě pracuje, ukazuje místo toho titulek záložky, který Claude Code nastavuje sám.

### Standardní soubory vznikají prvním zápisem, `/project` se na ně neptá

**Rozhodnuto 23. 11. 2026.** `/project` se po volbě umístění (`docs/` nebo kořen) ptal ještě dvakrát: které standardní soubory založit (README, trojice todo/backlog/done, decisions, rules) a které produktové podklady projekt povede. Obě otázky chtěly rozhodnutí ve chvíli, kdy se o něm nedá nic vědět – jestli projekt bude mít pravidla nebo konkurenci, ukáže až práce. Odpověď se pak stejně hádala a seznam se odklikával.

**Teď:** `/project` se ptá jen na umístění a hned zakládá jen `README.md`, protože má obsah z kroku 1. Ostatní standardní soubory zakládá kdokoliv, kdo do nich má co zapsat – pravidlo stojí jednou v `standards/rules.md`, *Kam co zapsat*, které se načítá do každé session, takže ho zná každý skill i práce mimo skill; podrobnost drží `structure.md`, *Které soubory vůbec vzniknou*. O produktových podkladech rozhoduje krok, který je plní (`/discovery`, `/specify`), podle kritérií v `product.md`, a projekt vede právě ty, které existují. Sekce *Struktura a dokumentace* v `CLAUDE.md` projektu soubory nevypisuje, odkazuje na `structure.md`; `/project update` starý tvar přepíše.

**Zamítnuto – pravidlo opsat do každého skillu, který zapisuje do `docs/`:** dvacet kopií téže věty, které se rozejdou, a práce mimo skill by ho neznala. Ve skillech se jen odstranily věty, které tvrdily opak („nezakládej potichu, nabídni `/project`“ v `/specify`, `/architect`, `/end`).

**Zamítnuto – nechat otázku na produktové podklady jako závazek pro `/end`:** závazek sloužil jen k rozlišení chybějícího dokumentu od nechtěného. To rozlišení teď dělá `/specify` sám, když podklad zakládá nebo nezakládá a jednou větou to zdůvodní. Ztrácí se tím upozornění, že zapsaný podklad dosud nevznikl – vědomě, protože ten seznam vznikal hádáním při založení projektu.

**Pravidlo o trojici todo/backlog/done padlo:** každý z nich vznikne, až do něj je co zapsat; hotová věc bez fronty je legitimní záznam.

**Vedlejší nález:** krok 6 chtěl `AskUserQuestion` s `multiSelect` a „vším předvybraným“. To nástroj neumí – volba nemá výchozí stav –, takže instrukce se nikdy nedala splnit.


### Souhlas průběžné kontroly potvrzuje dialog Claude Code a váže se na repozitář

**Rozhodnuto 23. 11. 2026.** Souhlas `verify.sh --allow` chtěl odpověď „ano“ z terminálu (`/dev/tty`) a znovu se vyžádal po každé změně kontraktu. Uživatel musel pokaždé zkopírovat příkaz do jiného okna a napsat „ano“. Na otázku, jestli to vůbec přidává bezpečnostní vrstvu, zněla odpověď: proti samotnému modelu ne.

**Vyvrácená domněnka:** zápis z 14. 9. 2026 (*Souhlas vydá jen člověk u terminálu*) a `standards/rules.md`, *Přednost pravidel*, uváděly souhlas z terminálu jako mechanismus, který si model nemůže odsouhlasit sám. Nebyl jím: souhlas je obyčejný soubor v `~/.local/state/claude-verify/allowed/`, sandbox je vypnutý a proces s právy uživatele ho zapíše i bez skriptu. Terminál bránil jen tomu, aby si ho model vydal mimochodem.

**Co souhlas doopravdy chrání:** hook běží mimo permission systém a po každé odpovědi spouští příkazy z `CLAUDE.md` repozitáře. Bez souhlasu by se kód naklonovaného cizího repozitáře spustil sám, bez jakékoliv akce modelu. Souhlas tu díru zavírá, ať se vydává jakkoliv. Riziko tím klesá na úroveň všeho ostatního, co Claude v repozitáři dělá.

**Rozhodnutí:**

- **Souhlas spouští Claude a potvrzuje ho permission dialog.** `Bash(*verify.sh --allow*)` a `--revoke` se přesunuly z `deny` do `ask`. Podle dokumentace Claude Code se `ask` ptá i v auto módu a u složeného příkazu (permission-modes, *Explicit ask rules still force a prompt*). Ochrana je stejná jako u terminálu – model si souhlas nevydá mimochodem, a zmanipulovaný model, který jde cíleně, by neprošel ani jedním –, ale uživatel jen klikne.
- **Souhlas se váže na repozitář, ne na znění kontraktu.** Kdo umí commitnout změnu kontraktu, umí commitnout i `package.json` nebo testy, které schválené příkazy spustí bez nového souhlasu. Hook to po vydání souhlasu sám vypisoval, takže opakovaný dotaz nic nechránil. Jedinou věc, kterou otisk opravdu hlídal – cizí repozitář naklonovaný na cestu odsouhlaseného –, teď hlídá první commit repozitáře uložený v souhlasu. Při běhu se ověřuje jen existence toho commitu (`git cat-file -e`), ne výpočet kořene, který by prošel celou historii po každé odpovědi.
- **Kontrola kořene pracovního stromu zůstává**, takže cizí podadresář s vlastním `CLAUDE.md` souhlas dál nedostane.
- **Souhlasy vázané na kontrakt se převádějí bez dotazu.** Sedí-li některý uložený otisk na dnešní kontrakt, je to přesně kontrola, která platila dosud, a hook souhlas přepíše na vazbu k repozitáři. Jinak si vyžádá nový souhlas. Třicet vydaných souhlasů tak nepotřebuje třicet dialogů.

**Zamítnuto – zrušit dialog úplně (`allow`):** zmanipulovaný model by spustil `--allow`, které klasifikátoru auto módu nepřijde podezřelé, a hook by pak mimo klasifikátor spustil podvržené testy. Dialog tu cestu zavírá.

**Zamítnuto – zapnout sandbox:** jen ten by z jakéhokoliv souhlasu udělal skutečnou hranici proti modelu, ale omezil by zápis a síť v každé session.

**Vědomá mez:** fork odsouhlaseného repozitáře má týž první commit. Projde jen tehdy, když někdo vlastní repozitář smaže a na jeho cestu naklonuje cizí fork; zapsáno v `standards/bypass.md`.

### Testy běží souběžně, strop průběžné kontroly zůstává

**Rozhodnuto 23. 11. 2026.** Sada `tests/` za sebou trvala kolem 100 s (104 s už před změnami toho dne) a průběžná kontrola ji po 90 s ukončila, takže v tomhle repozitáři nikdy nedoběhla. Nejpomalejší jsou moduly, které staví dočasné repozitáře: `test_verify`, `test_next`, `test_statusline`, `test_hooks`.

**Rozhodnutí:** klíč `test` pouští `tests/run.py`, který spustí každý modul přes `discover -p` ve vlastním procesu souběžně – kolem 27 s. Moduly mají vlastní dočasné adresáře a přesměrovaný `HOME`, takže souběh nemění, co měří. Ověřeno oběma směry: padající modul vrátí 1 i s výstupem.

**Zamítnuto – zvýšit strop:** mez se nezvedá mimochodem a kontrola po každé odpovědi by trvala přes minutu a půl. **Zamítnuto – zrychlit pomalé testy:** víc práce, a s rostoucí sadou by se problém vrátil.

### Uzavírací skill vypisuje prompt pro novou session vedle `/next`

**Rozhodnuto 24. 11. 2026.** Uživatel po `/end` i `/merge` často ví, čím chce pokračovat, a `/next` ho stejně provede nabídkou – u přerušené práce jen tehdy, leží-li bloků víc, u volného pokračování vždycky. Hotový prompt si zkopíruje před `/clear` a po něm vloží, což je rychlejší. `/next` zůstává rovnocennou cestou a prompt ho nenahrazuje: o tom, kdy se zápis přerušení maže, rozhoduje dál *Jak pokračovat* v bloku, takže prompt jen pošle novou session tam.

**Pravidlo leží v `skills/handoff.md`, ne v `/end`,** protože prompt vypisuje i `/merge`, který závěr `/end` potlačuje a odpověď uzavírá sám. Odkaz jednoho skillu dovnitř fáze druhého zakazuje norma. **Prompt vzniká jen u jediné zjevné cesty.** U rovnocenných cest by prompt vybral za uživatele, a to je práce `/next`.

**Prompt nesmí nést kontext, jen odkaz na soubor.** Prompt, který by opisoval, co se v session domluvilo, by byl druhá kopie zápisu – a hlavně cesta, jak kontext do nové session dostat, aniž by ho kdo zapsal. Potřebuje-li prompt něco, co v souborech není, je to nezapsaná povinnost úklidu; proto se sestavuje před commitem.

**Odrážka má pevné znění a prompt stojí pod ní jako kód v řádku** (doplněno týž den). Volné znění se v ostrých bězích pokaždé poskládalo jinak – „`/clear` a pak v nové session tenhle prompt“, „`/clear`: …“ – a prompt stál jednou na vlastním řádku, jindy uprostřed věty v uvozovkách. Uživatel chtěl prompt na vlastním řádku a barevně, jak terminál vykresluje kód v řádku. **Zamítnuto – citace:** terminál ji zkopíruje i se znakem rámečku na začátku řádku. **Zamítnuto – blok kódu**, původní volba: terminál ho vykreslí jinak než kód v řádku a uživatel ho jako prompt nepoznal. Cenou je, že prompt nesmí obsahovat zpětné apostrofy. **Citace je zakázaná výslovně** (doplněno týž den): první ostrý běh po zavedení pravidla napsal do promptu cesty ve zpětných apostrofech, kód v řádku se tím rozpadl a model sáhl po citaci, kterou pravidlo jmenovitě nezakazovalo. **Šablona odrážky stojí doslova i v `/end` a `/merge`** (doplněno týž den): ani výslovný zákaz citace nepomohl, protože dvě ostré session po něm `handoff.md` vůbec neotevřely – znění odrážky převzaly ze `SKILL.md`, kde bylo opsané, a tvar promptu si domyslely. Pravidla, kdy prompt vzniká a co nese, zůstávají jen v `handoff.md`; šablonu, podle které se závěr píše, má skill před očima a shodu tří kopií hlídá test. **Zamítnuto – příkaz ke čtení `handoff.md` v závěru:** je to zase odkaz, jen silnější, a závěr by stál na tom, že ho model provede. **Zamítnuto – prompt začínající slash příkazem přerušeného skillu:** text za ním by skill dostal jako argument a vyložil ho jako rozsah.

**Odrážka patří jen do `/end` a `/merge` a nová session se nabízí jen z nezbytného důvodu** (doplněno 27. 11. 2026). `/transcript`, který blok *Kudy dál* nemá, si ho v ostrém běhu domyslel z jediné doslovné šablony, kterou znal – té z `/end` –, takže v něm chyběl úklid, a `/learn` poslal do nové session s „nejlépe v nové session“. Šablona `/end` nejmenuje, protože ji vypisuje sám `/end` po úklidu; jinde je to vada. Druhou příčinou byl důvod „krok nedědí nic z rozmyšleného tady“ v `handoff.md` a věta v `rules.md`, že práce, která jen sahá na tytéž soubory, patří do nové session. Uživatel je zrušil: pod prahem se pokračuje v téže session a `/clear` se nenabízí bez nezbytného důvodu – práh kontextu, posudek vlastní práce, krok, který potřebuje čerstvý start. **Zamítnuto – blok *Kudy dál* přímo v `/transcript`** a **plošně ve všech skillech mimo cyklus:** po opravě `handoff.md` je u `/transcript` správná odrážka prosté `/learn <přepis>` a skilly se řídí sdíleným pravidlem.

### Hooky `cc-status` zůstávají, i když iTerm2 3.7.8 stavové tečky v záložkách nekreslí

**Rozhodnuto 30. 11. 2026.** Po aktualizaci iTerm2 na 3.7.8 (binárky v bundlu z 18. 11. 2026) zmizely ze záložek barevné tečky podle stavu Claude Code (pracuje, čeká, hotovo). **Rozbitá není konfigurace:** všech deset hooků `cc-status` v `settings.json` je na místě, `~/.config/iterm2/cc-status` ukazuje na existující binárku v bundlu, Python API je zapnuté a `it2 session get-status` po hooku vrací nastavený stav i barvu tečky. iTerm2 stav zná, jen ho v záložce nevykreslí – nejspíš chyba té verze.

**Vyvrácená domněnka:** volba *Show activity indicator* (`HideActivityIndicator`) tečky nevrátí; zapnula se a ukazuje jen spinner, když v záložce něco běží. Druhá kandidátní volba, *Show status in tab subtitle* v nástroji Session Status (`ShowSessionStatusInTabSubtitle = 0`), se nezkoušela – podle dokumentace skrývá jen text, ne tečku.

**Čím se to nahrazuje:** vestavěný indikátor aktivity (spinner za běhu) a indikátor nového výstupu (modrá tečka po dokončení) – uživateli to stačí. Hooky se nemažou, aby se tečky vrátily samy, až iTerm2 chybu opraví; chybu autorovi iTerm2 nikdo nehlásil.

### Třetí `/slim` nad `structure.md` uvolnil místo pro řetěz navazujících položek

**Rozhodnuto 30. 11. 2026.** Obecný tvar řetězu kroků akce z `~/Speaking` (694 znaků) se do `standards/structure.md` nevešel: soubor měl 12 500 znaků při mezi 12 500 v `tests/test_size.py`. `/slim` uvolnil místo bez přesunu a bez zrušení pravidla:

- **Rovnou:** ASCII strom obou režimů umístění nahradila věta s týmž výčtem souborů; *Konvence zápisu* se zkrátila o polovinu, kterou nese `standards/rules.md`, *Kam co zapsat*; zmizely čtyři věty opakované jinde v souboru nebo v paušálu („Nadpis a první odstavec jsou z bloku metadat“, „Zakládá se, až je co uložit“, „Zapisuj hned, jak rozhodnutí padne“, „Přesouvej průběžně“).
- **Uživatel:** sekce *Soubor vzniká s prvním obsahem* zmizela, protože ji nese paušál („dopředu prázdný nevzniká“) a tabulka *Které soubory vůbec vzniknou*; její zákaz vymýšlet obsah dopředu zůstal jako věta pod tabulkou pro všechny soubory. Odstavec o holém importu zmizel, protože obě pravidla nese úvod `standards/rules.md`, a z něj se zrušil odkaz, který by vedl do prázdna; vědomě se zahodil tip „chceš-li cestu ukázat jako kód, napiš ji dvakrát“.

**Ověřovatel `reader` (Opus)** nenašel ztracené pravidlo, ale dvě vady: zákaz vymýšlet obsah dopředu se při přesunu do řádku tabulky zúžil na pět souborů z `docs/` a přestal platit pro `README.md` (opraveno – věta pod tabulkou), a nová odrážka „nahradí položkou dalšího kroku“ se četla proti „hotové přesuň hned do `done.md`“. **Uživatel rozhodl, že uzavřený krok jde do `done.md`** a položka dalšího kroku se zařadí podle naléhavosti; `~/Speaking`, který krok jen nahrazoval, se dorovnal.

**Zamítnuto:** zvednout mez v `tests/test_size.py` – je to pojistka proti tomu, aby se soubor čtený při každém zápisu do `docs/` znovu nafoukl. Rozdělení podle čtenáře (sekce *Operativní projekt* do souboru čteného jen v operativním projektu) by uvolnilo víc, ale potřeba byla 700 znaků a nový soubor by si žádal spouštěč i test.

### Scénář je uživatelský scénář a pod ním stojí jeho řešení

**Rozhodnuto 3. 12. 2026, rozhodl uživatel.** `scenarios.md` se rozjel do kontrolního seznamu případů a krokových postupů („každý scénář krok za krokem“), čímž se ve vrstvě slilo víc pojmů dohromady. Uživatel je vymezil v `~/Context/Web/ux.md` – persona, uživatelský scénář, user story, use case, user flow, customer journey, wireframe – a scénář tam znamená **situaci, motivaci a cíl uživatele**, psanou jako odstavec a nezávislou na podobě produktu. Pointa: scénář psaný jako sekvence kliknutí předem vybere řešení, které se mělo teprve hledat.

**Z toho plyne:**

- **Pod scénářem stojí řešení:** v zadání use case s hlavním, alternativními a chybovými průběhy, bez obrazovek, protože při `/specify` rozhraní ještě navržené není. **Zamítnuto** psát rovnou user flow (předjímá návrh rozhraní) i nechat tvar na stavu projektu (v jednom souboru by se míchaly dva tvary a nepoznalo by se, které řešení je navržené).
- **User flow doplňuje `/architect`**, když navrhuje rozhraní. **Zamítnuto:** user flow až s implementací (nikdy by se neposoudilo předem) a vědomá mezera do backlogu (user flow by nevznikalo vůbec).
- **`/scenarios` zapisuje nález jako průběh** do řešení scénáře, do kterého patří; nový scénář jen z nové situace člověka. **Zamítnuto:** hledat jen nové scénáře (zapomenuté průběhy by neuhlídal nikdo, a kvůli nim skill vznikl) a nechat formát jen na projektech (skill by dál mluvil o scénářích tam, kde myslí průběhy).
- **`ux.md` se mimo cyklus načítá přes spouštěč ve `~/Context/Web/web.md`.** **Zamítnuto** přidat ho do globálního `CLAUDE.md` – paušál je na mezi a webové projekty `web.md` importují tak jako tak.
- **Eventoid se dorovná vlastním úkolem** v jeho `todo.md`; 872 položek jsou většinou průběhy a přestavba je práce na několik session. **Zamítnuto:** vědomá výjimka (jediný projekt by „scénářem“ myslel něco jiného) a přepsat jen úvod (nesedl by s položkami pod ním). Jeho scénáře vznikly z praxe zadavatele s podobným systémem, a proto se v něm neberou jako hypotézy.

Termín *hlavní scénář* ve smyslu průchodu, kde nic neselže, se tím stal *hlavním průběhem*; rozvahu drží `skills/ptydepe/terms.md`.

### Výčet domén v uživatelském `CLAUDE.md` nese jen spouštěče, obsah drží doménová mapa

**Rozhodnuto 5. 12. 2026, rozhodl uživatel, během `/slim` nad paušálem.** Paušálně načítané soubory měly 49 996 znaků při mezi 50 000 v `tests/test_size.py` a doplnění popisů domén Advertising, Web a Design se nevešlo. Příčinou nebyla komprese, ta proběhla 2. 12. (`9237601`), ale tvar výčtu: každá položka v *Doménových znalostech* vedle spouštěče („načti si ji vždy, když …“) vyjmenovávala i obsah domény, tedy kopii doménové mapy v `~/Context/CLAUDE.md`. Každý nový soubor v doméně tak vyrobil rozejití, `/consistency` ho našel a doplnění shodilo test velikosti.

**Z toho plyne:** položka nese hlavní soubor, krátké pojmenování domény a spouštěč, k tomu podmíněné soubory, jejichž spouštěč stojí v paušálu, protože ho hlavní soubor nepokryje. Ostatní podmíněné soubory domény jmenuje její hlavní soubor, obsah drží doménová mapa. V položce dál stojí hranice a přednost mezi doménami (`Brand/` jako zdroj pravdy, Legal není právní poradna), protože mapa se mimo `~/Context` nenačte. U Design přibyly spouštěče `charts.md` a `claude-slides.md`, které hlavní soubor nepokryje. Úvod sekce to říká jednou větou, aby se výčty nevracely. Úkol doplnit do popisu Advertising publika, feed a řízení změn a do popisu Web `embed.md` tím odpadl. **Zamítnuto:** nechat výčty a místo uvolnit kompresí okolních odstavců (asi 700 znaků) – na tři doplnění by stačilo, ale další soubor v kterékoli doméně by test shodil znovu. **Zamítnuto** také nechat výčty jen u tří domén z úkolů – výčet by měl dva tvary.

**Odrážka o `bypass.md` a `skills/session.md`** („ani odkaz, ani import, vědomě“) z paušálu odešla, protože nenesla pokyn, jen zdůvodnění: `session.md` je mechanika čtení nahrané session a načítají si ho skilly, které transcript otevírají (`/skill`, `/learn`, `/scenarios`); jako povinná četba každé session by byl bez užitku. Spouštěč `bypass.md` se přesunul do projektového `.claude/CLAUDE.md`, *Instrukce pro tenhle repozitář*: jiný nemá, ale registr podle vlastního úvodu platí jen v tomhle repozitáři, takže pokyn „načti si ho“ v globálním souboru by ho posílal číst i v cizích projektech. **Zamítnuto** nechat spouštěč v paušálu – to našel ověřovatel jako posun od popisu k příkazu platnému všude.

### Kaskáda načítání: soubor nese jen to, co platí ve všech situacích, kdy se čte

**Rozhodnuto 6. 12. 2026, rozhodl uživatel.** Jak se znalost načítá od `~/.claude/CLAUDE.md` přes hlavní soubory domén k jejich podsouborům, nemělo pravidla pohromadě. Útržky ležely v úvodu `~/.claude/CLAUDE.md`, v úvodu `standards/rules.md`, v `.claude/CLAUDE.md` (*Co do `~/.claude/standards/rules.md` nepatří*), v `~/Context/CLAUDE.md` (*Struktura*, *Checklist importovaný natvrdo*) a v `skills/slim/catalog.md`. Hlavní soubory domén neměly jednotný tvar (`web.md` má spouštěče rozeseté v textu, `Analytics/` a `Advertising/` rozcestník) a nikde nestálo, kdy má být hlavní soubor domény rozcestník.

**Princip:** soubor v kaskádě nese jen to, co platí ve všech situacích, kdy se čte. Co se uplatní jen v části z nich, jde o úroveň níž a v souboru po tom zůstane spouštěč. Rozcestník je důsledek, ne forma: velká doména se jím stane sama, malá zůstane jedním souborem a `~/.claude/CLAUDE.md` je krajní případ téhož – skoro nic neplatí v každé session, proto je skoro celý rozcestník.

**Zamítnuto – hlavní soubor domény vždy jako čistý rozcestník**, po vzoru kořene: každá znalost by byla o krok dál, malé domény by dostaly soubor navíc a `Web/web.md` by přestal fungovat jako checklist, který si webové projekty importují natvrdo. **Zamítnuto – rozcestník od určité velikosti souboru:** práh je libovolný a neříká, co má jít o úroveň níž.

**Hloubka nejvýš dva kroky od `~/.claude/CLAUDE.md`** v hlavním stromu – kořen → hlavní soubor domény → podsoubor –, počítáno v krocích načtení, ne v adresářích (`Analytics/diagnostics/audit.md` je druhý krok, protože na něj `analytics.md` odkazuje přímo). Hlubší soubor dostane přímý odkaz z úrovně, která se čte, nebo se doména přestaví. Důvod: každý krok je další spouštěč, který model musí vyhodnotit a nepřehlédnout, takže spolehlivost s hloubkou klesá. **Zamítnuto – jeden krok**, jak dosud říkal `skills/slim/catalog.md`: stál na neověřeném tvrzení, že druhý krok se v praxi nenačte, a `gallery.md`, `server.md` a další by mimo webové projekty potřebovaly přímý odkaz z kořene, který by tím narostl. **Zamítnuto – bez limitu, jen měřit:** strom by potichu zhloubněl.

**Hrany jsou čtyři druhy:** import natvrdo (`@`, rozbalí se vždy); podmíněný odkaz v hlavním stromu; přímý odkaz mimo hlavní strom – kořen rovnou na podsoubor, nebo doména na soubor jiné domény; a skill jako vstupní bod, který je pro svůj běh obdobou kořene. Projektové importy jsou samostatné téma a do hlavního stromu se nepočítají.

**Spouštěče stojí v bloku hned pod úvodem souboru**, který má podsoubory – tvarem jako výčet v kořeni: soubor, co drží, kdy si ho načíst; přímé odkazy do jiných domén zvlášť. Je to jediné místo spouštěče; v textu smí stát odkaz na sekci podsouboru, ale bez opakování podmínky. Důvod: skript čte hrany z jednoho bloku, takže graf i kontrola hloubky jsou spolehlivé, a soubor sám ukazuje, co z něj vede kam; model má celý soubor v kontextu najednou, takže pozice spouštěče pro něj nehraje roli. **Zamítnuto – spouštěče v textu u tématu, jen jednotnou větou:** nic by se nestěhovalo, ale hrany by se dál hledaly ve volném textu a přehled by soubor neukázal (`measure.py refs` dnes nevidí ani `web.md` → `gallery.md`). **Zamítnuto – blok i spouštěč v textu:** podmínka na dvou místech se tiše rozejde.

**Pravidla drží `standards/loading.md`**, načítaný odkazem se spouštěčem v kořeni; `skills/slim/catalog.md` a `~/Context/CLAUDE.md` na něj odkazují a nechávají si jen svou deltu (jak se zásah provádí, co je specifické pro `~/Context`). **Zamítnuto – `standards/cascade.md`:** „kaskáda“ se v konfiguraci čte jako pořadí přednosti (CSS, nastavení) a pletla by se s *Předností pravidel*; v textu se o kaskádě načítání mluvit dál smí. **Zamítnuto – `standards/structure.md`:** drží standardní soubory `docs/` projektu a čte se při každém zápisu do nich, takže by tohle téma platil každý takový zápis.

**Spouštěč rodiče pokrývá situace všech jeho potomků** (podnět uživatele): chybí-li v něm situace, ve které se má načíst podsoubor, nenačte se rodič, a tedy ani podsoubor. Vyjmenovávají se **situace, ne témata**, a jen ty, které obecné slovo spouštěče samo nezahrne – galerie je „práce na webovém rozhraní“, viditelnost značky v odpovědích AI asistentů (`Web/llm.md`) není. Vejde-li se situace potomka do spouštěče rodiče jen tak, že by se rodič načítal i tam, kde nemá (slajd by kvůli `Text/typography.md` tahal celý `text.md`), dostane potomek přímý odkaz z úrovně výš.

**Graf se vyrábí skriptem, ne kreslí ručně**: sdílený skript ve `skills/` čte bloky spouštěčů a vydá hrany, hloubku i obrázek; ručně kreslený graf zastará první změnou. **Blokující test** hlídá hloubku, soubor znalosti, ke kterému nevede cesta z kořene ani ze skillu, a spouštěč mimo blok; doménový běží v `.tests/` repozitáře `~/Context`, protože veřejné CI konfigurační vrstvy soukromý `~/Context` nevidí. Jestli spouštěč rodiče pokrývá situace potomků, strojem ověřit nejde – to je práce čtenáře v `/consistency`.

**Revize téhož dne – balíček se počítá jako jeden uzel.** Limit dvou kroků padl na předpokladu, že dnešní stav ho až na pár výjimek splňuje; měření ukázalo kolem osmdesáti souborů ve třetím kroku, celé knihovny metod v `Marketing/methods/` a šablony v `Analytics/documentation/` (`marketing.md` → `methods/kotler/kotler.md` → `methods/kotler/segmentation.md`). **Balíček** je adresář, jehož hlavní soubor se jmenuje jako on (`kotler/kotler.md`): obsah jednoho postupu, jehož části se počítají do hloubky jako hlavní soubor. Důvod: krok uvnitř balíčku nevyžaduje rozpoznat novou situaci – kdo otevřel `kotler.md`, ten Kotlera používá a rozcestník metody ho vede krok po kroku. **Zamítnuto – prostě tři kroky:** jednodušší, ale třetí úroveň by směla vzniknout i v situačním větvení, kde spolehlivost doopravdy klesá. **Zamítnuto – striktně dva kroky:** `marketing.md` a `analytics.md` by vyjmenovaly všech osmdesát souborů a narostly o několik kB, které platí každá marketingová a analytická práce.

**Druhá revize téhož dne – balíček je ucelené podtéma, ne jen postup.** Při převodu `Analytics/` se ukázalo, že `analysis/analysis.md` (15 souborů) a `maturity/maturity.md` mají tvar balíčku, ale jsou to situační rozcestníky podoblasti („predikce → tenhle soubor, A/B test → tamten“), takže podle první revize by jejich části byly třetí krok. Rozhodl uživatel: zůstávají balíčkem a definice se rozšiřuje na ucelené podtéma domény s vlastním rozcestníkem. **Cena:** limit dvou kroků teď u podtémat s vlastním adresářem fakticky dovoluje třetí situační krok; mělké zůstává větvení, které adresář nemá. **Zamítnuto – přímý odkaz z kořene na oba rozcestníky** (doporučená varianta, asi 250 znaků v paušálu) a **rozpuštění obou rozcestníků do bloku `analytics.md`** (soubor čtený při každé analytické práci by narostl o několik kB).

**Doplnění 6. 12. 2026 – totéž platí pro `Analytics/ai/ai.md`.** Má tvar balíčku a jeho část `ai/conversational.md` se čte až za ním a v jiné situaci (konverzační analytika pro neanalytiky), tedy týž případ; při převodu zůstal nerozhodnutý. Rozhodl uživatel: zůstává balíčkem jako podtéma „analytika s AI“. Odkazy z něj na AI pasáže jinde v doméně (`analysis/semantic.md`, `diagnostics/audit.md`, `systems/gtm.md`) nejsou kroky balíčku, ale odkazy v textu na soubory s vlastním spouštěčem v bloku `analytics.md`. **Zamítnuto – `ai/conversational.md` přímo do bloku `analytics.md`** (jako už stojí `ai/connectors.md`): třetí krok by zmizel, ale podtémata téže domény by se řešila dvojím způsobem.

**Třetí revize 14. 12. 2026 – mez tři kroky, balíček se ruší.** Balíček byl třetí krok pod jiným jménem: povolil ho všude, kde se adresář pojmenoval jako jeho hlavní soubor, a druhá revize ho rozšířila i na situační rozcestníky podoblastí, takže argument „krok uvnitř balíčku nevyžaduje rozpoznat novou situaci“ přestal platit. Rozhodl uživatel: hloubka je poctivě nejvýš tři kroky od kořene i od skillu, čtvrtý je zakázaný a řeší se přestavbou. **Spolu s balíčkem padá i výjimka ze čtení:** hlavní soubor podadresáře se nečte celý a na své části vede jen z bloku `## Kdy si co načíst`, i u postupu, kde je tabulka kroků obsahem. **Cena:** dvacet hlavních souborů v `~/Context` (`Marketing/methods/`, `Analytics/analysis/`, `Analytics/documentation/`) dostalo blok a u postupů stojí soubory kroků v bloku i v tabulce *Pořadí kroků* – tabulka nese pořadí a výstup, blok situaci. **Zamítnuto – nechat výjimku ze čtení bez jména** (doporučená varianta: hlavní soubor podadresáře se čte celý, v `~/Context` by se nic neměnilo): zůstala by výjimka z jediného místa spouštěče, kterou kontrola pozná jen podle jména souboru. **Zamítnuto – striktně dva kroky a zrušit balíčky přímými odkazy:** platí důvody první revize, hlavní soubory domén by narostly o desítky položek.

**Úklid přímých odkazů z kořene 14. 12. 2026.** Po revizi graf ukázal ve sloupci 1 soubory, na které kořen odkazoval přímo, přestože jejich situaci pokrývá spouštěč hlavního souboru domény. Zrušeny jsou přímé odkazy na `Design/slides.md`, `charts.md` a `claude-slides.md` (prezentace i graf jsou vizuální tvorba, kterou spouštěč `design.md` pokrývá – dřívější důvod „čtou se i tam, kde celá doména nemusí“ neplatí, obecná pravidla vizuálu platí i pro slajd a graf), `Web/metadata.md`, `Text/phrases.md`, `Coding/modeling.md` a `architecture.md` (spouštěč `coding.md` se rozšířil o návrh modelu a stavbu aplikace) a samostatná položka `Web/admin.md` (přešla do bloku `web.md`, spouštěč `web.md` jmenuje administraci a interní nástroj). Přímý odkaz zůstává jen u `Text/typography.md`, `Text/copy.md`, `Text/english/` a `Coding/quality.md`, jejichž situace leží mimo spouštěč hlavního souboru. Rozhodl uživatel.

### Push do veřejného repozitáře hlídá jména klientů

**Rozhodnuto 6. 12. 2026.** Že se ve veřejném repozitáři nejmenují klienti, říkal jen `.claude/CLAUDE.md`, *Výjimky z obecných pravidel* – text, který čte tentýž model, co zápis píše, takže hranici neudrží (`~/.claude/standards/rules.md`, *Přednost pravidel*). A push do veřejného repozitáře vzít zpátky nejde. Pravidlo proto vynucuje globální `githooks/pre-push` s logikou v `githooks/clients.py`: při pushi na GitHub zjistí, jestli je repozitář veřejný, projde přidané řádky, cesty souborů a popisy odcházejících commitů a na jméno klienta push zastaví. Obcházení drží `standards/bypass.md`.

- **Při pushi, ne při commitu.** Únik nastává až pushem; kontrola při pushi chytí i merge, cherry-pick a rebase, které hookem při commitu neprojdou, a síť, kterou zjištění veřejnosti potřebuje, je při pushi k dispozici. Cenou je, že nalezený commit se musí lokálně opravit. **Zamítnuto – při commitu** a **obojí**.
- **Kód veřejně, jména soukromě.** Jména se nikam neopisují, berou se za běhu z názvů složek v `~/Clients`, profilů v `~/Context/Organizations` a soukromého seznamu tamtéž (doplněné značky, podprojekty, výjimky). Testy jedou na vymyšlených jménech. **Zamítnuto – všechno v `~/Context`:** výkonný kód a hooky patří do `~/.claude`, `~/Context` drží data.
- **Jméno se hledá jako kmen s až třemi písmeny koncovky**, bez ohledu na velikost písmen, aby se chytilo skloňování; falešné poplachy řeší výjimky v soukromém seznamu a jméno, které je zároveň běžné slovo, se tam dá omezit na přesnou velikost písmen. **Zamítnuto – jen celé slovo:** proklouzne každý skloňovaný tvar.
- **Veřejnost se zjišťuje dotazem na GitHub bez přihlášení**, který projde jen u veřejného repozitáře – bez závislosti na `gh` a jeho přihlášení. Remote mimo GitHub se bere jako soukromý. **Když dotaz selže, kontroluje se jako u veřejného:** push bez nálezu projde, se jménem se zastaví i do soukromého. **Zamítnuto – zastavit vždy** (každý výpadek by zastavil i běžné pushe) a **pustit s varováním** (únik by prošel právě v nejisté chvíli).
- **Hlídá se všechno, co push na GitHubu zveřejní**, ne jen přidané řádky: cesty souborů ze seznamu změn (prázdný, binární i jen přejmenovaný soubor diff řádek s cestou nemá), řádky přidané až merge commitem, popisy commitů s autorem, jména refů a zprávy anotovaných tagů. U nové větve se vylučují jen commity, které už má cílový remote – commit poslaný dřív do soukromé zálohy jde do veřejného teprve teď.
- **Obchvat z Claude zastaví `git-guard.py`:** `git push --no-verify` i jeho zkratku, přepsaný `core.hooksPath` a proměnné `GIT_CONFIG_*` před příkazem – po nich by model sáhl právě ve chvíli, kdy ho kontrola zastaví. Člověk smí hook z terminálu obejít; trvale se falešný poplach řeší výjimkou v soukromém seznamu.
- **Testy napsal někdo jiný než autor** (`~/.claude/standards/rules.md`, *Ověřitelná kontrola místo dojmu*) a jejich první běh našel čtrnáct děr – z toho deset, kudy by jméno prošlo. Výčet je v `standards/bypass.md`.

### Managed settings jsou výtah ze `settings.json`, ne druhý seznam pravidel

Pravidla, která mají držet i proti agentovi, stojí navíc v managed settings (`/Library/Application Support/ClaudeCode/managed-settings.json`). Ten soubor patří rootovi a Claude Code pod uživatelem ho nepřepíše, kdežto `~/.claude/settings.json` agent přepsat umí (v režimu auto to posoudí jen klasifikátor). Na Macu to funguje i bez organizace: `deny` z něj zastaví Read i `cat` v shellu, bypass se nezapne a bez `sudo` soubor nejde změnit; začne platit až v nové session.

- **Zdrojem zůstává `settings.json`, managed soubor vyrábí `tools/managed.py`.** Ručně psaný druhý seznam by se s prvním rozešel, a protože se mění jen přes heslo, nikdo by ho nedorovnával. `managed.py --check` řekne, jestli nainstalovaný soubor se zdrojem sedí. **Zamítnuto – pravidla jen v managed settings** (z veřejného `settings.json` by zmizela a kdo konfiguraci převezme, o ochranu přijde) a **ručně psaný soubor s pár pravidly** (rozejde se).
- **Do výtahu jdou jen zákazy vybrané výslovně v `tools/managed.json`** (seznam `wall`), k tomu vždycky `disableBypassPermissionsMode: "disable"`. Dnes to jsou `Read` a `Edit` na tajemství a nástroje Gmailu. Zákazy nevratných git příkazů zůstávají jen v uživatelském nastavení: hlídají historii, ne únik, a patří k nim osobní aliasy, které do nepřebitelné politiky nepatří. **Zamítnuto – celý `deny`.**
- **Výběr je výslovný, ne odvozený z tvaru zápisu** (rozhodnuto 20. 12. 2026). Co patří do zdi, kterou agent bez hesla správce nepřeleze, je rozhodnutí o každém zákazu, ne vlastnost jeho syntaxe. Výběr podle začátku zápisu (`Read(`, `Edit(`, `mcp__claude_ai_Gmail__`) selhal v nezávislých testech tiše oběma směry: zkrácený zákaz celého Gmailu a zákaz klíčenky přes Bash do zdi nepropadly, osobní `Edit(…)` by propadl. **Rozhodnutý musí být každý zákaz** – ve `wall`, nebo v `outside` s neprázdným důvodem; nerozhodnutý zákaz, položka výběru, která v `deny` už není, zákaz v obou seznamech naráz, výjimka s `!` ve zdi a nečekaný typ v kterémkoli souboru výrobu výtahu zastaví (`errors()` a `problems()` ve skriptu, test `test_real_settings_are_fully_marked`). `--check` navíc vypíše, které zákazy by reinstalace ze zdi vyřadila a které přidala, takže zákaz smazaný z obou souborů naráz se ukáže aspoň při instalaci. **Zamítnuto – kontrolovat jen zákazy, které vypadají ochranně** (první verze téhož dne): druhý čtenář bez kontextu našel šest druhů tajemství a pošty, které odhad nepoznal (jiný poštovní konektor, `sendmail`, celý příkaz `security`, výpis tokenu, `~/.pgpass` přes Bash, glob `*__send_message`), a falešné poplachy (`.aws-sam`, `.keynote`); každá záplata seznamu slov by nechala další díru. Cena je řádek v `managed.json` u každého nového zákazu – a ten řádek je přesně rozhodnutí, o které jde. **Seznam leží v `tools/managed.json`, ne jako vlastní klíč v `settings.json`:** dokumentace Claude Code neříká, co udělá s neznámým klíčem, jen že soubor s hodnotou, kterou schéma odmítne, se nenačte celý – i se všemi zákazy. Text zákazu tak stojí dvakrát a rozejití hlídá táž kontrola v obou směrech. **Zamítnuto – rozšířit prefixy** (záplata: dál hádá podle tvaru a každý nový tvar je nová tichá díra) **a rozhodovat podle chráněného cíle** (že je `security find-generic-password` čtení hesel, z textu pravidla nevyčte, takže potřebuje ruční seznam – tedy totéž co označení, jen s hádáním navíc). Holé `Read` a `Edit` do zdi nepatří v žádné podobě: nástroj by odebraly natrvalo a bez `sudo` nevratně.
- **Pravidlo proti úpravě samotného `settings.json` je ve výtahu připravené vypnuté** (`Edit(~/.claude/settings.json.DISABLED)`) a zapíná se ručně v managed souboru smazáním přípony. Zapnuté by Claudovi zakázalo upravit si nastavení i na žádost, takže standardně platí jen v ukázce. **Zamítnuto – zakomentované pravidlo:** soubor je JSON, a managed settings, které nejdou načíst, nespustí žádnou session. **`--check` bere zapnutou i vypnutou podobu toho pravidla jako shodnou** a stav jen vypíše (rozhodnuto 20. 12. 2026): pravidlo se zapíná ručně v nainstalovaném souboru, výtah ho nese vždy vypnuté, a bez toho by zapnuté pravidlo hlásilo rozdíl trvale a skutečný rozdíl v zákazech by v tom poplachu zapadl. Proto `--check` porovnává nainstalovaný soubor s výtahem jako data, ne jako text. **Zamítnuto – porovnávat text a zapnuté pravidlo nahradit v něm řetězcem:** stačí jiné odsazení po ruční úpravě v `sudo nano`, a kontrola hlásí rozdíl, který žádným rozdílem v zákazech není.
- **Instalaci pouští člověk** příkazem, který skript vypíše (`osascript … with administrator privileges`, okno s heslem správce). Agent ji spustit může, ale bez hesla neprojde – a heslo do okna, které otevřel agent, se nepíše naslepo.
- **Štítkové nástroje Gmailu do zákazů nepatří, smazání oklikou přes `TRASH` nedovolí** (ověřeno 20. 12. 2026 na testovacím mailu ve schránce uživatele). Zákaz `trash_message` a `trash_thread` by se dal obejít, kdyby šlo přidat systémový štítek `TRASH` jiným nástrojem. Konektor to odmítá: `update_message_labels`, `label_message` i `label_thread` s `TRASH` skončily chybou `invalid argument` a štítky mailu zůstaly beze změny. `update_thread_labels`, který podezření jmenovalo, konektor nenabízí. **Vyvrácená domněnka:** štítky jsou cesta ke smazání. Platí pro konektor, jak se chová dnes: kdyby začal `TRASH` přes štítky přijímat, patří `label_message`, `label_thread` a `update_message_labels` do `deny` v `settings.json` i do `wall` v `tools/managed.json`.

### Šifrovaného klienta odemyká a zamyká zsh funkce, ne skill

`unlock` a `lock` v `tools/lock.zsh` připojují a odpojují šifrovaný obraz klienta (`<klient>.sparsebundle`) do složky stejného jména vedle něj. **Hledají v aktuální složce, ne natvrdo v `~/Clients`** (rozhodl Honza 7. 12. 2026): obraz se odemkne tam, kde leží, a uvnitř odemčeného klienta se hledá o patro výš. **Je to deterministická akce, takže na ni není potřeba model:** skript je rychlejší a nic nestojí, a překlepy a zkratky, kvůli kterým se nabízel skill, zvládne doplňování Tabem a výběr podle začátku jména. **Zamítnuto – skill `/client`** (s podobou podle místa spuštění) **i dvojice skillů** (`/open` a `/close`, pak `/unlock` a `/lock`).

- **Funkce, ne skript:** mění pracovní složku shellu – `unlock` do klienta vstoupí, `lock` z něj vystoupí, protože shell stojící v klientovi by odpojení sám blokoval.
- **Bez násilného odpojení:** macOS odmítne odpojit obraz, ve kterém něco běží (session Clauda, otevřený soubor), a `lock` jen řekne, co ho drží. Je to pojistka proti zamčení klienta pod rukama, ne překážka. Zamítnuto: `diskutil unmount force` a hlídač na pozadí, který počká na konec session.
- **Připojení přes `diskutil image attach --mountPoint`:** složku při připojení založí a po odpojení smaže. Zamítnuto `hdiutil attach -mountpoint`, které chce existující složku a nechá ji ležet – do prázdné složky zamčeného klienta by se dalo zapsat nešifrovaně.
- **Zakládání obrazu ani převod nešifrovaného klienta funkce nedělají:** heslo by muselo projít přes ně, a kdyby je pustil agent, přes něj. Obraz se zakládá v Disk Utility.
- **Složka `shell/`:** nejvyšší úroveň repozitáře je dělená podle toho, kdo soubor spouští; `lock` a `unlock` spouští uživatelův shell, ne Claude Code ani git (vzor `githooks/`). Zamítnuto `hooks/` (to spouští Claude Code) a funkce rovnou v `~/.zshrc` (bez gitu a testu).

### Blok spouštěčů smí mít skupinu se společnou situací a cestu

**Rozhodnuto 18. 12. 2026** při `/slim` nad `~/Context/Analytics/analytics.md`, rozhodl uživatel. Tvar položky „`soubor` – co drží – načti si ho, když …“ nutil soubory se společnou situací opakovat ji celou a pořadí čtení zapisovat z obou stran („první krok, po něm X“ a u X „po Y“); blok domény Analytics tím při převodu na kaskádu narostl ze 782 na 12 222 znaků a společná podmínka se při úpravě rozcházela. `standards/loading.md`, *Spouštěč*, proto připouští skupinu (situace jednou jako tučný úvod, položky jen s tím, co drží, a situací navíc) a cestu (`a.md` → `b.md`). `loading.py` čte v bloku každou cestu v backticku jako hranu, takže kontrola se nemění. Riziko je, že položka se situací navíc se pod úvodem skupiny čte jako podmíněná skupinou – tak se při převodu Analytics dostal pod „řešíš kampaň“ propad tržeb; situace navíc, která skupinu nepředpokládá, to musí říct výslovně („i mimo řešení kampaně“). **Zamítnuto:** ponechat tvar a jen škrtat opakované pořadí – ubere zhruba tisíc znaků a příčinu nechá.

### Čtvrtý `/slim` nad paušálem: prompt pro novou session ve vlastním souboru, výklady k jejich čtenářům

**Rozhodnuto 19. 12. 2026, rozhodl uživatel, během `/slim` nad konfigurační vrstvou.** Paušál měl 50 489 znaků proti mezi 50 000 v `tests/test_size.py` a průběžná kontrola byla červená; přetáhla ji nová pravidla v `standards/rules.md`, každé samo oprávněné a většinou platné v každé session. Pravidlo, které by text navíc vyrábělo, se nenašlo – mez zafungovala, jak měla.

- **Sekce *Prompt pro novou session* se přesunula z `skills/handoff.md` do `skills/continue.md`.** Podle vlastního textu se týká jen `/end` a `/merge`, ale četl ji každý skill, který píše *Kudy dál*. Co místo promptu píše jiný skill, zůstalo v `handoff.md`, *Blok Kudy dál*, protože to platí pro všechny. Test šablony čte nový soubor. **Zamítnuto – jméno `prompt.md`:** „prompt“ je v téhle vrstvě cokoliv (zadání agenta, prompt uživatele), soubor drží jen tvar navázání v nové session. `continue.md` koliduje s `claude --continue`, které obnovuje tutéž konverzaci, ale to uživatel vzal.
- **Výklad ke kontraktu příkazů** (proč pomlčky, proč `format` filtruje příponu) se přesunul z `.claude/CLAUDE.md` do `tests/README.md`, kde je zbytek té rozvahy; v kontraktu zůstala věta „pomlčky jsou rozhodnutí, ne díra“ s odkazem.
- **Odstavec o vynucovací vrstvě** (zakládá se s testem, který ji zkusí obejít) se přesunul z `rules.md`, *Ověřitelná kontrola místo dojmu*, do `~/Context/Coding/quality.md`, *Vynucovací vrstva se testuje jako kód, obousměrně*, která už držela jeho obsah a pro pointu odkazovala zpátky. Spouštěč `quality.md` v `CLAUDE.md` dostal situaci „stavíš vrstvu, která něco vynucuje“.
- **Záznamy v *Review*** projektového `CLAUDE.md` se zkrátily na nález, nosná fakta důvodu, náhradu, podmínku zrušení a lokaci.
- **Komprese bez změny významu** v `rules.md`, `CLAUDE.md`, `ptydepe.md` a `handoff.md`: zdvojené pointy, výklad mechanismu, odkazy na to, co drží jiný soubor; úvodní odstavec `rules.md` o importu domén se sloučil do `CLAUDE.md`, *Doménové znalosti*, který totéž říkal.

**Zamítnuto – pravidla o stavbě struktury do podmíněného standardu** (*Vše o jedné věci*, *Cílová skupina*, *Naming*, *Generic-base*, *Jednoduchost*, „co se týká víc oblastí“, zhruba 2 200 znaků): je to prevence pro činnost, která se děje skoro v každé session, a spouštěč by se při zakládání souboru přehlédl.

**Výsledek:** paušál 50 489 → 47 659 znaků, `.claude/CLAUDE.md` 12 039 → 10 403, `handoff.md` 15 868 → 10 385 (`continue.md` 4 510). Odhad byl kolem 43 500; komprese `rules.md` dala méně, než se čekalo, protože většina jeho textu jsou podmínky a rozsahy, ne vata. Čtenář bez kontextu našel pět ztracených podmínek a všechny se vrátily: hloubka delegace v paušálu (čte ji i subagent), „buď připravené na demo, nebo se smí rozbít“, doporučená délka `header`, obsah nabídky přerušení, který hláška hooku nad 400k nenese, a pravidlo lintru ve spouštěči `quality.md`. `handoff.md` dostal mez 11 000 v `tests/test_size.py`.

### Pokus: ptydepe bez importu do každé session

**Rozhodnuto 19. 12. 2026, rozhodl uživatel.** `standards/ptydepe.md` vznikl proto, že se Claude chytal náhodných slov z konverzace a používal je napříč projekty, až mluvil nesrozumitelně. Otázka zní, jestli je tabulka v každé session pořád potřeba. Introspekcí se to rozhodnout nedá: model se mezi sessions nic neučí, takže dnešní čistá řeč je dílem tabulky v kontextu, vyčištěných souborů a novějšího modelu – a co z toho by stačilo samo, ukáže jen měření.

**Pokus:** import z `CLAUDE.md` je od 19. 12. 2026 vypnutý; soubor zůstává a vede na něj odkaz se spouštěčem „když rozhoduješ o termínu samotném“, takže `/ptydepe` ho čte i zapisuje dál. Obecné pravidlo *Nezaváděj neustálené termíny* v `rules.md` platí dál. Paušál se tím zmenšil o 6 774 znaků. Vyhodnocení od 9. 1. 2027 (`docs/todo.md`).

**Měření.** (1) Výskyty termínů v textu odpovědí hlavní session ve všech transcriptech `~/.claude/projects/**/*.jsonl` (bez subagentů), bez odpovědí, které zmiňují `ptydepe` nebo `terms.md`, na 100 tisíc znaků. Pevný seznam kořenů, malými písmeny a ne uprostřed slova či cesty: baseline, debrief, drift, explorer, fan-out, fresh-reader, frontmatter, chirurgick, koncové věty, koncových vět, pre-flight, preflight, próz, ráčn, rodný list, rodného listu, skeptik, sond, stub, šťastn, tabulky/tabulka švů, viséc/viséč, vizitk, zelená linka, zelené linky, zamluven, kotv, ukotv, tah/tahu/tahy. Termíny s běžným legitimním užitím (brána, role, standard, úhel, voda, plot) se nepočítají. Výchozí stav se zapnutým importem: 28. 11. – 18. 12. 2026 **2,32** (67 výskytů, 37 z nich „baseline“, 18 „kotv“), 7. 11. – 27. 11. 2026 **1,52** (47). (2) `/ptydepe suggest` nad soubory změněnými během pokusu – hledá i termíny, které v tabulce nejsou, a to je hlavní riziko.

**Vidlička:**
- **do 3 na 100 tisíc a `/ptydepe suggest` nenajde nový nezavedený termín rozšířený do souborů** → import zůstává vypnutý; tabulka žije jako podkladový soubor `/ptydepe`.
- **3 až 5 na 100 tisíc** → rozhodne ruční prohlídka výskytů: legitimní užití (kotva odkazu, baseline v analytice) se nepočítá; zbývá-li drift, import se vrací.
- **nad 5 na 100 tisíc, nebo nový nezavedený termín ve dvou a více souborech či projektech** → import se vrací hned a pokus se uzavře jako vyvrácený.
- **Všimne-li si uživatel během pokusu rozjetého termínu**, import se vrací okamžitě, bez čekání na měření.

Slabina měření: počítá jen známé termíny, takže hlavní signál o nových slovech dává `/ptydepe suggest`; a období pokusu spadá do svátků, kdy se pracuje méně – proto se normuje na znaky, ne na čas.

### `/slim skills/findings.md`: redukce na jádro bez dělení

**Rozhodnuto 19. 12. 2026, rozhodl uživatel.** `skills/findings.md` čte celý každý skill, který prochází nálezy (zhruba dvacet souborů skillů na něj odkazuje). Byl psaný jako obhajoba – skoro každé pravidlo neslo odstavec „proč“ a několik jich říkalo totéž dvakrát. **Redukce na jádro** nechala pravidla, podmínky, výjimky, tabulky a šablony, sloučila *Pracnost není spornost* s *Objem důvod k dotazu není*, z *Ohlášené akce* nechala jen deltu k `rules.md` a výjimku pro zadání subagentů odkazem na `rules.md`, *Single source of truth*. Nadpisy zůstaly beze změny. 25 003 → 19 629 znaků (odhad byl 16–17 k; *Zapracování* a zápisy jsou skoro celé podmínky). Čtenář bez kontextu našel pět posunů a všechny se vrátily: běžné kritérium u vedlejších vad `/consolidate` a u nálezů čtenářů `/end`, zákaz převlečené trojice voleb a mřížky i proti šabloně skillu, rozsah „celý tvar platí na každou položku“ a příklad odborného pravidla.

**Zamítnuto – oddělit *Zapracování* do podsouboru:** čtou ho všechny skilly, které jdou po kolech, ve stejném běhu jako zbytek; ušetřilo by to jen `/audit` a `/legal`.

### Meze velikosti podle úrovní načítání a vlastní mez každého souboru

**Rozhodnuto 20. 12. 2026, rozhodl uživatel.** `tests/test_size.py` hlídal mimo paušál tři ručně vybrané soubory s mezí od oka. Měření nad transcripty za 30 dní (431 hlavních session) ukázalo, že výběr nesedí: `standards/lifecycle.md` se četl v 0,5 % session a `skills/handoff.md` v 1,9 %, kdežto `standards/delegation.md` (32 %), `skills/preflight.md` (21 %) a `standards/evidence.md` (10 %) mez neměly. Čtení úseku se počítalo jako čtení souboru, u velkých souborů je tedy podíl horní odhad.

**Které soubory mez mají – povinně celé úrovně hlavního stromu (`standards/loading.md`):** paušál (uživatelský i projektový `CLAUDE.md` s jejich `@` importy), každý soubor ve `standards/`, každý sdílený `skills/*.md`, `~/Context/CLAUDE.md` a hlavní soubor každé domény podle tabulky *Struktura* v `~/Context/CLAUDE.md` (doména s „–“ hlavní soubor schválně nemá). Testy úrovně odvozují z adresářů a z importů, takže nový soubor bez meze je shodí a výčet se nerozejde se skutečností. Navíc mez dostanou soubory, které si některý projekt importuje natvrdo (v něm jsou paušálem), a soubory čtené v aspoň 5 % session, bez záznamů v `docs/` a dat. Tyhle dvě skupiny se vyjmenovávají ručně a pokrytí kontroluje `skills/slim/scripts/measure.py limits` nad transcripty a projekty na tomhle počítači, ne CI – projekty ani transcripty v něm nejsou a test, který by padal podle toho, jak se poslední měsíc pracovalo, by se choval nahodile.

**Výše meze – vlastní pro každý soubor:** dnešní velikost + 10 %, nahoru na násobek 2 500. Meze leží jako data v `tests/size.json` a `~/Context/.tests/size.json`, vzorec jen v `measure.py`. **Mez je západka:** `measure.py limits --write <soubor>` ji po `/slim` přepočítá z nové velikosti a zvýšit ji dovolí jen s `--raise`. Proto u souborů, které mez už měly, zůstala nižší z obou hodnot (`structure.md` 12 500, `lifecycle.md` 14 000, `handoff.md` 11 000, `Training/training.md` 30 000). Součet paušálu má jako jediný společnou mez, protože ty soubory se opravdu načítají spolu, a i ta je ze vzorce: 40 958 → 47 500 místo dosavadních 50 000. (Revidováno 20. 12. 2026 na pevných 45 000: *Společná mez paušálu je pevných 45 000 znaků*.) **Nižší mez rozhodl uživatel proti doporučení nechat 50 000 kvůli pokusu s vypnutým importem `ptydepe.md`:** návrat importu (6 774 znaků) by se pod 47 500 nevešel, ale volná mez by mezitím dovolila ostatním souborům paušálu tiše dorůst do místa, které se pro něj drží. Návrat importu tak bude vědomé rozhodnutí – uvolnit místo, nebo zvednout mez.

**Zamítnuto:**
- **Společná mez pro celou úroveň**, s výjimkami nebo bez – velké soubory hned shodí a malým dá zbytečnou volnost; úroveň 2 má rozpětí 2 345–41 800 znaků a hlavní soubory domén 2 450–37 261 bez jasného shluku.
- **Výběr jen podle naměřené četnosti** – seznam by se mezi přegenerováními rozešel; četnost proto jen doplňuje povinné úrovně.
- **Nejdřív `/slim` všech souborů, teprve pak meze** – zhruba padesát samostatných session a celou tu dobu bez meze. Západka dá stejný výsledek, mez z optimalizované velikosti, a soubory přestanou růst hned.

### `/slim standards/delegation.md`: komprese a přesun dvou odrážek k jejich čtenářům

**Rozhodnuto 20. 12. 2026, rozhodl uživatel.** `standards/delegation.md` se čte ve 32 % session, nejčastěji ze souborů mimo paušál, a za dva měsíce narostl z 4 651 na 6 373 znaků. Žádné pravidlo text navíc nevyrábělo – přibývaly poznatky z incidentů jako nové odrážky. Výsledek 6 373 → 5 345 znaků:

- **Úvodní věta sekce *Velké průzkumné úkoly deleguj*** („nabídni delegaci“) se rozcházela s paušálním `standards/rules.md`, *Mechanickou práci deleguj*, který mechanickou práci deleguje vždy a výjimku žádá nahlas. Platí `rules.md`; úvod se mu přizpůsobil.
- **Odrážka o agentovi v pomocném worktree** (zablokované úpravy shellem) se přesunula do `skills/findings.md`, *Zapracování* – jediné místo, které agenty v pomocném worktree pouští.
- **Odrážka o souhrnu panelu** (počet agentů, model a effort) se přesunula do `skills/skills.md`, *Model, effort a delegace* – je to norma tvaru výstupu skillu, ne pokyn pro chvíli puštění agenta; řádek *Spotřeba* nesou šablony panelových skillů a tvar hlídá `tests/test_skills.py`.
- **Komprese:** trojí opakování „chyba v návrhu a ověření se násobí“ sloučené do úvodu sekce *Model a effort podle úkolu*, zkrácená zdůvodnění, vypuštěné odkazy na dokumentaci modelů pod tabulkou. Ověřovací čtenář našel pět posunů významu (uzavřený výčet místo „ke každé realistické situaci“, vypadlý verdikt o iterativním kódu, pokyn vytěžit strop souběhu, diagnóza „špatně dělí práci“ a tři věty pointy) a všechny se vrátily.

**Zamítnuto – smazat odrážky *Deleguj kvůli kontextu, ne kvůli úspoře* a *Co už víš, předej***, které se překrývají s popisem nástroje `Agent` v systémovém promptu Claude Code (asi 400 znaků): ten se mění s verzemi a nedá se na něj odkázat, na první odrážku odkazuje `/evaluate` a druhá je konkrétnější (kontrakt, konvence z `CLAUDE.md`).

### `/slim skills/preflight.md`: rozsah větve do `skills/scope.md`, pravidla pro autora skillu do `skills.md`

**Rozhodnuto 20. 12. 2026, rozhodl uživatel** (varianta C ze tří). `skills/preflight.md` čte v přípravě skoro každý skill, zhruba pětina session. Výsledek 7 903 → 4 006 znaků (−49 %):

- **Bod 5 (rozsah změn na větvi) se beze změny přesunul do nového `skills/scope.md`.** Potřebují ho jen `/review`, `/attack` a `/consistency` (a `/architect` pro určení hlavní větve), ostatní skilly si psaly „bod 5 odpadá“, ale četly ho celý. Nadpis bodu 5 v `preflight.md` zůstal s odkazem, takže věty „bod 5 odpadá“ ve skillech dál platí; čtyři skilly, které ho používají, si `scope.md` načítají samy.
- **Pravidla pro autora skillu** – co smí stát ve Fázi 0, zákaz opisovat oběma směry, kritérium a předpoklady skillu, který nad projektem neběží, a povinnost říct, co udělá se zápisem do repozitáře mimo projekt – šla do `skills/skills.md`, *Povinné sekce a jejich pořadí*. Platí, když se skill píše, ne když běží. Dvě znění („jen odchylky“ v `skills.md`, „jen to, co má vlastního“ v `preflight.md`) se sjednotila na druhé, s odchylkami jako jeho částí.
- **Redukce na jádro:** vypadla rozvedená zdůvodnění („opsaný seznam by zestárnul“, „neimportuje se paušálně…“) a výklad mechanismu; podmínky, zákazy a spouštěče zůstaly. Ověřovací čtenář našel čtyři posuny u pravidel o Fázi 0 a druhý čtenář jeden zbylý; všechny se vrátily do `skills.md`.

**Zamítnuto:** varianta A, jen škrt zdůvodnění (7 139 znaků, −10 %), a varianta B, redukce bez přesunu bodu 5 (5 776, −27 %) – bod 5 je jediná velká sekce, kterou většina čtenářů výslovně nepotřebuje.

### `/slim skills/end/break.md`: redukce na jádro bez dělení

**Rozhodnuto 20. 12. 2026, rozhodl uživatel** (varianta B ze dvou). `skills/end/break.md` čte jen `/end` ve *Fázi 3*, když najde rozdělanou práci – zhruba 12 % session –, a v té situaci platí celý, takže dělení podle čtenáře nepřichází v úvahu. Výsledek 11 870 → 8 169 znaků:

- **Duplicity s rodičem `skills/end/SKILL.md`**, který se načítá vždy s ním: co je rozdělaná práce, že se zbytek fronty při přerušení nedoklepává, a že se zápis commitne hned před frontou rozhodnutí. Pryč i úvodní shrnutí, které opakovalo obsah souboru.
- **Sekce *Časté chyby*** – všech pět položek je selhání, kterému brání pravidlo, které v textu zůstává (inventura před zápisem, nadpis bloku, celá položka, co předchází, kontrakt). Ověřovací čtenář ke každé to pravidlo dohledal. Historie selhání zůstává v gitu.
- **Sloupec „Proč to nová session potřebuje“** v tabulce podkladů a výklad mechanismu (co dělá klíč `interrupted` – drží `skills/skills.md`, *Běhový stav* –, proč je pořadí bloku pevné). Zdůvodnění zůstalo jen u dvou řádků, kde není samozřejmé.
- Ověřovací čtenář našel čtyři posuny (vypadlé „než začne“, uzávěra „co nejde provést jako první krok, tam nepatří“, podmínka „nese-li přerušený skill frontu tam“, vymezení, které doporučení se zapisuje); všechny se vrátily v původním znění.

**Zamítnuto:** varianta A, jen duplicity s rodičem (11 128 znaků, −6 %).

### `/slim standards/evidence.md`: tvrzení z webu do `standards/claims.md`

**Rozhodnuto 20. 12. 2026, rozhodl uživatel** (varianta C ze tří). `standards/evidence.md` se čte asi v 10 % session a nesl dvě činnosti s různými spouštěči: zjišťování z dat a ladění (sedm sekcí) a zápis tvrzení z webu (jedna sekce). Každá četla i polovinu té druhé. Výsledek: data a ladění čtou 6 606 znaků místo 10 108, tvrzení z webu 2 493 v novém `standards/claims.md`; paušál vzrostl o 199 znaků (rozdělený spouštěč v `standards/rules.md`, *Zjišťuj podle pravidel pro práci s daty*, a řádek v `CLAUDE.md`).

- **Jméno `claims.md`, ne `sources.md`:** pod jménem `sources.md` leží v `~/Context/` evidence zdrojů každé domény – dvě věci pod jedním jménem by grep míchal.
- **Spouštěč `claims.md` pokrývá zápis i předání v odpovědi** – soubor nese i pravidlo, že neověřené tvrzení smí do odpovědi jen označené jako hlášení agenta.
- **Stupně *změřeno / doloženo / úsudek* stojí v obou souborech**, každý ve znění pro svou situaci: ty dva soubory se nenačítají spolu a stupně platí pro závěr z dat stejně jako pro tvrzení z webu; `evidence.md` říká, v čem se webová verze liší.
- **Redukce na jádro:** vysvětlující věty bez pokynu a rozvedené příklady u sčítání metrik. Ověřovací čtenář našel pět posunů (vypadlé obecné pravidlo „drží se jen pohled s věcným důvodem“, rozjeté a rozšířené spouštěče, pravidlo o odpovědi mimo spouštěč, stupně mimo práci s daty, odkazy v `~/Context/todo.md`); všechny se opravily a druhé ověření je potvrdilo.

**Zamítnuto:** jen škrt vysvětlujících vět (9 595 znaků) a redukce bez rozdělení (8 463 znaků pro oba čtenáře).

### Společná mez paušálu je pevných 45 000 znaků

**Rozhodnuto 20. 12. 2026, rozhodl uživatel.** Reviduje větu o společné mezi v *Meze velikosti podle úrovní načítání a vlastní mez každého souboru*: součet uživatelského `CLAUDE.md` s importy (`ALWAYS_LOADED_LIMIT` v `tests/test_size.py`) má pevnou mez 45 000 místo 47 500 ze vzorce a **`/slim` ji nesnižuje**. Je schválně těsnější než dosavadní meze: houkne dřív, a když bude přírůstek oprávněný, zvedne se rozhodnutím uživatele. Západka – přepočet meze z nové velikosti, jen dolů – platí jen pro vlastní meze jednotlivých souborů v `tests/size.json`. Společná mez je rozpočet paušálu jako celku; kdyby klesala s každým úklidem, nedalo by se místo uvolněné v jednom souboru použít pro pravidlo v jiném.

Závěr `/slim` hlásil součet proti mezi Claude Code (150 000), kterou `measure.py tree` bere jako výchozí, a tak paušál vypadal daleko pod limitem. Šablona teď uvádí jen paušál proti pevné mezi z testu. **Mez Claude Code se v závěru neuvádí ani obecně netestuje:** platí pro součet všeho, co se v konkrétním projektu načte hned při startu, takže je v každém projektu jiná podle toho, co jeho `CLAUDE.md` importuje, a jejím překročením Claude Code sám ohlásí na začátku session.

### `loading.md`: nový podmíněný soubor nejde do doménové mapy

**Rozhodnuto 20. 12. 2026, rozhodl uživatel** během `/slim ~/Context/CLAUDE.md`. `standards/loading.md`, *Nový podmíněný soubor*, bod 4, žádal ke každému novému podmíněnému souboru odstavec „v `README.md` nebo v doménové mapě“ – mapa v `~/Context/CLAUDE.md` tím nesla výčet souborů každé domény, který je zároveň v bloku `## Kdy si co načíst` jejího hlavního souboru, a za tři týdny ji nafoukla na 14 619 znaků. Mapa teď jmenuje jen domény a jejich hranice; soubory drží blok (bod 1). Rozbor v `~/Context/decisions.md`, *`CLAUDE.md` zredukovaný na jádro, mapa domén nese jen obor a hranice*.

### Ručně pouštěné nástroje v `tools/`, logika git hooku u něj v `githooks/`

**Rozhodnuto 20. 12. 2026.** V `hooks/` ležely vedle hooků Claude Code, které pouští harness podle registrace v `settings.json`, dva skripty, které s nimi nesouvisí: `managed.py` (výtah zákazů do managed settings, pouští ho člověk) a `clients.py` (logika git hooku `pre-push`, pouští ho git). Kdo hledal, co běží automaticky nad každým voláním nástroje, musel u každého souboru zjišťovat, jestli je zaregistrovaný.

- **`hooks/` drží jen hooky Claude Code** a soubory, které hook spouští ze svého adresáře (`envkeys.py` pro `secret-guard.py`).
- **Ručně pouštěné nástroje jsou v `tools/`** – `managed.py` a funkce `lock`/`unlock` (`lock.zsh`, dřív `shell/`; načítá ji `~/.zshrc`). Kořen `~/.claude` je tříděný podle druhu součásti, jak ho dělí Claude Code (`skills/`, `hooks/`, `agents/`, `githooks/`, `statusline/`), a `tools/` do té řady zapadá; třídění podle tématu platí uvnitř projektu, ne na téhle úrovni. **Zamítnuto – `permissions/managed.py`** (složka podle tématu pro jeden soubor, zatímco `lock.zsh` by zůstal v `shell/`) **a kořen vedle `settings.json`** (kořen dnes žádný skript nemá).
- **`clients.py` je v `githooks/` vedle `pre-push`**, který ho volá. Git v té složce pouští jen soubory pojmenované podle událostí, takže ho omylem nespustí; `shellcheck` v kontraktu proto bere jen `githooks/*-*` (`tests/README.md`).


### Test mezí po nezávislé zkoušce: paušál ze stromu načítání, západka proti commitu

**Rozhodnuto 20. 12. 2026, rozhodl uživatel.** Testy mezí velikosti napsal týž agent jako kód, a tak je zkoušel agent bez kontextu v kopii obou repozitářů (`~/Context/Coding/quality.md`, *Vynucovací vrstva se testuje jako kód, obousměrně*). Na dnešních souborech se žádná z třinácti slabin neprojevila, všechny čekaly na první zápis v jiném než kanonickém tvaru. Revize k *Meze velikosti podle úrovní načítání a vlastní mez každého souboru*:

- **Paušál test bere z `measure.py walk()`**, ne z vlastního parseru řádků `- @~/.claude/…`: vnořené importy, import kdekoli v textu, relativní cesta, `rules/` bez `paths` i `CLAUDE.local.md` se počítají a ukázka importu v bloku kódu ne. Test si podvrhne domov se symlinkem na checkout (i `HOME`, protože `expanduser` čte proměnnou), takže strom sedí i v CI. Natvrdo importované soubory v projektech hledá `measure.py limits` stejným stromem.
- **Západka bere i mez z posledního commitu** (`git show HEAD:size.json`) a klíč bez ohledu na velikost písmen – smazaný klíč ji jinak obešel, a vlastní hláška testu k tomu vedla. Mez musí být celé číslo (`Infinity` by prošla).
- **Kontrola parseru na živé konfiguraci zrušená** – vypnutý autocommit by test shodil, ač se dohoda neporušila.
- **`measure.py limits` skončí chybou**, nenajde-li odrážku *Všechny repozitáře*, místo aby tiše nekontroloval nic; čtení z transcriptu bere jen argumenty čtecích příkazů a relativní cestu počítá od `cd` a `cwd` session. Opravené měření našlo dva soubory nad 5 % session bez meze a dostaly ji.
- **Znaky se čtou s `newline=""`** (konec řádku CRLF jsou dva) a domov přes `resolve()` (symlink).

**Kontrola pokrytí běží jen v `/slim`.** Nový často čtený nebo natvrdo importovaný soubor dostane mez až při příštím `/slim` – ten jede z fronty pravidelně. **Zamítnuto:** týdenní hook při startu session (nová vrstva s vlastním testem kvůli malé mezeře) a běh v každém `/end` (12 sekund navíc v každém úklidu). **Zamítnuto i porovnání meze s rodičovským commitem v CI:** zablokovalo by i vědomé zvýšení přes `--raise`.

### Konfigurační vrstva se v CI klonuje do `~/.claude`, bez proměnné

**Rozhodnuto 20. 12. 2026, rozhodl uživatel.** Testy projektů pouštěly sdílené skripty (`caller.py`, `gitleaksignore.py`, `skills/links.py`) z cesty v proměnné `CLAUDE_CONFIG`, kterou sdílený workflow nastavil na klon připnutého commitu v `$RUNNER_TEMP`. Pravidlo `dangerous-subprocess-use-tainted-env-args` ze sady `p/owasp-top-ten` to hlásí jako spuštění programu podle vstupu zvenku a CI dvou projektů padalo.

**Rozhodnutí:** workflow klonuje konfigurační vrstvu do `~/.claude` na runneru a testy projektů čtou `~/.claude` natvrdo, lokálně i v CI. Proměnná zmizela, takže není co podvrhnout ani co hlásit; test, že chybějící skript v CI test shodí, podvrhuje `HOME`. Že se `CLAUDE_CONFIG` do workflow nevrátí, hlídá `tests/test_ci.py`.

**Zamítnuto – výjimka `# nosemgrep` u každého volání:** řeší následek na každém místě zvlášť, opisuje se do každého projektu a šablony a každé nové volání potřebuje další. **Zamítnuto – načítat skripty importem místo spuštění:** kód by dál běžel z cesty dané proměnnou, jen by to analyzátor neviděl, a test by neměřil skript tou cestou, kterou ho volá CI. **Zamítnuto – vypnout pravidlo ve sdíleném workflow:** přestalo by hlídat i aplikační kód projektů.

### Obsahový projekt pouští CI jednou denně, ne po každém pushi

**Rozhodnuto 20. 12. 2026, rozhodl uživatel.** Účet na GitHub Free má na soukromé repozitáře společný měsíční limit minut Actions a každý job se účtuje nejméně minutou. S autocommitem je běh skoro za každý commit: v prosinci dva obsahové repozitáře tvořily 77 % spotřeby a v říjnu jeden vývojový projekt vyčerpal limit sám, takže se na zbytek měsíce zablokovaly běhy všech soukromých repozitářů.

**Rozhodnutí:** obsahový projekt (testy ve skrytém `.tests/`, `~/Context/Coding/quality.md`) volá sdílený workflow podle denního plánu a ručně, ne po pushi. `caller.py` to obsahovému projektu dovolí jen s cronem, který platí každý den, a s `workflow_dispatch`; vývojovému projektu denní běh odmítne. Obsahový projekt se nenasazuje a jeho testy běží lokálně po každé odpovědi, takže CI je v něm hlavně nezávislá vrstva pro změny mimo session (úprava v Obsidianu) a pro gitleaks a semgrep – den zpoždění jí nevadí.

**Vývojové projekty zůstávají u běhu po každém pushi, vědomě (rozhodl uživatel 21. 12. 2026).** Výsledek CI je u nich hned po pushi a běžný měsíc se do limitu vejde s rezervou. Riziko zůstává v měsíci intenzivní práce na jednom projektu; pojistkou je mail GitHubu při 90 % limitu. Workflow byl v eventoidu (od vyčerpání limitu 21. 10.) a v projektu jantichy ručně vypnutý, takže tam CI nehlídalo nic; 21. 12. je znovu zapnutý a připnutý na aktuální sdílený workflow. **Zamítnuto – pushovat v dávkách:** jediná páka, která běhy opravdu sníží, ale oddálí zálohu na GitHubu i výsledek CI ve všech projektech. **Zamítnuto – rušit starší běh při novém pushi:** zrušený job se účtuje nejméně minutou a běhy jsou krátké, takže ušetří málo.

**Zamítnuto – CI v obsahových projektech vypnout:** zmizela by jediná kontrola, která běží bez ohledu na to, kdo a odkud commitoval. **Zamítnuto – nechat CI jen ve vývojových projektech:** spotřebu určuje počet pushů, ne počet projektů, a limit vyčerpal i jeden vývojový projekt sám.

### Gitleaks běží i před pushem

**Rozhodnuto 21. 12. 2026, rozhodl uživatel.** Gitleaks běžel jen v CI, tedy nad tím, co už leží na GitHubu – tajemství z pushe se pak musí vyměnit, smazání nepomůže. S denním během CI v obsahových projektech by tam navíc leželo až den, než se na něj přijde.

**Rozhodnutí:** globální `githooks/pre-push` pouští `githooks/leaks.py`, který projde gitleaks commity, jež push posílá (u nové větve vše, co cílový remote nemá – podle `git ls-remote`, ne podle lokálních sledovaných větví, které po `git remote set-url` lžou), s výjimkami z `.gitleaksignore` a `.gitleaks.toml` pushovaného commitu – necommitnutá výjimka by push pustila a v historii po ní nezůstala stopa; pracovní strom hook nepotřebuje, funguje i z holého repozitáře. Bez gitleaks push zastaví s návodem na instalaci – tichý přeskok kontroly tajemství by se od prošlé nepoznal. Ze stejného důvodu skládá rozsah hook sám ze sha a ověří, že gitleaks prošel tolik commitů, kolik rozsah má: selže-li git uvnitř gitleaks, gitleaks skončí kódem 0. CI gitleaks pouští dál jako nezávislou vrstvu nad celou historií. Skript se nejmenuje `secrets.py`, protože takové jméno zakazuje deny seznam pro soubory s tajemstvím.

**Zamítnuto – nechat jen CI:** chytí tajemství až po úniku. **Zamítnuto – gitleaks před commitem:** zastavil by i lokální rozdělanou práci, která nikam neodchází; push je chvíle, kdy data opouštějí stroj.

**Merge commit, rozhodl uživatel 21. 12. 2026.** Gitleaks čte `git log -p` a merge v něm diff nemá, takže tajemství přidané při řešení konfliktu prošlo; kombinovaný diff (`--cc`) gitleaks nepřečte. Hook proto z každého merge commitu v rozsahu bere jen řádky, které merge přidal sám vůči všem rodičům (`git diff-tree --cc`), a pouští je přes `gitleaks stdin` – otiskem se tam nález vyjmout nedá. CI zůstává bez kontroly merge (`standards/bypass.md`), totéž se v něm dá pustit později. **Zamítnuto – `--log-opts "-m --first-parent"`:** merge porovná s první rodičovskou větví celý, takže tajemství vyjmuté otiskem ve větvi by pod merge commitem vyskočilo znovu a v CI by naráz zčervenaly staré merge ve všech projektech s výjimkami.

**Kontrola otisků, rozhodl uživatel 21. 12. 2026.** `.github/gitleaksignore.py` bere za živou historii commity dosažitelné z HEAD, větví, sledovaných větví a značek – tolik dostane i klon v CI, kde pull request stojí na odpojeném HEAD; samotné větve by tam daly falešný poplach. Reflog a stash se nepočítají: CI je nemá. Otisk bez commitu se ověřuje proti téže historii, protože ho gitleaks v režimu git uplatní na všechny commity. **Zamítnuto – pustit gitleaks a hlásit otisky, které nic nepotlačily:** chytil by i překlep v pravidle, ale kontrola běží v každé průběžné kontrole projektů a gitleaks nad celou historií je na to pomalý a není všude nainstalovaný.

**Zápis přes `gh api`, rozhodl uživatel 21. 12. 2026.** `Bash(gh api:*)` je povolené bez ptaní a zápis přes API dá soubor rovnou do repozitáře na GitHubu, mimo hook před pushem. `hooks/git-guard.py` proto každé volání `gh api`, které zapisuje (metoda jiná než GET či HEAD, bez výslovné metody pole nebo tělo, i u `graphql`), předloží ke schválení rozhodnutím `ask` – legitimní zápis projde kliknutím, čtení se neptá. Obsah `$(…)` a zpětných apostrofů se prohledává i uvnitř uvozovek; stejně zapsaný příklad v heredocu se tím zeptá taky, u dialogu je to levnější omyl než propuštěný zápis. **Zamítnuto – přijmout v `standards/bypass.md`:** tajemství by našlo až CI na remote, kde se už musí rotovat.

**Nedostupný cílový remote, rozhodl uživatel 21. 12. 2026.** Selže-li `git ls-remote`, kontroluje se dál celá historie nové větve – nic neproklouzne –, ale hláška u nálezu tajemství i jména klienta řekne, že se stav remote zjistit nepodařilo; jinak by staré tajemství, které remote už má, zastavilo push bez vysvětlení. Odpověď remote si `leaks.py` a `clients.py` předají přes adresář, který `pre-push` pro každý push založí sám (`PUSH_REMOTE_CACHE`, hodnotu z prostředí přepíše), takže push otevře jedno spojení místo dvou. **Zamítnuto – zastavit push při selhání dotazu:** zastavil by i čistý push, který jde zkontrolovat celý.

### Sada pravidel semgrepu je připnutá na commit

**Rozhodnuto 21. 12. 2026, na pokyn uživatele.** Sdílený workflow připínal verzi semgrepu, ale sadu `p/owasp-top-ten` stahoval z registru pokaždé aktuální. Když do ní přibylo pravidlo, CI projektů zčervenalo bez jediné změny v nich – stejná vada, kvůli které workflow odmítá volání přes pohyblivý ref.

**Rozhodnutí:** `.github/semgrep.lock` drží commit veřejného repozitáře `semgrep/semgrep-rules`, ze kterého registr pravidla bere, a seznam souborů s pravidly sady; pravidlo, které v takovém souboru leží navíc, vylučuje. CI si repozitář v tom commitu stáhne a každý soubor rozloží do adresáře pojmenovaného podle jména souboru malými písmeny, ze kterého semgrep pustí: semgrep skládá ID pravidla z cesty k souboru, registr k ní přidává jméno souboru, a jen takhle hlásí ID přesně jako registr. Na tom stojí výjimky `# nosemgrep: <id>` v projektech – první verze pouštěla semgrep z kořene klonu, ID byla kratší a výjimka v jednom projektu přestala platit; hlídá to teď test se skutečným semgrepem. Sada se posouvá vědomě: `.github/semgrep.py update` ověří, že pravidla v klonu se obsahem shodují s registrem, a zámek přepíše; commit ukáže, co přibylo. Projekty dostanou novou sadu, až posunou SHA sdíleného workflow – varování o zastarání na zámek upozorňuje taky.

**Zamítnuto – uložit staženou sadu do repozitáře:** Semgrep Rules License v1.0 pravidla šířit nedovoluje a `~/.claude` je veřejný. **Zamítnuto – nechat registr a posouvat jen verzi semgrepu:** verze sadu neurčuje.

### `caller.py` čte workflow přísným vlastním parserem

**Rozhodnuto 21. 12. 2026, rozhodl uživatel.** Kontrola volajícího workflow (`.github/caller.py`) četla YAML regulárními výrazy nad řádky textu. Nezávislá zkouška (`research/bypass/ci.md`) ukázala, že tak propouští, co zastavit má – filtr spouštěčů za prázdným řádkem, v uvozovkách nebo přes alias, `push:` zanořené pod `inputs`, volání `contract.yml` uvnitř `run: |`, právo k zápisu v uvozovkách, s komentářem nebo ve flow stylu, `if:` při odsazení po čtyřech mezerách –, a naopak odmítá platné soubory: komentář na konci řádku, prázdný řádek v `on:`, BOM.

**Rozhodnutí:** vlastní parser bez závislostí, který zná jen blokové YAML – mapy, seznamy, skaláry v uvozovkách i bez nich, víceřádkové hodnoty `|` a `>`, komentáře včetně komentáře na konci řádku, prázdné řádky, CRLF a BOM – a přečte soubor do struktury; kontroly běží nad ní (volání je hodnota `uses` jobu, spouštěče jsou klíče přímo pod `on`, `if`, `continue-on-error` a `permissions` se čtou na workflow i na jobu). Co nezná – flow styl, kotvy a aliasy, klíče v uvozovkách, tagy, víc dokumentů, klíč uvedený dvakrát –, je nález „zápis, který kontrola nezná“ s číslem řádku. Odhadovat ho by znamenalo nechat v kontrole cestu, jak ji obejít; volající workflow je krátký a jeho autor ho přepíše do blokového zápisu za minutu. Klíč `on` je řetězec, jak ho čte GitHub.

**Zamítnuto – PyYAML:** byl by závislostí testů všech projektů, lokální průběžné kontroly i CI, které dnes vystačí se standardní knihovnou, a klíč `on` čte podle YAML 1.1 jako `True`, takže by kontrola stejně potřebovala vlastní výklad. **Zamítnuto – opravit regulární výrazy:** každý z nálezů je jiný zápis téže struktury a další by přišel s dalším zápisem.

### Registr obcházení kontrol má vyšší mez, nedělí se podle vrstvy

Po zapracování nezávislé zkoušky CI měl `standards/bypass.md` kolem 27 400 znaků při mezi 27 500 (`tests/size.json`) a dávky gitleaks a semgrep do něj přidávají další řádky – každá oprava vynucovací vrstvy má mít v registru svůj řádek ve stejném commitu.

**Rozhodnutí:** mez registru zvednutá vědomě na 35 000 znaků, s rezervou na řádky ze zkoušky gitleaks a semgrepu. Registr se nenačítá do žádné session, čte se jen při rozhodování o některé kontrole, takže jeho velikost nestojí kontext paušálně.

**Zamítnuto – rozdělit registr na soubor za vrstvu** (`standards/bypass/<vrstva>.md` s rozcestníkem): sedělo by na to, jak se registr čte, ale znamenalo by přestavbu odkazů a testu, který hlídá řádek u každé vrstvy, a uživatel dal přednost menšímu zásahu. Přijde-li mez znovu na řadu, je tohle varianta, která růst zastaví.

### CI běží na Linuxu, Swift jen lokálně

**Rozhodnuto 21. 12. 2026, rozhodl uživatel.** CI tohohle repozitáře běželo na macOS runneru jen kvůli klíči `typecheck`: `swiftc` nad `skills/invoicing/calendar.swift`, který importuje EventKit, a ten je jen na macOS. Na macOS runner se občas čekalo tak dlouho, že GitHub úlohu po 15 minutách zrušil, aniž by pustila jediný krok – a každé zrušení poslalo e-mail o selhání, za kterým žádná vada v kódu nebyla.

**Rozhodnutí:** `verify.yml` běží na výchozím Linuxu a `typecheck` vynechává novým vstupem `skip` sdíleného `contract.yml`. Nástroje doinstaluje bez Homebrew: `ruff` a `shellcheck-py` přes pip, gitleaks pro `tests/test_leaks.py` jako připnutou binárku s ověřeným otiskem na pevné místo, které čte hook (`/usr/local/bin`). Vstup `skip` je obecný, aby ho mohl použít i projekt s nástrojem, který na Linuxu není: výchozí hodnota je prázdná, takže projekty připnuté dřív se chovají beze změny; runner každý vynechaný krok ohlásí varováním a neznámé jméno ho shodí dřív, než se cokoli spustí; `caller.py` přijme jen vyjmenovaná jména kroků z výčtu v `run-contract.sh`, ne výraz `${{ }}`. Vynechání samo nálezem není – je to vědomé oslabení zapsané v souboru.

**`skip` smí vynechat kterýkoli krok, ne jen platformní** (rozhodl uživatel týž den). Zavrženo omezit ho na kroky závislé na platformě: seznam by byla výjimka bez kritéria, která roste s každým nástrojem, a `skip: test` omylem nevznikne – `caller.py` hlídá omyl, ne úmysl.

**Čím se nehlídaný Swift nahrazuje:** lokální průběžnou kontrolou na Macu, která `typecheck` pouští dál. Úpravu Swiftu mimo session (cizí PR) chytí až ona; řádek v `standards/bypass.md`, *CI*.

**Zamítnuto – nechat macOS a zrušení zapsat jako známý jev:** e-maily o selhání bez vady v kódu by chodily dál a učily by je přehlížet, i když jednou selhání skutečné bude.

### PR od Dependabotu slučuje sdílená úloha za CI

**Rozhodnuto 21. 12. 2026, rozhodl uživatel; podoba úlohy podle implementace téhož dne.** Dependabot otevíral pull requesty v několika repozitářích a nikdo je nesledoval – visely měsíce, i ty, které nic neměnily. Soukromé repozitáře na GitHub Free nemají nativní auto-merge ani povinnou kontrolu (ochrana větve i rulesety vrací 403), takže „sloučit po zeleném CI“ musí zajistit něco jiného než nastavení GitHubu.

**Rozhodnutí:** patch a minor verze sloučí sdílený volaný workflow `.github/workflows/automerge.yml`. Projekt ho volá připnutý na SHA z úlohy s `needs: contract` a se zápisovým oprávněním (`contents`, `pull-requests`) jen pro tuhle úlohu – zelené CI je tak podmínkou strukturálně, ne nastavením. Úloha vezme metadata z `dependabot/fetch-metadata` (ta zároveň ověří, že PR i commity jsou od Dependabotu) a sloučí přes `gh pr merge --match-head-commit` na hlavu, kterou CI otestovalo. Tvar volání hlídá `caller.py`; co úlohu obejde, drží `standards/bypass.md`.

- **Major verze se samy neslučují**, vypíše je `/next` na začátku session projektu a zpracují se tam – chtějí projít změny a často upravit kód (rozhodl uživatel).
- **Minor verze pod 1.0 se bere jako major** – podle semver je v řadě 0.x každá minor zlomová. Patch pod 1.0 se slučuje.
- **Slučuje se merge commitem**, ne squashem – jako všechny větve tady (*Historie main drží jeden řádek na větev přes `git log --first-parent`*), s názvem PR jako předmětem merge commitu, aby byl ve výpisu `--first-parent` vidět.
- **Podmínka na událost a autora PR stojí ve volaném workflow, ne ve volání.** `caller.py` zakazuje `if` na volajících jobech, protože podmíněný job se tiše přeskočí; výjimka pro slučovací job by tu zásadu rozmělnila a projekt by podmínku mohl zapsat špatně. Volající job je proto bez `if` a podmínku nese sdílený kód.
- **Projekt bez CI nesloučí nic samo** – `/next` v něm vypíše všechny PR od Dependabotu, i nižší verze; zavést CI je úkol session toho projektu (rozhodl uživatel). `/next` přitom nerozlišuje projekt s CI a bez něj, ale s voláním `automerge.yml` a bez něj – projekt s CI a bez slučovací úlohy by jinak nižší verze schoval a ty by visely jako dřív. Nižší verze otevřená déle než den se vypíše jako uvízlá (automat ji nesloučil – padlo CI, konflikt, posunutá hlava). Rozhodl uživatel 21. 12.; zavrženo rozhodovat podle `contract.yml` a nižší verze v projektu s CI nevypisovat nikdy – uvízlý PR i projekt bez slučovací úlohy by zůstaly bez povšimnutí.
- **Na `@dependabot rebase` se nespoléhá** – v ručním vyřízení na něj Dependabot nereagoval; konflikt řeší člověk, `/next` uvízlý PR nabídne. **Konflikt po sloučení sousedního PR ale Dependabot přeskládá sám**: 21. 12. se tak sám sloučil PR, který se srazil se sousední aktualizací v `scripts/requirements.txt`, bez zásahu.
- **Konflikt a posunutá hlava PR nechají úlohu zelenou s `::notice::`** – při víc PR naráz sloučení prvního zkonfliktuje další (`Pull Request has merge conflicts`, `Head branch was modified`) a červená posílala mail o selhání bez vady v kódu: 21. 12. tři za pár minut. Dependabot PR přeskládá a sloučí ho další běh; uvízne-li, vypíše ho `/next` po dni. Rozpoznává se podle výstupu `gh`, každá jiná chyba zůstane červená (rozhodl uživatel). Zavrženo nechat červené – mail o selhání, které nic nechce, učí maily přehlížet.
- **CI nad PR se znovu nespouští zavřením a otevřením** – Dependabot zavření bere jako „tuhle verzi ignoruj“ a hned to potvrdí komentářem. 21. 12. se tak poprvé spustila slučovací úloha nad PR otevřenými před jejím zavedením; sloučily se, ale jako běžný postup to není. Pro opakování jen `gh run rerun` nad během ze správné verze workflow.
- **Štítek `závislosti` se z `dependabot.yml` odebírá** – nikdo ho nečte, PR se poznají podle autora, a Dependabot si výchozí štítek založí sám (rozhodl uživatel).

**Zamítnuto – nativní auto-merge s GitHub Pro:** placený tarif kvůli tomu, co jde i bez něj. **Zamítnuto – šablona slučovací úlohy v `skills/project/checks.md` kopírovaná do projektů:** kopie se rozejdou, kvůli čemuž vzniklo sdílené `contract.yml`. **Zamítnuto – úloha uvnitř `contract.yml`:** zápisové oprávnění by dostal i kód z PR, který tam běží. **Zamítnuto – vše jen přes `/next`:** PR v projektu, na kterém se zrovna nepracuje, by čekal. **Zamítnuto – štítek zakládat:** nastavení mimo repozitář bez čtenáře.

**Cena:** sloučení pushne `GITHUB_TOKEN`, a push tímhle tokenem nespustí další workflow – nad `main` po sloučení neběží CI ani nasazení z GitHub Actions (integrace hostingu ano). U projektů, které se nasazují z `main` přes Actions, to zbývá ověřit.
