# T971 — Release-level security re-check for v13.0.0

**ID:** T971
**Owner:** security-engineer
**Status:** done
**Priority:** P0
**Tier:** judgment
**Depends on:** T967
**Affects:** —
**Created:** 2026-12-10
**Completed:** 2026-12-10
**Based on:**
- `docs/plans/plan-232-next-release.md` (§ Task Decomposition item 10; Addenda 1 to 10)
- The user's words, verbatim: "release preparation go"; "Approve (Recommended)"; "Yes, probe first (Recommended)"; "v13.0.0, MAJOR (Recommended)" (2026-12-10); "Accept for v13.0.0 (Recommended)" (SEC-T660-01 and SEC-T665-01, 2026-12-10)

## 1. What and why

Carry out plan-232 § Task Decomposition item 10, for `v13.0.0`, on `release/v13.0.0` at the commit named in the dispatch message. The security re-check of the delta since v12.0.0, of T963, T973, T964 and T974, and of the release document's security claims: the SEC-T660-01 and SEC-T665-01 Conditions lines against ADR-011, ADR-016 and ADR-017 R1 to R5 (cited section Addendum 8, commit `517af016`, question date 2026-12-10, each finding's id and grade), and batch AB's release check (item 49).

## 2. Output

The artifact text for `docs/artifacts/security-review-t971-release-v13-v1.md` between `=====BEGIN ARTIFACT=====` and `=====END ARTIFACT=====` in the final report (no write tool).

## 3. Constraints

- Read-only review: no source, document or ledger edit; your artifact is your only output.
- Every commit message ends with the `Co-Authored-By:` trailer of the model that does the work.
- No push, merge, tag or release. No `docker`.
- Never open `tests/golden/held-out/`; recursive greps over `tests/` use `--exclude-dir=held-out`.
- Never read secrets, token files, `.env*`, or the user's `.claude/settings*.json` and `.vscode/*.json`.
- Token budget: 100k.

## 4. Acceptance criteria

- A verdict PASS, CONDITIONAL_PASS or FAIL with findings `SEC-T971-NN` and their grades; no HIGH or CRITICAL may remain for the release to proceed.

## 5. Blocker protocol

Report each blocker with its type and severity.
