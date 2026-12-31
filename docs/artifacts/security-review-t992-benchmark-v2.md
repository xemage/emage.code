# Security review T992, round 2 — benchmark runner

**Based on:** `docs/artifacts/security-review-t992-benchmark-v1.md`, `docs/tasks/task-T992.md`, commit bb54ed3556332f6ed17bb2960d8287d550304775 (one commit on top of 68cc08ea).

## Gate Verdict: Security review of T992, round 2

**Gate:** security
**Executor:** security-engineer
**Date:** 2026-12-20
**Target:** T992, merge request !769

### Verdict: PASS

All eight findings of round 1 are resolved, including the two that blocked. Numbers and log fields from the container are now checked before use, so the breach of Immutable Security Constraint 4 is closed. No CRITICAL, HIGH or MEDIUM finding remains. Two new LOW findings do not block. A PASS requires that they are entered in the tracked-debt register, or fixed now.

The verdict covers the merge. It does not approve a paid run; the user decides that.

| Severity | Count (both rounds) | Resolved | Remaining |
|---|---|---|---|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 2 | 2 | 0 |
| LOW | 8 | 6 | 2 |

## 1. Findings of round 1

I read the whole diff and the changed code in context.

| # | Severity | Status | What I saw |
|---|---|---|---|
| SEC-T992-01 | SECURITY:MEDIUM | resolved | `_clean` rejects text, bool, NaN, infinity, negative and oversized numbers (`scripts/tb_delta_scorecard.py` lines 76-81, 143-147). `_print_cost` leaves out cost 0 (lines 395-401). `usd_within_cap` refuses anything that is not a plain number, and an awk error counts as "over" (`scripts/tb-delta.sh` lines 508-512, 559, 626). |
| SEC-T992-02 | SECURITY:LOW | resolved | Labels are limited in characters and length, `turns` must be a number, long lines are read in pieces, nested JSON is skipped, and a log that is a link is not read (lines 84-117). |
| SEC-T992-03 | SECURITY:MEDIUM | resolved | The help text and `docs/benchmarks/tb-delta-runner.md` (lines 189-190, 209-223, 232, 376, 384) now say that the cap is a projection, and name its limits. |
| SEC-T992-04 | SECURITY:LOW | resolved | Every test that runs the script with options passes `--config-only` first (`tests/functional/test_tb_delta_scorecard.py` line 385). |
| SEC-T992-05 | SECURITY:LOW | resolved | `check_arm` requires the agent name `claude-code`; a missing name is refused too (lines 309-311). The coordinator's count over 340 real result files confirms the value. |
| SEC-T992-06 | SECURITY:LOW | resolved | Absolute path, link check before the delete, and a failing `rm` no longer changes the exit code (`scripts/tb-delta.sh` lines 272, 287, 296-300). One weak point is left in the link check: SEC-T992-10. |
| SEC-T992-07 | SECURITY:LOW | resolved | All three statements are corrected. |
| SEC-T992-08 | SECURITY:LOW | resolved | `/jobs/` is in `.gitignore` (line 103). |

**What remains by design:** a container can still report a cost that is too low but looks valid. No check in this script can detect that. The document says so and recommends a spending limit at the provider.

## 2. New findings

### SEC-T992-09: exception text goes into the scorecard unread (existed before)
- **Severity:** SECURITY:LOW, A09, debt or fix now
- **Where:** `scripts/tb_delta_scorecard.py` lines 192-196; `docs/benchmarks/tb-delta-runner.md` line 431
- **Origin:** not caused by the fixes. Answer 4 of round 1 named this path, but I gave it no id.
- **What can happen:** the exception message and traceback are copied verbatim into a file that is kept in git. If they ever hold container output, a key printed there would be committed. I searched the tracked scorecards for Anthropic key patterns and found none. The five messages I read in one scorecard are plain timeouts.
- **Fix:** replace line 431 of `docs/benchmarks/tb-delta-runner.md` with:
```markdown
| `errored_trials` | `[{trial_name, exception}]` for any trial with `exception_info` set. The exception text is copied verbatim and can hold container output: read it before you commit a scorecard |
```

### SEC-T992-10: the link check passes if `find` itself fails
- **Severity:** SECURITY:LOW, A04, debt or fix now
- **Where:** `scripts/tb-delta.sh` line 296
- **Origin:** comes from my own replacement text in round 1.
- **What can happen:** if `find` stops with an error, for example because a system does not know `-quit`, its output is empty. The script takes that as "no link" and goes on. With GNU `find` on Linux this does not happen. No link is tracked in the projection paths today, as the coordinator checked.
- **Fix:** replace lines 296-299 with:
```bash
  local links
  links="$(find "$dest" -type l)" || {
    echo "ERROR: could not check the projection for symbolic links." >&2
    exit 1
  }
  if [[ -n "$links" ]]; then
    echo "ERROR: $PROJECTION_COMMIT holds a symbolic link in the projection; it could point outside the copy." >&2
    exit 1
  fi
```

## 3. Notes without a finding
- **One comment left over:** `scripts/tb-delta.sh` line 36 still says "caps the money, not only the time". Better: "checks the projected money, not only the time".
- **File outside the brief:** `.gitignore` is not in the list of allowed files in `docs/tasks/task-T992.md` section 4, and I had proposed a separate task. The change itself is right. The coordinator should record the exception.
- **Missing costs are common:** 209 of the 340 real result files have no cost. Expect the script to stop with exit code 1 when the probe reports none. That is the intended behaviour.
- **Measurement, not security:** `compare` still counts a cost of 0 as a number, so a trial that failed at no cost would make an arm look cheaper. None of the 340 files has a cost of 0.

## What I did not check
- **Nothing was run by me.** The 70 passing tests and the end-to-end results with a fake Harbor are reported by the implementing agent and passed on by the coordinator. They agree with what I read in the code, but I did not see their output.
- **Facts taken from the coordinator:** the counts over 340 result files, and that no symbolic link is tracked in the projection paths.
- **Replacement texts in this document are untested.**
- **Key search:** it covered the JSON files under `docs/benchmarks/` in the primary checkout, not the hidden folder `docs/benchmarks/scorecards/.runs/`.
- **Still open from round 1:** Harbor 0.22.0 was not compared with 0.21.0.
- **Not opened, as instructed:** `tests/golden/held-out/`, `.env*`, credential files, `.claude/settings*.json`, `.vscode/*.json`.
- **OWASP:** A01, A03, A04, A05, A08 and A09 were reviewed again for the fixes. A02, A06, A07 and A10 do not apply, as in round 1.

### Summary
The fixes do what round 1 asked for, and the money guard now stops on numbers that make no sense. Merge request !769 can merge from the security side once SEC-T992-09 and SEC-T992-10 are in the tracked-debt register or fixed.
