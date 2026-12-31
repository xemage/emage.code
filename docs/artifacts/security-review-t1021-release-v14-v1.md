# Security gate T1021: release v14.0.0

**Date:** 2026-12-23
**Reviewed commit:** `6c333609af0200251ceaa1f5b21a402aa577c588`, tip of `release/v14.0.0`
**Based on:** `docs/tasks/task-T1021.md`; `docs/plans/plan-241-release-v14.md` (all addenda); `docs/releases/v14.0.0.md`; `docs/tracked-debt.md`; `docs/artifacts/tracked-debt-register-v47.md`; `docs/artifacts/security-review-t993-tracked-debt-v1.md`; `docs/artifacts/security-review-t1024-playwright-pin-v1.md`; `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md`; `docs/artifacts/mcp-pin-audit-next-v3.md` (T1015); `docs/artifacts/release-next-audit-v3.md` (T1014); `docs/wiki/mcp-pin-bump-checklist.md` (called "checklist" here); `implementation/knowledge/skills/validation-gates/SKILL.md`

I read files, diffs and public pages, and ran nothing. Paths are relative to the worktree.

## Answer

**FAIL: v14.0.0 may not ship yet.** Risk level HIGH. New findings: 0 critical, 1 high, 1 medium, 1 low.

I found no new fault in the code of v14.0.0. One point outside the code stands in the way. The project's own rule forbids a release tag until the kernel under the release runner is patched. Published kernel flaws call for that patch, and nobody has checked which kernel runs there. If it is new enough, one command and one table row close the point. The next verdict can then be CONDITIONAL_PASS at best, because the user accepted two findings graded MEDIUM for this release.

| Id | Grade | What | Who | Due |
|---|---|---|---|---|
| SEC-T1021-01 | `SECURITY:HIGH` | The kernel under the release runner was not checked | the user; the orchestrator for the record | before any release tag, the probe tag included |
| SEC-T1021-02 | `SECURITY:MEDIUM` | The guide says how to keep an old MCP server, but not that its version has published flaws | release-manager (document, T1022, first commit); orchestrator (wiki) | before `release/v14.0.0` is merged |
| SEC-T1021-03 | `SECURITY:LOW` | A server entry in your own Claude Code settings gets no more updates, and no text says so | as SEC-T1021-02 | in the same commits |

SEC-T1021-02 is to be fixed before the release ships, so the user need not be asked about it. Applied word for word, the texts below need no further review; version 2 of this document confirms them.

## Findings

### SEC-T1021-01 The kernel under the release runner was not checked

- **Severity:** SECURITY:HIGH
- **Category:** OWASP A06 (Vulnerable Components)
- **Location of the rule:** checklist line 43; item 44, `docs/tracked-debt.md:184`
- **Location of the gap:** `docs/artifacts/mcp-pin-audit-next-v3.md:211` and `:213`; checklist sections 4 and 5; `docs/tracked-debt.md:102`

**What is wrong.** The three tag jobs run in Docker, inside an LXC container on a Proxmox VE host. An LXC container uses the kernel of its host. The rule applies as soon as "a critical advisory for a container escape" is published, among others for the Linux kernel. Its examples include "a Proxmox VE kernel security update, or an entry in the CISA Known Exploited Vulnerabilities catalog". The user then patches at once, and: "Until it is patched, do not push a release tag".

Two published flaws fall under this rule, and a third one if the host is an NFS server:

| Flaw | Why the rule applies | Fixed in the Proxmox kernel |
|---|---|---|
| CVE-2026-98432, in the IPv4 TCP code | [Red Hat](https://access.redhat.com/security/cve/cve-2026-98432) and [Ubuntu](https://ubuntu.com/security/CVE-2026-98432) rate it Critical (9.8). [Proxmox](https://forum.proxmox.com/posts/874674/) published a kernel update for it on 2026-10-31 (PSA-2026-00080-1) | 7.0.14-25 |
| CVE-2026-52910, in the BPF code | On [CISA's list](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) since 2026-12-09. [CrowdStrike](https://www.crowdstrike.com/en-us/blog/crowdstrike-observed-llm-assisted-campaign-against-apereo-cas/) saw an attacker try it three times from inside a Docker container to get out; it saw no success. [Red Hat](https://access.redhat.com/security/cve/cve-2026-52910) rates it Important, [Ubuntu](https://ubuntu.com/security/CVE-2026-52910) High (7.8) | 7.0.14-1, judged by its number: the upstream fix is in 7.0.13. I found no Proxmox text that names this flaw |
| CVE-2026-99362, in the NFS server | Only if the host serves files over NFS. [Proxmox](https://forum.proxmox.com/threads/proxmox-virtual-environment-security-advisories.149331/page-6), 2026-11-26 (PSA-2026-00103-1) | 7.0.14-30 or 7.3.3-1 |

No source that I read shows an escape from a container with CVE-2026-98432. Ubuntu says that local processes can set the socket options that the flaw needs, so I count a process in a container too. For the older Proxmox kernels 6.8 and 6.17 I found no fix of the first two flaws. Support for Proxmox VE 8 ended in August 2026.

**Nobody has checked it:**

- T1015 writes "Host kernel | not checked", and two lines later "none stops the tag by that rule".
- T1014 and plan-241 ask the user only for Docker Engine and GitLab Runner. My review T1024 looked only at Docker's advisories.
- Section 5 of the checklist has never held the kernel or the Docker version of this runner. Section 3 asks for both at every image review; the last one was on 2026-12-12.
- `docs/tracked-debt.md:102` lists the release conditions without item 44. My review T993 left it out as well.
- The tag of v13.0.0 was pushed on 2026-12-10 without this check.

**What could happen.** Code that gets into a tag job could use such a flaw to become root on the host. It could then change what the `release` job publishes, use its job token, and reach everything else on that host. Point 3 of the rule, "Nothing else in that LXC", does not help, because the kernel is shared.

**What speaks for a lower grade.** Only protected tags start these jobs. Their images are pinned by digest and their Python packages by hash, so an attacker first needs code in such a job. The host may also be up to date already. I know of no sign of misuse, but I could not look for one.

**Why HIGH.** It fits the definition: a significant flaw that needs specific conditions. The project treats an exploited browser flaw the same way (F-1 of T1015, and the rule for SEC-T1024-03). The state is unknown, and for a condition that blocks the tag "not checked" is not "met". With a lower grade the rule would still stop the tag.

**Fix, in this order:**

1. The user runs `uname -r` on the Proxmox VE host of the release runner. It must show 7.0.14-30-pve or later, or 7.3.3-1-pve or later.
2. If it is older, the user updates all packages of the host, not only the kernel, and reboots. [Two advisories of 2026-12-21](https://forum.proxmox.com/threads/proxmox-virtual-environment-security-advisories.149331/page-7) (PSA-2026-00131-1, PSA-2026-00132-1) say in their titles that files on the host can be written through container functions; I read only the titles. Proxmox VE 8 needs the upgrade to version 9 first. The alternative is to move the runner into a virtual machine with a current kernel. Its settings in checklist section 3 then move with it.
3. Best in the same step: Docker Engine 29.10.1 or later (SEC-T1015-03, still not a release condition) and GitLab Runner 19.5.6 or later.
4. The orchestrator applies the three texts below on the release branch.
5. I write version 2 of this review.

Do this before the probe tag, so that the probe also tests the updated runner. If the probe has already run, version 2 says whether it must run again.

New row for checklist section 5:

```markdown
| <date> | The user, on the release runner and its host (item 44, SEC-T1021-01), recorded by the orchestrator (plan-241) | Host: `uname -r` = <version>, last reboot <date>. It has the fixes of CVE-2026-98432 (PSA-2026-00080-1), CVE-2026-52910 (CISA's list, 2026-12-09) and CVE-2026-99362 (PSA-2026-00103-1). In the LXC: Docker Engine <version>, containerd <version>, runc <version>, GitLab Runner <version>. |
```

New line for checklist section 4:

```markdown
- [ ] **The release runner is patched (item 44; SEC-T1021-01), before the first tag of the release, the probe tag included.** Read CISA's Known Exploited Vulnerabilities list, [Proxmox's security advisories](https://forum.proxmox.com/threads/proxmox-virtual-environment-security-advisories.149331/) (last page first), and the advisories of runc, containerd, Docker Engine and GitLab Runner since the last row of section 5. The user reads the versions that are running: `uname -r` on the Proxmox VE host, and Docker Engine, containerd, runc and GitLab Runner in the runner's LXC. Record them in section 5. "Not checked" counts as not met: no release tag.
```

In `docs/tracked-debt.md:102`, after "the probe tag of item 52 point 18,":

```markdown
the patched release runner of item 44 (before the first tag, the probe tag included),
```

### SEC-T1021-02 The guide says how to keep an old server, but not that its version has published flaws

- **Severity:** SECURITY:MEDIUM
- **Category:** OWASP A06 (Vulnerable Components)
- **Location:** `docs/releases/v14.0.0.md:77-82` (MI-1) and `:297` (Rollback Plan); `docs/wiki/mcp-servers.md:214`

**What is wrong.** MI-1 says "copy its whole entry". The copy then starts the version that v13.0.0 had:

| Server in v13.0.0 | Published advisories that cover it | Fixed in |
|---|---|---|
| `mcp-server-git` 2026.10.10 | 25: five critical, twelve high, seven medium, one low | 2026.12.5; the newest version is 2026.12.18 |
| `@modelcontextprotocol/server-filesystem` 2.4.0 | 6: one high, three medium, two low. The high one and two of the medium ones need the option `--read-only-dir`, which our entry did not set | 2.4.2; the last one in 2.5.0 |
| `@modelcontextprotocol/server-sequential-thinking` 1.0.0, `@supabase/mcp-server-supabase` 0.13.0 | none found | – |

I read two of them at the source. [GHSA-pjvq-3c9r-6h2q](https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-pjvq-3c9r-6h2q) is critical. [GHSA-6hqx-gqrx-c5r2](https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-6hqx-gqrx-c5r2) is high: a call that only reads, such as `git_status`, can start a program that the repository names in its own `.git/config`.

**What could happen.** Someone follows MI-1 and later opens a hostile repository. The server runs the attacker's program with the user's rights. MI-2 and MI-10 name such flaws for two other servers, so a reader will take the silence of MI-1 for "none known".

**Why MEDIUM.** The risk is not new, because v13.0.0 starts the same versions. It concerns only people who keep the server, and no agent of emage.code uses it.

**A wrong sentence next to it.** MI-1 says at the end of line 82: "With the other assistants only your main session can use the server." On Codex every agent has all servers of the session (`docs/wiki/codex-setup.md`, "Agents").

**Fix.** In the release document, replace the first bullet of MI-1 and its example (lines 77 to 81) with:

````markdown
- **To keep a server,** copy its whole entry before the update and give the copy a name of your own. The update does not touch the copy. From then on you update this server yourself. **Change the version in your copy at once: the old versions of `git` and `filesystem` have published security flaws.** `mcp-server-git` 2026.10.10, the version of v13.0.0, is in the range of 25 advisories, five of them critical: a repository can make the server run a program of its own. Use 2026.12.18 or later. `filesystem` 2.4.0 is in the range of six; use 2.5.0 or later, which asks for Node.js 24 or later (read on 2026-12-23). In `.mcp.json` of Claude Code, for example:
  ```json
  "filesystem": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem@2.4.0", "."] },
  "filesystem-mine": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem@2.5.0", "."] }
  ```
````

Replace the last sentence of line 82 with:

```markdown
On Codex every agent can use such a server, too. With the other assistants only your main session can.
```

Replace line 297 with:

```markdown
- **What comes back:** the four removed servers, `git` and `filesystem` with the flaws named in MI-1, and the old `gitlab` and `playwright` servers with the flaws named in MI-2 and MI-10.
```

In `docs/wiki/mcp-servers.md`, replace line 214 with:

```markdown
- To keep one, copy its entry under a name of your own (for example `filesystem-mine`) before you update. Then you pin and update its version yourself. Change the version at once: `mcp-server-git` 2026.10.10, the last one that we shipped, is in the range of 25 published advisories, five of them critical (a repository can make the server run a program of its own), and `@modelcontextprotocol/server-filesystem` 2.4.0 is in the range of six. On 2026-12-23 the versions with all fixes were `mcp-server-git` 2026.12.18 and `@modelcontextprotocol/server-filesystem` 2.5.0.
```

### SEC-T1021-03 A server entry in your own Claude Code settings gets no more updates

- **Severity:** SECURITY:LOW
- **Category:** OWASP A05 (Security Misconfiguration)
- **Location:** `docs/releases/v14.0.0.md:143` (MI-5); `docs/wiki/mcp-servers.md:47-48`

**What is wrong.** Both texts tell the user to put a server's entry with `"alwaysLoad": true` into their own settings, and say that Claude Code then uses this entry instead of ours. They do not say what follows: an update of emage.code no longer changes the version or the limits of that server. For Codex our installer prints this warning in the same case.

**What could happen.** For `context7`, the example, nothing is lost: its entry holds only an address, the same as in `implementation/.mcp.json:57-61`. A copy of `gitlab` or `playwright` would keep an old version with its flaws, and a shortened copy would also lose the limits, such as `GITLAB_PERMISSION_MODE` or the blocked addresses.

**Fix.** Insert this in both places, directly after the sentence that says which entry Claude Code uses:

```markdown
From then on this server is yours: an update of emage.code no longer changes its version or its limits. So copy the whole entry, and change the version yourself when a release does.
```

If this is not done in the same commits, it becomes a row in `docs/tracked-debt.md`.

## The seven points of the brief

1. **The whole range.** No further finding. Two cases of changes that act together became findings: servers removed with a guide to keep them (SEC-T1021-02), and tools on demand with an entry of your own (SEC-T1021-03). In order are:
   - The security rule no longer loads at every start on every client. But its six constraints, the Git commands that need approval and the files that nobody may read are in `AGENTS.md`, which always loads.
   - The agent `poc-orchestrator` and its three commands read the rule for proof-of-concept work first.
   - A change with a security-relevant file can never be classed as small, and in doubt the higher class applies.

   **The two changes that no review had read:** `docs/tracked-debt.md:107` and `:108` changed only a path into "that version's release document"; the meaning is the same. The passage in `docs/wiki/mcp-servers.md:42-54` is right except for SEC-T1021-03. This gate is their review under ADR-018.
2. **`docs/tracked-debt.md`.** Nothing is gone, narrowed, regraded or moved later without a record.
   - Of the 65 open ids of register v47, 61 are still open. Four are closed with evidence: SEC-T978-01, SEC-T978-03, SEC-T867-03 and TL-T876-02. 15 ids are new.
   - SEC-T702-01 to -06 left the accepted risks because they are fixed (T993).
   - All 38 checklist numbers are still there, 56 to 59 are new, and the six dates are unchanged.
   - SEC-T950-01 and -02 are "Due now". I read the new notice function in `scripts/install.sh`; both can wait for the next edit of that file.
3. **Rows changed for v14.0.0.** The rows of both accepted findings and item 43 are right; item 43 names all six clients. I confirm row 52.18 as TL-T1014-07 reads it: on the probe tag only the two gate jobs run, and `release` is read in the pipeline of the real tag. Item 48 holds: nobody has run the Opencode check, so nothing reopens.
4. **The acceptance record** matches for both findings (next section). T1016, version 2, still holds for this commit. Since the state that it read, the tool lists, the generator and the platform files have not changed, and `servers.yaml` changed only in the Playwright version. No published advisory covers `@zereight/mcp-gitlab` 3.1.2.
5. **What the document says about security.** The two texts of T1024 stand as approved: MI-2, with the second sentence as changed in Addendum 3, and K-49. K-16, MI-9, MI-10, K-20, K-51 and K-52 say what the reviews found, and nothing is overstated. SEC-T1021-02 and SEC-T1021-03 are missing.
6. **What is new since the last review:**
   - **Chrome:** no attack is known on a flaw that was fixed after 2026-12-09. CISA's list is read up to [2026-12-23](https://github.com/cisagov/kev-data/commit/2907ab2) (1,867 entries; the four newest concern Quantum CatDV and Movable Type). Google's posts are read up to the newest one, of 2026-12-21. SEC-T1024-03 stays LOW today and is checked again on the day of the tag.
   - **Packages:** no published advisory for Playwright, its server, the Brave server or `toolradar-mcp`. `server-memory` 1.0.0 has the three that K-51 names. The pin audit found nothing.
   - **Release runner:** SEC-T1021-01.
7. **Secrets.** The scan names 99 new lines in 10 files. I read the hits in the five files that are not benchmark results, and a part of one result file. They are variable names, file paths, token counts and one invented test value. The orchestrator read all 99. No secret.

## The record of the two accepted findings, for T1022

For SEC-T660-01 and for SEC-T665-01, K-16 agrees with plan-241 Addenda 3 and 4 in the id, the grade, the user's words, the release, the owner, the fix, who can close it, the deadline, the question date, both commits and the confirming review. The conditions of ADR-011, ADR-015, ADR-016 and ADR-017 are met as far as I can check. I cannot check that the question was pushed before it was asked, or that the dialog showed the same text; the orchestrator recorded both in Addendum 4.

T1022 writes these lines under Conditions. If the verdict is issued on another day, only the date after "still ahead on" changes.

```markdown
- SEC-T660-01: `risk_accepted_by=@user`, "Accept for v14.0.0 (Recommended)", 2026-12-23, grade=SECURITY:MEDIUM, release=v14.0.0, mitigation=the remediation plan as shown to the user: owner the user (isolation) and devops-engineer (documentation), current owner unchanged. Fix: none possible in the harness. Who can close it outside the harness: only the user; the GitLab server runs with a limited token under a separate OS user, in a container or in a virtual machine that the agents cannot read, and the account of the agents holds no `glab` or git login; GitLab and the client vendors could only reduce it. No harness fix exists: the confirming review is the Security Engineer's T1016, version 2, `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md`, dated 2026-12-23, made for v14.0.0 before the question. The question is recorded verbatim in plan-241 Addendum 3, recorded in commit `aa812aec` (merge request !776, squashed into `develop` as `ced57aa8`), question put on 2026-12-23 (`docs/plans/plan-241-release-v14.md`, § Question for v14.0.0: SEC-T660-01); the answer is recorded in plan-241 Addendum 4, commit `9f765ab7` of the same merge request. The review date 2027-01-28, at the token renewal, is the plan's deadline. deadline=the review on 2027-01-28, not a fix date, still ahead on 2026-12-23; v14.0.0 must be tagged before it, by 2027-01-27. A new acceptance by the user at the next release that ships it, or sooner if the deadline moves later or passes before the release ships, or the fix changes. No plan deadline for this finding has passed since v11.0.0 (T1016). As history (ADR-015 Rule 2): the v8.0.0 plan's deadline, "the sprint after v8.0.0", passed at the latest on 2026-11-01; that acceptance was given for v8.0.0, and the passed deadline was cured by the user's acceptance for v11.0.0 of 2026-11-13.
- SEC-T665-01: `risk_accepted_by=@user`, "Accept for v14.0.0 (Recommended)", 2026-12-23, grade=SECURITY:MEDIUM, release=v14.0.0, mitigation=the remediation plan as shown to the user: owner the user (isolation) and devops-engineer (documentation), current owner unchanged. Fix: none possible in the harness. Who can close it outside the harness: only the user; the GitLab server runs with a limited token under a separate OS user, in a container or in a virtual machine that the agents cannot read, the account of the agents holds no `glab` or git login, and swap and hibernation are encrypted or switched off; GitLab and the client vendors could only reduce it. The swap and hibernation clause is that of the confirming review, T1016, version 2 (TL-T821-01). No harness fix exists: the confirming review is the Security Engineer's T1016, version 2, `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md`, dated 2026-12-23, made for v14.0.0 before the question. The question is recorded verbatim in plan-241 Addendum 3, recorded in commit `aa812aec` (merge request !776, squashed into `develop` as `ced57aa8`), question put on 2026-12-23 (`docs/plans/plan-241-release-v14.md`, § Question for v14.0.0: SEC-T665-01); the answer is recorded in plan-241 Addendum 4, commit `9f765ab7` of the same merge request. The review date 2027-01-28, at the token renewal, is the plan's deadline. deadline=the review on 2027-01-28, not a fix date, still ahead on 2026-12-23; v14.0.0 must be tagged before it, by 2027-01-27. A new acceptance by the user at the next release that ships it, or sooner if the deadline moves later or passes before the release ships, or the fix changes. No plan deadline for this finding has passed (T964, T974).
- Record comparison (ADR-017 R1; items 54.1 and 54.2): owner the orchestrator (the top-level session), mitigation compare this verdict's record with plan-241 Addendum 3 (commit `aa812aec`, question date 2026-12-23) and Addendum 4: the user's words, the release, the plan, and each finding's id and grade, for SEC-T660-01 and SEC-T665-01 separately; a missing section or any mismatch voids the acceptance (fail closed), deadline before the merge of `release/v14.0.0`.
- Day of the tag (SEC-T1024-03, SEC-T1021-01): owner the orchestrator, mitigation read CISA's list, Google's Chrome Releases posts and Proxmox's security advisories again. If a Chrome flaw that was fixed after 2026-12-09 is used in attacks, SEC-T1024-03 becomes HIGH and stops the tag. A new critical container-escape advisory stops the tag until the runner is patched. Deadline the push of the tag `v14.0.0`, by 2027-01-27.
```

- The inputs of the release gate name plan-241 Addendum 3 and T1016, version 2 (item 54.1).
- While this gate is FAIL, T1022 cannot issue a passing verdict. The line `Security:` under Gate Verdicts then cites version 2 of this review.

## What I read and what I did not check

- **Read by myself:** the release document, plan-241, the debt file and register v47, the four ADRs named above, the diffs of scripts, CI, generator, platform files, agents, skills, commands and rules, and the changed words of the guides.
- **Read at the source on the web:** CISA's additions of 2026-12-23; Proxmox's advisories from 2026-11-12 on and the one of 2026-10-31; the pages of Red Hat, Ubuntu and CrowdStrike; two advisories of the `git` server; the version lists of `mcp-server-git` and `server-filesystem`; the advisory pages of Playwright, Brave and `toolradar-mcp`.
- **Taken from the orchestrator's files:** the lists of changes, the secret scan, the pin audit, CISA's list up to 2026-12-22, Google's posts and the advisory lists of three repositories.
- **Not checked:** any version on the runner or its host, and whether the probe tag has already run. No client, server, script or test was run. Of the changed tests I read only the lines that the secret scan names. I did not read `docs/artifacts/codex-smoke-test-v1.md` or ADR-019 for this gate.
- **Limit of a tool:** my search tool refuses the release worktree. I searched only the main checkout (`68416c86`) and read the release files one by one.
- **Not opened:** `tests/golden/held-out/`, secrets, `.env` files and the user's settings files.

## Compliance checklist

- [x] OWASP Top 10 reviewed
- [x] Authentication: no login changed; the two accepted findings stay as recorded
- [x] Authorization: tool lists and approvals are unchanged or narrower
- [x] Input validation: the new installer scripts treat their input as untrusted
- [x] Secrets management verified
- [ ] Dependencies audited: the packages are, the release runner's host is not (SEC-T1021-01)
- [x] Security headers: not applicable, the release has no web service
- [x] Logging: the new scripts print names and numbers, no values

## Gate Verdict: Security

**Gate:** security
**Executor:** security-engineer
**Date:** 2026-12-23
**Target:** release v14.0.0, commit `6c333609`

### Verdict: FAIL

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| 1 | SECURITY:HIGH | security | SEC-T1021-01: the kernel under the release runner was not checked, although published flaws call for a patch before any tag | check, patch if needed, record, then version 2 of this review |
| 2 | SECURITY:MEDIUM | security | SEC-T1021-02: no warning about published flaws where the guide says how to keep an old server | apply the texts before the merge |
| 3 | SECURITY:LOW | security | SEC-T1021-03: no word that an own server entry gets no more updates | apply the sentence in the same commits |

### Conditions (if CONDITIONAL_PASS)

None now, because the verdict is FAIL. When SEC-T1021-01 is closed, these remain:

- [ ] The texts of SEC-T1021-02 and SEC-T1021-03 — owner: release-manager (document) and orchestrator (wiki); due: before `release/v14.0.0` is merged
- [ ] The Conditions lines of SEC-T660-01 and SEC-T665-01 — owner: release-manager; due: with the release verdict (T1022)
- [ ] The recorded comparison of these lines with plan-241 Addenda 3 and 4 — owner: orchestrator; due: before `release/v14.0.0` is merged
- [ ] The check on the day of the tag — owner: orchestrator; due: the push of the tag, by 2027-01-27

### Summary

The code and the acceptance record of v14.0.0 are in order. The release must wait until the kernel under the release runner is checked and, if needed, patched. Two texts for users need an addition before the merge.

## VERDICT: FAIL

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 1 | 0 | 1 |
| MEDIUM | 3 | 2 | 1 |
| LOW | 1 | 0 | 1 |

MEDIUM includes SEC-T660-01 and SEC-T665-01, which count as resolved for v14.0.0 only, by the user's acceptance. The LOW items that `docs/tracked-debt.md` already tracks are not counted.

### Justification

SEC-T1021-01 is graded HIGH and is open, so the gate fails (`validation-gates` § Verdict Rules). The project's own rule also forbids a release tag in this state. I found no breach of an Immutable Security Constraint, and no required control that v14.0.0 omits, removes, disables or weakens.

### Blockers

- BLK-T1021-01: the kernel under the release runner is unchecked (SEC-T1021-01), type=external, severity=SECURITY:HIGH, affected_assets=[the release runner #59129270 and its Proxmox VE host, the tags `v14.0.0-gate.1` and `v14.0.0`], owner=the user (check and update) and the orchestrator (record), retry=0 of 2, escalation=the orchestrator, who asks the user

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 0 new; SEC-T660-01 and SEC-T665-01 accepted for v14.0.0 |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 1 (SEC-T1021-03) |
| A06: Vulnerable Components | Yes | 2 (SEC-T1021-01, SEC-T1021-02) |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes | 0 |
| A09: Logging & Monitoring | Yes | 0 |
| A10: SSRF | Yes | 0 |
