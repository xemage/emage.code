# T994 — Review classes by risk in the shipped text

**ID:** T994
**Owner:** backend-developer
**Status:** done
**Priority:** P1
**Tier:** mechanical
**Depends on:** T991, T993
**Affects:** —
**Created:** 2026-12-20
**Completed:** 2026-12-20
**Based on:**
- `docs/plans/plan-237-lean-harness.md` (merge request D)
- The user's answer of 2026-12-20, verbatim: "Risk-based steps (Recommended)"

**Model:** Haiku 5.5. **Worktree:** `/home/emage/Code/emage/worktrees/agent-tech-lead-T993`, branch `agent/tech-lead/T993`.

## 1. What and why

ADR-018 decides that the changed files set the depth of a review. This task puts the three classes into the shipped gate skill and the orchestrator. It also adds the advice to start the next plan in a new session, because a long session pays for its whole history on every turn. **Do not start before the user has accepted ADR-018.**

You apply a finished, tested patch and compare every result with this brief. You design nothing.

## 2. What the patch changes

| File | Change |
|---|---|
| `implementation/knowledge/skills/validation-gates/SKILL.md` | new section "Review Depth Follows Risk" |
| `implementation/knowledge/agents/orchestrator.md` | the Implementation gate by class; a checkpoint when a plan ends |
| `implementation/knowledge/skills/checkpoint-protocol/SKILL.md` | one more trigger |
| `tests/functional/test_validation_gates_skill_contract.py` | the classes keep the security review |
| `tests/_baselines/root-install-drift.json` | written in step 5, not by the patch |
| folders `implementation/.*` and `implementation/registry/index.json` | generated in step 3, never by hand |

## 3. Steps

Run every command in the worktree: start each call with `cd /home/emage/Code/emage/worktrees/agent-tech-lead-T993 &&`.

**Step 1. Check the start.**

```bash
git status --short
test -f docs/artifacts/plan-237-patches/T994.patch && echo found
grep -c 'Status\*\*: Accepted' docs/decisions/ADR-018-review-depth-by-risk.md
```

Expected: two lines, `found` and `1`. `0` means that ADR-018 is not accepted: stop.

**Step 2. Test the patch, then apply it.**

```bash
git apply --check docs/artifacts/plan-237-patches/T994.patch && git apply docs/artifacts/plan-237-patches/T994.patch && echo applied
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

Expected: exactly `{"claude-code": 13879, "opencode": 28056}`.

**Step 5. Declare the difference to the installed copy in the repository root.**

```bash
python3 - <<'PY'
import json, subprocess, sys
path = "tests/_baselines/root-install-drift.json"
run = [sys.executable, "-m", "tests.functional.test_root_install_parity", "--print-drift"]
drift = json.loads(subprocess.run(run, capture_output=True, text=True, check=True).stdout)
with open(path, encoding="utf-8") as file:
    data = json.load(file)
data["_comment"].append("Declared by T994 (plan-237, ADR-018): review classes by risk and the checkpoint at the end of a plan, on top of merge requests A and B: 98 paths over the 4 platforms; root not refreshed (T996, with the user's approval at that moment).")
data["drift"] = drift
with open(path, "w", encoding="utf-8") as file:
    file.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
print(len(drift))
PY
```

Expected: `98`.

**Step 6. Run the tests of this change.**

```bash
CI=true timeout 900 python3 -m unittest \
  tests.functional.test_validation_gates_skill_contract \
  tests.functional.test_rule_scopes \
  tests.functional.test_check_maturity \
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

Expected: `17`.

**Step 9. Commit.**

```bash
git commit -q -F - <<'MSG'
docs(gates): set the review depth by risk (T994)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
MSG
git status --short; git log -1 --format='%h %s'
```

Expected: one line: a short hash and `docs(gates): set the review depth by risk (T994)`.

## 4. Rules

- Do the steps in this order and nothing else. Do not improve, reword or reformat anything.
- If a result differs from "Expected", stop at once and report it. Do not repair it, do not use `git apply --3way` or `--reject`, and do not change a test.
- Never edit by hand: `.claude/`, `.cline/`, `.clinerules/`, `.github/`, `.opencode/` (also under `implementation/`), `docs/releases/`, files ending in `-v<N>.md`, `tests/golden/`.
- Never open `tests/golden/held-out/`. Never read `.env*`, credential or token files, or the user's settings files.
- No `docker`, no push, no merge, no tag. Do not edit the plan, this brief or the task lists.
- Do not estimate your token use. The orchestrator measures it.

## 5. Acceptance criteria

- Every step gave the expected result.
- There is exactly one new commit on `agent/tech-lead/T993`, and `git status --short` prints nothing.

## 6. Blocker protocol

Report a blocker with: the step number, the command, its full output, type `technical`, severity `major`. Leave the worktree as it is.

## 7. Report

Send three things: the hash of the commit, one line per step ("step 4: as expected"), and any blocker. Nothing else.
