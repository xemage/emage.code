# ADR-020 — own-files-in-all-assistant-folders

> Filename: `ADR-020-own-files-in-all-assistant-folders.md` (zero-padded sequential, kebab-case slug).

- **Status**: Accepted by the user on 2027-01-01. The question was "Do you accept ADR-020, so that the installer handles your own files in all assistant folders this way?", asked with the table of D2 and three points in plain words (at the first update a file at one of our paths is saved, named and replaced, and the run does not stop; some runs stop that went through before; an older installer still deletes own files). The answer, verbatim: "Yes". The security-engineer checked it against R1 to R9 on 2027-01-01; its texts A to F are in, word for word.
- **Date**: 2027-01-01
- **Decider(s)**: the user. Drafted by the orchestrator.
- **Tasks**: T1031 to T1034
- **Requirements**: `docs/plans/plan-242-installer-own-files.md` (option 1, approved by the user on 2027-01-01); `docs/artifacts/security-review-t1029-tracked-debt-v1.md` § 4 (requirements 1 to 9, named R1 to R9 below); extends ADR-019 D6

## Context

`scripts/install.sh --update` replaces `.github/`, `.opencode/`, `.claude/`, `.cline/` and `.clinerules/` as a whole. It deletes the user's own agents and rules there, and no message names them. In `.agents/` and `.codex/` the installer records each file that it writes and never deletes another one (ADR-019 D6).

Installs of v14.0.0 and older have no such record. Their `.generated-manifest.json` is not enough: it holds no checksums, it lies in the user's project, and it lists `prepare-release`, which the installer removes again. A command of the user with that name would count as ours.

All releases from v5.0.0 to v14.0.0 together shipped 1,174 different versions of 314 files in the five folders (counted in the release tags on 2027-01-01). That is small enough for a fixed list.

## Decision

**D1. One method for all seven folders.** The five older folders are installed by `scripts/install-owned-tree.py`. Each gets a record, `.emage-code-files.json`, with the checksum of every file that we wrote. A run with and without `--update` treats these folders in the same way.

**D2. Only our own files are replaced or removed.**

| File in the project | What a run does |
|---|---|
| Ours and unchanged | replaced by the new version, or removed if we no longer ship it |
| Ours, changed by the user | replaced, with a note that names it. If we no longer ship it, it stays, and a note says that the assistant still reads it |
| The user's own, at a path that we need, if the folder has a record or if no release up to v14.0.0 shipped this path (otherwise D4) | the run stops before the first write and names it |
| Any other file | not touched, not recorded, not named |

**D3. A list of checksums for the first update.** Our repository holds the checksums of every version of these files that v5.0.0 to v14.0.0 shipped. A file matches if the same folder, the same path and the same content are in the list; line ends that Git changed do not count. Only such a file is ours and unchanged. The same content at another path is the user's. The list ends with v14.0.0, because later releases write the record. The manifest in the project is not read for this decision (R1, R3, R4). The list holds only paths that D6 allows, so no settings, workflows or MCP configurations. A test pins the checksum of the list. Before the merge, the list is compared with all release tags from v5.0.0 to v14.0.0, and the result is recorded, because the pipeline does not have all tags.

**D4. The first update saves what it cannot judge.** Without a record, a file at a path in the list of D3, but with unknown content, may be our file with changes or the user's own. If we still ship this path, the file is saved, named and replaced (R2). If we no longer ship it, for example `prepare-release`, it stays, and a note names it and says that the assistant still reads it (R3). This holds for a first install too. It does not hold for `.agents/` and `.codex/`, which are not in the list: there the run stops as before.

The copy lies outside the folders that an assistant reads: `.emage-code-saved/<folder>/<path>.before-emage-code` in the project's root folder. An assistant could otherwise load it as a second rule or agent. A copy never replaces another file: if the name is taken, it gets the next free number, and an equal copy that is there already is enough. The run replaces a file only after its copy is complete.

**D5. `AGENTS.md` and `CLAUDE.md` get a record too,** `.emage-code-files.json` in the project's root folder. A changed one is saved as today (`AGENTS.md.before-emage-code`) and named before it is replaced. Without a record, one that differs from the new text is saved once. This record may name only these two files and is checked like the others; a broken one stops the run.

**D6. Limits for safety.**
- Each folder has a fixed list of subfolders that we may write in. `.clinerules/` is a folder of its own in that list. Settings, workflows, `CODEOWNERS` and MCP configurations are never in it (R4, R5).
- A broken record stops the run; the list is not a way around it (R4).
- Everything that can stop the run is checked for all selected assistants first, also MCP files, `AGENTS.md` and `CLAUDE.md`. The message says that the old versions are still in place (R6, R9).
- No write goes through a link, and each file is written in one step (R6).
- Existing folders keep their mode. A replaced file and a saved copy are not more readable than the file before (R7).

**D7. Back to an older version and forward again.** An older installer deletes the record with `--update`, and leaves it out of date without it. So a file that matches the list of D3 always counts as ours and unchanged, also when a record exists (R8). If the record has another checksum for this file, a note names it, because the user may have put the old version back on purpose. If the record is lost after a later release, the list does not know the newer versions. The message then says: restore the record from version control. The older installer itself still deletes own files; the release document says so.

**Not changed:** `docs/` keeps its rules. The folders `memory`, `security` and `handoff` in `implementation/runtime/` hold our program files and are still replaced; the help text and the warning name them.

## Alternatives considered

| Option | Pros | Cons | Why not chosen |
|--------|------|------|----------------|
| Keep replacing the folders and only name changed files | smaller change | own files are still deleted | the user chose option 1 |
| Trust the manifest in the project at the first update | no list needed | deletes an own `prepare-release`; changed files stay unnoticed | R1, R2 |
| Stop at every changed file at the first update | nothing is replaced | everyone who changed a file is stuck until they move it | a saved copy protects the change as well |
| Save a copy of every changed file at every update | nothing is ever lost | copies pile up; a recorded file is known to be ours | the note names the file; it can be taken from version control |

## Consequences

- **Positive**: own agents, rules, commands and skills survive every update. The list of kept names in `.github/` is no longer needed.
- **Negative**: a run can stop where it went through before. Six small record files belong under version control.
- **Risks introduced**: an old file of ours that the user changed stays and is still read. The note names it.
- **Follow-ups**: the guides (T1033); the next release document describes the change for users.

## Validation

Tests for each row of D2, with and without a record; updates from v13.0.0 and v14.0.0; back to v14.0.0 and forward again, with and without `--update`; a manipulated record; a link in each folder; closed modes; an own `prepare-release`; an agent file with a shortened tool list. Also: an identical file at another path; an old version put back with a record present; a lost record; a changed file at a path that we no longer ship; a copy whose name is taken or is a link; a manipulated record in the root folder; no copy inside a folder that an assistant reads.
