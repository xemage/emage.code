# Artifact: tech-lead-t1026-t1027-v1.md

> Immutable once produced; a revision is `tech-lead-t1026-t1027-v2.md`.

# Tech lead review of T1026 (installer) and T1027 (guides)

## Gate Verdict: Implementation Review

**Gate:** implementation
**Executor:** tech-lead, read-only. This file is the only one that I wrote, on `agent/tech-lead/T1026`.
**Date:** 2026-12-24
**Target:** `0585f367`, range `6c333609..0585f367` without `docs/artifacts/` (22 files, +616/-53)

### Verdict: FAIL

- **The guides (T1027) give one piece of advice that deletes files of the user.** Three of them say: add an assistant with `--update`. The same step without `--update` deletes nothing, and the result is otherwise the same (TL-T1026-01). The new texts are below. In a copy they pass the tests that read these files.
- **The installer (T1026) is right, and safe enough for the release.** It needs no change before the tag. In my trials no file of the user in `docs/` was lost, and no `AGENTS.md` or `CLAUDE.md` that emage.code did not write.
- **Why not CONDITIONAL_PASS:** skill `code-review` § Severity Guide puts a data loss risk under Must Fix, and a Must Fix finding is FAIL even when its fix is written down. QA judged the same kind of fault in the same way (QA-T1019-01).

### Before the tag

1. **TL-T1026-01:** correct the three guides, and give MI-9 the same step (T1022). QA's text R-1 for MI-9 says the opposite, because the old installer emptied the task lists. T1026 has ended that, so do not use R-1 any more.
2. **TL-T1026-02:** one addition each in the Quick Start and the README.
3. **TL-T1026-06 and -07:** two small texts, best in the same commit.
4. **TL-T1026-08:** the plan records the class "security-relevant", and T1021 reads this range before the merge.
5. After that a check of the changed paragraphs is enough to turn the verdict. If the installer and the tests stay as they are, no result about them has to be repeated.

The other findings can wait. They belong in `docs/tracked-debt.md`.

### Findings

"Gate" is the severity of skill `validation-gates`, "Review" the level of skill `code-review`. Neither is a security grade.

| Id | Gate | Review | What | When |
|---|---|---|---|---|
| TL-T1026-01 | high | Must Fix | Adding an assistant with `--update` deletes files of the user | before the tag |
| TL-T1026-02 | medium | Should Fix | "Your own files" does not say that a file with the same name as one of ours is replaced without a message | before the tag (text) |
| TL-T1026-03 | medium | Should Fix | Own lines in an installed `AGENTS.md` are lost without a copy and without a message | later |
| TL-T1026-04 | low | Should Fix | Three faults that no installer test notices | later |
| TL-T1026-05 | low | Nice to Have | The note says "is saved" before the copy is made | later |
| TL-T1026-06 | low | Should Fix | `PREREQUISITES.md` points to the wrong section for a token that reaches only some projects | before the tag |
| TL-T1026-07 | low | Should Fix | The numbers of advisories are right, but a reader cannot find them | before the tag |
| TL-T1026-08 | low | Should Fix | The review class is not "standard" | before the merge |
| TL-T1026-09 | low | Nice to Have | `--update` deletes usual files in `.github/` | later |

## Findings in detail

A "plain run" is a run without `--update`. "Tried" means: with the installer of the target, on sample projects in a throwaway folder. Line numbers are those of the target.

### TL-T1026-01. Adding an assistant with `--update` deletes files of the user

- **Place:** `docs/wiki/quick-start.md:39`, `docs/wiki/codex-setup.md:20`, `docs/wiki/antigravity-setup.md:20`.
- **What is wrong:** `--update` replaces `.github/`, `.opencode/`, `.claude/`, `.cline/` and `.clinerules/`. It deletes every file there that is not ours, apart from a short list. The folder of a new assistant can hold files that never had to do with emage.code. The last run, for the main assistant, does the same in the folder of that one.
- **Proof** (tried, exit code 0 in every run):

| Project and step | Files of the user that `--update` deletes | A plain run deletes |
|---|---|---|
| Opencode, add `claude-code` | `.claude/agents/my-agent.md`, `.claude/commands/deploy.md`, `.claude/skills/my-skill/SKILL.md` | nothing |
| Opencode, add `cline` | `.clinerules/own.md` | nothing |
| Opencode, add `github` | `.github/SECURITY.md`, `.github/renovate.json`, `.github/actions/build/action.yml`, `.github/instructions/mine.instructions.md` | nothing |
| Claude Code, add `codex`, then `claude-code` once more | four own files in `.claude/` | nothing |

- **The warning of the installer does not help.** It comes in the same run that deletes. In the last example it comes twice: the first run names `.claude/` and does not touch it (TD-T1027-01), the second one deletes.
- **A plain run gives the same files.** I compared type, mode and content for seven pairs of assistants without own files, and for four projects from v13.0.0 that were updated first.
- **One more effect, in Codex only:** after the last run for another assistant, `AGENTS.md` no longer tells Codex to read `.codex/instructions/git-workflow.md` before it uses Git. Nothing else loads that file (`codex-setup.md:28`).
- **Why high and not critical:** a user who committed the project can bring the files back, and only those with own files in these folders are concerned. The verdict is FAIL with either grade.
- **Text for `quick-start.md:39`:**

  ```text
  **To add an assistant** to a project that already has emage.code:

  1. Commit your project. If it has an older release of emage.code, update it first (see above).
  2. Run the install command with the `--platform` value of the new assistant, **without `--update`**. With `--update` the installer deletes files of your own in the folder of that assistant, for example in `.claude/` or `.github/`.
  3. Run the same command once more for your main assistant, also without `--update`: `AGENTS.md` names the folders of the assistant that was installed last.
  ```

- **Text for both setup guides,** in place of the first two sentences. The last sentence is for the Codex guide only:

  ```text
  **If the project already has emage.code for another assistant,** commit it, and update it first if it has an older release of emage.code. Then run the last command as it is, without `--update`. At the end run it once more for your main assistant, also without `--update`: `AGENTS.md` names the folders of the assistant that was installed last. With `--update` that last run deletes files of your own in the folder of your main assistant, for example in `.claude/`. If Codex is not the last one, `AGENTS.md` no longer tells it to read `.codex/instructions/git-workflow.md` before it uses Git, so say that in your task.
  ```

- **Text for MI-9 (T1022),** in place of its first paragraph, with the two links as they are now:

  ```text
  First read the setup guide, above all its section "Limits": [Codex](...), [Antigravity](...). After steps 1 to 3, run the installer with `--platform codex` or `--platform antigravity`, **without `--update`**. At the end run it once more, also without `--update`, with the name of your main assistant: `AGENTS.md` names the folders of the assistant that was installed last. With `--update` this last run would again delete files of your own, for example in `.claude/`. The following points come from the vendors' pages:
  ```

### TL-T1026-02. A file with the same name as one of ours is replaced without a message

- **Place:** `docs/wiki/quick-start.md:29`, `README.md:175`. The help text (`scripts/install.sh:73`) has the same gap.
- **What is wrong:** the new paragraph is called "Your own files" and names only `docs/`, `AGENTS.md` and `CLAUDE.md`. A reader takes it for the whole answer.
- **Proof** (tried): a first install with `--platform all` into a project with an own `coding-standards.md` in `.clinerules/` and an own `skills/code-review/SKILL.md` in the four other folders. All five were replaced, with exit code 0 and no line on stderr. In a second trial with `claude-code`, `--dry-run` did not name such files either. Seven own files with other names stayed. This is old: the installer of `6c333609` does the same.
- **Text for `quick-start.md:29`,** after "and adds only missing ones." (the README needs the same):

  ```text
  In the folders of the assistants, for example `.claude/` or `.github/`, your other files stay too, but a file with the same name as one of ours is replaced without a message. So commit your project before you install. In `.codex/` and `.agents/` the installer stops instead and names the file.
  ```

- **Later (debt):** the installer names such a file before it replaces it, or saves it, and the help text says so.

### The other findings

- **TL-T1026-03** (`scripts/install.sh:1727`). A user adds rules at the end of an installed `AGENTS.md`. The next run removes them. There is no copy, and nothing on stderr names the file (tried, plain and `--update`). For `CLAUDE.md` there is a note, but no copy. Point 4 of the brief allows this and the guides say it, but the objective of the brief says "never ... without a copy and a message". The guides also do not say that no assistant reads the saved copy, or where own rules can live so that an update keeps them. **Fix:** record a checksum of both files as written, as `.emage-code-files.json` does for `.codex/`, and save a copy when the file differs. Until then print the note of `CLAUDE.md` for `AGENTS.md` too. Add a sentence about the copy to the guides.
- **TL-T1026-04** (`tests/functional/test_install_keeps_project_docs.py`). The installer is right in all three cases (tried), but these faults stay unseen in this file and in the 18 other modules with installer tests that I ran:
  - (a) `--update` in place of `--ignore-existing` in the call of `rsync` (`:1258`). The files of the test are newer than ours; in a real project they are usually older than a fresh clone. **Fix:** give them an old time in `_write_own_docs` (`os.utime(path, (0, 0))`).
  - (b) the way without `rsync` without its check for a link (`-L`). **Fix:** a test with a link to a missing file at `docs/plans/_template.md`, with and without `rsync`.
  - (c) `--projections-only` that does not save an own file. **Fix:** add `--update` and `--projections-only` to `test_an_own_file_is_saved_and_named`.

  I tried these changes on a copy: each fault is found, and the installer as it is passes.
- **TL-T1026-05** (`scripts/install.sh:1721`). When the file cannot be read, or the copy stops half-way (tried with a size limit: 1 MB of 3 MB), the note has already said "its content is saved as". Nothing is lost, because the run stops and the original stays. **Fix:** print the note after the copy.
- **TL-T1026-06** (`implementation/PREREQUISITES.md:229`). "Scope and role" does not say how to get a token that reaches only some projects; "Token type" does. The server's own list is in the table above and is not named here. MI-2 should use the same text. **Text,** in place of the sentence "To limit the server to some projects, ...":

  ```text
  To limit the server to some projects, use a token that reaches only these (see "Token type"). `GITLAB_ALLOWED_PROJECT_IDS` in the table above is an additional limit, not a replacement.
  ```

- **TL-T1026-07** (`docs/wiki/mcp-servers.md:216`). I counted the vendor's list on 2026-12-24 and got the same numbers: 25 with five critical, 6, and none for the two new versions. But the OSV and GitHub Advisory databases have none of them, so a reader who checks there will not believe the sentence. "In the range of" and "a program of its own" are also hard to read. **Text,** in place of the sentence "Change the version at once: ...":

  ```text
  Change the version at once: 25 published advisories apply to `mcp-server-git` 2026.10.10, the last one that we shipped, five of them critical (a repository can make the server run a program that the repository names), and six to `@modelcontextprotocol/server-filesystem` 2.4.0. They are in [the vendor's list](https://github.com/modelcontextprotocol/servers/security/advisories); the OSV and GitHub Advisory databases did not have them on 2026-12-24.
  ```

- **TL-T1026-08** (process). The task for this review gives the class as "standard". That is a tier of a task brief, not a class of ADR-018. Its § 2 names `scripts/`, `implementation/PREREQUISITES.md` and `docs/wiki/mcp-servers.md`, so the class is security-relevant: this review and one of the Security Engineer before the merge. Addendum 7 already lets the security gate read the changes. **Fix:** one line in the plan.
- **TL-T1026-09** (`scripts/install.sh:1311`). The list of names that `--update` keeps in `.github/` lacks usual ones: `actions/`, `SECURITY.md` and `renovate.json` were deleted (tried). This is old, and the README names exactly what is kept. **Fix:** a longer list, or a record of our own files as in `.codex/`.

## Security points for T1021, without a grade

The range touches security-sensitive code (the installer). All three points are old or limited by the help text, and I tried S-1 and S-3 with both installers.

- **S-1. A private folder in `docs/` is opened.** With `rsync` a plain run changes `docs/` and our six folders in it from mode 0700 to that of the clone, usually 0755. `--update` does it too, except for `docs/` and `docs/tasks/`. Other users of the computer can then read a file with mode 0644 in them. The files keep their mode, and without `rsync` the folders do too. Possible fix: use the way without `rsync` for `docs/` everywhere; it is only ten files.
- **S-2. The name of the copy is checked first and written later** (`scripts/install.sh:1716-1723`). Someone who can write into the project at that moment could put a link there. The help text warns of such folders in general. `scripts/merge-task-docs.py` has a safe way (`_publish_new`).
- **S-3. A colon in a relative target:** with `--target a:b`, `rsync` takes `a` for another computer and calls `ssh`. The run stops after `AGENTS.md` was replaced. `./a:b` works.

**OWASP checklist** (skill `code-review`): A01 S-1; A02 not applicable; A03 none, every name is passed as one argument (special names tried), but see S-3; A04 S-2; A05 none; A06 the advice on the two old servers is right (TL-T1026-07); A07 none, the text on the GitLab groups matches the code; A08 none, no link was followed; A09 none, the notes hold paths and no content; A10 S-3.

## What I checked, and how

**1. The installer**

- **Same files as before:** new installs (all seven values of `--platform`), and `--update` and `--projections-only` from v13.0.0 (`claude-code`, `all`), each with and without `rsync`, old and new installer side by side. In all 22 cases the files, types and modes are the same. The messages are the same too, except for the size of the browser and five warnings of `cp` that are gone.
- **Links:** below `docs/` (to a file, to a folder, to nothing), at `docs/wiki`, and at the name of the copy. None was followed.
- **Names of the target:** a space, a line break, a dash at the start, `*[a]`, `%s`, `$HOME`, backticks, a backslash or a slash at the end. All right with and without `rsync`.
- **Missing permissions:** seven cases with both installers, with and without `rsync`. No text of the user is lost. In four of them the run stops part-way: `docs/` not writable and no `rsync`, `CLAUDE.md` not readable, `CLAUDE.md` not writable, `AGENTS.md` not writable. In the first three that is old; in the last one only the copy is new. When the cause is gone, a second run completes.
- **First lines:** a byte order mark, an empty first line, no line end and binary content give a copy. Our own file with Windows line ends gives none.

**2. The tests.** I put 21 single faults into copies of the installer. The new tests find 17. One is harmless (`cp` without `-p` gives the same mode), and three stay unseen (TL-T1026-04). The changed fixture is needed: with the old one three tests fail. It still finds its faults: four tests fail when `--projections-only` leaves out `AGENTS.md`, and four when it leaves out `CLAUDE.md`.

**3. The guides.** True, apart from the findings: `develop` is the default branch and `main` equals v13.0.0; the size of `AGENTS.md` for Codex (10,794 bytes); 18 commands; every quoted message, and the tests for the four new rows of the table; the Cline text (in `gitlab` and `playwright` only the versions changed since v13.0.0); the text on an own entry; both new rows in `docs/tracked-debt.md`. The text on `GITLAB_ALLOWED_GROUPS` matches the code: 2.2.5 uses the setting only in its web server with `GITLAB_MCP_OAUTH=true` (`build/index.js:11897-11911`), and both versions exit without `STREAMABLE_HTTP=true` (2.2.5 `:1357-1369`, 3.1.2 `:1007-1020`).

**4. The acceptance criteria**

| Criterion | Result |
|---|---|
| T1026: task rows and changes in the ten files stay | Yes (new tests; tried with files from 2020 and mode 0600) |
| T1026: same files in an empty project | Yes for all seven values of `--platform`, with and without `rsync` |
| T1026: own files saved byte for byte, none of an older release | Yes. The files of all 35 version tags that have an `implementation/AGENTS.md` give no copy (tried) |
| T1026: `--dry-run` writes nothing and names the copy; no link is followed | Yes (new tests, tried) |
| T1026: the copy has no more permissions | Yes (new test) |
| T1026: the tests pass | Yes: 411 tests in the 19 modules of the installer, 194 in five others that name it, and `test_function_size` (28 tests, 12 of them skipped: they need a JavaScript parser that I did not install) |
| T1027: every row done, no clone command for the development version | Every row is done, but one of them with the wrong advice (TL-T1026-01). No such clone command is left in a living guide (`git grep`) |
| T1027: the tests and checks pass | Yes: `test_link_integrity`, `test_mcp_package_pins`, `test_gitlab_token_handling`, `test_verify_release_docs`; `sync.mjs --check`, `generate-registry.py --check`, `validate-tasks.py` |

The constraints of both briefs are kept: T1026 changed one script and two test files, T1027 no derived folder and no published release document.

**5. The wording.** Short and plain. Three places lead a reader wrong or can be taken for more than they say: TL-T1026-01, -02 and -07.

## What I did not check

- The full suite and the golden suite. `tests/golden/held-out/` was not opened.
- macOS, BSD or BusyBox tools, Windows, and a disk that is really full (only a size limit).
- A running assistant or MCP server. The GitLab statements are read in the code, not run.
- The size of the browser (T1019 measured it), and the vendor pages of Codex and Antigravity.
- The pipeline of the branch.
- The release document, except MI-9 and the release parser on my text for it (the same 13 pending lines as before).

## VERDICT: FAIL

- **Reviewed:** `0585f367` against `docs/tasks/task-T1026.md`, `docs/tasks/task-T1027.md` and `docs/plans/plan-241-release-v14.md` (Addendum 7); also read: `docs/artifacts/qa-gate-release-v14-v1.md`, `docs/artifacts/tech-lead-release-v14-v1.md`.
- **Decision IDs:** ADR-018 (review class), ADR-019 (D6, the folders of Codex and Antigravity).
- **Blocking issue:** TL-T1026-01. Owner: the author of T1027, and release-manager for MI-9. Due: before the tag.
- **Merge permitted:** No, until TL-T1026-01 is corrected and checked. This review merges nothing. The tag and the release need the user's approval.
- **Reviewed by:** Tech Lead. **Review mode:** read-only (no modifications made to source).

[VERDICT] gate=code-review | result=FAIL | reviewer=tech-lead | artifact_ref=tech-lead-t1026-t1027-v1.md | date=2026-12-24
