# Artifact: tech-lead-t1030-v1.md

> Immutable once produced. A revision is a new version.

**Task:** T1034, part B (code review of T1030)
**Reviewer:** tech-lead, read-only
**Date:** 2027-01-01
**Reviewed:** branch `agent/devops-engineer/T1030`, `10a00572`, against `develop` at `314be3bd`
**Based on:** `docs/plans/plan-242-installer-own-files.md` (part B), `docs/tasks/task-T1030.md`, `docs/tasks/task-T1034.md`, `docs/tracked-debt.md` at `314be3bd`
**Not part of this review:** part C (ADR-020)

## Code Review: small installer fixes

### Status: PASS

### Summary

Each of the nine items does what its row wanted. I put 20 faults into a copy of the installer, and the tests noticed 18. The other two concern details of the new copy function (TL-T1034-02). The three findings are low and do not block the merge.

### Issues Found

Critical (must fix): none. Important (should fix): none.

Low:

- **TL-T1034-01, low. `tests/functional/test_install_removed_platform_v11.py:841` (`_COMMAND_START`).** The scan refuses `source` and `.` only at the command starts that it knows. These forms pass: `case x in x) . ./x;; esac`, the same with `source`, `x=1 . ./x` and `time . ./x`. The first matters most, because `install.sh` has many one-line `case` arms. The installer uses none of these forms today, but the closed row of SEC-T950-01 says "no `source`" without this limit.
  - What to do: add `)`, `time` and a leading assignment to `_COMMAND_START`, with one mutation case each.
  - Other ways also pass: `hash -p`, `enable -n`, `exec 2>x`, `read PATH` and a quoted `'ev'al`. I do not ask for a rule for each. Review T950 already says that source scans have no end here and that people review each change of the script.
- **TL-T1034-02, low. `scripts/install.sh:1773` and `:1780` (`copy_to_new_name`).** No test notices when the copy starts with mode 0666 in place of 0600, or when a copy that failed halfway is not removed. The code is right in both.
  - What to do: one test that makes the copy fail after the file is created, and checks that no file is left and that its mode was 0600 until then.
- **TL-T1034-03, low. `scripts/install.sh:236`.** For `C:/x` the message says "write `./C:/x`". A Windows user who follows it gets a folder named `C:` in the current folder, or an error.
  - What to do: for one letter and a colon, name the form `/c/x` of Git Bash, or leave the advice out.

### Decision: is the refusal of `C:/x` a regression?

**No, not for a documented use.**

- I searched the README, the wiki, `implementation/PREREQUISITES.md`, the release documents and the help text. None shows a target with a drive letter or describes the installer on Windows. Windows appears for other things, such as setting a variable. The v8.0.0 release document lists Windows as not tested.
- The behaviour did change. The old installer accepted `C:/x` without `rsync` (exit 0). With `rsync` it stopped with exit 12 after it had written `AGENTS.md`. I tried both on Linux, where `C:` is only a folder name. I did not try Windows.
- A target with a `/` before the colon is not affected, so the Git Bash form `/c/x` passes this check.
- One rule with and without `rsync` is easier to explain and to test. Keep it, and name the change in the next release document.

### The nine items

| Item | Result | How checked |
|---|---|---|
| SEC-T950-01 | Done, with the limit in TL-T1034-01 | Tests run; about 35 shell forms of my own against the scan |
| SEC-T950-02 | Done: `.pi` and `.gemini` use the same word list | Tests run; code read |
| TD-T1027-01 | Done | All seven platform values with `--update` and `--projections-only`: only the selected folders are named, `.clinerules` included; two mutations noticed |
| TL-T1020-01 | Done | The note appears for `cline` and `all` only, also with `--projections-only` and `--dry-run`; two mutations noticed |
| TL-T1026-04 | Done | Each of the three faults put in again and noticed |
| TL-T1026-05 | Done | A copy that fails gives an error and no "is saved as"; mutation noticed |
| SEC-T1026-02 | Done | Link, folder and file at the name of the copy: the next free name is taken and nothing goes through the link; mutations `cp -p` and "no `O_EXCL`" noticed |
| SEC-T1026-03 | Done | `a:b`, `a:`, `:` and `C:/x` refused in four modes, with and without `rsync`, and nothing written; `./a:b` and an absolute path with a colon work; three mutations noticed |
| SEC-T1026-01, `docs/` part | Done | All folders in `docs/` closed (0700): they stay closed in four modes, with and without `rsync`; mutation `rsync -a` noticed |

### Behaviour that changes beside the items

- With `rsync` and umask 077, new files in `docs/` are now 0600 and new folders 0700. Before, they were 0644 and 0755. This follows the user's umask and is what the way without `rsync` always did. With umask 022 and 002 nothing changes.
- New files in `docs/` get the time of the install, not that of the clone. The comment in the code says so.

### `docs/tracked-debt.md`

- The eight closed rows are true, with the limit in TL-T1034-01 for SEC-T950-01.
- The narrowed row SEC-T1026-01 is true for `docs/`. I did not try its part about the assistant folders again.
- No id was lost: the old and the new file hold the same set.
- The five open rows that wait for part C, and the paragraph "By due point", agree with each other.

### For the security engineer (no grade from me)

- TL-T1034-01 and TL-T1034-02 concern controls of SEC-T950-01 and SEC-T1026-02.
- `has_acl` knows only the access lists of Linux. On another system, such as macOS, an access list is not seen. So "never more readable than the original" in the closed row is shown for Linux only.

### Positive Notes

- The note now comes after the fact, and the error says that the file was not replaced.
- The copy function looks at the group and at access lists, which the row did not ask for.
- The mutation cases of the scan also prove that the old pins alone do not see the change.

### What I tried and what I only read

**Tried**, on copies outside the repository:

- The three changed test modules and `test_function_size` on the unchanged copy: 122 tests, no failure, 13 skipped. I did not look up the reasons for the skips.
- 20 mutations of `install.sh`, each with the test class or module that concerns it.
- Fresh installs, old against new, with three umasks, with and without `rsync`.
- A dry run over closed folders changed nothing, modes and times included.
- An unreadable own file, and a project folder closed for writing: exit 1, nothing replaced.
- A linked `AGENTS.md` is refused, as before.

**Only read:**

- Old bash: the added lines use no form that bash 3.2 lacks. `bash -n` passes with the bash here. I had no bash 3.2.
- A copy of `CLAUDE.md` that fails: by then `AGENTS.md` is already new and its own copy is saved. This is an error while writing, not a late refusal.

**Not checked:** macOS, Windows, a run as root, the full test suite, part C.

### Security checklist (OWASP)

- **A01 (access):** modes of folders and of the copy checked.
- **A03 (injection):** the target goes into messages through `ascii_printable`. Paths go to Python as arguments, not as code.
- **A05 (configuration):** new files follow the umask.
- **A08 (integrity):** the copy is created in one step and never overwrites.
- The other categories are not touched by this change.

## Gate Verdict

**Gate:** implementation
**Verdict:** PASS
**Reason:** All nine items are done, and each has a test that fails without it. Three low findings are open.

## VERDICT: PASS

### Reviewed Artifacts

- Implementation: `agent/devops-engineer/T1030` at `10a00572`
- Against requirements: `plan-242-installer-own-files.md` (part B), `task-T1030.md`
- Against architecture: no new architecture in part B; ADR-020 belongs to part C

### Decision IDs Referenced

- ADR-018 (review depth; this change is security-relevant), ADR-019

### Low findings to record (no condition of this merge)

- [ ] TL-T1034-01, TL-T1034-02, TL-T1034-03: owner devops-engineer; due with part C (T1032), which changes the same script; otherwise as rows in `docs/tracked-debt.md`

### Blocking Issues

- None

### Merge Authorization

- Merge permitted: Yes, from the code review. The review of the security engineer and a green pipeline are also needed.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

[VERDICT] gate=code-review | result=PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1030-v1.md | date=2027-01-01
