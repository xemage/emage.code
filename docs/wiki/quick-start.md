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

**Your own files.** Commit your project before you install or update.

- **In the folders of the assistants** (`.github/`, `.opencode/`, `.claude/`, `.cline/`, `.clinerules/`, `.agents/` and `.codex/`) your own files stay, in every mode. So your own rules, agents, skills and commands can stand there. If one of them has a path that emage.code needs, the run stops before the first write (a run without a record saves it instead, see below). The old versions then stay in place, without new fixes.
- **Our files there** are replaced. One that you changed is replaced with a note but **without a copy**: take your version from version control. One that emage.code no longer ships is removed, but if you changed it, it stays and your assistant still reads it.
- **`AGENTS.md` and, for Claude Code, `CLAUDE.md`** belong to emage.code: every run replaces them. A changed one is saved first as `AGENTS.md.before-emage-code` or `CLAUDE.md.before-emage-code`, but no assistant reads the copy. Move your rules to a place from [Where your own rules stand](#where-your-own-rules-stand).
- **In `docs/`** an install without `--update` leaves every file that exists as it is, your task lists included. It adds only missing ones.

**Put the record files `.emage-code-files.json` under version control.** There is one in each installed folder and one in the project's root folder. They tell the installer which files are ours. If one is lost, restore it from there.

**Update** an existing install (requires `AGENTS.md` in the target):

```bash
scripts/install.sh --target /path/to/your-project --platform claude-code --update
```

In the folders of the assistants `--update` does the same as an install without it. Each platform's MCP/settings config is merged in every mode: the installer never overwrites a config wholesale. In `docs/tasks/`, `--update` rewrites the two ledgers: `T<NNN>` task rows and the prose around the table are kept, other table rows are dropped with a warning, and a copy of the ledger as it was is saved first (`<ledger>.bak`, see below). It replaces the folders `memory`, `security` and `handoff` in `implementation/runtime/` as a whole: do not keep files of your own there.

**The first run without a record:** a first install, or the first update from v14.0.0 or older. A file at one of our paths that the installer does not recognise is saved as `.emage-code-saved/<folder>/<path>.before-emage-code`, named and replaced, and the run goes on. Compare the copy, take over what you need, then delete it. An old `AGENTS.md` or `CLAUDE.md` is saved as well, even if you did not change it. In `.agents/` and `.codex/`, and at a path that is new since v14.0.0, the run stops instead and names the file.

**Look at the copies in `.emage-code-saved/` before you commit.** They can hold private text. If Git ignores your original file, add its copy to `.gitignore` too, or delete the copy when you no longer need it: the entry for the original does not cover the copy.

**Use the new installer only.** With `--update`, one of v14.0.0 or older still deletes your own files and the record files in `.github/`, `.opencode/`, `.claude/`, `.cline/` and `.clinerules/`.

**To add an assistant** to a project that already has emage.code:

1. Commit your project. If it has an older release of emage.code, update it first (see above).
2. Run the install command with the `--platform` value of the new assistant.
3. Run the same command once more for your main assistant: `AGENTS.md` names the folders of the assistant that was installed last.

To refresh only the harness projections (our files in the folders of the assistants, MCP configs, `AGENTS.md`, and `CLAUDE.md` for Claude Code) and touch nothing under `docs/` or `implementation/`:

```bash
scripts/install.sh --target /path/to/your-project --platform claude-code --projections-only
```

Your own files stay here too. `--projections-only` cannot be combined with `--update`, needs an existing install, and does not install the MCP server runtime source.

### Where your own rules stand

An update keeps a file in these places. Give it a name that no file of emage.code has.

| Assistant | Place for your own rules |
|-----------|--------------------------|
| Claude Code | `.claude/rules/<name>.md`. Without `paths` in the frontmatter it loads at every start, with `paths` only for matching files |
| GitHub Copilot | `.github/copilot-instructions.md`, which the installer never writes, or `.github/instructions/<name>.instructions.md` with `applyTo` |
| Cline | `.clinerules/<name>.md`. Without `paths` in the frontmatter it is always active |
| Antigravity | `.agents/rules/<name>.md`, directly in this folder and with a `trigger`, for example `always_on` |
| Codex | Codex has no folder for such rules in the project. Write a skill of your own, `.agents/skills/<name>/SKILL.md`, or use your personal `~/.codex/AGENTS.md` |
| Opencode | Opencode reads a rule file only if the `instructions` list of its configuration names it, and the installer writes this list in `.opencode/opencode.json` again at every run. Your own agents, commands and skills in `.opencode/` stay |

### Files and notes the installer produces

This was read from `scripts/install.sh`, `scripts/install-owned-tree.py`, `scripts/merge-mcp-json.py` and `scripts/merge-task-docs.py` and not run for this page **(unverified by a run)**: the rows on the folders of the assistants, `AGENTS.md`, `CLAUDE.md`, `--target` and Cline on 2027-01-01, the others on 2026-10-22 and 2026-12-24.

**Files that can appear next to yours.** The installer writes through a temporary file or sibling and replaces the original in one step, so an interrupt leaves the old file or the new one, never a half-written one. Exception: without `rsync`, an install without `--update` copies `docs/` and `implementation/runtime/` directly. After an interrupt there, run the same command again; delete a half-written file in `docs/` first, because a file that exists there is not replaced. The temporary names are removed on a normal failure; a leftover one means the process was killed hard, and you can delete it after you have looked at it.

| Name | Where | What it is |
|------|-------|------------|
| `.<name>.<random>.tmp`, for example `.mcp.json.k3x9a1.tmp` | Next to each file that the installer writes in the folders of the assistants, `AGENTS.md`, `CLAUDE.md`, a merged MCP/settings config and its `.provenance.json` sidecar, and a merged task ledger. A new JSON config uses `<name>.emage-new.<random>` instead, and so does a file in `implementation/runtime/` that an install without `rsync` and without `--update` replaces | The new text, written first and moved over the original with a rename. It is never more readable than the original |
| `.emage-code-files.json` | In each installed folder and in the project's root folder | The record: which files are ours, with their checksums. Keep it under version control |
| `<path>.before-emage-code`, then `.2`, `.3` ... at the end | In `.emage-code-saved/<folder>/` in the project root | Only at a run without a record, for example a first install or the first update from v14.0.0 or older: your version of a file that the installer replaced. Look at it before you commit, and delete it when you no longer need it |
| `<ledger>.bak`, then `<ledger>.bak.2`, `.bak.3` ... | `docs/tasks/active-tasks.md.bak`, `docs/tasks/completed-tasks.md.bak` | A copy of the ledger as it was, saved only when the merge drops rows that are not `T<NNN>` task rows. An earlier backup is never overwritten |
| `AGENTS.md.before-emage-code` and `CLAUDE.md.before-emage-code`, then `.2`, `.3` ... at the end | In the project root, next to the file | The `AGENTS.md` or `CLAUDE.md` that you wrote or changed, as it was before the installer replaced it. Without a record every one that differs from the new text is saved. An earlier copy is never overwritten. If Git ignores your own file, add the copy to `.gitignore` too, for example `CLAUDE.md.before-emage-code*`, because it has another name |
| `<tree>.emage-new.<pid>` and `<tree>.emage-old.<pid>`, for example `memory.emage-new.4242` | Next to `memory`, `security` or `handoff` in `implementation/runtime/`, only on `--update` **on a host without `rsync`** | The replacement tree is built beside the old one and swapped in with two renames. An interrupt or failure removes them (the old tree is put back if it was moved). If one is still there, the installer refuses to run until you remove it |

With `rsync` installed, these three folders are synchronised in place and the two sibling names do not appear. No new file of emage.code is group- or world-writable, whatever the source modes or your umask. Your own files keep their mode.

**Notes the installer prints.** They go to standard error unless stated; none prints a secret value, only names.

| When | What it says (quoted in part) |
|------|-------------------------------|
| An existing MCP/settings config is not valid JSON, or it (or its directory) cannot be replaced | `merge-mcp-json: <file> is not valid JSON (...); nothing was written. Fix or remove the file and re-run.` or `... or its directory is not writable; nothing was written. Fix the permissions and re-run.` The run stops before anything is written |
| A rule of yours was replaced | `merge-mcp-json: note: <file>: replaced your value for permission.<key>...`: a Playwright `permission` rule of yours that the generated `deny` overrides. The same words name a `GITLAB_PERMISSION_MODE` of yours that was not stricter than the generated `modify` |
| A stricter value of yours was kept | `merge-mcp-json: note: <file>: kept your stricter value for mcpServers.gitlab.env.GITLAB_PERMISSION_MODE`: you set `readonly`, and it stays |
| A key of yours was kept inside a generator-owned server | `merge-mcp-json: note: <file>: kept your key mcpServers.<server>.env.<KEY>` (also `environment` and `headers`) |
| The top level of your config was not a JSON object | `... the top level of your file is not a JSON object, so the whole file was replaced by the generated config` |
| A server that emage.code no longer ships was removed | `merge-mcp-json: note: <file>: pruned the retired generator server <names>`. If the `url`, `env`, `environment` or `headers` of your entry differed from ours, also `... <name> differs from the generated entry; its old content is not kept (copy the entry to another name and re-add it)` |
| There is no provenance sidecar, so nothing could be pruned | `merge-mcp-json: note: <file>: there is no provenance sidecar at <path>, so no retired generator entry could be pruned; kept your server(s) <names>, which the generated config does not contain. If one is a retired generator entry, remove it by hand or run scripts/merge-mcp-json.py with --force-prune-keys <name>.` |
| A file is saved before it is replaced: an `AGENTS.md` or `CLAUDE.md` that is not as the record says, or, without a record, a file at one of our paths that the installer does not recognise | `note: replacing the existing <target>/AGENTS.md with the generated one; its content is saved as <target>/AGENTS.md.before-emage-code.` |
| You changed a file of ours in the folder of an assistant | `note: you changed <folder>/<path>, a file of emage.code; the install replaces it and does not keep your changes.` It comes before the first write. There is no copy: take your version from version control |
| You changed a file that emage.code no longer ships | `note: emage.code no longer ships <folder>/<path>, and it is not as emage.code wrote it; it stays, and your assistant still reads it. Remove it if you do not need it.` |
| A file of ours is from an older release than the record says | `note: <folder>/<path> is an older version of emage.code than <folder>/.emage-code-files.json says, from an older installer or put back by you; the install replaces it.` (or `removes it.`) |
| A folder had no record, and a file in it was saved or kept | `note: there was no <folder>/.emage-code-files.json. That is normal at the first run of this installer. If you had one, restore the record from version control and run again.` |
| Files of your own have paths that emage.code needs | `error: files of your own are in the way of the emage.code install:`, then the paths and `Move or rename them and re-run.` The run stops before the first write |
| A record is damaged | `error: cannot use the record of installed files <path>:`, then the reason and `Restore it from version control: without the record emage.code cannot tell its files from yours.` |
| You may not write in a folder that the run needs, for example `docs/` | `error: no permission to write in:`, then the folder and `Nothing was written.` |
| A file of ours in `implementation/runtime/` can be changed by other users, and the installer may not change its mode | `warning: in <folder> other users may still be able to change files of emage.code; check their modes.` The run goes on |
| A check stopped the run, and emage.code was installed before | `The run stopped before the first write. The old versions of emage.code are still in place, without the fixes of the new ones.` |
| A write in these folders failed half-way | `The install stopped part-way. Every file is complete, old or new; fix the cause and run the same command again.` |
| `--target` is a relative path with a colon before the first slash | `error: --target has a colon before the first '/', and rsync would take it for another computer.` and `For a folder with this name write ./<target>. Nothing was written.` So write `./a:b` for a folder `a:b` |
| There is a file where `docs/` needs a folder, or the other way round | `error: <path> is a file, but emage.code needs a folder there.` and `Move or rename it and re-run. Nothing was written.` |
| A ledger row is not a `T<NNN>` row | `warning: dropping non-conforming task row (ID must match T<NNN>): <row>`, then on standard output `back up <ledger> to <ledger>.bak (N row(s) dropped)` |
| `--update` or `--projections-only` runs over an existing folder of an assistant | `note: in <target>/<folder> --update changes only files of emage.code; your own files there stay.` (or `--projections-only` in place of `--update`) |
| `--update` will replace a folder in `implementation/runtime/` | `warning: --update replaces <target>/implementation/runtime/<dir> entirely. Other files there will be lost.` Only `__pycache__/` folders and, in `memory`, a search index in `_index/` stay |
| Cline is among the selected platforms | On standard output, a note that begins `Note: Cline reads the MCP servers only from its own configuration, not from .cline/mcp.json in this`. New server versions reach Cline only by hand ([Cline Setup](cline-setup)) |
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
