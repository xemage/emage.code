# emage.code

> **Multi-platform AI dev-team orchestration** — disciplined software-engineering
> practice for AI-assisted coding, projected from a single canonical knowledge
> base into every major AI coding assistant.

[![pipeline status](https://gitlab.com/em-age/emage.code/badges/main/pipeline.svg)](https://gitlab.com/em-age/emage.code/-/commits/main)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-yellow.svg)](https://www.conventionalcommits.org)

emage.code brings a **structured multi-agent development team** to your
favourite AI assistant. Every project follows the same protocol:

Latest release: v14.0.0

- **Plan → Approve → Execute** lifecycle, never silent execution
- **DAG-based task management** with explicit dependencies
- **Validation gates** with `PASS` / `CONDITIONAL_PASS` / `FAIL` verdicts
- **Checkpoint compression** for long-running multi-agent workflows
- **GitFlow** branching with conventional commits
- **OWASP Top-10** security baseline enforced via the security-engineer agent

---

## Repository layout

```
emage.code/
├── AGENTS.md                  ← workspace-level conventions (loaded by every agent)
├── implementation/            ← canonical knowledge + platform projections
│   ├── knowledge/             ← edit here; platform folders are generated
│   ├── scripts/               ← sync, verify, check, packaging, registry
│   ├── cookbooks/             ← managed-agent definitions
│   ├── triggers/              ← trigger specs and examples
│   └── .github/ … .agents/    ← generated platform outputs (do not edit by hand)
├── scripts/
│   └── install.sh             ← one-command install into your project
├── docs/                      ← runtime workspace state + wiki sources
│   ├── wiki/                  ← hand-curated wiki (synced to GitLab Wiki)
│   ├── releases/              ← per-release install + highlights
│   ├── plans/                 ← Plan-Approve-Execute plans
│   ├── tasks/                 ← active + completed task ledgers
│   ├── checkpoints/           ← phase-boundary snapshots
│   ├── decisions/             ← ADRs (Architecture Decision Records)
│   └── artifacts/             ← versioned design artifacts
└── .gitlab-ci.yml             ← drift verification + sync sanity pipeline
```

Use [`implementation/`](implementation/README.md) for all development work.

---

## Supported platforms

| Platform | Output folder | Format |
|----------|---------------|--------|
| GitHub Copilot (VS Code) | `.github/` + `.vscode/mcp.json` | `.agent.md`, `.prompt.md`, `.instructions.md` |
| Opencode | `.opencode/` | `.md` (`permission` map), `opencode.json` |
| Claude Code | `.claude/` + `.mcp.json` | `.md` (string `tools`), subagents + skills + rules |
| Cline | `.clinerules/` (root) + `.cline/skills/` + `.cline/mcp.json` | `.md` rules (`paths` frontmatter) + skills; MCP config is a staging file, not auto-applied |
| Codex (OpenAI) | `.codex/` + `.agents/skills/` | `.toml` agents, `config.toml` (MCP servers), `.rules` command rules, skills; setup: [Codex Setup](docs/wiki/codex-setup.md) |
| Antigravity (Google) | `.agents/` | `.md` agents (`tools` list), `.md` rules (`trigger` frontmatter), skills, `mcp_config.json`; setup: [Antigravity Setup](docs/wiki/antigravity-setup.md) |

Codex and Antigravity are new in v14.0.0 (ADR-019). In a first
test Codex found the skills and listed the servers. No session has run in it
yet, and nobody has tried Antigravity. Both setup guides end with a
"Not verified" check list. `cwso` and `hindsight` are not written for them, and
the guides say how to add them to your personal configuration.

Cursor support was removed in v9.0.0 (see the release notes).

Pi support was removed in v11.0.0 (see Migration Guide item M-1 of the v11.0.0 release notes).
`--platform pi` exits with an error before anything is written, and the
installer never writes, updates or deletes an existing `.pi/` in your project.

Gemini CLI support was removed in v11.0.0 (see Migration Guide item M-2 of the v11.0.0 release notes).
`--platform gemini` exits with an error before anything is written, and the
installer never writes, updates or deletes an existing `.gemini/` in your
project; the installer prints a note while it finds a harness-written
`.gemini/`. That folder is also Gemini CLI's own, and
`.gemini/settings.json` is also Gemini CLI's own settings file, so it may hold
your own Gemini settings: cleanup means removing the harness's entries, not
deleting the file or the folder. The harness entries left there are frozen at
the version that wrote them and receive no updates.

Adding a new platform = adding a `platforms/<name>.json` manifest under
`implementation/`. Usually no script changes are required; add a new
`tools`/MCP format branch to `sync.mjs` only if the platform's frontmatter or
MCP shape doesn't match an existing mode (see `implementation/scripts/sync.mjs`).

---

## Install

Install the current release with the installer script:

```bash
git clone --branch main https://gitlab.com/em-age/emage.code.git
cd emage.code
scripts/install.sh --target /path/to/your-project --platform claude-code
```

`main` holds the last release. Without `--branch main` you get `develop`, the
development version.

| Platform | `--platform` value |
|----------|-------------------|
| GitHub Copilot (VS Code) | `github` |
| Opencode | `opencode` |
| Claude Code | `claude-code` |
| Cline | `cline` |
| Codex (OpenAI) | `codex` |
| Antigravity (Google) | `antigravity` |
| All platforms | `all` |

Makefile shortcut: `make install TARGET=/path/to/your-project PLATFORM=claude-code`

**Update an existing install:**

```bash
scripts/install.sh --target /path/to/your-project --platform claude-code --update
```

An existing single-file MCP/settings config of a selected platform —
`.vscode/mcp.json` (`github`), `.mcp.json` (`claude-code`),
`.opencode/opencode.json` (`opencode`), or `.cline/mcp.json` (`cline`) — is
merged, not overwritten, in every mode: on `--update`, on `--projections-only`
and on a plain install over an existing config. Any existing top-level key the generator doesn't
know about (e.g. a hand-added MCP server entry, or a top-level `inputs`
prompt block) is preserved, while every generator-known key is refreshed to
the current generated content, except a stricter `GITLAB_PERMISSION_MODE` of
yours, recursing into nested objects (so hand-added fields inside a known
server's config are preserved too). See
`scripts/merge-mcp-json.py` for the exact algorithm. A config that is not valid
JSON, or that cannot be replaced, is refused up front, naming the file, before
anything is written; the installer prints a one-line note on stderr for each
kind of user content the merge replaced or kept.
`.agents/mcp_config.json` (`antigravity`) is merged in the same way, and in
`.codex/config.toml` (`codex`) the installer owns one marked block only.

**Your own files in the assistant folders stay, in every mode** (ADR-020). This
holds for `.github/`, `.opencode/`, `.claude/`, `.cline/`, `.clinerules/`,
`.agents/` and `.codex/`, so your own rules, agents, skills and commands can
stand there. Where each assistant reads your own rules:
[Quick Start](docs/wiki/quick-start.md#where-your-own-rules-stand).

- **Put the record files `.emage-code-files.json` under version control.** There
  is one in each installed folder and one in the project's root folder. They
  tell the installer which files are ours. Restore a lost one from there.
- A file of ours that you changed is replaced, with a note but **without a
  copy**: take your version from version control. One that emage.code no longer
  ships is removed, but if you changed it, it stays and is still read.
- A file of yours at a path that emage.code needs stops the run before the first
  write. The old versions then stay in place, without new fixes. (A file that is
  byte for byte the same as ours counts as ours.)
- **The first run without a record** is a first install, or the first update from
  v14.0.0 or older. A file at one of
  our paths that the installer does not recognise is saved as
  `.emage-code-saved/<folder>/<path>.before-emage-code`, named and replaced, and
  the run goes on. Compare the copy, take over what you need, then delete it. If
  Git ignores the original, ignore the copies too. In `.agents/` and `.codex/`,
  and at a path that is new since v14.0.0, the run stops instead.
- An installer of v14.0.0 or older still deletes your own files and the record
  files with `--update` in all these folders except `.agents/` and `.codex/`.

`--update` still replaces the folders `memory`, `security` and `handoff` in
`implementation/runtime/` as a whole: do not keep files of your own there. All
files and notes of the installer are listed in the wiki:
[Quick Start](docs/wiki/quick-start.md#files-and-notes-the-installer-produces).
More on two assistants: [Codex Setup](docs/wiki/codex-setup.md#update) and
[Antigravity Setup](docs/wiki/antigravity-setup.md#update).

**Some files the installer never writes.** They are settings of your project:

| Platform tree | Never written |
|---------------|---------------|
| `.claude/` | `settings.json`, `settings.local.json` |
| `.github/` | `workflows/`, `ISSUE_TEMPLATE/`, `PULL_REQUEST_TEMPLATE.md`, `PULL_REQUEST_TEMPLATE`, `CODEOWNERS`, `dependabot.yml`, `dependabot.yaml`, `FUNDING.yml`, `copilot-instructions.md` |

So anything your project needs in them, such as the Claude Code allow rule in
[Optional: the PoC security scan server](#optional-the-poc-security-scan-server),
is a manual step.

In `docs/tasks/`, each existing task ledger (`active-tasks.md`,
`completed-tasks.md`) is always rewritten on `--update`: rows of its task table
that are not `T<NNN>` task rows are dropped (with a warning), line endings
become LF and a missing final newline is added. Prose around the table is kept.
Every other `docs/` file is seeded when missing and otherwise left alone.
An install without `--update` leaves every file that exists in `docs/` as it
is, the task ledgers included, and adds only missing ones. Commit your project
before you install or update.

**`AGENTS.md` and, for Claude Code, `CLAUDE.md` belong to emage.code.** Every
run replaces them. One that you wrote or changed is saved first, with a note, as
`AGENTS.md.before-emage-code` or `CLAUDE.md.before-emage-code`, but no assistant
reads the copy. So keep your own rules in a file of your own
([where](docs/wiki/quick-start.md#where-your-own-rules-stand)).

**Refresh only the harness projections** with `--projections-only`:

```bash
scripts/install.sh --target /path/to/your-project --platform all --projections-only
```

Do not use `--projections-only` as the step from v9 to v10, or across any release that changes `implementation/runtime/`: use `--update`.

It refreshes our files in the assistant folders (your own stay),
their MCP/settings configs (merged, as every mode does), `AGENTS.md`, and
`CLAUDE.md` when Claude Code is among the selected platforms. It never writes or
deletes anything under the target's `docs/` (the task ledgers included) or
`implementation/`, so it does not install the MCP server runtime source and
prints no dependency notice (it does print the Playwright browser note). It requires an existing install (`AGENTS.md` in the
target) and is mutually exclusive with `--update`. At the emage.code repository
root it is the only permitted mode, and only with `--platform all`; there,
`--update` is refused, and any `--target` inside the source repository is
refused in every mode.

### Optional: the PoC security scan server

The `poc-security-audit` MCP server backs the PoC security review. It exposes
exactly two tools, `scan_secrets` and `ref_containment`; a clean result means
"no match for the fixed rule set at the scanned refs", not "no secrets". Its
config is generated for Claude Code, Opencode, Codex, Antigravity, Cline and
GitHub Copilot (`.vscode/mcp.json`, with `"cwd": "${workspaceFolder}"`). The
agent's rule is that a scan which did not complete is `FAIL`, never `PASS`.
Setup, once per project, after a
full install or `--update` (not `--projections-only`):

1. Install the Python dependency (`mcp==2.2.0`) into a virtual environment, from
   the project root; the installer prints this command:
   `python3 -m venv .venv-mcp && source .venv-mcp/bin/activate && pip install -r implementation/runtime/security/requirements-mcp-server.txt`.
   The configs launch plain `python3`, so start your assistant from an
   environment where that `python3` can import `mcp`. VS Code (GitHub Copilot)
   starts the server from its own process environment, so start VS Code from a
   shell where the virtual environment is active (`code .`), or make the
   `python3` on its `PATH` able to import `mcp`.
2. Make sure `git` 2.40 or newer is on `PATH`. An older git makes every call
   fail closed as `git_failed`.
3. Launch the assistant from the project root: the server is started as
   `python3 -m implementation.runtime.security.poc_audit_server --allowed-root .`.
   In VS Code (GitHub Copilot) the entry sets `"cwd": "${workspaceFolder}"`, so
   open the project root as the workspace folder.
4. Claude Code only: add the allow rule to your own `.claude/settings.json`
   (the installer never writes it):

   ```json
   { "permissions": { "allow": ["mcp__poc-security-audit__*"] } }
   ```

   and approve the project-scoped server when Claude Code prompts.

Details, tool arguments and limits: [MCP Servers](docs/wiki/mcp-servers.md).

Each platform's MCP file also carries a `<mcpfile>.provenance.json` sidecar
recording which server keys the generator owned at last generation. On
a merge (`--update`, `--projections-only` or a plain install over an existing
config), if a prior sidecar exists, a dest-only key is pruned automatically
when it was previously generator-owned and the current source no longer emits
it — a currently-active generator-owned key is never pruned, regardless of
sidecar content, and a key with no sidecar history at all (e.g. a genuinely
hand-added entry) is never pruned either. **Whether the first `--update`
prunes depends on whether the project already has a sidecar.** A project that
never had one (installed with v6.9.0 or earlier and not yet updated with a
release that writes it) has no prior sidecar to diff against, so that first run
prunes nothing and writes the sidecar; this is a deliberate, safe default, not a
bug, and automatic pruning starts at the next `--update`, but only for keys the
newly written sidecar lists. A project that already has a sidecar (for example an
install made with v7.0.1) is pruned on its first `--update`: a key the old
sidecar lists as generator-owned and the new source no longer emits is removed,
so a v7.0.1 install loses `fetch`, `docker` and `postgresql` on its first v8
update. Keys that an older release installed and no sidecar ever listed (for
example `e2b`, `redis`, `figma` and `notion` from v6.9.0 and earlier) are never
pruned automatically; remove them with `--force-prune-keys` or by hand.
`scripts/merge-mcp-json.py --force-prune-keys <names>` is a separate, explicit, one-time bridge for closing a specific,
already-reviewed retirement gap on an already-installed project with no prior
history — it is opt-in only, never invoked automatically by `--update`, and
prunes exactly the named keys and nothing else.

Per-release install steps live in [`docs/releases/v14.0.0.md`](docs/releases/v14.0.0.md)
and are embedded in [GitLab Releases](https://gitlab.com/em-age/emage.code/-/releases).

## Quick start

After install, set the MCP env vars the generated `mcp.json` references
(`GITLAB_PERSONAL_ACCESS_TOKEN_FILE` or `GITLAB_PERSONAL_ACCESS_TOKEN`, `GITLAB_API_URL`, `BRAVE_API_KEY`,
`HINDSIGHT_MCP_URL`, and for the extended servers `CWSO_MCP_URL`,
`CWSO_BEARER_TOKEN`, `CWSO_ORIGIN`, `TOOLRADAR_API_KEY`; full table in
[MCP Servers](docs/wiki/mcp-servers.md)), then in your AI assistant:

```
/discover-skills "start new project"
/new-project "My SaaS application"
```

On Codex and Antigravity each command is a skill named `emage-<command>`: start
with `$emage-new-project` in Codex and `/emage-new-project` in Antigravity.
Codex forwards the variable names it lists in `config.toml`. Antigravity's
workspace file carries no variable name, and `HINDSIGHT_MCP_URL` and the `CWSO_*`
variables do not apply to either platform. Read [Codex Setup](docs/wiki/codex-setup.md)
and [Antigravity Setup](docs/wiki/antigravity-setup.md) first: both clients need
the project to be trusted before they use the servers.

Detailed guides:

- [`implementation/README.md`](implementation/README.md)
- [`docs/wiki/quick-start.md`](docs/wiki/quick-start.md)
- [project Wiki](https://gitlab.com/em-age/emage.code/-/wikis/home)

### Implementation

The `implementation/` tree provides schema-first knowledge, cookbooks, triggers,
packaging, adapters, and a validation super-gate.

Start here:

- [`implementation/README.md`](implementation/README.md)
- [`docs/wiki/implementation-guide.md`](docs/wiki/implementation-guide.md)

Validate from the repository root:

```bash
python3 implementation/scripts/check.py --root implementation --required --schemas --cookbooks --handoff-security --hook-policy --telemetry --benchmarks --registry --maturity --packaging --triggers --adapters
node implementation/scripts/verify.mjs --root implementation
```

---

## Use emage.code in practice

Use this sequence in a real project:

1. Bootstrap: copy one platform folder plus `AGENTS.md` and `docs/`.
2. Start with intent: run `/new-project "<your project>"`.
3. Work through task ledger: review `docs/tasks/active-tasks.md` and approve
   plans before implementation.
4. Validate quality gates: ensure CI checks pass (`verify-knowledge-drift`,
   `sync-no-diff`, tests).
5. Release safely: update documentation and pass the release docs gate before
   tag publication.

For contributor detail, see [`CONTRIBUTING.md`](CONTRIBUTING.md).

---

## Documentation release contract

Release publication is blocked unless documentation is updated for the tag.

- Required marker in release docs: `Latest release: vX.Y.Z`
- Required per-release document: `docs/releases/vX.Y.Z.md` (Install, Highlights and RELEASE VERDICT, plus the sections skill `release-workflow` § 4 prescribes)
- GitLab release notes source of truth: publish from `docs/releases/vX.Y.Z.md` using `glab release create vX.Y.Z --ref vX.Y.Z --name vX.Y.Z -F docs/releases/vX.Y.Z.md`
- Required files:
  - `README.md`
  - `docs/wiki/README.md`
  - `docs/wiki/home.md`
  - `docs/wiki/implementation-guide.md`
  - `implementation/README.md`
  - `scripts/install.sh`
  - `docs/releases/vX.Y.Z.md`
- Content verification script:
  ```bash
  python3 scripts/verify-release-docs.py --tag vX.Y.Z
  ```

This script checks required files, marker alignment, required usage sections,
and local/internal markdown link validity for core release docs.

---

## Architecture (6 layers)

1. **Commands** — 19 slash commands, the user entry point
2. **Orchestration** — Plan-Approve-Execute engine (`@orchestrator`, `@poc-orchestrator`)
3. **Agents** — 28 specialists (backend, frontend, qa, security, devops, …)
4. **Skills** — 27 reusable capabilities (code-review, validation-gates, …)
5. **Memory** — `docs/` artifacts + MCP `memory` server
6. **MCP servers** — declared once in [`implementation/knowledge/mcp/servers.yaml`](implementation/knowledge/mcp/servers.yaml)

Deep dive: [`docs/wiki/architecture.md`](docs/wiki/architecture.md)

---

## Benchmark and performance

The repository includes a deterministic benchmark suite for agent-team quality
and runtime health under `tests/performance/`.

### Benchmark coverage map

```mermaid
flowchart LR
   A[Benchmark suite] --> B[Tool-use complexity]
   A --> C[Orchestration trajectory quality]
   A --> D[Scaling and throughput]
   B --> B1[test_tool_use_complexity.py]
   C --> C1[test_orchestration_trajectory_quality.py]
   D --> D1[test_scaling_and_throughput.py]
   B1 --> E[Thresholds: benchmark-thresholds-v1.json]
   C1 --> E
   D1 --> E
```

### Runtime envelope (latest local baseline run)

```mermaid
flowchart TD
   V[verify.mjs p95: 0.320s] --> VB[budget: 5.0s]
   S[sync.mjs p95: 0.352s] --> SB[budget: 10.0s]
   V --> C1[coefficient of variation: 0.041]
   S --> C2[coefficient of variation: 0.006]
```

Key files:
- `tests/_baselines/benchmark-thresholds-v1.json`
- `tests/fixtures/benchmarks/tool_use_cases.json`
- `tests/fixtures/benchmarks/trajectory_cases.json`
- `tests/fixtures/benchmarks/scaling_cases.json`

Run locally:

```bash
python3 tests/run.py --suite performance -v
BENCH_STRESS=1 python3 tests/run.py --suite performance -v
```

---

## Contributing

1. Edit canonical knowledge under [`implementation/knowledge/`](implementation/knowledge/) — **never** the generated `.github/`, `.opencode/`, `.claude/`, `.cline/`, `.clinerules/`, `.codex/`, `.agents/` folders.
2. Run the sync engine from the repo root:
   ```bash
   make sync
   make verify
   ```
3. Commit both the knowledge change **and** the regenerated platform folders.
4. CI runs drift gates for `implementation/`.

Full contributor guide: [`CONTRIBUTING.md`](CONTRIBUTING.md)
Authoring rules: [`implementation/knowledge/README.md`](implementation/knowledge/README.md)

### Branching (GitFlow)
```
main         ← production-ready releases
develop      ← integration branch for new work
feature/*    ← branch from develop, MR back to develop
bugfix/*     ← bug fixes, MR back to develop
release/*    ← stabilize a release, MR to develop, then to main, then tag
hotfix/*     ← emergency fix from main
```

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/):
`feat(scope): …`, `fix(scope): …`, `docs: …`, `refactor: …`, `test: …`, `chore: …`

---

## Security

This project enforces:

- No secrets in source control (use environment variables / vault)
- Parameterized queries only — no string-concat SQL
- Input validation at every system boundary
- OWASP Top-10 audit before every release
- Permission boundaries per agent role

Report vulnerabilities privately — see [`implementation/SECURITY.md`](implementation/SECURITY.md).

---

## License

[MIT](LICENSE) © em-age
