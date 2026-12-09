# T964 — Dated confirmation for SEC-T660-01 and SEC-T665-01 before the v12.1.0 question

**ID:** T964
**Owner:** security-engineer
**Status:** done
**Priority:** P0
**Tier:** judgment
**Depends on:** —
**Affects:** —
**Created:** 2026-12-09
**Completed:** 2026-12-09
**Based on:**
- `docs/plans/plan-232-next-release.md` (§ Task Decomposition, wave 1; Addendum 1)
- The user's words of 2026-12-09, verbatim: "release preparation go", "Approve (Recommended)", "v12.1.0, MINOR (Recommended)"

## 1. What and why

Produce `docs/artifacts/security-confirmation-t964-sec-t660-t665-v1.md` (the orchestrator commits your text) in the shape of `security-confirmation-t871-sec-t660-t665-v1.md`: a dated statement **for release v12.1.0**, made before the user is asked (ADR-016, ADR-017 R2), on whether the T871 confirmation still holds against today's tree (develop `3fbe4c0b`). For each finding separately (SEC-T660-01 and SEC-T665-01) state its id, its grade, its current scope (register item 49), who can close it outside the harness, whether the harness has a fix, and a proposed review date.

## 2. Output

Your full artifact text between the lines `=====BEGIN ARTIFACT=====` and `=====END ARTIFACT=====` in your final report. You have no write tool; read-only.

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- No push, merge, tag or release.
- No ledger, brief or plan edits.
- No `docker`.
- Never open `tests/golden/held-out/`; recursive greps over `tests/` use `--exclude-dir=held-out`.
- Never read secrets, token files, `.env*`, or the user's `.claude/settings*.json` and `.vscode/*.json`.
- Token budget: 60k.

## 4. Acceptance criteria

- The statement names release v12.1.0 and today's date.
- Each finding has its id, grade, scope, closer, harness-fix statement and review date, separately.
- Every cited line was read in today's tree.

## 5. Blocker protocol

Report each blocker with its type (`technical` | `dependency` | `unclear_requirements` | `external`) and severity (`critical` | `major` | `minor`). A new HIGH or an expired acceptance is reported at once.
