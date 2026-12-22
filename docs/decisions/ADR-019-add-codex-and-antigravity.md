# ADR-019 — add-codex-and-antigravity

> Filename: `ADR-019-add-codex-and-antigravity.md` (zero-padded sequential, kebab-case slug).

- **Status**: Accepted by the user on 2026-12-22. The question was "Do you accept ADR-019, the design for Codex and Antigravity?" with its five points in short; the answer, verbatim: "Accept (Recommended)". The user had decided to add both platforms the same day, verbatim: "For the next release also plan to add Codex and Antigravity."
- **Date**: 2026-12-22
- **Decider(s)**: the user. Drafted by the orchestrator.
- **Tasks**: T1005 to T1010
- **Requirements**: `docs/plans/plan-240-codex-antigravity.md`

## Context

emage.code generates four platforms. Codex (OpenAI) and Antigravity (Google) are added. Facts, read on 2026-12-22 in the vendors' documentation (Codex CLI 0.179.0, Antigravity CLI 1.6.2; no client was run):

| Topic | Codex | Antigravity |
|---|---|---|
| Always-loaded text | root `AGENTS.md`, up to 32 KiB in total | root `AGENTS.md`; a rule file up to 24,000 bytes |
| Skills | `.agents/skills/<name>/SKILL.md` | the same folder |
| Commands | custom prompts are deprecated in favour of skills | skills are the slash commands |
| Scoped rules | none; `.codex/rules/*.rules` are command rules | `.agents/rules/*.md`; a file without a valid `trigger` is dropped silently |
| Agents | `.codex/agents/*.toml` | `.agents/agents/*.md` |
| Tool limit for one agent | **none for MCP servers, sandbox and approvals**: they come from the parent session. An agent file can only switch off features (`shell_tool`, `apps`, `plugins`, `memories`, `request_permissions_tool`) | a `tools` allowlist; an unknown tool name can hang the agent |
| MCP servers | `.codex/config.toml`, trusted projects only | `.agents/mcp_config.json`, trusted folders only |
| Values from the environment | `env_vars`, `bearer_token_env_var`, `env_http_headers`; a URL is literal | none documented for a workspace file |
| Limits for a server | `enabled_tools`, `disabled_tools`, an approval mode | `enabledTools`, `disabledTools`; a call asks by default |

ADR-014 removed Gemini CLI because the harness dropped the per-agent tool lists that the client enforced. That must not happen again.

## Decision

**D1. Two manifests, one shared folder.** `antigravity` owns `.agents/`. `codex` owns `.codex/` and names `antigravity` as the source of its skills, so `.agents/skills/` is generated once.

**D2. Commands become skills** named `emage-<command>`. The prefix avoids the names of the clients' own commands and of the two skills that share a name with a command (`code-review`, `skillify`).

**D3. Agent limits are enforced where the client can, and stated where it cannot.**
- Antigravity: every agent gets a `tools` list, `inheritMcp: false` (the vendor's default is `true`, TL-T1010-02) and `excludeDefaultComponents: true`, because the vendor states only for that setting that nothing but the list applies; `send_message` is in every list, so that an agent can report. Only tool names that the vendor documents for custom agents or hooks are written. No MCP tool is written: whether the list accepts the name of one MCP tool is not documented, and the generic `call_mcp_tool` would open every server. The main session keeps the servers. Each agent file begins with the files the agent must read and the MCP tools it does not have, because `excludeDefaultComponents` may also leave out `AGENTS.md` (SEC-T1009-04).
- Codex: the generated instructions of each agent begin with its limits and say that Codex does not enforce them. To make up for that, every server that emage.code gives only to named agents (`denyUnlessGranted`) asks for approval on each call and offers only the tools that some agent holds (`enabled_tools`, SEC-T1009-02). Each agent file switches off connectors, plugins and the request for more permissions.
- `denyTools` of a server becomes the client's own deny list on both.

**D4. No secret and no guess in a generated file.** A server whose address or header comes from an environment variable that the client cannot read (`hindsight`, `cwso`) is left out and documented. An environment variable is forwarded by name on Codex. On Antigravity the name is left out, and the documentation says how to set it.

**D5. Command rules for Codex** ask before the Git commands that `AGENTS.md` allows only after the user's approval. They only tighten. No sandbox or approval setting is generated, because it could loosen the user's own.

**D6. The installer never deletes what it did not write.** `.agents/` and `.codex/` are the clients' own folders and may hold the user's skills, agents and settings. The other platforms' `rsync --delete` is not used. The installer records each file it writes, removes only files of that record, and stops before the first write when a file of the user's own is in the way. In `.codex/config.toml` it owns one marked block; `.agents/mcp_config.json` is merged like the other JSON configurations.

## Alternatives considered

| Option | Pros | Cons | Why not chosen |
|--------|------|------|----------------|
| One platform `agents-standard` for both | one manifest | the agents, servers and rules differ; a name nobody looks for | users ask for Codex or Antigravity |
| Codex without agent files | nothing that is not enforced | no roles, which are the core of emage.code | stated limits and approvals are the honest middle way |
| `call_mcp_tool` for Antigravity agents that hold an MCP tool | agents reach GitLab and Playwright | opens every server to them | the reason of ADR-014 |
| Ship as a plugin for each client | the clients' own install path | a second distribution channel and its review | possible later |

## Consequences

- **Positive**: two more clients from the same source; `.agents/skills` is an open standard that further clients read.
- **Negative**: on Antigravity, agents such as `qa-engineer` cannot use Playwright or GitLab themselves. On Codex the limits of an agent are instructions.
- **Risks introduced**: the vendors change fast; Codex calls its command rules experimental. Nothing was observed in a running client.
- **Follow-ups**: a live check in both clients by the user, tracked in `docs/tracked-debt.md`.

## Validation

The generated Codex configuration validates against the vendor's published schema (done on 2026-12-22 with Python `jsonschema`; a test pins the key names). Tests pin the tool names, the triggers, the approval mode and the owned-file behaviour. The live check confirms that each client lists the agents, skills and servers.
