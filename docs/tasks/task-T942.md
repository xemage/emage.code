# T942 — Batch AC round 2

**ID:** T942
**Owner:** devops-engineer
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-07
**Completed:** 2026-12-07
**Based on:**
- `docs/plans/plan-218-batch-ac-round-2.md`
- The user's request of 2026-12-07, verbatim: "second batch AC round"

## 1. What and why

Fix SEC-T941-01, -02 and -03 as specified in plan-218 § The 3 ids, with tests that fail on the old code.

## 2. Output

Commits on `agent/devops-engineer/T942`, mainly `tests/functional/test_install_removed_platform_v11.py`.

## 3. Constraints

- No push, merge, tag or release. No ledger, brief or plan edits.
- No `docker`. Never open `tests/golden/held-out/`. Never read secrets or the user's settings files.
- Token budget:  notice-scan strength:120k.

## 4. Acceptance criteria

- Each id fixed as in plan-218, each with a mutation case that fails on the old code.
- The current installer passes every scan.
- These pass: the touched test files, `validate-tasks.py`, `sync.mjs --check`, `generate-registry.py --check`, `scorecard.py --check`, and the full suite.

## 5. Blocker protocol

Report each blocker with its type and severity.
