# Artifact: tech-lead-t1032-v2.md

> Immutable once produced. A revision is a new version.

**Task:** T1034, part C (second look at T1032, and the guides of T1033)
**Reviewer:** tech-lead, read-only
**Date:** 2027-01-01
**Reviewed:** branch `agent/devops-engineer/T1032`, `80fb3b79`; only the difference to `d1ec6cd2`
**Based on:** tech-lead-t1032-v1.md; ADR-020; `docs/plans/plan-242-installer-own-files.md`

## Code Review: fixes after the review, and the guides

### Status: PASS

### Summary

All six findings of v1 are fixed, each with a test. The guides agree with the code, with one gap (TL-T1032-07, low).

### State of the findings of v1

| Finding | State | How checked |
|---|---|---|
| TL-T1032-01 (medium) | Fixed in `9a86e7ec`, `39e72e75` | I added `.claude/agents/hand-written.md` to a copy: the gate names it. The fix is wider than mine: it covers all seven folders, links, and everything except a short list of project files |
| TL-T1032-02 | Fixed in `c846a5e5` | My trial again: a later write fails, and both changed files are named before the first write. Mutation noticed |
| TL-T1032-03 | Fixed in `a99f401c`; the rest is TD-T1032-01 | My trial again: closed `docs/` and closed `implementation/` stop the run with exit 1, and no file is written. Mutation noticed. The row TD-T1032-01 describes the rest correctly |
| TL-T1032-04 | Fixed in `2160048f` | The six faults again: all are noticed now |
| TL-T1032-05 | Fixed in `fbbe96cb` | My trial again: a refused first install no longer speaks of old versions. Mutation noticed |
| TL-T1032-06 | Fixed in `1e2640e5`, `a787853f` | My trial again: one warning for one dropped row. Mutation noticed. The comments are right |

The seventh fault of v1, a missing `fsync` of the copy itself, still has no test. I do not ask for one. The new `fsync` of the folders has a test.

### The security fixes, from the code side

- **`0d28bf28` (program files that others can write):** correct. Only our paths are changed, a link is not followed, and a mode that cannot be changed gives a warning and does not stop the run. Mutation noticed.
- **`13c571c1` (folder of a copy written to disk):** correct. It is a best effort, as its comment says.

The security engineer decides whether they close the security findings.

### New finding

- **TL-T1032-07, low. `docs/wiki/quick-start.md:31` and `:46`, `README.md:153-160`, `implementation/README.md`.** The guides say that a file of the user at a path that emage.code needs stops the run, except at "the first update from v14.0.0 or older". The same exception holds for a **first install** in a project that never had emage.code (ADR-020 D4: "This holds for a first install too"). Tried: an own `.claude/agents/qa-engineer.md` was saved in `.emage-code-saved/`, named and replaced, and the run went on with exit 0. Nothing is lost, but the reader expects a stop, and the assistant no longer reads the file.
  - Fix: write "The first run without a record (a first install, or the first update from v14.0.0 or older)" in these places.
  - In the same change, `quick-start.md:122`: a search index in `_index/` stays in `memory` only. In `security` and `handoff` it is deleted (tried). Say so there.

### The guides

I compared the statements with the code:

- **Quick Start:** the new and changed messages are quoted as the program prints them. The places of the copies and records are right. The list `instructions` of Opencode is written again at every run (tried), as the table and TD-T1033-01 say.
- **README, Codex Setup, Antigravity Setup, Cline Setup:** right, apart from TL-T1032-07. The number and places of the records are right for each assistant.
- **`skillify`, `consolidate-memory`, `memory-management`:** right. The old sentence that a run without `--update` overwrites files in `docs/` is gone.
- **`implementation/AGENTS.md`:** right. The root `AGENTS.md` and the installed copies still have the old text until the root is refreshed.
- The links to the sections of the Quick Start lead to existing headings. The corrected link in `mcp-servers.md` does too.

**Not checked:** what the vendors say about where an assistant reads rules. I did not open their pages.

### What I tried and what I only read

**Tried**, on a copy outside the repository:

- The unchanged copy with `test_install_first_update` and the new test for a configuration: 44 tests, no failure.
- 11 mutations: the six open ones of v1 and five for the other fixes and the security fix. All are noticed.
- The trials named above.
- `test_root_install_parity`: 8 tests, one failure, which is the expected one. It names 20 files that wait for the refresh, and my own file. With the six declared records that gives the 26 known files.

**Only read:** the other changed tests, the debt rows TD-T1032-01 and TD-T1033-01, checklist item 60. No finding.

**Not run:** the full test suite (the orchestrator runs it), macOS, Windows, a run as root, bash 3.2. The added shell lines use no form that bash 3.2 lacks.

### Security checklist (OWASP)

- **A01 (access):** write access of others is taken from our program files only; closed files stay closed.
- **A05 (configuration):** the root gate names an extra agent, rule or plugin again.
- **A08 (integrity):** the record is written last, and a test shows it.
- The other categories are not touched by this difference.

## Gate Verdict

**Gate:** implementation
**Verdict:** PASS
**Reason:** All findings of v1 are fixed and tested. One new low finding in the guides is open.

## VERDICT: PASS

### Reviewed Artifacts

- Implementation: `agent/devops-engineer/T1032` at `80fb3b79`
- Against requirements: `plan-242-installer-own-files.md` (part C), `task-T1032.md`, `task-T1033.md`
- Against architecture: ADR-020, ADR-019 D6

### Decision IDs Referenced

- ADR-018 (review depth; this change is security-relevant), ADR-019, ADR-020

### Low finding to record (no condition of this merge)

- [ ] TL-T1032-07: owner technical-writer; best in this merge request, otherwise as a row in `docs/tracked-debt.md`

### Still open from the process

- [ ] The refresh of the root, after the user's approval: until then `test_root_install_parity` fails
- [ ] The merge request number in place of `!NNN` in `docs/tracked-debt.md`

### Blocking Issues

- None in the code

### Merge Authorization

- Merge permitted: Yes, from the code review. The review of the security engineer, the two points above and a green pipeline are also needed.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

[VERDICT] gate=code-review | result=PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1032-v2.md | date=2027-01-01
