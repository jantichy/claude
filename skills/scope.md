# Rozsah změn na větvi

Jak skill určí, co se na větvi změnilo. Načítá si ho v přípravě skill, který pracuje nad změnami, ne nad celým projektem; bod 5 společného začátku (`~/.claude/skills/preflight.md`) sem jen odkazuje.

```
git merge-base HEAD origin/HEAD 2>/dev/null || git merge-base HEAD main 2>/dev/null || git merge-base HEAD master
git diff --name-only <merge-base>...HEAD
git status --porcelain
```

Sjednoť commitnuté změny na větvi s necommitnutými a vynech smazané soubory. Jsi-li na hlavní větvi a diff je prázdný, vezmi necommitnuté změny; nejsou-li ani ty, řekni to a nabídni režim nad celým projektem, má-li ho skill.

**Zjisti, o kolik hlavní větev mezitím odskočila:**

```
git rev-list --count HEAD..origin/HEAD 2>/dev/null || git rev-list --count HEAD..main
```

Je-li výsledek nenulový, **řekni to a nabídni srovnání**. Rozsah se počítá proti bodu, ve kterém větev vznikla, takže cizí změna, která do hlavní větve přibyla mezitím, nespadá do rozsahu **ani jednoho** běhu – v tvém diffu není a v jejich zase není tvoje. Rozpor, kde jsou obě změny samy o sobě správné a dohromady rozbité (přejmenovaná funkce vs. nové volání, změněný default vs. nová větev, dvě migrace nad touž tabulkou), tak neprojde ničím.

**Neuspěje-li ani jeden `merge-base`, rozsah si nedomýšlej.** Nastává to ve třech běžných stavech: repozitář bez jediného commitu (`HEAD` neexistuje), hlavní větev pojmenovaná jinak než `main`/`master` bez nastaveného `origin/HEAD`, a čerstvý lokální repozitář bez remote. Ověř nejdřív `git rev-parse --verify HEAD` – selže-li, rozsahem jsou prostě necommitnuté změny a žádný diff se nedělá. Jinak zkus `git symbolic-ref --short refs/remotes/origin/HEAD`, a když ani to nevyjde, **zeptej se přes `AskUserQuestion`**, proti které větvi diffovat, s nabídkou z `git branch`. Špatně určený rozsah tiše prověří něco jiného, než si myslíš, a to je horší než se zeptat.

**Nad celým projektem** (režim `full` a obdoby) tenhle krok odpadá. Vynech `node_modules/`, `dist/`, `build/`, `vendor/`, `generated/`, `*.gen.*` a cokoliv v `.gitignore`.
