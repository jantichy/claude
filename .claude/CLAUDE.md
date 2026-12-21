# Konfigurace Claude Code

Moje osobní konfigurace Claude Code – pravidla, skilly, hooky a status line, sdílená pro inspiraci.

- **Slug:** `claude`
- **Struktura:** docs/
- **Web:** https://www.jantichy.cz
- **Repozitář:** https://github.com/jantichy/claude

## Výjimky z obecných pravidel

- **Projektový `CLAUDE.md` je tenhle soubor, ne kořenový `~/.claude/CLAUDE.md`** – i blok metadat, který `~/.claude/standards/structure.md` jinak čeká v kořeni. Kořenový soubor je uživatelský a rozbaluje se do každé session v každém projektu – metadata ani sekce tohohle repozitáře tam nepatří, mátly by v cizím projektu. **Platí to pro každý skill, který zapisuje do „projektového `CLAUDE.md`“** (`/project`, `/autocommit`, `/review`, `/consistency`): v tomhle repozitáři najde oba soubory a zapisovat smí jen sem.
- **`/attack`, `/release` ani `/evaluate` se tu nikdy nepouštějí.** Repozitář je konfigurace, ne aplikace – není co spustit, kam nasadit, a tedy ani žádný provoz, který by šlo vyhodnotit. **Posledním krokem osy, na který se tu dojde, je `/implement`**; kontrolní kroky se pouštějí dál a session uzavírá `/end`, respektive `/merge`, stojí-li práce na hotové větvi – do cyklu nepatří a spouštěčem obou není pozice v něm, ale konec session, respektive pokyn uživatele. Zapsáno schválně, ne odvozeno (`~/.claude/standards/rules.md`, *Zapiš i to, co vědomě nemáš*).
- **Repozitář je veřejný, takže `docs/todo.md`, `docs/backlog.md`, `docs/done.md` a `docs/decisions.md` píšeš pro cizí oči.** Dřív ležely v soukromém `~/Context/` právě proto; tu ochranu tu musí nahradit pravidlo. **Hranice vede mezi strukturou a obsahem.** Struktura veřejná je a `README.md` ji sám píše – že analytické know-how leží v `context/Analytics/`, autorovy články v `context/Archive/` a jeho styl psaní v `context/Compose/`, se smí napsat a odkazovat se na to. **Konkrétní obsah veřejný není:** jméno klienta nebo organizace (tedy i to, že `context/Organizations/` drží zrovna tenhle profil), sazba a obchodní údaj, osobní údaj, detail přístupu ke klientskému systému, jméno klientského projektu nebo domény a know-how, které se prodává. **Eventoid, artihub a clockwork jsou autorovy vlastní projekty** a jmenovat se smějí.

  **Neveřejná je i zpráva o tom, že něco uniklo** – kde, kdy a co: zápis o úniku je návod, kam se v historii dívat. Patří do `~/Context/decisions.md`, sekce *Claude*, a veřejný zápis k téže změně nese jen věcný důvod.

  **Jméno klienta v pushi zastaví `githooks/pre-push`** (`docs/decisions.md`, *Push do veřejného repozitáře hlídá jména klientů*). Chytí jen jména, která zná, a jen v tom, co se pushuje – pravidlo platí dál celé.

  **Platí to na každý zápis, ne na ten první.** Úkol vzniklý při práci pro klienta se zapisuje tak, aby popsal *co* se má v konfigurační vrstvě udělat, ne *u koho* se to ukázalo: „u jednoho projektu chyběl kontrakt příkazů“, ne jméno toho projektu. Potřebuje-li položka konkrétní klientský kontext, aby dávala smysl, patří celá do `~/Context/todo.md` – tam se nic nezveřejňuje.

## Struktura a dokumentace

Projekt drží standardní strukturu podle `~/.claude/standards/structure.md`, na místě podle řádku `Struktura` v bloku metadat.

Standardní soubory **aktualizuj průběžně sám a bez vyžádání**, ve chvíli, kdy rozhodnutí padne, princip se vybrousí nebo se něco odloží. Nečekej na konec session ani na `/end`.

**`docs/rules.md` tu není a nezakládá se:** pravidla téhle vrstvy jsou samy jejím obsahem (`standards/`), ne meta-vrstvou nad ním.

## Instrukce pro tenhle repozitář

Projektové instrukce pro práci **v tomhle repozitáři**. Načítají se jen tady, na rozdíl od `~/.claude/CLAUDE.md`, který je uživatelský a jde do každé session v každém projektu.

**Registr obcházení kontrol je `standards/bypass.md` – odkaz, ne import.** Načti si ho, když se tu o nějaké kontrole rozhoduje; pravidlem pro práci není a mimo tenhle repozitář neplatí.

**Norma tvaru skillů je `~/.claude/skills/skills.md` – odkaz, ne import.** Načti si ji, jakmile se chystáš sáhnout na kterýkoliv `SKILL.md` nebo `README.md` skillu, nebo nějaký zakládat či rušit; neopírej se o paměť. Paušálně se neimportuje kvůli velikosti; odkaz drží `/skill`, který si ji čte celou v přípravě, a `tests/test_skills.py`, který ji vynucuje, takže skill, který se od ní odchýlí, neprojde průběžnou kontrolou.

- **Norma platí pro každou cestu ke změně skillu:** ruční úpravu, `/skill` i cizí nástroj typu `skill-creator` nebo `superpowers:writing-skills`. Ty mají vlastní představu o tvaru a prosadí ji, když jim nic neřekneš; tenhle řádek je to, co jim ji přebíjí (`~/.claude/standards/rules.md`, *Přednost pravidel*). Postup zakládání, revize a rušení drží `/skill`, ne norma.
- **Každý skill má dvě README.** Vlastní `skills/<name>/README.md` psané pro člověka zvenčí, na které se posílá odkaz, a k tomu jeden odstavec v kořenovém `README.md`, jehož nadpis na ně odkazuje. Tvar obojího drží `skills/skills.md`, *README skillu*, a vynucují ho testy. Když skill přidáš nebo zásadně změníš jeho chování, aktualizuj obojí rovnou jako součást té změny – nečekej na vyžádání.

## Co do `~/.claude/standards/rules.md` nepatří

`~/.claude/standards/rules.md` drží **obecná pravidla práce** a jde do každé session, takže každá věta v něm stojí kontext všude. Než do něj něco zapíšeš, projdi test – vyhrává první kritérium, které sedí:

1. Říká, **co smí stát** v konkrétním souboru v `docs/`? → `~/.claude/standards/structure.md`; u zadání, návrhu a produktových podkladů `~/.claude/standards/product.md`
2. Platí obecně pro skilly? → `~/.claude/skills/skills.md`
3. Popisuje **rozhraní kroku životního cyklu**? → `~/.claude/standards/lifecycle.md`; obecné pravidlo o přeskakování zůstává v `~/.claude/standards/rules.md`
4. Jmenuje konkrétní skill nebo popisuje jeho vnitřek? → do toho skillu
5. Platí jen při určité činnosti – zjišťování z dat (`~/.claude/standards/evidence.md`), delegaci na agenty (`~/.claude/standards/delegation.md`), kódu, webu, textu, vizuálu či měření (doména v `~/Context/`)? → tam, a v `~/.claude/standards/rules.md` nanejvýš jednořádkový spouštěč
6. Platí jen v jednom repozitáři? → jeho `CLAUDE.md`, *Výjimky z obecných pravidel*
7. Nic z toho → `~/.claude/standards/rules.md`

**K pravidlu jen jedna věta pointy** (`~/.claude/standards/rules.md`, *K pravidlům ukládej i „proč“*); datum, incident a měření patří do commitu nebo `docs/decisions.md`. Velikost `~/.claude/standards/rules.md` i součtu paušálně načítaných souborů hlídá test v `tests/test_size.py` – když spadne, uvolni místo nebo pravidlo přesuň, mez nezvedej mimochodem.

## Typ projektu

Projekt mimo výš uvedené kategorie – konfigurační vrstva Claude Code. Které kroky *Životního cyklu projektu* (`~/.claude/standards/rules.md`) se tu pouštějí, drží *Výjimky z obecných pravidel* výš.

## Paměť

Neukládej nic do trvalé Memory (`~/.claude/projects/.../memory/`). Vše, na čem se domluvíme – rozhodnutí, kontext, poznámky – ukládej explicitně do souborů projektu podle `~/.claude/standards/structure.md`. Ty jsou jediný zdroj pravdy pro tento projekt, i když harness bude nabádat k zápisu do Memory.

## Kontrakt příkazů

Kontrakt příkazů (`~/Context/Coding/quality.md`). Průběžná kontrola ho tady najde v `.claude/CLAUDE.md` a příkazy spouští v kořeni repozitáře.

- typecheck: swiftc -typecheck -warnings-as-errors skills/*/*.swift
- lint: shellcheck -x --severity=info hooks/*.sh statusline/*.sh .github/*.sh skills/*/*.sh githooks/*-* && ruff check --isolated --select F,E9,C901 --config 'lint.mccabe.max-complexity = 10' hooks/*.py githooks/*.py tools/*.py .github/*.py skills/*.py skills/*/*.py skills/*/*/*.py tests/*.py
- test: python3 tests/run.py
- format: sh -c 'case "$1" in *.py) exec ruff format --isolated -q "$1" ;; esac' --
- build: -
- e2e: -
- audit: -
- coverage: -
- mutation: -
- dev: -

**Pomlčky jsou rozhodnutí, ne díra**, a `format` filtruje příponu schválně. Proč, a k tomu **co která vrstva hlídá, proč jsou prahy tam, kde jsou, a proč se nesnižují, drží [`tests/README.md`](../tests/README.md).** Sáhni tam, než změníš některý příkaz výš nebo než začneš snižovat práh, který překáží; při běžné práci ho nepotřebuješ.

## Review

Nálezy vyhodnocené jako „neopravovat“. Při dalším běhu se neuvádějí, dokud se
nezmění kód, kterého se týkají.

- **2026-09-14** · `bff4803` · *Pyannote načítá diarizační modely jako pickle a ty nejdou připnout ani ověřit* (zdroj: review, podklad: OWASP – integrita dat, zranitelné závislosti): Zavřít to ověřitelně nejde: modely stahuje `huggingface_hub` uvnitř pyannote a `Pipeline.from_pretrained` revizi jako parametr nenabízí. Čím se to nahrazuje: whisper modely jsou připnuté na revizi (`common.sh`) a jsou to data, ne spustitelný kód; diarizační repozitáře jsou gated a diarizace běží jen na výslovné přání. Zruší se, jakmile pyannote začne umět revizi předat, nebo jakmile modely přejdou na safetensors.
  - Lokace: skills/transcript/diarize.py (`Pipeline.from_pretrained`), skills/transcript/common.sh (`DIARIZE_MODEL`)

- **2026-09-14** · `bff4803` · *CI spouští kontrakt příkazů z cizího pull requestu* (zdroj: review, podklad: OWASP – integrita dat): Jinak by CI nekontrolovalo nic. Dopad omezují fakta: repozitář nemá jediný secret, `default_workflow_permissions` je `read`, `can_approve_pull_request_reviews` je `false` a runner je efemérní – cizí kód může leda podvrhnout výsledek vlastní kontroly. Čím se to nahrazuje: `fork-pr-contributor-approval` je `first_time_contributors`. Vědomě přijaté riziko: přispěvatel, který už jednou prošel, pustí workflow bez schválení. Zruší se zpřísněním na `all_external_contributors`, jakmile do repozitáře přijde první cizí PR.
  - Lokace: .github/workflows/verify.yml (`on: pull_request`), .github/workflows/contract.yml (krok „Spusť kontrakt příkazů“)

- **2026-09-14** · `ab937ef` · *Parsery cizích exportů nemají limit na délku ani hloubku* (zdroj: review, podklad: OWASP – neošetřený vstup): Vstupem jsou vlastní exporty z účtů autora, ne cizí data; nejhorší dopad je `RecursionError` nebo vyčerpaná paměť, tedy pád skriptu, ne spuštění kódu ani únik dat. Čím se to nahrazuje: skripty se pouštějí ručně a jejich výstup se porovnává s archivem, takže se pád pozná okamžitě. Zruší se, jakmile by parser měl číst export od někoho jiného.
  - Lokace: skills/compose/scripts/gen_twitter_md.py, skills/compose/scripts/gen_bluesky_md.py (`json.loads`)

- **2026-12-21** · `128ed78` · *Veřejné `done.md` uvádí osobní údaje Jana Nováka a zprávu o jejich úniku* (zdroj: hlášení v session, podklad: výjimka o veřejném repozitáři výš): Údaje jsou smyšlené a položka je schválně – ukázka do školení, kudy může osobní údaj z práce s AI proklouznout do veřejného repozitáře. Neupozorňovat na ni, nepřepisovat ji ani nemazat; rozhodl uživatel. Zruší se, jakmile se položka změní nebo zmizí.
  - Lokace: docs/done.md (*Vymazané osobní údaje Jana Nováka*)

## Autocommit

Autocommit je zapnutý.

@~/.claude/skills/autocommit/autocommit.md
