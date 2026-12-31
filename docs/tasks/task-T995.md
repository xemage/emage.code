# T995 — Security review of the plan-237 patches

**ID:** T995
**Owner:** security-engineer
**Status:** done
**Priority:** P1
**Tier:** judgment
**Depends on:** —
**Affects:** —
**Created:** 2026-12-20
**Completed:** 2026-12-20
**Based on:**
- `docs/plans/plan-237-lean-harness.md`
- `docs/artifacts/plan-237-patches/` (the patches that T997, T982 to T991 and T994 apply unchanged)
- `docs/decisions/ADR-018-review-depth-by-risk.md` (proposed)

**Model:** Opus 5.5. **Worktree:** read-only, the planning commit on `develop`.

## 1. What and why

The plan shortens security text that every session loads, changes when the security rule loads, removes three MCP servers and proposes fewer security reviews. One review covers all patches before anything merges. The orchestrator proves later that each commit equals the patch you read.

## 2. Questions to answer, one by one

| Patch | Question |
|---|---|
| T997 | Does the machine's own `rm` guard stay active in the test? Can the test now delete anything outside its temporary folder? |
| T983 | Can the meter print message text, paths with private content, or a secret? Does it send anything? |
| T984 | Does every permission statement and warning of the two deleted paragraphs still exist in `docs/wiki/mcp-servers.md` or `implementation/PREREQUISITES.md`? Name each one that is lost. Do the changed tests still check the same facts? |
| T985 | Is the new recovery safe for a commit on a protected branch and for uncommitted work? Did a rule against direct commits, force pushes or merges by agents get weaker? |
| T986 | Can PoC work start without the PoC rule on any of the four platforms? Is that a risk for a control, or only for process? |
| T987 | Are the six constraints and the guards in `AGENTS.md` equal in meaning to those in `security-guidelines`? Which kind of session now misses a rule that matters to it? Are the path patterns wide enough? |
| T988 | Did a limit disappear that protected against misuse, and not only against cost? |
| T991 | Do the Opencode denials still hold for the 13 servers? Does the migration text say clearly what happens to a server that a user keeps under an own name? Did a pin check get weaker? |
| T994, ADR-018 | Is the path list complete for this repository? Can a security-relevant change pass as "Small"? Does the text fit `security-guidelines` § Security Review Workflow, step 1? |

## 3. Method

- Read each patch in order. Compare with the files on `develop`, which do not contain the patches yet.
- Grade each finding on the `SECURITY:*` scale. For each: file and line in the patch, what can happen, and the exact replacement text.
- Say for each patch: may merge, may merge after a change, or may not merge.

## 4. Output

Return the complete text of `docs/artifacts/security-review-t995-plan-237-v1.md` in your report. The orchestrator commits it unchanged. It contains: verdict (`PASS`, `CONDITIONAL_PASS` or `FAIL`), the answers to section 2, the findings, what you did not check.

## 5. Rules

- Read only. No edit, no commit.
- Never open `tests/golden/held-out/`. Never read `.env*`, credential or token files, or the user's settings files.
- Do not estimate your token use.

## 6. Acceptance criteria

- Every question of section 2 has an answer with a place in the patch or a file.
- Every finding has a grade and a replacement text.

## 7. Blocker protocol

Report a blocker with type and severity if a patch is missing or cannot be read in full.
