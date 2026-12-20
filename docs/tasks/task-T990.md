# T990 — Remove the Copilot hook and declare the root drift

**ID:** T990
**Owner:** backend-developer
**Status:** done
**Priority:** P1
**Tier:** mechanical
**Depends on:** T989
**Affects:** —
**Created:** 2026-12-20
**Completed:** 2026-12-20
**Based on:**
- `docs/plans/plan-237-lean-harness.md` (merge request A)
- The user's answer of 2026-12-20, verbatim: "Trim for everyone (Recommended)"

**Model:** Haiku 5.5. **Worktree:** `/home/emage/Code/emage/worktrees/agent-backend-developer-T982`, branch `agent/backend-developer/T982`.

## 1. What and why

The GitHub Copilot hook uses a format that does not match GitHub's documentation, so it most likely never ran. It goes. This task also closes merge request A: it records which installed files in the repository root now differ from the sources.

You apply a finished, tested patch and compare every result with this brief. You design nothing.

## 2. What the patch changes

| File | Change |
|---|---|
| `implementation/_extras/github/hooks/post-edit-reminder.json` | removed |
| `implementation/_extras/README.md` | new: keeps the folder, which the generator needs |
| `implementation/platforms/github.json` | `"extras": []` |
| `tests/_baselines/root-install-drift.json` | written in step 5, not by the patch |
| folders `implementation/.*` and `implementation/registry/index.json` | generated in step 3, never by hand |

## 3. Steps

Run every command in the worktree: start each call with `cd /home/emage/Code/emage/worktrees/agent-backend-developer-T982 &&`.

**Step 1. Check the start.**

```bash
git status --short
git log -1 --format=%s
```

Expected: one line, `docs(skills): keep checkpoints in full, read less (T989)`. Any other line means that the worktree is not clean or the task before is missing.

**Step 2. Test the patch, then apply it.**

```bash
git apply --check docs/artifacts/plan-237-patches/T990.patch && git apply docs/artifacts/plan-237-patches/T990.patch && echo applied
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

Expected: exactly `{"claude-code": 14011, "opencode": 28188}`.

**Step 5. Declare the difference to the installed copy in the repository root.**

```bash
python3 - <<'PY'
import json, subprocess, sys
path = "tests/_baselines/root-install-drift.json"
run = [sys.executable, "-m", "tests.functional.test_root_install_parity", "--print-drift"]
drift = json.loads(subprocess.run(run, capture_output=True, text=True, check=True).stdout)
with open(path, encoding="utf-8") as file:
    data = json.load(file)
data["_comment"].append("Declared by T984 to T990 (plan-237, merge request A): shorter AGENTS.md and rules, scoped PoC and security rules, no default token budgets, the checkpoint wording and the removed Copilot hook: 60 paths over the 4 platforms; root not refreshed (T996, with the user's approval at that moment).")
data["drift"] = drift
with open(path, "w", encoding="utf-8") as file:
    file.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
print(len(drift))
PY
```

Expected: `60`.

**Step 6. Run the tests of this change.**

```bash
CI=true timeout 900 python3 -m unittest \
  tests.functional.test_rule_scopes \
  tests.functional.test_root_install_parity \
  tests.functional.test_context_size \
  tests.functional.test_platform_projections \
  tests.functional.test_manifests \
  tests.functional.test_instruction_reference_integrity \
  tests.functional.test_cross_references \
  tests.functional.test_link_integrity
```

Expected: the last line starts with `OK`. A number of skipped tests after it is fine.

**Step 7. Run the three gates.**

```bash
node implementation/scripts/sync.mjs --root implementation --check > /dev/null; echo "sync $?"
python3 implementation/scripts/generate-registry.py --check > /dev/null; echo "registry $?"
python3 implementation/scripts/check-maturity.py --root implementation > /dev/null; echo "maturity $?"
```

Expected: `sync 0`, `registry 0`, `maturity 0`.

**Step 8. Count the changed files.**

```bash
git add -A && git diff --cached --name-only | wc -l
```

Expected: `7`.

**Step 9. Commit.**

```bash
git commit -q -F - <<'MSG'
chore(github): remove the Copilot hook that never ran (T990)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
MSG
git status --short; git log -1 --format='%h %s'
```

Expected: one line: a short hash and `chore(github): remove the Copilot hook that never ran (T990)`.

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
