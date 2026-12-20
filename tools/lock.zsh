# Odemykání a zamykání šifrovaných klientů – funkce `unlock` a `lock` pro zsh.
#
# Klient je šifrovaný obraz disku `<jméno>.sparsebundle` (Disk Utility, Obraz
# dynamického balíku, heslo NEukládat do Klíčenky – s ním obraz odemkne i agent
# bez dotazu). `unlock` ho hledá v aktuální složce, připojí vedle obrazu do
# složky `<jméno>` a vstoupí do ní; `lock` ho odpojí a složka zmizí. Zamčený klient tak na disku nenechá ani
# prázdnou složku, do které by se dalo zapsat nešifrovaně.
#
# Načítá se z ~/.zshrc:  source ~/.claude/tools/lock.zsh
#
# Jsou to funkce, ne skript, protože mění pracovní složku shellu: `unlock` do
# klienta vstoupí, `lock` z něj vystoupí – shell, který v klientovi stojí,
# by jinak odpojení sám blokoval. Násilné odpojení tu schválně není: dokud
# v klientovi běží session Clauda nebo je v něm otevřený soubor, macOS
# odpojení odmítne a `lock` řekne, že v klientovi něco běží.

# Složka, ve které se klienti hledají: aktuální, a stojím-li uvnitř
# odemčeného klienta, ta, ve které leží jeho obraz.
_lock_dir() {
  local enclosing
  if enclosing=$(_lock_enclosing); then
    print -r -- "${enclosing:h}"
  else
    print -r -- "$PWD"
  fi
}

# Odemčený klient, ve kterém stojím: nejbližší nadřazený přípojný bod, vedle
# kterého leží obraz stejného jména.
_lock_enclosing() {
  local d=$PWD
  while [[ $d != / ]]; do
    if _lock_is_mounted "$d" && [[ -e ${d:h}/${d:t}.sparsebundle ]]; then
      print -r -- "$d"
      return 0
    fi
    d=${d:h}
  done
  return 1
}

# Je adresář přípojným bodem (jiné zařízení než jeho rodič)?
_lock_is_mounted() {
  [[ -d $1 ]] || return 1
  [[ $(stat -f %d "$1") != $(stat -f %d "${1:h}") ]]
}

# Jména klientů v šifrovaném obrazu.
_lock_images() {
  local dir=$(_lock_dir) f
  for f in "$dir"/*.sparsebundle(N); do
    print -r -- "${${f:t}%.sparsebundle}"
  done
}

# Jména odemčených klientů.
_lock_unlocked() {
  local dir=$(_lock_dir) d
  for d in "$dir"/*(N/); do
    _lock_is_mounted "$d" && print -r -- "${d:t}"
  done
}

# Nešifrované složky klientů (adresář, který není připojený obraz).
_lock_plain() {
  local dir=$(_lock_dir) d
  for d in "$dir"/*(N/); do
    [[ ${d:t} == *.sparsebundle ]] && continue
    _lock_is_mounted "$d" || print -r -- "${d:t}"
  done
}

# Vybere z kandidátů (argumenty 2…) jméno podle dotazu $1: přesná shoda,
# pak začátek, pak výskyt kdekoli – vše bez ohledu na velikost písmen.
# Vytiskne všechny shody nejlepší úrovně.
_lock_match() {
  local query=${(L)1} name
  shift
  local -a exact prefix inner
  for name in "$@"; do
    if [[ ${(L)name} == $query ]]; then
      exact+=("$name")
    elif [[ ${(L)name} == ${query}* ]]; then
      prefix+=("$name")
    elif [[ ${(L)name} == *${query}* ]]; then
      inner+=("$name")
    fi
  done
  if (( $#exact )); then
    print -rl -- $exact
  elif (( $#prefix )); then
    print -rl -- $prefix
  else
    print -rl -- $inner
  fi
}

# Očistí dotaz o cestu, příponu a koncové lomítko.
_lock_query() {
  local q=${1%/}
  q=${q:t}
  print -r -- "${q%.sparsebundle}"
}

unlock() {
  local dir=$(_lock_dir)
  if (( $# == 0 )); then
    print -r -- "Použití: unlock <klient>"
    print -r -- "Zamčení klienti v $dir:"
    _lock_images | sed 's/^/  /'
    return 2
  fi
  local query=$(_lock_query "$*")
  local -a found=("${(@f)$(_lock_match "$query" "${(@f)$(_lock_images)}")}")
  found=(${found:#})
  if (( $#found == 0 )); then
    local -a plain=("${(@f)$(_lock_match "$query" "${(@f)$(_lock_plain)}")}")
    plain=(${plain:#})
    if (( $#plain )); then
      print -r -- "Klient „${plain[1]}“ není šifrovaný – leží v $dir jako obyčejná složka."
    else
      print -r -- "Šifrovaného klienta „$query“ jsem v $dir nenašel."
    fi
    return 1
  fi
  if (( $#found > 1 )); then
    print -r -- "„$query“ sedí na víc klientů, upřesni:"
    print -rl -- ${found/#/  }
    return 1
  fi
  local name=$found[1] mp="$dir/$found[1]"
  if _lock_is_mounted "$mp"; then
    print -r -- "Klient „$name“ už je odemčený: $mp"
    cd "$mp"
    return 0
  fi
  if [[ -e $mp ]]; then
    print -r -- "Vedle obrazu leží nešifrovaná složka „$name“ – obraz do ní nepřipojím. Rozhodni, co s ní."
    return 1
  fi
  # Složku pro připojení zakládáme sami: novější macOS si ji vytvoří, starší
  # (runner CI) odmítne připojit do neexistující. Při selhání ji uklidíme,
  # aby nezůstala prázdná složka, do které by se dalo psát nešifrovaně.
  mkdir "$mp" || return 1
  if ! diskutil image attach --mountPoint "$mp" "$dir/$name.sparsebundle" >/dev/null; then
    rmdir "$mp" 2>/dev/null
    return 1
  fi
  print -r -- "Klient „$name“ je odemčený: $mp"
  cd "$mp"
}

lock() {
  local dir=$(_lock_dir) name
  if (( $# == 0 )); then
    local enclosing
    if enclosing=$(_lock_enclosing); then
      dir=${enclosing:h}
      name=${enclosing:t}
    else
      print -r -- "Použití: lock <klient>, nebo lock uvnitř odemčeného klienta"
      print -r -- "Odemčení klienti v $dir:"
      _lock_unlocked | sed 's/^/  /'
      return 2
    fi
  else
    local query=$(_lock_query "$*")
    local -a found=("${(@f)$(_lock_match "$query" "${(@f)$(_lock_unlocked)}")}")
    found=(${found:#})
    if (( $#found == 0 )); then
      local -a plain=("${(@f)$(_lock_match "$query" "${(@f)$(_lock_plain)}")}")
      plain=(${plain:#})
      if (( $#plain )); then
        print -r -- "Klient „${plain[1]}“ není šifrovaný – není co zamknout."
      else
        print -r -- "Odemčeného klienta „$query“ v $dir nevidím."
      fi
      return 1
    fi
    if (( $#found > 1 )); then
      print -r -- "„$query“ sedí na víc klientů, upřesni:"
      print -rl -- ${found/#/  }
      return 1
    fi
    name=$found[1]
  fi
  local mp="$dir/$name"
  [[ $PWD == $mp || $PWD == $mp/* ]] && cd "$dir"
  if ! diskutil eject "$mp" >/dev/null 2>&1; then
    print -r -- "Klienta „$name“ nejde zamknout – něco v něm běží."
    return 1
  fi
  # Složku, kterou si `unlock` založil sám, odpojení nesmaže; `rmdir` smaže jen prázdnou.
  [[ -d $mp ]] && rmdir "$mp" 2>/dev/null
  print -r -- "Klient „$name“ je zamčený."
}

# Doplňování Tabem: unlock nabízí zamčené klienty, lock odemčené; stejně
# jako funkce bez ohledu na velikost písmen a i podle kusu ze středu jména.
_lock_matcher='m:{[:lower:][:upper:]}={[:upper:][:lower:]} l:|=* r:|=*'
_unlock_complete() { compadd -M "$_lock_matcher" -- ${(f)"$(_lock_images)"} }
_lock_complete() { compadd -M "$_lock_matcher" -- ${(f)"$(_lock_unlocked)"} }
if (( $+functions[compdef] )); then
  compdef _unlock_complete unlock
  compdef _lock_complete lock
fi
