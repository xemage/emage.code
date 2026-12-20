# plan-237 — A leaner harness: measure, trim, review by risk

**Created:** 2026-12-20
**Based on:**
- `docs/artifacts/harness-review-freehand-v1.md` (the review of emage.code in the light of the paper "Freehand", arXiv 2612.02442v1, and of the audit of 2026-12-09 that the user attached);
- `docs/decisions/ADR-018-review-depth-by-risk.md` (proposed);
- `docs/artifacts/task-tier-schema-v1.md`, `docs/decisions/ADR-004-tb-inconclusive-guardrail-demotion.md`.

**Scopes:** `T982`, `T983`, `T984`, `T985`, `T986`, `T987`, `T988`, `T989`, `T990`, `T991`, `T992`, `T993`, `T994`, `T995`, `T996`, `T997`.

## User request (2026-12-20, verbatim)

> Read and understand https://arxiv.org/html/2612.02442v1. Then read the attached document. Then review emage.code with the new knowledge and create an improvement plan and small, very detailed steps / task briefs with rules which can be executed by "cheaper" models. When there are open decision, show be the options interactively and recommend the best option.

## User decisions (2026-12-20, dialog answers verbatim)

| Question | Answer |
|---|---|
| Lean scope: how should the always-loaded instructions get leaner? | "Trim for everyone (Recommended)" |
| Security rule: how should `security-guidelines` load? | "Short always-on core (Recommended)" |
| Benchmark: how far should the Terminal-Bench comparison go? | "Fix now, pilot later (Recommended)" |
| Process: should the review process depend on risk? | "Risk-based steps (Recommended)" |
| MCP servers: which should leave the default set? | "Remove all three (Recommended)" |
| Git rules: how should they be enforced? | "Short rule, GitLab enforces (Recommended)" |
| Budgets: what should replace the token budgets? | "Measured meter (Recommended)" |

## Result to reach

- Every session loads about 3,300 tokens of instructions instead of 11,900, and a test keeps it there.
- Use and cost come from the session logs, not from estimates.
- A small text change no longer needs a security review and a register task of its own.
- The benchmark can be run on what emage.code really installs.

## Approach

Twelve changes already exist as tested patches in [`docs/artifacts/plan-237-patches/`](../artifacts/plan-237-patches/README.md). A cheaper model applies them step by step and compares each result with the numbers in its brief. It designs nothing. Two tasks (T992, T993) need some judgement and go to a mid-tier model. The security review goes to a frontier model.

| Task | What | Owner | Tier → model | Merge request |
|---|---|---|---|---|
| T995 | Security review of all patches, before anything merges | security-engineer | judgment → Opus 5.5 | A (its verdict) |
| T997 | Repair an installer test that fails on this machine since 2026-12-20 | backend-developer | mechanical → Haiku 5.5 | A |
| T982 | Script and test that cap the always-loaded text | backend-developer | mechanical → Haiku 5.5 | A |
| T983 | Script that measures use per agent | backend-developer | mechanical → Haiku 5.5 | A |
| T984 | `AGENTS.md`: MCP permission text becomes a link | backend-developer | mechanical → Haiku 5.5 | A |
| T985 | Short Git rule, corrected worktree skill | backend-developer | mechanical → Haiku 5.5 | A |
| T986 | PoC rule loads for PoC work only | backend-developer | mechanical → Haiku 5.5 | A |
| T987 | Security core always loaded, checklists with code | backend-developer | mechanical → Haiku 5.5 | A |
| T988 | No default token budgets | backend-developer | mechanical → Haiku 5.5 | A |
| T989 | Checkpoints kept in full, read selectively | backend-developer | mechanical → Haiku 5.5 | A |
| T990 | Copilot hook removed; root drift declared | backend-developer | mechanical → Haiku 5.5 | A |
| T991 | Three MCP servers removed (**breaking**) | backend-developer | mechanical → Haiku 5.5 | B |
| T992 | Benchmark setup repaired, no API cost | devops-engineer | standard → Sonnet 5.5 | C |
| T993 | Debt register becomes one living file | tech-lead | standard → Sonnet 5.5 | D |
| T994 | Review classes in the shipped text | backend-developer | mechanical → Haiku 5.5 | D |
| T996 | Root refresh and closeout | orchestrator | standard, top-level session | D |

**Order:**

```mermaid
graph LR
  T995[T995 security review] --> A
  T997 --> T982 --> T983 --> T984 --> T985 --> T986 --> T987 --> T988 --> T989 --> T990 --> A{{merge A}}
  A --> T991 --> B{{merge B}}
  B --> T993
  ADR[ADR-018 accepted] --> T993 --> T994 --> T996 --> D{{merge D}}
  T992 --> C{{merge C}}
```

- T995 and T992 can start at once, beside T997. The verdict of T995 is committed after T990, because each brief checks that the commit before it is the one it expects.
- **One shared branch per merge request, one agent at a time.** `git-workflow` asks for one worktree per task. Here the patches build on each other, so a shared branch saves nine merges, test runs and drift declarations. This is a deliberate exception for this plan.
- **Model names:** Claude Code takes a model per agent run (`haiku`, `sonnet`, `opus`). A mechanical task that fails goes one tier up once (`mechanical-tier-escalation-policy`), with the reason in the Outcome.

## Rules for every brief

These rules are repeated in each brief, because the assignee reads only its brief.

1. Do only the numbered steps, in their order. Do not improve, reword or reformat anything else.
2. Compare each result with the expected one. If it differs, stop and report. Do not repair it.
3. Never edit by hand: `.claude/`, `.cline/`, `.clinerules/`, `.github/`, `.opencode/` (also under `implementation/`), `docs/releases/`, files ending in `-v<N>.md`, and `tests/golden/`. Never open `tests/golden/held-out/`.
4. Never read `.env*`, credential or token files, or the user's settings files.
5. No `docker`, no push, no merge, no tag, no ledger edit.
6. Do not estimate your own token use.

## What the orchestrator verifies itself

- **The executed change is the reviewed patch:** for each commit, `git patch-id --stable` of its source files equals that of the patch file. Derived files follow from `sync.mjs --check` and `generate-registry.py --check`.
- **The full suite** in a clean worktree before merges A, B and D, and a green pipeline for each merge request. Merges are pinned to the commit.
- **Use and cost** of every run with `scripts/session_meter.py`, copied into the Outcome.

## Evidence

All runs on 2026-12-20, in scratch copies of develop `3fa4b941`. Nothing of it was pushed.

| Check | Result |
|---|---|
| The 12 patch briefs, each step run exactly as written and compared with "Expected" | 92 of 92 steps as expected. For T994 the acceptance of ADR-018 was simulated in the copy |
| Full suite on the result, with all documents of this plan | 3,110 tests, no failure, 13 skipped |
| Each commit of that run against its patch (`git patch-id --stable`) | 12 of 12 equal |
| The 35 fast test modules on each single commit T984 to T991 | Pass, except `test_root_install_parity`: the drift is declared only in T990 and T991 |

**What the dry run corrected.** T990 changes 7 files, not 6, because the registry carries the time of the last commit. The brief has the right number now.

**A failure that this plan did not cause (T997).** The first full runs had one failure, `test_interrupt_after_the_second_rename_discards_the_old_tree`. It fails on unchanged develop too. Since 2026-12-20, Claude Code puts its own `rm` guard first on the `PATH` of its shell commands on this machine. The test replaces `rm` with a script; script and guard then call each other without end (201 calls counted). The pipeline has no such guard. T997 repairs the test and leaves the guard active. Until it is merged, this one failure is expected in local full runs.

**Not tested:** a cheaper model has not executed a brief yet, and T992 and T993 have no dry run because their content is still to be written.

## Constraints and risks

| Risk | Answer |
|---|---|
| `develop` changes before a patch is applied | `git apply --check` fails, the task stops, the orchestrator rebuilds the patch |
| Cheaper models miss a rule that no longer loads always | The hard limits stay in `AGENTS.md`; detailed rules load with the files they concern; the briefs carry their own rules |
| On GitHub Copilot or Cline a scoped rule loads later than expected | Not observed in a live session. The hard limits do not depend on it. Opencode cannot scope and keeps loading the security rule |
| Removing three MCP servers breaks a project that uses them | Migration steps are in the wiki page; the next release is a MAJOR one; the old entries can be kept under the user's own names |
| Patches hide something | T995 reads every patch before the first merge |

- The root refresh (T996) needs the user's approval at that moment.
- No change to GitLab settings, runners, hosts or CI variables.

## Not in this plan

- **The benchmark pilot**: 30 trials (10 tasks, 3 variants), proposed cap $60. After T992 the orchestrator asks the user about the run, its cap and the host. It can show a difference in cost, not in score.
- **Fixed phases of the `orchestrator` agent and the mandatory skill table**: decided after the pilot.
- **The release**: T991 makes the next release a MAJOR one. It carries the two accepted findings SEC-T660-01 and SEC-T665-01, which need a fix or a new acceptance.

## A habit that saves more than the trim

The top-level session costs more than all subagents together, because it keeps one history for months: on average 420,000 tokens on each turn. Starting each plan in a new session could have saved up to $622 of $3,192 at list prices. The new session reads the plan and the last checkpoint. This needs no change in the repository; T994 adds the advice to the shipped text.

## Approval

- [ ] Approved by the user
- [ ] ADR-018 accepted by the user (needed for T993 and T994 only)

## Addendum 1 — approval (2026-12-20)

The question to the user: "Do you approve plan-237, so that I merge !768 into `develop`, start the security review and then run the tasks, merging each finished group into `develop` once its checks pass? And do you accept ADR-018?"

The user's answer, verbatim:

> approve plan-237

- plan-237 is approved. The approval checkbox above is left for the user; this addendum records the words.
- **ADR-018 was not answered and stays "Proposed".** T993, T994 and T996 wait for it. T995, T997, T982 to T992 and the merge requests A, B and C do not depend on it.
