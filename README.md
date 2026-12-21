# Konfigurace Claude Code

[![Kontroly](https://github.com/jantichy/claude/actions/workflows/verify.yml/badge.svg)](https://github.com/jantichy/claude/actions/workflows/verify.yml)

Tohle je moje osobní konfigurace [Claude Code](https://docs.claude.com/en/docs/claude-code), kterou tu sdílím pro inspiraci. Třeba tu najdete něco užitečného i pro vaši práci. Budu rád i za jakékoliv vaše nápady a připomínky, napište mi na e-mail [jantichy@jantichy.cz](mailto:jantichy@jantichy.cz)!

Co bych z celého repozitáře vypíchl, aby to neuteklo vaší pozornosti?

## Nastavení

### Nastavení

Konfigurace samotného Claude Code – co smí spustit bez ptaní a co mi průběžně ukazuje.

#### [`settings.json`](settings.json) – průběžně laděné permissions

Allowlist/denylist/asklist se snažím držet ve vyváženém poměru mezi bezpečností a plynulostí práce. Cíl je nemuset odklikávat každou trivialitu, ale zároveň nenechat bez kontroly moc bezpečnostních děr. Tohle je vždycky lavírování na hraně a občas tu jdu vědomě lehce za hranu – ve prospěch svého pohodlí a na úkor středně rizikových operací. Takže si to k sobě rozhodně nekopírujte bezhlavě, ale můžete to vzít čistě inspiračně pro porovnání s vlastním nastavením.

#### [`statusline.sh`](statusline/statusline.sh) – všechno podstatné na jednom řádku

Jednořádková status line se vším, co potřebuju průběžně vidět: adresář, model, zaplnění kontextu, čerpání 5hodinového a týdenního limitu se zbývajícím časem, výsledek poslední průběžné kontroly a stav Gitu včetně nepushnutých commitů. Čerpání ukazuje teploměrem, který mění barvu podle blízkosti limitu a sytějším odstínem zvýrazní, co jsem vyčerpal nad proporční tempo okna. Adresář i stav Gitu jsou klikací odkazy.

![Status line](statusline/statusline.png)

### Základní instrukce

Co Claude čte v každé session a v každém projektu: jak pracuje, jak se rozhoduje a jakými slovy o tom mluví.

#### [`CLAUDE.md`](CLAUDE.md) – hlavní soubor s instrukcemi

Na tomhle souboru je zajímavé hlavně to, že v něm skoro nic není. Většina instrukcí je rozdělená do dalších .md souborů. Všimněte si, že mezi nimi rozlišuju ty, které obsahují kritické body společné pro všechny projekty a mají se použít vždy, a ty, které se načtou, jen když je to podle situace potřeba. Šetří to kontextové okno.

#### [`standards/rules.md`](standards/rules.md) – struktura a pořádek pod kontrolou

Obecná pravidla práce napříč všemi projekty: jak se mnou Claude komunikuje, jak organizuje soubory a obsah, jak rozhoduje a kde končí rozsah zadání, jak zachází se změnami. Je tu i rámeček s životním cyklem projektu – od `/project` až po `/release` –, jehož podrobnosti drží [`standards/lifecycle.md`](standards/lifecycle.md). Jde do každé session, takže drží jen pravidla bez dokladů a zdůvodnění – velikost mu hlídá test a co platí jen při určité činnosti, leží ve vedlejších souborech níž.

#### [`standards/ptydepe.md`](standards/ptydepe.md) – termíny, které znamenají to, co si myslíme

Claude si zvykne na slovo, které v konverzaci padlo jednou a třeba omylem, a začne ho používat napříč projekty, jako by to byl zavedený pojem. Tenhle soubor je proti tomu: tabulka, co se místo čeho používá a v jakém rozsahu. Nejcennější je vždycky ten rozsah – termín se nejčastěji nekazí tím, že by se přejmenoval, ale tím, že se tiše rozšíří na příbuznou věc. Je to schválně jen tabulka: soubor se načítá do každé session, takže důvody a historie náhrad leží stranou, u skillu `/ptydepe`. Od 19. 12. 2026 běží pokus, jestli je pořád potřeba – import je vypnutý a po třech týdnech se měří, jestli se nezavedené termíny vrátily (`docs/decisions.md`).

#### [`standards/evidence.md`](standards/evidence.md) – měřit tak, aby výsledek něco rozhodl

Pravidla pro chvíle, kdy se něco zjišťuje z dat nebo se hledá příčina chyby: předem vypsat, co který výsledek rozhodne, u každé vyloučené možnosti zapsat, jak pevně je vyloučená a co ji otevře znovu, a než se odpoví z dat, ověřit, že v nich ptaná věc vůbec je. Načítá se, jen když se měří, dotazuje do dat nebo ladí, ne do každé session.

#### [`standards/claims.md`](standards/claims.md) – odkaz z webu není doklad

Odkaz, který přinese agent z webu, bere jako tvrzení, dokud skript `skills/sources.py` nepřečte stránku a nenajde na ní citovaný úryvek – agent si umí vymyslet věrohodnou citaci i adresu. U každého tvrzení pak stojí, jestli je změřené, doložené, nebo jen úsudek. Načítá se, jen když se tvrzení z webu zapisuje nebo předává v odpovědi; dřív bylo součástí `evidence.md`, ale kdo ladí chybu, ověřování webu nepotřebuje, a naopak.

#### [`standards/delegation.md`](standards/delegation.md) – kdy a jak pouštět agenty

Jak zadat subagenta, co po něm chtít zpátky a na jakém modelu a effortu ho pustit: na návrhu a na ověřování nálezů se nešetří, mechanický sběr jede levně, a **levný model se vyplatí jen tam, kde se jeho chyba pozná levně**. Načítá se před pouštěním agenta; v každé session platí jen zákaz dělat mechanickou práci v hlavním vlákně.

### Struktura projektu

Jak je práce uspořádaná – kde který soubor leží, jak se rozdělaná větev promítne na disk a jak pak vypadá historie.

#### [`standards/structure.md`](standards/structure.md) – každý projekt vypadá uvnitř stejně

Konvence, kterou drží každý můj projekt: co je v `CLAUDE.md`, co v `README.md` a co v `docs/` – tedy kam patří úkol, kam nezávazný nápad, kam rozhodnutí i s variantami, které jsem zavrhl, a kam záznam o hotové práci. Díky ní se dá vejít do libovolného projektu a hned vědět, kde co hledat – a vědí to i skilly, kterých do těch souborů zapisuje půl tuctu. Zakládá ji `/project`, čte ji většina ostatních.

#### [`standards/product.md`](standards/product.md) – dokumenty, ze kterých se staví produkt

Co smí stát v zadání, návrhu řešení, implementačním plánu a produktových podkladech – poptávce, konkurenci, rizicích, scénářích, glosáři, ceníku a poznatcích z provozu. Je oddělený od [`structure.md`](standards/structure.md), protože se ho týkají jen projekty, ve kterých se něco staví, a čtou ho jen skilly, které tyhle dokumenty píšou.

#### [`standards/worktree.md`](standards/worktree.md) – několik rozdělaných věcí vedle sebe

Pravidla uspořádání, ve kterém má každá rozdělaná větev vlastní adresář na disku, takže nad projektem může běžet několik session naráz, aniž si přepisují soubory. Popisuje, co kde leží, jak se větev zakládá, proč se v hlavním adresáři nepracuje a proč v kořeni takového projektu přestane fungovat git. Zapnout a zrušit to umí [`/worktree`](skills/worktree/), ale samotná pravidla jsou tady – čte je totiž i příprava a většina ostatních skillů, tedy i ten, kdo `/worktree` nainstalovaný nemá.

#### [`githooks/`](githooks/) – historie main jako jeden řádek na větev, nová větev rovnou s `.env`, žádný klient ve veřejném repozitáři a žádné tajemství v pushi

`commit-msg` nad hlavní větví odmítne výchozí zprávu `Merge branch 'feat/payments'` a vyžádá si shrnutí odvedené práce, takže `git log --first-parent` ukazuje každou zamergovanou větev jako jeden řádek, který něco říká; aktualizace rozdělané větve ani merge po `git pull` mu nepřekážejí. `post-checkout` při založení větve ve worktree layoutu převezme z `main/` lokální stav mimo git – `.env` nasymlinkuje, `.env.local` zkopíruje kvůli vlastnímu portu a `node_modules/` naklonuje –, protože Claude to sám nesmí: ochrana tajemství mu zakazuje sahat na cestu `.env`, i jen odkazem. `pre-push` zastaví push do veřejného repozitáře na GitHubu, který nese jméno klienta – v obsahu, cestě souboru i popisu commitu; jména si bere za běhu ze soukromých zdrojů mimo repozitář, takže v něm žádné neleží. Týž hook v každém repozitáři pustí gitleaks nad pushovanými commity, takže tajemství zastaví dřív, než opustí stroj. Všechny tři jsou nasazené globálně přes `core.hooksPath`, takže platí ve všech repozitářích na stroji, a všechny zavolají i lokální hook projektu, který by tím jinak vypadl.

#### [`tools/lock.zsh`](tools/lock.zsh) – šifrovaný klient odemčený jen na dobu práce

Funkce `unlock` a `lock` pro zsh. Každý citlivý klient je šifrovaný obraz disku `<klient>.sparsebundle` (Disk Utility, Obraz dynamického balíku), třeba v `~/Clients`. `unlock demo` ho v aktuální složce najde i podle začátku jména a bez ohledu na velikost písmen, připojí vedle obrazu do složky `<klient>` – heslo si řekne v Terminálu, agentovi bez terminálu otevře macOS okno – a přesune vás do ní; nešifrovaného klienta ohlásí jako nešifrovaného. `lock` uvnitř klienta, i z jeho podsložky, vystoupí o patro výš a klienta zamkne: složka zmizí, takže zamčený klient nenechá ani prázdnou složku, do které by se dalo psát nešifrovaně. Dokud v klientovi běží session Clauda nebo je v něm otevřený soubor, `lock` ho neodpojí a řekne, že v něm něco běží. Tab doplňuje jména klientů. **Heslo k obrazu neukládejte do Klíčenky** – s ním obraz odemkne i agent, bez jediného dotazu. Načítá se z `~/.zshrc` řádkem `source ~/.claude/tools/lock.zsh`.

### Testy a bezpečnost

Vrstvy, které něco vynucují za mě: spouštějí se samy a nezávisí na tom, jestli si na ně Claude vzpomene – a k tomu mapa toho, čím se dají obejít.

#### [`verify.sh`](hooks/verify.sh) – nad rozbitým projektem se práce neuzavře

`Stop` hook, který před ukončením odpovědi spustí typecheck, lint a testy, a když něco padá, **nepustí Clauda skončit** – dostane zpátky výstup a musí to dořešit. Rozliší přitom nalezenou chybu od kroku, který vůbec nejde spustit, i od kontraktu, co se nedá přečíst, ať se nespuštěná kontrola nevydává za „prošlo všechno“. O projektu sám nic neví: přečte si sekci `## Kontrakt příkazů` v jeho `CLAUDE.md` a spustí, co tam stojí, takže se registruje jednou globálně a v projektu bez kontraktu neudělá nic. Ten kontrakt je ale kód ležící v repozitáři, takže v něm hook nespustí nic, dokud pro něj nevydám souhlas – spustí ho Claude a Claude Code se mě na něj zeptá dialogem. Souhlas patří repozitáři: změna kontraktu ho nezneplatní, cizí repozitář naklonovaný na tutéž cestu ano. Týž skript s přepínačem `--format` běží i jako `PostToolUse` hook: po každé editaci pustí nad upraveným souborem formátovač z klíče `format`, pod stejným souhlasem, takže diff nenese stylový šum.

#### [`tests/`](tests/) – testy nad konfigurací, ne nad kódem

Testy nad textem, který nikdo nespouští, a nad vrstvami, které tu něco doopravdy vynucují: hlídají režim popsaný v těle skillu a chybějící v jeho hlavičce, odkaz na soubor nebo sekci, co mezitím zmizela, skill bez README – a k tomu průběžnou kontrolu, oba git hooky, status line a CI, kde tichá regrese stojí nejvíc. Zvlášť pak skripty skillů tam, kde hrozí ztráta dat. Běží v průběžné kontrole po každé odpovědi, jen na standardní knihovně Pythonu a bez instalace; tytéž příkazy pouští i [GitHub Actions](.github/workflows/verify.yml), protože lokální kontrolu obejde commit z jiného stroje, z GUI nebo cizí fork.

#### [`git-guard.py`](hooks/git-guard.py) – nevratný příkaz zastavený dřív, než se spustí

`PreToolUse` hook, který čte celý příkaz, ne jeho začátek. Seznam zakázaných příkazů v `settings.json` totiž porovnává jen prefix, takže `git push --force` zachytí, kdežto `git push origin main --force` projde – a to je tvar, který člověk napíše častěji. Aliasy si rozbalí z konfigurace gitu, takže vlastní zkratka hook neobejde. Zastavuje to, po čem práci nejde vrátit: přepsání vzdálené historie, zahození necommitnutých změn, smazání větve, reflogu nebo stashe, úklid netrackovaných souborů a `gc --prune`. Suchý běh propouští. Zápis přes `gh api`, který by dal soubor na GitHub mimo kontroly před pushem, nezastaví, ale předloží ke schválení; čtení se neptá.

#### [`secret-guard.py`](hooks/secret-guard.py) – tajemství se nedostane do konverzace přes shell

`PreToolUse` hook, který zastaví příkaz čtoucí soubor s tajemstvím – `. ./.env`, `grep KEY .env`, `cat`, `cp` i kód předaný Pythonu. Zákaz čtení `.env` v `settings.json` totiž zastaví jen nástroj na čtení souborů a pár příkazů shellu, které Claude Code rozpozná (`cat`, `head`, `tail`, `sed`, `tee`); ostatní kolem něj procházely, takže se klíč mohl objevit v konverzaci třeba v chybové hlášce. Seznam tajemství si bere z týchž zákazů, takže se drží na jednom místě. Zmínku o `.env` v dokumentaci nebo ve zprávě commitu propustí, stejně jako ověření, že soubor existuje; tajemství, které úkol opravdu potřebuje, spustí člověk sám. Jedinou výjimkou je [`envkeys.py`](hooks/envkeys.py), který ze souboru vypíše jen jména klíčů a jestli jsou prázdné, zástupné, nebo vyplněné – hlášku hooku na něj odkáže, takže model nestojí před slepou zdí.

#### [`findings-guard.py`](hooks/findings-guard.py) – otázka na nález vždycky řekne, kolikátá je

`PreToolUse` hook nad dialogem s otázkou. Pozná otázku na jeden nález nebo položku podle voleb, které se nikde jinde nenabízejí (*Neopravovat*, *Zapsat do backlogu*, *Bezpředmětné*), a zastaví ji, když se v záhlaví nejmenuje `Nález 3/7` nebo `Položka 3/7`. Pravidlo stálo v textu skillů a session ho přesto minula: do záhlaví dala název tématu a člověk ztratil přehled, kolik otázek ho ještě čeká. Jiné otázky – na rozsah běhu, výběr výstupů – propustí.

#### [`handoff.py`](hooks/handoff.py) – nový začátek nabídnutý včas, ne podle dojmu

`UserPromptSubmit` hook, který při každé zprávě změří z transcriptu velikost kontextu a počet volání nástrojů a nad prahem řekne modelu, že má nabídnout úklid a novou session. Model velikost kontextu sám nevidí – ukazuje ji jen status line člověku –, takže práh dřív odhadoval z dojmu a ozval se o celé pásmo pozdě. Pod prahem mlčí, nad každým se ozve jednou; subagenty nepočítá a po kompaktaci měří od začátku.

#### [`workdir.py`](hooks/workdir.py) – po `/clear` se pokračuje ve větvi, kde se pracovalo

`/clear` vrátí session do adresáře, ve kterém se `claude` spustil, takže když se mezitím přesunula do worktree větve, nová session o ní neví a status line ukazuje kořen projektu. Hook si po každé odpovědi uloží pracovní adresář pro danou záložku terminálu a po `/clear` ho nové session připomene: nezačíná-li první zpráva zjevně jiné téma, má se tam Claude prvním příkazem přepnout. Sám adresář změnit neumí – to hooky nedokážou –, takže přepnutí dělá model.

#### [`standards/bypass.md`](standards/bypass.md) – čím se dají obejít vlastní kontroly

Mapa známého povrchu: u každé vrstvy, která tu něco vynucuje – průběžná kontrola, oba git hooky, CI, permission systém, status line –, stojí čím se dá obejít, co to chytí a co je vědomě přijaté riziko. Většina řádků je „accepted“ a u každého je důvod. Zákaz se totiž dá obejít i dodržet a nikde po tom nezůstane stopa, kdežto katalog se dá přečíst a rozporovat. Kompletnost hlídá test, který seznam vrstev čte z disku, takže nová vrstva bez řádku shodí testy.

## Skilly

První skupina provází každou session od začátku po konec. Další dvě tvoří životní cyklus projektu a stojí v pořadí, ve kterém se pouštějí. Zbytek se pouští podle potřeby, nezávisle na fázi projektu, a uvnitř své skupiny stojí abecedně.

### Začátek a konec session

Čím session začíná a čím končí. Na začátku si vyberete, s čím pokračovat, nebo navážete na přerušenou práci; na konci napíšete jen jeden ze dvou příkazů podle toho, jak práce stojí – úklid session v sobě mají oba, takže řetěz, co má jít před čím, si pamatovat nemusíte. Stojí tu v tomhle pořadí, ne abecedně, a do životního cyklu nepatří – pouštějí se podle toho, jak session končí, ne podle fáze projektu.

#### [`/next`](skills/next/) – s čím pokračovat, když se k projektu vrátím

Na začátku session se nejdřív podívá, jestli předchozí session nepřerušila rozdělanou práci. Pokud ano, přejde do adresáře, kde leží, krátce shrne, kde se stojí, a rovnou pokračuje tím, co zápis z `/end` určil jako první krok – nic dalšího nesbírá, takže navázání je hned. Jinak posbírá všechno, co v projektu čeká – seznam úkolů, zbytek plánu, kola rozpracovaného návrhu, rozdělané větve, necommitnuté změny a aktualizace od Dependabotu, které se samy nesloučí –, vypíše zvlášť, na čem se právě pracuje v jiné session, nabídne pokračování v zapomenutých větvích, zbytek seřadí podle závislostí, u každého úkolu řekne, v čem spočívá a jak je velký, a nejaktuálnější mi nabídne k výběru. Po výběru se do toho rovnou pustí. Nahrazuje dlouhý prompt, který jsem psal do každé nové session.

#### [`/end`](skills/end/) – ať po mně zůstane čisto a jasno

Před opuštěním nebo zkompaktováním session přečte celou konverzaci – včetně části, kterou už compact vyhodil z kontextu – a zapíše všechno dohodnuté tam, kam to patří, i s důvody a zavrženými variantami. Pak hledá druhou věc: co v konverzaci zůstalo viset bez vypořádání, a probere to se mnou, dokud je koho se ptát. **Úplnost přitom měří, ne tvrdí:** transcript si nejdřív skriptem očistí od balastu, který je v něm z devíti desetin, vytáhne z něj seznam všech míst, kde jsem něco napsal, a u každého odškrtne, co se s tím stalo – v závěru pak stojí poměr, který jde ověřit, a vedle něj jmenovitě to, co se nepřečetlo. Všechno, co potřebuje moje rozhodnutí, projde jednou frontou podle váhy a nabídne, co dál. **Končím-li uprostřed rozdělané práce**, pozná to sám a zapíše do seznamu úkolů všechno, co nová session potřebuje, aby pokračovala, jako by ji nikdo nepřerušil: kde práce leží, co jí musí předcházet, co se už udělalo, každou zbývající položku i s kontextem, variantami a doporučením. Zápis přečte zpátky, ověří kontrolami projektu, commitne a doporučí novou session, ve které na něj `/next` rovnou naváže – nebo hotový prompt, který mi k tomu vypíše a já ho po vyčištění konverzace jen vložím. Stejný prompt dostanu i tam, kde z práce session vede zjevné pokračování.

#### [`/merge`](skills/merge/) – dokončení větve, ne jeden příkaz

„Přimerguj to“ vypadá jako jediný příkaz, ale je to postup, ve kterém se dá přijít o práci – nejčastěji tak, že se dvě větve rozejdou obsahově, ne textově, merge projde bez konfliktu a rozbitý stav vznikne poprvé až na hlavní větvi, kde na něm stojí všichni ostatní. Tenhle skill to dělá obráceně: hlavní větev nejdřív přihraje do té pracovní, tam nechá vyřešit konflikty a pustí kontroly projektu, a do hlavní pustí jen to, co prošlo. Pak slučuje se zprávou, která říká, co větev přinesla, a uklízí – ale až po ověřeném mergi, nikdy souběžně s ním. Úklid session přitom pustí sám na začátku, takže před ním `/end` psát nemusíte – a sám od sebe se nespustí nikdy.

### Kroky životního cyklu projektu

Kroky **osy** životního cyklu – ty, které něco tvoří: vyrobí soubor, kód nebo nasazení. Stojí tu v pořadí, ve kterém se pouštějí, od `/project` po `/evaluate`. Projít se nemusí celý – u drobné změny odpadá zadání i plán, u projektu bez kódu nasazení i vyhodnocení provozu.

#### [`/project`](skills/project/) – projekt nastavený na pár kliknutí

Zeptá se postupně na všechno, co se u nového projektu řeší pokaždé znovu – název, git a remote, uspořádání na disku, dokumentační strukturu, autocommit, typ projektu, spouštěcí příkazy, kontrolní vrstvy včetně CI, doménové checklisty – a rovnou to nastaví. Práci pro klienta drží pohromadě v jeho složce i s profilem klienta a fakturační dohodou, na ukázky i pro vymyšleného klienta. Umí založit i operativní projekt nad složkou vlastních dokumentů, ve které Claude bez pokynu nic nemění, do vašich poznámek píše jen to, co mu řeknete, a svoje postupy si vede ve vlastních souborech u témat. Umí i projekty, které už existují, a hlavně se k nim po čase vrátit: pozná svůj vlastní otisk a místo otázek projde projekt proti tomu, jak standardy vypadají dnes. Tím řeší nepříjemnou vlastnost celé téhle vrstvy – konfigurace se vyvíjí dál, ale projekt založený loni zůstane stát a sám o tom neřekne.

#### [`/discovery`](skills/discovery/) – co je venku, než začnete stavět

Nejdřív zjistí, jestli to má kdo chtít: kdo ten problém má, jak ho dnes řeší, co ho to stojí a čím je doložené, že ho chce řešit jinak – a skončí to verdiktem o dvou hodnotách, doklady oddělenými od dojmů. Pak teprve zjistí, do jakého světa produkt vstupuje: kdo to už dělá, co to umí a za kolik, čím to lidé řeší dneska, když na to nemají nástroj, a na co si u stávajících řešení stěžují. Z toho vytřídí, co produkt musí umět, aby ho někdo vzal vážně, a čím se dá odlišit – ale jen tak, aby to šlo doložit. K tomu sepíše registr rizik, ve kterém má každá položka povinné pole *co se kvůli tomu v produktu změní*. Běží před zadáním, aby to, co najde, mohlo zadání ještě změnit.

#### [`/specify`](skills/specify/) – z nápadu zadání, než se sáhne na kód

Vyptá se mě na záměr a udělá z něj `requirements.md` – dokument, který odpovídá na otázku *co stavíme a proč*, a k němu scénáře, glosář a ceník, vede-li je projekt. Jak se to postaví, nerozhoduje: hranici drží tvrdě, včetně testu, kam která věta patří – *změní se to, když vyměním databázi?* Ano → návrh, ne → sem. Dokud není zadání schválené, nesmí vzniknout ani řádek kódu, ani scaffold. A pozná, kdy se specifikace psát nemá, protože jde o změnu v existujícím kódu.

#### [`/architect`](skills/architect/) – rozhodnout, jak se to postaví

Ze schválených požadavků udělá návrh řešení – architekturu, data, stavy a přechody, rozhraní, user flow k uživatelským scénářům, cizí systémy, bezpečnostní model. **Není to jeden dokument, ale sada**, a nový přibývá jen tehdy, když odpovídá na otázku, na kterou žádný jiný neodpovídá. Větší záměr rozdělí na tematická kola, která jdou řešit i souběžně v samostatných větvích, a návrh nad celkem sešije až z jejich výsledku. Nemá režimy – ze stavu projektu sám pozná, co je na řadě, a než sáhne na první soubor, jednou větou to oznámí.

#### [`/breakdown`](skills/breakdown/) – ze zadání implementační plán

Vyrobí ze schváleného zadání `docs/plan.md` – seřazený seznam úkolů velikosti pár minut, kde každý má konkrétní soubory, hotový kód testu a příkaz, kterým se ověří, že je hotový. Plán se předkládá ke schválení, protože je to poslední levné místo, kde se dá otočit.

#### [`/implement`](skills/implement/) – odpracování plánu úkol po úkolu

Projde plán od začátku do konce, u každého úkolu test, kód, průběžná kontrola a commit. Umí navázat na rozdělaný plán a nevěří přitom zaškrtávátkům – ověří si v kódu, že odškrtnuté úkoly opravdu existují a procházejí. Nabídne tři režimy podle toho, jak často se do toho chci dívat.

#### [`/release`](skills/release/) – nasazení jako vědomý úkon, ne vedlejší efekt

Nasadí do produkce přes **oddělenou nasazovací větev**, takže `main` zůstane integrační a merge feature nic nenasazuje. Před nasazením projde kontroly, zvlášť řeší migrace dopředu kompatibilně a nikdy se nespustí sám. A tím nekončí: poslední fází je **sledovací okno** s konkrétním koncem, protože celá třída chyb se projeví až později. Dokud okno neuplyne a někdo ho výslovně neuzavře, nasazení není hotové.

#### [`/evaluate`](skills/evaluate/) – co provoz říká o hotové věci

Za pár týdnů po nasazení nikdo neví, jestli tu věc někdo používá, kde lidé odpadli, ani že si dvakrát napsali o totéž. Tenhle skill sebere čísla ze zdrojů, které projekt doopravdy má – databáze, logy, maily –, u každého poznatku zapíše, odkud se to ví a jak se to dá přepočítat, a **nepustí vás dřív, než se o každém rozhodne**: úkol, nápad, nebo vědomé „tohle dělat nebudeme“ i s důvodem. Najde přitom i to, co nespadlo, jako odmítnutou akci nebo vypršelý limit. Zjistí-li, že se neměří nic, je to jeho výsledek, ne selhání.

### Kontroly a úklid životního cyklu

Druhá vrstva téhož cyklu. Tyhle kroky nezvětšují rozsah práce, jen se starají o to, co už vzniklo – měří to a uklízejí to. Stojí v mezerách mezi kroky osy, některé z nich ve víc mezerách naráz, takže je nečtěte jako pokračování té řady.

#### [`/oponent`](skills/oponent/) – oponentura na to, co nejde otestovat

Pošle na hotový dokument agenty, kteří **nemají z naší session žádný kontext** a čtou jenom soubory, každého z jiného hlediska. V cyklu stojí třikrát – za průzkumem, za zadáním a za návrhem –, protože jinak ty vrstvy neměří nikdo: `/review` ověřuje kód proti specifikaci, ale samotnou specifikaci nikdo proti ničemu. Každou závažnou námitku pak dostane ověřovatel s jediným úkolem – **vyvrátit ji**.

#### [`/consolidate`](skills/consolidate/) – dluh, který vznikl postupným lepením

Návrh se vede po kolech a v každém se přidá sloupec nebo hodnota na případ, který zrovna vyplaval. Každý ten krok je ve své chvíli správný, dohromady z nich ale bývá řešení, které by při znalosti všech případů předem šlo nahradit jedním jednodušším. Skill proto jako jediný krok cyklu **čte historii, ne dnešní stav** – z dat narození rozhodnutí vyznačí shluky, navrhne alternativu a nechá ji zkusit vyvrátit, aby se z úklidu nestala regrese. Ptá se „bylo by to dnes navržené **jinak**?“, což je otázka, na kterou zní „ano“ i tam, kde není nic špatně, takže propadne každým jiným sítem.

#### [`/review`](skills/review/) – panel nezávislých pohledů na hotovou práci

Prověří hotovou práci před uzavřením ze tří stran: nejdřív nástroje projektu, pak paralelní panel agentů, kde každý má jediné hledisko – korektnost, bezpečnost, data a stavy, provoz a chyby, testy, agentní infrastruktura, moje doménové znalosti –, a nakonec ověřovatele, jehož úkolem je nález **vyvrátit**. Co ověření nepřežije, se mi vůbec nezobrazí.

#### [`/consistency`](skills/consistency/) – skill proti bordelu v projektu

Audit vnitřní konzistence: protichůdné instrukce, duplicity, zapomenuté zbytky po smazaných částech, mrtvý kód, rozejití mezi vrstvami, podřízený soubor s pravidly, ke kterému se Claude v jeho situaci nedostane. O sporných se mnou mluví jednu po druhé a teprve pak všechno včetně jednoznačných oprav zapracuje sám, zatímco já dělám něco jiného. A pamatuje si, co jsem rozhodl neopravovat – jen do chvíle, než se ten kód změní.

#### [`/attack`](skills/attack/) – zkusit aplikaci rozbít

Zvedne aplikaci lokálně a pošle na ni agenty, kteří ji zkouší rozbít – každý s jedním vektorem: nesmyslné vstupy, přeskočené a zopakované kroky, cizí ID v adrese, mezní data, výpadek sítě uprostřed odesílání. Na rozdíl od `/review`, který kód čte, tenhle ho spouští. Každý nález musí mít reprodukční postup a každá oprava regresní test; útočí se výhradně na lokální instanci nad testovacími daty, a že tomu tak opravdu je, se dokládá příkazem, ne slibem.

### Podklady, znalost a texty

Jeden proud od přijatého souboru k hotovému textu: co se má stáhnout, jde do fronty, co přijde, se zařadí, nahrávka se přepíše, přepis se rozpustí do znalostní báze a z ní se pak píše.

#### [`/compose`](skills/compose/) – texty, co znějí jako já

Napíše článek, post na sociální sítě nebo vlákno mým hlasem a stylem – ne obecnou AI-češtinou. Táhne to ze znalostní báze mého psaní a k tématu si dohledá nejpodobnější texty z archivu jako živé vzory. Tu bázi umí i postavit: `collect` provede posbíráním všeho, co člověk kdy napsal – exporty ze sociálních sítí, články z webů, zálohy po webech, které už nestojí –, a `profile` z toho vydestiluje popis hlasu a později ho doplňuje o to, co přibylo. Moje názory a pointy si ale nikdy nevymýšlí, ty musím dodat sám.

#### [`/deck`](skills/deck/) – prezentace z Markdownu ve vlastní šabloně

Napíše nebo upraví prezentaci k přednášce, školení nebo webináři z toho, co o tématu vím a jak ho učím, a sestaví z ní PowerPoint v mé šabloně – vzhled se nekreslí od nuly, ale skládá ze vzorových slajdů šablony, takže písma, okraje i barvy sedí. Prezentace žije jako obyčejný textový soubor s nadpisy, odrážkami a poznámkami řečníka; po každé úpravě se z něj PowerPoint sestaví znovu, vykreslí se náhledy a skill na nich sám zkontroluje přetékající text, kontrast a to, jestli slajd obstojí i před publikem, které zrovna neposlouchá. Co v podkladech chybí, si nedomýšlí – nechá to v poznámkách k dohledání.

#### [`/depot`](skills/depot/) – stažený soubor doputuje tam, kam patří, a rovnou se zpracuje

Řeknu mu soubor, celou dávku, nebo jen zdroj jako Downloads, u kterého si pamatuje, kam minule došel – a on pozná, o jaký podklad jde, uloží ho na správné místo pod správným názvem a hned spustí, co po tom má následovat – přepis nahrávky, vytěžení do knowledge base, zápis do evidence. Rozsah je přesně to, co zadám: neuklízí okolí, nic nepřepíše a při kolizi se zeptá místo toho, aby přilepil `(1)`. Konkrétní pravidla, co kam patří, v tomhle repozitáři nejsou – skill je jen rámec a tabulku si čte z mojí privátní knowledge base.

#### [`/download`](skills/download/) – složka z Google Drive do fronty ke stažení jedním příkazem

Dám mu odkaz na složku na Google Drive nebo na libovolný soubor a on z toho udělá řádky v seznamu, který na pozadí stahuje můj nástroj clockwork – každý soubor zvlášť, i z podsložek, pod nadpisem cílové složky v Downloads a seřazené tak, jak je čte člověk. Co už ve frontě je, nepřidá podruhé, ani když je to tentýž soubor v jiném tvaru odkazu, a dokumenty Google, které jako soubor stáhnout nejdou, jen vypíše. Sám nic nestahuje a stažené nezařazuje – na to je `/depot`.

#### [`/learn`](skills/learn/) – nová znalost dovnitř té staré, ne vedle ní

Vezme přepis školení, článek, poznámky, ale i rovnou nahrávku, obrázek nebo PDF a zapracuje je do mojí knihovny know-how – rozebere zdroj na jednotlivé poznatky a rozpustí je na místa, kam patří, klidně i s přestavbou textu kolem. Rozliší přitom skutečný rozpor od toho, že jsem na školení něco jen řekl jednodušeji, a ptá se opravdu jen tam, kde neví. Metodiku přepisuje volně, ručně psané texty jen doplňuje a doslovných přetisků se nedotkne.

#### [`/proofread`](skills/proofread/) – korektura, po které je text lepší, ne jen bez chyb

Dám mu soubor, Google Doc, stránku nebo vložený text, česky nebo anglicky, a on z něj udělá lepší text – nejen opraví překlepy, čárky a typografii, ale podívá se i na stavbu, pořadí, ve kterém se text rozvíjí, a styl; u angličtiny hledá czenglish a místa, která by rodilý mluvčí řekl jinak. Co má jedinou správnou podobu, opraví sám, menší stylistické úpravy mi předloží ke schválení naráz a větší přepisy po jednom s variantami – do dokumentu Wordu to všechno rovnou zapíše jako revize a komentáře –, takže mi nepřepíše hlas ani záměrnou ukázku chyby. Fakta, čísla a citace nechá na pokoji a po zápisu ověří, že se žádné neztratilo; věcně podezřelá tvrzení nechá přečíst odborníkem na téma a zeptá se na ně. Pravidla si čte z mojí privátní znalostní báze o psaní, sám žádná nenese.

#### [`/transcript`](skills/transcript/) – nahrávky na přepis a chytré shrnutí

Ze zvukových i obrazových nahrávek udělá čitelný přepis a strukturované shrnutí se soupisem domluv a úkolů na konci; na vyžádání rozliší i mluvčí, takže úkoly mají majitele. Přepis běží **lokálně a offline**, takže nahrávka neopustí můj počítač. Než začne, podstrčí rozpoznávači jména a názvy, které v nahrávce padnou – ta pak nekomolí lidi ani firmy. Leží-li v adresáři víc souborů, zeptá se, jestli to není **jedna schůzka rozřezaná na části** – diktafon se zastavil, spadl hovor –, a spojí ji ještě před přepisem: vznikne jeden souvislý přepis a jedno rozlišení mluvčích místo několika oddělených, mezi kterými by se stejní lidé nedali spárovat. A když se rozpoznávač uprostřed dlouhé nahrávky zakousne, umí ji dopřepsat po úsecích: problémový kus přeskočí a o zbytek nepřijdu.

### Klientská práce

Skilly, jejichž výstup míří ven ke klientovi. Opírají se o soukromé znalosti a evidence, které v repozitáři nejsou.

#### [`/audit`](skills/audit/) – audit cizího webu proti mojí vlastní metodice

Zaudituje cizí web v zadané oblasti – analytiku, SEO, použitelnost, přístupnost – proti postupu a katalogu typických nálezů, které mám sepsané ve své znalostní bázi. Web opravdu spustí a projde, práci rozdělí několika nezávislým pohledům a každý nález pak nechá někoho jiného zkusit vyvrátit opakovaným průchodem, takže ven jde jen to, co obstálo. Sám žádnou odbornou znalost nenese.

#### [`/invoicing`](skills/invoicing/) – faktury na konci měsíce bez ručního sčítání

Sečte hodiny z timetrackingu po klientech, ukáže mi, co napočítal a co je mu podezřelé, vystaví faktury a nechá v mailu rozepsaný draft s fakturou a výkazem hodin v příloze. **Odeslat ho musím vždycky já** – tvrdá stopka, která platí i tehdy, když ho o odeslání sám uprostřed běhu poprosím. Umí i opačný směr: dohledat čas, který jsem si zapomněl natrackovat. Sazby a dohody s klienty v tomhle repozitáři nejsou, skill je jen rámec.

#### [`/legal`](skills/legal/) – připomínky ke smlouvě za jednu stranu, ne za obě

Posoudí smlouvu, NDA nebo obchodní podmínky **výslovně za mou stranu**. Pošle na text několik nezávislých posuzovatelů, mezi nimi advokáta protistrany, který předpoví, co protistrana napadne a odmítne. Každou závažnou námitku nechá vyvrátit, u zákona proti doslovnému znění předpisu. Projde ji se mnou a teprve pak připraví revize do Wordu pod mým jménem, interní soubor s mými mezemi a koncept mailu, který neprozradí, kam jsem ochoten ustoupit. Když protistrana smlouvu vrátí, porovná ji s odeslanou verzí a chytí i změny provedené potichu. Není to posudek advokáta a nic neodesílá.

#### [`/report`](skills/report/) – data do jednoho souboru, co jde poslat komukoliv

Z exportu z GA4, CSV nebo výsledku dotazu do BigQuery udělá jeden interaktivní HTML soubor, který jde otevřít dvojklikem odkudkoliv: žádné CDN, aby fungoval offline i za pět let, a datum vygenerování zapsané natvrdo. Než ho pustí ven, projde hotový soubor na osobní údaje a na přístupové údaje, které do reportu protečou samy z výpočetního skriptu nebo ze screenshotu administrace.

#### [`/serviceaccount`](skills/serviceaccount/) – strojový přístup ke klientským systémům

Připraví service account pro přístup do klientské analytiky nebo Tag Manageru: odvodí z rozpracovaného projektu, o koho jde, poskládá jméno podle konvence tak, aby z něj byl vidět rozsah přístupu, a sepíše žádost o oprávnění pro klienta. Řeší past, kterou je snadné přehlédnout – jméno účtu je neměnné, takže oprava znamená znovu obtěžovat klienta.

### Práce v projektu

Sahají na projekt, ale nestojí v jeho životním cyklu – hromadné přejmenování, mapa modelu, vysvětlení nejasné otázky, situace, na které se v návrhu zapomnělo, i dva přepínače uspořádání.

#### [`/autocommit`](skills/autocommit/) – každá změna hned do Gitu

Zapne pro daný projekt režim, kdy Claude po každém logickém celku automaticky commituje, a pokud je nastavený remote, taky pushuje. Nehodí se do všech projektů, ale tam, kde mám hromadu rychlých iterací, mi to šetří desítky až stovky commit instrukcí za den.

#### [`/autopilot`](skills/autopilot/) – práce, která na mě nečeká, se udělá beze mě

Z úkolů projektu vybere jen ty, ke kterým mě Claude nepotřebuje – žádné rozhodování mezi variantami, žádné přístupy ani texty mým hlasem, nic nevratného – a odpracuje je jeden po druhém celé až po commit a push, bez jediné otázky. Narazí-li uprostřed na rozhodnutí, vrátí rozdělanou změnu a otázku i s variantami zapíše k úkolu. Po každém úkolu si změří délku session, a když se kontext naplní, dokončí rozdělaný úkol a řekne, jak pokračovat v nové session. Nahrazuje dlouhý prompt „pracuj beze mě a ber jen to, co zvládneš sám“, který jsem psal pořád dokola.

#### [`/diagram`](skills/diagram/) – datový model jako mapa, na kterou se dá kliknout

Z dokumentace navrženého modelu nakreslí interaktivní stránku: ER diagram všech tabulek, ve kterém po kliknutí vidím popis entity, vazby, sloupce a constrainty, a stavový prostor s přechody mezi stavy. Žije jako soukromý artefakt a při dalším zavolání se překreslí na stejném odkazu, klidně z jiné rozdělané větve. Nekreslí nic, co v dokumentaci není, a do projektu nezapisuje.

#### [`/explain`](skills/explain/) – když Claude mluví v náznacích

Když se mě Claude na něco ptá a já nerozumím, protože odkazuje na nález, který jsem neviděl, používá zkratku nebo nabízí „variantu A, nebo B“ bez popisu, stačí napsat `/explain`. Řekne to znovu v jednom až dvou odstavcích: čeho se věc týká, jak je to dnes a proč to nestačí, to všechno na jednom konkrétním příběhu z projektu, na kterém přehraje i každou variantu, a pak otázku položí znovu.

#### [`/replace`](skills/replace/) – přejmenovat něco a fakt všude

Přejmenuje pojem napříč projektem včetně **odvozených tvarů** a české skloňované varianty, kterou grep na základní tvar nenajde. Sahá i na názvy souborů a adresářů, přesouvá přes `git mv`, ať se neztratí historie, a hlídá pořadí – delší tvary před kratšími. Povinný poslední krok je kontrolní průchod na starý tvar, který musí vrátit nulu.

#### [`/scenarios`](skills/scenarios/) – situace, na které se v návrhu zapomnělo

Projde konverzace nad projektem, které se od minule nevytěžily, a doplní z nich, co chybí v uživatelských scénářích – většinou průběh v řešení už zapsaného scénáře, výjimečně scénář nový. Řeší tichou vadu, která vzniká při každém kole návrhu: rozhodne se, jak se má systém v nějaké situaci chovat, zapíše se to do modelu – a do scénářů to nikdo nedopíše. Seznam situací pak vypadá úplně a není, takže se proti němu nedá ověřit, co nový návrh rozbil.

#### [`/worktree`](skills/worktree/) – každá rozdělaná větev ve vlastním adresáři

Přepne projekt do uspořádání, kde má každá rozdělaná větev vlastní adresář, takže nad ním může běžet několik session naráz, aniž si přepisují soubory. Umí to i zpátky. Přeskládává `.git`, tedy to nejcitlivější v repozitáři – proto nejdřív zálohuje, na konci porovná a smaže zálohu, teprve když porovnání vyjde. Pravidla, jak se v takovém projektu pracuje, si nainstaluje rovnou do něj, takže platí od začátku každé session, aniž ho člověk volá.

### Údržba konfigurační vrstvy

Skilly, jejichž předmětem není projekt, ale práce s Claudem sama: tenhle repozitář, slovník sdílený napříč všemi projekty, instrukce, které se do každé session načítají, a čas, který s Claudem trávím.

#### [`/clauding`](skills/clauding/) – kolik času doopravdy trávím v Claude Code

Spočítá z toho, co Claude Code zapisuje na disk, kolik hodin jsem v něm strávil, a vypíše to po dnech, týdnech nebo měsících se součtem, průměrem na kalendářní i na pracovní den, kolika rozhodnutími, přerušeními a zamítnutími mě to stálo, počtem commitů a napsaných znaků, kolikrát jsem spustil který skill, včetně těch, které pouští jiný skill, a kolik času jsem strávil v kterém projektu i s tím, kolik projektů a sessions mám rozdělaných naráz, každou tabulku se součtovým řádkem, a na konec přidá zajímavosti jako hotové věty ke sdílení, například na LinkedIn, s rekordy jako nejdelší den i s hříčkami. Souběžná okna nesčítá, čekání na Claudovu práci počítá a odchod od rozdělané session ne; starší období, ze kterého se podrobné záznamy smazaly, dopočítá z promptů koeficientem změřeným na novějších datech a výslovně ho označí jako odhad.

#### [`/package`](skills/package/) – skill, který se dá dát do ruky komukoliv

Z vlastního skillu, několika skillů nebo kusu znalostní báze udělá jeden samostatný balíček, který se pošle nebo dá na flashku, a příjemcův Claude si ho nainstaluje podle přiloženého návodu. Dohledá všechno, na co soubory odkazují: co skill čte celé, přibalí, větu ze sdíleného pravidla vepíše rovnou do skillu a odkaz na něco, co příjemce mít nebude, smaže tak, aby text dával smysl. Odstraní moje cesty, jméno a odkazy na můj styl psaní, sporné věci nechá schválit, a protože jsou všechny odkazy relativní, rozhodne příjemce sám, kam co uloží. Návod počítá s Windows, macOS i Linuxem a balíček na konci přečte cizíma očima.

#### [`/ptydepe`](skills/ptydepe/) – slova, kterým rozumíme jenom my dva

Claude si z konverzace odnese slovo, které jsem použil jednou a třeba omylem, a začne ho používat jako zavedený pojem – napříč projekty, v dokumentaci, v názvech souborů. Tenhle skill takové termíny vyhledá, projedná se mnou jeden po druhém, a co odsouhlasím, nahradí ve všech repozitářích naráz. Skončit umí i tím, že se v textech nic nepřepíše – slovo je běžná čeština a **ponechá se**, nebo se používá český protějšek a to cizí se **zakáže preventivně**, ať se nezačne zavádět. Dohodnuté náhrady pak drží [`standards/ptydepe.md`](standards/ptydepe.md), takže se totéž slovo neotevírá za měsíc znovu.

#### [`/skill`](skills/skill/) – skilly, které se samy udržují

Zakládá nové skilly proti normě, vytěží skill z rozdělané konverzace, **prožene existující skilly revizí** a umí skill i zrušit včetně všech stop. Revize je ten důvod, proč vznikl: norma se posouvá dál, ale hotové skilly zůstanou stát a samy o tom neřeknou. Klade přitom otázku, kterou nepoloží nikdo jiný – *nevzniklo mezitím něco, co tenhle skill dělá ručně?*

#### [`/slim`](skills/slim/) – instrukce, které se nenafukují

Změří všechno, co se načítá do každé session – `CLAUDE.md` a jeho importy –, i soubory, které si čte skoro každá práce, a zmenší to: pravidla, která platí jen při určité práci, přesune do souborů pro ty, kdo je potřebují, zbytek zredukuje na jádro, škrtne doklady, rozvláčná zdůvodnění a duplicity mezi soubory, které se načítají spolu, navrhne zrušit pravidla, která nic nerozhodují, a hlavně ta, kvůli kterým soubory bobtnají. Sporné zásahy předloží po jednom, provede je napříč repozitáři včetně odkazů a nakonec nechá nezávislého čtenáře hledat pravidlo, které se po cestě ztratilo.

### Instrukce ke skillům

Normy a sdílené texty, ze kterých skilly čerpají – načítají se až ve chvíli, kdy je nějaký skill potřebuje.

#### [`standards/lifecycle.md`](standards/lifecycle.md) – co je čí krok

Životní cyklus projektu podrobně: co který krok dělá, co po něm platí a proč stojí zrovna v tom pořadí. Hlídá hlavně to, aby si dva kroky nedělaly tutéž práci – u věci, kterou kontrolují tři, ji nakonec neudělá pořádně žádný. Načítá se, až když se v některém kroku opravdu stojí; v `standards/rules.md` zůstal rámeček s pořadím a pravidla, která platí i mimo cyklus.

#### [`skills/skills.md`](skills/skills.md) – norma, jak vypadá skill

Norma tvaru vlastních skillů: kdy skill vůbec zakládat a kdy to patří jinam, co musí být v hlavičce, jaké sekce a v jakém pořadí, jak dlouhý smí být, jak se vybírá model a typ agenta a co musí mít obě README. Stojí na pravidle **skládej, nepiš znovu** – než napíšeš krok, zjisti, jestli ho neumí vestavěný skill, plugin nebo hook, a jestli ho nejde jen obalit tak, aby se ta implementace dala později vyměnit beze změny volání.

#### [`skills/preflight.md`](skills/preflight.md) – společný začátek běhu

Kořen projektu, worktree layout, co se čte z projektového `CLAUDE.md`, stav pracovního stromu a průběžná kontrola; rozsah změn na větvi si skill, který ho potřebuje, načte zvlášť ze `skills/scope.md`. Čtrnáct skillů to mělo každý svoje, což je nejhrubší porušení „single source of truth“, jakého jsem se v téhle konfiguraci dopustil. Teď je to sepsané na jednom místě a skill si má psát jen svoje odchylky. Převedená je celá sada a nové skilly vznikají rovnou podle normy. Výčet, kdo je kde, tady schválně není: rozešel by se po každém dalším převodu.

#### [`skills/scope.md`](skills/scope.md) – co se na větvi změnilo

Skilly, které prověřují jen změny, musí určit rozsah stejně: proti bodu, ve kterém větev vznikla, včetně necommitnutých změn, s varováním, když hlavní větev mezitím odskočila, a s otázkou místo odhadu, když se hlavní větev najít nedá. Dřív to stálo ve společném začátku, který ale čte skoro každý skill, kdežto rozsah větve potřebují jen tři. Proto je to samostatný soubor, který si načítají jen ty tři.

#### [`skills/session.md`](skills/session.md) – jak se čte nahraná konverzace

Claude Code ukládá každou session do souboru a dvěma skillům se z něj vytěžuje: `/end` z něj bere dohody, `/skill` to, co se při ladění vyladilo. Drží pasti, které stojí celý výtěžek – od toho, že se nesmí sáhnout po naposledy změněném souboru (nad projektem běžívají dvě session naráz), přes první řádek bez času a to, že podstata může ležet ve výstupech nástrojů, až po to, že zpráva poslaná uprostřed rozepsané odpovědi se neukládá jako uživatelská, takže ji běžný filtr přeskočí.

#### [`skills/severity.md`](skills/severity.md) – jak vážné to je, měří všichni stejně

Pět skillů hlásí nálezy a každý z jiného světa: chyba v kódu, rozbitá aplikace, rozejitá dokumentace, námitka k návrhu, vada na cizím webu. Stupeň u nich musí znamenat totéž, jinak se nálezy z různých běhů nedají porovnat ani seřadit. Původní trojice to nezvládla, protože míchala dvě osy – nejvyšší stupeň mluvil o naléhavosti, nejnižší o povaze nálezu –, takže jí audit cizího webu utekl a zavedl si vlastní. Dnes stojí celá na jedné ose a každý skill si nad ní podává vlastní čtení.

#### [`skills/findings.md`](skills/findings.md) – kdy se ptát a kdy prostě opravit

Pět skillů nálezy nejen hlásí, ale i opravuje, a hranice mezi „opravím sám“ a „rozhodne uživatel“ musí být u všech tatáž – jinak si týž nález v jednom běhu vyžádá otázku a v druhém se opraví mlčky a nikdo neodhadne, co ho čeká. Osou schválně **není, jak je zásah riskantní**, ale jestli je z čeho vybírat: co má jedinou zjevně správnou podobu, se udělá, i kdyby to měnilo strukturu. Zvlášť je zakázaná trojice *opravit / odložit / přeskočit* – žádná z těch voleb není podobou řešení, takže otázka nic nerozhoduje a jen sebere pozornost, která pak chybí tam, kde na odpovědi opravdu záleží.

#### [`skills/passes.md`](skills/passes.md) – co po sobě kontrola nechá v evidenci

Šest kontrolních kroků si po každém běhu zapíše řádek do evidence hotového: kdy běžely, nad čím a s jakým výsledkem. Čte ho hlavně nasazení, které se tak nemusí ptát z paměti, jestli kontrola proběhla nad tím, co se právě posílá ven, a příští běh téhož kroku. Soubor drží tvar řádku a uzavřený výčet toho, kdo smí zapisovat – sekce, do které píše každý krok, by zbytněla a přestala se číst. Ze životního cyklu se vyčlenil, protože ho potřebují jen ti, kdo zapisují nebo čtou.

#### [`skills/handoff.md`](skills/handoff.md) – čím běh skončí a kdy se má přerušit

Každý krok končí odstavcem *Kudy dál*, ve kterém stojí konkrétní pokračování – a u kroku, který se nemá pouštět v téže konverzaci, celý postup včetně jejího ukončení. Bez toho se navigace vejde jen do jednoduchých případů: dokud vede dál jediná cesta, unese ji závěrečná věta, ale jakmile se mezi kroky vejde nový start, tiše z ní vypadne. Druhá polovina souboru řeší opačný konec téhož problému – dlouhý seznam nálezů, který se probírá tak dlouho, až konverzace naroste do velikosti, ve které se pracuje pomalu a nepřesně. Skill v tu chvíli nabídne přerušení a zbývající nálezy uloží celé, i s tím, co je u nich potřeba rozhodnout, takže se pokračuje s čistou hlavou a nic se neztratí.

#### [`skills/continue.md`](skills/continue.md) – co si vložit do nové session

Když session končí, uzavírací skill pod poslední odrážku vypíše jednu dvě věty, které stačí po `/clear` vložit a nová session ví, kde navázat – bez opisování kontextu, jen s odkazem na to, co je zapsané v souborech. Soubor drží jejich přesný tvar: jeden kód v řádku bez vnořených apostrofů, aby ho terminál vykreslil jednou barvou a šel zkopírovat celý. Čtou ho jen dva uzavírací skilly, proto stojí zvlášť a ostatní skilly ho na konci běhu nečtou.

#### [`agents/`](agents/) – posuzovatel, který nemá čím zapisovat

Definice dvou typů subagentů, kterými si skilly vyžádají posudek – sedm z nich to dělá. Liší se jedinou věcí: jestli agent smí na web. Ani jeden nemá shell, takže posudek nemůže sáhnout na to, co posuzuje. Berte si je spolu se skilly; bez nich musí skill sáhnout po náhradní cestě, kterou pro ten případ popisuje.

#### [`skills/cost.py`](skills/cost.py), [`skills/links.py`](skills/links.py) a [`skills/order.py`](skills/order.py) – nástroje, které si skilly půjčují

Deterministické skripty, u kterých by posuzování modelem bylo dražší i horší. **`cost.py`** změří, co stojí jeden běh kteréhokoli skillu – ohraničí ho v nahrané konverzaci od vyvolání po závěrečnou šablonu, sečte hlavní session i agenty a srovná běhy po pásmech, takže se o stavbě skillů dá rozhodovat čísly místo dojmem. Pásmuje na dvou osách, protože co u kterého skillu určuje cenu, se liší: u toho, který vytěžuje konverzaci, délka session, u toho, který čte kód a dokumentaci, velikost prověřovaného rozsahu – a srovnávat jedno podle druhého dá čísla, která odpovídají na jinou otázku. Marker konce si odvozuje ze závěrečné fáze toho skillu, aby ho nikdo neudržoval ručně. **`links.py`** ověří, že odkazy v textech vedou na existující soubor a kotvy na existující nadpis; nad celým repozitářem to trvá desetiny sekundy, kdežto čtením se přejmenovaná sekce přehlédne snadno, protože kotva odvozená z nadpisu vypadá správně. **`order.py`** hlídá, že datované záznamy v evidenci hotového a v rozhodnutích jdou od nejstaršího po nejnovější. Znělo by to jako kosmetika, kdyby se to nerozpadlo počtvrté: zapisují tam skilly samy a každý se řídí tím, co v souboru zrovna vidí, takže jeden obrácený zápis stačí, aby ho další napodobily – a ruční srovnání proto nikdy nevydrželo. Všechny tři leží tady, a ne v adresáři jednoho skillu, protože je volá víc skillů a odkazovat dovnitř cizího skillu norma zakazuje.

## Než si odsud něco vezmete

Tohle je obsah mého `~/.claude`, ne balíček k instalaci. Když si budete něco kopírovat, počítejte s pár věcmi:

- **Absolutní cesty.** `settings.json` i skilly mají natvrdo `/Users/honza/…` – v hoocích, ve statusline, v permissions. Přepište je na své, jinak vám budou tiše selhávat.
- **Předpoklady.** Rozpadají se na tři skupiny:

  - **Povinné pro průběžnou kontrolu.** `shellcheck` a `ruff` tvoří dohromady `lint` v kontraktu tohohle repozitáře, takže bez nich hlásí kontrola po každé odpovědi nespustitelný krok. Totéž platí pro `swiftc` z vývojářských nástrojů Xcode, na kterém stojí `typecheck` – na macOS bývá po ruce, ale bez něj se hlásí stejně. `ruff` běží jen na chybová pravidla, ne na styl.
  - **Obecné.** macOS s [Homebrew](https://brew.sh), `jq` a `coreutils` kvůli `gtimeout`. Plugin [superpowers](https://github.com/obra/superpowers), na kterém stojí `/specify`, `/breakdown` a `/implement`.
  - **Pro jednotlivé skilly.** `/skill` potřebuje `skill-creator`; bez něj mu odpadne režim `extract` a celá měřicí část. `/audit` stojí na pluginu [chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) a na Chromu. `/compose` potřebuje Python 3 a u Bluesky balíček `cbor2`. `/transcript` má vlastní sadu navíc: `ffmpeg`, `whisper-cpp` a stažené modely, u rozlišení mluvčích k tomu `pyannote.audio` ve vlastním venv, účet a token na HuggingFace a **ruční odsouhlasení licencí tří gated repozitářů v prohlížeči** – to je jediný předpoklad v celém repozitáři, který nejde zautomatizovat. Velikosti a přesné příkazy drží [jeho `SKILL.md`](skills/transcript/SKILL.md).

  `gitleaks` a `semgrep` jsou volitelné jen lokálně: bez prvního sáhne `/review` po slabší grep-heuristice, bez druhého příslušná kontrola odpadne. **V CI volitelné nejsou**, workflow si je doinstaluje a jejich nález shodí běh. Každý skill si na chybějící kusy posvítí sám a napíše je do výpisu *Nezkontrolováno*.
- **Část znalostí v repu není.** Skilly se opírají o soukromý adresář `~/Context/` s doménovými znalostmi (`Coding/`, `Web/`, `Analytics/`, `Advertising/`, `Text/`, `Design/`, `Training/` a další) a odkazují do něj. To je moje soukromé know-how a osobní archiv, takže ho tu nenajdete – ty skilly jsou k mání jako kostra, ne jako hotová věc.
- **Berte to po částech.** `standards/rules.md` funguje samostatně a použitelný je nejspíš hned. Skilly si projděte a upravte. `settings.json` si rozhodně proberte řádek po řádku – kromě permissions v něm jsou i hooky, statusline, pluginy a osobní nastavení modelu a jazyka.
- **Licence.** Všechno tady je pod [MIT](LICENSE) – berte si, co chcete, jen si to nechte na vlastní triko.
