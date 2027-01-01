# Artifact: tech-lead-t1032-v1.md

> Immutable once produced. A revision is a new version.

**Task:** T1034, part C (code review of T1032)
**Reviewer:** tech-lead, read-only
**Date:** 2027-01-01
**Reviewed:** branch `agent/devops-engineer/T1032`, `d1ec6cd2`, against `develop` at `57824cd8`
**Based on:** `docs/decisions/ADR-020-own-files-in-all-assistant-folders.md`, `docs/plans/plan-242-installer-own-files.md` (Addenda 1 and 2), ADR-019 D6, `docs/tasks/task-T1032.md`, `docs/tasks/task-T1034.md`
**Not part of this review:** the guides (T1033)

## Code Review: one method for all assistant folders

### Status: CONDITIONAL_PASS

### Summary

The installer now treats all seven assistant folders in the same way and keeps the user's own files. I found no case in which a file that it cannot recognise is lost without a copy. One check of this repository itself was lost (TL-T1032-01, medium). The other five findings are low.

### Issues Found

Critical (must fix): none.

Important (should fix):

- **TL-T1032-01, medium. `tests/functional/test_root_install_parity.py:104-117` (`_root_only_drift`).** The gate no longer reports a file that someone writes by hand into an assistant folder of this repository's root. I added `.claude/agents/hand-written.md` and a command to a copy, and the gate reported neither. `AGENTS.md` still forbids such files here, and an assistant loads them. Before this change the gate reported them in the five older folders. For a user's project the new rule is right. This repository's root is different, because everything there is generated. An old file of ours that was changed by hand and is no longer shipped is not reported either.
  - Smallest fix, after the line `drift |= {... for rel in tree.prunes}`:

    ```python
    drift |= {f"{name}/{rel}" for rel in _files_under(root / name) - set(installed["files"])
              if helper.may_own(name, rel)}
    ```

  - In `test_missing_and_retired_files_are_drift`, add `.clinerules/hand-written.md` to the expected set, and correct the docstring of the function.
  - Tried on a copy: the gate then reports the file, and only that one test expectation has to change. No tracked file of the root is reported wrongly. Settings, workflows and MCP configurations stay free. The fix also covers `.agents/` and `.codex/`, which the old gate did not.

Low:

- **TL-T1032-02, low. `scripts/install-owned-tree.py:672` (`report`).** The note "replacing your changed ..." comes after the whole folder is written. When the run fails in between, the changed file is already replaced and the note is never printed. The next run finds our text and is silent too. Tried: a changed `qa-engineer.md` was replaced, a later write failed, and neither run named it. D2 says "replaced, with a note that names it".
  - Fix: print the notes of `tree.replaced` before the first write, and add a test with a write that fails.
- **TL-T1032-03, low. `scripts/install-owned-tree.py:473` (`unwritable`) and `scripts/install.sh`, main flow.** D6 says that everything that can stop the run is checked first. A `docs/` or `implementation/` folder closed for writing is not. The run stops after the assistant folders are written (tried: exit 23 for `docs/`, exit 1 for `implementation/`). The old installer had no such check either.
  - Fix: check both folders for write access before the first write. Not needed with `--projections-only`.
- **TL-T1032-04, low. Tests.** No test that I ran notices these faults. The code is right in all of them:
  - the check for write access ignores the folder of the copies, or the folder of a new configuration;
  - the second look for a link just before a write is missing;
  - the record is written first and not last;
  - a copy name held by an unreadable file;
  - a new configuration is written with `cp` and not in one step (only `test_install_script` run for this one).
  - Fix: one short test each. The write-access check, the second look and the order of the record matter most, because the ADR or the head of the file promises them.
- **TL-T1032-05, low. `scripts/install.sh:1143`.** At a first install that is refused, in a project with its own `AGENTS.md`, the message says "The old versions of emage.code are still in place". There are none (tried).
  - Fix: print the sentence only when a record or a `.generated-manifest.json` exists, or begin it with "If emage.code was installed before".
- **TL-T1032-06, low. Small things in `scripts/install.sh`.**
  - `:1575`: with `--update` each warning about a dropped ledger row now comes twice, because the check before the run prints it too (tried). Show the output of the check only when it fails.
  - `:649` and `:1200`: the comments still name `.claude/settings.json` and project-local files for the swap. It now serves `implementation/runtime/` only.

### Sentences of the ADR

I compared D1 to D7 and the Validation list with the code and the tests.

| Part | Result |
|---|---|
| D1, D3, D4, D5, D7 | Done and tested |
| D2 | Done and tested; the note can be lost when a run fails (TL-T1032-02) |
| D6 | Done; the check before the first write has the gaps in TL-T1032-03 and -04 |
| Validation list | Every item has a test |

**The developer's three decisions are right:**

- **An empty `AGENTS.md` is saved too.** D5 says "one that differs from the new text is saved once", without an exception.
- **A link or an empty folder at one of our paths stops the run.** D6 allows no write through a link. What is not our file is the user's (D2).
- **`.emage-code-saved/` has mode 0700.** The folder of the original may have been closed (D6). The guides should say that the user can delete this folder after a look.

### Old tests that were changed or removed

- Tests that expected the deletion of a file unknown to us now expect that it stays. ADR-020 wants that.
- The tests of the swap moved to `implementation/runtime/memory`, the place where it still runs.
- The tests of "kept names" went with the code. `may_own` takes their place: its fixed list of subfolders holds no settings, workflows or MCP configurations, and tests cover it.
- The tests that the source is never deleted are now one test with a stand-in for a shared folder. That is enough.
- The tests of the old copy function have replacements in `tests/functional/test_install_first_update.py`.
- **One check was lost without a replacement:** TL-T1032-01.

### `.gitlab-ci.yml`

The two new fetches (v13.0.0 and v14.0.0) have the same form as the two before: one tag, depth 1, the runner's CA file, an empty CA folder. `test_ci_hash_pins.py` pins all four lines and refuses one more. The full comparison of the list with all 35 tags is skipped in the pipeline, as the ADR says. The pinned checksum holds there.

### `docs/tracked-debt.md`

- The eight closed rows are true, and the tests they name exist. In TL-T1026-03 the place for own rules is still open and is named as T1033.
- The merge request number is still `!NNN` in all eight rows. Fill it in before the merge.

### Notes for others

- **T1033:** `AGENTS.md` and `implementation/AGENTS.md` (line 110), and the source of the command `skillify`, still say that an update deletes files written by hand.
- **Security engineer (no grade from me):** TL-T1032-01 concerns agent files with a tool list of their own. TL-T1032-02 can hide that a shortened tool list was put back.

### Positive Notes

- One plan is made for all folders, all copies are complete before the first file is replaced, and the refusals are clear.
- About 300 lines of special cases in `install.sh` are gone.
- The tests run the real installers of v8.0.0, v13.0.0 and v14.0.0.

### What I tried and what I only read

**Tried**, on copies outside the repository:

- 24 mutations: 17 noticed, 7 not. Six of the seven are in TL-T1032-04. The seventh, a missing `fsync`, cannot be tested in a simple way.
- A project folder with a space and a line break in its name: install and two updates work, and the messages stay on one line.
- A first install that was killed while writing: the next run finished it and left no temporary file.
- A write that fails halfway, a closed `.emage-code-saved/`, `.clinerules` as a single file, umask 022 and 077.
- A refresh of a copy of this repository's root: exactly the six declared record files are new, and nothing else changes.

**Only read:**

- Old bash: the added lines use no form that bash 3.2 lacks. I had no bash 3.2.
- `build-shipped-files.py` and `authoring-only-paths.py`: no finding.
- A `SIGKILL` at the wrong moment can leave a `.tmp` file or an empty copy. Nothing of the user is lost by that.

**Not checked:** macOS, Windows, a run as root, a real bind mount, the full test suite, the comparison with the 35 release tags (the orchestrator did that).

### Security checklist (OWASP)

- **A01 (access):** modes, groups and access lists of copies and replaced files checked; not more readable than before.
- **A03 (injection):** paths go to Python as arguments; file names are cleaned for messages.
- **A05 (configuration):** settings and workflows are outside the fixed list of subfolders. MCP configurations are merged as before.
- **A08 (integrity):** the list is pinned; a broken record stops the run; the manifest in the project is not believed.
- The other categories are not touched by this change.

## Gate Verdict

**Gate:** implementation
**Verdict:** CONDITIONAL_PASS
**Reason:** ADR-020 is implemented and tested. One medium finding (TL-T1032-01) must be fixed before the merge; five low findings are open.

## VERDICT: CONDITIONAL_PASS

### Reviewed Artifacts

- Implementation: `agent/devops-engineer/T1032` at `d1ec6cd2`
- Against requirements: `plan-242-installer-own-files.md` (part C), `task-T1032.md`
- Against architecture: ADR-020, ADR-019 D6

### Decision IDs Referenced

- ADR-018 (review depth; this change is security-relevant), ADR-019, ADR-020

### Conditions

- [ ] TL-T1032-01: owner devops-engineer; due before the merge, because T1034 allows no open finding above LOW
- [ ] The merge request number in the eight debt rows: owner orchestrator; due before the merge
- [ ] TL-T1032-02 to TL-T1032-06 (low): owner devops-engineer; best in the same change, otherwise as rows in `docs/tracked-debt.md` before the merge

### Blocking Issues

- None beyond the conditions above

### Merge Authorization

- Merge permitted: Yes, with conditions tracked: after TL-T1032-01 is fixed. The review of the security engineer and a green pipeline are also needed.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

[VERDICT] gate=code-review | result=CONDITIONAL_PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1032-v1.md | date=2027-01-01
