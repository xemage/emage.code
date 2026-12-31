# Artifact: tech-lead-t1026-t1027-v2.md

> Immutable once produced; a revision is `tech-lead-t1026-t1027-v3.md`.

# Tech lead re-check of T1026 (installer) and T1027 (guides)

**Based on:** `docs/artifacts/tech-lead-t1026-t1027-v1.md` (below: v1). It is not repeated here.

## Gate Verdict: Implementation Review, re-check after the FAIL

**Gate:** implementation
**Executor:** tech-lead, read-only. This file is the only one that I wrote, on `agent/tech-lead/T1026`.
**Date:** 2026-12-24
**Target:** `ae3b5e33`, the paragraphs that changed since `0585f367`

### Verdict: CONDITIONAL_PASS

- **The blocking finding TL-T1026-01 is closed.** The three guides now say to add an assistant without `--update`. I followed the new steps from start to end, and they work.
- **Two small texts are due before the tag:** TL-T1026-10 and TL-T1026-11, both new and low. The first one also corrects a sentence of my v1.
- **The installer needs no change before the tag.** It and its tests are the same as in v1, so the results of v1 about them still hold.

### State of the findings

| Id | State now | Evidence |
|---|---|---|
| TL-T1026-01 | Closed in the three guides. MI-9 stays open in T1022, and somebody else checks it | Tried for `codex`, `antigravity` and `cline` in a project with Claude Code from v13.0.0. No other living guide gives the old advice (`git grep`) |
| TL-T1026-02 | Closed in the Quick Start and the README, except for TL-T1026-10. The rest is debt | "At the same path" is better than my "with the same name". Tried with own content at 318 paths, see below |
| TL-T1026-06 | Closed | `implementation/PREREQUISITES.md:229` names the right section and `GITLAB_ALLOWED_PROJECT_IDS` |
| TL-T1026-07 | Closed | `docs/wiki/mcp-servers.md:216` names the source and the two databases |
| TL-T1026-08 | Closed | Addendum 8 records the class "security-relevant" and gives T1021 the whole range, with S-1 to S-3 of v1. That review is still to come |
| TL-T1026-03, -04, -05, -09 | Debt, not a condition of this gate | All five rows are right and match v1. That `--projections-only` deletes the files of TL-T1026-09 too is new, and right (tried). Two additions: TL-T1026-11 |
| **TL-T1026-10** | New, low / Should Fix | Due before the tag |
| **TL-T1026-11** | New, low / Should Fix | Due before the tag |

## The two new findings

### TL-T1026-10. An own command `prepare-release` is deleted, also without `--update`

- **Place:** `docs/wiki/quick-start.md:32` and `README.md:177` ("your other files stay too").
- **What is wrong:** emage.code has a command of this name that projects do not get. In every run for Claude Code, Opencode or GitHub Copilot the installer deletes it by its name (`scripts/install.sh:1864`), so it also deletes one that the user wrote. This is old (T725, v10.0.0), but no current guide says it.
- **Proof** (tried): a run without `--update` for `claude-code`, `opencode` or `github` deletes `.claude/commands/prepare-release.md`, `.opencode/commands/prepare-release.md` or `.github/prompts/prepare-release.prompt.md`. The exit code is 0, and no line names the file. Only `--dry-run` shows it. v13.0.0 does the same.
- **My own mistake:** v1 says that a run without `--update` deletes nothing. I had not tried this name. In the same way "Without `--update` no file is lost" in Addendum 8 is right only for the files that were tried.
- **Why not Must Fix:** it is one name, and the guides now tell the user to commit first, so Git brings the file back.
- **Text** for both places, in place of "is replaced without a message; only an MCP configuration is merged.":

  ```text
  is replaced without a message, and a command of your own with the name `prepare-release` is deleted. Only an MCP configuration is merged.
  ```

  The section "Install" of the release document (T1022) needs the same words.

### TL-T1026-11. Two of the five new debt rows are medium, but the file says that no open item is above LOW

- **Place:** `docs/tracked-debt.md:20`, `:103` and `:104`. `docs/releases/v14.0.0.md:260` has the same sentence.
- **What is wrong:** v1 grades TL-T1026-02 and -03 as medium. The rows do not say so, and both sentences are now wrong.
- **Text for `docs/tracked-debt.md:20`:**

  ```text
  no open item carries a grade above LOW on any scale, except TL-T1026-02 and TL-T1026-03 (medium, not security findings; K-20 and TD-T808-01 have no reviewer's grade).
  ```

- **Both rows** begin with "Medium, not a security finding." The row TL-T1026-02 also gets this, after "(tried; v13.0.0 does the same).", and under "Wanted" the words "leave a `prepare-release` that is not ours,":

  ```text
  Every run also deletes a command of the user named `prepare-release` in `.claude/`, `.opencode/` and `.github/`, because `withhold_authoring_only` goes by the name only (tried; since v10.0.0, TL-T1026-10).
  ```

- **Text for the release document** (T1022), in place of the first sentence of line 260:

  ```text
  No open item in `docs/tracked-debt.md` is graded above LOW, except TL-T1026-02 and TL-T1026-03: they are medium, concern the installer and are not security findings.
  ```

**One consequence of the rows:** they are due at the next change of `scripts/install.sh`. If T1021 asks for such a change before the tag, rule 4 of the file applies to all five.

## What I read and tried

- **Read:** the changes in the eight files of `ae3b5e33`. `git diff --stat 0585f367..ae3b5e33 -- scripts tests` is empty.
- **Own files:** a run without `--update` for `all`, with own content at 318 paths. 306 files at our paths are replaced, four configurations are merged, `AGENTS.md` and `CLAUDE.md` are saved and replaced, three files that are not ours stay, and the three `prepare-release` files are deleted.
- **"Only an MCP configuration is merged"** is right for all six assistants: an own server stays. An own entry with the name of one of our servers, for example `gitlab`, gets our command and arguments, as `README.md:130` says; on Codex yours stays. No change needed.
- **`.codex/` and `.agents/`:** an own file at one of our paths stops the run before the first write, and the message names it (four files tried).
- **Tests:** 11 modules that read these documents pass (532 tests), and so do `sync.mjs --check` and `generate-registry.py --check`. With my texts put into a copy they pass too, and the release parser shows the same 13 pending lines.

**Not checked:** the full suite and the golden suite, the pipeline of `ae3b5e33`, a running assistant, and the release document except line 260.

## VERDICT: CONDITIONAL_PASS

- **Reviewed:** `ae3b5e33` against v1, `docs/tasks/task-T1026.md`, `docs/tasks/task-T1027.md` and `docs/plans/plan-241-release-v14.md` (Addenda 7 and 8).
- **Decision IDs:** ADR-018 (review class, one living debt file), ADR-019 (D6, the folders of Codex and Antigravity).
- **Conditions,** both due with the first commit of T1022, so that T1021 and QA read them:
  - [ ] **C-1** (TL-T1026-10): the Quick Start and the README. Owner: orchestrator. "Install" in the release document. Owner: release-manager.
  - [ ] **C-2** (TL-T1026-11): `docs/tracked-debt.md`. Owner: orchestrator. `docs/releases/v14.0.0.md:260`. Owner: release-manager.
  - The texts are mine, so somebody else compares them. If they are taken as they are, no further check by me is needed.
- **Merge permitted:** Yes, with the conditions tracked, and only after the review of the security engineer (T1021), because the class is security-relevant. This review merges nothing. The tag and the release need the user's approval.
- **Reviewed by:** Tech Lead. **Review mode:** read-only (no modifications made to source).

[VERDICT] gate=code-review | result=CONDITIONAL_PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1026-t1027-v2.md | date=2026-12-24
