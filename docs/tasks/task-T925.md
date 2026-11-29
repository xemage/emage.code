# T925 — Security review of the Brave 2.2.0 bump

**ID:** T925
**Owner:** security-engineer
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** T924
**Affects:** —
**Created:** 2026-11-29
**Completed:** 2026-11-29
**Based on:**
- `docs/plans/plan-209-brave-2-2-0-pin-bump.md`
- The user's answer of 2026-11-29, verbatim: "Bump"

## 1. What and why

Carry out plan-209 § Task Decomposition item 2.

## 2. Output

`docs/artifacts/security-review-t925-brave-2-2-0-v1.md` (the orchestrator commits it).

## 3. Constraints

- Read-only: no code or file edits.
- No push, merge, tag or release.
- No `docker`.
- Never open `tests/golden/held-out/`.
- Never read secrets or the user's settings files.
- Do not run the Brave server and do not use an API key.
- Token budget: 60k.

## 4. Acceptance criteria

See plan-209 § Task Decomposition. A verdict (PASS, CONDITIONAL_PASS or FAIL) with every finding graded.

## 5. Blocker protocol

Report each blocker with its type and severity.
