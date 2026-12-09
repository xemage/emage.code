# Artifact: security-confirmation-t964-sec-t660-t665-v1.md

> Immutable once produced; revisions bump `<N>`.

# Security Confirmation T964: no harness fix for SEC-T660-01 and SEC-T665-01, release v12.1.0

- **Date:** 2026-12-09
- **Release:** v12.1.0 (MINOR). The user's words of 2026-12-09, verbatim: "release preparation go", "Approve (Recommended)", "v12.1.0, MINOR (Recommended)" (`docs/plans/plan-232-next-release.md` § User decision and Addendum 1).
- **Reviewer:** security-engineer. The review was read-only: no shell, no write tool, no token use, no GitLab call, and no secret, token file or user settings file was opened. Search was done with `grep_content` on the main checkout.
- **Task:** T964 (plan-232, wave 1).
- **Purpose:** ADR-016 condition 4 with O-C, as reworded by ADR-017 R2. ADR-017 R2 requires "the Security Engineer's dated statement, made for that release before the user is asked, that it still holds". This is that statement for v12.1.0. It is made before the user is asked whether to accept SEC-T660-01 and SEC-T665-01 again (ADR-016 O-B; ADR-017 Decision 2(a)). T871 named release v12.0.0 (its title and line 5), so for v12.1.0 it is an earlier review and does not count on its own.
- **Based on** (main checkout `/home/emage/Code/emage/emage.code`, develop `3fbe4c0b`; every line below was read on 2026-12-09):
  - `docs/artifacts/security-confirmation-t871-sec-t660-t665-v1.md`, read in full (the baseline).
  - `docs/decisions/ADR-016-security-engineer-confirmation-as-validity-condition.md`, read in full: lines 59-70 (four conditions, and the consequence when one is missing), :74-75 (O-B, O-C), :83-84 (one release only; only the user accepts).
  - `docs/decisions/ADR-017-medium-acceptance-record-provenance.md`, read in full: :56-63 (Decisions 1 to 3), :100 (R2 text), :221 (Q5: applies from the next release verdict; names SEC-T660-01 and SEC-T665-01).
  - `docs/decisions/ADR-011-user-accepted-medium-at-release.md`, :5-6 and :61 ("An acceptance covers only the release it was given for").
  - `docs/artifacts/tracked-debt-register-v45.md`: :20, :65, :113 and :119 (SEC-T959-01); § 6.1 :191; § 6.2 :195-204 (item 54); § 6.3 :211.
  - Item 43, last stated in full: `tracked-debt-register-v26.md:217`. v27 to v45 only carry it forward (for example v45 :191 and v44 :167, "(item 43)"; v40 :233, "Items 43, … as v39").
  - Item 49, last stated in full: `tracked-debt-register-v24.md:199-205`. `v26.md:222` repeats it in short form and says "v24 § 6.2 item 49 stands unchanged". v27 to v44 do not restate it. v43 and v44 only cite it as batch AB's release check, and so does v45 :177.
  - `implementation/PREREQUISITES.md`: :89, :108, :110, :114, :118-122, :127, :153-155, :161, :166-173, :181-185, :216.
  - `implementation/knowledge/mcp/servers.yaml`: :70, :75, :78-79, :86, :90, :91, :93.
  - The frontmatter `tools:` line of every agent under `implementation/knowledge/agents/`, by grep for `execute`.
  - `.opencode/agents/scrum-master.md`: :4-55 (the frontmatter of one generated agent without `execute`).
  - `docs/releases/v12.0.0.md`: :45, :171, :184-186, :191-192, :281, :285-286 (the Conditions lines and K-16).
  - `docs/artifacts/security-review-t959-adr-017-apply-v1.md`: :164, :177.
  - `docs/plans/plan-232-next-release.md` (worktree `agent-tech-lead-T962`), read in full with Addendum 1.

## Facts from the orchestrator (not checked by this review)

- The token setup has not changed in kind since T871: one GitLab personal access token with scope `api`, expiring 2027-01-28, kept in a gpg-encrypted store, unlocked into memory and given to the session as a token-file path **(unverified)**. `PREREQUISITES.md:155` describes the same setup as "the setup observed to work (the user's, since 2026-10-31)", which is consistent with it.
- The range `v12.0.0..3fbe4c0b` contains no change to the `gitlab` server entry, as far as the orchestrator knows. I checked today's tree (below), not the history **(unverified as history)**.

## What this review verified by reading

- **The `gitlab` entry is the same as T871 cited it, on the same lines** (`servers.yaml`):
  - `:70` is `gitlab:`.
  - `:75` pins `"@zereight/mcp-gitlab@2.2.5"`.
  - `:90` keeps `GITLAB_PERSONAL_ACCESS_TOKEN` (`secret: true, default: "", optional: true`).
  - `:91` keeps `GITLAB_PERSONAL_ACCESS_TOKEN_FILE` (`default: "", optional: true`).
  - `:93` keeps `GITLAB_PERMISSION_MODE: modify`.
  - The comments at `:78-79` and `:86` still describe the file read at start, the non-empty variable winning over the file, and the literal `modify` mode.
- **The closure text and the residuals are unchanged, on the same lines as T871 cited.**
  - `PREREQUISITES.md:185`: "**The only closure** is an isolated user, container or VM that holds only the scoped credential and no `glab` or git token; the harness cannot create it."
  - `:181` (Same user): a shell runs as the user and can read the token file, `~/.config/glab-cli`, `~/.git-credentials`, `~/.netrc`, SSH keys and `GITHUB_PERSONAL_ACCESS_TOKEN`. It also says: "On every other client no mechanism exists, and the role and scope table above is the only control."
  - `:182` (At rest): "tmpfs can still be swapped unless swap is encrypted (a hibernation image, written to swap, holds it too), and memory does not protect against the same user."
  - `:153` and `:154` state the same swap and hibernation residual for `$XDG_RUNTIME_DIR` and `/dev/shm`. `:155` says: "A same-user process can run the same lookup or read the same file, so these placements reduce what is left on disk, not who can read it."
  - `:110`: "These denies are defense in depth, not a boundary". The same line still describes the T855 `read` denies and the T861 `external_directory` deny on `gitlab-mcp`.
  - `:216` (live check 1): the fine-grained token is "**not usable**".
  - `:161` still describes the at-rest warning of `check-gitlab-token.py`.
- **Line numbers that moved since T871.** T871 cited `:123` for the Reporter profile. Today the heading "Reporter profile" is at `:114`, and its body is at `:118-122`: "What it is", "What stops working", "What keeps working", "What the role ceiling gives you", and "It is not a read-only token". The content still says that the role, not the scope, limits the token (`:108`, `:122`).
- **15 source agents hold `execute`**, the same as at T871:
  - the six GitLab holders: orchestrator, poc-orchestrator, release-manager, qa-engineer, devops-engineer and poc-devops-engineer;
  - nine others: backend-developer, frontend-developer, database-engineer, integration-agent, scaffolding-agent, tech-lead, feasibility-agent, data-mockup-agent and poc-qa-engineer.

  scrum-master is not among them. This matches item 49 (a) and `docs/releases/v12.0.0.md:184` ("15 generated agents hold it in all").
- **The narrowing for agents without `execute` is still in the generated output.** `.opencode/agents/scrum-master.md` carries:
  - `bash: deny` (:45) and `task: deny` (:47);
  - `read` denies for `"gitlab-mcp"`, `"gitlab-mcp/*"`, `"*/gitlab-mcp"` and `"*/gitlab-mcp/*"` (:48-52);
  - `external_directory: "*/gitlab-mcp/*": deny` (:53-54).

  This is the same as T871 read at :45-54. I read one of the 13 generated files without `execute`. The other 12 rest on register v20's count, as at T871 **(unverified here)**.
- **The client posture table is unchanged in substance** (`PREREQUISITES.md:168-173`):
  - Claude Code: the scrub is not compatible with the `gitlab` entry (live check 2). The sandbox `denyRead` route is documented and unverified live.
  - GitHub Copilot / VS Code: `${env:VAR}`. No mechanism keeps the token out of the agent's shell.
  - Opencode: "Partly: generated agents yes … built-in agents and your own agent files no (K-23)".
  - Cline: "no mechanism", and no agent files.
- **No review since T871 claims a harness fix.** The only security review in the `t9*` series that names SEC-T660-01 is T959. It names the finding only for the record duties at the next release (`security-review-t959-adr-017-apply-v1.md:164`, `:177`). Register v45 :65 and :113 say the status and qualifier of both findings "do not change". v45 :201 says the v45 range changed shipped knowledge text only: "No code, CI or installer change."
- **I did not diff the history.** Without a shell I could not run `git log v12.0.0..3fbe4c0b`. plan-232 (:26-31) lists installer and generator hardening in the range (`install.sh`, `merge-mcp-json.py`, `sync.mjs`; plans 215 and 217). "Nothing in the range changed the token handling or the Opencode permission maps" therefore rests on today's tree (above) and on registers v27 to v45, none of which changes item 49 or item 43 **(unverified as history)**. Batch AB is still waiting for its trigger in v45 (:177), whose trigger is "the next change to the Opencode permission generator or its docs". That is consistent with no such change, but it does not prove it.

## SEC-T660-01: the tool list is not a credential boundary

- **Id:** SEC-T660-01.
- **Grade:** `SECURITY:MEDIUM`, unchanged since T812 and T871. Exploitation needs an agent acting outside its brief, for example through prompt injection, and protected branches stop direct pushes to `main` and `develop`. The Immutable Security Constraints, re-checked as T871 did:
  - Constraint 5 (privilege escalation): no permission is granted. The token is the user's own identity.
  - Constraint 6 (unencrypted data at rest): the default placement is in memory (`PREREQUISITES.md:182`), and the store is encrypted per the orchestrator **(unverified)**. The swap residual belongs to SEC-T665-01.
- **Today's finding.** An agent with a shell runs as the user (`PREREQUISITES.md:181`). It can read the GitLab token file, or the user's `glab` and git credentials, and call the GitLab API directly. With an `api` token it can merge, tag, release or push wherever the token's role allows (`:108`, `:127`). The named-tool lists (T667) and `GITLAB_PERMISSION_MODE=modify` (`servers.yaml:93`) limit only the MCP path.
- **Current scope (register item 49, full text `tracked-debt-register-v24.md:199-205`, standing per `v26.md:222`; unchanged in v27 to v45). As of 2026-12-09:**

| Platform | Who can still read the token | Changed since T871? |
|---|---|---|
| Opencode | (a) the 15 generated agents with `execute`, through their shell; (b) Opencode's built-in agents and the user's own agent files (K-23); (c) the two orchestrators, indirectly, through the shell-holding subagents on their named `agents:` list; (d) the 13 generated agents without `execute` are covered for `read`, `grep` and `glob` on the default `gitlab-mcp` directory. Not covered: a `grep` on a parent directory such as `/dev/shm` or `/run/user/<uid>` (SEC-T856-02), a token at a non-default name or path, and a token linked or copied into a project. A refused call is not observed (K-20). | No (today's tree; history not diffed) |
| Claude Code | All 15 `execute` agents and the user's own session, through Bash. The sandbox `denyRead` and `Read` deny route is client-owned, not verified live, and does not cover same-user processes outside the sandbox (`:170`, `:181`) | No (as above) |
| GitHub Copilot / VS Code | All 15 `execute` agents and the user's session. No mechanism exists (`:171`, `:181`) | No (as above) |
| Cline | The whole session (no agent files). No mechanism exists (`:173`) | No (as above) |

- **Who can close it outside the harness:**
  - **The user**, and only the user can close it. Run the agents, or the `gitlab` MCP server, under an isolated OS user, container or VM that holds only the scoped credential and no `glab` or git token (`PREREQUISITES.md:185`). Narrowing the token's role (Reporter profile, `:114`, `:118-122`) and removing `glab`'s stored login (`:183`) reduce the impact. They do not close the finding.
  - **GitLab** could mitigate it, not close it: a token form usable for the write roles and scoped per role or per project. Live check 1 found the fine-grained form unusable (`:216`). A shell could still read whichever token is present.
  - **The client vendors** (Anthropic, Opencode, GitHub and Microsoft, Cline) could mitigate it, not close it: per-agent credential scoping, a verified per-agent file deny, or a sandbox per subagent. None exists on Cline or GitHub (`:181`). On Claude Code it exists only as an unverified, client-owned sandbox. On Opencode it exists only for agents without a shell.
  - Whether GitLab or any vendor has shipped such a feature since 2026-11-19 was not searched **(unverified; treated as absent)**.
- **Does the harness have a fix? No.** T871's rows H1 to H7 were re-checked against today's tree, and none closes the finding:

| # | Fix considered | Closes it? | Why not (today's line) |
|---|---|---|---|
| H1 | Remove `execute` from the holders | No | The agents' work needs a shell. The user's own session, Opencode's built-in agents (K-23) and every client without a per-agent mechanism still run as the same user (`:181`, `:184`). |
| H2 | `GITLAB_PERMISSION_MODE=readonly` | No | It is enforced only on the MCP path (`:184`). |
| H3 | Server-side limits | No | They do not stop a shell that holds the token (`:189` section, as cited in `AGENTS.md`). |
| H4 | `read_api` or a fine-grained token | No | The roles break, and the fine-grained token is not usable (`:89`, `:216`). |
| H5 | Claude Code sandbox | No | It is client-owned, covers one client, and is not verified live (`:170`). |
| H6 | `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` | No | The `gitlab` server does not connect with it (`:170`, `:181`). |
| H7 | Isolation through the generated `command` | No | Only an isolated OS user, container or VM owned by the user hides the secret, and "the harness cannot create it" (`:185`). |

  The Opencode denies (T841, T843, T855, T861) are defense in depth, "not a boundary" (`:110`).

  **Plain statement: no fix inside the harness exists for SEC-T660-01.**
- **Proposed review date: 2027-01-28**, unchanged. This is the date of the GitLab token renewal and of the review (register v45 :191, :211; plan-232 :45).
  - It is still ahead today, 50 days out. Under ADR-015 O1 it is the plan's deadline.
  - The renewal forces a new token setup, which is the natural point to re-check isolation, H5 and any new GitLab token form.
  - **v12.1.0 must be tagged and shipped before 2027-01-28.** If it slips to that date or later, the deadline passes before shipping, and the finding needs the user's new acceptance (`validation-gates` § Verdict Rules; plan-232 :152).
  - A later date needs the user's word, and in practice a new token expiry, which only the user controls.
- **Passed deadline:** none since v11.0.0. History, as `docs/releases/v12.0.0.md:191` records it: the v8.0.0 plan's deadline passed at the latest on 2026-11-01 and was cured by the v11.0.0 acceptance of 2026-11-13. The v12.0.0 plan's deadline, 2027-01-28, has not passed as of 2026-12-09.

## SEC-T665-01: the residual after option D

- **Id:** SEC-T665-01.
- **Grade:** `SECURITY:MEDIUM`, unchanged since T812 and T871.
- **Today's finding.** The token is kept in memory, as a mode-0600 file inside a mode-0700 directory under `/dev/shm` or `$XDG_RUNTIME_DIR`, written from a gpg-encrypted store (`PREREQUISITES.md:155`). Even so:
  - a same-user process can read the file, or run the same lookup, and call the API with the token, and `modify` does not stop it (`:155`, `:181`);
  - tmpfs pages can be swapped, and a hibernation image holds the token, unless swap is encrypted (`:153`, `:154`, `:182`);
  - one shared Developer-level token remains (`:110`, DEC-T681-1 as T812 cites it).
- **Current scope:**
  - The read residual has the same per-platform scope as SEC-T660-01 (the table above, item 49).
  - The swap and hibernation part is a property of the host and is the same on every platform.
  - Register v24 :108 ("SEC-T665-01 is not changed by any source in the range"), `docs/releases/v12.0.0.md:186`, and registers v27 to v45 record no change since.
- **Who can close it outside the harness:**
  - **The user:** an isolated OS user, container or VM that holds only the scoped credential and no `glab` or git token (`:185`), together with encrypted or disabled swap and hibernation on the host for the at-rest part (`:182`).
  - **GitLab and the client vendors:** as for SEC-T660-01. Their work would mitigate the finding, not close it.
- **Does the harness have a fix? No.** The same rows H1 to H7 apply. The harness already does what it can:
  - the token file in memory by default (`:153-155`);
  - the at-rest warning in `check-gitlab-token.py` (`:161`);
  - empty defaults (`servers.yaml:90-91`);
  - the Opencode denies (`:110`).

  No harness measure can keep tmpfs pages out of swap or control hibernation.

  **Plain statement: no fix inside the harness exists for SEC-T665-01.**
- **Proposed review date: 2027-01-28**, for the same reasons as SEC-T660-01. The token renewal and the review fall on the same day. v12.1.0 must ship before it.
- **Passed deadline:** none. SEC-T665-01 never had an earlier deadline (`docs/releases/v12.0.0.md:192`), and its v12.0.0 plan's deadline has not passed.

## Dated statements for citation (ADR-016 condition 4 with O-C; ADR-017 R2 and R3)

| Id | Grade | Dated statement |
|---|---|---|
| **SEC-T660-01** | `SECURITY:MEDIUM` | As of 2026-12-09, for release v12.1.0, made before the user is asked, re-checked against develop `3fbe4c0b`: the Security Engineer's confirmation T871 (`security-confirmation-t871-sec-t660-t665-v1.md`, 2026-11-19, made for v12.0.0) still holds. No fix inside the harness exists for SEC-T660-01. An agent shell runs as the user and can read the GitLab token, or the user's other GitLab credentials, and call the API directly. No tool list, server mode, generated configuration, Opencode permission rule or token-scope choice available to the harness prevents this. Its scope is register item 49 as stated in `tracked-debt-register-v24.md:199-205`, unchanged since T871 in today's tree: on Opencode, (a) the 15 agents with `execute`, (b) the built-in agents and the user's own agents (K-23), and (c) the orchestrators through their shell-holding subagents still reach the token; (d) the 13 agents without `execute` are covered only for the default `gitlab-mcp` directory. On Claude Code, GitHub and Cline every shell-holding agent and the session reach it. Only the user can close it, with an isolated OS user, container or VM. GitLab and the client vendors could only mitigate it. Proposed review date: 2027-01-28. |
| **SEC-T665-01** | `SECURITY:MEDIUM` | As of 2026-12-09, for release v12.1.0, made before the user is asked, re-checked against develop `3fbe4c0b`: the Security Engineer's confirmation T871 (`security-confirmation-t871-sec-t660-t665-v1.md`, 2026-11-19, made for v12.0.0) still holds. No fix inside the harness exists for SEC-T665-01. The residual is a same-user process reading the in-memory token file, or calling the API with the token, plus swap and hibernation of tmpfs pages. The harness can neither create the isolation (an isolated OS user, container or VM, held by the user) nor control the host's swap and hibernation. Only the user can close it, with that isolation together with encrypted or disabled swap and hibernation. GitLab and the client vendors could only mitigate it. No source in today's tree, and no register from v27 to v45, records a change since T871. Proposed review date: 2027-01-28. |

Both statements are made on 2026-12-09, before the user is asked about v12.1.0 (ADR-016 O-B; ADR-017 Decision 2(a)).
- The question to the user must cite this artifact by name and date (ADR-016 O-A).
- Under ADR-017 R1, the question must be recorded verbatim in a plan-232 section and committed before it is asked (plan-232 :39-43).
- The release document's `mitigation` slot must name:
  - T871 with its date, 2026-11-19, as the confirming review;
  - this artifact with its date, 2026-12-09, as the dated statement for v12.1.0;
  - the cited section with its commit and the question date (ADR-017 R3).
- Under the SEC-T959-01 interim rule (register v45 :199), the top-level session's verification compares each finding's id and grade, and the question date, separately.

## Not verified

- **The history `v12.0.0..3fbe4c0b`.** No shell was available. "Unchanged since T871" rests on today's tree and on registers v27 to v45. In particular, I do not know whether plans 215 or 217 (`sync.mjs`) touched the Opencode permission maps (plan-232 :27). T962's audit or batch AB's release check should confirm it.
- **The other 12 generated Opencode agents without `execute`.** I read one file. The 15/13 split in the generated Opencode files was not counted. The source frontmatter count of 15 was verified.
- **The token's scope, expiry and storage on the user's machine** (the orchestrator's facts), and whether swap is encrypted on the host.
- **Opencode behaviour in a live refused call** (K-20), and the Claude Code sandbox route H5 live.
- **New vendor features.** Whether GitLab or any client vendor has shipped per-role tokens or per-agent credential scoping since 2026-11-19. No web search was made.
- **ADR-015**, which I did not open here. Its rulings are taken as ADR-016 :86 and ADR-017 :70 restate them.

## Verdict for this purpose

| Id | Grade | Result |
|---|---|---|
| SEC-T660-01 | `SECURITY:MEDIUM` | **CONFIRMED for v12.1.0: no harness fix (T871 still holds; scope as item 49, unchanged in today's tree, not closed)** |
| SEC-T665-01 | `SECURITY:MEDIUM` | **CONFIRMED for v12.1.0: no harness fix (T871 still holds; unchanged)** |

This is a confirmation under ADR-016 condition 4 and ADR-017 R2. It is not an acceptance: only the user accepts, and the v12.0.0 acceptance does not cover v12.1.0 (ADR-011 :61). Both findings block the v12.1.0 Release gate until one of two things happens:
- the user accepts each one for v12.1.0 on a valid plan, on a recorded and committed question (ADR-017 R1), before the deadline passes; or
- they are fixed.

A shipped accepted MEDIUM allows CONDITIONAL_PASS at best. No new finding was raised.

## Points that need the user's word

1. **The acceptance for v12.1.0, asked for each finding separately.** Accept SEC-T660-01 and SEC-T665-01 for v12.1.0, or isolate first, which closes both. The plan to show for each:
   - Owner: the user (isolation) and devops-engineer (documentation).
   - Fix: "none possible in the harness".
   - Who could close it outside the harness: the user, by an isolated OS user, container or VM holding only the scoped credential and no `glab` or git token. For SEC-T665-01, also encrypted or disabled swap and hibernation. GitLab and the client vendors could mitigate it, but not close it.
   - Deadline: the review on 2027-01-28.
   - This artifact, dated 2026-12-09, and T871, dated 2026-11-19, cited.
   - The Opencode scope from item 49, stated in the question.
2. **The review date.** Keep 2027-01-28 (recommended). v12.1.0 must then be tagged and shipped before it, and a slip to that date or later needs a new acceptance. A later date needs the user's word and a new token expiry.
3. **Optional, not needed for validity:** H5 hardening on Claude Code in the user's own `.claude/settings.json`, and answering "no" to Opencode `external_directory` prompts for parent directories such as `/dev/shm`. These are mitigations, not fixes.
4. **For the orchestrator, not the user:** in SEC-T660-01's Conditions line, state that no plan deadline has passed since v11.0.0, and keep the history clause as `docs/releases/v12.0.0.md:191` has it.

## Blockers

None.

## Orchestrator's addendum (2026-12-09)

The reviewer had no shell and marked the history `v12.0.0..3fbe4c0b` unverified. The orchestrator read it with `git diff v12.0.0 3fbe4c0b`:
- `implementation/knowledge/mcp/servers.yaml`: only the `brave` entry changed (pin 2.2.0 and `--disabled-tools brave_answers`, plan-209). The `gitlab` entry is unchanged.
- `implementation/PREREQUISITES.md`: no change in the range.
- `implementation/scripts/sync.mjs`: the only lines that mention `permission` or `deny` are a comment, re-wrapped with the same words.
- `.opencode/agents/` and `implementation/.opencode/agents/`: 4 files, 10 lines each way, all in the release-manager and orchestrator text (the authoring-repository wording of `verify-release-docs.py`, and the conditional-pass wording); no permission map changed.

So "unchanged since T871" holds for the history as well as for today's tree. The 13 other generated agents without `execute`, the user's token facts and the vendor features stay unverified as stated above.
