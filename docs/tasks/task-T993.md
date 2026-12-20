# T993 — The debt register becomes one living file

**ID:** T993
**Owner:** tech-lead
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** T991
**Affects:** —
**Created:** 2026-12-20
**Completed:** 2026-12-20
**Based on:**
- `docs/plans/plan-237-lean-harness.md` (merge request D)
- `docs/decisions/ADR-018-review-depth-by-risk.md` point 4. **Do not start before the user has accepted it** (its header then says "Accepted").
- `docs/artifacts/tracked-debt-register-v47.md` and older versions
- The user's answer of 2026-12-20, verbatim: "Risk-based steps (Recommended)"

**Model:** Sonnet 5.5. **Worktree:** `/home/emage/Code/emage/worktrees/agent-tech-lead-T993`, branch `agent/tech-lead/T993`.

## 1. What and why

Each register version describes only the difference to the one before. Version 47 says "as v46", version 46 "as v45". Nobody can read the open items, the accepted risks and the next-release checklist in one place, and every update is a task of its own. This task writes the current state into one file that everyone edits from now on.

This is careful copying, not a new assessment. You change no status, no grade, no owner and no date.

## 2. Output: `docs/tracked-debt.md`

```markdown
# Tracked debt

One living file. Whoever opens, changes or closes an item edits it here, in the same merge request. There is no separate register task. Git keeps the history; the registers v1 to v47 in `docs/artifacts/` stay as they are.

Last checked against: tracked-debt-register-v47.md (2026-12-20, T993)

## Open items
| Id | Batch | What | Owner | Due |

## Accepted risks
| Id | Grade | What | Accepted until | Source |

## Next release checklist
| No. | What must be true | Source |

## Dates
| Date | What |

## User actions
| What | When |

## Closed since v47
| Id | Closed on | Merge request |
```

## 3. Steps

1. **Open items.** Take v47 § 5. Write one row per id, 65 rows. Write every id in full: "SEC-T727-03, -04, -05" becomes three rows. Batch letter, owner and due point come from the row of the batch. "What" is one short sentence; find it with `grep -l "<id>" docs/artifacts/*.md` and the review that created the id. If you cannot find it, write `see v47 § 5`.
2. **Accepted risks.** Take the 47 accepted ids. Start at v47 § 6.1 and follow each "as vNN" back to the version that lists them. One row per id, with the version as source.
3. **Next release checklist.** 38 live numbers (53 is closed). For each number, find the newest version that states its full text, and write one or two sentences that contain every condition. Put the version into "Source". For numbers with several points (43, 52, 54, 55), use one row per point that is still open: `52.18`, `54.1`. Keep the old numbers.
4. **Dates and user actions.** Take v47 § 6.3 and § 7, and older versions where they say "as v46".
5. **New item from plan-237.** Add one checklist row, number 56: the next release removes the MCP servers `filesystem`, `git` and `sequential-thinking`, so it is a MAJOR release and its document needs the migration steps of `docs/wiki/mcp-servers.md`.
6. **Contributor guide.** In `CONTRIBUTING.md` § Merge request checklist add two lines:
   - `- [ ] Review class chosen from the changed files (docs/decisions/ADR-018-review-depth-by-risk.md)`
   - `- [ ] docs/tracked-debt.md updated if this change opens or closes an item`
7. **Count.**

```bash
python3 - <<'PY'
import re
text = open("docs/tracked-debt.md", encoding="utf-8").read()
def ids(name):
    part = text.split(f"## {name}\n", 1)[1].split("\n## ", 1)[0]
    return [line.split("|")[1].strip() for line in part.splitlines() if line.startswith("| ") and not line.startswith(("| Id", "| No.", "|-"))]
opened, accepted, steps = ids("Open items"), ids("Accepted risks"), ids("Next release checklist")
numbers = {re.match(r"\d+", step).group() for step in steps}
print(len(opened), len(set(opened)), len(accepted), len(set(accepted)), len(numbers), sorted(set(opened) & set(accepted)))
PY
python3 docs/tasks/validate-tasks.py; echo "tasks $?"
timeout 300 python3 -m unittest tests.functional.test_link_integrity 2>&1 | tail -1
```

Expected: `65 65 47 47 39 []` (38 carried numbers and number 56), `tasks 0`, `OK`.

8. **Commit:** `docs(debt): keep the tracked debt in one living file (T993)`, ending with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## 4. Rules

- Change only `docs/tracked-debt.md` and `CONTRIBUTING.md`. Never change a register or another file ending in `-v<N>.md`.
- If two versions contradict each other, the newer one counts. List the case in your report.
- If a count differs from the expected one, look for the reason in the registers. Do not make the number fit. Report the ids that are missing or extra.
- Write no network address, host name or token name that the registers leave out on purpose.
- Never open `tests/golden/held-out/`. Never read `.env*`, credential or token files, or the user's settings files.
- No `docker`, no push, no merge, no edit of the plan, this brief or the task lists. Do not estimate your token use.

## 5. Acceptance criteria

- The counts of step 7 are as expected, or every difference is explained with its ids.
- No row says "as v46" or similar. Each can be understood without opening a register.

## 6. Blocker protocol

Report a blocker with type and severity if ADR-018 is not accepted, or if a checklist number has no full text in any version.

## 7. Report

The commit, the output of step 7, contradictions you found, and rows where you wrote `see v47 § 5`.
