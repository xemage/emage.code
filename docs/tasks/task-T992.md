# T992 — Repair the benchmark setup at no API cost

**ID:** T992
**Owner:** devops-engineer
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-20
**Completed:** 2026-12-20
**Based on:**
- `docs/plans/plan-237-lean-harness.md` (merge request C)
- `docs/artifacts/harness-review-freehand-v1.md` § 5 (R1) and § 6 (points 4 and 5)
- `docs/decisions/ADR-004-tb-inconclusive-guardrail-demotion.md`
- The user's answer of 2026-12-20, verbatim: "Fix now, pilot later (Recommended)"

**Model:** Sonnet 5.5. **Worktree:** `/home/emage/Code/emage/worktrees/agent-devops-engineer-T992`, branch `agent/devops-engineer/T992`.

## 1. What and why

`scripts/tb-delta.sh` compares Claude Code without emage.code (arm A) and with it (arm B). The comparison is not valid today:

1. Arm B uploads only `.claude/` and `.mcp.json`. `AGENTS.md` and `CLAUDE.md`, the largest part of the instructions, are missing.
2. It uploads the working tree as it is on disk, including the user's uncommitted `.claude/settings.json`.
3. Nothing records whether the MCP servers start. The harness package says that a project `.mcp.json` needs explicit approval, so most likely none did.
4. The default models are outdated, and the result reports cost as a side note, although cost is the only thing that 25 tasks can resolve.

This task repairs the scripts and tests them with synthetic data. **It starts no benchmark run.**

## 2. Read first

- `scripts/tb_delta_agent.py` (97 lines), `scripts/tb-delta.sh` (575 lines), `docs/benchmarks/tb-delta-runner.md`
- Field names of Harbor 0.21.0, already checked in its source:
  - `agent_result` of a trial's `result.json`: `n_input_tokens` (includes cache), `n_cache_tokens`, `n_output_tokens`, `cost_usd`. Each can be `null`.
  - `<trial>/agent/claude-code.txt` holds Claude Code's `stream-json` output, one JSON object per line. The line with `"type": "system", "subtype": "init"` has `mcp_servers` (a list of `name` and `status`). The line with `"type": "result"` has `num_turns` and `total_cost_usd`.

## 3. Steps

**Step 1. Move the result code out of the shell script.** Create `scripts/tb_delta_scorecard.py` from the Python block of "Step 5" in `scripts/tb-delta.sh` (the block after `SCORECARD_PATH=`). Split it into these functions, each at most 50 lines and 4 parameters:

| Function | Does |
|---|---|
| `read_trial(trial_dir: Path) -> dict` | reads `result.json` and `agent/claude-code.txt` of one trial: task name, reward, seconds, the four `agent_result` fields, `turns`, `mcp_servers`, `exception` |
| `summarize_arm(job_dir: Path, name: str) -> dict` | all trials of one arm: the keys that exist today, plus `n_input_tokens`, `n_cache_tokens`, `n_output_tokens`, `turns` (sums) and `mcp_servers` (name to set of statuses) |
| `compare(arm_a: dict, arm_b: dict) -> dict` | `cost_ratio_b_to_a`, `input_tokens_ratio_b_to_a`, `turns_ratio_b_to_a`, `mean_reward_b_minus_a`; a value is `null` when a number is missing or the divisor is 0 |
| `main(argv) -> int` | takes named options instead of the 11 positional arguments and writes the JSON file |

The schema name becomes `tb-delta-scorecard-v2`. Cost, tokens and turns come first under `"primary"`, the reward difference under `"guard"`. A trial without `claude-code.txt` gives `null` for `turns` and an empty `mcp_servers`, not an error.

**Step 2. Upload what emage.code installs.** In `scripts/tb_delta_agent.py`:
- The source folder comes from the environment variable `TB_DELTA_PROJECTION_ROOT`. If it is unset, or is not an absolute path to an existing folder, raise `ValueError` with the name of the variable.
- Upload `.claude/` to `/app/.claude`, and `.mcp.json`, `AGENTS.md` and `CLAUDE.md` to `/app/`. A missing file raises `FileNotFoundError`.
- Correct the module docstring: it must say what is uploaded and where it comes from.

**Step 3. Take the files from a commit.** In `scripts/tb-delta.sh`:
- New option `--projection-ref REF` (default `HEAD`). Before the runs: `git archive REF .claude .mcp.json AGENTS.md CLAUDE.md`, extracted into `$RUN_OUT_DIR/projection`; then delete `projection/.claude/settings.json`, which belongs to the user and not to the installer. Export `TB_DELTA_PROJECTION_ROOT`. Write the full commit hash into the scorecard as `projection_commit`.
- New option `--reuse-arm-a JOBDIR`: skip the probe and the run of arm A and use that finished job folder. With it, three variants need two calls: A with v13.0.0, then develop against the same A.
- Defaults: `ECONOMY_MODEL` is `claude-haiku-5-5`, `FRONTIER_MODEL` is `claude-opus-5-5`.
- New option `--max-budget-usd N` (default 60). After the probe: probe cost × planned trials. After arm A: real cost of A × 2. If either is over the limit, stop with exit code 2, as the time limit does. If the probe reports no cost, stop with exit code 1 and say so.

**Step 4. Write the prediction down before any run.** Create `docs/benchmarks/tb-delta-prereg-v1.md` with this content, in your own short sentences:
- Variants: A = Claude Code alone; B = emage.code v13.0.0; C = develop after plan-237.
- Tasks: the first 10 of `docs/benchmarks/tb-subset.json`, in file order, one round each, 30 trials. Model: Opus 5.5.
- Primary: cost per task, then input tokens and turns. Guard: mean reward.
- Prediction: B costs more than A; C costs less than B; the score difference stays inside the noise.
- How it is read: 10 tasks cannot show a score difference. A lower score of C is a reason to look at the single tasks, not a result. The subset is not changed afterwards (ADR-004, point 4).
- Not decided here: the run itself, its cap and the host. The user decides.

**Step 5. Tests.** They must run without Harbor, without a container and without network.
- `tests/functional/test_tb_delta_scorecard.py`: synthetic job folders in a temporary directory. Cases: normal arm; `cost_usd` null; trial without log; trial with exception; ratio with divisor 0; MCP statuses `connected` and `failed`.
- `tests/functional/test_tb_delta_agent.py`: put stub modules for `harbor.agents.installed.claude_code` and `harbor.environments.base` into `sys.modules`, then check the four uploads, the missing file and the missing variable.
- In the first file also check with `bash -n scripts/tb-delta.sh` that the script parses, and that `--help` names the three new options.

**Step 6. Documentation.** Update `docs/benchmarks/tb-delta-runner.md`: what arm B uploads, the new options, the v2 schema, the model defaults. Correct statements that are no longer true; do not rewrite the history sections.

**Step 7. Check and commit.**

```bash
CI=true timeout 900 python3 -m unittest tests.functional.test_tb_delta_scorecard tests.functional.test_tb_delta_agent tests.functional.test_link_integrity tests.functional.test_function_size
git diff --exit-code 3fa4b941 -- docs/benchmarks/tb-subset.json && echo "subset unchanged"
```

Expected: `OK` (skips are fine) and `subset unchanged`. Then one commit: `fix(bench): compare what emage.code installs, report cost first (T992)`, ending with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## 4. Rules

- No `docker`, no `harbor run` without `--print-config`, no call of an API that costs money.
- Change only: the two scripts, the new script, the two new tests, `tb-delta-runner.md`, the new prediction file.
- Do not change `docs/benchmarks/tb-subset.json` or any finished report.
- Never open `tests/golden/held-out/`. Never read `.env*`, credential or token files, or the user's settings files.
- No push, no merge, no edit of the plan, this brief or the task lists. Do not estimate your token use.

## 5. Acceptance criteria

- The commands of step 7 give the expected result.
- `scripts/tb-delta.sh` contains no Python block that builds the scorecard any more.
- No file outside the list in section 4 changed.

## 6. Blocker protocol

Stop and report (type, severity, step, full output) if a Harbor field has another name than in section 2, if a step needs a container, or if you would have to change another file.

## 7. Report

The commit, the result of step 7, and decisions you made inside the brief, one line each.
