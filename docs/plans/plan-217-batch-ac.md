# plan-217 — Batch AC: installer, second round

**Created:** 2026-12-07
**Based on:**
- `docs/artifacts/tracked-debt-register-v40.md` § 5 (batch AC: SEC-T938-01, SEC-T938-02);
- `docs/artifacts/security-review-t938-batch-i-v1.md` § 2 (both findings, with their recommended fixes).

**Scopes:** `T940`, `T941`.

## User request (2026-12-07, verbatim)

> AC go

(The orchestrator had recommended: "I'd start with batch AC unless you'd rather start on the release.")

## The 2 ids

| Id | Where | Fix (T938 § 2) |
|---|---|---|
| SEC-T938-01 | `scripts/authoring-only-paths.py` (kept-name check on the first component only; `SAFE` lets `.` through) | Refuse an entry when any component is a kept name; refuse `.` components. Unit case: `kept=("copilot-instructions.md",)`, entry `commands/copilot-instructions.md` in `files` → refused; plus a `commands/.` case. |
| SEC-T938-02 | `tests/functional/test_install_removed_platform_v11.py` (`WRITE_OR_DELETE`) | Extend to `rm`, `rmdir`, `unlink`, `mv`, `cp`, `rsync`, `mkdir`, `tee`, `touch`, `truncate`, `dd`, `shred`, `install`, `chmod`, `chown`, `ln`, `sed`, `install_tree_into`, `run`, and `-delete`. Add a mutation case: inject `unlink "$dir/x"` into a copy of a notice body; the scan must fail. |

The agent first confirms each finding still applies at `develop` and that the extended regex does not flag the current notice bodies falsely (if a word such as `install` occurs legitimately inside an `echo` line, keep the `echo` exemption working, and report any adjustment).

## Task Decomposition

1. **T940** (devops-engineer): both fixes and their tests, on `agent/devops-engineer/T940`.
2. **T941** (security-engineer): review T940's diff; verdict and any new ids in `docs/artifacts/security-review-t941-batch-ac-v1.md` (text returned to the orchestrator, who commits it).
3. The orchestrator: gates, clean-worktree suite, diff read for weakened assertions, MR, merge on green.

## Constraints

- No generated output or derived platform folder changes; no root refresh expected (if one becomes due, it needs the user's approval).
- No `docker`. Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-07)

**T940** (devops-engineer): `21def5ea` (SEC-T938-01: `scripts/authoring-only-paths.py` refuses `.` components and a kept name at any component; tests for `commands/copilot-instructions.md`, `commands/.`, and every shipped manifest with the installer's real `*_LOCAL_PATHS`), `b33bbeba` (SEC-T938-02: widened `WRITE_OR_DELETE`, the per-line check extracted unchanged into `_body_violation`, mutation case 8 commands × 3 notices). Each new test failed on the old code (old script accepted both entries; old regex 24 failures). No regex adjustment was needed. About 88k tokens against 120k.

**T941** (security-engineer): `docs/artifacts/security-review-t941-batch-ac-v1.md`, **CONDITIONAL_PASS**; both ids fixed, no weakening. New LOW, tracked for register v41 (owner devops-engineer, batch AC): SEC-T941-01 (the `echo` exemption covers the whole line, so `| tee`, `&&`, `$(...)` after `echo` pass; existed before T940), SEC-T941-02 (the Gemini scan keeps the old command list), SEC-T941-03 (the scan is a denylist; Python-level writes and some shell tools are not on it). C1 (record the three) is met by this Outcome; the register records them.

**The orchestrator's own verification:** diff read (`_body_violation` fails on the same lines as the old inline assertions; nothing removed or loosened); gates and the clean-worktree suite at the closeout commit as recorded in MR !745.
