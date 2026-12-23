Based on: worktree `agent-orchestrator-plan-241` (branch ref `ccf59c612c680fef5f03d2fd2fd9c77b28070c5e`, read from the ref file); `docs/tracked-debt.md`; `docs/artifacts/security-confirmation-t974-sec-t660-t665-v1.md`, `-t964-`, `-t871-`; `docs/artifacts/security-review-t1009-codex-antigravity-v1.md`, `-v2.md`; `docs/artifacts/security-review-t978-batch-ad-v1.md`; ADR-011, ADR-012, ADR-015, ADR-016, ADR-017, ADR-019; skill `validation-gates` § Verdict Rules; `implementation/PREREQUISITES.md`; `implementation/SECURITY.md`; `implementation/knowledge/mcp/servers.yaml`; `docs/wiki/mcp-servers.md`, `codex-setup.md`, `antigravity-setup.md`; `docs/plans/plan-232-next-release.md`, `plan-241-release-v14.md`; vendor pages read on 2026-12-22

# Security Confirmation T1016: SEC-T660-01 and SEC-T665-01, release v14.0.0

- **Date:** 2026-12-22
- **Release:** v14.0.0 (MAJOR)
- **Reviewer:** security-engineer, read-only. No shell, no token use, no GitLab call. No credential, `.env` or user settings file was opened.
- **Task:** T1016 (plan-241)
- **Purpose:** ADR-016 D1 and D2, ADR-017 R2. This is a new review of both findings, made for v14.0.0 before the user is asked. It also states which parts of the earlier reviews still hold.

## Summary

| | SEC-T660-01 | SEC-T665-01 |
|---|---|---|
| Grade for v14.0.0 | `SECURITY:MEDIUM`, holds | `SECURITY:MEDIUM`, holds |
| Scope | Wider than in the question for v13.0.0 | The read part is wider in the same way; swap and hibernation unchanged |
| Fix inside the harness | None possible in the harness | None possible in the harness |
| Who can close it | Only the user | Only the user |
| Deadline | Review on 2027-01-28, kept | The same |
| Recommendation | Accept for v14.0.0 | Accept for v14.0.0 |

**The scope grows for two reasons:**
1. Codex and Antigravity are new.
2. The questions up to v13.0.0 named only the agents with a shell on Claude Code and GitHub Copilot. That was too few. The other 13 agents can read the token file with the file tool. T871, T964 and T974 all missed this (SEC-T1016-01 below).

## Scope in v14.0.0

"The credentials" means the GitLab token file and the logins of `glab` and git. The first two columns apply to both findings.

| Platform | Who can read the credentials | What stands between reading and using them |
|---|---|---|
| Claude Code | The 15 agents with `execute` and the session, through Bash. The other 13 agents hold `Read`: in auto mode it reads outside the project without a question, in manual mode after one | Bash asks in manual mode. The Bash sandbox is off by default |
| GitHub Copilot / VS Code | The 15 agents and the session, through the terminal. The other 13 hold `read`; the vendor's page mentions an approval for reads outside the workspace (indirect) | Terminal approval. The sandbox is off by default |
| Opencode (1.x) | The 15 agents with `execute`, the built-in agents and the user's own agents (K-23). The other 13 are denied the default `gitlab-mcp` directory only | Nothing by default. The vendor says that it "does **not** sandbox the agent" |
| Cline | The session (no agent files) | The client's own approvals. I found no sandbox |
| Codex | Every agent, the session and the client's own agents, through the shell | The default sandbox has no network, so a command that uses the token needs an approval. It limits commands only |
| Antigravity | Every agent, the session and the client's own agents, with `read_file`. The CLI does not ask in mode `auto`; the App asks | Commands run in a sandbox without network. Leaving it needs an approval or, in `auto`, an automatic check |

**Counted in the worktree:**
- Antigravity, all 28 generated files: 28 have `read_file` and `inheritMcp: false`, 15 have `run_command`.
- Opencode, all 13 generated files without `execute`: each has `bash: deny`, `task: deny`, the four `read` denies and the `external_directory` deny. T871, T964 and T974 had read one of the 13.
- Since v13.0.0 four agent sources changed. None gained or lost `execute`.

### Item 49: correct, with three additions

The counts and points (a), (b) and (d) are exact. Append:

> Added by T1016 (2026-12-22): for the 13 agents the denies cover only directories named `gitlab-mcp`. The logins of `glab` (`~/.config/glab-cli`) and git (`~/.git-credentials`) are guarded only by the `external_directory` question. All of this holds for Opencode 1.x only; 2.x is not supported, uses other key names and allows outside paths by default. The two orchestrators hold a shell themselves and are among the 15, so (c) adds no further reader.

### Item 57: correct in substance, not complete

It leaves out the Antigravity session, the clients' own agents, the `glab` and git logins, the modes that ask, and the limit of the deny rules. Replace the text with:

> Scope of SEC-T660-01 and SEC-T665-01 on the two new platforms, for the question of item 43. **Codex:** every agent, the session and Codex's own agents have the shell and can read the token file and the logins of `glab` and git; the pages read describe no read limit in the default sandbox. That sandbox has no network, so using the token from a command needs an approval (yours, or that of a second model with `approvals_reviewer = "auto_review"`) or a setting of the user. It limits commands only, not the web search or the MCP servers. An exported token is in the environment of every command by default (SEC-T1009-06). **Antigravity:** every agent, the session and the client's own agents can read the same files with `read_file`: without a question in the CLI's mode `auto` (the default where it is offered), under Turbo and under `always-proceed`, otherwise after a question. The 15 agents with `run_command` also reach them with a command outside the sandbox, which needs an approval or, in `auto`, an automatic check. The user can narrow this with `read_file(...)` deny rules; they hold for `read_file` and sandboxed commands, not for a command outside the sandbox (SEC-T1009-03). All from vendor pages, not observed (TD-T1009-01). A release condition.

### New item 59

> Scope of SEC-T660-01 and SEC-T665-01 on the three older clients that item 49 does not cover, for the question of item 43. **Claude Code:** the 15 agents with `execute` and the session, through Bash; the other 13 hold `Read` and can read the token file and the logins of `glab` and git, without a question in auto mode and after one in manual mode. **GitHub Copilot / VS Code:** the 15 and the session, through the terminal; the other 13 through `read`, by the vendor's page after an approval (indirect). **Cline:** the session. From vendor pages read on 2026-12-22 (T1016). A release condition.

### Rows under Accepted risks

- **SEC-T660-01:** replace "on Claude Code, GitHub Copilot and Cline every shell-holding agent and the session reach the token" with "and item 59 for Claude Code, GitHub Copilot and Cline, where the question for v13.0.0 named only the agents with a shell".
- **SEC-T665-01:** replace "(on Codex every agent has the shell, and on Antigravity every agent has `read_file`: item 57)" with "(on Codex every agent has the shell; on Claude Code, GitHub Copilot and Antigravity the agents without one can read the file with the file tool: items 57 and 59)".
- **Paragraph "By due point":** "items 57 and 58" becomes "items 57, 58 and 59".

## Is there a fix inside the harness?

**No.** T871's rows H1 to H7 still hold. I looked at these new means:

| Means | What it does | Why it does not close the findings |
|---|---|---|
| Codex `enabled_tools` and an approval for each call; Antigravity `disabledTools`, `inheritMcp: false` and tool lists | Limit the path through the GitLab server | The token is read with a shell or a file tool, and every role needs to read files |
| GitLab server 3.1.2: `GITLAB_PERMISSION_MODE`, `GITLAB_DENIED_TOOLS_REGEX`, `GITLAB_ALLOWED_PROJECT_IDS`, `GITLAB_TOOLS`, `GITLAB_TOOLSETS` | Limit what this server does | None stops a program that holds the token |
| Codex permission profile with `deny` (beta) | Sandboxed commands cannot read a path | Approved commands outside the sandbox and MCP servers are not covered. Codex ignores it if any loaded file sets `sandbox_mode`. In the project file it would override the user's own profile, which ADR-019 D5 rules out |
| Codex `ignore_default_excludes = false` | Removes an exported token from the commands' environment | The token file stays readable |
| Antigravity deny rules and terminal sandbox | Block a path for `read_file` and sandboxed commands | They are the user's own settings, and a command outside the sandbox is not stopped |
| Hooks (Antigravity, Codex, Cline) | Can refuse a call that names the path | Antigravity's fail open on an error; Codex calls them "not a complete enforcement boundary"; a command can reach a file without naming it |
| Claude Code `blockReadsOutsideWorkingDirectories` and Bash sandbox; VS Code terminal sandbox | The first stops the file tools outside the project; the sandboxes limit commands | Anthropic: "Bash sandboxing isn't a security boundary". Microsoft: sandboxed processes "still run under your account". They live in settings files that the installer never writes |

**What "none possible" does not mean.** emage.code could write some of these settings itself and does not: the two Codex settings, hooks, and `blockReadsOutsideWorkingDirectories`. Each makes misuse harder on one client. None closes a finding. I recommend a design task after v14.0.0 that starts with the two settings that only tighten: `ignore_default_excludes = false` and `blockReadsOutsideWorkingDirectories`.

## SEC-T660-01: the tool lists do not protect the GitLab login

**1. Grade.** `SECURITY:MEDIUM` holds. Codex and Antigravity add readers. They do not raise the damage, and on both the default sandbox puts a step between reading and using the token that the four older clients do not have by default. The skill says that the highest grade that fits counts, so I checked HIGH. I keep MEDIUM because:
- an agent must first be misled or fail, and then act against its instructions;
- the damage ends at the role of the login and at the branch protection on the server;
- the harness grants no permission (constraint 5), and no required control is missing (T1009 for the two new clients).

I would grade again if a generated file or a guide switched off a sandbox or a question, or if a live check showed that the token can be used without the steps above. A token value in a generated file, or advice to keep one unencrypted, would breach constraint 6. No acceptance covers that.

**2. Scope.** The table above; items 49, 57 and 59.

**3. Fix inside the harness.** None possible in the harness.

**4. Who can close it outside.** Only the user. There are two ways, and they are not equal:
- **Closes it:** the `gitlab` server runs under a separate OS user, in a container or in a virtual machine, and holds the limited token there. The account that runs the agents cannot read it and holds no `glab` or git login.
- **Reduces it:** the agents run isolated with only the limited token. They can still read and use that token, so it closes the finding only if the token can do no more than the tool lists. An `api` token of a Developer can do more.

GitLab and the client vendors can only reduce it.

**5. Plan.**
- **Owner:** the user (isolation) and devops-engineer (documentation).
- **Fix:** none possible in the harness.
- **Deadline:** the review on 2027-01-28, which I keep. It is 37 days ahead and the day of the token renewal. **The tag must come before it, so 2027-01-27 is the last possible day.** On the review date the owner records the outcome in `docs/tracked-debt.md` (ADR-015 O3).
- **Passed deadline:** none since v11.0.0.

## SEC-T665-01: the token file in memory

**1. Grade.** `SECURITY:MEDIUM` holds, for the same reasons. The harness does not write the token to disk, so I see no breach of constraint 6 in the default setup. The acceptance does not cover a token kept on purpose on an unencrypted disk.

**2. Scope.**
- **Reading the file:** as SEC-T660-01, on all six platforms.
- **Swap and hibernation:** a property of the computer, the same on every client.
- **After a read:** the token goes to the model provider. Codex and Antigravity also keep session transcripts on disk. Revoke a token that an agent has read.

**3. Fix inside the harness.** None possible in the harness. It cannot separate programs of the same user, and it does not control swap or hibernation.

**4. Who can close it outside.** Only the user, with the first way above together with encrypted or disabled swap and hibernation. GitLab and the client vendors can only reduce it.

**5. Plan.** Owner, fix, deadline and last tag day as for SEC-T660-01. It never had a passed deadline.

## Earlier reviews and what I read again

| Review | Date | Made for | What I take from it |
|---|---|---|---|
| T871 | 2026-11-19 | v12.0.0 | The conclusion "no harness fix" and rows H1 to H7. Its scope for Claude Code and GitHub Copilot does not hold |
| T964 | 2026-12-09 | v12.1.0 | The same |
| T974 | 2026-12-10 | v13.0.0 | The same |
| T978 | 2026-12-12 | GitLab server 3.1.2 | The token handling is unchanged and no role gained a tool |
| T1009 v1, v2 | 2026-12-22 | !775 | Codex and Antigravity. One sentence of mine there is wrong (SEC-T1016-01) |

**For the release document:** the confirming review for v14.0.0 is this artifact, dated 2026-12-22. The swap and hibernation clause is this review's (TL-T821-01).

**Read again in the worktree:**
- the debt file, the ADRs named above and the skill;
- the GitLab parts of `PREREQUISITES.md` and `mcp-servers.md`, `SECURITY.md`, both setup guides, the `gitlab` entry and all six platform manifests;
- the 41 generated agent files counted above and samples for Codex, Claude Code and Copilot;
- the whole MCP diff, and the part of the code diff with the agent sources and `servers.yaml`.

**Vendor pages, saved copies:** Codex (permissions, approvals, configuration, subagents, hooks, MCP) and Antigravity (permissions, sandbox, subagents, hooks, MCP, plugins, workspace trust).

**Vendor pages, read online on 2026-12-22:**
- Claude Code: [sandboxing](https://code.claude.com/docs/en/sandboxing), [sandbox setup](https://code.claude.com/docs/en/sandbox-setup.md), [sandbox reference](https://code.claude.com/docs/en/sandbox-reference.md), [permissions](https://code.claude.com/docs/en/permissions.md), [permission modes](https://code.claude.com/docs/en/permission-modes.md), [settings](https://code.claude.com/docs/en/settings-reference.md)
- VS Code: [agent sandboxing](https://code.visualstudio.com/docs/agents/run/agent-sandboxing), [approvals](https://code.visualstudio.com/docs/agents/run/approvals)
- Opencode: [permissions](https://opencode.ai/docs/permissions/), [SECURITY.md](https://raw.githubusercontent.com/anomalyco/opencode/dev/SECURITY.md)
- Cline: [.clineignore](https://docs.cline.bot/customization/clineignore.md)
- GitLab: [fine-grained tokens](https://docs.gitlab.com/auth/tokens/fine_grained_access_tokens/), [their REST permissions](https://docs.gitlab.com/auth/tokens/fine_grained_access_tokens_rest/)

## The questions for the user

Record both verbatim in a section of plan-241, commit and push, then ask. One question per finding.

### Question for v14.0.0: SEC-T660-01

> SEC-T660-01 (SECURITY:MEDIUM; the tool lists of the agents do not protect your GitLab login): accept it for v14.0.0? What it means: the agents run with your user's rights. An agent that is misled, for example by a hidden instruction on a web page, can read your GitLab token or the login of glab or git. It could then merge, tag, release or push as you, or pass the login on to someone who does, as far as that login allows. Who can read it: on Claude Code, GitHub Copilot, Codex and Antigravity every agent and the session, in some modes only after a question to you; on Cline the session; on Opencode the 15 agents with a shell, the built-in agents and your own agents, while the other 13 are kept out of the default token folder only. New since v13.0.0: Codex and Antigravity, which nobody has tried in a running client yet; what this question says about them comes from the vendors' pages. Also corrected: the earlier questions named only the agents with a shell on Claude Code and GitHub Copilot, which was too few. The security review T1016 (docs/artifacts/security-confirmation-t1016-sec-t660-t665-v1.md, 2026-12-22, made for v14.0.0 before this question) finds no fix inside emage.code. Some settings make misuse harder, none closes it. Plan: owner you (isolation) and devops-engineer (documentation); fix none possible in the harness; only you can close it: the GitLab server runs with a limited token under a separate OS user, in a container or in a virtual machine that the agents cannot read, and the account of the agents holds no glab or git login; GitLab and the client vendors could only reduce it. Deadline: the review on 2027-01-28, so v14.0.0 must be tagged before that day. Your acceptance for v13.0.0 does not cover v14.0.0.

Options (label: description), verbatim:
- "Accept for v14.0.0 (Recommended)": SEC-T660-01 ships in v14.0.0 as a known risk. The release document names it with T1016, this question's section in plan-241 with its commit and date, and the review on 2027-01-28. The acceptance covers v14.0.0 only.
- "Isolate first": The release waits. You move the GitLab server and its token to a separate user, container or virtual machine and remove the glab and git logins from the account of the agents. Then the security engineer checks SEC-T660-01 again.

### Question for v14.0.0: SEC-T665-01

> SEC-T665-01 (SECURITY:MEDIUM; your own programs can read the GitLab token file, and the token can reach the disk): accept it for v14.0.0? What it means: with the recommended setup the token lies in a file in memory, not on disk. Two gaps remain. Every program that runs as you, an agent included, can read that file. And your computer can write memory to disk when it swaps or hibernates; without encryption the token is then readable there. Who can read the file: the same agents and sessions as in SEC-T660-01, on all six clients; Codex and Antigravity are new since v13.0.0, and nobody has tried them in a running client yet. The swap and hibernation part depends on your computer, not on the client. The security review T1016 (docs/artifacts/security-confirmation-t1016-sec-t660-t665-v1.md, 2026-12-22, made for v14.0.0 before this question) finds no fix inside emage.code: it can neither separate your programs from each other nor control swap and hibernation. Plan: owner you (isolation) and devops-engineer (documentation); fix none possible in the harness; only you can close it: the GitLab server runs with a limited token under a separate OS user, in a container or in a virtual machine that the agents cannot read, the account of the agents holds no glab or git login, and swap and hibernation are encrypted or switched off; GitLab and the client vendors could only reduce it. Deadline: the review on 2027-01-28, so v14.0.0 must be tagged before that day. Your acceptance for v13.0.0 does not cover v14.0.0.

Options (label: description), verbatim:
- "Accept for v14.0.0 (Recommended)": SEC-T665-01 ships in v14.0.0 as a known risk. The release document names it with T1016, this question's section in plan-241 with its commit and date, and the review on 2027-01-28. The acceptance covers v14.0.0 only.
- "Isolate first": The release waits. You set up the isolation of SEC-T660-01 and encrypt or switch off swap and hibernation. Then the security engineer checks SEC-T665-01 again.

**Why I recommend acceptance:** the risk exists on the user's computer whether or not v14.0.0 ships. The two new clients are optional, and holding the release back closes nothing.

## What voids an acceptance before the tag

**It no longer holds, and the user must be asked again, if:**
1. v14.0.0 is not tagged before 2027-01-28;
2. the version, the deadline, the fix or the named closer changes;
3. the question was put before this artifact and the question were committed and pushed, or the text shown differs from the text recorded;
4. the comparison before the merge finds a missing section or a difference in id, grade, version, the user's words, the plan or the question date (items 54.1 and 54.2);
5. the grade rises, a constraint is breached, or a required control is removed or weakened.

**I must look again first, and a wider scope needs a new question, if:**
1. one of these changes between this review and the tag: `implementation/knowledge/agents/` (`tools:` lines), `implementation/platforms/`, `servers.yaml`, the permission or MCP code in `sync.mjs`, `_extras/codex/`, or the GitLab parts of `PREREQUISITES.md` and the two setup guides (apart from the text fix below);
2. the live check TD-T1009-01 shows more than items 57 and 59 say;
3. an advisory for `@zereight/mcp-gitlab@3.1.2` concerns the token.

## SEC-T1016-01 The documents name too few readers of the token file

- **Severity:** SECURITY:MEDIUM. It is the same defect as SEC-T1009-03, which I graded MEDIUM for Antigravity.
- **Category:** A01, A05
- **Location:** `implementation/PREREQUISITES.md:88`, `:190`, `:196`; the row SEC-T660-01 in `docs/tracked-debt.md`
- **Description:** The texts say that agents with a shell reach the token, and that Codex and Antigravity are "wider than on the other clients". That sentence came from my review T1009. On Claude Code all 28 agents hold `Read`, and the vendor says: "In auto mode, Claude reads files outside your working directories without a prompt by default". Line 196 also says "On every other client no mechanism exists". That is out of date for VS Code, Codex and Antigravity.
- **Impact:** The user would accept a smaller risk than the real one and does not learn of settings that help.
- **Remediation:**
  - Line 88, after the sentence that ends "than the tool list you grant.", add:
    > An agent without a shell can read the token file as well where its file tool reads outside the project ("What this does not protect", "Same user").
  - Line 190, replace "That is wider than on the other clients." with:
    > On Claude Code and GitHub Copilot the agents without a shell can read it too ("Same user" below).
  - Line 196, replace the last sentence with:
    > An agent without a shell can read the same files with its file tool: on Claude Code without a question in auto mode and after one in manual mode, on GitHub Copilot by the vendor's page after an approval. On Opencode the generated agents without `execute` are denied the default token directory only. Settings of your own can narrow this; none was verified live. Claude Code: `permissions.blockReadsOutsideWorkingDirectories: true` (v2.1.257 or later) stops the file tools outside the project. With the sandbox on, it also covers commands in your home directory but not in `/dev/shm` or `/run/user`, so deny the token directory in `sandbox.credentials.files` too. VS Code: the terminal sandbox (`chat.agent.sandbox.enabled`, off by default). Codex: a permission profile (beta). Antigravity: `read_file(...)` deny rules. None of them is a boundary. Opencode says that it does not sandbox the agent, and for Cline no sandbox was found. The role and scope table above is the control that holds on every client.
- **Owner and due:** technical-writer; the debt rows and item 59 by the orchestrator. Before the question is put, at the latest before the tag. I check the edited lines. It is a text fix and needs no question to the user.

## Observations

- **O-1, for the token renewal.** `PREREQUISITES.md` calls GitLab's fine-grained token "not usable" since the live check of 2026-10-24. GitLab's page now lists Create for issues, issue links, issue notes and milestones under "Work Item", and Create for labels. Merge is an action of its own. Such a token might do what the roles need and not be able to merge, push or tag. Test it with a throwaway token on a scratch project before 2027-01-28. It would reduce SEC-T660-01, not close it, and I would then look at the grade again.
- **O-2.** `PREREQUISITES.md` names the isolation but gives no steps. A tested recipe for the `gitlab` server under a second OS user is the most useful documentation task before the review.
- **O-3.** Whether swap is in use can be checked with `swapon --show`; no output means none. In a container the answer belongs to the host.

## Dated statements for citation

| Id | Grade | Dated statement |
|---|---|---|
| **SEC-T660-01** | `SECURITY:MEDIUM` | As of 2026-12-22, for release v14.0.0, made before the user is asked: no fix inside the harness exists for SEC-T660-01. The conclusion of T871 (2026-11-19), T964 (2026-12-09) and T974 (2026-12-10) still holds; their scope for Claude Code and GitHub Copilot does not and is replaced by items 49, 57 and 59 as worded here. Only the user can close it, by isolation as described under point 4. GitLab and the client vendors can only reduce it. Review date 2027-01-28; v14.0.0 must be tagged before it. |
| **SEC-T665-01** | `SECURITY:MEDIUM` | As of 2026-12-22, for release v14.0.0, made before the user is asked: no fix inside the harness exists for SEC-T665-01. The conclusion of T871, T964 and T974 still holds; the read part has the scope of SEC-T660-01 as worded here, and the swap and hibernation part is a property of the host. Only the user can close it, by that isolation together with encrypted or disabled swap and hibernation. GitLab and the client vendors can only reduce it. Review date 2027-01-28; v14.0.0 must be tagged before it. |

## What I could not check

- **No shell.** I compared no commits and do not know whether the worktree held uncommitted changes. I did not read the documentation diff or the rest of the code diff. For `sync.mjs` I rely on T1009 and on the generated files.
- **The user's side:** the token's scope, role and expiry, the branch protection, swap, and which `glab` or git logins exist.
- **Live behaviour:** nothing was observed in Codex, Antigravity, GitHub Copilot, Cline or Opencode. On Claude Code I am an agent without a shell and read files outside the listed working directories during this task; I cannot see whether anyone was asked. I did not try a credential file.
- **Pages read through a summarising tool:** VS Code, GitLab, Opencode, Cline and part of the Claude Code pages. The GitLab rows in O-1 come from that tool's answer.
- **Not found or not read:** the Codex pages on rules and automatic review; whether VS Code accepts its sandbox setting in a workspace file.

## Result

| Id | Grade | Result |
|---|---|---|
| SEC-T660-01 | `SECURITY:MEDIUM` | **CONFIRMED for v14.0.0: no harness fix. Not closed** |
| SEC-T665-01 | `SECURITY:MEDIUM` | **CONFIRMED for v14.0.0: no harness fix. Not closed** |
| SEC-T1016-01 | `SECURITY:MEDIUM` | **New, open. Text fix before the question** |

This is a confirmation, not an acceptance, and not the Security gate (T1021). SEC-T660-01 and SEC-T665-01 block the Release gate until the user accepts each one for v14.0.0 or closes it. With accepted MEDIUM findings the release verdict is CONDITIONAL_PASS at best. SEC-T1016-01 must be fixed before the release ships.

## Addendum (2026-12-23, security-engineer)

I checked the applied texts. SEC-T1016-01 had three more places that this artifact does not name: `implementation/PREREQUISITES.md:113` and `:126`, and `docs/wiki/mcp-servers.md:175`. `PREREQUISITES.md:200` and the two rows under Accepted risks counted agents that run isolated together with the token as a closure; that only reduces the risk (point 4). I supplied texts for all of them. Before the questions were recorded I changed three sentences in them: what an agent without a shell can do with a login, and, in both questions, that nobody has tried Codex or Antigravity in a running client yet. With these texts in place SEC-T1016-01 is closed. The grades, the plan and the deadline did not change.
