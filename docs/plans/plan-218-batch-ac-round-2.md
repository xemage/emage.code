# plan-218 — Batch AC, round 2: notice-scan strength

**Created:** 2026-12-07
**Based on:**
- `docs/artifacts/security-review-t941-batch-ac-v1.md` § 2 (SEC-T941-01, -02, -03, with their recommended fixes);
- `docs/plans/plan-217-batch-ac.md` (Outcome: the three ids tracked for register v41, batch AC).

**Scopes:** `T942`, `T943`.

## User request (2026-12-07, verbatim)

> second batch AC round

(The orchestrator had recommended: "a second batch AC round (I'd start with SEC-T941-02, a one-line fix)".)

## The 3 ids

| Id | Where | Fix (T941 § 2) |
|---|---|---|
| SEC-T941-02 | `tests/functional/test_install_removed_platform_v11.py` (~:592, Gemini scan's inline old list) | Use the shared `WRITE_OR_DELETE`; confirm the current `.gemini` lines still pass; add a mutation case (`unlink "$TARGET/.gemini/x"` outside the notice functions is flagged). |
| SEC-T941-01 | same file, `_body_violation` (`echo` exemption covers the whole line) | Exempt only a plain `echo "<message>" >&2` line (message may contain `$(printable "…")` and plain `$var`/`${var}` expansions); any other `echo` line is a violation. Extend the mutation case with `echo … \| tee "$dir/f" >&2`, `echo … && rm -rf "$dir"`, `echo "$(rm -rf "$dir")" >&2`, and a backtick substitution: each flagged. The current notice bodies must still pass. |
| SEC-T941-03 | same file, the Python manifest-reader assertions (~:669-674) and `WRITE_OR_DELETE` | Assert the read-only form of the reader explicitly (`os.O_RDONLY` in the open flags; no `O_WRONLY`/`O_RDWR`/`O_CREAT`/`O_TRUNC`/`O_APPEND`; `os.fdopen(…, "rb")`; no `.write…(`, `os.remove/rename/replace/rmdir/unlink/truncate`, `shutil.`), with a mutation case each for one write form. For the shell side, either move the notice bodies to an allowlist of command words or add `perl`, `sort -o`, `curl`, `wget`, `tar`, `patch`, `ed`, `awk` to the denylist; the agent chooses and gives the reason. |

The agent first confirms each finding still applies at `develop`.

## Task Decomposition

1. **T942** (devops-engineer): the three fixes and their tests, on `agent/devops-engineer/T942`.
2. **T943** (security-engineer): review T942's diff; artifact text `docs/artifacts/security-review-t943-batch-ac-round-2-v1.md`, returned to the orchestrator.
3. The orchestrator: gates, clean-worktree suite, diff read for weakened assertions, MR, merge on green.

## Constraints

- Test-only change expected; `scripts/install.sh` changes only if a notice body would otherwise fail the stricter `echo` rule (report it).
- No generated output or derived platform folder changes. No `docker`. Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-07)

**T942** (devops-engineer): `b6efe697` (test-only; `scripts/install.sh` unchanged). SEC-T941-02: the Gemini scan uses the shared `WRITE_OR_DELETE` (`_gemini_line_violations`) with a mutation case. SEC-T941-01: `ECHO_MESSAGE` is the only exempt `echo` form (a plain message to `>&2`), with 8 mutation cases. SEC-T941-03: the Python reader is checked for its read-only form (`_reader_violations`, `PYTHON_WRITE`, 18 mutation forms); for the shell lines the agent chose an allowlist of command words (`SHELL_COMMANDS`, denylist kept), reason: a denylist cannot name every writer, and the notice bodies use seven words. Against the old logic the new tests had 89 failing subtests; 12 mutated `install.sh` copies passed the old tests and failed the new. About 107k tokens against 120k.

**T943** (security-engineer): `docs/artifacts/security-review-t943-batch-ac-round-2-v1.md`, **CONDITIONAL_PASS**; SEC-T941-01, -02, -03 fixed, no weakening (the changed sample assertion now uses a well-formed message). New LOW, tracked for register v41 (owner devops-engineer, batch AC): SEC-T943-01 (single `&` not a separator in the allowlist split), SEC-T943-02 (the line scan assumes each line starts outside a quote), SEC-T943-03 (`$'…'` with `${x@P}` or an arithmetic subscript can run code without a literal `$(`), SEC-T943-04 (the Python reader check is still a denylist; exact-text or AST allowlist recommended), SEC-T943-05 (the Gemini scan cuts at the first `#`, existed before T942). C1 is met by this Outcome.

**The orchestrator's own verification:** diff read (every removed assertion has an equal or stricter replacement); stopped a stale 18-hour wait loop of this session (PID 3024932, polling a scratchpad exit file); gates and the clean-worktree suite at the closeout commit are recorded in MR !746.
