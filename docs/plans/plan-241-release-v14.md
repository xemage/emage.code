# plan-241 — Release v14.0.0: audit, prepare, gate, publish

**Created:** 2026-12-22
**Based on:** `docs/tracked-debt.md` (§ Next release checklist, § Accepted risks, § Dates); `docs/plans/plan-232-next-release.md` (v13.0.0, whose shape this follows); `docs/checkpoints/checkpoint-049-plan-240-codex-antigravity.md`; `CONTRIBUTING.md` § Cutting a release; skill `release-workflow`; ADR-011, ADR-015, ADR-016, ADR-017, ADR-018

**Scopes:** `T1014` to `T1027`

## User decision (2026-12-22, verbatim)

> start preparing v14.0.0

Before it the orchestrator had said what the release needs: release notes, migration steps, checks, the Security Engineer's new assessment of the two GitLab token risks and the user's new acceptance, and that the release merges, the test tag and the final tag each need the user's approval at that moment. The user had also been asked whether to wait for a live check of Codex and Antigravity first, and chose to start.

## State at writing

- Last release: v13.0.0, tag on `bcea3927` (2026-12-10). `develop` is at `0db3c1c7`. Root drift `[]`. Ledger 0 active, 806 completed.
- **Version: v14.0.0, MAJOR.** Four MCP servers are removed (item 56). T1014 confirms or revises it.
- What changed for users: the servers `filesystem`, `git`, `sequential-thinking` and `supabase` are gone (plans 237, 239); GitLab MCP 3.1.2 (batch AD); a shorter `AGENTS.md` and shorter rules (plan-237); smaller sessions on Claude Code; Codex and Antigravity (plan-240); the documented Python floor is 3.11.
- **Release conditions:** items 43, 52.18, 54.1, 54.2, 55.1 to 55.3, 56, 57 and 58, and batch Q.
- **Dates:** the tag must come before 2027-01-28 (item 43), and before 2027-04-12 for the image review date.

## Tasks

| Task | Owner | What |
|---|---|---|
| T1014 | tech-lead | Release audit of `v13.0.0..develop`: breaking changes, migration items, the checklist item by item, what the document must not claim |
| T1015 | devops-engineer | Dependencies, pins and images: `audit-mcp-pins.py`, `pip-audit`, npm, image digests, dates |
| T1016 | security-engineer | The dated statement on SEC-T660-01 and SEC-T665-01 for v14.0.0, with the scope of items 49 and 57 |
| T1017 | release-manager | `release/v14.0.0`: version markers |
| T1018 | release-manager | `docs/releases/v14.0.0.md` |
| T1019 | qa-engineer | QA gate: suite, fresh install, `--update` from v13.0.0, rollback |
| T1020 | tech-lead | Review by area |
| T1021 | security-engineer | Security gate of the whole range, and the change of `docs/tracked-debt.md` since v47 (its rule 5) |
| T1022 | release-manager | The verdict; the independent check by the tech-lead; the orchestrator's recorded comparison |

The orchestrator puts the acceptance question to the user after T1016, recorded in this plan and pushed before it is asked (ADR-017). The probe tag `v14.0.0-gate.1` (item 52.18) and each publishing step need the user's approval at that moment.

```mermaid
graph TD
  T1014 --> T1017
  T1015 --> T1017
  T1016 --> Q[question to the user]
  Q --> T1018
  T1017 --> T1018
  T1018 --> P[probe tag]
  T1018 --> T1019
  T1018 --> T1020
  T1018 --> T1021
  T1019 --> T1022
  T1020 --> T1022
  T1021 --> T1022
  P --> T1022
  T1022 --> PUB[publishing]
```

## Risks

| Risk | Mitigation |
|---|---|
| A new HIGH advisory in a pinned dependency | T1015 first; it blocks the release, no acceptance covers it |
| Codex and Antigravity were never observed in a running client | The document says so (item 58); the user can do the check at any time before the tag |
| The release tooling meets the tag for the first time since the silent CA check | The probe tag |
| A user updates and loses a server that they used | Migration steps for each removed server |

## Not in scope

SEC-T950-01 and -02 (due now, not a release condition) and QA-T818-04 (the probe tag is deleted by hand, item 46): a change of the installer tests or the release tooling right before the release would be the larger risk. They come first after the release.

## Constraints

Subagents never merge, push, tag or release. No `docker` in a brief. `tests/golden/` is protected and `tests/golden/held-out/` is never opened. A root refresh needs the user's approval.

## Approval

- [ ] User approved on YYYY-MM-DD
- [ ] Plan locked; a later revision is a new plan with the next free number

## Addendum 1 (2026-12-23; the orchestrator's record): T1015, and two added tasks

**T1015** (devops-engineer), `docs/artifacts/mcp-pin-audit-next-v3.md`: every gate command passes and no `--accept` is in use. Two shipped npm pins have open findings. The orchestrator checked them at the primary sources on 2026-12-23:

| Finding | What the primary source says | Decision |
|---|---|---|
| **F-1** `@playwright/mcp@0.0.83` installs Chrome 155.0.8059.12 | Google, 2026-11-09: Stable 157.0.8103.50 fixes CVE-2026-125350, "Google is aware that an exploit for CVE-2026-125350 exists in the wild". CISA lists it since 2026-11-10. npm: 0.0.87 was published on 2026-12-10 with provenance and declares Node `>=20`; 0.0.88 is 5 days old, too young for the 7-day rule | Bump to 0.0.87 in this release: **T1023** |
| **F-2** `@modelcontextprotocol/server-memory@1.0.0`, three repository advisories (medium, medium, low) | npm: there is no fixed 1.x; every version from 2.0.0 on declares Node `>=24`. emage.code supports Node 22, 24 and 26 | No bump in this release: it would take Node 22 away from users for a defect that needs a second local account or a process of the same user. The Security Engineer grades it (**T1024**); it is tracked in `docs/tracked-debt.md` |
| **F-6** Node.js 26 below 26.15.1 | nodejs.org: CVE-2026-143945, critical, "affects every earlier release of the 26.x line", working exploit against 26.15.0; 24 and 22 are not affected | Not optional, as T1015 rated it: `implementation/PREREQUISITES.md` lines 4 and 250 name 26.15.0 as good enough. Corrected in **T1023** |

F-3 (Docker Engine) and F-4 (GitLab Runner) are versions on the user's own hosts; the user is asked to record them (item 44). F-5 belongs to SEC-T973-03, F-7 and batch P are unchanged.

| Task | Owner | What |
|---|---|---|
| T1023 | devops-engineer | `@playwright/mcp` 0.0.83 to 0.0.87 through `docs/wiki/mcp-pin-bump-checklist.md` § 1 with step 6; the Node 26 floor; the repository advisory list in step 4 |
| T1024 | security-engineer | Review of T1023; the grades of F-1, F-2 and F-3; whether T1016's statement still holds after `servers.yaml` changed (its own condition) |

T1017 now also waits for T1023 and T1024. The acceptance question is recorded and put to the user after T1024, because T1016 asks for a second look when `servers.yaml` changes. The new pin changes the generated MCP files at the repository root, so the root refresh needs the user's approval.

## Addendum 2 (2026-12-23; the orchestrator's record): T1014, T1016, and one more task

**T1014** (tech-lead), `docs/artifacts/release-next-audit-v3.md`: CONDITIONAL_PASS. Nothing in `v13.0.0..develop` blocks the release, and v14.0.0 as a MAJOR version is confirmed. The audit holds six breaking changes and a seventh that comes with T1023, 13 migration items, the checklist row by row and ten findings.

| Finding | Decision |
|---|---|
| **TL-T1014-01** An installer run turns a user's `GITLAB_PERMISSION_MODE=readonly` into `modify` without a word | Reproduced by the orchestrator on five platforms. The audit proposed one more sentence in the guide. That would leave a protection that users must restore by hand after every update, and v14.0.0 itself sends former `GITLAB_READ_ONLY_MODE` users there. So the merge script is fixed: **T1025** |
| **-02**, **-06**, **-10** | Rows in `docs/tracked-debt.md`; the release document covers them (MI-3, MI-11, a Known Issue) |
| **-03** Old text in five places | Corrected now |
| **-04**, **-08** Two wrong numbers in the checklist | Rows 58 (13 of 18 commands) and 55.3 (Node 26.15.1) corrected |
| **-05** Old templates stay after an update | MI-7 of the release document |
| **-07** Row 52.18 cannot be met as written | **Reading:** on the probe tag the two gate jobs must pass the hook. `release` needs both of them, both fail on a probe tag on purpose, and so it is skipped. It is read in the pipeline of the real tag; if the hook stops it there, nothing is published. The row says so now. T1024 reviews the change and T1021 confirms the row |
| **-09** v13.0.0 ships GitLab MCP 2.2.5, in the range of GHSA-3fwh-c74v-78v3 | Fixed on `develop` (3.1.2). T1024 grades it, and MI-2 names it as a reason to update |

**T1016** (security-engineer), `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v1.md`: both findings stay `SECURITY:MEDIUM`, no fix is possible in the harness, the deadline is 2027-01-28 and the recommendation is to accept. It found readers of the token file that the guides did not name (SEC-T1016-01). The guides name them now, and item 59 covers the three older clients. **Item 59 is a release condition too**; the list in "State at writing" is older than it.

| Task | Owner | What |
|---|---|---|
| T1025 | orchestrator | `scripts/merge-mcp-json.py` keeps a stricter `GITLAB_PERMISSION_MODE` and names it; tests over each shipped JSON config; three guides |

**For T1018, against the audit's text:** MI-2 changes with T1025. A read-only user replaces `GITLAB_READ_ONLY_MODE=true` by `GITLAB_PERMISSION_MODE=readonly` before the update, and the installer of v14.0.0 keeps it. "Set `readonly` after every update" holds only for older installers. On Codex the table is first moved out of the generated block.

**T1024 now also** reviews T1025 and the changes of `docs/tracked-debt.md`, and grades TL-T1014-01 and -09. T1017 waits for T1024. The two acceptance questions are recorded here after T1024, and put to the user together with the root refresh.

## Addendum 3 (2026-12-23; the orchestrator's record): T1023, T1024 and T1025, and the questions for the user, recorded before they are asked

**T1023** (devops-engineer) is accepted. `@playwright/mcp` is 0.0.87, and the browser is Chrome for Testing 160.0.8195.19. The orchestrator compared both versions: the same 25 tools under the same names, and the matcher tests pass against both vendor bundles. One statement of its checklist row was wrong and is corrected: `--enable-unsafe-swiftshader` is not new, 0.0.83 passes it too.

**T1025** (orchestrator) is accepted after T1024's review. In 15 runs (five clients with a JSON file, each with `--update`, `--projections-only` and a plain run) the installer kept `readonly` and said so. Inside the generated block on Codex the value is still replaced; the guide now says that this happens without a message.

**T1024** (security-engineer), `docs/artifacts/security-review-t1024-playwright-pin-v1.md`: CONDITIONAL_PASS. No finding of this review stays open above `SECURITY:LOW`, none needs the user's acceptance, and nothing in it changes T1016's two questions. The conditions for the merge are met with the commit that holds this addendum; the texts for the release document stay open until the tag:

| Condition | Where |
|---|---|
| Guide texts of SEC-T1024-01, -02 and -03 | `implementation/PREREQUISITES.md`, `implementation/SECURITY.md` section 4.2, `docs/wiki/mcp-pin-bump-checklist.md` |
| Rows and texts of SEC-T1024-04 | `docs/tracked-debt.md`: row 52.18, item 44, "By due point" and five new rows |
| Texts for the release document | `docs/tasks/task-T1018.md` tells T1018 to use them |

The orchestrator checked the review's claims at their sources before publishing them:

| Claim | Result |
|---|---|
| Dates of the browser build and of the Stable fixes | Confirmed in Google's release feed. Between 2026-12-09 and 2026-12-23 no post says "in the wild". CISA's list of 2026-12-22 has one new Chromium entry since CVE-2026-125350: CVE-2024-3157, a flaw of 2024 |
| `npx` takes its orders from the project folder (SEC-T1024-02) | Confirmed by a trial with npm 11.17.0 and dummy values: the project's `.npmrc` sent an exported variable to another address, and a package in `node_modules` and a shell named in `.npmrc` both ran |
| The three advisories for `server-memory`, and that no fixed 1.x exists | Confirmed in the maintainers' list and the npm registry |
| GitLab server 2.2.5: more than a dozen advisories, none for 3.1.2 | Confirmed: 20 (one of them only for the Docker image) and 0 |
| GHSA-vhp9-2xfv-rrfv applies to a normal setup | Only after the session has switched on the toolset `users`, which it can do itself (run without a network, with a dummy token) |
| Docker's flaw, F-3 | Published by Docker on 2026-10-01; T1015's 2026-12-21 is the date of the general database. Two newer advisories exist, so the target is 29.10.1 |

Three sentences therefore differ from the review's text. The reviewer confirmed each of them on 2026-12-23, kept all grades, and agreed that neither of the two newer Docker advisories fires the out-of-cycle trigger of item 44:

- `implementation/SECURITY.md` section 4.2, end of the new point: "(Tried with npm 11.17.0 on 2026-12-23.)"
- MI-2, second sentence: "One that can apply to a normal setup: a hidden instruction in an issue can make your session switch on the server's download tool and overwrite files in your project (GHSA-vhp9-2xfv-rrfv, high, fixed in 2.3.0)."
- SEC-T1015-03, last cell: "User: update to Docker Engine 29.10.1 or later (29.8.2 closes this flaw, 29.10.1 also CVE-2026-135124) and record the version in checklist § 5, best before the tag, at the latest at the next CI image review (by 2027-04-11). Not a release condition"

The reviewer also corrected the next point of section 4.2, which now says "the two points above apply", and read the applied texts in the worktree: they match.

**First test in Codex.** The user supplied a report on 2026-12-23, `docs/artifacts/codex-smoke-test-v1.md`. OpenAI's Dot ran the test on `develop` at `0db3c1c7`; its verdict is PARTIAL PASS. Codex CLI 0.172.0-alpha.2 found the 45 skills and listed the ten servers. No session started, because the client's sandbox helper failed in that cloud environment. So no agent, skill, server or command rule has run in Codex, and nobody has tried Antigravity: TD-T1009-01 stays open with what is left. The orchestrator repeated the parts that can be counted without the client, and they match. The texts that said "nothing was observed" are corrected in this commit.

Both questions of T1016 said that nobody had tried Codex in a running client. That was no longer true, and nobody had been asked yet, so the security engineer wrote a version 2 first: `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md`. Scope, grade, recommendation and options are unchanged. In each question two things differ: the sentence about the two new clients, and the review that it cites. The engineer also reviewed the texts that record the test, and its corrections are applied word for word.

**Full suite** on `51fbc5a3` in a clean worktree: 3297 tests, no failure, 24 skipped. All 24 are optional checks that this computer does not run by default: 17 need a running CWSO server, 5 need a switch for long runs with an embedding model, 1 needs the program `pip-audit`, and 1 needs the path of a Playwright bundle (run by hand with both bundles, 7 tests pass). The suite runs again on the final commit of this merge request.

**On the day of the tag:** T1021 and the orchestrator read CISA's list and Google's posts again. If a Chrome flaw fixed after 2026-12-09 is used in attacks, SEC-T1024-03 becomes HIGH and blocks the tag.

**The questions.** They are recorded here verbatim, committed and pushed before they are asked (ADR-017 R1), and put to the user on 2026-12-23 in one dialog: one question for each finding, and one for the root refresh.

### Question for v14.0.0: SEC-T660-01

> SEC-T660-01 (SECURITY:MEDIUM; the tool lists of the agents do not protect your GitLab login): accept it for v14.0.0? What it means: the agents run with your user's rights. An agent that is misled, for example by a hidden instruction on a web page, can read your GitLab token or the login of glab or git. It could then merge, tag, release or push as you, or pass the login on to someone who does, as far as that login allows. Who can read it: on Claude Code, GitHub Copilot, Codex and Antigravity every agent and the session, in some modes only after a question to you; on Cline the session; on Opencode the 15 agents with a shell, the built-in agents and your own agents, while the other 13 are kept out of the default token folder only. New since v13.0.0: Codex and Antigravity. No agent of emage.code has run in either yet: in a first test on 2026-12-23 Codex found the skills and listed the servers, but no session started, and Antigravity was not tried. What this question says about them comes from the vendors' pages. Also corrected: the earlier questions named only the agents with a shell on Claude Code and GitHub Copilot, which was too few. The security review T1016 (docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md, 2026-12-23, made for v14.0.0 before this question) finds no fix inside emage.code. Some settings make misuse harder, none closes it. Plan: owner you (isolation) and devops-engineer (documentation); fix none possible in the harness; only you can close it: the GitLab server runs with a limited token under a separate OS user, in a container or in a virtual machine that the agents cannot read, and the account of the agents holds no glab or git login; GitLab and the client vendors could only reduce it. Deadline: the review on 2027-01-28, so v14.0.0 must be tagged before that day. Your acceptance for v13.0.0 does not cover v14.0.0.

Options (label: description), verbatim:
- "Accept for v14.0.0 (Recommended)": SEC-T660-01 ships in v14.0.0 as a known risk. The release document names it with T1016, this question's section in plan-241 with its commit and date, and the review on 2027-01-28. The acceptance covers v14.0.0 only.
- "Isolate first": The release waits. You move the GitLab server and its token to a separate user, container or virtual machine and remove the glab and git logins from the account of the agents. Then the security engineer checks SEC-T660-01 again.

### Question for v14.0.0: SEC-T665-01

> SEC-T665-01 (SECURITY:MEDIUM; your own programs can read the GitLab token file, and the token can reach the disk): accept it for v14.0.0? What it means: with the recommended setup the token lies in a file in memory, not on disk. Two gaps remain. Every program that runs as you, an agent included, can read that file. And your computer can write memory to disk when it swaps or hibernates; without encryption the token is then readable there. Who can read the file: the same agents and sessions as in SEC-T660-01, on all six clients; Codex and Antigravity are new since v13.0.0, and no agent of emage.code has run in either yet. The swap and hibernation part depends on your computer, not on the client. The security review T1016 (docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md, 2026-12-23, made for v14.0.0 before this question) finds no fix inside emage.code: it can neither separate your programs from each other nor control swap and hibernation. Plan: owner you (isolation) and devops-engineer (documentation); fix none possible in the harness; only you can close it: the GitLab server runs with a limited token under a separate OS user, in a container or in a virtual machine that the agents cannot read, the account of the agents holds no glab or git login, and swap and hibernation are encrypted or switched off; GitLab and the client vendors could only reduce it. Deadline: the review on 2027-01-28, so v14.0.0 must be tagged before that day. Your acceptance for v13.0.0 does not cover v14.0.0.

Options (label: description), verbatim:
- "Accept for v14.0.0 (Recommended)": SEC-T665-01 ships in v14.0.0 as a known risk. The release document names it with T1016, this question's section in plan-241 with its commit and date, and the review on 2027-01-28. The acceptance covers v14.0.0 only.
- "Isolate first": The release waits. You set up the isolation of SEC-T660-01 and encrypt or switch off swap and hibernation. Then the security engineer checks SEC-T665-01 again.

### Question for the root refresh

> Do you approve refreshing the 20 installed files in this repository's root in the merge request of plan-241? Six are the MCP configurations of the clients: only the Playwright version changes, from 0.0.83 to 0.0.87. The other fourteen are the installed copies of two commands and one skill, whose text now names Codex and Antigravity, and the installer's own file list. A trial in a separate copy changed exactly these 20 files.

Options (label: description), verbatim:
- "Yes, refresh (Recommended)": The installer refreshes these 20 files, and the change goes into the merge request.
- "Not now": The root keeps the old files, and the difference stays declared in the test baseline. This does not hold back the release.

**The user's answers:** recorded in Addendum 4, verbatim, after they are given.

## Addendum 4 (2026-12-23; the orchestrator's record): the user's answers, and the root refresh

The questions of Addendum 3 were committed as `aa812aecc0e1350865f1569eb02793fec7e95bfb` and pushed on `agent/orchestrator/plan-241` before they were asked. They were put to the user on 2026-12-23 in one dialog. A script compared the dialog with version 2 of T1016: both questions and all options are identical. The answers, option labels verbatim:

| Finding | Grade | Release | The user's answer, verbatim | Question date |
|---|---|---|---|---|
| SEC-T660-01 | `SECURITY:MEDIUM` | v14.0.0 | "Accept for v14.0.0 (Recommended)" | 2026-12-23 |
| SEC-T665-01 | `SECURITY:MEDIUM` | v14.0.0 | "Accept for v14.0.0 (Recommended)" | 2026-12-23 |

Both acceptances cover v14.0.0 only (ADR-011). They rest on T1016, version 2 (2026-12-23). The deadline is the review on 2027-01-28, so **2027-01-27 is the last possible day for the tag**. What voids them is listed in version 1 of T1016.

The release document (T1018) and the verdict (T1022) cite: "plan-241 Addendum 3, recorded in commit `aa812aec`, question put on 2026-12-23", and for the answers this addendum. This merge request is squashed, so that commit does not reach `develop`; it stays reachable through the merge request's own ref. The merge request and the squash commit are added in Addendum 5. Before the first publishing step the orchestrator compares the verdict's record with Addendum 3 and this addendum, with each finding's id, grade and question date (items 54.1 and 54.2), and stops if anything differs.

The rows of both findings and item 43 in `docs/tracked-debt.md` still name v13.0.0. They are updated on the release branch, where T1021 reviews them (rule 1 of that file).

**The root refresh.** The user's answer, verbatim: "Yes, refresh (Recommended)". The installer changed exactly the 20 declared files, byte for byte as in the trial, and `tests/_baselines/root-install-drift.json` is empty again.

**Next:** the full suite on the final commit, the merge into `develop`, then the release branch (T1017, T1018).

## Addendum 5 (2026-12-23; the orchestrator's record): the first merge request is merged, the cited commit, and the release branch

**Merge request !776** is merged: pinned to `9f765ab7` and squashed into `develop` as `ced57aa8`. The files of `develop` are exactly those of the tested commit (the same git tree, `af5d3375`). The full suite ran on `9f765ab7` in a clean worktree: 3297 tests, no failure, the same 24 optional tests skipped. Both pipelines passed (3240835992 and 3240835902).

**The cited commit.** The questions of Addendum 3 were recorded in commit `aa812aecc0e1350865f1569eb02793fec7e95bfb` and pushed before they were asked. The squash does not put that commit on `develop`. It stays reachable on GitLab through `refs/merge-requests/776/head` (`9f765ab7`), of which it is an ancestor, and the text of Addendum 3 is in `develop` from `ced57aa8`. The release document and the verdict cite: "plan-241 Addendum 3, recorded in commit `aa812aec` (merge request !776, squashed into `develop` as `ced57aa8`), question put on 2026-12-23". For the answers they cite Addendum 4, commit `9f765ab7` of the same merge request.

**The release branch** `release/v14.0.0` starts from `develop` at `b91e1ac9`. Its first commit holds this addendum, the full briefs of the three gates and the verdict (T1019 to T1022), and three changed entries in `docs/tracked-debt.md`: the rows of SEC-T660-01 and SEC-T665-01, and item 43. They now name the user's acceptance for v14.0.0. T1021 reviews them (rule 1 of that file).

**Next:** the release manager sets the version markers (T1017) and writes the release document (T1018), in this order. Then the probe tag, with the user's approval at that moment, and the three gates.

## Addendum 6 (2026-12-23; the orchestrator's record): the markers and the release document, and the start of the gates

**T1017** (`fec1daf1`) and **T1018** (`6bbe2a30`) are accepted. The nine markers name v14.0.0. `docs/releases/v14.0.0.md` has 35 KB; the document of v13.0.0 has 54 KB. `verify-release-docs.py --tag v14.0.0` reports only the 13 pending verdict lines.

**A blocker, solved.** `check-version-consistency.py` reads a path to an older release document as a statement about the current release. Two rows under "Accepted risks" in `docs/tracked-debt.md` had such a path, so the gate, one test and the pipeline would have failed. The rows now say "that version's release document". Nothing else in them changed. T1021 reviews them with the other changes of that file.

**What the orchestrator checked,** in throwaway projects and at the sources:

| Statement in the document | Result |
|---|---|
| An update removes the old `gitlab` flags without a message, keeps `readonly` and the deny line, and names the four removed servers | Confirmed on Claude Code, from v13.0.0 to this branch |
| On Codex a change inside the generated block is lost without a message; a table below the block stays, and the installer says what it leaves out | Confirmed |
| `claude mcp add-json` with `"alwaysLoad": true` | Claude Code 2.1.314 writes the entry (tried with a temporary home folder). That this entry wins and loads the tools at the start is the vendor's statement |
| A scheduled prompt cannot start a command that only the user may start | The vendor's statement |
| The quoted messages, the 13 commands and the replacements of the five old settings | Confirmed in the code |
| Text sizes and benchmark numbers | Measured again, and compared with the report |

**One passage of the wiki was wrong.** `docs/wiki/mcp-servers.md` advised `claude mcp add --scope local` to have a server's tools from the start. That command has no option for `alwaysLoad`. The page now shows `claude mcp add-json`.

**Two small points for T1022,** so that no gate has to report them again:

- K-52 compares the browser's version number with Google's stable version without a date. It gets "On 2026-12-23".
- MI-2 shows the line that blocks the three tools only in JSON. In Codex it belongs into the TOML line `env = { GITLAB_PERMISSION_MODE = "modify", GITLAB_DENIED_TOOLS_REGEX = "..." }`.

**Next:** T1019, T1020 and T1021 start on the commit that holds this addendum. The probe tag is asked of the user separately. It adds no commit, so the gates and the probe see the same files.

## Addendum 7 (2026-12-23; the orchestrator's record): the results of T1019 and T1020, a correction of the installer, and two added tasks

**T1019** (qa-engineer), `docs/artifacts/qa-gate-release-v14-v1.md`: **FAIL**. One step of the Migration Guide destroys data. A user who follows MI-9 and adds Codex or Antigravity to a project that already has emage.code gets two empty task lists, without a message and without a copy (QA-T1019-01, High). The rest works as the document says: 3297 tests without a failure, every new install, all five updates from v13.0.0, the four cases of this release and the rollback. The seven other findings are about texts and messages.

**T1020** (tech-lead), `docs/artifacts/tech-lead-release-v14-v1.md`: **CONDITIONAL_PASS**. B-1 to B-7 match the code, and none is missing. One gap must be closed before the tag: in Cline the old `gitlab` and `playwright` servers go on running, but the document says that the update installs the new ones (TL-T1020-01; QA-T1019-02 is the same gap). The thirteen other findings are texts.

**T1021** (security-engineer) is not finished. Its report is recorded here when the gate is closed.

**What the orchestrator checked:**

| Statement | Result |
|---|---|
| Without `--update` the installer empties the task lists | Confirmed in a throwaway project with three task rows: exit 0, nothing on stderr, no row left. The same happens when the same platform is installed a second time. In all, ten files under `docs/` and `AGENTS.md` lose what the user wrote in them. With `--update` the ten files stay |
| A first install replaces an own `AGENTS.md` without a message | Confirmed. For an own `CLAUDE.md` there is a message, but no copy |
| `GITLAB_MCP_OAUTH=true` stops the server in our entry (QA-T1019-03) | Confirmed in the code of 3.1.2 (`build/index.js:1007-1020`) |
| The three GitLab tools are new in this version (TL-T1020-04) | Confirmed: none of them is in 2.2.5, all three are in 3.1.2 |

**Decision: the installer is corrected, not only the text.** QA's new text for MI-9 would be enough for the verdict. But the loss does not need MI-9: it happens to everyone who runs the installer a second time without `--update`, in v13.0.0 too. For the MCP files the installer already follows the rule that a second run never loses the user's content. It now gets the same rule for `docs/`, `AGENTS.md` and `CLAUDE.md`. "Not in scope" above calls a change of the installer's tests right before the release the larger risk. That still holds for SEC-T950-01 and -02, which can wait without harm. A silent loss of data cannot. The change is small, its tests come first, and the tech lead, the security gate and QA look at it before the verdict.

**Two added tasks:**

| Task | Owner | What |
|---|---|---|
| T1026 | orchestrator | The installer keeps the files that a project has in `docs/`, and saves an own `AGENTS.md` or `CLAUDE.md` before it writes its own. Review: tech-lead |
| T1027 | orchestrator | The same corrections in the guides outside the release document |

**Where each finding goes:**

| Finding | Task |
|---|---|
| QA-T1019-01, -05 | T1026; T1022 (MI-9, Install); T1027 (setup guides, Quick Start) |
| QA-T1019-02, TL-T1020-01 | T1022 |
| QA-T1019-03 | T1022; T1027 (`implementation/PREREQUISITES.md`) |
| QA-T1019-04 | T1022; T1027 (README, five pages of the wiki, the template) |
| QA-T1019-06, -07 | T1022; the size of the browser also T1026 and T1027 |
| QA-T1019-08 | A row in `docs/tracked-debt.md` (T1027). The rule that gives the false alarm protects real tokens, so it is not changed right before a release |
| TL-T1020-02 to -13 | T1022; -03 also T1027 |
| TL-T1020-14 | T1026 (help text) and T1027. The tech lead proposed to do this after the release, so that QA's result stays valid. The installer changes now, so QA checks again anyway |

**One point of Addendum 6 is withdrawn.** On Codex nobody needs the line that blocks the three GitLab tools: the entry of emage.code offers 44 tools there, and the three are not among them (tech lead; checked in `.codex/config.toml`). MI-2 says this instead of showing the line in TOML.

**Order:** T1026 with its review, then T1027, then the first commit of T1022. On that commit QA checks again and the security gate reads the changes. The verdict follows after a full suite on the final commit. T1026 moves the lines of `scripts/install.sh` that MI-12 names, so T1022 reads them again (item 4).

## Addendum 8 (2026-12-24; the orchestrator's record): T1026 and T1027, the review of the tech lead, and the correction of the guides

**Done:** T1026 (`95f9972a`) and T1027 (`0585f367`), both on `release/v14.0.0`. On `0585f367` the pipeline of the branch is green (3241433383, 7 jobs), and the full suite passes in a clean worktree: 3313 tests, 24 of them skipped.

**Review** (tech-lead), `docs/artifacts/tech-lead-t1026-t1027-v1.md`: **FAIL**, because of one piece of advice in the guides. Three of them said: add an assistant with `--update`. This deletes files of the user in the folder of that assistant, and at the end also in the folder of the main one. The installer is right and needs no change before the tag.

**What the orchestrator checked, in throwaway projects:**

| Statement | Result |
|---|---|
| `--update` deletes files of the user when an assistant is added (TL-T1026-01) | Confirmed for Claude Code, Cline and GitHub Copilot as the new assistant, and for Claude Code as the main one. Without `--update` no file is lost. Apart from the user's files the two results are the same, in the five pairs with Opencode as the main assistant |
| A file at the same path as one of ours is replaced without a message (TL-T1026-02) | Confirmed in five folders with `--platform all`; `--dry-run` does not name it either, and v13.0.0 does the same. In `.codex/` and `.agents/` the installer stops and names the file. MCP configurations are merged |
| Own lines in an installed `AGENTS.md` are lost without a message (TL-T1026-03) | Confirmed, with and without `--update`. For `CLAUDE.md` there is a note, but no copy |
| `.github/actions/`, `SECURITY.md` and `renovate.json` are deleted (TL-T1026-09) | Confirmed for `--update` and for `--projections-only` |
| Two public databases do not have the advisories of the two old servers (TL-T1026-07) | Confirmed on 2026-12-24: OSV and the GitHub Advisory Database give no result for either version |

**The advice was the orchestrator's own mistake.** Its trial compared the task lists and our files. It did not look at the user's files in the folder of the main assistant after the last run.

**Where each finding goes:**

| Finding | Where |
|---|---|
| TL-T1026-01 | Quick Start and both setup guides, corrected with this addendum. MI-9 in T1022. QA's text R-1 for MI-9 advised `--update`, because the old installer emptied the task lists. T1026 has ended that, so R-1 is not used |
| TL-T1026-02 | Quick Start and README, corrected with this addendum; Install in T1022. The message of the installer and its help text: a row in `docs/tracked-debt.md` |
| TL-T1026-03, -04, -05, -09 | Rows in `docs/tracked-debt.md`, due at the next change of the installer |
| TL-T1026-06 | `implementation/PREREQUISITES.md`, corrected with this addendum; MI-2 in T1022 |
| TL-T1026-07 | `docs/wiki/mcp-servers.md`, corrected with this addendum; MI-1 in T1022. The security gate had approved the old wording, so it reads the new one |
| TL-T1026-08 | The next paragraph |

**The review class of T1026 and T1027 is security-relevant** (ADR-018 § 2 names `scripts/`, `implementation/PREREQUISITES.md` and `docs/wiki/mcp-servers.md`). So the merge needs the review of the tech lead and one of the security engineer. T1021 reads everything from `6c333609` to the tip of the branch, and it grades three points that the tech lead left without a grade (S-1 to S-3 of the report).

**Order:** the tech lead checks the changed paragraphs. Then come the first commit of T1022, the security engineer's review of the whole range, and QA's second check on that commit. The paragraph of MI-9 is the tech lead's text, so somebody else checks it before the verdict.

## Addendum 9 (2026-12-24; the orchestrator's record): the second check of the tech lead, the release document after the gates, and the second round of T1021 and T1019

**Second check of the tech lead** on `ae3b5e33`, `docs/artifacts/tech-lead-t1026-t1027-v2.md`: **CONDITIONAL_PASS**. The blocking finding TL-T1026-01 is closed in the three guides, and the pipeline of the branch is green on the same commit (3241582243, 7 jobs). Two small conditions were due with the first commit of T1022. Both are met:

| Condition | What was missing | Done in |
|---|---|---|
| C-1 (TL-T1026-10) | An install for Claude Code, Opencode or GitHub Copilot deletes a command of the user with the name `prepare-release`, also without `--update` | Quick Start and README: `9d29701a`. Release document: `699e6a19` |
| C-2 (TL-T1026-11) | TL-T1026-02 and -03 are medium, but `docs/tracked-debt.md` and the release document said that no open item is above LOW | The same two commits |

The orchestrator has compared these places with the tech lead's texts. They are equal, except that the release document has one more sentence and one more half sentence in "Your own files", and both are right. So the tech lead does not check them again.

**A correction of Addendum 8.** It says: "Without `--update` no file is lost." That holds for the files that were tried, but not for an own command `prepare-release`. The orchestrator has confirmed this for the three assistants, with the new installer and with that of v13.0.0: the file is gone, and no message names it.

**T1022, first commit:** `699e6a19`. The release document now holds the merged texts of the gates. The release manager tried the update, the loop of MI-3, the rollback and the way forward again, and made some places clearer that were not in the list, above all for Cline. The orchestrator has read the whole document. It is shorter than that of v13.0.0 (41,226 bytes instead of 54,344). The gate verdicts, the release verdict and the result of the test tag are still open.

**One more change in a guide,** made with this addendum: `docs/wiki/cline-setup.md` now also says that the new `gitlab` server does not start with an old flag such as `--read-only` (code of 3.1.2, `build/removed-config.js`). MI-2 already said it.

**The second round** starts on the commit of this addendum:

| Task | What | Result |
|---|---|---|
| T1021 | The security engineer reviews everything after `6c333609`, because the class of T1026 and T1027 is security-relevant, and grades the points that the other gates could not grade | `docs/artifacts/security-review-t1026-t1027-v1.md` |
| T1019 | QA checks its eight findings again, installs with files of the user in every folder that the installer touches, and follows the Migration Guide from v13.0.0 word for word. It is also the independent check of MI-9, because that paragraph is the tech lead's text | `docs/artifacts/qa-gate-release-v14-v2.md` |

The report of the security gate itself is still recorded here when the gate is closed.

## Addendum 10 (2026-12-24; the orchestrator's record): the review of the security engineer, the second check of QA, and the end of T1019, T1026 and T1027

**Security engineer** on `03e0f6b2`, `docs/artifacts/security-review-t1026-t1027-v1.md`: **PASS**. T1026, T1027 and the changed release document may be merged from the security side. The six new findings are LOW, and the installer needs no change before the tag. The review also grades the points that the other gates had left without a grade (its section 3). Only one of them is MEDIUM, and it is closed: the document said that the update installs the new servers, but in Cline it does not.

**QA** on the same commit, `docs/artifacts/qa-gate-release-v14-v2.md`: **CONDITIONAL_PASS**. The FAIL of version 1 is lifted: in 196 of 196 trials with two installs one after the other, every file in `docs/` stayed as it was. Six new findings are sentences in the guides that were wrong or left something out, two medium and four low.

**What the orchestrator checked, in throwaway projects:**

| Statement | Result |
|---|---|
| With `rsync` a run opens a folder that the user closed (SEC-T1026-01). For the folders of the assistants the security engineer had only read this in the code | Confirmed for `.claude/`, `.github/`, `.opencode/`, `.cline/` and `.clinerules/`, with this installer and with that of v13.0.0, with and without `--update`. `.agents/` and `.codex/` stay closed |
| `--update` deletes `.github/pull_request_template.md`, a single `ISSUE_TEMPLATE.md`, and own files in three folders of `implementation/runtime/` (QA-T1019-09) | Confirmed with both installers, and no message names them. `dependabot.yaml` stays |
| One run leaves the other assistants of a project at the old servers (QA-T1019-11), the loop of MI-3 goes on after an error (-12), and `--projections-only` deletes own files (-14) | Confirmed |

**Where each finding goes** (texts in `03ec9798`, rows in `4b6856fc` and `03ec9798`):

| Finding | Where |
|---|---|
| SEC-T1026-01 | Known Issues of the release document; a row in `docs/tracked-debt.md` |
| SEC-T1026-02, -03 and -04, and the rest of TL-T1020-01 | Rows in `docs/tracked-debt.md` |
| SEC-T1026-05 | Rollback Plan, the sentence on Cline |
| SEC-T1026-06 | Quick Start, the row on the saved copies |
| QA-T1019-09 | Step 1 of the Migration Guide; the row TL-T1026-09 |
| QA-T1019-10 | MI-9 and both setup guides |
| QA-T1019-11, -12 and -13 | Step 3, the loop of MI-3, and the Rollback Plan |
| QA-T1019-14 | Quick Start |

The orchestrator took the texts from the two reports with a script and compared them word for word. Three places differ on purpose. In step 1 `dependabot.yaml` is added, because the installer keeps it. For two sentences of the security engineer QA had a better form (T-8 and T-9), with the same content. The release manager did not make these changes, so it reads the whole document before the verdict. The independent check of T1022 covers them too.

**Done:** T1019, T1026 and T1027. QA's conditions C1 to C3 are met. C4 (the full suite and the pipeline on the final commit) and C5 (the test tag is deleted before the real tag) go to T1022.

**After the release, one batch for the installer:** 13 rows of `docs/tracked-debt.md` wait for the next change of `scripts/install.sh`: SEC-T950-01 and -02, TD-T1027-01, TL-T1020-01, TL-T1026-02 to -05 and -09, and SEC-T1026-01 to -04.

**Still open in this release:** the report of the security gate (T1021), the test tag, and the verdict (T1022).

## Addendum 11 (2026-12-31; the orchestrator's record): the release runner is updated, and the end of T1021

**The security gate, version 1** (`docs/artifacts/security-review-t1021-release-v14-v1.md`, on `6c333609`): FAIL, only because of SEC-T1021-01 (HIGH). The kernel under the release runner was not checked, and it did not have the fixes of known flaws. The report was held back until the host was patched.

**Done on 2026-12-31, with the user's approval:** the host of the release runner was updated to Proxmox VE 9.3.1 and restarted (kernel 7.0.14-37-pve). In the runner's container Docker Engine is now 29.10.2, containerd 2.4.3, runc 1.5.3 and GitLab Runner 19.7.0. A job on runner #59129270 printed the new kernel, before and after the update of the container. The user locked the runner to emage.code; GitLab's API shows `locked = true` and one project.

**The security gate, version 2** (`docs/artifacts/security-review-t1021-release-v14-v2.md`, on `75c2e187`): **CONDITIONAL_PASS**. SEC-T1021-01 and SEC-T1021-04 are closed, and no finding graded CRITICAL or HIGH is open.

**What the orchestrator checked:**

| Statement | Result |
|---|---|
| The minimum for the kernel in version 1 was too low: CVE-2026-145930 is fixed in 7.0.14-33 | Confirmed in Proxmox's forum thread |
| GHSA-xvf6-j2xc-68w3 (runc) and GHSA-mg9q-2m7w-vv47 (containerd) do not apply to this runner | Confirmed in both advisories: Docker does not use `tmpcopyup`, and no job restores a checkpoint |
| The four Conditions lines for T1022 are those of version 1 | The same, compared by a script |

The five texts of section 3 are in `docs/wiki/mcp-pin-bump-checklist.md` and `docs/tracked-debt.md`, copied by a script.

**Still open in this release:** the user's look at three settings of the runner (`services_limit`, `tls-ca-file`, `allowed_images`), the test tag, and the verdict (T1022) with the conditions of section 4 of version 2.

## Addendum 12 (2026-12-31; the orchestrator's record): the runner's settings and the test tag

**The runner's settings after its update** (condition 2 of section 4 of the security gate, version 2): the user printed the three lines of the runner's `config.toml` in the session. `services_limit = 0`; `tls-ca-file` names a file in `/etc/gitlab-runner/certs/`; `allowed_images` holds one entry, `python:3.12-alpine@sha256:e064671ca452259bab50e8e2c7bd896e39e9a343bb06ca25234adf6fe18d0fc7`, the image of the three tag jobs. The condition is met.

**The test tag.** The orchestrator asked: "May I push the test tag `v14.0.0-gate.1` to the public GitLab project emage.code, on commit `55d2d595` of the release branch?" The user's answer on 2026-12-31, verbatim: "Yes".

- The branch pipeline 3268266890 on `55d2d595` was green (7 of 7 jobs). The annotated tag `v14.0.0-gate.1` (tag object `1d9ab8ea`) was pushed on that commit.
- **Tag pipeline 3268384655** (failed, as expected; no release was published, and `main` stayed at `6de28ab2`):

| Job | Runner | Result |
|---|---|---|
| `release-docs-gate` (19440852833) | #59129270, GitLab Runner 19.7.0 | reached "Fetching changes", then "release-docs-verify: missing required file: docs/releases/v14.0.0-gate.1.md" |
| `main-develop-drift-gate` (19440852834) | #59129270, GitLab Runner 19.7.0 | reached "Fetching changes", then "MAIN-DEVELOP DRIFT: PASS" and "RELEASE TAG TREE: FAIL" (before the release merge the tree differs from `main`) |
| `release` (19440852835) | none | skipped |

- So the silent check of the CA file (item 52 point 18) let both jobs pass on the updated runner. Condition 3 of the security gate is met.
- The orchestrator read only lines of fixed forms from the two logs. The tag was deleted locally.

**Still open in this release:** the user deletes `v14.0.0-gate.1` on GitLab before the real tag (QA-T818-04; condition C5 of QA), and the verdict (T1022).

## Addendum 13 (2026-12-31; the orchestrator's record): the verdict, the comparison and the independent check

**The verdict** (T1022, release manager): CONDITIONAL_PASS, commit `4ee6a6a5`, issued at commit `1389a549`.

**The orchestrator's comparison** (ADR-017 R1; items 54.1 and 54.2), made on `4ee6a6a5`: PASS for SEC-T660-01 and PASS for SEC-T665-01, each on its own. Compared were the finding's id and grade, the release, the user's words, the question date, the plan with its owner and fix, who can close the finding, the deadline, and the confirming review. The sources were Addendum 3 (commit `aa812aec`), Addendum 4 and the session's own log of the dialog. Nothing differed.

**The independent check** (tech lead): PASS at `4ee6a6a5`, `docs/artifacts/independent-check-t1022-v1.md`. The orchestrator recorded it in the release document with the texts of that report. Only the opening paragraph of the verdict, the field `Independent check`, its row under Gate Inputs and its line under Conditions changed; all four are on the closed list of the release gate policy.

**TL-T1022-01 (low), accepted by the orchestrator.** The document of v14.0.0 has fewer bytes than that of v13.0.0 (51,515 instead of 54,344), but more lines (350 instead of 287) and more words (7,922 instead of 7,609). The criterion "shorter" of T1018 and T1022 is met in bytes only. The orchestrator accepts this, because the added text protects files of the user.

**Still open before the merge:** the pipeline and the full suite on the final commit. **Before the tag:** the user deletes `v14.0.0-gate.1`, and the checks for the day of the tag.

## Outcome (2026-12-31)

**v14.0.0 is published.** The Release (2026-12-31T15:52:50Z) is on `41843c58`.

| Step | Record | The user's approval, verbatim |
|---|---|---|
| 1. Merge to `develop` | MR !777, merge commit `6e4c6c9f` | "Yes" |
| 2. Merge to `main` | MR !778, merge commit `a31ac028` | "Yes" |
| 3. The tag | annotated `v14.0.0` (tag object `b73c4a91`) on `41843c58` | "Yes". Before it, the user deleted the test tag; origin showed no `gate` ref before and after the push |
| 4. The tag pipeline | 3268755735 | none needed |

- **The final commit** `41843c58`: full suite 3313 OK (skipped=25); pipelines 3268409378, 3268470156 (!777) and 3268540471 (!778) green. The skip that is new since `75c2e187` is `test_every_active_task_has_a_plan`: the ledger has no active task.
- **The tag pipeline:** `release-docs-gate` (19443313967), `main-develop-drift-gate` (19443313968) and `release` (19443313969) ran on runner #59129270 and succeeded; "MAIN-DEVELOP DRIFT: PASS", "RELEASE TAG TREE: PASS". `release` passed the silent check of the CA file and the check of the CA chains before it published (items 44 and 52.18).
- **The Release body** equals `docs/releases/v14.0.0.md` at the tag (byte comparison, 51,390 bytes).
- **The day of the tag** (SEC-T1024-03, SEC-T1021-01), read on 2026-12-31: CISA's list in its version of 2026-12-30 has no entry for Chrome or the Linux kernel that the security gate had not seen; none of Google's posts since 2026-12-09 mentions an attack; Proxmox's newest advisory is of 2026-12-23, and the versions of its last three are in the host's update of 2026-12-31; runc, containerd and Docker Engine have no advisory that is newer than those of the security gate. The youngest pinned MCP package was 20 days old.
- **The drift check.** In the `develop` pipeline after !777 (3268539880) the optional job `main-develop-drift-check` failed: "develop marker version v14.0.0 is not a known git tag". This happens at every release between the merge and the tag. The orchestrator read it only after the merge of !778, because the pipeline counted as green. After the tag the check passes: "releases_behind=0".
- **The conditions of the verdict** are all met: the comparison (Addendum 13), the day of the tag, the suite and the pipeline, the test tag, and the pipeline of the real tag. The tag came before 2027-01-28.
- **Not done here:** the rows of `docs/tracked-debt.md` that this release met are not marked as met. That needs a security review (rule 1 of that file) and goes with the next change of the file.
- **The checkpoint:** `docs/checkpoints/checkpoint-050-release-v14.0.0.md`. All tasks of plan-241 are closed.
