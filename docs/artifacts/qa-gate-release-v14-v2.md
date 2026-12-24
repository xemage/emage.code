# Artifact: qa-gate-release-v14-v2.md

> Immutable once produced; revisions bump `<N>`.

## Metadata

- **Executor**: qa-engineer, worktree `agent/qa-engineer/T1019-v2`. The trials ran in one fresh folder below `/tmp/claude-1000/`, which is removed after this commit. Only this artifact was written to the repository.
- **Gate**: integration (T1019, second check). **Date**: 2026-12-24.
- **Target**: `release/v14.0.0` at `03e0f6b2`, with three texts that change after that commit (§ 4).
- **Based on**: `docs/artifacts/qa-gate-release-v14-v1.md` (version 1, on `6c333609`); `docs/tasks/task-T1019.md`; `docs/plans/plan-241-release-v14.md` with nine addenda; `docs/releases/v14.0.0.md` and `docs/wiki/quick-start.md` at the target; `docs/artifacts/tech-lead-t1026-t1027-v1.md` and `docs/artifacts/tech-lead-t1026-t1027-v2.md`; `docs/tracked-debt.md`.
- **How it ran**: each installer run had an empty environment, a temporary home folder, `timeout 300` and `ulimit -v 4000000`. No assistant, no MCP server and no `docker` command was started, apart from what the test modules do by themselves. No job log was read, and `tests/golden/held-out/` was not opened.

## Gate Verdict: Integration, release v14.0.0

**Gate:** integration
**Executor:** qa-engineer
**Date:** 2026-12-24
**Target:** release v14.0.0, commit `03e0f6b2` with the three texts of § 4

### Verdict: CONDITIONAL_PASS

The FAIL of version 1 is lifted. MI-9 no longer destroys data: in 196 of 196 trials with two installs one after the other, every file in `docs/` stayed as it was, the task lists included. The seven other findings of version 1 are closed or tracked.

The check found six more faults, two medium and four low. All six are sentences in the guides that are wrong or leave something out. QA-T1019-10 and -14 came in with the corrections. The other four were there before, and version 1 missed them. The trials show no new fault in the installer. In these places it behaves as that of v13.0.0 did, and it needs no change before the tag. § 2 has a replacement text for each finding, and the texts were tried.

**Why not PASS:** two medium findings are open. **Why not FAIL:** no High or Critical finding is open, and each open finding has a correction and an owner (`qa-engineer` definition, § Validation Gate Protocol, item 3; `validation-gates` § Verdict Rules).

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| QA-T1019-09 | medium | migration guide, data loss | Step 1 says that the update keeps the pull request templates. It deletes `.github/pull_request_template.md`, the name that GitHub itself uses. It also deletes files of the user in three folders that no guide names | Text T-1; T-7 as debt |
| QA-T1019-10 | medium | migration guide | MI-9 is right, but it does not say what its last run still takes from the user | Text T-2 |
| QA-T1019-11 | low | migration guide | Step 3 does not say that several assistants need one run each | Text T-3 |
| QA-T1019-12 | low | migration guide | The loop of MI-3 goes on after an error, and the error is easy to miss | Text T-4 |
| QA-T1019-13 | low | rollback | "the project is then the same as before the rollback" is wrong for files of the user | Text T-5 |
| QA-T1019-14 | low | quick start | The page does not say that `--projections-only` deletes files of the user as `--update` does | Text T-6 |

### Summary

v14.0.0 can be tagged when the conditions in § 7 are met. C1 matters most: its two texts keep a user from losing files.

## 1. The findings of version 1

| # | State | How it was checked |
|---|-------|--------------------|
| QA-T1019-01 (High): MI-9 emptied the task lists | **closed** | Tried (trials 1 and 6): MI-9 as now written, in projects with task rows, for four main assistants. All rows and all 17 files in `docs/` stay. Control: with the installer of `6c333609` the same check shows the loss, 3 of 3 |
| QA-T1019-02 (Medium): in Cline the old servers go on running | **closed** | Tried: the file of v13.0.0, changed by hand as step 4 and MI-1 say, equals the new file. Step 4, MI-1, MI-2, MI-10 and the Cline guide say the same. Cline was not started |
| QA-T1019-03 (Medium): the advice for `GITLAB_ALLOWED_GROUPS` stopped the server | **closed** | By reading: MI-2 and `PREREQUISITES.md` now say "remove it" and why. The code of 2.2.5 and 3.1.2 says the same |
| QA-T1019-04 (Medium): the clone command gave the development version | **closed** | Tried: `--branch v13.0.0` gives that release, `--branch main` the last release. No guide has the old command |
| QA-T1019-05 (Medium): an own `AGENTS.md` was replaced without a message | **closed** | Tried (trials 1 and 5): it is saved, the message names both files, and an earlier copy is never overwritten. The same holds for `CLAUDE.md` with Claude Code |
| QA-T1019-06 (Low): Cline has no `/new-project` | **closed** | By reading: the point "With Cline" under Install |
| QA-T1019-07 (Low): two commands were marked "not tried" | **closed** | By reading: the document says "tried on Linux"; the document, `PREREQUISITES.md` and the installer say about 720 MB |
| QA-T1019-08 (Low): two settings are called a token | **tracked** | The row in `docs/tracked-debt.md` is right. It is due with the next change of that script |

## 2. New findings

### QA-T1019-09 (Medium, P1): step 1 says that templates stay which the update deletes

- **Place:** `docs/releases/v14.0.0.md:66`.
- **Steps:** save a pull request template as `.github/pull_request_template.md`, the name in [GitHub's guide](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository). Update with `--platform github --update`.
- **Expected:** step 1 says that the update keeps "the issue and pull request templates". **Actual:** exit 0, the file is gone, and no message names it. The same happens to a single file `ISSUE_TEMPLATE.md` and to every template name in small letters (trial 3).
- **Also lost, and told nowhere:** files of the user in the folders `memory`, `security` and `handoff` in `implementation/runtime/` (trial 2).
- **Why Medium, although a file is deleted:** a template works on GitHub only after it is merged into the default branch (same guide), and step 1 tells the user to commit or copy the project first. So the file is in Git and can be brought back.
- **Not new:** v13.0.0 deletes the same files. The sample files of version 1 had their names in capital letters, so it did not show. README, Quick Start and implementation guide give the exact names. The help text and the warning of the installer (`scripts/install.sh:51` and `:1500`) make the same mistake as step 1.
- **Fix, text T-1.** In step 1, replace everything after "commit it or make a copy." by:

  ```text
  As before, the update replaces the folder of the assistant that you update (`.github/`, `.opencode/`, `.claude/`, or `.cline/` and `.clinerules/`), the folders `memory`, `security` and `handoff` in `implementation/runtime/`, and the files `AGENTS.md` and, for Claude Code, `CLAUDE.md`. Files and lines of your own in them are lost, so take them back from your commit or copy afterwards. The update keeps your files in `docs/` (in the task lists every task with an id such as `T001`), your own MCP servers, `.claude/settings.json` and `.claude/settings.local.json`. In `.github/` it keeps `workflows/`, `ISSUE_TEMPLATE/`, `PULL_REQUEST_TEMPLATE/`, `PULL_REQUEST_TEMPLATE.md`, `CODEOWNERS`, `dependabot.yml`, `FUNDING.yml` and `copilot-instructions.md`, but only with exactly these names: `pull_request_template.md` in small letters and a single file `ISSUE_TEMPLATE.md` are deleted.
  ```

- **Fix later, text T-7.** The installer part is low and belongs to a row that exists. In `docs/tracked-debt.md`, row TL-T1026-09, replace the first sentence by:

  ```text
  `--update` and `--projections-only` delete usual files of a project in `.github/`: `actions/`, `SECURITY.md`, `renovate.json`, `pull_request_template.md` in small letters and a single `ISSUE_TEMPLATE.md` (tried; old, and the README names exactly what is kept). The help text and the warning of the installer say that issue and pull request templates stay, and neither names the folders `memory`, `security` and `handoff` in `implementation/runtime/`, which `--update` replaces (QA-T1019-09).
  ```

### QA-T1019-10 (Medium, P1): MI-9 does not say what is still lost

- **Place:** `docs/releases/v14.0.0.md:161`; the same gap in one sentence of `docs/wiki/codex-setup.md:20` and `docs/wiki/antigravity-setup.md:20`.
- **What a reader understands:** "With `--update` this last run would again delete files of your own." So without `--update` nothing is lost.
- **What happens** (trials 6, 14 and 15): a file at the same path as one of ours is replaced, a command of the user with the name `prepare-release` is deleted, and lines that the user added to `AGENTS.md` are gone, all without a message. With Claude Code the lines in `CLAUDE.md` are gone too; there a note says so.
- **Also missing:** "commit first", a command to copy (the one in step 3 ends with `--update`), and that the installer may stop as in MI-3.
- **Why Medium:** the loss is silent, but the section Install and the Quick Start name it. MI-9 does not send the reader there.
- **Fix, text T-2.** In MI-9, replace everything from "Otherwise, after steps 1 to 3," to "The following points come from the vendors' pages:" by:

  ````text
  Otherwise do steps 1 to 4 first and commit the result. Then run the installer **without `--update`** for each new assistant, and at the end once more for your main assistant, because `AGENTS.md` names the folders of the assistant that was installed last. For example, to add Codex to a project with Claude Code:

  ```bash
  scripts/install.sh --target <your-project> --platform codex
  scripts/install.sh --target <your-project> --platform claude-code
  ```

  With `--update` the last run would again delete files of your own, for example in `.claude/`. Without it they stay, with three exceptions: a file at the same path as one of ours, for example `.claude/skills/code-review/SKILL.md`, is replaced without a message; a command of your own with the name `prepare-release` is deleted; and lines that you added to `AGENTS.md`, for Claude Code also to `CLAUDE.md`, are lost. If the installer stops, see the reasons in MI-3. MI-3 also says which new files to commit.

  The following points come from the vendors' pages:
  ````

  In both setup guides, after "for example in `.claude/`.", add:

  ```text
  Without it they stay, but a file at the same path as one of ours is replaced, a command of your own with the name `prepare-release` is deleted, and lines that you added to `AGENTS.md`, for Claude Code also to `CLAUDE.md`, are lost.
  ```

### QA-T1019-11 (Low, P2): several assistants in one project

- **Place:** `docs/releases/v14.0.0.md:68-73` (step 3).
- **Tried:** a project of v13.0.0 with GitHub Copilot and Claude Code, step 3 once with `claude-code`. Exit 0. The file of GitHub Copilot still names `gitlab` 2.2.5 and `playwright` 0.0.83, although the installer's warning says that `.github` is replaced (TD-T1027-01).
- **Fix, text T-3.** After the code block of step 3, indented like it, add:

  ```text
  If you use several assistants, run the last command once for each of them, your main assistant last (the loop in MI-3 does this). A run updates only the assistant that you name, even if a warning names other folders.
  ```

### QA-T1019-12 (Low, P2): the loop of MI-3 goes on after an error

- **Place:** `docs/releases/v14.0.0.md:128-132`.
- **Tried:** the loop in a project where the first platform stops with an error (`.vscode/mcp.json` with a comment). The loop ends with exit 0. The error is 1 of 122 lines, and that platform stays at v13.0.0. With `|| break` the loop ends at the error.
- **Fix, text T-4.** Replace the command in the loop by the first line, and add the second line after the code block:

  ```text
    scripts/install.sh --target <your-project> --platform "$p" --update || break
  ```

  ```text
  The loop ends at the first error. Correct the reason and run the whole loop again.
  ```

### QA-T1019-13 (Low, P2): after a rollback and a new update, files of the user are missing

- **Place:** `docs/releases/v14.0.0.md:305`.
- **Tried** (trials 6 and 16): our files, the servers, the settings and `docs/` are the same as before the rollback. Files and lines of the user in the places of step 1 are gone.
- **Fix, text T-5.** Replace the last sentence by:

  ```text
  If you followed point 2, the project is then the same as before the rollback, except for files and lines of your own in the places that step 1 names: the rollback and the new update remove them. Take them back from your commit or copy.
  ```

### QA-T1019-14 (Low, P2): `--projections-only` in the Quick Start

- **Place:** `docs/wiki/quick-start.md:29` and `:55`.
- **Tried** (trial 12): the page promises that files of the user stay "in an install without `--update`". `--projections-only` also runs without `--update`, but it deletes them in the folders of the assistants.
- **Fix, text T-6.** Before "`--projections-only` cannot be combined with `--update`," add:

  ```text
  Like `--update`, this command replaces the folders of the assistants and deletes files of your own in them, except those that `--update` keeps.
  ```

## 3. MI-9, the independent check

The tech lead wrote this paragraph. QA checked it with projects of its own.

| Question | Answer |
|----------|--------|
| Is it right? | **Yes.** Each of the four main assistants with each of the five others as the new one, with and without `rsync`: 40 of 40 end with exit 0, keep `docs/`, the settings and the own servers, and leave the `AGENTS.md` of the main assistant |
| Is it complete? | **No:** QA-T1019-10 |
| Is it clear? | **Mostly.** The order and the reason are clear. The command has to be put together from step 3, where it ends with `--update` |
| The four points below it | They agree with the two setup guides. "Ten of the twelve MCP servers", without `hindsight` and `cwso`, was checked in the installed files. No assistant was started |

## 4. The three texts that change after `03e0f6b2`

The security engineer asked for them. They reached QA through the coordinator; the review itself was not on the branch. The verdict covers them.

1. **Known Issues, closed folders (K-14): right** (tried: with `rsync`, a run without `--update` opens `docs/` and the folders of the assistants, without a message) **and clear.** But it stands in the point "Do not run the installer as root", which most users skip. A point of its own is better (optional, tried as T-8 below).
2. **Rollback Plan, Cline keeps the two new versions: right** (by reading: Cline's entries for these two servers differ only in the version number) **and clear.**
3. **Quick Start, `.gitignore`: right** (tried: Git shows the copy although the original is ignored) **and clear.** An example that also covers later copies helps (optional, T-9 below).

T-8, in place of the added sentence, after the point about root:

```text
- **A folder that you closed to other users may be open after a run.** If you have closed a folder such as `docs/` to other users (mode 0700), check it after each run: with `rsync` the installer opens it again. (K-14; SEC-T1026-01)
```

T-9, in place of the added sentence:

```text
If Git ignores your own file, add the copy to `.gitignore` too, for example `CLAUDE.md.before-emage-code*`, because it has another name
```

## 5. What was tried

**What changed since version 1:** 15 files outside plans, tasks and artifacts: `scripts/install.sh`, two test modules, and twelve documents. No file that a project receives changed. This touches the new install, the update, the Migration Guide, the rollback and the release scripts, so all of them ran again. It does not touch the golden modules, the scorecard and the scripts that merge the MCP files.

**The sample project** has 81 files of the user in every folder that an install touches and in the root, an own `AGENTS.md` and `CLAUDE.md`, six configurations with an own server and an own key, task rows, and a change in each of the ten files that we install in `docs/`. Each trial runs `scripts/install.sh --target <project> --platform <name>` of this commit with the options that the row names; v13.0.0 was installed with its own installer.

| # | Trial | Exit | Result |
|---|-------|------|--------|
| 1 | A second install for the same assistant, another one and `all`: all 49 pairs, with and without `rsync`; once with the user's files there before the first run, once with changes made between the runs | 0 | 196 of 196 as the Quick Start says. A file at our path is replaced without a message (known, TL-T1026-02) |
| 2 | The same with `--update` in the second run, 98 projects | 0 | As the Quick Start says, except the three folders of QA-T1019-09. `docs/`, settings and own servers stay |
| 3 | 17 names in `.github/`, with `--update` and `--projections-only` | 0 | QA-T1019-09 |
| 4 | A file, folder or link of the user in the place of one of ours, 30 cases | 1 where it stops | In `docs/` the installer now stops before it writes; v13.0.0 replaced a file `docs/tasks`. The rest is as in v13.0.0: a file named `.claude`, `.clinerules`, `.vscode` or `implementation` stops it half-way, and nothing is lost. In 3 of the 30 cases a link or a file in `.claude/` is replaced without a message, for example a link `.claude/skills`; the folder behind the link stays (TL-T1026-02) |
| 5 | Copies, `--dry-run`, file modes with `umask 0000` | 0 | `.2`, `.3` and so on; `--dry-run` writes nothing; no installed file is writable for others |
| 6 | The Migration Guide word for word, with MI-1, MI-2, MI-9 and the rollback: four assistants, with and without `rsync` | 0 | Table below |
| 7 | MI-1 and MI-2, other cases: forgotten settings, old flags, no record of the installer | 0 | As written |
| 8 | MI-3: `all`, eight reasons to stop, the loop | 0; 1 at a stop | As written: the messages are quoted right and nothing is written at a stop. QA-T1019-12 for the loop |
| 9 | New install, six platforms and `all` | 0 | 138, 138, 139, 92, 140, 139 and 492 files, byte for byte the same as in version 1 |
| 10 | Update from v13.0.0: four assistants and `all`, with and without `rsync` | 0 | The same as in version 1. A second update changes nothing. Only the two templates of MI-7 differ from a new install |
| 11 | Step 3 and the rollback in a real clone, with `git fetch --tags && git checkout` (the commit in place of the tag) | 0 | The same result |
| 12 | Slips: `--update` forgotten in step 3; a wrong platform name; `--projections-only` | 0; 1 for a wrong name | In this order: no harm; it stops and writes nothing; QA-T1019-14 |
| 13 | MI-11, all cases | 1; 0 for the skill trap | As written |
| 14 | MI-9 with text T-2, 20 pairs, with and without `rsync` | 0 | 40 of 40: lost is only what T-2 names |
| 15 | MI-9 with own lines in `AGENTS.md` and `CLAUDE.md`, 16 cases | 0 | Lost in all 16, as T-2 says |
| 16 | Rollback and forward again with own files and own lines, 8 cases | 0 | Lost only in the places that T-1 names |
| 17 | Odd folder names, a relative path, the name of the copy already taken, files that cannot be read or written | 0; 1 where it stops | No file of the user is lost |
| 18 | A second install without `--update` with the installers of v5.0.0 to v13.0.0 | 0 | Every release from v6.0.1 on empties the task lists, so the last point of the Highlights is right |

**The Migration Guide, word for word (trial 6).** The differences from the guide, and the steps that a reader can misunderstand, are QA-T1019-09 to -13. There are no others. Files of the user that are gone, of 81:

| Step | GitHub Copilot | Opencode | Claude Code | Cline |
|------|----------------|----------|-------------|-------|
| Step 3, in the assistant's folder, as step 1 says | 12 | 10 | 12 | 6 |
| Step 3, in `implementation/runtime/` (QA-T1019-09) | 3 | 3 | 3 | 3 |
| MI-9, last run without `--update` (QA-T1019-10) | 5 | 4 | 5 | 2 |
| Rollback and forward again (QA-T1019-13) | 10 | 9 | 10 | 7 |

Everything else was as written for all four assistants. The task rows, the 17 files in `docs/`, the own servers, `readonly`, the toolsets and `GITLAB_DENIED_TOOLS_REGEX` stay. The copies `filesystem-mine` and `git-mine` and Opencode's `deny` lines stay. The rollback brings back the old servers and `modify`, and the 129 files of Codex and Antigravity stay. For Cline the change by hand was tried on the file, not in Cline.

| Check | Command | Exit | Result |
|-------|---------|------|--------|
| 26 test modules on the installer, the merge scripts and the documents | `python3 -m unittest tests.functional.<module>`, one by one | 0 | 831 tests, no failure, none skipped |
| Release document | `verify-release-docs.py --tag v14.0.0` | 1 | Only the 13 pending lines |
| Version; generator; registry; task list | `check-version-consistency.py`; `sync.mjs --check`; `generate-registry.py --check`; `validate-tasks.py` | 0 | No difference |
| Pipeline of `03e0f6b2` (status only) | GitLab API, 3241663542 | - | success, 7 of 7 jobs |
| All texts of § 2 and § 4 in a copy of the tree | the same checks and 15 modules that read documents | 0; 1 for the release document | 746 tests, no failure; only the 13 pending lines. The release document then has about 43,000 bytes (v13.0.0: 54,344) |

Facts in the document that were compared with their source again: the advisories of `git` and `filesystem` and the versions that fix them (vendor's list), the numbers of agents, skills, commands and servers, the line numbers in MI-12, and the links to files of this release. All are right.

## 6. For the security gate (T1021), without a grade

- **From QA-T1019-11:** in a project with several assistants, one run leaves the others at `gitlab` 2.2.5 and `playwright` 0.0.83, the versions with the flaws that MI-2 and MI-10 name. The installer's warning suggests that they were updated (TD-T1027-01).

## 7. Conditions

- [ ] **C1 (QA-T1019-09 and -10):** texts T-1 and T-2. Owner: release-manager for the release document, orchestrator for the two setup guides. Due before the release verdict (T1022).
- [ ] **C2 (QA-T1019-11 to -14):** texts T-3 to T-6, best in the same commit. A text that is not taken becomes a row in `docs/tracked-debt.md`. Owner: release-manager for the release document, orchestrator for the Quick Start. Due before the release verdict.
- [ ] **C3 (QA-T1019-09):** text T-7 in the debt list. Owner: orchestrator for the row, devops-engineer for the installer at its next change. The row is due before the release verdict.
- [ ] **C4 (C2 of version 1):** the full suite and the pipeline are green on the final commit. Owner: orchestrator. Due before the merge.
- [ ] **C5 (C3 of version 1; K-32, QA-T818-04):** the test tag `v14.0.0-gate.1` is deleted on the remote and locally. (Today there is none.) Owner: orchestrator, with the user. Due before the push of `v14.0.0`.

**No third check by QA is needed** if the texts are taken as they are: a comparison with this artifact is enough. If `scripts/install.sh` or a file that it installs changes, trials 1, 2, 9 and 10 run again.

## 8. Test report

| Metric | Value |
|--------|-------|
| Total tests | 831 in 26 modules; the full suite ran in the pipeline |
| Passed / failed / skipped | 831 / 0 / 0 |
| Line, branch and critical path coverage | not measured; `tests/run.py` has no such option |

| Point of the brief, "The check on the corrected commit" | Where | Status |
|---|---|---|
| 1. What changed, and which results it touches | § 5 | done |
| 2. MI-9 in a project with task rows, also without `--update` | § 1, § 3 | PASS; the text has a gap (QA-T1019-10) |
| 3. An own `AGENTS.md` and `CLAUDE.md` in a first install | § 1, trials 1 and 5 | PASS |
| 4. New install and update from v13.0.0, compared with version 1 | trials 9 and 10 | PASS |
| 5. The other corrected steps of the Migration Guide | § 1, trials 6 to 8 and 13 | PASS, with QA-T1019-09 and -11 to -13 |
| 6. Release document and pipeline | § 5 | PASS |

| Acceptance criterion | Status |
|---|---|
| Every check has its command, exit code and result; every point has a row | met |
| Verdict; findings with severity, place, proof and fix; conditions with owner and due point | met |
| Security is named without a grade and goes to T1021 | met |
| What was not checked is listed | met, below |

## VERDICT: CONDITIONAL_PASS

### Justification

The High finding of version 1 is closed by trial, and no High or Critical finding is open. Two medium and four low findings are open. All are texts, each has a replacement that was tried, an owner and a due point.

### Conditions

C1 to C5 in § 7.

## Not checked

- No assistant and no MCP server was started. What the document says about their behaviour was compared with vendor pages or package code at most.
- The full suite, the golden modules and the scorecard did not run here on this commit. The coordinator runs the full suite.
- Cline's own configuration in a running Cline.
- macOS, Windows and an install as root.
- The tag itself: `git checkout v14.0.0`, `git clone --branch v14.0.0` and the links to `blob/v14.0.0`.
- Not repeated, because their code did not change: the stop for a Python older than 3.11, MI-4, MI-6, MI-8, MI-10, MI-13, the Codex part of MI-2, and the browser commands. Version 1 has their results.
- Test coverage. The grading of security findings, which is T1021.
