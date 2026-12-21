# Čím se dají obejít zdejší kontroly

Mapa známého povrchu, ne seznam vyřešených problémů. U každé vynucovací vrstvy stojí, **čím se dá obejít**, **co to chytí** a **co je vědomě přijaté riziko**.

**Proč katalog, a ne zákaz.** Zákaz („testy jsou během implementace read-only“) se dá dodržet i obejít a nikde po tom nezůstane stopa. Katalog je auditovatelný: dá se přečíst, rozporovat a doplnit, a hlavně je z něj vidět, co se **vědomě** nehlídá. Vrstva, u které nikdo neví, kudy se obchází, není bezpečná – jen neprozkoumaná.

**Jak se to čte.** `accepted` neznamená „nevadí“, ale „víme o tom a rozhodli jsme se to nehlídat“. U každého takového řádku je důvod. `nerozhodnuto` znamená, že o cestě víme, ale nikdo zatím nerozhodl, jestli se bude hlídat. Objeví-li se cesta, která tu není, patří sem **dřív**, než se zavře – jinak katalog zestárne tím nejhorším způsobem: bude vypadat úplně.

**Kdo ho udržuje.** Nepatří žádnému skillu a nikdo si ho nenačítá při běhu – je to referenční soupis k nahlédnutí ve chvíli, kdy se o nějaké kontrole rozhoduje. **Zapisuje do něj ten, kdo vrstvu zakládá nebo mění**, ve stejném commitu; objeví-li se nová cesta, jak něco obejít, patří sem dřív, než se zavře. Že tu každá vrstva má řádek, hlídá test v `tests/test_hooks.py`, a ten čte seznam vrstev z disku – **pravdivost řádku ale změřit neumí**, ta drží na tom, kdo ho psal.

**Rozsah je tenhle repozitář.** Obecné pravidlo, že takový registr má vzniknout, drží `~/Context/Coding/quality.md`.

## Průběžná kontrola (`verify.sh` jako `Stop` hook)

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Kontrakt v `CLAUDE.md` je kód z repozitáře – dá se do něj dopsat cokoliv | Nic – souhlas patří repozitáři, ne znění kontraktu | **accepted**: kdo umí commitnout změnu kontraktu, umí commitnout i testy nebo `package.json`, které schválené příkazy spustí tak jako tak. Opakovaný souhlas po změně nic nechránil. |
| Naklonovat cizí repozitář na cestu odsouhlaseného | Souhlas nese první commit repozitáře; nemá-li ho nový repozitář, hook nespustí nic | hlídáno, `tests/test_verify.py` |
| Naklonovat na tutéž cestu fork odsouhlaseného repozitáře | Nic – fork má týž první commit | **accepted**: předpokládá smazat vlastní repozitář a nahradit ho cizím forkem. Kdo umí dostat commit do repozitáře, má spuštění i bez toho. |
| Souhlas si vydá Claude sám | Na `verify.sh --allow` i `--revoke` se pravidlo `ask` ptá dialogem Claude Code, i v auto módu a ve složeném příkazu | hlídáno, `tests/test_hooks.py` |
| Zapsat souhlas přímo do `~/.local/state/claude-verify/allowed/`, nebo volat skript přes interpret | Nic – sandbox je vypnutý a souhlas je obyčejný soubor | **accepted**: proti modelu, který jde cíleně, nedrží ani dialog, ani dřívější odpověď z terminálu; hranici by dal jen sandbox. Souhlas zavírá jinou díru – aby se cizí kód nespustil hookem bez jakékoliv akce modelu. |
| Přesměrovat stav běhu a podstrčit „tenhle strom už prošel“ | `RUN_DIR` je natvrdo pod `$HOME`, `XDG_STATE_HOME` se ignoruje | hlídáno, od 14. 9. 2026 |
| Podvrhnout sekci `## Kontrakt příkazů` v komentáři nebo v bloku kódu nad tou pravou | Tělo se čte parserem podle CommonMarku; dvě sekce téhož jména běh zastaví | hlídáno |
| `CLAUDE_NO_VERIFY=1` | Nic – proměnná kontrolu vypne | **accepted**: je to únikový východ pro případ, kdy je kontrola sama rozbitá. Kdo ho použije, ví to; v logu session je to vidět. |
| Vypínač commitnutý do repozitáře | Vypínač leží od 20. 9. 2026 **mimo repozitář** (`~/.local/state/claude-verify/disabled/<klíč>`, přepínač `--disable`), takže ho tam nejde zanést; hlídá to `tests/test_verify.py` oběma směry | hlídáno, od 20. 9. 2026 |
| Commit z jiného stroje, z GUI nebo s `--no-verify` | Nic lokálně | **accepted**: přesně proto existuje CI – ta běží bez ohledu na to, kdo a odkud commituje, a je to jediná vrstva, kterou lokální obejití nezasáhne. |
| Splnit krok `test` triviálním testem | Nic automaticky | **accepted**: měří to jen mutační testy, a ty tu běží nad vzory kontrol, ne nad celou sadou. Proti tomu stojí zákaz editace testů během implementace a to, že diff testů čte `/review`. |

## Git hook na zprávu merge commitu

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| `git commit --no-verify` | Nic | **accepted**: hook brání nečitelné historii, ne útoku. Kdo ho vypne, přepisuje si vlastní historii. |
| Vlastní `core.hooksPath` v projektu | Nic – projektové nastavení přebije globální | **accepted**, je to zamýšlené: projekt smí mít vlastní hooky. Lokální `commit-msg` naopak zdejší hook volá, aby se nevypnul omylem. |
| Zpráva, která pravidlo splní formálně („Merge hotové práce“) | Nic | **accepted**: smysl je donutit napsat větu, ne posoudit její kvalitu. |

## Převzetí lokálního stavu do worktree (`githooks/post-checkout`)

Tahle vrstva nic nehlídá, ale **sama je výjimkou z kontroly**: deny `Edit(//**/.env)` a `Edit(//**/.env.*)` v `settings.json` brání modelu založit v nové větvi odkaz na `.env`, a hook, který spouští git, ne model, to udělá za něj. Rozhodnuto vědomě a uživatelem – hook zapsal on, ne model.

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Model nechá založit symlink na `.env` gitem, přestože jemu samotnému to deny zakazuje | Nic – hook deny pravidla nevidí | **accepted**: hook jen zakládá odkaz do `main/`, respektive kopíruje `.env.local`, obsah nečte ani neposílá dál – jedinou výjimkou je řádek `PORT=`, který v té kopii a ve `.env.local` ostatních worktree přečte, aby větvi přidělil volný port, a nic z něj nevypisuje. Čtení obsahu ve větvi hlídá totéž, co v `main/` – nástroj Read deny `Read(//**/.env)`, shell `secret-guard.py` –, takže se riziko proti `main/` nemění. |
| Hook běží nad každým repozitářem na stroji a mohl by zasáhnout mimo layout | Spustí se jen při nulovém předchozím HEAD (založení worktree) a jen tehdy, když je společný git adresář `<kontejner>/.bare` a vedle leží `main/`; existující soubor ve větvi nepřepíše | hlídáno, `tests/test_hooks.py` |
| Vlastní `core.hooksPath` v projektu | Nic – hook se nespustí a větev vznikne bez `.env` | **accepted**: projekt s vlastními hooky si je volí sám; `worktree.md` říká, že chybějící převzetí se ohlásí, ne obchází ručně. |

## Tajemství v pushi (`githooks/pre-push`, `githooks/leaks.py`)

Hook při každém pushi, v každém repozitáři, pustí gitleaks nad commity, které push posílá, a s nálezem push zastaví. Výjimky (`.gitleaksignore`, `.gitleaks.toml`) bere z pushovaného commitu. Brání tomu, aby tajemství vůbec opustilo stroj; CI ho hledá taky, ale až na GitHubu.

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| `--no-verify` a vypnutí hooků z Claude (`core.hooksPath`, `GIT_CONFIG_*`, `HOME`) | `git-guard.py` takový push zastaví – týž hook jako u jmen klientů | hlídáno, `tests/test_hooks.py` |
| `git push --no-verify` nebo vypnutí hooků z terminálu | CI v projektu – gitleaks nad celou historií | **accepted**: falešný poplach se trvale řeší otiskem v `.gitleaksignore`, obejití je vědomá volba člověka. |
| Gitleaks není nainstalovaný | Push se zastaví s návodem na instalaci; hledá se nejdřív na pevných místech Homebrew, takže `PATH` z launchd (GUI klient) falešný poplach nedá | hlídáno, `tests/test_leaks.py` |
| Vypnout kontrolu z Claude proměnnou – `GITLEAKS_CONFIG`, `GITLEAKS_CONFIG_TOML`, `PATH` s falešným gitleaks | Proměnné `GITLEAKS_*` hook gitleaksu nepředá a gitleaks z pevného místa Homebrew má přednost před `PATH`; jinde než v Homebrew se bere z `PATH` | hlídáno, `tests/test_leaks.py` |
| Shodit git uvnitř gitleaks (rozbitý ref pod `refs/remotes/`, cesta k remote s mezerou) – gitleaks pak skončí kódem 0; ref na blob | Rozsah skládá hook sám ze sha a ověří, že gitleaks prošel tolik commitů, kolik rozsah má; ref na jiné než commit či tag push zastaví | hlídáno, `tests/test_leaks.py` |
| Necommitnutá výjimka – `.gitleaksignore` nebo `.gitleaks.toml` jen v pracovním stromu | Výjimky se čtou z pushovaného commitu, gitleaks dostane repozitář přes `GIT_DIR` a pracovní strom nevidí | hlídáno, `tests/test_leaks.py` |
| Nová větev do jiného remote po `git remote set-url` nebo s `pushurl` jinam – sledované větve starého tvrdí, že historie tam už je | U nového refu se vylučuje jen to, co má cílový remote podle `git ls-remote` (`githooks/remote.py`) | hlídáno, `tests/test_leaks.py` |
| Dotaz na cílový remote selže (výpadek) a poplach nad tím, co remote už má, svádí k `--no-verify`; podvržená odpověď v `PUSH_REMOTE_CACHE` | Kontroluje se celá historie nové větve a hláška řekne proč; odpověď si kontroly předají jen přes adresář, který `pre-push` pro push založí sám | hlídáno, `tests/test_leaks.py` |
| Tajemství v popisu commitu nebo ve zprávě anotovaného tagu – gitleaks čte jen diff | Popisy commitů rozsahu a zpráva tagu jdou přes `gitleaks stdin`; falešný poplach tam vyjme jen allowlist v `.gitleaks.toml`, otisk ne. CI je nečte. | hlídáno, `tests/test_leaks.py` |
| Tajemství přidané až merge commitem (řešení konfliktu) – v `git log -p` merge diff nemá | Řádky, které merge přidal vůči všem rodičům (`git diff-tree --cc`), jdou přes `gitleaks stdin`; otiskem se tam vyjmout nedají | hlídáno, `tests/test_leaks.py` |
| Totéž v CI – `gitleaks detect` merge diff nečte | Nic | **accepted**: hook před pushem merge kontroluje a obejít ho jde jen vědomě z terminálu; v CI se dá stejná kontrola pustit později. |
| Tajemství v binárním souboru (NUL bajt, SQLite, xlsx, zip) | Nic – gitleaks binární obsah nečte, hook ani CI | **accepted**: omezení nástroje; hlásit každý binární soubor v pushi by tam, kde jsou binární podklady běžné, dalo víc falešných poplachů než zachycených úniků. |
| Hláška bez otisku svádí obejít falešný poplach `--no-verify` místo výjimky | Nález se vypisuje s otiskem, souborem a pravidlem, tajemství redigované | hlídáno, `tests/test_leaks.py` |
| Push z holého repozitáře (kořen kontejneru, `--mirror`) hook shodil, takže svádí k `--no-verify` | Hook pracovní strom nepotřebuje | hlídáno, `tests/test_leaks.py` |
| Zapsat soubor rovnou na GitHub přes `gh api` (`-X PUT …/contents/…`, `graphql` s mutací), které je povolené bez ptaní – push se nekoná | `git-guard.py` předloží ke schválení (`ask`, i v auto módu) každé `gh api` s metodou jinou než GET či s polem nebo tělem (`-f`, `-F`, `--field`, `--raw-field`, `--input`), i ve složeném příkazu a v `$(…)`; čtení projde | hlídáno, `tests/test_hooks.py` |
| Zápis přes API jinudy než `gh api` (`curl` s tokenem, alias `gh`) | Nic od hooku – tyhle tvary nejsou povolené bez ptaní, takže se ptá permission systém | **accepted**: hook dorovnává jen povolení `Bash(gh api:*)`; zbytek drží `settings.json` |
| Tajemství už na remote leží (pushnuté dřív, jinou cestou) | Nic – hook prochází jen nové commity | **accepted**: na remote ho najde CI; hook má zastavit nový únik, ne opakovaně hlásit starý. |
| Druh tajemství, který pravidla gitleaks neznají | Nic | **accepted**: kontrola je tak úplná jako sada pravidel gitleaks. |
| Otisk v `.gitleaksignore`, který nic nepotlačí – commit zmizelý po `--amend` či rebase, cesta přepsaná přejmenováním, řádek za koncem | `.github/gitleaksignore.py` v průběžné kontrole: commit (SHA-1 i SHA-256) dosažitelný z HEAD, větve či značky a cesta v něm s tím řádkem; otisk bez commitu stačí v pracovním stromu nebo v kterémkoli commitu té historie, protože ho gitleaks uplatní na celou | hlídáno, `tests/test_ci.py` |
| Překlep ve jménu pravidla v otisku | Nic před CI | **accepted**: ověřil by ho jen gitleaks nad celou historií v každé průběžné kontrole |

## Jména klientů v pushi do veřejného repozitáře (`githooks/pre-push`)

Hook při pushi na GitHub zjistí, jestli je repozitář veřejný, a projde odcházející commity – přidané řádky, cesty souborů a popisy. Najde-li jméno klienta, push zastaví. Jména bere za běhu ze soukromých zdrojů mimo repozitář, logiku drží `githooks/clients.py`. Brání omylu, ne úmyslu: kdo jméno schválně zkomolí, projde.

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| `git push --no-verify` z Claude, i zkrácený (`--no-verif`) | `git-guard.py` takový push zastaví | hlídáno, `tests/test_hooks.py` |
| Vypnout hook z Claude přepsaným `core.hooksPath` (`git -c core.hooksPath=… push`, `--config-env`), proměnnými `GIT_CONFIG_*`, `HOME` nebo `XDG_CONFIG_HOME` před příkazem či v `export` dřív v témže příkazu, aliasem s `--no-verify` | `git-guard.py` takový push zastaví | hlídáno, `tests/test_hooks.py` |
| Vypnout hook z Claude trvale – `git config core.hooksPath …` nebo `--unset` | `git-guard.py` zápis i smazání klíče zastaví, čtení pustí | hlídáno, `tests/test_hooks.py`. Cenou je, že nasazení globálních hooků z `README.md` (`git config --global core.hooksPath …`) musí spustit člověk. |
| Jméno tam, kde ho diff nemá – prázdný, binární nebo jen přejmenovaný soubor, cesta s diakritikou, řádek přidaný až merge commitem, jméno refu, zpráva anotovaného tagu, e-mail autora | Cesty se čtou ze seznamu souborů, ne z diffu, merge kombinovaným diffem, refy a tagy zvlášť | hlídáno, `tests/test_clients.py` |
| Commit se jménem pushnutý nejdřív do soukromého remote a pak novou větví do veřejného, i po `git remote set-url` nebo s `pushurl` jinam | U nové větve se vylučují jen commity, které má **cílový** remote – ptá se ho `git ls-remote` (`githooks/remote.py`), ne sledovaných větví | hlídáno, `tests/test_clients.py` |
| Dotaz na cílový remote selže | Jako v *Tajemství v pushi* | hlídáno, `tests/test_clients.py` |
| Zapsat soubor rovnou na GitHub přes `gh api`, bez pushe | `git-guard.py` zápis předloží ke schválení – jako v *Tajemství v pushi* | hlídáno, `tests/test_hooks.py` |
| Rozbitá odpověď sítě nebo soubor v jiném kódování než UTF-8 shodí kontrolu, a ta zastaví každý push | Chyba sítě znamená „nejde ověřit“, výstup gitu se dekóduje shovívavě | hlídáno, `tests/test_clients.py` |
| `git push --no-verify` z terminálu | Nic | **accepted**: je to cesta pro falešný poplach, o kterém rozhodne člověk; trvale se falešný poplach řeší výjimkou v soukromém seznamu. |
| Vypnout hook z terminálu, skriptem nebo vlastním `core.hooksPath` v projektu | Nic | **accepted**: je to vědomé obcházení, ne omyl, a hook proti vlastnímu úmyslu nechrání. Vlastní `core.hooksPath` v projektu je navíc zamýšlený: projekt smí mít vlastní hooky. |
| Dotaz na veřejnost repozitáře selže (výpadek, časový limit) | Kontroluje se, jako by repozitář veřejný byl | hlídáno, `tests/test_clients.py` |
| Jméno, které ve zdrojích není – nový klient bez složky v `~/Clients`, jméno člověka, doména, značka | Nic | **accepted**: kontrola je jen tak úplná jako zdroje jmen. Značky, podprojekty a domény se doplňují do soukromého seznamu ručně. |
| Zkomolené jméno, koncovka delší než tři písmena, jméno uprostřed slova (`myClient`), doména v e-mailu, který se v textu nevypisuje | Nic | **accepted**: delší koncovka nebo hledání uprostřed slova by přineslo víc falešných poplachů, než kolik úniků chytí. |
| Jméno uvnitř binárního souboru (obrázek, PDF, tabulka) | Nic – obsah binárního souboru se nečte, jen jeho cesta | **accepted**: binární podklady do tohoto repozitáře nepatří z jiných důvodů. |
| Push z jiného stroje bez `~/Clients` a `~/Context` | Nic – kontrola nemá jména | **accepted**: na jiném stroji se do tohohle repozitáře nepracuje. |
| Veřejný remote mimo GitHub | Nic – bere se jako soukromý | **accepted**: veřejné repozitáře jsou jen na GitHubu. |
| Soukromý repozitář se zveřejní i s historií | Nic – nic se nepushuje | **accepted**: hook vidí jen push. Zveřejnění je ruční krok v nastavení GitHubu a historii před ním je třeba projít ručně. |

## CI (`.github/workflows/contract.yml`, volaný z `verify.yml` a z projektů)

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Přepsat workflow v témže PR | Nic | **accepted**: repozitář nemá secrets, `GITHUB_TOKEN` je read-only a runner je efemérní, takže cizí kód nemá co ukrást. Podrobně v `.claude/CLAUDE.md`, `## Review`. |
| PR z forku spustí kontrakt z cizí větve | `fork-pr-contributor-approval` je na `first_time_contributors` | **accepted** pro přispěvatele, který už jednou prošel |
| Doinstalované nástroje projektu nejsou připnuté (`pip install ruff shellcheck-py` ve `verify.yml`) | Nic – vstup `install` je volba volajícího | **accepted** pro tenhle repozitář: nemá secret, který by šlo ukrást, `GITHUB_TOKEN` je read-only a runner je efemérní; připnutý lint by navíc zamrzl, protože nové verze hlásí nové nálezy. Gitleaks pro `tests/test_leaks.py` se v `install` stahuje připnutý s ověřeným otiskem (`tests/test_ci.py`) a posouvá se ručně – Dependabot do shellu nevidí. Nástroje sdíleného workflow samotného (gitleaks, semgrep) připnuté **jsou** a hlídá to `tests/test_ci.py`; akce jsou připnuté na SHA a hlídá je Dependabot (`.github/dependabot.yml`). |
| Vynechat krok kontraktu vstupem `skip` | Běh každý vynechaný krok ohlásí varováním a neznámé jméno ho shodí dřív, než se cokoli spustí; `caller.py` přijme jen vyjmenovaná jména kroků z výčtu v `run-contract.sh`, ne výraz `${{ }}` | hlídáno, `tests/test_ci.py`; vynechání samo **accepted** – je vidět v souboru i v logu běhu a `caller.py` hlídá omyl, ne úmysl (jako u `install`) |
| Úprava `skills/*/*.swift` mimo session (cizí PR, Dependabot) – tenhle repozitář volá CI se `skip: typecheck` | Až lokální průběžná kontrola na Macu (`typecheck`) | **accepted**: `swiftc` nad EventKit je jen na macOS a na macOS runner se čekalo tak dlouho, že GitHub běh rušil (`docs/decisions.md`, *CI běží na Linuxu, Swift jen lokálně*) |
| Podvrhnout pravidla semgrepu v klonu na připnutém commitu – úprava v pracovním stromu, symlink souboru či adresáře | `semgrep.py args` odmítne klon s neprázdným `git status --porcelain` a soubor pravidel, jehož skutečná cesta vede jinam | hlídáno, `tests/test_semgrep.py` |
| Dva soubory pravidel na tutéž cestu po `layout()` – jeden by tiše zmizel | Kolize je `LockError` v `args` i v `update` | hlídáno, `tests/test_semgrep.py` |
| Commit v zámku, který `git fetch` vezme za přepínač | Jen 40 znaků `0-9a-f`; chybějící zámek a nezapisovatelný cíl končí hláškou s kódem, ne tracebackem | hlídáno, `tests/test_semgrep.py` |
| Projekt zavolá sdílený workflow přes pohyblivý ref (`@main`, značka) | Krok *Konfigurační vrstva…* takové volání odmítne – rozhoduje `job.workflow_ref` | hlídáno, `tests/test_ci.py` (spuštěním té podmínky) |
| Projekt zůstane připnutý na starém commitu a opravy CI ho minou | Varování v běhu, když od připnutého commitu přibyla změna ve workflow, runneru, `verify.sh`, `links.py`, `order.py`, `semgrep.py` se zámkem, `caller.py`, `gitleaksignore.py` nebo `automerge.yml`; že výčet nic nevynechal, hlídá `tests/test_ci.py` | **accepted**: varování, ne pád – starší verze není chyba projektu a pád by shazoval CI bez jediné změny v něm. Dependabot to nevyřeší, protože tenhle repozitář nemá vydání ani značky, podle kterých by SHA posouval. |
| Projekt si sdílený workflow nevolá, nebo ho volá s osekanými spouštěči či bez `permissions` | Nic odsud – sdílený workflow, který neběží, nemá co hlídat | hlídá krátký test volajícího v každém projektu (`tests/test_ci.py` tam) |
| Zapsat zúžení, `if` nebo zápis tak, aby ho `caller.py` přehlédl (prázdný řádek, uvozovky, alias, flow styl, odsazení, `push:` pod `inputs`, volání v `run: \|`) | Přísný parser do struktury; zápis, který nezná, je nález | hlídáno, `tests/test_ci.py` |
| Volat osekanou kopii lokální cestou `./.github/workflows/contract.yml` | `caller.py` ji přijme jen tady | hlídáno, `tests/test_ci.py` |
| Zúžit `pull_request` přes `types` (`[closed]`) | `types` je zužující filtr | hlídáno, `tests/test_ci.py` |
| Obsahový projekt nahradí běh po pushi plánem, který neběží denně | `schedule` se posuzuje, chybí-li nebo je zúžený `push` či `pull_request`; vedle obou bez filtru je jen navíc | hlídáno, `tests/test_ci.py` |
| Denní cron častěji, v celou hodinu nebo neplatný | Minuta 1–59, hodina 0–23, zbytek `*` | hlídáno, `tests/test_ci.py` |
| Odemknout denní běh prázdným `.tests/` nebo symlinkem | Obsahový je jen projekt, jehož `.tests/` nese v gitu soubor | hlídáno, `tests/test_ci.py`; commitnutý `.tests/.keep` **accepted** – hlídá se omyl, ne úmysl |
| Soubor mimo UTF-8 shodí `caller.py` s kódem nálezu | Chyba čtení je kód 2 s hláškou | hlídáno, `tests/test_ci.py` |
| Vyřadit gitleaks, semgrep i kontrakt vstupem `install`, který běží před nimi (přepíše skripty v `~/.claude`, podstrčí nástroj přes `$GITHUB_PATH`), nebo `runs-on` s vlastním runnerem | Nic – `caller.py` z `with:` čte jen `skip` | **accepted**: kdo píše `install`, píše celý volající soubor a volání může rovnou smazat (jako *Přepsat workflow v témže PR*); `caller.py` hlídá omyl, ne úmysl |

## Slučování PR od Dependabotu (`.github/workflows/automerge.yml`)

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Zápis v jiném jobu, slučovací job bez `needs` na CI nebo nepřipnutý | `caller.py` | hlídáno, `tests/test_ci.py` |
| Ruční sloučení PR s červeným CI | Nic – Free nemá povinnou kontrolu | **accepted**: vědomá volba člověka |
| Patch či minor se škodlivým kódem, který CI nechytí; projekt s chabými testy | `cooldown` 7 dní v `dependabot.yml` | **accepted**: major a 0.x minor se samy neslučují |
| Sloučení odmítne konflikt nebo posunutá hlava PR – úloha je zelená s notice | `/next` vypíše PR otevřený déle než den | **accepted**: Dependabot přeskládá, sloučí další běh; jiná chyba `gh` červená |
| Sloučení pushne `GITHUB_TOKEN`, takže nad `main` nespustí CI ani nasazení z Actions (integrace hostingu ano) | Nic | **accepted**: CI prošlo nad PR sloučeným s tehdejším `main` |

## Zastavení destruktivního git příkazu (`git-guard.py` jako `PreToolUse` hook)

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Přeházet argumenty (`git push origin main --force`) | Hook čte celý příkaz a posuzuje přepínač jako **celé slovo**, ne prefix – právě proto vznikl | hlídáno, `tests/test_hooks.py` |
| Slepit krátké přepínače (`git clean -fx`, `-xdf`, `-ffd`) | U `clean` rozhoduje **obsah** přepínače, ne jeho tvar – výčet slepenin je vždycky děravý a `-fx` jím prošel | hlídáno, doplněno 20. 9. 2026 |
| Vypnout `clean.requireForce` a mazat holým `git clean` | U `clean` se neptáme na `-f`, ale na to, jestli je běh suchý – projde jen `-n` a `--dry-run` | hlídáno, doplněno 20. 9. 2026 |
| Oddělit příkaz bez mezery, závorkou nebo novým řádkem (`git status&&git push --force`, `(git push -f)`, přepsání na řádku pod heredocem) | Operátory shellu jsou samostatná slova i bez mezery, takže každý příkaz se posuzuje zvlášť – a argument dalšího příkazu (`date '+%F'` za `git push -q;`) se naopak nepočítá k pushi | hlídáno, doplněno 5. 11. 2026 |
| Schovat příkaz do aliasu (`git pf`, `git test`) | Alias se rozbalí z konfigurace gitu a posoudí znovu, do tří úrovní zanoření | hlídáno |
| Shellový alias (`!sh -c '…'`) | Nerozebírá se, ale **zastaví se** – u shellu nejde poznat, co spustí | hlídáno |
| Schovat příkaz do skriptu, který se spustí (`./deploy.sh`) | Nic – hook vidí jen text příkazu | **accepted**: skript je kód a čte ho člověk při psaní i revizi; hook brání ukliknutí, ne útoku. |
| Napsat příkaz přes proměnnou (`F=--force; git push $F`) | Nic – expanzi dělá shell až po hooku | **accepted**: je to vědomé obcházení, ne omyl, a hook proti vlastnímu úmyslu nechrání. |
| `git push --no-verify` jako obchvat `githooks/pre-push`, i zkrácený, a vypnutí hooků přes `core.hooksPath` nebo `GIT_CONFIG_*` | Zastaví se jako přepsání historie, s vlastním důvodem | hlídáno, `tests/test_hooks.py` |
| Proměnná prostředí před příkazem (`FOO=1 git push --force`), spouštěč s přepínačem (`env -i git …`), celá cesta ke gitu (`/usr/bin/git …`) | Přiřazení i přepínače spouštěče se přeskočí a za git se bere každé slovo, jehož poslední část cesty je `git` | hlídáno, doplněno 6. 12. 2026 – do té doby se takový příkaz nekontroloval vůbec |
| Schovat git do náhrady příkazu v uvozovkách nebo do zpětných apostrofů (`x="$(git push -f)"`, `` `git push -f` ``) | Nic – lexer bere obsah za jedno slovo; u `gh api` se tam hledá | **accepted**: vědomé obcházení jako přes proměnnou – destruktivní příkaz model do `$(…)` nepíše, a prohledávat to u gitu by tvrdě zastavilo i commit se zpětnými apostrofy ve zprávě. |
| Spouštěč s přepínačem, který bere hodnotu (`sudo -u uživatel git …`, `env -u VAR git …`) | Nic – hodnota se vezme za příkaz a úsek se přeskočí | **accepted**: model takový tvar nepotřebuje, je to vědomé obcházení. |
| `CLAUDE_NO_VERIFY` a spol. | Nic – hook na ně nesahá a běží vždy | – |
| Spustit to člověk z terminálu přes `!` | Nic | **accepted**, je to zamýšlená cesta: rozhodnutí přepsat historii patří člověku. |

**Nenahrazuje deny seznam, doplňuje ho.** Deny je levný a zastaví nejčastější tvar dřív, než se na cokoliv sáhne; hook dorovnává to, na co textový prefix nedosáhne. Zapsáno 20. 9. 2026 z nálezu `/review full`.

## Čtení tajemství přes shell (`secret-guard.py` jako `PreToolUse` hook)

Deny `Read(//**/…)` zastaví nástroj Read i souborové příkazy, které Claude Code v shellu rozpozná (`cat`, `head`, `tail`, `sed`, `tee` a cíle přesměrování – [Permissions](https://code.claude.com/docs/en/permissions)); jiné příkazy kolem něj procházely (`. ./.env`, `grep KEY .env`) a hodnota mohla skončit v transcriptu. Hook bere seznam tajemství z týchž deny pravidel a zastaví příkaz, jehož slovo odpovídá vzoru a odkazuje na existující soubor.

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Kód interpretu (`python3 -c "open('.env')"`, heredoc do `python3 -`) | Kód interpretu se prohledává po kouscích cesty | hlídáno, `tests/test_hooks.py` |
| Relativní cesta po `cd` (`cd sub && cat ../.env`) | Cesta se zkouší vůči `cwd` i vůči každému adresáři, který příkaz jmenuje | hlídáno |
| Jméno v proměnné (`F=.env; cat $F`), glob (`cat .e*`), rekurze (`grep -r KEY .`) | Nic – hook vidí text příkazu, ne expanzi shellu | **accepted**: je to vědomé obcházení, ne omyl, stejně jako u `git-guard.py`. Rekurzivní `grep` nad projektem je běžný a jeho blokování by hook vyřadilo z provozu; `rg` navíc gitignorované soubory sám přeskakuje. |
| Program, který si tajemství načte sám (`npm run dev`, `docker compose` s `env_file`) | Nic | **accepted**, je to zamýšlené: aplikace tajemství potřebuje a hodnota do kontextu nejde, dokud ji program nevypíše. Explicitní `--env-file .env` naopak zastaví, protože jméno stojí v příkazu. |
| Spustit to člověk přes `!` | Nic | **accepted**, je to zamýšlená cesta: rozhodnutí použít tajemství patří člověku. Výstup takového příkazu ale do kontextu jde, takže ho má člověk psát tak, aby hodnotu nevypsal. |
| Podvržený `envkeys.py`, který hodnoty vypíše | Hook pouští jen `envkeys.py` z `~/.claude` (porovnává vyřešenou cestu, ne jméno) a jen jeho vlastní úsek příkazu | hlídáno, `tests/test_hooks.py` |
| Úprava samotného `~/.claude/hooks/envkeys.py` tak, aby hodnoty vypsal | Nic – hook věří souboru, ne jeho obsahu | **accepted**: zápis do `~/.claude` je táž hranice jako zápis do hooku samotného; změnu nese diff a commit. |
| Soubor s tajemstvím mimo deny seznam (`config/database.yml`) | Nic | **accepted**: hook hlídá přesně deny seznam, nic navíc. Chybí-li v něm vzor, doplňuje se tam a hook ho převezme sám. |

## Tvar otázky na nález (`findings-guard.py` jako `PreToolUse` hook)

`skills/findings.md` předepisuje `header` `Nález N/celkem` nebo `Položka N/celkem`, ale test hlídal jen text skillů a session do `header` dala název tématu. Hook pozná otázku na položku podle záchytné volby (`Neopravovat`, `Zapsat do backlogu`, `Bezpředmětné`) a zastaví ji, nemá-li `header` ten tvar s pořadím od 1 do `celkem`.

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Otázka na položku bez záchytné volby (rozpor v `/learn`, položka, u které session záchytné volby vynechala) | Nic – bez nich hook otázku na položku od jiné otázky nerozezná | **accepted**: jiný spolehlivý signál v otázce není a poplach nad otázkou na rozsah nebo výběr výstupů by hook vyřadil z provozu. Vynechané záchytné volby jsou samy porušení normy, které hlídá text skillu. |
| Špatné `celkem` (`Nález 2/9`, když se ptá na šest položek) | Nic – hook nezná délku fronty | **accepted**: počet drží přehled v téže odpovědi a hook vidí jen jednu otázku. |

## Permission systém (`settings.json`)

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Zavolat zakázaný příkaz přes interpret (`python3 -c`, `osascript`) | Nic – deny porovnává text příkazu | **accepted**, je to vlastnost mechanismu a platí stejně pro `ask`. Skutečnou hranici proti modelu by dal jen sandbox; viz řádek o přímém zápisu souhlasu průběžné kontroly. |
| Git alias z `~/.gitconfig` (`git cc` = `add -A` + `--amend` + `--force`) | Delší aliasy jsou v deny jmenovitě | **částečně**: jednopísmenné (`a`, `c`, `p`, `m`) pokrýt nejdou, vzor `git c:*` by zablokoval i `git commit`. Drží to pravidlo v `~/.claude/standards/rules.md`, *Commituj jmenované cesty, ne `-A`*. |
| Pustit session v režimu bypass (`--dangerously-skip-permissions`), který vypne deny i hooky na povolení | `disableBypassPermissionsMode: "disable"` v `settings.json` | hlídáno, `tests/test_hooks.py`; zámek se dá smazat z téhož souboru, ale změna `settings.json` jde přes diff a commit |
| Model upraví `settings.json` nebo skript v `hooks/` a tím si vypne kontrolu nebo rozšíří oprávnění | Nic – deny `Edit` na ně v `settings.json` není | **nerozhodnuto**: deny by v tomhle repozitáři blokoval běžný vývoj hooků, a bez něj změnu zachytí jen diff, který autocommit rovnou pushne. |
| Nový destruktivní příkaz, na který vzor nemyslel | Nic | **accepted**: seznam je výčet, ne princip. Roste, když se něco objeví. |
| Deny `Read(...)` na tajemství obejde čtení přes Bash (`. ./.env`, `grep`, `cat`) | `secret-guard.py`, viz sekce výš | hlídáno od 3. 10. 2026 |
| Deny na `.env` obejde git hook, který zakládá odkaz za model | Nic | **accepted**, je to zamýšlené – viz *Převzetí lokálního stavu do worktree* výš. Je to jediná vědomá cesta kolem deny na tajemství. |

## Status line (`statusline.sh`)

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Cizí `.git/config` s `filter.*.clean` spustí program při čtení souborů | Konfigurace se před čtením prohledá a při nálezu se počet změn nevypíše | hlídáno, `tests/test_statusline.py` |
| Hodnota z JSONu vyhodnocená jako aritmetický výraz | Číselné vstupy projdou přes `num()` | hlídáno, od 14. 9. 2026 |
| Jiný git mechanismus spouštějící program, na který blacklist nemyslí | Nic | **accepted**: blacklist je výčet. Proti tomu stojí, že status line nespouští nic jiného než čtecí `git` příkazy. |

## Hlášení stavu do iTerm2 (`cc-status`)

Nainstalovala ji 2026-09-19 sama iTerm2 volbou *Install Claude Code Integration*: `cc-status` visí na deseti událostech hooků, takže běží nad **každým** repozitářem, kde běží Claude Code. Nic nevynucuje – hlásí jen, jestli Claude pracuje, čeká, nebo skončil. V registru je proto, že běží automaticky a dostává obsah hooku.

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Je to kompilovaná binárka uvnitř `iTerm.app`, takže se nedá přečíst, co dělá | Nic | **accepted**: je to cizí kód dodávaný s aplikací, ve které ta session stejně běží. Zvenčí je zjistitelné jen tolik, že čte JSON ze stdin a volá `it2 --status`. |
| Payload hooku, který dostane na stdin, nese cestu k projektu i text promptu (`UserPromptSubmit`) | Nic | **accepted**: příjemcem je lokální terminál, ve kterém se ten prompt právě napsal. Ven z počítače nejde nic. |
| Odinstalace z menu iTerm2 vyndá hooky, ale symlink `~/.config/iterm2/cc-status` a zapnuté Python API nechá | Nic | **accepted**: symlink sám nespouští nic, spouštěčem jsou hooky. |

## Hlášení prahu délky session (`handoff.py` jako `UserPromptSubmit` hook)

Nic nezastavuje – při odeslání zprávy změří z transcriptu velikost kontextu a počet volání a nad prahem z `skills/handoff.md` vloží modelu hlášku, jednou za práh. V registru je, protože běží automaticky nad každou session v každém projektu.

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Model hlášku dostane a přerušení nenabídne | Nic | **accepted**: hook dodává měřený údaj, který modelu chyběl; rozhodnutí z něj zůstává textovým pravidlem. Porušení je vidět v odpovědi hned po hlášce. |
| Dlouhý běh uvnitř jedné odpovědi, kde se zpráva neodešle | Nic – hook měří jen při odeslání zprávy | **accepted**: přerušení se nabízí uživateli, a ten odpovídá zprávou; měřit po každém nástroji by znamenalo číst celý transcript po každém volání. Pro tenhle případ zůstává v `handoff.md` odhad z rozsahu běhu. |
| Změněný formát transcriptu (jiný klíč `usage`, jiná značka kompaktace) | Nic – hook potichu změří nulu a mlčí | **accepted**: chyba hooku nesmí zablokovat zprávu, takže selhává potichu. Formát hlídá jen `tests/test_hooks.py` nad syntetickým transcriptem, ne nad skutečným. |
| Smazaný stavový soubor v `~/.local/state/claude-handoff/` | Prahy se ohlásí znovu | **accepted**: následek je jedna hláška navíc. |

## Hooky z pluginů (`enabledPlugins` v `settings.json`)

Plugin smí přinést vlastní `hooks/hooks.json` a zapíná se **jedním řádkem** v `enabledPlugins`. Do 27. 9. 2026 o téhle vrstvě registr nevěděl vůbec: test čte hooky ze `settings.json`, `githooks/` a `.github/`, tedy z míst, kde pluginové hooky nestojí. Dnes to hlídá `PluginHooks` v `tests/test_hooks.py` – **mlčí ale, když plugin na disku není**, protože `plugins/` je v `.gitignore` a v CI se nemá co měřit. Co se s pluginem dělá, než přibude, a jak se zachází s jeho aktualizacemi, drží `~/Context/Coding/quality.md`, *Plugin a MCP server jsou kód s tvými právy*.

**`superpowers@claude-plugins-official`** – `SessionStart` (i po `/clear` a `/compact`) vloží do kontextu obsah svého skillu `using-superpowers` obaleného do `<EXTREMELY_IMPORTANT>`.

| Čím se obejde | Co to chytí | Stav |
|---|---|---|
| Vkládá si do každé session instrukce, které se tvářejí jako nadřazené („you do not have a choice“) | Nic – je to text v kontextu, ne mechanismus | **accepted**: podle `~/.claude/standards/rules.md`, *Přednost pravidel*, je pobídka harnessu **poslední** v pořadí, tedy pod tímhle repozitářem i pod pokynem uživatele. Co ta vsuvka žádá, se posuzuje, nevykonává. |
| Čte soubor z adresáře pluginu, který se samoaktualizuje | Nic – obsah se může změnit bez schválení | **accepted**: je to `cat` skillu z oficiálního marketplace a výstup jde jen do kontextu téhle session, ne ven ze stroje. Kdyby se plugin začal chovat jinak, projeví se to vsuvkou, která je v každé session vidět. |

**Zrušený plugin sem nepatří, ale jeho odstranění má stopu.** `gitkraken-hooks` byl 27. 9. 2026 odstraněný úplně – ze `settings.json`, z marketplace i z cache –, protože se vrátil zapnutý potřetí (8. 9. vypršelo umlčení nálezu, 18. 9. vypnut po měření, 27. 9. zpátky). Proti čtvrtému kolu drží jmenovitá kontrola v `tests/test_hooks.py`; důvody a měření jsou v `decisions.md`.
