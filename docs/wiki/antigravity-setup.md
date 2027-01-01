---
title: Antigravity Setup
---
# Antigravity Setup

How to install and use emage.code with Antigravity (Google).

Last updated: 2027-01-01. Based on: `docs/decisions/ADR-019-add-codex-and-antigravity.md` (accepted on 2026-12-22), ADR-020 (files of the user's own), `docs/plans/plan-240-codex-antigravity.md`, the files that the generator writes under `implementation/.agents/`, and the vendor pages listed at the end (read on 2026-12-22).

> **Status: nothing was observed in a running Antigravity.** This guide is written from the vendor's documentation and from the generated files. The installer part is covered by the repository's own tests (T1007). What is still open is in [Not verified](#not-verified). The vendor documents an App (the IDE) and a CLI (`agy`). Where a page applies to one only, this guide says so.

## What is installed

```bash
git clone --branch main https://gitlab.com/em-age/emage.code.git
cd emage.code
scripts/install.sh --target /path/to/your-project --platform antigravity
```

**If the project already has emage.code for another assistant,** commit the project, and update it first if it has an older release of emage.code. Then run the last command as it is. At the end run it once more for your main assistant: `AGENTS.md` names the folders of the assistant that was installed last.

Every run replaces `AGENTS.md`. One that you wrote or changed is saved first as `AGENTS.md.before-emage-code`, but Antigravity does not read the copy.

**Your own rules** stand in `.agents/rules/<name>.md`, directly in this folder, with a `trigger` in the frontmatter, for example `always_on` (see [Troubleshooting](#troubleshooting)). An update keeps them, and your own skills and agents in `.agents/` too.

| Path in your project | What it does |
|----------------------|--------------|
| `AGENTS.md` | The workspace conventions |
| `.agents/agents/*.md` | The 28 agents, one file each. The frontmatter has `name`, `description`, `tools`, `subagent: true` and `mainAgent: false`. `orchestrator` and `poc-orchestrator` have `mainAgent: true` and list `invoke_subagent` |
| `.agents/rules/*.md` | The instruction files as rules. Each has a `trigger` and a `description`. Five are `glob` rules that apply when a matching file is in play. `git-workflow.md` is `model_decision`: the client shows the agent only its description, and the agent reads it when it decides to |
| `.agents/skills/<name>/SKILL.md` | The skills, and 18 commands as skills named `emage-<command>` (ADR-019 D2). Antigravity makes each skill a slash command |
| `.agents/mcp_config.json` | The MCP servers of emage.code (ten of twelve) |

Codex reads the same `.agents/skills/` folder. If you install both platforms into one project, the folder is written once.

Requirements (Node.js, Python, Git, the browser for Playwright): [`implementation/PREREQUISITES.md`](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md). Three of the servers are Python programs. For their requirements, see the README section "Optional: the PoC security scan server" and `implementation/PREREQUISITES.md`.

## Trust the project

The vendor documents workspace trust on one page, which is marked "Available on: Antigravity App" (page "Workspace trust"):

| Part | In Restricted Mode (a folder you did not trust) |
|------|-------------------------------------------------|
| `.agents/mcp_config.json` | **Blocked.** The vendor lists the repository's `mcp_config.json` among the blocked items |
| `.agents/agents/*.md` | **Blocked.** "Workspace custom agents" are blocked |
| `.agents/rules/*.md` | Load without trust |
| `.agents/skills/` | Load without trust |

More from the same page: trust takes effect from your next message, and trusting a folder also trusts its parent folders up to the repository root. In Restricted Mode, hooks, Python workflows and plugin executables are blocked as well.

Trust the folder when the App asks, but only after you have read `.agents/mcp_config.json`: a trusted workspace starts the servers in it with your user's rights.

**The CLI.** The vendor says the CLI "uses its own separate startup trust prompt". The pages read do not describe what it blocks. So whether the CLI starts the servers and the agents of an untrusted folder is not verified.

## Start

Start the App or `agy` in the project root.

**Skills.** Each skill is a slash command. Type `/` and the name:

```text
/emage-new-project I want to build a small invoicing app
```

Each command `X` of the other platforms is the skill `emage-X`. In the CLI, `/skills` lists them, and `/skills reload` loads a changed folder (vendor page "Skills"). In the App, look under Settings > Projects > Customizations.

**Agents.** Start in the client's default agent and use the skills (`/emage-new-project`): that session has the MCP servers and can start every agent. You can also select `orchestrator` or `poc-orchestrator` as the main agent: in the App, with `/agents` in the CLI, or with `agy --agent orchestrator` (vendor pages "Build plugins" and "CLI reference"). Such a session has only the tools of that agent's list and **no MCP server**: no GitLab, memory, browser or security scan. The other 26 agents are subagents.

## MCP servers

`.agents/mcp_config.json` holds ten servers. Two are left out.

| Server | In `mcp_config.json` | Notes |
|--------|----------------------|-------|
| `gitlab` | yes | Sets the literal `GITLAB_PERMISSION_MODE=modify`. No token name |
| `playwright` | yes | Six tools are in `disabledTools` |
| `memory`, `context-retriever`, `security-audit`, `poc-security-audit` | yes | Started by command. The last three are Python programs |
| `brave`, `toolradar` | yes | Started by command. They need `BRAVE_API_KEY` and `TOOLRADAR_API_KEY`, see below |
| `context7`, `hf-mcp-server` | yes | Remote servers, written with `serverUrl`. The vendor requires Streamable HTTP for remote servers |
| `hindsight` | **left out** | Its address comes from `HINDSIGHT_MCP_URL` |
| `cwso` | **left out** | Its address, bearer token and `Origin` header come from the environment |

**Why two servers are left out.** The vendor documents no way to read a value from the environment in a workspace file. emage.code does not guess an address or write a secret (ADR-019 D4), so it writes neither server.

**Add them yourself, in your personal configuration**, `~/.gemini/config/mcp_config.json`. The properties below (`serverUrl`, `headers`) are from the vendor's property list. This example was not run:

```json
{
  "mcpServers": {
    "hindsight": {
      "serverUrl": "https://hindsight.example.com/mcp"
    },
    "cwso": {
      "serverUrl": "https://cwso.example.com/mcp",
      "headers": {
        "Authorization": "Bearer <your token>",
        "Origin": "https://cwso.example.com"
      }
    }
  }
}
```

The personal file keeps the bearer token as plain text at rest. Immutable Security Constraint 6 forbids that on a disk that you have not encrypted, and outside a plugin the vendor documents no other way to pass this header. So use `cwso` on Antigravity only on an encrypted disk, with file mode 600. Never copy such a block into `.agents/mcp_config.json`: that file belongs to the project. The vendor does not say how the global and the workspace file combine when both define a server with the same name. Use another name for a server of your own.

`agy mcp add`, `remove`, `list`, `enable` and `disable` manage servers from the CLI. The vendor says the `-e KEY=value` and `-H` flags write to the global file. Do not pass a secret with these flags: it lands in that file and in your shell history. `/mcp` shows the servers and their tools.

## Environment variables

emage.code writes **no variable name** into `.agents/mcp_config.json`. The vendor documents the `env` property of a server as a map of names to values, and no form that reads a value from the environment. So:

- **Not verified:** whether a server that Antigravity starts inherits the environment of the App or of `agy`. The pages read do not say. Do not depend on it.
- `brave` needs `BRAVE_API_KEY`, `toolradar` needs `TOOLRADAR_API_KEY`, and `gitlab` needs a token. None of them has its name in the project file. Check first whether your Antigravity passes its environment to the servers. If it does not:
  - **GitLab:** put `GITLAB_PERSONAL_ACCESS_TOKEN_FILE` and `GITLAB_API_URL` into the `env` of an entry of your own in `~/.gemini/config/mcp_config.json`. The first is a path to a file in memory, not a secret. Steps, scope, role and checks: [`implementation/PREREQUISITES.md`, "GitLab token"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#gitlab-token).
  - **Brave and Toolradar:** keep the key in a mode 0600 file in memory and let a wrapper read it (not run): `"command": "sh", "args": ["-c", "BRAVE_API_KEY=\"$(cat /run/user/<uid>/brave/key)\" exec npx -y @brave/brave-search-mcp-server@2.2.0 --transport stdio --disabled-tools brave_answers"]`.
- Do not write a token or an API key into the personal file. It is a plaintext secret at rest, acceptable only on a disk that you have encrypted. Never put a value into the project file.

## Limits

| Kind | Limit | Basis |
|------|-------|-------|
| **Enforced by the client** | The six Playwright tools `browser_run_code_unsafe`, `browser_evaluate`, `browser_file_upload`, `browser_drag`, `browser_drop` and `browser_network_request` are in `disabledTools` of `playwright` | Vendor: `disabledTools` is a property of an MCP server. Not observed |
| **Enforced by the client, as documented** | A subagent has only the tools of its `tools` list. emage.code lists what the role needs (`read_file`, `send_message`, `write_file`, `edit_file`, `run_command`, `search_web`; `invoke_subagent` for the two orchestrators) and **no MCP tool**. `send_message` is in every list: a subagent reports to the main agent with it | The generated files set `excludeDefaultComponents: true`. The vendor says that then "only your Markdown body and explicit `tools` list apply". Not observed |
| **Enforced by the MCP server** | `GITLAB_PERMISSION_MODE=modify` refuses the delete and teardown tools of the `gitlab` server | [`implementation/PREREQUISITES.md`, "Server-side limits"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#server-side-limits). Needs the variable to reach the server, which is the open point on the environment |
| **Asks each time** | MCP tools. The vendor default is Ask, and Turbo allows them | Vendor page "Permissions". Your own permission settings apply: emage.code writes none |
| **Instruction only** | Which files a role may edit, and every other rule of `AGENTS.md`, for example that only the top-level session merges, tags and releases | `AGENTS.md` and the agent files |
| **Instruction only** | No command rule is installed. Antigravity gets no counterpart to the Codex rule file for `git push`, `git tag` and `glab mr merge` | ADR-019 D3 |
| **Missing tool** | The client documents no tool that lists or searches files. The 13 agents without `run_command` need the paths in their task, and their files say so | Vendor page "Hooks", "Supported tools" |
| **Partly enforced by the client** | Reading secrets. **Every agent holds `read_file`, not only those with `run_command`.** In the workspace it reads without asking. Outside it the App asks, and the CLI in its default mode `auto` does not (since 1.5.14). Commands run in the terminal sandbox where it is available: it hides paths that are not mounted and has no network. A command can leave it with your approval, in `auto` after an automatic check, and under Turbo there is no sandbox. Add the deny rules below. Mitigated, not closed | Vendor pages "Permissions", "Terminal sandbox"; [`implementation/PREREQUISITES.md`, "What this does not protect"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#what-this-does-not-protect) |

**Recommended: deny the credential files.** In the CLI add these to `~/.gemini/antigravity-cli/settings.json`; in the App add the same rules under Settings > Permissions. Use absolute paths. Not run.

```json
{
  "permissions": {
    "deny": [
      "read_file(/run/user/<uid>/gitlab-mcp)",
      "read_file(/dev/shm/gitlab-mcp)",
      "read_file(/home/<you>/.config/glab-cli)",
      "read_file(/home/<you>/.git-credentials)",
      "read_file(/home/<you>/.gemini/config/mcp_config.json)",
      "read_file(/home/<you>/.gemini/antigravity/mcp_oauth_tokens.json)"
    ]
  }
}
```

**What `excludeDefaultComponents: true` also does.** It leaves out the client's default system prompt sections. The vendor says that an agent inherits rules, skills and hooks by default (`inheritCustomizations`), but not how the two settings work together. So each agent file begins by telling the agent to read `AGENTS.md` and the security rules. The vendor also says that subagents inherit the permissions of the main agent, and the CLI page says that the main agent decides which tools a subagent gets, "including whether it can use MCP tools". How that sentence and a `tools` list work together is not described; it is in the check list ([Not verified](#not-verified)).

**Who has the servers.** Agents list no MCP tool and set `inheritMcp: false` (vendor page "Build plugins"; the default is `true`). Only a session in the client's default agent has the servers (ADR-019 D3), so work that needs one, such as reading an issue or opening a page, is done there. Each agent file says so in its first section. The client's own agents (`self`, `browser`, `research`) do not have these limits. Not observed.

**Optional: ask before Git commands that publish.** The vendor documents permission rules of the form `command(...)` in `~/.gemini/antigravity-cli/settings.json` for the CLI, under `permissions.allow`, `ask` and `deny`, with the precedence Deny, Ask, Allow. Look up the exact syntax on the vendor page "Permissions" before you write an entry. emage.code does not write this file. Whether the App reads it is not stated.

Further limits from the vendor pages:

- A **Turbo** preset allows MCP tools and, as the vendor describes it, reduces prompts. With it, the "asks each time" row above does not hold. Remote Agents use Turbo by default, and in the CLI `always-proceed` (`--dangerously-skip-permissions`) runs every tool without asking.
- A rule file may not exceed 24,000 bytes. All rules together may not exceed a budget of 20,000 tokens.
- Skills, subagents, workflows and MCP tools share one customization budget of 20,000 tokens. When it is exceeded, the largest items are shortened to name-only entries. How the 28 agents, the skills and the ten servers fit is not measured.

## Update

```bash
scripts/install.sh --target /path/to/your-project --platform antigravity --update
```

`.agents/` is the client's own folder. It may hold your skills, agents, rules and settings. So the installer changes only its own files there, with and without `--update` (ADR-019 D6, ADR-020):

- It records each file it writes, and removes only files of that record that emage.code no longer ships.
- It does not change or delete a file of yours in `.agents/`. One exception: a file at one of our paths that is byte for byte the same as ours counts as ours from then on. It is listed, updated, and removed when emage.code no longer ships it.
- If one of your files has the same path as a file it wants to write, it stops before it writes anything. The old versions then stay in place, without new fixes.
- `.agents/mcp_config.json` is merged like the other JSON configs: the servers of emage.code are written, your own entries stay.
- Run again with the same options, nothing changes.
- The record is the file `.emage-code-files.json` in `.agents/` and, for `AGENTS.md`, in the project root. **Commit both.** If one is lost, restore it from version control. Without the record in `.agents/` the next run stops at every file that it does not recognise.
- A file of emage.code that you changed is replaced, with a note that names it but without a copy: take your version from version control. If emage.code no longer ships that file, it stays, and Antigravity can still read it.
- A tool that you added to `disabledTools` of a generated server stays denied.

Antigravity rereads rules and skills before each turn, so an update applies to your next message. In the CLI, start a new conversation or run `/skills reload` to refresh the `/skills` list and the slash commands (vendor page "Customization discovery"). The pages read do not say when a changed `mcp_config.json` or agent file is read again.

## Troubleshooting

From the vendor pages only. The vendor's checklist for "If a customization doesn't load" covers: the location, the depth, the file name, the frontmatter, the manifest and name conflicts.

| Symptom | What to check |
|---------|---------------|
| No servers, no agents | Restricted Mode (App): trust the folder. See [Trust the project](#trust-the-project). `/mcp` and `/agents` show what Antigravity loaded |
| A rule has no effect | A rule needs a `trigger` (`always_on`, `model_decision`, `glob` or `manual`). With a missing or invalid value, Antigravity silently discards the rule. For `glob` the `globs` field is required. Only files directly in `.agents/rules/` are scanned |
| A rule is cut | The limits are 24,000 bytes per file and 20,000 tokens for all rules |
| A skill is missing | `.agents/skills/<folder>/SKILL.md`, one level deep, with `name` and `description`. In the CLI, run `/skills reload` or start a new conversation. Antigravity looks in the workspace folder and each parent folder up to the repository root, not in subfolders below it |
| A subagent hangs | The vendor lists a known issue: an unmapped or misspelled tool name in `tools` may hang the subagent. Check the `tools` line of the agent file against the tool names on the vendor page "Hooks" |
| An agent or skill shows with its name only | The aggregate customization budget of 20,000 tokens is exceeded, and the largest items are shortened |
| A remote server does not connect | The vendor requires Streamable HTTP. The connection timeout is 300 seconds, and a call times out after 180 seconds (`timeoutSeconds`) |
| A tool is not called | `disabledTools` and `enabledTools` filter tools of a server. `/mcp` shows the tools that are active |
| A skill or agent of the same name exists elsewhere | Antigravity keeps one of two skills or custom agents with the same name. The order is: the workspace, then your `~/.gemini/config/` folder, then `~/.agents/skills/` (skills only), then built-in ones. In the CLI, skills in `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/` win over all of these. Rules do not replace each other |

## Not verified

emage.code has not run this in Antigravity. Please go through this list once and report what differs.

- [ ] Open the project in the App and trust it. Or start `agy` and answer its trust prompt. Does `/mcp` list ten servers and not `hindsight` or `cwso`?
- [ ] In a folder you did not trust (App), the servers and the agents are blocked and the rules and skills still load, as the vendor says.
- [ ] In the CLI, an untrusted folder: what does the trust prompt block?
- [ ] `/skills` lists the `emage-*` skills, and `/emage-new-project` starts the workflow. Do all 45 skills fit the customization budget?
- [ ] `/agents` lists `orchestrator` and `poc-orchestrator` as main agents, and the other agents as subagents.
- [ ] A subagent whose `tools` list has no MCP tool cannot call an MCP tool. Does the same hold for a tool that is not in its list, for example `run_command` for a reviewer role? The generated files set `inheritMcp: false` and `excludeDefaultComponents: true`. Check it for a server of the project file and for one of your personal file.
- [ ] Does a stdio server inherit the environment of the App or `agy`? If not, does the `env` property in the personal file reach the server?
- [ ] The Playwright server refuses the six tools in `disabledTools`.
- [ ] The main session can call `gitlab` and `memory` tools, and asks before the first call.
- [ ] How the global and the workspace `mcp_config.json` combine when a server has the same name in both.
- [ ] The rule files stay within 24,000 bytes each and 20,000 tokens together.
- [ ] Does the App read `~/.gemini/antigravity-cli/settings.json`, or only the CLI?

## Vendor pages used

Read on 2026-12-22. They are the source of every statement above about Antigravity.

- Model Context Protocol (MCP)
- Skills, Rules, Subagents
- Permissions, Workspace trust, Sandbox
- Customization discovery, Hooks, Settings, Slash commands

See also: [MCP Servers](mcp-servers), [Codex Setup](codex-setup), [Cline Setup](cline-setup).
