# T936 — Batch I part A: install.sh (SEC-T725-01 to -03, SEC-T762-05, TL-T753-06, SEC-T780-03, -04, -07, TL-T780-03, -06)

**ID:** T936
**Owner:** devops-engineer
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-06
**Completed:** 2026-12-06
**Based on:**
- `docs/plans/plan-215-batch-i.md`
- The user's words of 2026-12-06, verbatim: "I go"

## 1. What and why

Carry out the T936 item of plan-215 § Task Decomposition.

## 2. Output

Commits on `agent/devops-engineer/T936`.

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- No ledger, brief or plan edits.
- No push, merge, tag or release.
- No `docker`.
- Never open `tests/golden/held-out/`.
- Never read secrets or the user's settings files.
- No hand edit of a derived platform folder.
- Token budget: 120k.

## 4. Acceptance criteria

See plan-215 § Task Decomposition. Every id is fixed, or ruled no longer applicable or accepted with evidence. These pass: `validate-tasks.py`, `test_link_integrity`, `test_team_health*`, `scorecard.py --check`, `sync.mjs --root implementation --check`, `generate-registry.py --check`, `test_root_install_parity --print-drift` (no new drift), and the tests of every touched file. Every removed or loosened assertion has a stated replacement; mutations (on a copy, with `timeout` and `ulimit -v`) show each new check catches its target. For T938: verdict PASS, CONDITIONAL_PASS or FAIL; every finding graded SECURITY:*.

## 5. Blocker protocol

Report each blocker with its type and severity.
