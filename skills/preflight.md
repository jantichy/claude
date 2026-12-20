# Příprava skillu

Společný začátek běhu, který sdílí víc skillů. Skill má ve `## Fáze 0 – Příprava` odkaz sem a jen to, co má vlastního (`~/.claude/skills/skills.md`, *Povinné sekce a jejich pořadí*).

**Body 1 až 3 platí pro každý skill, který pracuje nad projektem**, body 4 a 5 jen tam, kde je to u nich napsané. Skill, který nad projektem neběží (`/invoicing`), body 1 až 3 nahrazuje vlastními předpoklady, které jmenuje jeho Fáze 0.

**Stojíš-li v kroku životního cyklu, načti si `~/.claude/standards/lifecycle.md`** – co po tvém kroku platí, čí práci nepřebírat a co se smí opakovat.

**Chystáš-li se zapsat do kteréhokoliv standardního souboru projektu, načti si `~/.claude/standards/structure.md`** – co v tom souboru smí stát; `~/.claude/standards/rules.md`, *Kam co zapsat*, říká jen kam. **Do zadání, návrhu řešení, plánu nebo produktového podkladu** (`requirements.md`, `architecture.md`, `plan.md`, `demand.md` a spol.) si načti navíc `~/.claude/standards/product.md`.

**Nezávislá čtení pouštěj paralelně** – kořen, `CLAUDE.md` a stav gitu na sobě nezávisí.

------

## 1. Kořen projektu a worktree layout

Kořen projektu je adresář s `.git`. Hledej ho **přes Glob, ne přes `git` v Bashi** – nenulový návratový kód vyrobí červenou chybu, která uživatele zbytečně vyděsí. Zkus `.git`, pak `../.git`, `../../.git`, `../../../.git`.

**Je-li vedle `.git` i `.bare/`, stojíš v kořeni kontejneru worktree layoutu** (`~/.claude/standards/worktree.md`): není to pracovní strom, `git diff` ani `git status` v něm neprojdou a commitovat se tam nedá. Přesuň se do adresáře větve, na které se má pracovat; projektový `CLAUDE.md` je pak ten ve worktree.

**Není-li to git repozitář vůbec**, rozhoduje kritérium, ne jméno skillu:

| Potřebuje tvůj skill commit, rozsah větve nebo historii? | Co udělej |
|---|---|
| **Ano** – commituje, diffuje proti hlavní větvi, čte historii, pouští průběžnou kontrolu | řekni to a **skonči bez dalšího příkazu** – bez gitu neplatí autocommit, rozsah větve ani průběžná kontrola a běh by spadl na prvním git příkazu |
| **Ne** – jen čte a zapisuje dokumentaci nebo data projektu | **pokračuj** a **ohlas nahlas, co tím odpadá**: rozsah změn, datum z historie, commit výsledku |

Kořenem je pak adresář s projektovým `CLAUDE.md`. **Bez gitu odpadají i body 3 až 5** – řekni to jednou, jako meze celého běhu: bez stavu pracovního stromu nepoznáš cizí rozdělanou práci, takže si nesmíš přisvojit ani vyloučit nic, co v souborech najdeš.

## 2. Projektový `CLAUDE.md`

Leží v `<root>/CLAUDE.md`, nebo v `<root>/.claude/CLAUDE.md` – **zkontroluj obě místa**. Přečti si z něj:

| Co | K čemu |
|---|---|
| `## Kontrakt příkazů` | čím se ověřuje, spouští a staví |
| `## Autocommit` | jestli po ucelené změně commitovat a pushovat |
| `## Výjimky z obecných pravidel` | vědomé odchylky projektu – **nejsou nález** |
| Paměťová politika | Memory, nebo výhradně soubory |
| Doménové `@import`y | které doménové znalosti z `~/Context/` platí |

**Chybí-li `## Kontrakt příkazů` a projekt má kód**, zastav se a nabídni doplnění – bez něj by práce běžela nezkontrolovaná. Podklad je v `package.json`, `composer.json`, `Makefile` a obdobách; návrh nech potvrdit.

## 3. Stav pracovního stromu

Rozpracované změny **před** startem se smíchají s tvými a přestane být poznat, co je čí. Vypiš je (`git status --porcelain`) a zeptej se, jestli je commitnout, odložit, nebo pokračovat i tak. Skill, který nic nemění, je jen zmíní.

## 4. Průběžná kontrola před startem

*Jen u skillů, které mění kód.* Pusť příkazy z kontraktu dřív, než se dotkneš prvního souboru. **Dědíš-li červený stav, ohlas to a zeptej se** – jinak nepůjde poznat, co jsi rozbil ty. Podrobně `~/Context/Coding/quality.md`.

## 5. Rozsah změn na větvi

*Jen u skillů, které pracují nad tím, co se změnilo.* Postup drží `~/.claude/skills/scope.md` a skill si ho načítá sám.

------

**Na konci přípravy shrň zjištěné do tří až pěti řádků** a pokračuj – uživatel musí vidět, z čeho se vychází, dřív než se něco stane.
