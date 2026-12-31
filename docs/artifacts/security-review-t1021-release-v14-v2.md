# Security gate T1021: release v14.0.0, version 2

**Date:** 2026-12-31
**Reviewed commit:** `75c2e1876f801741e71c98f6f41529f1a5de0de4`, tip of `release/v14.0.0`
**Based on:** `docs/artifacts/security-review-t1021-release-v14-v1.md` (version 1, on `6c333609`); `docs/artifacts/security-review-t1026-t1027-v1.md` (on `03e0f6b2`); `docs/tasks/task-T1021.md`; `docs/plans/plan-241-release-v14.md` (Addenda 1 to 10); `docs/artifacts/qa-gate-release-v14-v2.md`; `docs/releases/v14.0.0.md`; `docs/tracked-debt.md`; `docs/wiki/mcp-pin-bump-checklist.md` (called "checklist" here)

I read files and public pages and ran nothing. The data of the release runner was read by the orchestrator. Paths are relative to the worktree.

## Answer

**CONDITIONAL_PASS: v14.0.0 may ship from the security side when the conditions in section 4 are met.** The FAIL of version 1 is lifted: the host of the release runner is updated and was restarted. No finding graded CRITICAL or HIGH is open. The verdict is not PASS because the user accepted two findings graded MEDIUM for this release.

| Id | Grade | State |
|---|---|---|
| SEC-T1021-01, the kernel under the release runner was not checked | `SECURITY:HIGH` | **closed** (section 1) |
| SEC-T1021-02, no warning about the flaws of the old servers | `SECURITY:MEDIUM` | **closed**; the texts are in MI-1, the Rollback Plan and `docs/wiki/mcp-servers.md:216` |
| SEC-T1021-03, an own server entry gets no more updates | `SECURITY:LOW` | **closed**; the text is in MI-5 and `docs/wiki/mcp-servers.md:48-50` |
| SEC-T1021-04, the release runner was open to a second project | `SECURITY:LOW` | new, **closed** (section 1) |
| Several assistants in one project (from QA-T1019-11) | `SECURITY:MEDIUM` | **closed** by step 3 of the Migration Guide; the rest is LOW and tracked (section 2) |

## 1. The release runner

### SEC-T1021-01 is closed

The orchestrator read these versions on 2026-12-31:

| Part | Running | Needed | Result |
|---|---|---|---|
| Kernel of the host | 7.0.14-37-pve, also printed by a job on this runner | 7.0.14-33 or later | met |
| Docker Engine | 29.10.2 | 29.10.1 or later (SEC-T1015-03) | met |
| containerd, runc | 2.4.3, 1.5.3 | no critical escape that applies | met, see below |
| GitLab Runner | 19.7.0 | 19.5.6 or later | met |

**The minimum of version 1 was too low.** Version 1 asked for 7.0.14-30. It missed CVE-2026-145930 ("Dirty Wrap"), a flaw in the kernel's TLS code that became public on 2026-12-16:

- A local user can become root. The finder also reported [a way out of a default Docker container](https://thehackernews.com/2026/12/new-linux-dirty-wrap-exploit-lets.html) if the host has loaded the TLS module. An exploit is public; no attack was reported.
- [Ubuntu](https://ubuntu.com/security/CVE-2026-145930) scores it 7.8.
- [Proxmox](https://forum.proxmox.com/threads/dirty-wrap-cve-2026-145930-kernel-fix.188173/) shipped the fix in 7.0.14-33, and in 7.3.9 for the 7.3 series.

The running kernel is newer than the fixes of all four flaws. I judge this by the version number. I found no list of changes for 7.0.14-37.

**Two newer advisories do not stop the tag.** Both are graded High, not critical, and neither fits this runner:

| Advisory | Covers | Why it does not apply |
|---|---|---|
| [GHSA-xvf6-j2xc-68w3](https://github.com/opencontainers/runc/security/advisories/GHSA-xvf6-j2xc-68w3), 2026-12-18 | runc up to 1.5.3; fixed in 1.5.4 | It needs the mount option `tmpcopyup`. The advisory says that Docker and containerd do not use it |
| [GHSA-mg9q-2m7w-vv47](https://github.com/containerd/containerd/security/advisories/GHSA-mg9q-2m7w-vv47), 2026-12-22 | containerd 2.4.0 to 2.4.3; fixed in 2.4.4 | It needs a container that is restored from an untrusted checkpoint. The tag jobs do not do this |

Take both fixes at the next update of the runner.

### SEC-T1021-04 The release runner was open to a second project

- **Severity:** SECURITY:LOW. **Category:** OWASP A01 (Broken Access Control)
- **What was wrong:** the runner was not locked to emage.code. A second project, left over from the check of plan-206, could use it too. plan-159 line 24 had recorded it as locked.
- **What could have happened:** code from the second project could have run on the machine that publishes our releases.
- **Why LOW:** the second project is private and the user is its only member. It has no other access that could start a job. The runner also takes only protected branches and tags, and only jobs with its tag.
- **Closed:** GitLab's API now shows `locked = true`, emage.code as the only project, `ref_protected`, and no untagged jobs. The new checklist line in section 3 repeats this check at each release.

### Corrections to version 1

- **Ubuntu's score** for CVE-2026-52910 is 6.4. The 7.8 is Red Hat's. The rule applied because of CISA's list, not because of the score.
- **"Only protected tags start these jobs"** was too narrow. The runner takes jobs from protected branches too.
- **A virtual machine with Debian 13** (kernel 6.12.122-1 or later) would also have been a valid way.
- **The Proxmox host needs its own update in any case.** On 2026-12-22 and 2026-12-23 [Proxmox](https://forum.proxmox.com/threads/proxmox-virtual-environment-security-advisories.149331/page-7) published fixes for the web login (PSA-2026-00141-1), the consoles (PSA-2026-00144-1) and an escape from a virtual machine (PSA-2026-00148-1). They exist for version 9 only.

## 2. What changed after `03e0f6b2`

- **My three sentences are in.** The forms that QA proposed for two of them (T-8 and T-9) say the same and are clearer. SEC-T1026-05 and SEC-T1026-06 are closed.
- **My five rows are in `docs/tracked-debt.md`.** SEC-T1026-01 now rests on a trial for all folders and stays LOW. SEC-T1026-02 to -04 stay open and LOW.
- **The reason in SEC-T950-01 and SEC-T950-02 is right.** In that file I found nothing closed, narrowed or moved later since my last review.
- **QA's texts for QA-T1019-09 to -14 are right from the security side.** Step 1 and MI-9 now name what an update deletes or replaces.

**Several assistants in one project (QA-T1019-11): `SECURITY:MEDIUM`, closed.** One run updates one assistant. The others kept `gitlab` 2.2.5 and `playwright` 0.0.83, with the flaws of MI-2 and MI-10, while the installer's warning suggested that they were updated. The effect is that of TL-T1020-01, so the grade is the same. It is not HIGH, because nobody is worse off than with v13.0.0. Step 3 now says to run the command once for each assistant, and that a warning may name other folders. What is left is the wrong warning itself. It is `SECURITY:LOW` and belongs to the row TD-T1027-01 (section 3).

**What is new outside the project:**

- **Chrome:** I found no attack on a flaw that was fixed after 2026-12-09. The one Chromium entry that I saw among the newest additions to CISA's list is CVE-2024-3157, a flaw of 2024. Google's stable update of 2026-12-17 fixed a critical flaw (CVE-2026-155242), and I found no report of attacks on it. SEC-T1024-03 stays LOW and is checked again on the day of the tag.
- **CISA's list:** in the part that I read, with additions up to 2026-12-30, CVE-2026-52910 is the only entry for the Linux kernel.

## 3. Texts for the release branch

They replace the three texts of version 1.

**Checklist, section 5, new row:**

```markdown
| 2026-12-31 | The release runner and its host updated (item 44, SEC-T1021-01, SEC-T1021-04), recorded by the orchestrator (plan-241) | Host: Proxmox VE 9.3.1, `uname -r` = 7.0.14-37-pve, restarted on 2026-12-31; a job on runner #59129270 printed the same kernel. By its number it has the fixes of CVE-2026-98432 (7.0.14-25), CVE-2026-52910 (7.0.14-1), CVE-2026-99362 (7.0.14-30) and CVE-2026-145930 (7.0.14-33). In the LXC: Docker Engine 29.10.2, containerd 2.4.3, runc 1.5.3, GitLab Runner 19.7.0; restarted after the update (by the user's report). GitLab's API: `locked = true`, one project, `ref_protected`, no untagged jobs, tag `release-gate`. Open advisories that do not apply here: GHSA-xvf6-j2xc-68w3 (runc, fixed in 1.5.4) and GHSA-mg9q-2m7w-vv47 (containerd, fixed in 2.4.4); take both at the next update. |
```

**Checklist, section 4, new line:**

```markdown
- [ ] **The release runner is patched and locked (item 44; SEC-T1021-01, SEC-T1021-04), before the first tag of the release, the probe tag included.** Read CISA's Known Exploited Vulnerabilities list, [Proxmox's security advisories](https://forum.proxmox.com/threads/proxmox-virtual-environment-security-advisories.149331/) (last page first), and the advisories of runc, containerd, Docker Engine and GitLab Runner since the last row of section 5. Also search for new container escapes in the Linux kernel: Proxmox fixed CVE-2026-145930 without an entry in its list of advisories. Read the versions that are running: `uname -r` on the Proxmox VE host, and Docker Engine, containerd, runc and GitLab Runner in the runner's LXC. Read in GitLab's API that the runner is locked, has one project, takes only protected refs and takes no untagged jobs. Record all of it in section 5. "Not checked" counts as not met: no release tag.
```

**`docs/tracked-debt.md:114`,** after "the probe tag of item 52 point 18,":

```markdown
the patched and locked release runner of item 44 (before the first tag, the probe tag included),
```

**`docs/tracked-debt.md`, row SEC-T1015-03,** at the end of the column "What":

```markdown
Done for the release runner on 2026-12-31 (Docker Engine 29.10.2, checklist § 5); the other hosts that run our jobs are not recorded.
```

**`docs/tracked-debt.md`, row TD-T1027-01,** at the end of the column "What":

```markdown
Security side, SECURITY:LOW: in a project with several assistants the warning suggests that all of them got the new servers, but one run updates only one (QA-T1019-11; step 3 of the v14.0.0 Migration Guide says so).
```

**What may be public:** all texts of this section, version 1 and this version. The checklist already names the runner, its container and its host, and the flaws of version 1 are now patched there. No sentence has to stay out.

## 4. Conditions

- [ ] The texts of section 3 are on the release branch. Owner: orchestrator. Due: before the first tag, the probe tag included
- [ ] After the update of GitLab Runner its `config.toml` still has `services_limit = 0`, `tls-ca-file`, and only the pinned image in `allowed_images` (checklist sections 3 and 4). Owner: the user; the orchestrator records it. Due: before the probe tag
- [ ] The probe tag runs on the updated runner. If it ran before 2026-12-31, it runs again. Owner: orchestrator, with the user's approval. Due: before the push of `v14.0.0`
- [ ] The Conditions lines of SEC-T660-01 and SEC-T665-01 are in the release verdict. Owner: release-manager. Due: with the release verdict (T1022)
- [ ] The recorded comparison of these lines with plan-241 Addenda 3 and 4. Owner: orchestrator. Due: before `release/v14.0.0` is merged
- [ ] The check on the day of the tag. Owner: orchestrator. Due: the push of the tag, by 2027-01-27

### The lines for T1022

They are those of version 1, word for word. If the verdict is issued on another day, only the date after "still ahead on" changes. K-16 of the release document still agrees with them, and T1016, version 2, still holds.

```markdown
- SEC-T660-01: `risk_accepted_by=@user`, "Accept for v14.0.0 (Recommended)", 2026-12-23, grade=SECURITY:MEDIUM, release=v14.0.0, mitigation=the remediation plan as shown to the user: owner the user (isolation) and devops-engineer (documentation), current owner unchanged. Fix: none possible in the harness. Who can close it outside the harness: only the user; the GitLab server runs with a limited token under a separate OS user, in a container or in a virtual machine that the agents cannot read, and the account of the agents holds no `glab` or git login; GitLab and the client vendors could only reduce it. No harness fix exists: the confirming review is the Security Engineer's T1016, version 2, `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md`, dated 2026-12-23, made for v14.0.0 before the question. The question is recorded verbatim in plan-241 Addendum 3, recorded in commit `aa812aec` (merge request !776, squashed into `develop` as `ced57aa8`), question put on 2026-12-23 (`docs/plans/plan-241-release-v14.md`, § Question for v14.0.0: SEC-T660-01); the answer is recorded in plan-241 Addendum 4, commit `9f765ab7` of the same merge request. The review date 2027-01-28, at the token renewal, is the plan's deadline. deadline=the review on 2027-01-28, not a fix date, still ahead on 2026-12-23; v14.0.0 must be tagged before it, by 2027-01-27. A new acceptance by the user at the next release that ships it, or sooner if the deadline moves later or passes before the release ships, or the fix changes. No plan deadline for this finding has passed since v11.0.0 (T1016). As history (ADR-015 Rule 2): the v8.0.0 plan's deadline, "the sprint after v8.0.0", passed at the latest on 2026-11-01; that acceptance was given for v8.0.0, and the passed deadline was cured by the user's acceptance for v11.0.0 of 2026-11-13.
- SEC-T665-01: `risk_accepted_by=@user`, "Accept for v14.0.0 (Recommended)", 2026-12-23, grade=SECURITY:MEDIUM, release=v14.0.0, mitigation=the remediation plan as shown to the user: owner the user (isolation) and devops-engineer (documentation), current owner unchanged. Fix: none possible in the harness. Who can close it outside the harness: only the user; the GitLab server runs with a limited token under a separate OS user, in a container or in a virtual machine that the agents cannot read, the account of the agents holds no `glab` or git login, and swap and hibernation are encrypted or switched off; GitLab and the client vendors could only reduce it. The swap and hibernation clause is that of the confirming review, T1016, version 2 (TL-T821-01). No harness fix exists: the confirming review is the Security Engineer's T1016, version 2, `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md`, dated 2026-12-23, made for v14.0.0 before the question. The question is recorded verbatim in plan-241 Addendum 3, recorded in commit `aa812aec` (merge request !776, squashed into `develop` as `ced57aa8`), question put on 2026-12-23 (`docs/plans/plan-241-release-v14.md`, § Question for v14.0.0: SEC-T665-01); the answer is recorded in plan-241 Addendum 4, commit `9f765ab7` of the same merge request. The review date 2027-01-28, at the token renewal, is the plan's deadline. deadline=the review on 2027-01-28, not a fix date, still ahead on 2026-12-23; v14.0.0 must be tagged before it, by 2027-01-27. A new acceptance by the user at the next release that ships it, or sooner if the deadline moves later or passes before the release ships, or the fix changes. No plan deadline for this finding has passed (T964, T974).
- Record comparison (ADR-017 R1; items 54.1 and 54.2): owner the orchestrator (the top-level session), mitigation compare this verdict's record with plan-241 Addendum 3 (commit `aa812aec`, question date 2026-12-23) and Addendum 4: the user's words, the release, the plan, and each finding's id and grade, for SEC-T660-01 and SEC-T665-01 separately; a missing section or any mismatch voids the acceptance (fail closed), deadline before the merge of `release/v14.0.0`.
- Day of the tag (SEC-T1024-03, SEC-T1021-01): owner the orchestrator, mitigation read CISA's list, Google's Chrome Releases posts and Proxmox's security advisories again. If a Chrome flaw that was fixed after 2026-12-09 is used in attacks, SEC-T1024-03 becomes HIGH and stops the tag. A new critical container-escape advisory stops the tag until the runner is patched. Deadline the push of the tag `v14.0.0`, by 2027-01-27.
```

- The inputs of the release gate name plan-241 Addendum 3 and T1016, version 2 (item 54.1).
- The line `Security:` under Gate Verdicts cites this version.

## 5. What I read and what I did not check

- **Read at `75c2e187`:** the release document, `docs/tracked-debt.md`, plan-241, the checklist, the Quick Start and QA's second report in full; the changed passages of both setup guides and of `docs/wiki/mcp-servers.md`. I read the documents themselves, not the diffs.
- **Read on the web on 2026-12-31:** Proxmox's newest advisories and its thread on CVE-2026-145930; the advisory lists of runc, containerd and Docker Engine, and three of their newest advisories; the changes of GitLab Runner 19.7.0; Ubuntu's pages for two flaws; the start of CISA's list; the titles of Google's posts.
- **Taken from others:** the versions, the restart, and the lock and projects of the runner (orchestrator); the restart of the runner's container (the user's word); all trials.
- **Not checked:** the runner's `config.toml`; whether the probe tag has run; whether anyone misused the runner before the update. For the rest of the range, the review of version 1 stands. I made no new secret scan and no new package audit.
- **Not opened:** `tests/golden/held-out/`, secrets, `.env` files and the user's settings files.

## Compliance checklist

- [x] OWASP Top 10 reviewed
- [x] Authentication: no login changed; the two accepted findings stay as recorded
- [x] Authorization: the release runner serves one project
- [x] Input validation: unchanged since the review of T1026
- [x] Secrets management: verified in version 1
- [x] Dependencies audited: the packages in version 1, the release runner in this version
- [x] Security headers: not applicable, the release has no web service
- [x] Logging: unchanged since version 1

## Gate Verdict: Security

**Gate:** security
**Executor:** security-engineer
**Date:** 2026-12-31
**Target:** release v14.0.0, commit `75c2e187`

### Verdict: CONDITIONAL_PASS

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| 1 | SECURITY:HIGH | security | SEC-T1021-01: closed, the host runs 7.0.14-37-pve | record it with the texts of section 3 |
| 2 | SECURITY:MEDIUM | security | SEC-T1021-02: closed | none |
| 3 | SECURITY:LOW | security | SEC-T1021-03: closed | none |
| 4 | SECURITY:LOW | security | SEC-T1021-04: closed, the runner is locked to one project | check it at each release |
| 5 | SECURITY:MEDIUM | security | QA-T1019-11, security side: closed by step 3 | none |
| 6 | SECURITY:LOW | security | TD-T1027-01, security side: the installer's warning is wrong for other assistants | tracked; next change of the installer |
| 7 | SECURITY:MEDIUM | security | SEC-T660-01 and SEC-T665-01: accepted by the user for v14.0.0 only | the lines of section 4 |

### Conditions (if CONDITIONAL_PASS)

The six conditions of section 4.

### Summary

The release runner is patched and locked, and the texts for users are in place. What is left is to record this, to run the probe tag on the updated runner, and to repeat the checks on the day of the tag.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 1 | 1 | 0 |
| MEDIUM | 4 | 4 | 0 |
| LOW | 3 | 2 | 1 |

MEDIUM includes SEC-T660-01 and SEC-T665-01, which count as resolved for v14.0.0 only, by the user's acceptance. The findings of the review of T1026 and T1027, and the LOW items that `docs/tracked-debt.md` already tracked, are not counted.

### Justification

No CRITICAL or HIGH finding is open. The two MEDIUM findings that ship are accepted by the user for this release, with a deadline still ahead. The one LOW finding is tracked. I found no breach of an Immutable Security Constraint, and no required control that v14.0.0 omits, removes, disables or weakens.

### Blockers

None. BLK-T1021-01 of version 1 is resolved.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 1 (SEC-T1021-04, closed); SEC-T660-01 and SEC-T665-01 accepted for v14.0.0 |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 1 (SEC-T1021-03, closed) |
| A06: Vulnerable Components | Yes | 4 (SEC-T1021-01, SEC-T1021-02 and QA-T1019-11, closed; TD-T1027-01, tracked) |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes | 0 |
| A09: Logging & Monitoring | Yes | 0 |
| A10: SSRF | Yes | 0 |
