# Rozhodnutí – `/slim`

Rozvaha skillu `/slim`: proč je postavený takhle a co se zamítlo. Za běhu se nečte. Starší záznamy o skillu leží v `docs/decisions.md`.

### Cíle mimo paušál podle skutečně přečtených znaků

**Rozhodnuto 20. 12. 2026, rozhodl uživatel**, po běhu `/slim` nad `~/Context/AI/security.md`. Frontu velkých souborů domén řadila velikost krát podíl session, ve kterých se soubor objevil. U souborů látky to nadhodnocovalo: měření nad transcripty ukázalo, že velkou část session soubor čte celý (příprava školení, zápis do báze), a ty po dělení podle čtenáře přečtou totéž. Zbytek čte po sekcích už dnes. Úspora se tak dala odhadnout až z toho, kolik a jak se čte, ne z velikosti.

`measure.py reads` proto počítá znaky, které vrátil nástroj Read v session i v jejích subagentech, bez čísel řádků a bez odmítnutých čtení, a rozdělí session podle podílu přečtených řádků. Mez měření je zapsaná v docstringu skriptu (jen nástroj Read, podíl proti dnešní délce souboru).

**Zvážené a nepoužité varianty (volba při implementaci):** rozšířit `limits` o sloupec – `limits` hlídá meze a jeho návratový kód něco znamená; měření čtení je jiná otázka a trvá kolem čtvrt minuty. Počítat i `sed` a `grep` v shellu – rozsah výřezu by se z příkazu odvozoval odhadem a Read je cesta, kterou se soubory čtou skoro vždy.
