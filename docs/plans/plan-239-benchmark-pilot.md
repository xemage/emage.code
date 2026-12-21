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

## Approval

- [ ] User approved on YYYY-MM-DD
- [ ] Plan locked; a later revision is a new plan with the next free number
