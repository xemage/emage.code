# Artifact: tracked-debt-register-v47.md

> Immutable once produced; revisions bump `<N>`.

Based on: `docs/artifacts/tracked-debt-register-v46.md` (842 ids; v46 and earlier stay the record for the text of every id that did not change here, and for every id that was `fixed` or `obsolete` there); `docs/plans/plan-236-tracked-debt-register-v47.md` (§ User request, § Facts since v46, § The orchestrator's expected delta, § Task Decomposition) and `docs/tasks/task-T981.md`; `docs/plans/plan-234-batch-ad-image-and-pin-bumps.md` (Upstream facts, Addenda 1 to 3, § Outcome); `docs/plans/plan-235-batch-x-silent-ca-check.md` (§ The release-gate runner, Addendum 1, § Outcome); `docs/artifacts/security-review-t978-batch-ad-v1.md` (§ 2, Findings, Observations, Recommendations, VERDICT, Orchestrator's addendum); `docs/artifacts/security-review-t980-batch-x-silent-check-v1.md` (§ 2.7, § 4, § 5, § 6, VERDICT, Orchestrator's addendum); `docs/artifacts/gitlab-mcp-3-1-2-named-tool-review-v1.md` (§ 1, § 3); and, for the checklist items carried by number, `tracked-debt-register-v42.md` (§ 6.2, item 52 point 18). Section 5 is carried from v46 § 5, which is self-contained, with batches X, Y and AD changed. Requirements and architecture artifacts: none apply (a debt register). Decision IDs referenced: ADR-011, ADR-015, ADR-017 (none accepted or superseded in the range).

## Metadata

- **Producer**: tech-lead (read-only on source; the only file written in the repository is this artifact). **Task**: T981 (plan-236). **Date**: 2026-12-12.
- **Tree read**: branch `agent/tech-lead/T981` (develop `bcd67801` plus the plan-236 commit `65e084fa`). The range for "lines added since v46" is `b1ee7412..bcd67801`: 38 files, 1418 lines added, 196 removed (read here: `git diff --shortstat`, `--name-only`). The two merges on develop's first-parent line after `b1ee7412` are `d9ebedfc` (MR !765, plan-234) and `bcd67801` (MR !766, plan-235) (read here: `git log --first-parent`). Files: `.gitlab-ci.yml`, `CONTRIBUTING.md`, `scripts/check-git-ca-pin.sh`, `scripts/check-gitlab-token.py`, `implementation/knowledge/mcp/servers.yaml`, `implementation/PREREQUISITES.md`, `implementation/AGENTS.md`, the generated MCP configs (implementation mirrors and the root projections `.cline/mcp.json`, `.mcp.json`, `.opencode/opencode.json`, `.vscode/mcp.json`, `AGENTS.md`), `implementation/registry/index.json`, three wiki pages, five test files, two test baselines, the three review artifacts in Based on, plans 234 and 235, `task-T976.md` to `task-T980.md` and rows of `docs/tasks/completed-tasks.md`.
- **Review mode**: read-only. "Unchanged" means no source in the range names the id with a change of status, checked by searching the added lines for every id-like token (section 1.2). "Read here" means a grep, line read or `git` query on this tree. Anything not traced is **(unverified)**.
- **Not opened**: `tests/golden/held-out/` (no file of it is in the range), any `.env*` or credential file, any token file, the user's secret stores and settings files, `.vscode/mcp.json` and `implementation/.vscode/mcp.json` (their 2 added lines are left out of the token search), the CWSO repository, any GitLab job log. No network call was made. No credential, token value or network address is written here.
- **Policy** (unchanged, the user 2026-10-23): "Track LOW items as debt, stop chasing (Recommended)". Status vocabulary, id prefixes and what counts as a debt id: as in v5 and v26. Migration item labels (`MI-*`), release-document item labels (`K-*` other than K-20, `A-0*`, `B-*`, `F-*`, `X-*`) and advisory or weakness ids (CVE, GHSA, CWE) are not debt ids.
- **Batch letters**: **X shrinks** from 5 to 4 (3 fixed, 2 new). **Y shrinks** from 3 to 2 (its 3 members fixed; SEC-T978-01 and SEC-T978-03 new). **AD shrinks** from 3 to 1 (SEC-T973-03's residue); the letter is kept, the scope narrowed. No other batch changes size or members. V stays ended (0); AC stays closed as an effort, maintenance only (v43).

## 1. Summary

v47 holds **847 ids**: the 842 of v46 and **5 new** (minted by T978 and T980). After v47: **719 fixed**, **47 accepted**, **16 obsolete**, **1 open**, **64 tracked-LOW**.

- **Open above LOW: nothing.** The one open id is K-20 (live checks, the user; no grade). The five new ids are `SECURITY:LOW`. SEC-T660-01 and SEC-T665-01 stay **accepted MEDIUM for v13.0.0 only** (accepted, not open). TD-T697-07 (MEDIUM) stays accepted, not release-shipped, ending 2027-01-29.
- **Fixed from tracked-LOW (8)**: SEC-T973-01, SEC-T973-02, SEC-T904-01, TL-T962-01 (T978, plan-234); SEC-T947-01, SEC-T934-01, SEC-T934-02, SEC-T904-03 (T980, plan-235).
- **Narrowed, stay tracked-LOW (2)**: SEC-T973-03 (partly fixed; AD; deadline 2027-03-19, fixed date) and SEC-T947-02 (parts a, b fixed, d closed; part c narrowed; X). Both keep their ids (section 1.4).
- **New and fixed in the range (1)**: SEC-T978-02, shown by the MR pipeline's job logs before the merge (section 1.4).
- **New, tracked-LOW (4)**: SEC-T980-01, SEC-T980-02 (X); SEC-T978-01, SEC-T978-03 (Y).
- **Root refresh**: done inside MR !765 (plan-234 Addendum 2, the user: "Refresh the root in this MR (Recommended)"); no drift since (read here: `tests/_baselines/root-install-drift.json` holds `"drift": []`).
- **Section 5**: 65 ids (64 tracked-LOW + K-20). **Next-release checklist** (the release after v13.0.0): 39 numbers, 38 live (53 closed); item 52 point 18.2 replaced by the probe-tag proof of the silent check; **new item 55**, the GitLab MCP 3.x migration item; items 19, 35, 50 met for the AD bumps, to repeat at the release commit. **Dates**: today 2026-12-12; the image review date moved to 2026-12-12 (the pin test's last passing day 2027-04-11); SEC-T973-03 keeps 2027-03-19. **User actions**: as v46 with plan-234's and plan-235's done; no question open.

Arithmetic, from the v46 totals:

| Status | v46 | leaves | enters | v47 |
|---|---:|---|---|---:|
| fixed | 710 | | + 8 from tracked-LOW (SEC-T973-01, SEC-T973-02, SEC-T904-01, TL-T962-01, SEC-T947-01, SEC-T934-01, SEC-T934-02, SEC-T904-03); + 1 new (SEC-T978-02) | **719** |
| accepted | 47 | | | **47** |
| obsolete | 16 | | | **16** |
| open | 1 | | | **1** |
| tracked-LOW | 68 | - 8 fixed (as above) | + 4 new (SEC-T978-01, SEC-T978-03, SEC-T980-01, SEC-T980-02) | **64** |
| **all** | **842** | | + 5 new | **847** |

Check: 719 + 47 + 16 + 1 + 64 = 847. Open or tracked: 64 + 1 = 65, the size of section 5.

### 1.1 Ids by v46 status and status now

| v46 status | ids | now fixed | now accepted | now obsolete | now open | now tracked-LOW |
|---|---:|---:|---:|---:|---:|---:|
| open | 1 | 0 | 0 | 0 | 1 | 0 |
| tracked-LOW | 68 | 8 | 0 | 0 | 0 | 60 |
| accepted | 47 | 0 | 47 | 0 | 0 | 0 |
| fixed | 710 | 710 | 0 | 0 | 0 | 0 |
| obsolete | 16 | 0 | 0 | 16 | 0 | 0 |
| **all v46 ids** | **842** | **718** | **47** | **16** | **1** | **60** |
| new in v47 | 5 | 1 | 0 | 0 | 0 | 4 |
| **all v47 ids** | **847** | **719** | **47** | **16** | **1** | **64** |

### 1.2 New ids by source and final status

| Source | Ids | Grade | Final status | Fixed by |
|---|---|---|---|---|
| T978 review (`security-review-t978-batch-ad-v1.md`, CONDITIONAL_PASS, C1 to C3 met before the merge) | SEC-T978-01 | `SECURITY:LOW` | tracked-LOW (1), batch Y | — |
| T978 review (same) | SEC-T978-02 | `SECURITY:LOW` | fixed (1) | the remediation's reading, done before the merge: plan-234 § Outcome, "Upgrading libcrypto3 (3.5.9-r0 -> 3.5.10-r0)" and "Upgrading libssl3 (3.5.9-r0 -> 3.5.10-r0)" in `unit-tests` and both CA-chain jobs; the header sentence holds (section 1.4) |
| T978 review (same) | SEC-T978-03 | `SECURITY:LOW` | tracked-LOW (1), batch Y | — |
| T980 review (`security-review-t980-batch-x-silent-check-v1.md`, PASS) | SEC-T980-01, SEC-T980-02 | `SECURITY:LOW` | tracked-LOW (2), batch X | — |

**Ids minted in the range: 5.** A search of the 1416 lines added in `b1ee7412..bcd67801` (`git diff -U0`; `tests/golden/held-out/`, `.vscode/mcp.json` and `implementation/.vscode/mcp.json` excluded) for every token of the form `<LETTERS>-T<number>-<suffix>` or `<LETTERS>-<digits>` (two to five capitals; covers `ADR-<digits>`) finds **39 distinct literal tokens**, set against the text of registers v1 to v46 (word match; 46 files):

- **In no register (6)**: the 5 new ids above; `SEC-T667-04b`, a sub-label of SEC-T667-04 (fixed in v2) in the description line of `tests/_baselines/gitlab-mcp-tool-names.json`, which T976 rewrote; the string was already in that line at `b1ee7412` (read here: `git show b1ee7412:…`). Not a new id.
- **In earlier registers, not debt ids (3)**: ADR-017 (a decision); `MI-1` (v13.0.0's migration item, cited in `PREREQUISITES.md`); `CVE-2026` (a fragment of an advisory id cut by the pattern).
- **In earlier registers, debt ids (30)**:
  - SEC-T973-01, SEC-T973-02, SEC-T904-01, TL-T962-01, SEC-T947-01, SEC-T934-01, SEC-T934-02, SEC-T904-03: tracked-LOW; **fixed** here (section 2.2).
  - SEC-T973-03, SEC-T947-02: tracked-LOW; **narrowed**, stay tracked-LOW (section 1.4).
  - SEC-T932-03 (fixed in v46; named as history), SEC-T881-02 (X, on hold), SEC-T925-01 (P; named in the `PREREQUISITES.md` Brave text), SEC-T660-01 (accepted; named in the `AGENTS.md` GitLab paragraph): no change.
  - SEC-T657-02, SEC-T660-02, SEC-T660-04, SEC-T660-06, SEC-T676-14, SEC-T677-01, SEC-T784-01, SEC-T786-01, SEC-T786-02, SEC-T860-01, SEC-T918-03, SEC-T925-02, SEC-T932-01, SEC-T932-02, TD-T789-01, TL-T869-01 (16): fixed or obsolete in earlier registers, in none of v46's open, tracked-LOW or accepted sets; named as history or as the rule a line follows (for example SEC-T860-01, the 7-day pin age; SEC-T676-14, the lock regeneration that SEC-T978-03's remediation names); no change.
  - 8 + 2 + 4 + 16 = 30.

Check: 6 + 3 + 30 = 39. **Duplicates: none.** SEC-T980-01 (the hook check does not cover a user-named URL key, `GIT_SSL_NO_VERIFY` or a false `sslVerify`) is not SEC-T947-02 c (repo-local config of a reused build dir) and not SEC-T932-01 (fixed: `check-git-ca-pin.sh`'s `sslVerify` check for the fetches); T980 § 4 and § 6 keep them apart. SEC-T978-03 (the user's Python floor) is not SEC-T676-14 (fixed: the lock cooldown), which it only names as a trigger.

### 1.3 SEC-T881-02: unchanged

No source in the range changes it (the user, 2026-11-21: "Keep the lock (Recommended)"; it waits for item 17 of § 6.2, the next full regeneration). plan-235 lists it as not in scope. It stays tracked-LOW in X.

### 1.4 My rulings

**SEC-T947-02 stays one id, tracked-LOW, narrowed to part c; it is not split.** The id was minted with four parts (a to d) by T947, and T980 § 6 rules each: a fixed, b fixed, d closed (resolved by design: a shell executor now fails closed), c "Narrowed, stays tracked-LOW" (repo-local config takes part in the lookup only if the hook's working directory is the reused repository, unverified; the tag jobs use `GIT_STRATEGY: clone` and are not exposed). T980's VERDICT asks the register to record "SEC-T947-02 c as tracked LOW". A register does not mint ids; the reviewer kept the id and named the part, and that is the precedent for partial fixes (SEC-T973-03 below; v35's SEC-T909-01, whose residue was carried by ids the reviewer minted, not by the register). So the count does not change for it; its row in batch X now names part c only.

**SEC-T978-02 is fixed.** The finding is that a claim "has not been shown": the `.gitlab-ci.yml` header says every job that runs `apk add 'openssl~=3.5'` gets OpenSSL 3.5.10, while the images ship `libssl3`/`libcrypto3` 3.5.9-r0. Its remediation is to "Read the `apk add` lines in the MR pipeline's `unit-tests`, `ca-chain-check-*` or `main-develop-drift-gate` logs, looking for 'Upgrading libssl3 (3.5.9-r0 -> 3.5.10-r0)' or its absence", and to change the sentence only if the libraries are not upgraded. Before the merge the orchestrator read in `unit-tests` and both CA-chain jobs "Upgrading libcrypto3 (3.5.9-r0 -> 3.5.10-r0)" and "Upgrading libssl3 (3.5.9-r0 -> 3.5.10-r0)" (plan-234 § Outcome), so the sentence holds and needs no edit (read here: the sentence stands at `.gitlab-ci.yml:32-33`). Those three jobs cover both pinned images (`unit-tests` and `ca-chain-check-python` run `python:3.12-alpine`, `ca-chain-check-node` the default node image; read here, `.gitlab-ci.yml:136`, `:208`, `:230`). Limits: the fourth job with that line, the tag job `main-develop-drift-gate` (`:375`), runs no MR pipeline and was not observed; it uses the same python image and the same package line as `ca-chain-check-python`, so the same result follows while the Alpine 3.24 index serves 3.5.10. The words were read by the orchestrator from job logs, not by a security review and not by me. Precedent: SEC-T932-03 was fixed by an observation recorded by the orchestrator (v46 § 1.4).

**SEC-T973-03 stays tracked-LOW in AD, narrower.** T978 § 2: "partly fixed ... stays tracked LOW in AD", deadline **2027-03-19** ("a fixed date and must not drift with the review date"). With SEC-T978-02's evidence, the four jobs that install `openssl~=3.5` run the 3.5.10 libraries; what remains is the images' own `libssl3`/`libcrypto3` 3.5.9-r0 in the other jobs, until both digests move to builds with 3.5.10 or later (an Alpine 3.24 rebuild, or Alpine 3.25 with new `nodejs`/`git` pins). Moving the python digest needs the user's `allowed_images` change on the release-gate runner before the next tag. T978 O-5 (the node binary may carry its own bundled OpenSSL) stays **(unverified)**.

**Batch AD keeps its letter, with one id.** Renaming would break the references in plan-234, T978 and this register's history; the letter is a label. AD's due point is a fixed date that no other batch has, so its last id is not merged into another batch.

**SEC-T978-01 and SEC-T978-03 go to Y, not Q.** Both are shipped text that a technical-writer edits: SEC-T978-01 the `GITLAB_PERMISSION_MODE` row of `implementation/PREREQUISITES.md`, the `docs/wiki/mcp-servers.md` line and the `implementation/AGENTS.md` GitLab paragraph; SEC-T978-03 `PREREQUISITES.md` § Required (with devops-engineer for the 3.11 lock target). That is Y's scope ("Shipped text and records", owner technical-writer). Q holds the recurring duties of every release document, owned by release-manager; SEC-T978-01 is a one-time text fix whose deadline is "the next edit of `PREREQUISITES.md`, and at the latest in the next release document (MI for 3.x)" (T978). Its release-document part is carried as checklist item 55 (section 6.2), which makes the latest due point a release condition without putting a one-time id into a recurring batch. Read here: `update_protected_branch` occurs in none of the three files; `PREREQUISITES.md` still says "Python 3.10+" (line 5) and "≥ 3.10" (line 228). Both stay open.

**X's due points.** SEC-T980-01 and SEC-T947-02 c are defense-in-depth residues for "a later round" (T980 § 4, § 6), in the same silent, fail-closed shape, proven on docker, dind and a probe tag; SEC-T980-02 is the wording of the shell-executor mechanism (`.gitlab-ci.yml:81-82`, `CONTRIBUTING.md`). No source sets a trigger or date; I read it as the next edit of the hook line or its comment, or of `scripts/check-git-ca-pin.sh` (my reading, as v43 did for SEC-T934-01, -02). Not a release condition (T980: "tracked debt").

**Fixed ids, each on its review's ruling**: SEC-T973-01, SEC-T973-02 (subject to C2, met: `verify-knowledge-drift` printed `v24.24.0`, plan-234 § Outcome), SEC-T904-01, TL-T962-01 (T978 VERDICT); SEC-T947-01, SEC-T934-01, SEC-T934-02, SEC-T904-03 (T980 § 5, § 6). Read here, beyond the reviews' word: the five observation lines are gone (`ca-file-var` occurs 0 times in `.gitlab-ci.yml`) and the check is at `.gitlab-ci.yml:87`; `scripts/check-git-ca-pin.sh:65-66` refuse `GIT_SSL_VERSION` and `GIT_SSL_CIPHER_LIST`; `.gitlab-ci.yml:47` names `eol_problems_of` as the table's holder. SEC-T934-01's residue (`GIT_SSL_KEY_TYPE` / `GIT_SSL_CERT_TYPE`) was accepted by T980 "as having no security bearing, and no id stays open"; that is a reviewer's ruling on a residue, not a user-accepted risk, and no id is counted for it.

**SEC-T904-03**: its trigger fired in plan-234 (T978 O-1) and the fix landed in plan-235; it is fixed, not carried.

**Carried from v46**: SEC-T959-01 in R (on trigger; its interim comparison binds the next release, item 54 point 2); SEC-T950-01, -02 under the label AC; QA-T818-04 in N (before the next probe tag, item 46).

## 2. v46 ids re-checked

Every v46 `open`, `tracked-LOW` and `accepted` id (116) is covered: 8 changed status, 2 narrowed without a change of status. The v46 `fixed` and `obsolete` ids stay as v46 records them.

### 2.1 v46 `open` (1)

**Unchanged (1)**: K-20 (batch U, A-7). No source in the range records a live client check.

### 2.2 v46 `tracked-LOW` (68)

**Fixed (8)**:

| Id | Finding (short; the reviews are the record) | Fixed by | Basis |
|---|---|---|---|
| SEC-T973-01 | `@zereight/mcp-gitlab@2.2.5` in the range of GHSA-5xhm-p3jx-2fmc | `99364576`: pin `3.1.2`; named-tool review (44 granted names unchanged in meaning, no role gains a tool; 275 to 291 tools); audit after: no known vulnerabilities | T978 § 1, VERDICT; `gitlab-mcp-3-1-2-named-tool-review-v1.md` § 1, § 3; plan-234 Addendum 2 |
| SEC-T973-02 | Node 24.22.3 in CI; stale `PREREQUISITES.md` Node floors | `0078b517`: `node:24-alpine3.24@sha256:0a86784c…` (Node 24.24.0), `unit-tests` `nodejs~=24.24`; floors 22.24.0, 24.24.0, 26.15.0 | T978 § 2, VERDICT; C2 met (`verify-knowledge-drift` printed `v24.24.0`; plan-234 § Outcome) |
| SEC-T904-01 | The checklist's printed `docker run` line could reach the remote host | `cef0898c` (T977): `env -u DOCKER_HOST docker --context <local context> run …`, with `docker context inspect` as the check | T978 § 4, VERDICT |
| TL-T962-01 | The `BRAVE_MCP_ENABLED_TOOLS` refusal in no shipped target file | `cef0898c` (T977): the refusal in `implementation/PREREQUISITES.md` | T978 § 5, VERDICT |
| SEC-T947-01 | The hook guard's allowlist and comment | `2b2be4fe` (T979): one silent fail-closed line; allowlist of shapes; accurate docstring; mutation cases | T980 § 3, § 6 |
| SEC-T934-01 | TLS version and cipher overrides of the fetches not refused | `2b2be4fe`: `check-git-ca-pin.sh` item 8 (`GIT_SSL_VERSION`, `GIT_SSL_CIPHER_LIST`, `http.[<url>.]sslVersion` / `sslCipherList`) | T980 § 5 (residue accepted, no id) |
| SEC-T934-02 | The network-git tripwires overclaimed | `2b2be4fe`: closed-set wording with the named gaps; four plumbing commands and the dashed form | T980 § 5 |
| SEC-T904-03 | The `EOL_TABLE_DATE` comment named the wrong function | `2b2be4fe`: `eol_problems_of` named consistently | T980 § 5; T978 O-1 (trigger fired in plan-234) |

**Narrowed, stay tracked-LOW (2)**: SEC-T973-03 (AD) and SEC-T947-02 (X, part c) (section 1.4).

**Unchanged (58)**, by batch: K 8, L 5, M 12, N 11, P 2, Q 5, R 2, X 1 (SEC-T881-02), F 2, U 5 (U's sixth id is K-20, open), AB 3, AC 2: 8 + 5 + 12 + 11 + 2 + 5 + 2 + 1 + 2 + 5 + 3 + 2 = 58. Check: 8 + 2 + 58 = 68. The section 1.2 search agrees: of the tracked-LOW ids, only those ten and SEC-T881-02, SEC-T925-01 are named in the range.

### 2.3 v46 `accepted` (47)

**Unchanged (47)**, with their v46 qualifiers: SEC-T660-01 and SEC-T665-01 accepted MEDIUM for v13.0.0 only (review 2027-01-28); TD-T697-07 (MEDIUM; not release-shipped; ends 2027-01-29); SEC-T922-03 (accepted LOW residue; reopen condition in section 6.1); the rest as v40 § 2.3 lists them. SEC-T660-01 is named in the refreshed `AGENTS.md` GitLab paragraph as text only. No risk was accepted by the user in the range.

## 3. New ids

| Id | Grade | OWASP | Finding (short; the review is the record) | Status | Batch, due point |
|---|---|---|---|---|---|
| SEC-T978-01 | `SECURITY:LOW` | A01 / A05 (T978) | `GITLAB_PERMISSION_MODE=modify` does not block `update_protected_branch` (new in 3.0.0), which can change a protected branch's access levels; no agent holds it and `GITLAB_FORBIDDEN_NAME` covers it, but sessions without a tool allowlist reach it; the docs say `modify` blocks "teardown tools such as `unprotect_branch`" | tracked-LOW | **Y**; owner technical-writer; one sentence in the `GITLAB_PERMISSION_MODE` row of `implementation/PREREQUISITES.md`, the `docs/wiki/mcp-servers.md` line (and the `implementation/AGENTS.md` paragraph): `modify` does not block `update_protected_branch`, `rebase_merge_request` or `update_file_patch`; keep the token below Maintainer or deny them with `GITLAB_DENIED_TOOLS_REGEX` (syntax unverified). Due **the next edit of `PREREQUISITES.md`, and at the latest the next release document** (its 3.x migration item, § 6.2 item 55) |
| SEC-T978-02 | `SECURITY:LOW` | A06 / A09 (T978) | The header's "every job that runs `apk add 'openssl~=3.5'` gets OpenSSL 3.5.10" was not shown for `libssl3`/`libcrypto3` | **fixed** | — (the MR pipeline's job logs show both libraries upgraded to 3.5.10-r0; section 1.4) |
| SEC-T978-03 | `SECURITY:LOW` | A06 (T978) | `PREREQUISITES.md` still requires "Python 3.10+" (and the checklist compiles locks for 3.10), while the CI's EOL table treats 3.10 as end of life | tracked-LOW | **Y**; owner technical-writer (text) with devops-engineer (locks); a floor of 3.11 after checking the scripts and locks there, or an end-of-life statement; `--python-version 3.11` at the next lock regeneration. **On trigger**: the next edit of `PREREQUISITES.md` § Required or the next lock regeneration. Not a release condition |
| SEC-T980-01 | `SECURITY:LOW` | A02 / A05 (T980) | The silent hook check covers fewer of the clone's trust inputs than `check-git-ca-pin.sh` does for the fetches: (a) a CA key whose URL names a user outranks the host key and the token-free lookup does not see it; (b) `GIT_SSL_NO_VERIFY` or a false `http.[<url>.]sslVerify` | tracked-LOW | **X**; owner devops-engineer; extend the line in the same silent, fail-closed shape (`${GIT_SSL_NO_VERIFY+x}`, a status-aware `sslVerify` lookup, the user-form lookup or a user-URL sweep), with tests and mutants, proven on docker, dind and a probe tag. **On trigger** (my reading, section 1.4) |
| SEC-T980-02 | `SECURITY:LOW` | A05 (T980) | The comment says as fact that a shell executor "writes the runner's key to another file"; only the skipped `--global` write is verified | tracked-LOW | **X**; owner devops-engineer; reword per T980 § 4 or cite the runner source. **On trigger**: the next edit of the hook comment or the `CONTRIBUTING.md` lines (my reading) |

## 4. Decisions since v46

### 4.1 The user's (words verbatim as recorded)

| Date | Words | What the source records | Source |
|---|---|---|---|
| 2026-12-12 | "AD go" | Request that opened plan-234 | plan-234 § User request |
| 2026-12-12 | "Approve (Recommended)" | plan-234 approved (options: "Approve (Recommended)", "Approve, but skip the python image", "Not now") | plan-234 Addendum 1 |
| 2026-12-12 | "3.1.2 (Recommended)" | `@zereight/mcp-gitlab` pinned to 3.1.2, not 2.3.31 | plan-234 Addendum 1 |
| 2026-12-12 | "Refresh the root in this MR (Recommended)" | Root refresh inside MR !765, not a drift-gated exemption | plan-234 Addendum 2 |
| 2026-12-12 | "X go" | Request that opened plan-235, carrying out the decision of 2026-12-08, "Decision: Replace them with one silent check" (plan-222; recorded in v42) | plan-235 § User request, Based on |
| 2026-12-12 | "v47 go" | This register (plan-236: T981) | plan-236 § User request; `task-T981.md` |

I did not verify the words beyond those records. **Risks accepted in the range**: none by the user. T980 accepted SEC-T934-01's `GIT_SSL_KEY_TYPE` / `GIT_SSL_CERT_TYPE` residue as having no security bearing (a reviewer's ruling, no id). The plan approval checkboxes of plan-234 and plan-235 are left for the user; the addenda record the words.

### 4.2 The orchestrator's rulings, and mine

| Item | Decision | By | Source |
|---|---|---|---|
| T978 conditions C1 (both CA-chain jobs), C2 (Node v24.24.0 ran, `unit-tests` green), C3 (suite, drift gates, the five root paths, O-2) | Met before the merge, at `c371d7ff` | the orchestrator | plan-234 § Outcome |
| SEC-T978-02's evidence read from the job logs | Recorded for v47 to rule | the orchestrator | plan-234 § Outcome |
| The silent check's line reproduced in a scratch harness (pass silent; six failing cases exit 1, print nothing) | Recorded | the orchestrator | plan-235 Addendum 1 |
| T979's two deviations from T947 § 6 (the `exit 1` fallback after the AND list; `test -f` beside `test -s`) | Accepted | the orchestrator; T980 § 2.5 calls them corrections | plan-235 Addendum 1; T980 |
| Merge precondition of T980 (green MR pipeline on docker and dind; clean-worktree suite) | Met at `dddc8bf1` | the orchestrator | plan-235 § Outcome; T980 Orchestrator's addendum |
| SEC-T947-02 one id narrowed; SEC-T978-02 fixed; SEC-T973-03 narrower in AD; AD's letter kept; SEC-T978-01, -03 in Y; X's due points | Register's readings | **mine** | section 1.4 |
| Merges, pinned shas, suite counts, pipelines, ledger | As plan-236 § Facts and plans 234, 235 | the orchestrator's record | section 8 |

### 4.3 Differences on the record

Against the orchestrator's expected delta (plan-236):

- **Fixed (8), new (5), accepted unchanged: no difference.**
- **SEC-T947-02: no difference.** One id, tracked-LOW, narrowed to part c; not split (section 1.4).
- **SEC-T978-02: fixed** (the plan left fixed or tracked open). The remediation's reading was done before the merge and shows the upgrade; the header sentence needs no edit. Limit: the tag job `main-develop-drift-gate` was not observed (section 1.4).
- **SEC-T978-01: batch Y, not Q** (the plan suggested Q). Owner technical-writer, shipped text, a one-time fix; its release-document part is new item 55, so its latest due point is still the next release document (section 1.4).
- **SEC-T978-03: batch Y, on trigger** (the plan said "on trigger" without a batch).
- **Batch Y does not end**: it loses its three members and gains SEC-T978-01, -03 (2).
- **Batch AD: letter kept**, scope narrowed to SEC-T973-03's residue (the plan offered rename or keep).
- **Batch X: no difference** in members (SEC-T881-02, SEC-T947-02 c, SEC-T980-01, SEC-T980-02); due points for the new ids are my reading (no source trigger).
- **§ 6.2 item 52**: point 18.2 replaced as the plan says; I record it as a **release condition** (the probe tag runs before the real tag; T980 § 2.7: "Treat the probe tag as the first proof"). The plan did not say.
- **§ 6.2 item 55** (new): as the plan says, plus two points taken from T978: the other tools new in 3.x that `modify` does not block (`rebase_merge_request`, `update_file_patch`, from SEC-T978-01's remediation) and the new engines floor of 3.1.2 (`>=20.0.0`, T978 § 2). Both are additions of mine to the plan's wording.
- **Dates**: the image review date moved to 2026-12-12 (read here: `.gitlab-ci.yml:36`), so `test_ci_hash_pins.py` passes through **2027-04-11** and fails from 2027-04-12 (read here: `MAX_REVIEW_AGE_DAYS = 120`, `+120` days passes, `+121` fails). T978 § 2 says it "would not fail until 2027-04-11"; by the test, 2027-04-11 is the last passing day. SEC-T973-03 keeps 2027-03-19, which no longer coincides with the review date.
- **User actions, the main checkout**: plan-236 says the user's main checkout is current again. The git status of the main checkout given to this session at its start shows `develop` at `bcd67801` with `.vscode/mcp.json` modified and uncommitted (T978 O-3); I did not open that file. Section 7 keeps a note.
- **Totals that follow**: 847 ids; fixed 719, accepted 47, obsolete 16, open 1, tracked-LOW 64; section 5 of 65. The plan stated no totals.
- **Open above LOW**: none, as the plan expected.
- **Ledger**: plan-236 § Facts, "0 active, 773 completed before T981". Read here: 773 `| T` rows in `completed-tasks.md`, one in `active-tasks.md` (T981). Agrees.
- **Pinned shas, pipelines and suite counts** (`1f1410aa`, `15bb9204`, `c371d7ff`, `dddc8bf1`, 3189172724, 3189172525, 3189377444, 3189377043; 3087 to 3090 tests, skipped 13 or 14) are taken from plans 234 to 236 and not traced here.
- **Budgets**: plans 234 and 235 record T976 to T980 over their budgets (T976 about 264k against 150k, T977 about 190k against 80k, T978 about 202k against 100k, T979 about 179k against 150k, T980 about 145k against 100k); noted, not a debt id.

## 5. Open items by LOW batch

Every row is self-contained: scope, ids, owner and trigger are resolved from the register that last stated them (listed in Based on), and the **due point** says when the batch must be done. Sizes and members are v46's, changed only in batches X, Y and AD. Where membership was carried as "as vN § 5", the ids below are the last literal list plus the later "new" entries, and the size agrees at every step; they were not re-checked id by id against every register in between **(unverified beyond the chain)**. "Item N" is a number of the next-release checklist (section 6.2).

Due-point kinds: **release condition** (must be done before the next release is tagged), **release check** (looked at during release preparation, not a condition), **plan and date** (the first plan after a named release, with a last date), **on trigger** (done when the named change happens; no date), **external**, **user**, **on hold**.

| Batch | Scope | Ids | Size | Owner | Due point |
|---|---|---|---:|---|---|
| K | Security runtime (`security-audit` servers) | SEC-T714-02, SEC-T714-04, SEC-T714-06, SEC-T714-08, SEV-T690-02, SEV-T690-04, SEC-T665-07, SEC-T825-01 | 8 | devops-engineer; technical-writer (wiki residual of SEC-T714-06) | **On trigger**: the next change to `implementation/runtime/security/`; SEC-T665-07 on its reopening conditions; SEC-T825-01 at the next lock regeneration. Not a release condition |
| L | CWSO helper scripts in emage.code | SEC-T726-01, SEC-T726-02, SEC-T726-03, TD-T726-01, TD-T726-02 | 5 | devops-engineer | **On trigger**: the next change to the CWSO helper scripts; TD-T726-02 before the next Proxmox setup. Not a release condition |
| M | CWSO repository | SEC-T728-01, SEC-T727-01, SEC-T727-02 (these three first), SEC-T727-03, -04, -05, SEC-T728-02, -03, TD-T728-01, -02, -03, SEC-T696-07 | 12 | devops-engineer (in the CWSO repository; agent branch from CWSO `origin/develop`, MR into CWSO `develop`) | **On trigger**: the next CWSO change; TD-T728-02 adoptable since 2026-11-04; TD-T728-01 in the next CWSO release notes; SEC-T696-07 (b) before untrusted modules are accepted. Not an emage.code release condition |
| N | Release and maintainer tooling (`publish-release.py`, `verify-release-docs.py`, `dry-run-publish-release.py`, `sync-wiki.py`, CI locks, the npm step) | SEC-T730-03, -04, -06, SEC-T731-03, -04, -05, SEC-T732-01, -02, TD-T808-01, QA-T818-04, TL-T970-03 | 11 | devops-engineer | **On trigger**: the next fixing round of the release tooling (no source binds it to a release); TD-T808-01 at the next version of the Brave record at the latest; TL-T970-03 at the next change of `scripts/dry-run-publish-release.py` or `scripts/sync-wiki.py` (split `run_dry_run`, reduce `upsert_page`'s parameters); **QA-T818-04 before the next probe tag** (item 46: until fixed, a probe tag is deleted on the remote and locally) |
| P | Upstream report to the Brave project | SEC-T702-08 (issue #377, filed by the user 2026-11-19), SEC-T925-01 | 2 | upstream (the Brave project) for the fix; devops-engineer for the pin bump that carries it (`docs/wiki/mcp-pin-bump-checklist.md`) | **External**: closes when a Brave release with the fix is published and pinned (#377 open, PR #382 unmerged, T963); **release check** at each Brave pin bump and at next-release preparation; SEC-T925-01 also before `brave_answers` is ever enabled |
| Q | Next release document and its gate rulings | TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01 | 5 | release-manager; the orchestrator routes | **Release condition**: each release's preparation (the next release document). Carried out for v13.0.0; recurs |
| R | Release-gate text, third round | SEC-T693-07, SEC-T959-01 | 2 | the orchestrator routes each; for SEC-T959-01 a superseding record by solution-architect that the user accepts, then backend-developer or technical-writer to apply and re-pin, and a Security Engineer review | **On trigger**; the route precondition is **met** (plan-229 § Routes). SEC-T693-07: no text fix; it closes only if an enforced control is built (plan-133; nothing proposes one). SEC-T959-01: at the next edit of `validation-gates` § Verdict Rules, through a superseding record (T959 candidate wording); until then its **interim comparison is a release condition** (item 54 point 2; met for v13.0.0). The id itself is not a release condition |
| V | Release gate, fourth round. **Ended** (plan-227) | none | 0 | devops-engineer | **Release condition met** (item 52) |
| X | The CI pin tests, the git fetch environment and the clone's CA file | SEC-T881-02, SEC-T947-02 (part c only), **new:** SEC-T980-01, SEC-T980-02. **Left (fixed):** SEC-T934-01, SEC-T934-02, SEC-T947-01 | 4 | devops-engineer | SEC-T881-02: **on hold** (the user, 2026-11-21, "Keep the lock (Recommended)"; waits for item 17, the next full regeneration). SEC-T947-02 c, SEC-T980-01: **on trigger**, a later round in the silent, fail-closed shape (T980 § 4, § 6), read here as the next edit of the `.gitlab-ci.yml` hook line or of `scripts/check-git-ca-pin.sh` (my reading); SEC-T947-02 c: confirm the helper's working directory from gitlab-runner source, or add a silent sweep of `"${CI_PROJECT_DIR:?}/.git/config"`. SEC-T980-02: **on trigger**, the next edit of the hook comment or its `CONTRIBUTING.md` lines (my reading). Not a release condition (T980) |
| Y | Shipped text and records | **new:** SEC-T978-01, SEC-T978-03. **Left (fixed):** SEC-T904-01, SEC-T904-03, TL-T962-01 | 2 | technical-writer; devops-engineer with it for SEC-T978-03's lock target | **On trigger**: SEC-T978-01 at the next edit of `implementation/PREREQUISITES.md`, and **at the latest the next release document** (item 55, a release condition); SEC-T978-03 at the next edit of `PREREQUISITES.md` § Required or the next lock regeneration (not a release condition) |
| AD | CI image digests to OpenSSL 3.5.10 (the residue of the AD bumps) | SEC-T973-03 (partly fixed). **Left (fixed):** SEC-T973-01, SEC-T973-02 | 1 | devops-engineer (a Security Engineer review of the bump; items 19, 35, 50 apply; the python move also needs the user's `allowed_images` change, section 7) | **Plan and date**: both digests to builds whose own `libssl3`/`libcrypto3` is 3.5.10 or later (an Alpine 3.24 rebuild, or Alpine 3.25 with new `nodejs`/`git` pins), **no later than 2027-03-19** (a fixed date; it does not move with `ci_images_reviewed_on`, T978 § 2). Not a release condition on any source |
| F | PoC scanner | SEC-011, SEC-T674-06 | 2 | backend-developer; devops-engineer | **On trigger**: the next PoC-scanner change. Not a release condition |
| U | Live checks and user | K-20 (open), SEC-T658-02, TD-T697-03, SEC-T694-10, SEC-T694-12, SEC-T695-06 | 6 | the user or an authorised live session | **User**: user actions A-2, A-7, A-11, A-15 (K-20 keeps the refused-call, launch and refused-read checks). No date; optional per v42 § 7 |
| AB | Opencode permission, third round: the generator's permission maps and their evidence runs | SEC-T856-02, SEC-T867-03, TL-T876-02 | 3 | devops-engineer (generator, tests and docs; the orchestrator assigns) | **On trigger**: the next change to the Opencode permission generator or its docs, or the next `mcp-agent-denials-evidence` run, whichever comes first; **release check** at next-release preparation (item 49) |
| AC | Installer source-scan tests. **Closed as an effort; maintenance only** (plan-225, "Close batch AC") | SEC-T950-01, SEC-T950-02 | 2 | devops-engineer | **On trigger** (ordinary maintenance, no round 4): the next edit of the scan helpers in `tests/functional/test_install_removed_platform_v11.py` or of `scripts/install.sh`'s notice functions, call sites or `.pi`/`.gemini` lines. A full-file pin of `install.sh` is not planned (T950 § 4). Not a release condition |

Total 8 + 5 + 12 + 11 + 2 + 5 + 2 + 0 + 4 + 2 + 1 + 2 + 6 + 3 + 2 = **65** = 64 tracked-LOW + 1 open (K-20). Against v46's 69: - 8 fixed (X 3, Y 3, AD 2) + 4 new (X 2, Y 2). **No open item carries a grade above LOW** on any scale; K-20 and TD-T808-01 have no reviewer's grade.

**By due point**: release conditions before the next release: **Q** (5), **R's SEC-T959-01 interim comparison** (item 54 point 2; the id itself is on trigger) and **Y's SEC-T978-01 at the latest** (item 55); plan and date: **AD** (SEC-T973-03 by 2027-03-19); release checks: P, AB; before the next probe tag: N's QA-T818-04; on hold: X's SEC-T881-02; user: U; the rest on trigger.

**Rows changed against v46: X** (5 to 4), **Y** (3 to 2; new members, new due points), **AD** (3 to 1; scope and due point narrowed). No other row changes.

## 6. Accepted risks, next release and dates

### 6.1 Accepted risks

As v46 § 6.1, unchanged: **SEC-T660-01 and SEC-T665-01 are accepted by the user for v13.0.0 only** ("Accept for v13.0.0 (Recommended)", each, 2026-12-10; plan-232 Addendum 9); review **2027-01-28** (ADR-015; the token renewal); each returns at the next release that ships it, to be fixed or accepted again (item 43), with ADR-017's record (item 54). The GitLab pin bump to 3.1.2 does not change either finding: a shell holding the token can still call the API (T978, SEC-T978-01 "Impact"). TD-T697-07 stays accepted, not release-shipped, ending **2027-01-29**. **SEC-T922-03** stays accepted LOW residue with v37's reopen condition (a reading of the runner source showing that the runner's own job-token calls trust only the CA file); the silent check concerns the clone, not those calls, so the condition is not met. No risk was accepted by the user in the range.

### 6.2 Next release checklist (the release after v13.0.0)

v46 § 6.2 stands with its numbers and text (38 numbers, 37 live, 53 closed; item 52 reduced to point 18.2, item 54 to points 1 and 2). Changes:

- **Item 52, point 18.2: replaced.** The silent fail-closed check is in place (plan-235, `bcd67801`; read here at `.gitlab-ci.yml:87`; the five observation lines are gone), so point 18.2's plan is done. New text: **the next probe tag is the first run of the silent CA check on the release-gate runner** (runner #59129270). The five words read there on 2026-12-10 covered the CA variable, the non-empty file, the resolved key for the server URL and `GIT_SSL_CAINFO` unset; `GIT_SSL_CAPATH` and the project-URL lookup were never observed there (T980 § 2.7; plan-235 § The release-gate runner). Read the probe pipeline: all three tag jobs on runner #59129270 pass the hook and reach "Fetching changes". If the check fails there, the probe fails closed and nothing is published; bring the cause back to the orchestrator and the user before the real tag (availability only, T980 § 2.7). A **release condition**, met by the probe tag that release preparation runs before the real tag (with the user's approval at that moment). The five words can no longer be read; SEC-T932-03 stays fixed (v46).
- **Item 55 (new): GitLab MCP 3.x migration item** in the next release document (T978 Recommendation 3; plan-234 § Outcome, "For the next release document"). Points:
  1. `@zereight/mcp-gitlab` 3.0.0 removed `GITLAB_READ_ONLY_MODE`, `GITLAB_ALLOWED_GROUPS`, `USE_GITLAB_WIKI`, `USE_MILESTONE` and `USE_PIPELINE` and their flags; an active removed setting in a user's own `gitlab` entry stops the server from starting. Name the replacements (`implementation/PREREQUISITES.md` "Removed in 3.0.0", read here at line 203). The generated entry sets none of them.
  2. SEC-T978-01's note: `GITLAB_PERMISSION_MODE=modify` does not block `update_protected_branch`, `rebase_merge_request` or `update_file_patch` (new in 3.x); keep the token below Maintainer, or deny them with `GITLAB_DENIED_TOOLS_REGEX` (syntax unverified). SEC-T978-01's text fix in `PREREQUISITES.md` is due by then at the latest (batch Y).
  3. My addition: 3.1.2 declares Node `>=20.0.0` (2.2.5: `>=18.17.0`; T978 § 2), and `PREREQUISITES.md` now gives the Node floors 22.24.0, 24.24.0, 26.15.0; a user on an older Node needs to move.
  A **release condition** (the release document's migration items are reviewed at the gate; TL-T780-09, batch Q).
- **Items 19, 35 and 50: met for the AD bumps; repeat at the release commit as their text says.** Item 19: the node digest moved by the checklist § 3 method (registry API only, no docker), and C2 showed Node v24.24.0 running (T978 § 2; plan-234 § Outcome). Item 35: both CA-chain jobs passed on MR pipeline 3189172724 at `c371d7ff` ("0 of 19; controls validating: 1 of 1", `RESULT: PASS`, `--ca-release` in both; plan-234 § Outcome); they must pass again on the release commit. Item 50: 3.1.2 was 8 days old at the bump and needed no young-pin exception (named-tool review § 1); re-run `age` at the release. A later python digest move (SEC-T973-03) triggers items 19 and 35 again and needs the user's `allowed_images` change before the tag (section 7).
- **Item 43**: unchanged: SEC-T660-01 and SEC-T665-01 are accepted for v13.0.0 only; the next release needs a fix or a new acceptance, with a Security Engineer's dated statement made for that release first. If tagged after **2027-01-28**, the question must state that the review date passed and carry a new deadline still ahead.
- **Item 46**: QA-T818-04 is still open; the probe tag of item 52 is deleted on the remote (the user) and locally.
- **Behaviour change in the range** (for the release notes): the GitLab server 3.1.2 (item 55), the Node floors and the `BRAVE_MCP_ENABLED_TOOLS` refusal in `PREREQUISITES.md` (shipped text), the silent CA check (CI only; no user-facing change). Not a new item beyond 55.
- All other items: as v46.

Count: **39 numbers** (38 carried + item 55), of which **38 live** (53 closed); item 52 reduced to the new point 18.2, item 54 to points 1 and 2.

### 6.3 Dates

As v46 § 6.3; today is 2026-12-12.

- **Passed**: as v46.
- **Future**: **2027-01-28** GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review; **2027-01-29** end of TD-T697-07; **2027-03-19** last day for SEC-T973-03 (batch AD; a fixed date); **2027-04-11** the last passing day of `test_ci_hash_pins.py` on the image review date, **2027-04-12** that test fails (`ci_images_reviewed_on: 2026-12-12`, read here at `.gitlab-ci.yml:36`; was 2026-11-19 and 2027-03-19/-20 in v46); **2027-11-30** the `WIKI_TOKEN` expires (renew before then with the same role, Planner, as `docs/wiki/README.md` documents).

## 7. User actions

v46 § 7 stands, with these changes:

- **Done**: the plan-234 answers ("AD go", "Approve (Recommended)", "3.1.2 (Recommended)", "Refresh the root in this MR (Recommended)"), "X go" for plan-235, and "v47 go" for this register (section 4.1).
- **No runner action from AD**: the python digest did not move, so the release-gate runner's `allowed_images` needs no change now (plan-234 § Outcome). **Conditional**: when SEC-T973-03's python digest moves (by 2027-03-19), the user changes `allowed_images` on the release-gate runner before the next tag, or the three tag jobs fail closed (checklist § 3).
- **Main checkout**: current with develop (`bcd67801`) per plan-236 and this session's start state, which also shows `.vscode/mcp.json` modified and uncommitted (T978 O-3; not opened here). Optional: if that local edit is the user's own `gitlab` entry, check that it does not keep the old 2.2.5 pin or an active removed 3.x setting (item 55 point 1); nothing should stash or overwrite it without the user.
- **Housekeeping, optional**: the stale local tag `v11.0.0-gate.1` (read here: `git tag -l '*gate*'` lists only it), as v46.
- **Before 2027-01-28**: the GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review (ADR-015); any release after that date needs the user's new decision on both (item 43).
- **SEC-T881-02 on hold** (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Optional: the scratch-project test job** (A-21), **K-20 / A-7** (the one-time live client checks, open), **the CI/CD variable check** (SEC-T751-05; item 52 point 7), the runner patching rule (item 44) and removing `/tmp/evidence-run`: as v46.

**Questions the user may rule on:** none open on the record. Each further step (batch AD's residue, batch X's later round, batch Y's text, the next release) needs the user's word, which is a go, not an open question.

## 8. Method, limits and validation

- **Carried statuses**: v46's rows and lists, plus the sources in Based on. Plans 234 to 236 are the only sources for the merges (!765, !766), the pinned shas, the suite counts (3087 to 3090 tests, skipped 13 or 14, explained by `CWSO_JWT_SECRET` not being in the orchestrator's shell; plan-236 § Facts) and the pipelines. No network call was made; no job log was read.
- **The search for changes**: every id-like token was extracted from the 1416 lines added in `b1ee7412..bcd67801` (the 2 lines of the two `.vscode/mcp.json` files left out) and set against the text of registers v1 to v46 (word match); the result is section 1.2 (39 distinct tokens: 6 in no register, of which 5 new debt ids; 3 non-debt tokens in registers; 30 debt ids in registers, of which 8 change status and 2 narrow).
- **Read here, beyond the sources' word**: the hook line and the absence of the five observation lines; `check-git-ca-pin.sh:65-66`; the `eol_problems_of` naming; the `openssl~=3.5` lines and job images in `.gitlab-ci.yml`; `update_protected_branch` absent from the three SEC-T978-01 files; "Python 3.10+" in `PREREQUISITES.md`; the "Removed in 3.0.0" paragraph; the image review date and the 120-day rule in the test; the drift baseline's empty list; the ledger counts; the local gate tags; `SEC-T667-04b` at `b1ee7412`.
- **Section 5**: carried from v46 § 5 (self-contained); rows X, Y, AD changed, totals changed.
- **Counting**: 5 ids new (4 tracked-LOW, 1 fixed); 8 status changes (tracked-LOW to fixed); 2 narrowed, still tracked-LOW; section 5 has 65 ids.
- **Still unverified**:
  - Carried from v46 § 8.
  - The job-log lines for SEC-T978-02, C1 and C2 and the silent check's run before "Fetching changes" are taken from plans 234 and 235 and the T980 addendum; `main-develop-drift-gate`'s `apk` result was not observed by anyone.
  - The named-tool review's results (44 names, 291 tools) and the registry facts of the node image are T976's readings (T978 did not re-hash the image).
  - T978 O-5 (the node binary's bundled OpenSSL).
- **Not run here**: the suite, the pipelines, the release gate, `--print-drift`, any audit, the scratch harness of plan-235 Addendum 1.
- **Validators run before commit**: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*'` (exit codes in the T981 report).

## 9. Review mode and references

- Read-only review; no source modified. Reviewed by: Tech Lead.
- Inputs:
  - `tracked-debt-register-v46.md` (§ 5 carried); registers v1 to v46 (the token search, by grep; v42 for item 52 point 18; v13 and v40 for the accepted list); `plan-236-tracked-debt-register-v47.md`; `plan-234-batch-ad-image-and-pin-bumps.md`; `plan-235-batch-x-silent-ca-check.md`; `security-review-t978-batch-ad-v1.md`; `security-review-t980-batch-x-silent-check-v1.md`; `gitlab-mcp-3-1-2-named-tool-review-v1.md`;
  - `git diff --shortstat`, `--name-only` and `-U0` of `b1ee7412..bcd67801`; `git log --first-parent b1ee7412..bcd67801`; `git show b1ee7412:tests/_baselines/gitlab-mcp-tool-names.json`; `git tag -l '*gate*'`.
- Decision IDs: ADR-011, ADR-015, ADR-017.
