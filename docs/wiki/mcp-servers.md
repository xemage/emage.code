---
title: MCP Servers
---
# MCP Servers

emage.code uses [Model Context Protocol](https://modelcontextprotocol.io) servers as the integration layer between agents and external tools.

All servers are declared once in [`implementation/knowledge/mcp/servers.yaml`](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/knowledge/mcp/servers.yaml) and projected to platform-specific config files.

## Tag system

| Tag | Behaviour |
|-----|-----------|
| `core` | Emitted to **every** platform, always available |
| `extended` | Emitted only to platforms that opt in via their manifest (`opencode`, `claude-code`, `cline`, `codex`, `antigravity`). `github` opts in to no `extended` server as a whole; it carries `security-audit` and `poc-security-audit` only, through `extraPlatforms: [github]` on those two entries (T690) |

## Core servers (always available)

| Server | Purpose | Used by |
|--------|---------|---------|
| `gitlab` | Repository, issues, MRs, pipelines | Named tools only (no agent holds the whole server): Orchestrator, PoC Orchestrator, Scrum Master, QA Engineer, DevOps, Release Manager, PoC DevOps |
| `playwright` | Browser automation, E2E testing | Named tools only: QA, Frontend, Demo Agent, PoC QA |
| `memory` | Persistent knowledge graph | Orchestrator, PoC Orchestrator (team memory) |
| `brave` | Technology discovery (web search). Launched with `--transport stdio --disabled-tools brave_answers`: the Answers tool of 2.2.0 is off (SEC-T925-02, the user's choice of 2026-11-29); a non-empty `BRAVE_MCP_ENABLED_TOOLS` in your environment makes the server refuse to start (see `docs/wiki/mcp-pin-bump-checklist.md`) | No agent lists its tools (Technology Scout and Feasibility hold no token); available to the session |
| `context7` | Framework / API documentation lookup | No agent lists its tools (Technology Scout and Integration hold no token); available to the session |
| `hindsight` | Remote MCP endpoint; its URL is read from `HINDSIGHT_MCP_URL` | No agent lists its tools; available to the session |

The `fetch` server was removed in v8.0.0 (audit SEC-T646-01): it followed redirects blindly. Agents read web pages with the platform `web` tool; no agent is granted a fetch tool any more, and no agent was given Playwright in its place. See [Migrating an existing install](#migrating-an-existing-install-from-v7x).

## Extended servers (opt-in)

`cwso`, `hf-mcp-server`, `context-retriever`, `security-audit`, `poc-security-audit`, `toolradar`.

The `docker` and `postgresql` servers were removed in v8.0.0 (audit SEC-002); see [Migrating an existing install](#migrating-an-existing-install-from-v7x). The `github` server (the GitHub MCP container) was removed in v9.0.0 (user decision 2026-10-22): `install.sh --update` prunes the generated entry through the provenance sidecar; if you used it, copy the entry from your old config under your own server name (for example `github-mine`) before updating.

Most require additional credentials — see [`servers.yaml`](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/knowledge/mcp/servers.yaml) for the full env-var contract. The two Python servers `security-audit` and `poc-security-audit` need no credentials; `poc-security-audit` is described [below](#poc-security-scan-server-poc-security-audit).

**`security-audit` child environment (T714, SEC-T714-01).** `npm`, `pip-audit`, `dotnet` and `rg` run with an allowlisted environment, not the server's whole one: the search path, `HOME`, temporary-directory, locale, proxy and CA-certificate variables, and the pointers to the tools' own configuration (`PIP_CONFIG_FILE`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`, `NPM_CONFIG_USERCONFIG`, `NPM_CONFIG_GLOBALCONFIG`, `NUGET_PACKAGES`); `DOTNET_CLI_TELEMETRY_OPTOUT=1` and `DOTNET_NOLOGO=1` are always set. A package index set only in the environment is not passed, because it can carry a credential: while `PIP_INDEX_URL`, `PIP_EXTRA_INDEX_URL` or `PIP_FIND_LINKS` is set, `run_pip_audit` returns an error, and while any `npm_config_*registry` variable is set (any case, scoped registries included), `run_npm_audit` returns an error, instead of resolving against the public index. The error names the variable, never its value. Move the setting into `pip.conf` or `.npmrc`, unset the variable and restart the server. NuGet takes its package sources from `NuGet.Config`, not from the environment, so `dotnet` has no such check; a source credential held only in `NuGetPackageSourceCredentials_<source>` is not passed, and the private feed then fails with an authentication error unless `NuGet.Config` or a credential provider supplies one (NuGet documentation; not run here). Both servers refuse an allowed root of `/`, `$HOME` or an ancestor of `$HOME`.

## Tools load on demand (Claude Code)

Every server in the generated `.mcp.json` carries `"alwaysLoad": false`: Claude Code sends the names of its tools and
loads a tool's description when it is needed, also for tools that the server's author marked to load at the start
(Context7: 2,200 tokens on every turn, measured with `/context` on 2026-12-22; plan-240, T1013). Claude Code reads the
setting this way since v2.1.287. An update of emage.code writes `false` again.

To have a server's tools at hand from the start, add its entry with `"alwaysLoad": true` to your own settings for this
project. Claude Code then uses your whole entry instead of the one in the project's file. From then on this server
is yours: an update of emage.code no longer changes its version or its limits. So copy the whole entry, and change
the version yourself when a release does. For example:

```bash
claude mcp add-json context7 '{"type":"http","url":"https://mcp.context7.com/mcp","alwaysLoad":true}'
```

`claude mcp add` has no option for this setting.

## Codex and Antigravity

Added for ADR-019 (accepted on 2026-12-22; plan-240). Both platforms get ten of the twelve servers: `hindsight` and `cwso` are **not generated**, because their address (and, for `cwso`, the bearer token and `Origin` header) come from the environment, and neither client documents a way to read a URL from the environment in a project file (ADR-019 D4). Add them in your personal configuration, as shown in [Codex Setup](codex-setup#mcp-servers) and [Antigravity Setup](antigravity-setup#mcp-servers). **Observed so far:** on 2026-12-23 Codex CLI 0.172.0-alpha.2 listed the ten servers of a trusted project. No server was started, and nobody has tried Antigravity. Every other statement below comes from the vendor documentation read on 2026-12-22 or from the generated files.

| Question | Codex (`.codex/config.toml`) | Antigravity (`.agents/mcp_config.json`) |
|----------|------------------------------|------------------------------------------|
| Names that carry a credential | `env_vars`: `GITLAB_PERSONAL_ACCESS_TOKEN`, `GITLAB_PERSONAL_ACCESS_TOKEN_FILE`, `GITLAB_API_URL` (gitlab), `BRAVE_API_KEY` (brave), `TOOLRADAR_API_KEY` (toolradar). The names are forwarded; no value is written | None. The vendor documents no form that reads a value from the environment in a workspace file. Whether a server inherits the environment is not documented |
| Literal value | `env = { GITLAB_PERMISSION_MODE = "modify" }` on gitlab | `env`: `GITLAB_PERMISSION_MODE` on gitlab |
| Remote servers (`context7`, `hf-mcp-server`) | `url` | `serverUrl` (Streamable HTTP is required by the vendor) |
| The six Playwright tools | `disabled_tools` | `disabledTools` |
| Approval | `default_tools_approval_mode = "prompt"` on gitlab, playwright, memory, context-retriever, security-audit, poc-security-audit, answered by you or, with `approvals_reviewer = "auto_review"`, by a second model; the client default on the other four | The client default: MCP tools ask, unless the Turbo preset is on |
| What one agent may call | Every agent has the servers of the session, cut to the tools that at least one role holds (`enabled_tools`; 44 for GitLab, `memory` whole). Connectors, plugins and requests for more permissions are off in each agent file. The other limits of a role are text, and Codex does not enforce them | The agent files list no MCP tool and set `excludeDefaultComponents: true` and `inheritMcp: false`, so by the vendor's description a subagent has none; the main session has the servers. Not observed ([Antigravity Setup](antigravity-setup#limits)) |
| Command rules | `.codex/rules/emage-code.rules`: `prompt` before `git push`, `git reset --hard`, `git clean`, `git branch -D` or `--delete`, `git rebase`, `git commit --amend`, `git tag`, `glab mr merge`, `glab release create` | None generated |
| Trust | Project `.codex/config.toml` and rules load only in a trusted project; the vendor states no trust requirement for `.codex/agents/` | App: Restricted Mode blocks `mcp_config.json` and workspace custom agents; rules and skills load. CLI: its own startup trust prompt, not described in the pages read |

`GITLAB_PERMISSION_MODE=modify` is enforced by the `gitlab` server itself (see [`implementation/PREREQUISITES.md`, "Server-side limits"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#server-side-limits)) and does not depend on the client, provided the variable reaches the server. A user-owned `playwright-local` entry is another server on both platforms and is covered by neither `disabled_tools` nor `disabledTools`.

## Required environment variables

| Variable | Server | Notes |
|----------|--------|-------|
| `GITLAB_PERSONAL_ACCESS_TOKEN_FILE` | `gitlab` | Recommended (T665). A **path** to a mode 0600 file that holds the token; not a secret. Keep the file in memory: `$XDG_RUNTIME_DIR`, else `/dev/shm` (T689). See [GitLab token](#gitlab-token) |
| `GITLAB_PERSONAL_ACCESS_TOKEN` | `gitlab` | The token itself (environment mode, still supported). A fine-grained token, or a legacy one with scope `api`, limited by role; expiry at most 90 days: see [GitLab token](#gitlab-token). A non-empty value wins over the file. An export in a shell profile file is a plaintext secret at rest, acceptable only on a disk that you have encrypted |
| `GITLAB_API_URL` | `gitlab` | Not a secret |
| `BRAVE_API_KEY` | `brave` | Free tier: 2000 queries/month |
| `HINDSIGHT_MCP_URL` | `hindsight` | URL of the remote endpoint |
| `CWSO_MCP_URL` | `cwso` (extended) | URL of the remote endpoint |
| `CWSO_BEARER_TOKEN` | `cwso` (extended) | Sent as `Authorization: Bearer <value>` |
| `CWSO_ORIGIN` | `cwso` (extended) | Sent as the `Origin` header |
| `TOOLRADAR_API_KEY` | `toolradar` (extended) | API key |

The placeholder form differs per platform (verification status: [Placeholder forms](#placeholder-forms)). Claude Code's `.mcp.json` references these as `${VAR}`, and as `${VAR:-}` for the two GitLab token variables (an optional empty default, T665); GitHub Copilot / VS Code and Cline use `${env:VAR}`; Opencode uses `{env:VAR}`. Claude Code reports an unset variable in `claude mcp list` and uses the literal `${VAR}` text. Export the variables for the servers you use in the environment that starts your assistant. Codex has no placeholder: `.codex/config.toml` lists the variable names in `env_vars`, and Codex forwards them. Antigravity's `.agents/mcp_config.json` names no variable at all (see [Codex and Antigravity](#codex-and-antigravity)). `HINDSIGHT_MCP_URL`, `CWSO_MCP_URL`, `CWSO_BEARER_TOKEN` and `CWSO_ORIGIN` are not used by those two platforms.

> **Never commit these.** Use environment variables or a secret vault. See [`SECURITY.md`](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/SECURITY.md) for the full rules.

## GitLab token

The `gitlab` server needs one token. All steps, tables, checks and limits are in **one place**: [`implementation/PREREQUISITES.md`, "GitLab token"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#gitlab-token). Start there with "Recommended setup". This page does not repeat the tables, so the two cannot disagree.

In short:

- **A fine-grained token of a GitLab user of its own for the agents.** Checked on gitlab.com on 2027-01-01 and 2027-01-02: such a token allowed what the agents' tools need and refused the 19 permissions that it must not have, and the `gitlab` server ran with it. The older result "not usable" (2026-10-24) is out of date. Use two tokens, one for the `gitlab` server and one for `glab` and git, both limited to chosen projects, with an expiry of at most 90 days. Never use your own `glab` or git token for the server.
- **The token alone does not prevent a merge.** GitLab carries out a command in a comment, such as `/merge`, with the rights of the user who owns the token (tried on 2027-01-01). What prevents it is the low **role** of that user (Planner or Reporter where enough, Developer at most, never Maintainer or Owner), together with protected branches and protected tags. What these stop comes from GitLab's documentation; we did not try it. Details: [`implementation/PREREQUISITES.md`, "What the token does not prevent"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#what-the-token-does-not-prevent).
- **A legacy token needs the scope `api`.** The roles that write issues and notes (`qa-engineer`, `scrum-master`) cannot work with `read_api`, and `write_repository` does not authenticate against the REST API; do not add scopes. For a personal access token `api` also covers Git over HTTP, so only the role limits it. Take one only where a fine-grained token is not offered ("Token type").
- **One token, and a Developer-level one if you use the merge-request roles.** This is the token for the `gitlab` server. `orchestrator`, `poc-orchestrator` and `release-manager` hold `create_merge_request`, which needs Developer. A Developer-level `api` token can push to unprotected branches, create tags and start pipelines that run code on your runners, whatever the agents' tool lists say; a token per role is not offered (decision of 2026-10-22). If you want a lower-privilege token, the **Reporter profile** (a Planner or Reporter token; those three roles are meant to hand merge requests to the top-level session, and `create_merge_request` is expected to fail with an authorization error; unverified, not run, and the agent files are unchanged for this profile) is a supported mode; that token is not read-only (it still reads the project and writes issues and notes), and the role holds per project, so use a project or group access token or a dedicated user. The exposure wording, what keeps working and the unverified points: [`implementation/PREREQUISITES.md`, "Reporter profile"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#reporter-profile).
- **File mode** (`GITLAB_PERSONAL_ACCESS_TOKEN_FILE`) keeps the token out of the process environment (observed to work, live check 3); the exported variable stays supported. Remove the old export when you adopt it, because a non-empty variable wins over the file.
- **The default placement is in memory, not at rest on disk (T689).** Put the file under `$XDG_RUNTIME_DIR` (a tmpfs owned by you), else under `/dev/shm` (a tmpfs in a world-traversable directory, so use a mode 0700 subdirectory that you own); with systemd, `$XDG_RUNTIME_DIR` is removed when your last session ends unless lingering is enabled, and a file under `/dev/shm` survives logout (unless systemd-logind removes your IPC objects, `RemoveIPC=yes`; unverified) but not a reboot, so write it again at login or after a reboot, for example from a keyring or a gpg-encrypted store, and restart the VS Code server afterwards (it reads its environment once, when it starts). tmpfs can still be swapped, and a hibernation image (written to swap) holds it too, unless swap is encrypted. The harness no longer assumes full-disk encryption (the user rejected that assumption on 2026-10-24, D-3): a token file on a persistent disk, and an `export` of the token in a shell profile file, are plaintext secrets at rest, acceptable only on a disk that you have encrypted. `scripts/check-gitlab-token.py` warns (exit 1) about a token file on a persistent file system.
- **The server can run as a second user of the computer,** so that the assistant cannot read the token. This is optional. The steps were run from start to end in a virtual machine with Debian 13 (2027-01-02). For whom it is worth it and what it does not solve: [`implementation/PREREQUISITES.md`, "Run the server as a second user"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#run-the-server-as-a-second-user).
- **Claude Code: `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` stops the `gitlab` server from connecting** (live check 2, observed; cause unverified), so do not combine the two. If you use the Claude Code Bash sandbox, check your home directory afterwards for empty placeholder dotfiles: an empty `~/.bash_profile` left by the sandbox hid the user's whole shell environment (details and the unverified cause: [`implementation/PREREQUISITES.md`, "Per-client posture"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#per-client-posture)).
- **Server-side limit.** The generated entry sets `GITLAB_PERMISSION_MODE=modify`: the pinned `@zereight/mcp-gitlab@3.1.2` refuses every delete and teardown tool on every client (the teardown list is from the README shipped in the 3.1.2 package; not observed in a run), including your own session. A stricter `readonly` of yours stays when you update (not inside the generated block on Codex). It does not stop a shell that holds the token from calling the API. It also leaves `update_protected_branch`, `rebase_merge_request` and `update_file_patch` (new in 3.x) allowed **(code of 3.1.2)**: keep the token below the Maintainer role, and to block the three as well, deny them with `GITLAB_DENIED_TOOLS_REGEX` and the pattern in [`implementation/PREREQUISITES.md`, "Server-side limits"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#server-side-limits); the pattern alone does not make a Maintainer token safe (SEC-T978-01). The server reads four more operator controls that the entry does not set (`GITLAB_DENIED_TOOLS_REGEX`, `GITLAB_ALLOWED_PROJECT_IDS`, `GITLAB_TOOLS`, `GITLAB_TOOLSETS`). Version 3.0.0 removed `GITLAB_READ_ONLY_MODE`, `GITLAB_ALLOWED_GROUPS`, `USE_GITLAB_WIKI`, `USE_MILESTONE` and `USE_PIPELINE`: an active removed setting in your own `gitlab` entry stops the server from starting (the generated entry sets none of them; `GITLAB_PERMISSION_MODE` is unchanged). What each control does, its limits and the unverified points are in [`implementation/PREREQUISITES.md`, "Server-side limits"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#server-side-limits).
- **The residual stays open** and was re-accepted by the user on 2026-10-16: an agent that runs as your OS user can read the token file or the `glab` credentials. Mitigated, not closed. `glab` reads `GITLAB_TOKEN` from the environment ahead of its config file, and its own stored login (an OAuth token and a refresh token, not `glpat-` tokens, so a prefix search misses them) is a second plaintext copy at rest: check `glab auth status`.
- **`scripts/check-gitlab-token.py`** (standard library only, read-only, never prints the token) checks scope, expiry and owner of the token that the server uses (for a fine-grained token it also compares the permissions that GitLab lists with our table and counts the projects, which was not yet tried with a real token; it ends with exit code 2 if the user permissions "Personal Access Token: Read" and "User: Read" are missing; `--check-permissions` tries its permissions, with a throwaway token in a private scratch project), and warns about a token file on a persistent file system (it fails soft where it cannot read the mount table: the result line then ends with `WARNING: storage check not determined, the at-rest check was skipped`, exit 0, or exit 1 with `--strict-storage`; the answer is the file system as the checker sees it, so run it in the same container or host as the MCP server).

### Placeholder forms

What each client does with the placeholder the generator writes, as read on 2026-10-16 (documentation and vendor source on the vendors' main branches, not matched to installed releases; **none observed in a live run**):

| Client | Generated | Documented form | Finding | Status |
|--------|-----------|-----------------|---------|--------|
| Claude Code | `${VAR}`, `${VAR:-}` for the GitLab token variables | `${VAR}` and `${VAR:-default}` | An unset `${VAR}` stays as literal text, hence the empty default | documented; the empty default is unverified |
| GitHub Copilot / VS Code | `${env:VAR}` | `${env:NAME}` through the variables reference that the MCP page points to | Unchanged. An unset variable's behaviour is not stated | documented (indirect); unset unverified |
| Opencode | `{env:VAR}` | `{env:VAR}` | Unchanged; unset is an empty string | documented |
| Cline | `${env:VAR}` | not shown on the vendor page | The VS Code extension expands `${env:VAR}` (source) and leaves an unset one as literal text; the CLI/SDK loader was not shown to expand | source read; CLI unverified |

## Playwright server (`playwright`)

The `playwright` entry (`@playwright/mcp@0.0.87`, Chrome for Testing 160.0.8195.19; the pin moved from 0.0.83 in v14.0.0 because the browser of 0.0.83 has the exploited CVE-2026-125350) is a `core` server for browser automation and E2E testing. It is launched with `--headless --isolated --browser chromium --sandbox --block-service-workers --no-webmcp` and a `--blocked-origins` list that names loopback, link-local, private and carrier-grade-NAT address ranges, `localhost` forms, IPv6 loopback and mapped forms, and user-information URLs. The list is one argument made of semicolon-separated glob patterns (`*` is a wildcard and `{a,b}` is brace alternation, so `172.{16,...,31}.*` covers 172.16 to 172.31). Do not split it, quote it again or expand it. In the T654 and T655 tests the entry was started by a driver that spawned the server directly, without a shell, on Linux; clients that route `args` through a shell, and Windows, are unverified, and a shell would treat the `;` and `*` in this value specially.

It needs a browser that is not installed by `npx`: see [`implementation/PREREQUISITES.md`](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md). Output files (snapshots, downloads from visited pages) are written to `.playwright-mcp/` in the launch directory. This repository's `.gitignore` excludes it, but `install.sh` does not edit the `.gitignore` of a project that installs emage.code: add `.playwright-mcp/` to that project's `.gitignore`, or point `--output-dir` at an ignored path in a user-owned entry, so page content is not committed by accident. **After an update from a release before v14.0.0, install the browser again** (`npx -y @playwright/mcp@0.0.87 install-browser chrome-for-testing`): the new pin needs another browser revision, and a `playwright-local` entry of your own keeps its old pin and its old browser until you change `0.0.83` in it to `0.0.87` (details: `implementation/PREREQUISITES.md`).

**Local apps are blocked.** The same list denies `localhost`, `127.*`, `*.localhost`, `10.*`, `192.168.*` and `172.16` to `172.31`, which are the addresses of a local dev server. With the shipped entry the first request to a local app fails with `net::ERR_BLOCKED_BY_CLIENT`, so **the shipped `playwright` entry cannot be used for E2E testing of a local app**. Do not edit its arguments: they are generator-owned and `install.sh --update` restores them. To test a local app, add a second, user-owned entry named `playwright-local` that has the same arguments without `--blocked-origins` (the JSON is in `implementation/PREREQUISITES.md`, section "Local apps are blocked by the shipped entry"). It has no origin restriction at all, so a page it opens can reach every address your host reaches, including internal services and cloud metadata endpoints; use it only on a development machine, for your own pages, and remove it afterwards. `scripts/merge-mcp-json.py` keeps keys that exist only in your file and prunes a name only if the old provenance sidecar lists it as generator-owned or you pass it to `--force-prune-keys`, so `playwright-local` survives `install.sh --update` (a test pins this). The generated agent tool lines name the `playwright` server's tools, not `playwright-local`'s, so on Claude Code and GitHub Copilot/VS Code subagents do not receive the second server's tools; on Opencode an agent's tool list does not restrict MCP tools, so any agent can call them. The server-level denial of six tools ([below](#server-level-denial-of-six-playwright-tools)) covers the `playwright` server only: `playwright-local` is another server name and is not denied, on any platform. The entry has no origin restriction and includes `browser_run_code_unsafe`: use it from your own session on a development machine, and remove it when you are done.

**Limits. This is not a security boundary.** The origin flags block a direct navigation or sub-request to a listed origin. They do not cover redirects (an allowed page that answers `302` to a blocked address still reaches it, and the page content is returned to the model), WebSockets, a DNS name that resolves to an internal address, or the `browser_run_code_unsafe` tool, which runs code on the host. The flags only narrow what the entry reaches; the Playwright `--help` text says the same. Four agents (`qa-engineer`, `frontend-developer`, `poc-qa-engineer`, `demo-agent`) hold named Playwright tools only (T657, SEC-T655-01): none holds the whole server or `browser_run_code_unsafe`, `browser_evaluate` or `browser_file_upload`. Where that narrowing is in force depends on the platform; see [MCP tool names per platform](#mcp-tool-names-per-platform). On the platform where it is not in force (Opencode) an agent's tool list does not restrict MCP tools: every agent, not only these four, can call every tool of every configured MCP server that is not denied server-wide or, since T663, per agent ([Per-agent denial](#per-agent-denial-on-opencode-t663-sec-t658-01-sec-t663-01): the six tools for every agent and `<server>_*` for every non-exempt server an agent holds no token of). Since T658 (SEC-T657-01) the generator denies six tools of the shipped `playwright` server on Opencode ([Server-level denial](#server-level-denial-of-six-playwright-tools)). The Copilot row rests on vendor documentation and source, not on a live run. On GitHub Copilot/VS Code the agents' MCP grants (`gitlab`, `memory`, `playwright`) take effect for the first time in this release; before, the tokens were ignored. Granted tools such as `browser_snapshot`, `browser_take_screenshot`, `browser_console_messages`, `browser_network_requests` and `browser_find` can write to a workspace-relative `filename` and send page URLs and console output to the model provider: use synthetic data and test accounts only. Pages the agent opens can contain prompt-injection text, and nothing here filters it. Evidence: `docs/artifacts/fetch-replacement-evaluation-v1.md`.

## Server-level denial of six Playwright tools

Opencode does not restrict MCP tools by an agent's tool list, so the narrowed grants above are not enforced there. For Opencode the vendor documents a server-level denial, and the generator emits it (T658, SEC-T657-01) for exactly these six tools of the `playwright` server: `browser_run_code_unsafe`, `browser_evaluate`, `browser_file_upload`, `browser_drag`, `browser_drop` and `browser_network_request` (the singular; the granted `browser_network_requests` is not denied). The one list is `denyTools` on the `playwright` entry of `implementation/knowledge/mcp/servers.yaml`; the projections are generated.

| Platform | Emitted form | File |
|---|---|---|
| Opencode | top-level `permission` entries `"playwright_browser_evaluate": "deny"` and the five others (`playwright_<tool>`) | `.opencode/opencode.json` |
| Claude Code, GitHub Copilot / VS Code, Cline | none needed or none available; see the table below | none |
| Codex | `disabled_tools` on `[mcp_servers.playwright]`, listing the six names (ADR-019 D3; vendor documentation, not observed) | `.codex/config.toml` |
| Antigravity | `disabledTools` on the `playwright` server, listing the six names (ADR-019 D3; vendor documentation, not observed) | `.agents/mcp_config.json` |

- **Status: documented and read from vendor source, not observed in a live run.** Sources, the exact lines read, and what is unverified: `docs/artifacts/mcp-server-denials-v1.md` (recorded before Cursor was removed, before Pi was removed and before Gemini CLI was removed; its Cursor, Pi and Gemini CLI rows are historical).
- **Opencode: the last matching rule wins, and an agent's own rules come after the global ones.** The generated agent files grant only named Playwright tools (19 of the 25 default tools exist outside the denial list; the four agents hold between 12 and 18 of them) and never one of the six, so the denial holds for every shipped agent (a test models the order). An agent file of your own that allows one of these names, `playwright_*` or `*` is later in the order and overrides the denial. The per-agent `deny` entries described below (T663) are written into every generated agent file and survive a broader allow of the global config; they do not survive an allow written later in your own agent file or another config source. Opencode's `--auto` mode still enforces an explicit `deny`.
- **`playwright-local` is not covered.** A user-owned entry named `playwright-local` is another server name (`playwright-local_browser_evaluate` on Opencode). It is not denied and it still holds `browser_run_code_unsafe`.
- **Install merge:** `install.sh` runs `scripts/merge-mcp-json.py` whenever the config already exists, in every mode (`--update`, `--projections-only` and, since T672, a plain install, which used to overwrite it), with or without the provenance sidecar. A rule of yours that the generated `deny` replaces is named on stderr (names only, never values). Your `GITLAB_PERMISSION_MODE` stays when it is `readonly`, any other value becomes the generated `modify`; both are named. For Opencode it keeps your own `permission` rules (a string such as `"allow"` becomes `{"*": "allow"}`), sets the six generated keys to `deny` and puts them last, so your earlier wildcard cannot win in the same file. The six names are generator-owned: an edit that re-allows one is undone by the next update. To use one of these tools, add a server entry of your own under another name. An element the generator stops shipping later stays in your file until you remove it. On Opencode the guarantee that the denial comes last holds inside one file: Opencode merges several config sources, and a `playwright_*: allow` in another source can still follow it.
- **Still open:** on Opencode the per-agent denial below closes every non-exempt server for every generated agent that does not hold it; what stays open there is the exempt read/search servers, the built-in agents and agent files of your own (below).

### Per-agent denial on Opencode (T663, SEC-T658-01, SEC-T663-01)

The generator writes `deny` entries into the `permission:` map of **every** Opencode agent file (`.opencode/agents/*.md`). Since T836 (SEC-T663-02) the agent grants and denials are written as the documented agent `permission:` map, with the same names in the same order (`allow` for a grant, `deny` for a denial); the deprecated `tools:` map, in which Opencode documents `true` as equivalent to an `allow` and `false` as equivalent to a `deny` permission, is no longer written. Opencode applies the last matching rule, so a deny written after an allow survives a broader allow before it, and a wildcard deny written before named allows leaves exactly those allows:

- `playwright_<tool>: deny` for the six tools above, for every agent, last in the file (the `denyTools` list; it also stays in the server-level denial).
- `<server>_*: deny` for every non-exempt server an agent holds no token of, after the agent's allows. The flag is `denyUnlessGranted`, declared on **every** entry of `servers.yaml` (the 12 servers the Opencode manifest carries): `true` for gitlab, playwright, memory, security-audit, poc-security-audit and context-retriever; `denyUnlessGranted: false`, an explicit exemption, for brave, context7, hindsight, cwso, hf-mcp-server and toolradar (user decision of 2026-10-16, "Exempt the read/search servers": generated agents, including a primary orchestrator, keep search, documentation and memory-layer access). It is a wildcard on purpose: a list of write tools would miss the tools a pin bump adds and the mixed-access tools (`execute_graphql`, `gitlab_api_request`). For `gitlab` that is 21 of the 28 agents (for example tech-lead), which therefore also lose the GitLab read tools; the seven GitLab holders (qa-engineer, scrum-master, orchestrator, poc-orchestrator, devops-engineer, release-manager, poc-devops-engineer) get `gitlab_*: deny` first and their named allows after it.
- **Named-subset rule:** an agent that holds only named tools of a server gets that server's `<server>_*: deny` as one of the FIRST entries of its map, and its named `<server>_<tool>: allow` entries follow it. The named tools are then the only tools of that server it can call. This applies to all seven GitLab holders (qa-engineer, scrum-master, orchestrator, poc-orchestrator, devops-engineer, release-manager and poc-devops-engineer; `gitlab`), to the four Playwright agents (`playwright`), to security-engineer and poc-security-engineer (`security-audit`, `poc-security-audit`) and to context-retriever. Here the order of the entries, not a distinct name, makes the pair work: do not reorder the file (the installer restores it on update).
- **Servers that no agent holds and that are not exempt** would be denied in every generated agent file, including the orchestrators that can be selected as the primary agent (on Claude Code a subagent without the token cannot call them either, but the main session is not a subagent and keeps them). No such server ships since T1004: `supabase`, the last one, was removed (user decision of 2026-12-21, plan-239), and the generator no longer writes `supabase_*: deny`. The exempt servers (`brave`, `context7`, `hindsight`, `cwso`, `hf-mcp-server`, `toolradar`) get no entry at all.
- **Generic tool names (T839, SEC-T837-03):** of the generic names in an agent's source tool line, only `edit` (a real Opencode permission key, listed in `permissionKeys` of the Opencode manifest) is written to the `permission:` map. `read` is no longer written: `read: allow` came after Opencode's default read rules for `*.env` and `*.env.*` and re-allowed reading them without a prompt (last match wins); without it, the default read rules apply again. `search`, `execute`, `web`, `agent` and `todo` are not Opencode permission keys (Opencode uses `grep`/`glob`/`list`, `bash`, `webfetch`/`websearch`, `task` and `todowrite`) and never had an effect, so they are left out too. No generic name is mapped to an allow of a real key such as `bash`. Opencode's defaults for `read` (observed in the resolved rule list of `opencode-ai@1.19.2`: `read` allowed, `*.env` and `*.env.*` **ask**, `*.env.example` allowed; the 1.18.35 documentation gives `*.env` and `*.env.*` as **deny**, with `*.env.example` allowed, a value not observed here) apply to every generated agent. A test fails if `read` or an inert name is written again.
- **Built-in tools denied unless granted (T841, SEC-T840-01):** Opencode allows `bash`, `edit` (which covers `write` and `apply_patch`), `webfetch` and `websearch` by default, so before T841 every generated agent, read-only roles included, had a shell, file writes and web access, and through the shell could read the GitLab token. The generator now writes deny entries only, from `permissionDenyUnlessGranted` in the Opencode manifest: an agent whose source tool line has no `execute` gets `bash: deny` (13 agents), no `edit` gets `edit: deny` (8), no `web` gets `webfetch: deny` and `websearch: deny` (6 each). An agent that holds the generic name gets no entry for `bash`, `webfetch`, `websearch` or `task`, so Opencode's default and your own global rules apply to it for those. For `edit` the generator writes `edit: allow` (20 agents); as the agent's own rule it overrides a global or project `edit: ask` or `deny` of yours, as for the MCP allows (SEC-T877-01). The denies are the last entries of the agent's map, after every allow, so nothing later in the agent re-allows them, and they come after your global config. The generator refuses `bash`, `webfetch` and `websearch` as an allow. Documented and pinned by tests; **not observed in a live Opencode run (unverified)**. **Subagents (T843, SEC-T842-01):** Opencode allows `task` (launching a subagent) by default, and a subagent runs with its own permissions, so an agent with `bash: deny` could otherwise launch one that has a shell. Every agent whose source tool line has no `agent` gets `task: deny` at the end of its map (26 agents); only `orchestrator` and `poc-orchestrator` hold `agent` and can delegate. `task` is the 1.x permission key (documented in the 1.18.35 agents and permissions pages); Opencode 2.x calls it `subagent`, which the generator does not write (2.x is not supported). The generator refuses `task` as an allow. Not observed in a live Opencode run **(unverified)**.
- **Whom an orchestrator can launch (T855, SEC-T844-01):** since T855 the two agents that hold `agent` no longer keep Opencode's default for `task`. Each gets a map-valued rule, last in its map: `task: {"*": deny, "<Name>": allow, ...}`, one `allow` per entry of the agent's own source `agents:` list (14 for `orchestrator`, 14 for `poc-orchestrator`), written by that agent's source `name` (for example `"Tech Lead"`). Opencode 1.19.2 keys a file agent by its frontmatter `name`, not by the file name (`opencode debug agent tech-lead` reports "not found"), and asks `task` with that name (`tool/task.ts`); its task tool lists only the agents that do not evaluate to `deny` (`tool/registry.ts`). So the built-in `general`, `explore`, `build` and `plan`, the other orchestrator and every generated agent outside the list end on the leading `"*": deny`. The generator derives the list from the source (`permissionTaskAllowFromAgents` in the Opencode manifest), never writes a whole-value `task: allow`, and refuses a built-in name, a wildcard, a duplicate, an unknown entry or the agent itself; a holder without an `agents:` list gets `"*": deny` alone. Observed in the resolved rule lists of `opencode-ai@1.19.2` (evidence v3); a launched or refused subagent was not observed **(unverified, K-20)**.
- **Token directory for agents without a shell (T855, SEC-T842-02):** every agent whose source tool line has no `execute` (the 13 with `bash: deny`) also gets a deny-only `read` map, last in its map: `read: {"gitlab-mcp": deny, "gitlab-mcp/*": deny, "*/gitlab-mcp": deny, "*/gitlab-mcp/*": deny}` (`permissionReadDenyUnlessGranted`). The default token directory is `${XDG_RUNTIME_DIR:-/dev/shm}/gitlab-mcp/`. Opencode 1.19.2 asks `read` with the path relative to the worktree (1.0.224 with the absolute path), and its `*` also matches `/`, so these patterns cover `/run/user/<uid>/gitlab-mcp/*` and `/dev/shm/gitlab-mcp/*` in both forms, and any other directory named `gitlab-mcp`. They are denies only: no `read` allow is written, so for a `.env` path the default `*.env` and `*.env.*` ask rules (or your own later rule) still decide. Limits: a token file kept elsewhere (another `GITLAB_PERSONAL_ACCESS_TOKEN_FILE` path) is not covered; `grep` and `glob` are not path-scoped by `read`; since T861 the token directory itself is also denied as `external_directory` (next bullet), so what remains is a `grep` or `glob` on a parent directory such as `/dev/shm`, guarded only by that parent's `external_directory` prompt; a symbolic link inside the project to the token is read under its own path. So these denies are defense in depth, not a boundary (SEC-T856-02, tracked LOW; wording corrected for SEC-T862-01). Observed in the resolved rule lists (evidence v3); a refused read was not observed **(unverified, K-20)**.
- **`external_directory` for the token directory (T861, SEC-T856-02):** the same 13 agents also get a deny-only `external_directory` map, after the `read` map and last in their map: `external_directory: {"*/gitlab-mcp/*": deny}` (`permissionExternalDirectoryDenyUnlessGranted`). Opencode 1.19.2 (`tool/external-directory.ts`) asks `external_directory` before `grep`, `glob` and `read` with the absolute `<dir>/*` of the target (the parent of a file, the directory itself for a directory), so this one pattern matches every ask inside a directory named `gitlab-mcp` outside the project, also under a broad user `"*": allow`. It does not touch Opencode's built-in tool-output allow: `agent/agent.ts` appends `external_directory: {<data>/tool-output/*: allow}` after the agent's rules unless the agent holds a deny with exactly that pattern, which the generator never writes (observed: the tool-output allow is still the last rule, evidence v4). Limits: `grep` on a **parent** directory (`/dev/shm`, `/run/user/<uid>`) asks `/dev/shm/*` and is not matched, and ripgrep then searches the token below it; denying the parent would deny the whole directory, so it is not generated. The denies stay defense in depth, not a boundary. A refused call was not observed **(unverified, K-20)**.
- **Only the default directory name is covered (SEC-T856-03).** Both maps match the name `gitlab-mcp` and nothing else: a token kept under any other directory name or path is not covered. **Never place the token under a project, and never link it into one** (a symbolic link or a copy inside the project is read under its own project path, which is never an `external_directory` ask and is not denied). Keep it at the default `${XDG_RUNTIME_DIR:-/dev/shm}/gitlab-mcp/token`.
- **Evidence runs: the redaction rule (T861, SEC-T856-01).** Raw output of `opencode debug agent` prints absolute paths (the tool-output directory under `XDG_DATA_HOME`, skill and reference directories). From evidence v4 on, every evidence run either uses a neutral scratch root (for example `/tmp/evidence-run`, holding the projects, `HOME` and every `XDG_*` directory) or replaces every scratch path in the stored raw output with `<path>` **before** hashing and storing it. The artifact's Metadata records which was done in a `**Redaction**` line. `T861EvidenceRedactionTests` enforces it: no raw file of an evidence directory newer than v3, and since SEC-T862-02 also not its artifact `.md`, contains `/tmp/claude-`, `/home/`, `/Users/`, `/root/`, `/tmp/tmp.`, `/var/folders/`, `/private/var/`, the Windows form `C:\Users\` (any drive letter in either case, one or two backslashes) or the local user name as a path segment. In the `.md`, which names these prefixes in its own Redaction line, a match counts only when a letter, a digit or `_`, or a `.` followed by one of them (a dot folder such as `/root/.local`, SEC-T1000-11), follows the prefix. The local user name counts in both, also when a quote, a space, the end of the line or a final `.` or `-` follows it (SEC-T867-03, SEC-T1000-08); a user whose home is itself one of the prefixes (`root`, as in CI) is checked by that prefix. The user-name check compares with the name of whoever runs the suite, and CI runs as another user: **the local clean-suite run before the merge request is the user-name check of record**, so run it on the machine and as the user that made the evidence. Evidence v2 and v3 predate the rule and keep their scratch paths; their hashes are pinned and they are not rewritten.
- **Supported Opencode range (T855, SEC-T837-02):** 1.0.224 up to the latest 1.x; tested on 1.19.2; 2.x is not supported. Details: `implementation/PREREQUISITES.md`, "Per-platform".
- A name is never both allowed and denied in one file: the generator stops if an agent would grant a denied tool, and a test pins it for all agent files. An agent file is a map, so the same name cannot appear twice.
- **Override behaviour (SEC-T657-04):** the `allow` entries an agent holds come after your global config and win, so your own global `ask` or `deny` on a tool an agent holds is silently overridden for that agent. Example: a global `ask` on `gitlab_create_merge_request` is overridden for the three agents that hold it (orchestrator, poc-orchestrator, release-manager). Since T667 no agent holds the whole `gitlab` server, so every `allow` entry is a named tool and you can still override only the tools an agent holds; a tool that no agent holds, such as `gitlab_merge_merge_request`, stays denied in every generated agent file whatever your global rule says (`gitlab_*: deny` comes first in each holder's map). No supported way through the generated files or through your project or global configuration keeps a prompt there (an `agent.<name>.permission` entry in your project config is placed before the agent's own rules and loses too); only a source loaded after the agent files can, the environment variable `OPENCODE_CONFIG_CONTENT` (observed on opencode-ai 1.19.2) and, by source reading only, the managed configuration. A tool the agent does not hold keeps your rule unless a generated deny covers it.
- **Over-match:** the wildcards also match a user-owned server whose cleaned name starts with the prefix and an underscore (`gitlab_ee` is matched by `gitlab_*`; `gitlab-ee` is not). For an agent without the server that fails closed.
- **Saved "always" approvals** do not undo a deny: the legacy runtime hides a tool whose last matching rule is a deny, and the current core tests `denied()` before it adds saved approvals (source reading; an approval saved before the deny existed is unverified).
- **Built-in agents get no per-agent deny:** Opencode's built-in agents (build, plan, general, explore, ...) and agent files of your own are not generated by this repository. Only the server-level `permission` of `.opencode/opencode.json` (the six Playwright tools) applies to them; every other tool of every configured server, the GitLab write tools included, stays callable there. That gap is a decision of the user (2026-10-16, option "No, document the gap only") and is tracked.
- **Install:** `install.sh` does not merge agent files. An edit of a generated agent file in `.opencode/agents/` is replaced at the next run, with a note. An agent file of your own there stays, and so does a generated one that you changed and that emage.code no longer ships: Opencode still reads it, with the rules it holds. The MCP config file is merged as described above.
- **Status: documented, read from vendor source and observed in the resolved rule lists of `opencode-ai@1.19.2` (`opencode debug agent`, raw output stored); a refused tool call has not been observed.** A user-owned agent file, another config source, a managed policy (or a plugin: unverified) that allows these names later still wins. Evidence and sources: `docs/artifacts/mcp-agent-denials-v1.md`, `docs/artifacts/mcp-agent-denials-evidence-v1.md`, `docs/artifacts/mcp-agent-denials-evidence-v2.md`, `docs/artifacts/mcp-agent-denials-evidence-v3.md`, `docs/artifacts/mcp-agent-denials-evidence-v4.md`. **Where the versions differ (SEC-T847-01):** `mcp-agent-denials-evidence-v2.md` § 4 supersedes evidence v1 on what happens to a name that no rule after the built-in ones matches: on `opencode-ai@1.19.2` the built-in rule 0 is `*: allow`, so such a name resolves to allow (the reading is computed from the resolved rule lists, not Opencode output; a refused or allowed tool call was not observed). Evidence v1 is immutable and stays as recorded. Since T836 the entries are written as a `permission:` map instead of the deprecated `tools:` map, with the same names in the same order; evidence v1 was taken with the `tools:` form. Evidence v2 (T846, SEC-T837-01) observed the current `permission:` form (after T839, T841 and T843) in the resolved rule lists of `opencode-ai@1.19.2`: for Tech Lead, QA Engineer, Demo Agent, Orchestrator and Context Retriever the agent's rules equal its generated `permission:` map, with the same names, actions and order. That only shows the rule lists; a refused tool call under the `permission:` form has still not been observed **(unverified, K-20)**.

## MCP tool names per platform

Agent sources write an MCP tool as `mcp__<server>__<tool>` and a whole server as `mcp__<server>`. `sync.mjs` renders that into the form each platform documents, through the manifest key `frontmatter.agents.mcpToolNames`. A platform whose naming is unverified keeps the source form. Evidence and sources: `docs/artifacts/mcp-tool-name-mapping-v1.md` (recorded before Cursor was removed, before Pi was removed and before Gemini CLI was removed; its Cursor, Pi and Gemini CLI rows are historical).

| Platform | Agent tool line | Narrowed Playwright grant in force |
|---|---|---|
| Claude Code | `mcp__playwright__browser_click`, `mcp__gitlab__get_pipeline` (unchanged) | Yes |
| GitHub Copilot / VS Code | `playwright/browser_click`, `gitlab/get_pipeline` | Yes. Before T657 the old tokens were ignored on this platform |
| Opencode | `playwright_browser_click: allow`, `gitlab_get_pipeline: allow` (after `gitlab_*: deny`); `<server>_*: deny` for every non-exempt server an agent holds no token of and the six unsafe tools as `deny` (per-agent, T663; a `permission:` map since T836) | No: the `permission` map is not an allowlist, unlisted tools keep their default. The six unsafe tools are denied server-wide and per agent, and every non-exempt server an agent holds no token of is denied for that agent (above) |
| Cline | no agent files | n/a |
| Codex | The agent file has no tool line. Its first section, "Limits of this role", names the MCP tools the role may call as `mcp__<server>__<tool>`; how Codex names MCP tools to the model is not stated in the vendor pages read, so whether that form matches is unverified | No. A custom agent inherits the servers of the session, and the narrowing is an instruction that Codex does not enforce. The six unsafe tools are denied by `disabled_tools` for the whole server |
| Antigravity | `tools:` lists `read_file`, `send_message`, `write_file`, `edit_file`, `run_command`, `search_web` and, for the two orchestrators, `invoke_subagent`; no MCP tool is listed, so no agent holds a Playwright or GitLab grant | Documented by the vendor for `excludeDefaultComponents: true`, which every file sets; not observed. The main session holds the servers. The six unsafe tools are denied by `disabledTools` for the whole server |

**GitLab grants.** No agent holds the whole `gitlab` server any more (T667). At `@zereight/mcp-gitlab@3.1.2` the server registers 291 tools (the raw `gitlab_api_request` tool among them is opt-in through `GITLAB_TOOLSETS=api` only), including merge, push, delete and branch/tag/release creation; seven agents hold named tools only. scrum-master (24 tools: issues, notes, labels, milestones, read-only merge request lookups), qa-engineer (19 tools: bug issues and notes, read-only merge request, pipeline, job and test report lookups), orchestrator (16 tools: read-only issue, merge request, pipeline and branch lookups, and `create_merge_request`), poc-orchestrator (8 tools: merge request lookups, `create_merge_request`, pipeline lookups), devops-engineer (11 tools: read-only pipeline, job, merge request and test report summary lookups and the two CI lint tools `validate_ci_lint` and `validate_project_ci_lint`, which validate YAML and change nothing), release-manager (17 tools: read-only merge request, approval state, pipeline, issue, branch, tag and release lookups, and `create_merge_request`) and poc-devops-engineer (6 tools: pipeline lookups and the two CI lint tools) hold none that merges, approves, pushes, writes files, deletes, creates branches, tags or releases, triggers, retries or cancels pipelines, reads CI variables, environments or deployments, or sends a raw API request; no agent of these seven holds a tool that reads raw job output (T688, SEC-T660-02): a shell can still run `glab ci trace` (T660 for qa-engineer and scrum-master, T666 for the two orchestrators, T667 for the other three; SEC-T657-02, SEC-T660-04). By policy the top-level session merges after its own verification and creates the tag and the release with the user's approval; release-manager opens the release merge requests and reads the result. This is a tool-list narrowing and a policy, not an enforcement. Six of the seven roles hold `execute` (on Opencode `execute` is not a permission key; Opencode allows `bash` by default, so since T841 every generated Opencode agent without `execute` gets `bash: deny`, and an agent with `execute` keeps the default; every agent except `orchestrator` and `poc-orchestrator` also gets `task: deny` since T843, so on Opencode only those two can launch a subagent; not observed in a live Opencode run), and a shell of the same user can read the token the `gitlab` server uses (by default the setup instructions put it in a token file kept in memory and export only its path, `GITLAB_PERSONAL_ACCESS_TOKEN_FILE`; the alternative, environment mode, exports `GITLAB_PERSONAL_ACCESS_TOKEN` itself into the environment that starts the assistant and is acceptable at rest only on a disk that you have encrypted), so a shell in those roles can merge, tag, release or push with that token. An agent without a shell can read the token as well where its file tool reads outside the project (details: `implementation/PREREQUISITES.md`, "What this does not protect"). Use a least-privilege token and the default, the token file kept in memory (`$XDG_RUNTIME_DIR`, else `/dev/shm`), not at rest on disk: the harness does not assume disk encryption (T689). An exported token in a shell profile file is a plaintext secret at rest too, acceptable only on a disk that you have encrypted (T665, SEC-T660-01: mitigated, not closed; see [GitLab token](#gitlab-token)). The pinned server reads further operator controls that the generated entry does not set and that you can add to the `env` of your own `gitlab` entry (a key you add there is kept by `install.sh --update`; Opencode names that map `environment`): `GITLAB_DENIED_TOOLS_REGEX` (a deny-list by pattern: a case-sensitive JavaScript regular expression tested against each tool name; an invalid pattern is ignored, see PREREQUISITES), `GITLAB_ALLOWED_PROJECT_IDS` (a project allow-list; for `gitlab_api_request` the README of the pinned 3.1.2 says that only `/projects/:id` paths of an allowed project are accepted and that endpoints such as `/search`, `/users` and `/groups/:id` are rejected, the fix of GHSA-5xhm-p3jx-2fmc in 2.3.7; whether it constrains the named tools of these roles is unverified), and `GITLAB_TOOLS` and `GITLAB_TOOLSETS` (which tools the server registers; an explicit `GITLAB_TOOLS` list replaces the default `core` toolset and does not merge with it). `GITLAB_PERMISSION_MODE` takes `readonly`, `modify` or `full` (per the README of 3.1.2; not observed in a run, see PREREQUISITES); `modify` does not block `update_protected_branch`, `rebase_merge_request` or `update_file_patch` (code of 3.1.2, SEC-T978-01). Version 3.0.0 removed `GITLAB_READ_ONLY_MODE`, `GITLAB_ALLOWED_GROUPS`, `USE_GITLAB_WIKI`, `USE_MILESTONE` and `USE_PIPELINE`: an active removed setting in your own `gitlab` entry stops the server from starting (the generated entry sets none of them; replacements in PREREQUISITES). None of them stops a shell that holds the token from calling the API; details and the unverified points: [`implementation/PREREQUISITES.md`, "Server-side limits"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#server-side-limits). `create_merge_request` can target any project and branch the token reaches and can start merge request pipelines; the CI lint tools with `dry_run` resolve `include:` entries server-side. The user's own main session and Opencode's built-in agents are not agents of this set and are unaffected. By default the server exposes only its `core` toolset until `discover_tools` activates the others (`milestones`, `labels`, `pipelines`, `issues`, `merge_requests`, `ci`, `tags`, `releases`); `discover_tools` cannot widen the seven roles' allowlist on a platform that enforces one, but it changes the visible toolset for the whole session. All seven lists include `discover_tools`, which the server needs to expose the non-default toolsets (`milestones`, `labels`, `pipelines`, `issues`, `ci`, `tags`, `releases`). This holds on Claude Code and, according to the vendor documentation (not observed in a live run), on GitHub Copilot/VS Code. On Opencode the generator writes per-agent `<server>_*: deny` entries for every non-exempt server an agent holds no token of, so the 21 agents without a GitLab tool cannot call one, and the seven named holders (`gitlab_*: deny` before their named allows) can call only their named GitLab tools there (per-agent, T663; documented and read from vendor source, not observed in a live tool call; `docs/artifacts/mcp-agent-denials-v1.md`, recorded before Pi was removed and before Gemini CLI was removed, so its Pi and Gemini CLI rows are historical).

## Corrections to the cited artifacts

Two statements in the immutable artifacts that this page cites were corrected by later reviews (T674, TD-T671-ART in `docs/artifacts/tracked-debt-register-v1.md`). The artifacts stay as recorded; where they differ from this table, this table governs. A `-v2` of the artifacts was not written because only statements changed, not the decisions or the evidence.

| Artifact and place | Statement as recorded | Corrected statement | Basis |
|--------------------|-----------------------|---------------------|-------|
| `docs/artifacts/mcp-server-denials-v1.md` §2.1 (second bullet) | The generated Opencode agent files list "only the 18 distinct granted Playwright names" | **19.** The four agents together hold 19 distinct Playwright tools, which is every one of the 25 default tools of `@playwright/mcp@0.0.87` outside the six-tool denial list (each agent holds between 12 and 18). The [Server-level denial](#server-level-denial-of-six-playwright-tools) section above states 19, and `tests/functional/test_mcp_grant_pins.py` pins that sentence to the grant sets | SEC-T658-07(a); counted from `EXPECTED_PLAYWRIGHT_GRANTS` in `tests/functional/test_mcp_package_pins.py` |
| `docs/artifacts/mcp-tool-name-mapping-v1.md` §4 ("What the narrowing does not fix") | Lists redirects through a granted `browser_navigate` and prompt-injection text on a page | **Also not fixed:** granted tools such as `browser_snapshot`, `browser_take_screenshot`, `browser_console_messages`, `browser_network_requests` and `browser_find` can write to a workspace-relative `filename` and send page URLs and console output to the model provider; use synthetic data and test accounts only (the limits paragraph of the [Playwright server](#playwright-server-playwright) section) | SEC-T657-05, SEC-T657-06 |

## Package pins and runtime requirements of the extended servers

Every `npx` and `uvx` entry in `servers.yaml` is pinned to an exact version (audit SEC-002); `@latest` and ranges are not used.

| Server | Launcher | Needs |
|--------|----------|-------|
| `toolradar` | `npx -y toolradar-mcp@2.1.0` | Node.js |

**Pin maintenance.** The devops-engineer bumps the pins at every release and at least monthly; there is no automated scheduler. Each bump is a reviewed change that edits `servers.yaml` and the `APPROVED_NPX_PINS` dict in `tests/functional/test_mcp_package_pins.py` together. Before a bump, check the package with `npm audit` or OSV, and check the registry's latest version and its provenance. `@zereight/mcp-gitlab` holds the GitLab token, has a single maintainer, and releases often with published advisories, so it is reviewed at every release.

The full checklist for a bump and for a release (provenance, audit script, advisory read, browser version, hash locks, container provenance, live denial checks) is `docs/wiki/mcp-pin-bump-checklist.md` (page `mcp-pin-bump-checklist`).

### Launch directory

The Python servers (`context-retriever`, `security-audit`, `poc-security-audit`) resolve `.` against the directory the assistant was started from. Start the assistant from the project root. Cline's configuration is global: replace `.` with the absolute path of your project there. On Codex and Antigravity the generated entries set no `cwd` and use `.` too, so start the client in the project root; neither vendor's pages read state the default working directory of an MCP server (unverified).

### Servers removed after v13

`filesystem`, `git` and `sequential-thinking` are no longer shipped (user decision 2026-12-20, "Remove all three (Recommended)"). `supabase` followed on 2026-12-21; its section is at the end of this one. Every supported assistant reads files and runs `git` with its own tools, and the models plan without a separate tool.

- `install.sh --update` removes a generated entry when the `<file>.provenance.json` sidecar lists it. Otherwise delete the entry by hand, or run once per file and per name: `python3 scripts/merge-mcp-json.py --source <generated file> --dest <your file> --force-prune-keys filesystem`, then `git`, then `sequential-thinking`.
- To keep one, copy its entry under a name of your own (for example `filesystem-mine`) before you update. Then you pin and update its version yourself. Change the version at once: 25 published advisories apply to `mcp-server-git` 2026.10.10, the last one that we shipped, five of them critical (a repository can make the server run a program that the repository names), and six to `@modelcontextprotocol/server-filesystem` 2.4.0. They are in [the vendor's list](https://github.com/modelcontextprotocol/servers/security/advisories); the OSV and GitHub Advisory databases did not have them on 2026-12-24. On 2026-12-23 the versions with all fixes were `mcp-server-git` 2026.12.18 and `@modelcontextprotocol/server-filesystem` 2.5.0.
- **On Opencode a server that stays is open to every agent.** Until now the generated agent files denied `filesystem_*`, `git_*` and `sequential-thinking_*`. These denials are gone, and they never covered a name of your own. This concerns an entry that you keep under your own name, an old entry that the update could not remove (no sidecar), and an entry in your global Opencode configuration. Read-only roles can call it too. A file server can read every file under its directory, including `.env*` files, and the git server has write tools. Delete what you do not need. For what you keep, add a top-level `permission` entry to `.opencode/opencode.json`, for example `"filesystem-mine_*": "deny"` with the real server name; `install.sh --update` keeps it. An allow in an agent file of your own overrides it, and an update keeps such a file. Documented, not observed in a live run.

#### `supabase` (T1004)

`supabase` (`@supabase/mcp-server-supabase`, started with `--read-only`, token `SUPABASE_ACCESS_TOKEN`) is no longer shipped (the user's decision of 2026-12-21, plan-239): no agent held one of its tools. It is gone from every generated configuration (`.mcp.json`, `.opencode/opencode.json`, `.cline/mcp.json`) and from every projection of `servers.yaml`; the generated `.vscode/mcp.json` never carried it.

- `install.sh --update` removes a generated `supabase` entry when the `<file>.provenance.json` sidecar lists it. Because only the name is compared (`scripts/merge-mcp-json.py`, `prune_retired_servers`), this also removes an entry of your own that you named `supabase`, edited or not, and its old content is not kept. The script notes each pruned name; it adds a `differs from the generated entry` note only when a `url`, `env`, `environment` or `headers` value differs from the generated form (`differs_from_generated`), not for a changed `command` or `args`, such as an added `--project-ref`. Without a sidecar (or when it does not list `supabase`) the entry stays, and a one-time `--force-prune-keys supabase` (one name per call, per file) removes it.
- To keep it, copy the entry under a name of your own (for example `supabase-mine`) before you update, and pin and update its version yourself. The last generated entry was `npx -y @supabase/mcp-server-supabase@0.13.0 --read-only` with `SUPABASE_ACCESS_TOKEN` read from the environment, never from argv.
- The token is a Supabase personal access token that the T638 security review records as account-wide (L-4): `--read-only` limits what the server's tools do, not what the token can do. Scope the token to the one project the server connects to and grant only the permissions the tools need. A vendor-hosted alternative (`https://mcp.supabase.com/mcp`) signs you in with OAuth in the browser instead (vendor page read on 2026-10-22; this repository generates and tests no entry for it). If you stop using the server, revoke or unset `SUPABASE_ACCESS_TOKEN`.
- **On Opencode** the generated agent files no longer contain `supabase_*: deny` (read from the generator: the line is written only for a server that `servers.yaml` declares, and `install.sh` replaces the generated agent files in `.opencode/agents/`). A `supabase` server that you keep, under that name or under a name of your own, is therefore open to every agent, read-only roles included, exactly as described for the three servers above. Add a top-level `permission` entry such as `"supabase-mine_*": "deny"` to `.opencode/opencode.json` (the real server name; `install.sh --update` keeps it), or delete the entry.

## PoC security scan server (`poc-security-audit`)

A fixed-command, stdio MCP server for the PoC security reviewer (`@poc-security-engineer`). It runs only `git` with fixed argument lists, needs no environment variable or API key, and makes no network call.

It is declared in `servers.yaml` as `tags: [extended]`, `command: python3`, `args: ["-m", "implementation.runtime.security.poc_audit_server", "--allowed-root", "."]`. The Python source is installed into your project's `implementation/runtime/security/` by `scripts/install.sh` (a full install or `--update`; `--projections-only` does not copy it).

### Tools

| Tool | Arguments | Returns |
|------|-----------|---------|
| `scan_secrets` | `root_dir` (the repository top level), `scope` (`worktree`, `index`, `stashes`, `history` or `tracked_names`), `rev_range` (optional, `history` only) | Rule ids, paths (shown as `<redacted-by-rule:ID>` when the name itself matches a rule), line numbers and commits. Never the matched text. |
| `ref_containment` | `root_dir`, `commit` (40 hex characters) | The remote-tracking refs, tags and local branches that contain the commit, `pushed` and `last_fetch_time`. `pushed` is `true` only when a remote-tracking ref contains the commit, otherwise `"unknown"`, never `false`. It reads local refs only. |

No result contains matched text, `stderr` or the command line, and the server has no free-form command tool.

### What a clean result means

A clean result means **no match for the fixed rule set at the scanned refs. It is not proof that no secret exists.** A secret in a format the rule table does not list, a short or unusual value (the agent text lists the blind spots), a dangling object or a reflog-only commit is not found. Always read `complete` and `truncated` first: a scan with `complete: false` proves nothing. The reviewer treats a scan that did not complete (tool unavailable, error, timeout or `truncated`) as a blocker with the verdict `FAIL`, never `PASS`.

**Submodules are not scanned (SEC-013).** The server runs `git grep` without `--recurse-submodules` (the `worktree` and `index` scopes pass only `--untracked --no-exclude-standard` or `--cached`; read in `poc_scan.py`, not run), and with default git configuration git does not descend into a submodule (a repo-local `submodule.recurse` setting could change that; unverified), so the content of a submodule is outside every scope, including a `complete: true` result. A secret that lives only in a submodule is not found; scan the submodule as a repository of its own. Whether the server accepts a submodule's top level as `root_dir` (its `.git` is a file; see limit L-6 in the module docstring) was not tested **(unverified)**. The launch-directory dependency of `--allowed-root .` is stated in [Requirements](#requirements).

### Requirements

| Requirement | Detail |
|-------------|--------|
| Python package `mcp` | Pinned `mcp==2.2.0` in `implementation/runtime/security/requirements-mcp-server.txt`, the same pin as the memory server. That release declares Python 3.10 or newer on PyPI; the repository's own floor is Python 3.11 (`implementation/PREREQUISITES.md`, SEC-T978-03). Without it the client shows a generic "Connection closed" error. |
| `git` 2.40 or newer on `PATH` | The scanner reads attributes from git's empty tree with `--attr-source`; an older git exits non-zero and every call fails closed as `git_failed`. |
| A regex library with `RE_DUP_MAX` of at least 1024 | Used by `git grep -E` and `git log -G`. glibc has 32767. Where it is lower (some musl and BSD builds), every scope except `tracked_names` ends `regex_unsupported` with `complete: false`. |
| Launch from the project root | The configs start the server with `--allowed-root .` and an `implementation.…` module path, both relative to its launch directory. The server accepts only repositories inside that directory. In VS Code the entry sets `"cwd": "${workspaceFolder}"`, so the launch directory is the workspace folder; open the project root as the workspace folder. |
| POSIX host | Paths such as `/dev/null` are assumed. Windows is not verified. |

Install the dependency once per project, from the project root; the installer prints this command after a full install or `--update`:

```bash
python3 -m venv .venv-mcp && source .venv-mcp/bin/activate && pip install -r implementation/runtime/security/requirements-mcp-server.txt
```

The configs run plain `python3`, so start your assistant from an environment where that `python3` can import `mcp`. To check the dependency, run `python3 -m implementation.runtime.security.poc_audit_server --help` from the project root: it prints a usage message when `mcp` is importable and a Python `ImportError` otherwise.

Cost: in the worst measured shape the `jwt` rule scales linearly with line length, about 2 microseconds per byte on the measured host (git 2.43.0, glibc). Each call has a 60 second deadline, so one file with a single line of roughly 30 MB or more of that shape (an extrapolation from a 10 MB measurement) can end the scan as `timeout` with `complete: false`. That is an incomplete scan, not a clean one.

### Client-owned permission (Claude Code)

The installer never writes `.claude/settings.json`. For Claude Code, add this to your own `.claude/settings.json` so the two tools are pre-approved:

```json
{
  "permissions": {
    "allow": ["mcp__poc-security-audit__*"]
  }
}
```

`mcp__<server>__*` matches every tool of one server. The PoC security reviewer's tool grant also names `mcp__security-audit__grep_content` from the separate `security-audit` server, so the same form (`mcp__security-audit__*`) applies there. Claude Code applies `permissions.allow` rules from a project's `.claude/settings.json` only after you accept the workspace trust dialog, and it asks for approval before using a project-scoped server from `.mcp.json`, so approve `poc-security-audit` when prompted. Other platforms: grant the platform's equivalent permission if it asks for one; the harness cannot do this for you.

### Platform availability

The entry is generated into `.mcp.json` (Claude Code), `.opencode/opencode.json`, `.cline/mcp.json`, `.codex/config.toml` and `.agents/mcp_config.json` (the last two for Codex and Antigravity, ADR-019) and, since T690, GitHub Copilot's `.vscode/mcp.json`. The `github` platform does not carry the `extended` servers as a group: `servers.yaml` lists `extraPlatforms: [github]` on `security-audit` and `poc-security-audit` and on no other entry, so `cwso`, `hf-mcp-server`, `context-retriever` and `toolradar` stay out of `.vscode/mcp.json`. `sync.mjs` refuses a platform name in `extraPlatforms` that no manifest declares, before it writes a file.

The VS Code entries differ from the others in one key. Each carries `"cwd": "${workspaceFolder}"` (`cwd: workspace` in `servers.yaml`), so the server starts in the workspace folder and `-m implementation.runtime.security...` and `--allowed-root .` resolve against it. VS Code documents `cwd` ("Working directory for the server command. Defaults to the workspace folder when run in a workspace.") and `${workspaceFolder}` as a predefined variable of the server configuration (<https://code.visualstudio.com/docs/copilot/reference/mcp-configuration>, read 2026-10-24); a live VS Code run was **not** made **(unverified)**. The generated stdio entries carry no `type` key (only the `http` entries, `context7` and `hindsight`, set one); whether VS Code needs `"type": "stdio"` on them or infers it from `command` is not backed by a cited source **(unverified)**. The same page says workspace MCP servers inherit Workspace Trust, and it separates trusting a server to start from approving individual tool calls, so VS Code can ask for either before the scan runs; both statements come from the page's text on resetting trust (the cited pages document no trust dialog or Restricted Mode for MCP servers); this is a paraphrase, not a quotation, and the wording of any trust dialog and of the prompts was not observed **(unverified)**. Whether the `python3` that VS Code launches can import `mcp` depends on your machine **(unverified)**. VS Code starts the server from its own process environment, not from a terminal virtual environment **(unverified)**: start VS Code from a shell where the virtual environment of [Requirements](#requirements) is active (for example `source .venv-mcp/bin/activate && code .`; this recipe is not backed by a cited source, and that a `code .` started this way passes the environment on to the server was not observed **(unverified)**; if a VS Code instance is already running, `code .` may open the folder in it, and the server then keeps that instance's environment), or make `python3` on the `PATH` of the VS Code process able to import `mcp`. Multi-root workspaces are not addressed: which folder `${workspaceFolder}` names, and so where `--allowed-root .` points, when a workspace holds more than one folder was not checked **(unverified)**; open the project root as a single-folder workspace.

The Copilot agent files list the tools in Copilot's form, `security-audit/<tool>` and `poc-security-audit/<tool>` (`frontmatter.agents.mcpToolNames: slash`; see `docs/artifacts/mcp-tool-name-mapping-v1.md`): `security-engineer` holds the four `security-audit` tools and `poc-security-engineer` holds `security-audit/grep_content`, `poc-security-audit/scan_secrets` and `poc-security-audit/ref_containment`, as on the other platforms, and no other Copilot agent lists either server. The server's own denials and its allowed root are unchanged. The config holds no secret and no placeholder, because neither server reads an environment variable. The `FAIL` rule above is unchanged: a scan that did not complete is `FAIL` on Copilot as everywhere else.

## Per-platform output

| Platform | Output file |
|----------|-------------|
| GitHub Copilot | `.vscode/mcp.json` |
| Opencode | `.opencode/opencode.json` |
| Claude Code | `.mcp.json` (repo root) |
| Cline | `.cline/mcp.json` (staging file — see [Cline Setup](cline-setup)) |
| Codex | `.codex/config.toml` (TOML; the installer owns one marked block of it — see [Codex Setup](codex-setup)) |
| Antigravity | `.agents/mcp_config.json` (see [Antigravity Setup](antigravity-setup)) |

All platform configs are regenerated by `node implementation/scripts/sync.mjs --root implementation`.

## Provenance-aware merge on `--update`

Every platform's generated MCP/settings file is accompanied by a `<mcpfile>.provenance.json`
sidecar recording the exact set of server keys the generator owned at that generation. On every
merge of an existing config (`scripts/install.sh --update`, `--projections-only`, or a plain install
over an existing file since T672), this sidecar lets the merge (`scripts/merge-mcp-json.py`)
distinguish two cases that used to be indistinguishable:

- A key present only in the installed file that the generator has **never** claimed (e.g. a
  hand-added server, or this repo's own `.vscode/mcp.json` `cwso` block) — always preserved,
  forever, regardless of provenance history.
- A key present only in the installed file that **was** generator-owned at some prior generation
  (per an existing sidecar) and is **no longer** emitted by the current source — pruned
  automatically, since it is safe to assume the registry retired it deliberately.

A key the current source still emits is never pruned, no matter what any sidecar claims — only
genuinely dest-only, previously-owned, now-retired keys are ever removed.

**Bootstrap limitation, stated honestly:** a project with no prior sidecar (every project on its
first `--update` after this mechanism shipped, including this repo's own root before its own
first post-fix update) has no history to diff against, so the automatic mechanism prunes
**nothing** on that first run — behavior is identical to before this mechanism existed. That
run also writes the new sidecar over the (missing) old one, so the retired keys are never
recorded as owned: a later automatic prune cannot remove a key that the first run left
behind. Remove such keys by hand or with `--force-prune-keys` (below). Automatic pruning only
takes effect for keys retired after a sidecar exists. Since T672 the merge says so: when there is
no sidecar, it prints a note naming the servers of yours that the generated config lacks and that
it therefore kept (see [Files and notes the installer produces](quick-start#files-and-notes-the-installer-produces)).

**One-time bootstrap bridge:** `scripts/merge-mcp-json.py --force-prune-keys <name1,name2,...>`
prunes exactly the named dest-only keys, with no dependency on sidecar history — used only once,
explicitly, by `docs/tasks/task-T382.md` to close the already-decided `e2b`/`redis`/`figma`/
`notion` removal gap for already-installed roots. It is not invoked automatically by `--update`
anywhere in this codebase, and is not a general-purpose "prune whatever" convention — every
invocation names an explicit, already-reviewed list.

## Migrating an existing install from v7.x

v8.0.0 corrects and pins the MCP server entries (audit SEC-002). Four extended entries named npm packages that do not exist (the `@anthropic/mcp-filesystem` name belonged to an unrelated npm account, so a third party could have published under it); every `npx` server is now pinned to an exact version; `docker` and `postgresql` are removed. After upgrading:

1. Run `scripts/install.sh --update` in your project.
2. The generated entries that you keep (for example `playwright`) are overwritten in place: `command` and `args` are replaced and a new `env` entry is added. A key you added yourself inside such an entry (for example an extra `env` variable) is kept; delete it if you no longer want it. Your own server entries with other names are kept. The `supabase` entry that v8.0.0 pinned is itself removed since T1004; see [Servers removed after v13](#servers-removed-after-v13).
3. `docker` and `postgresql` are removed automatically only if the installed file's `<file>.provenance.json` sidecar lists them as generator-owned. If the install has no sidecar (v6.9.0 or earlier), or the sidecar no longer lists them, remove both server objects from every installed MCP config by hand, or run once per file and once per name: `python3 scripts/merge-mcp-json.py --source <generated file> --dest <your file> --force-prune-keys docker`, then the same with `postgresql`. Use one name per call: the script refuses, and writes nothing, if any named key is missing from the destination or still present in the source, so the combined `--force-prune-keys docker,postgresql` fails as soon as one of the two is already gone. `install.sh` does not pass this option, so this is a direct call. The files are `.mcp.json`, `.opencode/opencode.json`, `.cline/mcp.json` and `.vscode/mcp.json`. Cline's real configuration is global (see [Cline Setup](cline-setup)): remove the two entries from it directly.
4. If you had your own server entry named `docker` or `postgresql` and the old sidecar lists those names, the update removes it as well, because only the name is compared. Re-add it under another name.
5. No token is needed for the servers that v8.0.0 corrected. The `supabase` server and its `SUPABASE_ACCESS_TOKEN` are no longer generated (T1004); see [Servers removed after v13](#servers-removed-after-v13).
6. The `fetch` server is removed the same way as `docker` and `postgresql` (step 3): automatically when the installed file's `<file>.provenance.json` sidecar lists it, otherwise delete the `fetch` object by hand or run the step 3 command with `--force-prune-keys fetch` (a separate call, not combined with the other names). The `playwright` entry is overwritten with the hardened arguments and needs Chrome for Testing, installed with the pinned command in `implementation/PREREQUISITES.md`; that file also explains how to test a local app (`playwright-local`).
7. Your client may ask you to approve the changed servers again (Claude Code asks before using a project-scoped server from `.mcp.json`). Approve the new entries after checking them.
8. **v9.0.0: the `github` server is removed** (the GitHub MCP container, user decision 2026-10-22). It is pruned automatically when the sidecar lists it, otherwise delete the `github` object by hand or run the step 3 command with `--force-prune-keys github`. If you used it, copy the entry from your old config under your own server name (for example `github-mine`) before updating: `install.sh --update` removes only the generator-owned name `github`. A GitHub server that you keep under your own name is outside every generated denial on Opencode (those denials name the generated servers only), so give it a fine-grained, read-only token. If you no longer use a GitHub server, revoke or unset `GITHUB_PERSONAL_ACCESS_TOKEN`. The harness ships no GitHub tooling any more; your own session keeps whatever you configured yourself.

## Remote-server transport encoding differs per platform

Four servers in this registry use `transport: remote` (`context7`, `hindsight`, `cwso`,
`hf-mcp-server`; the URL of `hindsight` and `cwso` comes from an environment variable) — all
streamable-HTTP MCP endpoints with no local process. Every other server uses
`transport: stdio` and is emitted as a `command`/`args` block, which **is** consistent across
every platform.

Remote servers are **not** encoded identically across platforms. Each platform's own config
schema determines the field name(s) used for the server URL and whether a `type`/transport
discriminator field is required at all, and getting this wrong doesn't always fail loudly — on
some platforms an unrecognized or missing field silently falls back to a different (often
deprecated) transport instead of erroring. Do not assume a shape that is correct for one
platform is portable to another; always verify against the target platform's own current
documentation.

| Platform | Remote-server JSON shape | Notes |
|----------|---------------------------|-------|
| GitHub Copilot (VS Code) | `{ "type": "http", "url": "…" }` | `type` is a **required** field in VS Code's MCP schema for HTTP/SSE servers; a config missing it is invalid. |
| Opencode | `{ "type": "remote", "url": "…" }` | Both fields are required. |
| Claude Code | `{ "type": "http", "url": "…" }` | Same shape as VS Code's here, but that's confirmed independently against Claude Code's own docs — it is not assumed or derived from VS Code's. |
| Cline | `{ "type": "streamableHttp", "url": "…" }` | Cline does **not** accept `"http"` as a `type` value. Omitting `type`, or supplying an unrecognized value such as `"http"`, silently falls back to the deprecated `sse` transport rather than failing. An earlier release shipped `"http"` here, which caused a real runtime failure — see the release changelog for the fix. |
| Codex | `url = "…"` in a `[mcp_servers.<name>]` table (TOML), with no `type` key | Generated for `context7` and `hf-mcp-server` only (`hindsight` and `cwso` are not generated for Codex). The vendor page lists `url` for a remote server. Codex CLI 0.172.0-alpha.2 lists both servers (2026-12-23); a connection was not tried. |
| Antigravity | `{ "serverUrl": "…" }`, with no `type` key | Generated for `context7` and `hf-mcp-server` only. The vendor accepts `serverUrl` (or `url`) and requires Streamable HTTP for remote servers; not observed in a running Antigravity. |

All shapes above are generated by `emitMcp()` in `implementation/scripts/sync.mjs` and
regenerated by `make sync` — never hand-edit the platform output files directly.

## Runtime verification checklist

`tests/functional/test_platform_projections.py` proves the generator is internally
consistent and deterministic (exact-shape assertions against `sync.mjs`'s own expected
output) — it does **not** prove a generated config actually loads and works in a
platform's real tooling. The only place that has ever happened is a one-time manual
spot-check for Cline (T365: a real, already-installed
`~/.cline/data/settings/cline_mcp_settings.json` on that host compared byte-identical to
the corrected `implementation/.cline/mcp.json`). The table below extends that same
discipline to all six platforms: **automated (schema-backed)** where live research
(2026-08-10) confirmed the platform publishes a genuine, citable JSON Schema for the
exact config file this repo generates, **documented manual check** everywhere else — no
platform is left silently unaddressed.

| Platform | Verification method | Basis |
|----------|---------------------|-------|
| GitHub Copilot (VS Code) | Documented manual check | No officially published, standalone-fetchable JSON Schema found for `.vscode/mcp.json` — see below. |
| Opencode | **Automated (schema-backed)** | [`https://opencode.ai/config.json`](https://opencode.ai/config.json), the vendor's own published config schema — already referenced via the `"$schema"` field this repo's generator emits in `implementation/.opencode/opencode.json`. |
| Claude Code | Documented manual check | No officially published schema found for `.mcp.json` — see below. |
| Cline | Documented manual check | Cline validates its settings file internally with Zod, not a published JSON Schema document — see below. |
| Codex | Documented manual check | The generated file validated against the vendor's schema on 2026-12-22 (`config-schema.json`, Python `jsonschema`), and a test compares its keys with that schema's; the check list is at the end of [Codex Setup](codex-setup#not-verified) (`codex mcp list`, `/mcp`). `codex mcp list` was run on 2026-12-23 and shows the ten servers; the rest was not run. |
| Antigravity | Documented manual check | No schema for `.agents/mcp_config.json` was checked; the check list is at the end of [Antigravity Setup](antigravity-setup#not-verified) (`/mcp`, `/agents`, `/skills`). Not run. |

For Codex only the server list was checked (2026-12-23, `docs/artifacts/codex-smoke-test-v1.md`). Nobody has run the checks for Antigravity.

### Automated (schema-backed)

**Opencode.** The official `opencode.ai/config.json` schema (fetched live 2026-08-10) is
already the schema this repo's own generated `implementation/.opencode/opencode.json`
references via its `"$schema"` field. Its `mcp` property (`$defs.McpLocalConfig` /
`$defs.McpRemoteConfig`) matches this repo's generated shape exactly: local servers as
`{"type": "local", "command": [...]}`, remote servers as `{"type": "remote", "url": "…"}`
— confirmed against the actual fetched schema, not assumed. `tests/functional/
test_mcp_schema_validation.py` validates the live-generated
`implementation/.opencode/opencode.json` against this schema.

### Documented manual check

For every platform without a confirmed, citable schema, this is the literal spot-check to
run — mirroring the Cline (T365) precedent of comparing the generated file against the
platform's real installed config and confirming the server(s) show as connected in the
platform's own UI or CLI status output.

**GitHub Copilot (VS Code).**
1. Copy `implementation/.vscode/mcp.json` into a real VS Code workspace's
   `.vscode/mcp.json` (or reload the window if it's already there).
2. Open the Command Palette → `MCP: List Servers`. Select a server (e.g. `context7`) to
   inspect its status; a failure surfaces a "Show Output" option that opens the server
   log.
3. Alternatively, check the MCP status indicator in the bottom status bar, or the **MCP
   SERVERS - INSTALLED** section of the Extensions view (`Ctrl+Shift+X`) for a
   running/stopped/error state per server.

No official, standalone-fetchable JSON Schema document for `.vscode/mcp.json` was found
during live research (VS Code registers schema validation internally via its own
`jsonValidation` extension contribution point for editor IntelliSense, not as a publicly
citable schema URL; see e.g. `microsoft/vscode` issue #252907, "User mcp.json should
follow standard mcp.json schema") — manual check is the correct outcome, not an
oversight.

**Claude Code.**
1. Compare `implementation/.mcp.json` (repo root) directly against a real project's
   `.mcp.json` — Claude Code reads project-scoped MCP servers straight from that file, so
   no copy step is even required if this repo itself is opened in Claude Code.
2. Run `claude mcp list` from a terminal in the project root. Each server appears with a
   `✔ Connected` status (or a failure status plus the underlying error/status code).

No official, standalone-published JSON Schema for `.mcp.json` was found during live
research — manual check is the correct outcome.

**Cline.**
1. Cline's MCP configuration is global, not per-project (see [Cline Setup](cline-setup) §
   "MCP server setup"): merge `implementation/.cline/mcp.json`'s entries into the real
   global config. The standalone CLI reads `~/.cline/mcp.json`; the IDE extension reads
   its own per-OS global storage path (e.g. on Linux,
   `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json`,
   or `~/.cline/data/settings/cline_mcp_settings.json` for a standalone CLI install on
   this host, as used in T365's original spot-check).
2. Confirm, via the IDE's MCP Servers icon → Configure panel or the CLI's own
   server-status output, that each merged server shows as connected/available.

Cline validates this file internally against a Zod schema, not a published JSON Schema
document, so no automated `jsonschema`-library check applies here — this reconfirms,
rather than repeats, T365's original one-time manual precedent.

**Codex.** Steps 1 and 2 were run on 2026-12-23 (`docs/artifacts/codex-smoke-test-v1.md`), steps 3 and 4 not yet.
1. Install with `--platform codex` into a scratch project and trust the project (see [Codex Setup](codex-setup#trust-the-project)).
2. Run `codex mcp list` in a shell, or `/mcp` in the Codex TUI, and confirm that ten servers are listed and that `hindsight` and `cwso` are not.
3. Call one tool of a server with `default_tools_approval_mode = "prompt"` (for example `memory`) and confirm that Codex asks first.
4. Run `codex execpolicy check --pretty --rules .codex/rules/emage-code.rules -- git push origin main` and confirm the decision `prompt`.

**Antigravity.** Not run by anyone yet.
1. Install with `--platform antigravity` into a scratch project, open it in the App and trust the folder, or start `agy` in it (see [Antigravity Setup](antigravity-setup#trust-the-project)).
2. Open `/mcp` in the CLI (or Settings > Projects > Customizations in the App) and confirm that ten servers are listed and that `hindsight` and `cwso` are not.
3. Open `/agents` and confirm the agents. Whether a subagent can call a tool that its `tools` list does not name is the open point in [Antigravity Setup](antigravity-setup#limits).
