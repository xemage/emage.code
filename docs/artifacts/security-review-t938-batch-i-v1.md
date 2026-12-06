# Security Review: T938, batch I (T936 installer, T937 generator and Python)

**Based on:** `docs/plans/plan-215-batch-i.md`; `docs/tasks/task-T938.md`; `docs/artifacts/security-review-t722-t725-batch-a-v1.md`; `docs/artifacts/security-review-release-v10-v1.md`; `docs/artifacts/security-review-t780-gemini-removal-v1.md`; `docs/artifacts/tracked-debt-register-v5.md`, `-v12.md`, `-v17.md`, `-v20.md`, `-v28.md`.
**Reviewed:** branch `agent/devops-engineer/T936` at head `684852bf`, which merges `agent/backend-developer/T937`. The base is `origin/develop` `246282f4`, the plan commit is `644a52eb`. Part A: commits 0bdc7372, b46a7ca7, 2d9b2d72, 697fd19e. Part B: commits 216167c0..888b2c25.
**Method:** read-only. I read the changed files in the worktree, and the source findings in `docs/artifacts` of the main checkout. I had no shell and no `git diff`, and the `grep_content` tool only works inside the main checkout, so I did not run any test or mutation. Coverage limits are stated under C1.

## Summary
- **Risk Level:** LOW
- **Findings:** 0 CRITICAL, 0 HIGH, 0 MEDIUM, 2 LOW (both new: SEC-T938-01, SEC-T938-02)
- **Status:** CONDITIONAL_PASS

Nothing is weakened. Each control that changed is now stricter or equally strict:
- the authoringOnly filter now fails closed;
- the marker path refuses a symlink;
- the manifest reader no longer blocks on a FIFO;
- argv echoes are escaped;
- the generator refuses unknown MCP tokens, placeholders outside `args`, and MCP files that lie physically outside their base;
- a `..` in the text of a dangling link is refused;
- the context-retriever server starts with a one-line error instead of a traceback.

## 1. Ruling per id (25)

### Part A (T936)

| Id | Ruling | Basis |
|---|---|---|
| SEC-T725-02 | **Fixed** | `scripts/authoring-only-paths.py` fails closed: exit 1, one `error:` line, nothing on stdout. These are errors, not an empty list: a missing or unreadable manifest, a manifest that is not an object, a missing or non-list `authoringOnly` or `files` key, a `platform` that is not a plain name, and a `platforms/<p>.json` whose `outputDir` is not the tree (`:36-69`). Each entry must be a plain relative path without `..`, be listed in `files`, lie directly in `fileMap.commands.dir` (a platform without a commands dir may list nothing), and not be under a kept name (`:72-83`). `install.sh:1630-1653` runs the check for every selected platform before the first write (`:1765`), dry-run included, and checks again at removal (`:1668`, `|| exit 1`). Tests: `test_install_command_audience.py:359-438` (missing key, missing `files`, missing manifest, parent path, absolute path, newline, not in files, outside the commands dir, nested, the directory itself, a cline tree without commands, and every shipped manifest passes). One residual is SEC-T938-01. |
| SEC-T762-05 | **Fixed** | The timing condition: SEC-T725-02 was done first in this batch (plan-215 § Task Decomposition) and is now fixed. |
| SEC-T725-01 | **Fixed.** Comparing directories is accepted. | `install.sh:1664` (tree) and `:1672` (the entry's directory) compare with `-ef` and remove nothing from a directory that is the source's own. **Ruling on comparing directories rather than files:** correct, and more precise than the original "skip any file that is the same file" advice. `rm` unlinks a name in a directory, so the source's name is lost only when the directory is the same one. A hard link to the source file in a separate target directory is a different name; removing it leaves the source intact, and keeping it would leave an authoring-only command in the target. Tests: `test_install_command_audience.py:278-331` (aliased tree, aliased commands dir, plain copy and hard link). The residual stays as originally graded (contrived): a target commands directory bind-mounted onto another platform's source commands directory is not detected. |
| SEC-T725-03 | **Fixed** (refused, not just documented) | `guard_authoring_marker` (`install.sh:1581-1593`) runs before the first write in every mode (`:1767`). It refuses a symlink, existing or dangling, at `implementation`, `implementation/registry` and `.../index.json`. `target_is_authoring_checkout` (`:1570-1577`) repeats the `-L` checks, so the marker can never be true through a link. If the marker is not a regular file, `-f` is false, so authoring-only commands are withheld (fail-safe). Tests: `test_install_command_audience.py:252-275`, covering `--projections-only` (only this guard can fire there) and `--update`. |
| TL-T753-06 | **Ruled: no reader. I accept the agent's ruling.** | The `files` list in a target's manifest still names the withheld command. Readers of `.generated-manifest.json`: `install.sh` reads only the source-side manifest under `$IMPLEMENTATION/<tree>` (`:1631`), plus `"platform"` of a removed platform's folder (`manifest_declares_platform`); `context_retriever.py:209-224` reads only `platform`; `sync.mjs:1386` writes it. No code reads `files` from a target. A future reader must subtract `authoringOnly`. |
| SEC-T780-04 | **Fixed** | `manifest_declares_platform` (`install.sh:1302-1321`) opens the file with `O_RDONLY\|O_NONBLOCK\|O_NOFOLLOW\|O_NOCTTY`, checks `S_ISREG` on `fstat` of that same descriptor (no race between check and use), and reads at most 1 MiB. Its regex excludes `\n`, which matches what line-based `grep [[:space:]]` matched before. Tests: `test_install_removed_platform_v11.py:651-671` (FIFO, symlink, missing file, directory, regular file, another platform) and `:643-648`. |
| SEC-T780-07 | **Fixed** | `ascii_printable` is now applied to the raw argv echoes at `install.sh:150`, `:152` and `:169` (unknown option), and at `:200` and `:242` (`--platform`). It works byte by byte under a local `LC_ALL=C`. |
| SEC-T780-03 | **Fixed** (test heuristic; residual is SEC-T938-02) | `TestNoticeBodiesNeverWrite` (`test_install_removed_platform_v11.py:624-641`) scans every body line of the three notices, `previous_install_detected` and `manifest_declares_platform`. It looks for write or delete commands outside `echo` lines and for any redirection other than `>&2`. It also asserts that the only `open` is the single `os.open`. |
| TL-T780-03 | **Fixed, within ADR-014 D4.4** | Detection is shared in `previous_install_detected` (`install.sh:1328-1336`). Each notice keeps its own message and its own sidecar test (`-f` for cursor, `-e` for pi and gemini), as before. |
| TL-T780-06 | **Fixed** | `run_in_own_group` (`test_install_removed_platform_v11.py:55-66`) uses `start_new_session=True` and, on timeout, `killpg(SIGKILL)` on the whole group. |

### Part B (T937)

| Id | Ruling | Basis |
|---|---|---|
| SEC-T722-01 | **Fixed** | `resolveLinkText` (`sync.mjs:1216-1240`) resolves the text one component at a time from the physical parent. A `..` after an existing component applies to its real path, as the kernel does. A `..` after a missing component is refused. Any error other than ENOENT/ENOTDIR is refused. Test: `test_sync_symlink_hop_limit.py:63-69`. |
| SEC-T722-02 | **Fixed. The equivalent-mutant claim is accepted.** | `MAX_LINK_HOPS = 40` with the check before the increment (`:1273-1274`): the 40th link is followed and a 41st is refused. Tests: 40 links pass, 41 are refused (`:52-61`). **Ruling on "41-hop bound is an equivalent mutant":** I accept it. `fs.realpath` uses libuv's realpath(3), which counts every link on the path (40 on glibc/Linux, 32 on macOS) and reports ELOOP before the hand loop can take a 41st hop. The hand loop only takes a hop when realpath reports ENOENT. After SEC-T722-01, a hop's text can no longer stop realpath early through `missing/..`, which is how T723 reached the bound. So every layout I could construct is refused by ELOOP first. The bound stays as a defensive limit and must not be removed. The loosened assertion (the bound's own message, replaced by `(ELOOP)`) has a stronger replacement: the 40/41 boundary is now pinned end to end. |
| SEC-T722-03 | **Fixed in code.** Test coverage not located; see C1. | `refuseUnknownMcpTokens` / `validateAgentMcpTokens` (`sync.mjs:837-858`) refuse a token whose server is not an own key of `servers.yaml` (`hasOwnProperty`, case-sensitive, so `mcp__Memory` is refused). They also refuse an object-form `tools` map that holds any `mcp__` key. `test_mcp_tool_name_mapping.py:146-182` now defines its fixture servers (`srv`, `my.server`). That is an equal replacement: the rendering cases still run, on valid tokens. |
| SEC-T722-05 | **Fixed** | `assertMcpFilesPhysicallyInside` (`sync.mjs:1189-1201`), called at `:1311` before the first write. Every MCP file and sidecar must lie, in its physical case-folded form, strictly under the physical ROOT, and also under its physical `outputDir` unless it is `.mcp.json` or `.vscode/mcp.json`. The race after the check is documented and unchanged (`:1249-1252`). |
| TL-T819-04 | **Fixed** | `validateArgPlaceholders` (`sync.mjs:255-277`) scans every string of a server entry, object keys included. A whole `{{platformDir}}` item of `args` is the only accepted place. |
| TL-T780-04 | **Not verified as fixed (nit)** | The new comment line `sync.mjs:1247` is itself about 170 characters long. I did not find which line the original 146-character comment was. Tech-lead item; no security impact. |
| TL-T773-02 | **Not verified (nit)** | Rename of a test still named "dropped": not located without a diff. No security impact. |
| TL-T773-03 | **Not verified (nit)** | Rationale wording: not located. No security impact. |
| TL-T773-04 | **Fixed (nit)** | `sync.mjs:834-835` states that "selected" means `selectedFor`. |
| TL-T780-05 | **Not verified (nit)** | Docstring: not located. No security impact. |
| SEC-T724-01 | **Fixed** | `_ref_for` (`merge-mcp-json.py:121-131`) chooses the reference form per wrapper: `servers` gives `${env:X}`, `mcp` gives `{env:X}`, and `mcpServers` is judged from the generated source (Cline or Claude Code), with either form accepted only when the source shows neither. Only the "differs" notice depends on this; pruning does not. |
| TD-T724-01 | **Fixed** | `GENERATED_LITERALS` (`:114-118`) is keyed by server and key, so an unedited generated literal does not read as edited. An edited value (for example `GITLAB_PERMISSION_MODE: full`) still does. The comment says a guard test checks that the list is complete. |
| SEC-T722-04 | **Fixed** | Redaction was already done by T797/T831/T834/T835 (`context_retriever.py:96-120`). The new part: `server.py:139-145` catches `RemoteResolutionError` at startup, prints one line (`<prog>: <redacted message>`) and returns 2, with no traceback. |
| SEC-T835-03 | **Fixed** | `context_retriever.py:155-172`: `subprocess.run` without `text=True`. Only `stdout` is decoded as strict UTF-8; git's `stderr` is never decoded, so a failed git call raises the "could not resolve" error, not the UTF-8 one. |
| TD-T888-01 | **Fixed** | `_scrubbed` (`test_memory_indexing_pipeline.py:468-473`) removes both forms of the temporary path (as given and `realpath`), then lower-cases. The temporary prefix is forced to `t937-bob-` (`:462`), so a check that skips scrubbing now fails every run instead of by chance. The comparison is still case-insensitive, so it is not weaker than the old `stderr.lower()`. |

## 2. New findings

### SEC-T938-01: the kept-name check compares only the first path component
- **Severity:** SECURITY:LOW
- **Category:** OWASP A04 (Insecure Design), defence in depth
- **Location:** `scripts/authoring-only-paths.py:81` (`rel.split("/", 1)[0] in kept`); `SAFE` at `:28`.
- **Description:** `install_tree_into` passes the kept names to rsync as `--exclude=<name>`. Without a `/`, rsync matches that pattern against the last component at any depth, and the cp fallback mirrors this (`install.sh:622-643`). So for `.github`, a file named `CODEOWNERS` or `copilot-instructions.md` anywhere in the tree is the project's own. The new check only looks at the first component. A generated entry `prompts/copilot-instructions.md` (in `files` and in the commands dir) would pass, and `withhold_authoring_only` would then `rm` a file that rsync had protected as project-owned. Separately, `SAFE` lets a `.` component through, so `commands/.` passes if it is listed in `files`. `rm -f` refuses `.`, so this aborts mid-install rather than deleting anything.
- **Exploitability:** not reachable today. The commands extensions (`.md`, `.prompt.md`) cannot form any kept name, and the manifest comes from the trusted generator.
- **Remediation:** refuse an entry when any of its components is a kept name, and refuse `.` components.
  ```python
  # Before
  if rel.split("/", 1)[0] in kept:
  # After
  parts = rel.split("/")
  if "." in parts:
      return "is not a plain relative path"
  if any(part in kept for part in parts):
      return "is under a project-local name that the installer keeps"
  ```
  Add a unit case: `kept=("copilot-instructions.md",)`, entry `commands/copilot-instructions.md` in `files`, refused.
- **Owner:** devops-engineer. **Track** as tracked-LOW in the next register.

### SEC-T938-02: the notice-body scan's write/delete list is incomplete
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (Integrity: verification strength)
- **Location:** `tests/functional/test_install_removed_platform_v11.py:615` (`WRITE_OR_DELETE`)
- **Description:** The list has no `unlink`, `truncate`, `dd` (`of=`), `shred`, `install` or `find -delete`. A future edit that writes or deletes through `$dir` with one of these would pass the source scan. The `>` redirection check and the `open(` check close most other routes, and the snapshot tests still catch any change at run time. So this is a gap in a heuristic, not in the installer.
- **Remediation:** extend the regex to `\b(rm|rmdir|unlink|mv|cp|rsync|mkdir|tee|touch|truncate|dd|shred|install|chmod|chown|ln|sed|install_tree_into|run)\b|-delete\b`. Add a mutation case that injects `unlink "$dir/x"` into a copy of a notice body and expects the scan to fail.
- **Owner:** devops-engineer. **Track** as tracked-LOW.

## 3. Conditions
- **C1 (verification):** the orchestrator confirms, in its own diff-scope check:
  - (a) tests exist that run the generator and expect a refusal for an unknown server, for a letter-case variant (`mcp__Memory`) and for an object-form `tools` map with an `mcp__` key, each with nothing written;
  - (b) every assertion removed or loosened in `tests/functional/test_mcp_agent_denials.py` has an equal or stronger replacement.

  Owner: orchestrator. Deadline: before the MR is merged. If (a) is missing, that is a MEDIUM gap in test coverage (the control is untested) and must be added before merge.
- SEC-T938-01 and SEC-T938-02: tracked-LOW, owner devops-engineer, next register, under the user's LOW policy.

## 4. Migration notes for the next release document
1. **Installer, every mode including `--dry-run`:** the install now stops with exit 1, writing nothing, when a selected platform's generated `.generated-manifest.json` in the source tree is missing, has no `authoringOnly` or `files` key, holds an entry outside the commands directory or not in `files`, or when `platforms/<p>.json` does not name the tree as its `outputDir`. This used to be read as "withhold nothing". It affects forks and hand-built `implementation/` trees. Fix: `make sync`.
2. **Installer:** a symlink at `implementation`, `implementation/registry` or `implementation/registry/index.json` in the target is now refused in every mode, `--projections-only` included. It used to be followed silently or ignored.
3. **Installer:** when the target tree or its commands directory is the source's own directory (a bind mount), withholding now skips with a `note:` instead of deleting from the source mirror.
4. **Generator (authoring and forks):** `sync.mjs` now stops before the first write on any of these:
   - an agent MCP token whose server `servers.yaml` does not define, letter case included;
   - an object-form `tools` map with an `mcp__` key;
   - `{{` or `}}` in any `servers.yaml` string other than a whole `{{platformDir}}` item of `args`;
   - an MCP config or sidecar that lies physically outside ROOT or its `outputDir`;
   - a symbolic link whose text has `..` after a missing component.
5. **context-retriever MCP server:** when no index directory can be derived at startup (no or unusable `origin` remote), it now exits with code 2 and one stderr line instead of a Python traceback. The client log shows one line.
6. **`merge-mcp-json.py` notices (no change to what is written):** a retired server entry whose reference form is not the one the generator writes for that client now gets the "differs" note. An unedited generated literal (for example `GITLAB_PERMISSION_MODE: modify`) no longer gets it.

## 5. Recommendations (priority order)
1. Close C1 before merge.
2. SEC-T938-01: check every component against the kept names and refuse `.` components.
3. SEC-T938-02: extend the scan list and add a mutation case.
4. Keep `MAX_LINK_HOPS` as a defensive bound. Note in a comment that the 40/41 tests prove the end-to-end refusal, not the bound itself.

## Compliance Checklist
- [x] OWASP Top 10 reviewed
- [x] Authentication secure (not in scope)
- [x] Authorization enforced (MCP grant tokens are now refused when unknown)
- [x] Input validation complete (manifest list, argv echoes, placeholders, link text)
- [x] Secrets management verified (remote userinfo, query and fragment are redacted; no secret read)
- [x] Dependencies audited: not applicable, no dependency changed
- [x] Security headers configured: not applicable
- [x] Logging appropriate (one-line startup error, escaped echoes)

## VERDICT: CONDITIONAL_PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 2 (new) | 0 | 2 |

Batch ids: 19 fixed, 1 ruled (TL-T753-06, no reader, accepted), and the SEC-T722-02 equivalent mutant accepted. Four tech-lead nits are not verified (TL-T780-04, TL-T773-02, TL-T773-03, TL-T780-05); they have no security impact.

### Justification
Every security id in batch I is fixed, and every changed control is stricter or equally strict. The fail-open path of the authoringOnly filter, the reason SEC-T725-02 was marked "do first", is closed and checked before the first write. The two new findings are LOW and not reachable with the current generator output. The verdict is conditional, not PASS, because I could not confirm test coverage for the SEC-T722-03 refusals or the replacements in `test_mcp_agent_denials.py` with the tools I had (C1).

### Conditions
- C1: owner=@orchestrator, remediation=confirm the SEC-T722-03 refusal tests and the replacements for the loosened assertions in `test_mcp_agent_denials.py`, deadline=before merge of the batch-I MR.
- SEC-T938-01: owner=@devops-engineer, remediation=check every component against kept names and refuse `.`, deadline=next sprint (tracked-LOW).
- SEC-T938-02: owner=@devops-engineer, remediation=extend `WRITE_OR_DELETE` and add a mutation case, deadline=next sprint (tracked-LOW).

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 0 |
| A02: Cryptographic Failures | Yes (no change) | 0 |
| A03: Injection | Yes (argv echoes, placeholders) | 0 |
| A04: Insecure Design | Yes | 1 (SEC-T938-01) |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes (no dependency change; no audit run) | 0 |
| A07: Auth Failures | Yes (not in scope) | 0 |
| A08: Data Integrity Failures | Yes | 1 (SEC-T938-02) |
| A09: Logging & Monitoring | Yes (redaction, one-line error) | 0 |
| A10: SSRF | Yes (not in scope) | 0 |

## Orchestrator addendum (2026-12-06): condition C1 closed

- **C1 (a):** `tests/functional/test_mcp_tool_name_mapping.py:362-388` runs the generator for `mcp__nodef__two` (unknown server), `mcp__GitLab__get_issue` and `mcp__SRV` (letter-case and bare variants) and object-form `tools` maps with `mcp__srv__two: true` and `: false`, each with and without `claude-code.json` (so `.cline` would otherwise be written first). Each asserts a non-zero exit, the agent name and the reason on stderr, and `written == []` ("nothing may be written when the run is refused"). Present.
- **C1 (b):** the only change to `tests/functional/test_mcp_agent_denials.py` is in `test_no_flags_means_no_false_entries`: the run now generates only the `plain` agent (`agents={"plain": "[read]"}`), because the other fixture agents name servers that its `servers.yaml` does not define. Its two assertions (exit 0; `plain` has no tool entries) are unchanged. Equal.
- **The four nits the reviewer could not locate:** TL-T780-04: the 146-character `denyTools` comment line is removed (re-wrapped in `c43943be`); a new 160-character comment line at `sync.mjs:1247` came with SEC-T722-05 (the file already holds other lines over 140; no rule enforces a width; nit, no id). TL-T773-02: the test is now `test_kept_literal_and_literal_path_notes` (`test_merge_mcp_json_guards.py:138`). TL-T773-03 and TL-T780-05: `69b26878`. All four fixed.

With C1 closed, the verdict reads as PASS for merge; SEC-T938-01 and SEC-T938-02 go to the next register as tracked-LOW.
