> **Where this report comes from:** the user supplied it on 2026-12-23. OpenAI's Dot ran the test, not an agent of this project. The text below the line is unchanged. The orchestrator repeated only what can be counted without the client, at the same commit: the installer's exit code, 45 skills with 18 `emage-*` among them, 28 agent files that parse, and the ten servers. What the client did was not repeated.

---

# emage.code — Codex smoke-test report

**Date:** 2026-12-23  
**Target:** `develop` at `0db3c1c75f6482732f56e3d1930d74de27802eef` ([MR !775](https://gitlab.com/em-age/emage.code/-/merge_requests/775))  
**Tracked debt:** TD-T1009-01  
**Verdict:** **PARTIAL PASS — runtime plan execution BLOCKED**. This report does not close TD-T1009-01.

## Environment and isolation

- Linux x86_64, kernel 6.18.64 (cloud environment, not WSL2).
- Actual client: `codex-cli 0.172.0-alpha.2`; Git 2.56.1; Python 3.12.16; Node.js 24.24.0.
- Public clone pinned to the exact commit; separate disposable Git repository with no remote, seeded with a README and a trivial Python calculator.
- Installer used a clean HOME and sanitized environment. No project credentials supplied. The live skill-discovery test used an isolated Codex home. No remote project changes were made.

## Results

| Check | Result | Observed evidence |
|---|---|---|
| `scripts/install.sh --target <test-dir> --platform codex` | PASS | Exit 0; `.codex` and `.agents` generated. |
| Generated skills and custom agent files | PASS (static) | 45 `SKILL.md` files, including 18 `emage-*` commands; 28 agent TOML files parsed successfully. |
| Actual Codex app-server startup | PASS | JSON-RPC `initialize` returned success. |
| Actual repository skill discovery | PASS | `skills/list` with `forceReload: true` returned 45 repository skills, zero errors. `emage-plan` was enabled, scope `repo`, with the expected description and path. |
| Codex MCP configuration discovery | PASS (configuration only) | `codex mcp list --json` under the temporary trusted profile listed exactly 10 expected servers; `hindsight` and `cwso` absent. No server tool was invoked; actual startup, authorization and tool filtering not verified. |
| Plan-only model turn | BLOCKED | No model response, no plan document. Client failed during session startup. |
| Repository integrity | PASS | Source clone clean; test project had no Git remote; no file changes in the toy project across the plan-run attempts. |
| VS Code extension / Remote WSL | NOT RUN | Not available in test environment. |
| Antigravity | NOT RUN | Outside this Codex test. |

## Runtime blocker

The existing logged-in client was invoked ephemerally with user configuration ignored, project marked untrusted, sandbox enabled and no project credentials. Startup returned:

```text
Error: failed to initialize in-process app-server client:
Read-only file system (os error 30)
```

A second attempt with separate `CODEX_HOME` (not logged in), a clean environment and temporary runtime directory failed at thread/session creation. Retrying with private directories using mode `0700` produced the same error:

```text
failed to load AGENTS.md instructions for environment `local`:
fs sandbox helper failed with status exit status: 1:
error building bubblewrap command:
app-server socket directory must be a user-owned directory with mode 0700
```

This is an observed startup failure in this cloud environment, not evidence that emage.code's plan workflow or skill itself is defective. No sandbox was disabled and no authentication credentials were copied. The isolated Codex home had no authenticated session.

## Reproduction on a supported local Codex installation

Use a new test directory with no project credentials or production remote. Keep project-local MCP configuration untrusted for the plan-only test; do not approve external tool calls. The installer and skill-discovery checks are separate from MCP interoperability tests.

```bash
work=$(mktemp -d)
git clone https://gitlab.com/em-age/emage.code.git "$work/source"
git -C "$work/source" checkout --detach 0db3c1c75f6482732f56e3d1930d74de27802eef
mkdir "$work/target"
git -C "$work/target" init
printf 'def add(a, b):\n    return a + b\n' > "$work/target/calculator.py"
"$work/source/scripts/install.sh" --target "$work/target" --platform codex
cd "$work/target"
codex --version
codex
```

In the client, check `/skills` for `emage-plan`. Invoke:

```text
$emage-plan Plan adding subtract(a,b) next to calculator.py add and a unit test.
Plan only. Do not execute tasks, edit source files or task ledgers, delegate,
or use external tools. Write only the plan document and stop for approval.
```

Acceptance: a plan document exists under `docs/plans/`, contains task decomposition, acceptance criteria, a dependency graph, assignments, risks and open questions; source and task ledgers remain unchanged; the client asks for approval and stops. Record client version and platform. Repeat separately in the VS Code Remote WSL extension; a CLI result does not establish IDE interoperability.

**Release recommendation:** Record installer and runtime skill-discovery checks as passed for this exact client/commit; keep the end-to-end live model run, IDE and MCP behavior open, rather than describing Codex or Antigravity integration as fully verified.
