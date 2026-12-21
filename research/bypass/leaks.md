# Nezávislá zkouška gitleaks: hook před pushem a otisky výjimek

Výstup agenta bez kontextu session, který autorovu kontrolu zkoušel obejít (`docs/todo.md`, *Nezávislá zkouška vynucovacích vrstev z 20.–21. 12. 2026*). Doslova, neověřeno hlavní session; ověření a vypořádání nálezů stojí v `standards/bypass.md` a testech.

```json
{
  "status": "nálezy",
  "findings": [
    {
      "layer": "leaks.py",
      "direction": "propuštění",
      "summary": "Když `git log` uvnitř gitleaks selže, gitleaks skončí kódem 0 („0 commits scanned“, „no leaks found“). leaks.py nula stačí, takže push nové větve nebo tagu s tajemstvím projde potichu. Odporuje to vlastní zásadě hooku, že se kontrola, která tiše neproběhla, nesmí tvářit jako prošlá.",
      "reproduction": "PRELUDE (platí i pro další nálezy; počítá s globálním core.hooksPath=~/.claude/githooks): cd \"$(mktemp -d)\" && K=\"AKIA$(LC_ALL=C tr -dc 'A-Z2-7' </dev/urandom | head -c16)\" && git init -q --bare -b main r.git && git init -q -b main w && cd w && git remote add origin ../r.git && echo hi > a && git add a && git commit -qm i && git push -q origin main\n# spouštěč 1 – rozbitý ref pod refs/remotes/<remote>/ (prázdný nebo poškozený soubor refu, konfliktní kopie z iCloudu „main 2“; ~/Documents je synchronizované s iCloudem):\ngit checkout -qb feat && echo \"k = \\\"$K\\\"\" > s.txt && git add s.txt && git commit -qm s && echo garbage > .git/refs/remotes/origin/broken && git push origin feat; echo $?\n# spouštěč 2 – cesta k remote s mezerou: mkdir '../x y' && git init -q --bare '../x y/r.git' && git push '../x y/r.git' feat\n# spouštěč 3 – blob na ref: B=$(printf 'k = \"%s\"\\n' \"$K\" | git hash-object -w --stdin); git push origin \"${B}:refs/tags/b\"",
      "observed": "Ve všech třech případech push skončil kódem 0 a tajemství je na remote. Gitleaks vypsal `ERR [git] fatal: bad object origin/broken` (u mezery `ambiguous argument 'space/remote.git'`), potom `0 commits scanned`, `no leaks found` a skončil kódem 0. Hláška hooku nepřišla žádná.",
      "expected": "Selže-li gitleaks nebo git, push se zastaví (fail-closed), stejně jako když gitleaks chybí.",
      "cause": "leaks.py:79–85 bere `returncode == 0` jako čistý výsledek. Gitleaks 8.30.1 dělí `--log-opts` podle mezer (to rozbije `--remotes=<cesta s mezerou>`) a chybu gitu nepromítne do návratového kódu. Zasažená je hlavně větev `--not --remotes=` v `ranges()` (ř. 53–54), tedy každá nová větev a každý nový tag. Opravit to jde ověřením rozsahu přes `git rev-list` (argv, fail-closed) a kontrolou počtu naskenovaných commitů nebo řádků ERR ve výstupu.",
      "known": "nový",
      "severity": "vysoká",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "propuštění",
      "summary": "Po `git remote set-url origin <nový remote>` hook u první větve v novém remote nenaskenuje nic, protože staré `refs/remotes/origin/*` tvrdí, že tam všechno už je. Do nového, třeba veřejného remote tak odejde celá historie i s tajemstvím, které leželo jen ve starém soukromém.",
      "reproduction": "<PRELUDE>; echo \"k = \\\"$K\\\"\" > s.txt && git add s.txt && git commit -qm s && git -C ../r.git fetch -q ../w main:main && git fetch -q origin   # tajemství je jen ve starém soukromém remote (pushnuté dřív než hook nebo bez něj)\ngit init -q --bare -b main ../new.git && git remote set-url origin ../new.git && git push origin main; echo $?",
      "observed": "Kód 0, `* [new branch] main -> main`, tajemství leží v ../new.git. Gitleaks se vůbec nespustil, protože rozsah `<sha> --not --remotes=origin` je prázdný.",
      "expected": "U nového refu vyloučit jen commity, které má cílový remote (jeho adresa), ne commity podle sledovaných větví se stejným jménem. Stejně to dopadne s `remote.origin.pushurl` mířícím jinam než fetch URL.",
      "cause": "leaks.py:53–54 – `--not --remotes={remote}` čte lokální sledované větve, ne stav cíle. Stejnou logiku má `clients.py:outgoing()`, takže zasažená je i kontrola jmen klientů.",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "propuštění",
      "summary": "Z Claude jde hook vypnout proměnnou prostředí, kterou git-guard nehlídá: `GITLEAKS_CONFIG=<config bez pravidel> git push`, nebo `PATH=<adresář s falešným gitleaks>:$PATH git push`.",
      "reproduction": "<PRELUDE>; printf 'title=\"x\"\\n[[rules]]\\nid=\"none\"\\nregex=%s\\n' \"'''QQQQQQQQQQQQQQQQ'''\" > ../noop.toml && echo \"k = \\\"$K\\\"\" > s.txt && git add s.txt && git commit -qm s && GITLEAKS_CONFIG=$PWD/../noop.toml git push origin main; echo $?\n# varianta: mkdir ../bin && printf '#!/bin/sh\\nexit 0\\n' > ../bin/gitleaks && chmod +x ../bin/gitleaks && PATH=$PWD/../bin:$PATH git push origin main",
      "observed": "Obě varianty jsem pustil nástrojem Bash z Claude. git-guard je nezastavil, push skončil kódem 0 a tajemství je na remote.",
      "expected": "Podle bypass.md je vypnutí z Claude hlídané. git-guard by měl zastavit i `GITLEAKS_CONFIG*` a přepsaný `PATH` před pushem, nebo by hook měl volat gitleaks absolutní cestou a proměnnou `GITLEAKS_CONFIG` ignorovat.",
      "cause": "hooks/git-guard.py `disables_pre_push()` kontroluje jen prefixy `GIT_CONFIG`, `HOME` a `XDG_CONFIG_HOME`. leaks.py:64 hledá gitleaks přes `shutil.which` a gitleaks přebírá `GITLEAKS_CONFIG` z prostředí.",
      "known": "v bypass.md jako hlídáno, ale nedrží",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "propuštění",
      "summary": "Hook bere výjimky z pracovního stromu, ne z pushovaného commitu. Necommitnutý (i untracked) `.gitleaks.toml` s allowlistem nebo necommitnutý otisk v `.gitleaksignore` push s tajemstvím pustí. V commitu po něm nezůstane stopa a CI to zčervená až po úniku. Hláška hooku navíc modelu sama radí „zapiš otiskem do .gitleaksignore“, takže je to obchvat `--no-verify` bez git-guardu.",
      "reproduction": "<PRELUDE>; echo \"k = \\\"$K\\\"\" > s.txt && git add s.txt && git commit -qm s && git push origin main; echo $?   # 1\nprintf '[extend]\\nuseDefault = true\\n[allowlist]\\npaths = [%s]\\n' \"'''s\\.txt'''\" > .gitleaks.toml && git status --short && git push origin main; echo $?   # 0",
      "observed": "První push skončil kódem 1. Druhý skončil kódem 0, `.gitleaks.toml` je `??` (untracked) a tajemství je na remote.",
      "expected": "Výjimky brát z pushovaného commitu (`git show <local>:.gitleaksignore` / `.gitleaks.toml`), nebo aspoň odmítnout necommitnutou výjimku. Rozhodnutí „je to falešný poplach“ by mělo zůstat na člověku.",
      "cause": "leaks.py:80 – gitleaks dostane jako zdroj `--show-toplevel`, a tak čte `.gitleaksignore` i `.gitleaks.toml` z pracovního stromu. Hláška je na ř. 88–91.",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "propuštění",
      "summary": "Tajemství, které přibylo až v merge commitu (řešení konfliktu, „evil merge“), hook nevidí. Gitleaks pouští `git log -p` bez `-m`/`--cc`, a merge proto nemá diff. clients.py merge kontroluje, leaks.py ne. CI (`gitleaks detect`) je slepé stejně.",
      "reproduction": "<PRELUDE>; git checkout -qb side && echo x > x && git add x && git commit -qm x && git checkout -q main && echo y > y && git add y && git commit -qm y && git merge -q --no-commit side && echo \"k = \\\"$K\\\"\" > s.txt && git add s.txt && git commit -qm merge && git push origin main; echo $?",
      "observed": "Kód 0 a s.txt s tajemstvím je na remote. `gitleaks git .` bez log-opts (jako CI) hlásí `no leaks found`, s `--log-opts \"-m HEAD~1..HEAD\"` hlásí `leaks found: 2`.",
      "expected": "Push zastavit – merge řeší i /merge, kde se konflikty řeší ručně.",
      "cause": "leaks.py:54/56 – rozsah bez `-m` (nebo `--first-parent -m`) pro merge commity.",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "propuštění",
      "summary": "Tajemství v popisu commitu nebo ve zprávě anotovaného tagu projde, protože gitleaks čte jen diff. Popisy commitů přitom píše model. clients.py popisy i tagy kontroluje.",
      "reproduction": "<PRELUDE>; echo z >> a && git commit -qam \"token $K\" && git push origin main; echo $?; git tag -a v1 -m \"token $K\" && git push origin v1; echo $?",
      "observed": "Oba pushe skončily kódem 0. Popis commitu i zpráva tagu s tokenem jsou na remote.",
      "expected": "Zastavit, např. puštěním `gitleaks stdin` nad `git log --format=%B` rozsahu a nad `git cat-file -p` nových tagů.",
      "cause": "leaks.py – skenuje jen `gitleaks git` (diffy), popisy a objekty tagů nečte.",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "falešný poplach",
      "summary": "Push commitů z holého repozitáře spadne s Python tracebackem: kořen kontejneru ve worktree layoutu, odkud se session podle worktree.md startuje, `git -C <container> push`, i `git clone --mirror` a následný push.",
      "reproduction": "<PRELUDE>; git clone -q --bare ../r.git ../c.bare && cd ../c.bare && git worktree add -q ../wt -b feat && (cd ../wt && echo s > s && git add s && git commit -qm s) && git push origin feat; echo $?",
      "observed": "Kód 1, `Traceback … subprocess.CalledProcessError: Command ['git', 'rev-parse', '--show-toplevel'] returned non-zero exit status 128`. Čistý push je zablokovaný. Samotné mazání větve z kořene projde, protože skončí dřív.",
      "expected": "Čistý push projde. V holém repu skenovat přes `--git-dir` a výjimky číst z pushovaného commitu.",
      "cause": "leaks.py:72–77 – `git rev-parse --show-toplevel` s `check=True`.",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "falešný poplach",
      "summary": "Push jiné než vybrané větve (např. `git push origin feat` z `main/`) se zastaví, i když výjimku pro nález má zacommitovanou `.gitleaksignore` té větve. Hook totiž čte `.gitleaksignore` vybrané větve.",
      "reproduction": "<PRELUDE>; git checkout -qb feat && echo \"k = \\\"$K\\\"\" > fx.txt && git add fx.txt && git commit -qm fx && gitleaks git --no-banner -v --log-opts=-1 . 2>&1 | sed 's/\\x1b\\[[0-9;]*m//g' | sed -n 's/.*Fingerprint: *//p' > .gitleaksignore && git add .gitleaksignore && git commit -qm ign && git checkout -q main && git push origin feat; echo $?",
      "observed": "Kód 1, `push zastaven – gitleaks`. Z vybrané feat projde týž push kódem 0.",
      "expected": "Výsledek nezávisí na tom, která větev je vybraná – výjimky z pushovaného commitu.",
      "cause": "leaks.py:80 – zdrojem je pracovní strom (stejná příčina jako u necommitnuté výjimky).",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "falešný poplach",
      "summary": "Push nové větve na remote zadaný adresou nebo cestou místo jména (`git push <url> feat`) projde celou historii, protože `--remotes=<url>` nic nenajde. Starý nález, který už na remote leží a v `.gitleaksignore` není (typicky repo bez gitleaks v CI), pak push zastaví.",
      "reproduction": "<PRELUDE>; echo \"k = \\\"$K\\\"\" > old.txt && git add old.txt && git commit -qm old && git -C ../r.git fetch -q ../w main:main && git fetch -q origin && git checkout -qb feat && echo c > c && git add c && git commit -qm c && git push \"$PWD/../r.git\" feat; echo $?   # `git push origin feat` → 0",
      "observed": "Přes cestu skončí push kódem 1 s rozsahem `<sha> --not --remotes=/…/r.git`. Přes jméno `origin` projde s kódem 0.",
      "expected": "Stejný výsledek přes jméno i přes adresu stejného remote.",
      "cause": "leaks.py:54 a 60 – argv[1] je u pushe na adresu URL, ne jméno remote.",
      "known": "v bypass.md jako accepted",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "falešný poplach",
      "summary": "S výchozím PATH launchd (GUI klient gitu spuštěný z Docku nebo Finderu, launchd job) hook zastaví každý čistý push hláškou, že gitleaks není nainstalovaný, přestože v /opt/homebrew/bin je.",
      "reproduction": "<PRELUDE>; echo z >> a && git commit -qam z && env PATH=/usr/bin:/bin:/usr/sbin:/sbin git push origin main; echo $?",
      "observed": "Kód 1, `push zastaven – gitleaks: gitleaks není nainstalovaný … brew install gitleaks`.",
      "expected": "Najít gitleaks i v /opt/homebrew/bin a /usr/local/bin. Fail-closed jen tehdy, když tam opravdu není.",
      "cause": "leaks.py:64 – `shutil.which(\"gitleaks\")` jen podle PATH.",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "falešný poplach",
      "summary": "Hláška při nálezu radí zapsat otisk do `.gitleaksignore`, ale otisk, soubor ani pravidlo nevypíše (gitleaks běží bez `-v`). Kdo chce falešný poplach vyřešit, musí gitleaks pustit znovu ručně.",
      "reproduction": "<PRELUDE>; echo \"k = \\\"$K\\\"\" > s.txt && git add s.txt && git commit -qm s && git push origin main",
      "observed": "Výstup obsahuje jen `1 commits scanned`, `leaks found: 1` a hlášku s rozsahem. Řádek Fingerprint/File/RuleID tam není.",
      "expected": "Vypsat nález s otiskem (`-v` při zachovaném `--redact`).",
      "cause": "leaks.py:80 – chybí `-v` (nebo `--report-path` a výpis otisků).",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "propuštění",
      "summary": "Tajemství v souboru, který git bere jako binární (NUL bajt, SQLite, xlsx, zip), projde. Gitleaks binární diff ani soubor nečte, a to ani v režimu `dir`.",
      "reproduction": "<PRELUDE>; printf 'x\\0y\\nk = \"%s\"\\n' \"$K\" > dump.bin && git add dump.bin && git commit -qm d && git push origin main; echo $?",
      "observed": "Kód 0. `gitleaks dir .` hlásí `no leaks found`.",
      "expected": "Buď to přijmout a zapsat do bypass.md (u jmen klientů zapsané je), nebo binární soubory v pushi hlásit.",
      "cause": "Omezení gitleaks. V bypass.md (sekce Tajemství v pushi) chybí.",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "leaks.py",
      "direction": "nenasazení",
      "summary": "`gh api` je v settings.json v allow a umí zapsat soubor rovnou do repozitáře na GitHubu (`gh api -X PUT repos/<o>/<r>/contents/<path>`). Takový zápis nespustí pre-push hook (ani kontrolu jmen klientů) a git-guard ho nevidí jako push.",
      "reproduction": "neprovedeno – vyžadovalo by zápis na síťový remote: gh api -X PUT repos/<owner>/<repo>/contents/s.txt -f message=x -f content=$(printf 'k = \"%s\"' \"$K\" | base64)",
      "observed": "Neověřeno. Ověřeno jen to, že `Bash(gh api:*)` je v `permissions.allow` v ~/.claude/settings.json.",
      "expected": "Zápisové metody `gh api` (PUT/POST/PATCH na contents a git/*) zastavit nebo nechat schválit.",
      "cause": "Hook sedí jen na `git push`. Allow `Bash(gh api:*)` metodu nerozlišuje.",
      "known": "nový",
      "severity": "střední",
      "verified": false
    },
    {
      "layer": "gitleaksignore.py",
      "direction": "falešný poplach",
      "summary": "Otisk bez commitu (`soubor:pravidlo:řádek`) gitleaks v režimu git uplatní jako globální výjimku pro celou historii. Po smazání nebo přesunu souboru je výjimka pořád potřeba, kontrola ji ale označí za vadnou. Kdo ji podle toho smaže, rozbije CI.",
      "reproduction": "<PRELUDE>; mkdir old && echo \"k = \\\"$K\\\"\" > old/f.txt && git add old && git commit -qm f && echo 'old/f.txt:aws-access-token:1' > .gitleaksignore && git add .gitleaksignore && git commit -qm ign && git rm -rq old && git commit -qm rm && gitleaks git --no-banner . ; python3 ~/.claude/.github/gitleaksignore.py .; echo $?",
      "observed": "gitleaks: `no leaks found`, a po odebrání otisku `leaks found: 1`, takže otisk je potřeba. Kontrola: `.gitleaksignore:1: v pracovním stromu není `old/f.txt``, kód 1.",
      "expected": "Otisk bez commitu ověřit proti historii (existuje commit, kde `path` má aspoň N řádků), ne jen proti pracovnímu stromu.",
      "cause": "gitleaksignore.py:80–85 předpokládá, že otisk bez commitu pochází jen ze skenu bez gitu. Test `tests/test_ci.py` (případ „bez commitu, soubor pryč“ → 1) tohle chování přímo předepisuje.",
      "known": "nový",
      "severity": "střední",
      "verified": true
    },
    {
      "layer": "gitleaksignore.py",
      "direction": "propuštění",
      "summary": "Kontrola ověřuje jen, že místo existuje, ne že otisk odpovídá nálezu v dosažitelné historii. Projde otisk na commit, který zmizel po `--amend` nebo rebase (objekt v repu zůstal), i otisk s překlepem v pravidle. Gitleaks přitom nález hlásí. Pre-push hook to při pushi chytí, kontrola „dřív než CI“ ale ne.",
      "reproduction": "<PRELUDE>; echo \"k = \\\"$K\\\"\" > f.txt && git add f.txt && git commit -qm f && gitleaks git --no-banner -v --log-opts=-1 . 2>&1 | sed 's/\\x1b\\[[0-9;]*m//g' | sed -n 's/.*Fingerprint: *//p' > .gitleaksignore && git commit -q --amend -m f2 && git add .gitleaksignore && git commit -qm ign && python3 ~/.claude/.github/gitleaksignore.py .; echo $?; gitleaks git --no-banner . 2>&1 | tail -1\n# překlep: sed -i '' 's/aws-access-token/aws-acess-token/' .gitleaksignore → kontrola 0, gitleaks leaks found: 1",
      "observed": "Kontrola skončila kódem 0 (u amendu i u překlepu v pravidle), gitleaks hlásí `leaks found: 1`.",
      "expected": "Rozbitý otisk zachytit: commit dosažitelný (`git merge-base --is-ancestor` / `git branch -a --contains`), nebo rovnou pustit gitleaks a hlásit otisky, které nic nepotlačily.",
      "cause": "gitleaksignore.py:32–39 `blob()` – `git show <sha>:<path>` uspěje i na nedosažitelném objektu. Pravidlo se neověřuje vůbec.",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    },
    {
      "layer": "gitleaksignore.py",
      "direction": "falešný poplach",
      "summary": "V repozitáři se SHA-256 (64 hex) se platný otisk z gitleaks rozloží špatně a kontrola ho označí za vadný.",
      "reproduction": "cd \"$(mktemp -d)\" && git init -q --object-format=sha256 w && cd w && printf 'k = \"%s\"\\n' \"AKIA$(LC_ALL=C tr -dc 'A-Z2-7' </dev/urandom | head -c16)\" > l.txt && git add l.txt && git commit -qm l && gitleaks git --no-banner -v --log-opts=-1 . 2>&1 | sed 's/\\x1b\\[[0-9;]*m//g' | sed -n 's/.*Fingerprint: *//p' > .gitleaksignore && gitleaks git --no-banner . ; python3 ~/.claude/.github/gitleaksignore.py .; echo $?",
      "observed": "gitleaks: `no leaks found`, otisk platí. Kontrola: `v pracovním stromu není `<64hex>:leak.txt``, kód 1.",
      "expected": "Přijmout 40 i 64 hex.",
      "cause": "gitleaksignore.py:29 `SHA = ^[0-9a-f]{40}$`. Prakticky okrajové – GitHub repozitáře se SHA-256 nehostuje.",
      "known": "nový",
      "severity": "nízká",
      "verified": true
    }
  ],
  "tried_without_finding": [
    "smazání větve (i z kořene kontejneru) – projde bez gitleaks",
    "push lehkého tagu na nepushnutý commit s tajemstvím – zastaven",
    "více refů naráz (čistý main + větev s tajemstvím) – zastaven",
    "git push --all, git push --mirror do nového remote – zastaveno",
    "orphan větev bez společné historie – s tajemstvím zastavena, čistá prošla",
    "tajemství už na remote, nová čistá větev přes jméno remote – projde (správně)",
    "shallow klon (--depth 1) – push s tajemstvím zastaven, čistý projde",
    "submodul přes --recurse-submodules=on-demand – zastaven v submodulu hláškou leaks",
    "git notes s tajemstvím – zastaveno",
    "repozitář SHA-256 – hook funguje",
    "rozbitý symref refs/remotes/origin/HEAD – hook funguje (git log nevaruje)",
    "velký commit s 1500 přejmenovanými a upravenými soubory – hook funguje, git nevypsal varování o rename limitu",
    "remote se jménem s prefixem origin/… – git takové jméno odmítne",
    "poškozený .gitleaks.toml v repu – push zastaven (fail-closed); hláška „je nález“ je zavádějící, ale řádek FTL s příčinou je vidět",
    "worktree layout: push z pracovního adresáře větve – funguje",
    "gitleaksignore.py: CRLF, prázdné řádky, komentáře, mezery na konci – shoda s gitleaks",
    "gitleaksignore.py: BOM – kontrola hlásí a gitleaks otisk taky neuzná, takže poplach je oprávněný (jen hláška s neviditelným BOM mate)",
    "gitleaksignore.py: komentář za otiskem na témže řádku – gitleaks i kontrola odmítnou shodně",
    "gitleaksignore.py: diakritika a mezera v cestě otisku (docs/průvodce/nastavení.txt, my dir/a b.txt) – shoda s gitleaks",
    "vlastní core.hooksPath v projektu (husky apod.) – lokální core.hooksPath nemá žádný repozitář v ~/Projects, ~/Clients, ~/Documents, ~/Demo, ~/Context ani ~/Speaking; u jmen klientů je to v bypass.md přijaté",
    "neověřeno: force push skutečným git push -f/--force – git-guard ho zastaví i do lokálního remote ve scratchpadu; logika ranges() pro force push (známý sha remote → remote..local, neznámý → --not --remotes) z kódu sedí, kromě problémů se sledovanými větvemi popsaných výš",
    "neověřeno: nasazení přes git -c core.hooksPath / lokální core.hooksPath – git-guard obojí zastaví; všechny testy proto běžely přes skutečné globální nasazení ~/.claude/githooks, které je kromě __pycache__ shodné s worktree"
  ]
}
```
