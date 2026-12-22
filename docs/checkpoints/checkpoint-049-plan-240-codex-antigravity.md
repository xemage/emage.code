# checkpoint-049 — plan-240, Codex and Antigravity

**Phase:** improvement (`plan-240`)
**Written:** 2026-12-22
**Author:** orchestrator
**Based on:**
- `checkpoint-048`;
- `docs/plans/plan-240-codex-antigravity.md` (Outcome); `docs/decisions/ADR-019-add-codex-and-antigravity.md` (accepted);
- the reviews T1009 and T1010, v1 and v2 each;
- `docs/tracked-debt.md`; merge request !775.

**Ledger at this checkpoint:** **0 active, 806 completed** (checkpoint-048: 0 active, 797 completed).

## Phase summary

- Six platforms: Codex and Antigravity are new. Both read the skills in `.agents/skills/`; commands are skills named `emage-<command>`.
- The installer records each file it writes in `.agents/` and `.codex/` and removes nothing else.
- Claude Code: MCP tools load on demand, 14 commands are started by the user only. Always-loaded text: 24,341 characters with the descriptions, which the check now counts; 28,140 on Opencode.
- Benchmark runner: refusals, turns and the probe task.
- Root refreshed (167 paths), drift `[]`.

## Key decisions (the user's words, verbatim)

- "For the next release also plan to add Codex and Antigravity." and "implement as much as possible".
- ADR-019: "Accept (Recommended)".
- Root refresh: "Yes, refresh in 775 (Recommended)".
- Orchestrator: no Antigravity agent gets the MCP servers, the two orchestrators included.

## Open / carried over

- **Live check in both clients** (TD-T1009-01), the user; the release document says that it was not done if it was not.
- **Due now:** SEC-T950-01 and SEC-T950-02 (the installer's notice functions).
- **Next release, MAJOR:** items 43 (new acceptance of SEC-T660-01 and SEC-T665-01, with the scope of items 49 and 57), 55, 56, 57 and 58 of `docs/tracked-debt.md`; the Security Engineer's dated statement comes before the question.
- `scripts/session_meter.py` has no price for the newest model, so three agent runs have no cost figure.

## Token metrics

See plan-240 § Outcome, one line per agent run. The top-level session: not measured.

## Next steps

Prepare v14.0.0 in a plan of its own.
