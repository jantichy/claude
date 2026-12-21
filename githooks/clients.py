#!/usr/bin/env python3
"""Kontrola jmen klientů v pushi do veřejného repozitáře na GitHubu.

Volá ji `githooks/pre-push` s argumenty `<remote> <url>` a seznamem
odcházejících refů na standardním vstupu (formát gitu: `<local ref> <local sha>
<remote ref> <remote sha>`). Projde všechno, co se pushem na GitHubu zveřejní:
přidané řádky včetně těch, které přidal až merge, cesty přidaných, změněných
i přejmenovaných souborů (i prázdných a binárních), popisy commitů s autorem
a e-mailem, jména refů a zprávy anotovaných tagů. Najde-li jméno klienta,
vypíše nálezy a skončí kódem 1.

Jména se nikde neopisují, berou se za běhu:

- názvy složek v `~/Clients`,
- názvy profilů `*.md` v `~/Context/Organizations`,
- soukromý seznam `~/Context/Organizations/names.txt`, jeden záznam na řádek:
  `jméno` přidá jméno nebo jiný výraz (značku, doménu), `=Jméno` přidá jméno
  hledané jen přesně v téhle velikosti písmen (jméno, které je zároveň běžné
  slovo), `!slovo` je výjimka – celé slovo, které se nehlásí, i když jméno
  obsahuje, `-jméno` vyřadí položku, která jménem klienta není (profil
  `access.md`). Řádek s `#` na začátku je komentář.

Jméno se hledá na začátku slova a s až třemi písmeny koncovky, aby se chytilo
i skloňování; velikost písmen se nerozlišuje, kromě položek s `=`. Podtržítko
slovo neprodlužuje (`CLIENT_API_KEY` jméno nese), slug s pomlčkou smí mít
v textu pomlčku, mezeru, podtržítko nebo nic.

Jestli je repozitář veřejný, se zjišťuje dotazem na GitHub bez přihlášení: projde
jen u veřejného. Remote mimo GitHub se bere jako soukromý. Když dotaz selže
(výpadek, časový limit), kontroluje se, jako by repozitář veřejný byl – projde
push bez nálezu, zastaví se push se jménem i do soukromého.

Cesty ke zdrojům jdou přepsat proměnnými `CLIENTS_DIR`, `ORGANIZATIONS_DIR`
a `CLIENT_NAMES_FILE`; `CLIENT_CHECK_FORCE=1` vynutí kontrolu i u remote mimo
GitHub. Slouží testům – kontrolu jimi jde jen zpřísnit nebo přesměrovat, vypnout
ji jde jen `git push --no-verify`.
"""

import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

# `python3 -I` adresář skriptu do cesty nepřidá; sousední modul se bere odsud.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import remote  # noqa: E402

ZERO = re.compile(r"^0+$")
# `ssh.github.com:443` je obchvat firewallu, který GitHub sám doporučuje.
GITHUB = re.compile(
    r"(?:^|[@/])(?:ssh\.)?github\.com(?::\d+)?[:/]+([^/]+)/([^/]+?)(?:\.git)?/?$",
    re.IGNORECASE,
)
# Hranice slova bez podtržítka: `CLIENT_API_KEY` i `client_export.csv` jméno nesou.
ALNUM = r"[^\W_]"
SUFFIX = ALNUM + "{0,3}"


def home_path(env, default):
    return Path(os.environ.get(env) or Path.home() / default)


def read_list(path):
    """Soukromý seznam: (přidaná jména, přesná jména, výjimky, vyřazená)."""
    add, exact, allow, drop = set(), set(), set(), set()
    if not path.is_file():
        return add, exact, allow, drop
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        kind, value = line[0], line[1:].strip()
        if kind in "=!-" and not value:
            continue  # prázdný vzor by seděl na každé krátké slovo
        if kind == "=":
            exact.add(value)
        elif kind == "!":
            allow.add(value.lower())
        elif kind == "-":
            drop.add(value.lower())
        else:
            add.add(line.lower())
    return add, exact, allow, drop


def collect_names():
    """Vrátí (jména bez ohledu na velikost, přesná jména, výjimky)."""
    clients = home_path("CLIENTS_DIR", "Clients")
    orgs = home_path("ORGANIZATIONS_DIR", "Context/Organizations")
    names_file = home_path("CLIENT_NAMES_FILE", "Context/Organizations/names.txt")
    add, exact, allow, drop = read_list(names_file)
    names = set(add)
    if clients.is_dir():
        names |= {
            d.name.lower()
            for d in clients.iterdir()
            if d.is_dir() and not d.name.startswith(".")
        }
    if orgs.is_dir():
        names |= {f.stem.lower() for f in orgs.glob("*.md")}
    lowered_exact = {e.lower() for e in exact}
    names = {n for n in names if n and n not in drop and n not in lowered_exact}
    return names, exact, allow


def pattern(name):
    """Jméno na začátku slova s koncovkou; pomlčka ve slugu smí být i mezera."""
    parts = [re.escape(p) for p in re.split(r"[-\s]+", name) if p]
    return f"(?<!{ALNUM})" + r"[-\s_]?".join(parts) + SUFFIX + f"(?!{ALNUM})"


def build_matcher(names, exact, allow):
    regexes = [re.compile(pattern(n), re.IGNORECASE) for n in sorted(names)]
    regexes += [re.compile(pattern(e)) for e in sorted(exact)]

    def find(text):
        hits = []
        for rx in regexes:
            for m in rx.finditer(text):
                if m.group(0).lower() not in allow:
                    hits.append(m.group(0))
        return hits

    return find


def github_repo(url):
    m = GITHUB.search(url or "")
    return (m.group(1), m.group(2)) if m else None


def visibility(owner, repo, timeout=5):
    """`public`, `private`, nebo `unknown`, když dotaz neprojde."""
    url = f"https://github.com/{owner}/{repo}.git/info/refs?service=git-upload-pack"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return "public" if response.status == 200 else "unknown"
    except urllib.error.HTTPError as error:
        return "private" if error.code in (401, 403, 404) else "unknown"
    except Exception:  # proxy, přihlašovací stránka Wi-Fi, rozbitá odpověď
        return "unknown"


def should_check(url):
    if os.environ.get("CLIENT_CHECK_FORCE") == "1":
        return True
    repo = github_repo(url)
    if not repo:
        return False
    return visibility(*repo) != "private"


def git(*args):
    # Cesty bez escapování (`ž` jinak git zapíše jako `\305\276`) a výstup
    # dekódovaný shovívavě: soubor v cp1250 nesmí kontrolu shodit.
    return subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def outgoing(lines, url):
    """Pro každý odcházející ref: (lokální ref, vzdálený ref, sha, argumenty pro `git log`).

    U nové větve se vylučují jen commity, které už má **cílový** remote, a to
    podle něj samotného, ne podle lokálních sledovaných větví (`githooks/remote.py`)
    – commit poslaný dřív do soukromé zálohy nebo do remote, na který `origin`
    mířil před `git remote set-url`, se do veřejného remote dostává teprve teď.
    """
    for line in lines:
        parts = line.split()
        if len(parts) != 4 or ZERO.match(parts[1]):
            continue  # mazání refu nic neposílá
        local_ref, sha, remote_ref, remote_sha = parts
        known = (
            not ZERO.match(remote_sha)
            and git("cat-file", "-e", f"{remote_sha}^{{commit}}").returncode == 0
        )
        if known:
            rng = [f"{remote_sha}..{sha}"]
        else:
            tips = sorted(remote.tips(url))
            rng = [sha, "--not", *tips] if tips else [sha]
        yield local_ref, remote_ref, sha, rng


def scan_ref(local_ref, remote_ref, sha, find):
    """Jména refů a zpráva anotovaného tagu – na GitHubu jsou vidět stejně jako commity."""
    findings = [
        ("-", "jméno refu", hit) for ref in {local_ref, remote_ref} for hit in find(ref)
    ]
    if git("cat-file", "-t", sha).stdout.strip() == "tag":
        findings += [
            ("-", "zpráva tagu", hit)
            for hit in find(git("cat-file", "tag", sha).stdout)
        ]
    return findings


def scan(rng, find):
    """Nálezy v jednom rozsahu: (commit, kde, text)."""
    out = git(
        "log",
        "-p",
        "--cc",
        "--no-color",
        "--no-ext-diff",
        "-U0",
        "--format=%x00%h%x00%an <%ae> %cn <%ce>%n%B%x00",
        *rng,
    )
    findings = []
    chunks = out.stdout.split("\x00")
    # chunks: [před, hash, zpráva, diff, hash, zpráva, diff, ...]
    for i in range(1, len(chunks) - 2, 3):
        sha, message, diff = chunks[i], chunks[i + 1], chunks[i + 2]
        findings += [(sha, "popis commitu", hit) for hit in find(message)]
        findings += scan_diff(sha, diff, find)
    return findings + scan_paths(rng, find)


def scan_paths(rng, find):
    """Cesty přidaných a změněných souborů – i prázdných, binárních a přejmenovaných.

    Z diffu je číst nejde: prázdný nebo binární soubor nemá řádek `+++`
    a přejmenování beze změny obsahu jen `rename to`.
    """
    out = git("log", "--cc", "--name-only", "--diff-filter=d", "--format=%x00%h", *rng)
    findings = []
    for chunk in out.stdout.split("\x00")[1:]:
        sha, _, paths = chunk.partition("\n")
        findings += [
            (sha, "cesta souboru", hit)
            for path in paths.splitlines()
            for hit in find(path)
        ]
    return findings


def added_text(line, width):
    """Text přidaného řádku, nebo None. `width` je počet sloupců prefixu (rodičů)."""
    prefix = line[:width]
    if (
        len(prefix) < width
        or "-" in prefix
        or "+" not in prefix
        or set(prefix) - {"+", " "}
    ):
        return None
    return line[width:]


def scan_diff(sha, diff, find):
    """Přidané řádky diffu; u merge kombinovaný diff (`--cc`) s prefixem na každého rodiče."""
    findings, path, width = [], "?", 1
    for line in diff.splitlines():
        if line.startswith("diff --"):
            width = 2 if line.startswith("diff --cc") else 1
        elif line.startswith("@@"):
            width = len(line) - len(line.lstrip("@")) - 1
        elif line.startswith("+++ "):
            path = line[4:].strip('"').removeprefix("b/")
        elif not line.startswith(
            (
                "--- ",
                "index ",
                "new file",
                "deleted file",
                "similarity",
                "rename ",
                "Binary",
            )
        ):
            text = added_text(line, width)
            if text is not None:
                findings += [(sha, path, hit) for hit in find(text)]
    return findings


def main():
    url = sys.argv[2] if len(sys.argv) > 2 else ""
    lines = sys.stdin.read().splitlines()
    if not should_check(url):
        return 0
    names, exact, allow = collect_names()
    if not names and not exact:
        return 0
    find = build_matcher(names, exact, allow)
    # Adresa, kam push opravdu jde (u `pushurl` ta, ne fetch URL); bez ní jméno.
    target = url or (sys.argv[1] if len(sys.argv) > 1 else "origin")
    findings = []
    for local_ref, remote_ref, sha, rng in outgoing(lines, target):
        findings += scan_ref(local_ref, remote_ref, sha, find) + scan(rng, find)
    if not findings:
        return 0
    print(
        "Push zastaven: odcházející commity nesou jméno klienta a remote je veřejný (nebo to nejde ověřit).",
        file=sys.stderr,
    )
    for sha, where, hit in sorted(set(findings)):
        print(f"  {sha}  {where}: {hit}", file=sys.stderr)
    if remote.note(target):
        print(remote.note(target), file=sys.stderr)
    print(
        "Oprav commity (git commit --amend, git rebase) a pushni znovu. "
        "Je-li nález falešný poplach, přidej výjimku `!slovo` do ~/Context/Organizations/names.txt.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
