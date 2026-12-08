# Security Review T947: SEC-T932-03 observation (T946, plan-221), v1

**Based on:** `docs/plans/plan-221-sec-t932-03-observe.md`; `docs/artifacts/security-review-t932-batch-x-v1.md` § 2 (SEC-T920-03 row), § 3 (SEC-T932-03) and § 5; branch `agent/devops-engineer/T946` commit `49fcac80` on `336af01d`, read in the worktree and compared region by region with develop `5d8a4127` (`.gitlab-ci.yml` `default`, `tests/functional/test_ci_hash_pins.py`); gitlab-runner source at `0d2e83fd1efbeb8f20c2191a80b487fc253d892d` (`shells/abstract.go`, `common/build.go`, read from gitlab.com raw); the orchestrator's runtime evidence of 2026-12-08: pipelines 3169560474 (push) and 3169560570 (MR) on `49fcac80`, both green, 14 jobs, per-job table and raw traces (traces 18758088568 and 18758087353 read in full for the get_sources section).
**Reviewer:** Security Engineer (read-only; no file changed, no test run, no docker)
**Date:** 2026-12-08

## Verdict: PASS

There is no CRITICAL, HIGH or MEDIUM finding. No Immutable Security Constraint is breached. No control that `security-guidelines.md` requires is omitted, removed, disabled or weakened: the T931 fail-closed lines are byte-identical, and no assertion was weakened without an equal or stronger replacement. There are two new LOW findings, SEC-T947-01 and -02. Each goes to the register as tracked technical debt (batch X, owner devops-engineer). The verdict is PASS on condition that the next register records both. SEC-T932-03 is closed by observation for the docker and dind runners. It stays tracked-LOW for the release-gate runner until the first `v*` tag pipeline (§ 5).

## 1. Scope

Reviewed against OWASP A02, A05, A08 and A09, the Logging rule, Immutable Security Constraints 1, 3 and 4, and "nothing weakened":
- `.gitlab-ci.yml:56-73`: the T946 comment and five observation lines appended to `default.hooks.pre_get_sources_script`.
- `tests/functional/test_ci_hash_pins.py`:
  - `HOOK_OBSERVE_LINES` and `DEFAULT_HOOKS` (`:194-211`).
  - The guard regexes and `hook_guard_problems` (`:212-242`).
  - The guard call in `file_level_problems` (`:507-511`).
  - The class `TestCiT931CloneHookAndBranchFetches` (`:2556-2693`): `test_the_file_as_it_is_passes`, `test_mutation_another_default_hook_is_refused`, `PRINTS_A_VALUE`, `SETS_THE_CA`, `_hook_mutation_refused`, `test_mutation_an_observation_line_changed_in_place_is_refused` and `test_the_observation_lines_exit_0_and_print_only_fixed_words`.
- Runtime: the get_sources sections of jobs 18758088568 (`unit-tests`, `gitlab-runner-16025-dind`, MR) and 18758087353 (`sync-no-diff`, `gitlab-runner-16025-docker`, push), and the orchestrator's 14-row table.

## 2. Checks

| # | Check | Result |
|---|---|---|
| 1 | No line can print a path, URL, value or token | **Holds for the five pinned lines.** Each line prints only one literal from `echo <word>=yes` or `echo <word>=no`. The two `git config --get-urlmatch` reads have their output discarded (`>/dev/null 2>&1`) or captured by `$(...)` with stderr discarded, and the capture is only compared by `test ... = ...`, never printed. `${GIT_SSL_CAINFO+x}` expands to `x` or nothing, never to the value. No line names `TOKEN`, enables tracing or writes a file. In both traces, the runner's command echo (`$ test -n "${CI_SERVER_TLS_CA_FILE:-}" && ...`) shows the unexpanded script text with variable names only. The output lines are exactly `ca-file-var=yes`, `ca-file-nonempty=yes`, `clone-ca-config=yes`, `clone-ca-is-ca-file=yes` and `git-ssl-cainfo-var=no`, with no path, URL or value. The guard that stops a future line from printing is weaker than its comment claims: see SEC-T947-01. |
| 2 | Every line exits 0, the fail-closed line is unchanged, no line changes trust | **Holds.** Each line has the shape `A && echo w=yes \|\| echo w=no`. If `A` fails, the `\|\|` branch runs, and `echo` exits 0. Under `sh -e`, failures inside an AND-OR list do not abort the shell. The test runs each line under `sh -ec` in five fact combinations and asserts return code 0, empty stderr and exactly one `word=yes\|no` line. The marker path, temp dir and URL are asserted absent. `GIT_CA_PATH_EMPTY="$(mktemp -d)"` and `git config --global http.sslCAPath "${GIT_CA_PATH_EMPTY:?}"` are byte-identical to develop and still come first. The mutation "the observation lines before the config line" pins that order. No new line writes config, exports a variable or sets a `GIT_SSL_*` value: they are `test` checks and read-only `git config --get-urlmatch` calls. |
| 3 | The guard and mutation cases are real; nothing weakened | **Holds, with the limit in SEC-T947-01.** `file_level_problems` still requires `default.hooks == DEFAULT_HOOKS`, and now also runs `hook_guard_problems` on every hook line. `_hook_mutation_refused` asserts two things for each mutation: (a) the guard refuses the line even when it is added to the observation allowlist, which simulates an editor who also changes the constant; and (b) the file check reports both the exact-pin failure and a `hook line ...` guard problem. `PRINTS_A_VALUE` has 10 cases: an unredirected read, `2>&1`, echoed variables, `printf`, `cat`, a redirect to a file, `set -x` and `GIT_TRACE_CURL`. `SETS_THE_CA` has 7 cases: a global sslCAInfo in any case, a URL-scoped key, option b's pin, `sslVerify false`, `export GIT_SSL_CAINFO`, and a `GIT_SSL_CAINFO=` prefix on a pinned line. The in-place mutations of observation lines 2, 4, 5 and 6 are refused by both the guard and the pin. All five T931 mutation forms are kept, and two T946 forms are added. The one relaxed assertion is T931's `assertNotRegex(echo\|printf\|env\|set)`, which now covers `hook[:2]` instead of the whole hook. It was relaxed by necessity and is replaced by `hook[2:] == HOOK_OBSERVE_LINES` (exact), `hook_guard_problems(hook) == []`, and the unchanged `assertNotIn("TOKEN", ...)`. Net: not weakened. |
| 4 | The source reading holds | **Holds in substance; line numbers not verified** (the rendering had none, and the scratchpad copies were not at the stated path). Read in `shells/abstract.go` at `0d2e83fd`: `writeGetSourcesScript` calls `b.writeGitSSLConfig(w, info.Build, []string{"--global"})` inside `if !info.Build.IsSharedEnv()`, before the `pre_clone_script` / `HookPreGetSourcesScript` hooks, which come before `writeCloneFetchCmds`. `writeGitSSLConfig` emits `git config` with key `fmt.Sprintf("http.%s.%s", host, config)` for each TLS variable that is set (`sslCAInfo`, `sslCert`, `sslKey`). In `common/build.go`: `IsSharedEnv()` returns `b.ExecutorFeatures.Shared`, and the CA file variable (`tls.VariableCAFile`, as a file variable) is added only if `b.TLSData.CAChain != ""`. "Only the shell executor is a shared env" is not verified from source by me. The docker and dind runtime result (`clone-ca-config=yes`) confirms the non-shared path for those runners. |
| 5 | Does the observation close SEC-T932-03? | See § 5. |
| 6 | Keep the lines or remove them? | See § 6. |

## 3. Findings

| ID | Severity | OWASP | Location | Description | Remediation |
|---|---|---|---|---|---|
| **SEC-T947-01** | SECURITY:LOW | A09 / A05 | `tests/functional/test_ci_hash_pins.py:197-199, 212-242` | The comment says "an edit of both this constant and the file still cannot print a value or set a CA". `hook_guard_problems` is a denylist, so that claim is too strong. It refuses `echo` outside the fixed `word=yes\|no` form, plus `printf`, `env`, `set`, `cat`, `tee`, `export`, `sh`/`bash`, tracing, `TOKEN` and file redirects. It does not refuse other programs that print. Examples are `printenv` (`\benv\b` does not match inside `printenv`), `head`, `od`, `base64`, `awk`, `sed`, `git config --list` and `git var -l`, or a pipe such as `printenv \| base64`, which also defeats GitLab's log masking. Each of these would pass the guard if an editor also added the line to `HOOK_OBSERVE_LINES`. The primary control, the exact pin of `DEFAULT_HOOKS` with review on change, is intact, so this is a defense-in-depth gap plus an overclaim, not an exploitable path. | Make the guard an allowlist. Each hook line must fully match one of a few shapes: the two T931 lines exactly, or `test <test-expr> && echo <w>=yes \|\| echo <w>=no` where the test operands are only `-n`/`-f`/`-s`/`-z` on `${VAR:-}` / `${VAR+x}` or the pinned `$(git config --get-urlmatch http.sslCAInfo "${CI_SERVER_URL:-}" 2>/dev/null)` comparison. Also refuse `\|`, backticks and any `$(` other than that one. Correct the comment to say what is actually enforced. Add `printenv`, `head -c 64 "${CI_SERVER_TLS_CA_FILE:-}"` and `git config --list` to `PRINTS_A_VALUE`. |
| **SEC-T947-02** | SECURITY:LOW | A02 | `.gitlab-ci.yml:71-73` | The observation does not fully match the clone's trust inputs, in four ways. (a) It resolves `http.sslCAInfo` for `CI_SERVER_URL` (scheme and host), not for the clone URL (host and project path). A more specific `http.<url-with-path>.sslCAInfo`, for example in the helper image's system config, could apply to the clone and not to this lookup. (b) It checks `GIT_SSL_CAINFO` but not `GIT_SSL_CAPATH`. An inherited `GIT_SSL_CAPATH` would override T931's empty `http.sslCAPath`, and nothing would report it (SEC-T920-03's side). (c) The push trace shows "Reinitialized existing Git repository", so the build dir is reused on the docker runners. I did not verify the hook's working directory, so whether a repo-local `.git/config` takes part in the lookup is unknown. (d) On a shared-env (shell) executor the runner does not write the `--global` key, so the lines would print `clone-ca-config=no` even if the clone were pinned another way. This is a false negative, not breakage. None of these weakens a control. They limit what the observation proves. | If the lines are kept (see § 6): use the token-free `"${CI_PROJECT_URL:-}.git"` as the urlmatch target in place of `CI_SERVER_URL`, as the T932 review suggested, and add `test -z "${GIT_SSL_CAPATH+x}" && echo git-ssl-capath-var=no \|\| echo git-ssl-capath-var=yes`. Pin both, with mutation cases. Before relying on a `no` from the release-gate runner, confirm its executor is not shell. |

## 4. Nothing weakened

- The T931 lines and their order are unchanged and pinned. The ordering mutation is new.
- `default` keys, `DEFAULT_TAGS`, `interruptible`, and the refusal of job-level `hooks`/`inherit` are unchanged. Every job, the three tag jobs included, therefore runs the same lines.
- The exact `DEFAULT_HOOKS` pin is kept, and the guard is added on top of it. The one narrowed assertion is covered in § 2, check 3.
- The new lines exit 0 by construction and by test, so they cannot break a clone on any runner, the release-gate runner included.

## 5. SEC-T932-03: closure scope

- **Docker and dind runners: closed by observation.** On `gitlab-runner-16025-docker`, `gitlab-runner-16026-docker`, `gitlab-runner-16025-dind` and `gitlab-runner-16027-dind`, all 14 jobs of pipelines 3169560474 and 3169560570 at `49fcac80` printed `ca-file-var=yes ca-file-nonempty=yes clone-ca-config=yes clone-ca-is-ca-file=yes git-ssl-cainfo-var=no`. In each job these lines came after "Getting source from Git repository" and before "Fetching changes", in the same helper context as the clone. That shows four things:
  - the runner exposes a non-empty CA file;
  - git resolves `http.sslCAInfo` for the server to exactly that file;
  - no `GIT_SSL_CAINFO` overrides it;
  - the clone did not fall back to the helper's default bundle file through an unset `sslCAInfo`.

  This agrees with the source reading (§ 2, check 4). Residue (SEC-T947-02 a to d): the urlmatch target is the server URL rather than the clone URL, `GIT_SSL_CAPATH` is not checked, and the effect of repo-local config is unverified. That git hands the resolved `sslCAInfo` to libcurl as its CA file is standard git behavior and was not observed directly.
- **Release-gate runner: stays tracked-LOW.** It runs only `v*` tag jobs, which did not run. The tag jobs inherit the same `default.hooks` (job-level hooks and `inherit` are refused), so the first `v*` tag pipeline prints the five words automatically. Close the residue there if all five read as above. If any reads `no`, first confirm that runner's executor (a shell executor gives a false `no`, SEC-T947-02 d), then take option b to the user. Because the lines never fail, the tag pipeline cannot be broken by them.

## 6. Keep or remove the lines: recommendation

Keep them unchanged until the first `v*` tag pipeline has printed them on the release-gate runner, because that is the only remaining proof. After that, I recommend replacing them rather than keeping them as a permanent tripwire. A line that always exits 0 alerts no one: a `no` in a green job log is seen only if someone reads it, so as a permanent control it is close to security theater.

Once all three runner classes have shown `yes`, replace the five lines with one fail-closed check that prints nothing and changes no trust, for example:

```
test "$(git config --get-urlmatch http.sslCAInfo "${CI_PROJECT_URL:?}.git" 2>/dev/null)" = "${CI_SERVER_TLS_CA_FILE:?}" && test -s "${CI_SERVER_TLS_CA_FILE}" && test -z "${GIT_SSL_CAINFO+x}${GIT_SSL_CAPATH+x}"
```

Pin it with mutation cases.

This option leaves the runner's own pin as the source of trust. It refuses the clone, which carries the job token, if that pin ever disappears or is overridden, and it does not rewrite trust the way option b's pin would. If the user prefers no behavior change, remove the lines after the tag proof and keep SEC-T932-03 closed by the recorded observation. Do not keep them silently forever.

## VERDICT: PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 2 | 0 | 2 (SEC-T947-01, SEC-T947-02; tracked debt) |

### Justification
- T946 adds observation-only lines that print fixed words only. This is shown by the code, by the `sh -ec` test, and by two runtime traces whose command echo shows variable names, not values.
- The lines always exit 0, leave T931's fail-closed lines unchanged and change no trust.
- The guard and mutation cases are real. The one narrowed T931 assertion is replaced by stricter exact-pin and guard checks.
- The source reading holds in substance.
- The runtime observation closes SEC-T932-03 for the docker and dind runners.
- The two LOW findings are a defense-in-depth overclaim in the guard (SEC-T947-01) and limits on what the observation proves (SEC-T947-02). Neither breaches a constraint or weakens a required control, so neither blocks.
- SEC-T932-03 stays tracked-LOW for the release-gate runner until the first `v*` tag pipeline.

### Conditions (if CONDITIONAL_PASS)
- None. PASS requires that the next register records SEC-T947-01 and SEC-T947-02 as tracked LOW (batch X, owner @devops-engineer), and records SEC-T932-03 as closed for docker/dind with the release-gate residue open.

### Blockers (if FAIL)
- None.

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | No (not touched) | 0 |
| A02: Cryptographic Failures | Yes | 1 (SEC-T947-02) |
| A03: Injection | Yes (hook lines: no user input; fixed variables only) | 0 |
| A04: Insecure Design | Yes (§ 6) | 0 |
| A05: Security Misconfiguration | Yes | 1 (SEC-T947-01, shared with A09) |
| A06: Vulnerable Components | No (no dependency change) | 0 |
| A07: Auth Failures | Yes (job-token clone path) | 0 |
| A08: Data Integrity Failures | Yes (CI pins, no job escapes the hook) | 0 |
| A09: Logging & Monitoring | Yes (log content of the hook) | 1 (SEC-T947-01) |
| A10: SSRF | No (no new request) | 0 |

## Orchestrator addendum (2026-12-08)

- The reviewer had no shell and did not find the agent's runner-source copies; the orchestrator confirms they are in the session scratchpad (`runner-src/`), outside the tree, and the reviewer verified the source against gitlab.com instead. Line numbers in § 2 check 4 stay unverified, as the review says.
- The orchestrator's own verification of `49fcac80`: diff read (the one narrowed T931 assertion is replaced by stricter checks, as § 2 check 3 says); clean-worktree suite 3064 OK, skipped=24 (two active ledger rows); pipelines 3169560474 and 3169560570 green; the five words extracted from all 14 job traces with a line-anchored match (`ca-file-var=yes ca-file-nonempty=yes clone-ca-config=yes clone-ca-is-ca-file=yes git-ssl-cainfo-var=no` in each).
- § 6 (keep until the tag proof, then replace with one fail-closed check or remove) is a recommendation for the user; it is recorded in plan-221's Outcome and not decided here.

