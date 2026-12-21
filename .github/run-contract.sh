#!/bin/sh
# Spustí příkazy z kontraktu projektu a skončí nenulově, selhal-li kterýkoliv.
#
# Stojí ve vlastním souboru, ne v těle kroku workflow, kvůli jediné věci:
# takhle se dá spustit a změřit. Textové kontroly nad workflow neuměly poznat,
# že přestalo umět zčervenat – `exit 0`, `continue-on-error`, `|| true`,
# prázdný kontrakt i smazané `set -e` jimi prošly (doloženo 18. 9. 2026
# v jednom z projektů, kde tahle kopie vznikla). `tests/test_ci.py` proto
# pouští obojí: kontrakt ze samých pomlček musí vrátit 0 a kontrakt
# s padajícím příkazem 1.
#
# Volá ho sdílený `.github/workflows/contract.yml` z klonu konfigurační vrstvy,
# takže projekty si ho nenesou – dřív ho měl každý v kopii.
#
# Kontrakt se sem nepíše ani neparsuje podruhé – přebírá se z `verify.sh
# --contract` jako TSV, což je tentýž kód, který příkazy spouští lokálně.

set -e

# Jmenovaný seznam kroků, které do CI patří. Ne všechny klíče kontraktu:
# `dev` je watch server, který nikdy neskončí, `cwd` není příkaz, `format`
# přepisuje, nic nekontroluje. Čte ho i `caller.py`, aby vstup `skip`
# v projektu poznal překlep dřív, než ho shodí CI – proto tvar na jednom řádku.
steps="typecheck lint test build e2e audit coverage a11y perf mutation"

contract="${1:?použití: run-contract.sh <contract.tsv> [kroky k vynechání]}"
[ -r "$contract" ] || { echo "::error::kontrakt $contract nejde přečíst"; exit 1; }

# Kroky, které projekt na runneru vědomě nepouští (vstup `skip` sdíleného
# workflow) – typicky nástroj, který na Linuxu není (`swiftc` s EventKit).
# Neznámé jméno běh shodí dřív, než se cokoli spustí: překlep by jinak
# nevynechal nic a zamýšlený krok by tiše padal, nebo by vynechal něco jiného.
# `set -f`, aby `*` ve vstupu nebyl glob.
set -f
skip=$(printf '%s' "${2:-}" | tr '\t\n,' '   ')
for name in $skip; do
  case " $steps " in
    *" $name "*) ;;
    *) echo "::error::skip – ${name} není krok CI, znám jen: $steps"; exit 1 ;;
  esac
done
set +f

# Absolutní cesta, a to JEŠTĚ PŘED `cd` níž: smyčka čte kontrakt znovu, takže
# relativní cesta by se po přepnutí adresáře nenašla a se `set -e` by skript
# spadl na něčem, co vypadá jako chyba jinde. Dnes to nehrozí (workflow předává
# $RUNNER_TEMP a projekt klíč `cwd` nemá), ale je to past, ne vlastnost.
case "$contract" in
  /*) ;;
  *)  contract="$(cd "$(dirname "$contract")" && pwd)/$(basename "$contract")" ;;
esac

# `cwd` posouvá, kde se příkazy spouštějí – průběžná kontrola ho respektuje,
# takže CI musí taky, jinak by každá pouštěla něco jiného.
cwd=$(awk -F'\t' '$1 == "cwd" { print $2 }' "$contract")
if [ -n "$cwd" ]; then
  cd "$cwd"
fi

# Klíč, který projekt nemá, i krok vynechaný vstupem `skip` se přeskočí
# nahlas – tichý přeskok se nepozná od kontroly, která proběhla a nic nenašla.
status=0
for key in $steps; do
  case " $skip " in
    *" $key "*)
      echo "::warning::$key – vynechaný vstupem skip, v CI se nekontroluje"
      continue
      ;;
  esac
  command=$(awk -F'\t' -v k="$key" '$1 == k { print $2 }' "$contract")
  if [ -z "$command" ]; then
    echo "::notice::$key – není v kontraktu, nekontroluje se"
    continue
  fi
  if [ "$command" = "-" ]; then
    echo "::notice::$key – projekt ho vědomě nemá"
    continue
  fi
  echo "::group::$key"
  if sh -c "$command"; then
    echo "::endgroup::"
  else
    echo "::endgroup::"
    echo "::error::$key selhal"
    status=1
  fi
done
exit $status
