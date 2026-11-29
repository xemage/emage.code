# Security review T922: T921, the release job's API calls trust only the runner's CA file (SEC-T920-01)

**Reviewer:** security-engineer (read-only; nothing modified)
**Date:** 2026-11-29
**Based on:**
- `docs/plans/plan-207-sec-t920-01-api-ca-pin.md`, `docs/tasks/task-T922.md`
- The T921 diff: commit `cd073d18` against `2cf6375c`, branch `agent/devops-engineer/T921`, 9 files. I read it at `/tmp/claude-1000/-home-emage-Code-emage-emage-code/00f8372f-6371-46d2-9fa7-bac00c806f40/scratchpad/t921.diff` and read the surrounding code in `/home/emage/Code/emage/worktrees/agent-devops-engineer-T921`.
- `docs/artifacts/security-review-t920-batch-x-ca-pin-v1.md` (SEC-T920-01, SEC-T920-03, residue (c))
- Evidence from the orchestrator, which I did not re-run:
- publish-release suites: 237 OK.
- `test_ci_hash_pins` and `test_pin_bump_checklist`: OK.
- No assertion line was removed.
- The engineer reports 9 of 9 mutations caught, run on a copy.

## Summary
- **Risk level:** LOW
- **Findings:** 0 CRITICAL, 0 HIGH, 0 MEDIUM, 3 LOW (new: SEC-T922-01..03)
- **SEC-T920-01:** closed by code. The runtime proof is the first `v*` tag pipeline.
- **Status:** PASS. Each LOW must be tracked as technical debt in the next register.

## 1. Status of SEC-T920-01: closed (by code)

- **The default opener is gone.** `OPENER = urllib.request.build_opener(_RefuseRedirects)` no longer exists. The module default is now `_UnconfiguredOpener()` (`scripts/publish-release.py:691-697, 731`).
- **`main()` builds the opener from the validated file** (`:874-876`):
- `ca_file = resolve_git_ca_file(...)`
- `OPENER = build_api_opener(ca_file)` (with `global OPENER`, `:863`)
- only then `fetch_release_refs(ca_file)`
- **The order puts the build before any network use:**
- The file is validated once. The opener is built before the first git call and long before the first API call (`create_or_update_release`, `:890`).
- A file that TLS cannot load fails before any network use, also with `--skip-api`.
- **Every API call goes through this opener.**
- The only API caller is `gitlab_request` (`:777-795`, `OPENER.open`). It is called only from `create_or_update_release` (GET, then PUT or POST).
- A grep of `scripts/publish-release.py` finds no other `urlopen`, `HTTPSConnection`, `HTTPConnection` or `create_default_context`. `http.client` appears only in `except` clauses.
- **The finding's stated impact is removed.** The image bundle and `SSL_CERT_FILE`/`SSL_CERT_DIR` no longer take part in verifying the Releases API host.
- **One environment channel the plan did not name remains: `OPENSSL_CONF`** (SEC-T922-01, LOW). It is in the same maintainer-level class as the residue (c) already recorded in T920, and it does not keep SEC-T920-01 open.
- **Naming:** `--git-ca-file` is kept (the smaller change). The help text (`:855-856`), both docstrings, `CONTRIBUTING.md` and the checklist say that it pins both git and the API. The CI line and the `RELEASE_COMMAND` pin are unchanged.

## 2. The context, the routing and the fail-closed default

**`api_tls_context` (`:699-719`):**
- `ssl.SSLContext(PROTOCOL_TLS_CLIENT)`, then `verify_mode = CERT_REQUIRED` and `check_hostname = True`, set explicitly.
- `verify_flags |= VERIFY_X509_PARTIAL_CHAIN`.
- `load_verify_locations(cafile=ca_file)` only.
- No `load_default_certs`, `set_default_verify_paths` or `create_default_context` call.

**Why `SSL_CERT_FILE`/`SSL_CERT_DIR` have no effect:**
- OpenSSL reads them only through `X509_get_default_cert_file_env`/`_dir_env` inside `set_default_verify_paths`, which is never called.
- `load_verify_locations(cafile=…)` loads that one PEM file and nothing else.
- `test_the_store_holds_exactly_the_files_certificates_whatever_the_environment_says` proves this with both variables pointing at the synthetic root and intermediate. `test_the_environment_does_not_rescue_an_unrelated_ca` proves it at runtime, against a positive control (the default opener does trust the server under the same environment).

**Building the context directly is better than my T920 sketch (`create_default_context(cafile=…)`):**
- It also skips `SSLKEYLOGFILE` handling. That is moot under `python3 -I`, but it is no longer a dependency.
- Python ≥ 3.10 defaults for `PROTOCOL_TLS_CLIENT` (TLS 1.2 minimum, secure ciphers, no compression) still apply.

**Routing (`build_api_opener`, `:722-728`):**
- `build_opener(_RefuseRedirects, HTTPSHandler(context=…))`. Passing an `HTTPSHandler` instance makes `build_opener` drop its default `HTTPSHandler`, and the `_RefuseRedirects` class replaces `HTTPRedirectHandler`.
- `HTTPSHandler` gets no `check_hostname` argument, so the context's value holds.
- The default `HTTPHandler` remains, but `validate_api_target` allows only `https://`, and redirects are refused. So no request can change scheme.
- The default `ProxyHandler` remains. With an `https_proxy` set, urllib tunnels with CONNECT, and TLS to GitLab stays end-to-end under the pinned context. A-21 says no proxy is set. Not a finding.

**Fail-closed default:**
- `_UnconfiguredOpener.open` raises `ReleasePublishError`. `gitlab_request`'s `except` clauses (HTTPError, URLError, OSError, HTTPException, ValueError) do not catch it.
- `create_or_update_release` re-raises it, because its status is `None`, not 404.
- So any path that reaches the API without `main()`'s build fails before a socket opens. `TestNoDefaultOpener` checks this, with `HTTPSConnection.connect` patched to raise.

## 3. VERIFY_X509_PARTIAL_CHAIN and VERIFY_X509_STRICT

**Python's defaults (my reading):**
- I read the engineer's claim against my knowledge of CPython, not re-read at a pinned revision.
- 3.12 `_ssl__SSLContext_impl` sets only `X509_V_FLAG_TRUSTED_FIRST` on a new context.
- 3.13's `create_default_context` adds `PARTIAL_CHAIN | STRICT` for SERVER_AUTH (gh-107361).
- Without the flag, the runner's file would not verify. It ends at Sectigo Root R46 cross-signed by USERTrust, not a self-signed cert, and USERTrust is not in the file. The flag is required, not optional.
- libcurl enables partial chain by default (`CURLSSLOPT_NO_PARTIALCHAIN` turns it off). So git and the API now apply the same rule to the same file (from memory, unverified at curl 8.23.0).

**The leaf as an anchor: acceptable, it adds no exposure.**
- With the flag, any certificate in the file can anchor a chain, including the gitlab.com leaf the runner's file holds.
- That anchor matches only that exact certificate.
- Presenting it needs the leaf's private key. With that key the attacker would pass anyway through R36 or R46, which the file already trusts.
- What still applies:
- The hostname check.
- The leaf's validity period: depth 0 is always time-checked.
- Revocation is checked by neither path, with or without the flag. So the leaf-as-anchor adds nothing to what R36 and R46 already allow.

**Leaf rotation:**
- A new leaf from the same Sectigo DV R36 verifies through R36, which is in the file and acts as an anchor.
- A new intermediate under R46 verifies through R46, as long as the server sends it.
- A move to another CA makes git and the API fail closed together. The checklist already says to update the pinned file before the next tag.
- The stale leaf in the file stays an anchor until it expires. As shown above, that adds nothing.

**Omitting VERIFY_X509_STRICT: right.**
- STRICT adds RFC 5280 profile checks. Examples: an AKI required on non-self-signed certificates, critical basicConstraints on CAs, and stricter encoding rules.
- It does not narrow who can be trusted. That set is already the pinned file.
- libcurl/git does not set it either.
- Setting it could make a release fail closed on a cosmetic chain defect, with no gain against the threat (an on-path certificate that chains to some public CA).
- Because the context is built directly, a later move to Python 3.13 does not bring STRICT in implicitly. The docstring states this.

## 4. TLS calls in the three tag jobs that still send a credential while trusting a bundle

| Job | Call | Credential | Trusts | Status |
|---|---|---|---|---|
| `release` | Releases API (GET, PUT/POST) | `JOB-TOKEN` | the runner's file only | **fixed by T921** |
| `release`, `main-develop-drift-gate` | the pinned git fetches | clone credential | the file plus an empty CA path | fixed by T919 |
| all three | the runner's clone (helper container, `get_sources`) | job token | the file **plus** the helper's compiled-in CA path | SEC-T920-03 (open, LOW) |
| `release` (and any tag job with `artifacts:`, not inventoried) | the helper's artifact upload (`CHANGELOG.md`, `.gitlab-ci.yml:381-384`) | job token | per my memory of the runner source: the system pool **plus** the file | **SEC-T922-03 (new, LOW, unverified)** |
| `release`, drift gate | `apk add git` | none | the image bundle | accepted (signed packages) |
| `release-docs-gate` | `pip install --require-hashes` | none | the image bundle | accepted (hash-locked) |

- **No call in a job line still sends a credential while trusting the image bundle.** The only remaining cases are runner-side: the helper's clone and its artifact upload.
- **Outside the three tag jobs (not in scope; noted only):**
- `wiki-sync` runs `scripts/sync-wiki.py`, which imports `urllib.request` and is the job that reads `WIKI_TOKEN`.
- I did not read which TLS context it uses.
- SEC-T756-02's remainder lists only the non-tag fetches, so the register should confirm that this call is tracked.

## 5. Did any test or control weaken?

**No. The changes make the tests stronger.**

- **`synthetic_ca_file`**
- Now copies the vendored public `tests/fixtures/ca-chains/control/gitlab.com.chain`, so `build_api_opener` can load it.
- No connection is ever verified against it:
  - The servers in `TestRequestHardening`, `TestRedirectsAreStillRefusedWithTheNewHeader` and `TestEveryRedirectStatusIsRefused` are plain `http://127.0.0.1`.
  - `TestMainFailsClosedBeforeAnyGitCall` stops before the API.
- Loading does not check expiry, so the fixture is not a time bomb.
- `resolve_git_ca_file` still sees a regular, non-empty file.
- **`pinned_opener`**
- The redirect tests now run against the production opener (`build_api_opener`) instead of the old default `build_opener(_RefuseRedirects)`.
- So they now prove that `_RefuseRedirects` is present in the opener that ships.
- **Patching `build_api_opener`, three places:**
- **`test_publish_release_job_token`:** it returns the test's recording opener, because `main()` would otherwise replace the test's `OPENER`. The test's subject (no token in argv, URL or output) is unchanged. That test never exercised TLS.
- **`test_publish_release_git_ca`:** it records the path. The added assertion `self.opener_files == []` (no opener from a refused value) is new and stricter. The mutation line moved with the code and still proves that `main()` without the check reaches git.
- **`TestMainBuildsTheOpenerFirst`:** it asserts both the order (opener, then `fetch`) and that `main()` really rebinds the module global.
- **Redirect mutation tests:** they set `mutant.OPENER = mutant.build_api_opener(...)`, as `main()` does. Without it, the module default would refuse and the mutant would look killed for the wrong reason. This is correct.
- **Dry run:** it fakes `build_api_opener` and asserts it was called exactly once with the `--git-ca-file` value. That is an added check.
- **Mutation coverage:** each mutation the plan asks for is also caught by an in-suite behaviour test, not only by the copy-run:
- Default context restored: `test_the_opener_uses_that_context…` and the store-count test.
- Partial chain dropped: `test_accepted_with_the_intermediate_only_partial_chain` and the flag assertion.
- Hostname check off: `test_refused_for_a_certificate_of_another_host`.
- `CERT_NONE`: raises `ValueError` while `check_hostname` is True, so the context test fails.
- Opener built before validation: `TestMainBuildsTheOpenerFirst` and the git-ca refusal test.
- **openssl CLI:** with `CI` set, a missing CLI fails the tests instead of skipping them. The unit-tests job installs `openssl~=3.5` (`.gitlab-ci.yml:113`), so no silent skip in CI.

## 6. Network use by the new tests

**By code, nothing leaves 127.0.0.1:**
- Every server binds `("127.0.0.1", 0)` and every URL is `https://127.0.0.1:<port>`.
- `TestNoDefaultOpener` uses `127.0.0.1:1` with `connect` patched to raise.
- `TestMainBuildsTheOpenerFirst` uses `gitlab.invalid`, but nothing resolves it: `validate_api_target` only parses, and `run_git` and `build_api_opener` are patched.
- The openssl CLI runs locally on files in a temporary directory.
- The tokens are fakes: `t921-fake-token` and `ctl`.

**One exception, depending on the environment (SEC-T922-02):** if a developer's shell sets `https_proxy`/`http_proxy` without a `no_proxy` that covers 127.0.0.1, urllib's default `ProxyHandler` sends these requests to that proxy. The same holds for the older plain-HTTP tests, so the pattern predates T921. CI sets no proxy.

## Findings

### SEC-T922-01: `OPENSSL_CONF` can reconfigure the API context outside the file
- **Severity:** SECURITY:LOW
- **Category:** A02 / A05 (defence in depth)
- **Location:** `scripts/publish-release.py:711` (`ssl.SSLContext(...)`) and `main()` `:874-875`. The job line is `.gitlab-ci.yml:380`.
- **Description** (from memory of OpenSSL ≥ 1.1.1, unverified at the image's OpenSSL 3.x):
- libssl loads the OpenSSL configuration at initialisation, from `OPENSSL_CONF` or the image's `/etc/ssl/openssl.cnf`.
- `SSL_CTX_new` applies its `system_default` section (`ssl_ctx_system_config`).
- A `VerifyCAFile`/`VerifyCAPath` command there sets a separate verify store. `ssl_verify_cert_chain` uses that store instead of the context's own store, so trust could come from outside the pinned file.
- **Why the existing protections miss it:**
- `python3 -I` ignores only `PYTHON*` variables. OpenSSL reads `OPENSSL_CONF` itself.
- `cert_store_stats()` shows the context's store, not a verify store, so the new tests cannot see this.
- git is not exposed: `child_environment` is an allowlist without `OPENSSL_CONF`.
- **Impact:**
- Setting it needs a file-type CI/CD variable at project, group or instance level (maintainer level), or control of the digest-pinned image.
- That is the same class as the recorded residue (c): a variable named `CI_SERVER_TLS_CA_FILE` already replaces the pin. Low.
- **Remediation** (optional, cheap): refuse in `main()`, before `build_api_opener`, and pin the behaviour with a test. Alternatively, add `OPENSSL_CONF` beside `CI_SERVER_TLS_CA_FILE` in the user check of residue (c).
```python
# Before
ca_file = resolve_git_ca_file(args.git_ca_file)
OPENER = build_api_opener(ca_file)
# After
OPENSSL_CONFIG_ENV = ("OPENSSL_CONF", "OPENSSL_CONF_INCLUDE")

def refuse_openssl_config_env(environ=None) -> None:
  """SEC-T922-01: an OpenSSL config could set a verify store beside the pinned file; names only, never values."""
  environ = os.environ if environ is None else environ
  present = [name for name in OPENSSL_CONFIG_ENV if environ.get(name)]
  if present:
      raise ReleasePublishError(f"refusing the API TLS context: {', '.join(present)} is set")

ca_file = resolve_git_ca_file(args.git_ca_file)
refuse_openssl_config_env()
OPENER = build_api_opener(ca_file)
```
- **Unverified:**
- That the pinned `python:3.12-alpine` `openssl.cnf` has no `system_default` `VerifyCA*` entry. No docker was used, so it was not read.
- The exact OpenSSL function names above.

### SEC-T922-02: the HTTPS tests follow a developer's proxy variables
- **Severity:** SECURITY:LOW
- **Category:** A05 (test isolation; plan-207 "No network call from tests")
- **Location:** `tests/functional/test_publish_release_api_ca.py`:
- `_WithPki.get`
- `test_the_environment_does_not_rescue_an_unrelated_ca`
- `TestNoDefaultOpener`
- The same pattern exists in the older 127.0.0.1 tests of `test_publish_release*.py`.
- **Description:**
- `build_api_opener` keeps urllib's default `ProxyHandler`.
- With `https_proxy` set and no matching `no_proxy`, `proxy_bypass_environment` does not exempt 127.0.0.1, so the request, carrying a fake token, goes to the proxy.
- **Impact:** only fake tokens are exposed, and only outside CI. The tests can also fail, or pass for the wrong reason, behind a corporate proxy.
- **Remediation:** in `_WithPki.setUp` (and the other local-server classes), make every proxy lookup bypass 127.0.0.1 for the whole test.
```python
# After
def setUp(self):
  patcher = mock.patch.dict(os.environ, {"no_proxy": "127.0.0.1", "NO_PROXY": "127.0.0.1"})
  patcher.start()
  self.addCleanup(patcher.stop)
```

### SEC-T922-03: the release job's artifact upload sends the job token through the helper, trusting the system pool beside the file
- **Severity:** SECURITY:LOW
- **Category:** A02
- **Location:** `.gitlab-ci.yml:381-384` (`release` → `artifacts: paths: [CHANGELOG.md]`). The upload runs in the helper container after `script`.
- **Description** (from memory of GitLab Runner `network/client.go` `addTLSCA`, unverified at 19.5.3):
- The helper's artifact uploader sends `JOB-TOKEN`.
- When `CI_SERVER_TLS_CA_FILE` is set, it builds `RootCAs` from `x509.SystemCertPool()` and then appends the file.
- So the helper image's system store is trusted **beside** the pin. That is added trust, not a fallback.
- This is the same component and class as SEC-T920-03 (the helper's clone), but a different call. No pipeline line can reach it.
- **Impact:** the token is exposed to the SEC-T756-02 threat at upload time through the helper's store. That exposure is no larger than at clone time, which SEC-T920-03 already covers.
- **Remediation options** (a user decision):
- Record it as accepted residue with SEC-T920-03.
- Or drop `artifacts:` from `release` if `CHANGELOG.md` as a job artifact is not needed. The Release itself is published through the API. Dropping it removes the call, and the job's `PINNED_JOBS` pin and its tests then need updating.
```yaml
# Before
artifacts:
  paths:
    - CHANGELOG.md
  expire_in: never
# After (only if the user does not need the artifact)
# (no artifacts: section; SEC-T922-03)
```
- **Not inventoried:** whether `release-docs-gate` or `main-develop-drift-gate` declare `artifacts:` or `cache:`.

## Per-id table

| ID | Severity | Status after T921 | Note |
|---|---|---|---|
| SEC-T920-01 | LOW | **fixed (by code)** | runtime proof: the first `v*` tag pipeline (rehearsal item updated in `CONTRIBUTING.md`) |
| SEC-T920-03 | LOW | open (unchanged) | the helper's clone; SEC-T922-03 is its sibling call |
| SEC-T756-02 remainder | LOW | open (unchanged) | non-tag jobs' fetches; see the `wiki-sync` note in § 4 |
| SEC-T922-01 | LOW | new, open | `OPENSSL_CONF` / `system_default` verify store |
| SEC-T922-02 | LOW | new, open | proxy variables in local-server tests |
| SEC-T922-03 | LOW | new, open (unverified) | helper artifact upload: system pool plus the file |

**Informational, no id:** the comment at `.gitlab-ci.yml:377-379` still describes only the fetches and "before any git call". It is not wrong, and plan-207 barred CI edits. Update it at the next CI change.

## Recommendations (in priority order)
1. Merge as is. No condition.
2. Next register: track SEC-T922-01..03 as LOW debt (owner devops-engineer), and mark SEC-T920-01 fixed, with its runtime proof pending.
3. Cheap follow-ups that can be batched:
 - SEC-T922-02: the `no_proxy` patch.
 - SEC-T922-01: the `OPENSSL_CONF` refusal and a test, or a line in residue (c).
4. SEC-T922-03: the user decides whether to drop the `release` artifact or accept the call with SEC-T920-03.
5. First tag pipeline: confirm that `release` publishes, which proves the runner's file alone verifies the API host under the partial-chain flag.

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
| LOW | 4 (SEC-T920-01, SEC-T922-01..03) | 1 (SEC-T920-01) | 3 |

### Justification
- No CRITICAL, HIGH or MEDIUM finding.
- No breach of an Immutable Security Constraint.
- No required control was omitted, removed, disabled or weakened:
- T921 adds a control, the API trust pin.
- The existing ones still hold: redirect refusal, host pin, token withholding and the git pin.
- SEC-T920-01 is fixed by code.
- The three new LOWs are defence-in-depth or runner-side items. PASS holds once each is tracked as technical debt (§ Security Gate Protocol item 3).

### Conditions
None. The LOWs are tracked as debt.

### Blockers
None.

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes (token scope, no new caller) | 0 |
| A02: Cryptographic Failures | Yes (TLS context, trust anchors, partial chain) | 2 (SEC-T922-01, SEC-T922-03) |
| A03: Injection | Yes (argv, path in messages) | 0 |
| A04: Insecure Design | Yes (fail-closed default opener, order in `main()`) | 0 |
| A05: Security Misconfiguration | Yes (env channels, proxy) | 1 (SEC-T922-02) |
| A06: Vulnerable Components | No (no dependency change) | 0 |
| A07: Auth Failures | Yes (job-token exposure paths) | 0 |
| A08: Data Integrity Failures | Yes (tests, mutations, dry run) | 0 |
| A09: Logging & Monitoring | Yes (messages print no path, URL without credential) | 0 |
| A10: SSRF | Yes (`https://` only, host pinned, redirects refused) | 0 |

## Limits
- Read-only review. I ran no tests, no CI and no docker. The run evidence is the orchestrator's and the engineer's.
- **Not re-read at a pinned revision. These claims are from my knowledge of the sources, marked where they matter:**
- CPython 3.12 `_ssl.c` and 3.13 `ssl.py` (I agree with the engineer's reading).
- OpenSSL's config handling (`ssl_ctx_system_config`, `VerifyCAFile`, verify store), behind SEC-T922-01.
- libcurl's default partial chain.
- GitLab Runner's `addTLSCA` (system pool plus file), behind SEC-T922-03.
- **Not read:**
- The image's `openssl.cnf`.
- `scripts/sync-wiki.py`'s TLS setup.
- The `artifacts:`/`cache:` of the two gate jobs.
- `scripts/publish-release.py` lines 370-640. Only searched; they hold no network code.
- I read no settings files, secrets or CI variables, and did not open `tests/golden/held-out/`.

## Orchestrator addendum

- **Orchestrator checks:** publish-release suites 237 OK and `test_ci_hash_pins` + `test_pin_bump_checklist` OK in the T921 worktree; no assertion line removed in the diff. The clean-worktree suite and pipeline are recorded in the merge request.
- **Open user decision:** SEC-T922-03 (drop the `release` job's `CHANGELOG.md` artifact, or accept the helper's upload as residue with SEC-T920-03).
- **For register v37:** SEC-T920-01 fixed (runtime proof pending, first `v*` tag pipeline); SEC-T922-01, -02, -03 new tracked-LOW; check whether `scripts/sync-wiki.py`'s TLS (the job that reads `WIKI_TOKEN`) is tracked under SEC-T756-02's remainder or needs its own id.
