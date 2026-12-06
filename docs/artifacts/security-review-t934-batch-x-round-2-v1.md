# Security Review T934: T933 (plan-213, batch X round 2), v1

**Based on:** `docs/plans/plan-213-batch-x-round-2.md`; `docs/tasks/task-T934.md`; `docs/artifacts/security-review-t932-batch-x-v1.md` (SEC-T932-01, SEC-T932-02, the SEC-T920-04 row); branch `agent/devops-engineer/T933` (commits `99fff018`, `9b1d99f9`, `0678f9b7` on `590d3a9c`), read in the worktree `/home/emage/Code/emage/worktrees/agent-devops-engineer-T933`.
**Reviewer:** Security Engineer (read-only; no file changed, no test run, no docker, `tests/golden/held-out/` not opened, no secret or settings file read)
**Date:** 2026-12-06

## Verdict: PASS

No CRITICAL, HIGH or MEDIUM finding. No Immutable Security Constraint is breached, and no control that `security-guidelines.md` requires is omitted, removed, disabled or weakened. There are two new LOW findings (SEC-T934-01, SEC-T934-02). Each goes to the register as tracked-LOW. PASS stands on condition that register v39 records both and records exactly what stays open in § 2.

## 1. Scope and method

Read in full: `scripts/check-git-ca-pin.sh`; `refuse_url_specific_tls_keys` and `fetch_release_refs` in `scripts/publish-release.py`, plus its two callers of network git (`ensure_full_history`, the first fetch; `main` at about line 892 calls `fetch_release_refs` only); `tests/functional/test_publish_release_git_ca.py`, the `TestMainBuildsTheOpenerFirst` edit in `test_publish_release_api_ca.py`; `is_network_git_line`, `hook_and_fetch_problems`, `SCRIPT_HASH_JOBS`, `SCRIPT_SHA256`, `SCRIPT_IN_LINE`, `called_scripts`, `script_hash_problems` and `python_image_problems` in `test_ci_hash_pins.py`; the CONTRIBUTING.md paragraph on the other fetches (lines 321-339); the CI lines for `unit-tests`.

Not done, so each is unverified:
- No test or mutation was run. The agent's mutation results are agent-reported.
- The sha256 values in `SCRIPT_SHA256` were not recomputed (no shell).
- The shell tests for the check script were not read. They are new on this branch and I did not locate the file.
- git's `config --list -z` output shape (bare key as `name\0`, value as `name\nvalue\0`) is from git's documentation and from the test `test_real_git_output_has_the_shape_the_check_reads`, not from git source.

## 2. Rulings on the items under review

| Id | Ruling | Basis and what stays open |
|----|--------|---------------------------|
| **SEC-T932-01** | **Fixed** for what it named; narrower residue SEC-T934-01 | The script fails closed on the names `GIT_SSL_CAINFO`, `GIT_SSL_CAPATH`, `GIT_SSL_NO_VERIFY`, `GIT_SSL_CERT`, `GIT_SSL_KEY` and `GIT_SSL_CERT_PASSWORD_PROTECTED`, set even to an empty value (`${NAME+x}`, so no value is read and none is printed). It sweeps `^http\.(.+\.)?sslverify$` across every scope. A value other than the literal `true` is refused. A bare key counts as `true`, as git reads it. An empty value is refused, and git reads an empty boolean as false, so that is right. The check runs before the pinned fetches in `unit-tests` (before_script, after the `mkdir`) and in `main-develop-drift-check`. The drift gate gets the same check under `run-allowlisted.py`, which withholds `GIT_SSL_*` anyway. Stays open: other `GIT_SSL_*` names and the TLS-version keys are not covered (SEC-T934-01). Runtime proof is the first `develop` push (branch jobs) and the first `v*` tag pipeline (drift gate). |
| **SEC-T932-02** | **Fixed** for the three gaps as stated; residue SEC-T934-02 | (1) `is_network_git_line` now applies to every network git subcommand, and `hook_and_fetch_problems` requires the set of such lines to equal the pinned lines exactly. (2) `python_image_problems` takes any image whose last path segment, after the tag and digest are cut, is `python`, and requires it to equal `PYTHON_IMAGE` after `docker.io/library/` or `docker.io/` is stripped. A registry-prefixed form is therefore refused, and so is `index.docker.io/library/python`, which is fail-closed. The loop covers every job that is a mapping. A `{name: ...}` image is covered. (3) `ca-chain-check-node` is in `SCRIPT_HASH_JOBS`. `SCRIPT_IN_LINE` matches any `*.py` or `*.sh` path in any directory. `called_scripts` must equal `SCRIPT_SHA256`'s keys, and `tests/run.py` is pinned. A `$DIR/x.sh` or absolute path is read as relative, so it fails closed against the table. Stays open: the matcher and the list are closed sets (SEC-T934-02). |
| **SEC-T920-04** | **Fixed** (remainder closed in code) | `refuse_url_specific_tls_keys` runs inside `fetch_release_refs`, inside the temp-directory context, before the first fetch. `main` has no other route to a network git call, and `ensure_full_history` runs only after it. It uses `run_git`, so it runs under the allowlisted child environment. A git failure raises, which fails closed. Stays open as runtime proof only: the first `v*` tag pipeline (the `release` job has never run, so neither the `config --list` nor the fetches have been seen on the dedicated runner). SEC-T932-03 (the runner's clone CA file) is out of scope for this plan and unchanged. |

### Bypass analysis of `refuse_url_specific_tls_keys`

- **Parsing.** `config --list -z` gives `name\nvalue\0`, and a bare key gives `name\0`. `partition("\n")` therefore separates a bare key (`sep == ""`) from an empty value (`sep == "\n"`, `value == ""`). `run_git` calls `.strip()` on the output. That is harmless, because every entry ends in NUL and NUL is not whitespace in Python.
- **Case.** git lower-cases the section and variable name. The code lower-cases the whole name, so `http.<URL>.sslCAInfo` and `sslVerify` in any spelling match. Only the URL part loses its case, and that is irrelevant to the comparison.
- **Includes.** `config --list` applies `include.*` and `includeIf` by default and lists the result. The tests use `GIT_CONFIG_GLOBAL`, which `run_git`'s allowlist removes in production, so a global `[include]` can still come from `~/.gitconfig` and is still seen. `GIT_CONFIG_COUNT`, `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM` are not passed to the child, and `GIT_CONFIG_NOSYSTEM` only turns the system file off.
- **Bare keys and empty values.** A bare `sslVerify` passes (git reads true). An empty `sslVerify`, `sslCAInfo` or `sslCAPath` is refused. A bare URL-specific `sslCAInfo` is refused (value `""`, not the pin).
- **`http.<url>.sslverify` forms.** `re.fullmatch(r"http\..+\.sslverify"...)` with the optional subsection covers `http.sslverify` and the URL-specific form. The URL-less `http.sslcainfo` and `http.sslcapath` are skipped on purpose, because the `-c` pair of `tls_git_args` comes later and wins.
- **Order and scope.** The call is the first statement after the `GitTls` is built, before both fetches. Not-yet-written configuration (a hook, an `insteadOf` rewrite) is out of scope here, as it was before.
- **`GIT_SSL_*` and `GIT_SSL_NO_VERIFY`.** These are held back by the allowlist (`CHILD_ENV_NAMES` does not contain them), so the Python check does not need to test them. This is the control that carries them. That is unchanged.
- **Messages.** The two messages name no path, URL, key or value. The tests assert that a user marker, `/other-ca`, the host, the temp directory and the CA path are absent.

### Bypass analysis of `check-git-ca-pin.sh` (items 6 and 7)

- Item 6 tests names only, so a set variable with an empty value is caught, and no value is read or printed.
- Item 7 takes the first space as the end of the name. A URL subsection with a space in a `sslVerify` key reads as a wrong value and fails closed. A value with an embedded newline cannot reach `true` for every line, and git rejects such a boolean on use. Exit codes 0 and 1 of `--get-regexp` are accepted, anything else fails closed. The pipe-subshell `exit 1` maps to `fail`.
- The sweep is unchanged for `sslcainfo` and `sslcapath` and is consistent with item 7.

### The agent's remark: explicit `sslVerify=yes`, `1` or `on` is refused

**Acceptable.** The rule is "the value is the literal `true`". Everything else is refused, which is fail-closed and costs availability only: no verification is turned off by it. The runner's own keys are not affected, and nobody writes `yes` for `http.sslVerify` by accident when `git config --bool` writes `true`. The Python and shell checks use the same rule, which keeps the two equivalent. One small improvement is optional: the failure text could say "write `true`". It is not a finding.

## 3. Findings

| Id | Grade | OWASP | Location | Description | Remediation |
|----|-------|-------|----------|-------------|-------------|
| **SEC-T934-01** | SECURITY:LOW | A02 / A05 | `scripts/check-git-ca-pin.sh:52-58`, CONTRIBUTING.md:328-330 | The environment test is a list of six names, not the `GIT_SSL_*` family. git also reads `GIT_SSL_VERSION` and `GIT_SSL_CIPHER_LIST`, which can lower the TLS version or weaken the cipher list of the fetches. The matching keys `http.sslVersion` and `http.sslCipherList` (also `http.<url>.…`) are not swept either. `GIT_SSL_VERSION` etc. are my reading of git's documented environment, not re-checked in git source. None of these turns verification off or changes the trust anchor, so the exposure is a downgrade of the connection to the GitLab host, and the precondition is a Maintainer-written CI/CD variable (as for SEC-T932-01). Tag jobs are not exposed: `run-allowlisted.py` withholds all `GIT_SSL_*`. The plan named exactly the six, and T933 did exactly that, so this is a new, narrower residue, not a defect of the fix. | Replace the six tests with a family test: `env \| cut -d= -f1 \| grep -q '^GIT_SSL_' && fail "a GIT_SSL_* variable is set; it may not change the TLS settings of the fetches"` (names only). Extend the sweep with `^http\.(.+\.)?(sslversion\|sslcipherlist)$` and refuse any value. Add a shell test per name. Update the script hash. |
| **SEC-T934-02** | SECURITY:LOW | A08 (test integrity) | `tests/functional/test_ci_hash_pins.py`: `NETWORK_GIT_SUBCOMMANDS` (line 2170 on develop), `is_network_git_line` (467-474), `SCRIPT_IN_LINE` (627); CONTRIBUTING.md:338-339 | The tripwires are better but still closed sets, and the wording over-states them. (a) The subcommand list has seven names. Not matched: git's alias mechanism (`git -c alias.f=fetch f`), `git-fetch` in its dashed form (a hyphen after `git` keeps it out of the word match, by design), plumbing that reaches the network (`fetch-pack`, `http-fetch`), and a split string (`g''it fetch`). A lazy fetch from a promisor remote by `git checkout` or `git log` has no subcommand to match at all, but the jobs clone shallow, not partial. (b) `SCRIPT_IN_LINE` sees only `.py` and `.sh`. A script of another type or `python -m module` is not hashed, and `tests/run.py` is hashed but not the tests it discovers. (c) CONTRIBUTING.md says "any subcommand", which is not true of a fixed list. None of these weakens a control in place. Each lets a later unreviewed edit pass the tripwire. | (a) Pin the lines instead of looking for bad ones: in `BRANCH_FETCH_JOBS` jobs, require every `script`, `before_script` and `after_script` line to be in an exact allowlist (the existing pinned lines plus the exact apk, npm, pip and test lines), so an unknown line fails whatever it says. Keep the subcommand list as the second check. (b) Add `.mjs`, `.js`, `.cjs` to `SCRIPT_IN_LINE`, and refuse `python -m` and `node -e` outside an allowlist. (c) Reword to "the listed network subcommands (`NETWORK_GIT_SUBCOMMANDS`)". |

## 4. Nothing weakened

Each removed or loosened assertion has an equal-or-stricter replacement:
1. `test_publish_release_git_ca.py`: `assertIn("fetch", calls[0])` became `any("fetch" in call ...)`. The mutant (no `--git-ca-file` check) must still reach a fetch, and the order is now held by the happy-path test: `assertEqual(calls[0], ["config", "--list", "-z"])` and the exact list of non-fetch calls `[config, rev-parse]`. Equal or stricter.
2. `test_publish_release_api_ca.py`: the event list `[("opener", ca_file), ("git", "fetch")]` became `[("opener", ca_file), ("git", "config")]`. It still proves the API opener is built from the validated file before the first git call, and it now also proves the first git call is the config check. The "no fetch before the check" half is covered in `test_publish_release_git_ca.py` (item 1), and `TestNoOtherNetworkGitCall` still requires exactly two network git calls in the source. Equal.
3. `test_ci_hash_pins.py`: the fetch filter changed from `git` plus `fetch` to `is_network_git_line` (broader match), and `python_image_problems` from a `python:` prefix to a repository-part match (broader). `SCRIPT_HASH_JOBS` gained `ca-chain-check-node`, and `SCRIPT_SHA256` gained `tests/run.py` and the new hashes for the two scripts edited. All stricter. The hashes for `check-git-ca-pin.sh` and `publish-release.py` change with the edits; that is the designed review point of SEC-T918-01 and is why this review exists.
4. CONTRIBUTING.md adds text only and does not remove a rule (see SEC-T934-02(c) for one over-statement).

No security control in `security-guidelines.md` is omitted, removed, disabled or weakened. The two documented network git calls of `publish-release.py` still carry the `-c` pins, the allowlisted environment is unchanged, and messages still print no path, URL, key or value (Logging rule).

## 5. What remains unproven or open

- Runtime: `main-develop-drift-check` and `unit-tests` (the check with the new items 6 and 7, first `develop` push) and the three tag jobs (first `v*` tag pipeline, including `config --list -z` on the dedicated runner).
- SEC-T932-03 (which CA file the runner's clone trusts) is untouched by this plan and stays tracked-LOW.
- Not re-run by this reviewer: the suite, the agent's mutation runs, the sha256 recomputation, the GitLab CI lint, and the shell tests for the check script (not read).
- Open for the register: SEC-T934-01, SEC-T934-02, SEC-T932-03. SEC-T932-01, SEC-T932-02 and SEC-T920-04 are fixed as ruled in § 2, subject to the unverified items in this list.

## VERDICT: PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 2 | 0 | 2 (tracked debt, batch X: SEC-T934-01, SEC-T934-02) |

### Justification
SEC-T932-01 (environment and `sslVerify`), SEC-T932-02 (all three tripwire gaps) and the SEC-T920-04 remainder (`publish-release.py`) are fixed, and the Python check is placed before both fetches with no other route to a network git call. Explicit `sslVerify=yes|1|on` being refused is fail-closed and acceptable. The two new findings are LOW defence-in-depth and test-tripwire gaps that need a Maintainer-written variable or a later unreviewed edit. Nothing is weakened and no Immutable Security Constraint is breached. Under § Security Gate Protocol item 3, PASS stands once each LOW is tracked as technical debt in the next register.

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes (variable write precondition) | 0 |
| A02: Cryptographic Failures | Yes | 1 (SEC-T934-01) |
| A03: Injection | Yes (shell quoting, parsing of `-z` output) | 0 |
| A04: Insecure Design | Yes (fail-closed behaviour) | 0 |
| A05: Security Misconfiguration | Yes | 1 (SEC-T934-01, shared with A02) |
| A06: Vulnerable Components | Yes (image-digest pin; no dependency change) | 0 |
| A07: Auth Failures | Yes (token-bearing fetches) | 0 |
| A08: Data Integrity Failures | Yes (script and image pins, tripwires) | 1 (SEC-T934-02) |
| A09: Logging & Monitoring | Yes (messages print no value) | 0 |
| A10: SSRF | Yes (project URL only, no user information) | 0 |
