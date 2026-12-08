# plan-222 — SEC-T932-03: the user's decision on the observation lines

**Created:** 2026-12-08
**Based on:**
- `docs/plans/plan-221-sec-t932-03-observe.md` (Outcome; "Open for the user");
- `docs/artifacts/security-review-t947-sec-t932-03-observe-v1.md` § 5 and § 6;
- `docs/artifacts/tracked-debt-register-v41.md` § 6.2 (item 52, point 17).

**Scopes:** `T948`.

## User decision (2026-12-08, verbatim)

> Decision: Replace them with one silent check

This is the option the orchestrator offered after plan-221: "**Replace them with one silent check (reviewer's recommendation):** it fails the job if the clone's CA file is ever missing or overridden." The offer framed it as the choice for "after the tag pipeline has shown the release-gate result".

## What this decides, and when it applies

1. **Now:** nothing in `.gitlab-ci.yml` changes. The five observation lines of T946 stay as they are, because they are the only way to prove the release-gate runner (T947 § 5 and § 6). A fail-closed check in their place before that proof could fail the release's own tag pipeline if that runner sets no CA file.
2. **At the first `v*` tag pipeline:** read the five words in the tag jobs' logs on the release-gate runner.
   - **All five as on docker and dind** (`ca-file-var=yes ca-file-nonempty=yes clone-ca-config=yes clone-ca-is-ca-file=yes git-ssl-cainfo-var=no`): SEC-T932-03 is closed for the release-gate runner too.
   - **Any other word:** first confirm that runner's executor. A shell executor gives a false "no" (SEC-T947-02 d). Then bring option b, or the cause, back to the user before the replacement.
3. **Then, in the next plan after that tag pipeline:** replace the five lines with one silent, fail-closed check, in the shape of T947 § 6, and pin it with mutation cases in `tests/functional/test_ci_hash_pins.py`. The check prints nothing and changes no trust; it fails the job when the clone's resolved `http.sslCAInfo` is not the runner's non-empty CA file, or when `GIT_SSL_CAINFO` or `GIT_SSL_CAPATH` is set. Use the token-free `"${CI_PROJECT_URL:?}.git"` as the lookup target (SEC-T947-02 a). The replacement fixes SEC-T947-01, because the guard then pins one silent line and needs no allowlist for `echo`. It fixes SEC-T947-02 a and b. The plan includes a Security Engineer review.
4. **For register v42:** record this decision in § 7 as done, and add it to the next-release checklist (§ 6.2) as a step after the tag pipeline, next to item 52 point 17. SEC-T947-01 and -02 stay tracked-LOW in batch X until the replacement.

## Task Decomposition

| ID | Title | Owner | Output |
|---|---|---|---|
| T948 | Record the decision (this plan) | orchestrator | This plan; brief `docs/tasks/task-T948.md` |

## Outcome (2026-12-08)

T948 is done: the decision is recorded. The replacement waits for the first `v*` tag pipeline. No id or count changes.
