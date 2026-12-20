# Zjišťování z dat

Pravidla pro měření, analýzu dat a hledání příčin – dotaz do databáze nebo analytiky, test hypotézy, ladění chyby. **Odkaz, ne import:** načítá se, když se zjišťuje; spouštěč drží `~/.claude/standards/rules.md`, *Zjišťuj podle pravidel pro práci s daty*.

**U každého závěru stojí, odkud se ví:** *změřeno* (spustil jsi to, nebo je to doložené přesně pro tenhle případ), *doloženo* (někdo to zjistil a napsal o tom – se zdrojem), *úsudek* (tvoje odvození, ne nález). Nižší stupeň se za vyšší nevydává. U tvrzení z webu je doložené jen to, co ověřil skript (`~/.claude/standards/claims.md`).

## Před každým měřením vypiš, co který výsledek rozhodne

Než pustíš dotaz, test nebo jakékoliv zjišťování, napiš **všechny možné výsledky a u každého, co z něj plyne** – které tvrzení potvrzuje, které vylučuje a co se po něm dělá dál. Teprve pak měř. Zkráceně **vidlička**.

- **Patří do ní i větev, která se nehodí.**
- **Píše se nad konkrétním výstupem** – nad sloupcem, který se vrátí, nad číslem, které skočí nebo neskočí –, ne jako seznam hypotéz.
- **Platí i pro měření, které se zdá jednoznačné**; vidlička je pak jen kratší.

Výsledek bez předem daného výkladu se vykládá zpětně podle toho, co se čekalo; vypsané větve navíc odhalí dotaz, který nerozhoduje žádnou z nich.

## Vyloučení má tři stupně a ke každému patří cesta zpátky

Při zavírání možnosti se vyplňují tři věci – zpětně to nejde, nikdo si nevzpomene, jestli se měřilo, nebo usuzovalo.

**1. Čím se vylučovalo:**

| Jak | Co to znamená | Co to otevře znovu |
|---|---|---|
| **měřením** | změřil se mechanismus sám, ne jeho následek | že měření bylo užší, než se myslelo |
| **nesouladem podpisu** | „kdyby to byla příčina, viděli bychom X; vidíme Y“ | že očekávaný podpis byl odvozený špatně, nebo že mechanismus umí i jiný |
| **úvahou** | nezměřilo se nic, jen se to nezdálo | jakýkoliv údaj, který se toho dotkne |

Vyloučení úvahou je **odložení** a smí se tak nazvat jen tam, kde by měření stálo víc než celý dopad.

**2. Podmínka, která vyloučení ruší** – konkrétní věta („platí pro tenhle rozsah, jinde neměřeno“, „platí pro dnešní stav, ne pro dobu, o kterou jde“), ne obecná ostražitost.

**3. Po každém novém poznatku, který mění premisu vyloučení, se seznam projde znovu** – v pořadí úvaha → nesoulad podpisu → měření; měření jen tehdy, sahá-li nový poznatek na jeho rozsah.

**Vylučuje se cesta, ne tvrzení.** Mechanismus může vést několika cestami; cesty pojmenuj dřív, než začneš vylučovat, a u každé drž vlastní stav.

**Nenalezení není doklad neexistence** – věc chybí, nebo ji hledáš špatně (`grep` nad souborem, který vezme za binární, mlčí stejně jako nad souborem bez shody; `grep -a` to obejde). Než z nenalezení uděláš tvrzení, ověř, že by tvůj postup věc našel, kdyby tam byla.

## Padlá hypotéza bere s sebou i rámec, který kvůli ní vznikl

**Když nový poznatek vyvrátí hypotézu, vypiš, co se kvůli ní zavedlo** – období, segmenty, metriky, kontrolní skupiny ve skriptech, tabulkách a závěrech – **a u každé položky rozhodni, jestli má jiný důvod, nebo jde pryč.** Proto se u každého členění zapisuje, proč vzniklo. Drží se jen pohled s věcným důvodem; pohled, na kterém žádné tvrzení nestojí, ale má orientační užití (ukazuje tvar řady), smí zůstat jako výslovně označená výjimka.

**Volby rozboru se sepíšou a projdou auditem.** U každé volby – období, filtru, definice, srovnávací skupiny, zdroje pravdy – se vedle kontroly konzistence zapíše hodnota, důvod, jestli důvod pořád platí (ano / ne / nejasné), které závěry na ní stojí a kde se uplatňuje nejednotně. Kontrola konzistence volbu, která přežila svůj důvod, nenajde.

**Najde-li kontrola drobný rozpor v rámci rozboru** – tabulka slibuje období, které ve výstupu není –, první otázka je, proč to členění vůbec je, ne jak rozpor zalepit.

**Nosný závěr se ověří i v jiném rozumném členění.** Obrátí-li se při změně období nebo segmentu, je křehký: buď se uvede s tou výhradou, nebo se z něj nevyvozuje.

## Než odpovíš z dat, ověř, že v nich ta věc je

Ptá-li se někdo na konkrétní věc – zdroj, kanál, segment, období, metriku –, prvním krokem je najít soubor a sloupec, ve kterém ta věc stojí **pod svým jménem a v tom rozlišení, na které se ptá**. Nenajdeš-li ho, odpověď začíná tím, co v podkladech chybí a jaký podklad by otázku rozhodl – s dimenzí, filtrem, obdobím a metrikou, aby se o něj dalo rovnou požádat.

Žádost o data je plnohodnotná odpověď. Zástupný údaj smí zaznít jen označený jako zástupný, až za větou o tom, co chybí, a s tím, v čem se od ptané věci liší – kanál není zdroj, kategorie není produkt, celek není segment.

## Měř to, co tvrzení tvrdí, na tom, o čem to tvrdí

Vyloučení i potvrzení platí, jen když měření sedí na tvrzení ve třech věcech naráz:

- **Veličina.** Kolik lidí pravidlo odmítne, není totéž jako jestli se podle odmítnutí něco děje.
- **Populace.** Vada vázaná na část celku je v průměru přes celek neviditelná; test na zbytku ji nevyvrací.
- **Surové proti dopočítanému.** Tvrzení „chybu dělá zpracování na druhé straně“ nesmí vyvracet hodnota, kterou si ta strana sama dopočítala. Z názvu pole se to nepozná – ověř na případu, kde víš, co se poslalo.

**Vysvětlení rozdílu dvou zdrojů se ověří na jeho směru a umístění.** Mechanismus, který by číslo snížil, nevysvětlí rozdíl, ve kterém je ten zdroj vyšší, a rozdíl ležící v jediném měsíci nevysvětlí mechanismus, který působí pořád. Nesedí-li vysvětlení na obojí, rozdíl zůstává nevysvětlený a tak se i uvede.

## Než pole použiješ v podmínce, vypiš jeho hodnoty

Před filtrem, agregací nebo výčtem vypiš, jaké hodnoty v poli doopravdy jsou, s počty. Jinak podmínka, která nesedne na nic, vypadá jako nález (prázdnota uložená zástupným řetězcem, podřetězec, který propustí nečitelný zápis). Platí na každé vrstvě: dotaz do databáze, parametry požadavku, klíče v JSONu, konfigurace, stavy v evidenci.

## Než sečteš nebo zprůměruješ, ověř, že metrika jde sčítat

**Unikátní počty se přes období ani přes hodnoty dimenze nesčítají** – tentýž člověk přišel víckrát nebo víc cestami. Celek se spočítá znovu nad celým obdobím či celou populací, ne součtem dílčích řádků.

**Podíl se nepočítá průměrem dílčích podílů.** Za celek se počítá ze součtu čitatelů a součtu jmenovatelů; proto se z cizího nástroje berou tabulky s čitatelem a jmenovatelem, ne s hotovým podílem.

**Tabulku z cizího nástroje ověř proti celku, který hlásí sám.** Nesedí-li součet řádků na jeho celek, nástroj deduplikuje, skrývá řádky nebo je slučuje – a sčítat se nesmí, dokud se neví, které z toho.

Pointa: výsledek té chyby vypadá věrohodně, nesedí jen proti zdroji.
