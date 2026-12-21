#!/usr/bin/env python3
"""Připnutá sada pravidel semgrepu pro sdílené CI (`.github/workflows/contract.yml`).

Sada `p/owasp-top-ten` se z registru stahuje pokaždé aktuální, takže CI umělo
zčervenat bez jediné změny v projektu. Pravidla registru vznikají z veřejného
repozitáře `semgrep/semgrep-rules`; zámek `semgrep.lock` vedle tohohle skriptu
proto drží jeho commit a seznam souborů s pravidly sady. Samotná pravidla v něm
neleží: licence Semgrep Rules License v1.0 je nedovoluje šířit a tenhle
repozitář je veřejný. CI si repozitář pravidel v připnutém commitu naklonuje.

Režimy:

- `commit` – pro CI: vypíše připnutý commit repozitáře pravidel.
- `args <klon> <cíl>` – pro CI: ověří, že klon stojí na připnutém commitu,
  pracovní strom se od něj neliší (`git status --porcelain`) a každý soubor ze
  zámku v něm je a není symlink, nakopíruje soubory do `<cíl>` a vypíše
  argumenty semgrepu po jednom na řádek. Semgrep skládá ID pravidla z adresáře
  souboru, ve kterém leží, a z cesty, odkud se pouští; registr k tomu přidává
  jméno souboru. Každý soubor proto leží v `<cíl>/<adresáře>/<jméno malými>/rule.yaml`
  a semgrep se pouští **z `<cíl>`** – ID je pak přesně jako z registru, takže
  sedí `# nosemgrep: <id>` v projektech i `--exclude-rule`.
- `update [<klon>]` – ručně, když se má sada posunout: stáhne sadu z registru,
  najde její pravidla v klonu (bez něj naklonuje aktuální `develop`), ověří,
  že se obsahem shodují, a zámek přepíše. Potřebuje PyYAML:
  `uv run --no-project --with pyyaml==6.0.2 python3 .github/semgrep.py update`.
  Posun sady je vědomá změna – commit zámku ukáže, která pravidla přibyla.

Rozhodnutí: `docs/decisions.md`, *Sada pravidel semgrepu je připnutá na commit*.
Návratový kód: 0 v pořádku, 1 nesoulad, 2 chyba volání.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

LOCK = Path(__file__).resolve().parent / "semgrep.lock"
REPO = "https://github.com/semgrep/semgrep-rules"
RULESET = "p/owasp-top-ten"
REGISTRY = f"https://semgrep.dev/c/{RULESET}"
HEADER = (
    "# Připnutá sada pravidel semgrepu – vyrábí ji `.github/semgrep.py update`,\n"
    "# ručně se needituje. `commit` je commit semgrep/semgrep-rules, `config`\n"
    "# soubor s pravidly sady, `exclude` pravidlo, které v souboru leží navíc.\n"
)


COMMIT = re.compile(r"^[0-9a-f]{40}$")


class LockError(Exception):
    pass


def load_lock():
    """Text zámku; chybějící nebo nečitelný zámek je nesoulad, ne traceback."""
    try:
        return LOCK.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise LockError(f"semgrep.lock nejde přečíst: {e}") from None


def read_lock(text):
    """Zámek → (ruleset, commit, configy, excludy)."""
    values = {"ruleset": None, "commit": None}
    configs, excludes = [], []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, _, value = line.partition(" ")
        if not value or any(c.isspace() for c in value):
            raise LockError(f"semgrep.lock:{number}: nečitelný řádek: {raw}")
        if key in values:
            values[key] = value
        elif key == "config":
            if value.startswith("/") or ".." in Path(value).parts:
                raise LockError(f"semgrep.lock:{number}: cesta mimo klon: {value}")
            configs.append(value)
        elif key == "exclude":
            excludes.append(value)
        else:
            raise LockError(f"semgrep.lock:{number}: neznámý klíč `{key}`")
    # CI commit předává `git fetch` jako argument – jen hex, nic, co by git
    # vzal za přepínač.
    if not values["commit"] or not COMMIT.match(values["commit"]):
        raise LockError("semgrep.lock: chybí `commit` jako 40 znaků 0-9a-f")
    if not configs:
        raise LockError("semgrep.lock: žádný `config` – semgrep by nic nekontroloval")
    return values["ruleset"], values["commit"], configs, excludes


def write_lock(ruleset, commit, configs, excludes):
    lines = [HEADER, f"ruleset {ruleset}", f"commit {commit}"]
    lines += [f"config {c}" for c in sorted(configs)]
    lines += [f"exclude {e}" for e in sorted(excludes)]
    return "\n".join(lines) + "\n"


def layout(config):
    """Cesta souboru v `<cíl>`, ze které semgrep složí ID jako registr."""
    path = Path(config)
    return str(Path(*path.parts[:-1], path.stem.lower(), "rule.yaml"))


def layouts(configs):
    """`layout` každého configu; dva na tutéž cestu by se v `<cíl>` přepsaly.

    Porovnává se bez ohledu na velikost písmen – na takovém disku se přepíšou
    i cesty, které se liší jen jí.
    """
    seen, out = {}, []
    for c in configs:
        path = layout(c)
        other = seen.setdefault(path.casefold(), c)
        if other != c:
            raise LockError(
                f"semgrep.lock: `{other}` a `{c}` se rozloží na tutéž cestu `{path}`"
            )
        out.append(path)
    return out


def clean_clone(clone, commit):
    """Klon stojí na `commit` a pracovní strom se od něj neliší."""
    git = ["git", "-C", str(clone)]
    head = subprocess.run(
        [*git, "rev-parse", "HEAD"], capture_output=True, text=True, check=False
    ).stdout.strip()
    if head != commit:
        raise LockError(
            f"klon pravidel stojí na `{head or '?'}`, zámek chce `{commit}`"
        )
    status = subprocess.run(
        [*git, "status", "--porcelain"], capture_output=True, text=True, check=False
    )
    if status.returncode != 0 or status.stdout.strip():
        changed = status.stdout.splitlines()[:5] or [status.stderr.strip()]
        raise LockError(
            "pracovní strom klonu pravidel se liší od commitu: " + "; ".join(changed)
        )


def args(clone, target):
    _, commit, configs, excludes = read_lock(load_lock())
    paths = layouts(configs)
    clone = clone.resolve()
    clean_clone(clone, commit)
    missing = [c for c in configs if not (clone / c).is_file()]
    if missing:
        raise LockError(f"v klonu chybí soubory ze zámku: {', '.join(missing[:5])}")
    # Symlink (i v adresáři nad souborem) by do `<cíl>` zkopíroval cizí obsah.
    linked = [c for c in configs if os.path.realpath(clone / c) != str(clone / c)]
    if linked:
        raise LockError(f"soubor pravidel je symlink: {', '.join(linked[:5])}")
    out = []
    for c, path in zip(configs, paths):
        dest = target / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(clone / c, dest)
        out += ["--config", path]
    for e in excludes:
        out += ["--exclude-rule", e]
    return out


def plan(registry, repo):
    """Vybere soubory klonu pro pravidla sady.

    `registry`: pravidla sady z registru (slovníky s `id` ve tvaru
    `<cesta souboru s tečkami>.<id pravidla>`, jméno souboru malými písmeny).
    `repo`: {relativní cesta souboru: [pravidla v něm]}.
    Vrátí (configy, excludy, problémy). Exclude je ID ve tvaru registru, jak ho
    semgrep hlásí pro soubor rozložený funkcí `layout`.
    """
    index = {}
    for path, rules in repo.items():
        stem = ".".join(Path(path).with_suffix("").parts).lower()
        for rule in rules:
            index[f"{stem}.{rule['id']}".lower()] = (path, rule)
    problems, chosen = [], {}
    for rule in registry:
        hit = index.get(rule["id"].lower())
        if not hit:
            problems.append(f"pravidlo `{rule['id']}` v klonu není")
            continue
        path, local = hit
        strip = lambda r: {k: v for k, v in r.items() if k not in ("id", "metadata")}  # noqa: E731
        if strip(local) != strip(rule):
            problems.append(f"pravidlo `{rule['id']}` se v klonu liší od registru")
        chosen.setdefault(path, set()).add(local["id"])
    excludes = []
    for path, ids in chosen.items():
        prefix = ".".join(Path(layout(path)).parts[:-1])
        excludes += [f"{prefix}.{r['id']}" for r in repo[path] if r["id"] not in ids]
    return sorted(chosen), sorted(excludes), problems


def update(clone=None):
    import yaml  # jen pro ruční posun sady, CI ho nepotřebuje

    with tempfile.TemporaryDirectory() as tmp:
        if clone is None:
            clone = Path(tmp) / "rules"
            subprocess.run(
                ["git", "clone", "-q", "--depth", "1", REPO, str(clone)], check=True
            )
        commit = subprocess.run(
            ["git", "-C", str(clone), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        with urllib.request.urlopen(REGISTRY, timeout=60) as response:  # noqa: S310
            registry = yaml.safe_load(response.read())["rules"]
        repo = {}
        for f in sorted(clone.rglob("*.y*ml")):
            rel = f.relative_to(clone)
            if rel.parts[0].startswith(".") or f.name.endswith(
                (".test.yaml", ".fixed.yaml")
            ):
                continue
            try:
                data = yaml.safe_load(f.read_text(encoding="utf-8"))
            except yaml.YAMLError:
                continue
            if isinstance(data, dict) and isinstance(data.get("rules"), list):
                repo[str(rel)] = [
                    r for r in data["rules"] if isinstance(r, dict) and "id" in r
                ]
        configs, excludes, problems = plan(registry, repo)
        if problems:
            raise LockError("sada nejde připnout:\n  " + "\n  ".join(problems[:20]))
        layouts(configs)
        old = set()
        if LOCK.exists():
            old = set(read_lock(load_lock())[2])
        LOCK.write_text(
            write_lock(RULESET, commit, configs, excludes), encoding="utf-8"
        )
        print(
            f"semgrep.lock: {len(registry)} pravidel v {len(configs)} souborech, "
            f"commit {commit[:7]}; souborů přibylo {len(set(configs) - old)}, "
            f"ubylo {len(old - set(configs))}"
        )


def main(argv):
    try:
        if len(argv) == 2 and argv[1] == "commit":
            print(read_lock(load_lock())[1])
            return 0
        if len(argv) == 4 and argv[1] == "args":
            print("\n".join(args(Path(argv[2]).resolve(), Path(argv[3]).resolve())))
            return 0
        if len(argv) in (2, 3) and argv[1] == "update":
            update(Path(argv[2]).resolve() if len(argv) == 3 else None)
            return 0
    except LockError as e:
        print(e, file=sys.stderr)
        return 1
    except OSError as e:
        # Nezapisovatelný nebo neexistující `<cíl>` je chyba volání.
        print(f"semgrep.py: {e}", file=sys.stderr)
        return 2
    print(
        "použití: semgrep.py commit | semgrep.py args <klon> <cíl> | semgrep.py update [<klon>]",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
