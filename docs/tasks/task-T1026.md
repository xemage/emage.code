# T1026 — The installer keeps what a project has in `docs/`, and saves an own `AGENTS.md` or `CLAUDE.md`

**ID:** T1026
**Owner:** orchestrator
**Status:** in_progress
**Priority:** P0
**Tier:** judgment
**Depends on:** T1020
**Affects:** —
**Created:** 2026-12-23
**Based on:** `docs/plans/plan-241-release-v14.md` (Addendum 7); `docs/artifacts/qa-gate-release-v14-v1.md` (QA-T1019-01, -05, -07); `docs/artifacts/tech-lead-release-v14-v1.md` (TL-T1020-14)

## Objective

A run of `scripts/install.sh` never destroys something that the user wrote in `docs/`, in `AGENTS.md` or in `CLAUDE.md` without a copy and a message.

## Cause

- `install_docs` merges only with `--update`. Without it, `copy_tree_into` writes the whole `docs/` of emage.code over that of the project. So a second install, for the same or for another assistant, replaces both task lists by empty ones.
- `install_agents_doc` writes `AGENTS.md` in every mode and says nothing. `install_claude_code` names the replaced `CLAUDE.md`, but keeps no copy.

## What to do

1. **Tests first.** They fail on the old installer.
2. **`docs/`, without `--update`:** a file that exists stays byte for byte, the task lists too. Files that are missing are added. In an empty project the result is the same as before. `--update` does not change.
3. **Something of the wrong type in the way,** for example a file named `docs/plans`: the installer stops before its first write and names the path. This also holds for `--update`, which today fails later.
4. **`AGENTS.md` and `CLAUDE.md`, in every mode:** if emage.code did not write the file, the installer first copies it to `<name>.before-emage-code` beside it and says so on stderr.
   - It never overwrites such a copy. The next one is `<name>.before-emage-code.2`, then `.3`. If an equal copy is there already, it makes no second one.
   - How it knows its own files, checked in every release: `AGENTS.md` begins with `# emage.code v3 — Workspace Conventions` (since v5.0.0). `CLAUDE.md` begins with `@AGENTS.md` and holds "This project follows the emage.code multi-agent protocol" (since v6.4.0). In doubt it makes a copy. A test binds these marks to the files that we ship.
   - Its own file, also with changes of the user, is replaced as before. The Migration Guide says so in step 1.
5. **Texts of the installer:** `--help` says what a run without `--update` does with `docs/`, `AGENTS.md` and `CLAUDE.md`. It no longer says that the notes name "exactly" four things. The browser takes about 720 MB, not 670 MB.

## Constraints

- Change only `scripts/install.sh` and `tests/functional/`. The guides belong to T1027.
- The five pinned notice functions, their calls and the lines with `.pi` and `.gemini` stay as they are (SEC-T950-01 and -02 come after the release). `scripts/merge-mcp-json.py` stays as it is (QA-T1019-08).
- No refactoring besides this. Trials only in throwaway projects, never at the root of this repository.

## Outputs

One commit on `release/v14.0.0`, and the review of the tech lead.

## Acceptance criteria

- A project with task rows, and with changes in all ten files under `docs/`, keeps them after a second install: for the same assistant, for another one and for `all`, with and without `rsync`.
- An install into an empty project gives the same files as before the change, for each platform and for `all`.
- An own `AGENTS.md` or `CLAUDE.md` is in the copy, byte for byte. A file of emage.code from an older release gives no copy.
- `--dry-run` writes nothing and names the copy that it would make. A symbolic link is never followed, also not at the name of the copy.
- The copy has no more permissions than the original.
- The tests of the installer pass, and so does `test_function_size`. The full suite runs on the last commit of the release.
