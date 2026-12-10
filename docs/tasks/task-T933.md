# T933 — Batch X round 2: git environment pin, pin-test tripwire gaps, release-script fetch check (SEC-T932-01, -02, SEC-T920-04 rest)

**ID:** T933
**Owner:** devops-engineer
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-06
**Completed:** 2026-12-06
**Based on:**
- `docs/plans/plan-213-batch-x-round-2.md`
- The user's words of 2026-12-06, verbatim: "X go, then v39"

## 1. What and why

Carry out plan-213 § Task Decomposition item 1.

## 2. Output

The edits, committed on `agent/devops-engineer/T933` (T933); for T934 the review text returned to the orchestrator, who commits it as `docs/artifacts/security-review-t934-batch-x-round-2-v1.md`.

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- No ledger, brief or plan edits.
- No push, merge, tag or release.
- No `docker`.
- Never open `tests/golden/held-out/`.
- Never read secrets or the user's settings files.
- No change to runners, project settings or CI variables.
- Token budget: 120k.

## 4. Acceptance criteria

See plan-213 § Task Decomposition. For T933 these must pass: `validate-tasks.py`, `test_link_integrity`, `test_team_health*`, `scorecard.py --check`, `test_ci_hash_pins`, the `test_publish_release*` tests, the check-script tests, the GitLab CI lint. Every removed or loosened assertion has a stated replacement; mutations (on a copy, with `timeout` and `ulimit -v`) show each new pin catches its target. For T934: verdict PASS, CONDITIONAL_PASS or FAIL; every finding graded SECURITY:*.

## 5. Blocker protocol

Report each blocker with its type and severity.
