# Security Review T993: the living debt file `docs/tracked-debt.md`

**Based on:**
- `docs/tracked-debt.md` at commit `38a9eaa5` (213 lines, read in full), and the lines that T993 adds to `CONTRIBUTING.md` (lines 109 and 110)
- `docs/tasks/task-T993.md`, `docs/plans/plan-237-lean-harness.md`, `docs/decisions/ADR-018-review-depth-by-risk.md` (lines 34 to 53), `docs/artifacts/security-review-t995-plan-237-v2.md`
- `docs/artifacts/tracked-debt-register-v47.md` (§ 5 to § 8) and v46 (§ 5 to § 7), the sections of v1 to v5, v11 to v18, v22 to v26, v29 to v32, v34, v37, v40 to v45 that the rows cite, and a word search of all 47 registers for the user-action ids
- `docs/releases/v13.0.0.md` (K-16 and the Conditions, lines 153 to 163 and 256 to 262), `docs/artifacts/security-confirmation-t974-sec-t660-t665-v1.md`
- The reviews `security-review-t697-t699-debt-checkpoint-refresh-v1.md`, `security-review-t702-*`, `security-review-t852-brave-2-1-5-v1.md`, `security-review-t925-brave-2-2-0-v1.md` and `-v2.md`, `security-review-t959-adr-017-apply-v1.md`, `security-review-t978-batch-ad-v1.md`, `security-review-t690-copilot-security-servers-v1.md`, `security-review-t665-token-handling-v1.md`
- `implementation/PREREQUISITES.md` (the branch at lines 1 to 14 and 176 to 235, and the main checkout's line 4 to compare), `docs/wiki/mcp-servers.md` (branch lines 1 to 76; main checkout lines 123, 124 and 147), `docs/wiki/mcp-pin-bump-checklist.md` § 3, `implementation/knowledge/mcp/servers.yaml`, `scripts/verify-release-docs.py` (lines 1 to 420)
- The review diff of T993 against `develop`, supplied by the orchestrator

**Reviewer:** security-engineer. **Date:** 2026-12-20. **Mode:** read only. I ran no command and changed no file.

The branch also contains T994 (`1355b880`) and the approved root refresh (`a403299d`). Neither is part of this review.

## Gate Verdict: T993, the living debt file

**Gate:** security
**Executor:** security-engineer
**Date:** 2026-12-20
**Target:** T993, merge request D (`docs/tracked-debt.md` and `CONTRIBUTING.md` lines 109 and 110)

### Verdict: CONDITIONAL_PASS

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| 1 | SECURITY:MEDIUM | A04 | SEC-T993-01: under ADR-018 only the accepted risks are security-relevant. An open security item could be closed, or a release condition deleted, in a merge request that counts as "Small". | Insert the rules text after line 3 |
| 2 | SECURITY:LOW | A04, A09 | SEC-T993-02: the accepted-risk rows 83 to 86 and 93 say less than their sources | Replace the rows |
| 3 | SECURITY:LOW | A04 | SEC-T993-03: item 43 (line 159) and row 54 lost a condition of the question and name the wrong review | Replace item 43 and row 54 |
| 4 | SECURITY:LOW | A09 | SEC-T993-04: release-condition status and an "unverified" mark lost (lines 78, 128, 167, 173) | Replace the four lines |
| 5 | SECURITY:LOW | A01, A09 | SEC-T993-05: some open items understate their risk or contradict each other (lines 7, 17, 48, 61, 72, 73, 164) | Replace the cells |
| 6 | SECURITY:LOW | A09 | SEC-T993-06: no step makes the author check whether a change fires a trigger (`CONTRIBUTING.md:110`) | Replace line 110 |
| 7 | SECURITY:LOW | A09 | SEC-T993-07: user actions that were never closed on the record are missing, among them three plaintext secrets at rest that fall under Immutable Security Constraint 6 | Add the rows to User actions |

### Conditions

- [ ] SEC-T993-01. Owner: orchestrator. Fix: the rules text of SEC-T993-01, word for word. Due: before the merge of D.
- [ ] SEC-T993-02 to SEC-T993-07. Owner: orchestrator, who routes the work to the author of the file. Fix: the replacement texts, in D before the merge (recommended). Any text not taken over becomes an open row in `docs/tracked-debt.md` in the same merge request. Due at the latest: the next change of the file, or the start of next-release preparation, whichever comes first.

### Summary

- **Risk level:** MEDIUM.
- **Findings:** 0 CRITICAL, 0 HIGH, 1 MEDIUM, 6 LOW.
- **Status:** CONDITIONAL_PASS.

The file can replace the registers. Everything the script checks is complete, and no Immutable Security Constraint is breached. No required control is removed or weakened in the code under review. Three things are missing:
- a rule that keeps changes to the open security items and to the release checklist under security review (SEC-T993-01);
- some limits and conditions of the sources, in the accepted risks and in the checklist (SEC-T993-02 to -04);
- some user actions (SEC-T993-07).

If the texts are taken over word for word, no further review is needed. The orchestrator records the comparison.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 1 | 0 | 1 (SEC-T993-01, remediation plan above, due before the merge of D) |
| LOW | 6 | 0 | 6 (SEC-T993-02 to -07, texts ready; tracked as technical debt if not taken over) |

### Justification

- No CRITICAL or HIGH finding.
- No breach of an Immutable Security Constraint. SEC-T993-07 concerns the record of Constraint 6 duties that lie with the user outside the repository. It does not concern secrets in the change.
- No required control is omitted, removed, disabled or weakened in the code under review. The release gate, the Security gate, ADR-011 to ADR-017 and `scripts/verify-release-docs.py` are unchanged.
- One MEDIUM (SEC-T993-01) has an owner, a fix and a deadline before the merge. That allows CONDITIONAL_PASS at best. The LOW findings have texts, an owner and a deadline.

### Conditions (if CONDITIONAL_PASS)

- SEC-T993-01: owner=@orchestrator, remediation=insert the rules text after line 3 of `docs/tracked-debt.md`, deadline=before the merge of D
- SEC-T993-02 to SEC-T993-07: owner=@orchestrator, remediation=the replacement texts below (in D, or as open rows in the file), deadline=the next change of the file or the start of next-release preparation, whichever is first

### Blockers (if FAIL)

None.

## Findings

### [SEC-T993-01] Under ADR-018 only the accepted risks are security-relevant, so the open security items and the release checklist can change in a "Small" merge request

- **Severity**: SECURITY:MEDIUM
- **Category**: OWASP A04 (insecure design of the process)
- **Location**: `docs/tracked-debt.md:3`; `docs/decisions/ADR-018-review-depth-by-risk.md:45` ("the accepted risks in `docs/tracked-debt.md`") and line 34 (the Small class); `CONTRIBUTING.md:110`
- **Description**: The ADR's path list names only the accepted risks. Nothing else in the file is on the list:
  - the open items (lines 12 to 76), among them `SEC-` and `SEV-` items, K-20 and the release conditions of batch Q;
  - the next release checklist (lines 132 to 173), which the Release gate reads;
  - the dates (lines 178 to 183) and the user actions (lines 188 to 199).

  "If the class is unclear, the higher one applies" (ADR-018:49) helps little here. A list that names exactly one part of the file reads as if the rest were clear. So a merge request that only edits documentation could close a security item as "obsolete", delete or shorten a release condition, or move a due date later. That merge request would be "Small": one recorded check, no Security Engineer.

  Up to v47, each register version was a task of its own. It extracted every id from the range and compared it with the earlier registers (v47:268). That control ends with T993. The change belongs to the same class as SEC-T995-03 and SEC-T995-04, which were MEDIUM.
- **Impact**: A later release gate could read a weaker checklist, or miss an open security item, without any security review of the edit. The edit would be in git, but nobody is required to read it.
- **Remediation**: ADR-018 stays unchanged. Insert this text after line 3 of `docs/tracked-debt.md`. It only adds to the ADR. It never lowers a class.
- **Code Example**:
  ```text
  **Rules for a change to this file.** They add to ADR-018 (`docs/decisions/ADR-018-review-depth-by-risk.md`) and never lower its class. Where another document says "tracked-debt register", it means this file.

  1. A change is **security-relevant** (a Security Engineer review before the merge) if it
     - changes anything under Accepted risks;
     - closes, removes, narrows or regrades an open item whose id starts with `SEC-` or `SEV-`, or K-20, or moves its due point later;
     - removes, shortens or weakens a row of the next release checklist, a date or a user action, or marks it as met;
     - changes these rules.
     Adding an item, marking one "Due now", or correcting spelling or a link takes the class of the rest of the merge request.
  2. Nothing disappears silently. A closed item moves to "Closed since v47" with the date, the merge request and the evidence. A checklist number that ends keeps its row, with the reason, until the next release is published; numbers are not used again.
  3. Only the user accepts a risk graded `SECURITY:MEDIUM`, and the row holds the words and the date. A reviewer's ruling on a `SECURITY:LOW` residue is marked as such. No agent extends a limit or a date.
  4. A merge request that fires the trigger of an item does the item, or sets its due point to "Due now" with the merge request and the reason.
  5. At each release, the Security gate reads the whole change of this file since the last release tag (`git diff <last tag>..HEAD -- docs/tracked-debt.md`). For the first release after v13.0.0, which did not have this file, it compares with `docs/artifacts/tracked-debt-register-v47.md` and with `docs/artifacts/security-review-t993-tracked-debt-v1.md`.
  ```

### [SEC-T993-02] Accepted-risk rows 83 to 86 and 93 say less than their sources

- **Severity**: SECURITY:LOW
- **Category**: OWASP A04, A09
- **Location**: `docs/tracked-debt.md:83, 84, 85, 86, 93, 105`
- **Description**:
  - **Row 84 (SEC-T665-01).** The row says the finding "closes only by an isolated user, container or VM". It leaves out the at-rest part of the residual and the second half of the closer:
    - the residual includes "swap and hibernation of tmpfs pages" (`docs/releases/v13.0.0.md:157`);
    - the closer is isolation "together with encrypted or disabled swap and hibernation on the host" (v13.0.0.md:163 and :261; T974; `implementation/PREREQUISITES.md:180`).

    As written, the finding could be declared closed by isolation alone.
  - **Rows 83 and 84, column "Accepted until".** The early end is missing: "or sooner if the deadline moves later or passes before the release ships, or the fix changes" (v13.0.0.md:260-261). Also missing are "Fix: none possible in the harness", who could close the finding outside the harness, and the record pointers (v46:234: plan-232 Addenda 8 and 9, commit `517af016`, T974 and T871).
  - **Row 85 (TD-T697-07).** The three immediate-end conditions and the date match v5:230. Missing:
    - the reviewer's rule that the grade becomes HIGH "if the orchestrator role can make the CWSO server run code or read secrets (unverified)";
    - the condition "re-decide ... earlier if the LAN gains untrusted devices" (`security-review-t697-t699-debt-checkpoint-refresh-v1.md:38`).

    The second condition was already missing from v5; I report it here because the file now becomes the only place for it. The grade note "the grade of SEC-T695-01, the register's mapping" is stale: the same review lists the grade as "MEDIUM confirmed". The user's first word, "C", is not recorded.
  - **Row 86 (SEC-T922-03).** Missing:
    - the user's words "record SEC-T922-03 as accepted residue in register v37" (v37:212);
    - the second end, "or the call changes" (v37:218);
    - what follows a lapse: drop the artifact, or upload through the pinned opener (v37:217).
  - **Row 93 (SEC-T660-05).** It drops the scope "in any project the token reaches" (v1).
  - **Row 105 (K-19).** It drops the source's "unverified" mark for releases v1 to v4.
  - **Row 94 (SEC-T650-03)** is complete: words, date, and the return to MEDIUM or higher (v1, v3). No change is needed.
- **Impact**: A later acceptance question, a closure or a lapse check read from this file would rest on a narrower closer, missing early ends, or a missing regrade rule. Item 43 and the release document still require a new acceptance at the next release, so this is LOW.
- **Remediation**: Replace rows 83 to 86 with the rows below, insert the words in row 93, and append the sentence to row 105.
- **Code Example**:
  ```text
  | SEC-T660-01 | SECURITY:MEDIUM | The GitLab tool narrowing is not a credential boundary: an agent with a shell runs as the user, can read the GitLab token and the user's other GitLab credentials, and can merge, tag, release or push with them. Mitigated by the token file and `GITLAB_PERMISSION_MODE=modify`, not closed. Scope: item 49 for Opencode; on Claude Code, GitHub Copilot and Cline every shell-holding agent and the session reach the token. Fix: none possible in the harness; only the user can close it, by running the agents, or the `gitlab` MCP server, under an isolated OS user, container or VM that holds only the scoped token and no `glab` or git token. Accepted by the user for v13.0.0 only ("Accept for v13.0.0 (Recommended)", 2026-12-10). | v13.0.0 only. The plan's deadline is the review on 2027-01-28 (ADR-015, the token renewal). A new acceptance is needed at the next release that ships it, or sooner if the deadline moves later or passes before that release ships, or the fix changes; no agent grants or carries one over (item 43, with ADR-017's record, item 54) | v47 § 6.1, v46 § 6.1; `docs/releases/v13.0.0.md` K-16 and Conditions (question: plan-232 Addendum 8, commit `517af016`, put on 2026-12-10; answer: Addendum 9; dated statement T974 of 2026-12-10; confirming review T871 of 2026-11-19) |
  | SEC-T665-01 | SECURITY:MEDIUM | Residual of SEC-T660-01 with the token file in place: six of seven GitLab roles hold `execute`, so a same-user process reads the in-memory token file or calls the API with the token (the scope of SEC-T660-01); and swap and hibernation of tmpfs pages can hold the token, a property of the host on every platform. Fix: none possible in the harness; only the user can close it, by an isolated OS user, container or VM that holds only the scoped token and no `glab` or git token, together with encrypted or disabled swap and hibernation on the host for the at-rest part (the confirming review's clause: T974, and through it T964 and T871). Accepted by the user for v13.0.0 only ("Accept for v13.0.0 (Recommended)", 2026-12-10). | v13.0.0 only. The plan's deadline is the review on 2027-01-28 (ADR-015, the token renewal). A new acceptance is needed at the next release that ships it, or sooner if the deadline moves later or passes before that release ships, or the fix changes; no agent grants or carries one over (item 43, with ADR-017's record, item 54) | v47 § 6.1, v46 § 6.1; `docs/releases/v13.0.0.md` K-16 and Conditions (question: plan-232 Addendum 8, commit `517af016`, put on 2026-12-10; answer: Addendum 9; dated statement T974 of 2026-12-10; confirming review T871 of 2026-11-19) |
  | TD-T697-07 | MEDIUM (confirmed by the Security Engineer in `security-review-t697-t699-debt-checkpoint-refresh-v1.md`) | CWSO is reached over plain HTTP on the LAN and its orchestrator-role bearer token travels in cleartext in the user's own deployment (not release-shipped). Accepted by the user: "C", then re-based by "Tie to the bearer (Recommended)", 2026-11-02. The reviewer's conditions stay: re-decide earlier if the LAN gains untrusted devices; the grade becomes HIGH, which this acceptance does not cover, if the orchestrator role can make the CWSO server run code or read secrets (unverified); the SSH tunnel stays the preferred fix. | 2027-01-29, the expiry of the current CWSO bearer token; renewed by the user with each new token; ends at once if CWSO becomes reachable from outside the LAN, if the token's role widens beyond orchestrator, or if a token leak is suspected | v47 § 6.1, v5 § 2.3 and § 4.1; `security-review-t697-t699-debt-checkpoint-refresh-v1.md` (grading of TD-T697-07) |
  | SEC-T922-03 | SECURITY:LOW | The helper's upload of the `release` job's `CHANGELOG.md` artifact sends the job token and trusts the helper's system pool beside the runner's CA file (from memory of the GitLab Runner source; neither the finding nor the residue argument is verified at runner 19.5.3). Linked to SEC-T920-03 (fixed, v39). Accepted by the user, 2026-11-29: "record SEC-T922-03 as accepted residue in register v37". | Until a reading of the runner source shows that the runner's own job-token calls trust only the CA file (not met: the silent check concerns the clone, not those calls), or the call changes. If the condition is met, the acceptance lapses, and dropping the artifact or uploading the changelog through the script's pinned opener is planned | v47 § 6.1, v37 § 6.1 |
  ```
  Row 93: after "`create_issue_link`)" insert "in any project the token reaches". Row 105: append "Releases v1 to v4 were not checked (unverified)."

### [SEC-T993-03] Item 43 lost a condition of the question and names the wrong confirming review

- **Severity**: SECURITY:LOW
- **Category**: OWASP A04
- **Location**: `docs/tracked-debt.md:159` (item 43) and `:54` (TL-T821-01)
- **Description**:
  - **The question's statement.** v47:237 and v46:241 say that if the release is tagged after 2027-01-28, "the question must state that the review date passed and carry a new deadline still ahead". Line 159 keeps only the duty of the release document and the new deadline. The duty that the question itself states that the date passed is gone.
  - **The wrong review.** Line 159 says the swap and hibernation clause is attributed "to T812". Row 54 says "attribute the clause to T812". `docs/releases/v13.0.0.md:261` attributes it to the confirming review of that release (T974, through it T964 and T871). At the next release, it must be that release's confirming review.
- **Impact**: An acceptance question after 2027-01-28 could leave out that the review date passed, and a Conditions line could cite the wrong review. Both feed the ADR-017 comparison. That comparison fails closed only for what it is told to compare.
- **Remediation**: Replace line 159 and row 54.
- **Code Example**:
  ```text
  | 43 | The acceptances end at each release: SEC-T660-01 and SEC-T665-01 are accepted for v13.0.0 only. Each needs a fix or a new acceptance before the next release that ships it, and no agent grants or carries one over. A new acceptance needs, before the user is asked, the Security Engineer's new review or dated statement made for that release (ADR-016 D1, D2, O-B, O-C; T974 served v13.0.0 and does not serve the next release). The question names the release and shows the plan and a deadline still ahead (SEC-T735-08). On 2027-01-28 the owner records in this file whether a harness fix now exists and whether the outside closer is still right (ADR-015 O3, W1). If the release is tagged after 2027-01-28, the question says that the review date passed and carries a new deadline still ahead, and the release document says that it passed, with its date and the release the old acceptance was given for. The Conditions line attributes the swap and hibernation clause to the confirming Security Engineer review of that release, not to the plan as shown (TL-T821-01). | v17, v26, v46, v47 |
  | TL-T821-01 | Q | A Conditions line for SEC-T665-01 attributed the swap and hibernation clause to the plan as shown, though the question named only isolation; at each acceptance line, attribute the clause to the confirming Security Engineer review of that release (item 43; done for v13.0.0 with T974, T964 and T871). | release-manager; the orchestrator routes | Release condition: each release's preparation. Carried out for v13.0.0; recurs |
  ```

### [SEC-T993-04] Release-condition status and an "unverified" mark were lost

- **Severity**: SECURITY:LOW
- **Category**: OWASP A09
- **Location**: `docs/tracked-debt.md:78, 128, 167, 173`
- **Description**:
  - **Line 167 (52.18).** v47:230 calls point 18 "A **release condition**" and says "Read the probe pipeline". The row says neither outright.
  - **Line 78.** It lists as release conditions only batch Q, SEC-T959-01's interim comparison and SEC-T978-01. It leaves out item 43, item 52 point 18, items 55 and 56, and item 54 point 1.
  - **Line 128.** It says item 52's points 1 to 18.1 "were met". It drops v46:247's limit: "it does not list points 4 and 8 to 12 one by one (unverified point by point)". Point 7, the CI/CD variable check, is also still an open optional user action (line 194).
  - **Line 173 (item 56).** It does not say that the item is a release condition. It does not name the steps for a user who keeps an old `filesystem` or `git` entry, which T991 wrote for SEC-T995-02.
- **Impact**: A reader of line 78 or line 128 could treat a release condition as optional, or treat an unverified point as verified.
- **Remediation**: Replace the four lines. The line 78 text also contains the due-now correction of SEC-T993-05.
- **Code Example**:
  ```text
  By due point: release conditions before the next release are a fix or a new acceptance of SEC-T660-01 and SEC-T665-01 (item 43, with ADR-017's record, item 54 point 1), batch Q (5 ids), the interim comparison of SEC-T959-01 (item 54 point 2; the id itself is on trigger), the probe tag of item 52 point 18, the migration items of items 55 and 56, and SEC-T978-01 at the latest with item 55; plan and date: SEC-T973-03 by 2027-03-19; release checks: batches P and AB; before the next probe tag: QA-T818-04; on hold: SEC-T881-02; user: batch U; due now, because their trigger fired: SEC-T978-01, SEC-T978-03, SEC-T856-02 and SEC-T867-03; the rest on trigger. Batch V ended; batch AC is closed as an effort (maintenance only).
  ```
  ```text
  The release after v13.0.0. Item 53 (batch I's migration notes) is closed; items 1, 2, 5, 13, 31 to 34, 36 to 42 and 45 left earlier (done or replaced). Item 52's points 1 to 18.1 were met by the first `v*` tag pipelines (probe 3178398736; tag 3178841258, runner #59129270); the record does not list points 4 and 8 to 12 one by one (unverified point by point), and point 7's CI/CD variable check is still an optional user action (User actions). Only point 18.2, now the row 52.18, is open. Item 54's point 3 was met by the v13.0.0 document and does not recur.
  ```
  Line 167: replace the start of the "What must be true" cell, up to "reach "Fetching changes".", with:
  ```text
  A release condition. The next probe tag is the first run of the silent CA check on the release-gate runner (runner #59129270): read the probe pipeline; all three tag jobs must pass the hook and reach "Fetching changes".
  ```
  ```text
  | 56 | The next release removes the MCP servers `filesystem`, `git` and `sequential-thinking` (plan-237, T991), so it is a MAJOR release, and its release document needs the migration steps of `docs/wiki/mcp-servers.md` and `implementation/PREREQUISITES.md` as T991 changed them, including what changes on Opencode for a user who keeps an old `filesystem` or `git` entry of their own (SEC-T995-02). A release condition (the release document's migration items are reviewed at the gate; TL-T780-09, batch Q). | plan-237 (T991, T993) |
  ```

### [SEC-T993-05] Some open items understate their risk or contradict each other

- **Severity**: SECURITY:LOW
- **Category**: OWASP A01, A09
- **Location**: `docs/tracked-debt.md:7, 17, 48, 61, 72, 73, 164`
- **Description**:
  - **Row 72 (SEC-T856-02) and item 49 (d), line 164.** Row 72 says "(default `ask`)". Item 49 (d) says nothing about the guard. Both drop the point that a broad user rule can make the parent's `external_directory` rule `allow`, and that `grep` can then print the GitLab token (v24 and T862; `docs/wiki/mcp-servers.md`, main checkout line 124: "ripgrep then searches the token below it").
  - **Row 61 (SEC-T978-01).** It does not say what `update_protected_branch` can do, or who reaches it. Per `security-review-t978-batch-ad-v1.md:165-167`:
    - the tool can lower a protected branch's access levels;
    - no agent of this set holds it, but every session without a tool allowlist reaches it;
    - the fix is to keep the token below Maintainer or deny the tool.
  - **Row 48 (SEC-T702-08).** It does not say what the issue is. Per T925 v1 line 164: no timeout, and an unbounded read of the response in the nine GET tools.
  - **Row 17 (SEV-T690-04).** It drops "the Copilot security agents also hold `read` and `search`, so the server's denials are not a boundary there" (T690 review, line 24).
  - **Row 73 against line 78.** Row 73 (SEC-T867-03) says "On trigger: as SEC-T856-02". Line 78 says that all of batch AB is due now. TL-T876-02's trigger (row 74, "at the next generator change") did not fire: T991 changed the docs, not the generator. Line 78 is therefore wrong for TL-T876-02, and row 73 should say "Due now".
  - **Line 7.** It defines the due-point kinds but not "Due now", which rows 61, 62 and 72 use.

  I confirmed that the "Due now" triggers fired. T991 edited § Required of `implementation/PREREQUISITES.md`: line 4 on the branch differs from line 4 of the main checkout. The branch's line 5 still says "Python 3.10+". Its lines 189 and 195 do not name `update_protected_branch`.
- **Impact**: A reader could rate SEC-T856-02, SEC-T978-01 and SEC-T702-08 lower than the reviews do, and could postpone a due-now item.
- **Remediation**: Replace the cells. The line 78 text is in SEC-T993-04.
- **Code Example**:
  Row 72, "What" cell:
  ```text
  Opencode: for the 13 generated agents without `execute`, a `grep` (content) or `glob` (names only) on a parent directory such as `/dev/shm` or `/run/user/<uid>` is guarded only by that parent's `external_directory` rule: `ask` by default, but `allow` under a broad user rule, and then `grep` can print the GitLab token. The default token directory itself is covered. T862 ruled that not denying the parent is the right choice, so what is due is a check of the docs and the counts, not a new deny.
  ```
  Item 49, line 164: after "`/run/user/<uid>`" insert:
  ```text
   (guarded only by that parent's `external_directory` rule: `ask` by default, `allow` under a broad user rule; SEC-T856-02)
  ```
  Row 61, "What" cell:
  ```text
  `GITLAB_PERMISSION_MODE=modify` does not block `update_protected_branch` (new in 3.x), which can lower a protected branch's access levels. No agent of this set holds it, but every session without a tool allowlist reaches it once its toolset is active (the user's session, Opencode's built-in agents and the user's own agents). The docs name only what `modify` blocks, such as `unprotect_branch`. Fix: one sentence wherever the docs describe `modify` (`implementation/PREREQUISITES.md`, `docs/wiki/mcp-servers.md`, `implementation/AGENTS.md`): it does not block `update_protected_branch`, `rebase_merge_request` or `update_file_patch`; keep the token below Maintainer, or deny them with `GITLAB_DENIED_TOOLS_REGEX` (syntax unverified).
  ```
  Row 48, "What" cell:
  ```text
  The Brave MCP server's nine GET search tools have no request timeout and read the JSON response without a size bound, so a misbehaving fixed endpoint can hang the server or exhaust its memory; reported upstream (issue #377 of the Brave project, filed by the user 2026-11-19; PR #382 unmerged).
  ```
  Row 17: append to the "What" cell:
  ```text
   On Copilot the security agents also hold `read` and `search`, so the server's denials are not a boundary there.
  ```
  Row 73, "Due" cell:
  ```text
  Due now: as SEC-T856-02 (its trigger fired with T991, !771, 2026-12-20); release check at next-release preparation (item 49)
  ```
  Line 7: after "external, user, on hold." insert:
  ```text
   Due now means that the trigger fired and the item was not done: it is done in the next merge request that touches the named file, and release preparation looks at it at the latest; a later due point in its row stays the last limit.
  ```

### [SEC-T993-06] No step makes the author check whether a change fires a trigger

- **Severity**: SECURITY:LOW
- **Category**: OWASP A09
- **Location**: `CONTRIBUTING.md:110`
- **Description**: The registers found fired triggers by searching each range. Line 110 asks only whether a change "opens or closes an item". Most open items are "On trigger". T991 fired three of them (SEC-T978-01, SEC-T978-03, SEC-T856-02) without doing them, and the orchestrator found this afterwards.
- **Impact**: Triggered items stay undone without anybody noticing until the next release.
- **Remediation**: Replace line 110.
- **Code Example**:
  ```text
  - [ ] docs/tracked-debt.md updated if this change opens or closes an item, or fires the trigger of one ("On trigger" rows: search the file for the paths you changed)
  ```

### [SEC-T993-07] User actions that were never closed on the record are missing

- **Severity**: SECURITY:LOW
- **Category**: OWASP A09
- **Location**: `docs/tracked-debt.md:185-199` (User actions), against `tracked-debt-register-v12.md:396-415` and `tracked-debt-register-v17.md:278`
- **Description**: v12 § 7 is the last register that lists every user action. Later registers carry § 7 by "stands" (v13 to v16 unchanged; v17, v18, v26 and v34 close or drop named items). These items were not in any closing list I read, and the word search finds no closing record:
  - **A-10:** empty `glab`'s stored login on other installs.
  - **A-12:** optional.
  - **A-13:** renew the CWSO bearer token **and the TD-T697-07 acceptance**. Line 179 keeps only the date, with no user action.
  - **A-14 and A-16:** checks before and after the next CWSO redeploy.
  - **UA-T699-1 to -3:** three plaintext secrets at rest on the user's side. They "fall under Immutable Security Constraint 6: user actions, never accepted risks" (v4 to v12). No register after v12 names them.
  - **The optional read-deny rules** (v17:278; also `docs/releases/v13.0.0.md:158`).

  Line 7 says that the ids listed are "all that is carried", so these duties end silently. Whether they were done in reality is unverified.
- **Impact**: Constraint 6 duties and the CWSO redeploy checks drop out of the only living list.
- **Remediation**: Add these rows to User actions after line 199. Before adding them, the orchestrator may ask the user whether any of them is done. Done items go to "Closed since v47" with the user's report. The UA-T699 row names no location on purpose, because the file is public.
- **Code Example**:
  ```text
  | A-13 (part): renew the CWSO bearer token and decide again on TD-T697-07 with the new token, or move CWSO to the SSH tunnel or TLS; without a decision the acceptance ends on that date. | Before 2027-01-29 |
  | A-16: before the next CWSO redeploy, check the published address setting (`CWSO_HTTP_PUBLISH_ADDR` or the local override), that the JWT secret is at least 32 bytes, and that the `CWSO_ALLOWED_ORIGINS` entries pass the T727 checks; the loopback guarantee needs Docker Engine 28 or later (SEC-T727-04). A-14: after that redeploy, recheck that the CWSO server runs the merged images. Open since v5; no register records them as done (unverified). | Before and after the next CWSO redeploy |
  | A-10: on every other install, empty `glab`'s stored login and revoke its OAuth authorization if `GITLAB_TOKEN` is used (done on the user's devcontainer, v3). A-12, optional: replace the CWSO server's local compose override with `CWSO_ALLOWED_ORIGINS`. | No date; A-12 optional |
  | UA-T699-1 to -3: the user-side plaintext secrets at rest named in `docs/artifacts/security-review-t697-t699-debt-checkpoint-refresh-v1.md` (SEC-T699-02). They fall under Immutable Security Constraint 6: user actions, never accepted risks. Open; not re-checked since v4 (unverified). | No date; never accepted |
  | Optional, not a fix (T812 point 2, T964 point 3, release document K-16): read-deny rules for the token file and the `glab` and git credentials in your own `.claude/settings.json`, and answering "no" to Opencode `external_directory` prompts for parent directories such as `/dev/shm`. | Optional |
  ```

### Observations (no grade)

- **O-1, item 19 (line 146).** The row says "A digest bump across all jobs passes". Checklist § 3 (T931, SEC-T918-03) adds that a `python:3.12-alpine` bump also needs `PYTHON_IMAGE` in `tests/functional/test_ci_hash_pins.py`. If that edit is missed, the test fails, so nothing is weakened. Suggested wording: "A digest bump across all jobs passes (a `python:3.12-alpine` digest bump also needs the same string in `PYTHON_IMAGE`, checklist § 3, T931), ...".
- **O-2, item 7 (line 135).** Two small differences from the gate. The gate's help also refuses a `|` and a `<` inside a code span of a table paragraph, so "outside code and comments" is not the whole rule. The control-character rule is in the code (`scripts/verify-release-docs.py:223`), not in the help text. The row names `--help` as the authority and the gate fails closed, so nothing is weakened.
- **O-3, item 51 (line 166).** T991 removed the TL-T869-01 Node exception from `implementation/PREREQUISITES.md:4` (main checkout against the branch). The migration text of item 56 could tell users who keep `filesystem` as their own entry that `@modelcontextprotocol/server-filesystem@2.4.0` declares Node `>=24`.
- **O-4, "Closed since v47" (lines 203 to 211).** The table has no evidence column. Line 213 gives the evidence for the six ids in prose. Rule 2 of SEC-T993-01 asks for the evidence for each future closure.

## Answers to the six questions

**1. Accepted risks.**
- **SEC-T660-01 (row 83).**
  - Words and date: kept ("Accept for v13.0.0 (Recommended)", 2026-12-10).
  - Release limit: kept (v13.0.0 only).
  - Review date: kept (2027-01-28).
  - Missing: the early end "or sooner if the deadline moves later or passes before the release ships, or the fix changes" (v13.0.0.md:260); "Fix: none possible in the harness", with the outside closer; the record pointers.

  Worded wider: the early end is lost. SEC-T993-02.
- **SEC-T665-01 (row 84).**
  - Kept: the words and the limits, as row 83.
  - Missing: the swap and hibernation part of the residual, and the second half of the closer, "together with encrypted or disabled swap and hibernation" (v13.0.0.md:157, :261).

  Worded weaker: the finding could be closed by isolation alone. SEC-T993-02.
- **TD-T697-07 (row 85).**
  - Kept: the date and the three immediate-end conditions match v5:230.
  - Kept without its date: "Tie to the bearer (Recommended)".
  - Missing: "C"; the reviewer's rule that the grade becomes HIGH if the orchestrator role can run code or read secrets; the condition to re-decide earlier if the LAN gains untrusted devices (T699 review, line 38; already missing in v5).
  - Stale: the grade note.

  Worded wider: the regrade limit is lost. SEC-T993-02.
- **SEC-T922-03 (row 86).**
  - Kept: the date and the main reopen condition.
  - Missing: the user's words (v37:212), the end "or the call changes" (v37:218), and what follows a lapse (v37:217).

  Worded wider. SEC-T993-02.
- **SEC-T650-03 (row 94).** Complete: the words "Yes, both are set", the date 2026-10-15, the condition and the return to MEDIUM or higher. No change needed.
- **Others.**
  - Row 93 (SEC-T660-05): drops "any project the token reaches" (narrower than the source).
  - Row 105 (K-19): drops an "unverified" mark.
  - The other rows I compared with v1, v2, v4 and v5 match their sources: rows 87 to 92, 95 to 104 and 106 to 123.

**2. Checklist.**
- **Complete against their sources:**
  - item 9 (v11:309, v16:225); item 11 (v11:311); item 12 (v11:312-314); item 14; item 17 (v29, v31); item 24 (v11:326);
  - item 35 (v13:235-238, v47:236); item 44 (v26:218); item 46 (v26:219, v47:238);
  - items 47, 48 and 50;
  - item 54.1 (v45:198); item 54.2 (v45:199); items 55.1 to 55.3 (v47:231-235).
- **Weakened:**
  - item 43 (line 159): the question's own statement that the review date passed is lost, and the clause is attributed to the wrong review (SEC-T993-03);
  - item 49 (d) (line 164): the parent-directory guard is understated (SEC-T993-05);
  - 52.18 (line 167): the release-condition label is lost (SEC-T993-04);
  - line 128: the "unverified point by point" mark is lost (SEC-T993-04).
- **Item 7 (line 135): correct.**
  - "`--tag` must pass on the release document before the tag is cut" matches v30 and v32.
  - The limits match the script (lines 170 to 176) and its help text (lines 232 to 353).
  - Naming `--help` as the authority weakens nothing, because the gate is code, fails closed, and `scripts/` is security-relevant under ADR-018.
  - Small differences: O-2.
- **Item 51 (line 166): correct.** The branch's `servers.yaml` has 13 servers and no `filesystem`, `git` or `sequential-thinking`. A suggestion: O-3.
- **Item 56 (line 173):** it needs the release-condition label and the SEC-T995-02 steps (SEC-T993-04).

**3. SEC-T702-01 to -06: yes, all six are fixed.**
- **Fixed versions** (T702 review, lines 22 to 27): -01 in sdk 1.30.1; -02 in zod 4.6.6; -03 in sdk 1.32.0; -04 in sdk 1.31.0; -05 and -06 in sdk 1.32.0.
- **What Brave pulls in now:** Brave 2.1.5 pulls in sdk 1.32.2 and zod 4.6.7 (T852 review, line 32). The pin is 2.2.0 (`servers.yaml:141` on the branch), which has the same dependencies.
- **Why the acceptance ended:** it ended at "the first Brave release above 2.1.4" (v17:268; T852 review, line 94; v22:90). v22 closed only SEC-T702-09 and carried the six on by mistake; v26:241 removed the date and kept them.
- **The record:** line 213 states this correctly. The closure date 2026-11-19 and `!698` agree with v22:90. `servers.yaml` has exactly six `npx` pins, which matches "6 pins".
- **SEC-T702-08:** it rightly stays open (row 48).

**4. "Due now" and open items.**
- **SEC-T978-01 (row 61) and SEC-T978-03 (row 62).** Correctly "Due now": T991 edited § Required of `implementation/PREREQUISITES.md` (line 4 differs between the main checkout and the branch). Line 5 still says "Python 3.10+", and lines 189 and 195 do not name `update_protected_branch`. Row 62's "Not a release condition" matches the T978 review, line 195. Row 61's latest point (the next release document, item 55) matches T978 line 167. Row 61 understates the effect (SEC-T993-05).
- **Batch AB.** SEC-T856-02 (row 72) is correctly due now, but it understates the risk. SEC-T867-03 (row 73) is due now as well, but its row says "On trigger". TL-T876-02 (row 74) is not due now, so line 78's "batch AB" is too wide. "Due now" is not defined in line 7. All SEC-T993-05.
- **Other understated items.** SEC-T702-08 (row 48) and SEV-T690-04 (row 17), SEC-T993-05.
- **Rows that match their reviews.** SEC-T665-07 (row 18), SEC-T925-01 (row 49), SEC-T959-01 (row 56) and SEV-T690-02 (row 16).

**5. Sensitive data.** I found nothing that the registers leave out:
- Runner ids, runner names, pipeline numbers, CI/CD variable names (names only), token expiry dates, Proxmox and LXC, `/tmp/evidence-run` and the note on `.vscode/mcp.json` are already in v11, v17, v18, v24, v42, v47 or the checklist.
- The file and the diff contain no IP address, host address, secret value, e-mail address or personal name. The diff's ledger part only changes T993's status.
- The UA-T699 row in SEC-T993-07 names no location on purpose.

**6. Process.** It does not hold for the open items and the checklist.
- ADR-018:45 puts only the accepted risks on the path list. An open `SEC-` item could be closed, or a checklist condition deleted, in a "Small" merge request (ADR-018:34).
- The register task that searched every range for ids and triggers is gone, and `CONTRIBUTING.md:110` does not replace it.
- Fix without touching ADR-018: the rules text at the top of the file (SEC-T993-01) and the new line 110 (SEC-T993-06).

## OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 1 (SEC-T993-05: how the token exposure and `update_protected_branch` are described) |
| A02: Cryptographic Failures | Yes | 0 (TD-T697-07's cleartext bearer: rows only, SEC-T993-02) |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 3 (SEC-T993-01, -02, -03) |
| A05: Security Misconfiguration | Yes | 0 (SEC-T978-01 is an existing item) |
| A06: Vulnerable Components | Yes | 0 (SEC-T702-01 to -06 fixed, question 3) |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes | 0 (item 7 and the gate unchanged) |
| A09: Logging & Monitoring | Yes | 4 (SEC-T993-04, -05, -06, -07; SEC-T993-02 also touches it) |
| A10: SSRF | Yes | 0 |

## What I did not check

- I had no shell. I ran no test, audit or git command. The pin audit of 2026-12-20 (`audit-mcp-pins.py`) is the orchestrator's run; I did not repeat it.
- As instructed, I did not repeat the script checks: the 65 open ids, the accepted ids, the 39 checklist numbers, the links and the ledger tests.
- Of the 65 open items, I compared only rows 16 to 18, 48, 49, 56 and 61 to 63 and the batch AB rows with their sources. The other "What" texts were not compared with their original reviews.
- I traced the user actions through v12 to v18, v24 to v26, v30, v34, v37, v41, v42 and v45 to v47, plus a word search of all registers. I did not read § 7 of v19 to v23, v27 to v29, v31 to v33, v35, v36, v38 to v40, v43 or v44 in full.
- Whether A-10, A-12, A-14, A-16 and UA-T699-1 to -3 were done in reality is unverified. The date of the user's word "C" for TD-T697-07 is not in the lines I read again.
- I read only lines 95 to 139 of v40, and `scripts/verify-release-docs.py` only to line 420.
- I did not read T991's diff in full. I saw its effects by comparing the main checkout with the branch.
- I did not see the user's own messages. For the acceptances, I rely on the records.
- T994 (`1355b880`) and the root refresh (`a403299d`) are outside this review.
- I did not open `tests/golden/held-out/`, any `.env*` file, any credential or token file, the user's settings files or `.vscode/mcp.json`.
- I created no artifact. The orchestrator saves this report as `docs/artifacts/security-review-t993-tracked-debt-v1.md`.

**Acceptance criteria.** Every question has an answer with file and line, and every finding has replacement text. Blockers: none.
