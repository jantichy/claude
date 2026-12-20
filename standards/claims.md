# Tvrzení z webu

Jak se ověřuje tvrzení z webu – i to, které přinesl agent –, než skončí v souboru nebo v odpovědi. **Odkaz, ne import:** načítá se, když se tvrzení z webu zapisuje nebo předává v odpovědi; spouštěč drží `~/.claude/standards/rules.md`, *Zjišťuj podle pravidel pro práci s daty*.

## Tvrzení z webu je jen tvrzení, dokud skript nepřečte stránku

Odkaz, který vrátí agent, je tvrzení, a jeho „ověřil jsem to“ taky – agent umí vymyslet věrohodnou citaci i adresu. **Než tvrzení z webu skončí v souboru** (rešerše, `competition.md`, znalostní báze, kód), ověř ho skriptem: zapiš pole `{"id", "url", "quote"}` nástrojem Write do scratchpadu a pusť `python3 ~/.claude/skills/sources.py --batch <soubor> --compact`. URL ani text stránky na příkazovou řádku nepatří, shell v nich spustí `$(...)`. Odpověď v konverzaci smí tvrzení předat i neověřené, ale označené jako hlášení agenta.

- **HTTP 200 není ověření** – paywall, přihlašovací zeď i stránka „nenalezeno“ odpovídají 200 a vymyšlená adresa se často přesměruje na nesouvisející stránku.
- **Přečtená stránka (`REACHED…`) teprve otevírá posouzení**, jestli úryvek tvrzení opravdu nese. `REACHED_QUOTE_MISSING` je důvod stránku přečíst, ne důkaz podvrhu.
- **Každý jiný verdikt znamená „neověřeno (důvod)“**, nikdy „nepodložené“ ani „nepravdivé“.
- **U každého tvrzení stojí, odkud se ví:** *změřeno* (spustil jsi to, nebo je to doložené přesně pro tenhle případ), *doloženo* (někdo to postavil nebo zjistil a napsal o tom – s URL), *úsudek* (tvoje odvození, ne nález). Nižší stupeň se za vyšší nevydává; neobsahuje-li rešerše doporučení, řekni to, místo abys ho odvodil.
- **Tvrzení bez zdroje se nezahazuje ani nedoplňuje**, hlásí se jako „bez ověřitelného zdroje“. Domyšlená URL je horší než žádná.
- **Mlčení dokumentace tvrzení neoslabuje.** Stojí-li tvrzení na tom, co uživatel sám ověřil v praxi, je to *změřeno*, i když ho výrobce nikde neuvádí; připíše se jen, že dokumentace o něm mlčí, a neověřené zůstávají jen dílčí údaje, které nezná ani uživatel. „Nenašel jsem v dokumentaci“ není vyvrácení.
- **Podmínky plánu služby se ověřují na stránce dokumentace funkce, ne v ceníku** – ceník funkci zamlčí nebo zjednoduší a tabulkový ceník vrací úryvky slepené z víc buněk.
- **Zařazení je slabší než fakt.** Zařazení („X je nejbližší konkurent Y“, „X je lídr trhu“) ověř nad primárními zdroji – že ty dvě věci opravdu dělají totéž.

Bez toho se do dokumentu dostane odkaz, který vypadá doloženě, a nikdo ho už nezpochybní.
