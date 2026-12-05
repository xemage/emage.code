# plan-210 — Batch X: TLS trust of the token-bearing Python calls (TD-T923-02, SEC-T922-01, SEC-T922-02)

**Created:** 2026-12-05
**Based on:**
- `docs/artifacts/tracked-debt-register-v37.md` (batch X; TD-T923-02 minted on the orchestrator's O-2);
- `docs/artifacts/security-review-t922-api-ca-pin-v1.md` (SEC-T922-01, SEC-T922-02);
- `docs/plans/plan-207-sec-t920-01-api-ca-pin.md` (T921, the pattern: an opener built from the validated runner CA file).

**Scopes:** `T927`, `T928`.

## User decision (2026-12-05, verbatim)

> continue with the next best step

The orchestrator chose this batch: the three cheapest open batch X items, all on the same theme. Register v38 follows it, so that it records these fixes with SEC-T925-01 to -03. The rest of SEC-T756-02 (the git fetches of `unit-tests` and `main-develop-drift-check`) is left out; it needs a different kind of CI change.

## Facts (the orchestrator's record)

- **TD-T923-02:** `scripts/sync-wiki.py:74` is `OPENER = urllib.request.build_opener(_RefuseRedirects)`, so its `PRIVATE-TOKEN` (`WIKI_TOKEN`) calls trust the image's default store. The `wiki-sync` job (`.gitlab-ci.yml`, about line 253) runs `python3 scripts/sync-wiki.py` (no `-I`) on `develop` when `docs/wiki/**`, `scripts/sync-wiki.py` or `.gitlab-ci.yml` change. It has `allow_failure: true` and no `tags:` of its own, so it runs on the `default.tags` (`docker`) runner, not on the release-gate runner 59129270. It skips when `WIKI_TOKEN` is unset.
- **Whether that runner provides `CI_SERVER_TLS_CA_FILE` is not proven.** T765 (source reading at runner 19.5.2) says the runner provides the chain of its own connection even without `tls-ca-file`. The scratch-project proof (job 18463219541) ran on the release-gate runner, which has `tls-ca-file` set.
- **SEC-T922-01:** `OPENSSL_CONF` (or `OPENSSL_CONF_INCLUDE`) could make libssl's `system_default` section set a verify store beside the pinned file. T922's remediation: refuse it in `main()` of `scripts/publish-release.py` before `build_api_opener`, with a test.
- **SEC-T922-02:** the local TLS-server tests in `tests/functional/test_publish_release_api_ca.py` (and the older 127.0.0.1 tests of `test_publish_release*.py`) follow a developer's `http(s)_proxy` variables, because urllib's default `ProxyHandler` is used.
- **T922 informational note:** the comment at `.gitlab-ci.yml` lines 377-379 describes only the fetches; update it at the next CI change.

## Task Decomposition

1. **T927** (devops-engineer):
   1. **TD-T923-02.** In `scripts/sync-wiki.py`, build the opener from a validated CA file, as T921 did in `publish-release.py`:
      - a bare `SSLContext(PROTOCOL_TLS_CLIENT)`, `CERT_REQUIRED`, `check_hostname`, `VERIFY_X509_PARTIAL_CHAIN`, loading only that file;
      - redirects refused;
      - a module default that refuses every call.

      Take the file from a validated argument or from `CI_SERVER_TLS_CA_FILE`, refused before any token call when it is empty, relative, missing, not a regular file or empty, without printing the path. Refuse `OPENSSL_CONF` and `OPENSSL_CONF_INCLUDE` there too.
      - Pass the file from the `wiki-sync` job line. A missing file must fail the job visibly (the job keeps `allow_failure: true`), not fall back to the store.
      - Decide whether to share code with `publish-release.py` or to duplicate it. `publish-release.py` runs under `python3 -I`, which drops the script directory from `sys.path`, so a shared module needs care. If you duplicate, add a test that the two implementations stay equivalent.
      - Update every CI pin test that covers the `wiki-sync` job.
   2. **SEC-T922-01.** Refuse `OPENSSL_CONF` and `OPENSSL_CONF_INCLUDE` in `publish-release.py`'s `main()`, before the opener is built, naming only the variable and never its value. Pin it with tests.
   3. **SEC-T922-02.** Make every local-server test in `test_publish_release*.py` bypass proxies: a `ProxyHandler({})` in the test's opener, or `no_proxy` covering 127.0.0.1 set and restored in the test. Apply the same to the new `sync-wiki` tests.
   4. **The CI comment.** Update the comment at `.gitlab-ci.yml` lines 377-379 so it says the script pins both git and the API.
   5. **Docs.** Update `CONTRIBUTING.md` and `docs/wiki/mcp-pin-bump-checklist.md` § 3 where they describe which calls trust the runner's file. Add a rehearsal item: the first `wiki-sync` run after the merge is the runtime proof for the `docker` runner.
   6. **Tests.** Write unit tests on a local TLS server with a synthetic chain, as T921 did: the right CA passes, a wrong CA fails, no file refuses, an `OPENSSL_CONF` value refuses, and a redirect is refused. Run mutations on a copy, with `timeout` and `ulimit -v`. Run the GitLab CI lint.
2. **T928** (security-engineer, read-only): review T927. Are TD-T923-02, SEC-T922-01 and SEC-T922-02 fixed? Is anything weakened? Is anything new introduced?

## Runtime proof

`wiki-sync` runs on the `develop` push of the squash merge, because the change touches `.gitlab-ci.yml` and `scripts/sync-wiki.py`. The orchestrator reads that job's result:
- **A pass** proves that the `docker` runner provides a CA file that verifies the API host.
- **A failure** at the CA-file check means that runner provides none. That needs the user, since a runner change is theirs.

## Constraints

- No `docker`.
- Never read secrets, `.env*`, token files or the user's settings files.
- Never open `tests/golden/held-out/`.
- No runner, project, CI variable or server change.
- No push, merge, tag or release by an agent.
- Accepted ADRs, immutable `-vN` artifacts and shipped release documents are not edited.

## Addendum (2026-12-05): T928 FAIL and the fix

T928 v1 (`docs/artifacts/security-review-t928-token-tls-v1.md`): TD-T923-02 (for https URLs), SEC-T922-01 and SEC-T922-02 fixed; nothing weakened; verdict **FAIL** on **SEC-T928-01** (MEDIUM, Immutable Security Constraint 4): `sync-wiki.py` sends `WIKI_TOKEN` to an unvalidated `CI_API_V4_URL` and `CI_PROJECT_ID` (plain http accepted, no host pin, project id unescaped). New LOW: SEC-T928-02 (the equivalence guard does not compare the CA-file resolvers structurally), SEC-T928-03 (two guard tests weaker than they read).

- **T927 (continued):** duplicate `validate_api_target` and `resolve_expected_host` into `sync-wiki.py`; pass `--expected-host "${CI_SERVER_HOST}"` on the `wiki-sync` line; validate before the opener and before any call; refuse plain http in the opener as a second layer; extend the equivalence test to the API-target checks and the CA-file resolvers (SEC-T928-02); make the two guard tests real (SEC-T928-03).
- **T928 (continued):** re-review, v2.

## Addendum 2 (2026-12-05): T928 v2 FAIL

T928 v2 (`docs/artifacts/security-review-t928-token-tls-v2.md`): SEC-T928-01, -02, -03 fixed; nothing weakened; verdict **FAIL** on **SEC-T928-06** (MEDIUM, Constraint 4 and the Logging rule; predates T927): a `WIKI_TOKEN` holding CR or LF is not refused, and `http.client` prints it in a `ValueError` traceback (reproduced by the orchestrator with a fake value). New LOW: SEC-T928-04, -05, -07.

- **T927 (continued):** refuse a control character in `WIKI_TOKEN` before any call, naming the variable only, as `publish-release.resolve_token`; tests and an equivalence row. Also SEC-T928-04 and SEC-T928-07 (same test module). SEC-T928-05 stays tracked.
- **T928 (continued):** v3.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-05)

**T927** (devops-engineer):
- `f024b1bb`: `scripts/sync-wiki.py` builds its opener from a validated CA file (`--ca-file`, else `CI_SERVER_TLS_CA_FILE`; bare `SSLContext`, `CERT_REQUIRED`, hostname check, `VERIFY_X509_PARTIAL_CHAIN`, redirects refused; the module default refuses every call) and refuses `OPENSSL_CONF`/`OPENSSL_CONF_INCLUDE`. `publish-release.py` refuses the same two variables before its opener (SEC-T922-01). Every local-server test bypasses proxies (SEC-T922-02). The code is duplicated, not shared (`-I`), with an equivalence test.
- `46132c93` (SEC-T928-01): `CI_API_V4_URL` and `CI_PROJECT_ID` validated as in `publish-release.py`, the host pinned to `--expected-host`/`CI_SERVER_HOST`, plain http refused in the opener; SEC-T928-02 and -03 test guards made real.
- `43fbb3ff` (SEC-T928-06): a `WIKI_TOKEN` with a control character is refused first, by name only; SEC-T928-04 and -07 test guards.
- The `wiki-sync` line is `python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}" --expected-host "${CI_SERVER_HOST}"`; the `release` line is unchanged, only its comment.
- Mutations: 20, 22 and 17 per round, all caught (the agent's runs). Budget: about 233k tokens by the harness count against 100k + 60k + 50k.

**T928** (security-engineer): v1 FAIL (SEC-T928-01, MEDIUM, Constraint 4), v2 FAIL (SEC-T928-06, MEDIUM, Constraint 4 and the Logging rule; reproduced by the orchestrator), v3 **PASS**. Fixed: TD-T923-02, SEC-T922-01, SEC-T922-02, SEC-T928-01 to -04, -06, -07. Tracked LOW for register v38: SEC-T928-05 (the host pin comes from `CI_SERVER_HOST`, which a Maintainer could override with `CI_API_V4_URL`; the fix is a literal host on both job lines). Informational: the `_normalised_body` docstring is stale; the non-Latin-1 token residue is no finding.

**The orchestrator's own verification:** the diff scope and every removed assertion's replacement in each round, the `main()` order, the SEC-T928-06 reproduction, the affected test modules, and the clean suite at the closeout head. **Not yet done:** the GitLab CI lint, the pipeline and the merge (GitLab authentication was down on 2026-12-05). **Runtime proof:** the first `wiki-sync` run on `develop` after the merge (v3 § 5).
