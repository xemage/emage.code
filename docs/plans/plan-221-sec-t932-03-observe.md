# plan-221 — SEC-T932-03: observe which CA file the CI clone trusts

**Created:** 2026-12-08
**Based on:**
- `docs/artifacts/security-review-t932-batch-x-v1.md` § 3 (SEC-T932-03, options a and b) and § "Still unverified";
- `docs/artifacts/tracked-debt-register-v41.md` § 5 (batch X) and § 7 question 2;
- `.gitlab-ci.yml` `default.hooks` (T931) and `tests/functional/test_ci_hash_pins.py` (`DEFAULT_HOOKS`).

**Scopes:** `T946`, `T947`.

## User request (2026-12-08, verbatim)

> SEC-T932-03 go

The orchestrator asked the user which route to take (AskUserQuestion, 2026-12-08). The question shown was: "SEC-T932-03 (LOW): before the CI clone, which carries the job token, the hook empties git's CA directory, but nothing checks which CA file the clone trusts. If the runner sets no CA file, the clone falls back to the helper image's default bundle and still succeeds. Which route?" The user's answer was verbatim **"Observe, then decide (Recommended)"**. The option said: "Add a hook line that only reports whether a CA file is set for the clone (prints a yes/no word, never a path, and fails nothing). Run it on the docker and dind runners in a normal MR pipeline. If both report yes, the gap is closed by observation for those two runners. The release-gate runner is observed at the first v* tag pipeline. If either reports no, I come back with the pin (option b). No risk to clones."

## Task Decomposition

| ID | Title | Owner | Depends on |
|---|---|---|---|
| T946 | Observation-only hook lines for the clone's CA file, with the pins in `test_ci_hash_pins.py` | devops-engineer | — |
| T947 | Security review of T946 and of the pipeline observation | security-engineer | T946 |

**Then (orchestrator):** read the hook output in the MR pipeline's jobs on the docker runner and the dind runner. If every observation is "yes", SEC-T932-03 is observed for those two runners and stays tracked-LOW for the release-gate runner until the first `v*` tag pipeline. If any is "no", bring option b (the pin) back to the user. Then a clean-worktree suite, the pipelines, and the merge.

## Outcome (2026-12-08)

**T946** (devops-engineer, `49fcac80`): five observation-only lines in `default.hooks.pre_get_sources_script` print fixed `word=yes|no` words. They always exit 0, and the T931 fail-closed lines are unchanged. `test_ci_hash_pins.py` pins them exactly and adds `hook_guard_problems` with 17 mutation forms plus in-place and order mutations; 12 of the 17 forms passed the old guard. The agent's source reading of gitlab-runner (`0d2e83fd`) found that the runner writes `git config --global http.<host>.sslCAInfo "$CI_SERVER_TLS_CA_FILE"` before the hooks on non-shared executors, so the hook sees what the clone uses. About 118k tokens against 100k (over budget).

**Observation (orchestrator):** pipelines 3169560474 (push) and 3169560570 (MR) on `49fcac80`, both green. All 14 jobs, on runners `gitlab-runner-16025-docker`, `-16026-docker`, `-16025-dind` and `-16027-dind`, printed `ca-file-var=yes ca-file-nonempty=yes clone-ca-config=yes clone-ca-is-ca-file=yes git-ssl-cainfo-var=no`. Every answer is "yes", so option b is not needed for these runners.

**T947** (security-engineer): `docs/artifacts/security-review-t947-sec-t932-03-observe-v1.md`, **PASS**. SEC-T932-03 is **closed by observation for the docker and dind runners**. It stays tracked-LOW for the release-gate runner until the first `v*` tag pipeline prints the five words (the tag jobs inherit the same hooks). New LOW for register v42 (batch X, owner devops-engineer):
- SEC-T947-01: the hook guard is a denylist and its comment overclaims; `printenv`, `head`, `base64` and pipes are not refused.
- SEC-T947-02: the lookup is for the server URL, not the clone URL; `GIT_SSL_CAPATH` is not checked; repo-local config is unverified; a shell executor would give a false "no".

**Open for the user (not decided here):** T947 § 6 recommends keeping the lines until the tag proof, then replacing them with one silent fail-closed check, or removing them. It does not recommend keeping always-green tripwires forever.

**Verification:** a clean-worktree suite at `49fcac80` gave 3064 OK, skipped=24. The closeout commit is verified in MR !749.
