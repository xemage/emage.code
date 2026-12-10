# T975 — Tracked-debt register v46

**ID:** T975
**Owner:** tech-lead
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-10
**Completed:** 2026-12-10
**Based on:**
- `docs/plans/plan-233-tracked-debt-register-v46.md`
- The user's request of 2026-12-10, verbatim: "v46 go"

## 1. What and why

Write register v46 as specified in plan-233 § Task Decomposition.

## 2. Output

`docs/artifacts/tracked-debt-register-v46.md` only, committed on `agent/tech-lead/T975`.

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- No push, merge, tag or release.
- No ledger, brief or plan edits.
- No `docker`.
- Never open `tests/golden/held-out/`.
- Never read secrets or the user's settings files.
- Token budget: 100k (v45 took about 106k).

## 4. Acceptance criteria

- Every changed or new id has a row.
- The counts add up and match the derivation from v45.
- These pass: `validate-tasks.py`, `test_link_integrity` and `test_team_health*`.

## 5. Blocker protocol

Report each blocker with its type and severity.
