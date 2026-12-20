# Security review of T992 (local benchmark scripts), v1

**Based on:** `docs/tasks/task-T992.md`, `docs/plans/plan-237-lean-harness.md` (merge request C), commit 68cc08ea58f888f373b7e5064b0592b5773e4e83, compared with develop 3fa4b941. Cost parsing and field names: Harbor source, tag v0.21.0.

## Gate Verdict: Security review of T992

**Gate:** security
**Executor:** security-engineer
**Date:** 2026-12-20
**Target:** T992, merge request C

### Verdict: FAIL

There is no CRITICAL or HIGH finding. The verdict is FAIL by rule: the new money guard accepts cost numbers that a container can write, without checking their range (SEC-T992-01), and log fields are copied unchecked (SEC-T992-02). That breaches Immutable Security Constraint 4 in `security-guidelines.md`, which allows no CONDITIONAL_PASS. The fixes are small and given below. With 01, 02 and 03 fixed, I expect a PASS with the LOW findings tracked as debt.

| Severity | Count | Resolved | Remaining |
|---|---|---|---|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 2 | 0 | 2 |
| LOW | 6 | 0 | 6 |

| # | Severity | Category | Description | Owner, deadline |
|---|---|---|---|---|
| SEC-T992-01 | SECURITY:MEDIUM | security, A04 | A zero or negative cost passes the money guard | @devops-engineer, before merge (blocks) |
| SEC-T992-02 | SECURITY:LOW | security, A03/A09 | Log fields are copied unchecked; a bad log stops the scorecard | @devops-engineer, before merge (blocks) |
| SEC-T992-03 | SECURITY:MEDIUM | security, A04 | The cap is called hard; it is only a projection | @devops-engineer, before merge |
| SEC-T992-04 | SECURITY:LOW | security, A04 | Tests could start a paid run if the validation breaks | debt, or fix now |
| SEC-T992-05 | SECURITY:LOW | security, A08 | An arm B folder is accepted as arm A | debt, or fix now |
| SEC-T992-06 | SECURITY:LOW | security, A01 | Symbolic links in the projection; relative `TMPDIR` | debt, or fix now |
| SEC-T992-07 | SECURITY:LOW | security, A09 | Three small untrue statements | debt, or fix now |
| SEC-T992-08 | SECURITY:LOW | security, A05 | `jobs/` is not ignored by git (existed before) | debt, separate task |

## Answers

**1. Shell safety: fine. The change closes two old holes.** Line numbers are in `scripts/tb-delta.sh`.
- **Closed by this change:** `--n-tasks` went unchecked into `python3 -c` (now line 311), so a value could run Python code. `-k` and `--max-budget-seconds` went unchecked into Bash arithmetic, which can run a command. Lines 191-209 now allow digits only.
- **awk:** values arrive through `-v` as numbers, never as program text (lines 490-502).
- **`--projection-ref`:** it reaches only `git rev-parse --verify` (line 277). `git archive` gets the resolved hash (line 287), so the value cannot become an option there.
- **`--task`:** always prefixed with `*` (lines 345, 520), so it cannot be read as an option. It is not checked against the subset and goes unescaped into `budget-guard.json` (line 554). Both existed before; neither runs a command.
- **`--model`, `--jobs-dir`:** quoted everywhere. A `--jobs-dir` that starts with `-` is read by `mkdir` as an option (line 250; existed before, harmless).
- **`$SUBSET_JSON` inside Python text (line 309):** breaks if the checkout path holds an apostrophe. Existed before; no option controls it.

**2. EXIT trap: fine.** `PROJECTION_TMP` is set to empty in the script (line 265), so the environment cannot preset it. It is filled only after `mktemp -d` succeeded (lines 281-285). `rm -rf --` is quoted and does not follow links inside the folder. Subshells `$(...)` do not run the trap. The exit code is kept, with one exception: if `rm` itself fails under `set -e`, its code can replace the real one (fix in SEC-T992-06).

**3. Money guard: it fails closed on missing values, but not on wrong ones.**
- **Fine:**
  - A failing helper inside `<<< "$(...)"` gives an empty value and exit 1 (lines 534-538, 602-606).
  - A null cost gives exit 1. Three scorecards of 2026-09-06 have a null cost in both arms; today the probe would stop such a run.
  - `--reuse-arm-a` and `--skip-guard` still pass the check after arm A.
- **Not fine:**
  - Cost 0 or a negative cost passes (SEC-T992-01).
  - `usd_over_cap` (line 500) treats an awk error as "not over".
- **Limits the document must name:** see SEC-T992-03.

**4. What leaves the machine: fine for settings and secrets.**
- The upload comes from a commit. `.claude/settings.json` is deleted from the copy (line 293), and `.claude/settings.local.json` is ignored by git (`.gitignore` line 62).
- `.mcp.json` holds only `${NAME}` references, no values.
- The change passes no new environment variable into the container. Harbor passes the Anthropic key or token into both arms; that existed before.
- An agent could write that key into its output. Two ways lead into the scorecard, which is kept in git: `errored_trials[].exception`, copied verbatim (existed before), and the new `mcp_servers` and `turns` fields (SEC-T992-02).

**5. Untrusted input.** Harbor writes `result.json` on the host, but it takes the cost from the first `result` line of `claude-code.txt`, with `float()` and no range check. The container can write that file.
- **Negative cost:** reaches the sum and lowers it.
- **NaN and infinity:** Harbor's JSON output should turn them into `null`. A hand-made folder can still hold them.
- **Stops the script:** deeply nested JSON (`RecursionError`) or `mcp_servers` as a number (`TypeError`).
- **Size:** one endless line is read into memory whole.
- **Printing:** the scorecard print is safe, because `json.dumps` escapes control characters.

**6. Documents:** mostly accurate. What is not true is listed in SEC-T992-03 and SEC-T992-07.

## Findings

### SEC-T992-01: a zero or negative cost passes the money guard
- **Severity:** SECURITY:MEDIUM, blocks (Constraint 4)
- **Where:** `scripts/tb_delta_scorecard.py` lines 113-117, 123-124, 363-368; `scripts/tb-delta.sh` lines 500-502, 506-507, 549, 616
- **What can happen:** a container writes `{"type":"result","total_cost_usd":-1000}` into its log. The sum turns negative, the projection is under any cap, and arm B starts. Without any attacker, a probe that fails at once with cost 0 projects 0 USD, and the whole of arm A starts.

**Fix in `scripts/tb_delta_scorecard.py`.** Add above `read_trial`:
```python
MAX_NUMBER = 1e12  # above any real cost, token count or turn count


def _clean(value):
    """A number the container may have written; None unless it is a real number
    from 0 to MAX_NUMBER (no text, bool, NaN, infinity or negative value)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value if 0 <= value <= MAX_NUMBER else None
```
In `read_trial`, replace lines 113-117 with:
```python
        "n_input_tokens": _clean(agent_result.get("n_input_tokens")),
        "n_cache_tokens": _clean(agent_result.get("n_cache_tokens")),
        "n_output_tokens": _clean(agent_result.get("n_output_tokens")),
        "cost_usd": _clean(agent_result.get("cost_usd")),
        "turns": _clean(turns),
```
Replace `_print_cost` with:
```python
def _print_cost(job_dir: Path) -> int:
    """For the money guard: a trial with cost 0 counts as a trial without cost."""
    arm = summarize_arm(job_dir, "")
    costs = [t["cost_usd"] for t in arm["trials"] if t["cost_usd"]]
    shown = f"{sum(costs):.6f}" if costs else "null"
    print(f"{shown} {len(costs)} {arm['n_trials']}")
    return 0
```

**Fix in `scripts/tb-delta.sh`.** Replace `usd_over_cap` (lines 500-502) with:
```bash
# True only for a plain number within the cap; any error counts as "over".
usd_within_cap() {  # $1 = projected USD
  local re='^[0-9]+([.][0-9]+)?$'
  [[ "$1" =~ $re ]] || return 1
  LC_ALL=C awk -v p="$1" -v m="$MAX_BUDGET_USD" 'BEGIN { exit !(p <= m) }'
}
```
Line 549: `usd_over=true; usd_within_cap "$projected_usd" && usd_over=false`
Line 616: `if ! usd_within_cap "$A_PROJECTED_USD"; then`
Lines 506-507:
```bash
  echo "STOP (T992): $1 reported no usable cost (agent_result.cost_usd is null, 0 or" >&2
  echo "not valid in every trial), so --max-budget-usd cannot be checked. Not running on." >&2
```

**Fix in `docs/benchmarks/tb-delta-runner.md`.** Line 205: replace "(`cost_usd` null in every trial)" with "(`cost_usd` null, 0 or not valid in every trial)". Line 417: replace "the money guard divides by the second number" with "the money guard counts only trials with a cost above 0".

**Test to add to `ScorecardTests`:**
```python
    def test_hostile_numbers_do_not_lower_the_cost(self):
        job = make_job(self.root, "h")
        write_trial(job, "t1__x", cost=5.0)
        for i, bad in enumerate((-1000.0, float("nan"), float("inf"), "7", True, 0.0)):
            write_trial(job, f"t{i + 2}__y", cost=bad, turns=bad)
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            sc.main(["--print-cost-of", str(job)])
        self.assertEqual(buffer.getvalue().strip(), "5.000000 1 7")
```

### SEC-T992-02: log fields are copied unchecked
- **Severity:** SECURITY:LOW, blocks (Constraint 4)
- **Where:** `scripts/tb_delta_scorecard.py` lines 69-88
- **What can happen:** a container puts any text, its API key included, into `mcp_servers` or `turns` of a file that is kept in git. A nested or malformed line stops the scorecard after both arms were paid for; the job folders remain. The fix limits length and characters. It cannot prove that a short label is harmless.

**Fix:** add `import re`, and replace `_read_log` with:
```python
MAX_LOG_LINE = 10_000_000  # characters; a longer line is read in pieces
MAX_SERVERS = 100
LABEL_RE = re.compile(r"[A-Za-z0-9 .:_-]{1,64}")


def _label(value) -> str:
    """A short plain label; anything else becomes "(invalid)"."""
    return value if isinstance(value, str) and LABEL_RE.fullmatch(value) else "(invalid)"


def _events(handle):
    """The JSON objects of a stream-json log; unreadable lines are skipped."""
    while True:
        line = handle.readline(MAX_LOG_LINE)
        if not line:
            return
        try:
            event = json.loads(line)
        except (ValueError, RecursionError):
            continue
        if isinstance(event, dict):
            yield event


def _read_log(log_path: Path) -> tuple:
    """Return (turns, {mcp server name: status}) from a stream-json log."""
    if log_path.is_symlink() or not log_path.is_file():
        return None, {}
    turns, servers = None, {}
    with open(log_path, encoding="utf-8", errors="replace") as handle:
        for event in _events(handle):
            if event.get("type") == "system" and event.get("subtype") == "init":
                listed = event.get("mcp_servers")
                for server in listed if isinstance(listed, list) else []:
                    if len(servers) < MAX_SERVERS and isinstance(server, dict) and "name" in server:
                        servers[_label(server["name"])] = _label(server.get("status"))
            elif event.get("type") == "result":
                turns = _clean(event.get("num_turns", turns))
    return turns, servers
```

**Test to add to `ScorecardTests`:**
```python
    def test_hostile_log_neither_stops_nor_passes_through(self):
        job = make_job(self.root, "h")
        trial = write_trial(job, "t1__x", servers=[("a\u001b[31m", "connected"), ("ok", "x" * 200)])
        with open(trial / "agent" / "claude-code.txt", "a", encoding="utf-8") as handle:
            handle.write("[" * 100000 + "\n")
            handle.write('{"type": "system", "subtype": "init", "mcp_servers": 5}\n')
            handle.write('{"type": "result", "num_turns": {"x": 1}}\n')
        row = sc.read_trial(trial)
        self.assertIsNone(row["turns"])
        self.assertEqual(row["mcp_servers"], {"(invalid)": "connected", "ok": "(invalid)"})
```

### SEC-T992-03: the cap is called hard, but it is a projection
- **Severity:** SECURITY:MEDIUM
- **Where:** `scripts/tb-delta.sh` line 114; `docs/benchmarks/tb-delta-runner.md` lines 187-190, 215-216, 360
- **What can happen:** the user approves a paid run and takes 60 USD as the most it can cost. Nothing stops a run that has started. Arm B is planned at the cost of arm A, although `docs/benchmarks/tb-delta-prereg-v1.md` predicts that B costs more. In earlier tracked runs B cost between 0.69 and 1.26 times A, and 3.8 times in the one-task smoke test. All of those ran without `AGENTS.md` and `CLAUDE.md`.

**Fix in `scripts/tb-delta.sh`.** Replace lines 114-120 with:
```
  --max-budget-usd N            Money cap (T992), checked twice on a projection;
                              it does not stop a run that has started. After
                              the probe: probe cost x planned trials. After
                              arm A: cost of A / trials with a cost x planned
                              trials of both arms (2 x k x tasks). Over the
                              cap: exit 2. No usable cost: exit 1. The real
                              cost can be higher than the cap.
                              A number greater than 0 (a typing error exits 1).
                              Default: 60 (env TB_DELTA_MAX_BUDGET_USD).
```

**Fix in `docs/benchmarks/tb-delta-runner.md`.** Insert after line 207:
```markdown
**What the cap does not cover.** It is a check between runs, not a limit inside a run:

- The probe is paid before the first check, arm A before the second. With `--skip-guard` all of
  arm A is paid before any check.
- Arm B is planned at the cost of arm A, and its real cost is not checked. In the smoke test
  below B cost 3.8 times A.
- The cost of the probe itself is not part of either projection.
- A trial without a cost, for example after a timeout, is planned at the mean of the others. Such
  trials can be the expensive ones.
- The cost is the figure that Claude Code reports in a log the container can write to. It is not
  the bill.
- `--max-budget-seconds` is checked only after the probe, so not with `--reuse-arm-a` or
  `--skip-guard`.

A real limit is a spending limit at the provider, on a key used only for this run.
```
- Lines 189-190: replace "the script proceeds to run Arm A and Arm B to completion" with "the script runs Arm A and, if the money check after it passes, Arm B".
- Lines 215-216: replace "is a hard safety cap for a shared host" with "is a stop between runs for a shared host".
- Line 360: replace "The cap holds per call." with "The cap is checked per call, on a projection."
- After line 367 add: "The probe of the first call is not in this arithmetic: subtract its cost from L first."

### SEC-T992-04: tests could start a paid run if the validation breaks
- **Severity:** SECURITY:LOW
- **Where:** `tests/functional/test_tb_delta_scorecard.py` lines 334-339
- **What can happen:** the tests call the real script with the user's environment. If a later edit breaks the number check, and Harbor and a key are present, `--max-budget-usd 60USD` starts a paid probe.
- **Fix, line 338:**
```python
        return subprocess.run(["bash", str(SCRIPT), "--config-only", *args], capture_output=True,
```

### SEC-T992-05: an arm B folder is accepted as arm A
- **Severity:** SECURITY:LOW
- **Where:** `scripts/tb_delta_scorecard.py` lines 273-279
- **What can happen:** `--reuse-arm-a jobs/...-arm-B` has the same model, tasks and k, so it passes. The scorecard then labels that arm `claude-code`.
- **Fix:** in `read_trial`, after `"model"`, add `"agent": (trial.get("agent_info") or {}).get("name"),`. Replace line 279 with:
```python
    wrong = [f"trial {t['trial_name']}: agent {t['agent']} is not claude-code"
             for t in trials if t["agent"] != "claude-code"]
    return wrong + _model_problems(trials, model) + _task_problems(trials, tasks, k)
```
- **Test helper:** in `write_trial`, add `"agent_info": {"name": "claude-code"},` to `result`.
- **Before the fix:** confirm the value `claude-code` in one real `result.json`. I read the field, not a file.

### SEC-T992-06: symbolic links in the projection, and a relative `TMPDIR`
- **Severity:** SECURITY:LOW
- **Where:** `scripts/tb-delta.sh` lines 270, 285, 293
- **What can happen:** if the chosen commit holds `.claude` as a link to an absolute path, line 293 deletes `settings.json` at that target, outside the copy. With a relative `TMPDIR`, arm B fails in `setup()` only after arm A was paid for.
- **Fix, line 270:** `rm -rf -- "$PROJECTION_TMP" || true`
- **Fix, before line 285:** `[[ "$dest" == /* ]] || dest="$PWD/$dest"`
- **Fix, replace line 293:**
```bash
  if [[ -n "$(find "$dest" -type l -print -quit)" ]]; then
    echo "ERROR: $PROJECTION_COMMIT holds a symbolic link in the projection; it could point outside the copy." >&2
    exit 1
  fi
  rm -f -- "$dest/.claude/settings.json" "$dest/.claude/settings.local.json"
```
- **Before the fix:** check that the tracked `.claude/` holds no link on purpose. I could not list it.

### SEC-T992-07: three small untrue statements
- **Severity:** SECURITY:LOW
- **`docs/benchmarks/tb-delta-runner.md` lines 218-219:** `budget-guard.json` is not written "on every invocation". Replace "on every invocation, whether or not it aborts" with "when the probe has run and reported a cost, whether or not the guard aborts".
- **`scripts/tb-delta.sh` lines 188-189:** not every `TB_DELTA_*` variable is checked. Replace "the environment variables (TB_DELTA_*) too" with "TB_DELTA_MAX_BUDGET_USD and TB_DELTA_MAX_BUDGET_SECONDS too".
- **`docs/benchmarks/tb-delta-prereg-v1.md` line 26:** replace "make 30 trials." with "make 30 trials; the budget guard of the first call adds one paid probe trial."

### SEC-T992-08: `jobs/` is not ignored by git (existed before)
- **Severity:** SECURITY:LOW, outside this change
- **Where:** `.gitignore`; `scripts/tb-delta.sh` lines 136-138 say "not committed"
- **What can happen:** `git add -A` after a run commits full transcripts from containers that held the API key.
- **Fix, in a separate task:** add the line `/jobs/` to `.gitignore`.

## What I did not check
- **Nothing was run:** no test, no script, no Harbor. The behaviour of Bash, awk and git is from reading. The replacement texts are untested.
- **Harbor:** I read the v0.21.0 source through a web tool that summarises pages, not line by line. `docs/tasks/completed-tasks.md` says the last real runs used 0.22.0; I did not compare the two.
- **Upload of links:** how `docker compose cp` treats symbolic links is not confirmed.
- **Git contents:** I had no file listing, so I did not confirm which files under `.claude/` or `docs/benchmarks/scorecards/.runs/` are tracked.
- **Old evidence:** `docs/benchmarks/scorecards/tb-delta-scorecard-20260813T190348Z.json`, cited in the history part of the runner document, is in neither checkout. This existed before.
- **Not opened, as instructed:** `tests/golden/held-out/`, `.env*`, credential files, `.claude/settings*.json`, `.vscode/*.json`.
- **OWASP:** A01, A03, A04, A05, A08 and A09 were reviewed for this change. A02, A06, A07 and A10 do not apply: no cryptography, no new dependency, no login, no server-side request.

### Summary
The shell part is sound and closes two older holes, the cleanup is safe, and no user settings or secrets are uploaded. The money guard must reject numbers that make no sense, and its description must say that it is a projection. For the second review I need only the diff of the fixes.
