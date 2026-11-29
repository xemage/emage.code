# T923 — Tracked-debt register v37

**ID:** T923
**Owner:** tech-lead
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-11-29
**Completed:** 2026-11-29
**Based on:**
- `docs/plans/plan-208-tracked-debt-register-v37.md`
- The user's answer of 2026-11-29, verbatim: "record SEC-T922-03 as accepted residue in register v37"

## 1. What and why

Write register v37 as specified in plan-208 § Task Decomposition, including the rulings on O-1 and O-2.

## 2. Output

`docs/artifacts/tracked-debt-register-v37.md` only, committed on `agent/tech-lead/T923`.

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
- SEC-T922-03 is recorded as accepted residue with its reopen condition.
- These pass: `validate-tasks.py`, `test_link_integrity` and `test_team_health*`.

## 5. Blocker protocol

Report each blocker with its type and severity.
