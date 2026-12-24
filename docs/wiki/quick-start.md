# Quick Start

Get emage.code running in your project in five minutes.

## 1. Install (recommended)

From a clone of this repository:

```bash
git clone --branch main https://gitlab.com/em-age/emage.code.git
cd emage.code
scripts/install.sh --target /path/to/your-project --platform claude-code
```

`main` holds the last release. Without `--branch main` you get `develop`, the development version.

| Platform | `--platform` value |
|----------|------------------|
| GitHub Copilot (VS Code) | `github` |
| Opencode | `opencode` |
| Claude Code | `claude-code` |
| Cline | `cline` |
| Codex | `codex` |
| Antigravity | `antigravity` |
| All platforms | `all` |

Makefile shortcut: `make install TARGET=/path/to/your-project PLATFORM=claude-code`

**Your own files** in an install without `--update`:

- **In `docs/`** every file that exists stays as it is, your task lists included. The installer adds only missing ones.
- **In the folders of the assistants,** for example `.claude/` or `.github/`, your other files stay too. But a file at the same path as one of ours, for example `.claude/skills/code-review/SKILL.md`, is replaced without a message, and a command of your own with the name `prepare-release` is deleted. Only an MCP configuration is merged. So commit your project before you install. In `.codex/` and `.agents/` the installer stops instead and names the file.
- **`AGENTS.md` and, for Claude Code, `CLAUDE.md`** belong to emage.code: every run replaces them, and changes that you made in an installed one are not kept. One that emage.code did not write is saved first (see [Files and notes the installer produces](#files-and-notes-the-installer-produces)), but no assistant reads the copy.

**Update** an existing install (requires `AGENTS.md` in the target):

```bash
scripts/install.sh --target /path/to/your-project --platform claude-code --update
```

`--update` replaces each platform tree (`.github/`, `.opencode/`, `.claude/`, `.cline/`, `.clinerules/`) and keeps the files the harness never ships: `.claude/settings.json`, `.claude/settings.local.json`, and under `.github/` the `workflows/`, `ISSUE_TEMPLATE/`, `PULL_REQUEST_TEMPLATE.md`, `PULL_REQUEST_TEMPLATE`, `CODEOWNERS`, `dependabot.yml`, `dependabot.yaml`, `FUNDING.yml` and `copilot-instructions.md`. Each platform's MCP/settings config is merged, and so is an existing one on a plain install (no `--update`): the installer never overwrites a config wholesale. In `docs/tasks/`, the two ledgers are rewritten: `T<NNN>` task rows and the prose around the table are kept, other table rows are dropped with a warning, and a copy of the ledger as it was is saved first (`<ledger>.bak`, see below). In `.codex/` and `.agents/` it replaces and removes only the files that it wrote itself ([Codex Setup](codex-setup), [Antigravity Setup](antigravity-setup)).

**To add an assistant** to a project that already has emage.code:

1. Commit your project. If it has an older release of emage.code, update it first (see above).
2. Run the install command with the `--platform` value of the new assistant, **without `--update`**. With `--update` the installer deletes files of your own in the folder of that assistant, for example in `.claude/` or `.github/`.
3. Run the same command once more for your main assistant, also without `--update`: `AGENTS.md` names the folders of the assistant that was installed last.

To refresh only the harness projections (platform trees, MCP configs, `AGENTS.md`, and `CLAUDE.md` for Claude Code) and touch nothing under `docs/` or `implementation/`:

```bash
scripts/install.sh --target /path/to/your-project --platform claude-code --projections-only
```

Like `--update`, this command replaces the folders of the assistants and deletes files of your own in them, except those that `--update` keeps. `--projections-only` cannot be combined with `--update`, needs an existing install, and does not install the MCP server runtime source.

### Files and notes the installer produces

Most of this was read from `scripts/install.sh`, `scripts/merge-mcp-json.py` and `scripts/merge-task-docs.py` on 2026-10-22 and not run for this page **(unverified by a run)**. The rows on `AGENTS.md`, `CLAUDE.md`, a file in the place of a folder and a removed server are from 2026-12-24, and the repository's tests cover them.

**Files that can appear next to yours.** The installer writes through a temporary file or sibling and replaces the original in one step, so an interrupt leaves the old file or the new one, never a half-written one. The temporary names are removed on a normal failure; a leftover one means the process was killed hard, and you can delete it after you have looked at it.

| Name | Where | What it is |
|------|-------|------------|
| `.<name>.<random>.tmp`, for example `.mcp.json.k3x9a1.tmp` | Next to each merged MCP/settings config and its `.provenance.json` sidecar, and next to a merged task ledger | The merged text, written first and moved over the original with a rename. It has the mode of the file it replaces, so it is never more readable than the original |
| `<ledger>.bak`, then `<ledger>.bak.2`, `.bak.3` ... | `docs/tasks/active-tasks.md.bak`, `docs/tasks/completed-tasks.md.bak` | A copy of the ledger as it was, saved only when the merge drops rows that are not `T<NNN>` task rows. An earlier backup is never overwritten |
| `AGENTS.md.before-emage-code` and `CLAUDE.md.before-emage-code`, then `.2`, `.3` ... at the end | In the project root, next to the file | Your own `AGENTS.md` or `CLAUDE.md` as it was before the installer replaced it. An earlier copy is never overwritten. A file that still begins like ours is not saved, even if you changed it. If Git ignores your own file, add the copy to `.gitignore` too, for example `CLAUDE.md.before-emage-code*`, because it has another name |
| `<tree>.emage-new.<pid>` and `<tree>.emage-old.<pid>`, for example `.claude.emage-new.4242` | Next to a platform tree or runtime directory, only on `--update` or `--projections-only` **on a host without `rsync`** | The replacement tree is built beside the old one and swapped in with two renames. An interrupt or failure removes them (the old tree is put back if it was moved). If one is still there, the installer refuses to run until you remove it |

With `rsync` installed, trees are synchronised in place and the two `emage` sibling names do not appear. Nothing the installer creates is group- or world-writable, whatever the source modes or your umask.

**Notes the installer prints.** Each is one line on standard error unless stated; none prints a secret value, only names.

| When | What it says (quoted in part) |
|------|-------------------------------|
| An existing MCP/settings config is not valid JSON, or it (or its directory) cannot be replaced | `merge-mcp-json: <file> is not valid JSON (...); nothing was written. Fix or remove the file and re-run.` or `... or its directory is not writable; nothing was written. Fix the permissions and re-run.` The run stops before anything is written |
| A rule of yours was replaced | `merge-mcp-json: note: <file>: replaced your value for permission.<key>...`: a Playwright `permission` rule of yours that the generated `deny` overrides. The same words name a `GITLAB_PERMISSION_MODE` of yours that was not stricter than the generated `modify` |
| A stricter value of yours was kept | `merge-mcp-json: note: <file>: kept your stricter value for mcpServers.gitlab.env.GITLAB_PERMISSION_MODE`: you set `readonly`, and it stays |
| A key of yours was kept inside a generator-owned server | `merge-mcp-json: note: <file>: kept your key mcpServers.<server>.env.<KEY>` (also `environment` and `headers`) |
| The top level of your config was not a JSON object | `... the top level of your file is not a JSON object, so the whole file was replaced by the generated config` |
| A server that emage.code no longer ships was removed | `merge-mcp-json: note: <file>: pruned the retired generator server <names>`. If the `url`, `env`, `environment` or `headers` of your entry differed from ours, also `... <name> differs from the generated entry; its old content is not kept (copy the entry to another name and re-add it)` |
| There is no provenance sidecar, so nothing could be pruned | `merge-mcp-json: note: <file>: there is no provenance sidecar at <path>, so no retired generator entry could be pruned; kept your server(s) <names>, which the generated config does not contain. If one is a retired generator entry, remove it by hand or run scripts/merge-mcp-json.py with --force-prune-keys <name>.` |
| There is an `AGENTS.md` or, for Claude Code, a `CLAUDE.md` that emage.code did not write | `note: replacing the existing <target>/AGENTS.md with the generated one; its content is saved as <target>/AGENTS.md.before-emage-code.` |
| There is a `CLAUDE.md` of emage.code that differs from the new one, because you changed it or it is from another release (Claude Code) | `note: replacing the existing <target>/CLAUDE.md with the generated one; its previous content is not kept.` An `AGENTS.md` of emage.code is replaced without a note |
| There is a file where `docs/` needs a folder, or the other way round | `error: <path> is a file, but emage.code needs a folder there.` and `Move or rename it and re-run. Nothing was written.` |
| A ledger row is not a `T<NNN>` row | `warning: dropping non-conforming task row (ID must match T<NNN>): <row>`, then on standard output `back up <ledger> to <ledger>.bak (N row(s) dropped)` |
| `--update` or `--projections-only` will replace a platform tree | `warning: --update replaces <target>/<dir> entirely (rsync --delete) ... Other local edits there will be lost.` |
| A swap sibling already exists (no `rsync`) | `error: <tree>.emage-new.<pid> or <tree>.emage-old.<pid> already exists; remove it and re-run. Nothing was written.` |
| The run ends and a selected platform ships the Playwright server | On standard output, a note with the browser install command and the `.playwright-mcp/` advice (full text and the matching section: [`implementation/PREREQUISITES.md`](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#browser-for-the-playwright-server)). The installer neither installs the browser nor edits your `.gitignore` |

A full install or `--update` (not `--projections-only`) also prints the command that installs the Python dependency of the MCP servers and the command that builds the context-retriever index; the first is described in the README section on the PoC security scan server.

## 2. Manual copy (alternative)

| Platform | What to copy from `implementation/` |
|----------|-------------------------------------|
| GitHub Copilot | `.github/` + `.vscode/mcp.json` |
| Opencode | `.opencode/` |
| Claude Code | `.claude/` + `.mcp.json` + `CLAUDE.md` |
| Cline | `.clinerules/` + `.cline/` (its MCP file is a staging file, not applied automatically: [Cline Setup](cline-setup)) |
| Codex | `.codex/` + `.agents/skills/` (trust the project first: [Codex Setup](codex-setup)) |
| Antigravity | `.agents/` (trust the folder first: [Antigravity Setup](antigravity-setup)) |

Plus always: `AGENTS.md`, `docs/`, and the MCP server runtime source that `install.sh` copies without `--projections-only`: `implementation/runtime/memory/`, `implementation/runtime/security/` and `implementation/runtime/handoff/`, each to the same path in your project, plus an empty `implementation/__init__.py` (leave out any `_index/` and `__pycache__/` folders). The `context-retriever`, `security-audit` and `poc-security-audit` servers launch with `python3 -m implementation.runtime...` and `/handoff` reads `implementation/runtime/handoff/`, so they do not work without it.

## 3. Set MCP env vars

The generated `mcp.json` needs credentials for the MCP servers you want active:

```bash
export GITLAB_PERSONAL_ACCESS_TOKEN_FILE="${XDG_RUNTIME_DIR:-/dev/shm}/gitlab-mcp/token"  # a path, not the token
export GITLAB_API_URL=...
export BRAVE_API_KEY=...
export HINDSIGHT_MCP_URL=...
```

The GitLab token goes in a file that only you can read, outside every project and in memory (`$XDG_RUNTIME_DIR`, else `/dev/shm`), not at rest on disk: the harness does not assume disk encryption. You export its path, and you write the file again after each login or reboot. Exporting the token itself as `GITLAB_PERSONAL_ACCESS_TOKEN` still works, but a non-empty value wins over the file, and an export in a shell profile file is a plaintext secret at rest. Scope, role, file steps and checks: [`implementation/PREREQUISITES.md`, "GitLab token"](https://gitlab.com/em-age/emage.code/-/blob/main/implementation/PREREQUISITES.md#gitlab-token).

The `extended` servers use `CWSO_MCP_URL`, `CWSO_BEARER_TOKEN`, `CWSO_ORIGIN` and `TOOLRADAR_API_KEY`. See [MCP Servers](mcp-servers) for the full table. Only `core` servers are required.

Using the PoC track? Its security scan runs on the `poc-security-audit` server, which needs a one-time Python dependency install, `git` 2.40 or newer and, on Claude Code, an allow rule that you add yourself. See [MCP Servers](mcp-servers#poc-security-scan-server-poc-security-audit).

## 4. Invoke the orchestrator

```
/discover-skills "start new project"
/new-project "My SaaS application"
```

Use `/handoff` before ending a session to resume cleanly later.

## 5. Track progress

- `docs/tasks/active-tasks.md` — task ledger
- `docs/checkpoints/` — phase snapshots
- `docs/decisions/` — ADRs

## 6. Contributing or building from source?

This page covers everyday use only. To build from source, run tests, or cut a
release, see [CONTRIBUTING.md](https://gitlab.com/em-age/emage.code/-/blob/main/CONTRIBUTING.md).

## 7. Schema-first workflows

See [Implementation Guide](implementation-guide) for cookbooks, triggers, packaging, and validation commands.

## Troubleshooting

- **Agents not loading?** Confirm format: `.agent.md` (Copilot), `.md` (Opencode/Claude Code).
- **MCP failing?** Check env vars and network access.
- **Drift after editing knowledge?** Run `make sync` from repo root.
