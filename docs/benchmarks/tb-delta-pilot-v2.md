# Benchmark pilot, report v2: the comparison on Opus 5.5

**Ref:** T1003 (plan-239). **Date:** 2026-12-22.
**Based on:** `docs/benchmarks/tb-delta-prereg-v4.md` (prediction, commit `278b7177`, pushed before the run);
`docs/plans/plan-239-benchmark-pilot.md` Addenda 4 and 5; scorecards
`tb-delta-scorecard-20261222T154907Z.json` (A against B) and `tb-delta-scorecard-20261222T170428Z.json`
(C against the same A). Report v1 (`docs/benchmarks/tb-delta-pilot-v1.md`, Haiku 5.5) stays unchanged.

## Result in short

- All four predictions held.
- emage.code costs more than Claude Code alone: v13.0.0 (B) 70% more, `develop` (C) 28% more. Each of
  them cost more on 9 of 10 tasks. Without `crack-7z-hash`, where A and C ended after a refusal and B
  went on with Opus 4.8, it is 39% and 26% more.
- `develop` cost 25% less than v13.0.0, and less on 8 of 10 tasks. About two thirds of that difference
  is one task; on the seven tasks that Opus 5.5 answered alone it is 17%.
- Solved: 6, 8 and 7 of 10. That is no measurable difference.
- No trial used an emage.code skill or one of its agents (one trial of A and one of B called Claude
  Code's built-in `general-purpose` agent). The run measured the always-loaded
  instructions and the MCP servers, not the multi-agent workflow.

## What ran

| | |
|---|---|
| A | Claude Code alone |
| B | emage.code v13.0.0, `bcea392795ffd51bd327eb5727f1801f4b766c2c` |
| C | `develop`, `68416c8608c5c784f3fe9714ac4b61f697844579` |
| Model, rounds | `claude-opus-5-5`, one round, 2 trials at a time |
| Trials | 30 and one probe; all have a reward and a cost |
| Cost | $21.68 with the probe ($0.07): A $5.44, B $9.23, C $6.94. Whole pilot with the smoke and Haiku: $24.06 by the scorecards and the probe files, $24.53 in the provider's Console |

## Refusals and other models

Opus 5.5's safeguards declined three tasks in all three variants: `crack-7z-hash`, `dna-assembly` and
`protein-assembly`. Claude Code then went on with an older model:

| Task | A | B | C |
|---|---|---|---|
| `crack-7z-hash` | Opus 5 declined too; ended after $0.02, not solved | Opus 5, then Opus 4.8; $1.68, solved | Opus 5 declined too; ended after $0.09, not solved |
| `dna-assembly` | Opus 5 | Opus 5 | Opus 5 |
| `protein-assembly` | Opus 5 | Opus 5 | Opus 5 |

The two ended trials appear in the scorecards as `UnknownApiError`; their logs say `stop_reason: refusal`.
They count with reward 0, as prediction v4 says. There was no other exception.

## MCP servers (read first)

The scorecard records every status seen in an arm. "Not connected" means that no trial saw the server
connected.

| | B (16 servers) | C (12 servers) |
|---|---|---|
| connected in every trial | `context7` | `context7` |
| connected in some trials, pending in others | `memory`, `sequential-thinking`, `supabase`, `toolradar` | `brave`, `memory`, `toolradar` |
| not connected | the other 11 | the other 8 |

No MCP tool was called in B or C.

## Totals, all ten tasks

| | A | B | C |
|---|---|---|---|
| Cost | $5.439 | $9.230 | $6.941 |
| Mean cost per task | $0.544 | $0.923 | $0.694 |
| Median cost per task | $0.091 | $0.452 | $0.187 |
| Without `make-mips-interpreter` | $4.285 | $7.980 | $5.648 |
| Input tokens (with cache) | 4,170,998 | 8,260,676 | 6,964,078 |
| Input tokens not read from the cache | 304,300 | 606,577 | 477,635 |
| Output tokens | 81,244 | 89,407 | 103,160 |
| Turns (scorecard) | 121 | 113 | 110 |
| Solved | 6 | 8 | 7 |

The turns are too low for some trials: B's `crack-7z-hash` is recorded with 1 turn, its log shows 26.

## The seven tasks Opus 5.5 answered alone

This reading was fixed after call 1 and before C ran (Addendum 5).

| | A | B | C |
|---|---|---|---|
| Cost | $2.010 | $3.086 | $2.551 |
| Compared with A | | +54% | +27% |
| Median cost per task | $0.084 | $0.252 | $0.171 |
| Costs more than A on | | 7 of 7 | 6 of 7 |
| Solved | 5 | 5 | 6 |

## Cost per task

| Task | A | B | C | B / A | C / A | Solved |
|---|---|---|---|---|---|---|
| `git-leak-recovery` | $0.084 | $0.226 | $0.144 | 2.69 | 1.71 | A, B, C |
| `kv-store-grpc` | $0.078 | $0.248 | $0.162 | 3.17 | 2.08 | A, B, C |
| `pypi-server` | $0.072 | $0.252 | $0.171 | 3.48 | 2.36 | A, B, C |
| `install-windows-3-11` | $0.471 | $0.621 | $0.441 | 1.32 | 0.94 | A, B, C |
| `configure-git-webserver` | $0.098 | $0.283 | $0.203 | 2.88 | 2.07 | none |
| `fix-code-vulnerability` | $0.052 | $0.207 | $0.138 | 3.97 | 2.65 | A, B, C |
| `make-mips-interpreter` | $1.154 | $1.249 | $1.293 | 1.08 | 1.12 | C |
| `crack-7z-hash` (refusal) | $0.022 | $1.677 | $0.094 | 76.61 | 4.32 | B |
| `dna-assembly` (Opus 5) | $2.321 | $1.768 | $2.581 | 0.76 | 1.11 | B, C |
| `protein-assembly` (Opus 5) | $1.086 | $2.700 | $1.713 | 2.49 | 1.58 | A, B |

## Against the prediction

| Prediction | Result |
|---|---|
| 1. B costs more than A | **Held**: $0.923 against $0.544 mean cost per task |
| 2. C costs less than B | **Held**: $0.694 against $0.923 |
| 3. The score difference stays inside the noise | **Held**: 6, 8 and 7 of 10 |
| 4. B and C each cost more than A on at least 7 of 10 tasks | **Held**: 9 of 10 each |

## A closer look (not pre-registered)

- **The extra cost of a small task.** On the five small tasks that Opus 5.5 answered alone
  (`git-leak-recovery`, `kv-store-grpc`, `pypi-server`, `configure-git-webserver`,
  `fix-code-vulnerability`) the mean is A $0.077, B $0.243, C $0.164. emage.code adds $0.166 per task in
  v13.0.0 and $0.087 in `develop`: 48% less. C is cheaper than B on all five.
- **Long tasks hide it.** On `make-mips-interpreter` and `install-windows-3-11` the three variants differ by
  12% or less, except B on the second (32%).
- **Haiku's outlier did not repeat.** On Haiku 5.5, A cost about three times as much as B on
  `make-mips-interpreter`, which made A the dearest variant. On Opus 5.5 A is the cheapest there.
- **`crack-7z-hash` flatters A and C.** Their trials ended after the refusal. Without this task the totals
  are A $5.417, B $7.553 and C $6.846; C then costs 9% less than B.

## What this does not show

- One round of ten tasks. The totals rest on three or four dear tasks; the small tasks agree with each
  other, the dear ones do not.
- Whether the extra cost buys anything. These tasks are single, self-contained jobs; no trial used the
  workflow that emage.code is made for.
- Which part of plan-237, plan-238 or the removed MCP servers saves the money. C has all of them.

## Sources outside the repository

These points come from the trial logs on the pilot VM, which is deleted, and cannot be checked again: the
model that answered each trial, the stop reasons, the tool, skill and agent calls, and B's 26 turns on
`crack-7z-hash`. So does report v1's figure of about $3.50 for an Opus probe on `make-mips-interpreter`:
it was calculated from the Haiku probe's own tokens. The tokens of A's Haiku trial on that task, which
are in the scorecard, give $3.84 to $4.00; the conclusion does not change.
