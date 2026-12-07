# plan-220 — SEC-T702-09's record: the open question closed

**Created:** 2026-12-07
**Based on:**
- `docs/artifacts/tracked-debt-register-v41.md` § 7, question 3 (carried since v36 § 7 and v37 § 7);
- `docs/artifacts/tracked-debt-register-v22.md` § 2.3 and § 6.1;
- `docs/plans/plan-204-tracked-debt-register-v36.md` § Outcome (the orchestrator's correction);
- `docs/releases/v11.0.0.md` (K-28) and `docs/releases/v12.0.0.md` (M-4, X-04, K-28).

**Scopes:** `T945`.

## User request (2026-12-07, verbatim)

> SEC-T702-09 go

## Facts (the orchestrator's record, each read from the tree or the tags on 2026-12-07)

| Fact | Source |
|---|---|
| The `v11.0.0` tag (2026-11-14) pins `@brave/brave-search-mcp-server@2.1.4` | `git show v11.0.0:.mcp.json` |
| v11.0.0 shipped SEC-T702-09 as a `SECURITY:MEDIUM` accepted by the user for v11.0.0 only (K-28) | `docs/releases/v11.0.0.md` lines 42, 229, 324 |
| The pin bump to 2.1.5 (T851, `bb9ccb37`; develop `0657ec2d`, 2026-11-19) is not an ancestor of `v11.0.0` | `git merge-base --is-ancestor 0657ec2d v11.0.0` (false) |
| Register v22 records SEC-T702-09 **fixed** by that bump (T852 PASS) and ends the acceptance by its own end condition | `tracked-debt-register-v22.md` lines 21, 90, 122, 167 |
| The `v12.0.0` tag (2026-11-20) pins 2.1.5; its release document records SEC-T702-09 fixed and K-28 closed with no new acceptance | `git show v12.0.0:.mcp.json`; `docs/releases/v12.0.0.md` lines 43, 106, 159, 194, 200 |
| develop pins 2.2.0, still with `--transport stdio` | `.mcp.json` line 62; `implementation/knowledge/mcp/servers.yaml` line 149 |
| Plan-204's Outcome already withdrew the question as an orchestrator error | `plan-204-tracked-debt-register-v36.md` § Outcome, "Correction (orchestrator)" |

## Ruling (orchestrator; no user decision is needed)

There is no conflict between the records, so there is nothing for the user to decide:

1. **The register is right.** SEC-T702-09 is **fixed** (since v22, by T851; shipped in v12.0.0).
2. **The v11.0.0 release document is right and stays as it is.** It describes what v11.0.0 shipped: the 2.1.4 pin under the user's acceptance for v11.0.0 only. That is history, not an open item. Published release documents are not edited.
3. **Plan-204 is not a source of an open status.** Its § 7 text was withdrawn by its own Outcome ("That was wrong").
4. **Register v41 § 7 question 3 misstates the record.** It says that plan-204 and the v11.0.0 release document "record it as the open shipped MEDIUM". Plan-204 does not (see 3), and the release document records a shipped acceptance that v12.0.0 closed. Register v41 is immutable and is not edited.
5. **For register v42:** drop § 7 question 3. Record this plan as the source. SEC-T702-09 stays `fixed` and no count changes.

The only open risk is a rollback to v11.0.0 or earlier, which would bring back 2.1.4. `docs/releases/v12.0.0.md` line 309 already records that, so nothing new is needed.

## Task Decomposition

| ID | Title | Owner | Output |
|---|---|---|---|
| T945 | Record the SEC-T702-09 ruling (this plan) | orchestrator | This plan; brief `docs/tasks/task-T945.md` |

## Outcome (2026-12-07)

T945 is done: the question is closed by this record. Register v42 drops v41 § 7 question 3 and cites this plan. No id or count changes.
