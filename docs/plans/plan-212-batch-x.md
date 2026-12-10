# plan-212 — Batch X: wiki-sync, the clone and fetch CA pins, the pin-test hardening

**Created:** 2026-12-06
**Based on:**
- `docs/artifacts/tracked-debt-register-v38.md` (§ 3, § 5 batch X: 11 ids; § 1.4 O-1, O-2);
- `docs/artifacts/tracked-debt-register-v37.md` § 3 (SEC-T918-01 to -05, SEC-T920-03, SEC-T920-04, SEC-T756-02);
- `docs/artifacts/security-review-t928-token-tls-v3.md` (SEC-T928-05; the `_normalised_body` note);
- `docs/plans/plan-205-batch-x-exact-pins.md` (T918: SEC-T918-01 to -05);
- `docs/plans/plan-206-batch-x-sec-t756-02-ca-pin.md` (T919, T920: the tag-job fetch pattern; SEC-T920-03, -04).

**Scopes:** `T930`, `T931`, `T932`.

## User decisions (2026-12-06, verbatim)

The user's request, after the orchestrator recommended the wiki-sync round of batch X first: "Then batch X".

The orchestrator then asked three questions in the question dialog. The user's answers, verbatim, with the option text they chose:

1. **SEC-T928-05:** "Literal gitlab.com (Recommended)". Option: "Both job lines pass --expected-host gitlab.com; the pin tests assert the exact line. Moving the project to another GitLab host would then need a one-line CI edit."
2. **TD-T929-01** (multiple choice): "Document Planner role (Recommended)", "Name cause on 401/403 (Recommended)", "Drop allow_failure (Recommended)". Options: "docs/wiki/README.md and the sync-wiki.py header name role Planner (least role that can write the wiki; Guest cannot), scope api, and renewal before expiry."; "sync-wiki.py prints a static hint on 401 (token revoked or expired) and 403 (role too low), without printing the token."; "A failed wiki-sync turns the develop push pipeline red, so it gets noticed. MR pipelines are unaffected; a GitLab wiki outage would also show red on develop."
3. **SEC-T920-03:** "Pipeline hook (Recommended)". Option: "A hooks:pre_get_sources_script line sets an empty git http.sslCAPath before the clone (GitLab docs show git config --global there affects the clone in container executors), pinned by the tests; proven on a real pipeline. No runner change."

## Facts (the orchestrator's record)

- **Runners:** `unit-tests` has `tags: [dind]`; `main-develop-drift-check` and `wiki-sync` have no `tags:` and run on `default.tags` (`docker`, runner `gitlab-runner-16026-docker`); the three tag jobs run on `release-gate` (runner 59129270, `tls-ca-file` set).
- **`CI_SERVER_TLS_CA_FILE` on the `docker` runner is proven:** `wiki-sync` job 18683926906 (2026-12-05) loaded it and verified `gitlab.com`. **On the `dind` runner it is not proven.** T765 (source reading at runner 19.5.2) says the runner provides the chain of its own connection even without `tls-ca-file`.
- **Remaining SEC-T756-02 fetches:** `.gitlab-ci.yml` lines 124-125 (`unit-tests`: `git fetch --depth=1 origin tag v8.0.0` and `v10.0.0`) and 227-228 (`main-develop-drift-check`: `git fetch origin main develop --depth=1`, `git fetch --force origin 'refs/tags/*:refs/tags/*'`). The tag-job pattern (lines 346-352): fail closed when the file is unset, empty or not a regular non-empty file; `git -c http.sslCAInfo="${CI_SERVER_TLS_CA_FILE:?}" -c http.sslCAPath=<empty dir> fetch …`.
- **GitLab docs** (`hooks:pre_get_sources_script`): "commands to execute on the runner before cloning the Git repository and any submodules", for example to "Adjust the Git configuration"; the docs' examples use `git config --global http.version "HTTP/1.1"` and `git config --global url....insteadOf` there for containerized executors.
- **`wiki-sync` today:** line 268 `python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}" --expected-host "${CI_SERVER_HOST}"`, `allow_failure: true` at line 275; it skips when `WIKI_TOKEN` is unset. `release` line 386 passes `--expected-host "${CI_SERVER_HOST}"`.
- **`docs/wiki/README.md` lines 20-23** ask for scope `api` and "the minimum role", naming no role. GitLab's permissions table (docs.gitlab.com, user/permissions, "Project permissions for wikis"): Guest can view the wiki only; Planner, Developer, Maintainer and Owner can create and edit pages.
- **The stale docstring:** `tests/functional/test_sync_wiki_ca.py` lines 556-557 (`_normalised_body`) still says every str constant and f-string is replaced; since T927's SEC-T928-04 fix only message text is.
- **Not in this plan:** SEC-T881-02. The user decided on 2026-11-21 "Keep the lock (Recommended)"; it waits for item 17 of § 6.2 (the next full regeneration).

## Task Decomposition

1. **T930** (devops-engineer), part A, the `wiki-sync` round:
   1. **SEC-T928-05.** `wiki-sync` and `release` pass `--expected-host gitlab.com` (literal). Pin both exact lines in the CI pin tests; a mutation back to `${CI_SERVER_HOST}` must fail them. Keep the scripts' `CI_SERVER_HOST` fallback for manual runs, or remove it, and say which and why.
   2. **TD-T929-01 (a).** `docs/wiki/README.md` and the `sync-wiki.py` header name the token as a project access token with role **Planner** (the least role that can write the wiki; Guest cannot), scope `api`, Protected and Masked, renewed before it expires; cite GitLab's permissions table.
   3. **TD-T929-01 (c).** On HTTP 401 and 403 from the API, `sync-wiki.py` prints a static hint (401: token revoked or expired; 403: role too low, Planner or higher needed) beside the existing error, never the token, the URL with credentials or the response headers. Tests for both codes.
   4. **TD-T929-01 (b).** Remove `allow_failure: true` from `wiki-sync`. Keep the skip when `WIKI_TOKEN` is unset an exit 0 (test it). Update the job comment (line 265 says "allow_failure keeps the pipeline green") and every pin test and doc that states `allow_failure` for this job.
   5. **O-2.** Correct the `_normalised_body` docstring.
2. **T931** (devops-engineer, the same agent, after T930), part B, the CI hardening:
   1. **SEC-T756-02 (rest).** Pin the four fetches of `unit-tests` and `main-develop-drift-check` to the runner's CA file with an empty `http.sslCAPath`, failing closed before any fetch when the file is unset, empty or not a regular non-empty file, as lines 346-352 do. Pin the exact lines in the tests. If the `dind` runner does not provide `CI_SERVER_TLS_CA_FILE`, the MR pipeline shows it: report that as a blocker (`external`), do not fall back to the store.
   2. **SEC-T920-03.** A `hooks: pre_get_sources_script` (in `default:` unless a job overrides `hooks`) that creates an empty directory and sets `git config --global http.sslCAPath <that dir>` before the runner's clone, and also pins `http.sslCAInfo` to `CI_SERVER_TLS_CA_FILE` if the agent finds the clone does not already. Pin the exact lines in the tests. It must not print or touch the job token. Runtime proof: the MR pipeline's jobs on the `docker` and `dind` runners must clone successfully with the hook (state which jobs ran it); the tag jobs' proof waits for the first `v*` tag pipeline.
   3. **SEC-T920-04.** Before each pinned fetch, assert with `git config --get-urlmatch` that no URL-specific `http.<url>.sslCAInfo`/`sslCAPath` outranks the `-c` keys; never pass the clone URL with credentials. Pin as exact lines. If this makes the job lines unreasonably long, propose a small checked script instead and say why.
   4. **SEC-T918-01.** Pin the content hash of each script the pinned jobs call (`scripts/*.py` named in pinned job lines) in the pin tests, with a clear failure message telling the editor to update the hash and have the change reviewed.
   5. **SEC-T918-02.** Find the self-referential fixture checksum file (T918; plan-205 § Outcome) and make it non-self-referential, or report what it is if it cannot be found.
   6. **SEC-T918-03.** Assert the exact `python:3.12-alpine` digest in the pin tests, not only its shape.
   7. **SEC-T918-04.** Load YAML in the pin tests with a loader that refuses duplicate keys; test it with a duplicate-key fixture.
   8. **SEC-T918-05.** Read the `in_after_script` check and report whether any change is due; change nothing unless the reading shows a defect. The security review rules.
3. **T932** (security-engineer): review T930 and T931 against this plan, OWASP A02/A05/A07/A09, the Immutable Security Constraints, and nothing weakened. Rule SEC-T918-05. Grade every new finding.

Then the orchestrator: own verification (diff scope, every removed or loosened assertion's replacement, the gates, a clean-worktree suite, the GitLab CI lint, the MR pipeline as the runtime proof of 2.1 and 2.2 on the `docker` and `dind` runners), MR and merge pinned to the verified sha, then the first `wiki-sync` and `main-develop-drift-check` runs on `develop` after the merge as their runtime proof.

## Constraints

- No `docker`.
- Never open `tests/golden/held-out/`; recursive greps over `tests/` need `--exclude-dir=held-out`.
- Never read secrets, token files or the user's settings files; never print a token or a URL with a credential.
- No change to runners, project settings or CI variables.
- Mutation runs on a copy, with `timeout` and `ulimit -v`.
- No root refresh is expected (no projected file changes); if the drift gate shows one, stop and report.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-06)

**T930** (devops-engineer, part A): `0e29877f` (SEC-T928-05: `--expected-host gitlab.com` on `wiki-sync` and `release`, both lines pinned exactly, no job line may name `CI_SERVER_HOST`; the scripts keep the `CI_SERVER_HOST` fallback for manual runs only), `8c9d8bac` and `67bfc554` (TD-T929-01 (a), (c): the token is a project access token with role Planner, scope `api`, Protected and Masked, renewed before expiry; static 401/403 hints. The agent corrected the plan's "Planner or higher": Reporter cannot edit wiki pages, so the docs and the 403 hint name Planner, Developer, Maintainer or Owner), `c7c9ecde` (TD-T929-01 (b): no `allow_failure` on `wiki-sync`; the unset-token skip stays exit 0, tested), `c03626fd` (O-2 docstring). Mutations M1 to M8 caught (agent-reported). About 100k tokens against 100k.

**T931** (devops-engineer, part B): `1ad30a32`, `d0c12219`. The four `unit-tests` and `main-develop-drift-check` fetches use `-c http.sslCAInfo="${CI_SERVER_TLS_CA_FILE:?}" -c http.sslCAPath=/tmp/ca-path-empty` after `scripts/check-git-ca-pin.sh` (fail closed on a missing, empty or non-regular CA file or a non-empty CA directory; `--get-urlmatch` and a `--get-regexp` sweep refuse a URL-specific key with another value; prints no path, URL or value); the drift gate runs the same check. `default.hooks.pre_get_sources_script` sets an empty global `http.sslCAPath` before the runner's clone; no job may set `hooks` or `inherit`. `SCRIPT_SHA256` pins the 8 scripts the pinned jobs call; `CA_FIXTURE_SUMS_SHA256` pins `tests/fixtures/ca-chains/SHA256SUMS`; `PYTHON_IMAGE` is the exact digest; `UniqueKeyLoader` refuses duplicate keys. SEC-T918-05: no change. Mutations N1 to N14 caught (agent-reported). About 115k tokens against 120k; the agent's total for T930 and T931 by the harness count is about 255k.

**T932** (security-engineer): `docs/artifacts/security-review-t932-batch-x-v1.md`, **PASS**. Fixed: SEC-T928-05, TD-T929-01, SEC-T756-02 (rest), SEC-T918-01 to -04; SEC-T920-03 fixed for the CA path; SEC-T920-04 partly fixed (the git fetches in `scripts/publish-release.py` remain, tracked under its id); SEC-T918-05 obsolete (non-finding). New LOW for register v39, batch X: SEC-T932-01 (`GIT_SSL_*` variables or `sslVerify=false` could override the branch fetches' pin; the tag jobs are protected by `run-allowlisted.py`), SEC-T932-02 (pin-test tripwire gaps: non-fetch network git in the branch jobs, a registry-prefixed python image, scripts outside `scripts/` or in `ca-chain-check-node`), SEC-T932-03 (the clone's CA file is not observed). Nothing weakened; the one named loosening is `default.hooks` allowed only as the exact pinned value.

**The orchestrator's own verification:** diff scope and every removed assertion's replacement read; GitLab CI lint valid at `c03626fd` and `d0c12219`; MR !740 pipelines 3160640394 and 3160640345 green at `d0c12219`, with the hook proven before the clone on the `dind` and `docker` runners and the `unit-tests` check and pinned fetches proven on `dind` (job 18693688039); the clean-worktree suite and the pipeline at the closeout head are recorded in the merge request. **Runtime proof still pending:** `main-develop-drift-check` and `wiki-sync` on the first `develop` push after the merge; the tag jobs (hook on the release-gate runner, the drift gate's check, the `release` literal host) at the first `v*` tag pipeline.
