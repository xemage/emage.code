# T926 — Root refresh for the Brave 2.2.0 pin

**ID:** T926
**Owner:** orchestrator
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** T925
**Affects:** —
**Created:** 2026-11-29
**Completed:** 2026-11-29
**Based on:**
- `docs/plans/plan-209-brave-2-2-0-pin-bump.md`
- The user's answer of 2026-11-29, verbatim: "Bump"

## 1. What and why

Carry out plan-209 § Task Decomposition item 3.

## 2. Output

The refreshed root folders and an emptied drift baseline.

## 3. Constraints

- Needs the user's approval at that moment.
- No push, merge, tag or release.
- No `docker`.
- Never open `tests/golden/held-out/`.
- Never read secrets or the user's settings files.
- Do not run the Brave server and do not use an API key.
- Token budget: 20k.

## 4. Acceptance criteria

See plan-209 § Task Decomposition. `--print-drift` gives `[]` apart from the user's own edits.

## 5. Blocker protocol

Report each blocker with its type and severity.
