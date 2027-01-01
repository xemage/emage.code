> Immutable once produced; a revision is `security-review-t1029-tracked-debt-v2.md`.

# Security review of the debt file after v14.0.0 (T1029)

**Date:** 2027-01-01
**Reviewed change:** `docs/tracked-debt.md` in commit `a99fcb0a` (T1028), branch `docs/plan-242-installer-batch`
**Based on:** `docs/tasks/task-T1029.md`; `docs/plans/plan-242-installer-own-files.md`; `docs/plans/plan-241-release-v14.md` (Addenda 1 to 13, Outcome); `docs/releases/v14.0.0.md`; `docs/artifacts/tech-lead-release-v14-v1.md`; `docs/artifacts/independent-check-t1022-v1.md`; `docs/artifacts/security-review-t1021-release-v14-v2.md`; `docs/wiki/mcp-pin-bump-checklist.md` sections 4 and 5; `.gitlab-ci.yml`; `CONTRIBUTING.md`

I read files and ran nothing. "Supported" means that the named record says it. I did not open the pipelines or job logs themselves.

## Answer

**CONDITIONAL_PASS.** The change may be merged when the texts of section 3 are in. No mark "met" or "ended" has to be taken back. Five findings are open, all `SECURITY:LOW`.

| Question | Answer |
|---|---|
| 1. Are the marks true? | Yes as results. Row 52.18 and three rows of batch Q need better evidence (SEC-T1029-03, -04) |
| 2. May 52.18 end, and the probe tag with it? | The row may end. The probe tag needs a rule of its own (SEC-T1029-01) |
| 3. Is something lost in 55, 56 and 58? | Not in 55 and 56. One duty of 58 (SEC-T1029-02) |
| 4. Do the accepted risks change? | No |
| 5. Were rows missed? | Items 49 and 51 and one closed row. Items 43 and 44 need a sentence (SEC-T1029-05) |

## 1. Each mark against its source

| Row | Result |
|---|---|
| 43 | Supported. The tag is of 2026-12-31, and the limit was 2027-01-27. The questions, the answers and T1016, version 2, are as named. The review on 2027-01-28 is still to do, and the row should say so |
| 44 | Supported by Addendum 12, the Outcome and checklist section 5 |
| 46 | Supported by Addendum 12 and the Outcome |
| 52.18 | The end is supported. Two statements about it are wrong (SEC-T1029-04) |
| 54.1, 54.2 | Supported by Addendum 13. The comparison was made before the merge and covers id, grade and question date for each finding. The Gate Inputs of the verdict name the cited section and the review |
| 55.1, 55.2 | Supported by MI-2: the five old settings with their replacements, the three tools, the role below Maintainer and the deny line |
| 55.3 | Supported by MI-4 and the versions under Install |
| 56 | Supported by MI-1, Opencode and `supabase` included |
| 57, 59 | Supported. The questions of Addendum 3 name the readers on all six clients |
| 58 | Supported by MI-3, MI-5, MI-9 and K-20 |
| SEC-T735-08, TL-T821-01 | Supported |
| TD-T723-01, SEC-T735-09, TL-T780-09 | Carried out, but the named source is too old (SEC-T1029-03) |
| SEC-T1024-03 | Supported by the Outcome. The grade stays LOW |
| User actions: probe tag, runner patching | Supported |

**Accepted risks.** The words "(it was: 2026-12-31)" record a fact. They change no limit, date, grade or scope. Both acceptances still cover v14.0.0 only, and the review on 2027-01-28 stays. The change adds no acceptance.

## 2. Findings

### SEC-T1029-01. The probe tag leaves the release conditions, and nothing takes its place

- **Severity:** SECURITY:LOW. **Category:** OWASP A08
- **Location:** `docs/tracked-debt.md:114`, `:197`
- **What is wrong:** the old summary named the probe tag as a release condition. The new one does not. No other rule in the checklist or in `CONTRIBUTING.md` says when a probe tag is needed.
- **Why the row may end:** it asked for the first run of the silent check on the release runner. Both parts of that are done.
- **Why a rule must stay:** only a tag pipeline runs the three tag jobs on the release runner. After a change of the runner, of the image or of these jobs, the real tag would be the first test. The next changes are already known: runc 1.5.4 and containerd 2.4.4, and the move of the Python image by 2027-03-19.
- **Why LOW:** the jobs fail closed, so nothing wrong is published. The cost is a public tag without a release.
- **Fix:** T-1 and T-2.

### SEC-T1029-02. A duty that recurs stands only in a row that ends

- **Severity:** SECURITY:LOW. **Category:** OWASP A04
- **Location:** `docs/tracked-debt.md:211`, `:79`
- **What is wrong:** row 58 is marked as ended and also says what recurs. By rule 2 the row may go after the next release. Then nothing says any more that a release document calls neither Codex nor Antigravity verified while TD-T1009-01 is open.
- **Impact:** users could trust limits that nobody has seen at work.
- **Fix:** T-3 and T-4. The duty stays a release condition.

The other rows lose nothing. What 55 and 56 say to users stays in the published release document, in `implementation/PREREQUISITES.md` and in `docs/wiki/mcp-servers.md`.

### SEC-T1029-03. Three rows of batch Q name a check of an older text

- **Severity:** SECURITY:LOW. **Category:** OWASP A09
- **Location:** `docs/tracked-debt.md:63`, `:65`, `:66`
- **What is wrong:** the tech lead's report is of 2026-12-23, on `6c333609`. After it, T1026 moved the lines of `scripts/install.sh`, and the Migration Guide changed.
  - TD-T723-01: the report names `:200` and `:1397`. The published document names `:205` and `:1443`. The independent check confirmed the final eight numbers.
  - SEC-T735-09 is about changes after the independent check. Only Addendum 13 can show that.
  - TL-T780-09 points to "item 55", which has ended. The duty covers every migration item.
- **Fix:** T-5.

### SEC-T1029-04. Row 52.18 says two things about the check that are not right

- **Severity:** SECURITY:LOW. **Category:** OWASP A09
- **Location:** `docs/tracked-debt.md:203`
- **"`release` passed ... the check of the CA chains":** `release` runs only `check-ca-chains.sh --ca-release`, which checks the age of the CA package (`.gitlab-ci.yml:426`). The chains are checked in `main-develop-drift-gate` (`:376` to `:381`). The Outcome of plan-241 has the same words.
- **"`GIT_SSL_CAPATH` and the project-URL lookup were still not observed there":** the silent check passes only if the lookup for the project's URL gives the runner's CA file and `GIT_SSL_CAPATH` is not set (`.gitlab-ci.yml:87`). So the jobs that passed show both.
- **Fix:** T-6.

### SEC-T1029-05. Rows that v14.0.0 met or changed and that do not say so

- **Severity:** SECURITY:LOW. **Category:** OWASP A09
- **Item 51:** the introduction says that it ended before v14.0.0. It asked the next release document to drop K-43 and give the reason. The document of v14.0.0 does this under "Closed since v13.0.0".
- **Item 49:** the Opencode part of the same questions as items 57 and 59. It has no mark.
- **Closed row SEC-T978-01 (`:256`):** it still calls item 55.2 a release condition.
- **Item 43:** "met" could be read as if the review on 2027-01-28 were done.
- **Item 44:** it does not name the lock of the runner, and no row says that the advisories are read again on the day of the tag. Both were conditions of T1021.
- **Fix:** T-7 to T-11.

The other rows without a mark are covered by the sentence that they were not read again. T-7 adds that they stay in force.

## 3. Replacement texts

**T-1. `:114`, By due point.** Two replacements. Old:

```text
, and the patched and locked release runner of item 44 (before the first tag, the probe tag included). Items 52.18, 55, 56 and 58 ended with v14.0.0;
```

New:

```text
, the patched and locked release runner of item 44 (before the first tag, the probe tag included), a probe tag when item 46 asks for one, and what TD-T1009-01 asks of the release document while it is open. Items 51, 52.18, 55, 56 and 58 ended with v14.0.0;
```

Old:

```text
release checks: batches P and AB, TD-T1009-01, SEC-T1015-02 and SEC-T1024-03;
```

New:

```text
release checks: batches P and AB, SEC-T1015-02 and SEC-T1024-03;
```

**T-2. Item 46,** insert before "**v14.0.0: met.**":

```text
**When a probe tag is needed (a release condition, T1029):** if something that only a tag pipeline runs has changed since the last tag pipeline in which all three tag jobs succeeded (for v14.0.0: 3268755735). That is a tag job, the `default:` block or its hook in `.gitlab-ci.yml`, the image digest of the tag jobs, a script that they call, or the release runner, its `config.toml` or its host. The probe tag then runs after the change and before the real tag, with the user's approval at that moment, and both gate jobs must reach "Fetching changes" on runner #59129270. Without such a change no probe tag is needed.
```

**T-3. Item 58,** in place of "What recurs: while TD-T1009-01 is open, a release document calls neither client verified.":

```text
What recurs is now in the row TD-T1009-01.
```

**T-4. Row TD-T1009-01,** in the column "Due", in place of "Release check at next-release preparation: the release document says what was observed and what was not":

```text
Release condition while this item is open (from item 58): the release document says what was observed in a running client and what was not, and calls neither client verified
```

**T-5. Batch Q,** in the column "Due" of each row, in place of the part from "Carried out" to "recurs":

| Row | New text |
|---|---|
| TD-T723-01 | ``Carried out for v13.0.0 and v14.0.0 (the eight lines in MI-12, confirmed after T1026 in `independent-check-t1022-v1.md`); recurs`` |
| SEC-T735-08 | ``Carried out for v13.0.0 and v14.0.0 (`tech-lead-release-v14-v1.md` § 6, plan-241 Addendum 3); recurs`` |
| SEC-T735-09 | ``Carried out for v13.0.0 and v14.0.0 (no such sentence was left, `tech-lead-release-v14-v1.md` § 6; what changed after the check: plan-241 Addendum 13); recurs`` |
| TL-T780-09 | ``Carried out for v13.0.0 and v14.0.0 (`tech-lead-release-v14-v1.md` § 4 and, for the final text, `independent-check-t1022-v1.md`); recurs`` |
| TL-T821-01 | ``Carried out for v13.0.0 and v14.0.0 (K-16 and the Conditions of the verdict); recurs`` |

In the row TL-T780-09 also replace "(the migration items of the next release document, item 55)" by:

```text
(every item of the Migration Guide in the next release document)
```

In item 55.1 replace "checked by hand (`tech-lead-release-v14-v1.md` § 4)" by:

```text
checked by hand (`tech-lead-release-v14-v1.md` § 4; the final text: `independent-check-t1022-v1.md`)
```

**T-6. Item 52.18,** in place of the part from "`release` (job 19443313969)" to the end of that column:

```text
`release` (job 19443313969) passed the silent check of the CA file and the check of the CA package (`--ca-release`) before it published (pipeline 3268755735, plan-241 Outcome); the CA chains are checked in `main-develop-drift-gate`. All jobs ran on runner #59129270. The silent check passes only if the lookup for the project's URL gives the runner's CA file and `GIT_SSL_CAPATH` is not set, so these runs show both. When a later release needs a probe tag is in item 46.
```

**T-7. Introduction of the checklist (`:164`).** Old:

```text
Items 52.18, 55.1 to 55.3, 56 and 58 ended with v14.0.0 and keep their rows until the next release is published; item 51 ended before it. Rows without a note on v14.0.0 were not re-read when this was written (T1028).
```

New:

```text
Items 51, 52.18, 55.1 to 55.3, 56 and 58 ended with v14.0.0 and keep their rows until the next release is published. Rows without a note on v14.0.0 were not re-read when this was written (T1028); they stay in force.
```

**T-8. Item 51,** at the end of the column "What must be true":

```text
**Ended on 2026-12-31, met by v14.0.0:** its release document names K-43 under "Closed since v13.0.0", with the removal as the reason.
```

**T-9. Item 49,** at the end of the column "What must be true":

```text
**v14.0.0: met:** the question for SEC-T660-01 in plan-241 Addendum 3 names these readers on Opencode. **Recurs** with item 43; read the scope again first.
```

**T-10. Closed row SEC-T978-01,** in place of "The repeat in the next release document stays a release condition (item 55.2)":

```text
The repeat in the next release document (item 55.2) was met by v14.0.0 (MI-2)
```

**T-11. Items 43 and 44.** Item 43, at the end of the column "What must be true":

```text
The review on 2027-01-28 is still to do, with or without a release.
```

Item 44, in place of "**Recurs.** At the next update":

```text
**Recurs,** together with the check that the runner is locked to this project (checklist § 4). On the day of the tag the advisories are read once more. At the next update
```

## 4. Security requirements for ADR-020 (plan-242, part C, option 1)

Option 1 is the better choice for security too. ADR-020 must hold these points. I read the plan, `scripts/install-owned-tree.py`, parts of `scripts/install.sh` and three of the generated manifests. This is not a full review.

1. **"Listed in the manifest" does not prove "ours".**
   - Our manifests list `commands/prepare-release.md` and `prompts/prepare-release.prompt.md` in every project, although the installer removes these files there. By the plan's rule a `prepare-release` of the user would count as ours and be deleted.
   - So content decides before a file is deleted: compare it with the checksums of the versions that we shipped. The list of these checksums lies in our repository, not in the project.
2. **The first update names files too.** One general sentence is not enough to close SEC-T1026-04, because every existing project goes through this first update. Each listed file that differs from every version we shipped is named before it is replaced, above all an agent file whose tool list the user has shortened.
3. **Old files of ours do not stay unnoticed.** A file that we no longer ship and that matches a shipped checksum is removed. This also holds if the newest manifest no longer lists it, for example after a plain run over an older release. If the user changed it, it stays and is named as a file that the assistant still reads.
4. **Record and manifest are untrusted input.**
   - Every path must be in a fixed list of our folders for each tree.
   - The manifests contain paths such as `../.mcp.json` and `../.clinerules/...`. Do not loosen the path check for them. Map `.clinerules/` explicitly, and never treat a merged MCP configuration as a file that we may replace or delete.
   - A broken record stops the run. It never falls back to the manifest.
5. **Files of the user are never touched, recorded or printed.** This holds for `.claude/settings*.json`, `workflows/`, `CODEOWNERS` and every other name that the installer keeps today, even if a record or manifest names them. Messages hold names only, without control characters.
6. **No write through a link,** and every write in one step. Everything that can stop the run is checked for all selected platforms before the first write, also for MCP files, `AGENTS.md` and `CLAUDE.md`.
7. **Closed stays closed.** Existing folders keep their mode. A replaced file is not more readable than before. Today `atomic_write` gives it the mode of our source file, so a file with mode 0600 would become readable for others. Saved copies are not more readable than the original.
8. **Going back and forward again is safe.** An older installer does not know the record: with `--update` it deletes it, and with a plain run it leaves it out of date. The next new run must not delete a file of the user in either case. This needs a test for each.
9. **A stopped run is a visible failure.** It ends with an error and says that the old versions are still in place, because a file in the way also holds back security updates.

Tests needed for the security side: a manipulated record and manifest, an own `prepare-release`, a shortened tool list at the first update, a link in each folder, closed modes, and the way back to v14.0.0 and forward again.

## 5. Notes without a grade

- **QA-T818-04** is due "before the next probe tag" and is not in plan-242. Until it is fixed, the way around it in item 46 holds.
- **The optional job `main-develop-drift-check`** fails between the merge and the tag. Checkpoint 050 says to read it before the merge into `main`. The debt file does not. A short row would keep this.
- **The Outcome of plan-241** has the same wrong words on the CA chains as row 52.18. Row 52.18 with T-6 is the correction; the closed plan can stay.

## 6. What I did not check

- The pipelines, job logs, GitLab's settings and the runner. I compared with the records in plan-241 and the checklist.
- The commit itself and the rest of its changes. I read the diff that the orchestrator saved and the file in the worktree.
- Advisories. None of the marks needs a new reading today.
- I did not open `tests/golden/held-out/`, secrets, `.env` files or the user's settings.

## Compliance checklist

- [x] OWASP Top 10 reviewed, as far as a change of one document touches it
- [x] Authentication: unchanged
- [x] Authorization: the two accepted findings keep limit, date, grade and scope
- [x] Input validation: no code changed; requirements for ADR-020 in section 4
- [x] Secrets management: the change holds no secret and no private detail
- [x] Dependencies: none changed
- [x] Security headers: not applicable
- [x] Logging: the evidence in the rows was checked; corrections in section 3

## Gate Verdict: Security

**Gate:** security
**Executor:** security-engineer
**Date:** 2027-01-01
**Target:** `docs/tracked-debt.md` in commit `a99fcb0a` (T1028)

### Verdict: CONDITIONAL_PASS

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| SEC-T1029-01 | SECURITY:LOW | security | The probe tag leaves the release conditions without a rule in its place | T-1, T-2 |
| SEC-T1029-02 | SECURITY:LOW | security | A duty that recurs stands only in row 58, which ends | T-1, T-3, T-4 |
| SEC-T1029-03 | SECURITY:LOW | security | Three rows of batch Q name a check of an older text | T-5 |
| SEC-T1029-04 | SECURITY:LOW | security | Row 52.18 has two wrong statements about the check | T-6 |
| SEC-T1029-05 | SECURITY:LOW | security | Items 49 and 51 and a closed row were missed; 43 and 44 are not complete | T-7 to T-11 |

### Conditions (if CONDITIONAL_PASS)

- [ ] The texts T-1 to T-11 are in `docs/tracked-debt.md`. Owner: orchestrator. Due: before the merge of part A

If the texts are taken over word for word, no second review is needed. Any other change of these rows comes back to me.

### Summary

What v14.0.0 met is marked correctly, and the accepted risks are unchanged. The texts keep two duties that would otherwise be lost and correct the evidence.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 5 | 0 | 5 |

SEC-T660-01, SEC-T665-01 and TD-T697-07 are accepted by the user and not counted. This change does not touch their terms.

### Justification

No CRITICAL, HIGH or MEDIUM finding. The change breaches no Immutable Security Constraint and weakens no control that the security guidelines require. It is not a PASS, because two duties would be lost if the change were merged as it is (SEC-T1029-01, SEC-T1029-02).

### Conditions

- SEC-T1029-01 to SEC-T1029-05: owner=@orchestrator, remediation=the texts T-1 to T-11, deadline=before the merge of part A of plan-242

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 0 |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 1 (SEC-T1029-02) |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes | 0 |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes | 1 (SEC-T1029-01) |
| A09: Logging & Monitoring | Yes | 3 (SEC-T1029-03, -04, -05) |
| A10: SSRF | Yes | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=security-review-t1029-tracked-debt-v1.md | target=docs/tracked-debt.md@a99fcb0a | date=2027-01-01
