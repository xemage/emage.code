# Security review T920: batch X, the tag jobs' git fetches use the runner's pinned chain (SEC-T756-02)

**Reviewer:** security-engineer (read-only; nothing modified)
**Date:** 2026-11-29
**Based on:**
- `docs/plans/plan-206-batch-x-sec-t756-02-ca-pin.md`, `docs/tasks/task-T920.md`
- The T919 diff: commit `58389089` against `b834f669`, branch `agent/devops-engineer/T919`, 10 files. Read in the worktree `/home/emage/Code/emage/worktrees/agent-devops-engineer-T919`.
- `docs/artifacts/security-review-t756-accepted-mediums-v1.md` (SEC-T756-02), `docs/artifacts/ca-check-t765-v1.md`, `docs/artifacts/ca-check-t767-v2.md`
- The orchestrator's evidence. I did not re-run any of it:
- GitLab CI lint: valid.
- Full suite at `58389089`: 2921 OK, skipped=36.
- `test_ci_hash_pins`: 144 OK.
- publish-release suites: 243 OK.
- Mutations: 19 of 19 killed.

## Summary
- **Risk level:** LOW
- **Findings:** 0 CRITICAL, 0 HIGH, 0 MEDIUM, 4 LOW (new: SEC-T920-01..04). SEC-T756-02 stays open as LOW with a narrower scope.
- **Status:** PASS. Each LOW must be tracked as technical debt in register v37.

## 1. Status of SEC-T756-02: partly closed

**Closed, by code, for the job's own git calls in the three tag jobs.** The runtime proof is the first `v*` tag pipeline, as plan-206 says.

- **`main-develop-drift-gate`** (`.gitlab-ci.yml:342-345`):
- The guard runs in the job shell before any network git call. It refuses an unset or empty variable, a non-regular file and an empty file.
- `mkdir /tmp/ca-path-empty` is used without `-p`, so a directory that already exists fails the job. That is the right choice.
- Each fetch passes `-c http.sslCAInfo="${CI_SERVER_TLS_CA_FILE:?}" -c http.sslCAPath=/tmp/ca-path-empty`. `:?` stops the shell before git starts.
- `run-allowlisted.py` never passed `GIT_SSL_*`, `GIT_CONFIG_*` or `GIT_SSL_NO_VERIFY` (`ca-check-t765-v1.md:102`). So no environment variable can override the `-c` keys.
- The fetches still run before `rm -rf "${CI_PROJECT_DIR}.tmp"` (line 348). The pins enforce this order: `script[:4]` and the "moved" mutations.
- **`release`** (`.gitlab-ci.yml:377`; `scripts/publish-release.py:296-351, 824`):
- `resolve_git_ca_file` runs before any `run_git`.
- Both network calls go through `tls_git_args`: `fetch --tags --force`, and `fetch --unshallow` on a shallow clone. Each passes the file and a fresh empty `TemporaryDirectory`, created with mode 0700 and removed afterwards.
- `GIT_SSL_CAINFO` and `GIT_SSL_CAPATH` are no longer in `CHILD_ENV_REASONS`. git reads those after its configuration, so dropping them is required for the pin to hold.
- `TestNoOtherNetworkGitCall` holds the inventory in the source.
- **`release-docs-gate`** runs no git. It removes `.git` and the `.tmp` directory first (`.gitlab-ci.yml:298`).

**The empty-directory argument (open point e).** `ca-check-t767-v2.md:77` already records Alpine curl 8.23.0-r0 built with `--with-ca-bundle=… --with-ca-path=/etc/ssl/certs`. It also records that git sets `CURLOPT_CAINFO` and `CURLOPT_CAPATH` only from `http.sslCAInfo`/`http.sslCAPath` or `GIT_SSL_*`. I did not re-read the curl `vtls_config.c`/`openssl.c` lines the engineer cites. The fix does not depend on them: both options are set explicitly, so whether libcurl's default CA path would otherwise apply no longer matters. An empty hashed directory gives OpenSSL no trust anchors. The claim that `GIT_SSL_CAINFO`/`GIT_SSL_CAPATH` in the child environment would replace the pin is right: git applies the environment after the configuration in `http_init`. Both allowlists now drop them.

**Still open (SEC-T756-02 remainder, LOW, keeps its id):**
- The non-tag jobs still fetch with the clone credential and trust the image bundle:
- `unit-tests`: `.gitlab-ci.yml:124-125`
- `main-develop-drift-check`: `.gitlab-ci.yml:227-228`

The original finding located these as "`:109,151-152`". plan-206 scoped them out. A cheap fix: the same `-c` pair. Per `ca-check-t765-v1.md:89` the runner fills the variable on any runner, a shared one included (unverified for gitlab.com SaaS runners). A guard is needed there too.
- The runner's own clone. This is the new SEC-T920-03 below.

## 2. CA paths in the three tag jobs that still trust a bundle

| Job | Call | Carries the token | Trusts |
|---|---|---|---|
| all three | the runner's clone in the helper container | yes | `http.<host>.sslCAInfo` (`--global`, T765), **plus** the helper's compiled-in CA path if its libcurl is built like Alpine's. See SEC-T920-03 |
| `release` | `publish-release.py` urllib calls to the Releases API (`OPENER`, about line 683; `gitlab_request`, about line 729) | yes (`JOB-TOKEN`) | Python's default context: the image bundle and `SSL_CERT_FILE`/`SSL_CERT_DIR`. See **SEC-T920-01** |
| `release`, `main-develop-drift-gate` | `apk add git` | no | the image bundle. Packages are signed with Alpine keys, so integrity does not rest on TLS. Accepted |
| `release-docs-gate` | `pip install --require-hashes` | no | the image bundle. Hash-locked, so integrity does not rest on TLS. Accepted |
| drift gate, `release` | the two pinned git fetches each | yes | the pinned file only |

**Proxy (open point b).** No proxy is set (A-21). With an `http://` proxy, libcurl tunnels with CONNECT, so the token stays inside the pinned TLS session. Only an `https://` proxy's own TLS hop would trust the bundle (`http.proxySSLCAInfo` is unset), and that hop carries only proxy credentials. No finding. If a proxy is ever introduced, add `-c http.proxySSLCAInfo=…`.

## 3. Is `--git-ca-file` validation complete?

**Yes, for its purpose.** It refuses each of these with a message that does not print the path:
- a missing value
- an empty value
- a control character
- a relative path
- a value whose `os.stat` (which follows symlinks) fails: a missing file or a dangling link
- a non-regular target: a directory, a FIFO or a device
- a size of 0

The value is passed as a single argv element, `http.sslCAInfo=<path>`. A path cannot start with `-` because it must be absolute, and a newline is refused. Contents that are not PEM make libcurl fail to load the file, so that case also fails closed.

- **Time-of-check to time-of-use (TOCTOU):** `stat` runs before git opens the file. Only processes inside the job container can swap the file in between, and they already hold the token. Not a finding.
- **Symlinks:** a link to a regular file is accepted, and its target is what gets checked. Acceptable. Refusing links with `lstat` is optional hardening.
- **Path printing:** `run_git`'s error text (`git {' '.join(args)} failed: …`, line 284) now includes `http.sslCAInfo=<path>` and the temporary directory. git's stderr may name the path too. Both are non-secret paths that the job log already exposes through `CI_PROJECT_DIR`. Informational. The docstring's "never print the path" refers only to `resolve_git_ca_file`, which is accurate.
- `dry-run-publish-release.py` creates its placeholder outside `work` and removes it in `finally`. No issue.

## 4. Does any change weaken a control or an assertion?

**No.**
- The `GIT_SSL_CAINFO` child-environment assertion is now its stricter opposite: the names are absent, and passing them would fail the test.
- The `command[0] == "git"` check is kept and now runs on the exact pinned lines (`DRIFT_GATE_FETCHES`).
- The fetch order moved to `script[:4]`.
- The tag-tree test now looks for a substring, but `PINNED_JOBS` still holds those lines character for character.
- `APK_PERMITTED` gains three lines, all as exact strings.
- Removing `GIT_SSL_*` drops a feature (a private CA through the environment), not a control.

## 5. Fail-closed behaviour on a runner without `tls-ca-file`

- If `CI_SERVER_TLS_CA_FILE` is absent or empty, or names something other than a regular, non-empty file:
- The drift gate exits 1 at its guard, before `mkdir` and before any fetch.
- `release` cannot start, because it `needs` the drift gate.
- On its own, `release` would also refuse at `resolve_git_ca_file`. Nothing before that in `main()` touches the network.
- **But** `ca-check-t765-v1.md:89` read the runner source (`network/client.go` `buildCAChain`, `common/build.go` `GetCITLSVariables`, at v19.5.2). By that reading, the runner fills the variable with the chain from its own connection when no CA is configured. So on a runner without `tls-ca-file` the guard most likely passes and the fetches trust the chain the runner accepted. That is not a weakening: the runner's connection is already where the job definition and the token come from. The documented "fails closed" is still not what happens. See SEC-T920-02.
- The runner's clone runs before any job line, so no guard covers it (open point d; SEC-T920-03).

## Findings

### SEC-T920-01: the release job's API calls send the job token trusting the image bundle
- **Severity:** SECURITY:LOW
- **Category:** A02
- **Location:** `scripts/publish-release.py`, about line 683 (`OPENER = urllib.request.build_opener(_RefuseRedirects)`) and the `gitlab_request` calls
- **Description:** The pin covers git only. In the same job, the Releases API calls send `CI_JOB_TOKEN` using Python's default trust store.
- **Impact:** The same threat as SEC-T756-02: an on-path attacker with a certificate that the image bundle trusts can capture the token in the release job. The CA-chain floor check (`check-ca-chains.sh --ca-release`) reduces it equally. It gets the same grade as SEC-T756-02 after T768: LOW.
- **Remediation:** Build the opener from the validated `--git-ca-file`. Python 3.12 does not enable partial-chain verification. The pinned file ends in a cross-signed, not self-signed, Sectigo R46, which works with libcurl only because libcurl turns on partial chain by default (from memory, unverified). So set the flag.
```python
# Before
OPENER = urllib.request.build_opener(_RefuseRedirects)
# After (in main(), once ca_file is resolved)
ctx = ssl.create_default_context(cafile=ca_file)   # with cafile: does not load the default store
ctx.verify_flags |= ssl.VERIFY_X509_PARTIAL_CHAIN
OPENER = urllib.request.build_opener(_RefuseRedirects, urllib.request.HTTPSHandler(context=ctx))
```
Add a test that the opener's context loaded only that file (`ctx.cert_store_stats()`) and a mutation that drops it.

### SEC-T920-02: "fails closed without `tls-ca-file`" overstates what the guard proves
- **Severity:** SECURITY:LOW
- **Category:** A05 (documentation of a control)
- **Location:**
- `CONTRIBUTING.md`: the prerequisite paragraph and rehearsal item T919 ("If the guard … failed, `tls-ca-file` is missing"; "the runtime proof that the runner's pinned chain alone verifies")
- `docs/wiki/mcp-pin-bump-checklist.md` § 3, the "Release-gate runner CA pin" paragraph
- the comments at `.gitlab-ci.yml:334-341` and 375-376
- **Description:** By T765's source reading, the runner writes `CI_SERVER_TLS_CA_FILE` even without `tls-ca-file`, from the chain it saw. The guard proves the variable and the file exist, not that the user's pin is configured. The scratch-project proof does not tell the two cases apart either.
- **Impact:** If `tls-ca-file` is dropped when the runner is re-registered or moved, the user would believe the pin is still enforced. The trust is then the runner's own, not the bundle, so the exposure stays small.
- **Remediation:**
- Reword: "fails closed when the runner provides no CA file. Without `tls-ca-file` the runner provides the chain of its own connection (T765, source at v19.5.2, unverified at 19.5.3), so the pin then rests on the runner's trust store." Keep the user's check that `tls-ca-file` is set.
- Only if the user wants the guard itself to prove the pin: compare the file's SPKI hashes with a committed expected set. This reverses the earlier "no pin" choice, so it is for the user to decide.

### SEC-T920-03: the runner's clone trusts the helper image's compiled-in CA path beside the pin
- **Severity:** SECURITY:LOW
- **Category:** A02
- **Location:** the `get_sources` stage of all three tag jobs, in the helper container (`ca-check-t765-v1.md:68-98`)
- **Description:** For the Docker executor, the runner pins the clone only with `git config --global http.<host>.sslCAInfo $CI_SERVER_TLS_CA_FILE` and sets no `sslCAPath`. By T919's own libcurl analysis, an Alpine-built libcurl still loads `/etc/ssl/certs` in that case. The helper's Alpine version and curl build were not read (unverified). The clone carries the job token. `ca-check-t767-v2.md:122` calls the helper's bundle "a second line". It is added trust, not a fallback.
- **Impact:** The token is exposed at clone time to the SEC-T756-02 threat, through the helper's store. The pipeline's own lines cannot reach it.
- **Remediation (needs a runtime proof; the commands below are unverified):**
- Option 1: a pipeline `hooks: pre_get_sources_script:` that runs `mkdir -p /tmp/ca-path-empty-clone && git config --global http.sslCAPath /tmp/ca-path-empty-clone`. Whether hooks run in the helper container on 19.5.3 is unverified. It would also need new `PINNED_JOBS` keys.
- Option 2: the same commands in the runner's `pre_get_sources_script` in `config.toml`, as a user step.
- Otherwise record it as accepted residue.

### SEC-T920-04: URL-less `-c` keys can be outranked by a URL-specific key in a config file git reads
- **Severity:** SECURITY:LOW
- **Category:** A05 (defence in depth)
- **Location:** `.gitlab-ci.yml:344-345`; `scripts/publish-release.py` `tls_git_args`
- **Description:** In git's URL matching, a more specific `http.<url>.sslCAInfo`, `sslCAPath` or `sslVerify` beats a URL-less key, whatever the order. So an entry in `/etc/gitconfig`, `~/.gitconfig`, `.git/config` or the runner's include in `${CI_PROJECT_DIR}.tmp` would outrank the `-c` keys. This is from my memory of `urlmatch.c`; I did not re-read it at v2.54.
- Today no such entry exists: the scratch job saw no `http.*.sslcainfo`, `FF_GIT_URLS_WITHOUT_TOKENS` is off, and `GIT_CONFIG_GLOBAL` is dropped.
- Adding one needs control of the digest-pinned image or of the runner.
- The include file is present during the fetches, because the fetches run before the removal of `.tmp`. With the Docker executor it holds no SSL keys (T765).
- **Remediation (optional):** add one pre-fetch assertion that fails closed. Pin it as an exact line.
```sh
test "$(git -c http.sslCAInfo="${CI_SERVER_TLS_CA_FILE:?}" -c http.sslCAPath=/tmp/ca-path-empty config --get-urlmatch http.sslcainfo "https://${CI_SERVER_HOST}/")" = "${CI_SERVER_TLS_CA_FILE}" || exit 1
```
Use the same check for `sslcapath`, and one requiring `http.sslverify` to be unset or true. Never pass the clone URL, because it can hold the token.

## Residue (no new id)
- **(c)** A project, group or instance CI/CD variable named `CI_SERVER_TLS_CA_FILE` would replace the runner's file. This is documented, and it is a user check in the rehearsal. It is the same maintainer-level class as SEC-T751-05. The file path cannot tell the two sources apart, because the runner writes file-type variables to the same `.tmp` directory.
- **Weak negative control.** The scratch proof's negative control (`GIT_SSL_CAINFO=/dev/null`) fails at file load and does not show that the store is excluded. A stronger control, in the scratch project only, without a runner change:
- `GIT_SSL_CAINFO` set to a valid but unrelated self-signed CA, with no CA path: if this succeeds, the compiled-in path applies and claim (e) is shown at runtime.
- The same with `GIT_SSL_CAPATH` set to an empty directory: this must be refused.

## Recommendations (in priority order)
1. Before merge, if cheap: reword per SEC-T920-02. Not a condition.
2. Register v37:
 - SEC-T756-02 remainder (non-tag jobs, LOW)
 - SEC-T920-01..04 (LOW)
 - the stronger negative control as a scratch-project item
3. Next batch: SEC-T920-01. It is the same token and the same job, and the fix is small.
4. The first tag pipeline: the rehearsal item as written, plus SEC-T920-02's wording.

## Gate Verdict
**Gate:** security
**Verdict:** PASS

## VERDICT: PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 5 (SEC-T920-01..04, SEC-T756-02 remainder) | 0 | 5 |

### Justification
- No unresolved CRITICAL or HIGH finding.
- No breach of an Immutable Security Constraint.
- No required control omitted, removed, disabled or weakened. T919 strengthens one: the `GIT_SSL_*` pass-through is removed.
- No MEDIUM finding remains.
- PASS holds once each LOW is tracked as technical debt (§ Security Gate Protocol item 3).

### Conditions
None. Each LOW is to be tracked as debt: owner devops-engineer, through the next register.

### Blockers
None.

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 0 |
| A02: Cryptographic Failures | Yes | 3 (SEC-T920-01, SEC-T920-03, SEC-T756-02 remainder) |
| A03: Injection | Yes (argv and shell expansion of the new lines) | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 2 (SEC-T920-02, SEC-T920-04) |
| A06: Vulnerable Components | No (no dependency change) | 0 |
| A07: Auth Failures | Yes (token exposure paths) | 0 |
| A08: Data Integrity Failures | Yes (pins, mutations, apk/pip integrity) | 0 |
| A09: Logging & Monitoring | Yes (messages print no secret) | 0 |
| A10: SSRF | Yes (no URL comes from input) | 0 |

## Limits
- Read-only review. I ran no tests, no CI and no docker.
- Not re-read: curl 8.23.0, git v2.54 (`http.c`, `urlmatch.c`) and runner 19.5.3. The claims about them are cited from T765/T767 or from my memory, marked where it matters. Specifically from memory and unverified: libcurl's default partial chain, and Python 3.12 not enabling partial chain.
- Not read: the helper image's curl build, and whether `hooks:pre_get_sources_script` runs in the helper container.
- Line numbers in `publish-release.py` after line 400 are derived from the diff offsets (about +64).
- I read no settings files, secrets or CI variables, and did not open `tests/golden/held-out/`.
- The runtime proof is the first `v*` tag pipeline.

## Orchestrator addendum

- **SEC-T920-02 fixed before the merge.** The wording was corrected in `97c91a7b` (T919 follow-up): the docs, comments and docstrings now say the jobs fail closed when the runner provides no CA file, that without `tls-ca-file` the runner provides the chain of its own connection (T765, source at v19.5.2, unverified at 19.5.3), and that the user's check of `config.toml` stays required. The orchestrator confirmed that the commit changes only comments, docstrings and Markdown. Three code strings still mention `tls-ca-file` as the fix when no file is provided (the pinned guard `echo`, one error message, one argparse help); none claims the guard proves it.
- **Orchestrator checks:** GitLab CI lint of the new `.gitlab-ci.yml` valid; diff read found no weakened assertion. The clean-worktree suite and pipeline are recorded in the merge request.
- **User facts behind the pin:** the user confirmed on 2026-11-28 that `tls-ca-file` is set on the release-gate runner (A-21 answers and the guide's steps), and the scratch-project job 18463219541 showed the file's chain (plan-206 § Facts).
- **Status for register v37:** SEC-T756-02 partly closed (the tag jobs' own fetches); its remainder is the non-tag jobs' fetches (LOW). SEC-T920-02 minted and fixed here. New tracked-LOW: SEC-T920-01, -03, -04.
