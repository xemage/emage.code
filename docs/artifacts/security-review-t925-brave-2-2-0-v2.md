# Security Review T925 (v2): re-review of the SEC-T925-02 fix (T924, `d5d48810`)

## Metadata
- **Task:** T925 follow-up (plan-209), security-engineer, read-only
- **Date:** 2026-11-29
- **Based on:** `docs/artifacts/security-review-t925-brave-2-2-0-v1.md`; commit `d5d48810` (on `ea99c7dc`) on `agent/devops-engineer/T924`, worktree `/home/emage/Code/emage/worktrees/agent-devops-engineer-T924`; `docs/plans/plan-209-brave-2-2-0-pin-bump.md`
- **User decision (verbatim):** "Turn it off (Recommended)", which is option (b) of SEC-T925-02.
- **Method:** I read files in the worktree and in the packed tarballs: brave 2.2.0, and commander 14.0.3 at `.../scratchpad/t924/pkg-commander/x/package/`, whose `package.json` confirms version 14.0.3. I ran nothing and started no server. Anything marked **(unverified)** is a claim I did not check by reading.
- **Scope:** only what changed since v1. Everything in v1 that this change does not touch still stands.

## What I read
- **Worktree:**
  - `implementation/knowledge/mcp/servers.yaml` lines 133-151;
  - `tests/functional/test_mcp_package_pins.py` lines 136-210;
  - `docs/wiki/mcp-pin-bump-checklist.md` lines 14-17 (the O-1 fix and the new "Brave launch flags" note).
- **Brave 2.2.0:**
  - `dist/config.js` lines 1-122, the whole file;
  - `dist/server.js` and `dist/tools/answers/index.js:4`, both read for v1.
- **Commander 14.0.3:**
  - `lib/option.js` lines 1-40 and 160-195;
  - `lib/command.js` lines 664-718 (`addOption` and `handleOptionValue`).
- **Not read:**
  - the 4 regenerated mirrors and `implementation/registry/index.json`. The orchestrator's runs of `sync.mjs --check` and `generate-registry.py --check` exit 0 **(verified by the orchestrator, not by me)**;
  - the brave row in `docs/wiki/mcp-servers.md` (my search tool found no match in the main checkout, and I did not read the worktree file);
  - the `_comment` in the drift baseline.

## Assessment

### 1. Does the flag turn the tool off? Yes.
- **The arguments.** `servers.yaml:149` is exactly `["-y", "@brave/brave-search-mcp-server@2.2.0", "--transport", "stdio", "--disabled-tools", "brave_answers"]`. The env block still holds only `BRAVE_API_KEY` (`fromEnv`, `secret: true`).
- **The tool name.** It is `brave_answers` (`dist/tools/answers/index.js:4`, `export const name = 'brave_answers'`).
- **How Brave applies the list.**
  - `dist/config.js:42` declares `--disabled-tools <names...>`, whose default is `process.env.BRAVE_MCP_DISABLED_TOOLS?.trim().split(' ') ?? []`.
  - Lines 53-54 normalise the list (`parseToolNameList`).
  - Line 114 stores it in `state.disabledTools`.
  - `isToolPermittedByUser` (lines 30-34) uses `disabledTools` whenever `enabledTools` is empty.
  - `server.js:18-23` skips `register` for any tool it does not permit.
  - Result: `brave_answers` is never registered, so it is neither listed nor callable.
- **The command-line value replaces the env default** (commander 14.0.3, verified by reading).
  - `addOption` stores the default with `setOptionValueWithSource(name, option.defaultValue, 'default')` (`command.js:687-689`).
  - For a variadic option without `parseArg`, `handleOptionValue` calls `option._collectValue(val, oldValue)` (`command.js:700-705`).
  - `_collectValue` returns `[value]` when `previous === this.defaultValue` (`option.js:165-168`). The stored default is that same array object, so the first command-line value starts a new list rather than adding to the env list.
  - So a `BRAVE_MCP_DISABLED_TOOLS` set by the user cannot weaken the flag.
- **The variadic option takes only one name.** It is the last argument, so `brave_answers` is the only value that can follow it. I did not read commander's rule that a later argument starting with `-` ends a variadic list, but nothing follows the flag, so the rule does not matter here.
- **An empty `BRAVE_MCP_ENABLED_TOOLS` is harmless.** `"".split(' ')` gives `[""]`, and `parseToolNameList` filters that to `[]` (lines 10-11). So an empty variable does not stop Brave from starting.
- **Status:** SEC-T925-02 is **FIXED by this change once it merges**. The fixed configuration takes effect in this checkout's own sessions only after T926, the root refresh, which needs the user's approval. Until then the root still launches 2.1.5, which has no Answers tool.

### 2. Is it acceptable that Brave stops instead of enabling the tool? Yes.
- **Enabled and disabled lists together.** If both are non-empty, `config.js:55-58` returns `false` and `index.js` exits 1. This happens when a user sets `BRAVE_MCP_ENABLED_TOOLS` in the environment or in a `.env` of the launch directory, which dotenv loads (line 6).
- **An unknown tool name.** If a future release renames or removes `brave_answers`, lines 59-63 refuse the name and the server exits.
- **Both cases fail closed:** the server does not start, so no tool is exposed. The cost is availability of a read and search server, not a weaker control. The checklist note (line 17) tells users to unset `BRAVE_MCP_ENABLED_TOOLS`, and tells whoever bumps the pin to re-check the flag and the tool name. Graded no finding.
- **What the env can still do.** With the flag in place, the user's environment can widen nothing. `BRAVE_MCP_ENABLED_TOOLS` stops the server. `BRAVE_MCP_DISABLED_TOOLS` is replaced, as shown in § 1. `BRAVE_MCP_TRANSPORT` is overridden by `--transport stdio` (SEC-T702-07, unchanged).

### 3. Does `.allowUnknownOption()` matter? Only for a misspelled flag, and the tests cover that.
- `config.js:48` makes commander ignore unknown flags instead of failing. So if the flag were misspelled in `servers.yaml`, for example `--disable-tools`, Brave would start with `brave_answers` enabled and give no error. That is the only way this setting could weaken the control: it fails open on a misspelling.
- **It is covered.**
  - `_brave_launch_ok` and `test_brave_entry_is_a_forced_stdio_launch` require the exact arguments, the exact flag list `["--transport", "--disabled-tools"]` and the last two arguments.
  - The mutation for a dropped flag (line 193) is caught.
  - Any misspelling changes the exact list, so it is caught too.
- The setting is the same as in 2.1.5 and was in place in v1, so it is not new. Graded no finding.

### 4. Is any control weakened? No.
- **`_brave_launch_ok`** (lines 144-153) still requires:
  - `npx` and the approved pin;
  - exact arguments;
  - no `--host` or `--port`;
  - `BRAVE_API_KEY` as the only env variable;
  - no `BRAVE_MCP_*` variable.

  It adds:
  - the exact flag list;
  - `args[-2:] == ["--disabled-tools", "brave_answers"]`;
  - no argument that starts with `--enabled-tools`.
- **`test_brave_entry_is_a_forced_stdio_launch`** keeps every assertion it had in v1. It adds:
  - a count of 1 for the flag;
  - the order after `--transport`;
  - a list of forbidden tokens, including `--disabled-tools=brave_answers`, `--enabled-tools`, `--transport=http` and `--stateless`;
  - a check that `secret` is true.
- **The mutation list** (lines 183-205) keeps all 8 transport mutations from before. It adds 10 for SEC-T925-02:
  - flag dropped;
  - name changed;
  - extra name;
  - second flag;
  - `--enabled-tools`, in both the separate and the `=` form;
  - flag moved before `--transport`;
  - `=` form;
  - `BRAVE_MCP_ENABLED_TOOLS`;
  - `BRAVE_MCP_DISABLED_TOOLS`.

  These are in-test mutations, and they run on every unit-test run. T924's 7 file mutations on `servers.yaml` are **(unverified)**.
- **The checklist edits:** the O-1 wording is fixed (line 15), and the note (line 17) is accurate against my reading of `config.js` and commander.

## Findings

### SEC-T925-01: Answers stream and error body have no size bound: carried from v1, status changed
- **Severity:** SECURITY:LOW (unchanged), A04.
- **Location:** 2.2.0 `dist/BraveAPI/sse.js:27-48` and `request.js:14`.
- **Status:**
  - The `sse.js` path is **NOT REACHABLE in the shipped configuration** while `brave_answers` is disabled. Its only caller is `streamChatCompletion`, which only `brave_answers` uses (v1 § 1).
  - The unbounded `buildErrorMessage` read in `request.js:14` is still reachable through the 9 GET tools. That part is the same class as SEC-T702-08.
- **Remediation (unchanged):** track it with SEC-T702-08 in batch P and raise it upstream (issue #377). If `brave_answers` is ever enabled again, re-check this finding before doing so.

### SEC-T925-02: `brave_answers` on by default: FIXED (on merge)
- **Severity:** SECURITY:LOW, A04/A05.
- **The fix:** `--disabled-tools brave_answers` (§ 1), pinned by the tests (§ 4).
- **Residual:** this checkout keeps launching 2.1.5, which has no Answers tool, until T926.

### SEC-T925-03 (new): new tools are off only by a deny list, and the checklist does not ask for a decision on each new tool
- **Severity:** SECURITY:LOW
- **Category:** OWASP A04 (least functionality)
- **Location:** `docs/wiki/mcp-pin-bump-checklist.md` § 1 line 17 (the "Brave launch flags" note); `servers.yaml:149`.
- **Description:**
  - The fix names one tool to switch off. Brave registers every tool in `dist/tools/index.js` that the user has not filtered out (`server.js:18-23`), so a tool added in a future release would be on by default after the bump.
  - The note asks only that `--disabled-tools` and the name `brave_answers` be re-checked. It does not ask for a decision on each tool the new release adds.
  - The diff review in the extra review covers new network, process and file access, which a new tool on the same host may not have. In this bump, T925 v1 caught the new tool, but no written rule requires that.
- **Impact:** after a later bump, a new paid or long-running tool could ship enabled without a user decision. The impact is the same as SEC-T925-02 had before its fix.
- **Remediation:** add one sentence to the "Brave launch flags" note: "At every brave bump, compare `dist/tools/index.js` with the previous pin; each new tool is either added to `--disabled-tools` or enabled by a recorded user decision." The alternative is an allow list, `--enabled-tools <the current 8 names>`. It also fails closed when a tool is renamed and needs no list of new tools, but it would need a user decision and a change to the tests. I recommend the sentence.
- **Code example:**
  ```text
  Before: "At every brave bump, re-check ... that the tool is still named exactly `brave_answers` ..."
  After:  "... and compare `dist/tools/index.js` with the previous pin: each new tool is added to
           `--disabled-tools` or enabled by a recorded user decision."
  ```

| ID | Severity | Category | Status |
|----|----------|----------|--------|
| SEC-T925-01 | SECURITY:LOW | A04 | Open, tracked with SEC-T702-08. The Answers path is not reachable while the tool is off; the error-body read is reachable. |
| SEC-T925-02 | SECURITY:LOW | A04/A05 | FIXED by `d5d48810` (on merge; root after T926) |
| SEC-T925-03 | SECURITY:LOW | A04 | Open, new; a one-sentence checklist edit, or track as LOW debt |

## Statuses of the earlier controls
- **SEC-T702-07 (forced stdio):** HOLDS. `--transport stdio` is unchanged and still tested. The new flag comes after it, and the order is asserted.
- **SEC-T702-08 (issue #377):** still open, unchanged.

## Verified and not verified
- **Verified by reading:**
  - the arguments in `servers.yaml`;
  - the tool name;
  - how `config.js` handles the enabled and disabled lists, the refusal of an unknown tool name, and the empty `BRAVE_MCP_ENABLED_TOOLS` case;
  - `.allowUnknownOption()`;
  - commander's `_collectValue` and `handleOptionValue`, which make the command-line value replace the env default;
  - the test re-aim and its 18 in-test mutations;
  - the checklist note and the O-1 fix.
- **Not verified:**
  - commander's rule for ending a variadic list (it does not matter here, because the flag is last);
  - the 4 mirrors, the registry and the drift `_comment`;
  - the brave row in `docs/wiki/mcp-servers.md`;
  - T924's 7 file mutations;
  - the gate runs, which the orchestrator verified and I did not.

## Gate Verdict

**Gate:** security
**Verdict:** PASS

## VERDICT: PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 3 (SEC-T925-01, -02, -03) | 1 (SEC-T925-02, on merge) | 2, tracked as technical debt (owner: orchestrator, next register) |

### Justification
- The flag removes `brave_answers` from the registered tools, and the user's environment cannot undo it.
- The ways it can go wrong fail closed: the server does not start.
- The tests now pin the flag exactly and catch a misspelling, which is the one fail-open path `.allowUnknownOption()` leaves.
- Forced stdio holds, no Immutable Security Constraint is breached, and no control is weakened.
- What remains is LOW: SEC-T925-01, now mostly unreachable, and SEC-T925-03, a gap in the checklist process.

### Conditions
None. Not conditions, but to do:
- the SEC-T925-03 checklist sentence, which can go into this merge request;
- add SEC-T925-01 and SEC-T925-03 to the next register;
- T926, which needs the user's approval at that moment.

### Blockers
None.
