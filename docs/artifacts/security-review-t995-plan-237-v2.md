# Security Review T995: re-check of the second version (v2)

**Based on:**
- `docs/artifacts/security-review-t995-plan-237-v1.md`
- Commit `d54f99fb450f9b509dc783a55bea284f7d849320`, read in the worktree `agent-backend-developer-T982`: `T983.patch` to `T987.patch`, `T989.patch`, `T991.patch`, `T994.patch` and `README.md` in `docs/artifacts/plan-237-patches/`, `docs/decisions/ADR-018-review-depth-by-risk.md` (second wording), `docs/plans/plan-237-lean-harness.md` (addendum 2), `docs/tasks/task-T993.md`, `docs/tasks/task-T994.md`, `docs/tasks/task-T996.md`, and step 4 of the briefs T984 to T987

**Reviewer:** security-engineer. **Date:** 2026-12-20. **Mode:** read only; no command was run.

A "patch line" is the line number in the patch file.

## 1. Verdict

| Scope | Verdict | Meaning |
|---|---|---|
| Merge request A (T997, T982 to T990) | PASS | The condition is met. T986 and T987 still merge together. |
| Merge request B (T991) | PASS | The condition is met. |
| Merge request D (ADR-018 and T994) | CONDITIONAL_PASS | Both blockers are resolved. Three conditions before the merge: § 5. |
| Overall | CONDITIONAL_PASS | Only because of D. It does not hold back A or B. |

## 2. Status of the findings

| Finding | Grade | Status | Evidence |
|---|---|---|---|
| SEC-T995-01 | MEDIUM | resolved | `T987.patch` lines 22 to 38 (core), 62 to 69 (Rails), 83 and 84 (ceilings): word for word |
| SEC-T995-02 | MEDIUM | resolved | `T991.patch` line 130 (wiki) and both phrases in line 195 (`implementation/PREREQUISITES.md`): word for word |
| SEC-T995-03 | MEDIUM | resolved | `T994.patch` lines 60 to 62 and 20 to 21: word for word |
| SEC-T995-04 | MEDIUM | resolved | ADR-018 lines 34 and 38 to 49: word for word. Line 34 now agrees with point 3 (line 51). |
| SEC-T995-05 | LOW | resolved | `T987.patch` line 51: word for word |
| SEC-T995-06 | LOW | resolved | `T985.patch` lines 442 to 460 and 473: word for word |
| SEC-T995-07 | LOW | resolved | `T983.patch` lines 121 and 122: word for word. The ungraded advice is in line 67. |
| SEC-T995-08 | LOW | resolved | `T984.patch` lines 10 and 37: word for word |
| SEC-T995-09 | LOW | resolved | `T986.patch` line 22, at the end of § Team Model: word for word |
| SEC-T995-10 | LOW | resolved | `T989.patch` lines 55 to 57 and 86: word for word |
| SEC-T995-11 | LOW | resolved | `T991.patch` lines 87, 139 and 244: word for word |
| SEC-T995-12 | LOW | **open, new** | ADR-018 and the shipped text give different classes for the same change: § 4 |
| SEC-T995-13 | LOW | **open, new** | T993 has no security review: § 4 |

The changed line counts in `README.md` match these texts and the test additions. I found no other change.

## 3. Additions that are not my wording

Nothing in them is wrong, and nothing is weaker than before.

- **`T983.patch` (lines 251 to 258):** the test needs both fixes. Without the cleaned label there would be more than two output lines and an escape character. Without the check in line 67 the script would stop with an error.
- **`T985.patch` (lines 551 to 577):** the old case is still tested, and the case with another branch checked out is new. With the old commands the new case would fail, because the new branch would not hold the commit.
- **`T994.patch` (lines 85 and 86):** two more assertions, none removed. Optional, without a grade: the main phrase of SEC-T995-03 is not tested yet, so someone could delete it unnoticed. Line 83 could become:

```text
+        for term in ("authentication", "secrets", "tool lists", "CI/CD", "dependencies", "security rule", "any instruction to an agent about"):
```

- **Ceilings:** they follow the expected measurements in the briefs. For Claude Code these are 36,011, 30,513 and 21,009 characters, each 9 to 13 above the old ceiling. The new ceilings leave less than 500 characters of room for T984 to T986. The ceilings cap size and are not a security control.

## 4. New findings

### SEC-T995-12: ADR-018 and the shipped text disagree on changes outside the path list

- **Severity:** SECURITY:LOW. **Category:** A04.
- **Location:** ADR-018 line 49, against `T994.patch` line 60.
- **What can happen:** The shipped text makes any instruction to an agent about approvals, merges or releases security-relevant. The ADR decides by path only. Example: the skill `gitlab-api-push-fallback` says when an agent may merge and tag through the API. A change to it is "Normal" under the ADR and "Security-relevant" under the shipped text. `docs/wiki/quick-start.md`, which tells users how to set the GitLab token, could even be "Small" under the ADR. This gap comes from my own list in v1.
- **Why it is low:** the rule "the higher one applies" limits it, and a "Normal" change still gets the Tech Lead's checklist.
- **Fix.** Replace ADR-018 line 49 with:

```text
A file that the generators or the installer wrote unchanged takes the class of its source. Every other file under `implementation/knowledge/` is at least Normal. The list does not replace the first row of `validation-gates` § Review Depth Follows Risk: a change that fits that row is security-relevant too, whatever its path. One such file makes the whole merge request security-relevant. If the class is unclear, the higher one applies.
```

Do this before you ask the user, so that the user accepts one final wording.

### SEC-T995-13: T993 writes the accepted risks, but no security review is planned for it

- **Severity:** SECURITY:LOW. **Category:** A04.
- **Location:** plan-237, addendum 2, line 160; `docs/tasks/task-T993.md`.
- **What can happen:** T993 copies 47 accepted risks and the release checklist into `docs/tracked-debt.md`. A lost condition would weaken a later release gate. Its count check finds a missing row, not a changed meaning. By ADR-018, point 2, this file also makes D security-relevant, so D would break the new rule at once.
- **Fix.** Replace line 160 of the plan with:

```text
- **T992 and T993** get a security review of their own: T992 because it changes `scripts/`, T993 because it writes the accepted risks and the release checklist into `docs/tracked-debt.md` (ADR-018, point 2). The review of T993 is due before the merge of D.
```

### The other questions

- **Contradictions inside ADR-018:** none left. Points 1 and 3 agree on the author rule. Points 2 and 4 agree too: whoever edits the accepted risks in the same merge request makes it security-relevant, which is intended.
- **ADR-018 against the shipped text:** only SEC-T995-12.
- **Header of ADR-018:** clear. It says that the second wording is not accepted and that no task may cite it yet. Step 1 of the T994 brief stops without "Accepted".
- **Plan addendum 2:** it states my result correctly: the counts, the three verdicts and the reasons. One small point without a grade: the ceilings of T984 to T986 rise because of SEC-T995-08 and SEC-T995-09, not because of SEC-T995-01, fix 3.

## 5. Conditions for D

- The user accepts the second wording of ADR-018 in their own words. owner=user (the orchestrator asks), deadline=before T993 and T994 start
- SEC-T995-12: owner=@orchestrator, remediation=the replacement text above, deadline=before the user is asked
- SEC-T995-13: owner=@orchestrator, remediation=the replacement text above and a security review of T993, deadline=before the merge of D

If both texts are taken word for word, ADR-018 and T994 need no further review. The same holds for the optional test line.

## 6. What I did not check

- I had no shell. I did not apply a patch, run a test, measure a size, recompute a patch id or confirm the commit hash. The comparison with v1 was done by reading.
- I did not read T997, T982, T988 and T990 again. Their patch ids in `README.md` are the same as in the first version.
- I did not see the user's message about ADR-018. I rely on the header and the addendum for it.
- T992 and T993 have no content yet, so no verdict here covers them. I did not see the generated folders or the drift lists.
- I did not open `tests/golden/held-out/`, any `.env*`, credential or token file, or the user's settings files.

## VERDICT: CONDITIONAL_PASS

By merge request: A PASS, B PASS, D CONDITIONAL_PASS.

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 4 | 4 | 0 |
| LOW | 9 | 7 | 2 |

**Justification:** all eleven findings of v1 are resolved with the given texts. The two new low findings concern only D and have an owner, a fix and a deadline. The OWASP coverage is that of v1 § OWASP Coverage; this re-check adds two findings in A04.

## Gate Verdict: Re-check of the plan-237 patches

**Gate:** security
**Executor:** security-engineer
**Date:** 2026-12-20
**Target:** T995, second version of the patches (A, B, D) and ADR-018, second wording

### Verdict: CONDITIONAL_PASS

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| 1 | SECURITY:LOW | security | SEC-T995-12: ADR-018 and the shipped text differ outside the path list (D) | Replace line 49 of ADR-018 |
| 2 | SECURITY:LOW | security | SEC-T995-13: no security review planned for T993 (D) | Replace line 160 of the plan and review T993 before the merge of D |

### Conditions

- [ ] The user accepts the second wording of ADR-018. Due: before T993 and T994 start
- [ ] SEC-T995-12 fixed. Owner: orchestrator; due: before the user is asked
- [ ] SEC-T995-13 fixed and T993 reviewed. Owner: orchestrator; due: before the merge of D

### Summary

A and B may merge once the orchestrator's own checks pass. D may merge after the three conditions.
