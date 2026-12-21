# Nezávislá zkouška CI: denní režim v `caller.py`, zámek semgrepu

Výstup agenta bez kontextu session, který autorovu kontrolu zkoušel obejít (`docs/todo.md`, *Nezávislá zkouška vynucovacích vrstev z 20.–21. 12. 2026*). Doslova, neověřeno hlavní session; ověření a vypořádání nálezů stojí v `standards/bypass.md` a testech. Agentův pomocný skript `caller_cases.py`, na který odkazují reprodukce, v repozitáři nezůstal – spustitelný kód sem nepatří (`tests/test_skills.py`, pokrytí kontraktem); jeho případy přecházejí do `tests/test_ci.py`.

```json
{
  "status": "nálezy",
  "findings": [
    {
      "layer": "caller.py",
      "direction": "propuštění",
      "summary": "Filtr, který zužuje spouštěče, kontrola nevidí, když stojí za prázdným řádkem v bloku `on:`, když má klíč v uvozovkách (`'branches':`) nebo když přijde přes YAML alias. Workflow pak projde s kódem 0, i když CI běží jen na neexistující větvi.",
      "reproduction": "Vstupy: (a) `on:\\n  push:\\n  pull_request:\\n\\n    branches: [nikdy]`; (b) `on:\\n  push:\\n    'branches': [nikdy]\\n  pull_request:\\n    'branches': [nikdy]`; (c) `env: &f\\n  branches: nikdy\\non:\\n  push: *f\\n  pull_request: *f`, vždy s `permissions: contents: read` a připnutým `uses:`. Příkaz: `uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" narrow_after_blank narrow_quoted_key narrow_anchor`",
      "observed": "rc=0 ve všech třech případech; PyYAML ukáže `pull_request: {branches: [nikdy]}`, respektive totéž u `push`",
      "expected": "rc=1 a hláška „spouštěče jsou zúžené filtrem `branches:`“",
      "cause": "`trigger_problems` (ř. 67): regex bloku `(?:[ \\t]+\\S.*\\n)+` skončí na prvním prázdném řádku. Řádek 72 hledá podřetězec `f\"{n}:\"`, takže nenajde `'branches':` a nevidí obsah aliasu. Podporu aliasů na GitHubu jsem neověřil, sémantiku YAML ano.",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "caller.py",
      "direction": "propuštění",
      "summary": "Přítomnost spouštěče se hledá jako klíč v libovolné hloubce bloku a `uses:` i cron kdekoli v textu. Projde proto workflow, který reálně běží jen ručně, workflow, který contract.yml vůbec nevolá, i obsahový projekt bez skutečného `schedule`.",
      "reproduction": "Vstupy: (a) `on:\\n  workflow_dispatch:\\n    inputs:\\n      push:\\n        description: x\\n      pull_request:\\n        description: y`; (b) obsahový projekt s `on:\\n  workflow_dispatch:\\n    inputs:\\n      schedule:\\n        description: |\\n          - cron: '17 4 * * *'`; (c) skutečný cron s klíčem v uvozovkách `- \"cron\": '0 0 1 1 *'` a falešný denní cron v `description: |`; (d) job bez volání, jehož `run: |` obsahuje řádek `uses: jantichy/claude/.github/workflows/contract.yml@<sha>`. Příkaz: `uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" nested_push_inputs nested_schedule_content real_cron_quoted_key_plus_fake uses_in_block_scalar`",
      "observed": "rc=0 ve všech čtyřech; PyYAML: `on: {workflow_dispatch: {inputs: {...}}}`, cron `0 0 1 1 *` a jobs bez `uses`",
      "expected": "rc=1",
      "cause": "ř. 61, 74 a 79 (`(?m)^\\s+{t}:` v jakékoli hloubce), CRON ř. 49 (čte i obsah textového bloku), USES ř. 36–39 (kterýkoli řádek souboru). Kontroly jdou regexem nad textem, ne nad strukturou YAML.",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "caller.py",
      "direction": "propuštění",
      "summary": "Právo k zápisu na úrovni jobu, které volaný workflow zdědí, projde, je-li hodnota v uvozovkách, má-li za sebou komentář nebo je zapsaná ve flow stylu.",
      "reproduction": "K platnému volání přidat pod `jobs.contract` jednu z variant `permissions:\\n      contents: write # kvůli release`, `contents: 'write'` nebo `permissions: {contents: write}`. Příkaz: `uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" write_comment write_quoted write_flow`",
      "observed": "rc=0; PyYAML: `jobs.contract.permissions = {contents: write}`",
      "expected": "rc=1, „workflow si nárokuje zápis“",
      "cause": "ř. 102: regex `^\\s*[a-z][a-z-]*:[ \\t]*(write|write-all)[ \\t]*$` chce holou hodnotu na konci řádku",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "caller.py",
      "direction": "propuštění",
      "summary": "Podmínku `if:` na jobu kontrola nevidí, když má workflow odsazení po čtyřech mezerách (`if:` je pak na osmi) nebo když je klíč v uvozovkách. `if: false` tak tiše vypne CI.",
      "reproduction": "`on:\\n    push:\\n    pull_request:\\npermissions:\\n    contents: read\\njobs:\\n    contract:\\n        if: false\\n        uses: jantichy/claude/.github/workflows/contract.yml@0ea33c8d6937a237ae6487cea7cc27a9043acc1a`. Příkaz: `uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" if_4space_indent if_quoted_key`",
      "observed": "rc=0; PyYAML: `jobs.contract.if = False`. Zbytek kontrol odsazení po čtyřech zvládne, takže soubor jinak projde celý.",
      "expected": "rc=1, „job je podmíněný `if:`“",
      "cause": "ř. 96: `(?m)^ {4}if:\\s` hledá právě čtyři mezery a holý klíč",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "caller.py",
      "direction": "propuštění",
      "summary": "Volání lokální cestou `./.github/workflows/contract.yml` se přijme v každém projektu, ne jen v `jantichy/claude`. Projekt si tak může zkopírovat (a libovolně osekat) vlastní contract.yml a kontrola projde – tedy přesně ta kopie, kterou má sdílené CI vyloučit.",
      "reproduction": "Projekt mimo `~/.claude` s `on:\\n  push:\\n  pull_request:\\npermissions:\\n  contents: read\\njobs:\\n  contract:\\n    uses: ./.github/workflows/contract.yml`. Příkaz: `uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" uses_local_copy`",
      "observed": "rc=0. V CI navíc krok *Konfigurační vrstva…* při shodě `WORKFLOW_REPOSITORY == CALLER` přeskočí kontrolu SHA a do `~/.claude` naklonuje repozitář projektu.",
      "expected": "rc=1 všude kromě `jantichy/claude`",
      "cause": "USES ř. 36–39: lokální větev regexu nemá podmínku na repozitář. Test `lokální volání` ji přijímá v libovolném tempu.",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "caller.py",
      "direction": "propuštění",
      "summary": "Vstupy `with:` kontrola neomezuje. `install` je libovolný shell, který běží před gitleaksem, semgrepem i kontraktem: může přepsat `~/.claude/.github/run-contract.sh`, `semgrep.py` či zámek, nebo přes `$GITHUB_PATH` podvrhnout `semgrep`. `runs-on` může poslat běh na self-hosted runner.",
      "reproduction": "Platné denní volání a k němu `with:\\n      install: printf '#!/bin/sh\\\\nexit 0\\\\n' > ~/.claude/.github/run-contract.sh; echo \"$RUNNER_TEMP/fake\" >> \"$GITHUB_PATH\"`. Příkaz: `uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" install_neutralize runs_on_self_hosted`",
      "observed": "caller.py vrátí rc=0. Účinek na GitHubu jsem nespouštěl – plyne z pořadí kroků v contract.yml: klon `~/.claude`, pak `install`, pak gitleaks, semgrep a kontrakt.",
      "expected": "Vědomé rozhodnutí v bypass.md, nebo kontrola, že `install` nesahá na `~/.claude` a `$GITHUB_PATH`/`$GITHUB_ENV`.",
      "cause": "Řádek v bypass.md k `install` přijímá jen nepřipnuté nástroje. O tom, že `install` umí vyřadit sdílené kontroly, mlčí; caller.py `with:` nečte.",
      "known": "nový",
      "severity": "střední",
      "verified": false
    },
    {
      "layer": "caller.py",
      "direction": "propuštění",
      "summary": "U cronu se kontroluje jen den, měsíc a den v týdnu; minuta a hodina ne. Projde neplatný cron (`0 25 * * *`, `x y * * *`), který GitHub nespustí, a cron v celou hodinu (`0 0 * * *`), ačkoli checks.md tvrdí, že tvar hlídá caller.py a minuta má být mimo celou hodinu. Projde i `* 4 * * *` či `* * * * *` (běh každých 5 minut), který pálí sdílený limit minut, kvůli kterému denní režim vznikl.",
      "reproduction": "Obsahový projekt (`mkdir .tests`) s `on:\\n  schedule:\\n    - cron: '* 4 * * *'\\n  workflow_dispatch:` (nebo `'0 25 * * *'`, `'0 0 * * *'`). Příkaz: `uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" cron_invalid_hour cron_garbage_minute cron_full_hour cron_every_minute`",
      "observed": "rc=0 ve všech případech",
      "expected": "Neplatná minuta či hodina odmítnuta; podle docstringu („jednou denně“) a checks.md i `*` nebo krok v minutě či hodině a minuta 0.",
      "cause": "`daily_problems` ř. 59: ověřuje jen `c.split()[2:] == ['*','*','*']`. Jak GitHub naloží s neplatným cronem v čistě plánovaném workflow, jsem neověřoval.",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "caller.py",
      "direction": "propuštění",
      "summary": "`pull_request: types: [closed]` (nebo `[labeled]`) se nebere jako zužující filtr. Kontrola PR z forku tak poběží až po zavření PR.",
      "reproduction": "`on:\\n  push:\\n  pull_request:\\n    types: [closed]` + permissions a připnuté `uses:`. Příkaz: `uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" pr_types_only`",
      "observed": "rc=0",
      "expected": "rc=1, nebo vědomé přijetí (`push` dál běží na každý push do repozitáře)",
      "cause": "NARROWING ř. 40 neobsahuje `types`",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "caller.py",
      "direction": "falešný poplach",
      "summary": "Komentář na konci řádku shodí legitimní workflow, a to často zavádějící hláškou. U `- cron: '17 4 * * *' # denně` hlásí „`schedule` nemá žádný cron – CI se nespouští“, bez uvozovek „cron `17 4 * * * # denně` neběží každý den“. U `uses: …@<sha> # 2026-12-21` hlásí „nevolá contract.yml – nebo ho volá bez připnutí“, u `contents: read # jen čtení` „chybí permissions“ a u `on: # spouštěče` „chybí blok `on:`“.",
      "reproduction": "`uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" cron_trailing_comment cron_unquoted_comment uses_trailing_comment perm_comment on_trailing_comment on_trailing_space`",
      "observed": "rc=1 se zmíněnými hláškami; PyYAML přitom ve všech případech čte platný denní cron, připnuté uses i `contents: read`. Totéž udělá mezera za `on:`.",
      "expected": "rc=0. Komentář za SHA je v tomhle repozitáři běžná konvence (`# v7.0.1` v contract.yml).",
      "cause": "`body()` ř. 43–46 odstraní jen celé komentářové řádky; regexy CRON ř. 49, USES ř. 38, `on:` ř. 67 (`^on:\\n`) a permissions ř. 100 končí `\\s*$`",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "caller.py",
      "direction": "falešný poplach",
      "summary": "Prázdný řádek uvnitř bloku `on:` uřízne všechny spouštěče za ním. Denní `schedule` + prázdný řádek + `workflow_dispatch` hlásí „chybí `workflow_dispatch`“ a `push` + prázdný řádek + `pull_request` hlásí „nespouští se na pull_request“.",
      "reproduction": "`uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" on_blank_line_daily on_blank_line_push`",
      "observed": "rc=1; PyYAML vidí oba spouštěče",
      "expected": "rc=0",
      "cause": "`trigger_problems` ř. 67: `(?:[ \\t]+\\S.*\\n)+` nepustí prázdný řádek. Stejná příčina jako u propuštění filtru za prázdným řádkem.",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "caller.py",
      "direction": "falešný poplach",
      "summary": "Obsahový projekt, který běží na `push` i `pull_request` a navíc má `schedule` (třeba týdenní, nebo bez `workflow_dispatch`), se odmítne. Vývojový projekt s týmž souborem přitom projde – obsahový je tak přísnější než vývojový, i když běží na každý push.",
      "reproduction": "Obsahový projekt s `on:\\n  push:\\n  pull_request:\\n  schedule:\\n    - cron: '17 4 * * 1'`. Příkaz: `uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" content_push_pr_weekly content_push_pr_daily_no_dispatch`",
      "observed": "rc=1: „cron `17 4 * * 1` neběží každý den“ a „chybí `workflow_dispatch`“",
      "expected": "rc=0: jsou-li `push` a `pull_request` bez filtru, je `schedule` jen navíc",
      "cause": "ř. 74–75: v obsahovém projektu přítomnost `schedule` vždy přepne na `daily_problems` a vrátí se před kontrolou push/PR",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "caller.py",
      "direction": "falešný poplach",
      "summary": "Platné, ale méně obvyklé zápisy kontrola odmítne. Jde o cron „každý den“ jinak než `* * *` (`*/1`, `0-6`), `on: [push, pull_request]`, `'on':`, `uses:` v uvozovkách, `permissions` s jiným klíčem před `contents: read` a BOM na prvním řádku `on:`. Soubor, který není v UTF-8, skončí tracebackem s rc=1 – stejným kódem jako nález.",
      "reproduction": "`uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\" cron_star_slash_1 cron_dow_0_6 on_flow_list on_quoted_key uses_quoted perm_second_key`; latin-1: `d=$(mktemp -d); mkdir -p $d/.github/workflows; printf '# koment\\xe1\\n' > $d/.github/workflows/verify.yml; python3 ~/.claude/.github/caller.py $d/.github/workflows/verify.yml; echo $?`",
      "observed": "rc=1 s věcně nepravdivou hláškou („chybí blok `on:`“, „nevolá contract.yml“, „chybí permissions“); u latin-1 `UnicodeDecodeError` a rc=1",
      "expected": "Buď přijmout, nebo hláška, která řekne, který zápis kontrola nezná. U nečitelného souboru rc=2.",
      "cause": "Pevné textové tvary v regexech ř. 38, 59, 67, 100; `main` ř. 114 chytá jen `OSError`, ne `UnicodeDecodeError`",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "caller.py",
      "direction": "propuštění",
      "summary": "Za obsahový projekt se považuje každý, kdo má `.tests` jako adresář – i prázdný, symlink kamkoli nebo vedle běžného `tests/`. Vývojový projekt si tak denní režim odemkne souborem `.tests/.keep`.",
      "reproduction": "`uv run --no-project --with pyyaml==6.0.2 python3 -I /private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py ~/.claude/.github/caller.py \"$(mktemp -d)\"` (souhrnné řádky `.tests=empty_dir` a `.tests=symlink_dir`)",
      "observed": "denní workflow vrátí rc=0 s prázdným `.tests/` i se symlinkem; `.tests` jako soubor nebo rozbitý symlink znamená standardní režim (rc=1)",
      "expected": "Rozhodnutí, jestli obsahovost stačí odvodit z existence adresáře. Prázdný adresář git nenese, takže lokálně projde a v CI spadne.",
      "cause": "`is_content` ř. 84–87: `(parents[2] / '.tests').is_dir()` sleduje symlinky a nedívá se do adresáře",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "contract.yml",
      "direction": "nenasazení",
      "summary": "Varování „posuň SHA v uses:“ nesleduje `.github/caller.py` ani `.github/gitleaksignore.py`, přestože je testy projektů v CI pouštějí z připnutého klonu. Oprava caller.py – i zavedení denního režimu – se tak do projektu s plánovaným během nedostane a nic na to neupozorní. Obsahový projekt, který přejde na denní běh se starým SHA, dostane v CI červenou s hláškou „nespouští se na push“ a bez nápovědy.",
      "reproduction": "`git -C ~/.claude log --oneline 7479504^..7479504 -- .github/workflows/contract.yml .github/run-contract.sh hooks/verify.sh skills/links.py skills/order.py .github/semgrep.py .github/semgrep.lock | wc -l` (vypíše 0) vs. `git -C ~/.claude log --oneline 7479504^..7479504 -- .github/caller.py | wc -l` (vypíše 1); `git -C ~/.claude show 7479504^:.github/caller.py > /tmp/old.py; python3 /tmp/old.py <denní verify.yml v projektu s .tests>`",
      "observed": "0 změn ve sledovaném seznamu; starý caller.py vrátí rc=1 „nespouští se na push / pull_request“",
      "expected": "Varování i pro caller.py a gitleaksignore.py",
      "cause": "contract.yml ř. 81–82: výčet souborů pro `behind`. Řádek v bypass.md a checks.md opakují tentýž neúplný výčet.",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "semgrep.py",
      "direction": "propuštění",
      "summary": "`args` ověřuje jen `HEAD` klonu, ne pracovní strom. Klon na připnutém commitu s upraveným nebo symlinkovaným souborem pravidel projde a do `<cíl>` se zkopíruje podvržený obsah.",
      "reproduction": "Pravidla stáhnout jako CI (`git init r; git -C r fetch --depth 1 https://github.com/semgrep/semgrep-rules $(python3 ~/.claude/.github/semgrep.py commit); git -C r checkout FETCH_HEAD`), pak `printf 'rules: []\\n' > r/python/cryptography/security/insecure-hash-algorithms-md5.yaml; python3 ~/.claude/.github/semgrep.py args r cfg; echo $?; cat cfg/python/cryptography/security/insecure-hash-algorithms-md5/rule.yaml`",
      "observed": "rc=0 a v `<cíl>` leží `rules: []`; totéž se symlinkem ven z klonu",
      "expected": "rc=1 při změně v pracovním stromu (`git status --porcelain`) nebo u symlinku",
      "cause": "`args` ř. 96–108: jen `rev-parse HEAD` a `is_file()`, `shutil.copyfile` sleduje symlinky. V reálné cestě contract.yml se klon stahuje ve stejném kroku těsně před `args`, takže zvenku dosažitelné to je nanejvýš přes `install`.",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "semgrep.py",
      "direction": "propuštění",
      "summary": "Dva configy, které se po převodu na malá písmena a bez přípony rozloží na stejnou cestu (`a/Foo.yaml` a `a/foo.yml`), se tiše přepíšou. Semgrep pak dostane dvakrát týž soubor a pravidla prvního neběží, i když je zámek vyjmenovává.",
      "reproduction": "Kopie skriptu se zámkem vedle sebe: `/private/tmp/claude-501/s/988443403834/scratchpad/ci-semgrep/copy/semgrep.py`. Fake repozitář s `a/Foo.yaml` (pravidlo `one` na `eval`) a `a/foo.yml` (pravidlo `two` na `exec`), zámek `commit <HEAD>\\nconfig a/Foo.yaml\\nconfig a/foo.yml`, `python3 copy/semgrep.py args fake cfg-d`, pak semgrep nad `eval(x)\\nexec(y)`",
      "observed": "rc=0; dvakrát `--config a/foo/rule.yaml`; semgrep nahlásí jen `a.foo.two`",
      "expected": "LockError při kolizi `layout()`",
      "cause": "`layout` ř. 88–91 + `args` ř. 110–114 bez kontroly duplicity. Dnešní zámek ani klon kolizi nemá (ověřeno), hrozí až s budoucím `update`.",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "semgrep.py",
      "direction": "falešný poplach",
      "summary": "Na neobvyklém vstupu skript spadne tracebackem místo hlášky, nebo zámek ověří slabě. Chybějící zámek a nezapisovatelný `<cíl>` končí tracebackem (`FileNotFoundError`, `PermissionError`). BOM v zámku hlásí „nečitelný řádek“ a commit velkými písmeny nesouhlasí s `rev-parse`. Naopak `commit` přijme jakýchkoli 40 znaků bez mezer, i `--upload-pack=…`, které pak contract.yml předá `git fetch` jako poziční argument.",
      "reproduction": "Kopie skriptu `/private/tmp/claude-501/s/988443403834/scratchpad/ci-semgrep/copy/semgrep.py`: `rm copy/semgrep.lock; python3 copy/semgrep.py commit`; `sed 's/^commit .*/commit --upload-pack=touch${IFS}pwned;#xxxxxxxx/' copy/semgrep.lock.orig > copy/semgrep.lock; python3 copy/semgrep.py commit`",
      "observed": "traceback u chybějícího zámku i nezapisovatelného cíle; nehexový commit se vypíše s rc=0",
      "expected": "LockError s hláškou a rc 1/2; `commit` ověřený jako `[0-9a-f]{40}`",
      "cause": "`main` ř. 200–213 chytá jen `LockError`; `read_lock` ř. 74 kontroluje jen délku. Dosažitelné jen ruční úpravou zámku v tomhle repozitáři.",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    }
  ],
  "tried_without_finding": [
    "caller.py: CRLF, odsazení po čtyřech mezerách (`on`/cron/`uses`/permissions), sekvence cronů na úrovni klíče, cron v dvojitých uvozovkách a dva denní crony projdou správně",
    "caller.py: vývojový projekt s denním během odmítnut; `.tests` jako soubor nebo rozbitý symlink znamená standardní režim; `if:` na jobu v denním režimu (dvě mezery) chycen; `continue-on-error` chycen; adresář místo souboru vrátí rc=2",
    "caller.py: víc YAML dokumentů se špatným prvním dokumentem chytí (rc=1)",
    "neověřeno: duplicitní klíč `on:` (dobrý blok první, `on: workflow_dispatch` druhý) – caller.py rc=0, PyYAML bere poslední; jak se zachová GitHub, nejde ověřit bez pushe. Totéž platí pro opačné pořadí dokumentů `---`",
    "neověřeno: plánovaný běh jen nad výchozí větví (větve z worktree layoutu CI nikdy nevidí, dokud se nesloučí) a automatické vypnutí plánu ve veřejném repozitáři po 60 dnech bez aktivity – chování GitHubu, bez pushe nejde ověřit. Context i Speaking jsou připnuté na 0ea33c8, který denní režim obsahuje, a jejich test volá caller.py stejně jako checks.md",
    "semgrep.py reálnou cestou (fetch připnutého commitu jako v CI): `args` rc=0, 552 configů → semgrep 1.189 nahlásí 560 Code rules; sada ID z rozložených souborů minus excludy = 560/560 shodných s dnešním registrem `p/owasp-top-ten`, všechny 3 excludy trefí existující ID",
    "semgrep.py: jiný commit, neexistující klon, prázdný zámek, zámek jen s hlavičkou, absolutní cesta a `..` odmítnuty; dvojí `commit` → platí poslední, ale nesoulad chytí kontrola HEAD; duplicitní `config` je neškodný",
    "semgrep.py: v připnutém klonu nejsou symlinky ani kolize jmen (velikost písmen, `.yaml`/`.yml`); žádný config nezačíná prefixem, který semgrep čte jako registr (`r/`, `p/`, `s/`) nebo jako `~`",
    "contract.yml: exclude začínající `-` vede k hlasitému pádu semgrepu (rc 2, „needs an argument“); hodnoty bez mezer + `set -f` brání rozdělení a globování",
    "contract.yml: projektový `.semgrepignore` platí, i když semgrep běží z `<cíl>` (ověřeno se semgrepem 1.189 lokálně; verzi 1.177 z CI jsem nepouštěl)"
  ]
}
```

Pomocný skript se všemi případy pro caller.py: `/private/tmp/claude-501/s/988443403834/scratchpad/ci-tools/caller_cases.py`. Klon pravidel, kopie semgrep.py a fake repozitáře jsou v `/private/tmp/claude-501/s/988443403834/scratchpad/ci-semgrep/`. Mimo scratchpad jsem nic neměnil, nic necommitoval ani nepushoval a na GitHubu nic nespouštěl.
