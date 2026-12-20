# ADR-018 — review-depth-by-risk

> Filename: `ADR-018-review-depth-by-risk.md` (zero-padded sequential, kebab-case slug).

- **Status**: Accepted by the user on 2026-12-20 (second wording, the text below). The question was "Do you accept this final wording of ADR-018, so that I can start merge request D?", the answer, verbatim: "Yes".
  - The user had accepted a first wording earlier that day, verbatim: "ADR-018 accepted". The security review T995 then found two gaps in points 1 and 2 (SEC-T995-03, SEC-T995-04) and the re-check one more sentence (SEC-T995-12). The second wording contains its replacement texts.
- **Date**: 2026-12-20
- **Decider(s)**: the user. Drafted by the orchestrator.
- **Tasks**: T993, T994
- **Requirements**: `docs/plans/plan-237-lean-harness.md` § User decisions, question "Process"; `docs/artifacts/harness-review-freehand-v1.md` § 4

## Context

Small text changes go through the same steps as risky ones: a task, a security review, often a task of its own for the debt register and one for the root refresh. Of 774 completed tasks, 181 mention a review, 72 the register and 30 a root refresh. There are 143 security reviews and 47 register versions.

The register is written as a difference to the version before. Version 47 says "as v46", version 46 "as v45", so the next-release checklist cannot be read in one file.

The user decided on 2026-12-20:

> Risk-based steps (Recommended)

The option as shown:

> Security review only where security-relevant files change; other small changes get one check by the top-level session. The debt register becomes one living file updated in the same merge request.

## Decision

**1. The changed files decide the review class of a merge request.**

| Class | The change touches | Review before the merge |
|---|---|---|
| Security-relevant | any path of the list below | code review and a Security Engineer review |
| Normal | anything else that changes behaviour | code review |
| Small | only documentation for people, comments, formatting or tests, nothing from the list, and one revert undoes it | one recorded check by someone who did not write the change (the top-level session, or another agent if the top-level session wrote it): read the whole diff, run the tests, note class, commit and result in the plan |

**2. Security-relevant paths in this repository:**

- `.gitlab-ci.yml`, `.gitlab/`, `ci/`, `scripts/`, `Makefile`
- `implementation/scripts/`, `implementation/runtime/`, `implementation/platforms/`, `implementation/_extras/`, `implementation/knowledge/mcp/`
- the rules `security-guidelines`, `git-workflow` and `poc-guidelines`
- the agents `security-engineer`, `poc-security-engineer`, `orchestrator`, `poc-orchestrator`, `tech-lead`, `release-manager` and `devops-engineer`, and the `tools:` and `agents:` lines of any agent
- the skills `validation-gates`, `code-review`, `worktree-isolation` and `release-workflow`, and the commands `security-audit` and `code-review`
- `implementation/AGENTS.md`, `CLAUDE.md`, `implementation/PREREQUISITES.md`, `implementation/SECURITY.md`, `docs/wiki/mcp-servers.md`, `docs/wiki/mcp-pin-bump-checklist.md`
- every dependency file, lockfile and version pin
- decision records on reviews, gates or findings, and the accepted risks in `docs/tracked-debt.md`
- a test, or a file in `tests/_baselines/`, that guards any of these
- a hand edit in a generated or installed folder or MCP configuration (`implementation/.*`, `.claude/`, `.cline/`, `.clinerules/`, `.github/`, `.opencode/`, `.mcp.json`, `.vscode/mcp.json`, the root `AGENTS.md`)

A file that the generators or the installer wrote unchanged takes the class of its source. Every other file under `implementation/knowledge/` is at least Normal. The list does not replace the first row of `validation-gates` § Review Depth Follows Risk: a change that fits that row is security-relevant too, whatever its path. One such file makes the whole merge request security-relevant. If the class is unclear, the higher one applies.

**3. Unchanged:** the green pipeline, the full test suite before each merge, the pinned merge by the top-level session, the Security gate and the Release gate, and ADR-011 to ADR-017 on accepted medium findings. The author of a change never does its check alone.

**4. The debt register becomes one living file**, `docs/tracked-debt.md`. It holds the open items, the accepted risks, the complete next-release checklist, the dates, the user actions and a list of closed ids. Whoever opens or closes an item edits the file in the same merge request. There is no register task and no new version; git keeps the history. The 47 old versions stay as they are.

**5. Shipped text:** `validation-gates` and the `orchestrator` agent get the same three classes, worded for any project (T994).

## Alternatives considered

| Option | Pros | Cons | Why not chosen |
|--------|------|------|----------------|
| Only the register becomes a living file | Smaller change | Reviews of small text changes stay | The user chose the wider option |
| Keep everything | No risk | The largest process cost stays | The user chose the wider option |
| Let the author choose the class freely | Simple | An error lowers the security review | The path list and "the higher one applies" leave less room |

## Consequences

- **Positive**: fewer agent runs for small changes; the register can be read in one place.
- **Negative**: fewer eyes on small changes.
- **Risks introduced**: a change is put into a class that is too low. Three things limit this: the path list, the rule for unclear cases, and the Security gate before every release, which looks at the whole range.
- **Follow-ups**: T993 (the living file), T994 (the shipped text).

## Validation

After the next ten merge requests, compare with the ten before: agent runs per merge request and measured cost (`scripts/session_meter.py`), and findings that the Security gate reports for changes classed as small. One finding of medium or higher in a small change means that the path list is wrong and this record must be revised.
