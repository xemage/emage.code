# Security Review T925: Brave MCP pin bump 2.1.5 to 2.2.0 (T924)

## Metadata
- **Task:** T925 (plan-209, § Task Decomposition item 2), security-engineer, read-only
- **Date:** 2026-11-29
- **Based on:** `docs/plans/plan-209-brave-2-2-0-pin-bump.md`; commit `58aa2eae` (parent `4e8136ef`) on `agent/devops-engineer/T924`, worktree `/home/emage/Code/emage/worktrees/agent-devops-engineer-T924`; `docs/tasks/task-T925.md`; `docs/artifacts/security-review-t852-brave-2-1-5-v1.md`; `docs/wiki/mcp-pin-bump-checklist.md`; the orchestrator's evidence record of 2026-11-29; the packed tarballs of `@brave/brave-search-mcp-server` 2.1.5 and 2.2.0 and of `eventsource-parser` 3.1.1 (packed with `--ignore-scripts`, read as text only, never installed or run)
- **User decision (verbatim):** "Bump"
- **Method:** I read files in the worktree, in the main checkout (develop, for comparison) and in the unpacked packages. I ran nothing: no shell, no server, no API key. `grep_content` works only in the main checkout, so I read the package files one by one. Claims I took from T924 or the orchestrator without checking them by reading are marked **(unverified)**.

## Scope and what I read
The change touches 10 files: `docs/wiki/mcp-pin-bump-checklist.md`, `implementation/knowledge/mcp/servers.yaml`, the 4 generated MCP mirrors (only the pin line), `implementation/registry/index.json` (only `generatedAt`), `tests/_baselines/root-install-drift.json`, `tests/functional/test_mcp_package_pins.py` and `tests/functional/test_pin_bump_checklist.py`.

- **Worktree files I read:**
  - `servers.yaml` lines 133-146, the brave entry;
  - `test_mcp_package_pins.py` lines 125-154, compared with develop;
  - `test_pin_bump_checklist.py` lines 94-108, 232-239 and 286-325, compared with develop's grep hits;
  - the checklist, § 1 items 1-3 (lines 12-17) and the § 4 gate line (line 52);
  - the whole drift baseline.
- **Worktree files I did not read:** the 4 mirrors and the registry. For these I rely on the orchestrator's run, in which `sync.mjs --check` and `generate-registry.py --check` both exit 0.
- **2.2.0 package files I read:**
  - `package.json`;
  - `dist/index.js` and `dist/config.js` (lines 1-75);
  - `dist/server.js` and `dist/jsonSchemaDialect.js`;
  - `dist/protocols/index.js` and `dist/protocols/stdio.js`, plus the import block of `dist/protocols/http.js`;
  - in `dist/BraveAPI/`: `index.js`, `request.js`, `chatCompletions.js` and `sse.js`;
  - `dist/tools/index.js`, all of `dist/tools/answers/` (`index.js`, `format.js`, `schemas/input.js`) and `dist/tools/urls.js`;
  - the import blocks of the other 8 tool modules and of `summarizer/format.js`;
  - `dist/testUtils/agentCore.js` (lines 1-40).
- **2.1.5 package files I read:** `package.json` (scripts and dependencies) and `dist/BraveAPI/index.js`.
- **`eventsource-parser` 3.1.1 files I read:** `package.json`, `dist/index.js` and `dist/stream.js`.

## Assessment

### 1. What the bump adds
- **New dependency `eventsource-parser` 3.1.1.** Its `package.json` has no `dependencies` and no `bin`. Its scripts include `prepublishOnly`, `prebuild` and `posttest`, but no `preinstall`, `install` or `postinstall`. Its exports are `.` and `./stream`. I read `dist/index.js` and `dist/stream.js` in full: they are a pure string parser built on `TransformStream`, with no import other than each other and no fs, process, network or env access. Its provenance, its single maintainer, the claim that the sdk already pulls it in as `^3`, and the claim that the latest version is 4.1.3 are all **(unverified)** (T924's `npm view`).
- **New endpoint.** `chatCompletions.js` sends a POST to `${BASE_URL}/res/v1/chat/completions`. `BASE_URL` is the constant `https://api.search.brave.com` in `request.js:3`, the same host as all other calls; no part of the URL comes from the caller. The headers come from `mergeRequestHeaders` with fixed values (`Accept: text/event-stream`, `Content-Type`), so `X-Subscription-Token` is the configured key, as before.
- **The request body.** It is `{...options, messages:[{role:'user', content: query}], stream:true}`. Here `options` is the tool input after zod has validated it against `AnswersInputSchema`: enums for `model` and `safesearch`, ranges for the research fields, and a default `z.object`, which drops unknown keys. That the SDK passes the parsed object, not the raw one, is SDK behaviour I did not trace **(unverified)**. Even if extra keys reached the body, they would go only to Brave's own API: there is no SSRF and no header injection.
- **The streamed read** (`sse.js`): `TextDecoderStream` feeds `EventSourceParserStream()`, which is built with no options. Every non-empty `delta.content` string goes into the `deltas` array. Neither the per-event buffer nor `deltas` has a size cap; see SEC-T925-01. The time bound holds: `AbortSignal.timeout` is 90 s for single search and (300 + 60) s = 360 s in research mode, combined with the client's cancel signal through `AbortSignal.any`.
- **The long-running research call.** `startProgressPings` sends one progress notification at once and then one every 5 s. It catches its own rejection and is stopped in `finally`, so the timer does not leak. The answer is processed only by regex and JSON parsing. `TAG_PATTERN` is anchored and has a single greedy group, so it does not backtrack catastrophically. Citation links are limited to `http(s)` URLs. The tool is on by default; see SEC-T925-02.
- **Returned content.** The answer text is synthesized by an LLM from web data and goes into the agent's context. That is the same indirect prompt-injection class as the existing search and summarizer tools, so no new finding.
- **`dist/testUtils/`.** I traced the runtime chain: `index.js` → `config.js` (`tools/index.js`, `utils.js`) and `protocols/index.js` → `stdio.js` and `http.js` → `server.js` → `tools/index.js` and `jsonSchemaDialect.js`, then the import blocks of all 9 tool modules. None of them imports `testUtils`. `agentCore.js` reads `../../marketplace-revision-release.json`, which is not in the tarball (`files: ["dist"]`), so it is a test helper. I did not read the remaining leaf modules (`params.js`, `schemas/*`, `output.js`, `rebinding.js`) **(partly unverified)**. Result: no finding.
- **Package scripts.** The only change is `build` (`shx …` → `node scripts/build.js`). `prepare` is unchanged, and npm does not run it when installing a registry tarball (npm behaviour, not traced here). The audit uses `--ignore-scripts` anyway.

### 2. SEC-T702-07 (forced stdio): HOLDS in 2.2.0
- `dist/config.js:40` is `.option('--transport <stdio|http>', 'transport type', process.env.BRAVE_MCP_TRANSPORT ?? 'stdio')`. The environment value is only the default, so an explicit flag wins over it. Lines 66-69 accept only `stdio` and `http`.
- `dist/index.js:11` starts HTTP only when `options.transport === 'http'`.
- `servers.yaml:144` is `["-y", "@brave/brave-search-mcp-server@2.2.0", "--transport", "stdio"]`, with `BRAVE_API_KEY` `fromEnv`, `secret: true`, and no `BRAVE_MCP_*` variable.
- The byte-identity of `config.js` and `index.js` with 2.1.5 rests on the orchestrator's `cmp` **(verified by the orchestrator, not by me)**. My own reading of the 2.2.0 files reaches the same result without it.

### 3. SEC-T702-08 (issue #377): STILL OPEN, recorded correctly
- `dist/BraveAPI/index.js:89-98` (`issueRequest`): `fetch(urlWithParams, { headers })` has no `signal` and no timeout, and the call ends in an unbounded `await response.json()`. This covers all 9 GET tools.
- **Change:** the error path now goes through `buildErrorMessage` (`request.js:11-29`), which reads `text()` once. That fixes the "body already consumed" side observation. It is still an unbounded read; see SEC-T925-01.
- The new `brave_answers` path has a timeout, so SEC-T702-08 does not apply to that tool. Its size bound is missing; see SEC-T925-01.

### 4. Tests and controls: none weakened
- **`test_mcp_package_pins.py`:**
  - `BRAVE_ARGS` is moved to 2.2.0, and the comment is extended.
  - `_brave_launch_ok` and `test_brave_entry_is_a_forced_stdio_launch` are unchanged. They still require exactly `--transport stdio`, no other flag, no `--host`/`--port`, and no `BRAVE_MCP_*`.
- **`test_pin_bump_checklist.py`:**
  - The young-pin count goes from 2 to 1. Three new assertions are added: the exact list (`[server-filesystem@2.4.0]`), no `--allow-young @brave/`, and that re-inserting the 2.1.5 exception is refused with "not a current npm pin".
  - The stale-exception mutation now uses filesystem 2.4.0 → 2.3.0 instead of brave 2.1.5 → 2.1.4, so it is kept, not dropped.
  - The dropped-exception mutation is unchanged.
  - The docstring at line 236 is updated.
  - This is stronger coverage than before.
- **Checklist § 4** (line 52): the gate is still `--signatures` with no `--accept`, and it keeps "the `brave` entry must keep `--transport stdio`".
- **Checklist § 1 item 1** records that the brave exception ended. 2.2.0 is 10 days past its publication (2026-11-19), so it needs no exception. The publication date is **(unverified)**; it comes from the plan's facts.
- **The drift baseline:** one `_comment` line and exactly the 4 MCP config paths are added, the same as T851. `test_root_install_parity.py` fails on both undeclared and stale declarations (per the file's own `_comment`).
- **The mutation runs** (6, per the evidence file) **(unverified)**.

### 5. Claims from the evidence file and how I handled them
- **Checked by my reading:**
  - the dependency list and scripts in both `package.json` files;
  - the new endpoint, its host and headers;
  - the timeouts (90 s / 360 s) and the `setInterval` ping;
  - the `issueRequest` state at line 89 (no timeout, unbounded read);
  - the `buildErrorMessage` fix;
  - `eventsource-parser` has no `bin`, no dependencies, no install script and no fs, process, network or env access in `dist/index.js` and `dist/stream.js`;
  - nothing at runtime imports `testUtils` (along the chain listed in § 1);
  - the test re-aim.
- **Not verified by me:**
  - SLSA provenance of 2.2.0 and of `eventsource-parser`;
  - maintainer counts;
  - `eventsource-parser` already being transitive through the sdk, and its latest version being 4.1.3;
  - the `cmp` byte-identity;
  - "no `child_process`" across all of `dist/**` (I read only the files listed above);
  - all audit runs (`audit --audit-level low`, high with `--signatures`, `provenance`, `age`);
  - the unit-test, sync and registry gate runs;
  - the 6 mutation runs;
  - the tool-name grep;
  - the content of the 4 mirrors and the registry.

## Findings

### SEC-T925-01: the Answers streamed read and the error path have no size bound
- **Severity:** SECURITY:LOW
- **Category:** OWASP A04 (Insecure Design, uncontrolled resource consumption)
- **Location:** `dist/BraveAPI/sse.js:27-48` and `dist/BraveAPI/request.js:14` of `@brave/brave-search-mcp-server@2.2.0`.
- **Description:**
  - `new EventSourceParserStream()` is built without `maxBufferSize`, so one event without a line end grows the parser buffer without limit. `eventsource-parser` 3.1.1 supports the option (`dist/index.js:37-42`).
  - `deltas` collects every content chunk with no total cap.
  - `buildErrorMessage` reads a whole error body with `text()` and puts it into the tool's error message.
- **Impact:**
  - Memory growth in the local MCP process, which can end in a crash, for up to 90 s, or 360 s in research mode.
  - This needs a misbehaving or compromised `api.search.brave.com` reached over TLS. A caller cannot cause it.
  - It is the same threat class as SEC-T702-08, and smaller because the time is bounded.
  - It is not reachable unless the key has an Answers plan.
- **Remediation:**
  - Upstream: either add it to issue #377 or open a new issue. Ask for a `maxBufferSize`, a cap on total delta length and a capped error-body read.
  - Locally: track it with SEC-T702-08 in batch P, and re-check it at every brave bump. There is no harness-side fix short of patching the vendored package, which this project does not do.
- **Code example (upstream):**
  ```js
  // Before
  .pipeThrough(new EventSourceParserStream());
  // ...
  deltas.push(content);
  // After
  const MAX_EVENT_CHARS = 1_000_000, MAX_TOTAL_CHARS = 4_000_000;
  .pipeThrough(new EventSourceParserStream({ maxBufferSize: MAX_EVENT_CHARS }));
  // ...
  total += content.length;
  if (total > MAX_TOTAL_CHARS) throw new Error('Streaming response exceeded the size limit');
  deltas.push(content);
  ```

### SEC-T925-02: new paid, long-running tool `brave_answers` is on by default
- **Severity:** SECURITY:LOW
- **Category:** OWASP A04 (Insecure Design; least functionality) / A05
- **Location:** `dist/server.js:18-23` and `dist/tools/answers/index.js` of 2.2.0. On our side, `implementation/knowledge/mcp/servers.yaml:133-146`: `denyUnlessGranted: false`, and no `--enabled-tools`/`--disabled-tools`.
- **Description:**
  - Every tool in `tools/index.js` is registered unless the user filters it, so the bump adds `brave_answers` to the server. In research mode one call can run up to 360 s and up to 50 searches (`research_maximum_number_of_queries` ≤ 50), billed to the user's Brave key.
  - Where the server is reachable is taken from the AGENTS.md text and not checked in the mirrors **(unverified)**:
    - on Claude Code and Copilot, by the session;
    - on Opencode, by every generated agent, because brave is exempt from the per-agent deny by the user's decision of 2026-10-16.
- **Impact:**
  - Cost and quota use on the user's key, for example from a prompt-injected or looping agent. It also adds one more channel that returns web-derived LLM text into the agent's context.
  - It adds no data access, file access or new host.
  - Without an Answers plan, the call fails at the API.
- **Remediation:** a user decision; either option is acceptable.
  - (a) Accept and document it. Name `brave_answers`, its research mode and the cost note in the brave row of the MCP docs and in checklist § 1.
  - (b) Turn it off at launch, for example `args: [..., "--transport", "stdio", "--disabled-tools", "brave_answers"]`. Re-aim `_brave_launch_ok` to allow exactly that one added flag and value, and keep the ban on every other flag and on `BRAVE_MCP_*`.

  Either way, track it as LOW debt in the next register.
- **Code example (option b):**
  ```yaml
  # Before
  args: ["-y", "@brave/brave-search-mcp-server@2.2.0", "--transport", "stdio"]
  # After
  args: ["-y", "@brave/brave-search-mcp-server@2.2.0", "--transport", "stdio", "--disabled-tools", "brave_answers"]
  ```

### Points T924 raised that need no finding
- **`eventsource-parser` exact 3.1.1 while 4.1.3 is newest:** no finding.
  - No advisory is known (the audit at `low` is clean **(unverified)**).
  - 3.x is the major line that the sdk's `^3` range requires.
  - Brave's exact pin delays fixes only as it already does for the sdk and zod.
  - The release-gate audit catches any future advisory.
- **The timeout on the Answers path:** present and correct (§ 1). This is an improvement on the GET path.

### Observation outside security (for the tech lead, no SEC id)
- **O-1:** checklist § 1 item 2 (worktree line 15) still says "the pinned `@brave/brave-search-mcp-server@2.1.5` … is the first brave version with a provenance attestation". "First" is still true, but "the pinned" is stale, because 2.2.0 is the pin now. Line 16 does record the 2.2.0 provenance, so nothing is lost. This is a wording fix only.

## Finding statuses
- **SEC-T702-07 (forced stdio):** HOLDS in 2.2.0 (§ 2).
- **SEC-T702-08 (issue #377, batch P):** STILL OPEN, unchanged in substance for the 9 GET tools (`index.js:89-98`: no timeout, unbounded `json()`). The error-path "body already consumed" side observation is fixed. `brave_answers` has a timeout; its size bound is SEC-T925-01.
- **SEC-T756-07 (LOW, server-filesystem moderates):** not affected.

| ID | Severity | Category | Location | Status |
|----|----------|----------|----------|--------|
| SEC-T925-01 | SECURITY:LOW | A04 | 2.2.0 `dist/BraveAPI/sse.js:27-48`, `request.js:14` | Open; track with SEC-T702-08 (batch P), upstream |
| SEC-T925-02 | SECURITY:LOW | A04/A05 | 2.2.0 `dist/server.js:18-23`; `servers.yaml:133-146` | Open; user decision (a) or (b), track as LOW debt |

## OWASP coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01 Broken Access Control | Yes (no grant changed; mirrors not read, gates pass (unverified)) | 0 |
| A02 Cryptographic Failures | Yes (key still `fromEnv`/`secret: true`; same header; HTTPS constant host) | 0 |
| A03 Injection | Yes (body from zod-validated input; no shell; no `child_process` in the runtime files read) | 0 |
| A04 Insecure Design | Yes | 2 (SEC-T925-01, -02) |
| A05 Security Misconfiguration | Yes (`--transport stdio` kept and tested) | 0 new (SEC-T925-02 also maps here) |
| A06 Vulnerable Components | Yes (new dependency read; audit results unverified) | 0 |
| A07 Auth Failures | Yes (HTTP/OAuth paths still unused under stdio) | 0 |
| A08 Data Integrity Failures | Yes (SLSA provenance claimed for both packages (unverified); `--signatures` stays in the gate) | 0 |
| A09 Logging & Monitoring | Yes (no logging change; the error message carries the response body, not the key) | 0 |
| A10 SSRF | Yes (new endpoint on the same constant host; no caller-controlled URL) | 0 |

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
| LOW | 2 new (SEC-T925-01, -02) | 0 | 2, tracked as technical debt (register, owner orchestrator) |

### Justification
- No CRITICAL, HIGH or MEDIUM finding.
- The forced-stdio control (SEC-T702-07) holds and is still tested exactly.
- SEC-T702-08 is recorded correctly and is unchanged in substance.
- The new dependency is a dependency-free pure parser.
- The new endpoint is on the existing constant host with the existing headers, and it has a timeout.
- Nothing at runtime imports `testUtils` along the traced chain.
- The test re-aim keeps every assertion and adds three, and the drift declaration is exact.
- No Immutable Security Constraint is breached, and no required control is omitted or weakened.
- The two LOW findings are defence-in-depth and least-functionality gaps. Per `validation-gates` § Verdict Rules they are tracked as technical debt.

### Conditions
None. Follow-ups that are not conditions:
- Enter SEC-T925-01 and SEC-T925-02 in the next tracked-debt register.
- Ask the user the SEC-T925-02 question, (a) or (b).
- T926, the root refresh, needs the user's approval at that moment. Until it runs, this checkout launches 2.1.5.

### Blockers
None.

## Orchestrator addendum (2026-11-29)

- **Verified after this review:** `dist/config.js` of 2.2.0 defines `--disabled-tools <names...>` (line 42) beside `--enabled-tools` (line 41), with `BRAVE_MCP_DISABLED_TOOLS` and `BRAVE_MCP_ENABLED_TOOLS` as defaults, and refuses both together (line 56). Option (b) of SEC-T925-02 is therefore available at the pinned version. The orchestrator also verified, before this review, the 2.2.0 provenance (SLSA v1) and the `cmp` identity of `dist/config.js`, `dist/index.js` and `dist/utils.js` with 2.1.5.
- **O-1** (checklist § 1 item 2 wording "the pinned 2.1.5"): for the next checklist edit.
