# emage.code v3 — Workspace Conventions

## Team Model
- Two orchestration tracks: Production (`@orchestrator`) and PoC (`@poc-orchestrator`)
- Only orchestrators are user-invocable. All other agents are subagents.
- Orchestrators delegate via structured briefs. Agents do not self-activate.
- PoC work: read `poc-guidelines` in your rules folder (Codex: `.codex/instructions/`) first. It does not load by itself.

## Lifecycle States
```
pending → in_progress → blocked → in_review → done | cancelled
```

## Task Protocol
- Task list: `docs/tasks/active-tasks.md` — columns: `ID | Title | Owner | Status | Priority | Depends on | Last update`
- **INVARIANT:** `active-tasks.md` MUST NEVER hold a `done` or `cancelled` row. Terminal rows move to `docs/tasks/completed-tasks.md` (columns: `ID | Title | Owner | Done on | Outcome / artifact`) in the same edit.
- Archival is orchestrator-only and immediate. See skill `task-management` § "Complete a Task".
- Task briefs: `docs/tasks/task-<ID>.md` (objective, inputs, outputs, acceptance criteria)
- Only orchestrators create/transition tasks. Agents report completion and blockers.
- Sequential IDs: `T001`, `T002`, … Priorities: `P0` (critical path), `P1`, `P2`.

## Artifact Versioning
- Immutable artifacts: `<type>-v<N>.md` (e.g. `requirements-v1.md`, `architecture-v1.md`)
- Every artifact references its inputs: `Based on: requirements-v1.md`
- Revisions create new versions, never overwrite.

## Checkpoint Protocol
- Checkpoints: `docs/checkpoints/checkpoint-<SEQ>-<phase>.md`
- Written at every phase boundary by the orchestrator.
- Include: completed tasks, key decisions, blockers, token metrics, next steps.
- Agents receive latest checkpoint + task brief (not full history).

## Decision Log
- ADRs: `docs/decisions/ADR-<NNN>-<slug>.md`
- Each decision references requirements and task IDs.
- Immutable once accepted; superseded decisions link to replacement.

## Delegation Brief
1. **Objective** — clear, one-paragraph description
2. **Context** — current phase + latest checkpoint reference
3. **Inputs** — specific artifact versions to reference
4. **Constraints** — file ownership boundaries, technology constraints, and a cost or token limit if the user set one
5. **Expected Outputs** — artifact names and format
6. **Acceptance Criteria** — specific, testable conditions
7. **Blocker Protocol** — reminder to report blockers with type and severity

## Blocker Protocol
- Types: `technical` | `dependency` | `unclear_requirements` | `external`
- Severities: `critical` | `major` | `minor`
- Max 2 retries before user escalation. Agents MUST NOT silently fail.

## Validation Gates
- VERDICTS: `PASS` | `CONDITIONAL_PASS` | `FAIL`
- Review agents (Tech Lead, QA, Security) MUST NOT modify code during review.
- `FAIL` blocks progression. Orchestrator creates fix tasks and re-routes.
- `CONDITIONAL_PASS` proceeds with tracked conditions added to the task list.

## Skill Workflow (mandatory)

Before implementation, debugging, review response, or completion claims, agents
MUST check applicable skills in the active platform projection (`.github/skills/`, `.opencode/skills/`, `.claude/skills/`, `.cline/skills/`, `.agents/skills/`) (or invoke `/discover-skills`). On Codex and Antigravity every `/command` named here is the skill `emage-<command>`.

| Situation | Required skill |
|-----------|----------------|
| Any bug, test failure, unexpected behavior | `systematic-debugging` |
| Code review feedback to implement | `receiving-code-review` |
| Marking work done, commit, MR, release | `verification-before-completion` |
| Phase or validation transition | `validation-gates`, `checkpoint-protocol` |
| Before any checkpoint, release, or after `install --update` | run `/validate-tasks` |

Skipping a mandatory skill requires orchestrator approval and a logged exception
in the task brief or checkpoint.

## Code Standards
- See platform instruction projections: `.github/instructions/coding-standards.instructions.md`, `.opencode/instructions/coding-standards.md`, `.claude/rules/coding-standards.md`, `.clinerules/coding-standards.md`, `.codex/instructions/coding-standards.md`, `.agents/rules/coding-standards.md`. On Codex, before any Git operation read `.codex/instructions/git-workflow.md`: `main` and `develop` change only through a merge request.
- Max 50-line functions, max 4 parameters, early returns.
- Conventional Commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`.
- GitFlow: `main`, `develop`, `feature/*`, `bugfix/*`, `release/*`, `hotfix/*`.

## Security
- See platform security instruction projections: `.github/instructions/security-guidelines.instructions.md`, `.opencode/instructions/security-guidelines.md`, `.claude/rules/security-guidelines.md`, `.clinerules/security-guidelines.md`, `.codex/instructions/security-guidelines.md`, `.agents/rules/security-guidelines.md`, and `implementation/SECURITY.md`.
- OWASP Top 10 compliance required.
- No secrets in code — use environment variables or vault. **Never commit live API keys.**
- Parameterized queries only.
- Input validation at all system boundaries.

These constraints hold in every mode, PoC included. No agent, configuration or deadline overrides them:
1. No secrets in source control: no API keys, passwords, tokens, certificates or private keys.
2. No real personal data in test or demo data: use synthetic or anonymized data.
3. No security check is disabled or bypassed: middleware, input validation, authentication.
4. No external input is used before it is validated: user input, API calls, file uploads, environment variables.
5. No agent or service gives itself more permissions. Every permission change needs the explicit approval of a higher authority.
6. No sensitive data is stored unencrypted.

Never run or suggest these without the user's explicit approval in the current session:
- `git push --force` or `-f`, `git reset --hard`, `git clean -fd`, `git branch -D` on a shared branch, a rebase of a pushed branch, an amend after a push
- `rm -rf` on the repository root or a parent folder, or a `mv` that overwrites without a backup

Do not read, print or copy `.env`, `.env.*`, `credentials.json`, `*.pem`, `*.key`, `id_rsa` or `secrets.yaml`. Never put a secret value in chat, a commit, a handoff or a checkpoint: name the variable and let the user set it.

If a task needs one of these, stop: say which rule stops you, offer a safe way and note it in the task. Continue only with a command from the list above, and only after that approval.

Read the security rule file above before you write or review security-relevant code, change a permission or a tool list, grade a finding or design a security control. An orchestrator reads its § Agent Permission Classification before the first delegation. Do not wait for the file: it loads by itself only when you open a code or configuration file, and on Claude Code not for files in a sibling worktree.

## Knowledge Base
- Source knowledge lives in the emage.code repository under `implementation/knowledge/`; this target uses installed platform projections.
- **Every** per-platform folder is **derived**, not authored: `.github/`, `.opencode/`, `.claude/`, `.cline/`, `.clinerules/`, `.codex/` and `.agents/`. **Do not hand-edit any of them**: author in the emage.code repository's `implementation/knowledge/` and run both generators:
  - `node implementation/scripts/sync.mjs --root implementation` (`make sync`) writes the mirrors **under `implementation/.<platform>/`**, not the top-level folders.
  - `python3 implementation/scripts/generate-registry.py` refreshes `implementation/registry/index.json`; `sync.mjs` alone leaves it stale.
  - `scripts/install.sh` writes the **top-level** folders. `--update` replaces each of them with `rsync -a --delete`: a hand-written file there is **deleted, not merged**. Only client-owned paths are spared (`.claude/settings.json`, `.claude/settings.local.json`, and `.github/workflows/`, `ISSUE_TEMPLATE/`, `PULL_REQUEST_TEMPLATE*`, `CODEOWNERS`, `dependabot.y*ml`, `FUNDING.yml`, `copilot-instructions.md`). In the Codex and Antigravity folders it removes only files it wrote.
  - Read-only drift gates, safe to run at any time: `node implementation/scripts/sync.mjs --root implementation --check` (`make verify`) and `python3 implementation/scripts/generate-registry.py --check`.
- Use the installed platform folders (`.github/`, `.opencode/`, `.claude/`, `.cline/`, `.clinerules/`, `.agents/`, `.codex/`) as runtime references in this target project.
- Cline auto-detects the root `AGENTS.md` natively — no projection is needed for that file itself, it already works as-is. Cline users should also check `.clinerules/` for path-scoped project rules.

## MCP Servers
Declared in platform MCP configs (`.vscode/mcp.json`, `.opencode/opencode.json`, `.mcp.json`, `.cline/mcp.json`, `.codex/config.toml`, `.agents/mcp_config.json`). Each server is tagged:

| Tag | Emitted to |
|-----|-----------|
| `core` | every platform |
| `extended` | platforms whose manifest opts in (`opencode`, `claude-code`, `cline`, `codex`, `antigravity`); `github` opts in to no `extended` server as a whole and carries only `security-audit` and `poc-security-audit` of them (`extraPlatforms` in `servers.yaml`, T690) |

### Core servers (always available)

| Server | Purpose | Used By |
|--------|---------|---------|
| `gitlab` | Repository, issues, MRs, pipelines | Named tools only (no agent holds the whole server): Orchestrator, PoC Orchestrator, Scrum Master, QA Engineer, DevOps, Release Manager, PoC DevOps |
| `playwright` | Browser automation (hardened; blocks local-app URLs, see below) | Named tools only: QA, Frontend, Demo Agent, PoC QA |
| `memory` | Persistent knowledge graph | Orchestrator, PoC Orchestrator (team memory) |
| `brave` | Technology discovery | No agent lists its tools (Technology Scout and Feasibility hold no token); available to the session |
| `context7` | Framework/API documentation | No agent lists its tools (Technology Scout and Integration hold no token); available to the session |
| `hindsight` | Remote memory-layer endpoint (`HINDSIGHT_MCP_URL`) | No agent lists its tools; available to the session |

- Which agent holds which tool, token handling, server-side limits and the Opencode denials: [MCP servers](https://gitlab.com/em-age/emage.code/-/blob/main/docs/wiki/mcp-servers.md).
- By policy only the top-level session merges, tags and releases, after its own verification; a tag or a release also needs the user's approval.
- Agents read web pages with the platform `web` tool.
- The `playwright` server blocks local addresses, so opening a local dev server fails with `ERR_BLOCKED_BY_CLIENT`. For local apps add your own second entry named `playwright-local`. It has no address restriction: use it only for your own pages on a development machine and remove it afterwards (see the link).

### Extended servers (opt-in)
`cwso`, `hf-mcp-server`, `context-retriever`, `security-audit`, `poc-security-audit`, `toolradar`. Most require additional credentials — see `servers.yaml` for the env-var contract. `codex` and `antigravity` omit `cwso` and `hindsight`.

## Token Governance
- Record token use only from a measurement, for example the usage figures of your platform. Without one, write "not measured". Do not estimate.
- There is no default budget for a phase. A limit is set by the user, for one plan, with its unit (cost, or tokens and what they count).
- When a limit is reached: stop, write a checkpoint and ask the user.
