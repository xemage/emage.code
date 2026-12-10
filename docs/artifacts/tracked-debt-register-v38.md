# Artifact: tracked-debt-register-v38.md

> Immutable once produced; revisions bump `<N>`.

Based on: `docs/artifacts/tracked-debt-register-v37.md` (797 ids; v37 and earlier stay the record for the text of every id that did not change, and for every id that was `fixed` or `obsolete` there; its § 5 and § 6 are carried by reference where this register says "as v37"); `docs/plans/plan-211-tracked-debt-register-v38.md` (§ User request, § Facts since v37, § Orchestrator observations, § The orchestrator's expected delta, § Task Decomposition) and `docs/tasks/task-T929.md`; `docs/plans/plan-209-brave-2-2-0-pin-bump.md` (§ User decision, § Addendum, § Outcome; T924 to T926); `docs/plans/plan-210-batch-x-token-tls-follow-ups.md` (§ User decision, § Runtime proof, § Addendum, § Addendum 2, § Outcome; T927, T928); `docs/artifacts/security-review-t925-brave-2-2-0-v1.md`, `-v2.md` (T925); `docs/artifacts/security-review-t928-token-tls-v1.md`, `-v2.md`, `-v3.md` (T928); the T923 to T928 rows of `docs/tasks/completed-tasks.md`; the precedents `tracked-debt-register-v26.md` (a restatement counts once), `-v33.md` (an item gains a point) and `-v37.md` § 1.4 (a wording point with no control effect gets no id). Requirements and architecture artifacts: none apply (a debt register). Decision IDs referenced: ADR-011, ADR-015, ADR-016 (carried in section 6.1; no decision in the range).

## Metadata

- **Producer**: tech-lead (read-only on source; the only file written in the repository is this artifact). **Task**: T929 (plan-211). **Date**: 2026-12-05.
- **Tree read**: branch `agent/tech-lead/T929` (develop `70c0bd35` plus the plan-211 and T929 commit `ffa96a07`). The range for "lines added since v37" is `37537b83..70c0bd35`: 39 files, 2745 lines added and 55 removed (read here: `git diff --shortstat`). Code and CI files in the range: `.gitlab-ci.yml`, `scripts/publish-release.py`, `scripts/sync-wiki.py`, `implementation/knowledge/mcp/servers.yaml` and its generated mirrors, the root MCP configs, `implementation/registry/index.json`, `tests/_baselines/root-install-drift.json`, `tests/_helpers/loopback.py` and nine test files under `tests/functional/`; docs: `CONTRIBUTING.md`, `docs/wiki/mcp-pin-bump-checklist.md`, `docs/wiki/mcp-servers.md`, the five security reviews, plans 209 and 210, the completed-tasks ledger and the briefs of T924 to T928. No change to `docs/releases/` or `tests/golden/` (read here: `git diff --name-only`).
- **Review mode**: read-only. "Unchanged" means no source in the range names the id with a change of status, checked by searching the added lines for every id-like token (section 1.2). "Read here" means a grep, line read or `git` query on this tree. Anything not traced is **(unverified)**.
- **Not opened**: `tests/golden/held-out/`, any `.env*` or credential file, any token file, the user's secret stores, the user's `.claude/settings*.json` and `.vscode/*.json` (the range touches `.vscode/mcp.json`; its added lines were left out of the token search, which gives the same 31 tokens with or without them), the CWSO repository, any GitLab job log. No network call was made. No credential, token value or network address is written here.
- **Policy** (unchanged, the user 2026-10-23): "Track LOW items as debt, stop chasing (Recommended)". Status vocabulary, id prefixes and what counts as a debt id: as in v5 and v26. `TD-T929-01` is minted by this register under the orchestrator's numbering (plan-211 O-1).
- **Batch letters**: **X** drops SEC-T922-01, SEC-T922-02 and TD-T923-02 (fixed) and gains SEC-T928-05 and TD-T929-01, so X has **11** members. **P** gains SEC-T925-01 (2 members). No other batch changes; no new letter, no letter ends.

## 1. Summary

v38 holds **808 ids**: the 797 of v37 and **11 new** (SEC-T925-01 to -03 from T925, SEC-T928-01 to -07 from T928, and TD-T929-01 minted here on the orchestrator's O-1). After v38: **646 fixed**, **47 accepted**, **14 obsolete**, **1 open**, **100 tracked-LOW**.

- **Open above LOW: nothing.** T928 found two MEDIUMs, **SEC-T928-01** (v1) and **SEC-T928-06** (v2), each a breach of Immutable Security Constraint 4 (SEC-T928-06 also of the Logging rule); both were fixed before !738 merged (`46132c93`, `43fbb3ff`; T928 v3 PASS), so neither is open, accepted or debt. T925 found only LOWs. The one open id is K-20 (live checks, the user; no grade). TD-T808-01, TD-T888-01 and TD-T929-01 have no reviewer's grade (the orchestrator's ids, called LOW). SEC-T660-01 and SEC-T665-01 stay **accepted MEDIUM for v12.0.0 only** (accepted, not open). TD-T697-07 (MEDIUM) stays accepted, not release-shipped, ending 2027-01-29.
- **Fixed since v37, from tracked-LOW (3)**: SEC-T922-01, SEC-T922-02 and TD-T923-02, closed by T927 (T928 v3 PASS; section 2.2).
- **New and fixed in the range (8)**: SEC-T925-02 (the user's "Turn it off (Recommended)"), SEC-T925-03 (the checklist rule in `cd32ac80`; my ruling, section 1.4), SEC-T928-01, -02, -03, -04, -06, -07.
- **New, tracked-LOW (3)**: SEC-T925-01 (batch P, with SEC-T702-08), SEC-T928-05 (batch X) and TD-T929-01 (batch X; section 3).
- **Unchanged, narrowed in v37**: SEC-T756-02 stays tracked-LOW in X with its v37 remainder, the non-tag jobs' fetches (`unit-tests`, `main-develop-drift-check`); plan-210 left it out.
- **Observations**: O-1 is covered by no id, so **TD-T929-01 is minted**; O-2 gets **no id**; O-3: SEC-T925-03 is **fixed** (section 1.4).
- **Runtime proof**: the `wiki-sync` line is proven (job 18683926906, 2026-12-05; section 6.2). **Next-release checklist**: 36 numbers carried, none new; item 52 point 17 gains the `OPENSSL_CONF` refusal (section 6.2). **Dates**: as v37, today 2026-12-05 (section 6.3). **User actions**: the `WIKI_TOKEN` replacement done; SEC-T928-05 pending; the Brave question closed (section 7).

Arithmetic, from the v37 totals:

| Status | v37 | leaves | enters | v38 |
|---|---:|---|---|---:|
| fixed | 635 | | + 3 from tracked-LOW (SEC-T922-01, -02, TD-T923-02); + 8 new (SEC-T925-02, -03, SEC-T928-01, -02, -03, -04, -06, -07) | **646** |
| accepted | 47 | | | **47** |
| obsolete | 14 | | | **14** |
| open | 1 | | | **1** |
| tracked-LOW | 100 | - 3 fixed | + 3 new (SEC-T925-01, SEC-T928-05, TD-T929-01) | **100** |
| **all** | **797** | | + 11 new ids | **808** |

Check: 646 + 47 + 14 + 1 + 100 = 808. Open or tracked: 100 + 1 = 101, the size of section 5.

### 1.1 Ids by v37 status and status now

| v37 status | ids | now fixed | now accepted | now obsolete | now open | now tracked-LOW |
|---|---:|---:|---:|---:|---:|---:|
| open | 1 | 0 | 0 | 0 | 1 | 0 |
| tracked-LOW | 100 | 3 | 0 | 0 | 0 | 97 |
| accepted | 47 | 0 | 47 | 0 | 0 | 0 |
| fixed | 635 | 635 | 0 | 0 | 0 | 0 |
| obsolete | 14 | 0 | 0 | 14 | 0 | 0 |
| **all v37 ids** | **797** | **638** | **47** | **14** | **1** | **97** |
| new in v38 | 11 | 8 | 0 | 0 | 0 | 3 |
| **all v38 ids** | **808** | **646** | **47** | **14** | **1** | **100** |

### 1.2 New ids by source and final status

| Source | new | fixed | tracked-LOW |
|---|---:|---:|---:|
| `security-review-t925-brave-2-2-0-v1.md` and `-v2.md`: SEC-T925-01, -02 (v1), -03 (v2) | 3 | 2 | 1 |
| `security-review-t928-token-tls-v1.md` (SEC-T928-01 to -03), `-v2.md` (SEC-T928-04 to -07), `-v3.md` § 2 (status of each) | 7 | 6 | 1 |
| This register, on plan-211 O-1: TD-T929-01 | 1 | 0 | 1 |
| **All new** | **11** | **8** | **3** |

**Ids minted in the range beyond the reviews' lists: none.** A search of the 2745 lines added in `37537b83..70c0bd35` (`git diff -U0`) for every token of the form `<LETTERS>-T<number>-<suffix>`, `<LETTERS>-<digits>` or `ADR-<digits>` finds **31 distinct literal tokens**, set against the text of registers v1 to v37.

- **In no register (14)**: SEC-T925-01 to -03 and SEC-T928-01 to -07 (the ten new review ids, section 3); `SEC-T928-08`, which T928 v3 names only to say "SEC-T928-08 is not used" (not an id); and `B-T928-01` to `-03`, the T928 reviews' blocker labels (B-T928-01 is SEC-T928-01, B-T928-02 the GitLab CI lint on the final commit, B-T928-03 is SEC-T928-06), which are not debt ids.
- **In earlier registers (17)**: SEC-T922-01, SEC-T922-02, TD-T923-02 (fixed, section 2.2); SEC-T756-02 (named by plan-210 as left out; unchanged, section 2.2); SEC-T920-01 (fixed in v37; the model T927 copied); SEC-T702-07 (holds, T925), SEC-T702-08 (open, T925; batch P), SEC-T756-07 (T925: "not affected"), SEC-T756-08 (the redirect refusal T927 kept; fixed in v24); SEC-T646-03, `L-8` (inside "T638-L-8"), SEC-T860-01, SEC-T867-01, SEC-T867-02, SEC-T891-02 (references in rewritten checklist lines, no status change); `O-1`, `O-2` (observation labels of plans and reviews, not debt ids).
- No `ADR-` token is in the added lines.

**Duplicates: none.** SEC-T925-01's error-body half is the SEC-T702-08 class, but T925 keeps its own id for the Answers stream half (a different file, `sse.js`), so it is a sibling, not a restatement; it is tracked beside SEC-T702-08 in batch P as T925 asks. SEC-T928-05 covers both job lines (T928 v3 § 2), so the `release` line's host pin gets no second id. TD-T929-01 is checked against every id that names `wiki-sync`, `WIKI_TOKEN` or `allow_failure` (section 1.4).

### 1.3 SEC-T756-02: unchanged

Plan-210 § User decision: "The rest of SEC-T756-02 (the git fetches of `unit-tests` and `main-develop-drift-check`) is left out; it needs a different kind of CI change." No source in the range changes it. It stays tracked-LOW in X with v37's remainder; the tag-job part still awaits its runtime proof (item 52 point 17). This agrees with the orchestrator's expected delta.

### 1.4 My rulings on O-1, O-2 and O-3

**O-1 (the `wiki-sync` job failed silently for a week; the token's role is written nowhere): no existing id covers it; TD-T929-01 is minted, tracked-LOW, batch X.**

What was checked:
- The `wiki-sync` job has `allow_failure: true` (`.gitlab-ci.yml:275`, read here); its own comment (line 265) says the job "fails visibly (allow_failure keeps the pipeline green)". Visible only in the job list: nothing reports it, which is how the 401s of 2026-11-29 (jobs 18467541361, 18463909385) went unnoticed until 2026-12-05 (plan-211 § Facts).
- Every register id near `allow_failure` is about the tag jobs: SEC-T739-05 (fixed; the pins refuse `allow_failure` on the release gate) and item 15 of the release checklist. None is about `wiki-sync`.
- Every register id naming `wiki-sync` or `WIKI_TOKEN`: SEC-T756-01, SEC-T756-08, SEC-003, SEC-T650-03, SEC-T739-06 (TLS bundle content, redirects, argv and environment exposure), TD-T923-02 (TLS trust, now fixed) and SEC-T928-05 (host pin). None is about a failed run going unreported or about the token's role.
- The role: `docs/wiki/README.md` lines 20 to 23 (read here) ask for a Project Access Token "with scope `api`" and "the minimum role", and `scripts/sync-wiki.py` line 17 names only the scope. No file in the repository says which role that is. v2's user action A-4 asks for "the minimum role" in the same words and names none. The plan's record: a Guest token could not write the wiki; the active token is Planner (access level 15). That Planner is the least role that can create and edit wiki pages is GitLab's permissions table as the orchestrator read it (unverified here; no network call).

So neither gap has an id. Grade: none by a reviewer; LOW by my reading. No token or data was exposed: the failure mode is a stale wiki, and the token that failed was already revoked. Batch X, because the change is in the `wiki-sync` job and its docs, owned by devops-engineer, with the same trigger as SEC-T928-05 (the next edit of that job line). Remediation options are listed in section 3 and **not decided here**.

**O-2 (the stale `_normalised_body` docstring): no id.** T928 v3 § 2.2 calls it "Informational" and "a stale comment with no security effect; correct it at the next edit". **The location differs from plan-211**: the docstring is in `tests/functional/test_sync_wiki_ca.py` lines 558 to 559 (read here; the function starts at line 557), not in `scripts/sync-wiki.py`. It is test code; it says the normaliser replaces "every str constant and f-string", while `_Normalise` now replaces only message text, so a reader could think the equivalence guard is weaker than it is, never stronger. No control is affected and the reviewer gave it no id; v37 § 1.4 set the precedent that a wording point with no control effect gets no id. I add it to batch X's trigger text so the next edit of that test module corrects it.

**O-3 (SEC-T925-03): fixed by the checklist rule in `cd32ac80`.** Reasons:
- T925 v2 offered two closures, "a one-sentence checklist edit, or track as LOW debt", and recommended the sentence: "At every brave bump, compare `dist/tools/index.js` with the previous pin; each new tool is either added to `--disabled-tools` or enabled by a recorded user decision."
- `cd32ac80` (2026-11-29, in the range; read here with `git show`) adds to the "Brave launch flags" note of `docs/wiki/mcp-pin-bump-checklist.md` § 1: "Also compare `dist/tools/index.js` with that of the previous pin: each tool the new version adds is either added to `--disabled-tools` or enabled by a recorded user decision (SEC-T925-03 ...)". That is the reviewer's remediation in substance, at the location the finding names.
- The finding was the missing written rule ("no written rule requires that"); the rule now exists.
- Residue, no id: the rule is a process step, not a test; nothing fails if a bumper skips it. The same holds for every other step of the checklist, which is the accepted way pin bumps are controlled here, and every bump also gets a security review. The allow-list alternative (`--enabled-tools`) stays open as an option that needs a user decision; it is not debt.
- No security re-review of `cd32ac80` is recorded beyond the T925 ledger row ("checklist rule added in `cd32ac80`"). I read the change here and it matches; I count it fixed on that reading.

## 2. v37 ids re-checked

Every v37 `open`, `tracked-LOW` and `accepted` id (148) is covered: the changed ones have a row here, the rest are unchanged and carried. The v37 `fixed` and `obsolete` ids stay as v37 records them.

### 2.1 v37 `open` (1)

**Unchanged (1)**: K-20 (batch U, A-7). No source in the range records a live client check.

### 2.2 v37 `tracked-LOW` (100)

Basis: the plan-209 and plan-210 Outcomes, the T924 to T928 ledger rows, and the T925 and T928 reviews. Plan-211 § Facts: !737 (develop `18f3e02a`, pinned `ca849f43`; clean suite 2932 OK, skipped=25; pipelines 3129313445 and 3129313407 green), !738 (`70c0bd35`, pinned `7adf3e82`; clean suite 2962 OK, skipped=14; pipelines 3158064292 and 3158064278 green). Taken as given, not re-run here.

**Changed to fixed (3).**

| Id | v37 batch | now | Evidence and remainder |
|---|---|---|---|
| SEC-T922-01 | X | **fixed** (T927 `f024b1bb`; T928 v1 to v3) | `publish-release.py` refuses `OPENSSL_CONF`/`OPENSSL_CONF_INCLUDE` before its opener; `sync-wiki.py` refuses the same. Runtime: the tag pipeline must still show `release` passing that refusal (item 52 point 17) |
| SEC-T922-02 | X | **fixed** (T927 `f024b1bb`; SEC-T928-07 guard `43fbb3ff`; T928 v2, v3) | Every local-server test bypasses proxies (`tests/_helpers/loopback.py`); the structure test covers hosts passed through a variable and servers started outside a class (SEC-T928-07) |
| TD-T923-02 | X | **fixed** (T927 `f024b1bb`, `46132c93`, `43fbb3ff`; T928 v3) | `sync-wiki.py` builds its opener from a validated CA file (`--ca-file`, else `CI_SERVER_TLS_CA_FILE`; `CERT_REQUIRED`, hostname check, `VERIFY_X509_PARTIAL_CHAIN`, redirects refused; module default refuses), runs with `-I`; API target validated and host pinned. **Runtime proof done**: job 18683926906, "Done. 13 ok, 0 failed." (section 6.2). Remainder: the host pin's source, SEC-T928-05 |

**Unchanged (97 tracked-LOW)**: by batch: I 25, K 8, L 5, M 12, N 10, P 1 (SEC-T702-08), Q 5, R 7, V 3, X 9 (SEC-T756-02, SEC-T881-02, SEC-T918-01 to -05, SEC-T920-03, SEC-T920-04), Y 2, F 2, U 5 (U's sixth id is K-20, open), AB 3: 25 + 8 + 5 + 12 + 10 + 1 + 5 + 7 + 3 + 9 + 2 + 2 + 5 + 3 = 97 = the 100 of v37 less 3 fixed. The sizes of unchanged batches are carried from v37 and not recounted id by id. SEC-T918-05's open question (v37 § 4.3) is unchanged.

### 2.3 v37 `accepted` (47)

**Unchanged (47)**, with their v37 qualifiers: SEC-T660-01 and SEC-T665-01 accepted MEDIUM for v12.0.0 only (shipped; review 2027-01-28); TD-T697-07 (MEDIUM; not release-shipped; ends 2027-01-29); the 40 LOW or INFO ids listed in v13 § 2.3; TL-T773-01, TL-T780-01, TL-T780-07; SEC-T922-03 (accepted LOW residue with SEC-T920-03; reopen condition in section 6.1). No source in the range changes any of them.

## 3. New ids

Grades are the reviewers' own (T925 v1 and v2, T928 v1 to v3), except TD-T929-01. Owner: devops-engineer (T928 v3 names it for SEC-T928-05; for the others my suggestion). Line numbers are the reviewers' unless marked read here.

| Id | Grade | Short description | Status | Remediation | Batch |
|---|---|---|---|---|---|
| SEC-T925-01 | SECURITY:LOW (A04) | Brave 2.2.0: the Answers stream (`dist/BraveAPI/sse.js:27-48`) and the API error body (`request.js:14`) are read without a size bound. The stream path is unreachable while `brave_answers` is off; the error-body read is reachable through the 9 GET tools, the SEC-T702-08 class | **tracked-LOW** (new) | T925 v2: track with SEC-T702-08 and raise upstream (issue #377); re-check before `brave_answers` is ever enabled | P |
| SEC-T925-02 | SECURITY:LOW (A04/A05) | Brave 2.2.0's new `brave_answers` tool is on by default | **fixed** (new; T924 `d5d48810`, the user's "Turn it off (Recommended)"; T925 v2 PASS; root after T926) | Done: `--disabled-tools brave_answers` on the launch line, pinned exactly by the launch test | - |
| SEC-T925-03 | SECURITY:LOW (A04) | New Brave tools are off only by a deny list, and the checklist asked for no decision on each new tool | **fixed** (new; `cd32ac80`; my ruling, section 1.4) | Done: the checklist rule (compare `dist/tools/index.js` at every bump; each new tool disabled or enabled by a recorded user decision). Option not taken: an allow list (needs a user decision) | - |
| SEC-T928-01 | SECURITY:MEDIUM (Immutable Constraint 4) | `sync-wiki.py` sent `WIKI_TOKEN` to an unvalidated `CI_API_V4_URL`/`CI_PROJECT_ID` (plain http accepted, no host pin, id unescaped) | **fixed** (new; `46132c93`, before !738 merged; T928 v2, v3) | Done: target validated as in `publish-release.py`, host pinned to `--expected-host`, plain http refused in the opener | - |
| SEC-T928-02 | SECURITY:LOW | The equivalence guard did not compare the CA-file resolvers structurally | **fixed** (new; `46132c93`; T928 v2) | Done | - |
| SEC-T928-03 | SECURITY:LOW | Two guard tests were weaker than they read | **fixed** (new; `46132c93`; T928 v2) | Done | - |
| SEC-T928-04 | SECURITY:LOW | The AST equivalence check could not see string literals inside conditions, and `API_PATH_RE` was not compared | **fixed** (new; `43fbb3ff`; T928 v3 § 2.2) | Done: `_Normalise` replaces only message text; shared constants asserted equal | - |
| SEC-T928-05 | SECURITY:LOW (A05/A10) | The host pin comes from `CI_SERVER_HOST`, which a Maintainer who overrides `CI_API_V4_URL` can also override (both job lines, `wiki-sync` and `release`) | **tracked-LOW** (new) | T928 v2: a literal host on both job lines (for example `--expected-host gitlab.com`), asserted by the pin tests. A user decision, not yet asked (section 7) | X |
| SEC-T928-06 | SECURITY:MEDIUM (Immutable Constraint 4; Logging rule) | A `WIKI_TOKEN` holding CR or LF was not refused and was printed in a `ValueError` traceback (predates T927; reproduced by the orchestrator with a fake value) | **fixed** (new; `43fbb3ff`, before !738 merged; T928 v3 PASS) | Done: a control character in `WIKI_TOKEN` is refused first, naming the variable only | - |
| SEC-T928-07 | SECURITY:LOW | The proxy-structure test missed a host passed through a variable and servers started outside a class | **fixed** (new; `43fbb3ff`; T928 v3 § 2.3) | Done | - |
| TD-T929-01 | none: the orchestrator's id, never graded by a reviewer; LOW by my reading | `wiki-sync` failures go unreported: `allow_failure: true` (`.gitlab-ci.yml:275`, read here) keeps the pipeline green and nothing else reports a failed run (401s from 2026-11-29 to 2026-12-05). And the token's least role is written nowhere: `docs/wiki/README.md` and `scripts/sync-wiki.py` name the scope `api` and "the minimum role" only, while a Guest token cannot write the wiki | **tracked-LOW** (new) | Options, **not decided**: (a) name the role in `docs/wiki/README.md` and the `sync-wiki.py` header (Planner per GitLab's permissions table, to be checked against the docs when written); (b) make a failure reach someone: drop `allow_failure` so `develop` turns red, or keep it and add a report (a pipeline notification, a scheduled check of the last `wiki-sync` result, or a release-checklist line); (c) have `sync-wiki.py` name the likely cause on 401 and 403 (revoked or expired token, role too low). Each option's cost and noise is for the owner and the user to weigh | X |

**Why these batches.** SEC-T925-01 joins P because T925 ties it to SEC-T702-08 and the same upstream report. SEC-T928-05 and TD-T929-01 join X: both concern the token-bearing `wiki-sync` job that TD-T923-02 brought into X, and both can be done at the next edit of that job line. Triggers (my suggestion): SEC-T928-05 when the user decides it (section 7); TD-T929-01 at the next edit of the `wiki-sync` job, `docs/wiki/README.md` or `scripts/sync-wiki.py`, and at the latest at the `WIKI_TOKEN` renewal before 2027-11-30; the O-2 docstring at the next edit of `tests/functional/test_sync_wiki_ca.py`.

## 4. Decisions since v37

### 4.1 The user's (words verbatim as recorded)

| Date | Words | What the source records | Source |
|---|---|---|---|
| 2026-11-29 | "Bump" | The Brave pin bump to 2.2.0, after the user asked "Check if there is a new Brave" and the orchestrator recommended staying on 2.1.5 | plan-209 § User decision; ledger row T924 |
| 2026-11-29 | "Turn it off (Recommended)" | `--disabled-tools brave_answers` (the fix of SEC-T925-02) | plan-209 § Addendum; ledger rows T924, T925 |
| 2026-11-29 | "Refresh now (Recommended)" | The root refresh T926, approved at that moment | plan-209 § Outcome; ledger row T926 |
| 2026-12-05 | "continue with the next best step" | The orchestrator chose batch X items TD-T923-02, SEC-T922-01, SEC-T922-02 (plan-210) | plan-210 § User decision; ledger row T927 |
| 2026-12-05 | "v38 go" | This register | plan-211 § User request |

Plan-211 lists only plan-209's and plan-211's words for this section; I add plan-210's, since the range holds that plan too. The `WIKI_TOKEN` replacement of 2026-12-05 is the user's action, recorded in plan-211 § Facts without quoted words (section 7). I did not verify the words beyond those records. **No risk was accepted in the range**, by the user or by an agent.

### 4.2 The orchestrator's rulings, and mine

| Item | Decision | By | Source |
|---|---|---|---|
| SEC-T922-01, -02, TD-T923-02 fixed | Closed by T927 | T928 v3 | plan-210 § Outcome |
| SEC-T928-01, -06 (MEDIUM) fixed before merge | Not debt | T928 v2, v3 | plan-210 Addenda |
| SEC-T928-05 tracked LOW, batch X | Both job lines | T928 v3; **I confirm** | section 3 |
| SEC-T925-01 tracked with SEC-T702-08 | Batch P | T925 v2; **I confirm** | section 3 |
| SEC-T925-03 | Fixed by `cd32ac80` | **mine** (O-3) | section 1.4 |
| O-1 | TD-T929-01 minted, tracked-LOW, X; options not decided | **mine** | section 1.4 |
| O-2 | No id; trigger text in X | **mine** | section 1.4 |
| The `OPENSSL_CONF` refusal's runtime proof as item 52 point 17 rather than a new point | The same `release` job in the same pipeline (the v33 precedent) | **mine** | section 6.2 |
| Merges, pipelines, ledger, runtime proof of `wiki-sync` | As plan-211 § Facts | the orchestrator's record | section 8 |

### 4.3 Differences on the record

- **Against the orchestrator's expected delta: none in the counts.** With SEC-T925-03 fixed and before O-1, the plan expects 807 ids, fixed 646, accepted 47, obsolete 14, open 1, tracked-LOW 99, section 5 of 100 and batch X of 10. I derive the same from v37 and the sources. With TD-T929-01 minted (O-1) the totals are 808 ids, tracked-LOW 100, section 5 of 101 and batch X of 11, which is the plan's own rule. SEC-T925-01 goes to P, as the plan suggests.
- **O-2's location.** Plan-211 § Facts places the stale docstring in `scripts/sync-wiki.py`; it is in `tests/functional/test_sync_wiki_ca.py` lines 558 to 559 (section 1.4).
- **Section 4.1.** I add plan-210's "continue with the next best step", which the plan's list leaves out.
- **SEC-T928-05's owner and batch** are the reviewer's (T928 v3 § 2: "Owner devops-engineer, register v38 batch X").
- **Ledger.** Plan-211 § Facts: "0 active, 723 completed before T929". Not re-counted row by row; the T929 row is the one active row, and it leaves when the orchestrator closes it.

## 5. Open items by LOW batch

Carried from v37 § 5; **X and P change**; all other rows unchanged.

| Batch | Scope | Ids | Size | Owner | Trigger |
|---|---|---|---:|---|---|
| I | Installer and generator | as v37 § 5 (includes TD-T888-01) | 25 | as v37 | as v37 |
| K | Security runtime | as v37 § 5 | 8 | as v37 | as v37 |
| L | CWSO helper scripts in emage.code | as v37 § 5 | 5 | as v37 | as v37 |
| M | CWSO repository | as v37 § 5 | 12 | as v37 | as v37 |
| N | Release tooling, second round | as v37 § 5 | 10 | as v37 | as v37 |
| **P** | Upstream report to the Brave project | **stay:** SEC-T702-08 (issue #377). **new:** SEC-T925-01 | 2 | as v37 | as v37; SEC-T925-01 also before `brave_answers` is ever enabled |
| Q | Next release document and its gate rulings | TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01 | 5 | as v37 | each release's preparation |
| R | Release-gate text, second round | as v37 § 5 | 7 | as v37 | as v37 |
| V | Release gate, fourth round | SEC-T900-02, SEC-T900-04, SEC-T900-06 | 3 | devops-engineer | as v37 |
| **X** | CI images, the CA control, the CI locks, the pin-age check and the `wiki-sync` job | **stay:** SEC-T756-02, SEC-T881-02, SEC-T918-01, SEC-T918-02, SEC-T918-03, SEC-T918-04, SEC-T918-05, SEC-T920-03, SEC-T920-04. **new:** SEC-T928-05, TD-T929-01. **Left (fixed):** SEC-T922-01, SEC-T922-02, TD-T923-02 | 11 | devops-engineer | SEC-T881-02: as v36; SEC-T918-*, SEC-T920-*, SEC-T756-02: as v37 section 3; the new: section 3 (with the O-2 docstring) |
| Y | Shipped text and records | SEC-T904-01, SEC-T904-03 | 2 | as v37 | as v37 |
| F | PoC scanner | SEC-011, SEC-T674-06 | 2 | as v37 | as v37 |
| U | Live checks and user | as v37 § 5 | 6 | as v37 | as v37 (K-20) |
| AB | Opencode permission, third round | SEC-T856-02, SEC-T867-03, TL-T876-02 | 3 | as v37 | as v37 |

Total 25 + 8 + 5 + 12 + 10 + 2 + 5 + 7 + 3 + 11 + 2 + 2 + 6 + 3 = **101** = 100 tracked-LOW + 1 open (K-20). Against v37's 101: X minus 3 plus 2, P plus 1 = 101 - 3 + 2 + 1 = 101. The fixed and new-fixed ids are in no batch. **No open item carries a grade above LOW** on any scale; K-20, TD-T808-01, TD-T888-01 and TD-T929-01 have no reviewer's grade. The two MEDIUMs of the range (SEC-T928-01, -06) are fixed.

**Rows changed against v37: P (size and members) and X (size, members and scope).**

## 6. Accepted risks, next release and dates

### 6.1 Accepted risks

Carried from v37 § 6.1, unchanged: **SEC-T660-01 and SEC-T665-01 are accepted by the user for v12.0.0 only** ("Accept for v12.0.0 (Recommended)", 2026-11-19), after T871 (ADR-016); review **2027-01-28** (ADR-015); each returns at the next release that ships it, to be fixed or accepted again (item 43). TD-T697-07 stays accepted, not release-shipped, ending **2027-01-29**. **SEC-T922-03** stays accepted LOW residue with SEC-T920-03, with v37's reopen condition (a reading of the runner source showing that the runner's own job-token calls trust only the CA file); no source in the range meets it. No risk was accepted in the range.

### 6.2 Next release checklist (the release after v12.0.0)

v37 § 6.2 stands with its numbers and text (36 numbers; item 8 open; item 17 as amended in v29 and v31; item 52 with 17 points). Changes:

- **Item 52, point 17 (extended).** The first `v*` tag pipeline must also show `release` passing the new `OPENSSL_CONF`/`OPENSSL_CONF_INCLUDE` refusal in `publish-release.py` (SEC-T922-01; not set on the runner) and then publishing through the pinned API opener. The rest of point 17 (the T919 and T921 lines) is as v37. This stays the runtime proof of the SEC-T756-02 tag-job part, of SEC-T920-01 and of SEC-T922-01's `release` side.
- **The `wiki-sync` runtime proof: done** (not a checklist item; plan-210 § Runtime proof, T928 v3 § 5). Job 18680387851 (pipeline 3158136863, the docker runner) ran the committed line: TLS verified the API host against the runner's CA file and the host and token checks passed, but all 13 pages got HTTP 401 "Token was revoked". After the user replaced `WIKI_TOKEN`, the retried job **18683926906** ended "Done. 13 ok, 0 failed." on 2026-12-05 (plan-211 § Facts; job logs not read here). This proves that the `docker` runner provides a CA file that verifies the API host (the open point of plan-210 § Facts) and TD-T923-02 at runtime.
- **Item 8** stays open: no tag pipeline ran in the range. Items 43, 44, 46 to 51 and points 1 to 16 of item 52: as v37.
- The new batch P and X debt is not a release condition.

Count: 36 numbers carried, 0 new; item 52 has 17 points.

### 6.3 Dates

As v37 § 6.3; today is 2026-12-05.

- **Passed**: as v37. The Brave 2.2.0 question is **closed**: `.mcp.json` line 62 pins `@brave/brave-search-mcp-server@2.2.0` (read here; plan-209, T924, T926).
- **Future**: **2027-01-28** GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review; **2027-01-29** end of TD-T697-07; **2027-03-20** `test_ci_hash_pins.py` fails (`ci_images_reviewed_on: 2026-11-19` at `.gitlab-ci.yml` line 25, read here; unchanged by the range), 2027-03-19 the last passing day. **New**: **2027-11-30** the new `WIKI_TOKEN` expires (plan-211 § Facts); renew it before then with the same role (TD-T929-01's latest trigger).

## 7. User actions

v37 § 7 stands, with these changes:

- **`WIKI_TOKEN` replaced: done** (2026-12-05, plan-211 § Facts): a project access token, role Planner (access level 15), scope `api`, expires 2027-11-30; the revoked token, a first token with role Guest (cannot write the wiki) and one Developer token are revoked. Recorded from the plan; not verified here (no GitLab call).
- **SEC-T928-05, pending user decision (not yet asked)**: pin the host as a literal on both job lines (`wiki-sync` and `release`), for example `--expected-host gitlab.com`, asserted by the pin tests; or keep `CI_SERVER_HOST`. Not decided here.
- **The Brave 2.2.0 question: closed** by plan-209 ("Bump"; pin 2.2.0 with `brave_answers` disabled).
- **Optional: the scratch-project test job.** The A-21 test job is still on `em-age/scratch-project` `main`; it is still offered for removal. Not checked here.
- **The CI/CD variable check** (SEC-T751-05; item 52 point 7): as v37. Adding `OPENSSL_CONF` to that check is no longer needed for SEC-T922-01, which the script now refuses; whether to add it anyway is not decided here.
- **K-20 / A-7 stays open**: the one-time live client checks. **Recurring**: the runner patching rule (item 44). **Optional**: remove `/tmp/evidence-run` (not re-checked here). A-21 and the SEC-T881-02 choice: as v37.

**Questions the user may rule on (not decided here):**

1. **SEC-T928-05** (above): literal host on both job lines, or keep `CI_SERVER_HOST`.
2. **TD-T929-01's options** (section 3), when the owner proposes one.
3. **SEC-T702-09's record** (carried from v37 § 7): the register records it fixed at v22; plan-204 and the v11.0.0 release document record it as the open shipped MEDIUM. Not decided here; no count depends on it.

## 8. Method, limits and validation

- **Carried statuses**: v37's rows and lists, plus the sources in Based on. Plan-211 § Facts and the plan-209 and plan-210 Outcomes are the only sources for the merges (!736 to !738), the pinned shas, the suite counts, the pipelines, the `wiki-sync` jobs and the `WIKI_TOKEN` replacement. No network call was made; no job log was read.
- **The search for changes**: every id-like token was extracted from the 2745 lines added in `37537b83..70c0bd35` and set against the text of registers v1 to v37 (word match); the result is section 1.2 (31 distinct tokens, 14 in no register: ten new ids, `SEC-T928-08` "not used", three blocker labels).
- **The O-1 search**: every register line naming `allow_failure`, `wiki-sync` or `WIKI_TOKEN`; the repository's docs and scripts naming `WIKI_TOKEN` with a role or scope (`docs/wiki/README.md`, `scripts/sync-wiki.py`, `CONTRIBUTING.md`, `docs/releases/v9.0.0.md`, checkpoint-002); `.gitlab-ci.yml` lines 257 to 275.
- **The O-3 check**: `git show cd32ac80` against T925 v2's SEC-T925-03 remediation; `cd32ac80` is an ancestor of `70c0bd35` and not of `37537b83`.
- **Counting**: 11 ids new (3 by T925, 7 by T928, 1 here); no duplicate; 8 fixed, 3 tracked-LOW; 3 status changes into `fixed` from tracked-LOW. Section 5 has 101 ids; the sizes of unchanged batches are v37's, not recounted id by id.
- **Still unverified**:
  - Carried from v37 § 8 (less the Brave 2.2.0 release, now recorded by plan-209 and T925, and whether the runner sets `CI_SERVER_TLS_CA_FILE` for `wiki-sync`, now proven by job 18683926906 on the orchestrator's record).
  - That Planner is the least role that can write the wiki (GitLab's permissions table, as the orchestrator read it).
  - Whether `CI_API_V4_URL` and `CI_SERVER_HOST` can be overridden on this project (SEC-T928-05, as T928 says).
  - The runtime behaviour of the tag jobs (item 52, points 1 to 17); no tag pipeline ran in the range.
  - The batch membership behind "as v37 § 5".
- **Not run here**: the suite, the pipelines, the mutations.
- **Validators run before commit**: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*.py'` (exit codes in the T929 report).

## 9. Review mode and references

- Read-only review; no source modified. Reviewed by: Tech Lead.
- Inputs:
  - `tracked-debt-register-v37.md`; registers v1 to v37 (the token search and the O-1 search, by grep); `-v26.md`, `-v33.md` (precedents); `-v2.md` (A-4); `plan-211-tracked-debt-register-v38.md`; `plan-209-brave-2-2-0-pin-bump.md`, `plan-210-batch-x-token-tls-follow-ups.md` (User decisions, Addenda, Outcomes); `security-review-t925-brave-2-2-0-v2.md` (§ SEC-T925-01 to -03 and the status table); `security-review-t928-token-tls-v1.md`, `-v2.md` (finding headings and severities; SEC-T928-05 in full), `-v3.md` (§ 2, § 2.2); the T923 to T928 rows of `completed-tasks.md`;
  - `git diff --shortstat`, `--name-only` and `-U0` of `37537b83..70c0bd35`; `git show cd32ac80`; `.gitlab-ci.yml` lines 25 and 257 to 275; `.mcp.json` line 62; `docs/wiki/README.md` lines 18 to 23; `scripts/sync-wiki.py` lines 14 to 20; `tests/functional/test_sync_wiki_ca.py` lines 557 to 560 (read here).
- Decision IDs: ADR-011, ADR-015, ADR-016.
