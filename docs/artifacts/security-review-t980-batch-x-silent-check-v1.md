# Security Review T980: batch X last round, one silent fail-closed CA check (T979, plan-235), v1

**Based on:** `docs/plans/plan-235-batch-x-silent-ca-check.md` (Approach, The release-gate runner, Addendum 1); `docs/plans/plan-222-sec-t932-03-silent-check-decision.md` (§ What this decides, point 3); `docs/artifacts/security-review-t947-sec-t932-03-observe-v1.md` (SEC-T947-01, SEC-T947-02 a-d, § 6); `docs/artifacts/security-review-t934-batch-x-round-2-v1.md` (SEC-T934-01, SEC-T934-02); `docs/artifacts/security-review-t904-batch-y-v1.md` (SEC-T904-03); branch `agent/devops-engineer/T979` at `dddc8bf1` (code commit `2b2be4fe`) on develop `d9ebedfc`, read in the worktree and as the diff without ledger files; `PINNED_JOBS`, `APK_PERMITTED` and `eol_problems_of` read on develop; git's `Documentation/config/http.adoc` (master, read 2026-12-12) and `git-config(1)` exit codes from git-scm.com.
**The user's words (verbatim):** "Decision: Replace them with one silent check" (2026-12-08); "X go" (2026-12-12).
**Reviewer:** Security Engineer (read-only; no file changed; no test, docker or pipeline run by me)
**Date:** 2026-12-12

## Verdict: PASS

There is no CRITICAL, HIGH or MEDIUM finding. No Immutable Security Constraint is breached. No control that `security-guidelines.md` requires is omitted, removed, disabled or weakened:
- T931's two hook lines are byte-identical and still come first.
- The old five lines were observation-only and always exited 0. One fail-closed line replaces them.
- Every test change is equal or stricter (§ 3).

There are two new LOW findings, SEC-T980-01 and SEC-T980-02, for the register as tracked technical debt (batch X, owner @devops-engineer). The verdict is PASS on condition that the next register (v47) records them. That is the same register condition as T934 and T947.

**Merge precondition (plan-235 step 3, not a finding condition):**
- the MR pipeline must be green at the merge sha, with every job on the docker and dind runner classes past get_sources;
- the orchestrator's clean-worktree suite must pass.

I did not see the pipeline result. If a job fails at the new line, do not merge; the change goes back to T979. That is a correctness failure of the line on a correctly configured runner, not a security failure.

## 1. Scope

Reviewed against OWASP A02, A05, A08 and A09, Immutable Security Constraints 1, 3 and 4, and the rule that nothing may be weakened:

- `.gitlab-ci.yml:69-87`: the header comment and `default.hooks.pre_get_sources_script`. Also the header comment at `:44-50` (SEC-T904-03).
- `scripts/check-git-ca-pin.sh`: items 6 to 8.
- `tests/functional/test_ci_hash_pins.py`:
  - `HOOK_T931_LINES`, `HOOK_CA_CONDITIONS`, `HOOK_CA_CHECK`, `HOOK_REFUSED` and `hook_guard_problems`;
  - the guard call in `file_level_problems` (`:506-510`);
  - `is_network_git_line`, `NETWORK_GIT_SUBCOMMANDS` and `network_git_lines`;
  - the `TestCiT931CloneHookAndBranchFetches` mutation and behaviour cases;
  - `TestCheckGitCaPinScript` (item 8 cases and mutants);
  - `SCRIPT_SHA256`, `EOL_TABLE_DATE` and `review_problems`.
- `CONTRIBUTING.md:327-359`.

## 2. The hook line

```
test "$(git config --get-urlmatch http.sslCAInfo "${CI_PROJECT_URL:?}.git" 2>/dev/null)" = "${CI_SERVER_TLS_CA_FILE:?}" && test -f "${CI_SERVER_TLS_CA_FILE}" && test -s "${CI_SERVER_TLS_CA_FILE}" && test -z "${GIT_SSL_CAINFO+x}${GIT_SSL_CAPATH+x}" || exit 1
```

### 2.1 Fails closed on every condition of plan-222 point 3

| Condition (plan-222 point 3) | How the line fails | Test evidence (agent's suite; orchestrator's harness) |
|---|---|---|
| The resolved `http.sslCAInfo` for `"${CI_PROJECT_URL:?}.git"` is not the runner's CA file | Unequal strings, or an empty capture when no key resolves or git errors, make the first `test` fail, so `\|\| exit 1` runs. Lookup errors (a malformed config) go to `/dev/null`. | Cases: no key; another file; a URL-less key; a group-path key; a project-path key; `GIT_CONFIG_COUNT`; malformed config. A mutant with the server URL as target lets the project-path case through, which proves SEC-T947-02 a. |
| The CA file is missing or empty | `test -f` (regular file, after links) and `test -s` | Cases: missing, empty, a directory |
| `GIT_SSL_CAINFO` or `GIT_SSL_CAPATH` is set, even empty | `${NAME+x}` tests the name only, never the value | Cases: set empty for each, and `GIT_SSL_CAINFO` naming the CA file itself |
| `CI_PROJECT_URL` or `CI_SERVER_TLS_CA_FILE` is unset or empty | `:?` on `CI_SERVER_TLS_CA_FILE` makes the non-interactive shell exit. `:?` on `CI_PROJECT_URL` ends only the subshell, but the empty capture then fails the comparison, so `exit 1` follows. | Cases for each; the next line ("the clone") is not reached |

The tests also run each case under both `sh -ec` and `bash -ec`, followed by a line that stands for the clone. Each failing case stops before that line. The test also asserts that the git configuration is unchanged.

### 2.2 Prints nothing

- The lookup's stdout is captured by `$(...)` and only compared.
- Its stderr goes to `/dev/null`.
- `${…+x}` expands to `x` or nothing.
- No command prints.

The one exception is a `:?` error. The shell expands the word before it applies the redirect, so the message reaches stderr. It names the variable only, and the test asserts exactly one stderr line, holding the variable name and no value. The runner's own command echo (`$ test "$(git config …`) shows the unexpanded text with variable names only, as T947 observed for the previous lines.

**Holds.**

### 2.3 Changes no trust

The line runs `test` and a read-only `git config --get-urlmatch`. It exports nothing and writes no configuration; the test compares the global config file before and after.

**Holds.**

### 2.4 T931's lines are byte-identical

The diff shows both as unchanged context, and the test pins the whole hook exactly. **Holds.**

### 2.5 Deviations from T947 § 6

Both are right.

- **`|| exit 1`.** Under `set -e`, a failing command of an AND list that is not the last one does not stop the shell (POSIX 2.14 `set -e`). Without `|| exit 1`, three of the four conditions would never fail a job. The mutant "the fail-closed exit dropped" shows this: it reaches the next line. My § 6 example was wrong on this point.
- **`test -f` beside `test -s`.** A directory passes `-s`, so `-f` is needed; the "directory" case proves it. This matches item 1 of `check-git-ca-pin.sh`.

### 2.6 Can it break a correctly configured docker or dind runner?

On these runners, T947 observed all of the following in all 14 jobs:
- the runner writes `http.<host>.sslCAInfo` to the CA file;
- the CA file is a non-empty regular file;
- `GIT_SSL_CAINFO` is unset.

Two things change:

1. **The lookup target is now the project URL.** A host-only key also matches `https://<host>/<group>/<project>.git`, so the runner's key resolves unless a more specific key exists. If one exists, failing is the intended behaviour.
2. **`GIT_SSL_CAPATH` was never observed.** A runner that exports it would now fail every job, which is also intended.

`CI_PROJECT_URL` is a predefined variable in the get_sources environment, as `CI_SERVER_URL` was. The MR pipeline is the proof (merge precondition above).

### 2.7 Risk on the release-gate runner until the next probe tag

The five words read on 2026-12-10 (runner #59129270) cover:
- the CA variable;
- the non-empty file;
- the resolved key for the server URL, equal to the file;
- `GIT_SSL_CAINFO` unset.

They do not cover `GIT_SSL_CAPATH` or the project-URL lookup. If either fails there, the probe tag's three jobs fail before the clone. That makes the failure availability only, and it is fail-closed: nothing is published. Treat the probe tag as the first proof, as plan-235 says, and carry it to the next-release checklist (register v47) in place of item 52 point 18.2.

**Acceptable.**

## 3. Tests

### 3.1 The allowlist guard (SEC-T947-01)

`hook_guard_problems` now accepts a hook line only in two shapes:
- one of the two exact `HOOK_T931_LINES`;
- or a line ending in ` || exit 1` whose body, split on ` && `, is exactly the four `HOOK_CA_CONDITIONS` as a multiset: each once, in any order.

`HOOK_REFUSED` still runs on every line, and now also refuses `echo`.

I checked whether a printer could be smuggled in. None of the four conditions contains ` && `, so any added text or command produces a fifth element or a changed element, and the line fails. Text after `|| exit 1` breaks the suffix match.

The guard does not read `DEFAULT_HOOKS`, so editing that constant and the file together still fails. `PRINTS_A_VALUE` now includes the printers SEC-T947-01 named, each refused:
- `printenv`;
- `printenv | base64`;
- `head -c 64`;
- `od -c`;
- `git config --list`;
- `git var -l`;
- `… || git config --list`.

`SETS_THE_CA` adds a `GIT_SSL_CAINFO=` prefix on the check, and `|| <set CA>` and `|| GIT_SSL_NO_VERIFY=1` variants.

### 3.2 Removed items, and what replaced them

| Removed | Replaced by |
|---|---|
| `HOOK_OBSERVE_LINES`, `HOOK_OUTPUT_WORDS`, `HOOK_ECHO`, `HOOK_FIXED_ECHO`, `HOOK_CA_KEY`, `HOOK_CA_READ` | The allowlist of shapes. It is stricter: no line can hold any TLS key, program or word outside the four exact conditions. |
| The "observation allowlist edited too" arm of `_hook_mutation_refused` | Moot: there is no allowlist left to edit. |
| The two observation tests | `CHECK_MUTANTS` (16 in-place mutants, each refused by both the guard and the exact pin), `CHECK_CASES` (18 behaviour cases under sh and bash) and the load-bearing test (each condition dropped lets its bad case through). |
| T946's narrowing of T931's `assertNotRegex(echo\|printf\|env\|set)` to `hook[:2]` | That assertion is restored to the whole hook, which is stricter. |

There is also a control test: the reordered conditions pass the guard but fail the exact pin. This shows the split of duties stated in the docstring.

**Net: nothing weakened.**

### 3.3 Is the SEC-T947-01 comment now accurate?

Yes. The docstring of `hook_guard_problems` says:
- what the guard enforces (shapes and `HOOK_REFUSED`);
- that an edit of `DEFAULT_HOOKS` plus the file still fails;
- that an edit which also changes `HOOK_T931_LINES`, `HOOK_CA_CONDITIONS` or the function is stopped only by review;
- that order and completeness are the exact pin's job.

That matches the code.

## 4. Findings

| ID | Severity | OWASP | Location | Description | Remediation |
|---|---|---|---|---|---|
| **SEC-T980-01** | SECURITY:LOW | A02 / A05 | `.gitlab-ci.yml:87` | **The hook check covers fewer of the clone's trust inputs than `check-git-ca-pin.sh` covers for the fetches.**<br>(a) **A key whose URL names a user**, such as `http.https://gitlab-ci-token@<host>.sslCAInfo`. git's `http.<url>.*` rules say a user-less key matches a URL with any user "at a lower precedence than a config key with a user name". So for a clone URL that carries that user, the key outranks the runner's host key, and the token-free lookup does not see it. (Whether the runner's clone URL carries the user depends on the runner version and feature flags; not verified.)<br>(b) **`GIT_SSL_NO_VERIFY`, or a `http.[<url>.]sslVerify` that is false.** Either turns the clone's verification off, and the check does not test them.<br>Sources that could set these:<ul><li>CI/CD variables, including `GIT_CONFIG_COUNT/KEY/VALUE` (Maintainer or above);</li><li>the runner's `environment`;</li><li>the helper image's system config;</li><li>job-level `variables` of a branch job. The tag jobs' and the file's `variables` are pinned exactly.</li></ul>Plan-222 point 3 named exactly `GIT_SSL_CAINFO`/`GIT_SSL_CAPATH` and the resolved CA, and T979 implements that exactly. So this is a narrower defense-in-depth residue, not a defect of the fix. The source of trust is still the runner's pin. | In a later round, extend the line in the same silent, fail-closed shape:<ul><li>add `${GIT_SSL_NO_VERIFY+x}` to the `-z` test;</li><li>add a condition that no `http.[<url>.]sslVerify` resolves to false for the project URL (a status-aware `--bool --get-urlmatch`; only "no key" or `true` passes);</li><li>add either a second lookup for the user form of the clone URL, built from `CI_SERVER_PROTOCOL`, `CI_SERVER_FQDN` and `CI_PROJECT_PATH` with the fixed user `gitlab-ci-token` and no token, or a sweep that fails when any `http.<url>.sslCAInfo`/`sslCAPath` whose URL names a user exists.</li></ul>Then extend `HOOK_CA_CONDITIONS`, `CHECK_MUTANTS` and `CHECK_CASES`, and prove the new line on docker, dind and a probe tag before relying on it. |
| **SEC-T980-02** | SECURITY:LOW | A05 (documentation accuracy) | `.gitlab-ci.yml:81-82`; `CONTRIBUTING.md:74-75` of the hunk ("a shell executor included (which writes the key to another file)") | **The comment states as fact that a shell executor "writes the runner's key to another file".** T947 verified from runner source only that a shared env skips the `--global` write. Where, or whether, it writes the key instead is not verified (not by me, and no source reading is cited). The safety conclusion holds either way: if the lookup does not see the key, the job fails closed; if it sees a key that names the CA file, the check passes correctly. Only the stated mechanism is unproven. | Reword to: "a shared-env (shell) executor does not write the `--global` key (T947 § 2 check 4), so unless git resolves the CA file for the project URL another way, this line fails closed." Or cite the runner source that shows the other file. |

### 4.1 Observations (no finding)

- **The test pins four documented gaps as not matched** (`git f origin`, `g''it fetch`, `"$G" fetch origin`, `git upload-pack x`). This keeps CONTRIBUTING honest. A later tightening must also edit those assertions, which is intended.
- **The dashed-form regex** matches `git-fetch-pack` by backtracking from `fetch`, and does not match `git-core` or `check-git-ca-pin.sh`. `network_git_lines` now reads basenames, so `/usr/bin/git` and `git-<sub>` count.
- **I did not recompute the `scripts/check-git-ca-pin.sh` sha256** (I have no shell). The suite fails on a mismatch, and the content behind the new hash is the diff reviewed in § 5.

## 5. SEC-T934-01, SEC-T934-02, SEC-T904-03

### SEC-T934-01: `scripts/check-git-ca-pin.sh` item 8

- **The two variables.** `GIT_SSL_VERSION` and `GIT_SSL_CIPHER_LIST` are refused by name (`${NAME+x}`), even when empty, and the messages name the variable only. git's `http.adoc` confirms that `GIT_SSL_VERSION` overrides `http.sslVersion`. My fetch of `http.sslCipherList` was cut off before its override line. The agent's citation and git's long-standing documentation name `GIT_SSL_CIPHER_LIST`.
- **The sweep.** `pinned_git config --get-regexp '^http\.(.+\.)?ssl(version|cipherlist)$'`:
  - matches git's canonical lower-case variable names and any URL subsection;
  - reads every scope git reads, including `GIT_CONFIG_*` and local scope from the job's working directory;
  - sends stdout and stderr to `/dev/null`;
  - passes only on exit 1 ("no such key"). Exit 0 (a key exists, whatever its value, bare or empty) and every other status (an invalid file, an invalid regexp, 128) fail closed.
- **Tests:** local and global scope; three name spellings; five URL forms, including one with a secret user name and another host; three values, including empty and a secret value; a bare key; two `GIT_CONFIG_COUNT` keys; and three script mutants, each shown to let its bad input through. `assert_refused` asserts no secret, URL or path in stderr and empty stdout.
- **CONTRIBUTING wording:** accurate.
- **Residue named by the agent:** `GIT_SSL_KEY_TYPE` / `GIT_SSL_CERT_TYPE`. `http.adoc` lists `http.sslCertType` / `http.sslKeyType` as client certificate and key types; I did not confirm the environment overrides. Only the client side of the connection uses them; they do not change server verification or the trust anchor, and the client certificate and key variables are already refused.

**Ruling: fixed. The residue is accepted as having no security bearing, and no id stays open.** The family-wide `GIT_SSL_*` test that T934 suggested would cover all such names. It stays optional.

### SEC-T934-02: closed-set wording and tightening

- `NETWORK_GIT_SUBCOMMANDS` adds `fetch-pack`, `http-fetch`, `send-pack` and `http-push`, and the dashed form is matched in both tripwires.
- CONTRIBUTING, the constant's comment and both function docstrings now call them tripwires over closed sets. They name what is not matched: aliases, split, quoted or computed words, `eval`, other plumbing or helpers, promisor lazy fetches, other network programs, and non-`.py`/`.sh` scripts and `python -m`.
- They also say that in the branch jobs, review is the control.
- The claim "in the three tag jobs every line is pinned exactly" holds. I checked `PINNED_JOBS` on develop: all three tag jobs pin `before_script` and `script` exactly, and their keys exactly.

**Ruling: fixed.** The overclaim is gone, the cheap tightenings are in, and the remaining gaps are the documented limit of a tripwire, not an open id.

### SEC-T904-03

`eol_problems_of` (develop `:817`) holds the table; `eol_image_problems` (`:811-814`) parses the images and calls it. The `.gitlab-ci.yml` header, the `EOL_TABLE_DATE` comment and the `review_problems` message now all name `eol_problems_of`, and say that `eol_image_problems` calls it. **Ruling: fixed.**

## 6. Rulings on SEC-T947-01 and SEC-T947-02

| ID | Ruling | Basis |
|---|---|---|
| SEC-T947-01 | **Fixed** | Allowlist of shapes; accurate docstring; the named printers are among the mutation cases (§ 3.1, § 3.3). |
| SEC-T947-02 a | **Fixed** | Lookup target is the token-free `"${CI_PROJECT_URL:?}.git"`. A project-path key is refused, and the server-URL mutant is shown to miss it. Under git's path-prefix rule this is the same target as the clone URL's path. (The user-name residue is SEC-T980-01 a.) |
| SEC-T947-02 b | **Fixed** | `${GIT_SSL_CAPATH+x}` is in the `-z` test; there are a case and a mutant. |
| SEC-T947-02 c | **Narrowed, stays tracked-LOW** | Repo-local config takes part in the lookup only if the hook's working directory is the reused repository; that is still unverified. If it is, a poisoned `.git/config` key that outranks the runner's key fails the job closed. If it is not, such a key could steer a branch job's fetch on a reused docker or dind build dir, and the check would not see it. The three tag jobs use `GIT_STRATEGY: clone` (pinned exactly), so they are not exposed there. Remediation: confirm the helper's working directory from gitlab-runner source at the runner version in use, or add a silent sweep of `"${CI_PROJECT_DIR:?}/.git/config"` for `http.<url>.sslcainfo`/`sslcapath`, in the shape of item 5 of `check-git-ca-pin.sh`. |
| SEC-T947-02 d | **Closed (resolved by design)** | Before, a false `no` was possible. Now a shell executor whose key the lookup does not resolve fails closed (an availability outcome), and one whose key it does resolve passes correctly. The wording of the mechanism is SEC-T980-02. |

## 7. OWASP notes

- **A02:** the check makes the job-token clone refuse a missing or overridden CA pin. SEC-T934-01 closes the TLS version and cipher downgrade path for the fetches. The residues are SEC-T980-01 and SEC-T947-02 c.
- **A05:** the hook is pinned exactly and guarded by shape. No job can opt out (the `hooks`/`inherit` refusal is unchanged).
- **A08:** the script hash was updated with the reviewed change. The tag jobs stay pinned line by line, and the tripwires are tightened and honestly described.
- **A09:** no value, path, URL or token reaches the job log. On a failure the log shows only the runner's echo of the unexpanded command and, at most, one stderr line naming a variable. A failed job is therefore visible as a red job, which the always-exit-0 lines were not; that is the gain § 6 of T947 asked for.

## VERDICT: PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 2 new (SEC-T980-01, -02); 6 prior in scope | 5 prior closed: SEC-T947-01, SEC-T947-02 b, SEC-T934-01, SEC-T934-02, SEC-T904-03 (SEC-T947-02 a and d closed as parts) | 3 tracked: SEC-T980-01, SEC-T980-02, SEC-T947-02 c (narrowed) |

### Justification
- The line implements plan-222 point 3 exactly. It fails closed on each named condition, under both sh and bash, before the next line. It prints nothing beyond a `:?` variable-name line, changes no trust, and leaves T931's lines byte-identical (§ 2).
- Both deviations from T947 § 6 are corrections (§ 2.5).
- The guard is now an allowlist with an accurate comment, and no test was weakened (§ 3).
- SEC-T934-01, SEC-T934-02 and SEC-T904-03 are fixed (§ 5).
- The two new LOWs are a narrower defense-in-depth residue (SEC-T980-01) and the wording of an unverified mechanism (SEC-T980-02). Neither breaches a constraint or weakens a required control.
- The release-gate risk is availability only, and fail-closed (§ 2.7).

### Conditions (if CONDITIONAL_PASS)
- None; the verdict is PASS. PASS requires that register v47 records:
  - SEC-T980-01, SEC-T980-02 and SEC-T947-02 c as tracked LOW (batch X, owner @devops-engineer);
  - SEC-T947-01, SEC-T947-02 a/b/d, SEC-T934-01, SEC-T934-02 and SEC-T904-03 as fixed or closed;
  - the release-gate probe-tag proof as the checklist item that replaces item 52 point 18.2.
- Merge precondition (plan-235 step 3): a green MR pipeline at the merge sha on the docker and dind runners, and the orchestrator's clean-worktree suite.

### Blockers (if FAIL)
- None. Not blocked: I lacked the MR pipeline result, and the merge precondition covers it.

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | No (not touched) | 0 |
| A02: Cryptographic Failures | Yes | 1 (SEC-T980-01) |
| A03: Injection | Yes (hook and script use only fixed predefined variables, quoted; no user input) | 0 |
| A04: Insecure Design | Yes (fail-closed design, release-gate availability) | 0 |
| A05: Security Misconfiguration | Yes | 2 (SEC-T980-01 shared with A02; SEC-T980-02) |
| A06: Vulnerable Components | No (no dependency change) | 0 |
| A07: Auth Failures | Yes (job-token clone path) | 0 |
| A08: Data Integrity Failures | Yes (script hash, exact pins, tripwires) | 0 |
| A09: Logging & Monitoring | Yes (log content; failure now visible) | 0 |
| A10: SSRF | No (no new request) | 0 |

## Gate Verdict
**Gate:** security
**Verdict:** PASS
**Task:** T980 (reviews T979, plan-235)
**Open findings:** SEC-T980-01 (LOW), SEC-T980-02 (LOW), SEC-T947-02 c (LOW, narrowed); all tracked debt, batch X, owner @devops-engineer
**Merge precondition:** green MR pipeline at the merge sha (docker and dind) and the clean-worktree suite

## Orchestrator's addendum (2026-12-12)

Extracted verbatim from the T980 report and committed by the orchestrator. Merge precondition, checked: MR pipeline 3189377444 and branch pipeline 3189377043 at `dddc8bf1`, all 14 jobs green on two runners (gitlab-runner-16026 and -16027). In job logs 18910016457 and 18910016462 the hook runs T931's two lines, then the new check, with no output line, then "Fetching changes"; no `ca-file-var=` word appears. The clean-worktree suite at the merge sha is recorded in plan-235's Outcome.
