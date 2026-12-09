# T960 — Root refresh for ADR-017

**ID:** T960
**Owner:** orchestrator
**Status:** done
**Priority:** P2
**Tier:** mechanical
**Depends on:** —
**Affects:** —
**Created:** 2026-12-09
**Completed:** 2026-12-09
**Based on:**
- `docs/plans/plan-230-root-refresh-adr-017.md`
- The user's words of 2026-12-09, verbatim: "run the refresh now"

## 1. What and why

Refresh the root projections for the 7 paths that T958 declared, as plan-230 states.

## 2. Output

- The 7 refreshed root files.
- The emptied drift baseline.

## 3. Acceptance criteria

- Only the 7 declared paths change.
- `--print-drift` gives `[]`.
- `test_root_install_parity` passes.

## 4. Blocker protocol

Report each blocker with its type and severity.
