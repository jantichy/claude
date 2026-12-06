# Kaskáda načítání – poznatky k zapracování do školení

Vytěžený zdroj pro přerušený běh `/learn` (`docs/todo.md`, *Přerušený běh*). Po zapracování do `~/Context` se soubor smaže; znalost pak žije tam a rozhodnutí v `docs/decisions.md`.

Zdroj: `~/.claude/standards/loading.md`, `~/.claude/docs/decisions.md` › *Kaskáda načítání…* (s oběma revizemi), konverzace session (zprávy uživatele, otázky s volbami, zprávy agentů).

1. Instrukční soubory se do session dostanou dvojím způsobem: import (`@cesta`) se rozbalí vždy; odkaz se spouštěčem („načti si X, když …“) se nenačte sám, model si ho přečte, když rozpozná situaci.
2. Import stojí kontext v každé session svého importéra; odkaz stojí kontext jen tam, kde se uplatní, ale spoléhá na to, že model situaci pozná.
3. Uživatelský `~/.claude/CLAUDE.md` lze pojmout jako čistý rozcestník (soupis podmíněných a nepodmíněných načtení), na rozdíl od běžné praxe, kde v něm stojí přímo instrukce; natvrdo importuje jen pár souborů platných v každé session.
4. Princip: soubor nese jen to, co platí ve všech situacích, kdy se čte; užší jde o úroveň níž (podsoubor, soubor, který ta skupina už čte, nebo skill) a zůstane po něm spouštěč. Proč: každá věta stojí kontext ve všech situacích souboru, i tam, kde nic neřídí.
5. Rozcestník je důsledek, ne forma: velká doména se jím stane sama, malá zůstane jedním souborem, kořen je krajní případ (skoro nic neplatí v každé session).
6. Zamítnuto: hlavní soubor domény vždy jako čistý rozcestník – každá znalost o krok dál, malé domény soubor navíc, checklist importovaný natvrdo do projektů by se vyprázdnil.
7. Zamítnuto: rozcestník od určité velikosti souboru – práh libovolný, neříká, co jde níž.
8. Hlavní strom: kořen → standardy a hlavní soubory domén → soubory téže domény.
9. Hloubka nejvýš dva kroky od kořene, počítáno v krocích načtení, ne v adresářích (soubor v podadresáři, na který hlavní soubor odkazuje přímo, je krok 2).
10. Proč limit: každý krok je další spouštěč, který model musí rozpoznat a nepřehlédnout – spolehlivost s hloubkou klesá.
11. Hlubší soubor dostane přímý odkaz z úrovně, která se čte, nebo se doména přestaví.
12. Zamítnuto: limit jeden krok (dřívější pravidlo `/slim`) – stál na neověřeném tvrzení, že druhý krok se v praxi nenačte, a kořen by narostl.
13. Zamítnuto: bez limitu, jen měřit – strom by potichu zhloubněl.
14. Balíček = adresář, jehož hlavní soubor se jmenuje jako on (`kotler/kotler.md`); počítá se jako jeden uzel, části mají hloubku hlavního souboru.
15. Revize 1: balíček zaveden, když měření ukázalo ~80 souborů ve třetím kroku (knihovny metod v Marketing, šablony v Analytics) – původní odhad „až na pár výjimek“ byl mylný; ověřeno měřením, ne úsudkem.
16. Zamítnuto u revize 1: prostě tři kroky (třetí úroveň by směla vzniknout i v situačním větvení); striktně dva kroky (hlavní soubory domén by vyjmenovaly 80 souborů a narostly o kB).
17. Revize 2 (rozhodl uživatel proti doporučení): balíček je ucelené podtéma s vlastním rozcestníkem – postup i podoblast (`analysis/analysis.md`). Cena: podtémata s vlastním adresářem fakticky smějí mít třetí situační krok. Zamítnuto: přímý odkaz z kořene na rozcestníky podoblastí; rozpuštění rozcestníků do hlavního souboru domény.
18. Skill je vstupní bod: pro svůj běh obdoba kořene, limit dvou kroků platí i od něj.
19. Projektové importy (projektový `CLAUDE.md` importuje doménu natvrdo) nejsou součást kaskády, ale pojistka/zrychlení – v projektu se doména načte bez rozpoznávání situace; hloubka se počítá bez nich.
20. Čtyři druhy hran: import (plná čára), podmíněný odkaz v hlavním stromu (čárkovaná), přímý odkaz mimo hlavní strom – kořen na soubor druhé úrovně nebo doména do jiné domény (slabá tečkovaná), vstup ze skillu (jiná barva).
21. Přímý odkaz z kořene na soubor druhé úrovně vzniká jen tehdy, když jeho situaci hlavní soubor domény nepokryje, aniž by se načítal i tam, kde nemá (slajd potřebuje typografii, ne celá redakční pravidla).
22. Spouštěč jmenuje situace, ne témata („když stavíš galerii“, ne „galerie“) – situaci model rozpozná podle toho, co dělá; téma by musel odvodit.
23. Spouštěč rodiče pokrývá situace všech potomků (i potomků potomků) – jinak se nenačte rodič, a tedy ani potomek. Vyjmenovávají se jen situace, které obecné slovo nezahrne. (Podnět uživatele.)
24. Spouštěč má být co nejstručnější (kořen platí každá session), ale dost podrobný, aby z kořene bylo vidět, co pokrývají i soubory o dvě úrovně níž.
25. Tvar položky: soubor – co drží – načti si ho, když …; uvnitř domény krátká cesta, do jiné domény plná; soubory čtené podle jména za běhu vzorem se zástupným symbolem (`invoicing/<klient>.md`).
26. Blok `## Kdy si co načíst` hned pod úvodem souboru, který má podsoubory; přímé odkazy do jiných domén pod řádkem „Z jiných domén“. Je to jediné místo spouštěče; v textu smí stát odkaz na sekci podsouboru, ale bez podmínky.
27. Proč blok nahoře: skript čte hrany z jednoho místa (graf a kontrola spolehlivé), soubor sám ukazuje, co z něj vede kam; pozice pro model nehraje roli, má celý soubor v kontextu.
28. Zamítnuto: spouštěče v textu u tématu (hrany ve volném textu, skript je míjel – „Načti si ho“ bez jména souboru); blok i text (podmínka na dvou místech se rozejde).
29. V kořeni je blokem celý soubor (je celý rozcestník); soubory importované do kořene jsou jeho součástí.
30. Nový podmíněný soubor potřebuje: spouštěč v bloku rodiče (+ situaci ve spouštěči předků), úvod (kdo ho čte kdy), řádek v rozřazovací sekci rodiče, záznam v soupisu (README, doménová mapa).
31. Soubor, ke kterému nevede žádná cesta z kořene ani ze skillu, se nenačte nikdy (sirotek) – při převodu se tak ukázala celá doména bez spouštěče v kořeni (Checklists) a didaktiky jmenované jen krátkým jménem, které nevedlo nikam.
32. Pravidla leží v jednom souboru `~/.claude/standards/loading.md` (veřejně https://github.com/jantichy/claude/blob/main/standards/loading.md), načítaném odkazem; dřív byla rozptýlená v pěti souborech (úvod kořene, rules.md, rozřazování, CLAUDE.md báze, katalog `/slim`). Ostatní (`/slim`, `/consistency`, CLAUDE.md báze) odkazují.
33. Jméno `loading.md`, ne `cascade.md`: „kaskáda“ se v konfiguraci čte jako pořadí přednosti (CSS, nastavení); v řeči se o kaskádě načítání mluvit smí.
34. Ne do `structure.md`: drží soubory `docs/` projektu a čte se při každém zápisu do nich.
35. Graf se má vyrábět skriptem, ne kreslit ručně (`skills/loading.py graph` dnes vydá Mermaid; data pro interaktivní stránku zatím dělá pomocný skript mimo repozitář a výstup v JSON do `loading.py` je úkol) – ručně kreslený zastará první změnou. Graf ~450 uzlů a ~1600 hran jako statický diagram nečitelný → interaktivní stránka: sloupce podle hloubky, přepínače druhů hran, rozbalení domény.
36. `loading.py check` hlídá hloubku, sirotky, spouštěč mimo blok a blok, který není první sekcí; běží jako blokující test v repozitáři báze i konfigurace. Pokrytí situací potomků strojem ověřit nejde → čtenář v `/consistency`.
37. Test vynucovací vrstvy psal jiný agent než autor skriptu a našel osm chyb (zástupný symbol v příkazu, relativní import, odkaz mezi částmi balíčku, markdownový odkaz, pokyn v kořeni a importovaném souboru, úvod o souboru samotném, balíček na systému bez rozlišení velikosti písmen) – a dvě skutečná porušení pravidel ve standardech.
38. Mechanický převod spouštěčů agenty ztrácí a mění podmínky: ověřovatel (čtenář bez kontextu, stará × nová verze) našel ~11 míst – zúžený společný spouštěč složky, „vždy“ změněné na „když“, podmínka změněná v důvod, vypadlé pořadí čtení. Ověření stará × nová verze se po každém převodu pouští.
39. Agenti při převodu doplnili spouštěče souborům, které žádný neměly, odvozením z obsahu – ty je potřeba projít člověkem, nejsou převzaté.
40. Kontrola zjistila, že mnoho podsouborů dřív nemělo vůbec spouštěč (jen řádek „o čem to je“ v tabulce struktury) – tabulka obsahu není spouštěč.
41. Uživatel chce kaskádu ukazovat na školení jako středobod třetího z pěti školení (uspořádání lokálního disku), včetně grafu.
42. Proč balíček jako jeden uzel: krok uvnitř balíčku nevyžaduje rozpoznat novou situaci – kdo do podtématu vstoupil, toho jeho rozcestník vede dál.
43. Adresář, jehož hlavní soubor se jmenuje jinak než adresář, balíčkem není; jeho soubory stojí v bloku rodiče.
44. Odkazy hlavního souboru balíčku na jeho části nemusí stát v bloku (kontrola ho čte celý; u postupu jsou obsahem, ne spouštěči) – výjimka z „blok je jediné místo spouštěče“.
45. Druhá cena revize 2: definice balíčku se rozmazala – situační rozcestník smí vzniknout kdekoliv, stačí ho pojmenovat jako adresář, a kontrola podle jména to nepozná; mělké zůstává jen větvení bez vlastního adresáře.
46. Revize 2 se objevila při převodu: `analysis/analysis.md` má jménem tvar balíčku, funkcí je situační rozcestník podoblasti – strojová definice podle jména propustila, co jí věcně neodpovídá.
47. Doménová kontrola běží v soukromém repozitáři báze, protože veřejné CI konfigurace soukromou bázi nevidí; kvůli CI má skript přesměrování cest `~/…` (`--map`).
48. Řádek v rozřazovací sekci rodiče u nového souboru: bez něj se příští pravidlo na totéž téma vrátí do rodiče.
49. Soubory, které na `loading.md` odkazují, si nechávají jen svou deltu (`/slim` jak se zásah provádí, CLAUDE.md báze co je specifické pro bázi).
50. Postup dělení v `/slim`: rozdělení podle čtenáře je první otázka u každé sekce, před zkracováním a škrtáním; kam: jeden skill → jeho adresář, víc skillů → sdílený soubor, skupina projektů → soubor jen pro ně; existující soubor, který čtenář už čte, má přednost před novým; v rodiči zůstane jen řádek; plán ukáže konzervativní variantu i rozdělení s čísly a vždy i „nechat, jen zkrátit“.
51. Soupis podsouborů (doménová mapa) smí říct, co soubor drží, ne kdy se čte – podmínka stojí jen v bloku; dřív stál popis podsouborů na třech místech (kořen, hlavní soubor domény, mapa).
52. Převod ukázal, že kořenové spouštěče většiny domén (Web, Advertising, Marketing, AI, Coding, Analytics) situace potomků nepokrývaly – princip realita plošně porušovala; zjistilo se to jako vedlejší výstup převodu („kořen nepokrývá“).
53. Rozšiřování kořenových spouštěčů naráží na mez paušálu (test velikosti, mez 50 000 znaků, po převodu 47 243) – tentýž argument váží i přímé odkazy z kořene (~250 znaků).
54. Výchozí stav grafu: hrany ze skillů a vnitřek balíčků vypnuté, přehled ukazuje kořen a první úroveň s počty podsouborů – jinak nečitelný i interaktivně.
55. Další vady mechanického převodu: odkaz na složku rozepsaný na každý soubor se čte jako pokyn načíst všechny; převod přidal pořadí čtení, které v originále nebylo; společný spouštěč složky rozpuštěný do položek dostal spojku „a …“ a zúžil se; plošná úvodní věta bloku rozšíří načítání všech položek; popisy podsouborů se při převodu tabulky zkrátily na štítky.
56. Test vynucovací vrstvy nepíše její autor, protože autor zkusí jen selhání, se kterými sám počítal.
57. Soubory čtené skillem podle jména (klient, výjezd) jsou spíš data než znalost; nevede k nim pevný odkaz, proto je položka jmenuje vzorem se zástupným symbolem.
