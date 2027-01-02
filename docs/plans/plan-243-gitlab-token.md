# plan-243 — A narrower GitLab token, and tested steps to isolate it

**Created:** 2027-01-01
**Status:** approved by the user on 2027-01-01 with option 1 (§ User decision)
**Based on:** `docs/checkpoints/checkpoint-051-plan-242-installer.md`; `docs/tracked-debt.md` (TD-T1016-01, TD-T1016-02, SEC-T660-01, SEC-T665-01, item 43); `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md`; `docs/decisions/ADR-015-medium-plan-without-fix-and-passed-deadline.md`; `implementation/PREREQUISITES.md`

**Scopes:** `T1035` to `T1040`

## User request (2027-01-01, verbatim)

> yes

It answers the orchestrator's question: "Shall I write the short plan for the GitLab token?"

## User decision (2027-01-01, verbatim)

> I approve with option 1

It answers the orchestrator's question: "Do you approve plan-243, and with which option: 1, 2 or 3?" The boxes under § Approval stay as they are, because an agent does not tick them.

## Answers of the user (2027-01-02, verbatim)

> 1: yes
>
> 2 yes

They answer two questions of the orchestrator:

1. "May I publish the withheld security reviews and describe the comment commands openly in our public guide?"
2. "May the DevOps agent run the 46 deliberately broken copies of the isolation scripts in a temporary folder on this computer, without the one that could touch your running GitLab server?"

So the four reviews `docs/artifacts/security-review-t1038-v1.md`, `-v2.md`, `-isolation-v1.md` and `-isolation-v2.md` are published unchanged. Version 2 still says that version 1 is withheld; that was true when it was written.

## Results so far

**The check (T1035), run by the user on 2027-01-01** with a throwaway fine-grained token in a private project, commit 083c7085 (both scripts are the same in ba4a7e6a on `develop`):

- Allowed: every permission that the agents need, except **Repository Tag: Read**. The token did not have it: the form also has the resource "Tag", which offers only "Protect". "Repository Tag" is another resource. The next token gets it.
- Refused: all 19 permissions that the token must not have. No answer was unclear.

**The run in the virtual machine (T1036), 2027-01-02.** Part 1 by the orchestrator with a made-up token, parts 2 and 3 by the user with a second throwaway token, part 4 by the orchestrator without administrator rights. The check of the isolation passed in all 41 lines, with one read and one create call; the token was not in the log. The permission check passed with this token, **Repository Tag: Read** included. Details: `docs/artifacts/gitlab-server-isolation-steps-v2.md`, § What is tried.

The user ended the run on 2027-01-02 with "revoked and deleted": the throwaway token and the machine. To the question whether the machine was restarted after the agent's key was removed and before the token was entered: "Not sure but I think no". The result stays valid, because the check ran as the user without rights and the token is revoked. For a run with a token that matters, the restart is necessary (`docs/artifacts/security-review-t1040-v1.md`).

**Added to the plan: T1040** (devops-engineer), the fix for SEC-T1038-03, which is due before T1039: the plain check reads the permissions and projects that GitLab lists for a fine-grained token. So the user can check the real token of the `gitlab` server with it.

**A way around the missing permissions.** A command in a comment is carried out with the rights of the user who owns the token, not with those of the token. Tried by the user on 2027-01-01 with the same token, which was limited to that project and had the needed permissions above. The project was the user's own, so the user had its highest role. Whether the target branch was protected was not recorded. The direct requests came first; the script stops if one of them is not refused.

| Try | Answer |
|---|---|
| Merge a merge request directly (one that does not exist) | refused, "Merge Request: Merge" is missing |
| Create a branch directly | refused, "Branch: Create" is missing |
| Comment `/merge` on an open merge request | HTTP 202, the merge request was merged |
| Comment `/create_merge_request <name>` on an issue | HTTP 202, a branch was created |

GitLab has an open task that points to the same gap, issue 642861 of `gitlab-org/gitlab` (2026-11-25). It speaks of GitLab's own agents, not of other tokens: "Until each quick action declares the permission it needs (granular tokens work), personal agents get the same limited list of quick actions as AI tools."

So the goal "without the right to merge" is **not reached by the token alone**. Option 1 is still worth it: with this token nobody can push or change a file directly, and it works in the chosen projects only. By GitLab's documentation, a merge is prevented by a low role of the user who owns the token, together with protected branches and tags. We did not try that. The guide says both (T1037). SEC-T660-01 gets smaller and stays open.

## Goal

Before the token expires on 2027-01-28:

1. We know from a live check whether a fine-grained token is enough for the agents, without the right to merge, push, tag or release.
2. The guide has steps to isolate the `gitlab` server that somebody has run from start to end.
3. The user has new tokens, and the review of SEC-T660-01 and SEC-T665-01 is recorded (ADR-015, O3).

## State at writing

GitLab's pages for version 19.8, read on 2027-01-01 (`docs.gitlab.com/auth/tokens/fine_grained_access_tokens/` with its pages `_rest` and `_other`). Nothing of this is tried yet.

**Why the check of 2026-10-24 said "not usable":** the form offered only "Subscribe" under **Issue**. That is still so. The right to create issues, notes, links and milestones stands under **Work Item**. Whether it was there in October is not known.

**What the agents' tools need:**

| Resource | Permission |
|---|---|
| Work Item | Read, Create, Update |
| Label | Read, Create, Update |
| Merge Request | Read, Create |
| Pipeline, Job, Branch, Repository Tag, Release, Member, Project | Read |
| CI Config | Read, Validate |

**What such a token does not get.** Each is a permission of its own:

| Action | Permission that is left out |
|---|---|
| Merge, approve | Merge Request: Merge, Approve |
| Push with git | Code: Push |
| Commit or change a file through the API | Commit: Create; Repository: Create |
| Create a branch, tag or release | Branch, Repository Tag, Release: Create |
| Read CI/CD variables | Variable: Read |

The token can also be limited to chosen projects.

**Why this matters.** The setting of our `gitlab` server (`GITLAB_PERMISSION_MODE=modify`) blocks deleting, but not merging and pushing (code of 3.1.2). Only the token can forbid these.

**What it does not solve.** An agent with a shell can still read every other login on the computer, such as that of `glab` or git. So SEC-T660-01 gets smaller and stays open, unless the agents' account holds no login that can push or merge.

## The decision: how far to go

| | Option 1 (recommended) | Option 2 | Option 3 |
|---|---|---|---|
| What | Two narrow tokens: one for the `gitlab` server, as above; one for `glab` and git, for chosen projects only. The isolation is tested in a throwaway virtual machine and described in the guide | Renew the token as it is today; correct the guide | Option 1, and the isolation is set up on the user's own computer. The agents' account holds no login that can push or merge |
| A misled agent can merge or push | Yes, with the second token, but only in the chosen projects | Yes, wherever the user can | No |
| SEC-T660-01 | smaller, still open | unchanged | can be closed, after a security review |
| The user's daily work | as today | as today | the user pushes and merges by hand, or from a second account |
| Work for the user | create tokens, run one check, provide a virtual machine | renew one token | as option 1, and the setup on the own computer |

Option 1 is recommended: it removes much of the damage that a misled agent can do and keeps the present way of working. Option 3 can follow later with the same tested steps.

## Tasks (option 1)

| Task | Owner | What |
|---|---|---|
| T1035 | devops-engineer | A check that the user runs: `scripts/check-gitlab-token.py` gets a mode that tries each permission of both tables in a private scratch project and prints allowed or refused, never the token. A forbidden action is tried on something that does not exist, so nothing happens if it is allowed by mistake. The mode also accepts a fine-grained token, and the script has tests against a stand-in for GitLab |
| T1036 | devops-engineer | Steps for the isolation: the `gitlab` server runs as a second OS user who alone can read the token, and the assistant may start only this one server. Written first, then run in the throwaway virtual machine with a throwaway token |
| T1037 | technical-writer | `implementation/PREREQUISITES.md` and the wiki: the fine-grained token takes its place by the result of the check; the permission table; the isolation steps, and what they do not solve |
| T1038 | tech-lead, security-engineer | Code review and security review of T1035 to T1037 |
| T1039 | security-engineer, then orchestrator | The review of SEC-T660-01 and SEC-T665-01 that is due on 2027-01-28, and the rows of `docs/tracked-debt.md` |

**The user's steps,** each with exact instructions when it is due:

1. Create a throwaway fine-grained token for a private scratch project, run the check, send the output (it holds no secret), revoke the token.
2. Provide a throwaway virtual machine with temporary access, as for the benchmark pilot.
3. Create the two real tokens, put them in place, run the check again, revoke the old token. At the latest on 2027-01-26.

```mermaid
graph TD
  T1035 --> A[review and merge A]
  A --> U1[user: check with a throwaway token]
  T1036 --> U2[run in the virtual machine]
  U1 --> T1037
  U2 --> T1037
  T1037 --> B[review and merge B]
  B --> U3[user: real tokens, revoke the old one]
  U3 --> T1039
  T1039 --> C[merge C]
```

Three merge requests: A the check, B the guide, C the record of the review. If the live check fails, the guide says so, the token is renewed as today, and the plan stops after B and C.

## Review class (ADR-018)

Security-relevant: token handling and two open `SECURITY:MEDIUM` findings.

## Acceptance criteria

- The live check shows each permission that the agents need as allowed, and merge, approve, push, commit, branch, tag, release and variables as refused.
- The `gitlab` server of the pinned version starts with the fine-grained token and answers one read call and one create call in the scratch project.
- In the virtual machine, the assistant's user can use the server and cannot read the token: not as a file, not in the environment and not through `/proc`.
- No token value appears in an output, a log, a commit or the chat.
- The old token is revoked before 2027-01-28, and the review of both findings is in `docs/tracked-debt.md`.
- Before each merge: the full suite on the exact commit in a clean worktree, and a green pipeline.

## Risks

| Risk | Mitigation |
|---|---|
| A permission is missing and a tool fails later | The check covers every GitLab tool that an agent holds; the old token is revoked only after it passes with the real token |
| A public project hides a refusal, because GitLab then answers as for a visitor | The check needs a private project and stops at a public one |
| A rule that lets the assistant start the server as another user opens more than that | One fixed command in a file that only the administrator can change; security review; tried in the virtual machine |
| The `gitlab` server or `glab` does not work with such a token | Found with the throwaway token, before the real one changes |
| Time | The check comes first. Without a result by 2027-01-20, the token is renewed as today |

## Not in scope

- A new acceptance of SEC-T660-01 and SEC-T665-01: due at the next release, in a plan of its own (item 43).
- The renewal of the CWSO token (before 2027-01-29).
- TD-T1016-03, and a release.

## Constraints

No agent creates, holds or reads a real token. Subagents never merge, push, tag or release. No change on the user's computer, in a GitLab project or on a server without the user. No `docker` in a brief. A root refresh, if the guide's changes need one, is shown to the user first.

## Approval

- [ ] User approved on YYYY-MM-DD, with option __
- [ ] Plan locked; a later revision is a new plan with the next free number
