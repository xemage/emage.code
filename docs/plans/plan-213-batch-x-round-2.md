# plan-213 — Batch X round 2: the git environment pin, the pin-test tripwire gaps, the release script's fetches

**Created:** 2026-12-06
**Based on:**
- `docs/artifacts/security-review-t932-batch-x-v1.md` (SEC-T932-01, SEC-T932-02, the SEC-T920-04 remainder; SEC-T932-03 is out of scope);
- `docs/plans/plan-212-batch-x.md` (§ Outcome);
- `docs/artifacts/tracked-debt-register-v38.md` § 5 (batch X).

**Scopes:** `T933`, `T934`; then `T935` (register v39, planned separately after this round merges).

## User decisions (2026-12-06, verbatim)

The user's request: "X go, then v39". This follows the orchestrator's recommendation: "a short second round on batch X, then register v39", covering SEC-T932-01, SEC-T932-02 and the `publish-release.py` part of SEC-T920-04.

## Facts (the orchestrator's record)

- **SEC-T932-01.** In `unit-tests` and `main-develop-drift-check`, git runs in the raw job shell. `GIT_SSL_CAINFO` and `GIT_SSL_CAPATH` replace the `-c` pins (git reads them after its configuration); `GIT_SSL_NO_VERIFY` or `http.sslVerify=false` (any scope, also URL-specific) disables verification. `scripts/check-git-ca-pin.sh` sees none of these. Precondition: a Maintainer writes a CI/CD variable. Tag jobs are protected by `run-allowlisted.py`.
- **SEC-T932-02.** Three tripwire gaps in `tests/functional/test_ci_hash_pins.py`: (1) the branch-job fetch pin finds network git by `\bgit\b` plus `fetch`; `git pull`, `ls-remote`, `remote update`, `clone` escape; `network_git_lines` / `NETWORK_GIT_SUBCOMMANDS` exists only for the tag jobs. (2) `python_image_problems` checks only images starting `python:`; a registry-prefixed form escapes the exact-digest pin. (3) `called_scripts` reads only `scripts/*.py|sh` names in `SCRIPT_HASH_JOBS`; `ca-chain-check-node` and other directories are not covered.
- **SEC-T920-04 remainder.** `scripts/publish-release.py` runs its fetches via `tls_git_args` (`-c http.sslCAInfo`, `-c http.sslCAPath`) with an allowlisted child environment (`GIT_SSL_*` already withheld, SEC-T756-02), but has no check that a URL-specific `http.<url>.sslCAInfo/sslCAPath` or `sslVerify` key does not outrank the pins.
- The check script and the script-hash pins interlock: editing `check-git-ca-pin.sh` or `publish-release.py` requires updating `SCRIPT_SHA256` in the pin tests.

## Task Decomposition

1. **T933** (devops-engineer):
   1. **SEC-T932-01.** Extend `scripts/check-git-ca-pin.sh`: fail closed (names only, no value printed) if any of `GIT_SSL_CAINFO`, `GIT_SSL_CAPATH`, `GIT_SSL_NO_VERIFY`, `GIT_SSL_CERT`, `GIT_SSL_KEY`, `GIT_SSL_CERT_PASSWORD_PROTECTED` is set (even empty); widen the sweep so `^http\.(.+\.)?sslverify$` with any value other than `true` fails. Keep the messages free of path, URL, key and value. Shell tests for each variable and for `sslVerify=false` (plain and URL-specific), run on a throwaway copy of git config via `GIT_CONFIG_GLOBAL`.
   2. **SEC-T932-02.** (1) Cover every network git subcommand in `BRANCH_FETCH_JOBS` (reuse `network_git_lines`), require each such line to be a pinned line; mutations for `git pull` and `git ls-remote`. (2) Refuse any image whose repository part ends in `python` unless it equals `PYTHON_IMAGE` after stripping `docker.io/library/` and `docker.io/`; prefixed-form mutation. (3) Add `ca-chain-check-node` to the script-hash coverage and match any repository-relative `*.py` / `*.sh` path, not only `scripts/`; update `SCRIPT_SHA256`; mutation.
   3. **SEC-T920-04 remainder.** In `scripts/publish-release.py`, before the release job's fetches, run the same URL-specific check (call `scripts/check-git-ca-pin.sh` if that fits the allowlisted environment and the existing tests; otherwise a small Python equivalent with the same rules, and say why). Must not print the URL, a path or a value. Tests: a URL-specific `sslCAInfo` with another value, `sslVerify=false`, and the unchanged happy path.
   4. Update `SCRIPT_SHA256` for every edited script; update `docs/wiki/mcp-pin-bump-checklist.md` or `CONTRIBUTING.md` only where they state what the check covers.
2. **T934** (security-engineer): review T933 against this plan, OWASP A02/A05/A08, the Immutable Security Constraints, nothing weakened. Grade every new finding.

Then the orchestrator: own verification (diff scope, every removed or loosened assertion's replacement, gates, a clean-worktree suite, the GitLab CI lint, the MR pipeline), MR, merge pinned to the verified sha. Then T935 register v39.

## Constraints

- No `docker`.
- Never open `tests/golden/held-out/`; recursive greps over `tests/` need `--exclude-dir=held-out`.
- Never read secrets, token files or the user's settings files; never print a token or a URL with a credential.
- No change to runners, project settings or CI variables.
- Mutation runs on a copy, with `timeout` and `ulimit -v`.
- No root refresh is expected.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-06)

**T933** (devops-engineer): `99fff018` (`check-git-ca-pin.sh` fails closed on six `GIT_SSL_*` names and on any `http.sslVerify` / `http.<url>.sslVerify` other than true), `9b1d99f9` (`publish-release.py`: `refuse_url_specific_tls_keys` before the first fetch, through the allowlisted child environment), `0678f9b7` (pin-test gaps: every network git subcommand in the branch jobs, registry-prefixed python images, `ca-chain-check-node` and any repository-relative `*.py`/`*.sh` hash-pinned incl. `tests/run.py`; shell checks; script hashes; CONTRIBUTING.md). Mutations agent-reported. About 134k tokens against 120k.

**T934** (security-engineer): `docs/artifacts/security-review-t934-batch-x-round-2-v1.md`, **PASS**. SEC-T932-01, SEC-T932-02 and the SEC-T920-04 remainder fixed. New LOW for register v39, batch X: SEC-T934-01 (other `GIT_SSL_*` names such as `GIT_SSL_VERSION`/`GIT_SSL_CIPHER_LIST` and `http.sslVersion`/`sslCipherList` not covered; a downgrade, not a trust change), SEC-T934-02 (the tripwires are closed sets: aliases, dashed `git-fetch`, `fetch-pack`, other script types; CONTRIBUTING.md "any subcommand" overstates). SEC-T932-03 unchanged. Explicit `sslVerify=yes|1|on` refused: accepted (fail closed). Runtime proof pending: the first `develop` push (branch jobs) and the first `v*` tag pipeline (drift gate, `release`).

