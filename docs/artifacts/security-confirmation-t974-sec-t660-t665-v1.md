# Artifact: security-confirmation-t974-sec-t660-t665-v1.md

> Immutable once produced; revisions bump `<N>`.

# Security Confirmation T974: no harness fix for SEC-T660-01 and SEC-T665-01, release v13.0.0

- **Date:** 2026-12-10
- **Release:** v13.0.0 (MAJOR). The user's words of 2026-12-10, verbatim: "v13.0.0, MAJOR (Recommended)" (`docs/plans/plan-232-next-release.md` Addendum 7).
- **Reviewer:** security-engineer. The review was read-only: no shell, no write tool, no token use and no GitLab call. No secret, token file or user settings file was opened. Search was done with `grep_content` and Read on the main checkout.
- **Task:** T974 (plan-232, Addendum 7).
- **Purpose:** ADR-016 condition 4 with O-B and O-C, as reworded by ADR-017 R2: "an earlier review confirms only with the Security Engineer's dated statement, made for that release before the user is asked, that it still holds" (ADR-017 :100).
  - T964 (`security-confirmation-t964-sec-t660-t665-v1.md`, 2026-12-09) names v12.1.0. So for v13.0.0 it is an earlier review and does not count on its own. The same holds for T871 (2026-11-19, v12.0.0).
  - The user's acceptance in plan-232 Addendum 3 named v12.1.0. It does not cover v13.0.0 (ADR-011; ADR-016 :83; ADR-017 :67).
  - **This statement is made on 2026-12-10, for v13.0.0, before the user is asked whether to accept SEC-T660-01 and SEC-T665-01 for v13.0.0.**
- **Based on:**
  - `docs/artifacts/security-confirmation-t964-sec-t660-t665-v1.md`, read in full, including the orchestrator's addendum of 2026-12-09, which closes the history `v12.0.0..3fbe4c0b`.
  - `docs/plans/plan-232-next-release.md`: Addenda 2, 3, 6 and 7.
  - `docs/tasks/task-T974.md`.
  - `docs/decisions/ADR-016-security-engineer-confirmation-as-validity-condition.md` :70, :74-75, :83.
  - `docs/decisions/ADR-017-medium-acceptance-record-provenance.md` :67, :90-100.
  - Main checkout `/home/emage/Code/emage/emage.code`, develop `1cfdf154`. Every line below was read on 2026-12-10.

## Reliance on T964

This statement relies on T964 for everything this review did not re-read, and says so here. That covers:
- the full reasoning;
- the per-platform scope table;
- the fix table H1 to H7;
- the outside closers;
- the history up to `3fbe4c0b`, as closed by the orchestrator's addendum in T964.

T964 in turn re-confirmed T871.

## Facts from the orchestrator (not checked by this review)

- `develop` `1cfdf154` is the squash of wave 1 (MR !760; plan-232 Addendum 6).
- `release/v13.0.0` differs from it only by:
  - the version markers;
  - the release document `docs/releases/v12.1.0.md`, to be renamed;
  - `docs/plans` and `docs/tasks`.
- No code, `servers.yaml`, `PREREQUISITES.md` or agent file changed **(unverified: no shell, the branch was not diffed)**.
- Between T964's tree (`3fbe4c0b`) and `1cfdf154`, only wave 1 artifacts merged (T962, T963, T964, T973; Addendum 6). None of them claims a change to the token handling.

## What this review re-checked against today's tree (develop `1cfdf154`)

- **`implementation/knowledge/mcp/servers.yaml` :70-93.** Unchanged from T964:
  - `:70` is `gitlab:` and `:75` pins `"@zereight/mcp-gitlab@2.2.5"`;
  - `:90` is `GITLAB_PERSONAL_ACCESS_TOKEN` (`secret: true, default: "", optional: true`);
  - `:91` is `GITLAB_PERSONAL_ACCESS_TOKEN_FILE` (`default: "", optional: true`);
  - `:93` is `GITLAB_PERMISSION_MODE: modify`;
  - the comments at `:78-79` and `:86-88` say the same thing: file read once at start, a non-empty variable wins, and the mode is "a server-side control, not a defence against a shell that holds the token".
- **`implementation/PREREQUISITES.md`.** Each line still says what T964 cites:
  - `:110`: one token, not per role. "These denies are defense in depth, not a boundary". The T855 `read` denies and the T861 `external_directory` deny cover only the default `gitlab-mcp` directory.
  - `:114` is the heading "Reporter profile". `:118-122` hold "What it is", "What stops working", "What keeps working", "What the role ceiling gives you" and "It is not a read-only token".
  - `:153-154`: tmpfs can be swapped unless swap is encrypted, and a hibernation image holds the token.
  - `:155`: the observed setup (mode-0600 file under `/dev/shm`, written from a gpg-encrypted store). "A same-user process can run the same lookup or read the same file, so these placements reduce what is left on disk, not who can read it."
  - `:161`: the at-rest warning of `check-gitlab-token.py`.
  - `:166-173`, the per-client posture table:
    - Claude Code: the scrub is not compatible with the `gitlab` entry (live check 2), and the sandbox route is unverified live.
    - GitHub Copilot / VS Code: no mechanism keeps the token out of the shell.
    - Opencode: "Partly: generated agents yes … built-in agents and your own agent files no (K-23)".
    - Cline: "no mechanism".
  - `:181` (Same user): a shell runs as the user and can read the token file and the other credentials. "On every other client no mechanism exists".
  - `:182` (At rest): the swap and hibernation residual.
  - `:183`: `glab` keeps its own copy.
  - `:184`: Tool lists and K-23.
  - `:185`: "**The only closure** is an isolated user, container or VM that holds only the scoped credential and no `glab` or git token; the harness cannot create it."
  - `:216`: live check 1 found the fine-grained token "**not usable**".
- **The agent `execute` count.** By grep of the frontmatter `tools:` lines in `implementation/knowledge/agents/`, **15 source agents** hold `execute`, the same as at T964 and T871:
  - the six GitLab holders: orchestrator, poc-orchestrator, release-manager, qa-engineer, devops-engineer and poc-devops-engineer;
  - nine others: backend-developer, frontend-developer, database-engineer, integration-agent, scaffolding-agent, tech-lead, feasibility-agent, data-mockup-agent and poc-qa-engineer.

  scrum-master is not among them.
- **`.opencode/agents/scrum-master.md` :45-54.** The same as T964 read:
  - `bash: deny` (:45) and `task: deny` (:47);
  - `read` denies for `"gitlab-mcp"`, `"gitlab-mcp/*"`, `"*/gitlab-mcp"` and `"*/gitlab-mcp/*"` (:48-52);
  - `external_directory: "*/gitlab-mcp/*": deny` (:53-54).

**Result:** today's tree reads the same as T964's tree on every line that T964 relies on, on the same line numbers. Nothing on these lines points to a harness fix.

## SEC-T660-01: the tool list is not a credential boundary

- **Id:** SEC-T660-01.
- **Grade:** `SECURITY:MEDIUM`, unchanged since T812, T871 and T964.
- **Scope:** register item 49. Its full text is `tracked-debt-register-v24.md:199-205`, which stands per `v26.md:222`. It is unchanged since T964 in today's tree (`PREREQUISITES.md:110`, `:172`, `:181`, `:184`; 15 agents with `execute`).
  - **Opencode:**
    - (a) the 15 generated agents with `execute`, through their shell;
    - (b) the built-in agents and the user's own agent files (K-23);
    - (c) the two orchestrators, through their shell-holding subagents;
    - (d) the 13 generated agents without `execute` are covered only for the default `gitlab-mcp` directory. Not covered: a `grep` on a parent directory (SEC-T856-02), a non-default path, and a token linked or copied into a project. A refused call is not observed (K-20).
  - **Claude Code, GitHub Copilot / VS Code and Cline:** every shell-holding agent and the user's session reach the token.
- **Who can close it outside the harness:**
  - **The user**, and only the user. Run the agents, or the `gitlab` server, under an isolated OS user, container or VM that holds only the scoped credential and no `glab` or git token (`PREREQUISITES.md:185`).
  - The Reporter profile (`:114`, `:118-122`) and removing `glab`'s stored login (`:183`) reduce the impact. They do not close the finding.
  - **GitLab and the client vendors** could mitigate it, not close it: per-role tokens, or per-agent credential scoping or sandboxing. Whether any of them shipped such a feature since T964 was not searched **(unverified; treated as absent)**.
- **Does the harness have a fix? No.**
  - T964's rows H1 to H7 still apply. Their key lines were re-read today: `:110`, `:170`, `:181`, `:184`, `:185` and `:216`.
  - The Opencode denies are "defense in depth, not a boundary" (`:110`).
  - **Plain statement: no fix inside the harness exists for SEC-T660-01.**
- **Proposed review date: 2027-01-28**, unchanged.
  - It is the date the GitLab token is renewed and the review is held (T964; plan-232).
  - It is 49 days after today.
  - **v13.0.0 must be tagged and shipped before 2027-01-28.** A slip to that date or later needs the user's new acceptance.
  - A later date needs the user's word, and in practice a new token expiry.
- **Passed deadline:** none since v11.0.0, as T964 states.

## SEC-T665-01: the residual after option D

- **Id:** SEC-T665-01.
- **Grade:** `SECURITY:MEDIUM`, unchanged since T812, T871 and T964.
- **Scope:** unchanged since T964 in today's tree.
  - The read residual has the same per-platform scope as SEC-T660-01 (register item 49, above): a same-user process can read the in-memory token file or run the same lookup (`PREREQUISITES.md:155`, `:181`).
  - The swap and hibernation part is a property of the host, the same on every platform (`:153`, `:154`, `:182`).
- **Who can close it outside the harness:**
  - **The user:** an isolated OS user, container or VM that holds only the scoped credential and no `glab` or git token (`:185`), together with encrypted or disabled swap and hibernation on the host (`:182`).
  - **GitLab and the client vendors:** could only mitigate it, as for SEC-T660-01.
- **Does the harness have a fix? No.**
  - Rows H1 to H7 apply as in T964.
  - The harness already does what it can:
    - the token file in memory by default (`:153-155`);
    - the at-rest warning in `check-gitlab-token.py` (`:161`);
    - empty defaults (`servers.yaml:90-91`);
    - the Opencode denies (`:110`).
  - No harness measure can create the isolation or control the host's swap and hibernation.
  - **Plain statement: no fix inside the harness exists for SEC-T665-01.**
- **Proposed review date: 2027-01-28**, for the same reasons as SEC-T660-01. v13.0.0 must ship before it.
- **Passed deadline:** none.

## Dated statements for citation (ADR-016 condition 4 with O-B and O-C; ADR-017 R2 and R3)

| Id | Grade | Scope | Closer outside the harness | Harness fix | Review date | Dated statement |
|---|---|---|---|---|---|---|
| **SEC-T660-01** | `SECURITY:MEDIUM` | Register item 49 (`tracked-debt-register-v24.md:199-205`), unchanged | The user only (isolated OS user, container or VM); GitLab and the vendors can only mitigate | No | 2027-01-28 (proposed) | As of 2026-12-10, for release v13.0.0, made before the user is asked, re-checked against develop `1cfdf154`: the Security Engineer's confirmation T964 (2026-12-09, made for v12.1.0), and through it T871 (2026-11-19, made for v12.0.0), still holds. No fix inside the harness exists for SEC-T660-01. An agent shell runs as the user and can read the GitLab token, or the user's other GitLab credentials, and call the API directly. Its scope is register item 49, unchanged. On Opencode, (a) the 15 agents with `execute`, (b) the built-in agents and the user's own agents (K-23) and (c) the orchestrators, through their shell-holding subagents, reach the token; (d) the 13 agents without `execute` are covered only for the default `gitlab-mcp` directory. On Claude Code, GitHub Copilot and Cline, every shell-holding agent and the session reach it. Only the user can close it, with an isolated OS user, container or VM. GitLab and the client vendors could only mitigate it. Proposed review date: 2027-01-28; v13.0.0 must ship before then. |
| **SEC-T665-01** | `SECURITY:MEDIUM` | Read residual: as item 49. Swap and hibernation: a host property, the same on every platform. Unchanged | The user only (isolation plus encrypted or disabled swap and hibernation); GitLab and the vendors can only mitigate | No | 2027-01-28 (proposed) | As of 2026-12-10, for release v13.0.0, made before the user is asked, re-checked against develop `1cfdf154`: the Security Engineer's confirmation T964 (2026-12-09, made for v12.1.0), and through it T871 (2026-11-19, made for v12.0.0), still holds. No fix inside the harness exists for SEC-T665-01. The residual is a same-user process reading the in-memory token file or using the token, plus swap and hibernation of tmpfs pages. The harness can neither create the isolation nor control the host's swap and hibernation. Only the user can close it, with that isolation together with encrypted or disabled swap and hibernation. GitLab and the client vendors could only mitigate it. Proposed review date: 2027-01-28; v13.0.0 must ship before then. |

Both statements are made on 2026-12-10, for v13.0.0, before the user is asked (ADR-016 O-B; ADR-017 R2).
- The question must cite this artifact by name and date, together with T964 (2026-12-09) and T871 (2026-11-19) (ADR-016 O-A).
- It must be recorded verbatim in a new plan-232 section and committed and pushed before it is asked (ADR-017 R1).
- Each finding is asked separately.
- Addenda 2 and 3 are not cited for v13.0.0 (plan-232 Addendum 7).
- The release document's `mitigation` slot names:
  - T871 (2026-11-19) as the confirming review;
  - this artifact (2026-12-10) as the dated statement for v13.0.0;
  - the cited plan section with its commit and question date (ADR-017 R3).

## Not verified

- That `release/v13.0.0` differs from `1cfdf154` only as stated in the orchestrator's facts. No shell was available.
- `PREREQUISITES.md` :89, :127 and the server-side limits section (T964's H3 `:189`) were not re-read. For these, this statement relies on T964.
- The other 12 generated Opencode agents without `execute`. One file was read; as in T964.
- The token's scope, expiry and storage on the user's machine, and whether swap is encrypted on the host.
- Live Opencode refusals (K-20) and the Claude Code sandbox route H5.
- New GitLab or vendor features since 2026-12-09. No web search was made.

## Verdict for this purpose

| Id | Grade | Result |
|---|---|---|
| SEC-T660-01 | `SECURITY:MEDIUM` | **CONFIRMED for v13.0.0: no harness fix (T964 and T871 still hold; scope as item 49, unchanged; not closed)** |
| SEC-T665-01 | `SECURITY:MEDIUM` | **CONFIRMED for v13.0.0: no harness fix (T964 and T871 still hold; unchanged; not closed)** |

This is a confirmation, not an acceptance. Only the user accepts, and the v12.1.0 acceptance (Addendum 3) does not cover v13.0.0.

Both findings block the v13.0.0 Release gate until one of two things happens:
- the user accepts each one for v13.0.0 on a valid plan, on a recorded and committed question, before 2027-01-28; or
- they are fixed, which here means the user's isolation.

A shipped accepted MEDIUM allows CONDITIONAL_PASS at best. No new finding was raised.

## Blockers

None.

## Orchestrator's addendum (2026-12-10)

The reviewer had no shell. The orchestrator ran `git diff --name-only 1cfdf154 a2c9a733` (the head of `release/v13.0.0` when this review ran): `README.md`, `implementation/README.md`, `docs/wiki/README.md`, `docs/wiki/home.md`, `docs/wiki/implementation-guide.md` (version markers), `docs/releases/v12.1.0.md` (the draft document), and `docs/plans/plan-232-next-release.md`, `docs/tasks/active-tasks.md`, `docs/tasks/task-T966.md`, `-T967.md`, `-T974.md`. No code, `servers.yaml`, `PREREQUISITES.md` or agent file differs, as the brief stated.
