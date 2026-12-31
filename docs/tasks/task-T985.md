# T985 — Short Git rule, corrected worktree skill

**ID:** T985
**Owner:** backend-developer
**Status:** done
**Priority:** P1
**Tier:** mechanical
**Depends on:** T984
**Affects:** —
**Created:** 2026-12-20
**Completed:** 2026-12-20
**Based on:**
- `docs/plans/plan-237-lean-harness.md` (merge request A)
- The user's answer of 2026-12-20, verbatim: "Short rule, GitLab enforces (Recommended)"

**Model:** Haiku 5.5. **Worktree:** `/home/emage/Code/emage/worktrees/agent-backend-developer-T982`, branch `agent/backend-developer/T982`.

## 1. What and why

The `git-workflow` rule always loads and repeats what GitLab enforces. The `worktree-isolation` skill contradicts it: it tells agents to check out `main` and merge locally. The rule also recommends `git reset --hard`, which the security rule blocks. The rule becomes short, the details move into the skill, and the recovery no longer needs a reset.

You apply a finished, tested patch and compare every result with this brief. You design nothing.

## 2. What the patch changes

| File | Change |
|---|---|
| `implementation/knowledge/instructions/git-workflow.md` | short rule, still always loaded |
| `implementation/knowledge/skills/worktree-isolation/SKILL.md` | correct branch names, merge only by merge request, recovery without `reset --hard` |
| implementation/knowledge/agents/orchestrator.md, release-manager.md | point to the skill |
| `docs/wiki/instructions-overview.md` | one row |
| `tests/functional/test_rule_scopes.py` | new: also runs the recovery commands in a throwaway repository |
| `tests/_baselines/context-size.json` | ceilings lowered |
| folders `implementation/.*` and `implementation/registry/index.json` | generated in step 3, never by hand |

## 3. Steps

Run every command in the worktree: start each call with `cd /home/emage/Code/emage/worktrees/agent-backend-developer-T982 &&`.

**Step 1. Check the start.**

```bash
git status --short
git log -1 --format=%s
```

Expected: one line, `docs(agents): replace the MCP permission text with a link (T984)`. Any other line means that the worktree is not clean or the task before is missing.

**Step 2. Test the patch, then apply it.**

```bash
git apply --check docs/artifacts/plan-237-patches/T985.patch && git apply docs/artifacts/plan-237-patches/T985.patch && echo applied
```

Expected: `applied`, and nothing else.

**Step 3. Write the derived files.**

```bash
node implementation/scripts/sync.mjs --root implementation > /dev/null && python3 implementation/scripts/generate-registry.py > /dev/null && echo generated
```

Expected: `generated`.

**Step 4. Measure the always-loaded text.**

```bash
python3 scripts/context_size.py --json
```

Expected: exactly `{"claude-code": 30513, "opencode": 35128}`.

**Step 5. Run the tests of this change.**

```bash
CI=true timeout 900 python3 -m unittest \
  tests.functional.test_rule_scopes \
  tests.functional.test_wave3_skill_contracts \
  tests.functional.test_release_self_review_text \
  tests.functional.test_context_size \
  tests.functional.test_platform_projections \
  tests.functional.test_manifests \
  tests.functional.test_instruction_reference_integrity \
  tests.functional.test_cross_references \
  tests.functional.test_link_integrity
```

Expected: the last line starts with `OK`. A number of skipped tests after it is fine.

**Step 6. Run the three gates.**

```bash
node implementation/scripts/sync.mjs --root implementation --check > /dev/null; echo "sync $?"
python3 implementation/scripts/generate-registry.py --check > /dev/null; echo "registry $?"
python3 implementation/scripts/check-maturity.py --root implementation > /dev/null; echo "maturity $?"
```

Expected: `sync 0`, `registry 0`, `maturity 0`.

**Step 7. Count the changed files.**

```bash
git add -A && git diff --cached --name-only | wc -l
```

Expected: `22`.

**Step 8. Commit.**

```bash
git commit -q -F - <<'MSG'
docs(rules): shorten the git rule, correct the worktree skill (T985)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
MSG
git status --short; git log -1 --format='%h %s'
```

Expected: one line: a short hash and `docs(rules): shorten the git rule, correct the worktree skill (T985)`.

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
