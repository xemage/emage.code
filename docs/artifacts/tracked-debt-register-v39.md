# Artifact: tracked-debt-register-v39.md

> Immutable once produced; revisions bump `<N>`.

Based on: `docs/artifacts/tracked-debt-register-v38.md` (808 ids; v38 and earlier stay the record for the text of every id that did not change, and for every id that was `fixed` or `obsolete` there; its § 5 and § 6 are carried by reference where this register says "as v38"); `docs/plans/plan-214-tracked-debt-register-v39.md` (§ User request, § Facts since v38, § The orchestrator's expected delta, § Task Decomposition) and `docs/tasks/task-T935.md`; `docs/plans/plan-212-batch-x.md` (§ User decisions, § Facts, § Outcome; T930, T931, T932); `docs/plans/plan-213-batch-x-round-2.md` (§ User decisions, § Outcome; T933, T934); `docs/artifacts/security-review-t932-batch-x-v1.md` (T932); `docs/artifacts/security-review-t934-batch-x-round-2-v1.md` (T934); the T929 to T934 rows of `docs/tasks/completed-tasks.md`; `tracked-debt-register-v37.md` § 3 (the text of SEC-T918-01 to -05, SEC-T920-03, SEC-T920-04); the precedents `tracked-debt-register-v26.md` (a restatement counts once) and `-v33.md` (an item gains a point). Requirements and architecture artifacts: none apply (a debt register). Decision IDs referenced: ADR-011, ADR-015, ADR-016 (carried in section 6.1; no decision in the range).

## Metadata

- **Producer**: tech-lead (read-only on source; the only file written in the repository is this artifact). **Task**: T935 (plan-214). **Date**: 2026-12-06.
- **Tree read**: branch `agent/tech-lead/T935` (develop `7d5e53a3` plus the plan-214 and T935 commit `ca2e4637`). The range for "lines added since v38" is `70c0bd35..7d5e53a3`: 27 files, 2042 lines added and 62 removed (read here: `git diff --shortstat`, `--name-only`). Code and CI files in the range: `.gitlab-ci.yml`, `CONTRIBUTING.md`, `scripts/check-git-ca-pin.sh` (new), `scripts/publish-release.py`, `scripts/sync-wiki.py`, `tests/fixtures/ci-pins/duplicate-key.yml` (new), `tests/functional/test_ci_hash_pins.py`, `test_publish_release.py`, `test_publish_release_api_ca.py`, `test_publish_release_git_ca.py` (new), `test_publish_release_job_token.py`, `test_sync_wiki_ca.py`; docs: `docs/wiki/README.md`, `docs/wiki/mcp-pin-bump-checklist.md`, register v38, the two security reviews, plans 211 to 213, the completed-tasks ledger and the briefs of T929 to T934. No change to `docs/releases/`, `tests/golden/` or any generated mirror (read here: `git diff --name-only`).
- **Review mode**: read-only. "Unchanged" means no source in the range names the id with a change of status, checked by searching the added lines for every id-like token (section 1.2). "Read here" means a grep, line read or `git` query on this tree. Anything not traced is **(unverified)**.
- **Not opened**: `tests/golden/held-out/`, any `.env*` or credential file, any token file, the user's secret stores and settings files, the CWSO repository, any GitLab job log. No network call was made. No credential, token value or network address is written here.
- **Policy** (unchanged, the user 2026-10-23): "Track LOW items as debt, stop chasing (Recommended)". Status vocabulary, id prefixes and what counts as a debt id: as in v5 and v26.
- **Batch letters**: **X** drops nine fixed ids and one obsolete id and gains three, so X has **4** members. No other batch changes; no new letter, no letter ends.

## 1. Summary

v39 holds **813 ids**: the 808 of v38 and **5 new** (SEC-T932-01 to -03 from T932, SEC-T934-01 and -02 from T934). After v39: **657 fixed**, **47 accepted**, **15 obsolete**, **1 open**, **93 tracked-LOW**.

- **Open above LOW: nothing.** Neither review found a CRITICAL, HIGH or MEDIUM finding (T932 and T934 both PASS). The one open id is K-20 (live checks, the user; no grade). TD-T808-01 and TD-T888-01 have no reviewer's grade (the orchestrator's ids, called LOW). SEC-T660-01 and SEC-T665-01 stay **accepted MEDIUM for v12.0.0 only** (accepted, not open). TD-T697-07 (MEDIUM) stays accepted, not release-shipped, ending 2027-01-29.
- **Fixed since v38, from tracked-LOW (9)**: SEC-T756-02, SEC-T918-01, -02, -03, -04, SEC-T920-03, SEC-T920-04, SEC-T928-05, TD-T929-01 (section 2.2).
- **Obsolete since v38, from tracked-LOW (1)**: SEC-T918-05, a non-finding (section 2.2).
- **New and fixed in the range (2)**: SEC-T932-01 and SEC-T932-02, found by T932 and fixed by T933 (T934 ruling).
- **New, tracked-LOW (3)**: SEC-T932-03, SEC-T934-01, SEC-T934-02, all batch X (section 3).
- **Unchanged**: SEC-T881-02 stays tracked-LOW in X on hold ("Keep the lock (Recommended)", 2026-11-21).
- **Runtime proof**: the hook, the branch jobs' check and the new `GIT_SSL_*`/`sslVerify` check are proven in part (section 6.2); the first `v*` tag pipeline is the remaining proof of the tag-job lines. **Next-release checklist**: 36 numbers carried, none new; item 52 point 17 gains the T930 to T934 tag-job lines (section 6.2). **Dates**: as v38, today 2026-12-06 (section 6.3). **User actions**: the Planner token and the three batch X decisions done; SEC-T881-02 on hold (section 7).

Arithmetic, from the v38 totals:

| Status | v38 | leaves | enters | v39 |
|---|---:|---|---|---:|
| fixed | 646 | | + 9 from tracked-LOW (SEC-T756-02, SEC-T918-01 to -04, SEC-T920-03, SEC-T920-04, SEC-T928-05, TD-T929-01); + 2 new (SEC-T932-01, -02) | **657** |
| accepted | 47 | | | **47** |
| obsolete | 14 | | + 1 from tracked-LOW (SEC-T918-05) | **15** |
| open | 1 | | | **1** |
| tracked-LOW | 100 | - 9 fixed, - 1 obsolete | + 3 new (SEC-T932-03, SEC-T934-01, SEC-T934-02) | **93** |
| **all** | **808** | | + 5 new ids | **813** |

Check: 657 + 47 + 15 + 1 + 93 = 813. Open or tracked: 93 + 1 = 94, the size of section 5.

### 1.1 Ids by v38 status and status now

| v38 status | ids | now fixed | now accepted | now obsolete | now open | now tracked-LOW |
|---|---:|---:|---:|---:|---:|---:|
| open | 1 | 0 | 0 | 0 | 1 | 0 |
| tracked-LOW | 100 | 9 | 0 | 1 | 0 | 90 |
| accepted | 47 | 0 | 47 | 0 | 0 | 0 |
| fixed | 646 | 646 | 0 | 0 | 0 | 0 |
| obsolete | 14 | 0 | 0 | 14 | 0 | 0 |
| **all v38 ids** | **808** | **655** | **47** | **15** | **1** | **90** |
| new in v39 | 5 | 2 | 0 | 0 | 0 | 3 |
| **all v39 ids** | **813** | **657** | **47** | **15** | **1** | **93** |

### 1.2 New ids by source and final status

| Source | new | fixed | tracked-LOW |
|---|---:|---:|---:|
| `security-review-t932-batch-x-v1.md` § 3: SEC-T932-01 to -03 (SEC-T932-01 and -02 fixed in T933 per `security-review-t934-batch-x-round-2-v1.md` § 2) | 3 | 2 | 1 |
| `security-review-t934-batch-x-round-2-v1.md` § 3: SEC-T934-01, -02 | 2 | 0 | 2 |
| **All new** | **5** | **2** | **3** |

**Ids minted in the range beyond the reviews' lists: none.** A search of the 2042 lines added in `70c0bd35..7d5e53a3` (`git diff -U0`) for every token of the form `<LETTERS>-T<number>-<suffix>`, `<LETTERS>-<digits>` or `ADR-<digits>` finds **85 distinct literal tokens**, set against the text of registers v1 to v38 (word match).

- **In no register (5)**: SEC-T932-01 to -03 and SEC-T934-01, -02, the five new ids (section 3).
- **In earlier registers (80)**: 66 debt ids and 14 tokens that are not debt ids. The 14: `ADR-011`, `ADR-015`, `ADR-016` (decisions, section 6.1), `A-4`, `A-7`, `A-21` (user actions), `B-T928-01` to `-03` (T928's blocker labels), `L-8` (inside "T638-L-8"), `O-1` to `O-3` (observation labels), `SEC-T928-08` ("not used" in T928 v3). Of the 66 debt ids, ten change status (section 2.2: SEC-T756-02, SEC-T918-01 to -05, SEC-T920-03, SEC-T920-04, SEC-T928-05, TD-T929-01; SEC-T918-05 goes obsolete, the other nine fixed); the other 56 are references in rewritten docs, comments or test text with no status change (among them SEC-T881-02, SEC-T920-01, SEC-T922-01 to -03, SEC-T928-01 to -04, -06, -07, SEC-T702-07 to -09, SEC-T756-01, -07, -08, SEC-T660-01, SEC-T665-01, TD-T923-02, TD-T697-07, K-20).

**Duplicates: none.** SEC-T932-03 (the clone's CA file is not observed) sits beside SEC-T922-03 (accepted LOW residue: the runner's own job-token calls and the reopen condition in section 6.1) but is a different thing: SEC-T922-03 concerns calls made by the runner binary, SEC-T932-03 the clone made by the helper image under the new hook. It is a neighbour, not a restatement; each keeps its own id. SEC-T934-01 and SEC-T934-02 are narrower residues of SEC-T932-01 and SEC-T932-02 (fixed), not restatements: each names points the fix did not cover.

### 1.3 SEC-T881-02: unchanged

No source in the range changes it (the user, 2026-11-21: "Keep the lock (Recommended)"; it waits for item 17 of § 6.2, the next full regeneration). It stays tracked-LOW in X. This agrees with the plan.

### 1.4 My rulings

**SEC-T920-04: fixed, not "partly fixed".** T932 § 2 ruled it partly fixed: the three CI jobs done, the git fetches inside `scripts/publish-release.py` left under the id. T934 § 2 rules the remainder closed in code (`refuse_url_specific_tls_keys` in `fetch_release_refs`, run before the first fetch, through the allowlisted child environment; no other route to a network git call). The later review governs, so the id is fixed. Its runtime proof is the first `v*` tag pipeline (item 52 point 17).

**SEC-T920-03: fixed, with the residue SEC-T932-03.** T932 rules it fixed for its stated scope (the empty `http.sslCAPath` before the runner's clone); what T920 left unobserved is carried by SEC-T932-03, a new id. SEC-T922-03 is untouched.

**SEC-T756-02: fixed.** T932 rules the remainder (the four fetches of `unit-tests` and `main-develop-drift-check`) fixed, and T934 closes the gap it found (SEC-T932-01). The tag-job half's runtime proof stays with item 52 point 17.

**SEC-T918-05: obsolete (a non-finding).** T932: `in_after_script` is a live mutation helper called by three cases; no change was due and none was made. The v37 open question of v38 § 2.2 is closed by that reading.

**SEC-T932-01 and -02: new and fixed in the range.** Both were found by T932 and fixed by T933 before merge; T934 rules them fixed for what they named. The two residues are new ids (SEC-T934-01, -02), as T934 asks.

**No wording point without a control effect gets an id** (the v37 § 1.4 precedent): T934's optional "write `true`" hint in the failure text is not a finding and has no id.

## 2. v38 ids re-checked

Every v38 `open`, `tracked-LOW` and `accepted` id (148) is covered: the changed ones have a row here, the rest are unchanged and carried. The v38 `fixed` and `obsolete` ids stay as v38 records them.

### 2.1 v38 `open` (1)

**Unchanged (1)**: K-20 (batch U, A-7). No source in the range records a live client check.

### 2.2 v38 `tracked-LOW` (100)

Basis: the plan-212 and plan-213 Outcomes, the T930 to T934 ledger rows, and the T932 and T934 reviews. Plan-214 § Facts: !740 (develop `3ad1c589`, pinned `5fbced08`; clean suite 3004 OK, skipped=25), !741 (`7d5e53a3`, pinned `2bbc7980`; clean suite at `0678f9b7` 3020 OK, skipped=24, the two active rows being the reason for one fewer skip; pipelines 3161039158 and 3161039134 green). Taken as given, not re-run here.

**Changed to fixed (9).**

| Id | v38 batch | now | Evidence and remainder |
|---|---|---|---|
| SEC-T756-02 | X | **fixed** (T931 `1ad30a32`, `d0c12219`; T932 v1; T933 `99fff018`; T934 v1) | `unit-tests` and `main-develop-drift-check` fetch with `-c http.sslCAInfo="${CI_SERVER_TLS_CA_FILE:?}" -c http.sslCAPath=/tmp/ca-path-empty`, after `scripts/check-git-ca-pin.sh` (fails closed on a missing, empty or non-regular CA file); the check now also refuses `GIT_SSL_*` overrides and `sslVerify` other than `true` (SEC-T932-01). Runtime: `unit-tests` on the dind runner proven (job 18693688039); `main-develop-drift-check` and the tag jobs pending (section 6.2). Remainder: SEC-T934-01 |
| SEC-T918-01 | X | **fixed** (T931; T932 v1) | `SCRIPT_SHA256` pins the sha256 of the scripts the pinned jobs call; `called_scripts` must equal the pinned set. A tripwire, not an enforcement (the reviewer sees the hash change). Extended by T933 to `ca-chain-check-node` and any repository-relative `*.py`/`*.sh` (SEC-T932-02 (3)). Remainder: SEC-T934-02 |
| SEC-T918-02 | X | **fixed** (T931; T932 v1) | `tests/fixtures/ca-chains/SHA256SUMS` pinned by `CA_FIXTURE_SUMS_SHA256` in the test file, outside the fixture directory |
| SEC-T918-03 | X | **fixed** (T931; T932 v1; T933 `0678f9b7`) | `PYTHON_IMAGE` is the exact digest; `python_image_problems` refuses any other python image, and since T933 any image whose repository part ends in `python` unless equal to it after stripping `docker.io/library/` or `docker.io/` (SEC-T932-02 (2)) |
| SEC-T918-04 | X | **fixed** (T931; T932 v1) | `UniqueKeyLoader` refuses a repeated key in every mapping; `ci_pin_problems` loads the real file with it; a duplicate-key fixture proves it |
| SEC-T920-03 | X | **fixed** (T931 `1ad30a32`, `d0c12219`; T932 v1) | `default.hooks.pre_get_sources_script` sets an empty global `http.sslCAPath` before the runner's clone, pinned exactly; no job may set `hooks` or `inherit`. Runtime: the hook ran before the clone on the dind and docker runners (jobs 18693688039, 18693688044); the release-gate runner is proven only by the first `v*` tag pipeline. Remainder: SEC-T932-03 (section 1.4) |
| SEC-T920-04 | X | **fixed** (T931 for the CI jobs; T933 `9b1d99f9` for `publish-release.py`; T934 v1) | `check-git-ca-pin.sh` runs `--get-urlmatch` and a `--get-regexp` sweep against `"${CI_PROJECT_URL}.git"` before each pinned fetch; `refuse_url_specific_tls_keys` does the same for `publish-release.py` before its first fetch. Runtime: the first `v*` tag pipeline (`config --list -z` on the dedicated runner) |
| SEC-T928-05 | X | **fixed** (T930 `0e29877f`; T932 v1; the user's "Literal gitlab.com (Recommended)") | `wiki-sync` and `release` pass the literal `--expected-host gitlab.com`; both lines pinned exactly, and no job line may name `CI_SERVER_HOST`. The scripts keep the `CI_SERVER_HOST` fallback for manual runs only. Runtime: the first `wiki-sync` run on develop touching `docs/wiki/**` and the first `v*` tag pipeline |
| TD-T929-01 | X | **fixed** (T930 `8c9d8bac`, `67bfc554`, `c7c9ecde`; T932 v1; the user's three choices, section 4.1) | (a) the docs and the `sync-wiki.py` header name a project access token with role Planner, scope `api`, Protected and Masked, renewed before expiry; (b) `allow_failure` removed from `wiki-sync`, refused in every form by the pins, the unset-token skip stays exit 0 (tested); (c) fixed 401 and 403 hints, no token, header or URL in the output |

**Changed to obsolete (1).**

| Id | v38 batch | now | Evidence |
|---|---|---|---|
| SEC-T918-05 | X | **obsolete** (non-finding; T932 v1) | `in_after_script` is a live mutation helper called by three cases (`test_ci_hash_pins.py`, T932 § 2); no defect, no change made |

**Unchanged (90 tracked-LOW)**: by batch: I 25, K 8, L 5, M 12, N 10, P 2 (SEC-T702-08, SEC-T925-01), Q 5, R 7, V 3, X 1 (SEC-T881-02), Y 2, F 2, U 5 (U's sixth id is K-20, open), AB 3: 25 + 8 + 5 + 12 + 10 + 2 + 5 + 7 + 3 + 1 + 2 + 2 + 5 + 3 = 90 = the 100 of v38 less 9 fixed and 1 obsolete. The sizes of unchanged batches are carried from v38 and not recounted id by id.

### 2.3 v38 `accepted` (47)

**Unchanged (47)**, with their v38 qualifiers: SEC-T660-01 and SEC-T665-01 accepted MEDIUM for v12.0.0 only (shipped; review 2027-01-28); TD-T697-07 (MEDIUM; not release-shipped; ends 2027-01-29); the 40 LOW or INFO ids listed in v13 § 2.3; TL-T773-01, TL-T780-01, TL-T780-07; SEC-T922-03 (accepted LOW residue with SEC-T920-03; reopen condition in section 6.1). SEC-T920-03 is now fixed; SEC-T922-03 stays accepted as v38 records it, since no source in the range meets its reopen condition.

## 3. New ids

Grades are the reviewers' own (T932 v1, T934 v1). Owner: devops-engineer (the reviewers' suggestion for batch X). Line numbers are the reviewers'.

| Id | Grade | Short description | Status | Remediation | Batch |
|---|---|---|---|---|---|
| SEC-T932-01 | SECURITY:LOW (A02/A05) | In `unit-tests` and `main-develop-drift-check` git runs in the raw job shell, so `GIT_SSL_CAINFO`, `GIT_SSL_CAPATH`, `GIT_SSL_NO_VERIFY` or `http.sslVerify=false` (any scope) could override or disable the CA pin; a Maintainer-written CI/CD variable is the precondition; tag jobs are protected by `run-allowlisted.py` | **fixed** (new; T933 `99fff018`; T934 v1 § 2) | Done: `check-git-ca-pin.sh` fails closed on six `GIT_SSL_*` names set even empty (names only, no value printed) and sweeps `^http\.(.+\.)?sslverify$` across every scope, refusing any value other than `true`. Residue: SEC-T934-01 | - |
| SEC-T932-02 | SECURITY:LOW (A08) | Pin-test tripwire gaps: (1) the branch jobs' fetch pin found network git only by `fetch`; (2) a registry-prefixed python image escaped the exact-digest pin; (3) `ca-chain-check-node` and scripts outside `scripts/` were not hash-pinned | **fixed** (new; T933 `0678f9b7`; T934 v1 § 2) | Done: every network git subcommand in the branch jobs must be a pinned line; `python_image_problems` matches the repository part; `ca-chain-check-node` and any repository-relative `*.py`/`*.sh` are in the script-hash coverage (`tests/run.py` pinned). Residue: SEC-T934-02 | - |
| SEC-T932-03 | SECURITY:LOW (A02) | `default.hooks` removes libcurl's compiled-in CA directory from the runner's clone but neither pins nor checks the CA *file*; it relies on the runner setting `http.<host>.sslCAInfo` (source reading, not observed). The clone carries the job token | **tracked-LOW** (new) | T932: (a) record as residue next to SEC-T922-03 until observed, or (b) a third hook line that pins `http.sslCAInfo` and fails closed, applied only after confirming the variable and file are visible in the helper on all three runners and proving it on a docker, a dind and the release-gate runner | X |
| SEC-T934-01 | SECURITY:LOW (A02/A05) | The environment test is a list of six names, not the `GIT_SSL_*` family: `GIT_SSL_VERSION` and `GIT_SSL_CIPHER_LIST` (and `http.sslVersion`, `http.sslCipherList`, also URL-specific) can lower the TLS version or weaken the cipher list of the branch fetches. A downgrade, not a trust change; precondition a Maintainer-written variable; tag jobs not exposed (`run-allowlisted.py`). `scripts/check-git-ca-pin.sh:52-58`, CONTRIBUTING.md:328-330 | **tracked-LOW** (new) | T934: a family test (`env \| cut -d= -f1 \| grep -q '^GIT_SSL_'`, names only); extend the sweep to `^http\.(.+\.)?(sslversion\|sslcipherlist)$`; a shell test per name; update the script hash | X |
| SEC-T934-02 | SECURITY:LOW (A08) | The tripwires are still closed sets and the wording over-states them: (a) `NETWORK_GIT_SUBCOMMANDS` has seven names, so git aliases (`git -c alias.f=fetch f`), dashed `git-fetch`, `fetch-pack`, `http-fetch` and a split string escape; (b) `SCRIPT_IN_LINE` sees only `.py` and `.sh` (not `python -m`, `.mjs`/`.js`/`.cjs`); (c) CONTRIBUTING.md:338-339 says "any subcommand". None weakens a control in place; each lets a later unreviewed edit pass | **tracked-LOW** (new) | T934: (a) pin lines instead of looking for bad ones (an exact allowlist of every script, before_script and after_script line in the branch fetch jobs); (b) add `.mjs`, `.js`, `.cjs` and refuse `python -m` and `node -e` outside an allowlist; (c) reword to "the listed network subcommands (`NETWORK_GIT_SUBCOMMANDS`)" | X |

**Why these batches.** All three open ids concern the pinned CI fetches and their tripwires, which batch X holds, and all share the owner. Triggers (my suggestion): SEC-T932-03 when the user or the owner can observe the clone's CA file on all three runners (or at the first `v*` tag pipeline, whose hook line runs on the release-gate runner); SEC-T934-01 and SEC-T934-02 at the next edit of `scripts/check-git-ca-pin.sh`, `tests/functional/test_ci_hash_pins.py` or CONTRIBUTING.md lines 321 to 339, and at the latest before the next release (SEC-T934-02(c), a wording fix, is one line). Editing either script needs its `SCRIPT_SHA256` entry updated and a security review (the designed review point of SEC-T918-01).

## 4. Decisions since v38

### 4.1 The user's (words verbatim as recorded)

| Date | Words | What the source records | Source |
|---|---|---|---|
| 2026-12-06 | "Then batch X" | The user's request after the orchestrator recommended the wiki-sync round of batch X first | plan-212 § User decisions |
| 2026-12-06 | "Literal gitlab.com (Recommended)" | SEC-T928-05: both job lines pass `--expected-host gitlab.com`; the pin tests assert the exact line | plan-212 § User decisions, item 1 |
| 2026-12-06 | "Document Planner role (Recommended)", "Name cause on 401/403 (Recommended)", "Drop allow_failure (Recommended)" | TD-T929-01 (a), (c) and (b) | plan-212 § User decisions, item 2 |
| 2026-12-06 | "Pipeline hook (Recommended)" | SEC-T920-03: a `hooks:pre_get_sources_script` sets an empty `http.sslCAPath` before the clone | plan-212 § User decisions, item 3 |
| 2026-12-06 | "X go, then v39" | The second round of batch X (plan-213) and this register | plan-213 § User decisions; plan-214 § User request |

I did not verify the words beyond those records. **No risk was accepted in the range**, by the user or by an agent. The `WIKI_TOKEN` replacement belongs to v38's range (v38 § 7).

### 4.2 The orchestrator's rulings, and mine

| Item | Decision | By | Source |
|---|---|---|---|
| SEC-T928-05, TD-T929-01, SEC-T756-02, SEC-T918-01 to -04, SEC-T920-03 fixed | T930, T931, T932 PASS | T932 v1 | plan-212 § Outcome |
| SEC-T918-05 obsolete (non-finding) | No change due | T932 v1; **I confirm** | section 1.4 |
| SEC-T920-04 fixed | T932 "partly fixed" superseded by T934's closure of the remainder | T934 v1; **I confirm** | section 1.4 |
| SEC-T932-01, -02 fixed | T933 | T934 v1 | plan-213 § Outcome |
| SEC-T932-03, SEC-T934-01, -02 tracked LOW, batch X | As the reviewers ask | T932, T934 v1; **I confirm** | section 3 |
| Explicit `sslVerify=yes\|1\|on` refused | Accepted (fail closed; availability only) | T934 v1 | section 1.4 |
| T934's "write `true`" failure-text hint | No id (no control effect) | **mine** | section 1.4 |
| The new tag-job lines' runtime proof as item 52 point 17, not a new point | The same first `v*` tag pipeline (the v33 precedent) | **mine** | section 6.2 |
| Merges, pipelines, suite counts, ledger, runtime proof | As plan-214 § Facts | the orchestrator's record | section 8 |

### 4.3 Differences on the record

- **Against the orchestrator's expected delta: none in ids or counts.** The delta table (nine tracked-LOW to fixed, SEC-T918-05 to obsolete, two new and fixed, three new tracked-LOW) gives 813 ids, fixed 657, accepted 47, obsolete 15, open 1, tracked-LOW 93, section 5 of 94 and batch X of 4 from the v38 totals, and I derive the same from v38 and the sources. The v38 status of every id in the delta is `tracked-LOW` in X (read here, v38 § 2.2 and § 5); SEC-T925-01 and SEC-T925-03 are not touched by the range (SEC-T925-01 tracked-LOW in P, SEC-T925-03 fixed).
- **SEC-T920-04**: T932 rules it "partly fixed" and the delta lists it as fixed; T934 supports the delta (section 1.4).
- **Skipped-test counts.** T932 § 5 reports "3004 OK, skipped=36" for the agent's suite and plan-214 records the orchestrator's clean-worktree suite as "3004 OK, skipped=25". The two differ; the orchestrator's clean run is the check and is used here. Not reconciled.
- **Ledger.** Plan-214 § Facts: "0 active, 729 completed before T935". Read here: 729 `| T` rows in `docs/tasks/completed-tasks.md`. The T935 row is the one active row once the orchestrator opens it.

## 5. Open items by LOW batch

Carried from v38 § 5; **X changes**; all other rows unchanged.

| Batch | Scope | Ids | Size | Owner | Trigger |
|---|---|---|---:|---|---|
| I | Installer and generator | as v37 § 5 (includes TD-T888-01) | 25 | as v37 | as v37 |
| K | Security runtime | as v37 § 5 | 8 | as v37 | as v37 |
| L | CWSO helper scripts in emage.code | as v37 § 5 | 5 | as v37 | as v37 |
| M | CWSO repository | as v37 § 5 | 12 | as v37 | as v37 |
| N | Release tooling, second round | as v37 § 5 | 10 | as v37 | as v37 |
| P | Upstream report to the Brave project | SEC-T702-08 (issue #377), SEC-T925-01 | 2 | as v37 | as v38 |
| Q | Next release document and its gate rulings | TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01 | 5 | as v37 | each release's preparation |
| R | Release-gate text, second round | as v37 § 5 | 7 | as v37 | as v37 |
| V | Release gate, fourth round | SEC-T900-02, SEC-T900-04, SEC-T900-06 | 3 | devops-engineer | as v37 |
| **X** | The CI pin tests, the git fetch environment and the clone's CA file | **stay:** SEC-T881-02. **new:** SEC-T932-03, SEC-T934-01, SEC-T934-02. **Left (fixed):** SEC-T756-02, SEC-T918-01 to -04, SEC-T920-03, SEC-T920-04, SEC-T928-05, TD-T929-01. **Left (obsolete):** SEC-T918-05 | 4 | devops-engineer | SEC-T881-02: as v36; the new: section 3 |
| Y | Shipped text and records | SEC-T904-01, SEC-T904-03 | 2 | as v37 | as v37 |
| F | PoC scanner | SEC-011, SEC-T674-06 | 2 | as v37 | as v37 |
| U | Live checks and user | as v37 § 5 | 6 | as v37 | as v37 (K-20) |
| AB | Opencode permission, third round | SEC-T856-02, SEC-T867-03, TL-T876-02 | 3 | as v37 | as v37 |

Total 25 + 8 + 5 + 12 + 10 + 2 + 5 + 7 + 3 + 4 + 2 + 2 + 6 + 3 = **94** = 93 tracked-LOW + 1 open (K-20). Against v38's 101: X minus 10 (nine fixed, one obsolete) plus 3 = 101 - 10 + 3 = 94. The fixed and new-fixed ids are in no batch. **No open item carries a grade above LOW** on any scale; K-20, TD-T808-01 and TD-T888-01 have no reviewer's grade. No MEDIUM or higher finding arose in the range.

**Rows changed against v38: X (size, members and scope).**

## 6. Accepted risks, next release and dates

### 6.1 Accepted risks

Carried from v38 § 6.1, unchanged: **SEC-T660-01 and SEC-T665-01 are accepted by the user for v12.0.0 only** ("Accept for v12.0.0 (Recommended)", 2026-11-19), after T871 (ADR-016); review **2027-01-28** (ADR-015); each returns at the next release that ships it, to be fixed or accepted again (item 43). TD-T697-07 stays accepted, not release-shipped, ending **2027-01-29**. **SEC-T922-03** stays accepted LOW residue with v37's reopen condition (a reading of the runner source showing that the runner's own job-token calls trust only the CA file); no source in the range meets it. SEC-T932-03 is not an accepted risk: it is tracked-LOW debt. No risk was accepted in the range.

### 6.2 Next release checklist (the release after v12.0.0)

v38 § 6.2 stands with its numbers and text (36 numbers; item 8 open; item 17 as amended in v29 and v31; item 52 with 17 points). Changes:

- **Item 52, point 17 (extended).** The first `v*` tag pipeline must also show: the `default` hook running before the clone on the `release-gate` runner (T931; SEC-T920-03; and whether the clone succeeds there); `main-develop-drift-gate` passing `check-git-ca-pin.sh` under `run-allowlisted.py` (T931, T933); the `release` job passing `--expected-host gitlab.com` (T930; SEC-T928-05); and `refuse_url_specific_tls_keys` and its `config --list -z` call running in `publish-release.py` on the dedicated runner before the first fetch (T933; SEC-T920-04). The rest of point 17 is as v38. This stays the runtime proof of the SEC-T756-02 tag-job part, SEC-T920-01, SEC-T922-01, SEC-T920-03, SEC-T920-04 and SEC-T928-05's `release` side.
- **Runtime proof of the branch jobs (not a checklist item).** Done: the hook ran before the clone on the dind runner (job 18693688039) and a docker runner (job 18693688044), and `unit-tests` ran the check and both pinned fetches (job 18693688039); on develop pipeline 3160704245 `main-develop-drift-check` (job 18694062825) and `wiki-sync` (job 18694062827, "13 ok, 0 failed") passed (plan-214 § Facts; job logs not read here). **Pending**: the new `GIT_SSL_*` and `sslVerify` check of T933 on the first develop push after !741 (pipeline 3161076519); not known here. The orchestrator records its result in plan-214's Outcome.
- **Item 8** stays open: no tag pipeline ran in the range. Items 43, 44, 46 to 51 and points 1 to 16 of item 52: as v38.
- The new batch X debt is not a release condition.

Count: 36 numbers carried, 0 new; item 52 has 17 points.

### 6.3 Dates

As v38 § 6.3; today is 2026-12-06.

- **Passed**: as v38.
- **Future**: **2027-01-28** GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review; **2027-01-29** end of TD-T697-07; **2027-03-20** `test_ci_hash_pins.py` fails (`ci_images_reviewed_on: 2026-11-19` at `.gitlab-ci.yml` line 25, read here; unchanged by the range), 2027-03-19 the last passing day; **2027-11-30** the `WIKI_TOKEN` expires (v38 § 6.3; renew it before then with the same role, Planner, now documented in `docs/wiki/README.md`).

## 7. User actions

v38 § 7 stands, with these changes:

- **Done**: the Planner `WIKI_TOKEN` (v38 § 7); the three batch X decisions of 2026-12-06 (section 4.1: literal host, TD-T929-01's three options, the pipeline hook).
- **SEC-T881-02 on hold** (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Optional: the scratch-project test job** (A-21), **K-20 / A-7** (the one-time live client checks, open), **the CI/CD variable check** (SEC-T751-05; item 52 point 7), the runner patching rule (item 44) and removing `/tmp/evidence-run`: as v38. A CI/CD variable named `GIT_SSL_*` or `http.sslVerify` set by a Maintainer now fails the branch jobs by design (T933); none is expected.

**Questions the user may rule on (not decided here):**

1. **SEC-T932-03's route**: record as residue (T932 option a), or a pinned third hook line after observing the clone's CA file on all three runners (option b, needs a runtime proof on each).
2. **SEC-T702-09's record** (carried from v37 § 7): the register records it fixed at v22; plan-204 and the v11.0.0 release document record it as the open shipped MEDIUM. Not decided here; no count depends on it.

## 8. Method, limits and validation

- **Carried statuses**: v38's rows and lists, plus the sources in Based on. Plan-214 § Facts and the plan-212 and plan-213 Outcomes are the only sources for the merges (!739 to !741), the pinned shas, the suite counts, the pipelines and the runtime proof. No network call was made; no job log was read.
- **The search for changes**: every id-like token was extracted from the 2042 lines added in `70c0bd35..7d5e53a3` and set against the text of registers v1 to v38 (word match); the result is section 1.2 (85 distinct tokens, 5 in no register: the five new ids; 66 debt ids and 14 other tokens in earlier registers).
- **Status reads**: v38 § 2.2 and § 5 for the v38 status of each changed id; T932 § 2 and T934 § 2 for the rulings; `.gitlab-ci.yml` line 25 for the image review date; `docs/tasks/completed-tasks.md` for the ledger count.
- **Counting**: 5 ids new (3 by T932, 2 by T934); no duplicate; 2 fixed, 3 tracked-LOW; 9 status changes into `fixed` and 1 into `obsolete` from tracked-LOW. Section 5 has 94 ids; the sizes of unchanged batches are v38's, not recounted id by id.
- **Still unverified**:
  - Carried from v38 § 8.
  - The suite, the mutation results (agent-reported: T930 M1 to M8, T931 N1 to N14, T933), the sha256 values of `SCRIPT_SHA256` and the shell tests of the check script (T934 did not read them).
  - Which CA file the helper's clone trusts (SEC-T932-03), and git's environment-over-config order for `GIT_SSL_*` (from git's documentation, T932 § 5).
  - The first develop push's result for the `GIT_SSL_*`/`sslVerify` check, and the runtime behaviour of the tag jobs (item 52, points 1 to 17); no tag pipeline ran in the range.
  - The batch membership behind "as v37 § 5".
- **Not run here**: the suite, the pipelines, the mutations.
- **Validators run before commit**: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*.py'` (exit codes in the T935 report).

## 9. Review mode and references

- Read-only review; no source modified. Reviewed by: Tech Lead.
- Inputs:
  - `tracked-debt-register-v38.md`; registers v1 to v38 (the token search, by grep); `-v26.md`, `-v33.md` (precedents); `-v37.md` § 3; `plan-214-tracked-debt-register-v39.md`; `plan-212-batch-x.md`, `plan-213-batch-x-round-2.md` (User decisions, Facts, Outcomes); `security-review-t932-batch-x-v1.md` (§ 2, § 3, § 4, § 5), `security-review-t934-batch-x-round-2-v1.md` (§ 2, § 3, § 5); the T929 to T934 rows of `completed-tasks.md`;
  - `git diff --shortstat`, `--name-only` and `-U0` of `70c0bd35..7d5e53a3`; `.gitlab-ci.yml` line 25 (read here).
- Decision IDs: ADR-011, ADR-015, ADR-016.
