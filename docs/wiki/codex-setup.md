---
title: Codex Setup
---
# Codex Setup

How to install and use emage.code with Codex (OpenAI).

Last updated: 2027-01-01. Based on: `docs/decisions/ADR-019-add-codex-and-antigravity.md` (accepted on 2026-12-22), ADR-020 (files of the user's own), `docs/plans/plan-240-codex-antigravity.md`, `docs/artifacts/codex-smoke-test-v1.md`, the files that the generator writes under `implementation/.codex/` and `implementation/.agents/skills/`, and the vendor pages listed at the end (read on 2026-12-22).

> **Status: only the first steps were observed in a running Codex.** On 2026-12-23 Codex CLI 0.172.0-alpha.2 on Linux found the 45 skills of an installed project and listed the ten servers. That build is a pre-release, older than version 0.179.0, whose documentation this guide follows. No session started in that test, so no agent, skill, server or command rule has run in Codex yet. Everything else in this guide is written from the vendor's documentation and from the generated files. The installer part is covered by the repository's own tests (T1007). What is still open is in [Not verified](#not-verified). The guide is written for the Codex CLI; the vendor pages also name the IDE extension and the ChatGPT desktop app, and this guide does not check them.

## What is installed

```bash
git clone --branch main https://gitlab.com/em-age/emage.code.git
cd emage.code
scripts/install.sh --target /path/to/your-project --platform codex
```

**If the project already has emage.code for another assistant,** commit the project, and update it first if it has an older release of emage.code. Then run the last command as it is. At the end run it once more for your main assistant: `AGENTS.md` names the folders of the assistant that was installed last. If Codex is not the last one, `AGENTS.md` no longer tells it to read `.codex/instructions/git-workflow.md` before it uses Git, so say that in your task.

Every run replaces `AGENTS.md`. One that you wrote or changed is saved first as `AGENTS.md.before-emage-code`, but Codex does not read the copy.

**Your own rules.** Codex has no folder for such rules in the project. Write a skill of your own in `.agents/skills/<name>/SKILL.md` or an agent of your own in `.codex/agents/`: an update keeps both. Rules for all your projects can stand in your personal `~/.codex/AGENTS.md`. Do not add an `AGENTS.override.md` in the project root: Codex would read it in place of our `AGENTS.md`.

| Path in your project | What it does |
|----------------------|--------------|
| `AGENTS.md` | The workspace conventions. Codex reads `AGENTS.md` before it does any work. It stops adding instruction files once their combined size reaches `project_doc_max_bytes` (32 KiB by default). The installed file has about 10,800 bytes, a third of the limit; your own files add to it |
| `.codex/config.toml` | The MCP servers of emage.code, in one block that the installer marks. Codex reads it only in a trusted project |
| `.codex/agents/*.toml` | The 28 agents, one file each, with the fields `name`, `description` and `developer_instructions` that Codex requires. Each file starts with the limits of the role, and says that Codex does not enforce them |
| `.codex/rules/emage-code.rules` | Command rules: Codex asks before nine Git and `glab` commands (see [Limits](#limits)) |
| `.codex/instructions/*.md` | The instruction files (coding standards, security guidelines and so on) as plain Markdown. Codex has no scoped rules, and the vendor pages read describe no automatic loading of this folder. The installed `AGENTS.md` names the coding standards, the security guidelines and the Git workflow there (after an install with `codex` or `all`; it describes the platform that was installed last), and the PoC guidelines. Nothing loads them automatically |
| `.agents/skills/` | The skills, and 18 commands as skills named `emage-<command>` (ADR-019 D2). Codex reads skills from `.agents/skills`. Antigravity reads the same folder, so it is written once |

In the default `workspace-write` mode, Codex's own sandbox keeps `.git`, `.agents` and `.codex` read-only (vendor page "Agent approvals & security"). An agent therefore cannot edit the installed agents, rules or servers. You change them outside Codex, or by running the installer again.

Requirements (Node.js, Python, Git, the browser for Playwright): [`implementation/PREREQUISITES.md`](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md). Three of the servers are Python programs. For their requirements, see the README section "Optional: the PoC security scan server" and `implementation/PREREQUISITES.md`.

## Trust the project

Codex ignores the project's `.codex/` folder until you trust the project. This is what the vendor pages say:

| Part | What the vendor says | Where |
|------|----------------------|-------|
| `.codex/config.toml` (the servers) | "For security, Codex loads project `.codex/` layers only when you trust the project." MCP servers in `.codex/config.toml` are for "trusted projects only" | Config basics; MCP |
| `.codex/rules/` | "Project-local rules under `<repo>/.codex/rules/` load only when the project `.codex/` layer is trusted" | Rules |
| An untrusted project | "Untrusted projects skip project-scoped `.codex/` layers, including project-local config, hooks, and rules." User and system config still load | Configuration reference |
| `.codex/agents/*.toml` | The page on custom agents states no trust requirement. The files sit in the `.codex/` folder. Whether the trust of that layer covers them is not stated | Subagents |
| `.agents/skills/` and `AGENTS.md` | The pages on skills and on `AGENTS.md` state no trust requirement | Build skills; AGENTS.md |

How a project becomes trusted:

- Codex may start in `read-only` until you trust the working directory, for example through an onboarding prompt or `/permissions` (vendor page "Agent approvals & security").
- Or set it yourself in your personal `~/.codex/config.toml`. The vendor documents the key `projects.<path>.trust_level` with the values `"trusted"` and `"untrusted"`:

```toml
[projects."/path/to/your-project"]
trust_level = "trusted"
```

Trust a project only after you have read its `.codex/` folder. A trusted project starts the servers in `.codex/config.toml` with your user's rights.

## Start

Start `codex` in the project root. Codex loads every `.codex/config.toml` from the project root down to the folder where you start it, and it reads skills from the current folder up to the repository root. The three Python servers use `.` and a module path, so start Codex in the project root (see [Launch directory](mcp-servers#launch-directory)). The vendor pages read do not state the default `cwd` of an MCP server.

**Skills.** Mention a skill with `$`, or run `/skills` to list them:

```text
$emage-new-project I want to build a small invoicing app
```

Each command `X` of the other platforms is the skill `emage-X`. This replaces custom prompts, which the vendor calls deprecated in favour of skills. Since Codex CLI 0.176.0 the initial skill list holds names and locations only, not descriptions. So name the skill in your message. To list descriptions again, set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` and restart Codex (vendor page "Build skills"). The skill list has a budget of 2 percent of the context window (8,000 characters when the window is unknown); `skills.max_context_tokens` raises it. Names and locations of the 45 skills are about 4,400 characters, with descriptions about 11,200.

**Agents.** Ask for an agent by its name. The `name` field is the identity, and it matches the file name, for example `orchestrator`, `qa-engineer` or `tech-lead`:

```text
Have qa-engineer review the last change.
```

Start a workflow with a skill, so that the main session is the orchestrator: the pages read do not say whether an agent can start further agents. `/subagents` shows the agent threads while they run. Agents run with the sandbox, the approvals and the MCP servers of your session. A custom agent file cannot change them (vendor page "Subagents").

## MCP servers

`.codex/config.toml` holds ten servers. Two are left out.

| Server | In `config.toml` | Approval | Names forwarded from your environment |
|--------|------------------|----------|---------------------------------------|
| `gitlab` | yes | asks each time | `GITLAB_PERSONAL_ACCESS_TOKEN`, `GITLAB_PERSONAL_ACCESS_TOKEN_FILE`, `GITLAB_API_URL`. It also sets the literal `GITLAB_PERMISSION_MODE=modify` |
| `playwright` | yes | asks each time | none. Six tools are in `disabled_tools` |
| `memory` | yes | asks each time | none |
| `context-retriever`, `security-audit`, `poc-security-audit` | yes | asks each time | none |
| `brave` | yes | the client's default | `BRAVE_API_KEY` |
| `context7`, `hf-mcp-server` | yes (remote, by `url`) | the client's default | none |
| `toolradar` | yes | the client's default | `TOOLRADAR_API_KEY` |
| `hindsight` | **left out** | | its address comes from `HINDSIGHT_MCP_URL` |
| `cwso` | **left out** | | its address, bearer token and `Origin` header come from the environment |

"Asks each time" is `default_tools_approval_mode = "prompt"`. For the other four servers emage.code writes no approval mode, so the client's default applies; the vendor page lists the values `auto`, `prompt`, `writes` and `approve` and does not state the default.

**Why two servers are left out.** Codex reads the names in `env_vars`, `bearer_token_env_var` and `env_http_headers`. The vendor documents no way to take the `url` from the environment. emage.code does not guess an address, so it writes neither server (ADR-019 D4).

**Add them yourself, in your personal configuration** (`~/.codex/config.toml`), with your own address. Do not put the address or a token in the project file. The fields below are from the vendor's field list; this example was not run:

```toml
[mcp_servers.hindsight]
url = "https://hindsight.example.com/mcp"

[mcp_servers.cwso]
url = "https://cwso.example.com/mcp"
bearer_token_env_var = "CWSO_BEARER_TOKEN"
env_http_headers = { Origin = "CWSO_ORIGIN" }
```

A server that you define yourself outside the marked block of the project file wins: the installer leaves its own entry of that name out, and with it the pinned version, the approval mode and the tool limits. If you did not write such an entry, for example in a cloned project, check its command before you trust the project.

**Playwright.** The server needs a browser that `npx` does not install, and it blocks local addresses. Read [Playwright server](mcp-servers#playwright-server-playwright) and the "Browser for the `playwright` server" section of `implementation/PREREQUISITES.md`. Add `.playwright-mcp/` to your `.gitignore`.

## Environment variables

Codex forwards the names listed in `env_vars` from the environment of the Codex process to the server. Export the variables before you start `codex`:

```bash
export GITLAB_PERSONAL_ACCESS_TOKEN_FILE="${XDG_RUNTIME_DIR:-/dev/shm}/gitlab-mcp/token"   # a path, not the token
export GITLAB_API_URL=https://gitlab.example.com/api/v4
export BRAVE_API_KEY=<your key>
```

- `.codex/config.toml` holds no secret. It holds the variable names, and the one literal value `GITLAB_PERMISSION_MODE=modify`.
- For the GitLab token use the token file. Steps, scope, role and checks: [`implementation/PREREQUISITES.md`, "GitLab token"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#gitlab-token). A non-empty `GITLAB_PERSONAL_ACCESS_TOKEN` wins over the file.
- **Keep exported tokens out of the commands.** By default Codex leaves variables whose names contain KEY, SECRET or TOKEN in the environment of every shell command. This setting in your own `~/.codex/config.toml` removes them (whether `env_vars` still reaches the servers then is not observed):

  ```toml
  [shell_environment_policy]
  ignore_default_excludes = false
  ```

- The vendor page does not say what Codex does with a name in `env_vars` that is not set. Not verified.
- Never write a real value into `.codex/config.toml`. The installer would keep it outside its block, and a project file is shared.

## Limits

Codex has no tool list for one agent. An agent gets the sandbox, the approvals and the MCP servers of the session, and a custom agent file cannot change them. The vendor says: "Custom agent instructions can ask an agent to avoid edits, but they don't create a separate read-only sandbox." So most limits of emage.code are instructions on Codex. This table says which are not.

| Kind | Limit | Basis |
|------|-------|-------|
| **Enforced by the client** | The six Playwright tools `browser_run_code_unsafe`, `browser_evaluate`, `browser_file_upload`, `browser_drag`, `browser_drop` and `browser_network_request` are in `disabled_tools` of `playwright`. Codex does not expose them | Vendor: `disabled_tools` is a deny list applied after `enabled_tools`. Not observed |
| **Enforced by the client** | `gitlab` offers 44 tools, those that at least one role holds; merging, pushing, tagging and releasing are not among them. `playwright`, `context-retriever`, `security-audit` and `poc-security-audit` are cut in the same way. This holds for the main session too: use `glab` there, or define an entry of your own outside the block | `enabled_tools` in `.codex/config.toml`. Not observed |
| **Enforced by the client** | No agent of emage.code has your connectors or plugins, and none can ask for more permissions. Codex's own agents (`default`, `worker`, `explorer`) do not have these limits | `[features]` in each `.codex/agents/*.toml`. Not observed |
| **Enforced by the client** | In the default `workspace-write` sandbox, `.codex/` and `.agents/` are read-only | Vendor page "Agent approvals & security". Your own sandbox setting applies: emage.code writes none |
| **Enforced by the MCP server** | `GITLAB_PERMISSION_MODE=modify` refuses the delete and teardown tools of the `gitlab` server; `brave_answers` is off | [`implementation/PREREQUISITES.md`, "Server-side limits"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#server-side-limits). Holds on every client, not observed in a run |
| **Asks each time** | Every call of `gitlab`, `playwright`, `memory`, `context-retriever`, `security-audit` and `poc-security-audit` | `default_tools_approval_mode = "prompt"` in `.codex/config.toml` |
| **Asks each time** | `git push`, `git reset --hard`, `git clean`, `git branch -D` (or `--delete`), `git rebase`, `git commit --amend`, `git tag`, `glab mr merge` and `glab release create` | `.codex/rules/emage-code.rules`, decision `prompt`. The vendor calls rules experimental. Codex splits a linear shell script joined by `&&`, `||`, `;` or `\|` and checks each part. A script with a redirection, a variable, a substitution, a wildcard or control flow is not split: Codex sees one command `bash -lc …`, and no rule here matches it (for example `git push origin "$BRANCH"`). In the default sandbox such a push still needs an approval, because the sandbox has no network. So this is a guard rail, not a boundary. The strictest decision wins (`forbidden`, then `prompt`, then `allow`), so these rules only add questions |
| **Instruction only** | What one agent may and may not do: the files it may edit, whether it may start agents, and which MCP tools it may call | The first lines of each `.codex/agents/*.toml`. Codex does not enforce them |
| **Instruction only** | Every other rule of `AGENTS.md`, for example that only the top-level session merges, tags and releases | `AGENTS.md` |
| **Instruction only** | Reading secrets. Any agent with a shell can read what your user can read: the token file, the `glab` credentials. Mitigated, not closed | [`implementation/PREREQUISITES.md`, "What this does not protect"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#what-this-does-not-protect) |

Things that change the table, from the vendor pages:

- Your own approval and sandbox settings apply. emage.code writes none (ADR-019 D5). **Who answers a question is your setting `approvals_reviewer`.** The CLI asks you (`user`). The desktop app by default lets a second model answer (`auto_review`). `AGENTS.md` asks for your own approval before a push, a tag or a merge, so set `approvals_reviewer = "user"` in `~/.codex/config.toml`. With `--yolo` there is no sandbox and no question, for subagents too. In the test of 2026-12-23 Codex could not build its sandbox on a cloud machine and started no session. If you see such an error, do not switch the sandbox off: it keeps a command from the network until the command is approved.
- Destructive MCP tool calls always need approval when the tool advertises a destructive annotation (vendor page "Agent approvals & security").
- The vendor documents five feature keys that a custom agent file can set to `false`: `features.shell_tool`, `features.apps`, `features.plugins`, `features.memories` and `features.request_permissions_tool`. emage.code sets `apps`, `plugins` and `request_permissions_tool` to `false` in every agent. `shell_tool` stays on, because the agents read files with it.
- Permission profiles (beta) can deny reads of a path. They replace the older sandbox settings, so emage.code writes none, because it could loosen yours (ADR-019 D5).

## Update

```bash
scripts/install.sh --target /path/to/your-project --platform codex --update
```

`.codex/` and `.agents/` are the client's own folders. They may hold your skills, agents and settings. So the installer changes only its own files there, with and without `--update` (ADR-019 D6, ADR-020):

- It records each file it writes, and removes only files of that record that emage.code no longer ships.
- It does not change or delete a file of yours in `.agents/` or `.codex/`. One exception: a file at one of our paths that is byte for byte the same as ours counts as ours from then on. It is listed, updated, and removed when emage.code no longer ships it.
- If one of your files has the same path as a file it wants to write, it stops before it writes anything. The old versions then stay in place, without new fixes.
- In `.codex/config.toml` it owns one marked block. Your own text outside the block is kept. Do not edit inside the block: the next update writes it again.
- Run again with the same options, nothing changes.
- The record is the file `.emage-code-files.json` in `.codex/`, in `.agents/` and, for `AGENTS.md`, in the project root. **Commit all three.** If one is lost, restore it from version control. Without the record in `.codex/` or `.agents/` the next run stops at every file that it does not recognise.
- A file of emage.code that you changed is replaced, with a note that names it but without a copy: take your version from version control. If emage.code no longer ships that file, it stays, and Codex can still read it.
- A server that you define outside the marked block wins over the generated one of the same name.
- The installer needs Python 3.11 or newer for `config.toml`.

If you install Codex and Antigravity into one project, in either order, `.agents/skills/` is written once.

Restart Codex after an update. If a skill does not appear, the vendor advises a restart.

## Troubleshooting

From the vendor pages only.

| Symptom | What to check |
|---------|---------------|
| No emage.code servers, or the rules do not apply | Is the project trusted? An untrusted project skips the `.codex/` layers (config, hooks and rules). In the `codex` TUI, `/mcp` lists the active servers. In a shell, `codex mcp list` lists the configured ones |
| A server is listed but does not start | The vendor default for `startup_timeout_sec` is 10 seconds, and for `tool_timeout_sec` 60. emage.code sets neither. Whether a first `npx` download fits in 10 seconds is not verified |
| A tool asks for approval every time | That is `prompt`. See [Limits](#limits) |
| A rule does not match | Restart Codex after you add a rule file: rules are scanned at startup. Test a command with `codex execpolicy check --pretty --rules .codex/rules/emage-code.rules -- git push origin main` |
| An agent is not found | Codex identifies a custom agent by its `name` field. Ask for it by that name. Whether the trust of the project matters for agents is not stated (see [Trust the project](#trust-the-project)) |
| A skill is missing | Start Codex inside the project. Codex scans `.agents/skills` from the current folder up to the repository root. Restart Codex if a new skill does not appear |
| The instructions seem cut off | `project_doc_max_bytes` limits the combined size of the instruction files (32 KiB by default) |
| A command cannot reach the network | The `workspace-write` sandbox keeps the network off unless you enable it. MCP servers use their own process and connection |
| `git commit` fails or asks | In the `workspace-write` sandbox `.git` is read-only, so a Git command that writes needs approval |

## Not verified

A line with a check mark was observed once, on 2026-12-23 with Codex CLI 0.172.0-alpha.2 on Linux. The other lines are open. Please go through them once and report what differs.

- [x] In a trusted project `codex mcp list` lists the ten servers and not `hindsight` or `cwso`.
- [ ] Start `codex` in the project root and trust the project. The servers start, and `/mcp` shows them.
- [ ] A call of a `gitlab` or `memory` tool asks for approval. A call of a `brave` tool does or does not ask (the default is not stated by the vendor).
- [x] Codex finds the 45 skills, 18 of them `emage-*`.
- [ ] `$emage-new-project` starts the workflow.
- [ ] Asking for `qa-engineer` by name starts that agent, and `/subagents` shows its thread.
- [ ] `codex execpolicy check` (command in [Troubleshooting](#troubleshooting)) reports `prompt` for `git push`.
- [ ] After `export BRAVE_API_KEY=...` the `brave` server connects. With the variable unset, note what happens.
- [ ] In an untrusted project the servers and rules are absent. Do the agents in `.codex/agents/` load there?
- [ ] The first start of a server that runs through `npx` finishes within the start timeout.
- [ ] The agents name MCP tools as `mcp__<server>__<tool>` (for example `mcp__gitlab__get_issue`). The vendor pages read do not state how Codex names MCP tools. Does the name match what Codex shows?
- [ ] Where the Python servers start when `cwd` is not set. The vendor page does not state the default.
- [ ] The installed `AGENTS.md` and your own fit into the 32 KiB limit.

## Vendor pages used

Read on 2026-12-22. They are the source of every statement above about Codex, except the status line and the two checked lines under [Not verified](#not-verified).

- [MCP](https://learn.chatgpt.com/docs/extend/mcp)
- [Configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference), [Config basics](https://learn.chatgpt.com/docs/config-file/config-basic), [Advanced config](https://learn.chatgpt.com/docs/config-file/config-advanced)
- [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [Rules](https://learn.chatgpt.com/docs/agent-configuration/rules), [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [Build skills](https://learn.chatgpt.com/docs/build-skills), [Custom prompts](https://learn.chatgpt.com/docs/custom-prompts)
- [Agent approvals & security](https://learn.chatgpt.com/docs/agent-approvals-security), [Permissions](https://learn.chatgpt.com/docs/permissions)

See also: [MCP Servers](mcp-servers), [Antigravity Setup](antigravity-setup), [Cline Setup](cline-setup).
