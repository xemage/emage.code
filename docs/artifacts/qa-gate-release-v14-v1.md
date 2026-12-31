# Artifact: qa-gate-release-v14-v1.md

> Immutable once produced; revisions bump `<N>`.

## Metadata

- **Executor**: qa-engineer, worktree `agent/qa-engineer/T1019`. Test projects, a clone that was switched between the versions, the package archives (read as text only) and a virtual environment for the release parser were in one fresh directory below `/tmp/claude-1000/`, called `<D>` here, which is removed after this commit. Only this artifact was written to the repository.
- **Gate**: integration (T1019). **Date**: 2026-12-23.
- **Target**: `release/v14.0.0` at `6c333609` (`docs(plan-241): accept markers and release document, start the gates`), the head of the branch on the remote at gate time. A later commit was not run.
- **Based on**: `docs/tasks/task-T1019.md`; `docs/plans/plan-241-release-v14.md` with six addenda; `docs/releases/v14.0.0.md` at the target; `docs/artifacts/release-next-audit-v3.md`; `docs/tracked-debt.md`; form: `docs/artifacts/qa-gate-release-v13-v1.md`.
- **Credentials**: every install, update and rollback ran with an empty environment (`env -i`), a temporary home folder, `timeout 300` and `ulimit -v 4000000`. The golden modules and the scorecard ran with the token variables unset. The full suite ran in the session environment, as in the last gate; no value was read or printed. No MCP server and no assistant was started, apart from what the test suite does by itself; no `docker` command was run, no job log was read, `tests/golden/held-out/` was not opened.
- **One refused command**: a safety check of the assistant refused a test script before it ran, because it held `rm -f` with a variable path. It was not repeated. The tests were built without deletions instead.

## Gate Verdict: Integration, release v14.0.0

**Gate:** integration
**Executor:** qa-engineer
**Date:** 2026-12-23
**Target:** release v14.0.0, commit `6c333609`

### Verdict: FAIL

One step of the Migration Guide destroys data. MI-9 says "Run the installer with `--platform codex` or `--platform antigravity`". It does not say that a project that already has emage.code needs `--update`. Without `--update` the installer replaces both task lists of the project by empty ones, without a message and without a backup (QA-T1019-01, High).

Nearly everything else works as the document says: the tests, the release scripts, the pipeline, every new install, all five updates from v13.0.0, the four cases of this release, and the rollback. Seven more findings are text errors or small faults of the installer (four Medium, three Low).

**Why not CONDITIONAL_PASS:** the `qa-engineer` definition (§ Validation Gate Protocol, item 3) allows it only with medium and low findings, and `validation-gates` § Verdict Rules takes the strictest of all criteria that apply.

**What turns the verdict:** the text of MI-9 is corrected (the replacement below was tested), followed by the short re-check in § Blocker. No code change and no second local run of the full suite are needed for that.

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| QA-T1019-01 | high | migration guide, data loss | MI-9 followed in an existing project empties both task lists | Correct MI-9 and the two setup guides (text R-1) |
| QA-T1019-02 | medium | migration guide | MI-2 and MI-10: on Cline the update does not bring the new `gitlab` and `playwright` versions, and the document says it does | Text R-2 |
| QA-T1019-03 | medium | migration guide | MI-2: the replacement given for `GITLAB_ALLOWED_GROUPS` stops the server from starting | Text R-3 |
| QA-T1019-04 | medium | install | The clone command gives the development version, not v14.0.0 | Text R-4 |
| QA-T1019-05 | medium | install | A first install replaces the project's own `AGENTS.md` without a message | Text R-5; a note in the installer later |
| QA-T1019-06 | low | install | "To start" names a command that Cline does not have | Text R-6 |
| QA-T1019-07 | low | migration guide, rollback | Two browser commands are marked "not tried"; both work | Text R-7 |
| QA-T1019-08 | low | installer | False alarm: two GitLab settings that hold no secret are reported as a token to revoke | Debt |

Details, proof and replacement texts are in § Findings in detail.

### Summary

v14.0.0 must not be tagged from `6c333609`. The program part of the release is sound. The blocker is one paragraph of text.

## Checks

### 1. Tests

| Check | Command | Exit | Result |
|---|---|---|---|
| CI JavaScript packages | `npm ci --ignore-scripts --prefix ci/js` | 0 | 0 vulnerabilities |
| Full suite | `CI=true timeout 2700 python3 tests/run.py -v` | 0 | `Ran 3297 tests in 1550.700s`, `OK (skipped=24)`, no `FAIL:` or `ERROR:` line; `git status` clean afterwards |
| Golden modules | `python3 -m unittest` over the ten `tests.functional.test_golden_*` modules and `test_scorecard_artifact_no_drift` | 0 | `Ran 173 tests`, `OK` |
| Scorecard | `python3 scripts/scorecard.py --check` | 0 | 34 cases, 30 pass, 0 regressions; the four others are the known failures of K-2 |

The numbers equal those of `develop` (3297, 24 skipped), so there is no difference to explain. The skips: 17 need a running CWSO server, 5 are switched on by an `EMAGE_MEMORY_*` variable because they take long, 1 needs the program `pip-audit`, 1 needs `PLAYWRIGHT_CORE_BUNDLE`. `-v` only prints the reasons.

### 2. Release scripts

| Check | Command | Exit | Result |
|---|---|---|---|
| Release parser (item 16) | `pip install --require-hashes --only-binary=:all: -r ci/requirements-release.txt` in `<D>/venv` | 0 | `markdown-it-py` 4.2.0 |
| Release document | `<D>/venv/bin/python scripts/verify-release-docs.py --tag v14.0.0` | 1 | 13 lines, every one "still pending": 5 gate verdicts, 8 fields of the release verdict. No other line |
| Version (item 20) | `python3 scripts/check-version-consistency.py` | 0 | canonical version v14.0.0, PASS |
| Drift | `python3 scripts/check-main-develop-drift.py` | 0 | `main=v13.0.0 develop=v13.0.0 releases_behind=0`, PASS. It says nothing about v14.0.0 before the merge |
| Generator | `node implementation/scripts/sync.mjs --root implementation --check` | 0 | no drift across 440 files |
| Registry | `python3 implementation/scripts/generate-registry.py --check` | 0 | up to date |
| Maturity | `python3 implementation/scripts/check-maturity.py` | 0 | 80 components, 0 failing; the numbers equal K-1 |
| Task list | `python3 docs/tasks/validate-tasks.py` | 0 | PASS (4 active, 814 completed) |
| Hash pins (item 19) | `python3 -m unittest tests.functional.test_ci_hash_pins` | 0 | 186 tests OK |
| Age of the MCP pins (item 50) | `audit-mcp-pins.py age` | 0 | the youngest is `@playwright/mcp` 0.0.87 with 12 days; none is younger than 7 |
| Audit of the MCP pins (item 50) | `audit-mcp-pins.py audit --audit-level low` | 0 | no finding; it asks for a reading by hand for `server-memory`, which K-51 covers |

Remote at gate time: `develop` `b91e1ac9`, `main` `6de28ab2`, `release/v14.0.0` `6c333609`, no `v14` tag and no `gate` tag. The drift check was simulated in memory with the coming tags: without a test tag it passes at every step of the release. With `v14.0.0-gate.1` still there it fails between the two merges, and the changelog would start from the test tag (K-32, QA-T818-04).

### 3. CI on the release commit

GitLab API, status only: pipeline `3241071075` (`release/v14.0.0`, push, sha `6c333609`) is **success**. All seven jobs passed: `ca-chain-check-node` and `ca-chain-check-python` (item 35), `markdown-links`, `unit-tests`, `sync-no-diff`, `validation-super-gate`, `verify-knowledge-drift`.

### 4. New install

`bash scripts/install.sh --target <new project> --platform <name>`: exit 0 and nothing on stderr, eight times.

| Platform | Files | MCP servers |
|---|---|---|
| `github` | 138 | 8 |
| `opencode` | 138 | 12 |
| `claude-code` | 139 | 12, each with `"alwaysLoad": false` |
| `cline` | 92, without commands | 12 |
| `codex` | 140 | 10 |
| `antigravity` | 139 | 10 |
| `all`, and without `--platform` | 492, both identical | as above |

`gitlab` is 3.1.2 and `playwright` 0.0.87 everywhere. None of the four removed servers is there. Each project has 28 agents and 27 skills where the platform supports them, 18 commands (45 skills in `.agents/skills`, 18 of them `emage-*`), and no `/prepare-release`. The steps for the Python servers that the installer prints were followed in a new project: both `pip install` commands exit 0, the third was resolved with `--dry-run`, exit 0.

### 5. Update from v13.0.0

Installer of tag `v13.0.0`, commit, then this tree with `--update`.

| Platform | Exit | Changed | Second update | Against a new install |
|---|---|---|---|---|
| `github` | 0 | 29 modified, 1 deleted (`.github/hooks/post-edit-reminder.json`) | no change | only the two templates of MI-7 differ |
| `opencode` | 0 | 52 modified | no change | same |
| `claude-code` | 0 | 35 modified | no change | same |
| `cline` | 0 | 14 modified | no change | same |
| `all` | 0 | 129 added, 127 modified, 1 deleted | no change | same |

Step 3 was also followed as written, in one clone, with a project path that holds a space and with own files in every place that step 1 names. What step 1 says is kept was kept, the rest was lost as announced. The tag does not exist yet, so the commit was checked out in its place. Task rows stay with every command that the guide gives with `--update`: `all`, the loop of MI-3, the rollback and forward again.

### 6. The Migration Guide, followed word for word

| Step | What was run | Result |
|---|---|---|
| MI-1 | 16 cases: 4 assistants, with and without the installer's record, entry unchanged and edited; the clean-up command for each name; copies with an own name; the `deny` line on Opencode | as written. The two rules for Opencode were compared with the vendor's documentation of 1.18.35 |
| MI-2 | the old settings and flags, `readonly`, the pattern for three tools, the moved Codex table | as written, except QA-T1019-02 and QA-T1019-03. That the server refuses the old settings was read in its code (`build/removed-config.js`) |
| MI-3 | the three refusals, the loop, 91 and 38 new files | as written. The loop creates no `.agents/` and no `.codex/`, and `AGENTS.md` equals that of the last platform |
| MI-4 | Python 3.10.20 with every platform | as written: `all`, no `--platform` and `codex` are refused, nothing is written; the other five work |
| MI-5 | the list of 13 and 5 commands; `alwaysLoad` set to `true`, then an update; the JSON of the example | as written. Nothing was tried in Claude Code |
| MI-6 | the installed files | as written |
| MI-7 | both `cp` commands | exit 0; the project then equals a new install |
| MI-8 | the installed files | the rule is in the skill `validation-gates` and in the agent `orchestrator` |
| MI-9 | `--platform codex` and `--platform antigravity` in an existing project | **QA-T1019-01** |
| MI-10 | the command, with a temporary home folder | exit 0, Chrome for Testing 160.0.8195.19, 721 MB on disk; the old browser stays (QA-T1019-07) |
| MI-11 | a fork with each of the three cases, and the skill trap | exit 1 in v14.0.0, 0 in v13.0.0; each correction as written gives exit 0; the skill replaces the command without a message |
| MI-12 | the four new refusals of `check-git-ca-pin.sh`; the line numbers | exit 1 each, 0 without them; all eight line numbers are right |
| MI-13 | installs of Cursor (v8.0.0), Pi and Gemini CLI (v10.0.0), then an update | the old folders are unchanged; the messages name the documents that MI-12 lists. `BRAVE_MCP_ENABLED_TOOLS` was read in the code of the server |

### 7. The cases of this release

| Case | Result |
|---|---|
| GitLab read-only | 15 of 15 runs (five clients with a JSON file, three modes) keep `readonly` and print `kept your stricter value for ...GITLAB_PERMISSION_MODE`. The installer of v13.0.0 writes `modify` in all four clients that it knows, without a message. On Codex a change inside the block is lost and a moved table stays, as MI-2 says |
| The four removed servers | with the record: removed, also when edited, with `pruned the retired generator server ...`. Without it: all stay, also at a second update, and the message names them |
| An own file in the way | `.agents/` or `.codex/`: exit 1 with `all`, without `--platform`, with `codex`, `antigravity` and `--dry-run`; nothing is written. After a new name for the file the install works and the file stays. Own settings and servers in `.codex/config.toml`, an own agent and an own skill with other names stay at a first install |
| Python older than 3.11 | see MI-4 |

### 8. Rollback and forward again

Installer of v13.0.0 with `--update` over v14.0.0 projects with own settings, for `github`, `opencode`, `claude-code`, `cline` and `all`: exit 0 each. The four servers, `gitlab` 2.2.5 and `playwright` 0.0.83 come back, `modify` is written without a message, and everything listed under "What stays" stays. After point 2 and a new update each project equals its state before the rollback. The command of point 3 exits 0 (674 MB).

### 9. Statements of the document compared with their source

Characters at the start of a session measured again (59,327 to 24,345 and 51,965 to 28,140); benchmark figures against `tb-delta-pilot-v2.md`; tokens against plan-240; K-1, K-20, K-23, K-41, K-48, K-49, K-50 and K-51 against their sources; every link and anchor resolves at the commit. All are right. `gitlab` 2.2.5 is in the range of 20 published advisories, 3.1.2 in none. (Three entries have a range without an upper end; the vendor names an older version as the fix.)

## Findings in detail

Severity scale: `Critical | High | Medium | Low`. The texts R-1 to R-7 were put into a copy of the tree. There `verify-release-docs.py` shows the same 13 pending lines and nothing else, nine test modules that read documents of the tree pass, and the document is still a third shorter than that of v13.0.0.

### QA-T1019-01 (High, P0): MI-9 empties the task lists of an existing project

- **Place:** `docs/releases/v14.0.0.md:157`; `docs/wiki/codex-setup.md:14-18` and `docs/wiki/antigravity-setup.md:14-18`, which MI-9 tells the user to read first and which show the command without `--update`. Cause: `scripts/install.sh:1642`, where `install_docs` copies its `docs/` over that of the project. Only `--update` merges the task lists.
- **Environment:** Linux, Python 3.12.3, `rsync` present. **Related:** TL-T1014-06 (one platform per run).
- **Steps:**
  1. Install v13.0.0 with `--platform claude-code`, add two rows to `docs/tasks/active-tasks.md` and one to `completed-tasks.md`, commit.
  2. Update to v14.0.0 with `--update`. The rows are still there.
  3. Follow MI-9: `bash scripts/install.sh --target <project> --platform codex`.
- **Expected:** Codex is added and the project keeps its data. **Actual:** exit 0, nothing on stderr, no line that names `docs/`, and both lists are empty. There is no `.bak` file.

| Command over a project with 2 and 1 task rows | Rows afterwards |
|---|---|
| `--platform codex` | 0 and 0 |
| `--platform antigravity`, `--platform all` (active list only) | 0, 0 |
| `--platform codex --update`, then `--platform antigravity --update` | 2 and 1 |

- **More that is lost:** own changes in the eight other files that the installer has under `docs/` (five `_template.md`, `validate-tasks.py`, `wiki/README.md`, `wiki/home.md`) and in `AGENTS.md`. `AGENTS.md` then names the folders of Codex or Antigravity, also for the main assistant. MI-3 says so for its loop, MI-9 does not.
- **Why High:** it is the only step for the two new assistants, the loss is silent, and rows that were not committed are gone. `validation-gates` § Severity Definitions names "data loss risk" under critical. The grade is one step lower, because a user who committed the project can bring the lists back, and because only those who add one of the two assistants are concerned. The verdict is FAIL with either grade.
- **Not new in the code:** the installer of v13.0.0 does the same. New is the step that leads a user there.
- **Fix now, text R-1.** In MI-9, replace the first paragraph by:

  ```text
  First read the setup guide, above all its section "Limits": [Codex](https://gitlab.com/em-age/emage.code/-/blob/v14.0.0/docs/wiki/codex-setup.md), [Antigravity](https://gitlab.com/em-age/emage.code/-/blob/v14.0.0/docs/wiki/antigravity-setup.md). Then repeat the last command of step 3 with `--platform codex` or `--platform antigravity`. **Do not leave out `--update`: without it the installer replaces your task lists in `docs/tasks/` by empty ones, without a message.** At the end run the command once more for your main assistant, because `AGENTS.md` names the folders of the last one. The following points come from the vendors' pages:
  ```

  In both setup guides, after the code block under "What is installed", add:

  ```text
  If the project already has emage.code for another assistant, add `--update`. Without it the installer replaces your task lists in `docs/tasks/` by empty ones, without a message.
  ```

  Tested: with `--update` for both platforms and then for Claude Code all rows stay, `.codex/` and `.agents/` equal those of `--platform all`, and `AGENTS.md` equals that of a new Claude Code install.
- **Fix later, code (P1, devops-engineer):** without `--update` the installer merges the two task lists as well, or stops and asks for `--update` when the project already has them. With a test that has task rows.

### QA-T1019-02 (Medium): on Cline the update does not bring the new servers

- **Place:** `docs/releases/v14.0.0.md:95` (MI-2) and MI-10.
- **Proof:** MI-2 says "The update installs the new version. You have work only if you added settings of your own". MI-1 and `docs/wiki/cline-setup.md:21-25` and `:64-80` say that Cline reads only its own configuration for all projects and that `.cline/mcp.json` is a file to copy from. The update of a Cline project changes 14 files, all in the project. So a Cline user without own settings reads that there is nothing to do and goes on with `gitlab` 2.2.5 and `playwright` 0.0.83.
- **Fix, text R-2.** In MI-2, replace the paragraph that begins with "An advisory is" by:

  ```text
  An advisory is a public notice about a security flaw. The update installs the new version, except in Cline. You have work only if you use Cline, if you added settings of your own to the `gitlab` entry, or if you want to limit the server. The settings are in the `env` part of the entry, which Opencode calls `environment`.

  **In Cline the old servers go on running until you change them by hand.** Open Cline's own configuration (see MI-1). In the `gitlab` entry replace `2.2.5` by `3.1.2`, and in the `playwright` entry `0.0.83` by `0.0.87` (not tried). Make every other change of MI-2 there, too.
  ```

  In MI-10, replace the last bullet by:

  ```text
  - If you use Cline, change `0.0.83` to `0.0.87` in Cline's own configuration, too (MI-2). If you have an entry `playwright-local` of your own, do the same there. An update does not touch it, and it would go on starting the old browser.
  ```

### QA-T1019-03 (Medium): the replacement for `GITLAB_ALLOWED_GROUPS` stops the server

- **Place:** `docs/releases/v14.0.0.md:102`. The same advice is in `implementation/PREREQUISITES.md:229`.
- **Proof (code of the packages, not run):** the row leads the user to set `GITLAB_OAUTH_ALLOWED_GROUPS` and `GITLAB_MCP_OAUTH=true`. The entry of emage.code is a local server without `STREAMABLE_HTTP`. Version 3.1.2 then logs `GITLAB_MCP_OAUTH=true requires STREAMABLE_HTTP=true` and ends (`build/index.js:1007-1020`); `build/config-validate.js:110-135` also asks for `MCP_SERVER_URL` and `GITLAB_OAUTH_APP_ID`. In 2.2.5 the group list was used only in the same mode (`build/index.js:1357-1370`, `:11897-11911`), so in this entry it had no effect.
- **Fix, text R-3.** Replace the row by:

  ```text
  | `GITLAB_ALLOWED_GROUPS` | None: remove it. In this entry it had no effect, because it works only on a server that several people reach over the web. Do not set `GITLAB_MCP_OAUTH` to `true` here: the server then does not start. To limit the server to some projects, use a token that reaches only these projects (read in the code; not tried) |
  ```

  `PREREQUISITES.md:229` as debt or in the same change.

### QA-T1019-04 (Medium): the clone command does not give v14.0.0

- **Place:** `docs/releases/v14.0.0.md:11-14`.
- **Proof:** `git ls-remote --symref` shows `refs/heads/develop` as the default branch, and a plain clone stands on `b91e1ac9`. On the day of the release both are the same. After the next merge a user who follows this page installs a state that was not released, and the installer prints no version. Today, for example, the same lines in the document of v13.0.0 give an installer that already knows `codex`.
- **Fix, text R-4.** Replace line 11 and line 14 by:

  ```text
  For a new project, clone this release and run its installer. Without `--branch v14.0.0` you get our development version instead.
  ```

  ```text
  git clone --branch v14.0.0 https://gitlab.com/em-age/emage.code.git
  ```

  The form was tried with `v13.0.0`. The old line is also in `README.md:98`, five pages of `docs/wiki/` and `docs/releases/_template.md:16`: debt.

### QA-T1019-05 (Medium): a first install replaces an own `AGENTS.md` without a message

- **Place:** `docs/releases/v14.0.0.md`, Install; `scripts/install.sh:1646` (`install_agents_doc`).
- **Proof:** a project with its own `AGENTS.md`, `--platform codex` or `claude-code`: exit 0, the content is gone, no message names the file. For `CLAUDE.md` the installer prints a note. v13.0.0 does the same. It matters more now: `AGENTS.md` is the file in which Codex users keep their own instructions, and the document says that the installer does not overwrite own files in `.agents/` and `.codex/`.
- **Fix, text R-5.** Add as the first bullet below the table under Install:

  ```text
  - **Use this command only in a project without emage.code.** If the project already has it, follow the Migration Guide: the command above empties the task lists in `docs/tasks/`. If the project has an `AGENTS.md` of its own, save it first: the installer replaces it without a message. For Claude Code it also replaces `CLAUDE.md`.
  ```

  In the code later: the same note as for `CLAUDE.md` (debt).

### QA-T1019-06 (Low): Cline has no `/new-project`

- **Place:** `docs/releases/v14.0.0.md:30`.
- **Proof:** a new install for Cline has no commands (`docs/wiki/cline-setup.md:32-40` says so), and Cline does not read the MCP file of the project.
- **Fix, text R-6.** After "in Antigravity `/emage-new-project`." add:

  ```text
  Cline has no commands and does not read the MCP file in your project: first copy the servers into Cline's own configuration ([Cline setup](https://gitlab.com/em-age/emage.code/-/blob/v14.0.0/docs/wiki/cline-setup.md)), then describe your idea in your own words.
  ```

### QA-T1019-07 (Low): two commands are marked "not tried"

- **Place:** `docs/releases/v14.0.0.md:166` and `:295`.
- **Proof:** both were run on Linux with a temporary home folder: exit 0, 721 MB (new) and 674 MB (old) on disk. The command also prints a framed warning about "your project's dependencies", which can be ignored.
- **Fix, text R-7.** Line 166: "(tried on Linux; the browser takes about 720 MB on disk)". Line 295: "(tried on Linux)". `scripts/install.sh:1935` still prints "about 670 MB": debt.

### QA-T1019-08 (Low): the installer calls two settings a token

- **Place:** `scripts/merge-mcp-json.py:84` (`CREDENTIAL_NAME` matches `auth`).
- **Proof:** with `GITLAB_MCP_OAUTH` or `GITLAB_OAUTH_ALLOWED_GROUPS` in the entry, each update prints `WARNING: ... holds a literal value; remove it from the file and revoke the token`. Neither is a secret.
- **Fix:** debt, for the next change of that script. With text R-3 the guide no longer leads a user there.

## For the security gate (T1021), without a grade

The grades of QA-T1019-02 and -03 are for the text of the document. This gate does not grade the security side:

- **From QA-T1019-02:** after the update a Cline user goes on with `gitlab` 2.2.5 and `playwright` 0.0.83, the versions with the flaws that MI-2 and MI-10 name.
- **From QA-T1019-03:** `GITLAB_ALLOWED_GROUPS` never limited anything in the entry of emage.code. A user who relied on it had no limit.

## Blocker

- **blocker_id:** QA-T1019-01. **Severity:** High. **Attempt:** first run, no re-test yet.
- **Scope:** every user who adds Codex or Antigravity to an existing project as MI-9 says.
- **Owner:** release-manager for `docs/releases/v14.0.0.md` (T1022, first commit). The brief of T1022 allows no other file, so the two setup guides need another owner, for example technical-writer. **Escalation:** orchestrator, then the user.
- **Re-check by QA on the new commit:**
  1. The difference to `6c333609` holds documents only.
  2. MI-9 as then written, in a project with task rows: the rows stay.
  3. `verify-release-docs.py --tag v14.0.0` shows only pending lines.
  4. The branch pipeline is green. It runs the full suite, so no local run is needed.

## Conditions that remain after the re-check

- **C1 (QA-T1019-02 to -07):** the texts R-2 to R-7. Owner release-manager. Due before the release verdict (T1022).
- **C2:** the pipeline of every later release commit is green. Owner orchestrator. Due before the merge.
- **C3 (QA-T818-04, K-32, carried over):** the test tag `v14.0.0-gate.1` is deleted on the remote and locally before `v14.0.0` is pushed. Owner orchestrator, with the user. Due before the push of the tag.
- **C4:** rows in `docs/tracked-debt.md` for the installer (task lists without `--update`, P1; `AGENTS.md` without a note; QA-T1019-08; "about 670 MB") and for the texts outside the release document (`git clone`, `PREREQUISITES.md:229`). Owner orchestrator for the rows, devops-engineer and technical-writer for the work. Due before the release verdict; the P1 row is due with the next release.

## Test report

| Metric | Value |
|--------|-------|
| Total tests | 3297 |
| Passed | 3273 |
| Failed | 0 |
| Skipped | 24 |
| Line, branch and critical path coverage | not measured; `tests/run.py` has no such option |

| Point of the brief | Where | Status |
|---|---|---|
| 1. Tests | § 1 | PASS |
| 2. Release scripts | § 2 | PASS; the pending lines wait for T1022 |
| 3. CI on the release commit | § 3 | PASS |
| 4. New install | § 4 | PASS, with QA-T1019-04 to -06 on the text |
| 5. Update from v13.0.0 | § 5 | PASS |
| 6. Migration Guide word for word | § 6 | **FAIL** (MI-9); QA-T1019-02 and -03 on MI-2 |
| 7. Cases of this release | § 7 | PASS |
| 8. Rollback and forward again | § 8 | PASS |

| Acceptance criterion | Status |
|---|---|
| Every check has its command, exit code and result; every point has a row | met |
| Verdict; findings with severity, place, proof and fix; conditions with owner and due point | met |
| Security is named without a grade and goes to T1021 | met |
| What was not checked is listed | met, below |

## VERDICT: FAIL

### Justification

A step of the Migration Guide destroys project data when it is followed as written. An open High finding rules out CONDITIONAL_PASS under the rules of this gate.

### Blockers

- QA-T1019-01: MI-9 empties the task lists of an existing project, severity=High, owner=release-manager and technical-writer, escalation=orchestrator, then the user

## Observations, not findings

- `--update` also replaces `implementation/runtime/memory`, `security` and `handoff` in the project. Step 1 does not name them; it was so before.
- The skills no longer shorten old checkpoints, and `/sprint-status` reports only measured token use. The document does not mention it.
- `audit-mcp-pins.py provenance --require` exits 1, because `toolradar-mcp` has no provenance. Known since T1015 (F-7).
- The test computer has Node.js 24.19.0, older than the 24.24.0 that the document asks for.

## Not checked

- No assistant and no MCP server was started. So everything that the document says about their behaviour was compared with vendor pages or package code at most: the approval after an update, MI-5 in Claude Code, the refusal of `gitlab` 3.1.2 to start, all of Codex and Antigravity.
- Cline's own configuration: read in the documents, not tried.
- macOS, Windows, a host without `rsync`, an install as root.
- The job `release` and the test tag: neither existed at gate time.
- `git checkout v14.0.0` and `git clone --branch v14.0.0`: the tag does not exist yet.
- Test coverage. The grading of security findings, which is T1021.
