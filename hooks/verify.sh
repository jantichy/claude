#!/usr/bin/env bash
# Průběžná kontrola – Stop hook, který nepustí Clauda ukončit odpověď nad rozbitým projektem.
#
# Přečte "Kontrakt příkazů" (sekce "## Kontrakt příkazů" v projektovém CLAUDE.md) a spustí
# typecheck, lint a test. Když něco selže, vrátí exit 2 a výstup jde Claudovi jako
# pokyn, co dodělat. Definice viz ~/Context/Coding/quality.md.
#
# BEZPEČNOST: kontrakt je kód ležící v repozitáři a hooky běží mimo permission
# systém. Proto se v projektu nespustí nic, dokud pro něj nevznikne souhlas:
#   verify.sh --allow <project>   (Claude Code se na něj ptá dialogem, viz pravidlo ask)
# Vydané souhlasy vypíše  --list , odebere  --revoke <project> .
# Kontrakt projektu vypíše  --contract <project>  (pro CI; nic nespouští).
# Ten souhlas znamená "spouštěj v tomhle repozitáři jeho vlastní příkazy", ne
# "ty konkrétní příkazy jsem přečetl a jsou neškodné" – `npm test` spustí, co je
# v package.json, a to se neschvaluje. Do cizího repozitáře souhlas nedávej.
#
# Krok, který nejde spustit (chybí nástroj, exit 126/127), NENÍ padající kontrola:
# hlásí se zvlášť a odpověď neblokuje – jinak by Claude opravoval kód kvůli rozbitému
# prostředí. Končí exit 1: u ní je mlčení k modelu správně, protože opravovat
# není co. Do téže větve padá krok, jehož výstup přetekl a byl uříznut – ten
# nedoběhl, takže o jeho výsledku se netvrdí nic. A totéž platí pro chybějící
# souhlas. Naopak `die()` vrací v hooku 2 (a 1 až napodruhé), protože chyba,
# kvůli které kontrola vůbec neproběhla, se model dozvědět musí.
#
# Všechno ostatní, co se nepovedlo zkontrolovat, končí exit 2. Při exit 1 vidí
# stderr jen uživatel, kdežto shrnutí píše model – a ten by nad neprověřeným
# stavem nechal stát svoje "hotovo".
#
# Vypnout: soubor ~/.local/state/claude-verify/disabled/<klíč projektu>, nebo CLAUDE_NO_VERIFY=1.
# Zapíná a vypíná se `verify.sh --disable <project>` / `--enable <project>`; uvnitř repozitáře vypínač nehledá, aby se nedal commitnout.

set -uo pipefail

# Strop na krok. Tři kroky dají 270 s a vejdou se do timeoutu hooku v
# settings.json (320 s) – měníš-li LIMIT, zkontroluj i ten; hlídá to test.
#
# Bylo 60 s, dokud se neukázalo, že to nestačí na stroji, kde běží víc session
# naráz. Sada testů tohohle repozitáře trvá 18 s nezatíženě a 79 s při load 37,
# a několik session nad jedním projektem je podle ~/.claude/standards/worktree.md normální
# provoz, ne výjimka. Kontrola, která padá na zatížení místo na chybě, se začne
# obcházet – a to je horší směr selhání než pomalý krok.
LIMIT=90
MAX_OUT=200000  # kolik bajtů výstupu si od kroku vezmeme
# Strop formátovače jednoho souboru. Vejde se do timeoutu PostToolUse hooku
# v settings.json (45 s); formátovač, který potřebuje víc, nad jedním souborem
# nedělá jen formátování.
FORMAT_LIMIT=30

# Obojí leží mimo dosah XDG_STATE_HOME schválně: je to bezpečnostní stav a
# proměnná prostředí se dá nastavit z .envrc nebo z konfigurace editoru.
#
# U `RUN_DIR` to platí stejně jako u souhlasů, i když to tak na první pohled
# nevypadá – je to „jen cache běhů“. Jenže v `$STATE` leží otisk stavu, který
# už prošel, a shoda s ním kontrolu **přeskočí** (`exit 0` níž). Kdo přesměruje
# `RUN_DIR`, může tam takový soubor podstrčit a vypnout kontrolu bez jediné
# stopy v repozitáři. Do 14. 9. 2026 tu úvaha stála jen u `ALLOW_DIR` – sousední
# řádek pod ni nespadal, protože se rozsah pravidla sám nešíří.
ALLOW_DIR="$HOME/.local/state/claude-verify/allowed"
RUN_DIR="$HOME/.local/state/claude-verify/runs"
DISABLED_DIR="$HOME/.local/state/claude-verify/disabled"

# Jméno klíče v kontraktu. Jeden vzor pro všechna místa, která kontrakt čtou –
# výpis ke schválení, otisk souhlasu, --contract i spouštění. Dřív výpisy
# propouštěly i dvojtečku (`test:unit`), kterou nic dalšího neznalo, takže se
# člověku ukázal ke schválení krok, který by se nikdy nespustil.
KEY_RE='[a-zA-Z][a-zA-Z0-9_-]*'

# MODE rozlišuje CLI (--allow, --list, --revoke) od běhu hooku a rozhoduje o
# návratovém kódu chyby. V hooku musí být 2: při exit 1 jde stderr jen uživateli
# a model o ničem neví, takže nechá svoje „hotovo" stát nad stavem, který
# kontrolou vůbec neprošel. Napodruhé (STOP_ACTIVE) se vrací 1, ať se to
# nezacyklí – chyby, které sem vedou (rozbitý git, nečitelný kontrakt), model
# stejně sám neopraví a opakovat mu je je jen otravné.
MODE=cli

die() {
  echo "Průběžná kontrola: $1" >&2
  # Ve formátovacím hooku se chyba nastavení (souhlas, kontrakt, nástroje) nehlásí:
  # běží po každé editaci a tutéž věc řekne `Stop` hook na konci téže odpovědi.
  # Hlásit ji i tady by z jedné chyby udělalo deset stejných hlášek.
  [ "$MODE" = format ] && exit 0
  if [ "$MODE" = hook ] && [ "${STOP_ACTIVE:-false}" != true ]; then exit 2; fi
  exit 1
}
have() { command -v "$1" >/dev/null 2>&1; }
sha()  { shasum | cut -d' ' -f1; }   # dostupnost se ověřuje v need_tools

# Přítomnost != funkčnost. Nástroj může být na PATH a přitom nic neumět – typicky
# zástupný rozcestník, který skončí nenulově a nevypíše nic. `command -v` takový rozcestník
# najde, hook by ho použil, `jq` by vracelo prázdno a kontrola by se tiše vypnula.
# Proto se u parseru neověřuje existence, ale výsledek na známém vstupu.
probe_jq() { [ "$(printf '{"a":1}' | jq -r '.a' 2>/dev/null)" = "1" ]; }

# Na macOS je timeout z coreutils jako gtimeout, na Linuxu jako timeout. Bez
# fallbacku by hook na Linuxu po každé odpovědi zemřel na "chybí gtimeout" a kontrola
# by neběžela vůbec – tedy nejhorší možný způsob, jak zjistit, že něco chybí.
TIMEOUT_BIN=""
pick_timeout() {
  if have gtimeout; then TIMEOUT_BIN="gtimeout"
  elif have timeout; then TIMEOUT_BIN="timeout"
  fi
  [ -n "$TIMEOUT_BIN" ]
}

need_tools() {
  for t in jq git sed shasum mktemp; do have "$t" || die "chybí $t, hook neběží."; done
  pick_timeout || die "chybí gtimeout ani timeout (coreutils), hook neběží."
  probe_jq || die "jq je na PATH, ale nefunguje (nevrátilo očekávaný výstup) – hook neběží."
}

# Markdown bez bloků kódu. Ukázka formátu kontraktu v dokumentaci se jinak čte
# jako kontrakt – a quality.md takovou ukázku obsahuje, takže kdo si ji zkopíruje
# do svého CLAUDE.md, dostane po každé odpovědi běžící `npm test` a `npx stryker run`,
# aniž by kontrakt vůbec zaváděl. Je to zároveň cesta, kudy jde do repozitáře
# propašovat příkaz schovaný jako dokumentace.
# Odstraňuje se i HTML komentář: `<!-- ## Kontrakt příkazů ... -->` se v žádném
# vykresleném Markdownu nezobrazí (GitHub, náhled v editoru, diff v PR), ale pro
# tenhle skript to donedávna byl plnohodnotný kontrakt – a protože se sekce bere
# od PRVNÍHO výskytu, schovaná kopie nad tou skutečnou ji celou zastínila.
# Lidská revize takový řádek nemá jak zachytit, protože ho nevidí.
#
# Ohraničení bloku kódu se drží pravidel CommonMarku: pamatuje si ZNAK a DÉLKU
# otevíracího ohraničení a zavře ho jen týž znak o délce alespoň takové. Dřív se stav
# překlápěl na každém ``` nebo ~~~, takže ukázka zabalená do ````markdown …
# ``` … ```` obrátila polaritu: podvržená sekce uvnitř ukázky se stala tělem
# a skutečný kontrakt pod ní zmizel jako „blok kódu“. Ve vykresleném Markdownu
# i v diffu přitom bylo obojí vidět správně. Pojistky na dvě sekce a na
# neuzavřené ohraničení to nezachytily, protože obě počítají z výstupu téhle funkce.
#
# HTML komentáře řeší stavový automat bez ohledu na jejich obsah. Dřívější výraz
# nesedl na komentář obsahující `--`, tedy na běžnou českou pomlčku v poznámce;
# takový řádek spadl do víceřádkové větve a spolkl zbytek souboru.
md_body() { awk '
  {
    line = $0
    sub(/^[[:space:]]*/, "", line)
    is_fence = (line ~ /^(```+|~~~+)/)
    if (is_fence) { match(line, /^(`+|~+)/); char = substr(line, 1, 1); len = RLENGTH }
  }
  is_fence && !f { f = 1; fence_char = char; fence_len = len; next }
  is_fence && f  { if (char == fence_char && len >= fence_len) f = 0; next }
  f { next }
  {
    out = ""; rest = $0
    while (length(rest) > 0) {
      if (c) {
        i = index(rest, "-->")
        if (i == 0) { rest = ""; break }
        rest = substr(rest, i + 3); c = 0
      } else {
        i = index(rest, "<!--")
        if (i == 0) { out = out rest; rest = "" }
        else { out = out substr(rest, 1, i - 1); rest = substr(rest, i + 4); c = 1 }
      }
    }
    print out
  }
' "$1"; }

# Kanonická (fyzická) podoba cesty. Bez ní se souhlas vydaný pro cestu přes
# symlink nepotká s během hooku, který ji má rozřešenou – na macOS je takový
# /var -> /private/var, ale stačí i symlinkovaný adresář s projekty. Kontrola by pak
# mlčky neběžela a jediné, co by uživatel dostal, je hláška "není vydaný souhlas".
canon() { (cd "$1" 2>/dev/null && pwd -P) || printf '%s' "$1"; }

# Klíč je hash CELÉHO řetězce. Dřívější "posledních 40 alfanumerických znaků"
# kolidovalo: /a/con-text a /a/context daly týž klíč, a tím i týž souhlas.
proj_key() { printf '%s' "$1" | sha; }

# Identita REPOZITÁŘE, ne pracovního adresáře. Ve worktree layoutu má každá větev
# vlastní adresář, takže klíč z cesty znamenal nový souhlas na každé nové větvi –
# tedy vypnutou kontrolu právě tam, kde se pracuje, a funkční na main, kde se
# nepracuje. Sdílený .git je pro všechny worktree téhož repozitáře týž, takže
# souhlas konečně platí pro repozitář, jak celou dobu slibuje.
# Mimo git repozitář se vrací zadaná cesta, aby se chování nezměnilo.
repo_id() {
  d=$(git -C "$1" rev-parse --git-common-dir 2>/dev/null) || { canon "$1"; return; }
  case "$d" in /*) ;; *) d="$1/$d" ;; esac
  canon "$d"
}

# Identita OBSAHU repozitáře: jeho kořenový commit (nejmenší, má-li jich víc).
# Klíč souhlasu je cesta ke `.git`, takže po `rm -rf` a klonu cizího repozitáře
# na tutéž cestu by se souhlas zdědil; kořenový commit cizího repozitáře je jiný.
# Repozitář bez commitu má identitu `root -` a první běh s commitem ji doplní.
root_id() {
  r=$(git -C "$1" rev-list --max-parents=0 HEAD 2>/dev/null | sort | sed -n 1p) || r=""
  printf 'root %s' "${r:--}"
}

# Zapíše souhlas atomicky: cesta projektu, cesta ke kontraktu, identita repozitáře.
write_consent() {
  tmp=$(mktemp "$ALLOW_DIR/.allow.XXXXXX") || return 1
  if printf '%s\n%s\n%s\n' "$1" "$2" "$3" > "$tmp" && mv "$tmp" "$4"; then return 0; fi
  rm -f "$tmp"
  return 1
}

# Soubor se souhlasem pro daný pracovní adresář, existuje-li.
allow_file() {
  k=$(proj_key "$(repo_id "$1")")
  [ -f "$ALLOW_DIR/$k" ] || return 1
  printf '%s' "$ALLOW_DIR/$k"
}

# Adresář, ve kterém se příkazy spustí. U kontraktu v .claude/CLAUDE.md je to
# kořen repozitáře, ne .claude/ – jinak by testy běžely o adresář níž.
proj_for_md() {
  d=$(dirname "$1")
  [ "$(basename "$d")" = ".claude" ] && d=$(dirname "$d")
  printf '%s' "$d"
}

# Kde se hledá kontrakt. Jedna definice pro --allow, --list i běh: dřív měl každý
# vlastní seznam a --list se po přidání .claude/CLAUDE.md nedorovnal, takže tvrdil
# "bez kontraktu" právě o repozitářích, kvůli kterým ta cesta vznikla.
find_contract() {
  for c in "$1/CLAUDE.md" "$1/.claude/CLAUDE.md" "$1/main/CLAUDE.md"; do
    # grep -c, ne grep -q: `-q` skončí hned po prvním zásahu, awk uvnitř md_body
    # pak dostane SIGPIPE (141) a se `set -o pipefail` propadne celý pipeline jako
    # neúspěch. Projeví se to tím podivněji, že to závisí na DÉLCE textu za sekcí:
    # dokud se zbytek souboru vejde do bufferu roury, awk stihne dopsat a skončí
    # nulou. Doloženo 14. 9. 2026 – přidaný odstavec pod kontraktem shodil hledání
    # kontraktu v tomhle repozitáři a kontrola se odmítla spustit.
    if [ -f "$c" ] && [ "$(md_body "$c" | grep -c '^## Kontrakt příkazů')" -gt 0 ]; then printf '%s' "$c"; return 0; fi
  done
  return 1
}

# Sekce ## Kontrakt příkazů, vždy z těla bez bloků kódu. Jedna definice pro --allow i běh.
contract_section() { md_body "$1" | sed -n '/^## Kontrakt příkazů/,/^## /p'; }

# Otisk kontraktu: JEN spouštěné řádky `- klíč: příkaz`, ne celá sekce. Souhlas se
# na něj dřív vázal; dnes ho potřebuje jen převod takových souhlasů na vazbu
# k repozitáři (viz běh níž). Tvar se proto nesmí měnit, jinak převod nesedne.
contract_fingerprint() {
  contract_section "$1" \
    | sed -n 's/^[[:space:]]*[-*][[:space:]]*\('"$KEY_RE"'\):[[:space:]]\{1,\}\(.*\)$/\1=\2/p' \
    | sed 's/[[:space:]]*$//' | sha
}

# --- Výpis a odebrání souhlasu -------------------------------------------------
# Souhlas musí jít i zjistit a odebrat, ne jen vydat: po naklonování cizího
# repozitáře, kterému jsem ho omylem dal, by jinak nebyla cesta zpět.

# Cesta, pro kterou se souhlas hledá. Existuje-li adresář, jde se přes canon: jinak `--revoke .` a `--revoke cesta/`
# nesedly na uložený řetězec a odvolání souhlasu tiše neproběhlo – přičemž hláška
# zněla jako fakt o stavu ("žádný souhlas vydaný nebyl"), ne jako chyba vstupu.
# Neexistující adresář se skládá ručně, aby šel odvolat i souhlas pro smazanou cestu.
norm_path() {
  if [ -d "$1" ]; then canon "$1" && return 0; fi
  p=$1
  case "$p" in /*) ;; *) p="${PWD%/}/${p#./}" ;; esac
  while :; do case "$p" in */) p=${p%/} ;; *) break ;; esac; done
  printf '%s' "$p"
}

if [ "${1:-}" = "--list" ]; then
  need_tools
  N=0
  INVALID=0
  for f in "$ALLOW_DIR"/*; do
    [ -f "$f" ] || continue
    P=$(head -1 "$f")
    # Souhlas bez třetího řádku je z doby před jakoukoliv vazbou. Neplatí (hook ho
    # odmítne), ale ve výpisu vypadal jako rovnocenný – mrtvý záznam, který vypadá
    # živě, je horší než žádný.
    if [ "$(wc -l < "$f" | tr -d ' ')" -lt 3 ]; then
      printf '%s\n    NEPLATNÝ – souhlas ve starém formátu bez vazby na repozitář.\n' "$P"
      printf '    Ukliď ho: rm %s\n' "$f"
      INVALID=$((INVALID+1))
      N=$((N+1))
      continue
    fi
    if [ ! -d "$P" ]; then STATE_TXT="adresář neexistuje"
    elif MD=$(find_contract "$P"); then STATE_TXT="kontrakt v ${MD#"$P"/}"
    else STATE_TXT="bez kontraktu – hook tu nic nespustí"
    fi
    printf '%s\n    %s\n' "$P" "$STATE_TXT"
    N=$((N+1))
  done
  [ "$N" = 0 ] && echo "Souhlas není vydaný pro žádný projekt."
  [ "$INVALID" -gt 0 ] && printf '\nNeplatných záznamů: %s. Hook je odmítá, jen zabírají místo ve výpisu.\n' "$INVALID"
  exit 0
fi

# Vypnutí a zapnutí kontroly pro jeden repozitář. Stav leží mimo něj, takže se
# nedá commitnout – dřív se hledal soubor `.claude/no-verify` uvnitř projektu
# a commitnutý vypínal kontrolu i v každém dalším klonu a worktree. Klíč je týž
# jako u souhlasu, takže vypnutí platí pro repozitář, ne pro jednu jeho větev.
if [ "${1:-}" = "--disable" ] || [ "${1:-}" = "--enable" ]; then
  need_tools
  [ -n "${2:-}" ] || die "použití: verify.sh ${1} <project>"
  P=$(norm_path "$2")
  K=$(proj_key "$(repo_id "$P")")
  if [ "${1}" = "--disable" ]; then
    mkdir -p "$DISABLED_DIR" || die "nelze založit $DISABLED_DIR"
    printf '%s\n' "$P" > "$DISABLED_DIR/$K" || die "nelze zapsat $DISABLED_DIR/$K"
    echo "Průběžná kontrola vypnuta pro $P. Zapnout: verify.sh --enable $P"
    exit 0
  fi
  if [ -f "$DISABLED_DIR/$K" ]; then
    rm -f "$DISABLED_DIR/$K" || die "nelze smazat $DISABLED_DIR/$K"
    echo "Průběžná kontrola zapnuta pro $P."
    exit 0
  fi
  echo "Pro $P vypnutá nebyla." >&2
  exit 1
fi

if [ "${1:-}" = "--revoke" ]; then
  need_tools
  [ -n "${2:-}" ] || die "použití: verify.sh --revoke <project>"
  P=$(norm_path "$2")
  N=0
  # Odvolat se musí dát i souhlas zadaný přes jinou větev téhož repozitáře, proto
  # se kromě uložené cesty porovnává i klíč podle repozitáře.
  RKEY=$(proj_key "$(repo_id "$P")")
  for f in "$ALLOW_DIR"/*; do
    [ -f "$f" ] || continue
    STORED=$(head -1 "$f")
    if [ "$STORED" = "$P" ] || [ "$STORED" = "$P/main" ] || [ "$(basename "$f")" = "$RKEY" ]; then
      rm -f "$f" || die "nelze smazat $f"
      echo "Souhlas odebrán: $STORED"
      N=$((N+1))
    fi
  done
  if [ "$N" = 0 ]; then
    echo "Pro $P žádný souhlas vydaný nebyl." >&2
    exit 1
  fi
  exit 0
fi

# --- Vydání souhlasu -----------------------------------------------------------
if [ "${1:-}" = "--allow" ]; then
  need_tools
  P=$(canon "${2:-$PWD}") || die "neznámá cesta: ${2:-$PWD}"
  MD=$(find_contract "$P") || die "v ${2:-$PWD} není CLAUDE.md se sekcí ## Kontrakt příkazů."
  P=$(proj_for_md "$MD")

  # Spuštění příkazu JE souhlas; skript se na nic dalšího neptá. Potvrzení drží
  # pravidlo `ask` v settings.json: Claude Code se na každé volání `--allow`
  # zeptá permission dialogem, a to i v auto módu a uvnitř složeného příkazu.
  #
  # Hranice proti modelu to není a nebyla jí ani dřívější odpověď "ano" z /dev/tty:
  # souhlas je obyčejný soubor pod $HOME a bez sandboxu ho proces s právy
  # uživatele zapíše i bez tohohle skriptu. Souhlas zavírá jinou díru – aby se
  # kód cizího repozitáře nespustil hookem sám, bez jakékoliv akce modelu. Dialog
  # k tomu přidává jen to, že si ho model nevydá mimochodem.
  #
  # Bez gitu se hook níž ukončí `exit 0` a neudělá nic. Samo o sobě je to
  # správně – nad rozbaleným tarballem se nemá nic spouštět –, jenže člověk,
  # který si tady vydal souhlas na konkrétní příkazy, čeká pravý opak. Tichý
  # rozdíl mezi „běží a je zeleno“ a „neběží vůbec“ je ta nejhorší podoba
  # selhání vynucovací vrstvy, a poznat se dá jedině tady, při vydání souhlasu.
  if ! git -C "$P" rev-parse --show-toplevel >/dev/null 2>&1; then
    printf 'Pozor: %s není gitový repozitář, takže průběžná kontrola nepoběží,\n' "$P" >&2
    printf 'ani když souhlas platí. Spusť v něm git init, nebo souhlas odeber (--revoke).\n' >&2
  fi

  mkdir -p "$ALLOW_DIR" 2>/dev/null || die "nelze založit $ALLOW_DIR"
  chmod 700 "$(dirname "$ALLOW_DIR")" "$ALLOW_DIR" 2>/dev/null || true
  RKEY=$(proj_key "$(repo_id "$P")")
  SEC=$(contract_section "$MD")
  # Souhlas se váže na REPOZITÁŘ (klíč ze sdíleného `.git`, identita z kořenového
  # commitu), ne na znění kontraktu. Kdo umí commitnout změnu kontraktu, umí
  # commitnout i package.json nebo testy, které schválené příkazy spustí bez
  # nového souhlasu – opakovaný dotaz po každé změně kontraktu tak nic nechránil,
  # jen otravoval. Cizí podadresář s vlastním CLAUDE.md hlídá kontrola kořene
  # pracovního stromu při běhu, ne tenhle zápis.
  write_consent "$(canon "$P")" "$MD" "$(root_id "$P")" "$ALLOW_DIR/$RKEY" \
    || die "nelze zapsat souhlas do $ALLOW_DIR"
  [ -s "$ALLOW_DIR/$RKEY" ] || die "souhlas se nezapsal."
  echo "Průběžná kontrola poběží v $P, podle kontraktu v $MD."
  echo
  echo "Po každé odpovědi spustí:"
  FOUND=""
  for k in typecheck lint test; do
    v=$(printf '%s\n' "$SEC" | sed -n "s/^[[:space:]]*[-*][[:space:]]*$k:[[:space:]]\{1,\}//p" | head -1 | sed 's/[[:space:]]*$//')
    if [ "$v" = "-" ]; then printf '  %-10s %s\n' "$k:" "(neaplikuje se)"
    elif [ -n "$v" ]; then printf '  %-10s %s\n' "$k:" "$v"; FOUND="$v"; fi
  done
  [ -z "$FOUND" ] && echo "  (nic – kontrakt nemá typecheck, lint ani test, hook tu nic nespustí)"
  # Ostatní klíče jsou dokumentace pro člověka; průběžná kontrola je nepouští.
  # Dvě různé věci, které se nesmí slít: klíč s pomlčkou je ROZHODNUTÍ, že se krok
  # neaplikuje, kdežto klíč s příkazem mimo typecheck/lint/test je příkaz, který
  # průběžná kontrola schválně nepouští (`dev`, `e2e`) a spustí ho jiný krok cyklu.
  DASHES=$(printf '%s\n' "$SEC" | sed -n 's/^[[:space:]]*[-*][[:space:]]*\('"$KEY_RE"'\):[[:space:]]\{1,\}-[[:space:]]*$/\1/p' \
          | paste -sd, - | sed 's/,/, /g')
  OTHER=$(printf '%s\n' "$SEC" | sed -n 's/^[[:space:]]*[-*][[:space:]]*\('"$KEY_RE"'\):[[:space:]]\{1,\}[^-[:space:]].*/\1/p' \
          | grep -vxE 'typecheck|lint|test' | paste -sd, - | sed 's/,/, /g')
  [ -n "$OTHER" ] && echo "  Nespouští: $OTHER (příkazy pro jiné kroky cyklu, ne pro průběžnou kontrolu)"
  [ -n "$DASHES" ] && echo "  Neaplikuje se: $DASHES (pomlčka v kontraktu, tedy vědomé rozhodnutí)"
  echo
  echo "Platí pro celý repozitář včetně jeho worktree – nová větev si o souhlas znovu neříká."
  echo "Neplatí ale pro podadresáře s vlastním CLAUDE.md: rozbalený cizí projekt"
  echo "ve vendor/ nebo stažený tarball si souhlas nepůjčí."
  echo
  echo "Souhlas je vydaný na TENHLE repozitář, poznaný podle prvního commitu: cizí"
  echo "repozitář naklonovaný později na stejnou cestu si ho nepůjčí. Změna kontraktu"
  echo "o nový souhlas neříká."
  echo
  echo "Co ty příkazy udělají, ale určuje package.json, Makefile nebo konfigurace"
  echo "v tomhle repu, a to se neschvaluje. Je-li to cizí naklonovaný repozitář,"
  echo "souhlas hned odeber: ~/.claude/hooks/verify.sh --revoke \"$P\""
  echo
  echo "A platí to i do budoucna: souhlas se vydává jednou, kdežto soubory, které"
  echo "ty příkazy vykonají – testy, skripty, konfigurace – se mění dál a nový"
  echo "souhlas si nevyžádají. Kdo dostane commit do tohohle repozitáře, dostane"
  echo "tím i spuštění svého kódu po první další odpovědi. U repozitáře, kam"
  echo "chodí cizí commity nebo přebíráš cizí větve, to je ta hlavní otázka."
  exit 0
fi

# --contract vypíše kontrakt projektu ve strojovém tvaru `klíč<TAB>příkaz`.
#
# Existuje kvůli CI, která pouští tytéž kroky na cizím stroji. Bez něj si musela
# psát vlastní parser sekce – a ten se s tímhle rozešel hned ve třech vlastnostech:
# nefiltroval HTML komentáře (zakomentovaná sekce nad tou pravou v CI vyhrála),
# neměl pojistku proti dvěma sekcím téhož jména a neznal klíč cwd. Jedna
# implementace, jeden výsledek; druhá se vždycky rozejde a nikdo si toho nevšimne.
#
# Nic nespouští, jen čte, takže souhlas nepotřebuje. Klíč cwd se vypisuje taky –
# kdo příkazy spouští, má je pustit ve stejném adresáři jako průběžná kontrola.
if [ "${1:-}" = "--contract" ]; then
  P=$(canon "${2:-$PWD}") || die "neznámá cesta: ${2:-$PWD}"
  MD=$(find_contract "$P") || die "v ${2:-$PWD} není CLAUDE.md se sekcí ## Kontrakt příkazů."
  N=$(md_body "$MD" | grep -c '^## Kontrakt příkazů')
  [ "$N" -eq 1 ] || die "v $MD je sekce ## Kontrakt příkazů ${N}×; nechávám být, ať se nevypíše nesprávná. Ponech jednu."
  OUT=$(contract_section "$MD" \
    | sed -n 's/^[[:space:]]*[-*][[:space:]]*\('"$KEY_RE"'\):[[:space:]]\{1,\}\(.*\)$/\1\t\2/p' \
    | sed 's/[[:space:]]*$//')
  # cwd se validuje tady, stejně jako při běhu hooku níž, ať CI nemusí mít
  # vlastní kopii té logiky: pomlčka znamená „není“ a nevypíše se, cesta ven
  # z projektu nebo do neexistujícího adresáře skončí chybou. Kořen, vůči kterému
  # se cesta ověřuje, se počítá stejně jako v hooku (proj_for_md), ne ze zadané
  # cesty – ve worktree layoutu leží kontrakt v main/ a zadaný je kontejner.
  CWD_VAL=$(printf '%s\n' "$OUT" | awk -F'\t' '$1 == "cwd" { print $2; exit }')
  if [ -n "$CWD_VAL" ] && [ "$CWD_VAL" != "-" ]; then
    case "$CWD_VAL" in
      /*|*..*) die "kontrakt v $MD má cwd mimo projekt: $CWD_VAL" ;;
    esac
    [ -d "$(canon "$(proj_for_md "$MD")")/$CWD_VAL" ] || die "kontrakt v $MD ukazuje cwd na $CWD_VAL, ten adresář neexistuje."
  fi
  printf '%s\n' "$OUT" | awk -F'\t' '!($1 == "cwd" && $2 == "-")'
  exit 0
fi

# Neznámý přepínač: bez tohohle by hook čekal na stdin a vypadal by jako zaseknutý.
case "${1:-}" in
  "") MODE=hook ;;
  # PostToolUse hook po Edit/Write: pustí klíč `format` nad upraveným souborem.
  # Projde celou cestu souhlasu a otisku kontraktu jako Stop hook, protože
  # formátovač je binárka z repozitáře (decisions.md, *Dvě podmínky pro
  # `PostToolUse` hook*), a od kontroly stavu se oddělí až těsně před ní.
  --format) MODE=format ;;
  *) die "neznámý přepínač ${1}. Použití: --allow <project> | --list | --revoke <project> | --disable <project> | --enable <project> | --contract <project> | --format" ;;
esac

# --- Vstup ---------------------------------------------------------------------
INPUT=$(cat)
# Čte se hned, protože na něm závisí návratový kód die() – viz jeho komentář.
STOP_ACTIVE=$(printf '%s' "$INPUT" | jq -r '.stop_hook_active // false' 2>/dev/null)
have jq || die "chybí jq, hook neběží."
CWD=$(printf '%s' "$INPUT" | jq -r '.cwd // empty' 2>/dev/null)
SESSION=$(printf '%s' "$INPUT" | jq -r '.session_id // "nosession"' 2>/dev/null | tr -cd 'A-Za-z0-9._-')
[ -n "$SESSION" ] || SESSION=nosession
# Formátuje se v projektu SOUBORU, ne session: ve worktree layoutu session stojí
# v kořeni kontejneru a hledání od cwd by našlo kontrakt v main/, takže by se
# soubor z větve buď nenaformátoval, nebo by ho formátoval cizí kontrakt. Totéž
# platí pro soubor v jiném repozitáři, než ve kterém session běží.
FILE=""
if [ "$MODE" = format ]; then
  FILE=$(printf '%s' "$INPUT" | jq -r '.tool_input.file_path // empty' 2>/dev/null)
  [ -n "$FILE" ] || exit 0
  case "$FILE" in /*) ;; *) FILE="${CWD:-$PWD}/$FILE" ;; esac
  # Symbolický odkaz se neformátuje: formátovač by zapsal tam, kam vede, a to
  # může být mimo projekt, pro který platí souhlas.
  [ -f "$FILE" ] && [ ! -L "$FILE" ] || exit 0
  CWD=$(dirname "$FILE")
fi
# Když cwd neexistuje, nepokračovat "někde jinde" – našel by se cizí projekt.
if [ -n "$CWD" ]; then cd "$CWD" 2>/dev/null || die "adresář $CWD neexistuje."; fi

# Vypnutá kontrola se hlásí, nemlčí: ta, o které nikdo neví, že neběží, je horší
# než žádná – tváří se jako záruka, která neplatí.
if [ "${CLAUDE_NO_VERIFY:-0}" = "1" ]; then
  echo "Průběžná kontrola: vypnutá proměnnou CLAUDE_NO_VERIFY, nespustil jsem nic." >&2
  exit 0
fi

# --- Kde je projekt ------------------------------------------------------------
# Ve worktree layoutu stojí session často v kořeni kontejneru, který sám pracovní
# strom není – proto se hledá i v main/ a příkazy pak běží tam, ne v cwd.
ROOT=$(git rev-parse --show-toplevel 2>/dev/null || true)
CLAUDE_MD=$(find_contract "$PWD" || find_contract "${ROOT:-/nonexistent}") || {
  # "Projekt kontrakt nemá" je v pořádku a mlčí se. "Kontrakt tam je, ale nejde
  # přečíst" je ale něco úplně jiného a mlčet se u toho nesmí: stačí jeden
  # neuzavřené ohraničení ``` nad sekcí a md_body považuje zbytek souboru za blok kódu,
  # takže se kontrakt nenajde a kontrola se vypne beze slova. Rozdíl se pozná
  # tím, že sekce je v SYROVÉM souboru, ale v těle bez bloků kódu už ne.
  for c in "$PWD/CLAUDE.md" "$PWD/.claude/CLAUDE.md" "$PWD/main/CLAUDE.md" \
           "${ROOT:-/nonexistent}/CLAUDE.md" "${ROOT:-/nonexistent}/.claude/CLAUDE.md" \
           "${ROOT:-/nonexistent}/main/CLAUDE.md"; do
    [ -f "$c" ] || continue
    grep -q '^## Kontrakt příkazů' "$c" || continue
    # Sekce v souboru je, ale hledání ji nenašlo. Příčiny jsou dvě a míří na
    # opačné strany: buď ji schoval blok kódu či HTML komentář (pak ji nevidí ani
    # md_body, a chyba je v tom souboru), nebo ji md_body vidí (a chyba je pak
    # tady ve verify.sh). Hláška proto musí říct, kterou z nich vidí.
    #
    # Dokud jmenovala jen neuzavřené ohraničení, poslala hledání do souboru i tehdy, když
    # v něm žádné ohraničení nebylo. Doloženo 14. 9. 2026: SIGPIPE ve find_contract se
    # diagnostikoval jako neuzavřené ohraničení a chyba se hledala na špatném místě.
    MD_BODY=$(md_body "$c"); RC_MD_BODY=$?
    if [ "$RC_MD_BODY" -ne 0 ]; then
      die "v $c je sekce ## Kontrakt příkazů, ale čtení těla souboru skončilo chybou (návratový kód $RC_MD_BODY). Je to chyba ve verify.sh, ne v tom souboru. Nespustil jsem nic."
    fi
    # grep -c, ne -q: `-q` by tu nastražil tutéž past se SIGPIPE a pipefail,
    # kvůli které tahle diagnostika vznikla. Tělo bývá velké.
    if [ "$(printf '%s\n' "$MD_BODY" | grep -c '^## Kontrakt příkazů')" -gt 0 ]; then
      die "v $c je sekce ## Kontrakt příkazů a jde přečíst, ale hledání kontraktu ji nenašlo. Je to chyba ve verify.sh, ne v tom souboru. Nespustil jsem nic."
    fi
    die "v $c je sekce ## Kontrakt příkazů, ale v těle bez bloků kódu a komentářů nejde přečíst – nejspíš je nad ní nedovřený blok kódu (\`\`\`) nebo ji obklopuje HTML komentář. Nespustil jsem nic."
  done
  exit 0
}
PROJ=$(canon "$(proj_for_md "$CLAUDE_MD")")

need_tools
[ -d "$ALLOW_DIR" ] && [ ! -O "$ALLOW_DIR" ] && die "$ALLOW_DIR nepatří tobě, nespouštím nic."

KEY=$(proj_key "$(repo_id "$PROJ")")

# Vypínač leží mimo repozitář, a je to záměr. Do 20. 9. 2026 se hledal soubor
# `.claude/no-verify` v projektu – jenže ten se dá commitnout, a pak kontrolu
# vypne i v každém dalším klonu a worktree, aniž by si toho někdo všiml. Tady
# ho může založit jedině ten, kdo má přístup k `$HOME`, a klíč je týž jako
# u souhlasu, takže vypnutí platí pro jeden repozitář, ne pro adresář.
if [ -f "$DISABLED_DIR/$KEY" ]; then
  echo "Průběžná kontrola: vypnutá souborem $DISABLED_DIR/$KEY, nespustil jsem nic." >&2
  exit 0
fi
if ! allow_file "$PROJ" >/dev/null; then
  [ "$MODE" = format ] && exit 0   # hlásí Stop hook, viz die()
  {
    echo "Průběžná kontrola: pro $PROJ není vydaný souhlas, nespustil jsem nic."
    echo "Kontrakt je kód z repozitáře. Projdi si ho, a jestli tomu repozitáři věříš,"
    echo "řekni Claudovi, ať souhlas vydá – Claude Code se tě na to zeptá dialogem:"
    echo "  ~/.claude/hooks/verify.sh --allow \"$PROJ\""
    contract_section "$CLAUDE_MD" \
      | sed -n 's/^[[:space:]]*[-*][[:space:]]*\('"$KEY_RE"'\):[[:space:]]\{1,\}/  \1: /p' || true
  } >&2
  exit 1
fi

# Souhlas platí pro TENHLE repozitář, ne pro cokoliv, co se v jeho stromu najde.
# Souhlas s jediným řádkem je z doby před jakoukoliv vazbou a neplatí – řekne se
# to nahlas i s tím, čím se obnoví; tichý degradovaný režim by z kontroly udělal
# dekoraci.
AF=$(allow_file "$PROJ")
STORED_ID=$(sed -n 3p "$AF")
if [ -z "$STORED_ID" ]; then
  die "souhlas pro $PROJ je ve starém formátu bez vazby na repozitář, nespustil jsem nic. Obnov ho (Claude Code se uživatele zeptá dialogem): ~/.claude/hooks/verify.sh --allow \"$PROJ\""
fi

# Kontrakt musí ležet v KOŘENI pracovního stromu, ne v podadresáři pod ním.
# Klíč souhlasu je odvozený ze sdíleného `.git`, takže platí pro celý strom
# repozitáře – a bez téhle kontroly si jakýkoliv podadresář mohl přinést vlastní
# CLAUDE.md, který se spustil bez dotazu (rozbalený cizí projekt ve `vendor/`,
# stažený tarball, node_modules). Worktree jiné větve to nezasahuje: ten je sám
# kořenem pracovního stromu, takže dál platí, že souhlas pokrývá celý repozitář.
TOPLEVEL=$(git -C "$PROJ" rev-parse --show-toplevel 2>/dev/null || true)
if [ -n "$TOPLEVEL" ] && [ "$(canon "$TOPLEVEL")" != "$PROJ" ]; then
  die "kontrakt $CLAUDE_MD leží v podadresáři, ne v kořeni pracovního stromu ($TOPLEVEL). Souhlas pro repozitář na něj neplatí, nespustil jsem nic."
fi
# Identita repozitáře. Tři tvary uloženého třetího řádku:
# - `root <sha>` – ten commit musí v repozitáři existovat; chybí-li, je na téže
#   cestě jiný repozitář a souhlas neplatí. Ověřuje se existence objektu, ne
#   výpočet kořene, protože ten prochází celou historii a běží po každé odpovědi.
# - `root -` – souhlas vydaný nad repozitářem bez commitu; první běh s commitem
#   identitu doplní.
# - cokoliv jiného je otisk kontraktu z doby, kdy se souhlas vázal na kontrakt.
#   Sedí-li některý na dnešní kontrakt, je to přesně ta kontrola, která dřív
#   platila, takže se souhlas převede na identitu repozitáře bez dotazu; jinak
#   se vydá znovu.
case "$STORED_ID" in
  "root -")
    CURRENT_ID=$(root_id "$PROJ")
    if [ "$CURRENT_ID" != "root -" ]; then
      write_consent "$(sed -n 1p "$AF")" "$(sed -n 2p "$AF")" "$CURRENT_ID" "$AF" \
        || die "nelze doplnit identitu repozitáře do souhlasu $AF, nespustil jsem nic."
    fi ;;
  "root "*)
    git -C "$PROJ" cat-file -e "${STORED_ID#root }^{commit}" 2>/dev/null \
      || die "repozitář v $PROJ nemá první commit repozitáře, pro který byl souhlas vydaný – nejspíš je to jiný repozitář naklonovaný na tutéž cestu. Nespustil jsem nic. Je-li to tvůj repozitář, vypiš uživateli spouštěné příkazy (~/.claude/hooks/verify.sh --contract \"$PROJ\") a spusť ~/.claude/hooks/verify.sh --allow \"$PROJ\" – Claude Code se ho zeptá dialogem." ;;
  *)
    # grep -c, ne -q: s pipefail by předčasný konec grepu shodil rouru (viz výš).
    if [ "$(sed -n '3,$p' "$AF" | grep -cxF "$(contract_fingerprint "$CLAUDE_MD")")" -gt 0 ]; then
      write_consent "$(sed -n 1p "$AF")" "$(sed -n 2p "$AF")" "$(root_id "$PROJ")" "$AF" \
        || die "nelze převést souhlas $AF na vazbu k repozitáři, nespustil jsem nic."
    else
      die "souhlas pro $PROJ je vydaný na jiné znění kontraktu (starý tvar vazby). Nespustil jsem nic. Vypiš uživateli spouštěné příkazy (~/.claude/hooks/verify.sh --contract \"$PROJ\") a spusť ~/.claude/hooks/verify.sh --allow \"$PROJ\" – Claude Code se ho zeptá dialogem."
    fi ;;
esac

# Rozlišit "není to repozitář" (v pořádku, mlčky ven) od "git nefunguje" (nahlas):
# rozbitý git by jinak kontrolu tiše vypnul a nikdo by se to nedozvěděl.
git --version >/dev/null 2>&1 || die "git nefunguje, hook neběží."
git -C "$PROJ" rev-parse --show-toplevel >/dev/null 2>&1 || exit 0   # není to repozitář

# --- Kontrakt: přečíst JEDNOU -------------------------------------------------
# Dřív se soubor četl znovu pro každý krok, takže mezi kontrolou a spuštěním bylo
# okno, ve kterém šel obsah vyměnit.
SECTION=$(contract_section "$CLAUDE_MD")
[ -n "$SECTION" ] || die "sekci ## Kontrakt příkazů se nepodařilo přečíst z $CLAUDE_MD."

# Dvě sekce téhož jména jsou signál, ne konfigurace: sekce se bere od prvního
# výskytu, takže druhá je tiše mrtvá – a kdo ji tam přidal nad tu původní, právě
# vyměnil spouštěné příkazy, aniž by to bylo na první pohled poznat.
SECTIONS=$(md_body "$CLAUDE_MD" | grep -c '^## Kontrakt příkazů')
[ "$SECTIONS" -eq 1 ] || die "v $CLAUDE_MD je sekce ## Kontrakt příkazů ${SECTIONS}×; nechávám být, ať se nespustí nesprávná. Ponech jednu."
cmd_for() {
  printf '%s\n' "$SECTION" | sed -n "s/^[[:space:]]*[-*][[:space:]]*$1:[[:space:]]\{1,\}//p" \
    | head -1 | sed 's/[[:space:]]*$//'
}

# Adresář, ve kterém se kroky spustí. Monorepo a projekt, kde příkazy nejsou
# v kořeni, se jinak nemají jak deklarovat: buď se do kořene napíše příkaz, který
# pustí všechno (a přeteče LIMIT po každé odpovědi), nebo se kontrakt nenapíše vůbec.
WORKDIR="$PROJ"
CWD_KEY=$(cmd_for cwd)
if [ -n "$CWD_KEY" ] && [ "$CWD_KEY" != "-" ]; then
  case "$CWD_KEY" in
    /*|*..*) die "kontrakt v $CLAUDE_MD má cwd mimo projekt: $CWD_KEY" ;;
  esac
  [ -d "$PROJ/$CWD_KEY" ] || die "kontrakt v $CLAUDE_MD ukazuje cwd na $CWD_KEY, ten adresář neexistuje."
  WORKDIR="$PROJ/$CWD_KEY"
fi

# --- Formátování jednoho souboru -----------------------------------------------
# Odbočka PostToolUse hooku. Stav, zámek ani otisk stromu se tu nepoužívají:
# formátovač nic nekontroluje, jen přepíše soubor, a o zelenosti rozhoduje
# Stop hook na konci odpovědi.
if [ "$MODE" = format ]; then
  FMT=$(cmd_for format)
  { [ -z "$FMT" ] || [ "$FMT" = "-" ]; } && exit 0
  REAL="$(canon "$(dirname "$FILE")")/$(basename "$FILE")"
  # Jen soubor uvnitř pracovního stromu, mimo .git a mimo to, co git ignoruje
  # (generované soubory, node_modules, build) – souhlas platí pro projekt,
  # ne pro všechno, co model upraví.
  case "$REAL" in "$PROJ"/.git/*) exit 0 ;; "$PROJ"/*) ;; *) exit 0 ;; esac
  git -C "$PROJ" check-ignore -q -- "$REAL" 2>/dev/null && exit 0
  TMP=$(mktemp "${TMPDIR:-/tmp}/verify.XXXXXX") || die "nelze založit dočasný soubor."
  trap 'rm -f "$TMP"' EXIT INT TERM
  # Cesta jde jako poslední argument, ne vložená do řetězce příkazu: jméno
  # souboru s mezerou nebo `$(…)` tak zůstane jménem a nespustí se.
  ( cd "$WORKDIR" && "$TIMEOUT_BIN" --kill-after=5 "$FORMAT_LIMIT" \
      bash -c "$FMT \"\$1\"" verify-format "$REAL" 2>&1 ) | head -c "$MAX_OUT" > "$TMP"
  RC=${PIPESTATUS[0]}
  [ "$RC" -eq 0 ] && exit 0
  BODY=$(tail -20 "$TMP")
  [ -s "$TMP" ] || BODY="(příkaz skončil kódem $RC bez výstupu)"
  # Nejde spustit nebo nedoběhl: v kódu není co opravovat, ví to jen člověk.
  case "$RC" in
    126|127) { echo "Formátovač nejde spustit – chybí nástroj, nebo je špatně klíč format v $CLAUDE_MD. Soubor $REAL zůstal nenaformátovaný."
               echo "$BODY"; } >&2; exit 1 ;;
    124|137) echo "Formátovač nedoběhl do ${FORMAT_LIMIT} s a byl ukončen; soubor $REAL zůstal nenaformátovaný." >&2; exit 1 ;;
  esac
  # Podmínka 1 z decisions.md: výsledek se nemaskuje. Chyba formátovače nad
  # právě zapsaným souborem je skoro vždy rozbitá syntaxe, a tu má vidět model.
  { echo "Formátovač ($FMT) nad souborem $REAL skončil kódem $RC – soubor zůstal, jak jsi ho zapsal. Nejspíš je v něm chyba syntaxe."
    echo "$BODY"; } >&2
  exit 2
fi

# --- Otisk stavu ---------------------------------------------------------------
# HEAD i rozpracované změny: v projektu se zapnutým autocommitem je strom na konci
# odpovědi čistý, takže "jsou tu rozpracované změny" by kontrolu tiše vypnulo.
#
# Musí zahrnovat OBSAH, ne jen jména: `git status --porcelain` vypíše " M soubor"
# stejně pro první i desátou úpravu téhož souboru. Se samotným porcelainem tedy
# platilo, že po první zelené kontrole šlo tentýž rozpracovaný soubor libovolně
# rozbít a hook to prohlásil za "tenhle stav už prošel" a pustil dál.
# -uall rozbalí neverzované adresáře na jednotlivé soubory. Bez něj je celý nový
# adresář jedinou položkou "?? dir/", test [ -f ] na ní neprojde a obsah se do
# otisku vůbec nedostane – takže po první zelené kontrole šlo do něj psát cokoliv
# a hook to prohlásil za "tenhle stav už prošel". Nová feature přitom skoro vždycky
# začíná novým adresářem, tedy kontrola byla mrtvá právě tam, kde se pracuje.
# -z navíc vypíná kvotování cest, čímž odpadá ruční ořezávání uvozovek, po kterém
# soubor s escapovaným znakem ve jméně z otisku vypadl.
STATUS=""; NCHANGED=0; CONTENT=""
PATHS=()
while IFS= read -r -d '' rec; do
  st=${rec:0:2}
  p=${rec:3}
  STATUS="$STATUS$st $p
"
  NCHANGED=$((NCHANGED + 1))
  PATHS+=("$p")
  # U přejmenování a kopie následuje druhá cesta jako samostatný záznam. Bere se
  # taky – která z dvojice je zdroj a která cíl, se mezi verzemi gitu lišilo,
  # a hashovat obě je levnější než se v tom spoléhat na verzi.
  case "$st" in
    R*|C*) if IFS= read -r -d '' src; then STATUS="$STATUS   $src
"; PATHS+=("$src"); fi ;;
  esac
done < <(git -C "$PROJ" status --porcelain=v1 -z --untracked-files=all 2>/dev/null)

if [ "$NCHANGED" -le 200 ]; then
  # Hash obsahu každého vyjmenovaného souboru. Smazané a nečitelné se přeskočí –
  # jejich zmizení už je vidět v porcelainu.
  for f in ${PATHS+"${PATHS[@]}"}; do
    [ -f "$PROJ/$f" ] || continue
    CONTENT="$CONTENT$(git -C "$PROJ" hash-object -- "$f" 2>/dev/null || echo unreadable) $f
"
  done
else
  # Přes dvě stě změněných souborů: hashování by stálo víc než kontrola sama.
  # Otisk se pak nedá spolehlivě porovnat, takže se kontrola pustí pokaždé.
  CONTENT="many-$NCHANGED-$(date +%s 2>/dev/null || echo x)"
fi
SIG=$(printf '%s\n%s\n%s' "$(git -C "$PROJ" rev-parse HEAD 2>/dev/null || echo nohead)" \
                          "$STATUS" "$CONTENT" | sha)

mkdir -p "$RUN_DIR" 2>/dev/null || die "nelze založit $RUN_DIR"
# Stav je klíčovaný projektem, ne session: o tom, jestli je strom zelený, rozhoduje
# otisk stromu, a ten je pro obě session týž. Dřív si každá platila tutéž kontrolu
# zvlášť.
STATE="$RUN_DIR/$KEY"
# Zámek proti souběhu. Dvě session, které dokončí odpověď zároveň, jinak pustí testy
# nad jedním stromem současně: kolize na portu, na testovací databázi, na dist/ –
# a hlavně obojí přeteče LIMIT, oba kroky dostanou 124 a obě session dostanou
# červenou nad kódem, který je v pořádku.
LOCK="$RUN_DIR/$KEY.lock"
find "$RUN_DIR" -maxdepth 1 -type d -name '*.lock' -mmin +10 -exec rm -rf {} + 2>/dev/null || true
if ! mkdir "$LOCK" 2>/dev/null; then
  echo "Průběžná kontrola tohohle projektu běží v jiné session, nespouštím ji podruhé." >&2
  exit 0
fi
trap 'rmdir "$LOCK" 2>/dev/null' EXIT INT TERM
find "$RUN_DIR" -maxdepth 1 -type f -mmin +240 -delete 2>/dev/null || true
: > "$STATE.test" 2>/dev/null || die "do $RUN_DIR nejde zapsat, hook by běžel bez pojistky."
rm -f "$STATE.test"

OK_SIG=""; SKIP_SIG=""
[ -f "$STATE" ] && read -r OK_SIG SKIP_SIG < "$STATE" 2>/dev/null || true
[ "${OK_SIG:-}" = "$SIG" ] && exit 0     # tenhle stav už prošel
[ "${SKIP_SIG:-}" = "$SIG" ] && exit 0   # nad tímhle stavem jsme se už vzdali

# Pojistka proti smyčce je STOP_ACTIVE, čtený nahoře u INPUT: Claude Code ho
# posílá, když odpověď pokračuje kvůli předchozímu zablokování. Vlastní počítadlo
# tohle nikdy netrefilo, protože otisk stavu se mění každou editací.

# --- Spuštění kroků ------------------------------------------------------------
TMP=$(mktemp "${TMPDIR:-/tmp}/verify.XXXXXX") || die "nelze založit dočasný soubor."
# Jeden trap na obojí: druhý `trap ... EXIT` by ten první tiše přepsal a zámek
# by po doběhnutí zůstal ležet, takže by se kontrola v další odpovědi přeskočila.
trap 'rm -f "$TMP"; rmdir "$LOCK" 2>/dev/null' EXIT INT TERM

run() {
  # timeout bez --foreground schválně: pak běží krok ve vlastní procesní skupině
  # a signál dostane celá, takže po zabitém kroku nezůstanou viset vnukové
  # (npm → node → vitest). S --foreground přežijí a drží otevřenou rouru.
  # head -c drží výstup v mezích – smyčkující příkaz jinak zaplní disk.
  ( cd "$WORKDIR" && "$TIMEOUT_BIN" --kill-after=5 "$LIMIT" bash -c "$1" 2>&1 ) \
    | head -c "$MAX_OUT" > "$TMP"
  return "${PIPESTATUS[0]}"
}

FAILED=""; SKIPPED=""; BROKEN=""
for step in typecheck lint test; do
  CMD=$(cmd_for "$step")
  # Pomlčka znamená "tenhle krok se v projektu neaplikuje" – vědomé rozhodnutí,
  # ne díra v kontraktu, takže se nehlásí jako nezkontrolované.
  [ "$CMD" = "-" ] && continue
  [ -z "$CMD" ] && { SKIPPED="${SKIPPED:+$SKIPPED, }$step"; continue; }
  run "$CMD"; RC=$?
  # Uříznutý výstup: `head -c` zavřelo rouru, takže krok NEDOBĚHL a jeho
  # návratový kód o výsledku nevypovídá – ani když je nula. Nesmí se tedy
  # hlásit zelená ani „oprav kód"; je to rozbité prostředí, jako 126/127.
  #
  # Pozná se to velikostí souboru, ne kódem: ten se podle programu liší.
  # `cat` vrátí 141 (128+SIGPIPE), ale Python zachytí BrokenPipeError a končí
  # 120 – první verze téhle opravy hlídala 141 a kvůli tomu nefungovala.
  if [ "$(wc -c < "$TMP" | tr -d ' ')" = "$MAX_OUT" ]; then
    BROKEN="${BROKEN}
--- ${step}: ${CMD} ---
(krok vypsal přes ${MAX_OUT} B, výstup byl uříznut a krok nedoběhl – jak by dopadl,
není známo. Zkrať jeho výstup, nebo ho z průběžné kontroly vyřaď. Není to nález v kódu.)"
    continue
  fi
  if [ "$RC" -ne 0 ]; then
    # RC se bere hned po volání: uvnitř `if ! run …` by $? byl vždycky 0
    # a diagnostika timeoutu by se nikdy nezobrazila.
    BODY=$(tail -40 "$TMP")
    N=$(wc -l < "$TMP" | tr -d ' ')
    [ "$N" -gt 40 ] && BODY="(zobrazeno posledních 40 ze $N řádků)
$BODY"
    [ ! -s "$TMP" ] && BODY="(příkaz skončil kódem $RC bez výstupu)"
    if [ "$RC" = "124" ] || [ "$RC" = "137" ]; then
      BODY="(krok nedoběhl do ${LIMIT} s a byl ukončen – do průběžné kontroly patří jen to, co je rychlé)
$BODY"
    fi
    # "Test našel chybu" a "test nejde spustit" jsou různé stavy. První je
    # informace pro Clauda – má co opravovat. Druhý je rozbité prostředí:
    # blokovat odpověď by ho hnalo opravovat kód, který za to nemůže.
    # 127 = příkaz neexistuje, 126 = existuje, ale nejde spustit.
    if [ "$RC" = "127" ] || [ "$RC" = "126" ]; then
      BROKEN="${BROKEN}
--- ${step}: ${CMD} ---
${BODY}"
      continue
    fi
    FAILED="${FAILED}
--- ${step}: ${CMD} ---
${BODY}"
  fi
done

note_skipped() { [ -n "$SKIPPED" ] && echo "Nekontrolovalo se: $SKIPPED (chybí v kontraktu příkazů)."; }
note_broken() {
  [ -n "$BROKEN" ] && { echo "Tyhle kroky nejde spustit – chybí nástroj, nebo je špatně kontrakt v $CLAUDE_MD."
                        echo "Nejde o padající kontrolu: neopravuj kód, oprav prostředí nebo kontrakt."
                        echo "$BROKEN"; }
}

if [ -n "$FAILED" ]; then
  if [ "$STOP_ACTIVE" = "true" ]; then
    # Druhý pokus v řadě nad týmž problémem: dál už jen otravujeme.
    printf '%s %s\n' "${OK_SIG:--}" "$SIG" > "$STATE" 2>/dev/null || true
    # exit 2, ne 1: při exit 1 jde stderr jen uživateli a model o tom neví, takže
    # svoje "hotovo" nechá stát nad stavem, který kontrolou neprošel. Zacyklit to
    # nemůže – SKIP_SIG je pro tenhle stav uložený a další volání skončí exit 0.
    { echo "Průběžná kontrola neprošla ani napodruhé – pouštím dál, ale NENÍ to zelené."
      echo "Neopravuj to potřetí. Nehlas práci jako hotovou a napiš uživateli, co zbývá."
      note_skipped; note_broken; echo "$FAILED"; } >&2
    exit 2
  fi
  { echo "Průběžná kontrola není zelená – práci nelze uzavřít. Oprav to, nebo se zeptej uživatele."
    echo "Netvrď, že něco prošlo, bez výstupu příkazu."
    note_skipped; note_broken; echo "$FAILED"; } >&2
  exit 2
fi

printf '%s %s\n' "$SIG" "-" > "$STATE" 2>/dev/null || true
if [ -n "$BROKEN" ]; then
  # Nespuštěný krok se nezapočítá jako "prošlo": stav se neuloží jako zelený,
  # jinak by po opravě prostředí kontrola mlčela, protože otisk už zná.
  printf '%s %s\n' "-" "-" > "$STATE" 2>/dev/null || true
  { note_broken; note_skipped; } >&2
  exit 1
fi
if [ -n "$SKIPPED" ]; then
  # exit 2 ze stejného důvodu jako výš: díra v kontraktu musí do shrnutí, a to
  # píše model. Stav je uložený jako zelený, takže další volání skončí exit 0.
  { echo "Průběžná kontrola prošla, ale nekontrolovalo se: $SKIPPED (chybí v kontraktu v $CLAUDE_MD)."
    echo "Do shrnutí to napiš jako nezkontrolované. Netvrď, že prošlo všechno."
    echo "Nepotřebuje-li projekt ten krok vůbec, zapiš ho do kontraktu s pomlčkou (třeba \`test: -\`) – pak se nehlásí."
    echo "Test, který nic neověřuje, jen aby hláška zmizela, odpovědí není: díru schová, nezavře."; } >&2
  exit 2
fi
exit 0
