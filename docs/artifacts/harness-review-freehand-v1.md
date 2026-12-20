# Artifact: harness-review-freehand-v1.md

> Immutable once produced; revisions bump `<N>`.

Based on:
- the paper "Freehand", arXiv 2612.02442v1 (read in full on 2026-12-20);
- "emage.code Harness Audit, through the Freehand lens" (2026-12-09), attached by the user and not stored in this repository; its recommendations are called R1 to R8 below;
- this repository at develop `3fa4b941`, and the local Claude Code session logs of this project from early September to 2026-12-20.

## Metadata

- **Producer**: the orchestrator (top-level session). **Date**: 2026-12-20. **Plan**: `docs/plans/plan-237-lean-harness.md`.
- **How it was measured**: text sizes with `scripts/context_size.py`, use and cost with `scripts/session_meter.py` (both are patches of plan-237). Tokens of text are characters / 4, an estimate. Costs are Anthropic list prices read on 2026-12-20; they compare items and are not a bill.

## 1. Result

1. **The audit is right about the direction.** Too much text loads in every session, the token budgets contradict each other, and permission documentation sits where agents pay for it on every turn.
2. **The always-loaded text can shrink from about 11,900 to 3,300 tokens (-72%) without dropping a rule.** This was built and tested, not estimated. The rules stay in the agents, skills and code paths that need them.
3. **That trim is not the big saving.** It is worth about $88 of $3,192, or 3% of the measured cost. Its benefit is fewer rules that contradict each other and more room for the task.
4. **The largest cost is the long-running top-level session**: $1,726, more than all 692 subagent runs together ($1,466). Its context averages 420,000 tokens on each of 10,574 turns. Neither the audit nor the first version of this review saw this.
5. **No one has measured whether emage.code improves results.** The Terminal-Bench run of September never loaded `AGENTS.md` or `CLAUDE.md`. The paper does not settle it either: it did not test multi-agent work.

## 2. What the paper shows, and how far it applies here

| Finding of the paper | Applies to emage.code? |
|---|---|
| With frontier models, one shell tool and about 350 tokens of instructions scored 5.1 points higher and cost 49% less than the vendors' own harnesses (11 settings) | Direction yes, size no. The paper tested single agents in headless benchmarks. Project instructions and multi-agent work were not part of it |
| With lower-tier models the vendor harness wins, for example Claude Code on Sonnet 5.5 by 6.7 points | Yes, as a warning. Cheaper models still need detail, so it must move into briefs and skills, not disappear |
| Restoring one vendor's prompt and tools cost 53% to 68% more and lowered the score by 2.5 to 3.8 points (only the second significant) | Yes: long standing instructions cost money and can do harm |
| Letting the model manage its own transcript left the score unchanged; without it, cost rose 7% to 19% | Yes: context that is never cut costs money. See section 4 |
| Limits belong to the environment, strategy belongs to the model | Yes: GitLab already enforces the branch rule, and the host can enforce budgets |
| 63 tasks with 5 rounds resolve a score only to about 7 points; cost differences are clear | Yes: our 25-task subset can show cost differences, not small score differences |

## 3. What every session loads today

Claude Code, measured on develop and on the tested end state of plan-237:

| Text | Today (characters / tokens) | After plan-237 |
|---|---:|---:|
| `AGENTS.md` | 21,203 / 5,301 | 10,722 / 2,680 |
| `CLAUDE.md` | 888 / 222 | 888 / 222 |
| `poc-guidelines` | 9,614 / 2,404 | 0, loads with PoC files |
| `security-guidelines` | 8,925 / 2,231 | 0, loads with code and configuration; the hard limits move into `AGENTS.md` |
| `git-workflow` | 7,029 / 1,757 | 1,531 / 383 |
| **Total** | **47,659 / 11,915** | **13,141 / 3,285** |

Opencode loads every listed rule at start and cannot scope by path: 13,074 to 6,708 tokens.

Two paragraphs of `AGENTS.md` about MCP permissions hold 3,083 tokens, more than half of the file. The wiki page already holds the same text, so they can be deleted and linked.

## 4. Where the cost goes

| Item | Turns | Cost at list prices | Share |
|---|---:|---:|---:|
| Top-level session | 10,574 | $1,726 | 54% |
| 692 subagent runs | 23,415 | $1,466 | 46% |
| of these: DevOps Engineer (131 runs) | | $454 | 14% |
| Orchestrator (96) | | $239 | 7% |
| Security Engineer (165) | | $184 | 6% |
| Tech Lead (99) | | $153 | 5% |

- **Every turn of the top-level session pays for its whole history again.** Reading that history from the cache cost $925, writing it $645, the output $156. If the context had stayed below 150,000 tokens, the reads alone would have cost up to $622 less. That is an upper bound, because a new session has to read its plan and checkpoint again.
- **The process also costs runs.** Of 774 completed tasks, 181 mention a review, 72 the debt register and 30 a root refresh. There are 47 register versions and 143 security reviews. Small text changes went through the same steps as risky ones.
- **The register can no longer be read in one place.** Version 47 says "as v46", version 46 "as v45", and so on; the next-release checklist is spread over at least six files.

## 5. The audit's recommendations

| Audit | Verdict | What plan-237 does |
|---|---|---|
| R1 Fix and extend the benchmark | Agree on the repair, with limits. 25 tasks resolve cost, not score | T992 repairs it at no API cost; a pilot is a separate decision |
| R2 Move two paragraphs out of `AGENTS.md` | Agree. It is a deletion: the wiki already has both | T984 |
| R3 A lean and a full profile by model tier | Not possible as described: in one session every custom subagent loads the same `AGENTS.md` and rules, whatever its model | One trim for everyone; detail moves into briefs and skills |
| R4 A meter and a host cap instead of budgets | Agree on the meter. The tables contradict each other and no agent can measure itself | T983 and T988; a cap is set by the user where the host offers one |
| R5 Load rules only where they apply | Agree for PoC and Git. For security, partly: a session that edits no code must still see the hard limits | T985, T986, T987 |
| R6 Remove the Copilot hook | Agree. Its format does not match GitHub's documentation, so it most likely never ran | T990 |
| R7 Remove three MCP servers | Agree, for upkeep. The token effect in Claude Code is small, because tool definitions load on demand | T991, a breaking change |
| R8 Consolidate four memory systems | Partly. Checkpoints were shortened on a schedule, which destroys the record | T989; the rest waits for the pilot |

## 6. Findings that the audit does not have

1. **The top-level session is the largest cost** (section 4). Answer: end a plan with a checkpoint and start the next plan in a new session. T994 puts this into the shipped text; the habit itself needs no change in the repository.
2. **`worktree-isolation` contradicted the Git rule.** It told agents to check out `main` and merge locally, with other branch names. T985 corrects it.
3. **`git-workflow` recommended `git reset --hard`**, which `security-guidelines` blocks. T985 gives a recovery that needs no reset and keeps uncommitted work; it was tested in a throwaway repository.
4. **The benchmark copied the working tree.** `tb_delta_agent.py` uploads `.claude/` as it is on disk, including the user's uncommitted `settings.json`. T992 takes the files from a commit instead.
5. **The benchmark's MCP servers probably never started.** The harness package states that a project `.mcp.json` needs explicit approval, and the run was headless. T992 records which servers start.

## 7. What was tested

- **Each change is a patch with its tests**, applied in order to develop `3fa4b941`, one commit per task. On every commit the 35 fast test modules pass, except `test_root_install_parity`: it reports the expected difference to the installed copy in the repository root until that copy is refreshed.
- **The full suite on the end state**: see plan-237, "Evidence".

## 8. Not known

- Whether emage.code raises or lowers the quality of results, on any model. Only the pilot can give a first indication, and only for cost.
- Whether a cheaper model does better or worse with the shorter `AGENTS.md`. The paper warns about this. The briefs of plan-237 therefore carry the detail themselves.
- How Opencode and GitHub Copilot behave in a live session with the new files. The generated files were tested, the assistants were not run.
- The real bill: the costs above use list prices.
