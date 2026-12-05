# T929 — Tracked-debt register v38

**ID:** T929
**Owner:** tech-lead
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-05
**Completed:** 2026-12-05
**Based on:**
- `docs/plans/plan-211-tracked-debt-register-v38.md`
- The user's request of 2026-12-05, verbatim: "v38 go"

## 1. What and why

Write register v38 as specified in plan-211 § Task Decomposition, including the rulings on O-1, O-2 and O-3.

## 2. Output

`docs/artifacts/tracked-debt-register-v38.md` only, committed on `agent/tech-lead/T929`.

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- No push, merge, tag or release.
- No ledger, brief or plan edits.
- No `docker`.
- Never open `tests/golden/held-out/`.
- Never read secrets or the user's settings files.
- Token budget: 50k.

## 4. Acceptance criteria

- Every changed or new id has a row.
- The counts add up.
- O-1, O-2 and O-3 are ruled, each with a reason.
- These pass: `validate-tasks.py`, `test_link_integrity` and `test_team_health*`.

## 5. Blocker protocol

Report each blocker with its type and severity.
