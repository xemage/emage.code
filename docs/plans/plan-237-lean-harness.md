# plan-237 — A leaner harness: measure, trim, review by risk

**Created:** 2026-12-20
**Based on:**
- `docs/artifacts/harness-review-freehand-v1.md` (the review of emage.code in the light of the paper "Freehand", arXiv 2612.02442v1, and of the audit of 2026-12-09 that the user attached);
- `docs/decisions/ADR-018-review-depth-by-risk.md` (accepted on 2026-12-20, addendum 6);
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

## Addendum 2 — security review and second version of the patches (2026-12-20)

**T995** (security-engineer, Opus 5.5): `docs/artifacts/security-review-t995-plan-237-v1.md`. No critical and no high finding, four medium, seven low.

| Merge request | Verdict | What was needed |
|---|---|---|
| A | CONDITIONAL_PASS | SEC-T995-01: the always-loaded security core said less than the rule, and it claimed that the rule loads by itself where it does not |
| B | CONDITIONAL_PASS | SEC-T995-02: on Opencode an old `filesystem` or `git` server changes from denied to open, and one document said the opposite |
| D | FAIL | SEC-T995-03 and SEC-T995-04: a security-relevant text change could pass as "Small", and the path list of ADR-018 had gaps |

- **All eleven findings are taken over** with the reviewer's replacement texts, word for word. The ceilings rise with them (SEC-T995-01, fix 3). Three test additions come on top: a forged line in the meter (T983), the recovery from another branch (T985), the new words of the review classes (T994).
- **Order changed:** the review and the new patches are committed after T982, not after T990. The brief of T983 expects that commit. T997 and T982 were already done; both patches passed without a finding.
- **New numbers:** Claude Code loads 13,879 characters at the end (about 3,500 tokens, 71% less than today), Opencode 28,056. The text before this addendum says 3,300 tokens; that was the first version.
- **ADR-018:** the user wrote "ADR-018 accepted" before the review ended. The review found the two gaps above, so the record now has a stricter second wording and stays "Proposed" until the user accepts that one. D also needs a re-check by the Security Engineer.
- **T992 and T993** get a security review of their own: T992 because it changes `scripts/`, T993 because it writes the accepted risks and the release checklist into `docs/tracked-debt.md` (ADR-018, point 2). The review of T993 is due before the merge of D.

## Addendum 3 — merge request A (2026-12-20)

- **Re-check** (`docs/artifacts/security-review-t995-plan-237-v2.md`): A PASS, B PASS, D CONDITIONAL_PASS. The eleven findings are resolved. Two new low ones concern D only: SEC-T995-12 (one sentence in ADR-018, taken over word for word) and SEC-T995-13 (a security review of T993, planned above). The optional test word is in `T994.patch`.
- **T997 and T982 to T990** are done by Haiku 5.5. Every step gave the expected result, no task had to go one tier up, and each commit equals its reviewed patch (`git patch-id --stable`):

| Task | Commit |
|---|---|
| T997 | `76244d56` |
| T982 | `b44afd46` |
| T983 | `b0795b48` |
| T984 | `b655bd63` |
| T985 | `e4096731` |
| T986 | `8b82e67b` |
| T987 | `45e05ea2` |
| T988 | `b6ef2807` |
| T989 | `b31e15fb` |
| T990 | `4d50d3b6` |

- **Deviation from the plan:** after T997 and T982, one agent run did four briefs in a row (T983 to T986, T987 to T990) and stopped for the check by the orchestrator. Each task still has its own commit.

Measured use (`scripts/session_meter.py`, list prices):

```text
[meter] Backend Developer: T982 apply context size patch | turns 8 | context 37,342 tokens | in 286,055 (cached 255,380) out 1,144 | ~$0.01 | 0 min
[meter] Backend Developer: T983 to T986 apply patches | turns 35 | context 50,868 tokens | in 1,517,726 (cached 1,466,790) out 6,229 | ~$0.02 | 2 min
[meter] Security Engineer: T995 security review of patches | turns 20 | context 239,842 tokens | in 3,768,367 (cached 2,609,942) out 77,621 | ~$7.86 | 138 min
[meter] Backend Developer: T997 apply installer test patch | turns 7 | context 36,970 tokens | in 247,209 (cached 210,227) out 1,578 | ~$0.01 | 3 min
[meter] Backend Developer: T987 to T990 apply patches | turns 37 | context 53,498 tokens | in 1,674,071 (cached 1,627,182) out 7,988 | ~$0.03 | 2 min
```

## Addendum 4 — merge request C (2026-12-20)

- **T992** is done by Sonnet 5.5 in three rounds: the brief (`95497bea`), four corrections after the check by the orchestrator (`590986e5`), eight after the first security review (`bb54ed35`). The orchestrator then applied the two low findings of the second review (`15afca7b`).
- **Security review:** round 1 FAIL (`docs/artifacts/security-review-t992-benchmark-v1.md`; no critical or high finding, two medium, six low). The main point: a container could write a cost of zero or below and so pass the money check. All eight fixes are taken over word for word. Round 2: PASS (`docs/artifacts/security-review-t992-benchmark-v2.md`), with two new low findings, SEC-T992-09 and SEC-T992-10. Both are fixed with the reviewer's texts, so nothing goes into the debt register. The changed link check was tried with a clean commit, a commit with a link and a failing `find`.
- **Exception to the brief:** `.gitignore` is not in its list of allowed files. The line `/jobs/` (SEC-T992-08) was added on the orchestrator's instruction, because those folders hold full transcripts from containers that held the API key.
- **For the decision about the pilot:** the money cap is checked between runs, on a projection. It does not limit a run that has started. A real limit is a spending limit at the provider, on a key used only for this run. In 209 of 340 earlier result files the cost is missing; if the probe has none, the script stops with exit code 1.

Measured use (`scripts/session_meter.py`, list prices):

```text
[meter] Security Engineer: Security review of T992 | turns 12 | context 278,835 tokens | in 2,035,528 (cached 1,763,049) out 55,869 | ~$2.83 | 11 min
[meter] DevOps Engineer: T992 repair benchmark setup | turns 51 | context 186,696 tokens | in 6,558,986 (cached 6,102,182) out 85,545 | ~$2.61 | 141 min
```

## Addendum 5 — merge request B (2026-12-20)

- **T991** is done by Haiku 5.5 in one run. Every step gave the expected result, and the commit (`5dec678e`) equals its reviewed patch. The security review of this patch is part of T995 (PASS).
- **This is a breaking change.** The generated MCP configuration has 13 servers instead of 16. `docs/wiki/mcp-servers.md` has the migration steps, and the next release is a MAJOR one.
- **Always-loaded text now:** 13,879 characters on Claude Code, 28,056 on Opencode (`python3 scripts/context_size.py --json`).

Measured use (`scripts/session_meter.py`, list prices):

```text
[meter] Backend Developer: T991 apply patch | turns 11 | context 40,892 tokens | in 419,389 (cached 385,158) out 2,886 | ~$0.01 | 2 min
```

## Addendum 6 — merge request D (2026-12-20)

**ADR-018.** Question to the user, after merge requests A, B and C were in `develop`: "Do you accept this final wording of ADR-018, so that I can start merge request D?" Answer, verbatim: "Yes". The record is now "Accepted". T993 starts, then its security review (SEC-T995-13), then T994 and T996.

## Addendum 7 — T993, T994 and the root refresh (2026-12-20)

- **T993** is done by Sonnet 5.5 in one run (`8ece6146`). The orchestrator compared every id with its own list from the registers: the 65 open ids and their batches equal v47 § 5, the 47 accepted ids equal the registers, the checklist has the 39 expected numbers.
- **Corrections by the orchestrator** (`38a9eaa5`): SEC-T702-01 to -06 move to "Closed": Brave 2.1.5 (T851, !698, 2026-11-19) and the pinned 2.2.0 carry the fixed `@modelcontextprotocol/sdk` 1.32.2 and `zod` 4.6.7, and their acceptance ended with "the first Brave release above 2.1.4"; register v22 closed SEC-T702-09 for this reason and carried the six on by mistake. `python3 scripts/audit-mcp-pins.py audit --audit-level low`: 6 pins, no known vulnerabilities. T991 edited `implementation/PREREQUISITES.md` and the Opencode docs without the fixes that these edits should have triggered, so SEC-T978-01, SEC-T978-03 and batch AB are now "Due now". Checklist item 51 (K-43) ended with the removal of the `filesystem` server. Item 7 names the `--help` text of the document gate as the current rules.
- **Security review of T993** (Opus 5.5, `docs/artifacts/security-review-t993-tracked-debt-v1.md`): CONDITIONAL_PASS, one medium and six low findings. The run stopped once at the usage limit and was resumed with its saved work.
  - **SEC-T993-01 (MEDIUM):** ADR-018 lists only the accepted risks of the debt file as security-relevant, so an open security item or a release condition could be removed in a "Small" merge request. Fixed by the reviewer's rules at the top of `docs/tracked-debt.md`; they add to ADR-018 and do not change it.
  - **SEC-T993-02 to -07 (LOW):** fuller rows for the accepted risks, item 43 and TL-T821-01, the release-condition labels, six understated open items, the trigger check in `CONTRIBUTING.md`, and user actions that no register closed (A-10, A-12, A-13, A-14, A-16, UA-T699-1 to -3, the optional read-deny rules). The observations O-1, O-2 and O-4 are applied too.
  - **The orchestrator's comparison:** 31 of the 34 lines of the reviewer's texts are in the files word for word. The other three carry disclosed additions: the date of the user's "C" (2026-10-31, registers v4 and v5), that T978 did not read the handler of `update_protected_branch`, and the Node 24 note of O-3 in item 56. Nothing is left open from this review; the reviewer stated that no further review is needed when the texts are taken over.
- **T994** is done by Haiku 5.5 in one run (`1355b880`). Every step gave the expected result; the commit equals its reviewed patch (`git patch-id --stable` `879361999c133737977839d900db23b852e4ce3b`). Steps 2 and 3 went out in one batch instead of one after the other; the output order and `sync.mjs --check` show that the files were generated from the patched sources.
- **T996, root refresh.** Question: "Do you approve the root refresh of these 98 files in merge request D?" Answer, verbatim: "Yes". A trial in a scratch worktree came first: exactly the 98 declared paths, 928 tests that depend on the installed copy OK. The refresh (`a403299d`) changed the same 98 paths; the drift list is empty, and `test_root_install_parity` passes.

Measured use (`scripts/session_meter.py`, list prices):

```text
[meter] Security Engineer: Security review of T993 | turns 17 | context 237,246 tokens | in 3,001,548 (cached 2,179,602) out 58,134 | ~$5.71 | 170 min
[meter] Tech Lead: T993 living debt file | turns 57 | context 211,812 tokens | in 6,921,966 (cached 6,710,042) out 57,516 | ~$1.78 | 6 min
[meter] Backend Developer: T994 apply review classes patch | turns 10 | context 39,748 tokens | in 375,477 (cached 335,711) out 2,824 | ~$0.01 | 1 min
```

## Outcome (2026-12-20)

Merge requests: !768 (plan documents), A !770, C !769, B !771, D !772. All tasks T982 to T997 are done.

| Result to reach | Reached |
|---|---|
| About 3,300 tokens of always-loaded instructions instead of 11,900, kept by a test | 13,879 characters on Claude Code (about 3,500 tokens, 71 % less) and 28,056 on Opencode; `tests/functional/test_context_size.py` fails above the cap. Effective in this repository with the root refresh of D |
| Use and cost measured, not estimated | `scripts/session_meter.py`; the token budgets are gone from the shipped text (T988) |
| A small change needs no security review and no register task | ADR-018, accepted by the user; the three review classes in `validation-gates` and `orchestrator` (T994); one living debt file instead of register versions (T993) |
| The benchmark runs on what emage.code installs | T992 repaired the setup at no API cost; the paid pilot waits for the user (run, cap, host) |

- **Breaking:** T991 removed the MCP servers `filesystem`, `git` and `sequential-thinking`. The next release is a MAJOR one (`docs/tracked-debt.md`, checklist item 56).
- **Security reviews:** T995 (all patches; A PASS, B PASS, D CONDITIONAL_PASS, its conditions met), T992 (FAIL, then PASS) and T993 (Addendum 7). Nothing above LOW is open.
- **Due now from this plan:** SEC-T978-01, SEC-T978-03 and batch AB (`docs/tracked-debt.md`).
- **Not measured:** the use of the top-level session for this plan alone; the meter reports one line for the whole session, which began long before this plan.
- **Measured use of all agent runs of this plan: about $20.88** at list prices:

```text
[meter] Backend Developer: T997 apply installer test patch | turns 7 | context 36,970 tokens | in 247,209 (cached 210,227) out 1,578 | ~$0.01 | 3 min
[meter] Backend Developer: T982 apply context size patch | turns 8 | context 37,342 tokens | in 286,055 (cached 255,380) out 1,144 | ~$0.01 | 0 min
[meter] Backend Developer: T983 to T986 apply patches | turns 35 | context 50,868 tokens | in 1,517,726 (cached 1,466,790) out 6,229 | ~$0.02 | 2 min
[meter] Backend Developer: T987 to T990 apply patches | turns 37 | context 53,498 tokens | in 1,674,071 (cached 1,627,182) out 7,988 | ~$0.03 | 2 min
[meter] Backend Developer: T991 apply patch | turns 11 | context 40,892 tokens | in 419,389 (cached 385,158) out 2,886 | ~$0.01 | 2 min
[meter] Security Engineer: Security review of T992 | turns 12 | context 278,835 tokens | in 2,035,528 (cached 1,763,049) out 55,869 | ~$2.83 | 11 min
[meter] DevOps Engineer: T992 repair benchmark setup | turns 51 | context 186,696 tokens | in 6,558,986 (cached 6,102,182) out 85,545 | ~$2.61 | 141 min
[meter] Security Engineer: Security review of T993 | turns 17 | context 237,246 tokens | in 3,001,548 (cached 2,179,602) out 58,134 | ~$5.71 | 170 min
[meter] Tech Lead: T993 living debt file | turns 57 | context 211,812 tokens | in 6,921,966 (cached 6,710,042) out 57,516 | ~$1.78 | 6 min
[meter] Backend Developer: T994 apply review classes patch | turns 10 | context 39,748 tokens | in 375,477 (cached 335,711) out 2,824 | ~$0.01 | 1 min
[meter] Security Engineer: T995 security review of patches | turns 20 | context 239,842 tokens | in 3,768,367 (cached 2,609,942) out 77,621 | ~$7.86 | 138 min
```
