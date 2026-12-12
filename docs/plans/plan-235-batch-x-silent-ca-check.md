# plan-235 — Batch X, last round: one silent fail-closed CA check

**Created:** 2026-12-12
**Based on:**
- `docs/plans/plan-222-sec-t932-03-silent-check-decision.md` (the user's decision of 2026-12-08, verbatim: "Decision: Replace them with one silent check"; § What this decides, point 3);
- `docs/artifacts/security-review-t947-sec-t932-03-observe-v1.md` (SEC-T947-01, SEC-T947-02 a to d; § 6, the check's shape);
- `docs/artifacts/security-review-t934-batch-x-round-2-v1.md` (SEC-T934-01, SEC-T934-02);
- `docs/artifacts/security-review-t904-batch-y-v1.md` (SEC-T904-03);
- `docs/artifacts/tracked-debt-register-v46.md` (§ 5 row X; § 6.2 item 52 point 18.2);
- `docs/plans/plan-232-next-release.md` Addendum 11 and `docs/checkpoints/checkpoint-045-release-v13.0.0.md` (point 18.1 met: the five words as required on the probe pipeline 3178398736 and the tag pipeline 3178841258, release-gate runner #59129270).

**Scopes:** `T979`, `T980`.

## User request (2026-12-12, verbatim)

> X go

## Approach

1. **T979** (devops-engineer), worktree `../worktrees/agent-devops-engineer-T979`:
   - **Point 18.2, SEC-T947-01, SEC-T947-02 (a, b):** in `.gitlab-ci.yml` `default.hooks.pre_get_sources_script`, replace the five T946 observation lines with one silent fail-closed check in the shape of T947 § 6: it prints nothing, changes no trust, and fails the job when the clone's resolved `http.sslCAInfo` for the token-free `"${CI_PROJECT_URL:?}.git"` is not the runner's CA file, when that file is missing or empty, or when `GIT_SSL_CAINFO` or `GIT_SSL_CAPATH` is set (even empty). T931's two lines stay byte-identical. Update the header comment. In `tests/functional/test_ci_hash_pins.py`, pin the one line exactly, remove the `echo` allowlist (`HOOK_OBSERVE_LINES` and what only it needs), keep or tighten `hook_guard_problems`, and add mutation cases (each dropped condition, a printing variant, a trust-setting variant, a changed lookup target). Correct the comment that over-claimed the guard. Rule SEC-T947-02 c and d (repo-local config; a shell executor now fails closed instead of reporting `no`) in the report.
   - **SEC-T934-01:** extend `scripts/check-git-ca-pin.sh` to refuse `GIT_SSL_VERSION` and `GIT_SSL_CIPHER_LIST` (set even empty) and to sweep `http.sslVersion` / `http.sslCipherList` (also URL-scoped) across scopes, failing closed, printing no value; verify the names against git's documentation; tests and the CONTRIBUTING wording.
   - **SEC-T934-02:** make the wording in CONTRIBUTING and the test comments say that the network-git tripwires are closed sets (name what they do not match); tighten what is cheap (for example `fetch-pack`, `http-fetch`, the dashed form), without claiming completeness.
   - **SEC-T904-03:** the `EOL_TABLE_DATE` comment names the function that really holds the table, once, in both places.
   - Not in scope: SEC-T881-02 (on hold, the user, 2026-11-21: "Keep the lock (Recommended)").
2. **T980** (security-engineer): review; verdict before the merge.
3. **Merge** on a green MR pipeline (proves the docker and dind runners) and the orchestrator's clean-worktree suite.

## The release-gate runner

The new check also runs in the three tag jobs on the release-gate runner, and no MR pipeline runs them. The five words read there on 2026-12-10 say the check's conditions held on that runner. Still, the first proof of the silent check on that runner is the next probe tag, which the release preparation runs before the real tag (with the user's approval at that moment). If it fails there, the probe fails and nothing is published. This is a point for the next-release checklist (register v47), replacing item 52 point 18.2.

## Constraints

- No `docker`. No change to runners, hosts, CI variables or project settings.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.
- Subagents do not push or merge.

## Approval

- [ ] Approved by the user

## Addendum 1 — T979 result (2026-12-12)

- **T979** (devops-engineer): `2b2be4fe`. The five observation lines are replaced by one line (T931's two lines byte-identical):
  `test "$(git config --get-urlmatch http.sslCAInfo "${CI_PROJECT_URL:?}.git" 2>/dev/null)" = "${CI_SERVER_TLS_CA_FILE:?}" && test -f "${CI_SERVER_TLS_CA_FILE}" && test -s "${CI_SERVER_TLS_CA_FILE}" && test -z "${GIT_SSL_CAINFO+x}${GIT_SSL_CAPATH+x}" || exit 1`
- **Deviations from T947 § 6, accepted:** `|| exit 1` (without it a non-last failing condition of the AND list does not stop a `set -e` script, shown by the agent); `test -f` beside `test -s` (a directory passes `-s`). The `:?` guards can print one stderr line naming only the variable.
- **SEC-T934-01:** `check-git-ca-pin.sh` refuses `GIT_SSL_VERSION`, `GIT_SSL_CIPHER_LIST` and any `http.[<url>.]sslVersion` / `sslCipherList` key. **SEC-T934-02:** four plumbing commands and the dashed form added; the docs call both tripwires closed sets and list their gaps. **SEC-T904-03:** `eol_problems_of` named consistently.
- **Rulings by the agent, for T980:** SEC-T947-02 c narrower residue (the hook's working directory relative to a reused build dir is unverified; tag jobs use `GIT_STRATEGY: clone`); d resolved by design (a shell executor now fails closed). Residues: a user-named URL key; `GIT_SSL_KEY_TYPE` / `GIT_SSL_CERT_TYPE` not refused.
- **Orchestrator's check:** the line in `.gitlab-ci.yml` reproduced in a scratch harness (`sh -ec`, scratch global config): pass case continues with no output; `GIT_SSL_CAINFO=""`, `GIT_SSL_CAPATH` set, CA path a directory, CA file missing, a group-path key that outranks the runner's key, and no key each exit 1, stop before the next line and print nothing.
- **Suite (agent's worktree):** 3090 tests, OK (skipped=13); gates pass; `--print-drift` `[]`.

## Outcome (2026-12-12)

- **T980** (security-engineer): `docs/artifacts/security-review-t980-batch-x-silent-check-v1.md`, **PASS**. Fixed or closed: SEC-T947-01, SEC-T947-02 a, b and d, SEC-T934-01 (the `GIT_SSL_KEY_TYPE` / `GIT_SSL_CERT_TYPE` residue accepted as having no security bearing), SEC-T934-02, SEC-T904-03. Tracked-LOW for register v47 (batch X, devops-engineer): **SEC-T980-01** (the check does not cover a user-named URL key, `GIT_SSL_NO_VERIFY` or a false `sslVerify`), **SEC-T980-02** (the shell-executor wording states an unverified mechanism), **SEC-T947-02 c** (narrowed: repo-local config of a reused build dir; tag jobs not exposed).
- **Merge precondition met:** MR pipeline 3189377444 and branch pipeline 3189377043 at `dddc8bf1`, all 14 jobs green on two runners; in the job logs the new check runs silently before "Fetching changes".
- **For register v47:** the statuses above; batch X keeps SEC-T881-02 (on hold), SEC-T947-02 c, SEC-T980-01, -02; the next-release checklist replaces item 52 point 18.2 with: the next probe tag is the first run of the silent check on the release-gate runner (`GIT_SSL_CAPATH` and the project-URL lookup were never observed there); if it fails, the probe fails closed and nothing is published.
- **Tokens (harness counts):** T979 about 179k against 150k; T980 about 145k against 100k.
