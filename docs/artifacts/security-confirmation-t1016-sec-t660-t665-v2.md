Based on: `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v1.md` (2026-12-22, addendum 2026-12-23); `docs/artifacts/security-review-t1024-playwright-pin-v1.md`, question 4 (2026-12-23); `docs/artifacts/codex-smoke-test-v1.md` (2026-12-23); `docs/tracked-debt.md`, items 43, 49, 54.1, 54.2, 57 and 59 and row TD-T1009-01; `implementation/.codex/config.toml`; ADR-015, ADR-016, ADR-017, ADR-019; skill `validation-gates` § Verdict Rules; worktree `agent-orchestrator-plan-241` at `8cc36bce8e9248389c86564193a073cdb2a0025a` (read from the ref file) with the uncommitted edits that record the Codex test

# Security Confirmation T1016, version 2: SEC-T660-01 and SEC-T665-01, release v14.0.0

- **Date:** 2026-12-23
- **Release:** v14.0.0 (MAJOR)
- **Reviewer:** security-engineer, read-only. No shell, no client run, no token use, no GitLab call. No credential, `.env` or user settings file was opened.
- **Task:** T1016 (plan-241)
- **Purpose:** both questions to the user now cite this version (ADR-016 D1 and D2, ADR-017 R2). The questions in version 1 say that nobody has tried Codex in a running client. Since a first test on 2026-12-23 that is no longer true.

## Result

| | SEC-T660-01 | SEC-T665-01 |
|---|---|---|
| The risk | The tool lists of the agents do not protect the GitLab login | The user's own programs can read the token file, and swap or hibernation can write the token to disk |
| Grade for v14.0.0 | `SECURITY:MEDIUM`, unchanged | `SECURITY:MEDIUM`, unchanged |
| Scope | Items 49, 57 and 59 of `docs/tracked-debt.md`, unchanged | The same for reading the file. Swap and hibernation depend on the computer |
| Fix inside the harness | None possible in the harness | None possible in the harness |
| Who can close it | Only the user | Only the user |
| Deadline | The review on 2027-01-28, unchanged. The last possible day for the tag is 2027-01-27 | The same |
| Recommendation | Accept for v14.0.0, unchanged | Accept for v14.0.0, unchanged |

This is a confirmation, not an acceptance, and not the Security gate (T1021). Both findings block the Release gate until the user accepts each one for v14.0.0 or closes it.

## What changed since version 1

Two things changed in each question:
1. the sentence about Codex and Antigravity, because of the test;
2. the name and the date of the review that the question cites.

No other word of the questions or of their options changed.

## The first Codex test

Version 1 says that I must look again if a live check shows more than items 57 and 59 say. This is that look. The report is `docs/artifacts/codex-smoke-test-v1.md`. OpenAI's Dot ran the test and the user supplied the report, so I read it as the report of another agent.

- **What it shows:** Codex CLI 0.172.0-alpha.2 found the 45 skills of an installed project and listed the ten servers.
- **What it does not show:** No session started. No command ran, no agent read a file, no server started, and no approval question was seen. So the test says nothing about who can read the token, or about what stands between reading it and using it. Antigravity was not tried.
- **Its limits:** The client was a pre-release, older than version 0.179.0, for which ADR-019 read the vendor's pages. The test ran on a cloud machine, not on the user's computer, and with `develop` at `0db3c1c7`, not with the release.

**For both findings this means:**
- **Scope: unchanged.** The test shows nothing beyond items 57 and 59. What they say about Codex still comes from the vendor's pages.
- **Grade: unchanged.** In one attempt Codex could not build its sandbox and started no session. The grade does not rest on that: Opencode has no sandbox by default, and it belongs to the same findings with the same grade. None of the reasons for a new grade that version 1 names has occurred.
- **Recommendation: unchanged.** Its reason, below the questions, does not depend on the test.

## What still holds

- **Version 1 holds in everything else**, together with its addendum: the scope in detail, the reasons for the grades, the settings that I looked at and why none closes a finding, the two ways to isolate, the plan and the sources. SEC-T1016-01 stays closed. Items 49, 57 and 59 in `docs/tracked-debt.md` still have the words of version 1.
- **The second look of T1024 holds** (`docs/artifacts/security-review-t1024-playwright-pin-v1.md`, question 4). Version 1 asked for it because `servers.yaml` and the GitLab part of `implementation/PREREQUISITES.md` were about to change. `servers.yaml` changed only in the Playwright version. The changed lines about GitLab describe limits of the server, not who can read the token. No published advisory concerns `@zereight/mcp-gitlab@3.1.2`. T1024 also says that the questions can be asked unchanged; the two changes above replace that sentence.
- **"What voids an acceptance before the tag" in version 1 holds as written.** Where it says "this artifact" or "this review", it now means version 2. The edits of 2026-12-23 that record the Codex test are covered by this look, in the words that I confirmed or proposed to the orchestrator. Any later change in the places that version 1 names needs a new look.
- **If someone tests Codex or Antigravity again before the tag:** The questions say that no agent of emage.code has run in either client yet. If that changes before the questions are put, they must be corrected first. If it changes after the user's answer, the acceptance does not end for that reason alone. I must look at the result before the tag, and only a wider scope or a higher grade needs a new question.

## The questions for the user

Record both verbatim in a section of plan-241, commit and push, then ask. One question per finding.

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

**Why I recommend acceptance:** the risk exists on the user's computer whether or not v14.0.0 ships. The two new clients are optional, and holding the release back closes nothing.

## Dated statements for citation

The confirming review for v14.0.0 is this version, dated 2026-12-23, for both findings. It replaces version 1 in that role. The clause on swap and hibernation is this review's (TL-T821-01).

| Id | Grade | Dated statement |
|---|---|---|
| **SEC-T660-01** | `SECURITY:MEDIUM` | As of 2026-12-23, for release v14.0.0, made before the user is asked: no fix inside the harness exists for SEC-T660-01. The conclusion of T871 (2026-11-19), T964 (2026-12-09) and T974 (2026-12-10) still holds; their scope for Claude Code and GitHub Copilot does not and is replaced by items 49, 57 and 59. Only the user can close it: the GitLab server runs with a limited token under a separate OS user, in a container or in a virtual machine that the agents cannot read, and the account of the agents holds no `glab` or git login. GitLab and the client vendors can only reduce it. Review date 2027-01-28; v14.0.0 must be tagged before it. |
| **SEC-T665-01** | `SECURITY:MEDIUM` | As of 2026-12-23, for release v14.0.0, made before the user is asked: no fix inside the harness exists for SEC-T665-01. The conclusion of T871, T964 and T974 still holds; reading the file has the scope of SEC-T660-01, and swap and hibernation are a property of the computer. Only the user can close it, by that isolation together with encrypted or disabled swap and hibernation. GitLab and the client vendors can only reduce it. Review date 2027-01-28; v14.0.0 must be tagged before it. |

## What I could not check

- I ran nothing, compared no commits and did not repeat the test. Since T1024's commit `51fbc5a3` I know only of the texts that T1024 asked for and of the edits that record the Codex test.
- Of the report's numbers I confirmed only the ten servers, in `implementation/.codex/config.toml`. That file holds no token value.
- The list "What I could not check" in version 1 is still open. Above all, nobody has observed on Codex or Antigravity what an agent can read, or when the client asks.
