# plan-207 — The release job's API calls trust only the runner's CA file (SEC-T920-01)

**Created:** 2026-11-29
**Based on:**
- `docs/artifacts/security-review-t920-batch-x-ca-pin-v1.md` (SEC-T920-01, with the orchestrator's addendum);
- `docs/plans/plan-206-batch-x-sec-t756-02-ca-pin.md` (Outcome).

**Scopes:** `T921`, `T922`.

## User decision (2026-11-29, verbatim)

> SEC-T920-01 go

## Why

Since plan-206, the `release` job's git fetches trust only the runner's CA file, but `scripts/publish-release.py` sends `CI_JOB_TOKEN` to the Releases API through `OPENER = urllib.request.build_opener(_RefuseRedirects)` (line 684), which uses Python's default trust store: the image bundle and `SSL_CERT_FILE`/`SSL_CERT_DIR`. Same token, same job, same threat as SEC-T756-02 (graded LOW).

## Task Decomposition

1. **T921** (devops-engineer), in `scripts/publish-release.py` and its tests:
   - Build the API opener from the CA file that `resolve_git_ca_file` already validates, with an `ssl.SSLContext` that loads **only** that file (no default paths, no `SSL_CERT_FILE`/`SSL_CERT_DIR`), keeps hostname checking and `CERT_REQUIRED`, and keeps `_RefuseRedirects`. Resolve and validate the file once, before the first API call and before any git call; no API call may use a default context.
   - **Partial chain:** the runner's file ends in Sectigo Root R46 cross-signed by USERTrust (not self-signed; plan-206 § Facts). Check from CPython source or documentation whether Python 3.12 (the job image, `python:3.12-alpine`) enables `VERIFY_X509_PARTIAL_CHAIN` by default; if not, set it, and say so with the source.
   - **Naming:** the argument now pins both git and the API. Either keep `--git-ca-file` and say so in its help and docstring, or rename it consistently (CI line, `RELEASE_COMMAND` pin, tests, dry run, docs). Prefer the smaller change; state the choice.
   - **Tests (no network):** the opener's context holds exactly the certificates of the given file (`cert_store_stats()` or equivalent); a local TLS server on 127.0.0.1 with a synthetic chain (root → intermediate → leaf, generated in a temp dir at test time) is accepted when the file holds the intermediate only (proves partial chain) and refused with an unrelated CA; `SSL_CERT_FILE`/`SSL_CERT_DIR` pointing at the synthetic root do not make an unrelated-CA case pass; redirects are still refused. Mutations on a copy (with `timeout` and `ulimit -v`): default context restored, partial-chain flag dropped, hostname check off, `CERT_NONE`, opener built before validation. If the local Python lacks something a test needs, skip with a reason rather than weaken it, and report it.
   - Update `CONTRIBUTING.md` and `docs/wiki/mcp-pin-bump-checklist.md` where they say only git uses the file. No `.gitlab-ci.yml` change unless the argument is renamed.
   - No image digest, runner, project-setting or CI-variable change.
2. **T922** (security-engineer, read-only): review T921 with a status for SEC-T920-01, and name any TLS call in the three tag jobs that still trusts the bundle with a credential. The orchestrator supplies the diff and the run evidence.

After T922: the orchestrator verifies (gates, clean-worktree full suite, diff read for weakened assertions), opens one merge request and merges it on a green pipeline. **Runtime proof:** the first `v*` tag pipeline. Optional and only on the user's word: a scratch-project job that opens `https://gitlab.com/api/v4/version` with the same context and the runner's file (no token).

## Constraints

- No `docker`. No runner, host, project-setting or CI-variable change. No image-digest change.
- No push, merge, tag or release by any agent. No network call from tests.
- Never read secrets or the user's settings files; never print a URL with a credential.
- Never open `tests/golden/held-out/`. Never edit `tests/golden/` or a published `docs/releases/v*.md`.
- Downloads only into the scratchpad.
- Budgets: T921 80k, T922 50k.

## Approval

- [ ] Approved by the user

## Outcome (2026-11-29)

**T921** (devops-engineer, `cd073d18`): `scripts/publish-release.py` builds the API opener in `main()` from the CA file `resolve_git_ca_file` validated, before the first git or API call. The context is a bare `SSLContext(PROTOCOL_TLS_CLIENT)` that loads only that file, with `CERT_REQUIRED`, `check_hostname` and `VERIFY_X509_PARTIAL_CHAIN` (Python 3.12 sets only `X509_V_FLAG_TRUSTED_FIRST`; 3.13 adds it only in `create_default_context`; `VERIFY_X509_STRICT` deliberately not set). `_RefuseRedirects` kept. The module-default opener refuses every call. `--git-ca-file` keeps its name; its help, the docstrings, `CONTRIBUTING.md` and the checklist say it pins git and the API. 11 new tests on a local TLS server with a synthetic chain; 9 of 9 mutations caught. No `.gitlab-ci.yml` change. Budget: about 138k tokens by the harness count against 80k (the agent reported about 75k).

**T922** (security-engineer): `docs/artifacts/security-review-t922-api-ca-pin-v1.md`, PASS; 0 CRITICAL, HIGH or MEDIUM. SEC-T920-01 fixed by code; the leaf acting as an anchor under PARTIAL_CHAIN adds no exposure. New LOW: SEC-T922-01 (`OPENSSL_CONF` could set a verify store beside the file), -02 (local-server tests follow a developer's proxy variables), -03 (the helper's artifact upload trusts the system pool beside the file; user decision). For register v37.

**Runtime proof:** the first `v*` tag pipeline. **No root drift.**
