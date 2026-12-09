# T953 — Tracked-debt register v43

**ID:** T953
**Owner:** tech-lead
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-09
**Completed:** 2026-12-09
**Based on:**
- `docs/plans/plan-226-tracked-debt-register-v43.md`
- The user's request of 2026-12-09, verbatim: "v43 go."

## 1. What and why

Write register v43 as specified in plan-226 § Task Decomposition.

## 2. Output

`docs/artifacts/tracked-debt-register-v43.md` only, committed on `agent/tech-lead/T953`.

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
- The counts add up and match the derivation from v42.
- These pass: `validate-tasks.py`, `test_link_integrity` and `test_team_health*`.

## 5. Blocker protocol

Report each blocker with its type and severity.
