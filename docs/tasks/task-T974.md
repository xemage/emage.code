# T974 — Dated confirmation for SEC-T660-01 and SEC-T665-01 before the v13.0.0 question

**ID:** T974
**Owner:** security-engineer
**Status:** done
**Priority:** P0
**Tier:** judgment
**Depends on:** T964
**Affects:** —
**Created:** 2026-12-10
**Completed:** 2026-12-10
**Based on:**
- `docs/plans/plan-232-next-release.md` (Addendum 7)
- `docs/artifacts/security-confirmation-t964-sec-t660-t665-v1.md` (T964, made for v12.1.0)
- The user's words, verbatim: "release preparation go"; "Approve (Recommended)"; "v13.0.0, MAJOR (Recommended)" (2026-12-10)

## 1. What and why

The version changed to v13.0.0 after T964 was made for v12.1.0. ADR-017 R2 requires the Security Engineer's dated statement made for the release being asked about, before the user is asked. Produce `docs/artifacts/security-confirmation-t974-sec-t660-t665-v1.md`: for release v13.0.0, dated 2026-12-10, whether T964 (and through it T871) still holds, for each finding separately (id, grade, scope, who can close it outside the harness, harness fix yes/no, proposed review date). The only change since T964 is on `release/v13.0.0` (version markers and the release document; no code).

## 2. Output

The artifact text between `=====BEGIN ARTIFACT=====` and `=====END ARTIFACT=====` in the final report. Read-only.

## 3. Constraints

- Read-only; no shell, no write.
- Never open `tests/golden/held-out/`.
- Never read secrets, token files, `.env*`, or the user's `.claude/settings*.json` and `.vscode/*.json`.
- Token budget: 40k.

## 4. Acceptance criteria

- The statement names release v13.0.0 and the date 2026-12-10, and is made before the question.
- Each finding is stated separately with id, grade, scope, closer, harness-fix statement and review date.

## 5. Blocker protocol

Report each blocker with its type and severity.
