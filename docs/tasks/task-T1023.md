# T1023 — Playwright MCP pin 0.0.87 and the Node 26 floor

**ID:** T1023
**Owner:** devops-engineer
**Status:** done
**Priority:** P0
**Tier:** standard
**Depends on:** T1015
**Affects:** —
**Created:** 2026-12-23
**Based on:** `docs/plans/plan-241-release-v14.md` (Addendum 1); `docs/artifacts/mcp-pin-audit-next-v3.md` (F-1, F-2, F-6); `docs/wiki/mcp-pin-bump-checklist.md` § 1

## Objective

Ship v14.0.0 with a Playwright server whose browser has the fix for CVE-2026-125350, and correct two outdated statements that the audit found.

## What to do

1. **Bump `@playwright/mcp` 0.0.83 to 0.0.87** through every step of the checklist § 1:
   - steps 1 to 3: age, provenance, audit at level `low` with `--signatures`;
   - `npm diff` of `@playwright/mcp`, and of the `playwright-core` it pins for the MCP part (tools, flags, network destinations, telemetry, process start, file access). Report what is new;
   - step 5: `servers.yaml` (entry and comment), `APPROVED_NPX_PINS` and the other test constants, mirrors, registry;
   - step 6 (a): every flag of the entry against `--help` of 0.0.87; start the server once over stdio with the shipped arguments and compare `tools/list` with that of 0.0.83 (names, added, removed, renamed, changed input). The tools that agents hold must still exist, and `denyTools` must cover each new tool that runs code, uploads or reads request bodies, or you say why not;
   - step 6 (b): the browser version from `browsers.json`, against Chrome for Testing Stable;
   - step 6 (c): `tests/functional/test_blocked_origins_matcher.py` with `PLAYWRIGHT_CORE_BUNDLE` pointing at the bundle of 0.0.87.
2. **Living documents:** `implementation/PREREQUISITES.md` (install command, browser revision and version, `engines` sentence, `playwright-local` example, checked sizes only if you measured them), `docs/wiki/mcp-servers.md`, the state lines and the record table of the checklist. Say what a user must do after the update: install the browser again, and change a `playwright-local` entry of their own.
3. **Node 26 floor:** 26.15.0 becomes 26.15.1 in `implementation/PREREQUISITES.md` (two places), with CVE-2026-143945 and its source.
4. **Checklist § 1 step 4:** add the repository advisory list of `modelcontextprotocol/servers`, which neither `npm audit` nor the global database covers (F-2), and record why `server-memory` stays at 1.0.0 (Node 24).
5. Declare the root drift in `tests/_baselines/root-install-drift.json` (`python3 -m tests.functional.test_root_install_parity --print-drift`). Do not refresh the root.

## Constraints

- Own worktree and branch `agent/devops-engineer/T1023`. No push, merge, tag or release. No ledger, plan or debt file edits.
- No `docker`. No change to runners, hosts, CI variables or project settings.
- Downloads go to a new, empty folder under the scratchpad; install with `--ignore-scripts`; start the server with an environment that holds only `PATH` and a scratch `HOME`. If a run is refused, read the code instead and say so; do not work around it.
- Do not install or start the browser. `server-memory` is not bumped.
- Never open `tests/golden/held-out/`; never read secrets, `.env` files or the user's settings files.
- Published release documents and `-vN` artifacts are immutable.

## Acceptance criteria

- No `0.0.83` and no `155.0.8059` is left in a shipped file, a living guide or a test, except as history.
- `sync.mjs --check`, `generate-registry.py --check`, `test_mcp_package_pins`, `test_mcp_server_denials`, `test_blocked_origins_matcher`, `test_root_install_parity`, `test_link_integrity` pass; `audit-mcp-pins.py age` and `audit --audit-level low` exit 0.
- The final message lists the tool and flag comparison, the new network or file behaviour, and what was not checked.
