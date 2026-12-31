Based on: `docs/artifacts/security-review-t1000-merge-request-e-v1.md` (this is the re-check of v1); merge request E at head `52a9bbebbf05a4cb42a19a57f84d73425096b9a8` (branch `agent/devops-engineer/T998`); the orchestrator's re-check package of 2026-12-21: `0-notes.md`, `1-ci-fix-92aa91d1.diff` (commit `92aa91d1`), `2-applied-texts.diff` (commits `fddcb8d9`, `7c59aef6`, `f144aad6`) and `3-closeout.diff` (commit `52a9bbeb`); `tests/functional/test_mcp_agent_denials.py` at head (lines 1473-1566); `docs/artifacts/mcp-agent-denials-evidence-v4.md` (unchanged by E); `docs/tracked-debt.md` on develop `0d9209e6` (the batch Y and AB rows, for comparison).

# Security re-check of merge request E (v2, re-check of v1)

**Ref:** T1000. **Reviewer:** security-engineer, read-only. **Date:** 2026-12-21.

**Version:** 2. v1 stays unchanged. Where v2 corrects a v1 remediation, v2 says so (SEC-T1000-12).

## Summary
- **Risk Level**: LOW
- **Findings of v1**: 0 CRITICAL, 0 HIGH, 2 MEDIUM, 8 LOW. All 10 are resolved.
- **New findings**: 0 CRITICAL, 0 HIGH, 0 MEDIUM, 2 LOW (SEC-T1000-11, SEC-T1000-12).
- **Status**: PASS

The CI fix is sound. It weakens no user-name check compared with develop, and every name other than `root` keeps the full check. All ten v1 texts are in E. Neither layout difference changes a control. Every tracked-debt change matches the v1 rulings, and nothing is closed, narrowed or moved later beyond them.

The two new findings are low:
- SEC-T1000-11: the artifact scan misses a dot folder below a fixed prefix. This is the orchestrator's side note, graded.
- SEC-T1000-12: the secret scan in the T1003 brief prints matching lines. The command came from my v1 text.

## 1. The CI fix `92aa91d1`

**The change.** `own = len(user) > 2 and re.escape(f"/{user}/") not in EVIDENCE_PATH_LEAKS` (`tests/functional/test_mcp_agent_denials.py:1492`). A user gets no own pattern only when `/<user>/` is itself a fixed prefix string. On Python 3.7 and later, `re.escape` changes neither `/` nor letters, so this holds for exactly three names: `root`, `home` and `Users`. Every other name keeps the T999 pattern, now in its SEC-T1000-08 form.

**Is it sound?** Yes.
- The cause is right. As `root`, the T999 pattern `/root` followed by a non-name character matched `/root/` in the v4 Redaction line (`mcp-agent-denials-evidence-v4.md:12`).
- The new test pins both sides (`:1557-1565`):
  - for `root`, the Redaction prose is not a leak;
  - `/root/work/out` is still a leak in both modes;
  - `` see `/srv/someone/` `` is still a leak for an ordinary name.
- The orchestrator reports that both mutations ("old condition" and "no user check") fail the tests.
- The module passes as `root` and as the local user.

**Does it weaken the check for a real user name?** No, compared with develop. On develop the user pattern for `root` was `/root/` (raw) and `/root/` followed by a name character (artifact). That is the same as the fixed prefix `/root/` in both modes, so the fix brings `root` back to exactly the develop behaviour.

What `root` loses against T999's pattern:
- the bare `/root` forms, such as `HOME=/root`, `"/root"` and `/root.` at the end of a sentence;
- in the artifact `.md`, `/root/` followed by a dot folder.

Neither names a person or a machine. Raw files keep the strict `/root/` prefix. The dot-folder gap exists for every user and is graded as SEC-T1000-11. A user named `home` or `Users` is not realistic, and their own prefix covers them.

As documented, CI never checks the local user name: the local run of the user who made the evidence is the check of record.

## 2. The applied texts

| Finding | Applied | Status |
|---|---|---|
| SEC-T1000-01 | Both runbook replacements, word for word (`fddcb8d9`; runbook `:66-68`, `:99-132`) | Resolved |
| SEC-T1000-02 | The per-month paragraph, "On fail" and "retire the smoke key", word for word. The key is deleted only after step 10, so the key check of step 10 still has the key. | Resolved |
| SEC-T1000-03 | Items 1 to 4 applied. Item 5 (telling the user) is recorded in plan-239 Addendum 2 and in the T1003 brief. | Resolved; see the layout note below |
| SEC-T1000-04 | The 9.2 text and script, word for word. The rest of the script is unchanged. The orchestrator's runs on synthetic scorecards show the stop on a gap, the stop rule, and the number and range stops. | Resolved |
| SEC-T1000-05 | `--only-binary=:all:`, `--exclude-newer` (7 days) and the sentence, word for word | Resolved |
| SEC-T1000-06 | The runbook line `:776-779` and the T1003 brief rule | Resolved; the brief's grep command is corrected by SEC-T1000-12 |
| SEC-T1000-07 | `PREREQUISITES.md` `:188`, the `:195` cell, the copy-safe block after the table, wiki `:70` and item 55.2, word for word | Resolved |
| SEC-T1000-08 | `USER_SEGMENT_ENDS` and the tests, word for word (`f144aad6`), working together with `92aa91d1` | Resolved |
| SEC-T1000-09 | Line removed | Resolved |
| SEC-T1000-10 | Wiki sentence, word for word | Resolved |

**The two layout differences.**
- **SEC-T1000-05: acceptable as it is.** My "Before (`:135`, `:138`)" named two lines that are not adjacent, and they were replaced in place.
- **SEC-T1000-03 item 4: acceptable.** The text sits where my instruction put it: after "This is my assumption, not a measurement.", which shares a line with "Then B <= $21.75." It now reads as if B <= $21.75 followed from the orchestrator's ratio, which is wrong when that ratio is larger than 1.5. No check depends on the sentence. I recommend restoring the order (runbook `:548-552`), but it is not a condition:
  ```
  - The prediction says B costs more than A, but not by how much. I assume B is at most 1.5 times A.
    This is my assumption, not a measurement. Then B <= $21.75.
    The orchestrator replaces 1.5 with the ratio of cost per trial of variant C to arm A measured in
    the smoke (a proxy: another model, another variant) when that ratio is larger, and sets
    `CAP_USD_8` so that the worst case stays inside $40.
  ```

## 3. The closeout `52a9bbeb`

| Change in `docs/tracked-debt.md` | v1 ruling | Matches |
|---|---|---|
| SEC-T978-01 moved to "Closed since v47". The evidence says the release repeat stays in item 55.2. | Close the text fix; item 55.2 stays a release condition with the SEC-T1000-07 wording | Yes |
| Item 55.2: SEC-T1000-07 wording; "is in `PREREQUISITES.md` since !773"; "A release condition" kept | Same | Yes |
| SEC-T978-03 closed, with the remainder "that regeneration (on trigger, item 17, SEC-T676-14)" | Close, with the remainder recorded | Yes |
| SEC-T856-02: "On trigger" with the original trigger, the recheck and its counts recorded, item 49 kept. Item 49 notes the recheck. | Stays open, back to "On trigger" | Yes. This is the one move to later, and the ruling ordered it. |
| SEC-T867-03 closed. The evidence names SEC-T1000-08 and the case of a user whose home is a fixed prefix. | Close; remainder SEC-T1000-08, now fixed in E | Yes |
| TL-T876-02 closed | Close (security view) | Yes |
| Item 56 extended to `supabase`, with the migration content | Add `supabase` to item 56 | Yes |
| K-13 (accepted risk, grade info): only the description of the removed `supabase` token changes. Grade, limit and source are unchanged. | O-3 | Yes. Nothing widened or extended. |
| Due-point paragraph: "SEC-T978-01 at the latest with item 55" and the "due now" list removed; "Batch Y ended; batch AB holds SEC-T856-02 only" | Follows from the closures. The release part stays in "the migration items of items 55 and 56". | Yes. Batch Y had 2 ids and AB had 3 on develop. |
| TD-T1000-01 and TD-T1000-02 added (on trigger, not release conditions) | O-2 and O-5 (no grade) | Yes. They add rows and close nothing. |

**Other files of the closeout.**
- The T1003 brief carries the SEC-T1000-06 rule and the SEC-T1000-03 cap answer. Its grep command needs SEC-T1000-12.
- Plan-239 Addendum 2 records O-1, the CI fix and Recommendation 3.
- The ledger moves the done rows to `completed-tasks.md` in the same edit.

Nothing in the closeout is closed, narrowed or moved later beyond the v1 rulings.

## New findings

### [SEC-T1000-11] The artifact scan misses a dot folder below a fixed prefix, such as Opencode's data folder when it runs as root
- **Severity**: SECURITY:LOW
- **Category**: OWASP A09
- **Location**:
  - `tests/functional/test_mcp_agent_denials.py:1477-1479` (`PATH_SEGMENT_FOLLOWS = r"(?=[A-Za-z0-9_])"`);
  - `docs/wiki/mcp-servers.md:124` (the redaction-rule bullet).
- **Description**:
  - In the artifact `.md`, a fixed prefix counts only when a letter, digit or `_` follows it.
  - The wiki's rule says "a path-segment character", and `.` is one. The test is narrower than the documented rule.
  - So `/root/.local/share/opencode/tool-output/...`, the XDG data path that `opencode debug agent` prints when it runs as root, passes the `.md` scan.
  - Before `92aa91d1`, a suite run as `root` caught it through T999's user pattern. Since `92aa91d1` nothing catches it in any run. Raw files are unaffected, because they use the strict prefix.
  - Of the other prefixes, only `/root/` realistically has a dot folder directly below it.
  - The v4 artifact has no such path. Its only prefix line, `:12`, has a backtick after every prefix, so the fix below does not fail on v4.
- **Impact**: A future evidence artifact made as root could store a scratch path that the rule forbids. That path names the account `root`, not a person or a machine.
- **Remediation**: Owner: devops-engineer. Due: on trigger, before the next `mcp-agent-denials-evidence` version is committed or at the next edit of `T861EvidenceRedactionTests` after E, whichever comes first. It may also be applied in E. Not a release condition.
- **Code Example**:
  ```python
  # Before (test_mcp_agent_denials.py:1477-1479)
  # The artifact .md names the forbidden prefixes in its own Redaction line (for example "no `/home/`"), so there a leak is
  # a prefix followed by a path-segment character; the raw files get the strict form.
  PATH_SEGMENT_FOLLOWS = r"(?=[A-Za-z0-9_])"
  # After
  # The artifact .md names the forbidden prefixes in its own Redaction line (for example "no `/home/`"), so there a leak is
  # a prefix followed by a name character, or by a `.` and a name character (a dot folder such as `/root/.local`,
  # SEC-T1000-11); the raw files get the strict form.
  PATH_SEGMENT_FOLLOWS = r"(?=[A-Za-z0-9_]|\.[A-Za-z0-9_])"
  ```
  Add after `test_a_user_whose_home_is_a_fixed_prefix_is_checked_by_that_prefix`:
  ```python
      def test_a_dot_folder_below_a_prefix_is_a_leak_in_the_artifact(self):
          """SEC-T1000-11: a dot folder below a fixed prefix (`/root/.local/...`, Opencode's data folder when it runs as
          root) is a leak in the artifact .md too; a prefix that ends a sentence is not."""
          for user in ("root", "someone"):
              with self.subTest(user=user):
                  patterns = evidence_leak_patterns(user, True)
                  self.assertTrue(evidence_leaks("/root/.local/share/opencode/tool-output", patterns))
                  self.assertEqual(evidence_leaks("Checked: no `/root/`, and no /home/.", patterns), [])
  ```
  Wiki `:124`. Before: "In the `.md`, which names these prefixes in its own Redaction line, a match counts only when a path-segment character follows the prefix. The local user name counts in both, also when a quote, a space or the end of the line follows it (SEC-T867-03)."
  After:
  ```
  In the `.md`, which names these prefixes in its own Redaction line, a match counts only when a letter, a digit or `_`, or a `.` followed by one of them (a dot folder such as `/root/.local`, SEC-T1000-11), follows the prefix. The local user name counts in both, also when a quote, a space, the end of the line or a final `.` or `-` follows it (SEC-T867-03, SEC-T1000-08); a user whose home is itself one of the prefixes (`root`, as in CI) is checked by that prefix.
  ```
  If this is tracked rather than fixed, the row for `docs/tracked-debt.md` is:
  `| SEC-T1000-11 | — | In the artifact `.md` scan of `T861EvidenceRedactionTests`, a fixed prefix counts only when a letter, digit or `_` follows it, so a dot folder below it (`/root/.local/share/opencode/...`, Opencode's data folder when it runs as root) passes, although the wiki's rule counts any path-segment character; since !773 also when the suite runs as root. | devops-engineer | On trigger: before the next `mcp-agent-denials-evidence` version is committed, or at the next edit of `T861EvidenceRedactionTests`, whichever comes first. Not a release condition |`

### [SEC-T1000-12] The secret scan in the T1003 brief prints each matching line into the session
- **Severity**: SECURITY:LOW
- **Category**: OWASP A09
- **Location**: `docs/tasks/task-T1003.md`, the paragraph "The files the user sends are data from untrusted containers (SEC-T1000-06)". The command comes word for word from my v1 SEC-T1000-06 remediation, which this finding corrects.
- **Description**:
  - `grep -rnE '...' <folder>` prints every matching line.
  - If a pilot file held a token, the scan would put its value into the orchestrator's session and transcript.
  - That is against `AGENTS.md` ("Never put a secret value in chat") and against the project's presence-only rule for secret checks (SEC-T695-06: `git grep -l`, counts).
  - Runbook step 10 already uses `grep -rlF` correctly.
- **Impact**: A secret found by the scan would be exposed in local session transcripts.
- **Remediation**: Owner: orchestrator. Due: before the first scorecard of the pilot is committed (T1003). Apply in E before the merge, or after the user has built the bundle in runbook step 3 (see Recommendation 3). Not a release condition.
- **Code Example**:

  Before: "Before the commit, the files to be committed are scanned for secrets (the `poc-security-audit` `scan_secrets` tool on the branch, or `grep -rnE 'sk-ant-|glpat-|ghp_|github_pat_|AKIA' <folder>`)."
  After:
  ```
  Before the commit, the files to be committed are scanned for secrets (the `poc-security-audit` `scan_secrets` tool on the branch, whose results never contain the matched text, or `grep -rlE 'sk-ant-|glpat-|ghp_|github_pat_|AKIA' <folder>`, which prints file names only). Never print a matching line. A file that is named is not opened in the session and not committed; tell the user.
  ```
  If this is tracked rather than fixed, the row for `docs/tracked-debt.md` is:
  `| SEC-T1000-12 | — | The secret scan in `docs/tasks/task-T1003.md` uses `grep -rnE`, which prints each matching line, so a secret found in the pilot files would be printed into the orchestrator's session; fix: `grep -rlE` (file names only). | orchestrator | Before the first scorecard of the pilot is committed (T1003). Not a release condition |`

## Status of the v1 findings
| Id | Grade | Status | Reason |
|---|---|---|---|
| SEC-T1000-01 | MEDIUM | Resolved | Separation, attached-identity rule and reachability check applied word for word |
| SEC-T1000-02 | MEDIUM | Resolved | Per-month rule and key rotation after the smoke applied word for word |
| SEC-T1000-03 | LOW | Resolved | Table, stop rule, Usage watch and ratio applied; telling the user recorded (plan-239 Addendum 2, T1003 brief); an optional reorder is given in § 2 |
| SEC-T1000-04 | LOW | Resolved | Stops on gaps without a Console figure; range checks; behaviour shown on synthetic scorecards |
| SEC-T1000-05 | LOW | Resolved | `--only-binary`, `--exclude-newer` and the stop sentence applied |
| SEC-T1000-06 | LOW | Resolved | Runbook line and T1003 rule applied; the command in the rule is corrected by SEC-T1000-12 |
| SEC-T1000-07 | LOW | Resolved | All texts applied, item 55.2 included |
| SEC-T1000-08 | LOW | Resolved | Pattern and tests applied; works together with the CI fix |
| SEC-T1000-09 | LOW | Resolved | Line removed |
| SEC-T1000-10 | LOW | Resolved | Sentence applied |

## Recommendations
1. Either apply SEC-T1000-11 and SEC-T1000-12 in E before the merge (a few lines each), or enter the two rows given above in `docs/tracked-debt.md` before the merge.
2. Optional: restore the sentence order of SEC-T1000-03 item 4 (§ 2).
3. Runbook step 3 holds only while `develop` equals `MERGE_SHA`. After the merge, merge nothing else into `develop` until the user has built the bundle. Otherwise use the `pilot-c` form of v1 Recommendation 2. Without either, step 3 stops, which fails closed.
4. Run the full suite and the pipelines on the final sha, as planned.

## Compliance Checklist
- [x] OWASP Top 10 reviewed (the changes since v1)
- [x] Authentication secure (pilot key lifecycle as applied)
- [x] Authorization enforced (the SEC-T978-01 advice as applied; no permission map changed since v1)
- [x] Input validation complete (step 9.2 range checks applied)
- [x] Secrets management verified (SEC-T1000-12 corrects the scan command)
- [x] Dependencies audited (no dependency change since v1; harness install hardened)
- [ ] Security headers configured (not applicable)
- [x] Logging appropriate (CI fix reviewed; SEC-T1000-11)

## VERDICT: PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 2 | 2 | 0 |
| LOW | 10 | 8 | 2 |

### Justification
- No critical, high or medium finding remains. SEC-T1000-01 and SEC-T1000-02 are resolved by their texts, applied word for word.
- No Immutable Security Constraint is breached.
- No required control is omitted or weakened. The CI fix leaves the user-name check for `root` exactly as it was on develop, and leaves every other name with the stronger E check.
- The tracked-debt changes match the v1 rulings.
- The two remaining findings (SEC-T1000-11, SEC-T1000-12) are low. They are tracked as debt with the rows given, or fixed in E, as Recommendation 1 asks. Low findings are not conditions.

### Conditions (if CONDITIONAL_PASS)
- None.

### Blockers (if FAIL)
- None.

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 0 |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes | 0 |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes | 0 |
| A09: Logging & Monitoring | Yes | 2 (SEC-T1000-11, SEC-T1000-12) |
| A10: SSRF | Yes | 0 |

## Gate Verdict: Security

**Gate:** security
**Executor:** security-engineer
**Date:** 2026-12-21
**Target:** merge request E at `52a9bbeb` (re-check of v1: CI fix `92aa91d1`, applied texts `fddcb8d9`, `7c59aef6`, `f144aad6`, closeout `52a9bbeb`)

### Verdict: PASS

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| SEC-T1000-11 | low | security | Artifact scan misses a dot folder below a fixed prefix | Widen `PATH_SEGMENT_FOLLOWS` to a dot and then a name character; add a test; wiki sentence |
| SEC-T1000-12 | low | security | T1003 secret scan prints matching lines | `grep -rlE`, file names only |

### Conditions (if CONDITIONAL_PASS)
- None.

### Summary
All ten v1 findings are resolved, the CI fix is sound, and the closeout matches the rulings. Two low findings remain, and they are tracked as debt or fixed in E.
