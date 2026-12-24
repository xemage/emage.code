# T1022 — Release verdict v14.0.0

**ID:** T1022
**Owner:** release-manager
**Status:** in_progress
**Priority:** P0
**Tier:** judgment
**Depends on:** T1019, T1020, T1021, T1026, T1027
**Affects:** —
**Created:** 2026-12-22
**Based on:** `docs/plans/plan-241-release-v14.md` (all addenda); `docs/artifacts/qa-gate-release-v14-v1.md`; `docs/artifacts/tech-lead-release-v14-v1.md`; `docs/artifacts/tech-lead-t1026-t1027-v1.md` and `-v2.md`; `docs/artifacts/qa-gate-release-v14-v2.md`; `docs/artifacts/security-review-t1026-t1027-v1.md`; `docs/artifacts/security-review-t1021-release-v14-v1.md`; `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md`; your agent file, § Release Gate Policy; skill `validation-gates` § Verdict Rules

## Objective

The release document carries the results of the three gates and one release verdict that the tech lead has checked independently.

## What to do

1. **First commit: the document after the gates.** Work in the conditions and text findings of T1019, T1020 and T1021 that name the release document, and the result of the probe tag. The orchestrator names them in the dispatch message. The template's pointer sentence is gone before the check (item 10).
   - Two or three gates have a text for the same place, for example for Cline, for MI-1 and for MI-5. The dispatch message holds one merged list; use it, not the single artifacts.
   - T1026 moves the lines of `scripts/install.sh`. Read the eight lines that MI-12 names again (item 4, TD-T723-01).
   - T1026 is one more line under Fixes. Count again for the verdict.
   - **State on 2026-12-24:** the first commit is `699e6a19`. The orchestrator put in the texts of the second checks (`03ec9798`, plan-241 Addendum 10). Read the whole document again. Only the result of the test tag is still missing (K-32, K-36).
2. **Second commit: the verdict.** Fill `## Gate Verdicts` and `## RELEASE VERDICT`:
   - `Issued at commit` is the first commit. `Independent check` stays pending until the tech lead has checked (items 3, 11 and 12).
   - One Conditions line for SEC-T660-01 and one for SEC-T665-01 (items 9, 43, 54.1 and 54.2): the grade; the user's words "Accept for v14.0.0 (Recommended)"; release v14.0.0; the plan as shown with its owner and fix; the deadline 2027-01-28; the question date 2026-12-23; "plan-241 Addendum 3, recorded in commit `aa812aec`", and Addendum 4 for the answers; T1016, version 2, with its date.
   - The orchestrator's comparison reads these lines and stops at a difference. Each line starts with `- SEC-T660-01:` or `- SEC-T665-01:` and uses the slots of v13.0.0: `risk_accepted_by=@user`, `grade=SECURITY:MEDIUM`, `release=v14.0.0`, `mitigation=`, `deadline=the review on 2027-01-28`. The owner reads "owner the user (isolation) and devops-engineer (documentation)", the date "question put on 2026-12-23". The way to close the finding is that of the question, not that of v13.0.0.
   - The swap and hibernation clause of SEC-T665-01 is attributed to T1016, not to the plan as shown (TL-T821-01).
   - The other open conditions with owner and due point, and what must be true on the day of the tag: a green pipeline on the release tip; no `gate` tag on the remote; the tag by 2027-01-27; the orchestrator's recorded comparison; no attack known on a Chrome flaw that was fixed after 2026-12-09 (SEC-T1024-03).
3. The tech lead makes the independent check on the orchestrator's dispatch: `docs/artifacts/independent-check-t1022-v1.md`. After it, only the closed list of your agent file may change.

## Constraints

- Work in `../worktrees/release-v14.0.0` only. Change `docs/releases/v14.0.0.md` and nothing else: no plan, no brief, no ledger.
- No push, merge, tag or release. No `docker`.
- An acceptance is the user's alone. Quote the words; do not grant, extend or summarize them.
- Never open `tests/golden/held-out/`. Never read secrets, `.env` files or the user's settings files.
- Commit messages end with `Co-Authored-By: Claude Code <noreply@anthropic.com>`.

## Outputs

Two commits on `release/v14.0.0`: the updated document, then the verdict.

## Acceptance criteria

- `python3 scripts/verify-release-docs.py --tag v14.0.0` exits 0 after the second commit, and `check-version-consistency.py` passes.
- Every condition of the three gates is met in the document or carried in the Conditions block.
- The number of breaking changes in the verdict equals the number of entries.
- The document is still shorter than that of v13.0.0, and its Summary holds no internal id.

## Blocker protocol

Report a blocker with its type and severity after at most two attempts. Do not work around a refused permission.
