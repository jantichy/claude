# Zápis přerušené práce

Jak `/end` uloží rozdělanou práci, aby ji nová session dokončila **bez kontextu téhle**. Načítá se jen v *Fázi 3* skillu, když rozdělanou práci najde; kdy se to stane, drží `/end`. Tady je, co se zapisuje, kam, v jakém tvaru a jak se to ověří.

## Podklady

1. **Kde práce leží:** větev a pracovní adresář z výstupu `prepare.py`. Ve worktree layoutu (`~/.claude/standards/worktree.md`) je to adresář větve, ne `main/` – nová session to jinak nemá odkud zjistit.
2. **Běhový stav** v `.claude/run/` (`~/.claude/skills/skills.md`, *Běhový stav*), hlásí ho `prepare.py` v `ROZDĚLANÁ PRÁCE`. Nese-li přerušený skill frontu tam, je výchozím podkladem, ale **ne úplným**: kontext kolem položek, doporučení a návaznosti bývají jen v konverzaci.
3. **Existující `## Přerušený běh`.** Leží-li v ní zbytek jiného přerušení, nový blok jde pod něj; starý se nepřepisuje, je to cizí rozdělaná práce.

**Sepiš si, co do zápisu půjde – nejdřív celé, teprve pak piš.** Zápis po kouscích vede k tomu, že se to podstatné dopíše až na upozornění uživatele.

| Co | Odkud |
|---|---|
| **co práci musí předcházet** – bez toho se fronta dojde nad stavem, který mezitím neplatí | co uživatel ohlásil („nejdřív udělám velkou změnu rozhodnutí“) |
| **necommitnuté soubory rozdělané práce** a co v nich je hotové a co rozbité | `NECOMMITNUTO`, konverzace |
| **co se už udělalo** | `COMMITY SESSION`, běhový soubor |
| **zbývající položky** | běhový soubor a konverzace |
| **rozhodnuté, ale nezapracované položky** | sekce `## Rozhodnuto k zapracování` v `todo.md` |
| **otázky dalšího kola, které se ještě nepoložily** – bez nich nová session kolo nedokončí | sekce `## Otázky dalšího kola` v `todo.md` |
| **co se vyvrátilo nebo uzavřelo** | ověření, odpovědi uživatele |
| **co se v běhu rozhodlo** | commity, `decisions.md`, konverzace |
| **u práce mimo frontu** rozepsaný stav, otevřené otázky a další krok | konverzace |
| **co zůstalo neprověřené** | závěr přerušeného skillu |

**Ptej se jen na to, co ví jen uživatel** – typicky pořadí a to, co chystá před pokračováním.

## Kam se zapisuje

Do `docs/todo.md`, sekce `## Přerušený běh` – **první sekce pod nadpisem `# Fronta`** (`~/.claude/standards/structure.md`, *`todo.md`*). Projekt bez `docs/` ji má v kořenovém `todo.md`; neexistuje-li `todo.md` vůbec, založ ho podle režimu umístění projektu jen s nadpisem `# Fronta` a touhle sekcí.

- **Pod sekcí musí stát nadpis `## `** – `/next` i jeho `collect.py` čtou sekci až k dalšímu `## `, jinak pohltí zbytek fronty. Má-li `todo.md` položky bez nadpisu sekce, založ nad nimi pásmo `## Teď` a velikost jim nedoplňuj – o prioritě nikdo nerozhodl.
- **Operativní projekt** (`- **Struktura:** CLAUDE.md` v bloku metadat) `todo.md` nemá a nezakládá – sekci zapiš do jeho projektového `CLAUDE.md` jako první `## ` pod blokem metadat (`~/.claude/standards/structure.md`, *Operativní projekt: režim `CLAUDE.md`*); všechno, co tenhle soubor říká o `todo.md`, platí pro ten soubor.
- **Ve worktree layoutu se zápis nezrcadlí do `main/`** – do hlavní větve se dostane mergem.

Před zápisem si načti `~/Context/Text/typography.md`; zápis je český text.

## Tvar bloku

**Každé přerušení je samostatný blok pod nadpisem `### <práce> – přerušeno <YYYY-MM-DD>`** (datum z `date +%F`), třeba `### /review branch – přerušeno 2026-10-08`. Podle nadpisu `/next` pozná, kde který blok končí.

**Pořadí bloku je pevné:**

1. **Úvodní věta s prioritou:** že jde o rozdělanou práci, která se dokončuje **jako první**, ve které větvi a v jakém pracovním adresáři leží a v jakém pořadí se pokračuje – předcházející krok, pak fronta, pak teprve cokoliv dalšího.
2. **Co přerušilo a co se udělalo:** který skill nebo práce, kdy (`date +%F`), proč přerušeno, počty a **commit u každé zapracované položky** – rozhodnuté a nezapracované commit nemají, na ty jen odkáže bod 5. K tomu necommitnuté soubory rozdělané práce, každý s tím, co v něm je hotové a co rozbité.
3. **Zbývající položky**, každá jednou odrážkou a **celá**:
   - co je špatně, celou větou – bez interních značek, které uživatel nikdy neviděl (`~/.claude/standards/rules.md`, *Interní značky ven nepatří*)
   - čím je to doložené a kde – soubor a místo; čísla řádků se po zápisech posunou, proto u nich stojí, že se hledá podle textu
   - závažnost podle `~/.claude/skills/severity.md`, je-li to nález
   - **varianty i s důsledkem každé**, u nálezu včetně obou záchytných voleb podle `~/.claude/skills/findings.md`; úkol nebo otevřená otázka mají jen své varianty
   - **doporučení i s důvodem** – to, které by se uživateli řeklo tady. Nevzniklo-li ještě, protože se položka nepředložila, sestav ho, jak by ho skill předložil – je to příprava, ne rozhodnutí. Chybí-li k němu podklad, napiš, co chybí, a nevymýšlej ho
   - návaznost na to, co se v běhu rozhodlo, i na sousední položky
4. **Vyvrácené a uzavřené** – každé s tím, o co se vyvrácení opírá, a s vedlejším postřehem, zbyl-li.
5. **Rozhodnuté v běhu** – stručně, s odkazem na místo, kde rozhodnutí žije. **Rozhodnuté a nezapracované položky průchodu po kolech se neopisují** – blok jen odkáže na `## Rozhodnuto k zapracování` (`~/.claude/skills/findings.md`, *Průchod jde po kolech*) i s počtem položek.
6. **Jak pokračovat** – poslední odstavec bloku, uvozený **doslova** návěstím `**Jak pokračovat:**`.
   - **První věta je jediná první akce**, kterou `/next` provede bez dalšího úsudku: buď skill i s přesným argumentem (`/review branch od začátku`), nebo položka, kterou se začne, jménem z výčtu výš. Ne „pokračovat v review“ ani výčet dvou možností – co nejde provést jako první krok, tam nepatří.
   - **Musí-li předcházet krok uživatele** (změna rozhodnutí), první akcí je to, čím se pokračuje **po něm** – ten krok stojí v úvodní větě a `/next` se na něj zeptá sám, než začne.
   - **U průchodu po kolech** nejdřív zbylé otázky, teprve pak zapracování všeho z `## Rozhodnuto k zapracování`; nezbyla-li otázka, je první akcí to zapracování.
   - Za první větou: podle čeho se fronta dojde, co s položkou, kterou předcházející krok zneplatní, kdy smazat běhový soubor, tenhle blok a prázdnou sekci, a co zůstalo neprověřené. **Před smazáním bloku se projde, jestli nenese něco, co jinde nestojí** (srovnávací stav pro další krok) – to se přesune tam, kde se bude potřebovat. Blok se maže celý, vyřízený celý být nemusí.

**Předávej doslova, neparafrázuj.** Strukturovaný výstup agentů a znění nálezů jdou do zápisu tak, jak jsou; parafráze ztratí tiše právě ten detail, kvůli kterému položka vznikla.

**Poučení z chyby zapiš v rozsahu její příčiny, ne jako plošný zákaz.** Selhala-li v běhu jedna třída oprav (vrácený commit, odmítnutá oprava), napiš, která třída to byla a proč, a třídění skillu nech platit pro ostatní. Nová session plní zápis doslova, takže zákaz širší než příčina („bez souhlasu se nic neopravuje“) přebije pravidlo skillu.

Má-li přerušená práce běhový soubor v `.claude/run/`, **nech ho ležet** a poznač do něj klíčem `interrupted` cestu k zápisu (`"interrupted": "docs/todo.md"`) – co klíč znamená, drží `~/.claude/skills/skills.md`, *Běhový stav*. Smaže ho až session, která frontu dojde.

## Ověření a commit

1. **Přečti blok zpátky a spočítej v něm položky** – musí jich být tolik, kolik jich ve frontě zbývalo. Nesedí-li to, doplň chybějící; nehlas přerušení s polovinou fronty.
2. **Pusť krok kontraktu, který prověřuje dokumentaci** – týž, který *Fáze 7* pouští za commitem úklidu. Selže-li na zápisu, oprav zápis, ne kontrolu. Selže-li na rozdělané práci, nic neopravuj – výsledek patří do *Jak pokračovat* jako stav, ve kterém se navazuje. Chybí-li kontrakt, řekni to v závěru.
3. **Commitni jmenovitě soubor se zápisem** (`todo.md`, v operativním projektu `CLAUDE.md`; bez gitu řekni, že se necommitovalo nic) a pushni, je-li remote. Rozdělanou práci ne, tu commitne *Fáze 7* zvlášť. Přerušuje-li se sama fronta rozhodnutí, commitne se hned po zápisu, před *Fází 7*.

**Pokyn ke spěchu zkracuje odpověď, ne ověření.**

**Průchod přerušeného skillu se do `done.md` nezapisuje** – `~/.claude/skills/passes.md` vede jen dokončené běhy; zapíše ho až session, která frontu dojde. Řádek průchodu `/end` se píše jako vždy.
