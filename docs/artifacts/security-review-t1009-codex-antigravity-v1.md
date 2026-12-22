# Security review T1009: Codex, Antigravity, the owned-file installer, T1011 and T1013

**Based on:** merge request !775 at `5901728ae3eab9fef5f1f879784ee22bb134fec4` (base `793ec8d6`); `docs/plans/plan-240-codex-antigravity.md`; `docs/decisions/ADR-019-add-codex-and-antigravity.md` (proposed); `docs/decisions/ADR-014-drop-gemini-platform-support.md`; `docs/artifacts/security-review-t775-gemini-scoping-v1.md`; `docs/tracked-debt.md`; skill `validation-gates` § Verdict Rules; the vendors' pages downloaded on 2026-12-22.
**Reviewer:** security-engineer, read-only, 2026-12-22. No shell: no test, generator, installer or client was run. "The vendor says" means the downloaded page.

## Summary

- **Risk level:** MEDIUM
- **Findings:** 0 CRITICAL, 0 HIGH, 4 MEDIUM, 4 LOW
- **Status:** FAIL at this commit. The only reason is SEC-T1009-01: three documents tell the user to keep tokens in plain text on disk, which Immutable Security Constraint 6 forbids. It is a text fix. With it the verdict becomes CONDITIONAL_PASS; a check of the edited lines is enough.

| Question | Answer |
|---|---|
| 1 Codex | Honest about most of it, not yet sufficient. It is not the Gemini case (there the client enforced a tool list per agent and we dropped it), but two enforced means exist and are unused: `enabled_tools` for a server, and feature switches in an agent file. SEC-T1009-02, a finding of its own |
| 2 Antigravity | The reading of `tools` and `excludeDefaultComponents` is right. Leaving out the default prompt sections may also leave out `AGENTS.md` (SEC-T1009-04). Every agent can read the token file, not only those with a shell (SEC-T1009-03). The default `commandExecutionPolicy` is right |
| 3 Secrets | No generated file, record or message carries a value. The documents are the problem (SEC-T1009-01); one missing warning (SEC-T1009-08) |
| 4 Installer | Sound. No write or delete outside the tree, no followed link, no loosened mode, no refusal after a write found. The adoption rule is acceptable; the documents must say it |
| 5 Generator | Sound. The TOML escaping is right, and no MCP name reaches an Antigravity tool list |
| 6 Claude Code | No control is weakened |
| 7 Benchmark runner | Fine |
| 8 Documents | Several statements are wrong, in both directions (SEC-T1009-01, -03, -05, -06, -07) |
| 9 Debt file | Exact texts below. The scope of two accepted risks grows with the next release |

## Findings

### SEC-T1009-01 Antigravity documents tell the user to store tokens in plain text

- **Severity:** SECURITY:MEDIUM, and a breach of Immutable Security Constraint 6, so it blocks the merge whatever its grade
- **Category:** A02
- **Location:** `implementation/PREREQUISITES.md:76`; `implementation/SECURITY.md:27`; `docs/wiki/antigravity-setup.md:98`, `:100`, `:107`, `:109`
- **Description:** The texts say to add the value of `BRAVE_API_KEY`, `TOOLRADAR_API_KEY`, a GitLab token or the CWSO bearer token to `~/.gemini/config/mcp_config.json`, "plain text at rest there: file mode 0600". The user rejected that position on 2026-10-24 (D-3, SEC-T665-03). `SECURITY.md:47` and `PREREQUISITES.md` "File mode" say that a plaintext secret at rest is acceptable only on a disk that the user has encrypted. The new texts drop that condition.
- **Impact:** A user who follows the guide keeps long-lived credentials unencrypted on disk. On the Antigravity CLI every agent can read that file (SEC-T1009-03).
- **Remediation:** For GitLab no secret is needed in the file, because the server takes a path.

`PREREQUISITES.md:76`, replace "For Antigravity a value belongs in your personal `~/.gemini/config/mcp_config.json`, never in the project file; it is plain text there." with:

> For Antigravity, first check whether your client passes its own environment to the servers. If it does not, put `GITLAB_PERSONAL_ACCESS_TOKEN_FILE` (a path, not a secret) and `GITLAB_API_URL` into the `env` of an entry of your own in `~/.gemini/config/mcp_config.json`. Do not write a token or an API key into that file: it is a plaintext secret at rest (Immutable Security Constraint 6), acceptable only on a disk that you have encrypted. Without one, let a wrapper command read the key from a file in memory (`docs/wiki/antigravity-setup.md`, "Environment variables"), or do not use the server. Never put a value into the project file.

`SECURITY.md:27`, replace "and a value you need goes into your personal `~/.gemini/config/mcp_config.json`, never into the project file (plain text at rest there: file mode 0600, never committed)." with:

> and a value never goes into the project file. Your personal `~/.gemini/config/mcp_config.json` is plain text too: the rule at the end of this section applies to it (only on a disk that you have encrypted; otherwise the path of a file in memory, or a wrapper command that reads one).

`antigravity-setup.md:98`, replace the first sentence with:

> The personal file keeps the bearer token as plain text at rest. Immutable Security Constraint 6 forbids that on a disk that you have not encrypted, and the vendor documents no other way to pass this header. So use `cwso` on Antigravity only on an encrypted disk, with file mode 600.

`antigravity-setup.md:100`, add after the second sentence:

> Do not pass a secret with these flags: it lands in that file and in your shell history.

`antigravity-setup.md:107` and `:109`, replace both items with:

> - `brave` needs `BRAVE_API_KEY`, `toolradar` needs `TOOLRADAR_API_KEY`, and `gitlab` needs a token. None of them has its name in the project file. Check first whether your Antigravity passes its environment to the servers. If it does not:
>   - **GitLab:** put `GITLAB_PERSONAL_ACCESS_TOKEN_FILE` and `GITLAB_API_URL` into the `env` of an entry of your own in `~/.gemini/config/mcp_config.json`. The first is a path to a file in memory, not a secret.
>   - **Brave and Toolradar:** keep the key in a mode 0600 file in memory and let a wrapper read it (not run): `"command": "sh", "args": ["-c", "BRAVE_API_KEY=\"$(cat /run/user/<uid>/brave/key)\" exec npx -y @brave/brave-search-mcp-server@2.2.0 --transport stdio --disabled-tools brave_answers"]`.
> - Do not write a token or an API key into the personal file. It is a plaintext secret at rest, acceptable only on a disk that you have encrypted. Never put a value into the project file.

- **Owner and due:** technical-writer; before this merge request merges.

### SEC-T1009-02 Codex: the limits of a role are text, and two enforced means are not used

- **Severity:** SECURITY:MEDIUM
- **Category:** A01
- **Location:** `implementation/scripts/sync.mjs:1154-1167` (`emitMcpCodex`), `:1503-1538` (`codexLimits`, `syncCodexAgents`); ADR-019 table row "Tool limit for one agent"; `docs/wiki/codex-setup.md:130`, `:147`
- **Description:** A Codex agent inherits the servers, the sandbox and the approvals of the session, and an agent file cannot change them. So an agent without a GitLab token in its source list can call every GitLab tool that `modify` allows, merges included, after one approval. A read-only role can edit files in the workspace without any question. ADR-019 says "none" for the tool limit of one agent. That is not exact:
  1. `enabled_tools` is an allow list for a server. T775 recommended the same thing for Gemini as option 2: the union of the GitLab tools that any agent holds (44 tools).
  2. An agent file may set `features.apps`, `features.plugins`, `features.memories`, `features.request_permissions_tool` and `features.shell_tool` to `false`. The guide names them and says that emage.code sets none. No role holds the user's connectors, and none may ask for more permissions.
- **Comparison with ADR-014:** Not the same case. Gemini enforced per-agent lists, the generator dropped them, and nothing said so. Codex has no per-agent list for MCP tools, the agent files say so, and six servers are set to `prompt`. The remainder is of the class SEC-T658-01, which was closed by removal at v11.0.0, so this is a new finding and not part of an accepted one. SEC-T660-01 covers a shell with the token, not this.
- **Not a missing required control:** `security-guidelines.md` § Permission Enforcement Rules gives the enforcement to the Orchestrator before the task assignment. That does not change here.
- **Impact:** A prompt-injected agent of any role is one approval away from `merge_merge_request`, `push_files` or `create_tag`, and can reach the user's connectors.
- **Remediation:** Generate both. `shell_tool` stays on: all 28 roles read files, and the pages read name no separate tool for that.

```js
// SEC-T1009-02: the tools of a server that at least one agent holds. Codex gives every agent the whole server, so the
// server is cut to this union. No entry for a server that an agent holds as a whole (`mcp__memory`).
async function grantedToolUnions() {
  const unions = new Map();
  for (const file of await walk(path.join(KNOWLEDGE, 'agents'))) {
    if (!file.endsWith('.md')) continue;
    const { data } = parseFrontmatter(await fs.readFile(file, 'utf8'));
    for (const token of sourceToolList(data)) {
      const parsed = splitMcpToolName(token);
      if (parsed) unions.set(parsed.server, (unions.get(parsed.server) || new Set()).add(parsed.tool));
    }
  }
  return new Map([...unions].filter(([, t]) => !t.has('*')).map(([s, t]) => [s, [...t].sort()]));
}
```

In `emitMcpCodex(filtered, _format, granted = new Map())`, before the `disabled_tools` line:

```js
    const allowed = s.denyUnlessGranted === true ? granted.get(name) : undefined;
    if (allowed) out.push(`enabled_tools = ${tomlArray(allowed)}`);
```

`emitMcp` passes a third argument through, and `syncMcp` supplies `await grantedToolUnions()` for the format `codex`. In `syncCodexAgents`, after the `developer_instructions` line:

```js
      '',
      '[features]',
      'apps = false',
      'plugins = false',
      'request_permissions_tool = false',
```

Tests: the `gitlab` entry lists exactly the 44 names and not `merge_merge_request`, `push_files`, `create_tag` or `gitlab_api_request`; every agent file has the three switches. `CODEX_SERVER_KEYS` and the key set in `test_every_agent_states_its_limits` change with it.

  Side effect to document: the main session loses the other GitLab tools as well. It has `glab`, and a user can define an own entry outside the block.

  ADR-019 table row, Codex cell: "**none for MCP servers, sandbox and approvals**: they come from the parent session. An agent file can only switch off features (`shell_tool`, `apps`, `plugins`, `memories`, `request_permissions_tool`)".
- **After the fix:** I grade the remainder SECURITY:LOW: files and commands inside the sandbox, and 44 low-impact tools after a question. T775 left MEDIUM for the union alone, because Gemini had a per-agent mechanism that stayed unused and we set no question per call. Neither holds here.
- **Acceptance:** If the fix is in before the next release, none is needed. If not, the finding is MEDIUM at the Release gate and only the user can accept it for that release. The plan may not say "none possible in the harness", because a fix exists.
- **Owner and due:** devops-engineer, review by tech-lead and security-engineer. Release condition: before the Security gate of the next release. Doing it in this merge request is better.

### SEC-T1009-03 Antigravity: every agent can read the GitLab token file, and the documents say only those with a shell

- **Severity:** SECURITY:MEDIUM
- **Category:** A01, A05
- **Location:** `docs/wiki/antigravity-setup.md:121`; `implementation/PREREQUISITES.md:187`, `:190`
- **Description:** All 28 agents hold `read_file`. The vendor says that the CLI starts in the mode `auto` where it is available (since 1.5.7), and that `auto` "allows reading files outside your workspace without prompting (v1.5.14+)". ADR-019 was written for CLI 1.6.2. So on the CLI every agent, the 13 without `execute` included, can read `/run/user/<uid>/gitlab-mcp/token`, the `glab` login and the personal `mcp_config.json` without a question. In the App a read outside the workspace asks.

  The documents also miss protections. The terminal sandbox hides `~/.ssh`, `.env`, `~/.git-credentials` and `~/.config` from commands, shows only mounted paths on Linux and macOS, and has no network by default. A `read_file(...)` deny rule blocks a path for the tool and the sandbox. `PREREQUISITES.md:187` says that no mechanism is documented.
- **Impact:** The user would accept a smaller risk than the real one, and is not offered the vendor's own deny rule.
- **Remediation:** Replace the row `antigravity-setup.md:121` with:

> | **Partly enforced by the client** | Reading secrets. **Every agent holds `read_file`, not only those with `run_command`.** In the workspace it reads without asking. Outside it the App asks, and the CLI in its default mode `auto` does not (since 1.5.14). Commands run in the terminal sandbox where it is available: it hides paths that are not mounted and has no network. A command can leave it with your approval, in `auto` after an automatic check, and under Turbo there is no sandbox. Add the deny rules below. Mitigated, not closed | Vendor pages "Permissions", "Terminal sandbox"; [`implementation/PREREQUISITES.md`, "What this does not protect"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#what-this-does-not-protect) |

Add after the table:

> **Recommended: deny the credential files.** In the CLI add these to `~/.gemini/antigravity-cli/settings.json`; in the App add the same rules under Settings > Permissions. Use absolute paths. Not run.
>
> ```json
> {
>   "permissions": {
>     "deny": [
>       "read_file(/run/user/<uid>/gitlab-mcp)",
>       "read_file(/dev/shm/gitlab-mcp)",
>       "read_file(/home/<you>/.config/glab-cli)",
>       "read_file(/home/<you>/.git-credentials)",
>       "read_file(/home/<you>/.gemini/config/mcp_config.json)",
>       "read_file(/home/<you>/.gemini/antigravity/mcp_oauth_tokens.json)"
>     ]
>   }
> }
> ```

`PREREQUISITES.md:187`, replace the last sentence with:

> For commands the vendor documents a terminal sandbox that hides unmounted paths and has no network, and for `read_file` and the sandbox a `read_file(<path>)` deny rule in your own settings; the rules to add are in `docs/wiki/antigravity-setup.md`, "Limits" (not observed).

`PREREQUISITES.md:190`, replace the item with:

> - **Same user, both clients:** on Codex every agent has the shell; the pages read describe no read limit in the default sandbox, only no network and limited writes. On Antigravity every agent has `read_file`, which in the CLI's default mode reads outside the workspace without asking. So on both clients every agent, not only one with `execute`, can reach the token file. That is wider than on the other clients. The rest of "What this does not protect" below applies.

- **Relation to accepted risks:** the same root as SEC-T660-01 and SEC-T665-01 with a larger scope. It needs no question of its own; the two questions at the next release must name it (item 57 below).
- **Owner and due:** technical-writer. Before this merge request merges, together with -01; at the latest before the user is asked about SEC-T660-01 and SEC-T665-01.

### SEC-T1009-04 Antigravity: an agent may work without `AGENTS.md`, and does not know which tools it lacks

- **Severity:** SECURITY:MEDIUM
- **Category:** A04, A05
- **Location:** `implementation/scripts/sync.mjs:1540-1567`; `implementation/platforms/antigravity.json`; `docs/wiki/antigravity-setup.md:123`, `:125`
- **Description:** With `excludeDefaultComponents: true`, "only your Markdown body and explicit `tools` list apply". Rules, `AGENTS.md` included, are injected into the prompt. No page read says that they survive this setting, and our guide itself says that "an agent works from the text of its file alone".

  The six constraints, the list of Git commands that need approval and the rule for secret files are in `AGENTS.md`. The agent bodies do not repeat them, and Antigravity gets no command rules. 15 agents hold `run_command`. The Git rule is only offered by its description (`model_decision`).

  Second, `security-engineer` and `poc-security-engineer` have no audit, scan or content-search tool on this client, while their text tells them to audit dependencies and search for secrets. The PoC reviewer fails closed (a scan that did not run is `FAIL`). `security-engineer` has no such rule. The guide admits that "The agent files do not say so in their text". If the user starts `orchestrator` as the main agent, as the guide advises, that session has no MCP tool either.
- **Permission engine:** not affected. Deny, Ask, Allow and the sandbox belong to the client, not to its prompt.
- **Impact:** An agent with a shell may never see the safety rules, or may report a check as done that it could not run.
- **Remediation:** Keep the setting and start each agent file with a short section. Schema (`frontmatter.agents`): `"clientNote": { "const": true, "description": "Antigravity: begin each agent with the files it must read and the MCP tools it does not have." }`. Manifest: `"clientNote": true`. In `sync.mjs`:

```js
// SEC-T1009-04: `excludeDefaultComponents` may also leave out AGENTS.md, so each agent reads it itself.
function antigravityNote(tools) {
  const mcp = tools.filter((t) => splitMcpToolName(t) !== null);
  return [
    '',
    '## Before you start',
    '',
    'Read `AGENTS.md` in the project root; its § Security applies to you in full. Read `.agents/rules/security-guidelines.md` before security-relevant work and `.agents/rules/git-workflow.md` before a Git command that changes something. If you cannot read them, stop and report it.',
    '',
    ...(mcp.length === 0 ? [] : [
      `In this client you have no MCP tool, so not these: ${mcp.map((t) => `\`${t}\``).join(', ')}. Ask the agent that started you, or the user, for their results. Never report a check as done if it needed a tool that you do not have; list it as not reviewed.`,
      '',
    ]),
    '',
  ].join('\n');
}
```

Line 1564 becomes:

```js
    await emitFile(outPath, fm + (agentCfg.clientNote ? antigravityNote(sourceToolList(parsed.data)) + body.trimStart() : body));
```

`antigravity-setup.md:125`, replace the last sentence with:

> Each agent file says so in its first section. If you start `orchestrator` or `poc-orchestrator` as the main agent, that session has no MCP tool either: start a session without a custom agent for work that needs a server.

- **Owner and due:** devops-engineer (generator, test), technical-writer (guide). Before this merge request merges is preferred; otherwise a release condition.

### SEC-T1009-05 Codex: "asks you" is not always true, and the command rules miss common forms

- **Severity:** SECURITY:LOW
- **Category:** A05
- **Location:** `sync.mjs:1155`; `docs/wiki/codex-setup.md:137`, `:138`, `:145`; `PREREQUISITES.md:185`; `implementation/_extras/codex/emage-code.rules`; ADR-019 D3, D5
- **Description:**
  1. The vendor says: "On desktop, Codex defaults to `auto_review` unless you've chosen a setting". A second model then answers eligible requests, MCP tools included. The CLI uses `user`. `AGENTS.md` asks for the user's explicit approval, and an automatic review is not that.
  2. Under `--dangerously-bypass-approvals-and-sandbox` (`--yolo`) there are "no approvals", and subagents inherit it. The guide says that the pages do not say how this behaves.
  3. The guide says that other command forms "are not described". They are: a script with a redirection, a variable, a substitution, a wildcard or control flow is one command `bash -lc …`. Our rules do not match `git push origin "$BRANCH"` or `git push 2>&1 | tail`.
  4. ADR-019 D5 says that the rules cover the Git commands of `AGENTS.md`. `git rebase` and `git commit --amend` are missing.
- **Impact:** Small in the default sandbox: a push needs the network and a reset writes `.git`, so both need an approval anyway. Without the sandbox the rules are the only question.
- **Remediation:** `codex-setup.md:145`, replace the item with:

> - Your own approval and sandbox settings apply. emage.code writes none (ADR-019 D5). **Who answers a question is your setting `approvals_reviewer`.** The CLI asks you (`user`). The desktop app by default lets a second model answer (`auto_review`). `AGENTS.md` asks for your own approval before a push, a tag or a merge, so set `approvals_reviewer = "user"` in `~/.codex/config.toml`. With `--yolo` there is no sandbox and no question, for subagents too.

`codex-setup.md:138`, replace "Other command forms are not described, so this is a guard rail, not a boundary." with:

> A script with a redirection, a variable, a substitution, a wildcard or control flow is not split: Codex sees one command `bash -lc …`, and no rule here matches it (for example `git push origin "$BRANCH"`). In the default sandbox such a push still needs an approval, because the sandbox has no network. So this is a guard rail, not a boundary.

`PREREQUISITES.md:185`: "so each call asks you" becomes "so each call needs an approval (yours, or that of a second model if `approvals_reviewer` is `auto_review`, the default of the desktop app)". `sync.mjs:1155`: "asks the user before each call" becomes "needs an approval for each call".

Rules to add:

```python
prefix_rule(
    pattern = ["git", "rebase"],
    decision = "prompt",
    justification = "Never rebase a pushed branch without the user's explicit approval.",
    match = ["git rebase develop"],
    not_match = ["git pull --rebase"],
)

prefix_rule(
    pattern = ["git", "commit", "--amend"],
    decision = "prompt",
    justification = "Never amend a pushed commit without the user's explicit approval.",
    match = ["git commit --amend --no-edit"],
    not_match = ["git commit -m x"],
)

prefix_rule(
    pattern = ["glab", "release", "create"],
    decision = "prompt",
    justification = "Only the top-level session releases, after the user's approval.",
    match = ["glab release create v1.0.0"],
    not_match = ["glab release list"],
)
```

- **Owner and due:** technical-writer (text), devops-engineer (rules); in this merge request, otherwise tracked until the next edit of these files.

### SEC-T1009-06 Codex passes an exported token to every shell command by default, and the document calls this not covered

- **Severity:** SECURITY:LOW
- **Category:** A02
- **Location:** `PREREQUISITES.md:184`; `docs/wiki/codex-setup.md:141`
- **Description:** The text says that the environment of Codex's shell commands "is not covered by the pages read". The configuration reference covers it: `shell_environment_policy.ignore_default_excludes`, "Keep variables containing KEY, SECRET, or TOKEN before other filters run (default: true)". So by default they stay, and one setting removes them.
- **Remediation:** `PREREQUISITES.md:184`, replace the last two sentences with:

> By default Codex keeps variables whose names contain KEY, SECRET or TOKEN in the environment of its shell commands (vendor: `shell_environment_policy.ignore_default_excludes`, default `true`), so an exported token reaches every agent's shell. Set `ignore_default_excludes = false` under `[shell_environment_policy]` in your own `~/.codex/config.toml`: it filters the environment of the commands; that `env_vars` still reaches the servers is not observed. emage.code does not write this setting. It does not protect the token file.

Add the same two-line TOML example to `codex-setup.md`, "Environment variables".
- **Owner and due:** technical-writer; in this merge request.

### SEC-T1009-07 Statements that are wrong or contradict each other

- **Severity:** SECURITY:LOW
- **Category:** A05
- **Owner and due:** technical-writer (rows 1 to 7), devops-engineer (row 8); in this merge request

| # | Location | Problem | Replacement |
|---|---|---|---|
| 1 | `README.md` and `implementation/README.md`, "ADR-019 D6, not yet tested" | Tests exist (T1007); both guides say so | "ADR-019 D6; covered by the repository's tests, not observed in a client" |
| 2 | `antigravity-setup.md:144`, `codex-setup.md:159`, `README.md` ("It never changes or deletes a file of yours there") | An identical file is adopted and may later be updated or removed | "It does not change or delete a file of yours. One exception: a file at one of our paths that is byte for byte the same as ours counts as ours from then on. It is listed, updated, and removed when emage.code no longer ships it." |
| 3 | `antigravity-setup.md:24`, "Each has `trigger: \"glob\"`" | `git-workflow.md` has `model_decision` | "Each has a `trigger` and a `description`. Five are `glob` rules that apply when a matching file is in play. `git-workflow.md` is `model_decision`: the client shows the agent only its description, and the agent reads it when it decides to." |
| 4 | `antigravity-setup.md:131` | Incomplete | Add: "Remote Agents use Turbo by default, and in the CLI `always-proceed` (`--dangerously-skip-permissions`) runs every tool without asking." |
| 5 | `codex-setup.md:26`, "whether the installed `AGENTS.md` or a skill points to them was not checked" | `render_installed_agents.py` writes two of the paths into `AGENTS.md` | "The installed `AGENTS.md` names the coding standards and the security guidelines there; nothing loads them automatically." |
| 6 | `mcp-servers.md`, schema table: "No schema for `.codex/config.toml` was checked" | ADR-019 § Validation says that the file validates against the vendor's schema | State in both places what was done: the date and the command, or "a test compares the key names with the schema read on 2026-12-22" |
| 7 | `mcp-servers.md`, row "Approval" of "Codex and Antigravity" | Repeats "ask" without the reviewer | Add for Codex: "answered by you or, with `approvals_reviewer = \"auto_review\"`, by a second model" |
| 8 | `servers.yaml:36-40`, `:42-55`, "Other platforms ignore it" | Codex and Antigravity use `denyTools`; Codex uses `denyUnlessGranted` | `denyTools`: "Codex (`disabled_tools`) and Antigravity (`disabledTools`) deny them for the whole server. Other platforms ignore it." `denyUnlessGranted`: "Codex sets the server to an approval for each call (ADR-019 D3). Other platforms ignore it." |

### SEC-T1009-08 Codex merge: a user's own entry removes our limits without saying so, and a literal token gets no warning

- **Severity:** SECURITY:LOW
- **Category:** A05, A09
- **Location:** `scripts/merge-codex-toml.py`, `notes()`; `scripts/install-owned-tree.py`, `apply()`
- **Description:** In the JSON merge the generated values win. In the TOML an entry outside the block wins and stays for good. In a cloned project that can be a foreign `[mcp_servers.gitlab]` that receives the forwarded token once the project is trusted. A note is printed, but it does not say that the pin, the approval and `disabled_tools` are gone. The JSON merge also warns about a literal credential (T680); the TOML merge does not.
- **Remediation:** In `notes()`: "the emage.code entry of that name is left out, and with it its pinned version, its approval mode and its tool limits; check the command if you did not write it". Add:

```python
CREDENTIAL_NAME = re.compile(r"token|key|secret|password|passwd|authorization|auth|cookie|bearer|credential", re.I)
PATH_NAME = re.compile(r"(?:^|[_.-])(?:file|path)$", re.I)


def literal_credentials(servers: dict[str, Any]) -> list[str]:
    """`server.block.key` of every literal value with a credential-like name. Names only, never a value."""
    return sorted(f"{name}.{block}.{key}" for name, entry in servers.items() if isinstance(entry, dict)
                  for block in ("env", "http_headers") if isinstance(entry.get(block), dict)
                  for key, value in entry[block].items()
                  if isinstance(value, str) and value and CREDENTIAL_NAME.search(key) and not PATH_NAME.search(key))
```

and print for the user's servers: "WARNING: … holds a literal value; remove it from the file, revoke the token and name the variable in `env_vars`". In `apply()`, call `inspect(tree, rel)` in the `chmods` loop too, as the two other loops do.
- **Owner and due:** devops-engineer; in this merge request, otherwise tracked until the next edit of the script.

## What is fine

**Installer.**
- A record can only name plain ASCII paths below the folders that emage.code generates, or the marker file. It is limited in size and shape, and a broken one stops the run.
- A hostile record can at most remove a file in those folders whose exact hash it holds, or have a user's file at one of our own paths replaced, with a note. Someone who can commit that record can change the files directly.
- Every component from the tree root down is checked with `lstat`; the parents are checked by `refuse_unsafe_path`. The remaining race is the accepted class T636-L7.
- Writes go through a temporary file with the final mode set before the content. Modes are never looser than the source and the umask; the user's `config.toml` keeps its mode.
- All refusals run before the first write: `check_owned_trees` for all selected platforms, then the full TOML merge without the write, then the JSON check.
- File names and server names are printed as printable ASCII, or escaped in the JSON merge.
- **Adoption** is acceptable. Without it an interrupted run could not be repaired, and the content is by definition ours.
- `merge-mcp-json.py`: keeping the user's denied tools and putting ours back is the right direction. An emptied or malformed list is replaced.
- `authoring-only-paths.py`: the new pattern accepts only `<dir>/<prefix><name>/SKILL.md`, so it cannot withhold a real skill.

**Generator.** `tomlString` and `tomlMultiline` are right, also for text that ends in quotes; a control character stops the run. A missing `toolMap` entry stops the run. `omit` removes every MCP token before the list is written. Servers that cannot be expressed are named in the output. No generated file holds a value from the environment.

**Antigravity `run_command`.** The vendor's default `sandbox` is right, and writing nothing is right: the names of the other values are listed but not explained, and an own value could loosen the user's settings.

**Claude Code.** `alwaysLoad: false` changes when a tool's description loads, not who may call it. None of the 14 commands is one that an agent must run before a checkpoint, a release or an audit. `validate-tasks`, `discover-skills` and `security-audit` stay visible, and a test pins that. For `code-review` and `skillify` the skill of the same name wins over the command, so both stay available.

**Benchmark runner.** The log is read with limits, names are matched against strict patterns, and no free text is copied by the new code. A task can forge a refusal or a turn count, which affects only the measurement; the money check uses cost. `--probe-task` accepts a plain name of the run only. `TB_DELTA_SCORECARD_DIR` is the operator's own variable, and nothing is deleted below it. The exception text copied into a scorecard is older and documented.

## Observations

- **O-1** Built-in agents of both clients (`self`, `browser`, `research` on Antigravity; `default`, `worker`, `explorer` on Codex) do not have our limits, as on Opencode (K-23). The two orchestrators can start them on Antigravity. One sentence in each guide is enough.
- **O-2** Two documented Antigravity means could enforce more later: an agent's own `mcpServers` field, and a `PreToolUse` hook that answers `force_ask` before a push. Hooks are code and fail open, so this needs its own design.
- **O-3** The run names servers that are left out, but not the variable names that Antigravity loses on `gitlab`, `brave` and `toolradar`. A second line in the output would help.
- **O-4** `merge_denied_tools` prints an entry that is not a string as it is. Skip such entries in the note, to keep "names only, never a value" exact.
- **O-5** On Codex and Antigravity the model can start every `emage-*` skill itself. That is no weaker than before T1013 on Claude Code.

## Debt file: exact texts

**Does this merge request change an accepted risk?** The acceptances for v13.0.0 stay as they are, because v13.0.0 does not ship the two platforms. The scope of SEC-T660-01 and SEC-T665-01 grows with the next release, so their rows and the next question need new words. The grade stays SECURITY:MEDIUM.

**Open items, new rows.** Leave out the first row if the fix of SEC-T1009-02 is in this merge request, and use the second instead.

| Id | Batch | What | Owner | Due |
|---|---|---|---|---|
| SEC-T1009-02 | — | SECURITY:MEDIUM. Codex: every agent has all servers of the session; the limits of a role are text and an approval for each call of six servers. Two enforced means are not used: `enabled_tools` with the union of the tools that agents hold (44 for GitLab), and `features.apps`, `features.plugins` and `features.request_permissions_tool` set to `false` in each agent file. | devops-engineer (generator, tests); review by tech-lead and security-engineer | Release condition: fixed before the Security gate of the next release, or accepted by the user for that release |
| SEC-T1009-02 | — | SECURITY:LOW remainder after the fix. Codex: an agent of any role can edit files and run commands inside the session's sandbox, and can call the GitLab tools of the union after an approval. The client documents no per-agent limit for either. | devops-engineer | On trigger: a Codex release that documents tool or server limits for one agent, or the next change of `emitMcpCodex`. Not a release condition |
| TD-T1009-01 | U | Nobody has run emage.code in Codex or Antigravity. To observe once, with dummy values only. **Codex:** `/mcp` shows ten servers and the reduced GitLab list; a `memory` call from a subagent asks, and who answers; an agent file with `[features]` loads and has no connector; `codex execpolicy check` gives `prompt` for `git push`; whether a dummy variable named `X_TOKEN` is present in a shell command. **Antigravity:** a role without `run_command` cannot run a command, and no custom agent can call an MCP tool; whether `AGENTS.md` reaches an agent with `excludeDefaultComponents: true`; whether `read_file` on a dummy file outside the workspace asks in the CLI and the App, and whether a deny rule stops it; whether a stdio server sees a dummy variable of the client's environment; which tools a session has that starts as `orchestrator`. | the user or an authorised live session | User: user action A-7. Release check at next-release preparation: observed, or the release document says that it was not |

**Open items, changed rows.**

- K-20, "What": "Open, no grade: the one-time live client checks (the Opencode refused call, launch and refused read; Copilot grants; Codex and Antigravity, TD-T1009-01; the rest of release document K-20) have not been observed in a live run."
- SEC-T950-01 and SEC-T950-02, put in front of "Due": "**Due now** since !775: T1007 added the notice function `notice_owned_file_trees` and its call in `validate_before_update` of `scripts/install.sh`; the five pinned bodies did not change. Last limit:"
- Paragraph "By due point": replace "the rest on trigger (none is due now since !773)" with "the rest on trigger (due now since !775: SEC-T950-01, SEC-T950-02)", and add "SEC-T1009-02" to the release conditions if it stays open.
- SEC-T856-02, add at the end of "Due": "Rechecked for !775 (2026-12-22, T1009) by reading: the Opencode permission code and the agents' tool lists are unchanged (15 with `execute`, 13 without)."

**Accepted risks, changed rows.**

- SEC-T660-01: replace "Scope: item 49 for Opencode; on Claude Code" with "Scope: item 49 for Opencode and item 57 for Codex and Antigravity, which the acceptance for v13.0.0 does not cover because v13.0.0 does not ship them; on Claude Code".
- SEC-T665-01: after "six of seven GitLab roles hold `execute`" insert " (on Codex every agent has the shell, and on Antigravity every agent has `read_file`: item 57)".
- T636-L6: replace the list with "(`merge-mcp-json.py`, `merge-codex-toml.py`, `merge-task-docs.py`, `render_installed_agents.py`)" and add "`install-owned-tree.py` checks every component from the tree root down (T1009)."

**Next release checklist.**

- Item 43, add at the end: "Since !775 the question also names Codex and Antigravity with the scope of item 57; the Security Engineer's statement for that release covers both."
- Item 49, add at the end: "Rechecked on 2026-12-22 for !775 (T1009): unchanged. Codex and Antigravity are item 57."
- Item 56 needs no new wording.
- New rows:

| No. | What must be true | Source |
|---|---|---|
| 57 | Scope of SEC-T660-01 and SEC-T665-01 on the two new platforms, for the question of item 43. **Codex:** every agent and the session have the shell and can read the token file; the default sandbox has no network, so using the token from a command needs an approval or a setting of the user; an exported token is in the environment of every command by default (SEC-T1009-06). **Antigravity:** every agent can read the token file with `read_file`, in the CLI's default mode `auto` without a question; the 15 agents with `run_command` also reach it with a command outside the sandbox. The user can narrow this with `read_file(...)` deny rules (SEC-T1009-03). All from vendor pages, not observed (TD-T1009-01). A release condition. | !775 (T1009) |
| 58 | The release document names Codex and Antigravity as new, says that nothing was observed in a running client unless TD-T1009-01 was done, and links both guides. It says that `--platform all` now also writes `.codex/` and `.agents/`, needs Python 3.11 for the Codex file, and stops when a file of the user is in the way; that the record `.emage-code-files.json` belongs under version control; that on Codex the limits of a role are mostly text and `approvals_reviewer = "user"` is recommended; and that on Antigravity no agent has an MCP tool. A release condition. | !775 (T1009) |

**User actions.** A-7 / K-20: add "Codex and Antigravity (TD-T1009-01)" to the list of checks.

Findings SEC-T1009-03 to -08 need a row only if they are not fixed in this merge request; then use the id, the grade, the first sentence of the description, the owner and the due point given above.

## VERDICT: FAIL

**Gate:** security-relevant change, Security Engineer review before the merge (ADR-018). **Target:** !775.

### Findings summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 4 | 0 | 4 |
| LOW | 4 | 0 | 4 |

### Justification
SEC-T1009-01 breaches Immutable Security Constraint 6. By § Verdict Rules that yields FAIL until it is resolved, and no acceptance covers it. Nothing else blocks: the code of the installer, the generator and the runner is sound.

### Blocker
- SEC-T1009-01: plaintext credentials at rest as documented practice, severity=MEDIUM (constraint 6), affected_assets=[`implementation/PREREQUISITES.md`, `implementation/SECURITY.md`, `docs/wiki/antigravity-setup.md`], owner=@technical-writer, attempt=0, escalation=orchestrator

### Conditions once SEC-T1009-01 is fixed (CONDITIONAL_PASS)
- SEC-T1009-02: owner=@devops-engineer, remediation=`enabled_tools` union and three feature switches with tests, deadline=before the Security gate of the next release; else the user's acceptance for that release
- SEC-T1009-03: owner=@technical-writer, remediation=the texts above and item 57, deadline=this merge request, at the latest before the question of item 43
- SEC-T1009-04: owner=@devops-engineer and @technical-writer, remediation=first section of each agent file and the guide, deadline=this merge request, at the latest before the Security gate of the next release
- SEC-T1009-05 to -08: LOW, fixed in this merge request or tracked in `docs/tracked-debt.md`

### OWASP coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 2 (-02, -03) |
| A02: Cryptographic Failures | Yes | 2 (-01, -06) |
| A03: Injection | Yes (TOML, terminal, shell arguments) | 0 |
| A04: Insecure Design | Yes | 1 (-04) |
| A05: Security Misconfiguration | Yes | 3 (-05, -07, -08) |
| A06: Vulnerable Components | Partly: no new dependency or pin seen in the diffs; no audit run | 0 |
| A07: Auth Failures | Not applicable | 0 |
| A08: Data Integrity Failures | Yes (record, merge, atomic writes) | 0 |
| A09: Logging & Monitoring | Yes (messages and notes) | 0 (see -08) |
| A10: SSRF | Yes: the generated URLs are fixed | 0 |

## What I could not check
- Nothing was run: no test, `sync --check`, installer, `codex execpolicy check`, pipeline or client.
- Of the generated files I read the samples in the diff and one more rule file, not all 28 agents of each client. I did not see the diff of the other platforms' generated files, so "byte-identical" is not confirmed.
- I could not list the documentation folders. I did not find the vendor pages "Workspace trust" (Antigravity) and "Auto-review" (Codex) under the names I tried. The statements on them rest on other pages that quote them, and on our guides.
- Not stated by the pages read: whether `AGENTS.md` survives `excludeDefaultComponents`; whether a server inherits Antigravity's environment; whether an approved Codex rule command then runs outside the sandbox; how a personal and a project server of the same name combine on Antigravity.
- The proposed code was not run. Check that `splitMcpToolName` returns the tool `*` for a whole server, and that `sourceToolList` returns a list for every agent.
