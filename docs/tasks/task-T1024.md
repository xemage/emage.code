# T1024 — Security review of T1023 and T1025, and the grades of the open findings

**ID:** T1024
**Owner:** security-engineer
**Status:** done
**Priority:** P0
**Tier:** judgment
**Depends on:** T1023, T1025
**Affects:** —
**Created:** 2026-12-23
**Based on:** `docs/plans/plan-241-release-v14.md` (Addenda 1 and 2); `docs/artifacts/mcp-pin-audit-next-v3.md`; `docs/artifacts/release-next-audit-v3.md`; `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v1.md`

## Objective

An independent read of the Playwright pin bump and of the change to the MCP merge, a grade for each open finding of the two audits, and the second look that T1016 requires after `servers.yaml` and the GitLab part of `implementation/PREREQUISITES.md` changed.

## Questions

1. **T1023:** is the bump sound (new tools, flags, network destinations, file access, blocked origins, browser version)? Is a denied tool missing? Are the documents right about what a user must do?
2. **T1025:** is the rule in `scripts/merge-mcp-json.py` right and narrow enough? Can it keep a value that is not stricter? Do the notes print a value? Are the three guides right, Codex included?
3. **Grades with reasons:** F-1 (before and after the bump), F-2 (`server-memory@1.0.0`, no bump because every fixed version needs Node 24), F-3 (Docker Engine on the user's runner hosts), TL-T1014-01 (before and after T1025), TL-T1014-09 (v13.0.0 ships GitLab MCP 2.2.5, in the range of GHSA-3fwh-c74v-78v3). For each open one: owner, fix, deadline or trigger.
4. **T1016:** does the statement for SEC-T660-01 and SEC-T665-01 still hold on this commit, and do its two questions stay as they are?
5. **`docs/tracked-debt.md`:** the changes of rows 52.18, 55.3 and 58 and the new rows. Row 52.18 now says that on a probe tag only the two gate jobs run (its rule 1 asks for this review).

## Outputs

`docs/artifacts/security-review-t1024-playwright-pin-v1.md` (returned as text; the orchestrator saves it)

## Acceptance criteria

- A verdict (`PASS`, `CONDITIONAL_PASS`, `FAIL`) and an answer to each question, with file and line.
- What was not checked is listed.
