# Benchmark pilot, report v1: the full comparison on Haiku 5.5

**Ref:** T1003 (plan-239). **Date:** 2026-12-22.
**Based on:** `docs/benchmarks/tb-delta-prereg-v3.md` (prediction, commit `39346d81`, pushed before the run);
`docs/benchmarks/tb-delta-pilot-runbook-v1.md`; scorecards `tb-delta-scorecard-20261222T110412Z.json`
(A against B) and `tb-delta-scorecard-20261222T121758Z.json` (C against the same A).

## Result in short

- On total cost, prediction 1 did not hold: v13.0.0 (B) cost less than Claude Code alone (A). One
  task decides this. On the other nine tasks B and C each cost more than A, every time.
- `develop` (C) cost 4% less than v13.0.0 (B). Prediction 2 held, by a margin too small for one round
  to confirm.
- The scores are 8, 7 and 7 of 10. That is no measurable difference; prediction 3 held.
- No trial used an emage.code skill or subagent. The run measured the instructions that are always
  loaded and the MCP servers, not the multi-agent workflow.

## What ran

| | |
|---|---|
| A | Claude Code alone |
| B | emage.code v13.0.0, `bcea392795ffd51bd327eb5727f1801f4b766c2c` |
| C | `develop`, `68416c8608c5c784f3fe9714ac4b61f697844579` |
| Model, rounds | `claude-haiku-5-5`, one round, 2 trials at a time |
| Tasks | the first 10 of `docs/benchmarks/tb-subset.json` |
| Trials | 30 and one probe; all have a reward and a cost |
| Exceptions | one: `AgentTimeoutError` (C, `protein-assembly`, after 1800 s) |
| Cost | $1.60 with the probe ($0.43); caps $9.75 and $19.21 |

## MCP servers (read first)

| Status at the start of the session | B (16 servers) | C (12 servers) |
|---|---|---|
| connected | `context7` | `context7` |
| failed | `cwso`, `hindsight` | `cwso`, `hindsight` |
| needs-auth | `hf-mcp-server` | `hf-mcp-server` |
| pending | the other 12 | the other 8 |

"Pending" is the status when the session began. Whether these servers connected later is not measured.
The agents called `context7` tools 3 times in B and 3 times in C, and the `brave` search once in B and
twice in C. No other MCP tool was called.

## Totals

| | A | B | C |
|---|---|---|---|
| Cost, 10 tasks | $0.469 | $0.357 | $0.344 |
| Mean cost per task | $0.0469 | $0.0357 | $0.0344 |
| Median cost per task | $0.0051 | $0.0121 | $0.0112 |
| Input tokens (with cache) | 8,005,503 | 9,128,997 | 7,976,838 |
| Input tokens not read from the cache | 325,850 | 654,984 | 564,568 |
| Output tokens | 194,937 | 161,003 | 165,334 |
| Turns | 149 | 146 | 138 (one trial not recorded) |
| Solved | 8 | 7 | 7 |

## Cost per task

| Task | A | B | C | B / A | C / A | Solved |
|---|---|---|---|---|---|---|
| `make-mips-interpreter` | $0.3788 | $0.1321 | $0.1718 | 0.35 | 0.45 | A, C |
| `git-leak-recovery` | $0.0034 | $0.0094 | $0.0088 | 2.81 | 2.64 | A, B, C |
| `kv-store-grpc` | $0.0032 | $0.0096 | $0.0083 | 3.00 | 2.61 | A, B, C |
| `pypi-server` | $0.0033 | $0.0114 | $0.0110 | 3.44 | 3.32 | A, B, C |
| `install-windows-3-11` | $0.0239 | $0.0351 | $0.0353 | 1.47 | 1.48 | none |
| `configure-git-webserver` | $0.0045 | $0.0075 | $0.0114 | 1.66 | 2.52 | A, B |
| `crack-7z-hash` | $0.0057 | $0.0129 | $0.0100 | 2.27 | 1.77 | A, B, C |
| `fix-code-vulnerability` | $0.0035 | $0.0089 | $0.0078 | 2.55 | 2.23 | A, B, C |
| `dna-assembly` | $0.0184 | $0.0857 | $0.0483 | 4.64 | 2.62 | B, C |
| `protein-assembly` | $0.0243 | $0.0446 | $0.0310 | 1.83 | 1.27 | A |

## Against the prediction

| Prediction | Result |
|---|---|
| 1. B costs more than A | **Not held** on the pre-registered measure, mean cost per task ($0.0357 against $0.0469) |
| 2. C costs less than B | **Held**, by 4% ($0.0344 against $0.0357); C is cheaper on 7 of 10 tasks |
| 3. The score difference stays inside the noise | **Held**: 8, 7 and 7 of 10 |

## A closer look (not pre-registered)

- `make-mips-interpreter` is 81% of A's cost. Without it the totals are A $0.090, B $0.225, C $0.172:
  B costs 2.5 times and C 1.9 times as much as A, and C costs 24% less than B.
- A's cost on that task was high in every trial we have: $0.282, $0.300, $0.426 and $0.379, against
  $0.132 for B and $0.192 and $0.172 for C. It may be a real effect. One task cannot show why.
- Haiku 5.5 costs five times as much for prompts over 100,000 tokens. That makes long tasks weigh more
  here than on a model without such a step.

## What this does not show

- One round of ten tasks: a single task can turn the totals, and here one does.
- Nothing about Opus 5.5. The prediction for Opus (v2) is still open.
- Nothing about the orchestrated workflow, because no trial used it.

## If Opus follows: the budget

At Opus list prices ($4 in, $20 out, $0.20 cache read; cache writes at up to $5) these tokens would cost
$6.74 to $7.06 for A, $7.53 to $8.19 for B and $7.05 to $7.61 for C, together $21 to $23. Opus may use
more or fewer tokens. The probe on `make-mips-interpreter` alone would cost about $3.50, which the
guard multiplies by 20 to about $70, so the runbook's step 8 would stop there although the whole run
is estimated far below that. Naming the same ten tasks with `--task` in another order moves the probe
to a cheaper task; that needs a new version of the prediction, because v2 says "in file order".
