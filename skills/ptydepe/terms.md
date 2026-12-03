# Termíny a rozhodnutí o nich

Rozvaha ke každému termínu, na kterém jsme se dohodli: co znamená, co jím naopak není, který termín nahradil a proč ten starý padl. Spravuje ho skill `/ptydepe`.

**Tenhle soubor se neimportuje nikam a do kontextu session nepatří.** Za běhu stačí tabulka náhrad v `~/.claude/standards/ptydepe.md`; sem se sahá tehdy, když se rozhoduje o termínu samotném – při revizi, při návrhu nové náhrady nebo když je potřeba vrátit rozhodnutí zpátky. Rozdělené je to proto, že `ptydepe.md` jde do každé session a rostl by s každým dalším termínem, kdežto důvody potřebuje jen ten, kdo rozhoduje.

Je to data k pravidlům *Nezaváděj neustálené termíny* a *Jeden termín pro jednu věc* v `~/.claude/standards/rules.md`; ta pravidla zůstávají tam. Doménové glosáře jednotlivých projektů (`docs/glossary.md`, viz `~/.claude/standards/structure.md`) tím nejsou dotčené – tady je jen to, co platí **napříč** projekty.

## Jak se to zapisuje

- **Každý termín tu má heslo s celou úvahou**, včetně zamítnutých variant. Bez nich se za rok projde touž slepou uličkou znovu.
- **Starý termín zůstává zapsaný tady, a jenom tady.** Ve všech ostatních souborech se nahradil beze stopy; tady u nástupce stojí věta „nahrazuje …“ i s důvodem, aby se dalo rozhodnutí dohledat nebo vrátit.
- **„Beze stopy“ platí na termín v jeho významu, ne na řetězec** – a jsou čtyři druhy míst, kde starý tvar vědomě zůstává. Heslo u sebe vždycky řekne které a proč; bez toho vypadá zbylý výskyt jako [pozůstatek](#pozůstatek).
  - **Identifikátor v kódu a název souboru** – píšou se anglicky (`~/.claude/standards/rules.md`), takže se nepřekládají: `preflight.md` u [přípravy](#příprava), `frontmatter()` u [hlavičky](#hlavička).
  - **Jméno cizí kategorie nebo vady v anglickém výčtu** – `spike` v tabulce `/specify` u [ověřovacího pokusu](#ověřovací-pokus), *lockfile drift* u [rozejití](#rozejití).
  - **Jméno zrušené nebo přejmenované věci** – *Skeptik* jako zaniklé hledisko `/oponent` u [ověřovatele](#ověřovatel).
  - **Datovaný doklad a cizí text** – archiv, ohlasy, plány, vendor kód. Nesahá se na ně z jiného důvodu: přepsat je znamená falšovat záznam (`SKILL.md`, *Fáze 4*).
- **Ponechané termíny sem patří taky** – rozhodnutí, že se termín **nemění**, je rozhodnutí o termínu jako každé jiné a hledá se na témž místě. Zapisuje se do sekce *Ponechané termíny* na konci; do tabulky v `ptydepe.md` nejde, protože ta říká, co se čím nahrazuje.
- **Běh smí skončit i preventivním zápisem.** Termín se **v běžném českém textu** nevyskytuje – protože je protějšek zavedený dávno, nebo protože to slovo zatím nikdo nepoužil –, ale zapíše se, aby se nezačalo zavádět. **Zapisuje se stejně jako náhrada**, tedy řádek v `ptydepe.md` i heslo tady; ponechání to není, protože rozhodnutí zní „nepoužívej“. Heslo pak místo přepsaných vazeb doloží, **odkud se to slovo hrozí vzít** – u [hlavičky](#hlavička) je to zavedený protějšek v týchž souborech.
- **Přibude-li heslo, přibude i řádek v `~/.claude/standards/ptydepe.md`.** Tabulka bez hesla je rozhodnutí bez důvodu, heslo bez řádku je rozhodnutí, o kterém se za běhu neví.

## Obsah

**[Termíny](#termíny)** – [blokující kontrola](#blokující-kontrola) · [cesta k datům](#cesta-k-datům) · [specialista, panel specialistů](#specialista-panel-specialistů) · [rozcestník](#rozcestník) · [řízený rozhovor](#řízený-rozhovor) · [rozeslání práce agentům](#rozeslání-práce-agentům) · [tabulka delegací](#tabulka-delegací) · [rozejití](#rozejití) · [seznam, který musí přesně sedět](#seznam-který-musí-přesně-sedět) · [README skillu](#readme-skillu) · [průzkumník](#průzkumník) · [příprava](#příprava) · [průběžná kontrola](#průběžná-kontrola) · [závěrečný verdikt](#závěrečný-verdikt) · [cílený zásah](#cílený-zásah) · [čtenář bez kontextu](#čtenář-bez-kontextu) · [hlavní průběh](#hlavní-průběh) · [hledisko](#hledisko) · [nevypořádané téma](#nevypořádané-téma) · [odpověď](#odpověď) · [ověřovatel](#ověřovatel) · [ověřovací pokus](#ověřovací-pokus) · [konvence projektu](#konvence-projektu) · [srovnávací běh](#srovnávací-běh) · [kontrola závislostí](#kontrola-závislostí) · [pozůstatek](#pozůstatek) · [vata](#vata) · [souvislý text, běžný text](#souvislý-text-běžný-text) · [hlavička](#hlavička) · [ohraničení bloku kódu](#ohraničení-bloku-kódu) · [nápověda](#nápověda) · [prompt, zpráva uživatele](#prompt-zpráva-uživatele) · [referenční datum, počátek lhůty](#referenční-datum-počátek-lhůty) · [anonymizovaný záznam](#anonymizovaný-záznam) · [hledaný řetězec](#hledaný-řetězec) · [další významy kotvy](#další-významy-kotvy) · [doménové znalosti, pravidla, metodika](#doménové-znalosti-pravidla-metodika)

**[Ponechané termíny](#ponechané-termíny)** – [heuristika, osa, vektor útoku](#2026-09-07--ponechané-termíny-z-revize-heuristika-osa-vektor-útoku) · [„stopa práce“](#2026-09-07--termín-stopa-práce-se-ponechává-i-když-má-stopa-pět-významů) · [„guard“](#2026-09-07--termín-guard-se-ponechává-a-plyne-z-toho-obecné-pravidlo) · [„mutace“](#2026-09-07--termín-mutace-se-ponechává) · [„session“](#2026-09-07--termín-session-se-ponechává) · [„soustava“](#2026-09-07--termín-soustava-se-ponechává) · [„kontrakt příkazů“](#2026-09-07--termín-kontrakt-příkazů-se-ponechává) · [„sledovací okno“](#2026-09-07--termín-sledovací-okno-se-ponechává) · [„invariant“](#2026-09-14--termín-invariant-se-ponechává) · [„kotva“](#2026-10-05--termín-kotva-se-ponechává-ve-čtyřech-zavedených-významech)

## Termíny

### blokující kontrola

**Automatická kontrola nástrojem, která práci zastaví, dokud neprojde:** `typecheck`, `lint`, `test`, audit závislostí, hledání tajemství, mutation testing. Nula tokenů, stejný výsledek dvakrát. Kde je z kontextu jasné, o co jde, zkracuje se na prosté **„kontrola“**; přívlastek se opakuje tam, kde by hrozila záměna s kontrolou, která jen hlásí.

**Není to** posouzení modelem (`/review`) ani explorativní útok (`/attack`) – to jsou podle `~/Context/Coding/quality.md`, *Tři druhy záruk*, dva **jiné** druhy záruky. Není to ani ověřovatel nálezů uvnitř `/review` a nejsou to závěrečné věty skillu, i když obojí taky něco zastavuje.

**Nahrazuje dřívější „bránu“** (2026-09-07). Anglicky *quality gate* zavedený termín je, ale česká „brána“ ne – čtenář si pod ní představí vrata a potřebuje k ní slovník. Zbylá „brána“ v souborech je proto vždycky **platební brána** a s tímhle pojmem nemá nic společného.

**Mluvíš-li o jedné konkrétní kontrole, pojmenuj ji.** „Testy padají“ je přesnější než „kontrola je červená“ – ta věta nechává čtenáře hádat, která z nich spadla.

### cesta k datům

**Jediná funkce, přes kterou aplikace sahá na databázi** – otevře transakci, nastaví v ní kontext, na kterém stojí izolace dat, a předá handle; doména připojení nedostane. Popsaná je v `~/Context/Coding/architecture.md`, *Jediná cesta k datům*.

**Nahrazuje „bránu k datům“** (2026-09-14). Ta vznikla téhož dne o pět hodin dřív při psaní standardu architektury a byla to **třetí** obsazení slova „brána“ vedle [blokující kontroly](#blokující-kontrola) a platební brány – přesně ta kolize, kterou heslo o blokující kontrole zakazuje větou, že zbylá „brána“ je vždycky platební. Rozhodnuto přejmenovat, ne přidávat druhou výjimku: slovo se třemi významy přestává rozřešovat význam samo a u čtvrtého užití by se výjimka dopisovala zase.

**Vyhrálo nad „vstupním bodem k datům“ a „datovou bránou“**, protože formulace „cesta k datům“ ve chvíli rozhodnutí už stála ve čtyřech textech – ve třech dokumentech rezervačního systému a v rozcestníku domén –, kdežto „brána“ v standardu samotném. Náhrada tedy zároveň sjednotila, co se rozcházelo. V projektu, kde se zároveň mluví o platební bráně (rezervační systém má na ni celý dokument), byla kolize dvojnásobná.

**Nezaměňuj s portem.** Port je rozhraní k **cizímu** systému za hranicí aplikace; cesta k datům vede k **vlastní** databázi.

### specialista, panel specialistů

**Úzce nabriefovaný agent, který posuzuje jedinou věc a nic jiného nehlásí** – a *panel specialistů* je skupina takových agentů puštěná paralelně. Platí to **obecně, napříč skilly**; u konkrétního se přidává přívlastek: *specialista na bezpečnost*, *specialista na data a stavy*.

**Úzkost je celý smysl toho jména.** Proto ne „expert“ – ten slibuje hloubku a autoritu, kterou subagent s promptem nemá, kdežto na panelu záleží právě to, že každý kouká jen na jedno.

**Nahrazuje dřívější „role“ a „panel rolí“** (2026-09-07). „Role“ je v konfiguraci obsazená autorizací – kdo co smí – v `~/Context/Coding/coding.md` i ve `Web/admin.md`, takže si čtenář pod „panelem rolí“ představil oprávnění uživatelů.

**Dva skilly mají vlastní jméno a nechávají si ho**, protože nese sloveso: `/oponent` má **oponenty** (kritizují) a `/attack` **útočníky** (rozbíjejí). Obecně se o obou dál mluvit jako o specialistech smí; `/review` vlastní jméno nemá a používá jen to obecné.

### rozcestník

**Tenký `CLAUDE.md` v kořeni worktree kontejneru**, který sám žádný obsah nenese – popíše layout a importem ukáže na `main/CLAUDE.md`. Vzniká proto, že kořen kontejneru není pracovní strom, ale session v něm často stojí.

**Nahrazuje dřívější „stub“** (2026-09-07). Nešlo jen o anglicismus skloňovaný po česku, ale o **anglicismus použitý mimo svůj význam**: *stub* je v oboru náhrada, která funkci **předstírá** (test stub). Tenhle soubor nic nepředstírá, jen **ukazuje jinam** – a kdo ten pojem zná, sáhl po špatné představě.

**Ne „ukazatel“** – v IT je obsazený ukazatelem do paměti, takže by vyměnil jeden zavádějící pojem za druhý.

### řízený rozhovor

**Postup, kterým skill vytáhne z uživatele zadání otázku po otázce**, místo aby se ptal na všechno naráz. Používají ho `/specify` a `/skill`.

**Nahrazuje dřívější „debrief“** (2026-09-07). Anglicismus skloňovaný po česku („rozhodnutí z debriefu“) – a navíc **použitý mimo svůj význam**: *debrief* je anglicky rozbor **po** akci, tohle je rozhovor **před** prací.

### rozeslání práce agentům

**Puštění několika agentů paralelně na jeden úkol.** Šetří kontext hlavní session, celkové tokeny spíš zvýší – proto se deleguje kvůli kontextu, ne kvůli úspoře.

**Nahrazuje dřívější „fan-out“** (2026-09-07). Anglicismus bez opory v češtině – a `~/.claude/skills/skills.md` si ho v tabulce lidské řeči **sama překládala**, takže norma dávno věděla, že mu člověk nerozumí. Ta ukázka tam zůstává jako **negativní příklad**.

### tabulka delegací

**Povinná inventura v `/skill`, *Tabulka delegací*:** u každého kroku navrženého postupu odpověď na otázku *„umí to už něco?“*. Výsledkem je tabulka `Krok | Kdo | Proč zrovna on`, která jde rovnou do sekce *Jak je to postavené uvnitř*.

**Nahrazuje dřívější „tabulku švů“** (2026-09-07). *Seam* je anglicky zavedený pojem pro místo, kudy se dá do systému vstoupit a vyměnit chování; česky „šev“ neznamená nic. A ta tabulka švy stejně nepopisuje – vypisuje, **co se komu deleguje a proč**.

### rozejití

**Tiché rozejití dvou míst, která spolu mají držet** – dokumentace proti kódu, skill proti normě, projekt proti standardu. Nikdo ho nezpůsobil jednou změnou: jedno místo se posunulo a druhé zůstalo stát. Hledá je `/consistency`, u skillů `/skill update`.

**Nahrazuje dřívější „drift“** (2026-09-07). Anglicky je *configuration drift* zavedený pojem, česky ne – a skloňoval se po česku („druhý druh driftu“). Hlavně ale bylo „rozejití“ **už zavedené v týchž souborech**: `/skill` měl v jedné větě obojí („druhý druh **driftu** vedle **rozejití** s normou“).

**Ne „odchylka“** – `/consistency` ji používá pro jednotlivý nález („nízká odchylka“). Rozejití je proces, odchylka jeho výsledek.

**Anglicky zůstávají jména konkrétních vad** uvnitř anglických výčtů: *lockfile vs manifest drift*, *browserslist drift*. **A časový „drift“ byl něco jiného** – zastaralá poznámka `TODO`; přejmenováno na *zastarání*, aby jedno jméno nekrylo dvě vady.

### seznam, který musí přesně sedět

**Výjimka zapsaná do seznamu, který test porovnává se skutečností v obou směrech.** V seznamu nesmí chybět nic, co pravidlo porušuje, ani zůstat nic, co se už opravilo – proto opravená a nevyškrtnutá položka shodí testy stejně jako nová regrese. Bez toho by výjimka tiše přežila dokončenou migraci a přestala cokoliv měřit. Používá to `EXCEPTIONS` ve třídě `PrescribedToolsAreAllowed` v `~/.claude/tests/test_skills.py` a kontrolní sada vět v `tests/test_deklinace.py`.

**Nahrazuje dřívější „ráčnu“** (2026-09-07). Anglicky *ratchet* zavedené je, ale česká „ráčna“ ne – a metafora nesla jen půlku významu: ráčna brání couvnutí, ale nevynutí, aby se seznam škrtal. **Neříkej tomu ani „porovnání na rovnost“ nebo „zamčené na rovnost“** – to je programátorský žargon pro shodu dvou množin a čtenář z něj nepozná, co se s čím porovnává.

### README skillu

**Text pro člověka zvenčí, na který se posílá odkaz, když se skill někomu doporučuje.** Tvar drží `~/.claude/skills/skills.md`, *README skillu*.

**Neříkej mu „vizitka“** (2026-09-07). „README“ je zavedené jméno přesně pro tenhle soubor a metafora nic nepřidávala – že je psaný pro člověka zvenčí, stojí v normě vedle. Česká „vizitka“ je navíc obsazená: znamená jednostránkový firemní web, a v tom významu v `~/Context` dál zůstává.

### průzkumník

**Agent, který u velkého rozsahu zmapuje, co se kde mění, a mapu předá specialistům** – aby si stejnou orientaci nedělal každý z nich zvlášť ve svém kontextu. Nehlásí žádné nálezy. `/review`, *U velkého rozsahu napřed pošli průzkumníka*.

**Nahrazuje dřívější „explorer“** (2026-09-07). Poslední anglické jméno agenta v celé sadě; ověřeno, že **nejde o vestavěný nástroj** – `/review` mu píše vlastní zadání, takže pravidlo o identifikátorech neplatí.

### příprava

**Společný začátek běhu skillu:** najít kořen projektu, přečíst projektový `CLAUDE.md`, zkontrolovat stav pracovního stromu. Je to `Fáze 0` každého skillu; společný text drží `~/.claude/skills/preflight.md` a skill si k němu píše **jen své odchylky**.

**Nahrazuje dřívější „pre-flight“** (2026-09-07). Letecká metafora, anglicky zavedená (*preflight check*), česky ne – a hlavně skloňovaná po česku: *„v pre-flightu“*, *„opsaným pre-flightem“*. Ta fáze navíc nic neprověřuje, jen zjišťuje výchozí stav, takže „příprava“ sedí i významem.

**Soubor se dál jmenuje `preflight.md`** – názvy souborů zůstávají anglicky. Česky pojmenované testy a proměnné se přejmenovaly (`ma_pripravu` → `has_preflight`, `test_norma_a_priprava_existuji` → `test_standard_and_preflight_exist`).

**Ne „kontrola před startem“** – ve skloňovaných vazbách je to nepoužitelně dlouhé a kolidovalo by s blokující i průběžnou kontrolou, které znamenají něco jiného.

### průběžná kontrola

**Mechanismus, který po každé odpovědi pouští blokující kontroly z kontraktu příkazů a nepustí ji skončit, dokud padají.** Vynucuje ho `Stop` hook, ne dobrá vůle. Stav se popisuje barvou: kontrola je zelená, nebo padá.

**Nahrazuje dřívější „zelenou linku“** (2026-09-07). „Linka“ byl nejspíš překlad *pipeline*, ale v češtině je *zelená linka* pevně obsazená bezplatným telefonním číslem podpory – kdo repozitář vidí poprvé, přečte si to takhle, protože jiný význam v jazyce není. Starý termín navíc znamenal dvě věci naráz (stav i mechanismus) a `quality.md` to musel vyvracet větou „je to stav, ne krok“.

**Anglicky je to `verify`** – `verify.sh`, `tests/test_verify.py`, vypínače `.claude/no-verify` a `CLAUDE_NO_VERIFY`. Zvoleno podle `git commit --no-verify`, kde to znamená totéž: přeskoč kontroly.

### závěrečný verdikt

**Věta, kterou musí skill povinně skončit.** Má dvě předepsaná znění a skill si mezi nimi **jen vybírá, vlastní si neformuluje**: buď je věc hotová a ověřená a řekne se, čím se dá pokračovat, nebo hotová není a jmenuje se konkrétně, co tomu brání. Mezi nimi není nic. Vzorec drží `~/.claude/skills/skills.md`, *Povinné sekce a jejich pořadí*.

**Nahrazuje dřívější „koncové věty“** (2026-09-07). „Koncový“ se česky pojí s uživatelem, stanicí nebo stavem – s něčím na konci řady; věta na konci textu je závěrečná. A pojmenovat to „větami“ mířilo na formu místo na účel: skill nevydává dvě věty, ale jeden verdikt, pro který má dvě znění.

### cílený zásah

**Editace dokumentace po jednotlivých větách** místo přepsání celé sekce. Vada, kterou pojmenovává: **zásah je úzký, jeho následky nikoliv** – přejmenuje se sekce a zůstane odkaz na staré jméno, dopíše se věta o něčem, co v cílovém souboru mezitím není. Pozůstatky po nich hledá `/end`.

**Nahrazuje dřívější „chirurgický zásah“** (2026-09-07). Anglicky je *surgical edit* běžný obrat, ale doslovný překlad mate – „chirurgický zásah“ je česky operace, tedy obraz o řezání, ne o přesnosti. Čeština má pro *surgical strike* ustálené „cílený úder“, takže „cílený“ nese v téhle vazbě přesně tu úzkost, o kterou jde.

**Ne „zacílený“** – to je příčestí od „zacílit“ a v marketingu navíc obsazené významem targeting. **Ne „cílená změna“** – „změna“ je v `~/.claude/standards/rules.md` obsazená (*Rozlišuj typ změny*, *Propagace změny*), a právě to druhé pravidlo se cíleným zásahem porušuje.

### čtenář bez kontextu

**Subagent, který nemá žádný kontext z běžící session a čte výhradně soubory.** Ptá se, jestli se z toho, co je zapsané, dá pochopit, co se rozhodlo a proč – nebo jestli to dává smysl jen tomu, kdo u toho byl. Pouští ho skill, který se ptá, jestli je zapsané srozumitelné bez účasti na té práci.

**Nahrazuje dřívější „fresh-reader“** (2026-09-07). Anglicismus uprostřed české věty, který se navíc skloňoval po česku („fresh-readera“, „2 fresh-readeři“), a prolézal i do `done.md`, tedy do textu pro člověka.

**Ne „nezávislý čtenář“** – tak se popisuje `/oponent` a splynuly by dvě různé věci: oponent posuzuje obsah dokumentu, tenhle čtenář srozumitelnost zápisu. **Ne „nezaujatý čtenář“** – zaujatost s tím nemá co dělat, rozhoduje, že u toho nebyl.

### hlavní průběh

**Průchod use case, ve kterém uživatel dělá všechno správně a nic neselže.** `/attack` hledá právě mimo něj, `/release` ho po nasazení projde celý jako smoke test, `/audit` ho projde na cizím webu. Zdrojem je první scénář v `docs/requirements.md` nebo `docs/scenarios.md` a jeho řešení.

**Nahrazuje dřívější „hlavní scénář“** (2026-12-03). Rozhodl uživatel při přestavbě scénářů: pojmy od persony po wireframe vymezil v `~/Context/Web/ux.md` a scénář tam znamená **uživatelský scénář** – situaci, ve které uživatel k produktu přichází, nezávislou na podobě produktu. Průchod krok za krokem je podle téhož vymezení use case nebo user flow, a „hlavní scénář“ v původním významu by slovo „scénář“ nechal ve vrstvě znamenat dvě věci. „Průběh“ je slovo, kterým use case popisuje hlavní a alternativní průběhy (`standards/product.md`).

**„Hlavní scénář“ dřív sám nahradil „šťastnou cestu“** (2026-09-07) v popisu `/attack`. Anglicky je *happy path* zavedený pojem, ale doslovný český překlad se nepoužívá; „hlavní scénář“ tehdy vyhrál, protože už stál na pěti jiných místech (`structure.md`, `/specify`, `/release`).

**Kde „hlavní scénář“ vědomě zůstává:** sekce *Hlavní scénáře* v `requirements.md` a odkazy na ni – nejdůležitější uživatelské scénáře proti okrajovým, tedy platný význam podle `ux.md` –, obrat „hlavní scénář, ne okrajový případ“ v eventoidu (nejčastější situace, ne průchod), Pre-mortem v `/oponent` a datované záznamy: `docs/decisions.md` a `docs/done.md` v `~/.claude`, eventoidu i artihubu a odškrtnutý krok v plánu jednoho z projektů.

**Zamítnuto – „hlavní cesta“:** „cesta“ je obsazená customer journey (cesta zákazníka) a „konverzní cestou“ v `ux.md`.

### hledisko

**Jeden kritický pohled, se kterým `/oponent` pouští jednoho paralelního agenta** – *Co chybí*, *Předpoklady a argumentace*, *Pre-mortem* a dalších čtrnáct v katalogu skillu.

**Nahrazuje dřívější „úhel“** (2026-09-07). „Úhel pohledu“ je česky správně, ale samotný počitatelný „úhel“ („vyber pět úhlů“) nutí čtenáře doplnit si umazané slovo. „Hledisko“ znamená totéž jedním slovem a skloňuje se bez berličky. Pozor na rod: „úhel“ je mužský, „hledisko“ střední, takže se mění i shoda („nevybraný úhel“ → „nevybrané hledisko“).

**`/attack` se s tím nesjednocuje:** má **vektory útoku**, protože vektor není pohled, ale způsob, jak něco rozbít – a je to navíc zavedený bezpečnostní termín. `/review` naopak od 7. 9. 2026 mluví o [specialistech](#specialista-panel-specialistů), ne o „rolích“; hledisko je to, co specialista dostane přidělené.

### nevypořádané téma

**Co v konverzaci padlo a nikdy se nedořešilo** – otázka bez odpovědi, návrh, který nikdo nepřijal ani nezamítl, nebo vícebodová odpověď vyřízená jen zčásti. Nikdo to nezavrhl ani neschválil. Hledá je `/end`.

**Nahrazuje dřívější „zamluvené téma“** (2026-09-07). „Zamluvit“ znamená česky vědomě odvést řeč jinam, takže termín podsouval úmysl, který tam není – téma jen propadlo. A „zamluvit si“ navíc znamená rezervovat, takže se to při rychlém čtení dá číst jako téma, které si někdo zabral. „Vypořádat“ je přitom zavedené sloveso téhle konfigurace (vypořádané nálezy).

### odpověď

**Jedna výměna od uživatelovy zprávy po poslední řádek, který Claude napíše** – včetně všech nástrojů, které mezitím zavolá. Je to jednotka, na jejímž konci se spouští `Stop` hook, tedy [průběžná kontrola](#průběžná-kontrola).

**Nahrazuje dřívější „tah“** (2026-09-07). Anglicky je *turn* zavedený pojem, česky „tah“ ne – znamená šachový tah, marketingový tah nebo tah štětcem. Bylo to zákeřnější než ostatní vymyšlené termíny: čtenář slovu rozuměl, jen si pod ním představil něco jiného.

**Ne „krok“** – ten je obsazený kroky životního cyklu a kroky `/project`. **Ne „kolo“** – vystihuje střídání, ale česky znamená hlavně kolo soutěže a věta „hook nepustí ukončit kolo“ nic neřekne.

### ověřovatel

**Agent, který dostane jediný úkol: nález vyvrátit.** Co ověření nepřežije, se uživateli vůbec nezobrazí. Běží v čerstvém kontextu, který nevidí ani panel, ani konverzaci. Povinný u každého skillu, který pouští specialisty hledající problémy – `~/.claude/skills/skills.md`, *Ověřovací vrstva*.

**Sjednoceno z dvojice „ověřovatel“ a „skeptik“** (2026-09-07). Nešlo o cizí slovo, ale o dvě jména pro jednu věc: `/attack` je mělo dokonce v jedné větě (*„nahrazuje **ověřovatele** z `/review`: **skeptik** nad pozorováním jen stojí čas“*). Zvítězil „ověřovatel“, protože ho nese norma (*Ověřovací vrstva*), jméno fáze (*Ověření nálezů*) i většina užití; „skeptik“ popisoval postoj, a ten stejně stojí ve větě vedle.

**Výjimka, na kterou se nesahá:** *Skeptik* je jméno zrušeného hlediska `/oponent` – v `~/.claude/docs/done.md` i v `~/.claude/skills/oponent/SKILL.md`, kde se popisuje, s čím splynulo. Není to označení ověřovatele.

### ověřovací pokus

**Krátký kód napsaný jen proto, aby zodpověděl otázku v návrhu** („zvládne to hosting?“, „má to API tenhle endpoint?“) – a pak se **zahodí**. Jediná výjimka ze zákazu implementace v `/specify`.

**Nahrazuje dřívější „sondu“** (2026-09-07). Anglicky je *spike* zavedený agilní termín, česky „sonda“ ne – znamená kosmickou sondu nebo lékařský nástroj. **Ne „spike“ v běžném textu**: jako jméno cizí kategorie v tabulce `/specify` zůstává, ale skloňovat „nabídni spike“ nebo „ze spiku vyšlo“ česky nejde.

**Nesmí se plést s [kontrolou závislostí](#kontrola-závislostí)** – donedávna se obojí jmenovalo „sonda“. Tohle je experiment, který se vyhodí; ta druhá je ověření prostředí, které běží pokaždé.

### konvence projektu

**Soupis toho, co je v projektu dohodnuto** – pojmenování z `docs/rules.md`, glosář, sekce v `CLAUDE.md`. `/consistency` je čte před auditem a poměřuje proti nim odchylky; co projekt sám aktivně dodržuje, se jako odchylka nehlásí.

**Nahrazuje polovinu dřívějšího „baseline“** (2026-09-07). Anglicismus používaný nesklonně, a navíc **na dvě různé věci** – tahle je stav, se kterým se srovnává, ta druhá je [srovnávací běh](#srovnávací-běh). Slovo „konvence“ přitom `/consistency` už používal, jen k němu měl nalepený anglicismus navíc.

### srovnávací běh

**Spuštění agenta na úkol bez skillu, dřív než se skill napíše** – aby bylo vidět, jak selže a jakými racionalizacemi si zvolí jinou cestu. Ty jsou pak vstupem pro *Časté chyby*. `/skill`, *Srovnávací běh*.

**Nahrazuje druhou polovinu „baseline“** (2026-09-07). **Ne „referenční hodnota“ ani „výchozí hodnota“** – žádná hodnota tam nevzniká, výstupem je popis chování a citované racionalizace. Kdyby ta fáze jednou měřila i čísla, jméno s „hodnotou“ by bylo na místě; dnes by slibovalo metriku, kterou nikdo nenaměří.

### kontrola závislostí

**Ověření na začátku běhu, že nástroj, na který se bude delegovat, opravdu existuje a dá se zavolat.** Chybí-li, skill neselže: řekne nahlas, co tím odpadá, a pokračuje bez toho. `/skill`, *Příprava*.

**Nahrazuje dřívější „sondu na závislosti“** (2026-09-07) – viz [ověřovací pokus](#ověřovací-pokus), pod nímž se to jméno pletlo s něčím úplně jiným.

### pozůstatek

**Zbytek po zásahu do textu, který přestal platit.** Dvě situace: odkaz zůstal na sekci, která se mezitím přejmenovala, nebo věta tvrdí něco, co v cílovém souboru už není. Hledá je `/end` po každé session, `/consistency` u staršího dluhu.

**Nahrazuje dřívější „viséc“ / „viséci“ / „viséce“** (2026-09-07). To slovo v češtině neexistuje – vzniklo z „zůstalo to viset“ a začalo se skloňovat. Sloveso je v pořádku, podstatné jméno byl výmysl.

**Nejsou to nedodělané konce.** Ta práce je dodělaná, jen ji rozbil zásah jinde – proto „loose ends“ ani „nedotažené konce“ nesedí.

### vata

**Text, který nic nepřidává:** hodnotící adjektiva („úžasný“, „skvělý“), zdvořilostní obraty, motivační moudra, úvod o tom, že autor chce něco sdělit. Termín drží `~/Context/Text/text.md`, *Vata a zakázané obraty*, katalog konkrétních případů `~/Context/Text/phrases.md`.

**Neříkej tomu „voda“** (2026-09-07). V češtině to zavedené není – je to nejspíš kalk z ruského *вода*. „Vata“ je zavedená a stojí v redakčním standardu jako název sekce, takže druhé jméno pro tutéž věc jen tříští termín.

### souvislý text, běžný text

**Dva termíny, protože to jsou dvě věci.** *Souvislý text* je nestrukturovaný zápis tam, kde se čeká **struktura** – data, tabulka, zaškrtávací seznam, akceptační kritérium, příkaz („agent vrací strukturu, ne souvislý text“). *Běžný text* je česká věta tam, kde stojí proti **identifikátoru** – jménu režimu, klíči, poli ve schématu („česká podstatná jména v běžném textu zůstávají česky“).

**Nahrazuje dřívější „prózu“** (2026-09-08). Anglicky je *prose* v obou významech zavedený obrat (*write in prose, not bullets*), česky ne: „próza“ je literární pojem, opak poezie, a technický význam je kalk. Zavedl si ho Claude sám 2. 9. 2026 v `~/.claude/standards/rules.md` a `/breakdown`. Ověřeno, že v uživatelových vlastních textech se v tomhle významu nevyskytuje ani jednou – dva výskyty v archivu z roku 2010 znamenají prózu literární a jako publikované texty byly z náhrady vyloučené.

**Rozhodující byl ale ten dvojí význam.** Jedno slovo krylo dvě různé opozice a rozdíl mezi nimi nebyl z textu poznat; že náhrada potřebuje dvě hesla, je doklad, že šlo o *jedno jméno pro dvě věci* (`~/.claude/standards/rules.md`, *Jeden termín pro jednu věc*).

**Ne „volný text“** – v IT obsazený vstupním polem formuláře a fulltextem. **Ne samotný „text“** – nerozlišuje: zaškrtávací seznam je taky text, takže věta „ne text, ale seznam“ netvrdí nic.

**Tři vazby náhradu neunesly a přepsaly se celé:** *„Ne prózu (‚funguje přihlášení‘)“* → *„Ne holou větu“* (jedna věta souvislý text není), *„nebo je to próza?“* v `/oponent` → *„nebo je to jen obecné tvrzení?“*, a *„Má na to skripty, ne prózu“* v `/skill` → *„ne popis v textu“*.

### hlavička

**Blok metadat ve formátu YAML mezi dvěma `---` na začátku `SKILL.md`**, který nese `name`, `description`, `argument-hint` a `allowed-tools`. Tvar drží `~/.claude/skills/skills.md`, *Hlavička*. Kde hrozí záměna, přidává se přívlastek – *hlavička skillu* proti *hlavičce souboru* jako úvodnímu odstavci pro čtenáře, což je homonymum (viz níž), ne tenhle termín.

**Zamítnuto – rozšířit rozsah na každý Markdown** (2026-09-11). Lákalo to: definice agenta v `.claude/agents/` a příkaz pluginu mají tutéž hlavičku, a na disku pod `plugins/` jich leží desítky (adresář je v `.gitignore`, takže je `git ls-files` nevidí). Jenže `ptydepe.md` se importuje do **každé session v každém projektu**, a v projektu se statickým generátorem – Astro, Hugo, Jekyll, 11ty – je *front matter* **jméno funkce nástroje**: stojí v jeho dokumentaci i v klíčích konfigurace. To je přesně situace, která v tomhle souboru udržela „session“, `worktree` i `hook`.

Rozsah proto zůstává u `SKILL.md`; pro hlavičku agenta nebo příkazu se rozhodne, až takový soubor vznikne.

**Neříkej tomu „frontmatter“** (2026-09-11). Anglicky je *front matter* zavedený pojem z generátorů statických webů; česky zavedený není a do věty se dostane jedině skloňovaný („ve frontmatteru“, „z frontmatteru“). Rozhodlo ale něco jiného: **„hlavička“ už zavedená byla.** V běžném textu `~/.claude` nestál „frontmatter“ ani jednou, kdežto hlavičku jmenuje norma nadpisem `## 3. Hlavička`, `/skill` ji tak píše ve *Fázi 7* i v tabulce revize *Režimu `update`* a docstring `frontmatter()` v `tests/test_skills.py` mluví o „YAML hlavičce“. 
Zápis tedy nic nepřepisoval – brání tomu, aby se anglické slovo do těch vět začalo cpát. **V anglickém textu a v citaci cizí dokumentace `frontmatter` zůstává**; zákaz platí na českou větu.

**Že tak ten blok jmenuje dokumentace Claude Code, tentokrát nerozhodlo** – a je to výjimka z argumentu, který udržel „session“ (*Ponechané termíny*, 7. 9. 2026), `worktree` i `hook`. **Rozdíl není v tom, že by pro ně protějšek nebyl** – u „session“ se zamítalo „sezení“ i „relace“. Rozdíl je v tom, že `session`, `worktree` i `hook` jsou **jména, kterými se s nástrojem pracuje**: píšou se v příkazech, v cestách a v konfiguraci, takže by překlad rozešel řeč o nástroji s tím, co má člověk před sebou.

Hlavička je proti tomu jen **jméno pro blok** – klíče uvnitř (`name`, `description`) zůstávají anglicky tak jako tak a žádný příkaz slovo „frontmatter“ nevyžaduje. Překládá se tedy pojmenování, ne rozhraní.

**Identifikátory v kódu zůstávají anglicky** – funkce `frontmatter()` a třída `SkillFrontmatter` v `~/.claude/tests/test_skills.py`. Kód se podle `~/.claude/standards/rules.md` píše anglicky, takže je to táž situace jako `preflight.md` u [přípravy](#příprava).

**Homonymum se nechává vědomě:** HTTP hlavička, hlavička tabulky (`~/Context/Web/admin.md`) i hlavička souboru jako úvodní odstavec pro čtenáře (`~/Context/decisions.md`, *Hlavička provozního souboru smí opakovat pravidlo z `CLAUDE.md`*) znamenají něco jiného. Rozlišuje je přívlastek a doména – táž obrana jako u „platební brány“ proti [blokující kontrole](#blokující-kontrola). **Pozor, jak snadno se to splete:** `/autocommit` stál v prvním znění tohohle hesla mezi doklady zavedenosti, ačkoliv jeho jediná „hlavička“ je ta od projektového `CLAUDE.md`, tedy právě to vyloučené homonymum. Našel to čtenář bez kontextu.

**Dva výskyty starého tvaru se vědomě nepřepsaly.** `~/Context/Compose/_superpowers/plans/2026-08-12-compose.md` je datovaný plán z 12. 8. 2026, tedy doklad stavu, ne pravidlo – přepsat ho by falšovalo záznam. A `~/Dev/mediowiki/…/geshi/latex.php` je cizí vendor kód, kde `frontmatter` znamená klíčové slovo LaTeXu.

**Zamítnuto – „YAML hlavička“:** přesnější, ale ve skloňovaných vazbách zbytečně dlouhé a formát je z kontextu zřejmý. Zůstává použitelné tam, kde by jinak nebylo poznat, o kterou hlavičku jde; tak to má docstring funkce `frontmatter()`. **Zamítnuto – „záhlaví“:** česky obsazené záhlavím stránky a tabulky, vyměnilo by jednu záměnu za druhou.

### ohraničení bloku kódu

Řádek tří a víc zpětných apostrofů nebo vlnovek, kterým se v Markdownu otevírá a zavírá blok kódu. V CommonMarku na něm záleží **znakem i délkou** – zavřít ho může jen týž znak o délce alespoň takové jako u otevíracího –, takže se o něm mluví jako o věci, ne jako o „třech apostrofech“.

**Nahrazuje dřívější „plot“**, doslovný překlad anglického `fence` (*fenced code block*). Vzniklo to 8. 9. 2026 v jednom commitu `verify.sh` a do 14. 9. se rozšířilo na 17 výskytů ve třech souborech, aniž o tom kdo rozhodl – učebnicový případ toho, co tenhle skill řeší. Česky termín zavedený není. Navíc `plot` v technické angličtině znamená **graf** a přesně v tom významu stojí ve třech dalších repozitářích v `~/Projects` (plotly, gnuplot, SVG), takže v českém technickém textu byl dvojznačný i uvnitř vlastních souborů.

**V kódu se píše anglicky `fence`** – je to termín specifikace CommonMarku, takže se nepřekládá.

**Dořešeno 17. 9. 2026:** ve `verify.sh` a `tests/test_verify.py` zbývalo sedm výskytů – proměnná `je_plot` v awk a tři názvy testovacích metod. Nesedělo na ně *Identifikátor v kódu a název souboru*, protože byly české; při převodu identifikátorů do angličtiny se z nich stal `is_fence` a `…_fence_…` v názvech testů.

**Zamítnuto – ponechat „plot“:** nemá oporu v češtině a koliduje s významem „graf“.

**Zamítnuto – „značka“:** krátké a srozumitelné, ale slovo je obsazené – `~/.claude/standards/rules.md` má sekci *Interní značky ven nepatří*, kde značka znamená `B1` nebo `N3`. Jedno jméno pro dvě věci je táž vada jako dvě jména pro jednu.

**Zamítnuto – „trojice apostrofů“:** lže. CommonMark povoluje tři a víc a zavírací musí být aspoň tak dlouhé jako otevírací – celá ta pasáž ve `verify.sh` je právě o délce.

**Zamítnuto – „oplocení“:** výmysl, táž vada jako „plot“, jen delší.

### nápověda

**Text u editovaného objektu v rozhraní, který vysvětluje, k čemu objekt je, kdy se uplatní a co v něm nesmí chybět.** V rezervačním systému stojí u editoru šablon jako *nápověda k mailingu*: k čemu mailing je, v jaké situaci a v jakém kroku životního cyklu partie odchází, co v textu nesmí chybět a jaké placeholdery a podmínky jsou v jeho kontextu. Váže se k mailingu, ne k šabloně, protože je stejná pro všechny šablony téhož mailingu na všech úrovních dědění.

**Nahrazuje dřívější „rodný list“** (2026-09-17). Metafora z návrhu mailingů v rezervačním systému, jinde se nevyskytovala; kdy a kdo ji poprvé napsal, se nedohledalo. Anglicky by to bylo *help text* nebo *usage notes*, česky je „rodný list“ matriční doklad a v rozhraní mu bez vysvětlení nikdo nerozumí. Protějšek je zavedený ve standardu administrace: `~/Context/Web/admin.md`, *Efektivita pro experty*, **„Nápověda v kontextu**, ne příručka bokem“.

**Zamítnuto:** *popis mailingu* – zní jako datové pole a plete se s katalogem mailingů, který mailingy popisuje pro vývojáře, ne pro pořadatele; *průvodní text* – zní jako text, který odchází se mailem k zákazníkovi; *doložení* – znamená důkaz nebo podklad k tvrzení a v pravidlech se tak používá („doloženo“, „dolož příkazem“), kdežto nápověda nic nedokazuje.

**Kde starý tvar vědomě zůstává:** `~/Context/Archive/twitter/Twitter 2017.md` – matriční rodný list, jiný význam a publikovaný text.

### prompt, zpráva uživatele

**Prompt je to, co uživatel v session napsal** – zpráva na začátku odpovědi i zpráva poslaná uprostřed ní. V `/end` je to položka inventury transcriptu, kterou úklid odškrtává v evidenci, a poměr se zapisuje jako `prompty N/N`. **Zpráva uživatele je role:** prompt, který se do evidence započítá. Rozlišují to hlavně testy (`tests/test_end.py`, třída `ZpravyUzivatele`) – vsuvka harnessu má v transcriptu roli `user`, ale zpráva uživatele to není.

**Nahrazuje dřívější „kotvu“, „kotvy evidence“** (2026-10-05). Uživatel slovu rozuměl jen jako kotvě odkazu a týž skill ho v tom významu používal taky („mrtvé kotvy“), takže výstup `/end` hlásil „kotvy 23/23“ a o řádek níž „dvě mrtvé kotvy opraveny“ – dvě různé věci pod jedním jménem. Navíc slévalo věc a roli: `test_skutecny_prompt_je_kotva` se ptal na roli, „kotvy N/N“ počítal věci.

**Zamítnuto:** *zpráva uživatele* pro obojí – navrženo jako hlavní varianta, uživatel zvolil kratší *prompt* a *zprávu uživatele* nechal jen pro roli, aby se ty dvě věci odlišily. *Položka evidence* – pojmenovává formu, ne to, co se počítá.

**Kde starý tvar vědomě zůstává:** záznamy `kotvy N/N` v `done.md` všech projektů – datovaný doklad o tom, jak se to tehdy vykazovalo.

### referenční datum, počátek lhůty

**Referenční datum je datum, od kterého se počítá relativně zadané datum** – cena nebo konec prodeje zadaný jako „2 dny před začátkem akce“ si pamatuje, že se vztahuje k začátku akce, a posune se s ní. Takové ceně se říká **ceník vázaný na termín akce**. **Počátek lhůty** je den, od kterého běží lhůta (DUZP, konec akce). Používá to hlavně dokumentace eventoidu a `~/Context/Coding/modeling.md`, *Relativní hodnoty ukládej tak, aby přežily posun referenčního data*.

**Nahrazuje dřívější „kotvu“, „kotvený ceník“, „kotvu lhůty“** (2026-10-05) – metafora, kterou uživatel nechápal.

**Zamítnuto:** *vztažné datum* – navrženo, protože „referenční“ je v eventoidu už obsazené („ID referenčního pohybu“, „referenční kurz“); uživatel dal přednost běžnějšímu slovu a kolizi vzal jako slabou. *Rozhodný den* – v daňovém právu má vlastní význam a v eventoidu se o DUZP mluví hned vedle. *Výchozí datum* – svádí k významu „default“.

### anonymizovaný záznam

**Řádek, který po výmazu účtu zůstane bez osobních údajů, aby na něj dál mohla ukazovat historie** (`OrganizationLog.user_id`, `created_by` v eventoidu); u uživatele **anonymizovaný účet**. Navazuje na tamní princip, že výmaz je anonymizace, ne příznak.

**Nahrazuje dřívější „prázdnou kotvu“** (2026-10-05). **Zamítnuto:** *tombstone* – česky neznámé a v databázích znamená dočasnou značku, kterou systém uklidí, kdežto tenhle záznam zůstává navždy; *prázdný záznam* – svádí k představě řádku bez identity.

### hledaný řetězec

**Řetězec nebo nadpis, podle kterého skript najde místo, kam vložit text, nebo kde začíná a končí řez.** Sjednocuje i dřívější „značky“ v `~/.claude/standards/rules.md`, *Mazání ověř diffem, ne grepem*.

**Nahrazuje dřívější „kotvu“** (2026-10-05) – v souborech skoro nebyla, mluvil jsem tak v odpovědích („spadlo na nenalezené kotvě“, „ASCII kotva“). **Zamítnuto:** *značka* – navrženo, protože už stála v `~/.claude/standards/rules.md`; uživatel zvolil popis, který říká, co to je.

### další významy kotvy

Revize 5. 10. 2026 našla vedle výše uvedených ještě řadu přenesených významů, každý v jednom až dvou repozitářích. **Společné slovo nedostaly schválně** – jsou to různé věci a jedno slovo by vyrobilo přesně tu vadu, kvůli které „kotva“ padla. Nahrazeno:

- test, který hlídá, že jiná kontrola neprošla naprázdno („kotva proti tichému výpadku“) → popisem **„kontrola, že test něco našel“**; podle čeho kontrola pozná hlídané místo („kotva kontroly“) → slovesem („kontrola pozná … podle …“). Uživatel zamítl *pojistku proti prázdnému průchodu* i *sanity check*;
- ověřitelný údaj za obecným tvrzením (`Brand/bio.md`) → **doklad**, jak už mu říká `Brand/brand.md`;
- kratší text mezi ukázkami článků, který ukazuje, kde článek začíná („kalibrační kotva“, `Compose/`) → **srovnávací ukázka**; uživatel zamítl *ukázku pod hranicí formátu* jako nesrozumitelnou;
- částky dělící doporučovací text na scénáře („rozpočtové kotvy“) → **modelové rozpočty**; typ úvodu příspěvku („výroční kotva“) → **odkaz na datum nebo výročí**; nepodložené číslo („falešná kotva“) → **nepodložené číslo**;
- cena, se kterou se zatím počítá („pracovní kotva ~890 Kč“, projekt `ai`) → **pracovní cena**;
- sémantický rodič v CSS selektoru → **rodič**; nepoužitý návrh v repozitáři („kotva, která leží v repozitáři, se použije“) → **návrh**; body tabulky NASA, mezi kterými se dopočítává → **opěrné body**; připomínka navázaná na místo v artefaktu → **připnutá**; otisk uložený mimo vlastní infrastrukturu → **uložení otisku**;
- sloveso „ukotvit / zakotvit“ v přeneseném smyslu → v každé větě konkrétní sloveso (opřít o, upevnit, podpořit, záviset na).

**Kde starý tvar vědomě zůstává:** viz *Termín „kotva“ se ponechává ve čtyřech zavedených významech* níž.

### doménové znalosti, pravidla, metodika

**Soubory v `~/Context/` se jmenují domény a jejich obsah doménové znalosti** – `Coding/`, `Web/`, `Text/`, `Design/`, `Analytics/` a další, které si projekt importuje nebo načítá podle činnosti. Mluví-li věta o jednom konkrétním souboru jako o předpisu, je to **pravidla** („redakční pravidla“, „pravidla administrace“, „podle pravidel `copy.md`“). Stojí-li proti **korpusu** (fakta o Honzovi, organizacích, školeních), je to **metodika**: „Je to korpus, ne metodika.“

**Nahrazuje dřívější „standard, standardy“** (2026-10-07). Rozhodl uživatel: o těch souborech se vždycky mluví jako o doménách a doménových znalostech, „standard“ byl druhý název pro tutéž věc. Navíc se týž den adresář pravidel práce přejmenoval z `~/.claude/rules/` na `~/.claude/standards/`, takže „standard“ by jinak znamenal dvě různé vrstvy. Zvoleno „pravidla“ pro nadpisy domén před „metodikou“ (u krátkých pravidel typografie zní nadneseně) a před nadpisy bez druhového slova (pracnější, každý soubor jinak). Proti korpusu zvolena „metodika“, ne „doménová znalost“ – i korpus leží v doméně a `Brand/` se načítá jako doménová znalost, takže „korpus, ne doménová znalost“ by nebyla pravda.

**Vědomě zůstává:** „standard“ v `/project` – „revize proti standardu“, „Soulad se standardem“, `skills/project/standard.md` – znamená dnešní podobu konfigurační vrstvy (`~/.claude/standards/`), ne doménu; cizí technické a oborové standardy (RFC, SMTP, MCP, SCORM, „oborové standardy“ v `/audit`); přídavné jméno „standardní“; identifikátory v kódu (`STANDARD`); archiv a cizí texty.

## Ponechané termíny

Rozhodnutí, že se termín **nemění**. Do tabulky v `~/.claude/standards/ptydepe.md` nepatří – ta říká, co se čím nahrazuje –, ale hledají se tady, spolu se zbytkem rozvahy o termínech. Přestěhováno z `~/Context/decisions.md`, kde do té doby leželo odděleně od nahrazených termínů: osm položek 10. 9. 2026 ze sekce `## Claude`, `guard` a `stopa práce` až 11. 9., protože leží v doménových sekcích a první průchod je minul.

### 2026-09-07 – Ponechané termíny z revize: heuristika, osa, vektor útoku

Doplněno zpětně; ostatní ponechané termíny mají vlastní zápis níž.

**`heuristika`** (7×) – ponecháno. Zavedený odborný termín i v češtině, nese přesně to, co má: postup, který dá dobrý odhad, ale nezaručuje správný výsledek. **Zamítnuto „odhad“:** zahazuje tu nejistotu, která je celý smysl.

**`osa`** – ponecháno jako **bezpředmětné**. Jako jméno životního cyklu zmizela už 6. 9. 2026; zbylé významy jsou *časová osa* a *osa jako rozměr, ve kterém se něco liší*, obojí běžná čeština.

**`vektor útoku`** – ponecháno. Zavedený bezpečnostní termín (*attack vector*), česky se používá stejně; v rámci `/attack` je zkrácení na „vektor“ v pořádku. **Nesjednocuje se s hlediskem** – vektor není pohled, ale způsob, jak něco rozbít.

### 2026-09-07 – Termín „stopa práce“ se ponechává, i když má „stopa“ pět významů

Revize neustálených termínů se zastavila u „stopy práce“ v `/invoicing recover` – jednoho doloženého okamžiku nebo intervalu, kdy se něco dělo.

**Rozhodnutí:** ponechat. Není to převzatý ústřel, ale běžný forenzní význam slova: stopa je to, co po sobě činnost zanechá, přesně jako v „digitální stopa“.

**Zamítnuto – „doklad o práci“:** delší a navíc nepravdivé. Stopa doklad být nemusí, kategorie *indicie* je výslovně nedoložená.

**Zamítnuto – „záznam o práci“:** koliduje se záznamem v Clockify, proti kterému se stopy porovnávají. Věta „záznam se nepotkal se záznamem“ nedává smysl.

**Vědomě přijatá cena:** slovo „stopa“ nese napříč repozitářem **pět různých významů** – auditní stopa (`Web/admin.md`), doložená stopa (`Brand/`), zvuková stopa (`/transcript`), „při odstranění nechej stopu“ (`~/.claude/standards/rules.md`) a tahle stopa práce. Všechny jsou samostatně zavedené a rozlišuje je přívlastek, takže se nesjednocují. Zapsáno proto, aby se to při příští revizi termínů neotvíralo znovu.

### 2026-09-07 – Termín „guard“ se ponechává, a plyne z toho obecné pravidlo

Kandidát z `/ptydepe suggest`: 25 výskytů v 10 souborech, skloňovaný po česku („guardy“, „jednoduchému guardu“). Znamená funkci, která rozhoduje, jestli je operace přípustná, a vrací důvod – `modeling.md`, *Rozhraní, guardy a autorizace*.

**Rozhodnutí:** ponechat. Na rozdíl od „stubu“, který se použil **mimo** svůj oborový význam, je „guard“ použitý přesně tak, jak ho obor používá: `guard` je klíčové slovo Swiftu, `Guard` třída v NestJS, *route guard* v Angularu, *guard clause* zavedený vzor.

**Zamítnuto – „stráž“:** výmysl. **Zamítnuto – „vstupní podmínka“:** zahazuje to, že guard **vrací důvod**. **Zamítnuto – „kontrola oprávnění“:** užší, guard hlídá i vnitřní konzistenci. **Zamítnuto – „ochrana“:** příliš obecné, `/review` má „guard“ i „ochranu“ na jednom řádku v různém významu.

**Rozhodující byl ale třetí argument, a ten platí obecně:** `guard` je zároveň **identifikátor v kódu tohohle repozitáře** – `calendar.swift` má `guard let od = vstup`, `/review` má `"guard"` jako pole ve schématu nálezu. Přeložit běžný text, zatímco kód dál říká `guard`, znamená vyrobit dvě jména pro jednu věc.

**Zapsáno proto jako pravidlo do `/ptydepe`, *Návrh a rozhodnutí*:** termín, který je zároveň identifikátorem v kódu nebo klíčovým slovem jazyka, se nepřekládá.

### 2026-09-07 – Termín „mutace“ se ponechává

Kandidát z `/ptydepe suggest`: 92 výskytů ve 23 souborech, a k tomu **homonymum** – v `Analytics/` a `Web/` znamená „mutace“ jazykovou verzi webu (19×), v `~/.claude` mutační testování.

**Rozhodnutí:** ponechat. *Mutation testing* je zavedený oborový pojem a české „mutační testování“ se běžně používá; „jazyková mutace“ je zavedená stejně. Rozlišuje je doména i přívlastek a **ani jeden soubor neobsahuje oba významy** – ověřeno průchodem. Je to táž situace jako u „platební brány“ proti „blokující kontrole“.

**Zpřesnila se ale vazba „ověřeno mutací“** na „ověřeno mutačním testem“. Zkratka sama o sobě neřekla, že jde o záměrné poškození vzoru s kontrolou, že test spadne – a stála na místech, kde technika vysvětlená vedle nebyla.

**Zamítnuto – „záměrné poškození“:** popisné, ale zahazuje zavedený oborový pojem a rozbíjí spojení s klíčem `mutation` v kontraktu příkazů.

### 2026-09-07 – Termín „session“ se ponechává

Nejčetnější kandidát z běhu `/ptydepe suggest`: 315 výskytů v konfigurační vrstvě, nesklonný anglicismus („v téhle session“, „dvě session“).

**Rozhodnutí:** ponechat. **Tak tu věc pojmenovává samo Claude Code** – je to termín nástroje, ne převzatý ústřel, a stejnou logikou tu zůstávají `worktree` nebo `hook`. Přejmenovat ho na „sezení“ by znamenalo, že konfigurace mluví jinak než nástroj, o kterém je.

**Zamítnuto – „sezení“:** skloňuje se hezky, ale rozešlo by se s dokumentací i rozhraním Claude Code. **Zamítnuto – „relace“:** je to zavedený překlad pro *session* v HTTP a webové analytice, takže by kolidovalo se `~/Context/Analytics/`, kde `session` znamená návštěvu a používá se 17×.

**Homonymum se nechává vědomě:** v `~/.claude` je *session* konverzace s Claudem, v `Analytics/` návštěva na webu. Rozlišuje je doména, stejně jako u „platební brány“.

### 2026-09-07 – Termín „soustava“ se ponechává

Revize neustálených termínů se zastavila u „soustavy“ – šest výskytů, kde slovo znamená celek složený z provázaných částí: soustava kontrol, soustava záruk, konfigurace jako celek, `~/.claude` plus `~/Context` plus projekty.

**Rozhodnutí:** ponechat. Do fronty se to zapisovalo s poznámkou „normálně systém“, jenže „soustava“ není výmysl ani anglicismus – je to běžné české slovo (soustava rovnic, nervová soustava, daňová soustava) a spojení „soustava kontrol“ je idiomatické. Proti termínům, které téhož dne padly, je rozdíl zásadní: „tah“ nebo „chirurgický zásah“ si čtenář vyloží špatně, tady jde jen o volbu rejstříku.

**Zamítnuto – „systém“:** kolidoval by. `~/Context/Analytics/systems/` a věty o systémech v `/invoicing` mluví o konkrétních softwarech (GA4, Fakturoid, Clockify); zavést „systém“ i pro konfigurační celek by ty dva významy smíchalo.

**Zpřesnily se ale dvě věty**, kde slovo stálo holé bez určení čeho – v `/release` a ve dvou docstringech `test_skills.py`. Nebyla to vada termínu, ale vágnost: čtenář musel dohadovat, který celek se myslí.

### 2026-09-07 – Termín „kontrakt příkazů“ se ponechává

Revize neustálených termínů se zastavila u „kontraktu příkazů“ – sekce `## Kontrakt příkazů` v projektovém `CLAUDE.md`, která překládá abstraktní klíče (`test`, `lint`, `build`) na to, čím se v tomhle projektu doopravdy spouštějí. Zhruba 180 výskytů ve 36 souborech, zapečené i ve `verify.sh` a v názvech testů.

**Rozhodnutí:** ponechat. *Contract* je zavedený oborový pojem (API contract, design by contract, contract testing) a označuje přesně tohle: dohodnuté rozhraní, na které se jedna strana smí spolehnout, protože ho druhá slíbila držet. Česky se o kontraktu API i o kontraktových testech běžně mluví.

**Zamítnuto – „seznam příkazů“:** je to horší, ne jednodušší. Není to seznam, ale **slib**. „Seznam“ se čte jako popis toho, co projekt náhodou umí; smysl je opačný – klíč `test` znamená ve všech projektech totéž a skill se na to smí spolehnout. Stojí na tom chování hooku: chybějící klíč se hlásí jako *nezkontrolovaný krok*, ne jako „projekt to nemá“.

**Zamítnuto – „deklarace příkazů“:** přesné, ale cizejší než „kontrakt“ a nic nepřidává. **Zamítnuto – mluvit jen o sekci `## Kontrakt příkazů`:** pak nejde říct, *že projekt kontrakt má nebo nemá* – a přesně tu větu potřebuje přípravu, `/project` i hook.

**Název sekce je jiná věc než termín, a je dobře, že se liší.** Nadpis v projektových `CLAUDE.md` je holé `## Kontrakt příkazů` – ověřeno na všech pěti místech, kde sekce existuje (`databridge`, `jantichy/main`, `videokurz`, `kdojekde`, `~/.claude/.claude/CLAUDE.md`) – a strojově ho tak hledá i `find_contract()` ve `verify.sh`. „Kontrakt příkazů“ je jméno **pojmu**: jako nadpis stojí jen tam, kde se o něm píše (`quality.md`, `/project` Krok 12, `project/checks.md`). Případná změna termínu by se tedy nedotkla ničeho strojového ani žádného projektu.

**Rozdíl proti termínům, které téhož dne padly:** „tah“ i „sonda“ se česky čtou jako něco jiného, než se myslí. „Kontrakt příkazů“ se čte přesně jako to, co znamená.

### 2026-09-07 – Termín „sledovací okno“ se ponechává

Revize neustálených termínů se zastavila u „sledovacího okna“ v `/release` – vymezené doby po nasazení, po kterou se hlídá, jestli něco nespadne, a bez jejíhož uplynutí se nasazení nepovažuje za hotové. Anglicky je to *bake time* nebo *observation window*.

**Rozhodnutí:** ponechat. „Okno“ jako časový úsek je v češtině zavedené a stojí i ve vlastní znalostní bázi – `Analytics/systems/ga4.md` má „30denní okno“, `Analytics/setup.md` „krátké okno rizika“. Termín tedy staví na tom, co už se používá, ne na výmyslu.

**Význam je navíc jednoznačný.** Prohlídka všech spojení se slovem „okno“ v obou repozitářích našla čtyři: kontextové, modální, úzké (rozměr obrazovky) a sledovací. Rozlišuje je přívlastek, což je táž obrana jako u „platební brány“ proti „blokující kontrole“.

**Zamítnuto – „bake time“:** zavedené anglicky, ale česky se neskloňuje a v běžném textu by trčelo. **Zamítnuto – „monitorovací okno“:** anglicismus navíc, aniž by cokoliv zpřesnil. **Zamítnuto – „období sledování po nasazení“:** přesné, ale ve větách „dokud okno neuplyne“ nebo „během okna se nic nemaže“ nepoužitelně dlouhé.

**Rozdíl proti termínům, které téhož dne padly:** „sondu“ i „tah“ by si čtenář vyložil jinak, než se myslí. „Sledovací okno“ znamená přesně to, co říká.

### 2026-09-14 – Termín „invariant“ se ponechává

Revize neustálených termínů se zastavila u „invariantu“ – podmínky o datech, která musí platit v každém okamžiku a kterou vynucuje databáze (`CHECK` omezení, unikátní index, cizí klíč). Není to validace vstupu ani kontrola za běhu: ty se dají obejít, invariant ne.

Stojí jako standard v `~/Context/Coding/modeling.md`, *Pojmenuj, co nesmí nastat, a braň tomu*, a odtud se na tu sekci odkazuje `Coding/architecture.md` (dvakrát, mimo jiné v seznamu toho, co platí i pro nástroj) a `Coding/quality.md` v argumentu proti zamockované databázi. V `kdojekde` je ve dvou komentářích u testů (`src/lib/__tests__/migrations.test.ts`, `supabase/tests/rls-hardening.test.ts`).

**Rozhodnutí:** ponechat. Je to zavedený odborný termín, a to v angličtině (*class invariant*, *loop invariant*, Design by Contract) i v češtině – v matematice, ve fyzice i v programování. Skloňuje se jako běžné české podstatné jméno mužského rodu, takže to není anglicismus ohnutý po česku. Padá tím jediné kritérium skillu: **neříká se tomu normálně jinak.**

**Doklad zavedenosti mimo doménu kódu je ve vlastních souborech:** `~/Projects/Olympiada/zadani/ao-2022-23-ab-3-kolo-zadani-teor.md:53` má kapitolu *Tisserandův invariant* a `reseni/ao-2024-25-ab-3-kolo-reseni-teor.md:541` mluví o *škálově invariantním spektru*. Jsou to zadání a řešení astronomické olympiády, tedy cizí text psaný bez mého přispění – právě proto je to doklad, a ne kruhový argument.

**Zamítnuto – „podmínka, která musí platit vždy“:** opis je delší a zároveň méně přesný. Neříká to, co je na invariantu podstatné – že ho vynucuje databáze, ne kázeň volajícího –, a splývá s validací vstupu, proti které se ta sekce vymezuje.

**Zamítnuto – „omezení“ (constraint):** omezení je **mechanismus, kterým se invariant vynutí**, ne invariant sám. Jeden invariant se dá vynutit `CHECK` omezením, parciálním indexem i cizím klíčem. Sloučit ta dvě slova by vyrobilo jedno jméno pro dvě věci – přesně to, co zakazuje *Jeden termín pro jednu věc* v `~/.claude/standards/rules.md`.

**Vědomě ponecháno v cizích souborech:** `~/Dev/mediowiki/w/extensions/SyntaxHighlight_GeSHi/` má `invariant` jako klíčové slovo jazyků D, Eiffel a GLSL ve vendor kódu, `~/Projects/Olympiada/` v zadáních a řešeních olympiády. Ani na jedno se nesahá – vendor kód a cizí text (`SKILL.md`, *Fáze 4*).

### 2026-10-05 – Termín „kotva“ se ponechává ve čtyřech zavedených významech

Revize 5. 10. 2026 rozložila „kotvu“ na asi deset významů a většinu nahradila (*prompt*, *referenční datum*, *anonymizovaný záznam*, *hledaný řetězec*, *další významy kotvy* výš). **Ponechává se tam, kde je slovo zavedené i česky:**

- **kotva odkazu** – `#fragment`, odkaz na nadpis uvnitř stránky; jediný význam, kterému uživatel rozuměl. Stojí v `~/.claude/standards/rules.md`, `structure.md`, `skills/links.py`, `skills/replace/` a testech odkazů v `~/.claude`, `~/Context` i eventoidu;
- **ukotvení vzoru** – regulární výraz nebo `case` navázaný na začátek řetězce (*regex anchor*; `skills/transcript/transcribe.sh`, `tests/test_hooks.py`);
- **cenová kotva** – psychologické ukotvení ceny, drahá varianta, vedle které ostatní vypadají rozumně (projekty `ai`, `byt`). Ne „pracovní kotva“ ve smyslu ceny, se kterou se počítá – ta je *pracovní cena*;
- **kotva v CSS anchor positioning** – prvek, ke kterému se váže popover (`score`); tak se ta vlastnost jmenuje (`anchor-name`).

**Kde starý tvar zůstává i v nahrazených významech:** `done.md` všech projektů (`kotvy N/N`), `~/Context/Archive/`, `Compose/_analysis/`, vendor CKEditor.
