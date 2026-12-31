# T982 — Cap the text that every session loads

**ID:** T982
**Owner:** backend-developer
**Status:** done
**Priority:** P1
**Tier:** mechanical
**Depends on:** T997
**Affects:** —
**Created:** 2026-12-20
**Completed:** 2026-12-20
**Based on:**
- `docs/plans/plan-237-lean-harness.md` (merge request A)
- The user's answer of 2026-12-20, verbatim: "Measured meter (Recommended)"

**Model:** Haiku 5.5. **Worktree:** `/home/emage/Code/emage/worktrees/agent-backend-developer-T982`, branch `agent/backend-developer/T982`.

## 1. What and why

Every session and subagent loads `AGENTS.md`, `CLAUDE.md` and the rules without a path scope. Nothing measures or limits that text today. This task adds a script that measures it and a test with a ceiling. The next tasks use the script to prove each trim.

You apply a finished, tested patch and compare every result with this brief. You design nothing.

## 2. What the patch changes

| File | Change |
|---|---|
| `scripts/context_size.py` | new: prints the characters and estimated tokens per file, or totals with `--json` |
| `tests/functional/test_context_size.py` | new: fails when the text grows over the ceiling |
| `tests/_baselines/context-size.json` | new: the two ceilings, 48000 and 52500 characters |

## 3. Steps

Run every command in the worktree: start each call with `cd /home/emage/Code/emage/worktrees/agent-backend-developer-T982 &&`.

**Step 1. Check the start.**

```bash
git status --short
git log -1 --format=%s
```

Expected: one line, `test: stop the endless loop of the rm replacement in the installer test (T997)`. Any other line means that the worktree is not clean or the task before is missing.

**Step 2. Test the patch, then apply it.**

```bash
git apply --check docs/artifacts/plan-237-patches/T982.patch && git apply docs/artifacts/plan-237-patches/T982.patch && echo applied
```

Expected: `applied`, and nothing else.

**Step 3. Measure the always-loaded text.**

```bash
python3 scripts/context_size.py --json
```

Expected: exactly `{"claude-code": 47659, "opencode": 52298}`.

**Step 4. Run the tests of this change.**

```bash
CI=true timeout 900 python3 -m unittest \
  tests.functional.test_context_size
```

Expected: the last line starts with `OK`. A number of skipped tests after it is fine.

**Step 5. Count the changed files.**

```bash
git add -A && git diff --cached --name-only | wc -l
```

Expected: `3`.

**Step 6. Commit.**

```bash
git commit -q -F - <<'MSG'
test: cap the text that every session loads (T982)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
MSG
git status --short; git log -1 --format='%h %s'
```

Expected: one line: a short hash and `test: cap the text that every session loads (T982)`.

## 4. Rules

- Do the steps in this order and nothing else. Do not improve, reword or reformat anything.
- If a result differs from "Expected", stop at once and report it. Do not repair it, do not use `git apply --3way` or `--reject`, and do not change a test.
- Never edit by hand: `.claude/`, `.cline/`, `.clinerules/`, `.github/`, `.opencode/` (also under `implementation/`), `docs/releases/`, files ending in `-v<N>.md`, `tests/golden/`.
- Never open `tests/golden/held-out/`. Never read `.env*`, credential or token files, or the user's settings files.
- No `docker`, no push, no merge, no tag. Do not edit the plan, this brief or the task lists.
- Do not estimate your token use. The orchestrator measures it.

## 5. Acceptance criteria

- Every step gave the expected result.
- There is exactly one new commit on `agent/backend-developer/T982`, and `git status --short` prints nothing.

## 6. Blocker protocol

Report a blocker with: the step number, the command, its full output, type `technical`, severity `major`. Leave the worktree as it is.

## 7. Report

Send three things: the hash of the commit, one line per step ("step 4: as expected"), and any blocker. Nothing else.
