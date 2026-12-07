# T940 — Batch AC

**ID:** T940
**Owner:** devops-engineer
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-07
**Completed:** 2026-12-07
**Based on:**
- `docs/plans/plan-217-batch-ac.md`
- The user's request of 2026-12-07, verbatim: "AC go"

## 1. What and why

Fix SEC-T938-01 and SEC-T938-02 as specified in plan-217 § The 2 ids, with tests.

## 2. Output

Commits on `agent/devops-engineer/T940`: `scripts/authoring-only-paths.py`, `tests/functional/test_install_command_audience.py` (or the existing unit test file of that script), `tests/functional/test_install_removed_platform_v11.py`.

## 3. Constraints

- No push, merge, tag or release. No ledger, brief or plan edits.
- No `docker`. Never open `tests/golden/held-out/`. Never read secrets or the user's settings files.
- Token budget:  kept-name and notice-scan fixes:120k.

## 4. Acceptance criteria

- Both findings fixed as in plan-217, each with a test that fails on the old code.
- The current notice bodies and every shipped manifest still pass.
- These pass: the touched test files, `validate-tasks.py`, `sync.mjs --check`, `generate-registry.py --check`, `scorecard.py --check`, and the full suite `CI=true python3 tests/run.py`.

## 5. Blocker protocol

Report each blocker with its type and severity.
