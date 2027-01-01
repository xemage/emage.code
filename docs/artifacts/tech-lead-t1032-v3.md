# Artifact: tech-lead-t1032-v3.md

> Immutable once produced. A revision is a new version.

**Task:** T1034, part C (two commits after the pipeline failed, and the documents since v2)
**Reviewer:** tech-lead, read-only
**Date:** 2027-01-01
**Reviewed:** branch `agent/devops-engineer/T1032`, `af929e58`; only the difference to `80fb3b79`
**Based on:** tech-lead-t1032-v2.md; ADR-020; `docs/plans/plan-242-installer-own-files.md`

## Code Review: modes of program files without rsync

### Status: PASS

### Summary

Both commits are correct. A plain run without `rsync` now gives the same files and modes as a run with it. TL-T1032-07 is closed. One new low finding: a comment gives a wrong reason.

### State of the open finding

| Finding | State | How checked |
|---|---|---|
| TL-T1032-07 (low) | Fixed in `94538667` | Read: the guides name the first install, and the Quick Start says that `_index/` stays in `memory` only. This agrees with the code |

### New finding

- **TL-T1032-08, low. `scripts/install.sh:1086`, `tests/functional/test_install_robustness.py:539`, message of `91ecf476`.** They say that the `find` of BusyBox exits 0 also when the command of its `-exec` fails. That is not so in general. In the BusyBox source (1.36 and the main branch) `find` exits 1 when the last call of the command fails. Only an earlier call of a very long list is not counted. A real BusyBox 1.36.1 also exits 1.
  - The `cp` of Alpine alone explains the missing warning: it makes a new file with mode 0644, so no open file was left to warn about. Tried with GNU `find`, such a `cp` and a `chmod` that fails: no warning at `fcb5568f`, none at `91ecf476`, one at `af929e58`. I did not see the job logs.
  - The code is right and should stay: the second look also finds a `chmod` that does nothing and exits 0.
  - Fix: correct the comment and the text of the test, for example "the modes decide, not an exit code: some file systems ignore chmod". The case `fails-quiet` can stay as a general case.

### The code

- **`copy_over_existing`:** `cp` no longer writes over a file. An equal file is left alone, a different one is replaced in one step with its mode, and a missing one is copied.
- **`copy_in_one_step`:** the new file is open to the owner only until it is complete. If the old mode cannot be read, it stays so. The other caller, for a new configuration, behaves as before.
- **`close_to_other_writers`:** one warning for each folder, and the run goes on.

### Do the tests imitate the tools?

- **`cp`: yes.** Alpine builds BusyBox with `FEATURE_NON_POSIX_CP`. Its `cp` then removes an existing file and makes a new one. The stand-in in the test does the same.
- **`find`: no, see TL-T1032-08.** The stand-in is stricter than the real tool, so it does no harm.

### What I tried and what I only read

**Tried**, on a copy outside the repository:

- 18 checks with the real BusyBox tools and no `rsync`, and again with a `cp` that makes new files. All are as expected:
  - a project path with a space and a line break, and an own file with a line break in its name;
  - `_index` at two depths;
  - a folder or a link in place of a file, a file in place of a folder, and a folder with content (refused);
  - a closed folder with equal files (passes) and with a different file (refused before the first write);
  - a dry run (names the file, changes nothing), and `--update`;
  - no temporary file is left.
- The same start state with `rsync` and with the new-file `cp`, under umask 022, 077 and 002: content and modes are equal each time.
- 6 mutations: 5 are noticed. The sixth removes `chmod go-w` in `copy_in_one_step`. It changes nothing in the end, because `close_to_other_writers` closes the file afterwards. I do not ask for a test.
- `TestNothingIsGroupOrWorldWritable` passes. So do 41 tests in the neighbouring classes and modules: one-step write, swap, type conflicts, excluded names, equal size, `test_root_install_parity`. `test_function_size` passes with 12 of 28 tests skipped.

**Only read:** Addendum 3 of plan-242, the debt rows (they name !782, and no `!NNN` is left), the row SEC-T1032-04, the emptied list of root differences. No finding.

**Not run:** the full test suite (the orchestrator runs it), a real Alpine system, macOS, Windows, a run as root, bash 3.2. The added shell lines use no form that bash 3.2 lacks.

### Security checklist (OWASP)

- **A01 (access):** a file that the user closed stays closed without `rsync` too. Write access of others is removed from our files only.
- **A08 (integrity):** a program file is replaced in one step, and a link is not followed.
- The other categories are not touched by this difference.

The security engineer decides whether SEC-T1032-01 stays closed.

## Gate Verdict

**Gate:** implementation
**Verdict:** PASS
**Reason:** Both commits are correct and tested. TL-T1032-07 is closed. One low finding on a comment is open.

## VERDICT: PASS

### Reviewed Artifacts

- Implementation: `agent/devops-engineer/T1032` at `af929e58`
- Against requirements: `plan-242-installer-own-files.md` (part C), `task-T1032.md`, `task-T1033.md`
- Against architecture: ADR-020 (D6), ADR-019

### Decision IDs Referenced

- ADR-018 (review depth; this change is security-relevant), ADR-019, ADR-020

### Low finding to record (no condition of this merge)

- [ ] TL-T1032-08: owner devops-engineer; in this merge request if another commit is needed, otherwise as a row in `docs/tracked-debt.md`

### Blocking Issues

- None

### Merge Authorization

- Merge permitted: Yes, from the code review. The review of the security engineer and a green pipeline on the last commit, with the job `unit-tests` on Alpine, are also needed.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

[VERDICT] gate=code-review | result=PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1032-v3.md | date=2027-01-01
