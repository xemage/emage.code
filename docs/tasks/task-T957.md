# T957 — Draft ADR-017: acceptance record provenance (SEC-T735-06, SEC-T806-01, -02)

**ID:** T957
**Owner:** solution-architect
**Status:** done
**Priority:** P2
**Tier:** judgment
**Depends on:** —
**Affects:** —
**Created:** 2026-12-09
**Completed:** 2026-12-09
**Based on:**
- `docs/plans/plan-229-release-acceptance-record-provenance.md`
- The user's decision of 2026-12-09, verbatim: "One ADR for all three (Recommended)"

## 1. What and why

Draft ADR-017 (status Proposed) as specified in plan-229 § Task Decomposition item 1.

## 2. Output

`docs/decisions/ADR-017-<slug>.md` only. The orchestrator commits it (the agent has no shell).

## 3. Constraints

- No edits to accepted ADRs, sources, tests, ledger, briefs or plans.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.
- Token budget: 80k.

## 4. Acceptance criteria

- Every row gives the file, the line and the exact current text, and the exact new text.
- Each superseded accepted row is named.
- The test pins to change are listed.
- Open questions for the user are numbered, each with a recommended option.
- The status is Proposed. The acceptance box is not ticked.

## 5. Blocker protocol

Report each blocker with its type and severity.
