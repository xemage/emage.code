# plan-206 — Batch X: the tag jobs' git fetches use the runner's pinned chain (SEC-T756-02)

**Created:** 2026-11-29
**Based on:**
- `docs/artifacts/tracked-debt-register-v36.md` (§ 5 batch X, SEC-T756-02);
- `docs/artifacts/security-review-t756-accepted-mediums-v1.md` (SEC-T756-02);
- `docs/artifacts/ca-check-t765-v1.md` and `docs/artifacts/ca-check-t767-v2.md` (how git and the runner handle the CA);
- the orchestrator's record of the scratch-project proof (below).

**Scopes:** `T919`, `T920`.

## User decisions (verbatim)

- 2026-11-28, on A-21: "1. I confirm: no FF_GIT_URLS_WITHOUT_TOKENS, no tls-ca-file and no helper_image line" and "2. I confirm: none of these is set: SSL_CERT_FILE, SSL_CERT_DIR, CURL_CA_BUNDLE, GIT_SSL_NO_VERIFY, or any GIT_SSL_*."
- 2026-11-28/29: the user set `tls-ca-file` on the release-gate runner (option 1 of the orchestrator's guide), ran `gitlab-runner verify` (valid, runner `emage-release-gate`, version 19.5.3) and restarted the service.
- 2026-11-29: "X go" (the orchestrator's proposal: the tag jobs' fetches pass the pinned chain and fail closed without it).

## Facts (the orchestrator's record)

- **Scratch-project proof** (`em-age/scratch-project`, pipeline 3128578041, job 18463219541, runner 59129270, image `python:3.12-alpine@sha256:e064671c…`): `CI_SERVER_TLS_CA_FILE` is set and non-empty (`/builds/<project>.tmp/CI_SERVER_TLS_CA_FILE`) and holds `CN=gitlab.com`, Sectigo DV R36 and Sectigo Root R46 (cross-signed by USERTrust RSA). `openssl s_client -partial_chain` against that file alone: `Verify return code: 0 (ok)`. `git ls-remote` with `GIT_SSL_CAINFO` set to that file and `GIT_SSL_CAPATH=/nonexistent`: ok. Negative control (`GIT_SSL_CAINFO=/dev/null`): refused.
- **Not proven by that job:** the job container's git config holds no `http.*.sslcainfo`, so whether the runner's own clone used the pin is unverified.
- **The gap:** the tag jobs' own fetches (`main-develop-drift-gate`: `DRIFT_GATE_FETCHES`; `release`: `scripts/publish-release.py` `run_git(["fetch", …])` at lines 286 and 757) run with an allowlisted environment that drops `CI_SERVER_TLS_CA_FILE` and every `GIT_SSL_*`, so they trust the image's whole CA bundle.
- **The runner** is `ref_protected`; it runs only protected branches and tags. Not to be changed.

## Task Decomposition

1. **T919** (devops-engineer):
   - **Inventory** every network git call in the three tag jobs (`release-docs-gate`, `main-develop-drift-gate`, `release`), including the scripts they call. List each with file and line.
   - **Fix:** each such call passes `http.sslCAInfo` set to the runner's pinned file, and the job **fails closed** before any fetch if `CI_SERVER_TLS_CA_FILE` is unset, empty, or not a regular file. The variable is expanded by the job shell or passed as a validated argument; do not widen `scripts/run-allowlisted.py`'s allowlist (`CONTRIBUTING.md`). For `scripts/publish-release.py`, add a validated argument (for example `--git-ca-file`) with input validation (a regular, non-empty file; refuse otherwise) rather than reading the environment.
   - **The compiled-in CA path:** decide from source (git `http.c` at v2.54, Alpine curl 3.24 APKBUILD; download into the scratchpad only) whether libcurl's default CA path still applies when only `http.sslCAInfo` is set. If it does, neutralise it too (for example `http.sslCAPath` set to an empty directory the job creates) and say so with the source lines.
   - **Order:** in the drift gate, the check and the fetches stay before `DRIFT_GATE_REMOVE` (it deletes `${CI_PROJECT_DIR}.tmp`, where the file lives).
   - **Pins and tests:** update `PINNED_JOBS`, the apk/trigger allowlist's permitted lines, and add a test and a mutation (on a copy, with `timeout` and `ulimit -v`) for each new line: the fetch without the CA option is refused; the guard missing or moved after a fetch is refused; `publish-release.py` refuses a missing, empty or non-regular `--git-ca-file` (unit tests, no network).
   - **Docs:** `CONTRIBUTING.md` and `docs/wiki/mcp-pin-bump-checklist.md` state the runner prerequisite (`tls-ca-file` on the release-gate runner) and that a tag pipeline on a runner without it fails closed; add it to the next-release rehearsal items. Check whether any changed file is a knowledge source with a derived copy; if so, regenerate and declare root drift, do not refresh.
   - No image digest, runner, project-setting or CI-variable change.
2. **T920** (security-engineer, read-only): review T919 with a status for SEC-T756-02, and name any network git call or CA path that still trusts the bundle. The orchestrator supplies the diff and the run evidence.

After T920: the orchestrator verifies (gates, GitLab CI lint, clean-worktree full suite, diff read for weakened assertions), opens one merge request and merges it on a green pipeline. **The first `v*` tag pipeline after this change is the runtime proof** (recorded in the next-release checklist, not proven here).

## Constraints

- No `docker`. No runner, host, project-setting or CI-variable change. No image-digest change.
- No push, merge, tag or release by any agent.
- Never read secrets or the user's settings files; never print a URL with a credential.
- Never open `tests/golden/held-out/`. Never edit `tests/golden/` or a published `docs/releases/v*.md`.
- Downloads only into the scratchpad.
- Budgets: T919 120k, T920 60k.

## Approval

- [ ] Approved by the user

## Outcome (2026-11-29)

**T919** (devops-engineer, `58389089` and `97c91a7b`):
- **Inventory:** `release-docs-gate` runs no git; `main-develop-drift-gate` has two fetches; `release` runs git only in `scripts/publish-release.py` (`fetch --tags --force`, and `fetch --unshallow` on a shallow clone).
- **Fix:** the drift gate fails closed before any fetch when `CI_SERVER_TLS_CA_FILE` is unset, empty or not a regular non-empty file; both fetches pass `http.sslCAInfo` (`${...:?}`) and `http.sslCAPath` set to an empty directory. `publish-release.py` takes a validated `--git-ca-file` and passes the same two options to both fetches; `GIT_SSL_CAINFO` and `GIT_SSL_CAPATH` are no longer passed to git. `run-allowlisted.py` is unchanged.
- **Compiled-in CA path:** Alpine curl 8.23.0 is built `--with-ca-path=/etc/ssl/certs`, and libcurl loads that default whenever `CURLOPT_CAPATH` is unset, so `http.sslCAPath` is set to an empty directory.
- **Tests:** pins updated; 21 new tests; 19 of 19 file mutations killed on copies. No assertion weakened (orchestrator diff read). GitLab CI lint valid.
- **Docs:** `CONTRIBUTING.md` and the checklist state the runner prerequisite; the wording was corrected per SEC-T920-02: the jobs fail closed when the runner provides no CA file, the guard does not prove `tls-ca-file`, and the user's check of `config.toml` stays required.
- **Budget:** T919 used about 276k tokens against 120k (the harness count; the agent reported about 110k).

**T920** (security-engineer): `docs/artifacts/security-review-t920-batch-x-ca-pin-v1.md`, PASS; 0 CRITICAL, HIGH or MEDIUM. SEC-T756-02 partly closed: the tag jobs' own fetches trust only the runner's CA file; the remainder is the non-tag jobs' fetches (LOW). New LOW: SEC-T920-01 (the release job's API calls still trust the image bundle), -03 (the runner's clone may also trust the helper's compiled-in CA path), -04 (a URL-specific git key could outrank the `-c` keys). SEC-T920-02 fixed before the merge.

**Runtime proof:** the first `v*` tag pipeline (CONTRIBUTING rehearsal item T919). **No root drift.** For register v37.
