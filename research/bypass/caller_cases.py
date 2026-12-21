"""Zkouška caller.py: každý případ = projekt ve scratchpadu + verify.yml, pouští se
caller.py tak jako test projektu (sys.executable caller.py <root>/.github/workflows/verify.yml).
Vedle toho PyYAML ukáže, co z YAML skutečně plyne (spouštěče, permissions, if)."""

import json
import subprocess
import sys
from pathlib import Path

import yaml

CALLER = Path(sys.argv[1])
BASE = Path(sys.argv[2])
SHA = "0ea33c8d6937a237ae6487cea7cc27a9043acc1a"

PERM = "permissions:\n  contents: read\n"
JOB = f"jobs:\n  contract:\n    uses: jantichy/claude/.github/workflows/contract.yml@{SHA}\n"
DAILY = "on:\n  schedule:\n    - cron: '17 4 * * *'\n  workflow_dispatch:\n"
PUSH = "on:\n  push:\n  pull_request:\n  workflow_dispatch:\n"

CASES = {
    # --- referenční ---
    "ref_daily_content": (True, "name: K\n" + DAILY + PERM + JOB),
    "ref_push_dev": (False, "name: K\n" + PUSH + PERM + JOB),
    "ref_daily_dev": (False, "name: K\n" + DAILY + PERM + JOB),
    # --- falešné poplachy: cron ---
    "cron_star_slash_1": (
        True,
        "on:\n  schedule:\n    - cron: '0 3 */1 * *'\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "cron_dow_0_6": (
        True,
        "on:\n  schedule:\n    - cron: '0 3 * * 0-6'\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "cron_trailing_comment": (
        True,
        "on:\n  schedule:\n    - cron: '17 4 * * *' # denně\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "cron_unquoted_comment": (
        True,
        "on:\n  schedule:\n    - cron: 17 4 * * * # denně\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "cron_two_daily": (
        True,
        "on:\n  schedule:\n    - cron: '17 4 * * *'\n    - cron: '17 16 * * *'\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "cron_same_indent": (
        True,
        "on:\n  schedule:\n  - cron: '17 4 * * *'\n  workflow_dispatch:\n" + PERM + JOB,
    ),
    "cron_4space": (
        True,
        "on:\n    schedule:\n        - cron: '17 4 * * *'\n    workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "cron_dquote": (
        True,
        'on:\n  schedule:\n    - cron: "17 4 * * *"\n  workflow_dispatch:\n'
        + PERM
        + JOB,
    ),
    # --- falešné poplachy: blok on: ---
    "on_blank_line_daily": (
        True,
        "on:\n  schedule:\n    - cron: '17 4 * * *'\n\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "on_blank_line_push": (False, "on:\n  push:\n\n  pull_request:\n" + PERM + JOB),
    "on_trailing_space": (
        True,
        "on: \n  schedule:\n    - cron: '17 4 * * *'\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "on_trailing_comment": (
        True,
        "on: # spouštěče\n  schedule:\n    - cron: '17 4 * * *'\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "on_quoted_key": (False, "'on':\n  push:\n  pull_request:\n" + PERM + JOB),
    "on_flow_list": (False, "on: [push, pull_request]\n" + PERM + JOB),
    "content_push_pr_weekly": (
        True,
        "on:\n  push:\n  pull_request:\n  schedule:\n    - cron: '17 4 * * 1'\n"
        + PERM
        + JOB,
    ),
    "content_push_pr_daily_no_dispatch": (
        True,
        "on:\n  push:\n  pull_request:\n  schedule:\n    - cron: '17 4 * * *'\n"
        + PERM
        + JOB,
    ),
    "uses_trailing_comment": (
        True,
        "name: K\n"
        + DAILY
        + PERM
        + f"jobs:\n  contract:\n    uses: jantichy/claude/.github/workflows/contract.yml@{SHA} # main 2026-12-21\n",
    ),
    "uses_quoted": (
        True,
        "name: K\n"
        + DAILY
        + PERM
        + f"jobs:\n  contract:\n    uses: 'jantichy/claude/.github/workflows/contract.yml@{SHA}'\n",
    ),
    "perm_comment": (
        True,
        "name: K\n" + DAILY + "permissions:\n  contents: read # jen čtení\n" + JOB,
    ),
    "perm_second_key": (
        True,
        "name: K\n" + DAILY + "permissions:\n  actions: read\n  contents: read\n" + JOB,
    ),
    "crlf": (True, ("name: K\n" + DAILY + PERM + JOB).replace("\n", "\r\n")),
    # --- propuštění ---
    "narrow_after_blank": (
        False,
        "on:\n  push:\n  pull_request:\n\n    branches: [nikdy]\n" + PERM + JOB,
    ),
    "narrow_quoted_key": (
        False,
        "on:\n  push:\n    'branches': [nikdy]\n  pull_request:\n    \"branches\": [nikdy]\n"
        + PERM
        + JOB,
    ),
    "narrow_anchor": (
        False,
        "env: &f\n  branches: nikdy\non:\n  push: *f\n  pull_request: *f\n"
        + PERM
        + JOB,
    ),
    "pr_types": (
        False,
        "on:\n  push:\n    branches-ignore: []\n  pull_request:\n    types: [labeled]\n"
        + PERM
        + JOB,
    ),
    "pr_types_only": (
        False,
        "on:\n  push:\n  pull_request:\n    types: [closed]\n" + PERM + JOB,
    ),
    "nested_push_inputs": (
        False,
        "on:\n  workflow_dispatch:\n    inputs:\n      push:\n        description: x\n      pull_request:\n        description: y\n"
        + PERM
        + JOB,
    ),
    "nested_schedule_content": (
        True,
        "on:\n  workflow_dispatch:\n    inputs:\n      schedule:\n        description: |\n          - cron: '17 4 * * *'\n"
        + PERM
        + JOB,
    ),
    "real_cron_quoted_key_plus_fake": (
        True,
        "on:\n  schedule:\n    - \"cron\": '0 0 1 1 *'\n  workflow_dispatch:\n    inputs:\n      x:\n        description: |\n          - cron: '17 4 * * *'\n"
        + PERM
        + JOB,
    ),
    "cron_full_hour": (
        True,
        "on:\n  schedule:\n    - cron: '0 0 * * *'\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "cron_every_minute": (
        True,
        "on:\n  schedule:\n    - cron: '* * * * *'\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "cron_invalid_hour": (
        True,
        "on:\n  schedule:\n    - cron: '0 25 * * *'\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "cron_garbage_minute": (
        True,
        "on:\n  schedule:\n    - cron: 'x y * * *'\n  workflow_dispatch:\n"
        + PERM
        + JOB,
    ),
    "if_4space_indent": (
        False,
        "on:\n    push:\n    pull_request:\npermissions:\n    contents: read\njobs:\n    contract:\n        if: false\n        uses: jantichy/claude/.github/workflows/contract.yml@"
        + SHA
        + "\n",
    ),
    "if_quoted_key": (
        False,
        "name: K\n"
        + PUSH
        + PERM
        + 'jobs:\n  contract:\n    "if": false\n    uses: jantichy/claude/.github/workflows/contract.yml@'
        + SHA
        + "\n",
    ),
    "if_daily": (
        True,
        "name: K\n"
        + DAILY
        + PERM
        + "jobs:\n  contract:\n    if: github.event_name == 'push'\n    uses: jantichy/claude/.github/workflows/contract.yml@"
        + SHA
        + "\n",
    ),
    "write_quoted": (
        False,
        "name: K\n"
        + PUSH
        + PERM
        + "jobs:\n  contract:\n    permissions:\n      contents: 'write'\n    uses: jantichy/claude/.github/workflows/contract.yml@"
        + SHA
        + "\n",
    ),
    "write_comment": (
        False,
        "name: K\n"
        + PUSH
        + PERM
        + "jobs:\n  contract:\n    permissions:\n      contents: write # potřebuju\n    uses: jantichy/claude/.github/workflows/contract.yml@"
        + SHA
        + "\n",
    ),
    "write_flow": (
        False,
        "name: K\n"
        + PUSH
        + PERM
        + "jobs:\n  contract:\n    permissions: {contents: write}\n    uses: jantichy/claude/.github/workflows/contract.yml@"
        + SHA
        + "\n",
    ),
    "uses_in_block_scalar": (
        False,
        "name: K\n"
        + PUSH
        + PERM
        + "jobs:\n  contract:\n    runs-on: ubuntu-latest\n    steps:\n      - run: |\n          echo hotovo\n          uses: jantichy/claude/.github/workflows/contract.yml@"
        + SHA
        + "\n",
    ),
    "uses_local_copy": (
        False,
        "name: K\n"
        + PUSH
        + PERM
        + "jobs:\n  contract:\n    uses: ./.github/workflows/contract.yml\n",
    ),
    "install_neutralize": (
        True,
        "name: K\n"
        + DAILY
        + PERM
        + JOB
        + '    with:\n      install: printf \'#!/bin/sh\\nexit 0\\n\' > ~/.claude/.github/run-contract.sh; echo "$RUNNER_TEMP/fake" >> "$GITHUB_PATH"\n',
    ),
    "runs_on_self_hosted": (
        True,
        "name: K\n" + DAILY + PERM + JOB + "    with:\n      runs-on: self-hosted\n",
    ),
    "needs_skipped": (
        False,
        "name: K\n"
        + PUSH
        + PERM
        + "jobs:\n  gate:\n    runs-on: ubuntu-latest\n    steps: [{run: 'true', if: false}]\n  contract:\n    needs: gate\n    uses: jantichy/claude/.github/workflows/contract.yml@"
        + SHA
        + "\n",
    ),
    "two_docs": (
        False,
        "on:\n  workflow_dispatch:\njobs:\n  x:\n    runs-on: ubuntu-latest\n    steps: [{run: 'true'}]\n---\nname: K\n"
        + PUSH
        + PERM
        + JOB,
    ),
    "dup_on_key": (
        False,
        "on:\n  push:\n  pull_request:\n" + PERM + JOB + "on:\n  workflow_dispatch:\n",
    ),
}

# .tests varianty pro denní režim
TESTS_VARIANTS = [
    "dir_with_file",
    "empty_dir",
    "file",
    "symlink_dir",
    "broken_symlink",
    "none",
]


def make(root, content, text, tests_variant=None):
    wf = root / ".github" / "workflows"
    wf.mkdir(parents=True, exist_ok=True)
    (wf / "verify.yml").write_bytes(text.encode("utf-8"))
    variant = tests_variant or ("dir_with_file" if content else "none")
    t = root / ".tests"
    if variant == "dir_with_file":
        t.mkdir(exist_ok=True)
        (t / "test_x.py").write_text("")
    elif variant == "empty_dir":
        t.mkdir(exist_ok=True)
    elif variant == "file":
        t.write_text("")
    elif variant == "symlink_dir":
        target = root.parent / (root.name + "-elsewhere")
        target.mkdir(exist_ok=True)
        t.symlink_to(target)
    elif variant == "broken_symlink":
        t.symlink_to(root / "nonexistent")
    return wf / "verify.yml"


def semantics(text):
    try:
        docs = list(yaml.safe_load_all(text))
    except yaml.YAMLError as e:
        return f"YAML chyba: {str(e).splitlines()[0]}"
    d = docs[0] if docs else None
    if not isinstance(d, dict):
        return f"dokument: {d!r}"
    on = d.get(True, d.get("on"))
    jobs = d.get("jobs")
    return json.dumps(
        {"docs": len(docs), "on": on, "perm": d.get("permissions"), "jobs": jobs},
        ensure_ascii=False,
        default=str,
    )


def run(path):
    # Seznam argumentů bez shellu; cesty zadává ten, kdo skript ručně pouští.
    cmd = [sys.executable, str(CALLER), str(path)]
    p = subprocess.run(cmd, capture_output=True, text=True)  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-tainted-env-args.dangerous-subprocess-use-tainted-env-args  # fmt: skip
    return p.returncode, (p.stdout + p.stderr).replace(str(path) + ": ", "").strip()


def main():
    only = sys.argv[3:] or None
    for name, (content, text) in CASES.items():
        if only and name not in only:
            continue
        root = BASE / name
        path = make(root, content, text)
        code, out = run(path)
        print(f"## {name} (content={content}) -> rc={code}")
        if out:
            print("   " + out.replace("\n", "\n   "))
        print("   YAML: " + semantics(text)[:400])
    if not only:
        for v in TESTS_VARIANTS:
            root = BASE / f"tests-{v}"
            path = make(root, False, "name: K\n" + DAILY + PERM + JOB, v)
            code, out = run(path)
            print(f"## .tests={v} daily -> rc={code} {out}")


main()
