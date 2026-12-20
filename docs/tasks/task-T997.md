# T997 — Stop the endless loop in the installer test

**ID:** T997
**Owner:** backend-developer
**Status:** done
**Priority:** P1
**Tier:** mechanical
**Depends on:** —
**Affects:** —
**Created:** 2026-12-20
**Completed:** 2026-12-20
**Based on:**
- `docs/plans/plan-237-lean-harness.md` (merge request A)
- `docs/plans/plan-237-lean-harness.md` § Evidence (the cause of the failure)

**Model:** Haiku 5.5. **Worktree:** `/home/emage/Code/emage/worktrees/agent-backend-developer-T982`, branch `agent/backend-developer/T982`.

## 1. What and why

On a machine where Claude Code puts its own `rm` guard first on the `PATH`, one test fails on every run: `test_interrupt_after_the_second_rename_discards_the_old_tree`. The test replaces `rm` with a script, the script calls the guard, and the guard calls the script again. The script now takes its own folder off the `PATH` before it calls the real tool. The guard stays active. This comes first, because every merge of this plan needs a full test run without failures.

You apply a finished, tested patch and compare every result with this brief. You design nothing.

## 2. What the patch changes

| File | Change |
|---|---|
| `tests/functional/test_install_robustness.py` | one helper function |

## 3. Steps

Run every command in the worktree: start each call with `cd /home/emage/Code/emage/worktrees/agent-backend-developer-T982 &&`.

**Step 1. Check the start.**

```bash
git status --short
test -f docs/artifacts/plan-237-patches/T997.patch && echo found
```

Expected: one line, `found`. Any other line means that the worktree is not clean.

**Step 2. Test the patch, then apply it.**

```bash
git apply --check docs/artifacts/plan-237-patches/T997.patch && git apply docs/artifacts/plan-237-patches/T997.patch && echo applied
```

Expected: `applied`, and nothing else.

**Step 3. Run the tests of this change.**

```bash
CI=true timeout 900 python3 -m unittest \
  tests.functional.test_install_robustness
```

Expected: the last line starts with `OK`. A number of skipped tests after it is fine.

**Step 4. Count the changed files.**

```bash
git add -A && git diff --cached --name-only | wc -l
```

Expected: `1`.

**Step 5. Commit.**

```bash
git commit -q -F - <<'MSG'
test: stop the endless loop of the rm replacement in the installer test (T997)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
MSG
git status --short; git log -1 --format='%h %s'
```

Expected: one line: a short hash and `test: stop the endless loop of the rm replacement in the installer test (T997)`.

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
