# plan-240 — Codex and Antigravity, and the next release

**Created:** 2026-12-22
**Based on:** `docs/decisions/ADR-019-add-codex-and-antigravity.md`; `docs/checkpoints/checkpoint-048-plan-239-benchmark-pilot.md`; `docs/benchmarks/tb-delta-pilot-v2.md`; `docs/tracked-debt.md`; `docs/decisions/ADR-018-review-depth-by-risk.md`

**Scopes:** `T1005` to `T1013`

## User request (2026-12-22, verbatim)

> For the next release also plan to add Codex and Antigravity. […] So, implement as much as possible. Give your best and improve emage.code!

## Goal

`install.sh --platform codex` and `--platform antigravity` give a working emage.code in both clients, with limits that are enforced or stated. The lessons of the benchmark pilot are in the runner. The next release is prepared up to the points that need the user.

## Tasks

| Task | Owner | What |
|---|---|---|
| T1005 | orchestrator | This plan and ADR-019 |
| T1006 | orchestrator | Generator, manifests, server configurations, command rules, tests |
| T1007 | devops-engineer | Installer: owned files, `config.toml` block, tests |
| T1008 | technical-writer | Setup guides, README, prerequisites, MCP wiki |
| T1009 | security-engineer | Security review |
| T1010 | tech-lead | Code review |
| T1011 | devops-engineer | Benchmark runner: a refusal is not an infrastructure error; the probe task can be chosen |
| T1013 | orchestrator | Smaller sessions on Claude Code: MCP tools load on demand, commands that only the user starts are not listed |
| T1012 | orchestrator | Review response, debt file, ledger, checkpoint, merge; then release preparation |

```mermaid
graph TD
  T1005 --> T1006
  T1006 --> T1007
  T1006 --> T1008
  T1005 --> T1011
  T1007 --> T1009
  T1007 --> T1010
  T1008 --> T1009
  T1009 --> T1012
  T1010 --> T1012
  T1011 --> T1012
```

## Review class (ADR-018)

Security-relevant: the generator, the installer, the platform manifests and the MCP configuration change.

## Risks

| Risk | Mitigation |
|---|---|
| A client reads a field differently than its documentation says | the official schema for Codex; only documented names; the live check is tracked and named in the release document |
| `--update` deletes a user's own skill or setting | ADR-019 D6; tests with foreign files in both folders |
| The existing platforms change by accident | their generated files must stay byte-identical |
| More always-loaded text | the new files are separate; `scripts/context_size.py` must not grow for Claude Code and Opencode |

## Why T1013

The Opus run of plan-239 shows a constant difference per turn on the five small tasks: about 18,500 input tokens for Claude Code alone, 35,000 for `develop`, 48,000 for v13.0.0. `scripts/context_size.py` saw 3,500 of them. `/context` in a fresh project (Claude Code 2.1.314, 2026-12-22, no tokens in the environment) gave:

| Part | Before | After |
|---|---|---|
| Whole session | 33.3k | 31.1k (Claude Code alone: 23k) |
| MCP tools loaded at the start (Context7) | 2.2k | 0 |
| Skills and commands, the client's own included | 4.6k | 4.2k |
| Agents | 2k | 2k |
| `AGENTS.md`, `CLAUDE.md`, the Git rule | 5.1k | 5.1k |

## User decisions that stay with the user

Acceptance of ADR-019, the root refresh, the version number, the acceptance questions of checklist item 43, the probe tag, the release merges and the tag.

## Limits

- Cost or token limit set by the user, with its unit: none

## Outcome (2026-12-22)

Merge request: !775. T1005 to T1011 and T1013 are done; T1012 ends with the merge. The release preparation is a plan of its own.

| Goal | Reached |
|---|---|
| Both platforms install and work by the vendors' documentation | Yes, not observed in a running client (TD-T1009-01). The Codex configuration validates against the vendor's schema |
| Limits enforced or stated | Codex: 44 GitLab tools instead of 291, an approval for each call of six servers, connectors off in each agent; the rest is stated. Antigravity: a tool list for each agent, no MCP server |
| `--update` keeps the user's own files | Yes: a record of each written file, one marked block in `config.toml`, a refusal before the first write |
| The lessons of the pilot are in the runner | Refusals have their own fields, turns are added over all result lines, `--probe-task` |
| Smaller sessions | 33.3k to 31.1k tokens at the start on Claude Code (`/context`, before the last text changes); `AGENTS.md` is 566 characters shorter than it would have been |

- **Security review T1009:** v1 FAIL (documents advised plaintext tokens, constraint 6), v2 CONDITIONAL_PASS. Eleven findings, all fixed; a LOW remainder of SEC-T1009-02 is tracked.
- **Code review T1010:** v1 FAIL, v2 CONDITIONAL_PASS. Fourteen findings, all fixed. The most important one was the Tech Lead's: the vendor's default gives every Antigravity agent all MCP servers (`inheritMcp`).
- **Root refresh:** 167 paths. The user, verbatim: "Yes, refresh in 775 (Recommended)". A rehearsal in a throwaway worktree changed exactly the declared paths.
- **Not done:** the two command-line programs were downloaded to check the generated files with them; running them was refused by the session's permission check, so they were not run.

```text
[meter] DevOps Engineer: T1007 installer for new platforms | turns 48 | context 348,546 tokens | in 12,041,466 (cached 11,692,826) out 126,001 | cost n/a (no price for the model) | 46 min
[meter] Technical Writer: T1008 docs for new platforms | turns 86 | context 189,567 tokens | in 14,956,733 (cached 14,406,051) out 114,716 | ~$3.96 | 17 min
[meter] Security Engineer: T1009 security review plan-240 | turns 15 | context 896,540 tokens | in 7,828,575 (cached 6,195,029) out 87,817 | cost n/a (no price for the model) | 43 min
[meter] Tech Lead: T1010 code review plan-240 | turns 65 | context 483,714 tokens | in 19,416,266 (cached 18,537,553) out 100,050 | cost n/a (no price for the model) | 53 min
[meter] DevOps Engineer: T1011 benchmark runner lessons | turns 21 | context 97,284 tokens | in 1,400,865 (cached 1,303,541) out 27,609 | ~$0.65 | 4 min
```

## Approval

- [ ] User approved on YYYY-MM-DD
- [ ] Plan locked; a later revision is a new plan with the next free number
