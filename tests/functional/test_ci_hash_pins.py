"""T676 (SEC-T675-09, SEC-T675-03, SEC-T646-04, SEC-014) -- hash-locked Python packages and supported CI images.

Six contracts, each with a mutation proof (the guard's input is damaged in memory and the checker must
then report an error):

  1. every `pip install` in .gitlab-ci.yml is `--require-hashes -r ci/requirements-*.txt`, with no extra
     package, index, find-links or editable argument (the unit-tests job binds the host Docker socket);
  2. every lock file (`ci/*.txt`, `implementation/runtime/*/requirements-mcp-server.lock.txt`) pins every
     entry to `==` with at least one sha256 hash, holds every direct requirement of its input file at a
     version the input allows, and the two runtime locks are identical;
  3. `httpx2` is at least 2.12.0 (GHSA-8xx6-hgc6-gc2m) in both runtime requirement files and every lock;
  4. no CI image is end of life (Node <= 20 or an odd Node major, Alpine <= 3.21, Python <= 3.9; table dated
     2026-10-22), and every image still carries its sha256 digest;
  5. T739 (plan-136): `release-docs-gate` installs `ci/requirements-release.txt` before the gate runs, in the exact
     form, and that lock holds only markdown-it-py and mdurl, at the versions and hashes of the CI lock;
  6. T741 (SEC-T739-05, SEC-T741-01 to -04, -09, -10): `ci_pin_problems` covers these routes. Anywhere in the file: a
     merge key, an explicit tag, a plain scalar starting with a colon, a key that is not a string. On the three tag
     jobs: the keys, stage, rules, variables and image, the `needs` of `release`, and the before_script and script of
     the two gates. At the file level: the refused top-level keys, the stages, the variables and the key names of
     `default`. On any job: a `CI_` variable in `variables` or `parallel:matrix`. Outside the tag jobs: any job that
     could run in a tag pipeline.
     T744 (SEC-T741-12, -17) adds the script and artifacts of `release`, the values of `default.tags` and
     `default.interruptible`, and `GIT_STRATEGY: clone` on the two gates. The before_script of `release` is not pinned
     here (test_publish_release_job_token reads it), and no pin can stop what a job's script does on a branch: that stays
     with code review.
     T750 (SEC-T745-01, -04, -05, -07) adds `GIT_STRATEGY: clone` on `release`, `timeout` on the docs gate, the removal of
     the clone credential that opens the docs gate's before_script, and scripts/run-allowlisted.py on every command of
     the two gates. The allowlist filters a child's environment only: the job's shell keeps its variables, and in the
     drift gate the clone credential stays readable in its file. scripts/run-allowlisted.py itself is code that every
     gate command passes through, and no pin reads it: a change to it is for code review, and test_run_allowlisted only
     catches a careless one, such as an exit under CI's variables (SEC-T751-02).
     SEC-T745-06, SEC-T751-05: none of this binds a `GIT_STRATEGY` or a `CI_PROJECT_DIR` set as a CI/CD variable at
     project, group or instance level. GitLab's order of precedence puts each of those above `variables` in the job, and
     a predefined variable such as `CI_PROJECT_DIR` lowest of all (docs.gitlab.com/ci/variables/, read 2026-11-06; for
     these names not run), so one would skip the clone, or point the removal of the clone credential at another path,
     with every test green. The project, its group and the instance must hold no variable of either name. The project
     held none on 2026-11-06 (its only CI/CD variable was WIKI_TOKEN, per the orchestrator); the group and the instance
     are unread, and no test reads any of them: the first-tag rehearsal in CONTRIBUTING.md checks the result in the log.
     The rule on tag jobs (SEC-T741-16) assumes nobody can set a pipeline variable: a person running a pipeline on a tag
     with `CI_COMMIT_BRANCH=x` would make a branch condition true with no file edit. That is this project's setting
     (`ci_pipeline_variables_minimum_override_role` is `no_one_allowed`, read 2026-11-06), and no test reads it.
     The limit: this guards a merge, because `unit-tests` runs on merge request and branch pipelines, not on a tag. A
     tag cut from a commit that never went through them is not guarded. The check reads the file with PyYAML, and
     GitLab's parser can differ on what PyYAML does not refuse.
     T810 (SEC-T741-17, plan-159) adds `tags: ["release-gate"]` on the three tag jobs, exactly, and refuses the name
     `release-gate` anywhere else in the file (`default`, the file-level variables, hidden jobs, a variable that a
     `tags` entry could expand), a `$` in any other job's `tags`, and an `extends` of a tag job. The runner's own
     settings (protected, run untagged jobs off, `allowed_images`) are the user's, and no test reads them.
     T884 (SEC-T811-03) refuses the keys `trigger` and `inherit` on every job, hidden ones included, and outside the tag
     jobs a `tags` that is not a non-empty list of literal strings: a child pipeline, a job that drops `default.tags`, and
     `tags: []` would each bypass the runner pin. T884 (SEC-T751-01, -07, SEC-T768-04) also pins the removal of the clone
     credential after the drift gate's last fetch, `python3 -I` on every Python child of the two gates (and
     `[sys.executable, "-I", ...]` for the gate's version check), and the CA-chain check of ca-chain-check-python in the
     drift gate, with the release floor (`--ca-release`) in the other two tag jobs.
     T919 (SEC-T756-02, plan-206) pins the CA of the tag jobs' network git calls: the drift gate's guard on
     CI_SERVER_TLS_CA_FILE (before the fetches and the removal of its directory), the empty CA directory, and
     `-c http.sslCAInfo="${CI_SERVER_TLS_CA_FILE:?}" -c http.sslCAPath=/tmp/ca-path-empty` on both fetches; and
     `--git-ca-file "${CI_SERVER_TLS_CA_FILE}"` on the release command (the script's side:
     tests/functional/test_publish_release_git_ca.py). The runner provides the variable even without `tls-ca-file`
     (the chain of its own connection, T765), so whether `tls-ca-file` is set is a user check that no test reads.
"""
from __future__ import annotations

import copy
import datetime as dt
import hashlib
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from tests._helpers.repo import repo_root

ROOT = repo_root()
CI_YML = ROOT / ".gitlab-ci.yml"
LOCKS = {
    "ci/requirements-ci.txt": "ci/requirements-ci.in",
    "ci/requirements-gate.txt": "ci/requirements-gate.in",
    "ci/requirements-release.txt": "ci/requirements-release.in",
    "implementation/runtime/security/requirements-mcp-server.lock.txt":
        "implementation/runtime/security/requirements-mcp-server.txt",
    "implementation/runtime/memory/requirements-mcp-server.lock.txt":
        "implementation/runtime/memory/requirements-mcp-server.txt",
}
HTTPX2_FLOOR = (2, 12, 0)
ENTRY = re.compile(r"^(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)==(?P<version>[0-9][0-9A-Za-z.!+_-]*)(?P<marker>\s*;[^\\]*)?\s*\\?$")
HASH = re.compile(r"^\s+--hash=sha256:[0-9a-f]{64}\s*\\?$")
INPUT_REQ = re.compile(r"^(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)\s*(?P<op>==|>=)?\s*(?P<version>[0-9][0-9A-Za-z.]*)?\s*$")
RUN_ALLOWLISTED = "python3 -I scripts/run-allowlisted.py"
KEEP_JOB_TOKEN = f"{RUN_ALLOWLISTED} --keep CI_JOB_TOKEN --"
RELEASE_GATE_JOB = "release-docs-gate"
RELEASE_GATE_REMOVE = 'rm -rf .git "${CI_PROJECT_DIR}.tmp"'
CA_RELEASE_CHECK = f"{RUN_ALLOWLISTED} -- sh scripts/check-ca-chains.sh --ca-release"  # T884 (SEC-T768-04)
RELEASE_GATE_INSTALL = (f"{RUN_ALLOWLISTED} -- python3 -I -m pip install --no-cache-dir --disable-pip-version-check --quiet "
                        "--require-hashes --only-binary=:all: -r ci/requirements-release.txt")
RELEASE_GATE_COMMAND = f'{RUN_ALLOWLISTED} -- python3 -I scripts/verify-release-docs.py --tag "${{CI_COMMIT_TAG}}"'
RELEASE_GATE_TIMEOUT = "10 minutes"
DRIFT_GATE_JOB = "main-develop-drift-gate"
DRIFT_GATE_APK = f"{RUN_ALLOWLISTED} -- apk add --no-cache 'openssl~=3.5' 'git~=2.54'"
CA_FIXTURES = "tests/fixtures/ca-chains"
# T884 (SEC-T768-04): the CA-chain check of ca-chain-check-python, each line allowlisted, before the fetches.
DRIFT_GATE_CA_BEFORE_APK = [
    f"{RUN_ALLOWLISTED} -- sh -c 'mkdir /tmp/ca-shipped && cp -L /etc/ssl/cert.pem /tmp/ca-shipped/cert.pem "
    "&& cp -RL /etc/ssl/certs /tmp/ca-shipped/certs'",
    CA_RELEASE_CHECK,
]
DRIFT_GATE_CA_AFTER_APK = [
    f"{RUN_ALLOWLISTED} -- sh -c 'cd {CA_FIXTURES} && sha256sum -c SHA256SUMS'",
    CA_RELEASE_CHECK,
    *(f"{RUN_ALLOWLISTED} -- sh scripts/check-ca-chains.sh {store} {CA_FIXTURES}"
      for store in ("--cafile /tmp/ca-shipped/cert.pem", "--capath /tmp/ca-shipped/certs",
                    "--cafile /etc/ssl/cert.pem", "--capath /etc/ssl/certs")),
]
DRIFT_GATE_REMOVE = 'rm -rf "${CI_PROJECT_DIR}.tmp"'  # T884 (SEC-T751-01): right after the last fetch
# T919 (SEC-T756-02, plan-206): the fetches trust only the runner's CA file, and an empty CA directory in place of
# libcurl's compiled-in /etc/ssl/certs; the guard fails the job closed first when the pin is missing.
CA_FILE_VARIABLE = "CI_SERVER_TLS_CA_FILE"
DRIFT_GATE_CA_PATH = "/tmp/ca-path-empty"
DRIFT_GATE_CA_GUARD = ('test -f "${CI_SERVER_TLS_CA_FILE:-}" && test -s "${CI_SERVER_TLS_CA_FILE:-}" || { echo '
                       '"main-develop-drift-gate needs the runner CA pin (tls-ca-file), see CONTRIBUTING.md" >&2; exit 1; }')
DRIFT_GATE_CA_MKDIR = f"{RUN_ALLOWLISTED} -- mkdir {DRIFT_GATE_CA_PATH}"
GIT_TLS_OPTIONS = f'-c http.sslCAInfo="${{CI_SERVER_TLS_CA_FILE:?}}" -c http.sslCAPath={DRIFT_GATE_CA_PATH}'
# T931 (SEC-T920-04, SEC-T756-02, plan-212): before each pinned fetch, no URL-specific http.<url>.ssl* key may outrank the
# -c keys (scripts/check-git-ca-pin.sh, which also fails closed on a bad CA file); the URL carries no credentials.
GIT_CA_PIN_CHECK = (f'sh scripts/check-git-ca-pin.sh "${{CI_SERVER_TLS_CA_FILE:-}}" {DRIFT_GATE_CA_PATH} '
                    '"${CI_PROJECT_URL:-}.git"')
DRIFT_GATE_CA_CHECK = f"{RUN_ALLOWLISTED} -- {GIT_CA_PIN_CHECK}"
DRIFT_GATE_FETCHES = [f"{KEEP_JOB_TOKEN} git {GIT_TLS_OPTIONS} fetch origin main develop --depth=1",
                      f"{KEEP_JOB_TOKEN} git {GIT_TLS_OPTIONS} fetch --force origin 'refs/tags/*:refs/tags/*'"]
DRIFT_GATE_DRIFT = f"{RUN_ALLOWLISTED} -- python3 -I scripts/check-main-develop-drift.py --main-ref origin/main --develop-ref origin/develop"
DRIFT_GATE_TREE = f'{RUN_ALLOWLISTED} -- python3 -I scripts/check-release-tag-tree.py --tag "${{CI_COMMIT_TAG}}" --main-ref origin/main'
RELEASE_JOB = "release"
# SEC-T928-05 (plan-212, the user 2026-12-06: "Literal gitlab.com (Recommended)"): the two jobs that send a token to the
# GitLab API pin its host as the literal gitlab.com, not "${CI_SERVER_HOST}", so no CI variable chooses that host.
EXPECTED_HOST = "gitlab.com"
RELEASE_COMMAND = ('python3 -I scripts/publish-release.py --tag "${CI_COMMIT_TAG}" --api-v4-url "${CI_API_V4_URL}" '
                   f'--expected-host {EXPECTED_HOST} --project-id "${{CI_PROJECT_ID}}" '
                   '--token-env CI_JOB_TOKEN --token-header JOB-TOKEN --git-ca-file "${CI_SERVER_TLS_CA_FILE}"')
RELEASE_ARTIFACTS = {"paths": ["CHANGELOG.md"], "expire_in": "never"}
WIKI_SYNC_JOB = "wiki-sync"
WIKI_SYNC_COMMAND = ('python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}" '
                     f'--expected-host {EXPECTED_HOST}')
# The job lines that send a token to the GitLab API, by job and script: each must be exactly its pinned line.
TOKEN_JOB_COMMANDS = {RELEASE_JOB: ("scripts/publish-release.py", RELEASE_COMMAND),
                      WIKI_SYNC_JOB: ("scripts/sync-wiki.py", WIKI_SYNC_COMMAND)}
RELEASE_GATE_RULES = [{"if": r"$CI_COMMIT_TAG =~ /^v[0-9]+\.[0-9]+\.[0-9]+(-[A-Za-z0-9.-]+)?$/"}]
# T931 (SEC-T918-03, plan-212): the exact digest, not only its shape. A digest bump changes this line and the jobs
# (docs/wiki/mcp-pin-bump-checklist.md section 3; the release-gate runner's allowed_images too) and is reviewed.
PYTHON_IMAGE = "python:3.12-alpine@sha256:e064671ca452259bab50e8e2c7bd896e39e9a343bb06ca25234adf6fe18d0fc7"
PINNED_IMAGE = re.compile(re.escape(PYTHON_IMAGE))
ANY_PINNED_IMAGE = re.compile(r"[a-z0-9./-]+:[A-Za-z0-9._-]+@sha256:[0-9a-f]{64}")
GATE_KEYS = {"stage", "image", "tags", "before_script", "script", "rules"}
RELEASE_GATE_TAG = "release-gate"  # T810 (SEC-T741-17): the user's dedicated project runner (plan-159)
RELEASE_GATE_TAGS = [RELEASE_GATE_TAG]
# "keys" is the whole allowlist of a job; each "exact" value is compared with the parsed value; `image` is PINNED_IMAGE.
PINNED_JOBS = {
    RELEASE_GATE_JOB: {
        "keys": GATE_KEYS | {"variables", "timeout"},
        "exact": {"stage": "release", "tags": RELEASE_GATE_TAGS, "variables": {"GIT_STRATEGY": "clone"},
                  "timeout": RELEASE_GATE_TIMEOUT,
                  "before_script": [RELEASE_GATE_REMOVE, CA_RELEASE_CHECK, RELEASE_GATE_INSTALL],
                  "script": [RELEASE_GATE_COMMAND],
                  "rules": RELEASE_GATE_RULES},
    },
    DRIFT_GATE_JOB: {
        "keys": GATE_KEYS | {"variables"},
        "exact": {
            "stage": "release", "tags": RELEASE_GATE_TAGS, "variables": {"GIT_DEPTH": "1", "GIT_STRATEGY": "clone"},
            "rules": RELEASE_GATE_RULES,
            "before_script": [*DRIFT_GATE_CA_BEFORE_APK, DRIFT_GATE_APK, *DRIFT_GATE_CA_AFTER_APK],
            "script": [DRIFT_GATE_CA_GUARD, DRIFT_GATE_CA_MKDIR, DRIFT_GATE_CA_CHECK, *DRIFT_GATE_FETCHES, DRIFT_GATE_REMOVE,
                       DRIFT_GATE_DRIFT, DRIFT_GATE_TREE],
        },
    },
    RELEASE_JOB: {
        "keys": GATE_KEYS | {"variables", "needs", "artifacts"},
        "exact": {"stage": "release", "tags": RELEASE_GATE_TAGS, "needs": [RELEASE_GATE_JOB, DRIFT_GATE_JOB],
                  "variables": {"GIT_DEPTH": "0", "GIT_STRATEGY": "clone"},
                  "script": [CA_RELEASE_CHECK, RELEASE_COMMAND], "artifacts": RELEASE_ARTIFACTS, "rules": RELEASE_GATE_RULES},
    },
}
# GitLab still honours the global image, services, cache, before_script and after_script (docs: deprecated keywords).
REFUSED_TOP_LEVEL = ("include", "workflow", "spec", "image", "services", "cache", "before_script", "after_script")
FILE_VARIABLES = {"GIT_DEPTH": "20", "GIT_SUBMODULE_STRATEGY": "none"}
FILE_STAGES = ["lint", "test", "verify", "sync", "wiki-sync", "release"]
DEFAULT_KEYS = {"image", "interruptible", "tags", "hooks"}
# T931 (SEC-T920-03, plan-212): before the runner's clone, an empty CA directory for git (libcurl's compiled-in CA path
# would otherwise be trusted beside the runner's http.<host>.sslCAInfo). Exactly these lines; no job sets its own hooks
# or opts out of default, so every job's clone gets them.
HOOK_T931_LINES = ('GIT_CA_PATH_EMPTY="$(mktemp -d)"', 'git config --global http.sslCAPath "${GIT_CA_PATH_EMPTY:?}"')
# T979 (SEC-T932-03, plan-235; replaces T946's five observation lines, the user's decision of 2026-12-08): after them,
# one silent, fail-closed check. Its four conditions, in this order: git resolves http.sslCAInfo for the token-free
# project URL to exactly the runner's CA file (SEC-T947-02 a: the clone's URL, not CI_SERVER_URL); that file is a
# regular file; it is not empty; neither GIT_SSL_CAINFO nor GIT_SSL_CAPATH is set, even empty (SEC-T947-02 b). The
# lookup's output is captured and only compared, and its errors go to /dev/null, so the line prints no path, URL or
# value. `|| exit 1` makes every condition stop the script: under `set -e` a failed test that is not the last command
# of an AND list does not.
HOOK_CA_CONDITIONS = (
    'test "$(git config --get-urlmatch http.sslCAInfo "${CI_PROJECT_URL:?}.git" 2>/dev/null)" = "${CI_SERVER_TLS_CA_FILE:?}"',
    'test -f "${CI_SERVER_TLS_CA_FILE}"',
    'test -s "${CI_SERVER_TLS_CA_FILE}"',
    'test -z "${GIT_SSL_CAINFO+x}${GIT_SSL_CAPATH+x}"')
HOOK_FAIL = " || exit 1"
HOOK_CA_CHECK = " && ".join(HOOK_CA_CONDITIONS) + HOOK_FAIL
DEFAULT_HOOKS = {"pre_get_sources_script": [*HOOK_T931_LINES, HOOK_CA_CHECK]}
# The second layer, kept from T931/T946: what no hook line may hold at all.
HOOK_REFUSED = re.compile(r"TOKEN|GIT_TRACE|GIT_CURL_VERBOSE|GIT_SSL_\w*=|\bexport\b|\bcat\b|\btee\b|\bprintf\b|\benv\b"
                          r"|\becho\b|\bset\b|\b(?:ba)?sh\b|>>?\s*[^/&\s]"
                          r"|>\s*/(?!dev/null\b)", re.IGNORECASE)


def hook_guard_problems(lines: list) -> list[str]:
    """T979 (SEC-T947-01): an allowlist of line shapes, not a denylist. Every hook line is one of HOOK_T931_LINES, or the
    check: exactly the four HOOK_CA_CONDITIONS, each once, in any order, joined by ` && ` and ending in ` || exit 1`.
    Any other line fails, whatever it runs (printenv, head, base64, git config --list, a pipe, a second command), and
    HOOK_REFUSED is checked on every line as well. What this enforces, and no more: it does not read DEFAULT_HOOKS, so
    an edit of DEFAULT_HOOKS and the file that adds or changes a hook line to anything outside these shapes still fails
    here; an edit that also changes HOOK_T931_LINES, HOOK_CA_CONDITIONS or this function is stopped only by review of
    this file. Order and completeness of the hook are the exact pin's job (file_level_problems)."""
    problems = []
    for line in lines:
        if not isinstance(line, str):
            problems.append(f"hook line {line!r} is not a string")
            continue
        if HOOK_REFUSED.search(line):
            problems.append(f"hook line {line!r} holds a token name, tracing, a GIT_SSL_* assignment, an output command "
                            "or an output path")
        if line in HOOK_T931_LINES:
            continue
        body = line[:-len(HOOK_FAIL)] if line.endswith(HOOK_FAIL) else None
        if body is None or sorted(body.split(" && ")) != sorted(HOOK_CA_CONDITIONS):
            problems.append(f"hook line {line!r} is neither a T931 line nor the silent CA check with exactly its four "
                            "conditions and `|| exit 1` (SEC-T932-03, SEC-T947-01)")
    return problems
# T931 (SEC-T756-02 rest, plan-212): the fetches outside the tag jobs, each job's lines in this order and contiguous.
BRANCH_FETCH_JOBS = {
    "unit-tests": ("before_script", [f"mkdir {DRIFT_GATE_CA_PATH}", GIT_CA_PIN_CHECK,
                                     f"git {GIT_TLS_OPTIONS} fetch --depth=1 origin tag v8.0.0",
                                     f"git {GIT_TLS_OPTIONS} fetch --depth=1 origin tag v10.0.0",
                                     f"git {GIT_TLS_OPTIONS} fetch --depth=1 origin tag v13.0.0",
                                     f"git {GIT_TLS_OPTIONS} fetch --depth=1 origin tag v14.0.0"]),
    "main-develop-drift-check": ("script", [f"mkdir {DRIFT_GATE_CA_PATH}", GIT_CA_PIN_CHECK,
                                            f"git {GIT_TLS_OPTIONS} fetch origin main develop --depth=1",
                                            f"git {GIT_TLS_OPTIONS} fetch --force origin 'refs/tags/*:refs/tags/*'"]),
}
DEFAULT_TAGS = ["docker"]  # the runner of every job without its own `tags`; the three tag jobs set RELEASE_GATE_TAGS
FILE_LEVEL_KEYS = {"default", "variables", "stages", *REFUSED_TOP_LEVEL}
NOT_TAG_CONDITIONS = {  # none of these is true in a tag pipeline, where CI_COMMIT_BRANCH is not set
    '$CI_PIPELINE_SOURCE == "merge_request_event"',
    "$CI_COMMIT_BRANCH",
    '$CI_COMMIT_BRANCH == "develop"',
    '$CI_PIPELINE_SOURCE == "push" && $CI_COMMIT_BRANCH == "develop"',
}
RELEASE_LOCK_PACKAGES = {"markdown-it-py", "mdurl"}
FORBIDDEN_PIP_FLAGS = ("-i", "--index-url", "--extra-index-url", "-f", "--find-links", "--trusted-host",
                       "-e", "--editable", "--no-deps", "--pre", "--no-index", "--break-system-packages")


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def version_tuple(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", version.split("+")[0])[:4])


# ---- 1. the CI file ------------------------------------------------------------------------------------

def ci_command_lines(ci_text: str) -> list[str]:
    """Every command line of every script, before_script and after_script block (and `default`)."""
    document = yaml.safe_load(ci_text)
    lines: list[str] = []

    def walk(node: object) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ("script", "before_script", "after_script") and isinstance(value, list):
                    for item in value:
                        lines.extend(str(item).splitlines())
                else:
                    walk(value)

    walk(document)
    return [ln.strip() for ln in lines if ln.strip()]


def pip_install_problems(ci_text: str, root=ROOT) -> list[str]:
    """Problems with every pip/uv install invocation in the pipeline; an empty list means all are locked."""
    problems, seen = [], 0
    for line in ci_command_lines(ci_text):
        if not re.search(r"\b(pip3?|uv|pipx)\b\s+(?:\S+\s+)*?(install|sync|add)\b|-m\s+pip\b|\bpip3?\s+download\b", line):
            continue
        if re.match(r"^(#|echo\b)", line):
            continue
        seen += 1
        try:
            tokens = shlex.split(line)
        except ValueError:
            problems.append(f"unparseable pip line: {line!r}")
            continue
        problems.extend(pip_tokens_problems(tokens, line, root))
    if not seen:
        problems.append("no pip install found: the parser would pass a pipeline with none")
    return problems


def pip_tokens_problems(tokens: list[str], line: str, root) -> list[str]:
    if "install" not in tokens or tokens[:1] in (["uv"], ["pipx"]):
        return [f"not a plain `pip install` (uv, pipx and other forms are refused): {line!r}"]
    args = tokens[tokens.index("install") + 1:]
    out = []
    if "--require-hashes" not in args:
        out.append(f"missing --require-hashes: {line!r}")
    if "--only-binary=:all:" not in args:  # SEC-T676-08: an sdist would run its build backend inside the job
        out.append(f"missing --only-binary=:all: (no source builds): {line!r}")
    out.extend(f"forbidden pip flag {a!r}: {line!r}" for a in args if a.split("=")[0] in FORBIDDEN_PIP_FLAGS)
    files = [args[i + 1] for i, a in enumerate(args[:-1]) if a == "-r"]
    if len(files) != 1:
        out.append(f"exactly one `-r ci/requirements-*.txt` is required: {line!r}")
    positional = [a for i, a in enumerate(args) if not a.startswith("-") and (i == 0 or args[i - 1] != "-r")]
    if positional:
        out.append(f"package or path argument outside the lock: {positional!r} in {line!r}")
    for file in files:
        if not re.fullmatch(r"ci/requirements-[a-z]+\.txt", file) or not (root / file).is_file():
            out.append(f"{file!r} is not an existing ci/requirements-*.txt: {line!r}")
    return out


# ---- 2. the lock files ---------------------------------------------------------------------------------

def parse_lock(text: str) -> tuple[dict[str, list[str]], list[str]]:
    """({normalized name: [versions]}, problems). Every entry needs `==` and at least one sha256 hash."""
    entries: dict[str, list[str]] = {}
    problems: list[str] = []
    current: str | None = None
    hashes = 0
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if HASH.match(line):
            hashes += 1
            continue
        match = ENTRY.match(line)
        if current is not None and hashes == 0:
            problems.append(f"line {number}: {current} has no sha256 hash")
        if not match:
            problems.append(f"line {number}: not an exact `name==version` entry: {line.strip()!r}")
            current, hashes = None, 0
            continue
        current, hashes = match["name"], 0
        entries.setdefault(norm(match["name"]), []).append(match["version"])
    if current is not None and hashes == 0:
        problems.append(f"{current} has no sha256 hash")
    if not entries:
        problems.append("lock has no entries")
    return entries, problems


def input_requirements(text: str) -> dict[str, tuple[str | None, str | None]]:
    found = {}
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        match = INPUT_REQ.match(line)
        if not match:
            raise AssertionError(f"input line not understood by the test (extend it): {line!r}")
        found[norm(match["name"])] = (match["op"], match["version"])
    return found


def lock_problems(lock_text: str, input_text: str) -> list[str]:
    entries, problems = parse_lock(lock_text)
    for name, (op, wanted) in input_requirements(input_text).items():
        versions = entries.get(name)
        if not versions:
            problems.append(f"{name} is required by the input file but absent from the lock")
        elif op == "==" and wanted not in versions:
            problems.append(f"{name}=={wanted} required, locked {versions}")
        elif op == ">=" and any(version_tuple(v) < version_tuple(wanted) for v in versions):
            problems.append(f"{name}>={wanted} required, locked {versions}")
    return problems


# ---- 5. the release gate's parser ---------------------------------------------------------------------

def mapping_keys(ci_text: str) -> list[yaml.Node]:
    """The key node of every mapping in the file. `seen` ends a recursive alias: without it this never returns."""
    keys: list[yaml.Node] = []
    seen: set[int] = set()
    stack = [yaml.compose(ci_text, Loader=yaml.SafeLoader)]
    while stack:
        node = stack.pop()
        if node is None or id(node) in seen:
            continue
        seen.add(id(node))
        if isinstance(node, yaml.SequenceNode):
            stack.extend(node.value)
        elif isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                keys.append(key)
                stack.extend((key, value))
    return keys


def is_merge_key(key: yaml.Node) -> bool:
    return key.tag == "tag:yaml.org,2002:merge" or (isinstance(key, yaml.ScalarNode) and key.value == "<<")


def merge_key_lines(ci_text: str) -> list[int]:
    """SEC-T741-01: the line of every merge key, from the node tree: plain, quoted or `!!merge`, in any mapping.
    `!!binary PDw=` is one too, and spelling_problems refuses it.

    PyYAML and GitLab disagree here: on an explicit key PyYAML keeps the explicit value, while GitLab's lint lets a `<<`
    written after it override it, also inside a rule, and it merges a quoted "<<" that PyYAML keeps as a plain key. So a
    check of parsed values cannot see this route. A `<<` inside a block scalar is text, not a key.
    """
    return sorted(key.start_mark.line + 1 for key in mapping_keys(ci_text) if is_merge_key(key))


def spelling_problems(ci_text: str) -> list[str]:
    """SEC-T741-09: keys PyYAML keeps apart and GitLab folds into one, so that a check of parsed values reads another
    key than the one that runs. GitLab's lint runs `exit 0` as the gate for an added `:release-docs-gate:`, and it reads
    `!!null release-docs-gate`, `!!binary PDw=` (`<<`) and `!!binary aW5jbHVkZQ==` (`include`) by their text.
    """
    problems = []
    for event in yaml.parse(ci_text, Loader=yaml.SafeLoader):
        line = event.start_mark.line + 1
        if getattr(event, "tag", None) is not None:
            problems.append(f"line {line}: the explicit tag {event.tag} is refused (SEC-T741-09)")
        if isinstance(event, yaml.ScalarEvent) and event.implicit[0] and event.value.startswith(":"):
            problems.append(f"line {line}: a plain scalar starting with a colon is a symbol to GitLab (SEC-T741-09)")
    problems += [f"line {key.start_mark.line + 1}: a key must be a string, not {key.tag} (SEC-T741-09)"
                 for key in mapping_keys(ci_text)
                 if key.tag != "tag:yaml.org,2002:str" and not is_merge_key(key)]
    return problems


def job_variable_names(job: dict) -> list[str]:
    """The names a job sets for itself, in `variables` and in `parallel:matrix`."""
    variables = job.get("variables")
    names = list(variables) if isinstance(variables, dict) else []
    parallel = job.get("parallel")
    matrix = parallel.get("matrix") if isinstance(parallel, dict) else None
    for row in matrix if isinstance(matrix, list) else []:
        names += list(row) if isinstance(row, dict) else []
    return [str(name) for name in names]


def predefined_variable_problems(ci: dict) -> list[str]:
    """SEC-T741-10: a job that sets `CI_COMMIT_BRANCH` itself makes `if: $CI_COMMIT_BRANCH` true in a tag pipeline,
    which GitLab's dry run on a tag confirms, so the conditions in NOT_TAG_CONDITIONS would no longer exclude it."""
    return [f"{name}: the variable {variable} is refused, a job may not set a CI_ variable (SEC-T741-10)"
            for name, job in ci.items() if isinstance(job, dict)
            for variable in job_variable_names(job) if variable.startswith("CI_")]


def pinned_job_problems(name: str, job: object) -> list[str]:
    """SEC-T739-05, SEC-T741-02, SEC-T741-04: an allowlist, so a key added later is refused too. Parsed values only, so
    a comment counts for nothing, and merge_key_lines covers what PyYAML does not parse as GitLab does.

    An allowed failure or a manual gate would let `release` go on, because its `needs` does not stop a release after
    an allowed failure. `before_script` runs before `script` in the same shell, so an `exit 0` there skips the gate.
    """
    if not isinstance(job, dict):
        return [f"{name} is not a job"]
    pin = PINNED_JOBS[name]
    problems = []
    if set(job) != pin["keys"]:
        problems.append(f"{name} must have exactly the keys {sorted(pin['keys'])}, not {sorted(map(str, job))}")
    for field, wanted in pin["exact"].items():
        if job.get(field) != wanted:
            problems.append(f"{name} does not run the gate as pinned: {field} must be {wanted!r}"
                            if field == "script" else f"{name} must have exactly this {field}: {wanted!r}")
    image = job.get("image")
    if not (isinstance(image, str) and PINNED_IMAGE.fullmatch(image)):
        problems.append(f"{name} must have an image string matching {PINNED_IMAGE.pattern}, not {image!r}")
    return problems


def release_gate_job_problems(ci_text: str) -> list[str]:
    return pinned_job_problems(RELEASE_GATE_JOB, yaml.safe_load(ci_text).get(RELEASE_GATE_JOB))


def file_level_problems(ci: dict) -> list[str]:
    """SEC-T741-03: what reaches every job from outside it. `spec` also has a header form: see ci_pin_problems."""
    problems = [f"the top-level key {key} is refused: it reaches the pinned jobs from outside"
                for key in REFUSED_TOP_LEVEL if key in ci]
    if ci.get("variables") != FILE_VARIABLES:
        problems.append(f"the top-level variables must be exactly {FILE_VARIABLES!r}")
    if ci.get("stages") != FILE_STAGES:
        problems.append(f"the stages must be exactly {FILE_STAGES!r}")
    default = ci.get("default")
    if not isinstance(default, dict) or set(default) != DEFAULT_KEYS:
        problems.append(f"default must hold exactly {sorted(DEFAULT_KEYS)}")
        return problems
    if default["tags"] != DEFAULT_TAGS:
        problems.append(f"default.tags must be exactly {DEFAULT_TAGS!r}")
    if default["interruptible"] is not True:  # `is`: 1 == True in Python, and 1 is not what GitLab accepts here
        problems.append("default.interruptible must be exactly true")
    if default["hooks"] != DEFAULT_HOOKS:
        problems.append(f"default.hooks must be exactly {DEFAULT_HOOKS!r} (SEC-T920-03)")
    hooks = default["hooks"] if isinstance(default["hooks"], dict) else {}
    for name, lines in hooks.items():
        problems += hook_guard_problems(lines if isinstance(lines, list) else [lines])
    return problems


def is_network_git_line(line: str) -> bool:
    """T933 (SEC-T932-02): a line that names git and a network subcommand (NETWORK_GIT_SUBCOMMANDS, defined below) as
    words, also behind `sh -c`, a variable or an `env` prefix: it reads the raw text, not an argv. A hyphen, dot or word
    character on either side keeps `scripts/check-git-ca-pin.sh` out of the match, so the one-line check script is not
    a fetch. T979 (SEC-T934-02): the dashed form (`git-fetch`, `/usr/libexec/git-core/git-fetch-pack`) is matched too.
    This is a tripwire over a closed set, not a proof that a line makes no network call: see NETWORK_GIT_SUBCOMMANDS for
    what it does not match."""
    word = r"(?<![\w.-]){}(?![\w.-])"
    subcommands = "(?:" + "|".join(map(re.escape, sorted(NETWORK_GIT_SUBCOMMANDS))) + ")"
    return bool(re.search(word.format("git"), line) and re.search(word.format(subcommands), line)
                or re.search(word.format("git-" + subcommands), line))


def hook_and_fetch_problems(ci: dict) -> list[str]:
    """T931: no job sets hooks or inherit (each job's clone gets DEFAULT_HOOKS), and outside the tag jobs every line that
    runs git fetch is one of BRANCH_FETCH_JOBS's pinned lines, after the empty directory and the check, in order."""
    problems = []
    for name, job in ci.items():
        if isinstance(job, dict) and ("hooks" in job or "inherit" in job) and name != "default":
            problems.append(f"{name}: a job's own hooks or inherit is refused; the default hooks must reach its clone")
    for name, (field, pinned) in BRANCH_FETCH_JOBS.items():
        job = ci.get(name)
        lines = [str(x) for key in APK_FIELDS for x in (job.get(key) or [])] if isinstance(job, dict) else []
        fetches = [x for x in lines if is_network_git_line(x)]  # T933 (SEC-T932-02): pull, ls-remote, clone, ... too
        steps = (job or {}).get(field) or [] if isinstance(job, dict) else []
        start = steps.index(pinned[0]) if pinned[0] in steps else -1
        if fetches != pinned[2:] or start < 0 or steps[start:start + len(pinned)] != pinned:
            problems.append(f"{name}: the fetches must be exactly the pinned lines, after the empty CA directory and "
                            "scripts/check-git-ca-pin.sh (SEC-T756-02, SEC-T920-04)")
    return problems


def tag_runnable_job_problems(ci: dict) -> list[str]:
    """SEC-T741-03, -11, -15: outside the pinned jobs, no job may be able to run in a tag pipeline, whatever it does.

    The gates declare no `needs`, so they receive the artifacts of every earlier job there, and the ways to make those
    are not a closed list: `pages` makes them without an `artifacts` key. So this asks where a job can run, not what it
    makes. Each rule needs an `if` from NOT_TAG_CONDITIONS, and a job with no `rules` is refused, as one with `only` or
    one inheriting them through `extends` has none of its own. A hidden job does not run: a job that extends it needs
    its own rules here, and predefined_variable_problems walks its variables.
    """
    problems = []
    for name, job in ci.items():
        if name in PINNED_JOBS or name in FILE_LEVEL_KEYS or str(name).startswith(".") or not isinstance(job, dict):
            continue
        rules = job.get("rules")
        if not (isinstance(rules, list) and rules
                and all(isinstance(rule, dict) and rule.get("if") in NOT_TAG_CONDITIONS for rule in rules)):
            problems.append(f"{name} could run in a tag pipeline: "
                            "each of its rules needs an if from NOT_TAG_CONDITIONS")
    return problems


def strings_in(node: object) -> list[str]:
    """Every string in a parsed value, mapping keys included."""
    if isinstance(node, dict):
        return [s for key, value in node.items() for s in strings_in(key) + strings_in(value)]
    if isinstance(node, list):
        return [s for item in node for s in strings_in(item)]
    return [node] if isinstance(node, str) else []


def runner_tag_problems(ci: dict) -> list[str]:
    """T810 (SEC-T741-17): only the three tag jobs reach the dedicated runner. A job-level `tags` replaces
    `default.tags`, and GitLab expands variables in `tags`, so outside the tag jobs the name may not occur at all, no
    other job's `tags` may hold a `$`, and nothing may `extends` a tag job (it would inherit the tag). Hidden jobs, the
    file-level keys and `default` are walked too. A comment counts for nothing: these are parsed values."""
    problems = []
    for name, node in ci.items():
        if name in PINNED_JOBS:
            continue
        if any(RELEASE_GATE_TAG in s for s in strings_in(name) + strings_in(node)):
            problems.append(f"{name} names {RELEASE_GATE_TAG}: only the three tag jobs may (SEC-T741-17)")
        if not isinstance(node, dict) or name in FILE_LEVEL_KEYS:
            continue
        if any("$" in s for s in strings_in(node.get("tags"))):
            problems.append(f"{name}: a variable in tags is refused, it could expand to {RELEASE_GATE_TAG} (SEC-T741-17)")
        extends = node.get("extends")
        if set(strings_in(extends)) & set(PINNED_JOBS):
            problems.append(f"{name} extends a tag job and would inherit its runner tag (SEC-T741-17)")
    return problems


def untagged_route_problems(ci: dict) -> list[str]:
    """T884 (SEC-T811-03): routes around the runner pin that runner_tag_problems does not see. `trigger` starts a child
    pipeline from a file no pin reads; `inherit` can drop `default.tags`; an empty or non-literal `tags` makes an untagged
    job. Every job is walked, hidden ones and the tag jobs included; the tag jobs' own `tags` is pinned exactly."""
    problems = []
    for name, node in ci.items():
        if name in FILE_LEVEL_KEYS or not isinstance(node, dict):
            continue
        problems += [f"{name}: the key {key} is refused, it routes around the runner pin (SEC-T811-03)"
                     for key in ("trigger", "inherit") if key in node]
        if name in PINNED_JOBS or "tags" not in node:
            continue
        tags = node["tags"]
        if not (isinstance(tags, list) and tags and all(isinstance(tag, str) and tag and "$" not in tag for tag in tags)):
            problems.append(f"{name}: tags must be a non-empty list of literal strings, not {tags!r} (SEC-T811-03)")
    return problems


def ci_images(ci_text: str) -> list[tuple[str, object]]:
    """SEC-T741-04: (where, parsed value) of the `image` of `default`, of every job, and of the file level."""
    ci = yaml.safe_load(ci_text)
    found = [("the file level", ci["image"])] if "image" in ci else []
    return found + [(name, body["image"]) for name, body in ci.items() if isinstance(body, dict) and "image" in body]


def image_pin_problems(ci_text: str) -> list[str]:
    """A text search skips `image: x # comment` and the mapping forms, so this walks the parsed values. No mapping."""
    return [f"{where}: image must be a string with a sha256 digest, not {image!r}"
            for where, image in ci_images(ci_text)
            if not (isinstance(image, str) and ANY_PINNED_IMAGE.fullmatch(image))]


def ci_pin_problems(ci_text: str) -> list[str]:
    """Every pin of contract 6 on the CI file. A file that does not load as one plain document is refused: a `spec`
    header before `---` and a `!reference` tag end here, because PyYAML cannot read them as GitLab does."""
    try:
        lines = merge_key_lines(ci_text)
        spelling = spelling_problems(ci_text)
        ci = load_ci(ci_text)  # T931 (SEC-T918-04): a duplicate key is refused
    except yaml.YAMLError as failure:
        return [f"the CI file does not load as one plain document: {getattr(failure, 'problem', failure)}"]
    if not isinstance(ci, dict):
        return ["the CI file does not load as one plain document: it is not a mapping"]
    problems = [f"line {line}: a merge key is refused, PyYAML and GitLab read it differently (SEC-T741-01)"
                for line in lines]
    problems += spelling
    problems += predefined_variable_problems(ci)
    problems += file_level_problems(ci)
    problems += tag_runnable_job_problems(ci)
    problems += runner_tag_problems(ci)
    problems += untagged_route_problems(ci)
    problems += image_pin_problems(ci_text)
    for name in PINNED_JOBS:
        problems += pinned_job_problems(name, ci.get(name))
    problems += ca_python_job_problems(ci.get(CA_PYTHON_JOB))  # T917 (SEC-T915-01..03)
    problems += token_job_problems(ci)  # SEC-T928-05
    problems += hook_and_fetch_problems(ci)  # T931
    problems += python_image_problems(ci)  # T931 (SEC-T918-03)
    problems += script_hash_problems(ci)  # T931 (SEC-T918-01, -02)
    return problems


# T931 (SEC-T918-01, plan-212): the content of every script the pinned jobs name (SCRIPT_HASH_JOBS), by sha256. A job
# line pin says nothing about what the script does; this does. Changing one of these scripts fails the test until the
# hash here is updated, and that update is a change to review (Security Engineer), not a formality.
SCRIPT_HASH_JOBS = ("release-docs-gate", "main-develop-drift-gate", "release", "ca-chain-check-python", "wiki-sync",
                    "unit-tests", "main-develop-drift-check", "ca-chain-check-node")  # T933: + ca-chain-check-node (SEC-T932-02)
SCRIPT_SHA256 = {
    "scripts/check-ca-chains.sh": "8c4bc203e14266eb4f182493f4e5c22f80c9e30f8303f03ac341d2acfc210f15",
    "scripts/check-git-ca-pin.sh": "16b9ab4355550004cb5a003b66a6dc2416ef4dc840e684f692507724c38b68aa",
    "scripts/check-main-develop-drift.py": "631be275ced543029d4b25649e79b61a24338313937a2c07002327373f82a2db",
    "scripts/check-release-tag-tree.py": "aa49f8310cd86534227bfaa2edc6d2277d7e90df086d7deb10980573d5fdd6b0",
    "scripts/publish-release.py": "a83fddfe57cb48f555cc685d101ddcd3268982040a74fa4335b6ab1012978c14",
    "scripts/run-allowlisted.py": "df07217f9d147151a72ae6cbe9005dc8aba92aaddebb65db91a8bfdcf65022f3",
    "scripts/sync-wiki.py": "a4ffa864476e4612f4b711ce35ad9ce01fe111f7982f75165fc441bdc7def1c9",
    "tests/run.py": "e1f4c4fe507cd10e9176923165915704bb0fe6a6cfe647577681b6544f8f62ae",  # T933: the unit-tests job's runner, found by the any-directory match
    "scripts/verify-release-docs.py": "a29d2d1dc58f16d1ca6976320f4ad8c2f53fc3c3b0308ddf33c102805adf89c9",
}
# T933 (SEC-T932-02): any repository-relative *.py or *.sh path, in any directory (tests/run.py too), not only scripts/. A
# `$DIR/x.sh` or an absolute path is read as relative too, so it fails closed against SCRIPT_SHA256 instead of escaping.
SCRIPT_IN_LINE = re.compile(r"(?<![\w.-])(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.(?:py|sh)(?![\w.-])")
# T931 (SEC-T918-02): `sha256sum -c SHA256SUMS` in the CA jobs checks the fixtures against a file in the same directory,
# which the same edit could change. Its own hash, pinned here outside that directory, closes the loop.
CA_FIXTURE_SUMS = "tests/fixtures/ca-chains/SHA256SUMS"
CA_FIXTURE_SUMS_SHA256 = "c5b7312393ddbc40c357e84dea854c725f13524cd801f13b9f938667627d2cdf"


def called_scripts(ci: dict) -> set[str]:
    """Every repository-relative *.py or *.sh path named in a line of the SCRIPT_HASH_JOBS (T933: any directory)."""
    found = set()
    for name in SCRIPT_HASH_JOBS:
        job = ci.get(name) if isinstance(ci.get(name), dict) else {}
        for field in ("before_script", "script", "after_script"):
            for line in job.get(field) or []:
                found |= {path.removeprefix("./") for path in SCRIPT_IN_LINE.findall(str(line))}
    return found


def script_hash_problems(ci: dict, root: Path = ROOT) -> list[str]:
    """SEC-T918-01, -02: the called scripts are exactly SCRIPT_SHA256's, each with its pinned content; and SHA256SUMS."""
    problems = []
    called = called_scripts(ci)
    if called != set(SCRIPT_SHA256):
        problems.append(f"the scripts the pinned jobs call {sorted(called)} differ from SCRIPT_SHA256's {sorted(SCRIPT_SHA256)}: "
                        "add or remove the entry in tests/functional/test_ci_hash_pins.py and have it reviewed (SEC-T918-01)")
    pinned = {**SCRIPT_SHA256, CA_FIXTURE_SUMS: CA_FIXTURE_SUMS_SHA256}
    for path, want in sorted(pinned.items()):
        file = root / path
        got = hashlib.sha256(file.read_bytes()).hexdigest() if file.is_file() else "missing"
        if got != want:
            problems.append(f"{path} changed (sha256 {got}, pinned {want}): if the change is intended, update its hash in "
                            "tests/functional/test_ci_hash_pins.py (SCRIPT_SHA256 or CA_FIXTURE_SUMS_SHA256) and have the "
                            "change reviewed by the Security Engineer (SEC-T918-01, SEC-T918-02)")
    return problems


def python_image_problems(ci: dict) -> list[str]:
    """SEC-T918-03, T933 (SEC-T932-02): every python image in the file, written as a string or as `{name: ...}`, is exactly
    PYTHON_IMAGE, after docker.io/library/ or docker.io/ is stripped. "A python image" is any whose repository part ends in
    `python` (python, library/python, registry.example/mirror/python), so a registry prefix does not escape the pin."""
    problems = []
    for name, job in ci.items():
        if not isinstance(job, dict):
            continue
        image = job.get("image")
        text = image.get("name") if isinstance(image, dict) else image
        if not isinstance(text, str):
            continue
        repository = text.split("@", 1)[0]
        if ":" in repository.rsplit("/", 1)[-1]:
            repository = repository.rsplit(":", 1)[0]
        if repository.rsplit("/", 1)[-1] != "python":
            continue
        normal = text.removeprefix("docker.io/library/").removeprefix("docker.io/")
        if normal != PYTHON_IMAGE:
            problems.append(f"{name}: image {text!r} is not exactly {PYTHON_IMAGE!r} (SEC-T918-03)")
    return problems


class UniqueKeyLoader(yaml.SafeLoader):
    """T931 (SEC-T918-04): a SafeLoader that refuses a mapping holding the same key twice. PyYAML keeps the last value
    silently, so a second `script:` or `rules:` after the pinned one would be judged on what PyYAML kept. GitLab's own
    reading of a duplicate is not relied on here: the file must not hold one. Merge keys are refused before loading."""

    def construct_mapping(self, node, deep=False):
        if isinstance(node, yaml.MappingNode):
            seen = []
            for key_node, _ in node.value:
                if key_node.tag == "tag:yaml.org,2002:merge":
                    continue
                key = self.construct_object(key_node, deep=True)
                if key in seen:
                    raise yaml.constructor.ConstructorError(None, None, f"found a duplicate key {key!r} (SEC-T918-04)",
                                                            key_node.start_mark)
                seen.append(key)
        return super().construct_mapping(node, deep=deep)


def load_ci(ci_text: str):
    return yaml.load(ci_text, Loader=UniqueKeyLoader)  # noqa: S506 -- a SafeLoader subclass


def token_job_problems(ci: dict) -> list[str]:
    """SEC-T928-05: in release and wiki-sync, every line that runs the token-sending script is exactly its pinned line
    (host gitlab.com), there is exactly one, and no line of the job names CI_SERVER_HOST. TD-T929-01 (b): wiki-sync
    has no allow_failure, on the job or on any of its rules, so a failed sync turns the develop pipeline red."""
    problems = []
    for name, (script, command) in TOKEN_JOB_COMMANDS.items():
        job = ci.get(name)
        if not isinstance(job, dict):
            problems.append(f"{name}: the job is missing")
            continue
        lines = [x for key in ("before_script", "script") for x in (job.get(key) or [])]
        runs = [x for x in lines if script in str(x)]
        if runs != [command]:
            problems.append(f"{name}: {script} must run exactly once, as the pinned line with --expected-host "
                            f"{EXPECTED_HOST} (SEC-T928-05)")
        if any("CI_SERVER_HOST" in str(x) for x in lines):
            problems.append(f"{name}: no line may name CI_SERVER_HOST; the host pin is the literal {EXPECTED_HOST}")
    wiki = ci.get(WIKI_SYNC_JOB)
    rules = wiki.get("rules") if isinstance(wiki, dict) else None
    if isinstance(wiki, dict) and ("allow_failure" in wiki or any(
            isinstance(rule, dict) and "allow_failure" in rule for rule in (rules if isinstance(rules, list) else []))):
        problems.append(f"{WIKI_SYNC_JOB}: allow_failure is refused (TD-T929-01): a failed sync must turn the pipeline red")
    return problems


def lock_hashes(text: str) -> dict[tuple[str, str], set[str]]:
    """{(normalized name, version): the sha256 hashes of that entry}."""
    found: dict[tuple[str, str], set[str]] = {}
    current: tuple[str, str] | None = None
    for line in text.splitlines():
        entry = ENTRY.match(line)
        if entry:
            current = (norm(entry["name"]), entry["version"])
            found[current] = set()
        elif current is not None and HASH.match(line):
            found[current].add(line.split("sha256:")[1].split()[0])
    return found


def release_lock_problems(release_text: str, ci_text: str) -> list[str]:
    """The release lock adds no package, version or wheel that the CI lock does not already hold."""
    release, ci = lock_hashes(release_text), lock_hashes(ci_text)
    names = {name for name, _ in release}
    problems = [f"unexpected package set in the release lock: {sorted(names)}"] if names != RELEASE_LOCK_PACKAGES else []
    for key, hashes in release.items():
        if key not in ci:
            problems.append(f"{key[0]}=={key[1]} is not the version of ci/requirements-ci.txt")
        elif hashes != ci[key]:
            problems.append(f"{key[0]}=={key[1]} has other hashes than ci/requirements-ci.txt")
    return problems


# ---- 4. images -----------------------------------------------------------------------------------------

def eol_image_problems(ci_text: str) -> list[str]:
    """The end-of-life check on a pipeline's parsed images. Text that is not a pipeline goes to eol_problems_of: parsed
    as YAML, repeated `image:` lines would collapse to the last one, and the others would go unchecked."""
    return eol_problems_of(ci_images(ci_text))


def eol_problems_of(images: list[tuple[str, object]]) -> list[str]:
    """Images that are end of life on 2026-12-12: Node <= 20 or odd majors, Alpine <= 3.21, Python <= 3.10 (3.10 ended in
    October 2026; T976 review)."""
    problems = []
    for where, image in images:
        if not isinstance(image, str):
            problems.append(f"{where}: image is not a string: {image!r}")
            continue
        name, _, rest = image.partition(":")
        tag = rest.split("@")[0]
        if "@sha256:" not in image:
            problems.append(f"{image}: no digest")
        if name == "node":
            major = int(re.match(r"\d+", tag).group(0))
            if major <= 20 or major % 2:
                problems.append(f"{image}: Node {major} is end of life or not an LTS line")
        elif name == "alpine" and version_tuple(tag)[:2] <= (3, 21):
            problems.append(f"{image}: Alpine {tag} is end of life")
        elif name == "python" and version_tuple(tag)[:2] <= (3, 10):
            problems.append(f"{image}: Python {tag} is end of life")
    return problems


class TestCiPipInstallsAreHashLocked(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ci = CI_YML.read_text(encoding="utf-8")

    def test_every_pip_install_is_hash_locked(self):
        self.assertEqual(pip_install_problems(self.ci), [])

    def test_the_install_lines_use_their_own_locks(self):
        self.assertIn("-r ci/requirements-ci.txt", self.ci)
        self.assertIn("-r ci/requirements-gate.txt", self.ci)
        self.assertIn("-r ci/requirements-release.txt", self.ci)
        self.assertNotIn("pip install --no-cache-dir pyyaml", self.ci)

    def test_mutation_a_floating_package_is_detected(self):
        bad = self.ci.replace("--require-hashes --only-binary=:all: -r ci/requirements-gate.txt", "--only-binary=:all: pyyaml jsonschema")
        self.assertTrue(any("require-hashes" in p for p in pip_install_problems(bad)))

    def test_mutation_dropping_require_hashes_is_detected(self):
        bad = self.ci.replace("--require-hashes --only-binary=:all: -r ci/requirements-ci.txt", "--only-binary=:all: -r ci/requirements-ci.txt")
        self.assertTrue(any("missing --require-hashes" in p for p in pip_install_problems(bad)))

    def test_mutation_dropping_only_binary_is_detected(self):
        bad = self.ci.replace(" --only-binary=:all:", "", 1)
        self.assertNotEqual(bad, self.ci)
        self.assertTrue(any("--only-binary" in p for p in pip_install_problems(bad)))
        self.assertEqual(self.ci.count("--only-binary=:all:"), 3)  # all three install lines carry it

    def test_mutation_an_extra_package_beside_the_lock_is_detected(self):
        bad = self.ci.replace("-r ci/requirements-ci.txt", "-r ci/requirements-ci.txt requests")
        self.assertTrue(any("outside the lock" in p for p in pip_install_problems(bad)))

    def test_mutation_an_extra_index_and_a_missing_lock_file_are_detected(self):
        bad = self.ci.replace("--require-hashes --only-binary=:all: -r ci/requirements-ci.txt",
                              "--require-hashes --only-binary=:all: --extra-index-url https://x.example -r ci/requirements-ci.txt")
        self.assertTrue(any("forbidden pip flag" in p for p in pip_install_problems(bad)))
        bad = self.ci.replace("ci/requirements-gate.txt", "ci/requirements-nope.txt")
        self.assertTrue(any("not an existing" in p for p in pip_install_problems(bad)))

    def test_mutation_an_added_unlocked_install_line_is_detected(self):
        bad = self.ci.replace("  script:\n    - python3 tests/run.py", "  script:\n    - pip install requests\n    - python3 tests/run.py")
        self.assertNotEqual(bad, self.ci)
        self.assertTrue(pip_install_problems(bad))

    def test_uv_and_pipx_installs_are_refused(self):
        for line in ("uv pip install requests", "pipx install pyyaml"):
            bad = self.ci.replace("  script:\n    - python3 tests/run.py", f"  script:\n    - {line}\n    - python3 tests/run.py")
            self.assertTrue(pip_install_problems(bad), line)

    def test_a_pipeline_without_any_pip_install_is_not_a_pass(self):
        self.assertTrue(pip_install_problems("job:\n  script:\n    - echo hi\n"))


class TestLockFiles(unittest.TestCase):
    def read(self, rel: str) -> str:
        return (ROOT / rel).read_text(encoding="utf-8")

    def test_every_lock_is_complete_and_matches_its_input(self):
        for lock, source in LOCKS.items():
            with self.subTest(lock=lock):
                self.assertEqual(lock_problems(self.read(lock), self.read(source)), [])

    def test_every_lock_documents_its_regeneration_command(self):
        for lock, source in LOCKS.items():
            with self.subTest(lock=lock):
                header = "\n".join(self.read(lock).splitlines()[:3])
                self.assertIn("--generate-hashes", header)
                self.assertIn(source.rsplit("/", 1)[-1], header)

    def test_the_two_runtime_locks_are_identical_and_hold_the_sdk_pin(self):
        security = self.read("implementation/runtime/security/requirements-mcp-server.lock.txt")
        self.assertEqual(security, self.read("implementation/runtime/memory/requirements-mcp-server.lock.txt"))
        pin = re.search(r"^mcp==(\S+)$", self.read("implementation/runtime/security/requirements-mcp-server.txt"), re.M)
        self.assertIn(pin.group(1), parse_lock(security)[0]["mcp"])

    def test_httpx2_is_at_least_the_patched_floor_everywhere(self):
        for rel in ("implementation/runtime/security/requirements-mcp-server.txt",
                    "implementation/runtime/memory/requirements-mcp-server.txt"):
            self.assertRegex(self.read(rel), r"(?m)^httpx2>=2\.12\.0$", rel)
        for lock in LOCKS:
            entries, _ = parse_lock(self.read(lock))
            for version in entries.get("httpx2", []):
                with self.subTest(lock=lock, version=version):
                    self.assertGreaterEqual(version_tuple(version), HTTPX2_FLOOR)

    def test_the_ci_lock_holds_every_package_the_job_used_to_install(self):
        entries, _ = parse_lock(self.read("ci/requirements-ci.txt"))
        for name in ("pyyaml", "jsonschema", "requests", "pyarrow", "cryptography", "mcp"):
            self.assertIn(name, entries)
        self.assertGreaterEqual(version_tuple(entries["cryptography"][0]), (43, 0, 1))

    def test_mutation_an_entry_without_any_hash_is_detected(self):
        lock = self.read("ci/requirements-gate.txt")
        bad = re.sub(r"(?m)^(pyyaml==\S+) \\\n(?:    --hash=\S+(?: \\)?\n)+", r"\1\n", lock)
        self.assertNotEqual(bad, lock)
        problems = lock_problems(bad, self.read("ci/requirements-gate.in"))
        self.assertTrue(any("pyyaml has no sha256 hash" in p for p in problems), problems)

    def test_mutation_a_malformed_hash_is_detected(self):
        lock = self.read("ci/requirements-gate.txt")
        bad = re.sub(r"--hash=sha256:[0-9a-f]{64}", "--hash=sha256:abc", lock)
        self.assertTrue(lock_problems(bad, self.read("ci/requirements-gate.in")))

    def test_mutation_a_range_in_a_lock_is_detected(self):
        lock = self.read("ci/requirements-gate.txt")
        bad = re.sub(r"(?m)^pyyaml==", "pyyaml>=", lock, count=1)
        self.assertTrue(any("not an exact" in p for p in lock_problems(bad, self.read("ci/requirements-gate.in"))))

    def test_mutation_a_requirement_dropped_from_the_lock_is_detected(self):
        lock = self.read("ci/requirements-gate.txt")
        bad = re.sub(r"(?ms)^jsonschema==.*?(?=^\S)", "", lock, count=1)
        self.assertNotEqual(bad, lock)
        self.assertTrue(any("absent from the lock" in p for p in lock_problems(bad, self.read("ci/requirements-gate.in"))))

    def test_mutation_a_stale_lock_version_is_detected(self):
        lock = self.read("ci/requirements-ci.txt")
        bad = re.sub(r"(?m)^mcp==\S+", "mcp==2.1.0", lock, count=1)
        self.assertTrue(any("mcp==2.2.0 required" in p for p in lock_problems(bad, self.read("ci/requirements-ci.in"))))

    def test_mutation_an_unpatched_httpx2_floor_is_detected(self):
        lock = self.read("implementation/runtime/security/requirements-mcp-server.lock.txt")
        bad = re.sub(r"(?m)^httpx2==2\.1[46]\.0", "httpx2==2.5.0", lock)
        self.assertNotEqual(bad, lock)
        problems = lock_problems(bad, self.read("implementation/runtime/security/requirements-mcp-server.txt"))
        self.assertTrue(any("httpx2>=2.12.0 required" in p for p in problems))


class TestReleaseGateParserInstall(unittest.TestCase):
    """T739 (plan-136): no MR pipeline runs this job, so these pins are what guards its install until a tag pipeline."""

    @classmethod
    def setUpClass(cls):
        cls.ci = CI_YML.read_text(encoding="utf-8")
        cls.release = (ROOT / "ci/requirements-release.txt").read_text(encoding="utf-8")
        cls.ci_lock = (ROOT / "ci/requirements-ci.txt").read_text(encoding="utf-8")

    def _mutated_ci(self, old: str, new: str) -> str:
        bad = self.ci.replace(old, new)
        self.assertNotEqual(bad, self.ci)
        return bad

    def test_the_job_installs_the_lock_before_the_gate_runs(self):
        self.assertEqual(release_gate_job_problems(self.ci), [])

    def test_mutation_removing_the_install_is_detected(self):
        bad = self._mutated_ci(f"    - '{RELEASE_GATE_INSTALL}'\n", "")
        self.assertTrue(any("before_script" in p for p in release_gate_job_problems(bad)))

    def test_mutation_installing_after_the_gate_is_detected(self):
        bad = self._mutated_ci(f"    - '{RELEASE_GATE_INSTALL}'\n", "")
        bad = bad.replace(f"    - {RELEASE_GATE_COMMAND}\n", f"    - {RELEASE_GATE_COMMAND}\n    - '{RELEASE_GATE_INSTALL}'\n")
        self.assertTrue(any("before_script" in p for p in release_gate_job_problems(bad)))

    def test_mutation_another_form_or_lock_is_detected(self):
        for old, new in (("--require-hashes --only-binary=:all: -r ci/requirements-release.txt",
                          "--only-binary=:all: -r ci/requirements-release.txt"),
                         ("--only-binary=:all: -r ci/requirements-release.txt", "-r ci/requirements-release.txt"),
                         ("-r ci/requirements-release.txt", "-r ci/requirements-ci.txt")):
            with self.subTest(new):
                self.assertTrue(release_gate_job_problems(self._mutated_ci(old, new)))

    def test_mutation_dropping_the_gate_is_detected(self):
        bad = self._mutated_ci(f"    - {RELEASE_GATE_COMMAND}\n", "    - echo skipped\n")
        self.assertTrue(any("does not run the gate" in p for p in release_gate_job_problems(bad)))

    def test_the_release_lock_matches_the_ci_lock(self):
        self.assertEqual(release_lock_problems(self.release, self.ci_lock), [])
        self.assertEqual({key[0] for key in lock_hashes(self.release)}, RELEASE_LOCK_PACKAGES)

    def test_mutation_another_version_on_either_side_is_detected(self):
        problems = release_lock_problems(self.release.replace("markdown-it-py==4.2.0", "markdown-it-py==4.3.0"), self.ci_lock)
        self.assertTrue(any("not the version" in p for p in problems), problems)
        problems = release_lock_problems(self.release, self.ci_lock.replace("mdurl==0.1.2", "mdurl==0.1.3"))
        self.assertTrue(any("not the version" in p for p in problems), problems)

    def test_mutation_another_hash_is_detected(self):
        bad = re.sub(r"--hash=sha256:[0-9a-f]{64}", "--hash=sha256:" + "0" * 64, self.release, count=1)
        self.assertNotEqual(bad, self.release)
        self.assertTrue(any("other hashes" in p for p in release_lock_problems(bad, self.ci_lock)))

    def test_mutation_an_extra_or_a_missing_package_is_detected(self):
        extra = self.release + "pyyaml==6.0.3 \\\n    --hash=sha256:" + "0" * 64 + "\n"
        self.assertTrue(any("package set" in p for p in release_lock_problems(extra, self.ci_lock)))
        missing = re.sub(r"(?ms)^mdurl==.*", "", self.release)
        self.assertTrue(any("package set" in p for p in release_lock_problems(missing, self.ci_lock)))


class _CiMutations(unittest.TestCase):
    """Each mutation is confirmed applied: the old text occurs exactly once where the mutation says it does."""

    RULE = f"    - if: '{RELEASE_GATE_RULES[0]['if']}'\n"
    STAGE = "  stage: release\n"
    SCRIPT = f"    - {RELEASE_GATE_COMMAND}\n"

    @classmethod
    def setUpClass(cls):
        cls.ci = CI_YML.read_text(encoding="utf-8")

    def _in_job(self, old: str, new: str, job: str = RELEASE_GATE_JOB) -> str:
        """The CI text with ``old`` replaced in this job's block only. It says nothing about how the result parses."""
        block = re.search(rf"(?ms)^{re.escape(job)}:\n.*?(?=^\S|\Z)", self.ci)
        self.assertIsNotNone(block, job)
        self.assertEqual(block[0].count(old), 1, old)
        return self.ci[:block.start()] + block[0].replace(old, new) + self.ci[block.end():]

    def _mutated_job(self, old: str, new: str, job: str = RELEASE_GATE_JOB) -> str:
        """``_in_job``, for a mutation PyYAML sees: this job loads changed, and every other top-level key unchanged."""
        bad = self._in_job(old, new, job)
        before, after = yaml.safe_load(self.ci), yaml.safe_load(bad)
        self.assertNotEqual(after.pop(job), before.pop(job))
        self.assertEqual(after, before)
        return bad

    def _in_file(self, old: str, new: str) -> str:
        self.assertEqual(self.ci.count(old), 1, old)
        return self.ci.replace(old, new)

    def _assert_ci_refused(self, bad: str, expected: str) -> None:
        self.assertNotEqual(bad, self.ci)
        problems = ci_pin_problems(bad)
        self.assertTrue(any(expected in problem for problem in problems), problems)


class TestReleaseGateJobPin(_CiMutations):
    """T741 (SEC-T739-05): each mutation changes this job only. The tag pattern is on other jobs too, so a replace over
    the whole file would mutate those as well."""

    def _assert_refused(self, bad: str, *expected: str) -> None:
        problems = release_gate_job_problems(bad)
        for text in expected:
            self.assertTrue(any(text in problem for problem in problems), problems)

    def test_the_pipeline_as_it_is_passes(self):
        self.assertEqual(release_gate_job_problems(self.ci), [])

    def test_mutation_a_key_on_the_job_is_refused(self):
        for name, added in (("allow_failure", "  allow_failure: true\n"),
                            ("allow_failure with exit codes", "  allow_failure:\n    exit_codes: 1\n"),
                            ("when", "  when: manual\n"),
                            ("extends", "  extends: .soft\n"),
                            ("after_script", "  after_script:\n    - echo done\n"),
                            ("a key added later", "  retry: 2\n")):
            with self.subTest(name):
                self._assert_refused(self._mutated_job(self.STAGE, self.STAGE + added), "must have exactly the keys")

    def test_mutation_a_key_inside_the_rule_is_refused(self):
        for name, added in (("allow_failure", "      allow_failure: true\n"), ("when", "      when: manual\n")):
            with self.subTest(name):
                self._assert_refused(self._mutated_job(self.RULE, self.RULE + added), "exactly this rules")

    def test_mutation_a_second_rule_is_refused(self):
        self._assert_refused(self._mutated_job(self.RULE, self.RULE + "    - when: always\n"), "exactly this rules")

    def test_mutation_a_changed_tag_pattern_is_refused(self):
        for old, new in (("/^v[0-9]+", "/v[0-9]+"), ("?$/", "?/"), ("$CI_COMMIT_TAG =~", "$CI_COMMIT_REF_NAME =~")):
            with self.subTest(new):
                self._assert_refused(self._mutated_job(old, new), "exactly this rules")

    def test_mutation_another_script_line_is_refused(self):
        for name, new in (("exit 0 before the gate", f"    - exit 0\n{self.SCRIPT}"),
                          ("a line after the gate", f"{self.SCRIPT}    - echo done\n")):
            with self.subTest(name):
                self._assert_refused(self._mutated_job(self.SCRIPT, new), "does not run the gate")

    def test_mutation_another_stage_is_refused(self):
        self._assert_refused(self._mutated_job(self.STAGE, "  stage: test\n"), "exactly this stage")

    def test_a_missing_job_is_refused(self):
        self.assertEqual(release_gate_job_problems("stages: [release]\n"), [f"{RELEASE_GATE_JOB} is not a job"])


class TestCiMergeKeys(_CiMutations):
    """T741 (SEC-T741-01). These mutations go through `_in_job`, not `_mutated_job`: PyYAML does not see most of them.
    Each test proves the mutation's line, and the blind ones prove that the parsed pin alone still passes."""

    MERGE_SCRIPT = '  <<: {script: ["exit 0"]}\n'
    MERGE_RULES = '  <<: {rules: [{if: "$CI_COMMIT_BRANCH"}]}\n'

    def _assert_line_refused(self, bad: str, written: str) -> None:
        line = bad[:bad.index(written)].count("\n") + 1
        self.assertEqual(merge_key_lines(bad), [line])
        self.assertIn(f"line {line}: a merge key is refused, PyYAML and GitLab read it differently (SEC-T741-01)",
                      ci_pin_problems(bad))

    def _assert_blind_to_a_parsed_pin(self, bad: str) -> None:
        self.assertEqual(yaml.safe_load(bad)[RELEASE_GATE_JOB], yaml.safe_load(self.ci)[RELEASE_GATE_JOB])
        self.assertEqual(release_gate_job_problems(bad), [])

    def test_the_pipeline_has_none_and_its_heredoc_is_not_one(self):
        self.assertIn("<<'PY'", self.ci)
        self.assertEqual(merge_key_lines(self.ci), [])
        self.assertEqual(merge_key_lines("j:\n  script:\n    - |\n      <<: x\n      <<EOF\n"), [])

    def test_mutation_a_trailing_merge_overriding_script_is_refused(self):
        bad = self._in_job(self.RULE, self.RULE + self.MERGE_SCRIPT)
        self._assert_blind_to_a_parsed_pin(bad)
        self._assert_line_refused(bad, self.MERGE_SCRIPT)

    def test_mutation_a_trailing_merge_overriding_rules_is_refused(self):
        bad = self._in_job(self.RULE, self.RULE + self.MERGE_RULES)
        self._assert_blind_to_a_parsed_pin(bad)
        self._assert_line_refused(bad, self.MERGE_RULES)

    def test_mutation_a_merge_inside_the_rule_is_refused(self):
        written = '      <<: {if: "$CI_COMMIT_BRANCH"}\n'
        bad = self._in_job(self.RULE, self.RULE + written)
        self._assert_blind_to_a_parsed_pin(bad)
        self._assert_line_refused(bad, written)

    def test_mutation_a_leading_merge_is_refused(self):
        bad = self._in_job(self.STAGE, self.MERGE_SCRIPT + self.STAGE)
        self._assert_blind_to_a_parsed_pin(bad)
        self._assert_line_refused(bad, self.MERGE_SCRIPT)

    def test_mutation_an_additive_merge_is_refused_twice(self):
        written = "  <<: {allow_failure: true}\n"
        bad = self._in_job(self.STAGE, written + self.STAGE)
        self.assertIs(yaml.safe_load(bad)[RELEASE_GATE_JOB]["allow_failure"], True)
        self._assert_line_refused(bad, written)
        self._assert_ci_refused(bad, "must have exactly the keys")

    def test_mutation_a_quoted_or_tagged_merge_is_refused(self):
        for written in ('  "<<": {script: ["exit 0"]}\n', "  '<<': {script: ['exit 0']}\n",
                        '  "\\x3c\\x3c": {script: ["exit 0"]}\n', '  !!merge x: {script: ["exit 0"]}\n'):
            with self.subTest(written):
                self._assert_line_refused(self._in_job(self.RULE, self.RULE + written), written)

    def test_mutation_an_alias_merge_outside_the_pinned_jobs_is_refused(self):
        written = "  <<: *lint\n"
        bad = self._in_file("markdown-links:\n", "markdown-links: &lint\n")
        bad = bad.replace("verify-knowledge-drift:\n", f"verify-knowledge-drift:\n{written}", 1)
        self.assertNotEqual(bad.count(written), 0)
        self._assert_line_refused(bad, written)

    def test_a_recursive_alias_ends(self):
        """In a child, with a time limit and a memory cap: without the walker's `seen` this loops and its stack grows
        without bound. That took a devcontainer down during T741's mutation run, so a lost guard must fail, not hang."""
        code = ("import resource\n"
                "_, hard = resource.getrlimit(resource.RLIMIT_AS)\n"
                "cap = 2 * 1024 ** 3 if hard == resource.RLIM_INFINITY else min(hard, 2 * 1024 ** 3)\n"
                "resource.setrlimit(resource.RLIMIT_AS, (cap, hard))\n"
                "from tests.functional.test_ci_hash_pins import merge_key_lines\n"
                "print(merge_key_lines('a: &x\\n  b: *x\\n'))\n")
        run = subprocess.run([sys.executable, "-c", code], cwd=repo_root(), capture_output=True, text=True, timeout=60,
                             check=False)
        self.assertEqual((run.returncode, run.stdout.strip()), (0, "[]"), run.stderr[-500:])


class TestCiKeySpellings(_CiMutations):
    """T741 (SEC-T741-09). The symbol and tag routes were run through GitLab's CI lint, which reads the key by its text.
    `_assert_spelling_refused` first proves that a check of parsed values alone still sees the real job."""

    GATE = "  stage: release\n  script: [\"exit 0\"]\n  rules:\n    - when: always\n"

    def _assert_spelling_refused(self, bad: str, expected: str) -> None:
        self.assertEqual(release_gate_job_problems(bad), [])
        self._assert_ci_refused(bad, expected)

    def test_mutation_a_job_spelled_as_a_symbol_is_refused(self):
        self._assert_spelling_refused(f"{self.ci}\n:release-docs-gate:\n{self.GATE}", "starting with a colon")

    def test_mutation_a_job_spelled_with_a_tag_is_refused(self):
        self._assert_spelling_refused(f"{self.ci}\n!!null release-docs-gate:\n{self.GATE}", "the explicit tag")

    def test_mutation_a_binary_merge_key_is_refused(self):
        bad = f"{self.ci}\n!!binary PDw=:\n  release-docs-gate:\n    stage: release\n    script: [a]\n"
        self.assertEqual(merge_key_lines(bad), [])
        self._assert_spelling_refused(bad, "the explicit tag")

    def test_mutation_a_refused_top_level_key_in_another_spelling_is_refused(self):
        for name, text, expected in (("symbol", ":include: ci/x.yml\n", "starting with a colon"),
                                     ("binary", "!!binary aW5jbHVkZQ==: ci/x.yml\n", "the explicit tag"),
                                     ("symbol variables", ":variables: {PYTHONPATH: x}\n", "starting with a colon")):
            with self.subTest(name):
                self._assert_spelling_refused(text + self.ci, expected)

    def test_mutation_a_job_key_as_a_symbol_is_refused(self):
        for key in (":artifacts: {paths: [scripts/]}", ":image: evil:latest", ":variables: {CI_COMMIT_BRANCH: y}"):
            with self.subTest(key):
                self._assert_ci_refused(f"x:\n  script: [a]\n  {key}\n{self.ci}", "starting with a colon")

    def test_mutation_a_key_that_is_not_a_string_is_refused(self):
        for key in ("1", "on", "~", "2026-01-01"):
            with self.subTest(key):
                self._assert_ci_refused(f"{key}: x\n{self.ci}", "a key must be a string")

    def test_a_colon_that_is_not_a_plain_scalar_is_left_alone(self):
        """Control: quoted and block text stays text in both parsers."""
        self.assertEqual(spelling_problems('j:\n  script:\n    - ": x"\n    - |\n      :x\n'), [])
        self.assertEqual(spelling_problems(self.ci), [])


class TestCiPredefinedVariables(_CiMutations):
    """T741 (SEC-T741-10). GitLab's dry run on a tag runs a job that sets its own `CI_COMMIT_BRANCH`."""

    JOB = "x:\n  stage: test\n  script: [a]\n  artifacts: {paths: [scripts/]}\n  rules:\n    - if: $CI_COMMIT_BRANCH\n"

    def test_the_condition_alone_passes_this_job(self):
        """Control: without the variable, this job is one of the artifact jobs the rule pin allows."""
        self.assertEqual(ci_pin_problems(self.JOB + self.ci), [])

    def test_mutation_a_job_setting_its_own_condition_is_refused(self):
        for name in ("CI_COMMIT_BRANCH", "CI_PIPELINE_SOURCE"):
            with self.subTest(name):
                self._assert_ci_refused(f"{self.JOB}  variables: {{{name}: y}}\n{self.ci}", f"the variable {name}")

    def test_mutation_a_matrix_or_hidden_job_setting_it_is_refused(self):
        matrix = f"{self.JOB}  parallel:\n    matrix:\n      - CI_COMMIT_BRANCH: [y]\n{self.ci}"
        self._assert_ci_refused(matrix, "the variable CI_COMMIT_BRANCH")
        hidden = f".x:\n  variables: {{CI_COMMIT_BRANCH: y}}\n{self.ci}"
        self._assert_ci_refused(hidden, ".x: the variable CI_COMMIT_BRANCH")

    def test_another_variable_is_left_alone(self):
        self.assertEqual(ci_pin_problems(f"{self.JOB}  variables: {{DOCKER_HOST: y}}\n{self.ci}"), [])


class TestCiTagJobPins(_CiMutations):
    """T741 (SEC-T741-02, -04): `release` and the drift gate from parsed values, as an allowlist, and all three
    images."""

    NEEDS = '  needs: ["release-docs-gate", "main-develop-drift-gate"]\n'
    IMAGE = re.compile(r"  image: (python:3\.12-alpine@sha256:[0-9a-f]{64})\n")

    def test_the_pipeline_as_it_is_passes_every_pin(self):
        self.assertEqual(ci_pin_problems(self.ci), [])

    def test_mutation_softening_keys_on_both_jobs_are_refused(self):
        for job in (DRIFT_GATE_JOB, RELEASE_JOB):
            for added in ("  allow_failure: true\n", "  when: manual\n", "  when: always\n", "  retry: 2\n"):
                with self.subTest(job=job, added=added):
                    self._assert_ci_refused(self._mutated_job(self.STAGE, self.STAGE + added, job), "exactly the keys")
            for added in ("      allow_failure: true\n", "      when: manual\n", "      when: always\n"):
                with self.subTest(job=job, rule=added):
                    self._assert_ci_refused(self._mutated_job(self.RULE, self.RULE + added, job), "exactly this rules")

    def test_mutation_a_key_dropped_from_a_job_is_refused(self):
        """The keys are an equality: `artifacts` has no exact value, so only this check sees it go."""
        block = "  artifacts:\n    paths:\n      - CHANGELOG.md\n    expire_in: never\n"
        self._assert_ci_refused(self._mutated_job(block, "", RELEASE_JOB), "exactly the keys")

    def test_mutation_needs_emptied_with_the_old_line_in_a_comment_is_refused(self):
        bad = self._mutated_job(self.NEEDS, f"  #{self.NEEDS[1:]}  needs: []\n", RELEASE_JOB)
        self.assertIn('needs: ["release-docs-gate", "main-develop-drift-gate"]', bad)
        self._assert_ci_refused(bad, "exactly this needs")

    def test_mutation_an_optional_or_missing_need_is_refused(self):
        for new in ('  needs: [{job: "release-docs-gate", optional: true}, "main-develop-drift-gate"]\n',
                    '  needs: ["main-develop-drift-gate"]\n',
                    '  needs: ["release-docs-gate", "main-develop-drift-gate", "unit-tests"]\n'):
            with self.subTest(new):
                self._assert_ci_refused(self._mutated_job(self.NEEDS, new, RELEASE_JOB), "exactly this needs")

    def test_mutation_the_job_variables_are_refused(self):
        for job, depth in ((DRIFT_GATE_JOB, "1"), (RELEASE_JOB, "0")):
            line = f'    GIT_DEPTH: "{depth}"\n'
            for new in (f'    GIT_DEPTH: "{depth}9"\n', f"{line}    PYTHONPATH: x\n"):
                with self.subTest(job=job, new=new):
                    self._assert_ci_refused(self._mutated_job(line, new, job), "exactly this variables")

    def test_mutation_the_drift_gate_commands_are_refused(self):
        tree = f"    - {DRIFT_GATE_TREE}\n"
        for name, new in (("dropped", ""), ("exit 0 before it", f"    - exit 0\n{tree}"),
                          ("softened", tree.replace("\n", " || true\n"))):
            with self.subTest(name):
                bad = self._mutated_job(tree, new, DRIFT_GATE_JOB)
                self._assert_ci_refused(bad, "does not run the gate")
        before = f"    - {DRIFT_GATE_APK}\n"
        bad = self._mutated_job(before, f"{before}    - exit 0\n", DRIFT_GATE_JOB)
        self._assert_ci_refused(bad, "exactly this before_script")

    def test_mutation_another_image_form_is_refused_on_each_tag_job(self):
        forms = {"a tag with a comment": "  image: evil:latest # x\n",
                 "a flow mapping": "  image: {name: evil:latest}\n",
                 "a block mapping": "  image:\n    name: evil:latest\n", "a digest on a foreign name":
                 f"  image: evil:latest@sha256:{'0' * 64}\n", "a mapping with the pinned value": None}
        for job in PINNED_JOBS:
            old = self.IMAGE.search(re.search(rf"(?ms)^{re.escape(job)}:\n.*?(?=^\S|\Z)", self.ci)[0])
            forms["a mapping with the pinned value"] = f"  image: {{name: {old[1]}}}\n"
            forms["the pinned value with text after it"] = f"  image: {old[1]}x\n"
            for name, new in forms.items():
                with self.subTest(job=job, form=name):
                    self._assert_ci_refused(self._mutated_job(old[0], new, job), f"{job} must have an image string")

    def test_mutation_an_image_form_on_any_job_or_default_is_seen_by_the_digest_walk(self):
        old = f"  image: {dict(ci_images(self.ci))['unit-tests']}\n"
        forms = {"  image: evil:latest # x\n": "unit-tests: image must be",
                 "  image: {name: evil:latest}\n": "unit-tests: image must be",
                 "  image:\n    name: evil:latest\n": "unit-tests: image must be"}
        for new, expected in forms.items():
            with self.subTest(new):
                bad = self._mutated_job(old, new, "unit-tests")
                self.assertTrue(any(expected in p for p in image_pin_problems(bad)), image_pin_problems(bad))
                self.assertTrue(eol_image_problems(bad))
                self._assert_ci_refused(bad, expected)
        bad = self._mutated_job(old, old.replace("\n", "x\n"), "unit-tests")
        self._assert_ci_refused(bad, "unit-tests: image must be")
        default = f"  image: {dict(ci_images(self.ci))['default']}\n"
        bad = self._in_file(default, "  image: {name: evil:latest}\n")
        self.assertTrue(any("default: image must be" in p for p in image_pin_problems(bad)))
        self.assertTrue(any("the file level: image must be" in p for p in image_pin_problems("image: evil:latest\n")))


class TestCiGateCredentialsAndCheckout(_CiMutations):
    """T744, T750 (SEC-T745-01, -04, -05, -07; SEC-T741-17). No merge request pipeline runs the three tag jobs, so this and
    the lint's dry run are all that guards these lines until a tag pipeline: a release candidate would prove them first."""

    REMOVE = f"    - {RELEASE_GATE_REMOVE}\n"
    INSTALL = f"    - '{RELEASE_GATE_INSTALL}'\n"
    CLONE = "    GIT_STRATEGY: clone\n"
    TIMEOUT = f"  timeout: {RELEASE_GATE_TIMEOUT}\n"
    FETCHES = [f"    - {line}\n" for line in DRIFT_GATE_FETCHES]
    DRIFT_LINES = (f"    - {DRIFT_GATE_DRIFT}\n", f"    - {DRIFT_GATE_TREE}\n")

    def _assert_before_script_refused(self, old: str, new: str) -> None:
        self._assert_ci_refused(self._mutated_job(old, new), "exactly this before_script")

    def test_the_removal_opens_the_before_script(self):
        job = yaml.safe_load(self.ci)[RELEASE_GATE_JOB]
        self.assertEqual(job["before_script"], [RELEASE_GATE_REMOVE, CA_RELEASE_CHECK, RELEASE_GATE_INSTALL])

    def test_mutation_another_form_of_the_removal_is_refused(self):
        for name, old, new in (("dropped", self.REMOVE, ""),
                               ("only a comment", self.REMOVE, f"    # {self.REMOVE.strip()}\n"),
                               ("softened", self.REMOVE, self.REMOVE.replace("\n", " || true\n")),
                               ("not the runner's directory", self.REMOVE, "    - rm -rf .git\n"),
                               ("not .git", self.REMOVE, '    - rm -rf "${CI_PROJECT_DIR}.tmp"\n')):
            with self.subTest(name):
                self._assert_before_script_refused(old, new)
        bad = self._mutated_job(self.REMOVE, "")
        self.assertEqual(bad.count(self.INSTALL), 1)
        self._assert_ci_refused(bad.replace(self.INSTALL, self.INSTALL + self.REMOVE), "exactly this before_script")

    def test_the_removal_clears_the_credential_files_in_a_shell(self):
        """Synthetic files, laid out as GitLab Runner 19.5.2 does, in `sh -e` as the runner's script runs. It succeeds with
        neither directory there too, because a runner may lay them out differently."""
        command = f"set -e; {yaml.safe_load(self.ci)[RELEASE_GATE_JOB]['before_script'][0]}; ls -A .; ls -A .."
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            (project / ".git").mkdir(parents=True)
            (project / ".git/config").write_text("[include]\n", encoding="utf-8")
            (project / "README.md").write_text("kept\n", encoding="utf-8")
            credential = Path(f"{project}.tmp") / ".gitlab-runner.ext.conf"
            credential.parent.mkdir()
            credential.write_text("synthetic\n", encoding="utf-8")
            for _ in range(2):  # the second time with nothing left to remove
                run = subprocess.run(["sh", "-c", command], cwd=project, env={"PATH": "/usr/bin:/bin", "CI_PROJECT_DIR": str(project)},
                                     capture_output=True, text=True, timeout=30, check=False)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(run.stdout.split(), ["README.md", "project"])

    def test_every_line_of_the_docs_gate_runs_without_a_kept_variable(self):
        job = yaml.safe_load(self.ci)[RELEASE_GATE_JOB]
        for line in (*job["before_script"][1:], *job["script"]):
            self.assertTrue(line.startswith(f"{RUN_ALLOWLISTED} -- "), line)
        scripts = "\n".join((ROOT / path).read_text(encoding="utf-8") for path in
                            ("scripts/verify-release-docs.py", "scripts/check-version-consistency.py"))
        self.assertNotRegex(scripts, r"os\.environ|getenv")  # the gate reads no variable, so it loses none

    def test_nothing_in_the_docs_gate_starts_git(self):
        """`rm -rf .git` rests on this. The version check is the gate's only child process."""
        for path in ("scripts/verify-release-docs.py", "scripts/check-version-consistency.py"):
            text = (ROOT / path).read_text(encoding="utf-8")
            self.assertNotRegex(text, r"""["']git["']""", path)
            self.assertNotRegex(text, r"os\.(system|popen|exec|spawn)", path)
        gate = (ROOT / "scripts/verify-release-docs.py").read_text(encoding="utf-8")
        self.assertEqual(gate.count("subprocess.run("), 1)
        self.assertNotIn("subprocess", (ROOT / "scripts/check-version-consistency.py").read_text(encoding="utf-8"))

    def test_mutation_a_line_without_the_allowlist_or_with_a_kept_variable_is_refused(self):
        wrapped = f"{RUN_ALLOWLISTED} -- "
        for job, field, old in ((RELEASE_GATE_JOB, "before_script", self.INSTALL), (RELEASE_GATE_JOB, "does not run", self.SCRIPT),
                                (DRIFT_GATE_JOB, "before_script", f"    - {DRIFT_GATE_APK}\n"),
                                (DRIFT_GATE_JOB, "does not run", self.DRIFT_LINES[0]),
                                (DRIFT_GATE_JOB, "does not run", self.DRIFT_LINES[1])):
            for name, new in (("no allowlist", old.replace(wrapped, "")),
                              ("a token kept", old.replace(wrapped, f"{KEEP_JOB_TOKEN} "))):
                with self.subTest(job=job, line=old, form=name):
                    self._assert_ci_refused(self._mutated_job(old, new, job), field)

    def test_mutation_the_fetches_are_refused(self):
        for old in self.FETCHES:
            for name, new in (("no allowlist", old.replace(f"{KEEP_JOB_TOKEN} ", "")),
                              ("no token", old.replace(KEEP_JOB_TOKEN, f"{RUN_ALLOWLISTED} --")),
                              ("another name kept", old.replace("CI_JOB_TOKEN", "WIKI_TOKEN")),
                              ("a second name kept", old.replace("--keep CI_JOB_TOKEN", "--keep CI_JOB_TOKEN --keep WIKI_TOKEN"))):
                with self.subTest(line=old, form=name):
                    self._assert_ci_refused(self._mutated_job(old, new, DRIFT_GATE_JOB), "does not run the gate")

    def test_mutation_another_timeout_is_refused(self):
        for new in ("  timeout: 3 hours\n", "  timeout: 11 minutes\n", "  timeout: 1h\n"):
            with self.subTest(new):
                self._assert_ci_refused(self._mutated_job(self.TIMEOUT, new), "exactly this timeout")
        self._assert_ci_refused(self._mutated_job(self.TIMEOUT, ""), "exactly the keys")
        for job in (DRIFT_GATE_JOB, RELEASE_JOB):  # the other two have no such key: the keys are an equality
            with self.subTest(job):
                self._assert_ci_refused(self._mutated_job(self.STAGE, self.STAGE + self.TIMEOUT, job), "exactly the keys")

    def test_the_old_names_are_gone(self):
        self.assertNotIn("ANTHROPIC_API_KEY", self.ci)
        self.assertNotIn("unset ", "\n".join(ci_command_lines(self.ci)))

    def test_mutation_another_git_strategy_is_refused_on_each_tag_job(self):
        for job in PINNED_JOBS:
            for new in ("    GIT_STRATEGY: fetch\n", "    GIT_STRATEGY: none\n", "    GIT_STRATEGY: empty\n",
                        f"{self.CLONE}    GIT_CLEAN_FLAGS: none\n"):
                with self.subTest(job=job, new=new):
                    self._assert_ci_refused(self._mutated_job(self.CLONE, new, job), "exactly this variables")
        for job in (DRIFT_GATE_JOB, RELEASE_JOB):
            self._assert_ci_refused(self._mutated_job(self.CLONE, "", job), "exactly this variables")
        for name in ("exactly the keys", "exactly this variables"):
            with self.subTest(name):
                self._assert_ci_refused(self._mutated_job(f"  variables:\n{self.CLONE}", ""), name)

    def test_control_a_clone_keeps_the_commands_the_drift_gate_fetches_with(self):
        """Two runner paths: GitLab Runner's shells/abstract.go, read 2026-11-06. `clone` removes the directory and then
        takes the same `git init`, `git remote add origin`, `git fetch` as `fetch`; the native clone flag sets the same
        refspec. Neither is a tag pipeline: this shows the commands, on a local repository, resolve `origin/main`."""
        with tempfile.TemporaryDirectory() as tmp:
            origin, work, job_dir = Path(tmp) / "o.git", Path(tmp) / "w", Path(tmp) / "job"

            def git(cwd: Path, *args: str) -> str:
                return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=60, check=True).stdout

            for path, kind in ((origin, ["--bare"]), (work, []), (job_dir, [])):
                git(Path(tmp), "init", "-q", "-b", "main", *kind, str(path))
            git(work, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "c")
            git(work, "push", "-q", origin.as_uri(), "main", "main:develop", "main:refs/tags/v1.0.0")
            git(job_dir, "remote", "add", "origin", origin.as_uri())
            git(job_dir, "fetch", "-q", "--depth=1", "origin", "+refs/tags/v1.0.0:refs/tags/v1.0.0")
            self.assertEqual(git(job_dir, "for-each-ref", "refs/remotes"), "")  # nothing yet, so the next lines must do it
            ca = Path(tmp) / "ca.pem"
            ca.write_text("synthetic CA placeholder\n", encoding="utf-8")  # a file:// remote never reads it (T919)
            script = yaml.safe_load(self.ci)[DRIFT_GATE_JOB]["script"]
            for line in DRIFT_GATE_FETCHES:
                self.assertIn(line, script)
                command = line.removeprefix(f"{KEEP_JOB_TOKEN} ")
                self.assertEqual(shlex.split(command)[0], "git")
                run = subprocess.run(["sh", "-ec", command], cwd=job_dir, capture_output=True, text=True, timeout=60,
                                     env={"PATH": "/usr/bin:/bin", "HOME": tmp, "GIT_CONFIG_NOSYSTEM": "1",
                                          CA_FILE_VARIABLE: str(ca)}, check=False)
                self.assertEqual(run.returncode, 0, run.stderr)
            for ref in ("origin/main", "origin/develop", "v1.0.0"):
                self.assertTrue(git(job_dir, "rev-parse", "--verify", ref).strip(), ref)


class TestCiReleaseJobAndDefaultValues(_CiMutations):
    """T744 (SEC-T741-12). Parsed values, so a comment holding the old line satisfies nothing. The script line lives here
    and in the CI file on purpose: changing either fails this until the two agree."""

    LINE = f"    - {RELEASE_COMMAND}\n"
    PATHS = "      - CHANGELOG.md\n"
    EXPIRE = "    expire_in: never\n"
    TAGS = "  tags:\n    - docker\n"
    INTERRUPTIBLE = "  interruptible: true\n"

    def test_mutation_another_release_script_is_refused(self):
        forms = {"exit 0 first": f"    - exit 0\n{self.LINE}", "a line after it": f"{self.LINE}    - echo done\n",
                 "softened": self.LINE.replace("\n", " || true\n"), "only a comment": f"    # {self.LINE.strip()}\n    - exit 0\n",
                 "another credential": self.LINE.replace("--token-env CI_JOB_TOKEN", "--token-env WIKI_TOKEN"),
                 "another host check": self.LINE.replace(f"--expected-host {EXPECTED_HOST}", "--expected-host evil.example"),
                 "the host from a CI variable": self.LINE.replace(f"--expected-host {EXPECTED_HOST}",
                                                                  '--expected-host "${CI_SERVER_HOST}"')}
        for name, new in forms.items():
            with self.subTest(name):
                self._assert_ci_refused(self._mutated_job(self.LINE, new, RELEASE_JOB), "does not run the gate as pinned")

    def test_mutation_other_release_artifacts_are_refused(self):
        for old, new in ((self.PATHS, f"{self.PATHS}      - scripts/\n"), (self.PATHS, "      - scripts/\n"),
                         (self.EXPIRE, "    expire_in: 1 day\n"), (self.EXPIRE, f"{self.EXPIRE}    when: always\n"),
                         (self.EXPIRE, f"{self.EXPIRE}    public: true\n"), (self.EXPIRE, "")):
            with self.subTest(new):
                self._assert_ci_refused(self._mutated_job(old, new, RELEASE_JOB), "exactly this artifacts")

    def test_mutation_other_default_tags_are_refused(self):
        for new in ("  tags:\n    - dind\n", f"{self.TAGS}    - dind\n", "  tags: []\n", "  tags: docker\n"):
            with self.subTest(new):
                self._assert_ci_refused(self._in_file(self.TAGS, new), "default.tags must be exactly")

    def test_mutation_another_default_interruptible_is_refused(self):
        for new in ("  interruptible: false\n", "  interruptible: 1\n", '  interruptible: "true"\n', "  interruptible:\n"):
            with self.subTest(new):
                self._assert_ci_refused(self._in_file(self.INTERRUPTIBLE, new), "default.interruptible must be exactly true")


class TestCiReleaseGateRunnerTag(_CiMutations):
    """T810 (SEC-T741-17, plan-159): the three tag jobs run on the dedicated runner, and nothing else names its tag.
    Only a tag pipeline proves the routing; these pin the file that GitLab reads."""

    TAG_LINE = '  tags: ["release-gate"]\n'
    TAG_JOBS = (RELEASE_GATE_JOB, DRIFT_GATE_JOB, RELEASE_JOB)
    UNIT_TAGS = "  tags:\n    - dind"
    DEFAULT_TAGS_TEXT = "  tags:\n    - docker\n"
    BRANCH_RULES = "  script: [a]\n  rules:\n    - if: $CI_COMMIT_BRANCH\n"

    def test_exactly_the_three_tag_jobs_carry_the_tag(self):
        ci = yaml.safe_load(self.ci)
        carriers = sorted(name for name, job in ci.items() if isinstance(job, dict) and RELEASE_GATE_TAG in strings_in(job.get("tags")))
        self.assertEqual(carriers, sorted(self.TAG_JOBS))
        self.assertEqual(ci["default"]["tags"], DEFAULT_TAGS)
        self.assertEqual(runner_tag_problems(ci), [])

    def test_mutation_a_tag_job_without_the_tag_is_refused(self):
        for job in self.TAG_JOBS:
            with self.subTest(job=job, form="dropped"):
                bad = self._mutated_job(self.TAG_LINE, "", job)
                self._assert_ci_refused(bad, "exactly the keys")
                self._assert_ci_refused(bad, "exactly this tags")
            for new in ('  tags: ["docker"]\n', "  tags: []\n", '  tags: ["release-gate-x"]\n'):
                with self.subTest(job=job, new=new):
                    self._assert_ci_refused(self._mutated_job(self.TAG_LINE, new, job), "exactly this tags")

    def test_mutation_a_tag_job_with_an_extra_tag_is_refused(self):
        for job in self.TAG_JOBS:
            for new in ('  tags: ["release-gate", "docker"]\n', '  tags: ["dind", "release-gate"]\n',
                        "  tags:\n    - release-gate\n    - release-gate\n", "  tags: release-gate\n"):
                with self.subTest(job=job, new=new):
                    self._assert_ci_refused(self._mutated_job(self.TAG_LINE, new, job), "exactly this tags")

    def test_mutation_a_branch_job_with_the_tag_is_refused(self):
        forms = {
            "unit-tests, a second tag": self._mutated_job(self.UNIT_TAGS, "  tags:\n    - release-gate\n    - dind", "unit-tests"),
            "unit-tests, only the tag": self._mutated_job(self.UNIT_TAGS, "  tags:\n    - release-gate", "unit-tests"),
            "markdown-links, an added tags": self._mutated_job("  stage: lint\n", "  stage: lint\n" + self.TAG_LINE, "markdown-links"),
            "a hidden job": self.ci + "\n.gate-runner:\n" + self.TAG_LINE,
            "a branch job added": self.ci + "\nlater-job:\n" + self.TAG_LINE + self.BRANCH_RULES,
            "default": self._in_file(self.DEFAULT_TAGS_TEXT, self.DEFAULT_TAGS_TEXT + "    - release-gate\n"),
            "a variable holding it": self._mutated_job(self.UNIT_TAGS, "  tags:\n    - $GATE\n    - dind", "unit-tests")
                                     .replace("    DOCKER_HOST:", "    GATE: release-gate\n    DOCKER_HOST:", 1),
        }
        for name, bad in forms.items():
            with self.subTest(name):
                self._assert_ci_refused(bad, "names release-gate: only the three tag jobs may")

    def test_mutation_a_variable_in_another_jobs_tags_is_refused(self):
        for new in ("  tags:\n    - $RUNNER_TAG", "  tags:\n    - ${RUNNER_TAG}", "  tags:\n    - dind-$X"):
            with self.subTest(new):
                self._assert_ci_refused(self._mutated_job(self.UNIT_TAGS, new, "unit-tests"), "a variable in tags is refused")

    def test_mutation_extending_a_tag_job_is_refused(self):
        for extends in ("release", '["release-docs-gate"]', '[".base", "main-develop-drift-gate"]'):
            with self.subTest(extends):
                bad = self.ci + f"\nlater-job:\n  extends: {extends}\n" + self.BRANCH_RULES
                self._assert_ci_refused(bad, "extends a tag job and would inherit its runner tag")


class TestCiFilePin(_CiMutations):
    """T741 (SEC-T741-03): what reaches the pinned jobs from the file level, or through artifacts in a tag pipeline."""

    UNIT = "unit-tests"
    BRANCH_RULE = "    - if: $CI_COMMIT_BRANCH\n"

    def test_mutation_a_refused_top_level_key_is_refused(self):
        values = {"include": "include: ci/x.yml\n", "workflow": "workflow:\n  rules:\n    - when: always\n",
                  "spec": "spec:\n  inputs:\n    a:\n      default: b\n", "image": "image: evil:latest\n",
                  "services": "services:\n  - redis:7\n", "cache": "cache:\n  paths: [x]\n",
                  "before_script": "before_script:\n  - exit 0\n", "after_script": "after_script:\n  - echo done\n"}
        self.assertEqual(set(values), set(REFUSED_TOP_LEVEL))
        for key, text in values.items():
            with self.subTest(key):
                bad = text + self.ci
                self.assertIn(key, yaml.safe_load(bad))
                self._assert_ci_refused(bad, f"the top-level key {key} is refused")

    def test_mutation_a_file_that_is_not_one_plain_document_is_refused(self):
        spec_header = "spec:\n  inputs:\n    a:\n      default: b\n---\n" + self.ci
        self._assert_ci_refused(spec_header, "does not load as one plain document")
        reference = self._in_job(self.STAGE, f"{self.STAGE}  allow_failure: !reference [.x, y]\n")
        self._assert_ci_refused(reference, "does not load as one plain document")
        for text in ("", "- a\n"):
            with self.subTest(text):
                self.assertEqual(ci_pin_problems(text),
                                 ["the CI file does not load as one plain document: it is not a mapping"])

    def test_mutation_the_top_level_variables_are_refused(self):
        line = '  GIT_DEPTH: "20"\n'
        for new in (f"{line}  PYTHONPATH: x\n", '  GIT_DEPTH: "1"\n'):
            with self.subTest(new):
                self._assert_ci_refused(self._in_file(line, new), "the top-level variables must be exactly")

    def test_mutation_the_stages_are_refused(self):
        old = "  - wiki-sync\n  - release\n"
        for new in ("  - release\n  - wiki-sync\n", f"{old}  - later\n", "  - wiki-sync\n"):
            with self.subTest(new):
                self._assert_ci_refused(self._in_file(old, new), "the stages must be exactly")

    def test_mutation_another_key_in_default_is_refused(self):
        old = "  interruptible: true\n"
        # T931: default now holds hooks, so a second `hooks:` would be a duplicate key; it is refused by the loader
        # (SEC-T918-04), and another hooks value by the exact pin below (test_mutation_other_default_hooks_are_refused)
        for new in (f"{old}  after_script:\n    - echo done\n", f"{old}  retry: 2\n", ""):
            with self.subTest(new):
                self._assert_ci_refused(self._in_file(old, new), "default must hold exactly")

    def test_mutation_a_job_that_could_run_on_a_tag_is_refused(self):
        tag_rule = "    - if: $CI_COMMIT_TAG\n"
        for name, new in (("a tag rule", tag_rule), ("a rule beside the others", f"{self.BRANCH_RULE}{tag_rule}"),
                          ("no if", "    - when: always\n"),
                          ("the if is widened", "    - if: $CI_COMMIT_BRANCH || $CI_COMMIT_TAG\n")):
            with self.subTest(name):
                bad = self._mutated_job(self.BRANCH_RULE, new, self.UNIT)
                self._assert_ci_refused(bad, "could run in a tag pipeline")

    def test_mutation_a_job_without_rules_is_refused_whatever_it_does(self):
        """SEC-T741-11, -15. GitLab's dry run on a tag runs the `pages` forms and the plain job, and shows no artifacts
        key on them: this route cannot be seen by asking what a job makes."""
        for name, text in (("artifacts", "x:\n  script: [a]\n  artifacts:\n    paths: [scripts/]\n"),
                           ("pages publish", "x:\n  script: [a]\n  pages:\n    publish: scripts\n"),
                           ("pages true", "x:\n  script: [a]\n  pages: true\n"),
                           ("named pages", "pages:\n  script: [a]\n  publish: scripts\n"),
                           ("nothing at all", "x:\n  script: [a]\n"),
                           ("only", "x:\n  script: [a]\n  only: [tags]\n"),
                           ("extends", "x:\n  script: [a]\n  extends: .y\n")):
            with self.subTest(name):
                self.assertEqual(yaml.safe_load(text).keys() & set(REFUSED_TOP_LEVEL), set())
                self._assert_ci_refused(text + self.ci, "could run in a tag pipeline")

    def test_a_job_that_cannot_run_on_a_tag_is_left_alone(self):
        """Control: the rule is about where a job runs, so `pages` and `artifacts` are free on a branch."""
        rules = "  rules:\n    - if: $CI_COMMIT_BRANCH\n"
        for extra in ("", "  pages: true\n", "  artifacts:\n    paths: [x]\n", "  extends: .y\n"):
            with self.subTest(extra):
                self.assertEqual(ci_pin_problems(f"x:\n  script: [a]\n{extra}{rules}{self.ci}"), [])

    def test_a_hidden_job_is_left_alone_but_its_variables_are_not(self):
        """Control: a hidden job does not run, and a job that extends it needs its own rules."""
        self.assertEqual(ci_pin_problems(".y:\n  artifacts:\n    paths: [x]\n" + self.ci), [])
        self._assert_ci_refused(".y:\n  variables: {CI_COMMIT_BRANCH: y}\n" + self.ci, "the variable CI_COMMIT_BRANCH")


# The day the end-of-life table in eol_problems_of was last reviewed (T976; written 2026-10-22). SEC-T904-03: eol_problems_of
# holds the table; eol_image_problems only parses the pipeline's images and calls it. The .gitlab-ci.yml header names the same.
EOL_TABLE_DATE = dt.date(2026, 12, 12)
MAX_REVIEW_AGE_DAYS = 120


def review_problems(ci_text: str, today: dt.date) -> list[str]:
    """The pipeline must say when its images were last reviewed, and that date must be recent and not before the table."""
    match = re.search(r"^# ci_images_reviewed_on: (\d{4}-\d{2}-\d{2})", ci_text, re.M)
    if not match:
        return ["no `# ci_images_reviewed_on: YYYY-MM-DD` line in .gitlab-ci.yml"]
    reviewed = dt.date.fromisoformat(match.group(1))
    out = []
    if (today - reviewed).days > MAX_REVIEW_AGE_DAYS:
        out.append(f"images last reviewed {reviewed}, more than {MAX_REVIEW_AGE_DAYS} days ago: re-check the digests and "
                   f"the end-of-life table in eol_problems_of, then update both dates")
    if reviewed < EOL_TABLE_DATE:
        out.append("ci_images_reviewed_on is older than the end-of-life table")
    if reviewed > today:
        out.append("ci_images_reviewed_on is in the future")
    return out


class TestCiImages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ci = CI_YML.read_text(encoding="utf-8")

    def test_no_image_is_end_of_life_and_every_image_has_a_digest(self):
        self.assertEqual(eol_image_problems(self.ci), [])

    def test_the_review_date_is_present_and_fresh(self):
        self.assertEqual(review_problems(self.ci, dt.date.today()), [])

    def test_mutation_a_stale_missing_or_future_review_date_is_detected(self):
        # The date under test is the one in the file, so bumping it needs no edit here (T765).
        reviewed = dt.date.fromisoformat(re.search(r"^# ci_images_reviewed_on: (\S+)", self.ci, re.M).group(1))
        self.assertEqual(review_problems(self.ci, reviewed + dt.timedelta(days=120)), [])
        self.assertTrue(review_problems(self.ci, reviewed + dt.timedelta(days=121)))
        self.assertTrue(review_problems(self.ci.replace("ci_images_reviewed_on", "reviewed"), reviewed))
        self.assertTrue(review_problems(self.ci, reviewed - dt.timedelta(days=1)))
        self.assertTrue(review_problems(self.ci.replace(f"{reviewed}   (tests", "2026-01-01   (tests"), reviewed))

    def test_the_bases_are_the_two_supported_lines(self):
        names = {image.split("@")[0] for _, image in ci_images(self.ci)}
        # T976: the node tag names its Alpine branch, because `24-alpine` itself moved to Alpine 3.25 (no nodejs 24 apk there)
        self.assertEqual(names, {"node:24-alpine3.24", "python:3.12-alpine"})

    def test_mutation_the_old_images_are_detected(self):
        bad = self.ci.replace("node:24-alpine", "node:20-alpine")
        self.assertTrue(any("Node 20" in p for p in eol_image_problems(bad)))
        bad = self.ci.replace("python:3.12-alpine@", "alpine:3.20@", 1)
        self.assertTrue(any("Alpine 3.20" in p for p in eol_image_problems(bad)))
        bad = self.ci.replace("node:24-alpine", "node:23-alpine")
        self.assertTrue(any("Node 23" in p for p in eol_image_problems(bad)))

    def test_mutation_an_image_without_digest_is_detected(self):
        bad = re.sub(r"(image: node:24-alpine3\.24)@sha256:[0-9a-f]{64}", r"\1", self.ci)
        self.assertNotEqual(bad, self.ci, "the mutation must change the file")
        self.assertTrue(any("no digest" in p for p in eol_image_problems(bad)))


if __name__ == "__main__":
    unittest.main()


def gate_lines(ci: dict) -> list[tuple[str, str]]:
    """(job, line) for every before_script and script line of the two gates."""
    return [(name, line) for name in (RELEASE_GATE_JOB, DRIFT_GATE_JOB)
            for field in ("before_script", "script") for line in ci[name][field]]


CA_PYTHON_JOB = "ca-chain-check-python"
CA_PYTHON_APK = "apk add --no-cache 'openssl~=3.5' 'git~=2.54'"
# T914 (SEC-T912-01..04, plan-203): exact-line allowlist. Every line of before_script, script and after_script of the two
# CA jobs that holds `apk`, `$`, a backtick or `eval` must equal one of these lines, character for character. The
# drift gate's `$` lines are legitimate (the CA guard and the two fetches, T919; the removal of the temp dir; the tag
# name) and are pinned like its apk line.
APK_REQUIRED = {CA_PYTHON_JOB: CA_PYTHON_APK, DRIFT_GATE_JOB: DRIFT_GATE_APK}
# T919 adds the CA guard and the two fetches, whose `$` is the pinned CA file (expanded by the job shell).
APK_PERMITTED = {CA_PYTHON_JOB: (CA_PYTHON_APK,),
                 DRIFT_GATE_JOB: (DRIFT_GATE_APK, DRIFT_GATE_CA_GUARD, DRIFT_GATE_CA_CHECK, *DRIFT_GATE_FETCHES,
                                  DRIFT_GATE_REMOVE, DRIFT_GATE_TREE)}  # T931 adds the CA-pin check
APK_FIELDS = ("before_script", "script", "after_script")
APK_TRIGGERS = ("apk", "$", "`", "eval")


def apk_trigger(line: str) -> bool:
    """True when the raw line, or the line with quotes, backslashes and line breaks removed, holds a trigger token."""
    bare = re.sub(r"['\"\\\r\n]", "", line)
    return any(token in text for text in (line, bare) for token in APK_TRIGGERS)


def apk_allowlist_problems(name: str, job: object) -> list[str]:
    """T914: the problems of one job under the exact-line allowlist (no scan of the line, so no quoting form can hide)."""
    if not isinstance(job, dict):
        return [f"{name}: not a mapping"]
    problems = []
    if "extends" in job:  # SEC-T912-03: lines of another job cannot be judged here, so the key is refused
        problems.append(f"{name}: `extends:` is refused, it can add lines this check does not see (SEC-T912-03)")
    for field in APK_FIELDS:
        if field not in job:
            continue
        lines = job[field]
        if not isinstance(lines, list) or not all(isinstance(line, str) for line in lines):
            problems.append(f"{name}: {field} is not a list of strings (SEC-T912-01)")
            continue
        problems += [f"{name}: {field} line not on the allowlist: {line!r} (SEC-T912-02/-03)" for line in lines
                     if apk_trigger(line) and line not in APK_PERMITTED[name]]
    flat = [line for field in APK_FIELDS if isinstance(job.get(field), list) for line in job[field]]
    if flat.count(APK_REQUIRED[name]) != 1 and not any("is not a list" in p for p in problems):
        problems.append(f"{name}: the apk line {APK_REQUIRED[name]!r} must appear exactly once")
    return problems


def ca_job_pairing_problems(ci: dict) -> list[str]:
    """SEC-T885-04: the drift gate runs the CA lines of ca-chain-check-python, so both jobs need the same image and the
    same ordered `apk add` argument list (SEC-T891-01); otherwise the check would prove a different store or tool.
    T914 (plan-203): the apk lines are an exact-line allowlist (see APK_PERMITTED), not a denylist; SEC-T912-03: the
    top-level `default:` may not carry before_script, script or after_script (an after_script there would be injected)."""
    mr, gate = ci.get(CA_PYTHON_JOB, {}), ci.get(DRIFT_GATE_JOB, {})
    problems = []
    if not mr.get("image") or mr.get("image") != gate.get("image"):
        problems.append(f"{DRIFT_GATE_JOB} image {gate.get('image')!r} != {CA_PYTHON_JOB} image {mr.get('image')!r}")
    default = ci.get("default", {})
    # T931: the one hooks value allowed is DEFAULT_HOOKS, which installs nothing (SEC-T920-03)
    if not isinstance(default, dict) or any(key in default for key in APK_FIELDS) or \
            default.get("hooks", DEFAULT_HOOKS) != DEFAULT_HOOKS:
        problems.append("`default:` is not a mapping or carries a script field or hooks that would reach the two CA jobs (SEC-T912-03)")
    if unwrapped(DRIFT_GATE_APK) != shlex.split(CA_PYTHON_APK):
        problems.append("the pinned apk lines of the two jobs differ in their argument lists")
    for name in (CA_PYTHON_JOB, DRIFT_GATE_JOB):
        problems += apk_allowlist_problems(name, ci.get(name))
    return problems


# T917 (SEC-T915-01, -02, -03, plan-205): an exact pin of ca-chain-check-python, kept apart from PINNED_JOBS (that loop
# also sets the tag-job rules; this job has no tag). The key set is the whole allowlist of the job, so a hooks, run,
# variables or after_script key is refused. before_script and script are compared in order, so the one apk line keeps
# its place: after the store copy and the --ca-release floor, before the live-store checks. Its rules and needs are
# pinned too, so no tag pipeline can start it. The image is checked against PINNED_IMAGE, as for the gates.
CA_PYTHON_KEYS = frozenset({"stage", "image", "needs", "before_script", "script", "rules"})
CA_PYTHON_EXACT = {
    "stage": "verify",
    "needs": [],
    "rules": [{"if": '$CI_PIPELINE_SOURCE == "merge_request_event"'}, {"if": "$CI_COMMIT_BRANCH"}],
    "before_script": [
        "mkdir /tmp/ca-shipped && cp -L /etc/ssl/cert.pem /tmp/ca-shipped/cert.pem && cp -RL /etc/ssl/certs /tmp/ca-shipped/certs",
        "sh scripts/check-ca-chains.sh --ca-release",
        CA_PYTHON_APK,
    ],
    "script": [
        "(cd tests/fixtures/ca-chains && sha256sum -c SHA256SUMS)",
        "sh scripts/check-ca-chains.sh --ca-release",
        "sha256sum /tmp/ca-shipped/cert.pem /etc/ssl/cert.pem",
        "sh scripts/check-ca-chains.sh --cafile /tmp/ca-shipped/cert.pem tests/fixtures/ca-chains",
        "sh scripts/check-ca-chains.sh --capath /tmp/ca-shipped/certs tests/fixtures/ca-chains",
        "sh scripts/check-ca-chains.sh --cafile /etc/ssl/cert.pem tests/fixtures/ca-chains",
        "sh scripts/check-ca-chains.sh --capath /etc/ssl/certs tests/fixtures/ca-chains",
    ],
}


def ca_python_job_problems(job: object) -> list[str]:
    """T917: the exact pin of ca-chain-check-python, as pinned_job_problems is for the gates. Parsed values only."""
    if not isinstance(job, dict):
        return [f"{CA_PYTHON_JOB} is not a job"]
    problems = []
    if set(job) != CA_PYTHON_KEYS:
        problems.append(f"{CA_PYTHON_JOB} must have exactly the keys {sorted(CA_PYTHON_KEYS)}, not {sorted(map(str, job))}")
    for field, wanted in CA_PYTHON_EXACT.items():
        if job.get(field) != wanted:
            problems.append(f"{CA_PYTHON_JOB} must have exactly this {field}: {wanted!r}")
    image = job.get("image")
    if not (isinstance(image, str) and PINNED_IMAGE.fullmatch(image)):
        problems.append(f"{CA_PYTHON_JOB} must have an image string matching {PINNED_IMAGE.pattern}, not {image!r}")
    return problems


def unwrapped(line: str) -> list[str]:
    """The command a gate line runs, without the allowlist wrapper and its --keep options."""
    words = shlex.split(line)
    if words[:3] == ["python3", "-I", "scripts/run-allowlisted.py"]:
        words = words[words.index("--") + 1:]
    return words


def isolated_job_lines(ci: dict) -> list[tuple[str, str]]:
    """(job, line) for every before_script and script line of the two gates and of the token-holding release job."""
    return gate_lines(ci) + [(RELEASE_JOB, line) for field in ("before_script", "script")
                             for line in ci[RELEASE_JOB][field]]


def python_child_problems(ci: dict) -> list[str]:
    """SEC-T751-07: every Python child of the two gates runs with -I, so a committed scripts/markdown_it/ or a root pip/
    cannot shadow the real module. The wrapper itself already runs with -I. T887 (SEC-T885-03): the release job too."""
    return [f"{job}: a Python child without -I: {line} (SEC-T751-07, SEC-T885-03)" for job, line in isolated_job_lines(ci)
            if (words := unwrapped(line)) and words[0].startswith("python") and words[1:2] != ["-I"]]


VERSION_CHECK_CALL = re.compile(r"subprocess\.run\(\s*\[sys\.executable, \"-I\", str\(script\)\]")


class TestCiT884GateHardening(_CiMutations):
    """T884 (plan-184, batch V): SEC-T751-01, SEC-T751-07, SEC-T811-03 and SEC-T768-04. No merge request pipeline runs
    the tag jobs, so these pin the file; the first tag pipeline after this change is the runtime proof."""

    REMOVE = f"    - {DRIFT_GATE_REMOVE}\n"
    CA_RELEASE = f"    - {CA_RELEASE_CHECK}\n"
    BRANCH_RULES = "  script: [a]\n  rules:\n    - if: $CI_COMMIT_BRANCH\n"

    def test_the_pipeline_as_it_is_passes(self):
        self.assertEqual(ci_pin_problems(self.ci), [])
        self.assertEqual(python_child_problems(yaml.safe_load(self.ci)), [])

    # SEC-T751-01
    def test_the_drift_gate_removes_the_credential_right_after_the_last_fetch(self):
        script = yaml.safe_load(self.ci)[DRIFT_GATE_JOB]["script"]
        self.assertEqual(script.index(DRIFT_GATE_REMOVE), script.index(DRIFT_GATE_FETCHES[-1]) + 1)
        self.assertNotIn("--keep", " ".join(script[script.index(DRIFT_GATE_REMOVE):]))

    def test_mutation_another_form_or_place_of_the_drift_gate_removal_is_refused(self):
        last_fetch = f"    - {DRIFT_GATE_FETCHES[-1]}\n"
        for name, old, new in (("dropped", self.REMOVE, ""),
                               ("only a comment", self.REMOVE, f"    # {DRIFT_GATE_REMOVE}\n"),
                               ("softened", self.REMOVE, self.REMOVE.replace("\n", " || true\n")),
                               ("another path", self.REMOVE, '    - rm -rf "${CI_PROJECT_DIR}.tmp/x"\n')):
            with self.subTest(name):
                self._assert_ci_refused(self._mutated_job(old, new, DRIFT_GATE_JOB), "does not run the gate")
        moved = self._in_job(self.REMOVE, "", DRIFT_GATE_JOB)
        self.assertEqual(moved.count(last_fetch), 1)
        self._assert_ci_refused(moved.replace(last_fetch, self.REMOVE + last_fetch), "does not run the gate")

    def test_the_drift_gate_removal_leaves_local_git_working_in_a_shell(self):
        """Synthetic layout of GitLab Runner 19.5.3 (shells/abstract.go): .git/config includes the external config in
        $CI_PROJECT_DIR.tmp. After the removal the file is gone and local git still runs (git skips a missing include)."""
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            subprocess.run(["git", "init", "-q", str(project)], check=True, timeout=60)
            ext = Path(f"{project}.tmp") / ".gitlab-runner.ext.conf"
            ext.parent.mkdir()
            ext.write_text('[url "https://gitlab-ci-token:synthetic@example.invalid/"]\n'
                           '\tinsteadOf = https://example.invalid/\n', encoding="utf-8")
            subprocess.run(["git", "config", "--file", ".git/config", "include.path", str(ext)], cwd=project, check=True, timeout=60)
            env = {"PATH": "/usr/bin:/bin", "CI_PROJECT_DIR": str(project), "HOME": tmp, "GIT_CONFIG_NOSYSTEM": "1"}
            for _ in range(2):
                run = subprocess.run(["sh", "-ec", f"{DRIFT_GATE_REMOVE}; git rev-parse --git-dir"], cwd=project, env=env,
                                     capture_output=True, text=True, timeout=60, check=False)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertFalse(ext.parent.exists())

    # SEC-T751-07
    def test_mutation_a_python_child_without_isolation_is_refused(self):
        ci = yaml.safe_load(self.ci)
        children = [(job, line) for job, line in gate_lines(ci) if unwrapped(line)[0] == "python3"]
        self.assertEqual(len(children), 4)  # pip, the docs gate, the drift script, the tree script
        for job, line in children:
            with self.subTest(line=line):
                bad = yaml.safe_load(self.ci)
                field = "before_script" if line in bad[job]["before_script"] else "script"
                bad[job][field] = [x.replace("-- python3 -I ", "-- python3 ") if x == line else x for x in bad[job][field]]
                self.assertNotEqual(bad, ci)
                self.assertTrue(python_child_problems(bad))
                self.assertTrue(pinned_job_problems(job, bad[job]))

    # SEC-T885-03
    def test_mutation_the_release_command_without_isolation_is_refused(self):
        ci = yaml.safe_load(self.ci)
        self.assertIn(RELEASE_COMMAND, ci[RELEASE_JOB]["script"])
        self.assertEqual(unwrapped(RELEASE_COMMAND)[:3], ["python3", "-I", "scripts/publish-release.py"])
        for name, new in (("no -I", RELEASE_COMMAND.replace("python3 -I ", "python3 ")),
                          ("-I after the script", RELEASE_COMMAND.replace("python3 -I scripts/publish-release.py",
                                                                          "python3 scripts/publish-release.py -I")),
                          ("python3.12 without -I", RELEASE_COMMAND.replace("python3 -I ", "python3.12 "))):
            with self.subTest(name):
                bad = yaml.safe_load(self.ci)
                bad[RELEASE_JOB]["script"] = [new if x == RELEASE_COMMAND else x for x in bad[RELEASE_JOB]["script"]]
                self.assertNotEqual(bad, ci)
                self.assertTrue(python_child_problems(bad))
                self.assertTrue(pinned_job_problems(RELEASE_JOB, bad[RELEASE_JOB]))

    def test_the_version_check_runs_isolated_and_no_child_imports_a_sibling(self):
        import ast
        gate = (ROOT / "scripts/verify-release-docs.py").read_text(encoding="utf-8")
        self.assertRegex(gate, VERSION_CHECK_CALL)
        self.assertNotRegex(gate.replace('sys.executable, "-I", str(script)', "sys.executable, str(script)"),
                            VERSION_CHECK_CALL)  # mutation: the old call is refused
        siblings = {p.stem.replace("-", "_") for p in (ROOT / "scripts").glob("*.py")} | {
            p.name for p in (ROOT / "scripts").iterdir() if p.is_dir()}
        for script in ("verify-release-docs.py", "check-version-consistency.py", "check-main-develop-drift.py",
                       "check-release-tag-tree.py", "run-allowlisted.py", "publish-release.py"):
            tree = ast.parse((ROOT / "scripts" / script).read_text(encoding="utf-8"))
            imported = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
            imported |= {node.module.split(".")[0] for node in ast.walk(tree)
                         if isinstance(node, ast.ImportFrom) and node.module and not node.level}
            self.assertFalse(any(isinstance(n, ast.ImportFrom) and n.level for n in ast.walk(tree)), script)
            self.assertEqual(imported & siblings, set(), script)  # -I drops scripts/ from sys.path

    # SEC-T811-03
    def test_mutation_a_route_around_the_runner_pin_is_refused(self):
        for name, job in (("trigger", "  trigger:\n    include: child.yml\n" + self.BRANCH_RULES),
                          ("hidden trigger", None),
                          ("inherit default false", "  inherit:\n    default: false\n" + self.BRANCH_RULES),
                          ("inherit list without tags", "  inherit:\n    default: [image]\n" + self.BRANCH_RULES),
                          ("empty tags", "  tags: []\n" + self.BRANCH_RULES),
                          ("empty tag", '  tags: [""]\n' + self.BRANCH_RULES),
                          ("tags as a string", "  tags: docker\n" + self.BRANCH_RULES),
                          ("tags as a mapping", "  tags: {a: b}\n" + self.BRANCH_RULES)):
            with self.subTest(name):
                bad = (self.ci + "\n.hidden:\n  trigger:\n    include: child.yml\n" if job is None
                       else self.ci + f"\nlater-job:\n{job}")
                self._assert_ci_refused(bad, "SEC-T811-03")

    def test_mutation_inherit_or_trigger_on_a_tag_job_is_refused(self):
        for key in ("  inherit:\n    default: false\n", "  trigger:\n    include: child.yml\n"):
            with self.subTest(key):
                self._assert_ci_refused(self._in_job("  stage: release\n", "  stage: release\n" + key, RELEASE_JOB),
                                        "SEC-T811-03")

    def test_a_job_with_literal_tags_is_left_alone(self):
        bad = self.ci + "\nlater-job:\n  tags: [dind]\n" + self.BRANCH_RULES
        self.assertEqual(ci_pin_problems(bad), [])

    # SEC-T768-04
    def test_the_drift_gate_runs_the_ca_checks_of_the_python_mr_job_before_the_fetches(self):
        ci = yaml.safe_load(self.ci)
        mr = [line for line in ci["ca-chain-check-python"]["before_script"] + ci["ca-chain-check-python"]["script"]
              if line.startswith("sh scripts/check-ca-chains.sh")]
        gate = ci[DRIFT_GATE_JOB]["before_script"]
        self.assertEqual(sorted(" ".join(unwrapped(line)) for line in gate if "check-ca-chains.sh" in line), sorted(mr))
        self.assertLess(gate.index(DRIFT_GATE_CA_BEFORE_APK[-1]), gate.index(DRIFT_GATE_APK))
        self.assertIn(CA_RELEASE_CHECK, ci[RELEASE_GATE_JOB]["before_script"][:2])
        self.assertEqual(ci[RELEASE_JOB]["script"][0], CA_RELEASE_CHECK)
        for job in PINNED_JOBS:
            text = re.search(rf"(?ms)^{re.escape(job)}:\n.*?(?=^\S|\Z)", self.ci)[0]
            self.assertNotRegex(text, r"set -x|set -o xtrace", job)
        for line in [*DRIFT_GATE_CA_BEFORE_APK, *DRIFT_GATE_CA_AFTER_APK]:
            self.assertNotIn("$", line)  # no variable is expanded, let alone printed

    # SEC-T885-04
    def test_the_drift_gate_and_the_python_ca_job_share_the_image_and_the_openssl_constraint(self):
        ci = yaml.safe_load(self.ci)
        self.assertEqual(ca_job_pairing_problems(ci), [])
        self.assertEqual(ci[DRIFT_GATE_JOB]["image"], ci["ca-chain-check-python"]["image"])

    def test_mutation_a_different_image_or_openssl_constraint_is_refused(self):
        def mutated(job, edit):
            ci = copy.deepcopy(yaml.safe_load(self.ci))
            edit(ci[job])
            return ci
        def set_image(job):
            job["image"] = job["image"].replace("3.12-alpine", "3.13-alpine")
        def set_openssl(job):
            job["before_script"] = [line.replace("openssl~=3.5", "openssl~=3.4") for line in job["before_script"]]
        def drop_openssl(job):
            job["before_script"] = [line.replace("'openssl~=3.5' ", "") for line in job["before_script"]]
        def set_git(job):
            job["before_script"] = [line.replace("git~=2.54", "git~=2.53") for line in job["before_script"]]
        def add_pkg(job):
            job["before_script"] = [line.replace("'git~=2.54'", "'git~=2.54' 'curl~=8'") for line in job["before_script"]]
        def drop_git(job):
            job["before_script"] = [line.replace(" 'git~=2.54'", "") for line in job["before_script"]]
        def reorder(job):
            job["before_script"] = [line.replace("'openssl~=3.5' 'git~=2.54'", "'git~=2.54' 'openssl~=3.5'") for line in job["before_script"]]
        def extra_line(text):
            def edit(job):
                job["before_script"] = [*job["before_script"], text]
            return edit
        def in_after_script(text):
            def edit(job):
                job["after_script"] = [*job.get("after_script", []), text]
            return edit
        for name, job, edit in (("drift gate image", DRIFT_GATE_JOB, set_image),
                                ("python job image", "ca-chain-check-python", set_image),
                                ("drift gate openssl", DRIFT_GATE_JOB, set_openssl),
                                ("python job openssl", "ca-chain-check-python", set_openssl),
                                ("drift gate without openssl", DRIFT_GATE_JOB, drop_openssl),
                                ("drift gate git constraint", DRIFT_GATE_JOB, set_git),
                                ("drift gate extra package", DRIFT_GATE_JOB, add_pkg),
                                ("drift gate dropped package", DRIFT_GATE_JOB, drop_git),
                                ("drift gate reordered", DRIFT_GATE_JOB, reorder),
                                ("python job git constraint", "ca-chain-check-python", set_git),
                                ("python job extra package", "ca-chain-check-python", add_pkg),
                                ("python job dropped package", "ca-chain-check-python", drop_git),
                                ("python job reordered", "ca-chain-check-python", reorder),
                                ("drift gate apk with option before add", DRIFT_GATE_JOB, extra_line("apk --no-cache add x")),
                                ("python job apk with option before add", "ca-chain-check-python", extra_line("apk --no-cache add x")),
                                ("drift gate apk in sh -c", DRIFT_GATE_JOB, extra_line("sh -c 'apk add x'")),
                                ("python job apk in sh -c", "ca-chain-check-python", extra_line("sh -c 'apk add x'")),
                                ("drift gate apk after env", DRIFT_GATE_JOB, extra_line("env X=1 apk add x")),
                                ("drift gate apk after command", DRIFT_GATE_JOB, extra_line("command apk add x")),
                                ("python job apk chained", "ca-chain-check-python", extra_line("true && apk add x")),
                                ("drift gate apk chained with semicolon", DRIFT_GATE_JOB, extra_line("apk add y; apk add x")),
                                ("drift gate empty-quote split apk", DRIFT_GATE_JOB, extra_line('ap""k add x')),
                                ("python job empty-quote split apk", "ca-chain-check-python", extra_line('ap""k add x')),
                                ("drift gate escape split apk", DRIFT_GATE_JOB, extra_line("a\\pk add x")),
                                ("python job escape split apk", "ca-chain-check-python", extra_line("a\\pk add x")),
                                ("drift gate variable program", DRIFT_GATE_JOB, extra_line("$PM add x")),
                                ("python job variable program", "ca-chain-check-python", extra_line("$PM add x")),
                                ("drift gate variable assigned then used", DRIFT_GATE_JOB, extra_line("PM=apk; $PM add x")),
                                ("drift gate braced variable program", DRIFT_GATE_JOB, extra_line("true && ${PM} add x")),
                                ("drift gate after_script install", DRIFT_GATE_JOB, in_after_script("apk add x")),
                                ("python job after_script install", "ca-chain-check-python", in_after_script("apk add x")),
                                ("drift gate after_script split install", DRIFT_GATE_JOB, in_after_script('ap""k add x')),
                                ("drift gate unquoted redirect", DRIFT_GATE_JOB, extra_line("apk add x > /tmp/y")),
                                ("python job unquoted redirect", "ca-chain-check-python", extra_line("apk add x > /tmp/y")),
                                ("drift gate unquoted input redirect", DRIFT_GATE_JOB, extra_line("apk add x < /tmp/y")),
                                # T914: forms of SEC-T912-01..04 that a denylist missed
                                ("drift gate stray apostrophe then redirect", DRIFT_GATE_JOB, extra_line("apk add x ' > /tmp/y")),
                                ("python job stray apostrophe then redirect", CA_PYTHON_JOB, extra_line("apk add x\" '; id")),
                                ("drift gate apk line plus redirect", DRIFT_GATE_JOB, extra_line(DRIFT_GATE_APK + " >/tmp/y")),
                                ("python job permitted line twice", CA_PYTHON_JOB, extra_line(CA_PYTHON_APK)),
                                ("python job permitted line removed", CA_PYTHON_JOB, lambda job: job.update(
                                    before_script=[l for l in job["before_script"] if l != CA_PYTHON_APK])),
                                ("drift gate eval", DRIFT_GATE_JOB, extra_line("eval x")),
                                ("drift gate split eval", DRIFT_GATE_JOB, extra_line("ev''al x")),
                                ("python job backtick", CA_PYTHON_JOB, extra_line("echo `id`")),
                                ("python job dollar echo", CA_PYTHON_JOB, extra_line("echo $HOME")),
                                ("drift gate line continuation apk", DRIFT_GATE_JOB, extra_line("ap\\\nk add x")),
                                ("drift gate variable program in script", DRIFT_GATE_JOB,
                                 lambda job: job.update(script=[*job["script"], "$PM add x"])),
                                ("python job variable program in script", CA_PYTHON_JOB,
                                 lambda job: job.update(script=[*job["script"], "${PM} add x"])),
                                ("drift gate before_script as a string", DRIFT_GATE_JOB, lambda job: job.update(before_script="apk add x")),
                                ("python job script as a string", CA_PYTHON_JOB, lambda job: job.update(script="apk add x")),
                                ("python job nested list", CA_PYTHON_JOB, lambda job: job.update(script=[*job["script"], ["apk add x"]])),
                                ("drift gate non-string item", DRIFT_GATE_JOB, lambda job: job.update(script=[*job["script"], 7])),
                                ("drift gate after_script null", DRIFT_GATE_JOB, lambda job: job.update(after_script=None)),
                                ("drift gate after_script string", DRIFT_GATE_JOB, lambda job: job.update(after_script="apk add x")),
                                ("drift gate extends", DRIFT_GATE_JOB, lambda job: job.update(extends=".base")),
                                ("python job extends", CA_PYTHON_JOB, lambda job: job.update(extends=[".base"]))):
            with self.subTest(name):
                self.assertNotEqual(ca_job_pairing_problems(mutated(job, edit)), [])

    def test_the_real_ci_has_no_other_line_with_a_trigger_token_in_the_two_jobs(self):
        """SEC-T912-04: the allowlist over-refuses only lines with `apk`, `$`, a backtick or `eval`; the real file's lines
        of that kind are exactly the pinned ones (the python job's apk line; the drift gate's apk, rm and tag lines)."""
        ci = yaml.safe_load(self.ci)
        for name, permitted in APK_PERMITTED.items():
            hits = [line for field in APK_FIELDS for line in ci[name].get(field, []) if apk_trigger(line)]
            self.assertEqual(sorted(hits), sorted(permitted), name)

    def test_a_quoted_comparison_operator_in_the_pinned_line_is_refused(self):
        """T914: the old test accepted `'git>=2.54'` when both jobs agreed; under an exact-line allowlist a changed
        constraint is refused even in both jobs, the edit is made in the pinned constants (and then in the file)."""
        ci = copy.deepcopy(yaml.safe_load(self.ci))
        for name in (DRIFT_GATE_JOB, CA_PYTHON_JOB):
            ci[name]["before_script"] = [line.replace("'git~=2.54'", "'git>=2.54'") for line in ci[name]["before_script"]]
        self.assertNotEqual(ca_job_pairing_problems(ci), [])

    def test_mutation_default_script_fields_and_hooks_are_refused(self):
        """SEC-T912-03: `default:` before_script/after_script/script and hooks would reach the two jobs."""
        for key, value in (("after_script", ["apk add x"]), ("before_script", ["true"]), ("script", ["true"]),
                           ("hooks", {"pre_get_sources_script": ["apk add x"]})):
            with self.subTest(key):
                ci = copy.deepcopy(yaml.safe_load(self.ci))
                ci["default"][key] = value
                self.assertNotEqual(ca_job_pairing_problems(ci), [])
        ci = copy.deepcopy(yaml.safe_load(self.ci))
        ci["default"] = ["x"]
        self.assertNotEqual(ca_job_pairing_problems(ci), [])

    def test_mutation_a_ca_check_dropped_or_moved_is_refused(self):
        spki_live = f"    - {DRIFT_GATE_CA_AFTER_APK[-2]}\n"
        first_fetch = f"    - {DRIFT_GATE_FETCHES[0]}\n"
        for name, job, old, new in (
                ("no release floor in the docs gate", RELEASE_GATE_JOB, self.CA_RELEASE, ""),
                ("no release floor in release", RELEASE_JOB, self.CA_RELEASE, ""),
                ("no SPKI check of the live store", DRIFT_GATE_JOB, spki_live, ""),
                ("the floor without the allowlist", DRIFT_GATE_JOB, f"    - {DRIFT_GATE_CA_BEFORE_APK[0]}\n{self.CA_RELEASE}",
                 f"    - {DRIFT_GATE_CA_BEFORE_APK[0]}\n    - sh scripts/check-ca-chains.sh --ca-release\n"),
                ("the live check after the fetches", DRIFT_GATE_JOB, None, None)):
            with self.subTest(name):
                if old is None:
                    bad = self._in_job(spki_live, "", job)
                    bad_lines = bad.split("\n")
                    index = bad_lines.index(first_fetch.rstrip("\n"))
                    bad = "\n".join(bad_lines[:index + 1] + [spki_live.rstrip("\n")] + bad_lines[index + 1:])
                    self._assert_ci_refused(bad, "exactly this before_script")
                else:
                    self._assert_ci_refused(self._mutated_job(old, new, job), job)


class TestCaPythonJobPin(_CiMutations):
    """T917 (plan-205, SEC-T915-01 to -04): the exact pin of ca-chain-check-python, and the drift gate's permitted lines
    pinned verbatim. Each mutation edits a parsed copy of the real file (or one text edit of it) and the pin must refuse."""

    def job_with(self, job: str, edit) -> dict:
        ci = copy.deepcopy(yaml.safe_load(self.ci))
        edit(ci[job])
        return ci[job]

    def _python_refused(self, edit, expected: str) -> None:
        problems = ca_python_job_problems(self.job_with(CA_PYTHON_JOB, edit))
        self.assertTrue(any(expected in problem for problem in problems), problems)

    def test_the_python_job_as_it_is_passes_its_pin(self):
        self.assertEqual(ca_python_job_problems(yaml.safe_load(self.ci)[CA_PYTHON_JOB]), [])
        self.assertEqual(ci_pin_problems(self.ci), [])

    def test_the_python_job_is_pinned_apart_from_the_gates(self):
        self.assertNotIn(CA_PYTHON_JOB, PINNED_JOBS)

    def test_mutation_a_hooks_key_on_the_python_job_is_refused(self):
        self._python_refused(lambda job: job.update(hooks={"pre_get_sources_script": ["exit 0"]}), "exactly the keys")
        bad = self._in_job("  stage: verify\n", "  stage: verify\n  hooks:\n    pre_get_sources_script: [exit 0]\n", CA_PYTHON_JOB)
        self._assert_ci_refused(bad, "exactly the keys")

    def test_mutation_an_added_after_script_on_the_python_job_is_refused(self):
        self._python_refused(lambda job: job.update(after_script=["echo done"]), "exactly the keys")
        self._python_refused(lambda job: job.update(after_script=[CA_PYTHON_APK]), "exactly the keys")
        bad = self._in_job("  rules:\n", "  after_script:\n    - echo done\n  rules:\n", CA_PYTHON_JOB)
        self._assert_ci_refused(bad, "exactly the keys")

    def test_mutation_another_key_on_the_python_job_is_refused(self):
        for key, value in (("variables", {"GIT_STRATEGY": "none"}), ("extends", ".base"), ("allow_failure", True)):
            with self.subTest(key):
                self._python_refused(lambda job, key=key, value=value: job.update({key: value}), "exactly the keys")

    def test_mutation_the_apk_line_moved_before_the_store_copy_is_refused(self):
        def move(job):
            job["before_script"] = [CA_PYTHON_APK, *[line for line in job["before_script"] if line != CA_PYTHON_APK]]
        self._python_refused(move, "must have exactly this before_script")

    def test_mutation_the_apk_line_moved_after_the_last_check_is_refused(self):
        def move(job):
            job["before_script"] = [line for line in job["before_script"] if line != CA_PYTHON_APK]
            job["script"] = [*job["script"], CA_PYTHON_APK]
        self._python_refused(move, "must have exactly this before_script")
        self._python_refused(move, "must have exactly this script")

    def test_mutation_a_repeated_apk_line_is_refused(self):
        self._python_refused(lambda job: job.update(before_script=[*job["before_script"], CA_PYTHON_APK]),
                             "must have exactly this before_script")
        bad = self._in_job(f"    - {CA_PYTHON_APK}\n", f"    - {CA_PYTHON_APK}\n" * 2, CA_PYTHON_JOB)
        self._assert_ci_refused(bad, "must have exactly this before_script")

    def test_mutation_a_changed_script_line_is_refused(self):
        cases = (("the fixture checksum made optional", lambda s: [f"{s[0]} || true", *s[1:]]),
                 ("the live capath check dropped", lambda s: s[:-1]),
                 ("the live store path changed", lambda s: [*s[:-1], s[-1].replace("/etc/ssl/certs", "/etc/ssl/cert")]),
                 ("the floor dropped from the script", lambda s: [s[0], *s[2:]]))
        for name, change in cases:
            with self.subTest(name):
                self._python_refused(lambda job, change=change: job.update(script=change(job["script"])),
                                     "must have exactly this script")
        bad = self._in_job("    - sh scripts/check-ca-chains.sh --capath /etc/ssl/certs tests/fixtures/ca-chains\n",
                           "    - sh scripts/check-ca-chains.sh --capath /etc/ssl/certs tests/fixtures/ca-chains || true\n",
                           CA_PYTHON_JOB)
        self._assert_ci_refused(bad, "must have exactly this script")

    def test_mutation_another_image_on_the_python_job_is_refused(self):
        self._python_refused(lambda job: job.update(image="python:3.13-alpine@sha256:" + "0" * 64), "must have an image string")
        self._python_refused(lambda job: job.update(image="python:3.12-alpine"), "must have an image string")

    def test_the_drift_gate_as_it_is_passes_its_pin(self):
        self.assertEqual(pinned_job_problems(DRIFT_GATE_JOB, yaml.safe_load(self.ci)[DRIFT_GATE_JOB]), [])

    def test_mutation_a_verbatim_move_of_the_drift_gate_removal_into_after_script_is_refused(self):
        def move(job):
            job["script"] = [line for line in job["script"] if line != DRIFT_GATE_REMOVE]
            job["after_script"] = [DRIFT_GATE_REMOVE]
        problems = pinned_job_problems(DRIFT_GATE_JOB, self.job_with(DRIFT_GATE_JOB, move))
        self.assertTrue(any("exactly the keys" in problem for problem in problems), problems)
        self.assertTrue(any("does not run the gate as pinned" in problem for problem in problems), problems)
        bad = self._in_job("  rules:\n", f"  after_script:\n    - {DRIFT_GATE_REMOVE}\n  rules:\n", DRIFT_GATE_JOB)
        self._assert_ci_refused(bad, "exactly the keys")

    def test_mutation_a_verbatim_duplicate_of_the_drift_gate_apk_line_is_refused(self):
        def repeat(job):
            index = job["before_script"].index(DRIFT_GATE_APK)
            job["before_script"] = [*job["before_script"][:index + 1], DRIFT_GATE_APK, *job["before_script"][index + 1:]]
        problems = pinned_job_problems(DRIFT_GATE_JOB, self.job_with(DRIFT_GATE_JOB, repeat))
        self.assertTrue(any("must have exactly this before_script" in problem for problem in problems), problems)
        bad = self._in_job(f"    - {DRIFT_GATE_APK}\n", f"    - {DRIFT_GATE_APK}\n" * 2, DRIFT_GATE_JOB)
        self._assert_ci_refused(bad, "must have exactly this before_script")

    def test_mutation_a_verbatim_apk_line_in_after_script_is_refused(self):
        problems = pinned_job_problems(DRIFT_GATE_JOB, self.job_with(
            DRIFT_GATE_JOB, lambda job: job.update(after_script=[DRIFT_GATE_APK])))
        self.assertTrue(any("exactly the keys" in problem for problem in problems), problems)


# T933/T979 (SEC-T932-02, SEC-T934-02): the git subcommands that reach the network, as a CLOSED set. T979 added the
# plumbing `fetch-pack`, `http-fetch`, `send-pack` and `http-push`. is_network_git_line and network_git_lines are
# tripwires over this set, not a proof that a line makes no network call. They do NOT match: a git alias defined
# outside the line (`git f origin`; network_git_lines, which reads argv words, misses `git -c alias.f=fetch f` too); a split, quoted or computed word (`g''it fetch`, `"$G" fetch`, `eval`); other plumbing or
# helpers not in the set (`upload-pack`, `remote-https`, `archive --remote`); a lazy fetch from a promisor remote by
# `checkout` or `log`; and any other program that reaches the network (curl, wget, python). In the three tag jobs the
# exact line pins (PINNED_JOBS, APK_PERMITTED) refuse such a line anyway. In the branch jobs (BRANCH_FETCH_JOBS) only
# the fetch lines are pinned, so a form outside this set added there passes; review of the CI file is the control.
NETWORK_GIT_SUBCOMMANDS = {"fetch", "pull", "push", "clone", "ls-remote", "remote", "submodule", "fetch-pack",
                           "http-fetch", "send-pack", "http-push"}


def network_git_lines(ci: dict) -> list[tuple[str, str]]:
    """(job, line) for every line of the three tag jobs that runs git with a network subcommand. Only literal argv
    words are read: a line that hides git behind a variable or `eval` is refused in the drift gate by APK_PERMITTED,
    and the other two tag jobs are pinned line by line in PINNED_JOBS. T979 (SEC-T934-02): git given by a path
    (`/usr/bin/git`) and the dashed form (`git-fetch`, also by a path) count too. A closed set: see
    NETWORK_GIT_SUBCOMMANDS for what it does not match."""
    found = []
    for job in PINNED_JOBS:
        for field in ("before_script", "script", "after_script"):
            for line in ci[job].get(field, []):
                names = [word.rsplit("/", 1)[-1] for word in unwrapped(line)]
                dashed = {name.removeprefix("git-") for name in names if name.startswith("git-")}
                after_git = set(names[names.index("git") + 1:]) if "git" in names else set()
                if NETWORK_GIT_SUBCOMMANDS & (after_git | dashed):
                    found.append((job, line))
    return found


class TestCiT919TagJobsUseThePinnedChain(_CiMutations):
    """T919 (plan-206, SEC-T756-02): the network git calls of the three tag jobs trust only the runner's CA file
    (CI_SERVER_TLS_CA_FILE), and the jobs fail closed without it. Inventory: release-docs-gate runs no git (its clone
    credential and .git go first, test_nothing_in_the_docs_gate_starts_git); main-develop-drift-gate runs the two
    fetches; release runs git only inside scripts/publish-release.py (tests/functional/test_publish_release_git_ca.py),
    which gets the file as --git-ca-file. The runner's own clone happens before any job line and is not covered here.
    No merge request pipeline runs these jobs: the first tag pipeline after this change is the runtime proof."""

    GUARD = f"    - {DRIFT_GATE_CA_GUARD}\n"
    MKDIR = f"    - {DRIFT_GATE_CA_MKDIR}\n"
    FETCHES = [f"    - {line}\n" for line in DRIFT_GATE_FETCHES]
    REMOVE = f"    - {DRIFT_GATE_REMOVE}\n"
    RELEASE = f"    - {RELEASE_COMMAND}\n"

    def test_the_pipeline_as_it_is_passes(self):
        ci = yaml.safe_load(self.ci)
        self.assertEqual(ci_pin_problems(self.ci), [])
        self.assertEqual(ca_job_pairing_problems(ci), [])

    def test_the_only_network_git_lines_are_the_two_pinned_fetches(self):
        ci = yaml.safe_load(self.ci)
        self.assertEqual(network_git_lines(ci), [(DRIFT_GATE_JOB, line) for line in DRIFT_GATE_FETCHES])
        for line in DRIFT_GATE_FETCHES:
            words = unwrapped(line)
            self.assertEqual(words[:5], ["git", "-c", f"http.sslCAInfo=${{{CA_FILE_VARIABLE}:?}}", "-c",
                                         f"http.sslCAPath={DRIFT_GATE_CA_PATH}"])
            self.assertEqual(words[5], "fetch")
        self.assertEqual(unwrapped(RELEASE_COMMAND)[-2:], ["--git-ca-file", f"${{{CA_FILE_VARIABLE}}}"])

    def test_the_guard_and_the_empty_directory_come_before_every_fetch_and_the_removal(self):
        script = yaml.safe_load(self.ci)[DRIFT_GATE_JOB]["script"]
        # T931 (SEC-T920-04): the check comes between the empty directory and the first fetch
        self.assertEqual(script[:5], [DRIFT_GATE_CA_GUARD, DRIFT_GATE_CA_MKDIR, DRIFT_GATE_CA_CHECK, *DRIFT_GATE_FETCHES])
        self.assertLess(script.index(DRIFT_GATE_FETCHES[-1]), script.index(DRIFT_GATE_REMOVE))
        self.assertNotIn(CA_FILE_VARIABLE, " ".join(script[script.index(DRIFT_GATE_REMOVE):]))

    def _sh(self, command: str, env: dict[str, str], cwd: Path) -> subprocess.CompletedProcess:
        return subprocess.run(["sh", "-c", command], cwd=cwd, env={"PATH": "/usr/bin:/bin", **env},
                              capture_output=True, text=True, timeout=60, check=False)

    def test_the_guard_refuses_a_missing_pin_and_passes_a_regular_file_in_a_shell(self):
        """Synthetic files, in `sh -c` without -e: the guard fails by itself (`exit 1`), whatever the runner's set -e."""
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "ca.pem").write_text("synthetic CA placeholder\n", encoding="utf-8")
            (d / "empty.pem").write_bytes(b"")
            (d / "a-dir").mkdir()
            os.symlink(d / "missing.pem", d / "dangling.pem")
            os.symlink(d / "a-dir", d / "dir-link.pem")
            os.symlink(d / "ca.pem", d / "good-link.pem")
            os.mkfifo(d / "fifo.pem")
            refused = {"unset": None, "empty": "", "no such file": str(d / "missing.pem"),
                       "dangling link": str(d / "dangling.pem"), "directory": str(d / "a-dir"),
                       "link to a directory": str(d / "dir-link.pem"), "fifo": str(d / "fifo.pem"),
                       "device": os.devnull, "empty file": str(d / "empty.pem")}
            for case, value in refused.items():
                with self.subTest(case):
                    run = self._sh(DRIFT_GATE_CA_GUARD + "; echo after", {} if value is None else {CA_FILE_VARIABLE: value}, d)
                    self.assertEqual(run.returncode, 1, case)
                    self.assertEqual(run.stdout, "")
                    self.assertIn("needs the runner CA pin (tls-ca-file)", run.stderr)
                    self.assertNotIn(tmp, run.stdout + run.stderr)
            for case in ("ca.pem", "good-link.pem"):
                with self.subTest(case):
                    run = self._sh(DRIFT_GATE_CA_GUARD + "; echo after", {CA_FILE_VARIABLE: str(d / case)}, d)
                    self.assertEqual((run.returncode, run.stdout, run.stderr), (0, "after\n", ""))

    def test_a_fetch_line_without_the_variable_stops_before_git_runs(self):
        """A fake `git` first on PATH records each call: with the variable unset or empty, sh stops at ${...:?}."""
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir, marker = Path(tmp) / "bin", Path(tmp) / "git-ran"
            bin_dir.mkdir()
            (bin_dir / "git").write_text(f'#!/bin/sh\necho "$@" >> {shlex.quote(str(marker))}\n', encoding="utf-8")
            (bin_dir / "git").chmod(0o755)
            for line in DRIFT_GATE_FETCHES:
                command = line.removeprefix(f"{KEEP_JOB_TOKEN} ")
                for case, env in (("unset", {}), ("empty", {CA_FILE_VARIABLE: ""})):
                    with self.subTest(line=line, case=case):
                        run = subprocess.run(["sh", "-c", command], cwd=tmp, capture_output=True, text=True, timeout=60,
                                             env={"PATH": f"{bin_dir}:/usr/bin:/bin", **env}, check=False)
                        self.assertNotEqual(run.returncode, 0)
                        self.assertFalse(marker.exists())
                with self.subTest(line=line, case="set"):  # control: with the variable git runs, with both options
                    run = subprocess.run(["sh", "-c", command], cwd=tmp, capture_output=True, text=True, timeout=60,
                                         env={"PATH": f"{bin_dir}:/usr/bin:/bin", CA_FILE_VARIABLE: "/x/ca.pem"},
                                         check=False)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertTrue(marker.read_text(encoding="utf-8").startswith(
                        f"-c http.sslCAInfo=/x/ca.pem -c http.sslCAPath={DRIFT_GATE_CA_PATH} fetch "))
                    marker.unlink()

    def test_mutation_a_fetch_without_either_option_is_refused(self):
        file_option = f'-c http.sslCAInfo="${{{CA_FILE_VARIABLE}:?}}" '
        path_option = f"-c http.sslCAPath={DRIFT_GATE_CA_PATH} "
        for old in self.FETCHES:
            for name, new in (("no CA file", old.replace(file_option, "")),
                              ("no CA path", old.replace(path_option, "")),
                              ("neither", old.replace(file_option + path_option, "")),
                              ("the image's store", old.replace(f'"${{{CA_FILE_VARIABLE}:?}}"', "/etc/ssl/cert.pem")),
                              ("the compiled-in path", old.replace(DRIFT_GATE_CA_PATH + " ", "/etc/ssl/certs ")),
                              ("no fail-closed expansion", old.replace(":?}", "}")),
                              ("verification off", old.replace(path_option, path_option + "-c http.sslVerify=false "))):
                with self.subTest(line=old, form=name):
                    self.assertNotEqual(new, old)
                    bad = self._mutated_job(old, new, DRIFT_GATE_JOB)
                    self._assert_ci_refused(bad, "does not run the gate")
                    if apk_trigger(new):  # a line that still holds `$` is also off the exact-line allowlist
                        self.assertTrue(apk_allowlist_problems(DRIFT_GATE_JOB, yaml.safe_load(bad)[DRIFT_GATE_JOB]))

    def test_mutation_the_guard_dropped_softened_or_moved_is_refused(self):
        for name, new in (("dropped", ""), ("only a comment", f"    # {DRIFT_GATE_CA_GUARD}\n"),
                          ("exit 0", self.GUARD.replace("exit 1", "exit 0")),
                          ("softened", self.GUARD.replace("\n", " || true\n")),
                          ("no regular-file test", self.GUARD.replace('test -f "${CI_SERVER_TLS_CA_FILE:-}" && ', "")),
                          ("no size test", self.GUARD.replace(' && test -s "${CI_SERVER_TLS_CA_FILE:-}"', ""))):
            with self.subTest(name):
                bad = self._mutated_job(self.GUARD, new, DRIFT_GATE_JOB)
                self._assert_ci_refused(bad, "does not run the gate")
        for name, anchor in (("after the first fetch", self.FETCHES[0]), ("after the last fetch", self.FETCHES[1]),
                             ("after the removal", self.REMOVE)):
            with self.subTest(name):
                moved = self._in_job(self.GUARD, "", DRIFT_GATE_JOB)
                self.assertEqual(moved.count(anchor), 1)
                self._assert_ci_refused(moved.replace(anchor, anchor + self.GUARD), "does not run the gate")
        with self.subTest("into before_script"):
            apk = f"    - {DRIFT_GATE_APK}\n"
            moved = self._in_job(self.GUARD, "", DRIFT_GATE_JOB)
            self._assert_ci_refused(moved.replace(apk, apk + self.GUARD), "exactly this before_script")
        with self.subTest("into after_script"):
            bad = self._in_job(self.GUARD, "", DRIFT_GATE_JOB).replace(
                "  rules:\n    - if: '$CI_COMMIT_TAG", f"  after_script:\n{self.GUARD}  rules:\n    - if: '$CI_COMMIT_TAG", 1)
            self._assert_ci_refused(bad, "exactly the keys")

    def test_mutation_the_empty_directory_dropped_or_moved_is_refused(self):
        for name, bad in (("dropped", self._mutated_job(self.MKDIR, "", DRIFT_GATE_JOB)),
                          ("another path", self._mutated_job(self.MKDIR, self.MKDIR.replace("ca-path-empty", "x"),
                                                             DRIFT_GATE_JOB)),
                          ("mkdir -p, which accepts a directory that is already there",
                           self._mutated_job(self.MKDIR, self.MKDIR.replace("mkdir ", "mkdir -p "), DRIFT_GATE_JOB)),
                          ("after the fetches", self._in_job(self.MKDIR, "", DRIFT_GATE_JOB).replace(
                              self.FETCHES[1], self.FETCHES[1] + self.MKDIR))):
            with self.subTest(name):
                self._assert_ci_refused(bad, "does not run the gate")

    def test_mutation_the_release_command_without_the_pin_is_refused(self):
        option = f' --git-ca-file "${{{CA_FILE_VARIABLE}}}"'
        for name, new in (("dropped", self.RELEASE.replace(option, "")),
                          ("the image's store", self.RELEASE.replace(f'"${{{CA_FILE_VARIABLE}}}"', "/etc/ssl/cert.pem")),
                          ("another variable", self.RELEASE.replace(CA_FILE_VARIABLE, "SSL_CERT_FILE"))):
            with self.subTest(name):
                self.assertNotEqual(new, self.RELEASE)
                self._assert_ci_refused(self._mutated_job(self.RELEASE, new, RELEASE_JOB), "does not run the gate")

    def test_mutation_another_network_git_line_is_refused(self):
        for job, line in ((DRIFT_GATE_JOB, f"{RUN_ALLOWLISTED} -- git ls-remote origin"),
                          (DRIFT_GATE_JOB, f"{KEEP_JOB_TOKEN} git fetch origin main"),
                          (RELEASE_JOB, "git fetch --tags"),
                          # T979 (SEC-T934-02): plumbing, the dashed form and git by a path
                          (RELEASE_JOB, "git fetch-pack https://gitlab.invalid/g/p.git"),
                          (RELEASE_JOB, "git-fetch --tags"), (DRIFT_GATE_JOB, "/usr/bin/git http-fetch -a x u"),
                          (RELEASE_JOB, "/usr/libexec/git-core/git-fetch-pack u")):
            with self.subTest(job=job, line=line):
                ci = copy.deepcopy(yaml.safe_load(self.ci))
                ci[job]["script"] = [line, *ci[job]["script"]]
                self.assertIn((job, line), network_git_lines(ci))
                self.assertTrue(pinned_job_problems(job, ci[job]))


class TestCiTokenJobsPinTheHostLiterally(_CiMutations):
    """SEC-T928-05 (plan-212): release and wiki-sync pass --expected-host gitlab.com, the literal the user chose, so a
    CI/CD variable named CI_SERVER_HOST cannot move the host that receives the job token or WIKI_TOKEN. Each mutation is
    a one-line text edit of the real file, confirmed applied, and ci_pin_problems must refuse it."""

    def test_the_two_lines_as_they_are_pass(self):
        ci = yaml.safe_load(self.ci)
        self.assertEqual(token_job_problems(ci), [])
        self.assertEqual(ci[WIKI_SYNC_JOB]["script"][-1], WIKI_SYNC_COMMAND)
        self.assertIn(RELEASE_COMMAND, ci[RELEASE_JOB]["script"])
        for command in (RELEASE_COMMAND, WIKI_SYNC_COMMAND):
            words = unwrapped(command)
            with self.subTest(command=words[2]):
                self.assertEqual(words.count("--expected-host"), 1)
                self.assertEqual(words[words.index("--expected-host") + 1], "gitlab.com")
                self.assertNotIn("CI_SERVER_HOST", command)

    def test_mutation_another_host_pin_is_refused(self):
        pin = f"--expected-host {EXPECTED_HOST}"
        forms = {"back to CI_SERVER_HOST": '--expected-host "${CI_SERVER_HOST}"',
                 "CI_SERVER_HOST unquoted": "--expected-host $CI_SERVER_HOST",
                 "another host": "--expected-host evil.example",
                 "a host suffix": "--expected-host gitlab.com.evil.example",
                 "no pin": "--expected-host-x gitlab.com"}
        for job, (_, command) in TOKEN_JOB_COMMANDS.items():
            for name, new in forms.items():
                with self.subTest(job=job, mutation=name):
                    bad = self._mutated_job(f"    - {command}\n", f"    - {command.replace(pin, new)}\n", job)
                    self._assert_ci_refused(bad, f"{job}: ")
                    self.assertTrue(token_job_problems(yaml.safe_load(bad)))

    def test_mutation_a_second_call_or_a_ci_server_host_line_is_refused(self):
        for job, (_, command) in TOKEN_JOB_COMMANDS.items():
            line = f"    - {command}\n"
            for name, new in (("a second call", f"{line}{line}"),
                              ("a line naming CI_SERVER_HOST", f'    - export X="${{CI_SERVER_HOST}}"\n{line}')):
                with self.subTest(job=job, mutation=name):
                    self._assert_ci_refused(self._mutated_job(line, new, job), f"{job}: ")


class TestCiWikiSyncFailsTheDevelopPipeline(_CiMutations):
    """TD-T929-01 (b) (plan-212, the user's "Drop allow_failure (Recommended)"): wiki-sync has no allow_failure, so a
    failed sync turns the develop push pipeline red. Replaces the T927 assertion that it kept `allow_failure: true`."""

    LAST = "        - .gitlab-ci.yml\n"
    RULE = """    - if: '$CI_COMMIT_BRANCH == "develop"'\n"""

    def test_the_job_as_it_is_has_no_allow_failure(self):
        job = yaml.safe_load(self.ci)[WIKI_SYNC_JOB]
        self.assertNotIn("allow_failure", job)
        self.assertTrue(all("allow_failure" not in rule for rule in job["rules"]))
        self.assertEqual(token_job_problems(yaml.safe_load(self.ci)), [])

    def test_mutation_allow_failure_back_is_refused(self):
        forms = {"on the job": f"{self.LAST}  allow_failure: true\n",
                 "with exit codes": f"{self.LAST}  allow_failure:\n    exit_codes: 1\n",
                 "false is still refused": f"{self.LAST}  allow_failure: false\n",
                 "on the rule": f"{self.LAST}      allow_failure: true\n"}
        for name, new in forms.items():
            with self.subTest(name):
                self._assert_ci_refused(self._mutated_job(self.LAST, new, WIKI_SYNC_JOB), "allow_failure is refused")


DUPLICATE_KEY_FIXTURE = ROOT / "tests" / "fixtures" / "ci-pins" / "duplicate-key.yml"


class TestCiT931StrictLoaderImageAndScriptHashes(_CiMutations):
    """T931 (SEC-T918-01 to -04, plan-212)."""

    def test_the_loader_refuses_the_duplicate_key_fixture_that_safe_load_accepts(self):
        text = DUPLICATE_KEY_FIXTURE.read_text(encoding="utf-8")
        self.assertEqual(yaml.safe_load(text)["job"]["script"], ["echo replaced"])  # what PyYAML alone would judge
        with self.assertRaisesRegex(yaml.YAMLError, "duplicate key 'script'"):
            load_ci(text)
        self.assertEqual(load_ci("a:\n  b: 1\n  c: 2\nd: [1]\n"), {"a": {"b": 1, "c": 2}, "d": [1]})

    def test_mutation_a_duplicate_key_in_the_real_file_is_refused(self):
        for job, old, new in ((RELEASE_JOB, "  stage: release\n", "  stage: release\n  stage: test\n"),
                              (WIKI_SYNC_JOB, "  stage: wiki-sync\n", "  stage: wiki-sync\n  script: [exit 0]\n"),
                              ("unit-tests", "  stage: test\n", "  stage: test\n  before_script: [exit 0]\n")):
            with self.subTest(job=job):
                self._assert_ci_refused(self._in_job(old, new, job), "duplicate key")
        self._assert_ci_refused(self._in_file("  interruptible: true\n", "  interruptible: true\n  hooks: {}\n"),
                                "duplicate key 'hooks'")

    def test_the_python_image_is_exactly_the_pinned_digest(self):
        ci = load_ci(self.ci)
        self.assertEqual(python_image_problems(ci), [])
        self.assertEqual({job["image"] for job in ci.values() if isinstance(job, dict) and "python" in str(job.get("image"))},
                         {PYTHON_IMAGE})
        other = PYTHON_IMAGE[:-1] + ("0" if PYTHON_IMAGE[-1] != "0" else "1")  # same shape, another digest
        for job in (RELEASE_JOB, CA_PYTHON_JOB, WIKI_SYNC_JOB, "unit-tests"):
            with self.subTest(job=job):
                bad = self._mutated_job(f"  image: {PYTHON_IMAGE}\n", f"  image: {other}\n", job)
                self._assert_ci_refused(bad, "(SEC-T918-03)")

    def test_the_called_scripts_match_their_pinned_hashes(self):
        ci = load_ci(self.ci)
        self.assertEqual(called_scripts(ci), set(SCRIPT_SHA256))
        self.assertEqual(script_hash_problems(ci), [])

    def test_mutation_a_changed_script_or_fixture_sums_file_is_refused(self):
        ci = load_ci(self.ci)
        for path in (*SCRIPT_SHA256, CA_FIXTURE_SUMS):
            with self.subTest(path), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                for name in (*SCRIPT_SHA256, CA_FIXTURE_SUMS):
                    (root / name).parent.mkdir(parents=True, exist_ok=True)
                    (root / name).write_bytes((ROOT / name).read_bytes())
                self.assertEqual(script_hash_problems(ci, root), [])
                (root / path).write_bytes((ROOT / path).read_bytes() + b"\n# changed\n")
                problems = script_hash_problems(ci, root)
                self.assertEqual(len(problems), 1, problems)
                self.assertIn(f"{path} changed", problems[0])
                self.assertIn("have the change reviewed by the Security Engineer", problems[0])

    def test_mutation_a_new_script_in_a_pinned_job_is_refused(self):
        for job, line in ((WIKI_SYNC_JOB, "python3 scripts/new-step.py"), ("unit-tests", "sh scripts/check-ca-chains.sh x"),
                          (RELEASE_JOB, "python3 -I scripts/run-allowlisted.py -- python3 -I scripts/other.py")):
            with self.subTest(job=job):
                ci = copy.deepcopy(load_ci(self.ci))
                ci[job]["script"] = [*ci[job]["script"], line]
                if job == "unit-tests":  # an already pinned script named by another pinned job: no new entry needed
                    self.assertEqual(script_hash_problems(ci), [])
                    continue
                self.assertTrue(any("differ from SCRIPT_SHA256" in p for p in script_hash_problems(ci)))


class TestCiT931CloneHookAndBranchFetches(_CiMutations):
    """T931 (SEC-T920-03, SEC-T756-02 rest, SEC-T920-04, plan-212): the default pre_get_sources_script hook, no job
    escaping it, and the four fetches of unit-tests and main-develop-drift-check pinned to the runner's CA file."""

    HOOK = "    pre_get_sources_script:\n"

    def test_the_file_as_it_is_passes(self):
        ci = load_ci(self.ci)
        self.assertEqual(ci["default"]["hooks"], DEFAULT_HOOKS)
        self.assertEqual(hook_and_fetch_problems(ci), [])
        for name, (field, pinned) in BRANCH_FETCH_JOBS.items():
            steps = ci[name][field]
            with self.subTest(name):
                start = steps.index(pinned[0])
                self.assertEqual(steps[start:start + len(pinned)], pinned)
                for fetch in pinned[2:]:
                    self.assertEqual(unwrapped(fetch)[:5], ["git", "-c", f"http.sslCAInfo=${{{CA_FILE_VARIABLE}:?}}", "-c",
                                                            f"http.sslCAPath={DRIFT_GATE_CA_PATH}"])
        hook = DEFAULT_HOOKS["pre_get_sources_script"]
        self.assertNotIn("TOKEN", " ".join(hook))
        # T979: the T931 lines unchanged and first, then the one silent check; no line may print
        self.assertEqual(hook, ['GIT_CA_PATH_EMPTY="$(mktemp -d)"',
                                'git config --global http.sslCAPath "${GIT_CA_PATH_EMPTY:?}"',
                                'test "$(git config --get-urlmatch http.sslCAInfo "${CI_PROJECT_URL:?}.git" 2>/dev/null)" = '
                                '"${CI_SERVER_TLS_CA_FILE:?}" && test -f "${CI_SERVER_TLS_CA_FILE}" && '
                                'test -s "${CI_SERVER_TLS_CA_FILE}" && test -z "${GIT_SSL_CAINFO+x}${GIT_SSL_CAPATH+x}" || exit 1'])
        self.assertNotRegex(" ".join(hook), r"\becho\b|\bprintf\b|\benv\b|\bset\b")
        self.assertEqual(hook_guard_problems(hook), [])

    def test_mutation_another_default_hook_is_refused(self):
        line_a, line_b, check = (f"      - {x}\n" for x in DEFAULT_HOOKS["pre_get_sources_script"])
        forms = {"the config line dropped": (line_b, ""),
                 "the CA check dropped (T979)": (check, ""),
                 "the CA check before the config line (T979)": (f"{line_b}{check}", f"{check}{line_b}"),
                 "the store directory": (line_b, '      - git config --global http.sslCAPath /etc/ssl/certs\n'),
                 "a line added": (line_b, f"{line_b}      - apk add --no-cache curl\n"),
                 "no :? guard": (line_b, line_b.replace(":?", "")),
                 "another hook": (self.HOOK, "    post_get_sources_script:\n")}
        for name, (old, new) in forms.items():
            with self.subTest(name):
                self._assert_ci_refused(self._in_file(old, new), "default.hooks must be exactly")
        self._assert_ci_refused(self._in_file(f"  hooks:\n{self.HOOK}{line_a}{line_b}{check}", ""),
                                "default must hold exactly")

    # T946/T979 (SEC-T932-03, SEC-T947-01): added hook lines that would print a value (path, URL, variable, the
    # environment or the configuration) or set or override the clone's CA. The guard is an allowlist of shapes, so each
    # is refused whatever program it runs; the printers SEC-T947-01 named are among them.
    PRINTS_A_VALUE = ('git config --get-urlmatch http.sslCAInfo "${CI_PROJECT_URL:?}.git"',
                      'git config --get-urlmatch http.sslCAInfo "${CI_SERVER_URL:-}" 2>&1',
                      'echo ca-file-var=${CI_SERVER_TLS_CA_FILE}',
                      'echo "ca-file=$CI_SERVER_TLS_CA_FILE"',
                      'test -n "${CI_SERVER_URL:-}" && echo url=yes || echo "${CI_SERVER_URL}"',
                      'git config --get-urlmatch http.sslCAInfo "${CI_SERVER_URL:-}"',
                      "printf '%s' \"${CI_SERVER_TLS_CA_FILE:-}\"",
                      'cat "${CI_SERVER_TLS_CA_FILE:-}"',
                      'git config --get-urlmatch http.sslCAInfo "${CI_SERVER_URL:-}" > "${CI_PROJECT_DIR}/ca"',
                      'set -x',
                      'GIT_TRACE_CURL=1 git ls-remote "${CI_SERVER_URL:-}"',
                      'printenv',
                      'printenv | base64',
                      'head -c 64 "${CI_SERVER_TLS_CA_FILE:-}"',
                      'od -c "${CI_SERVER_TLS_CA_FILE:-}"',
                      'git config --list',
                      'git var -l',
                      f'{HOOK_CA_CHECK.removesuffix(HOOK_FAIL)} || git config --list')
    SETS_THE_CA = ('git config --global http.sslCAInfo /etc/ssl/cert.pem',
                   'git config --global HTTP.SSLCAINFO /etc/ssl/cert.pem',
                   'git config --global "http.${CI_SERVER_URL:-}.sslCAInfo" "${CI_SERVER_TLS_CA_FILE:-}"',
                   'test -s "${CI_SERVER_TLS_CA_FILE:-}" && git config --global http.sslCAInfo "${CI_SERVER_TLS_CA_FILE}"',
                   'git config --global http.sslVerify false',
                   'export GIT_SSL_CAINFO=/etc/ssl/cert.pem',
                   f'GIT_SSL_CAINFO=/etc/ssl/cert.pem {HOOK_CA_CHECK}',
                   f'{HOOK_CA_CHECK.removesuffix(HOOK_FAIL)} || git config --global http.sslCAInfo /etc/ssl/cert.pem',
                   f'{HOOK_CA_CHECK.removesuffix(HOOK_FAIL)} || GIT_SSL_NO_VERIFY=1')

    def _hook_mutation_refused(self, line: str) -> None:
        hook = [*DEFAULT_HOOKS["pre_get_sources_script"], line]
        self.assertNotEqual(hook_guard_problems(hook), [], line)  # the guard does not read DEFAULT_HOOKS
        ci = load_ci(self.ci)
        ci["default"]["hooks"]["pre_get_sources_script"] = hook
        problems = file_level_problems(ci)
        self.assertTrue(any("default.hooks must be exactly" in p for p in problems), problems)
        self.assertTrue(any(p.startswith(f"hook line {line!r}") for p in problems), problems)

    def test_mutation_a_hook_line_that_prints_a_value_is_refused(self):
        for line in self.PRINTS_A_VALUE:
            with self.subTest(line):
                self._hook_mutation_refused(line)

    def test_mutation_a_hook_line_that_sets_the_ca_is_refused(self):
        for line in self.SETS_THE_CA:
            with self.subTest(line):
                self._hook_mutation_refused(line)

    # T979: the check line changed in place. Each is refused by the exact pin and by the guard.
    CHECK_MUTANTS = {
        "the lookup condition dropped": (HOOK_CA_CONDITIONS[0] + " && ", ""),
        "the regular-file condition dropped": (" && " + HOOK_CA_CONDITIONS[1], ""),
        "the non-empty condition dropped": (" && " + HOOK_CA_CONDITIONS[2], ""),
        "the environment condition dropped": (" && " + HOOK_CA_CONDITIONS[3], ""),
        "GIT_SSL_CAPATH no longer tested": ("${GIT_SSL_CAPATH+x}", ""),
        "the fail-closed exit dropped": (HOOK_FAIL, ""),
        "the exit made harmless": (HOOK_FAIL, " || true"),
        "the lookup target is the server URL": ('"${CI_PROJECT_URL:?}.git"', '"${CI_SERVER_URL:?}"'),
        "the lookup target is the clone URL": ('"${CI_PROJECT_URL:?}.git"', '"${CI_REPOSITORY_URL:?}"'),
        "the lookup's errors printed": (" 2>/dev/null)", ")"),
        "the lookup's errors joined to its output": (" 2>/dev/null)", " 2>&1)"),
        "a value printed on failure": (HOOK_FAIL, ' || { echo "${CI_SERVER_TLS_CA_FILE}"; exit 1; }'),
        "a word printed on success": (HOOK_FAIL, f"{HOOK_FAIL}; echo ca-check=ok"),
        "the runner's file replaced by a default": ('"${CI_SERVER_TLS_CA_FILE:?}"', '"${CI_SERVER_TLS_CA_FILE:-/etc/ssl/cert.pem}"'),
        "trust set before the lookup": ("test \"$(git config", "git config --global http.sslCAInfo /etc/ssl/cert.pem; test \"$(git config"),
        "the variable test reads the value": ("${GIT_SSL_CAINFO+x}", "${GIT_SSL_CAINFO:-}"),
    }

    def test_mutation_the_check_line_changed_in_place_is_refused(self):
        for name, (old, new) in self.CHECK_MUTANTS.items():
            with self.subTest(name):
                self.assertEqual(HOOK_CA_CHECK.count(old), 1, old)
                mutant = HOOK_CA_CHECK.replace(old, new)
                self.assertNotEqual(hook_guard_problems([*HOOK_T931_LINES, mutant]), [], mutant)
                self._assert_ci_refused(self._in_file(f"      - {HOOK_CA_CHECK}\n", f"      - {mutant}\n"),
                                        "default.hooks must be exactly")

    def test_the_conditions_reordered_still_pass_the_guard_but_not_the_pin(self):
        """Control: the guard checks the shape, the exact pin checks the line."""
        reordered = " && ".join(reversed(HOOK_CA_CONDITIONS)) + HOOK_FAIL
        self.assertEqual(hook_guard_problems([*HOOK_T931_LINES, reordered]), [])
        self._assert_ci_refused(self._in_file(f"      - {HOOK_CA_CHECK}\n", f"      - {reordered}\n"),
                                "default.hooks must be exactly")

    HOST = "https://marker-host.invalid"
    PROJECT = HOST + "/marker-group/marker-project"
    RUNNER_KEY = (f"http.{HOST}.sslCAInfo", "{ca}")
    MALFORMED = ("", "")  # appends a broken line to the global file: git's error names that file's path
    # name: (global config keys, environment changes (None = unset), the CA file's kind, expected to pass)
    CHECK_CASES = {
        "the runner's key names the CA file": ([RUNNER_KEY], {}, "file", True),
        "a key for another host does not matter": ([RUNNER_KEY, ("http.https://other.invalid.sslCAInfo", "/x")], {}, "file", True),
        "no sslCAInfo resolves": ([], {}, "file", False),
        "the runner's key names another file": ([(f"http.{HOST}.sslCAInfo", "/marker-other-ca")], {}, "file", False),
        "a URL-less key names another file": ([("http.sslCAInfo", "/marker-other-ca")], {}, "file", False),
        "a group-path key outranks the runner's key": ([RUNNER_KEY, (f"http.{HOST}/marker-group.sslCAInfo", "/x")], {},
                                                       "file", False),
        "a project-path key outranks the runner's key": ([RUNNER_KEY, (f"http.{PROJECT}.git.sslCAInfo", "/x")], {},
                                                         "file", False),
        "a key from GIT_CONFIG_COUNT outranks it": ([RUNNER_KEY], {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_VALUE_0": "/x",
                                                                   "GIT_CONFIG_KEY_0": f"http.{PROJECT}.git.sslCAInfo"},
                                                    "file", False),
        "the CA file is missing": ([RUNNER_KEY], {}, "missing", False),
        "the CA file is empty": ([RUNNER_KEY], {}, "empty", False),
        "the CA file is a directory": ([RUNNER_KEY], {}, "dir", False),
        "GIT_SSL_CAINFO is set empty": ([RUNNER_KEY], {"GIT_SSL_CAINFO": ""}, "file", False),
        "GIT_SSL_CAINFO names the CA file itself": ([RUNNER_KEY], {"GIT_SSL_CAINFO": "{ca}"}, "file", False),
        "GIT_SSL_CAPATH is set empty": ([RUNNER_KEY], {"GIT_SSL_CAPATH": ""}, "file", False),
        "CI_SERVER_TLS_CA_FILE is empty": ([RUNNER_KEY], {"CI_SERVER_TLS_CA_FILE": ""}, "file", False),
        "CI_SERVER_TLS_CA_FILE is unset": ([RUNNER_KEY], {"CI_SERVER_TLS_CA_FILE": None}, "file", False),
        "CI_PROJECT_URL is unset": ([RUNNER_KEY], {"CI_PROJECT_URL": None}, "file", False),
        "the git configuration is malformed": ([RUNNER_KEY, MALFORMED], {}, "file", False),
    }

    def _run_check(self, shell: str, line: str, case: str, extra: dict | None = None) -> tuple:
        keys, changes, kind, _ = self.CHECK_CASES[case]
        work = tempfile.mkdtemp(dir=self.tmp)
        ca = os.path.join(work, "marker-ca.pem")
        if kind in ("file", "empty"):
            with open(ca, "w", encoding="utf-8") as handle:
                handle.write("not a certificate\n" if kind == "file" else "")
        elif kind == "dir":
            os.mkdir(ca)
        env = {"PATH": os.environ["PATH"], "HOME": work, "GIT_CONFIG_NOSYSTEM": "1",
               "GIT_CONFIG_GLOBAL": os.path.join(work, "gitconfig"), "CI_PROJECT_URL": self.PROJECT,
               "CI_SERVER_TLS_CA_FILE": ca}
        open(env["GIT_CONFIG_GLOBAL"], "w", encoding="utf-8").close()
        for key, value in keys:
            if (key, value) == self.MALFORMED:
                with open(env["GIT_CONFIG_GLOBAL"], "a", encoding="utf-8") as handle:
                    handle.write("[http\n")
                continue
            subprocess.run(["git", "config", "--global", key, value.replace("{ca}", ca)], env=env, check=True, timeout=30)
        with open(env["GIT_CONFIG_GLOBAL"], encoding="utf-8") as handle:
            before = handle.read()
        for name, value in {**changes, **(extra or {})}.items():
            if value is None:
                env.pop(name)
            else:
                env[name] = value.replace("{ca}", ca)
        reached = os.path.join(work, "reached")
        # a later line in the same script, as the runner's clone is: it must not run when the check fails
        run = subprocess.run([shell, "-ec", f'{line}\n: > "{reached}"\n'], env=env, cwd=work, capture_output=True,
                             text=True, timeout=30)
        with open(env["GIT_CONFIG_GLOBAL"], encoding="utf-8") as handle:
            self.assertEqual(handle.read(), before, "the check changes no git configuration")
        return run, os.path.exists(reached), (work, ca, self.HOST)

    def _shells(self) -> list[str]:
        if not shutil.which("git") or not shutil.which("sh"):
            self.skipTest("git and sh are needed")
        return [name for name in ("sh", "bash") if shutil.which(name)]

    def test_the_check_passes_only_on_the_pinned_ca_and_prints_nothing(self):
        """T979: under `sh -ec` (and bash), followed by a line that stands for the clone. It passes only when every
        condition holds; otherwise the script stops non-zero before the next line. It prints nothing, except that an
        unset or empty CI_PROJECT_URL or CI_SERVER_TLS_CA_FILE makes the shell name that variable (never a value)."""
        with tempfile.TemporaryDirectory() as self.tmp:
            for shell in self._shells():
                for case, (_, changes, _, ok) in self.CHECK_CASES.items():
                    with self.subTest(shell=shell, case=case):
                        run, reached, values = self._run_check(shell, HOOK_CA_CHECK, case)
                        self.assertEqual((run.returncode == 0, reached), (ok, ok), run.stderr)
                        self.assertEqual(run.stdout, "")
                        unset = [n for n in ("CI_PROJECT_URL", "CI_SERVER_TLS_CA_FILE") if changes.get(n, "x") in ("", None)]
                        if unset:
                            self.assertIn(unset[0], run.stderr)
                            self.assertEqual(len(run.stderr.splitlines()), 1, run.stderr)
                        else:
                            self.assertEqual(run.stderr, "")
                        for value in (*values, "marker"):
                            self.assertNotIn(value, run.stdout + run.stderr)

    def test_each_condition_of_the_check_is_load_bearing(self):
        """T979: a COPY of the line with one condition dropped, or without `|| exit 1`, lets its bad case reach the
        next line; the pinned line stops it (the test above)."""
        drops = {"the lookup condition dropped": "the runner's key names another file",
                 "the regular-file condition dropped": "the CA file is a directory",
                 "the non-empty condition dropped": "the CA file is empty",
                 "the environment condition dropped": "GIT_SSL_CAINFO is set empty",
                 "GIT_SSL_CAPATH no longer tested": "GIT_SSL_CAPATH is set empty",
                 "the fail-closed exit dropped": "no sslCAInfo resolves",
                 "the exit made harmless": "the CA file is missing",
                 "the lookup target is the server URL": "a project-path key outranks the runner's key"}
        with tempfile.TemporaryDirectory() as self.tmp:
            for shell in self._shells():
                for mutant_name, case in drops.items():
                    old, new = self.CHECK_MUTANTS[mutant_name]
                    mutant = HOOK_CA_CHECK.replace(old, new)
                    with self.subTest(shell=shell, mutant=mutant_name, case=case):
                        run, reached, _ = self._run_check(shell, mutant, case, {"CI_SERVER_URL": self.HOST})
                        self.assertTrue(reached, f"the mutant must let {case!r} through: {run.stderr}")

    def test_mutation_a_job_with_its_own_hooks_or_inherit_is_refused(self):
        for job, old in (("unit-tests", "  stage: test\n"), ("markdown-links", "  stage: lint\n"),
                         ("main-develop-drift-check", "  stage: verify\n")):
            for name, added in (("hooks", "  hooks:\n    pre_get_sources_script: [true]\n"),
                                ("inherit", "  inherit:\n    default: false\n"),
                                ("inherit a list", "  inherit:\n    default: [image]\n")):
                with self.subTest(job=job, key=name):
                    self._assert_ci_refused(self._mutated_job(old, f"{old}{added}", job), "own hooks or inherit is refused")

    def test_mutation_an_unpinned_branch_fetch_is_refused(self):
        for name, (_, pinned) in BRANCH_FETCH_JOBS.items():
            lines = [f"    - {x}\n" for x in pinned]
            mkdir, check, first, second, last = *lines[:4], lines[-1]
            forms = {"the store again": (first, f"    - {pinned[2].replace(GIT_TLS_OPTIONS + ' ', '')}\n"),
                     "no empty CA path": (first, first.replace(f" -c http.sslCAPath={DRIFT_GATE_CA_PATH}", "")),
                     "a default store": (second, second.replace("${CI_SERVER_TLS_CA_FILE:?}",
                                                                "${CI_SERVER_TLS_CA_FILE:-/etc/ssl/cert.pem}")),
                     "the check dropped": (check, ""),
                     "the directory dropped": (mkdir, ""),
                     "the check after a fetch": (f"{check}{first}", f"{first}{check}"),
                     "one more fetch": (last, f"{last}    - git fetch origin main\n"),
                     "a URL with credentials": (check, check.replace('"${CI_PROJECT_URL:-}.git"', '"${CI_REPOSITORY_URL}"'))}
            for form, (old, new) in forms.items():
                with self.subTest(job=name, mutation=form):
                    self._assert_ci_refused(self._mutated_job(old, new, name), f"{name}: the fetches must be exactly")


class TestCiT933PinTestGaps(_CiMutations):
    """T933 (plan-213, SEC-T932-02): the three tripwire gaps of T931, each shown by a mutation that must now be refused."""

    def test_the_file_as_it_is_passes(self):
        ci = load_ci(self.ci)
        self.assertEqual(hook_and_fetch_problems(ci), [])
        self.assertEqual(python_image_problems(ci), [])
        self.assertEqual(script_hash_problems(ci), [])
        self.assertIn("ca-chain-check-node", SCRIPT_HASH_JOBS)
        self.assertIn("tests/run.py", called_scripts(ci))

    def test_is_network_git_line_reads_words_not_substrings(self):
        for line in ("git pull", "git ls-remote origin", "git remote update", "git clone https://x/y.git", "env git push",
                     'sh -c "git pull"', "git -c a=b fetch", "git fetch origin",
                     # T979 (SEC-T934-02): plumbing and the dashed form
                     "git fetch-pack https://x/y.git", "git http-fetch -a x https://x/y.git", "git send-pack x",
                     "git http-push x", "git-fetch origin", "/usr/libexec/git-core/git-fetch-pack https://x/y.git",
                     "git-ls-remote origin"):
            with self.subTest(line=line):
                self.assertTrue(is_network_git_line(line))
        for line in (GIT_CA_PIN_CHECK, f"mkdir {DRIFT_GATE_CA_PATH}", "git status", "git config --global a b",
                     "echo fetch", "pip install gitpython", "git-config --list", "sh scripts/fetch-pack.sh"):
            with self.subTest(line=line):
                self.assertFalse(is_network_git_line(line))
        # documented gaps of the closed set (SEC-T934-02): NOT matched. The tag jobs' exact line pins refuse them; in a
        # branch job they would pass this tripwire (see NETWORK_GIT_SUBCOMMANDS)
        for line in ("git f origin", "g''it fetch", '"$G" fetch origin', "git upload-pack x"):
            with self.subTest(gap=line):
                self.assertFalse(is_network_git_line(line))

    def test_mutation_a_listed_network_git_subcommand_in_a_branch_job_is_refused(self):
        """Each listed subcommand (NETWORK_GIT_SUBCOMMANDS, a closed set), not any network call."""
        for name, (_, pinned) in BRANCH_FETCH_JOBS.items():
            second = f"    - {pinned[3]}\n"
            for added in ("git pull", "git ls-remote origin", "git remote update", "git clone https://gitlab.invalid/g/p.git x",
                          "git -c http.sslCAInfo=/other-ca fetch origin", "git push origin develop", "sh -c 'git pull'",
                          "git fetch-pack https://gitlab.invalid/g/p.git", "git-fetch origin", "git http-fetch -a x u"):
                with self.subTest(job=name, added=added):
                    self._assert_ci_refused(self._mutated_job(second, f"{second}    - {added}\n", name),
                                            f"{name}: the fetches must be exactly")

    def test_mutation_a_registry_prefixed_python_image_is_refused(self):
        other = PYTHON_IMAGE[:-1] + ("0" if PYTHON_IMAGE[-1] != "0" else "1")
        for job in (RELEASE_JOB, CA_PYTHON_JOB, WIKI_SYNC_JOB, "unit-tests"):
            for prefix in ("docker.io/library/", "docker.io/", "registry.invalid/mirror/", "library/"):
                with self.subTest(job=job, prefix=prefix):
                    bad = self._mutated_job(f"  image: {PYTHON_IMAGE}\n", f"  image: {prefix}{other}\n", job)
                    self._assert_ci_refused(bad, "(SEC-T918-03)")
        ci = copy.deepcopy(load_ci(self.ci))
        ci["unit-tests"]["image"] = {"name": f"registry.invalid/python:3.12@sha256:{'0' * 64}"}
        self.assertEqual(len(python_image_problems(ci)), 1)

    def test_a_prefixed_form_of_the_same_digest_and_other_images_pass(self):
        ci = copy.deepcopy(load_ci(self.ci))
        ci["unit-tests"]["image"] = "docker.io/library/" + PYTHON_IMAGE
        ci["wiki-sync"]["image"] = "docker.io/" + PYTHON_IMAGE
        ci["markdown-links"]["image"] = {"name": "registry.invalid/other/tool:1@sha256:" + "0" * 64}
        self.assertEqual(python_image_problems(ci), [])

    def test_mutation_a_script_outside_scripts_or_in_the_node_job_must_be_pinned(self):
        for job, line in (("ca-chain-check-node", "sh scripts/new-step.sh"), ("ca-chain-check-node", "python3 tools/other.py"),
                          ("ca-chain-check-node", 'sh "$DIR/x.sh"'), ("unit-tests", "python3 tests/other.py"),
                          ("wiki-sync", "sh ci/new-step.sh"), (RELEASE_JOB, "python3 -I ./scripts/not-pinned.py")):
            with self.subTest(job=job, line=line):
                ci = copy.deepcopy(load_ci(self.ci))
                field = "before_script" if "before_script" in ci[job] and job == "unit-tests" else "script"
                ci[job][field] = [*ci[job][field], line]
                self.assertTrue(any("differ from SCRIPT_SHA256" in p for p in script_hash_problems(ci)))

    def test_mutation_the_node_jobs_own_script_is_covered_and_tests_run_py_is_hash_pinned(self):
        ci = copy.deepcopy(load_ci(self.ci))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in (*SCRIPT_SHA256, CA_FIXTURE_SUMS):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes((ROOT / name).read_bytes())
            self.assertEqual(script_hash_problems(ci, root), [])
            (root / "tests/run.py").write_bytes((ROOT / "tests/run.py").read_bytes() + b"\n# changed\n")
            self.assertTrue(any("tests/run.py changed" in p for p in script_hash_problems(ci, root)))
        ci["ca-chain-check-node"]["script"] = [*ci["ca-chain-check-node"]["script"], "sh scripts/check-git-ca-pin.sh a b c"]
        self.assertEqual(script_hash_problems(ci), [])  # already pinned: no new entry needed, and the walk accepts it
        job_less = copy.deepcopy(ci)
        job_less["ca-chain-check-node"]["script"] = ["sh scripts/only-in-node.sh"]
        self.assertTrue(any("differ from SCRIPT_SHA256" in p for p in script_hash_problems(job_less)))


class TestCheckGitCaPinScript(unittest.TestCase):
    """T931 (SEC-T920-04, SEC-T756-02): scripts/check-git-ca-pin.sh in a throwaway repository with synthetic files and
    fake URLs; it must fail closed on each bad input and never print a path, URL, key or value."""

    SCRIPT = ROOT / "scripts" / "check-git-ca-pin.sh"
    URL = "https://gitlab.invalid/group/project.git"
    SECRET = "t931-secret-user"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        (self.d / "home").mkdir()
        (self.d / "empty").mkdir()
        (self.d / "ca.pem").write_text("synthetic CA placeholder\n", encoding="utf-8")
        self.env = {"PATH": "/usr/bin:/bin", "HOME": str(self.d / "home"), "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_CONFIG_GLOBAL": str(self.d / "home" / "gitconfig")}  # T933: a throwaway file, never the user's
        subprocess.run(["git", "init", "-q", str(self.d / "repo")], env=self.env, check=True, timeout=30)

    def run_check(self, ca: str | None = None, ca_dir: str | None = None, url: str | None = None):
        args = [str(self.d / "ca.pem") if ca is None else ca, str(self.d / "empty") if ca_dir is None else ca_dir,
                self.URL if url is None else url]
        return subprocess.run(["sh", str(self.SCRIPT), *args], cwd=self.d / "repo", env=self.env, capture_output=True,
                              text=True, timeout=30, check=False)

    def git_config(self, *args: str, scope: str = "--local") -> None:
        cwd = self.d / "repo"
        subprocess.run(["git", "config", scope, *args], cwd=cwd, env=self.env, check=True, timeout=30)

    def assert_refused(self, run, why: str) -> None:
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn(why, run.stderr)
        self.assertEqual(run.stdout, "")
        for secret in (self.SECRET, "/other-ca", "gitlab.invalid", str(self.d)):
            self.assertNotIn(secret, run.stderr)

    def test_a_clean_repository_passes(self):
        run = self.run_check()
        self.assertEqual((run.returncode, run.stdout, run.stderr), (0, "", ""))

    def test_the_runners_own_url_specific_key_naming_the_same_file_passes(self):
        self.git_config("http.https://gitlab.invalid.sslCAInfo", str(self.d / "ca.pem"))
        self.assertEqual(self.run_check().returncode, 0)

    def test_a_bad_ca_file_is_refused(self):
        (self.d / "empty.pem").write_bytes(b"")
        (self.d / "a-dir").mkdir()
        os.symlink(self.d / "missing.pem", self.d / "dangling.pem")
        os.mkfifo(self.d / "fifo.pem")
        for name, value in (("unset", ""), ("empty file", str(self.d / "empty.pem")), ("directory", str(self.d / "a-dir")),
                            ("dangling link", str(self.d / "dangling.pem")), ("fifo", str(self.d / "fifo.pem")),
                            ("device", os.devnull), ("missing", str(self.d / "missing.pem"))):
            with self.subTest(name):
                self.assert_refused(self.run_check(ca=value), "is unset, empty or not a regular, non-empty file")

    def test_a_ca_directory_that_is_not_empty_or_not_a_directory_is_refused(self):
        (self.d / "full").mkdir()
        (self.d / "full" / "cert.pem").write_text("x\n", encoding="utf-8")
        for value in (str(self.d / "full"), str(self.d / "ca.pem"), "", str(self.d / "nope")):
            with self.subTest(value=value):
                self.assert_refused(self.run_check(ca_dir=value), "not an empty directory")

    def test_a_url_with_credentials_or_without_https_is_refused(self):
        for url, why in ((f"https://{self.SECRET}:pw@gitlab.invalid/g/p.git", "must not carry user information"),
                         (f"https://{self.SECRET}@gitlab.invalid/g/p.git", "must not carry user information"),
                         ("http://gitlab.invalid/g/p.git", "must start with https://"), (".git", "must start with https://")):
            with self.subTest(url=url):
                self.assert_refused(self.run_check(url=url), why)

    def test_a_url_specific_key_that_outranks_the_pin_is_refused(self):
        for scope in ("--local", "--global"):
            for key, value in (("http.https://gitlab.invalid.sslCAInfo", "/other-ca"),
                               ("http.https://gitlab.invalid/group.sslCAPath", "/other-ca"),
                               ("http.https://gitlab.invalid.sslCAPath", "")):
                with self.subTest(scope=scope, key=key):
                    self.git_config(key, value, scope=scope)
                    self.assert_refused(self.run_check(), "outranks the pinned value")
                    self.git_config("--unset", key, scope=scope)

    def test_a_key_for_a_url_with_a_user_is_refused_although_the_url_does_not_match_it(self):
        self.git_config(f"http.https://{self.SECRET}@gitlab.invalid.sslCAInfo", "/other-ca")
        self.assert_refused(self.run_check(), "holds another value than the pin")
        self.git_config("--unset", f"http.https://{self.SECRET}@gitlab.invalid.sslCAInfo")
        self.git_config(f"http.https://{self.SECRET}@other.invalid.sslCAPath", "/other-ca")
        self.assert_refused(self.run_check(), "holds another value than the pin")

    def test_a_key_given_through_the_environment_is_seen(self):
        self.env.update({"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.https://gitlab.invalid.sslCAInfo",
                         "GIT_CONFIG_VALUE_0": "/other-ca"})
        self.assert_refused(self.run_check(), "outranks the pinned value")

    def test_a_wrong_argument_count_is_refused(self):
        run = subprocess.run(["sh", str(self.SCRIPT), "a", "b"], cwd=self.d / "repo", env=self.env, capture_output=True,
                             text=True, timeout=30, check=False)
        self.assert_refused(run, "usage:")

    # T979 (SEC-T934-01): GIT_SSL_VERSION and GIT_SSL_CIPHER_LIST, as named in git-config(1) under http.sslVersion and
    # http.sslCipherList (git's Documentation/config/http.adoc, read 2026-12-12; also the local git 2.43 man page).
    GIT_SSL_NAMES = ("GIT_SSL_CAINFO", "GIT_SSL_CAPATH", "GIT_SSL_NO_VERIFY", "GIT_SSL_CERT", "GIT_SSL_KEY",
                     "GIT_SSL_CERT_PASSWORD_PROTECTED", "GIT_SSL_VERSION", "GIT_SSL_CIPHER_LIST")

    def test_a_git_ssl_variable_is_refused_even_when_empty_and_its_value_is_not_printed(self):
        """T933 (SEC-T932-01): the name alone decides; git reads these after its configuration."""
        for name in self.GIT_SSL_NAMES:
            for value in ("", "1", "/other-ca", self.SECRET):
                with self.subTest(name=name, value=value):
                    self.env[name] = value
                    run = self.run_check()
                    self.assert_refused(run, f"{name} is set")
                    self.assertNotIn(value or "\0", run.stderr)
                    del self.env[name]
            self.assertEqual(self.run_check().returncode, 0)

    def test_ssl_verify_other_than_true_is_refused_in_every_scope_and_form(self):
        """T933 (SEC-T932-01): plain and URL-specific, local, global and through the environment."""
        why = "is not true"
        for scope in ("--local", "--global"):
            for key in ("http.sslVerify", "http.https://gitlab.invalid.sslVerify", "http.https://gitlab.invalid/group.sslVerify",
                        f"http.https://{self.SECRET}@gitlab.invalid.sslVerify", "http.https://other.invalid.sslVerify"):
                for value in ("false", "no", "0", "off", ""):
                    with self.subTest(scope=scope, key=key, value=value):
                        self.git_config(key, value, scope=scope)
                        self.assert_refused(self.run_check(), why)
                        self.git_config("--unset", key, scope=scope)
        self.env.update({"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.sslVerify", "GIT_CONFIG_VALUE_0": "false"})
        self.assert_refused(self.run_check(), why)

    def test_a_tls_version_or_cipher_list_key_is_refused_in_every_scope_and_form_whatever_its_value(self):
        """T979 (SEC-T934-01): plain and URL-specific (also for a URL with a user or another host), local, global and
        through the environment, a bare key too; the value is never printed."""
        why = "an http.sslVersion, http.sslCipherList or URL-specific form of them is set"
        for scope in ("--local", "--global"):
            for name in ("sslVersion", "sslCipherList", "SSLVERSION"):
                for url in ("", "https://gitlab.invalid.", "https://gitlab.invalid/group.", f"https://{self.SECRET}@gitlab.invalid.",
                            "https://other.invalid."):
                    for value in ("tlsv1", "", f"/other-ca-{self.SECRET}"):
                        key = f"http.{url}{name}"
                        with self.subTest(scope=scope, key=key, value=value):
                            self.git_config(key, value, scope=scope)
                            self.assert_refused(self.run_check(), why)
                            self.git_config("--unset", key, scope=scope)
        (self.d / "home" / "gitconfig").write_text("[http]\n\tsslVersion\n", encoding="utf-8")  # a bare key
        self.assert_refused(self.run_check(), why)
        (self.d / "home" / "gitconfig").write_text("", encoding="utf-8")
        for key in ("http.sslCipherList", "http.https://gitlab.invalid.sslVersion"):
            with self.subTest(env_key=key):
                env = dict(self.env)
                self.env.update({"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": key, "GIT_CONFIG_VALUE_0": "/other-ca"})
                self.assert_refused(self.run_check(), why)
                self.env = env
        self.assertEqual(self.run_check().returncode, 0)

    def test_ssl_verify_true_or_bare_passes(self):
        self.git_config("http.sslVerify", "true")
        self.git_config("http.https://gitlab.invalid.sslVerify", "true")
        self.assertEqual(self.run_check().returncode, 0)
        (self.d / "home" / "gitconfig").write_text('[http]\n\tsslVerify\n', encoding="utf-8")  # a bare key is true
        self.assertEqual(self.run_check().returncode, 0)

    def test_the_new_checks_are_mutation_tested(self):
        """T933: each rule, removed from a COPY of the script, lets its bad input through."""
        text = self.SCRIPT.read_text(encoding="utf-8")
        mutants = {
            "GIT_SSL_CAINFO": ('[ -z "${GIT_SSL_CAINFO+x}" ] || fail', "true || fail"),
            "GIT_SSL_CAPATH": ('[ -z "${GIT_SSL_CAPATH+x}" ] || fail', "true || fail"),
            "GIT_SSL_NO_VERIFY": ('[ -z "${GIT_SSL_NO_VERIFY+x}" ] || fail', "true || fail"),
            "GIT_SSL_CERT": ('[ -z "${GIT_SSL_CERT+x}" ] || fail', "true || fail"),
            "GIT_SSL_KEY": ('[ -z "${GIT_SSL_KEY+x}" ] || fail', "true || fail"),
            "GIT_SSL_CERT_PASSWORD_PROTECTED": ('[ -z "${GIT_SSL_CERT_PASSWORD_PROTECTED+x}" ] ||', "true ||"),
            "sslverify": ('[ "$value" = true ] || exit 1', "true"),
            "GIT_SSL_VERSION": ('[ -z "${GIT_SSL_VERSION+x}" ] || fail', "true || fail"),
            "GIT_SSL_CIPHER_LIST": ('[ -z "${GIT_SSL_CIPHER_LIST+x}" ] || fail', "true || fail"),
            "sslversion": ('[ "$status" -eq 1 ] || fail "an http.sslVersion', 'true || fail "an http.sslVersion'),
        }
        keys = {"sslverify": ("http.sslVerify", "false"), "sslversion": ("http.https://gitlab.invalid.sslVersion", "tlsv1")}
        for name, (old, new) in mutants.items():
            with self.subTest(name):
                self.assertEqual(text.count(old), 1, old)
                copy = self.d / f"mutant-{name}.sh"
                copy.write_text(text.replace(old, new), encoding="utf-8")
                if name in keys:
                    self.git_config(*keys[name])
                else:
                    self.env[name] = ""
                run = subprocess.run(["sh", str(copy), str(self.d / "ca.pem"), str(self.d / "empty"), self.URL],
                                     cwd=self.d / "repo", env=self.env, capture_output=True, text=True, timeout=30, check=False)
                self.assertEqual(run.returncode, 0, "the mutant must let the bad input through: " + run.stderr)
                self.env.pop(name, None)
                if name in keys:
                    self.git_config("--unset", keys[name][0])
