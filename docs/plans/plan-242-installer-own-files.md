# plan-242 — The installer keeps your own files; the debt file after v14.0.0

**Created:** 2027-01-01
**Status:** approved by the user on 2027-01-01 with option 1 (§ User decision)
**Based on:** `docs/checkpoints/checkpoint-050-release-v14.0.0.md`; `docs/tracked-debt.md`; `docs/decisions/ADR-018-review-depth-by-risk.md`; `docs/decisions/ADR-019-add-codex-and-antigravity.md` (D6); `docs/artifacts/security-review-t1026-t1027-v1.md`; `docs/artifacts/security-review-t950-batch-ac-round-3-v1.md`

**Scopes:** `T1028` to `T1034`

## User request (2027-01-01, verbatim)

> write the plan

It answers the orchestrator's proposal: one batch for the open installer points, together with the update of `docs/tracked-debt.md`.

## User decision (2027-01-01, verbatim)

> I approve plan-242 with option 1

The question was: "Do you approve plan-242 with option 1 for part C, so that I start with part A and merge each part into `develop` after its reviews and tests pass?" The boxes under Approval stay as they are: the orchestrator does not tick its own gate, this section is the record.

## Goal

1. An installer run no longer overwrites or deletes a file of the user without saying so.
2. The 13 open installer items are closed: SEC-T950-01 and -02, TD-T1027-01, TL-T1020-01, TL-T1026-02 to -05 and -09, and SEC-T1026-01 to -04. TL-T1026-09 includes QA-T1019-09.
3. `docs/tracked-debt.md` shows what v14.0.0 met and what the next release needs.

## State at writing (`develop` at `b1a124f8`)

The orchestrator tried the installer in throwaway folders on 2027-01-01:

| Case | Claude Code | Antigravity |
|---|---|---|
| Own rule in the folder, then `--update` | **deleted**; only a general warning, no file name | kept |
| Own agent in the folder, then `--update` | **deleted**; the same warning | not tried |
| Own line in one of our agent files, then a plain run | **lost, no message** | not tried |
| Own line in `AGENTS.md`, then a plain run | **lost, no message** | not tried |

The reason for the difference: for `.agents/` and `.codex/`, `scripts/install-owned-tree.py` records each file that it writes, with a checksum, in `.emage-code-files.json`. The five older folders (`.github/`, `.opencode/`, `.claude/`, `.cline/`, `.clinerules/`) are copied as a whole. Their `.generated-manifest.json` lists file names, but no checksums, so the installer cannot tell a changed file from an unchanged one.

## The decision: how part C works

| | Option 1 (recommended): one method for all folders | Option 2: smaller fix |
|---|---|---|
| What | The five older folders use `install-owned-tree.py` too | `--update` still replaces the folders; the list of kept names in `.github/` gets longer, and a record is added only to name changed files |
| Own files | stay, in every folder | are named, then deleted |
| Own file at a path that we need | the run stops before the first write and names it, as for Codex today | is saved as a copy, then replaced |
| One of our files that the user changed | is replaced, with a note that names it (as for Codex today) | the same |
| Closes | TL-T1026-02 and -09, SEC-T1026-01 (assistant folders) and -04 at the cause | the same items, but each new file name in `.github/` can open TL-T1026-09 again |
| Cost | the larger change, a new ADR, a root refresh | less work now; a second method stays |

Option 1 is recommended because the method exists, was reviewed for v14.0.0 and removes the cause. It changes what `--update` promises, so the release that ships it must describe it.

## Tasks

| Task | Part | Owner | What |
|---|---|---|---|
| T1028 | A | orchestrator | `docs/tracked-debt.md`: for items 43, 44, 46, 52.18, 54.1, 54.2, 55 to 59, batch Q and the release check of SEC-T1024-03, mark what v14.0.0 met, with evidence, and keep what recurs |
| T1029 | A | security-engineer | Review of T1028 (rule 1 of that file) |
| T1030 | B | devops-engineer | The small fixes, each with a test (table below) |
| T1031 | C | orchestrator | ADR-020: who owns which file in the five older folders, and the first update of an older install. The user accepts it before T1032 starts |
| T1032 | C | devops-engineer | The chosen option, with tests; the record of `AGENTS.md` and `CLAUDE.md` (TL-T1026-03) |
| T1033 | C | technical-writer | README, Quick Start, setup guides, the source of `AGENTS.md`: what an update keeps, and where rules of the user stand so that it keeps them |
| T1034 | B, C | tech-lead, security-engineer | Code review and security review, once for B and once for C |

```mermaid
graph TD
  T1028 --> T1029
  T1029 --> A[merge A]
  A --> T1030
  T1030 --> RB[T1034 for B]
  RB --> B[merge B]
  A --> T1031
  T1031 --> ADR[user accepts ADR-020]
  ADR --> T1032
  B --> T1032
  T1032 --> T1033
  T1033 --> RC[T1034 for C]
  RC --> ROOT[user approves the root refresh]
  ROOT --> C[merge C]
```

Three merge requests, A, B and C. Each closes its own items in `docs/tracked-debt.md`. B changes `scripts/install.sh` first, so it also holds SEC-T950-01 and -02, which are due at that change.

### Part B in detail

| Item | Fix |
|---|---|
| SEC-T950-01, -02 | The stricter checks that review T950 wrote down: definitions counted anywhere in the script, no `alias`, `eval`, `source` or debug trap, pinned call sites, and the full list of deleting commands for `.pi` |
| TD-T1027-01 | The warning of `--update` names only the folders of the selected assistants |
| TL-T1020-01 | A note when Cline is installed: new server versions reach it only by hand |
| TL-T1026-04 | Tests for the three faults that no test notices today |
| TL-T1026-05 | "its content is saved as" is printed after the copy, not before |
| SEC-T1026-02 | The copy is made in one step that cannot follow a link, as `_publish_new` in `scripts/merge-task-docs.py` does |
| SEC-T1026-03 | A relative target such as `a:b` is refused before the first write, and the message names `./a:b` |
| SEC-T1026-01, `docs/` part | A folder that the user closed stays closed |

### Part C: the first update of an older install

An install of v14.0.0 or older has no record. A file that its `.generated-manifest.json` lists counts as ours and is replaced. The installer cannot know whether the user changed it, so the first run says this once. Any other file counts as the user's. From the second run on, the record answers it. An old `prepare-release` of ours is still removed; one of the user stays (SEC-T1026-04). `.clinerules/` has no manifest of its own; that of `.cline/` lists its files.

## Review class (ADR-018)

Security-relevant, all three parts.

## Acceptance criteria

- Each of the 13 items has a test that fails without the fix, or for SEC-T950-01 and -02 a mutation that is refused.
- The four cases of "State at writing" are tests: with option 1 the own rule and the own agent stay on all platforms; a changed file of ours is never replaced without a note that names it, once a record exists.
- An update works from v13.0.0 (four platforms) and from v14.0.0 (six), with and without `rsync`, and a second run changes nothing.
- No refusal comes after the first write.
- Before each merge: the full suite on the exact commit in a clean worktree, and a green pipeline.

## Risks

| Risk | Mitigation |
|---|---|
| An update deletes a file of the user, or leaves an old file of ours that an assistant still reads | Only a recorded or listed file is removed; update tests from two real releases |
| The record and the old manifest lie in the user's project and can be changed by others | The checks of `install-owned-tree.py` (size, shape, plain paths, known folders) apply to both; security review |
| A run that worked before now stops at a file of the user | The message names every such file and the way out; the release document says so |
| The repository root uses the same installer | The parity test and its baseline change in the same merge request; the root refresh is shown to the user first |

## Not in scope

- **TD-T1016-01 and TD-T1016-02 (the GitLab token), due before 2027-01-28.** They need a plan of their own and do not wait for part C.
- runc 1.5.4 and containerd 2.4.4: at the next update of the release runner.
- A release. Parts A to C end on `develop`.

## Constraints

Subagents never merge, push, tag or release. No `docker` in a brief. `tests/golden/` is protected and `tests/golden/held-out/` is never opened. Derived platform folders are not edited by hand. ADR-020 and the root refresh each need the user's approval at that moment.

## Approval

- [ ] User approved on YYYY-MM-DD, with option __ for part C
- [ ] Plan locked; a later revision is a new plan with the next free number

## Addendum 1 (2027-01-01; the orchestrator's record): the end of part A, and a correction for part C

**T1029** (security-engineer), `docs/artifacts/security-review-t1029-tracked-debt-v1.md`: CONDITIONAL_PASS on `a99fcb0a`, five `SECURITY:LOW` findings. The orchestrator checked the claims on `.gitlab-ci.yml` and on the lines of `scripts/install.sh` at the source, then copied the texts T-1 to T-11 with a script, word for word. The review's note on the job `main-develop-drift-check` is the new row TD-T1029-01.

**"Part C: the first update of an older install" above is not right as written.** It says that a listed file counts as ours and is replaced, and that one general message is enough. The generated manifests also list `prepare-release`, which the installer removes from every project. A command of the user with that name would be deleted. Section 4 of the review has nine requirements. ADR-020 (T1031) settles them before the user is asked to accept it, and its text wins over that section of the plan.

## Addendum 2 (2027-01-01; the orchestrator's record): the end of part B

**T1030** (devops-engineer): the nine small fixes, each with a test that fails without it. **T1034 for part B:** the tech-lead (`docs/artifacts/tech-lead-t1030-v1.md`) and the security-engineer (`docs/artifacts/security-review-t1030-v1.md`), both PASS on `10a00572`.

**The trials that the security review asked for** (its section 7), made by the orchestrator on `10a00572`, all as expected:

| Trial | Result |
|---|---|
| 1. Modes of a new `docs/` with `rsync` | umask 022: the same 17 entries and modes with the old and the new script. umask 077: 17 entries open to others with the old script, none with the new one |
| 2. `a:b`, `a::b`, `rsync://a/b`, with and without `rsync` and `--dry-run` | 12 of 12 refused with exit 1, nothing written, `ssh` not called |
| 3. Closed `docs/`, `docs/plans/` and `docs/tasks/`, with and without `rsync` and `--update` | 0700 in all four variants |
| 4. Full suite on `10a00572` | 3,327 tests, no failure, 24 skipped |

**For part C (T1032), beside ADR-020:** TL-T1034-01 to -03, and the modes of `memory/`, `security/` and `handoff/` in `implementation/runtime/` (SEC-T1026-01). T1033 adds the note on Cline and the refusal of a target with a colon to the message table of the Quick Start.

ADR-020 was accepted by the user on 2027-01-01 ("Yes"); the record is merged with part C.

## Addendum 3 (2027-01-01; the orchestrator's record): the reviews and trials of part C

**T1032** (devops-engineer) carries out ADR-020, **T1033** (technical-writer) the guides. **T1034 for part C:** each reviewer looked twice, first at `d1ec6cd2`, then at `80fb3b79`.

| Review | First look | Second look |
|---|---|---|
| Code (`tech-lead-t1032-v1.md`, `-v2.md`) | CONDITIONAL_PASS: one medium, five low | PASS: all six fixed; TL-T1032-07 (low, guides) closed after it in `94538667` |
| Security (`security-review-t1032-v1.md`, `-v2.md`) | CONDITIONAL_PASS: three `SECURITY:LOW` | CONDITIONAL_PASS: all three resolved; SEC-T1032-04 (`SECURITY:LOW`, older than this change) is a debt row |

**Checks by the orchestrator:**

| Check | Result |
|---|---|
| 35 cases written from the text of ADR-020, without the code, with real installs of v13.0.0 and v14.0.0 | The installer before part C: 1 of 35. `80fb3b79`: 35 of 35 |
| Trial 1: modes of program files, with `rsync`, without and with `--update` | `d1ec6cd2`: 0666 stays. `80fb3b79`: 0644; 0600 stays |
| Trial 2: an extra agent and an extra plugin in a copy of our root | `d1ec6cd2`: not reported. `80fb3b79`: both named |
| Trial 3: a first update from v14.0.0 killed at 60 moments, 25 of them while it wrote, then run again | The same end state each time, and the saved copy is there. Six runs left a hidden `.tmp` file, not more readable than the original |
| Trial 4: one checksum changed in the list | The pin test fails |
| Full suite on `80fb3b79` | 3,377 tests; one expected failure, `test_root_install_parity`, which waited for the refresh of the root |

**What the pipeline found.** On `fcb5568f` the full suite passed on the orchestrator's computer, and the job `unit-tests` failed (pipelines 3271325495 and 3271325467). It runs on Alpine, with BusyBox tools and without `rsync`. Two tests failed. Behind them was one real defect, which both reviews had missed:

| Failure | Cause | Fix |
|---|---|---|
| A program file with mode 0600 became 0644 in a run without `--update` | Alpine's `cp` makes a new file in place of an old one (inferred: a stand-in for `cp` that does so gives the same message as the pipeline) | `af929e58`: no existing file is given to `cp` any more |
| No warning when a mode cannot be changed | The same `cp`: the new file had mode 0644, so nothing was left to warn about. The test also relied on a fake `chmod` that the `find` of BusyBox does not call | `af929e58`; and `91ecf476`, by which a second look at the modes decides, also where a file system ignores `chmod` |

The message of `91ecf476` and the orchestrator's first diagnosis say that the `find` of BusyBox hides a failed `-exec`. That is wrong: it exits 1 (TL-T1032-08; checked again with BusyBox 1.36). The comments are corrected. A new test imitates such a `cp`, so a computer with the GNU tools notices this defect too. The security-engineer looked at the fixes (`security-review-t1032-v3.md`: no new finding; its two optional changes are in), and the tech-lead too (`tech-lead-t1032-v3.md`: PASS; TL-T1032-08 is closed here).

**The list of checksums** is equal to all 35 release tags: 310 files, 1,136 versions. ADR-020 names 1,174 versions of 314 files, because its count includes the MCP files and the withheld `prepare-release`.

**The refresh of the root:** 26 files, 6 new and 20 changed, none deleted. Approved by the user on 2027-01-01 ("yes").

**Left as debt:** SEC-T1032-04, TD-T1032-01, and TD-T1033-01 (an own rule file in Opencode's `instructions` list is dropped at every run; older than this change).

## Outcome (2027-01-01)

**Plan-242 is finished.** All three parts are in `develop` (`a38bf723`).

| Part | Merge request | Result |
|---|---|---|
| A: the debt file after v14.0.0 | !780, squash `765763b6` | What v14.0.0 met or ended is marked; security review T1029 |
| B: nine small installer fixes | !781, squash `a860a4b0` | Eight debt rows closed |
| C: the installer keeps the user's own files (ADR-020) | !782, squash `5d95ed0c` | Eight debt rows closed, the guides updated, the root refreshed |

**Part C on its last commit `4c26de79`:** 3,377 tests without a failure (24 skipped), 35 of 35 acceptance cases with the GNU tools and again with BusyBox and without `rsync`, both pipelines green (3271435781, 3271435753). The merged tree is equal to this commit. So the last conditions of `security-review-t1032-v3.md` are met.

**The user's approvals, verbatim:** "I approve plan-242 with option 1"; "Yes" (ADR-020); "yes" (the refresh of 26 files of the root).

**Acceptance criteria:** met, with one known exception. "No refusal comes after the first write" does not hold for a closed folder in `implementation/runtime/` from which `--update` with `rsync` only removes files (TD-T1032-01).

**Learned:** the orchestrator's suite runs with the GNU tools and `rsync`, and the pipeline runs on Alpine without it. A change of how the installer copies files is tried with BusyBox tools and without `rsync` before the push.

**Open:** SEC-T1032-04, TD-T1032-01 and TD-T1033-01 on trigger; checklist item 60 for the next release (`docs/tracked-debt.md`).
