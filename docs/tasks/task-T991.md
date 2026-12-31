# T991 — Remove the filesystem, git and sequential-thinking servers

**ID:** T991
**Owner:** backend-developer
**Status:** done
**Priority:** P1
**Tier:** mechanical
**Depends on:** T990
**Affects:** —
**Created:** 2026-12-20
**Completed:** 2026-12-20
**Based on:**
- `docs/plans/plan-237-lean-harness.md` (merge request B)
- The user's answer of 2026-12-20, verbatim: "Remove all three (Recommended)"

**Model:** Haiku 5.5. **Worktree:** `/home/emage/Code/emage/worktrees/agent-backend-developer-T991`, branch `agent/backend-developer/T991`.

## 1. What and why

These three MCP servers repeat what the assistants do natively. No agent may use `filesystem` or `git`; three agents hold `sequential-thinking`. Removing them saves three processes and their version pins. **This is a breaking change** for projects that use them: the wiki page gets the migration steps, and the next release is a MAJOR one.

You apply a finished, tested patch and compare every result with this brief. You design nothing.

## 2. What the patch changes

| File | Change |
|---|---|
| `implementation/knowledge/mcp/servers.yaml` | three servers out, 13 remain |
| implementation/knowledge/agents/orchestrator.md, poc-orchestrator.md, solution-architect.md | `sequential-thinking` out of the tool lists |
| implementation/AGENTS.md, PREREQUISITES.md, SECURITY.md | the servers out of the text |
| `docs/wiki/mcp-servers.md` | new section "Servers removed after v13" with the migration steps |
| docs/wiki/mcp-pin-bump-checklist.md, cline-setup.md, architecture.md | the servers out of the text |
| `scripts/audit-mcp-pins.py` | two package names out |
| eleven test modules in `tests/functional/` | expect 13 servers and 6 npm pins |
| `tests/_baselines/context-size.json` | unchanged ceilings; the patch does not touch the file |
| `tests/_baselines/root-install-drift.json` | written in step 5, not by the patch |
| folders `implementation/.*` and `implementation/registry/index.json` | generated in step 3, never by hand |

## 3. Steps

Run every command in the worktree: start each call with `cd /home/emage/Code/emage/worktrees/agent-backend-developer-T991 &&`.

**Step 1. Check the start.**

```bash
git status --short
test -f docs/artifacts/plan-237-patches/T991.patch && echo found
```

Expected: one line, `found`. Any other line means that the worktree is not clean.

**Step 2. Test the patch, then apply it.**

```bash
git apply --check docs/artifacts/plan-237-patches/T991.patch && git apply docs/artifacts/plan-237-patches/T991.patch && echo applied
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
data["_comment"].append("Declared by T991 (plan-237, merge request B, the user's choice of 2026-12-20 \"Remove all three (Recommended)\"): the MCP servers filesystem, git and sequential-thinking removed, on top of merge request A: 94 paths over the 4 platforms; root not refreshed (T996, with the user's approval at that moment).")
data["drift"] = drift
with open(path, "w", encoding="utf-8") as file:
    file.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
print(len(drift))
PY
```

Expected: `94`.

**Step 6. Run the tests of this change.**

```bash
CI=true timeout 900 python3 -m unittest \
  tests.functional.test_audit_mcp_pins \
  tests.functional.test_audit_mcp_pins_hardening \
  tests.functional.test_audit_server \
  tests.functional.test_github_security_servers \
  tests.functional.test_gitlab_token_handling \
  tests.functional.test_mcp_agent_denials \
  tests.functional.test_mcp_grant_pins \
  tests.functional.test_mcp_package_pins \
  tests.functional.test_mcp_tool_name_mapping \
  tests.functional.test_pin_bump_checklist \
  tests.functional.test_placeholder_flag_text \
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

Expected: `67`.

**Step 9. Commit.**

```bash
git commit -q -F - <<'MSG'
feat(mcp)!: remove filesystem, git and sequential-thinking (T991)

BREAKING CHANGE: the generated MCP configuration no longer contains
filesystem, git and sequential-thinking. docs/wiki/mcp-servers.md has the
migration steps.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
MSG
git status --short; git log -1 --format='%h %s'
```

Expected: one line: a short hash and `feat(mcp)!: remove filesystem, git and sequential-thinking (T991)`.

## 4. Rules

- Do the steps in this order and nothing else. Do not improve, reword or reformat anything.
- If a result differs from "Expected", stop at once and report it. Do not repair it, do not use `git apply --3way` or `--reject`, and do not change a test.
- Never edit by hand: `.claude/`, `.cline/`, `.clinerules/`, `.github/`, `.opencode/` (also under `implementation/`), `docs/releases/`, files ending in `-v<N>.md`, `tests/golden/`.
- Never open `tests/golden/held-out/`. Never read `.env*`, credential or token files, or the user's settings files.
- No `docker`, no push, no merge, no tag. Do not edit the plan, this brief or the task lists.
- Do not estimate your token use. The orchestrator measures it.

## 5. Acceptance criteria

- Every step gave the expected result.
- There is exactly one new commit on `agent/backend-developer/T991`, and `git status --short` prints nothing.

## 6. Blocker protocol

Report a blocker with: the step number, the command, its full output, type `technical`, severity `major`. Leave the worktree as it is.

## 7. Report

Send three things: the hash of the commit, one line per step ("step 4: as expected"), and any blocker. Nothing else.
