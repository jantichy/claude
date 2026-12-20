# Kaskáda načítání

Jak se pravidla a znalosti dostanou do session: co se načte vždy, co jen v určité situaci a kdo komu dává pokyn k načtení. **Odkaz, ne import:** načti si ho, když zakládáš, dělíš, přesouváš nebo rušíš soubor s pravidly či znalostí, nebo měníš, kdo ho načítá a kdy; spouštěč stojí v `~/.claude/CLAUDE.md`. Rozhodnutí i zamítnuté varianty drží `~/.claude/docs/decisions.md`, *Kaskáda načítání: soubor nese jen to, co platí ve všech situacích, kdy se čte*.

## Dva způsoby načtení

- **Import** (`@` a cesta) – Claude Code soubor rozbalí do každé session, ve které se načte ten, kdo ho importuje. Proto ho nese jen to, co platí v každé jeho session.
- **Odkaz se spouštěčem** („načti si `soubor`, když …“) – soubor se nenačte sám; přečte si ho model, když rozpozná situaci ze spouštěče. Stojí kontext jen tam, kde se uplatní, ale spoléhá na to, že model situaci pozná.

## Soubor nese jen to, co platí ve všech situacích, kdy se čte

Co se uplatní jen v části situací, kdy se soubor čte, jde o úroveň níž – do podsouboru, do souboru, který ta skupina už čte, nebo do skillu, který to jediný dělá – a v souboru po tom zůstane spouštěč. Pointa: každá věta v souboru stojí kontext ve všech jeho situacích, i v těch, kde nic neřídí.

**Rozcestník je důsledek, ne forma.** Velká doména se jím stane sama (`~/Context/Analytics/analytics.md`), malá zůstane jedním souborem a `~/.claude/CLAUDE.md` je krajní případ téhož: skoro nic neplatí v každé session, proto je skoro celý rozcestník. Hlavní soubor domény se na rozcestník nepřestavuje jen kvůli jednotnosti – každá znalost by byla o krok dál.

## Hlavní strom a hloubka

**Kořen** je `~/.claude/CLAUDE.md`. **Hlavní strom** vede z kořene na standardy (`~/.claude/standards/`) a hlavní soubory domén (`~/Context/<Doména>/<doména>.md`) a z hlavního souboru domény na soubory téže domény.

**Hloubka je nejvýš tři kroky od kořene**, počítáno v krocích načtení, ne v adresářích: `~/Context/Analytics/diagnostics/audit.md` je druhý krok, protože na něj `analytics.md` odkazuje přímo, `~/Context/Analytics/analysis/calculation.md` třetí, protože vede přes `analysis/analysis.md`. Čtvrtý krok je zakázaný: hlubší soubor dostane přímý odkaz z úrovně, která se čte, nebo se doména přestaví. Výjimka pro žádný druh adresáře neplatí – hlavní soubor podadresáře je krok jako každý jiný. Pointa: každý krok je další spouštěč, který model musí rozpoznat, takže spolehlivost s hloubkou klesá. **Import se nepočítá jako krok:** hloubka 0 je všechno, co se načítá vždy – kořen i soubory, které natvrdo importuje (`rules.md`, `ptydepe.md`), stejně jako by tam stál obsah složky, kterou nástroj načítá sám.

**Skill je vstupní bod.** Běžící skill je pro svůj běh obdobou kořene: soubor, který si skill načítá, je od něj krok jedna, a limit tří kroků platí od skillu stejně jako od kořene.

**Projektové importy do hlavního stromu nepatří.** Projekt si doménu, která v něm platí vždy, importuje natvrdo ve svém `CLAUDE.md` (zakládá `/project`) – je to pojistka, že se v něm načte bez rozpoznávání situace, ne součást kaskády. Hloubka se počítá bez nich.

## Druhy hran

| Hrana | Odkud kam | V grafu |
|---|---|---|
| Import | `@` – rozbalí se vždy | plná čára |
| Podmíněný odkaz v hlavním stromu | kořen → standard nebo hlavní soubor domény → soubor téže domény | čárkovaná |
| Přímý odkaz mimo hlavní strom | kořen rovnou na soubor druhé úrovně, nebo doména na soubor jiné domény | slabá tečkovaná |
| Vstup ze skillu | `SKILL.md` nebo soubor skillu → soubor, který si skill načítá | jiná barva |

**Přímý odkaz z kořene na soubor druhé úrovně** vzniká jen tehdy, když jeho situaci hlavní soubor domény nepokryje, aniž by se načítal i tam, kde nemá: slajd potřebuje `~/Context/Text/typography.md`, ale ne celý `text.md`. Platí i obráceně: dokud spouštěč rodiče situaci potomka pokryje, přímý odkaz nevzniká.

## Spouštěč

- **Spouštěč jmenuje situace, ne témata** – „když stavíš nebo reviduješ galerii“, ne „galerie“. Situaci model rozpozná podle toho, co právě dělá; téma by musel odvodit.
- **Spouštěč rodiče pokrývá situace všech jeho potomků**, i potomků potomků. Chybí-li v něm situace, ve které se má načíst podsoubor, nenačte se rodič, a tedy ani podsoubor. Vyjmenovávej jen situace, které obecné slovo spouštěče samo nezahrne: galerie je „práce na webovém rozhraní“, viditelnost značky v odpovědích AI asistentů není.
- **Tvar položky:** `` `soubor` `` – co drží – načti si ho, když …. Uvnitř domény krátká cesta (`gallery.md`), do jiné domény nebo repozitáře plná (`~/Context/Text/typography.md`). Soubory čtené podle jména, které vznikají za běhu (klient, výjezd), jmenuje položka vzorem se zástupným symbolem: `` `invoicing/<klient>.md` ``. **Odkaz na adresář** (`english/`) znamená jeho hlavní soubor (`Analytics/` → `analytics.md`); nemá-li ho, všechny jeho soubory – ale jen v položce s pokynem „načti si“. Holá zmínka adresáře v rozcestníku („znalost leží v `~/Context/`“) načtení neřídí, jinak by z kořene vedla hrana na každý soubor jmenovaného adresáře a zakryla sirotky.
- **Skupina a cesta.** Sdílí-li víc souborů jednu situaci, stojí jednou jako tučný úvod skupiny („**Řešíš kampaň** – načti si z `marketing/` soubor, jehož obsah se tě týká:“) a položky pod ním nesou jen, co drží, a svou situaci navíc. Vede-li situace přes víc souborů v pořadí, zapíše se jednou jako cesta (`planning.md` → `setup.md` → `architecture.md`) a položky souborů pořadí neopakují. Pointa: společná podmínka opsaná ke každému souboru násobí blok a při úpravě se rozejde.

## Blok spouštěčů

**Soubor, ze kterého vede podmíněný odkaz, má hned pod úvodem sekci `## Kdy si co načíst`** – výčet položek ve tvaru výš, přímé odkazy do jiných domén pod tučným řádkem **Z jiných domén:** na konci bloku. Je to **jediné místo spouštěče**: v textu smí stát odkaz na sekci podsouboru („drží `server.md`, *Tvar adresy*“), ale bez podmínky načtení. Pointa: hrany se čtou z jednoho místa, takže graf i kontrola hloubky jsou spolehlivé a soubor sám ukazuje, co z něj vede kam.

**V kořeni a v tom, co natvrdo importuje, je blokem celý soubor**, protože je celý rozcestník; jeho sekce *Závazná pravidla* a *Doménové znalosti* mají týž tvar položky. **Hranou je ale jen cesta, ke které se váže pokyn „načti si“** – hned za ním, jinak nejbližší cesta před ním (pokyn se zájmenem „ho“ míří na soubor jmenovaný těsně předtím), a cesta na začátku položky s pokynem. Ostatní zmínky – popis disku, odkaz na důvody, poznámka „fakt o něm leží v korpusu“ – načtení neřídí. Pointa: kořen popisuje i věci, které se nenačítají, a graf by jinak ukazoval přímé odkazy, které neexistují. **Hlavní soubor podadresáře výjimku nemá:** i u postupu je tabulka kroků (`kotler.md`) obsah a spouštěče jejích souborů stojí v bloku.

## Nový podmíněný soubor

Vzniká-li soubor o úroveň níž, musí dostat:

1. **Spouštěč** v bloku rodiče – a situaci ve spouštěči každého předka, kterou dosud nepokrýval.
2. **Úvod**, který říká, co soubor drží a kdo ho načítá kdy.
3. **Řádek v rozřazovací sekci** rodiče a repozitáře („co sem nepatří“), má-li ji – jinak se příští pravidlo vrátí do rodiče.
4. **Odstavec v `README.md`**, vede-li repozitář soupis součástí. Doménová mapa v `~/Context/CLAUDE.md` jmenuje jen domény a jejich hranice, ne jejich soubory – ty vypisuje blok hlavního souboru domény (bod 1).

Soubor, ke kterému nevede žádná cesta z kořene ani ze skillu, se nenačte nikdy – takový soubor shodí kontrola níž.

## Kontrola a graf

`~/.claude/skills/loading.py` čte bloky spouštěčů, importy a odkazy ze skillů:

- **`check`** – soubor znalosti hlouběji než tři kroky od kořene i od každého skillu, soubor, ke kterému nevede cesta, a pokyn „načti si“ se jménem souboru mimo blok. Pouští ho test v `~/Context/.tests/` nad doménami a test v `~/.claude/tests/` nad standardy; nenulový návratový kód je nález.
- **`graph`** – graf hran ve formátu Mermaid se čtyřmi druhy čar podle tabulky výš.

**Jestli spouštěč rodiče pokrývá situace potomků, strojem ověřit nejde** – hlídá to čtenář v `/consistency`. Velikost souborů hlídá `/slim`, který při dělení souboru stojí na týchž pravidlech.
