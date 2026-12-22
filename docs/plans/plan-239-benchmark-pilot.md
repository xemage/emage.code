# plan-239 — First paid benchmark pilot

**Created:** 2026-12-21
**Based on:**
- `docs/benchmarks/tb-delta-prereg-v1.md` (the prediction, written before any run; not changed by this plan);
- `docs/benchmarks/tb-delta-runner.md` (§ T992 repair, § Budget guard);
- `docs/benchmarks/environment.md` and `docs/benchmarks/tb-delta-v6.12.0.md` § 6.0 (why Harbor runs on the Docker host itself);
- `docs/plans/plan-237-lean-harness.md` (merge request C, T992; Outcome);
- `docs/checkpoints/checkpoint-046-plan-237-lean-harness.md`.

**Scopes:** `T1002`, `T1003`; the security review is `T1000` of plan-238 (one review for merge request E).

## User request (2026-12-21, verbatim)

> Plan for benchmark pilot go

Dialog answers of 2026-12-21, verbatim:
- Where should the pilot run? "New disposable VM (Recommended)"
- Who runs the commands on that host? "You, from a runbook (Recommended)"
- What should run, and with which cost cap? "Smoke first, then Opus, $60 (Recommended)". The option said: 4 trials on Haiku 5.5 (A and C, 2 tasks) to check that the MCP servers start, then the pre-registered 30-trial Opus 5.5 run with `--max-budget-usd 60`, on a key used only for the pilot with a $75 spending limit at the provider.

Earlier decision (2026-12-20, plan-237): "Fix now, pilot later (Recommended)".

## Goal

One paid measurement, exactly as pre-registered: what Claude Code costs per task alone (A), with emage.code v13.0.0 (B) and with `develop` after plan-237 (C), on the first 10 tasks of `docs/benchmarks/tb-subset.json`, one round, Opus 5.5. Primary: cost per task, then input tokens and turns; guard: mean reward. "Done" means: the runs finished or stopped by a rule of the runbook, the scorecards are in `docs/benchmarks/scorecards/`, the report `docs/benchmarks/tb-delta-pilot-v1.md` reads them against the prediction, the VM is deleted and the pilot key is revoked.

## Fixed choices

| Point | Choice | Why |
|---|---|---|
| Variant C | `--projection-ref 0d9209e6` (the merge of plan-237's last merge request) | "develop" moves; the prediction names "develop after plan-237" |
| Variant B | `--projection-ref v13.0.0` | the prediction |
| Host | a new VM with Docker, used only for the pilot and deleted afterwards; Harbor runs on it | a remote `DOCKER_HOST` strands every output on the daemon's host (`tb-delta-v6.12.0.md` § 6.0); this machine's Docker points at a production host |
| Repository on the VM | a `git bundle` copied from the dev machine | no Git credentials on the VM |
| Key | a key used only for the pilot, with a $75 spending limit at the provider; the user creates, sets and revokes it | the script's cap is a projection and does not stop a run that has started |
| Who runs | the user, from the runbook | the user's answer |

## Steps

| Step | Who | What |
|---|---|---|
| T1002 | devops-engineer (Sonnet 5.5) | Write `docs/benchmarks/tb-delta-pilot-runbook-v1.md`; no run, no container, no paid call |
| T1000 | security-engineer (Opus 5.5) | Review the runbook with the rest of merge request E (plan-238) |
| U1 | the user | Create the VM and the key; install; bring the bundle (runbook §§ 1 to 4) |
| U2 | the user | Smoke check on Haiku 5.5, 2 tasks, A and C (runbook § 6); read its result with the runbook's rules |
| U3 | the user | Only if U2 passes: Opus call 1, A against B (runbook § 8) |
| U4 | the user | Opus call 2, C against the same A (runbook § 9) |
| U5 | the user | Copy the files back, delete the VM, revoke the key (runbook §§ 10, 11) |
| T1003 | orchestrator | The report against the prediction; closeout of plan-239 |

```mermaid
graph TD
  T1002 --> T1000
  T1000 --> U1
  U1 --> U2
  U2 -->|pass| U3
  U3 --> U4
  U4 --> U5
  U5 --> T1003
  U2 -->|fail| T1003
```

## Review class (ADR-018)

Security-relevant: the runbook handles an API key and runs untrusted task images and an agent with permissive settings on a host. T1000 reviews it before the user runs anything.

## Risks

| Risk | Mitigation |
|---|---|
| The MCP servers of B or C do not start in the headless run | The smoke check reads `mcp_servers` first; the prediction says such a run is reported as "instructions without servers" |
| The money guard is per call and a projection | The runbook gives a cap per call derived from the script's own arithmetic, and the provider limit is the hard stop |
| The wall-clock guard (default 1800 s per call) stops a serial Opus run | The runbook sets `--max-budget-seconds` from the probe and the earlier runs' durations |
| The key leaks from the VM | A key used only here, spending-limited, set without shell history, revoked at the end; the VM holds no other credential and is deleted |
| Rate limits or image pulls fail mid-run | Stop rules in the runbook; no rerun to change a result (ADR-004, point 4; the prediction) |

## Limits

- Cost limit set by the user, with its unit: $60 (US dollars, list prices as Harbor reports them) for the paid Opus runs; a hard spending limit of $75 at the provider on a key used only for the pilot, which also covers the smoke check. When a limit is reached: stop, write a checkpoint and ask the user.

## Addendum 1 — the smoke rule, a pause, and `supabase` out first (2026-12-21)

T1002 found that on the clean VM most MCP servers of the uploaded `.mcp.json` cannot start: they need a token, a URL variable or the `implementation/` folder, which the VM and the containers do not have, on purpose. The orchestrator confirmed the list at `v13.0.0` and `0d9209e6`. The runbook's first smoke rule ("none of arm B's servers failed") would therefore stop every run.

Question to the user: "How should the smoke check treat MCP server failures?" (options: "Record, don't stop (Recommended)", "Require the credential-free ones", "Pause the pilot"). Answer, verbatim: "A but first remove supabase".

Question to the user: "After the cheap Haiku smoke check, should you send me its result before the Opus run, so that I set the Opus cost caps from the smoke's measured token counts instead of the price-list estimate in the runbook?" Answer, verbatim: "Yes, pause after smoke (Recommended)".

What follows:
- **T1004** removes the MCP server `supabase` from emage.code (sources, generated files, docs, tests; the root copy with the user's approval of the root refresh), in merge request E. It is a breaking change; the next release is MAJOR anyway (checklist item 56).
- **Variant C** becomes `develop` at the merge of merge request E (plan-237, plan-238 and the removal), not `0d9209e6`. The prediction is versioned for it before any run: `docs/benchmarks/tb-delta-prereg-v2.md`; v1 is unchanged.
- **The runbook** records the MCP statuses as a result instead of stopping on them; it still stops on infrastructure errors, on missing rewards or costs, or when no MCP status was logged at all. After the smoke check the user sends its files and waits for the Opus caps from the orchestrator.

| Task | Owner | Model | What |
|---|---|---|---|
| T1004 | devops-engineer | Sonnet 5.5 | Remove `supabase`; declare the root drift; no root refresh |

## Addendum 2 — the root refresh, the security review and the CI fix (2026-12-21)

- **Root refresh (O-1 of the T1000 review).** Addendum 1's table says "declare the root drift; no root refresh" for T1004. The user was then asked: "Do you approve refreshing these 35 root files in merge request E?" Answer, verbatim: "Yes, refresh in E (Recommended)". A trial in a throwaway worktree and the refresh itself changed exactly the 35 declared paths; no root file names `supabase` any more, and the drift list is empty.
- **T1000** (Opus 5.5, `docs/artifacts/security-review-t1000-merge-request-e-v1.md`): CONDITIONAL_PASS, 0 critical, 0 high, 2 medium (SEC-T1000-01: the pilot VM must not reach the user's own network, and no identity may be attached to a cloud VM; SEC-T1000-02: the $75 limit is monthly, and a new key after the smoke), 8 low. All ten texts are applied in E before the merge, because runbook step 3 checks that `develop` equals `MERGE_SHA`, so a later runbook fix would stop step 3. The orchestrator compared each applied text with the review.
- **CI.** The first pipeline of E failed in one test: on the runner the user is `root`, and T999's stricter user-name pattern matched the evidence artifact's Redaction line, which names the fixed prefix `/root/`. This is the risk that plan-238 named ("The stricter user-name pattern hits a legitimate line"). Fixed in the test (`92aa91d1`): a user whose home is a fixed prefix is checked by that prefix; reproduced and verified as `root` and as the local user.
- **Before step 1, the user is told** (T1000 Recommendation 3): the VM must not reach the home network (the condition of TD-T697-07); $60 is a planned cap and the $75 at the provider is the only hard stop; the $75 is per month.
- **T1000 re-check** (`docs/artifacts/security-review-t1000-merge-request-e-v2.md`): PASS; all ten v1 findings resolved. Its two new low findings were fixed in E with the review's texts, word for word: SEC-T1000-11 (the artifact scan also counts a dot folder below a fixed prefix, such as `/root/.local`) and SEC-T1000-12 (the T1003 secret scan prints file names only). **After the merge, nothing else is merged into `develop` until the user has built the bundle in runbook step 3** (v2 Recommendation 3): step 3 holds only while `develop` equals `MERGE_SHA`; otherwise it stops, which fails closed, or the `pilot-c` form of v1 Recommendation 2 is used.

## Addendum 3 — the smoke, and the full comparison on Haiku 5.5 first (2026-12-22)

- **Host.** The VM is ready (runbook steps 1, 2, 3, 5). At the user's request the orchestrator set it up over SSH with a key made only for this VM; the user removes that access before an API key is entered. Separation check from the VM: 0 of 156 address and port pairs reachable, router DNS silent over UDP; from inside a container: 0 of 17.
- **Smoke:** PASS (`tb-delta-scorecard-20261222T064710Z.json`), no exception, $0.79 with the probe. The user deleted the key before the orchestrator read the files.
- **Why not Opus now.** The runbook's method gives `CAP_USD_8` = 29 (the measured ratio C to A is 0.66, so 1.5 stays), which allows a probe of $1.45. The smoke's tokens for the probe task cost $2.60 to $3.43 at Opus list prices, so the call would probably stop after the probe.
- **The user's choice.** Offered: "1. Haiku first (recommended)", "2. Opus as planned", "3. Opus with a bigger budget". Answer, verbatim: "1".
- **What runs:** `docs/benchmarks/tb-delta-prereg-v3.md`, runbook steps 8 and 9 with `--model-tier economy`.

| Value | Set to | Why |
|---|---|---|
| Planned limit for both calls | $20 | the upper end of the estimate the user was shown |
| `CAP_USD_8` | 9.75 | P <= cap/20, A <= cap/2, B and C <= 1.5 x A: 2.05 x cap = $19.99 |
| `CAP_SECONDS_8` | 36000 | the runbook's value; the smoke's probe took 795 s, projected 15,900 s |
| `CAP_USD_9_MAX` | 20 | step 9.2 computes the cap with the limit 20 instead of 60 |
| `CAP_SECONDS_9` | 36000 | recorded only; the script does not check it |
| Provider limit | $25 a month for this run (was $75) | the only hard stop |

- **Opus** is decided after this run, from its tokens per task. v2 stays valid for it.

## Addendum 4 — the Haiku result, and Opus after it (2026-12-22)

- **Haiku run:** done, $1.60, report `docs/benchmarks/tb-delta-pilot-v1.md`. The commands of the runbook ran from one script on the VM, which the orchestrator built from the runbook's blocks and tested there with a fake key and a fake benchmark. It is not in the repository and had no Security Engineer review; the user was told.
- **The user's choice.** Offered: "1. Run Opus (recommended)", "2. Stop here". Answer, verbatim: "1".
- **What runs:** `docs/benchmarks/tb-delta-prereg-v4.md`; runbook steps 8 and 9 with the ten tasks named by `--task`. Estimate from the Haiku tokens at Opus list prices: $21 to $23 for the 30 trials.

| Value | Set to | Why |
|---|---|---|
| Limit for both calls | $60 | the user's limit of 2026-12-21, unchanged |
| `CAP_USD_8` | 29 | the runbook's method: P + A + 1.5A = $37.70, and C <= 1.5A brings it to $59.45. Both measured cost ratios on Haiku (B to A 0.76, C to A 0.73) are below 1.5 |
| `CAP_SECONDS_8`, `CAP_SECONDS_9` | 36000 | the runbook's value |
| `CAP_USD_9_MAX` | 40 | above what the guard can compare (2 x A <= 29); step 9.2 lowers it from the real cost |
| Provider limit | $60 a month (the plan allows $75) | the only hard stop; it also covers the $2.39 of the smoke and the Haiku run |

## Addendum 5 — call 1 on Opus, the refusals, and the go for call 2 (2026-12-22, written before C runs)

- **Call 1** (`tb-delta-scorecard-20261222T154907Z.json`): exit code 0, 20 trials with a reward and a cost; probe $0.07, A $5.44, B $9.23. The check of runbook step 7 then said FAIL: one trial of A (`crack-7z-hash`) ended with `UnknownApiError`, which the check counts as an infrastructure exception.
- **What it was.** The trial's log has `stop_reason: refusal`: Opus 5.5's safeguards declined the task, Claude Code fell back to Opus 5, and that model declined too. The same safeguards declined `crack-7z-hash`, `dna-assembly` and `protein-assembly` in A and in B; there Claude Code went on with Opus 5, in B on `crack-7z-hash` with Opus 4.8. So 7 of the 10 tasks were answered by Opus 5.5 in both variants.
- **Decision (orchestrator, runbook step 12): call 2 may run.** Prediction v4, written before call 1, says a refused trial counts with the reward it gets and is named, and so does a trial answered by another model. Nothing is repeated: C has not run yet, and A and B stay as they are. The prompts and the tasks are not changed to avoid a refusal.
- **Reading rule added before C runs:** beside the ten-task result, the report gives the same numbers for the tasks that Opus 5.5 answered alone in all three variants. The ten-task result stays the one the prediction is read on.
- **Budget:** spent on Opus $14.74; step 9.2 allows call 2.

## Outcome (2026-12-22)

Merge request: !774. T1002, T1000, T1004 and T1003 are done; the user's steps U1 to U5 are done.

| Goal | Reached |
|---|---|
| One paid measurement as pre-registered, on Opus 5.5 | Yes: `docs/benchmarks/tb-delta-pilot-v2.md`, read against prediction v4. v4 differs from v2 in the order of the tasks and one added prediction |
| The scorecards are in the repository | Five calls, five scorecards: the smoke, two on Haiku 5.5, two on Opus 5.5 |
| The VM is deleted and the key revoked | The user, verbatim: "1: archived", "2: deleted". The Console shows 0 API keys. The orchestrator's SSH key for the VM is deleted; the VM no longer answers |

- **Result:** on Opus 5.5, v13.0.0 cost 70% more than Claude Code alone and `develop` 28% more; `develop` cost 25% less than v13.0.0. No measurable score difference.
- **Cost:** $24.06 by the scorecards and the probe files, $24.53 in the Console; the reason for the difference is not known. Limits: $60 planned, never reached.
- **Different from the plan:** a full run on Haiku 5.5 came first (Addendum 3). The orchestrator set up the VM and collected the files over SSH at the user's request, with that access switched off during the runs. The user was asked to delete the key before switching it on again and confirmed this for the smoke and the last run; for the two runs between them no confirmation was given before the files were read. The paid calls ran from scripts on the VM that are not in the repository (Addendum 4).
- **Check (ADR-018).** Class: Small. Check by the Tech Lead subagent, read-only, on `c7eec2d9` (CONDITIONAL_PASS) and on the delta to `6a0cb409` (PASS). It read the markdown, ledger and config diffs in full and checked the five scorecard JSON files by structure, script and pattern search, not line by line. It recomputed every figure the scorecards give and found no numeric mismatch; one figure, report v1's $3.50, could not be reproduced (the section "Sources outside the repository"). It compared commit times with the run ids, validated the ledger, and found no key-like strings. Tests not run by the checker; the pipeline runs them. The two conditions (the figures without `crack-7z-hash` in the summary, the source of $24.06) are applied. The scorecards are data, for which ADR-018 has no row; they change no behaviour.
- **Learned for the next run:** the runbook's check counts a model refusal as an infrastructure error, and the budget probe takes the first task, which should not be the dearest one.

## Approval

- [ ] User approved on YYYY-MM-DD
- [ ] Plan locked; a later revision is a new plan with the next free number
