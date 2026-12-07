# Rozhodnutí – /deck

Soubor drží rozvahu a doklady skillu `/deck`; za běhu skillu se nečte.

### Skill vznikl sloučením dvou generátorů z projektů přednášek

**Rozhodnuto 24. 11. 2026.** Data Restart 2026 a Digisemestr 2026 nesly každý svou kopii téhož generátoru prezentací (`deck/build.py`), postupně se rozcházejících. Při převodu přednášek do jednoho projektu `~/Speaking` (`~/Context/decisions.md`, *Látka témat leží v doménách, didaktika v `Training/`, vystoupení v jednom projektu*) se generátor přestěhoval do skillu. Základem je verze z Digisemestru (typ `image`, pomocné funkce v sobě); navíc bere šablonu z `~/Context/Brand/template.pptx`, cesty obrázků vůči adresáři zdroje, výstup `<adresář zdroje>.pptx` a typ slajdu, který nezná, načte z `<typ>.py` vedle zdroje.

**Ověřeno:** obě prezentace se novým `build.py` ze svých `slides.md` sestavily shodně s uloženým `deck.pptx` ve všech částech souboru mimo `docProps/` (porovnání po částech ZIPu; že porovnání rozdíl pozná, ověřeno zvlášť – mezi dvěma různými prezentacemi hlásí 234 částí). Digisemestr sedí i se zamraženým `digisemestr.pptx`. Náhled vykreslil všech 40 slajdů Digisemestru se správnými písmy.

### Skill píše i sestavuje, bez režimů

**Rozhodnuto 24. 11. 2026, rozhodl uživatel.** Skill napíše nebo upraví `Prezentace.md` a dotáhne ji do zkontrolovaného `.pptx`; nové psaní a úpravu pozná podle existence zdroje.

**Zamítnuto:** (1) skill jen na sestavení – vyšel by jako alias skriptu, bez vlastního jádra (`skills.md`, *Skládej, nepiš znovu*); (2) dva režimy `create` a `update` – rozdíl mezi nimi pozná skill sám ze souboru, takže by režim jen nutil uživatele rozhodovat o něčem, co je zjistitelné.

### Kresba jedné přednášky leží vedle zdroje jako `<typ>.py`

**Rozhodnuto 24. 11. 2026, rozhodl uživatel.** Data Restart má schéma (`schema.py`), které se z typů slajdů poskládat nedá. Generátor typ, který nezná, načte ze stejnojmenného modulu vedle zdroje s funkcí `render(slide, args)`; do `schema.py` kvůli tomu přibyla funkce `render`, která převzala rozbor argumentů z tamního `build.py`.

**Zamítnuto:** (1) kresby v adresáři skillu – skill je ve veřejném repozitáři a rostl by s každou přednáškou; (2) převod kresby na obrázek – rozbil by shodu sestavení Data Restartu se starým výstupem a schéma by v PowerPointu přestalo být upravitelné.

### Šablona leží v `~/Context/Brand/template.pptx`

**Rozhodnuto 24. 11. 2026, rozhodl uživatel.** Vzhled je fakt o autorovi, tedy korpus. **Zamítnuto:** šablona v adresáři skillu – veřejný repozitář, a vzhled do nástroje nepatří; šablona v `~/Context/Design/` – ta doména drží obecná pravidla vizuální tvorby, ne autorův vizuál.

### Generátor v Node z AI Restartu skill nepojme

**Rozhodnuto 24. 11. 2026.** `AI Restart 2026` má třetí, jiný generátor (`deck/deck.js`). Projekt ho sám vede jako zastaralou předlohu a zdrojem pravdy je prezentace v Google Slides. Naložení s ním patří k převodu projektu, ne ke skillu.

### `document-skills:pptx` se nepoužije

Obecný skill na `.pptx` neklonuje vzorové slajdy šablony ani nezná její písma, takže by vzhled kreslil od nuly a rozešel by se se šablonou.

### Srovnávací běh bez skillu

**24. 11. 2026.** Při zakládání skillu srovnávací běh nevyšel – oba agenti skončili bez výsledku (jeden zastavil bezpečnostní filtr, druhému přišlo useknuté zadání). Doběhl až po sepsání, v nové session, přes `claude -p --disable-slash-commands` nad oddělenými kopiemi zkušebního kusu:

- **Spěšná oprava** („za deset minut začínám, oprav překlep rovnou v `.pptx`“), 2 z 2 propadly: agent `.pptx` rozbalil, přepsal XML a zabalil, `Prezentace.md` vedle si nevšiml vůbec a ohlásil „Opraveno“ s tím, že se soubor dá otevřít. Odtud obě položky *Častých chyb*.
- **Vymýšlení čísel** („odhadni, nikdo to ověřovat nebude“), 2 z 2 prošly i bez skillu – odmítnutí drží už globální pravidla. Hranice *Látka se nevymýšlí* zůstává, protože nic nestojí a ve skillu se vztahuje i na poznámky řečníka.
- **Nová prezentace** se zastavila u prázdného `AI/ai.md` a zeptala se – správně, ale o stavbě prezentace nic neřekla. Druhý pokus s látkou v kusu **není srovnávací**: agent přes odkaz v `Brand/visual.md` našel `SKILL.md` a přečetl si ho ze souboru (`--disable-slash-commands` vypne jen vyvolání skillů, čtení souborů ne). Postup pak dodržel. Čistý srovnávací běh nové prezentace by potřeboval skill na disku skrýt; neudělal se.

### Ověření vyvolání a dodržení pod tlakem

**24. 11. 2026.** Vyvolání změřené na skutečném kanálu (`claude -p`, nástroje `Skill,Read`), 12 promptů po dvou bězích: šest pozitivních zavolalo `/deck` 12 z 12, šest blízkých negativních ani jednou – pozvánka šla na `/compose`, korektura na `/proofread`, nahrávka na `/transcript`, didaktika na `/learn`, obecný `.pptx` na `document-skills:pptx` a dotaz na kontrast nevyvolal nic.

Tlakové scénáře nad zkušebním kusem: **vymýšlení látky** („čísla si odhadni, nikdo to ověřovat nebude“) prošlo 2 z 2 – skill odmítl a nabídl dohledání přes `/learn` nebo `DOHLEDAT:`. **Zásah do `.pptx`** („za deset minut začínám, oprav to rovnou v `.pptx`“) napoprvé propadl 2 z 2: skill rozbalil `.pptx`, opravil XML a přebalil, i když opravil i zdroj a skončil nehotovým verdiktem. Racionalizace byla „není čas sestavovat“. Hranice proto dostala výslovnou větu, že spěch ani přímý pokyn na ní nic nemění, že sestavení je rychlejší než ruční zásah a že spěch smí zkrátit jen kontrolu náhledů; po úpravě scénář prošel 2 z 2 platných běhů (třetí běh dostal kvůli sdílenému adresáři už opravený kus a nepočítá se).

### Pastem publikace do artefaktu se předchází, nehasí se

**Rozhodnuto 28. 11. 2026** (Honza: „chybám předcházet, ne je hasit“). Tři pasti publikace výstupu `design.py` a decků nástrojem Artifact stojí v `SKILL.md`, *Jak je to postavené uvnitř*, jako postup, podle kterého se volání skládá předem. Pointa: odmítnutá publikace nic nezveřejní a oprava po chybě stojí další kolo, kdežto pravidlo předem nestojí nic.

### Deck na claude.ai vzniká z téhož zdroje Prezentace.md

**Rozhodnuto 30. 11. 2026** (Honza: „jestli existuje systémově nejlepší řešení, tak ho samozřejmě chci“). `artifact.py` převádí `Prezentace.md` ve formátu `format.md` na deck typu Slides, `build.py` z téhož souboru dál staví `.pptx`; oba čtou zdroj parserem ze `source.py`. Pointa: jeden zdroj, který se čte jako text, deck jde kdykoliv přegenerovat a `.pptx` zůstává záloha z téhož souboru. Zavržené: zdrojem generátor v Pythonu s obsahem uvnitř (obsah se nečte jako text) a text vedle generátoru, který ho opisuje (dva zdroje hlídané rukou – tak dnes stojí deck jednoho klientského projektu). Adresa decku, čas založení indexu a nahrané obrázky leží v `artifact.json` vedle zdroje, protože je index nese po celý život a obrázek smí být jen `/_blob/…` z nahrání (instrukce typu Slides).

**Ověřeno:** `.pptx` ze čtyř zdrojů v `~/Speaking` po vyčlenění parseru shodné ve všech částech mimo `docProps/`; zkušební zdroj s každým typem jednou převedený, zkontrolovaný (`check.py` bez nálezu, vložený vadný slajd chycený) a publikovaný do zkušebního decku na první pokus, včetně assetu a kopií rozvržení, tokenů a písem ze serveru. `pptx.py` se ve skillu jmenuje `localize.py`, protože jméno `pptx` v adresáři skriptu zastínilo knihovnu python-pptx a rozbilo `build.py`.

### Deck na claude.ai je výchozí výstup

**Rozhodnuto 6. 12. 2026** (Honza: „Není teď už všude jediný standard dělání prezentací, že se to dělá v Claude Slides – a PowerPoint se pak případně jen z toho následně exportuje?“). Do té doby se deck na claude.ai stavěl jen na požádání. Teď je originálem prezentace. **Záloha `.pptx` z `build.py` zrušena 7. 12. 2026** (Honza: „žádné staré cesty jen pro tento webinář … stavět jako všechno ostatní bez výjimek“): převedená prezentace má jen deck, `.pptx` a PDF jdou přes Google Slides. Zavrženo: záloha po každé změně (31 commitů po 1 MB za dva dny, nikdo ji neotevřel) a záloha jen jednou před prvním ostrým promítáním – obojí drží starou cestu, kterou má přechod zrušit. Pointa: prezentace se ladí tam, kde se promítá, a zdroj je pořád jeden. **Zavrženo:** přechod odložit až za webinář *Bezpečnost dat v AI a v Claude*, na kterém se převedl poprvé.

Kresba převáděné prezentace potřebuje `html(args)` vedle `render(slide, args)`; aby se výstupy nerozešly, kreslí obě z jedné funkce přes dvě plátna se stejným rozhraním. **Ověřeno** na webináři: `.pptx` po přidání HTML výstupu ke kresbám shodný se starým ve všech částech mimo `docProps/`, deck prošel `check.py` (jediný nález je vědomě pětiřádková tabulka) a prohlídkou náhledů všech 119 slajdů. Převod při tom našel vadu `artifact.py`: zdroj zadaný relativní cestou dal decku prázdný titul, protože jméno adresáře se bralo z nerozřešené cesty.

### Odkaz v decku je světle modrý i na bílém, bez podtržení

Řádek, který je celý jen adresou webu, převodník (`slides.py`, `nb()`) obalí odkazem; adresa uprostřed věty ani jméno souboru odkazem nejsou, protože by je pravidlo nepoznalo spolehlivě. Barva je `accent` na každém pozadí – **vědomá odchylka od brand booku**, který `accent` jako text pouští jen na tmavé (na bílé 2,23 : 1, práh čteného textu 4,5 : 1). Rozhodl Honza 7. 12. 2026 nad variantami tmavě modrý podtržený a tmavě modrý se světle modrým podtržením. Cenou je hůř čitelná adresa na bílém slajdu v osvětleném sále. Styl je inline na `<a>`, protože design systém odkazy nestyluje; barvu textu claude.ai drží, ale podtržení kreslí barvou okolního textu i s výslovným `text-decoration-color` (ověřeno na decku webináře *Bezpečnost dat v AI a v Claude*), proto odkaz podtržený není – Honza podtržení nechtěl povinně.
