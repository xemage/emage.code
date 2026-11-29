# Artifact: tracked-debt-register-v37.md

> Immutable once produced; revisions bump `<N>`.

Based on: `docs/artifacts/tracked-debt-register-v36.md` (784 ids; v36 and earlier stay the record for the text of every id that did not change, and for every id that was `fixed` or `obsolete` there; its § 5 and § 6 are carried by reference where this register says "as v36"); `docs/plans/plan-208-tracked-debt-register-v37.md` (§ User decision, § Facts since v36, § Two orchestrator observations, § The orchestrator's expected delta, § Task Decomposition) and `docs/tasks/task-T923.md`; `docs/plans/plan-205-batch-x-exact-pins.md` (§ Outcome; T917, T918); `docs/plans/plan-206-batch-x-sec-t756-02-ca-pin.md` (§ Outcome; T919, T920); `docs/plans/plan-207-sec-t920-01-api-ca-pin.md` (§ Outcome; T921, T922); `docs/artifacts/security-review-t920-batch-x-ca-pin-v1.md` (T920: § 1, § 2, Findings, Residue, orchestrator addendum); `docs/artifacts/security-review-t922-api-ca-pin-v1.md` (T922: § 4, Findings, Per-id table, orchestrator addendum); the T917 to T922 rows of `docs/tasks/completed-tasks.md` (the T918 review has no artifact; its record is that row and plan-205's Outcome); the precedents `tracked-debt-register-v26.md` (a restatement counts once), `-v33.md` (item 52 gains a point) and v1 K-10 (section 1.4). Requirements and architecture artifacts: none apply (a debt register). Decision IDs referenced: ADR-011, ADR-015, ADR-016 (carried in section 6.1; no decision in the range).

## Metadata

- **Producer**: tech-lead (read-only on source; the only file written in the repository is this artifact). **Task**: T923 (plan-208). **Date**: 2026-11-29.
- **Tree read**: branch `agent/tech-lead/T923` (develop `93b86db3` plus the plan-208 and T923 commit `4c0fe78e`). The range for "lines added since v36" is `a647eb1c..93b86db3`: 24 files, 1969 lines added and 33 removed (read here: `git diff --shortstat`). Code and CI files in the range: `.gitlab-ci.yml`, `scripts/publish-release.py`, `scripts/dry-run-publish-release.py` and seven test files under `tests/functional/`; docs: `CONTRIBUTING.md`, `docs/wiki/mcp-pin-bump-checklist.md`, the two security reviews, plans 205 to 207, the completed-tasks ledger and the briefs of T917 to T922. No change to `.mcp.json`, `docs/releases/`, `tests/golden/` or `.vscode/` (read here: `git diff --name-only`).
- **Review mode**: read-only. "Unchanged" means no source in the range names the id with a change of status, checked by searching the added lines for every id-like token (section 1.2). "Read here" means a grep, line read or `git` query on this tree. Anything not traced is **(unverified)**.
- **Not opened**: `tests/golden/held-out/`, any `.env*` or credential file, any token file, the user's secret stores, the user's `.claude/settings*.json` and `.vscode/*.json`, the CWSO repository, any GitLab job log. No network call was made. No credential, token value or network address is written here.
- **Policy** (unchanged, the user 2026-10-23): "Track LOW items as debt, stop chasing (Recommended)". Status vocabulary, id prefixes and what counts as a debt id: as in v5 and v26. `TD-T923-*` are ids minted by this register under the orchestrator's numbering (plan-208 § Two orchestrator observations).
- **Batch letters**: **X** drops SEC-T915-01 to -04 (fixed) and gains SEC-T918-01 to -05, SEC-T920-03, -04, SEC-T922-01, -02 and TD-T923-02, so X has **12** members (two unchanged, ten new). No other batch changes; no new letter, no letter ends.

## 1. Summary

v37 holds **797 ids**: the 784 of v36 and **13 new** (SEC-T918-01 to -05 from T918, SEC-T920-01 to -04 from T920, SEC-T922-01 to -03 from T922, and TD-T923-02 minted here on the orchestrator's O-2). After v37: **635 fixed**, **47 accepted**, **14 obsolete**, **1 open**, **100 tracked-LOW**.

- **Open above LOW: nothing.** T918, T920 and T922 each found 0 CRITICAL, HIGH or MEDIUM. The one open id is K-20 (live checks, the user; no grade). TD-T808-01, TD-T888-01 and TD-T923-02 have no reviewer's grade (the orchestrator's ids, called LOW). SEC-T660-01 and SEC-T665-01 stay **accepted MEDIUM for v12.0.0 only** (accepted, not open). TD-T697-07 (MEDIUM) stays accepted, not release-shipped, ending 2027-01-29.
- **Fixed since v36, from tracked-LOW (4)**: SEC-T915-01 to -04, closed by T917 (T918 PASS; section 2.2).
- **New and fixed in the range (2)**: SEC-T920-01 (fixed by T921, T922 PASS) and SEC-T920-02 (minted by T920 and fixed in `97c91a7b` before !734 merged).
- **New and accepted (1)**: **SEC-T922-03**, accepted LOW residue with SEC-T920-03, the user's words of 2026-11-29 (sections 4.1 and 6.1).
- **New, tracked-LOW (10)**: SEC-T918-01 to -05, SEC-T920-03, -04, SEC-T922-01, -02, and TD-T923-02 (all batch X; section 3).
- **Narrowed, status unchanged**: SEC-T756-02 stays tracked-LOW in X; its remainder is now only the non-tag jobs' fetches (`unit-tests`, `main-develop-drift-check`), since the tag jobs' own fetches trust only the runner's CA file (T919, T920; section 2.2).
- **Observations**: O-1 is covered by K-10 (accepted, v1), so TD-T923-01 is **not minted**; O-2 is not covered by any id, so **TD-T923-02 is minted** (section 1.4).
- **Next-release checklist**: 36 numbers carried, none new; item 52 gains point 17, the runtime proof of T919 and T921 (section 6.2). **Dates**: as v36, today 2026-11-29 (section 6.3). **User actions**: v36's, with A-21 re-confirmed, the Brave 2.2.0 question, and the scratch-project test job (section 7).

Arithmetic, from the v36 totals:

| Status | v36 | leaves | enters | v37 |
|---|---:|---|---|---:|
| fixed | 629 | | + 4 from tracked-LOW (SEC-T915-01 to -04); + 2 new (SEC-T920-01, -02) | **635** |
| accepted | 46 | | + 1 new (SEC-T922-03) | **47** |
| obsolete | 14 | | | **14** |
| open | 1 | | | **1** |
| tracked-LOW | 94 | - 4 fixed | + 10 new (SEC-T918-01 to -05, SEC-T920-03, -04, SEC-T922-01, -02, TD-T923-02) | **100** |
| **all** | **784** | | + 13 new ids | **797** |

Check: 635 + 47 + 14 + 1 + 100 = 797. Open or tracked: 100 + 1 = 101, the size of section 5.

### 1.1 Ids by v36 status and status now

| v36 status | ids | now fixed | now accepted | now obsolete | now open | now tracked-LOW |
|---|---:|---:|---:|---:|---:|---:|
| open | 1 | 0 | 0 | 0 | 1 | 0 |
| tracked-LOW | 94 | 4 | 0 | 0 | 0 | 90 |
| accepted | 46 | 0 | 46 | 0 | 0 | 0 |
| fixed | 629 | 629 | 0 | 0 | 0 | 0 |
| obsolete | 14 | 0 | 0 | 14 | 0 | 0 |
| **all v36 ids** | **784** | **633** | **46** | **14** | **1** | **90** |
| new in v37 | 13 | 2 | 1 | 0 | 0 | 10 |
| **all v37 ids** | **797** | **635** | **47** | **14** | **1** | **100** |

### 1.2 New ids by source and final status

| Source | new | fixed | accepted | tracked-LOW |
|---|---:|---:|---:|---:|
| T918 (no artifact; the T918 row of `completed-tasks.md` and plan-205 § Outcome): SEC-T918-01 to -05 | 5 | 0 | 0 | 5 |
| `security-review-t920-batch-x-ca-pin-v1.md` § Findings: SEC-T920-01, -02, -03, -04 | 4 | 2 | 0 | 2 |
| `security-review-t922-api-ca-pin-v1.md` § Findings: SEC-T922-01, -02, -03 | 3 | 0 | 1 | 2 |
| This register, on plan-208 O-2: TD-T923-02 | 1 | 0 | 0 | 1 |
| **All new** | **13** | **2** | **1** | **10** |

**Ids minted in the range beyond the reviews' lists: none.** A search of the 1969 lines added in `a647eb1c..93b86db3` (`git diff -U0`) for every token of the form `<LETTERS>-T<number>-<suffix>`, `<LETTERS>-<digits>` or `ADR-<digits>` finds 17 distinct literal tokens, set against the text of registers v1 to v36. Nine appear in no register: SEC-T918-01, SEC-T920-01 to -04, SEC-T922-01 to -03, and `P-256`, which is an elliptic-curve name in a test's `openssl genpkey` call (`tests/functional/test_publish_release_api_ca.py`), not a debt id. SEC-T918-02 to -05 appear only in range form ("SEC-T918-01 to -05", "-02 ... -05") and are counted from that form. The other eight are in earlier registers: A-21 (section 7), SEC-T751-05 (named by T920 as the same class as residue (c); unchanged), SEC-T756-02 (narrowed, section 2.2), SEC-T915-01 to -04 (fixed, section 2.2) and TL-T761-11 (a code comment moved within `scripts/publish-release.py`; fixed in v29, unchanged). No `ADR-` token is in the added lines.

**Duplicates: none.** SEC-T922-03 is the sibling call of SEC-T920-03 (the helper's artifact upload beside the helper's clone), not a restatement: T922 calls it "a different call" and its remediation (drop `artifacts:`) differs. SEC-T920-01 is the release job's API calls, which SEC-T756-02 (git) never covered. TD-T923-02 is the `wiki-sync` analogue of SEC-T920-01 and is not covered by any id (section 1.4).

### 1.3 SEC-T756-02: partly closed, counted once, status unchanged

T920 § 1 says "Still open (SEC-T756-02 remainder, LOW, keeps its id)", and T922's per-id table keeps it "open (unchanged)". So the id is not counted fixed: unlike SEC-T912-03 in v36, no new id carries its remainder, so the id itself carries it. Remainder, from T920 § 1: the non-tag jobs `unit-tests` and `main-develop-drift-check` still fetch with the clone credential and trust the image bundle; T920's cheap fix is the same `-c` pair with a guard. The runner's own clone is not part of this remainder: T920 split it out as SEC-T920-03. This agrees with the orchestrator's expected delta.

### 1.4 My rulings on O-1 and O-2

**O-1 (the committed `CHANGELOG.md`): covered by K-10 (accepted, v1); TD-T923-01 is not minted.** The premise that the committed copy is stale does not hold on this tree. `CHANGELOG.md` is tracked and 18 lines long, its last change is `a47d982d` (2026-11-01), and its body (lines 13 to 18, read here) says: "This committed file carries no released entries: the `release` CI job lists the commits of each tag in the `CHANGELOG.md` of its job artifact". That is the design `CONTRIBUTING.md` line 216 describes ("as a job artifact (not committed)"), and it is the subject of K-10 in v1: "`CHANGELOG.md` in the repository holds only `[Unreleased]`", accepted as "documented behaviour". The two texts agree; the file has not changed since because it is a stub by design. One wording point stays inside K-10 and gets no id: the file's own blockquote (lines 9 to 11) says hand edits "will be overwritten", which is true of the job's regenerated copy, not of the committed stub. Whoever next edits that header can align it; it is not a defect of any control.

**O-2 (`scripts/sync-wiki.py` TLS trust): no existing id covers it; TD-T923-02 is minted, tracked-LOW, batch X.** `scripts/sync-wiki.py:74` builds `OPENER = urllib.request.build_opener(_RefuseRedirects)` (read here), so its HTTPS calls, which send `PRIVATE-TOKEN` (`WIKI_TOKEN`), use Python's default context: the image bundle and `SSL_CERT_FILE`/`SSL_CERT_DIR`. The registers that name `sync-wiki` or `wiki-sync` were checked:
- SEC-T756-01 (v12, fixed): the Python version lacked the eMudhra distrust; fixed by the 3.12.16 bump. It is about the bundle's content, not about pinning to the runner's file.
- SEC-T756-08 (v12; fixed in v24): redirects re-sent `PRIVATE-TOKEN`; fixed by `_RefuseRedirects`.
- SEC-003, SEC-T650-03, SEC-T739-06: the token's argv use, its flags and environment exposure; none is about TLS trust.
- SEC-T756-02 (git fetches only) and SEC-T920-01 (the `release` job's API calls, now fixed) do not reach `sync-wiki.py`.

So the class that SEC-T920-01 named for the `release` job stays open for `wiki-sync`, with no id. Exposure is low: the job runs on `develop` only, the image is digest-pinned, and the token is Protected and Masked (v18, the A-21 entry; the user's report). That matches SEC-T920-01's grade, LOW.

## 2. v36 ids re-checked

Every v36 `open`, `tracked-LOW` and `accepted` id (141) is covered: the changed ones have a row here, the rest are unchanged and carried. The v36 `fixed` and `obsolete` ids stay as v36 records them.

### 2.1 v36 `open` (1)

**Unchanged (1)**: K-20 (batch U, A-7). No source in the range records a live client check.

### 2.2 v36 `tracked-LOW` (94)

Basis: the plan-205, plan-206 and plan-207 Outcomes, the T917 to T922 ledger rows, and the T920 and T922 reviews (reasoned; the reviewers had no shell). Plan-208 § Facts: !733 (develop `3c0808be`), !734 (`cb2689b9`), !735 (`93b86db3`, pinned `0c4f548e`; clean suite 2932 OK, skipped=25; pipelines 3128789776 and 3128789675 green). Taken as given, not re-run here.

**Changed to fixed (4).**

| Id | v36 batch | now | Evidence and remainder |
|---|---|---|---|
| SEC-T915-01 | X | **fixed** (T917, plan-205; T918 closed) | `ca-chain-check-python`'s `before_script` and `script` are pinned exactly, in order (plan-205 § Outcome; ledger T917) |
| SEC-T915-02 | X | **fixed** (T917; T918 closed) | The python job's key set is pinned exactly, plus `stage`, `needs` and `rules`, so no tag pipeline can start the job (plan-205 § Outcome) |
| SEC-T915-03 | X | **fixed** (T917; T918 closed) | Folded into the exact ordered pin of SEC-T915-01, as T915 offered (plan-205 § Outcome; my reading of "ordered `before_script`") |
| SEC-T915-04 | X | **fixed** (T917; T918 closed) | Verbatim drift-gate move and duplicate mutations in a new class; the trailing-space row removed (plan-205 § Outcome) |

No remainder is named for these four. T918's new findings (section 3) are new defects of the pin, not residue of SEC-T915-01 to -04.

**Unchanged status, narrowed (1).**

| Id | batch | status | What changed |
|---|---|---|---|
| SEC-T756-02 | X | **tracked-LOW** (keeps its id; section 1.3) | **Closed, by code, for the tag jobs' own git calls** (T919, T920 § 1): `main-develop-drift-gate` fails closed before any fetch when `CI_SERVER_TLS_CA_FILE` is unset, empty or not a regular non-empty file, and both fetches pass `http.sslCAInfo` and an empty `http.sslCAPath`; `release` passes the validated `--git-ca-file` the same way and no longer passes `GIT_SSL_CAINFO`/`GIT_SSL_CAPATH`; `release-docs-gate` runs no git. **Remainder**: `unit-tests` and `main-develop-drift-check` fetches (T920 § 1). Runtime proof pending: the first `v*` tag pipeline (item 52 point 17) |

**Unchanged (89 tracked-LOW)**: by batch: I 25, K 8, L 5, M 12, N 10, P 1, Q 5, R 7, V 3, X 1 (SEC-T881-02), Y 2 (SEC-T904-01, SEC-T904-03), F 2, U 5 (U's sixth id is K-20, open), AB 3: 25 + 8 + 5 + 12 + 10 + 1 + 5 + 7 + 3 + 1 + 2 + 2 + 5 + 3 = 89. With SEC-T756-02 (narrowed) that is 90 = the 94 of v36 less 4 fixed. The sizes of unchanged batches are carried from v36 and not recounted id by id.

### 2.3 v36 `accepted` (46)

**Unchanged (46)**, with their v36 qualifiers: SEC-T660-01 and SEC-T665-01 accepted MEDIUM for v12.0.0 only (shipped; review 2027-01-28); TD-T697-07 (MEDIUM; not release-shipped; ends 2027-01-29); the 40 LOW or INFO ids listed in v13 § 2.3 (K-10 among them, which O-1 names; section 1.4); TL-T773-01, TL-T780-01, TL-T780-07. No source in the range changes any of them.

## 3. New ids

Grades are the reviewer's own (T918 as recorded in its ledger row and plan-205; T920 and T922 § Findings), except TD-T923-02. Owner: devops-engineer (T922 names it for SEC-T922-01 to -03; for the others it is my suggestion). Line numbers are the reviewers' and were not re-read, except `scripts/sync-wiki.py:74` and `.gitlab-ci.yml:381-384`.

| Id | Grade | Short description | Status | Remediation | Batch |
|---|---|---|---|---|---|
| SEC-T918-01 | SECURITY:LOW | The contents of scripts the pinned jobs call are not pinned ("script contents not pinned"; "script hashes") | **tracked-LOW** (new) | Pin the hash of each called script, as recorded in plan-205 § Outcome; details not saved as an artifact | X |
| SEC-T918-02 | SECURITY:LOW | The fixture checksum file is self-referential ("fixture hashes") | **tracked-LOW** (new) | As recorded; details not saved | X |
| SEC-T918-03 | SECURITY:LOW | The python image is only shape-checked, not pinned to its exact digest | **tracked-LOW** (new) | Assert the exact image digest | X |
| SEC-T918-04 | SECURITY:LOW | The YAML loader of the pin tests accepts duplicate keys | **tracked-LOW** (new) | A duplicate-key-refusing loader | X |
| SEC-T918-05 | SECURITY:LOW | A dead-code check; plan-205 records that `in_after_script` is still used, so it is not dead | **tracked-LOW** (new) | As recorded; **whether -05 asks for any change is not stated in the record** (section 4.3) | X |
| SEC-T920-01 | SECURITY:LOW (A02) | The `release` job's Releases API calls sent `JOB-TOKEN` trusting the image bundle | **fixed** (new; T921, T922 PASS) | Done: the API opener in `main()` loads only the validated CA file, `CERT_REQUIRED`, hostname check, `VERIFY_X509_PARTIAL_CHAIN`, redirects refused; the module default refuses every call. Runtime proof: item 52 point 17 | - |
| SEC-T920-02 | SECURITY:LOW (A05) | "Fails closed without `tls-ca-file`" overstated what the guard proves | **fixed** (new; `97c91a7b`, before !734 merged; orchestrator addendum) | Done: the docs say the jobs fail closed when the runner provides no CA file, the guard does not prove `tls-ca-file`, and the user's `config.toml` check stays required | - |
| SEC-T920-03 | SECURITY:LOW (A02) | The runner's clone in the helper container pins only `http.<host>.sslCAInfo` and sets no `sslCAPath`, so an Alpine-built libcurl may also trust the helper's compiled-in CA path; the clone carries the job token. Helper build not read (unverified) | **tracked-LOW** (new) | T920 options: a `pre_get_sources_script` hook setting an empty `http.sslCAPath` (pipeline, with new `PINNED_JOBS` keys; whether hooks run in the helper on 19.5.3 is unverified), or the same in the runner's `config.toml` (a user step) | X |
| SEC-T920-04 | SECURITY:LOW (A05, defence in depth) | URL-less `-c` keys can be outranked by a URL-specific `http.<url>.ssl*` key in a config file git reads (from memory of `urlmatch.c`). None exists today | **tracked-LOW** (new) | Optional: a pre-fetch `git config --get-urlmatch` assertion per key, pinned as an exact line; never pass the clone URL | X |
| SEC-T922-01 | SECURITY:LOW (A02/A05) | `OPENSSL_CONF` (or the image's `openssl.cnf` `system_default`) could set a verify store beside the pinned file for the API context (from memory of OpenSSL; image file not read) | **tracked-LOW** (new) | Refuse `OPENSSL_CONF`/`OPENSSL_CONF_INCLUDE` in `main()` before `build_api_opener`, with a test; or add `OPENSSL_CONF` to the user check of T920's residue (c) | X |
| SEC-T922-02 | SECURITY:LOW (A05, test isolation) | The local-server HTTPS tests follow a developer's proxy variables, so a fake token can go to a proxy outside CI | **tracked-LOW** (new) | Patch `no_proxy`/`NO_PROXY` to `127.0.0.1` in `setUp` of each local-server class | X |
| SEC-T922-03 | SECURITY:LOW (A02) | The helper's artifact upload of `CHANGELOG.md` (`.gitlab-ci.yml:381-384`, read here) sends the job token trusting the system pool beside the file (from memory of runner `addTLSCA`, unverified at 19.5.3) | **accepted** (new; the user, 2026-11-29; LOW residue with SEC-T920-03; section 6.1) | Kept as is by the user's decision; reopen condition in section 6.1 | - (accepted) |
| TD-T923-02 | none: the orchestrator's id, never graded by a reviewer; LOW by my reading | `scripts/sync-wiki.py:74`: the `wiki-sync` opener uses Python's default context, so its calls with `PRIVATE-TOKEN` (`WIKI_TOKEN`) trust the image bundle, not the runner's CA file. The `wiki-sync` analogue of SEC-T920-01 (section 1.4) | **tracked-LOW** (new) | Build the opener from a validated `CI_SERVER_TLS_CA_FILE`, as T921 did for `publish-release.py` (whether the runner sets the variable for that job is unverified, as for any job per T920 § 1), and keep `_RefuseRedirects` | X |

**Why batch X.** All ten tracked ids concern the CI pin checks or the CA trust of a token-bearing call, the surface of SEC-T756-02 and SEC-T915-01 to -04. Triggers (my suggestion): SEC-T918-01 to -05 at the next edit of `tests/functional/test_ci_hash_pins.py` or the pinned jobs; SEC-T920-03, -04 and SEC-T922-01 with the SEC-T756-02 remainder, the next CA-pin round; SEC-T922-02 at the next edit of the local-server tests; TD-T923-02 at the next edit of `scripts/sync-wiki.py` or the `wiki-sync` job, and at the latest with the SEC-T756-02 remainder.

## 4. Decisions since v36

### 4.1 The user's (words verbatim as recorded)

| Date | Words | What the source records | Source |
|---|---|---|---|
| 2026-11-28 | "X go" | Batch X, exact pins for the python CA job (plan-205; the Brave 2.2.0 bump left out, as not named in the words) | plan-205 § User decision; ledger row T917 |
| 2026-11-28 | "1. I confirm: no FF_GIT_URLS_WITHOUT_TOKENS, no tls-ca-file and no helper_image line" and "2. I confirm: none of these is set: SSL_CERT_FILE, SSL_CERT_DIR, CURL_CA_BUNDLE, GIT_SSL_NO_VERIFY, or any GIT_SSL_*." | A-21 re-confirmed; then, 2026-11-28/29, the user set `tls-ca-file` on the release-gate runner (runner 59129270 per plan-208 § Facts; `gitlab-runner verify` valid, version 19.5.3), and the scratch-project job 18463219541 showed the pinned chain verifying and the negative control refused | plan-206 § User decisions; plan-208 § Facts |
| 2026-11-29 | "X go" | The tag jobs' fetches pass the pinned chain and fail closed without it (plan-206) | plan-206 § User decisions; ledger row T919 |
| 2026-11-29 | "SEC-T920-01 go" | The API CA pin (plan-207) | plan-207 § User decision; ledger row T921 |
| 2026-11-29 | "SEC-T922-03: what is your recommendation?" | The question that led to the orchestrator's recommendation | plan-208 § User decision |
| 2026-11-29 | "record SEC-T922-03 as accepted residue in register v37" | The acceptance of SEC-T922-03 (section 6.1) | plan-208 § User decision; T923 brief |

I did not verify the words beyond those records. The acceptance of SEC-T922-03 is the one risk the user accepted in the range.

### 4.2 The orchestrator's rulings, and mine

| Item | Decision | By | Source |
|---|---|---|---|
| SEC-T915-01 to -04 fixed | Closed by T917 | T918 | plan-205 § Outcome |
| SEC-T756-02 keeps its id, narrowed | The remainder is the non-tag fetches; the helper's clone is SEC-T920-03 | T920; **I confirm** | section 1.3 |
| SEC-T920-02 minted and fixed before merge | Wording only (`97c91a7b`) | the orchestrator's addendum (T920) | T920 addendum |
| SEC-T922-03 accepted with SEC-T920-03 | Keep the `release` artifact | the user, on the orchestrator's recommendation | plan-208 § User decision |
| O-1 | Covered by K-10; TD-T923-01 not minted | **mine** | section 1.4 |
| O-2 | TD-T923-02 minted, tracked-LOW, X | **mine** | section 1.4 |
| The ten tracked ids in batch X | Same surface as SEC-T756-02 | the orchestrator proposed; **I confirm** | section 3 |
| Item 52 point 17 rather than a new number | The same pipeline as points 1 to 16 (the v33 precedent) | **mine** | section 6.2 |
| Merges, pipelines, ledger | As plan-208 § Facts | the orchestrator's record | section 8 |

### 4.3 Differences on the record

- **Against the orchestrator's expected delta: none in the base counts.** Before O-1 and O-2 the plan expects 796 ids, fixed 635, accepted 47, obsolete 14, open 1, tracked-LOW 99 and section 5 of 100, with batch X of 11. I derive the same from v36 and the sources. With my rulings (O-1 not minted, O-2 minted) the totals are 797 ids, tracked-LOW 100, section 5 of 101 and batch X of 12, which is the plan's own rule ("each minted TD-T923 id adds 1").
- **O-1's premise.** The plan calls the committed `CHANGELOG.md` stale. On this tree it is a stub that says it carries no released entries, and K-10 accepted that design in v1 (section 1.4). No id is minted.
- **SEC-T915-03.** The plan's Outcome names no separate fix for it; I count it fixed because T918 closed SEC-T915-01 to -04 together and the exact ordered pin covers its placement point (section 2.2, my reading).
- **SEC-T918-01 to -05.** No review artifact exists, so their text here is the ledger row's and plan-205's short form. For SEC-T918-05 the record says both "dead-code check" and "is still used so it is not dead"; whether T918 asks for any change is not stated. I count it tracked-LOW because both sources call it "New LOW", and I flag it for the orchestrator: if T918 meant it as a non-finding, a later register can mark it obsolete with that source.
- **Ledger.** Plan-208 § Facts: "0 active, 717 completed". Not re-counted row by row; the T923 row is the one active row, and it leaves when the orchestrator closes it.

## 5. Open items by LOW batch

Carried from v36 § 5; **X changes size and members**; all other rows unchanged.

| Batch | Scope | Ids | Size | Owner | Trigger |
|---|---|---|---:|---|---|
| I | Installer and generator | as v36 § 5 (includes TD-T888-01) | 25 | as v36 | as v36 |
| K | Security runtime | as v36 § 5 | 8 | as v36 | as v36 |
| L | CWSO helper scripts in emage.code | as v36 § 5 | 5 | as v36 | as v36 |
| M | CWSO repository | as v36 § 5 | 12 | as v36 | as v36 |
| N | Release tooling, second round | as v36 § 5 | 10 | as v36 | as v36 |
| P | Upstream report to the Brave project | SEC-T702-08 (issue #377) | 1 | as v36 | as v36 |
| Q | Next release document and its gate rulings | TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01 | 5 | as v36 | each release's preparation |
| R | Release-gate text, second round | as v36 § 5 | 7 | as v36 | as v36 |
| V | Release gate, fourth round | SEC-T900-02, SEC-T900-04, SEC-T900-06 | 3 | devops-engineer | as v36 |
| **X** | CI images, the CA control, the CI locks and the pin-age check | **stay:** SEC-T756-02 (narrowed), SEC-T881-02. **new:** SEC-T918-01, SEC-T918-02, SEC-T918-03, SEC-T918-04, SEC-T918-05, SEC-T920-03, SEC-T920-04, SEC-T922-01, SEC-T922-02, TD-T923-02. **Left (fixed):** SEC-T915-01, SEC-T915-02, SEC-T915-03, SEC-T915-04 | 12 | devops-engineer | SEC-T881-02: as v36; the rest: section 3 |
| Y | Shipped text and records | SEC-T904-01, SEC-T904-03 | 2 | as v36 | as v36 |
| F | PoC scanner | SEC-011, SEC-T674-06 | 2 | as v36 | as v36 |
| U | Live checks and user | as v36 § 5 | 6 | as v36 | as v36 (K-20) |
| AB | Opencode permission, third round | SEC-T856-02, SEC-T867-03, TL-T876-02 | 3 | as v36 | as v36 |

Total 25 + 8 + 5 + 12 + 10 + 1 + 5 + 7 + 3 + 12 + 2 + 2 + 6 + 3 = **101** = 100 tracked-LOW + 1 open (K-20). Against v36's 95: X minus 4 (SEC-T915-01 to -04) plus 10 (the new tracked ids) = 95 - 4 + 10 = 101. SEC-T920-01, SEC-T920-02 (fixed) and SEC-T922-03 (accepted) are in no batch. **No open item carries a grade above LOW** on any scale; K-20, TD-T808-01, TD-T888-01 and TD-T923-02 have no reviewer's grade.

**Rows changed against v36: X only (size and members).**

## 6. Accepted risks, next release and dates

### 6.1 Accepted risks

Carried from v36 § 6.1: **SEC-T660-01 and SEC-T665-01 are accepted by the user for v12.0.0 only** ("Accept for v12.0.0 (Recommended)", 2026-11-19), after T871 (ADR-016); review **2027-01-28** (ADR-015); each returns at the next release that ships it, to be fixed or accepted again (item 43). TD-T697-07 stays accepted, not release-shipped, ending **2027-01-29**.

**Added: SEC-T922-03, accepted LOW residue, linked to SEC-T920-03.**

- **Accepted by**: the user, 2026-11-29: "record SEC-T922-03 as accepted residue in register v37" (plan-208 § User decision). No agent accepted a risk in the range.
- **What is accepted**: the `release` job keeps its `artifacts: paths: [CHANGELOG.md]` (`.gitlab-ci.yml:381-384`, read here). The helper's upload of that artifact sends the job token and, per T922, trusts the helper's system pool beside the runner's CA file.
- **Why** (the orchestrator's recommendation, plan-208): the artifact is the only output of the regenerated changelog section, and `CONTRIBUTING.md` tells the releaser to check it; dropping it would not remove the class, because the runner's own job-token calls (job log, status) use the same network code; and the finding is LOW.
- **Link to SEC-T920-03**: the same component (the helper) and the same class (system pool beside the pin), at a different call. SEC-T920-03 stays **tracked-LOW** in batch X, because it has fix options in the pipeline or the runner config. SEC-T922-03 is the residue that stays even if those options are applied.
- **Unverified**: both the finding and the residue argument rest on memory of the GitLab Runner source (`network/client.go` `addTLSCA`, system pool plus file; the runner's own calls sharing that code). **Neither is verified at runner 19.5.3.**
- **Reopen condition** (plan-208): if a reading of the runner source shows that the runner's own job-token calls trust only the CA file, the acceptance lapses, and dropping the artifact or uploading the changelog through the script's pinned opener is to be planned.
- **Scope**: an accepted LOW, not a release-scoped MEDIUM, so ADR-011's one-release rule does not apply; it is carried in every register until the reopen condition is met or the call changes.

### 6.2 Next release checklist (the release after v12.0.0)

v36 § 6.2 stands with its numbers and text (36 numbers; item 8 open; item 17 as amended in v29 and v31; item 52 with 16 points). Change:

- **Item 52, point 17 (added).** The first `v*` tag pipeline must also show the T919 and T921 lines working: `main-develop-drift-gate`'s guard passes on the runner's CA file and both its fetches succeed with `http.sslCAInfo` and the empty `http.sslCAPath`; `release`'s fetches succeed with `--git-ca-file`; and `release` publishes the Release through the API opener that loads only that file, under the partial-chain flag (plan-206 and plan-207 § Outcome; T922 recommendation 5; `CONTRIBUTING.md` rehearsal item T919). This is the runtime proof of the SEC-T756-02 tag-job part and of SEC-T920-01.
- **Item 8** stays open: no tag pipeline ran in the range. Items 43, 44, 46 to 51 and points 1 to 16 of item 52: as v36.
- The new batch X debt and the accepted SEC-T922-03 are not release conditions.

Count: 36 numbers carried, 0 new; item 52 has 17 points.

### 6.3 Dates

Unchanged from v36 § 6.3; today is 2026-11-29.

- **Passed** (as v36): the young-pin exceptions lapsed about **2026-11-24** (Brave 2.1.5) and **2026-11-25** (`server-filesystem` 2.4.0); Brave 2.2.0 reached 7 days about **2026-11-26** **(derived, unverified)**. The **Brave 2.2.0 bump is still undecided**; this register decides nothing on it (section 7). `.mcp.json` line 62 still pins 2.1.5 (read here; `.mcp.json` is not in the range).
- **Future**: **2027-01-28** GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review; **2027-01-29** end of TD-T697-07; **2027-03-20** `test_ci_hash_pins.py` fails (`ci_images_reviewed_on: 2026-11-19` at `.gitlab-ci.yml` line 25, read here; unchanged by the range), 2027-03-19 the last passing day.

## 7. User actions

v36 § 7 stands, with these changes:

- **A-21 re-confirmed** (2026-11-28, plan-208 § Facts): `tls-ca-file` is now set on runner 59129270; the scratch-project job 18463219541 showed the pinned chain verifying and the negative control refused. SEC-T756-02's remainder is in the pipeline (non-tag fetches), not on the user's side.
- **The CI/CD variable check** (SEC-T751-05; item 52 point 7): as v36. T922 suggests (SEC-T922-01, optional) adding `OPENSSL_CONF` beside `CI_SERVER_TLS_CA_FILE` to that check; not decided here.
- **K-20 / A-7 stays open**: the one-time live client checks.
- **Recurring**: the runner patching rule (item 44). **Optional**: remove `/tmp/evidence-run` (not re-checked here).
- **Optional: the scratch-project test job.** The A-21 test job is still on `em-age/scratch-project` `main` (plan-208 § Task Decomposition); it is offered for removal. Not checked here.
- The SEC-T881-02 choice stays decided ("Keep the lock (Recommended)", 2026-11-21).

**Questions the user may rule on (not decided here):**

1. **The Brave bump** (carried from v36 § 7): the pin is 2.1.5; bump to 2.2.0, or keep 2.1.5 and say so. A one-word answer is enough.
2. **SEC-T702-09's record** (carried from v36 § 7 and § 4.3): the register records it fixed at v22; plan-204 and the v11.0.0 release document record it as the open shipped MEDIUM. Not decided here; no count depends on it.

## 8. Method, limits and validation

- **Carried statuses**: v36's rows and lists, plus the sources in Based on. Plan-208 § Facts and the plan-205 to plan-207 Outcomes are the only sources for the merges (!733 to !735), the pinned sha, the suite counts and the pipelines. The ledger figure "0 active, 717 completed" is the plan's. No network call was made.
- **The search for changes**: every id-like token was extracted from the 1969 lines added in `a647eb1c..93b86db3` and set against the text of registers v1 to v36; the result is section 1.2 (17 distinct literal tokens, 9 in no register, one of them the curve name `P-256`).
- **The O-2 search**: every register line naming `sync-wiki`, `wiki-sync` or `WIKI_TOKEN`, and the T756 review's rows for SEC-T756-01, -02 and -08 (section 1.4).
- **Counting**: 13 ids named new (5 by T918, 4 by T920, 3 by T922, 1 here); no duplicate; 2 fixed, 1 accepted, 10 tracked-LOW; 4 status changes into `fixed` from tracked-LOW. Section 5 has 101 ids; the sizes of unchanged batches are v36's, not recounted id by id.
- **Still unverified**:
  - Carried from v36 § 8.
  - T918's findings beyond their short form (no artifact).
  - T920's and T922's source claims from memory: the helper's curl build (SEC-T920-03), git's `urlmatch.c` (SEC-T920-04), OpenSSL's config handling and the image's `openssl.cnf` (SEC-T922-01), the runner's `addTLSCA` at 19.5.3 (SEC-T922-03 and its residue argument).
  - Whether the runner sets `CI_SERVER_TLS_CA_FILE` for `wiki-sync` (TD-T923-02's remediation).
  - The Brave 2.2.0 release and its contents (no network call).
  - The runtime behaviour of the tag jobs (item 52, points 1 to 17); no tag pipeline ran in the range.
  - The batch membership behind "as v36 § 5".
- **Not run here**: the suite, the pipelines, the mutations.
- **Validators run before commit**: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*.py'` (exit codes in the T923 report).

## 9. Review mode and references

- Read-only review; no source modified. Reviewed by: Tech Lead.
- Inputs:
  - `tracked-debt-register-v36.md`; registers v1 to v36 (the token search and the O-1 and O-2 searches, by grep); `-v26.md`, `-v33.md` (precedents); `-v1.md` (K-10); `-v12.md`, `-v24.md` (SEC-T756-01, SEC-T756-08); `plan-208-tracked-debt-register-v37.md`; `plan-205-batch-x-exact-pins.md`, `plan-206-batch-x-sec-t756-02-ca-pin.md`, `plan-207-sec-t920-01-api-ca-pin.md` (Outcomes); `security-review-t920-batch-x-ca-pin-v1.md`, `security-review-t922-api-ca-pin-v1.md`; `security-review-t756-accepted-mediums-v1.md` (SEC-T756-01, -02, -08 rows); the T917 to T922 rows of `completed-tasks.md`;
  - `git diff --shortstat`, `--name-only` and `-U0` of `a647eb1c..93b86db3`; `git log` of `CHANGELOG.md`; `CHANGELOG.md` lines 9 to 18; `CONTRIBUTING.md` line 216; `scripts/sync-wiki.py` lines 63 to 74; `.gitlab-ci.yml` lines 25 and 381 to 384; `.mcp.json` line 62 (read here).
- Decision IDs: ADR-011, ADR-015, ADR-016.
