---
name: checkpoint-protocol
description: "Write, read and keep project checkpoints for context preservation. Use when saving progress, resuming work after context loss, or generating resume briefs."
maturity: stable
---

# Checkpoint Protocol

## Rails
**Inputs**: A phase boundary, 3-5 completed tasks since the last checkpoint,
an imminent sub-agent delegation, anticipated context-window exhaustion, or
an explicit request from the orchestrator/user — any of these triggers
"Write a Checkpoint" per the Procedures section below.

**Out of scope**: Does not itself decide phase or validation-gate transitions
(see skill `validation-gates` for that) — a checkpoint records state, it does
not gate progression. Does not replace the task ledger in `docs/tasks/**` as
the source of truth for task status; a checkpoint's "Completed Tasks"/"Active
Tasks" tables are a point-in-time summary derived from that ledger, not an
independent record.

**Failure mode**: Skipping a checkpoint at a mandatory trigger (phase
boundary, imminent context exhaustion) risks unrecoverable context loss on
the next session — per the Guidelines, "if unsure whether to checkpoint,
checkpoint." Rewriting or shortening a checkpoint that is already written
destroys the record and is a protocol violation (one exception: § Keep and
Read Old Checkpoints, item 1).

## Purpose

Preserve project context across sessions and context window boundaries. Checkpoints capture progress, decisions, and state so that work can resume without loss after context resets or agent handoffs.

## When to Use

- At every phase boundary (e.g., completing Phase 0, starting Phase 1)
- After every 3–5 task completions
- Before major delegation to a sub-agent
- Before anticipated context window exhaustion
- When a plan is finished, so that the next plan can start in a new session (every turn of a long session pays for its whole history again)
- When explicitly requested by the orchestrator or user

## File Location

```
docs/checkpoints/checkpoint-<SEQ>-<phase>.md
```

Where `<SEQ>` is a sequential integer (zero-padded, e.g. `001`, `029`) and
`<phase>` is a short, kebab-case description of the phase or event the
checkpoint covers (e.g. `checkpoint-029-phase3-t433-gate-g2-closed.md`).
This matches `AGENTS.md`'s Checkpoint Protocol section verbatim — see that
section for the canonical filename convention this skill implements.

## Checkpoint Format

```markdown
# Checkpoint <SEQ>

**Date:** YYYY-MM-DD HH:MM
**Author:** orchestrator
**Phase:** <current phase>

## Progress Summary
<2-4 sentence summary of what was accomplished since the last checkpoint>

## Completed Tasks
| ID | Title | Completed |
|----|-------|-----------|
| TNNN | ... | YYYY-MM-DD |

## Active Tasks
| ID | Title | Status | Owner |
|----|-------|--------|----------|
| TNNN | ... | in_progress | ... |

## Active Blockers
| Blocker ID | Type | Severity | Impacted Tasks | Description |
|------------|------|----------|----------------|-------------|
| BLK-NNN | ... | ... | ... | ... |

## Key Decisions
- **Decision:** <what was decided>
  **Rationale:** <why>
  **Alternatives Rejected:** <what was considered and why it was rejected>

## Next Steps
1. <immediate next action>
2. <following action>
3. <subsequent action>

## Token Spend
- **Measured:** <tokens or cost, and the source of the figure> | not measured
```

## Procedures

### 1. Write a Checkpoint

1. Determine the next checkpoint sequence number by listing `docs/checkpoints/` and incrementing the highest `<SEQ>`.
2. Fill in every section of the checkpoint format above.
3. For "Completed Tasks," query `docs/tasks/completed-tasks.md` for the rows whose `Done on` is after the last checkpoint: `active-tasks.md` never holds a `done` row (`AGENTS.md` § Task Protocol).
4. For "Active Blockers," query any open blocker reports.
5. For "Key Decisions," review conversation history for architectural or design decisions made.
6. Write the file to the path in § File Location, `docs/checkpoints/checkpoint-<SEQ>-<phase>.md`, per `AGENTS.md` § Checkpoint Protocol.

### 2. Keep and Read Old Checkpoints

A file on disk costs nothing until it is read. So save context by reading less, not by shortening files:

1. **Keep every checkpoint in full.** Do not edit, shorten or delete one. One exception: if a secret or personal data got into a checkpoint, tell the user at once (a secret must be revoked) and replace only that value with `[value omitted]`, through the normal merge request.
2. Read the newest checkpoint in full.
3. Read an older one only to answer a question that the newest leaves open. Search first, then read the section that has the answer:

```bash
grep -rn "<search word>" docs/checkpoints/
```

### 3. Generate a Resume Brief

When resuming after context loss:

1. Read the newest checkpoint.
2. Read `docs/tasks/active-tasks.md` for current task state. It is the source of truth if the two differ.
3. Read the briefs of the tasks that are in progress.
4. Search older checkpoints only for what is still open (§ 2).
5. Synthesize a resume brief:

```markdown
# Resume Brief

## Project State
<1-2 sentence overall status>

## Current Phase
<phase name and description>

## Active Work
| ID | Title | Status | Owner |
|----|-------|--------|----------|
| ... | ... | ... | ... |

## Unresolved Blockers
- <blocker summary>

## Immediate Next Steps
1. <step>
2. <step>

## Key Context
- <critical decision or convention to remember>
```

## Examples

### Checkpoint Trigger: Phase Boundary

After completing Phase 0 (Foundation):
- Write `checkpoint-001-phase0-foundation.md` covering all Phase 0 work.
- Include decisions like technology choices, architecture patterns selected.
- Next steps should reference Phase 1 starting tasks.

### Checkpoint Trigger: Mid-Phase Progress

After completing T005, T006, T007 during Phase 1:
- Write `checkpoint-003-phase1-t005-t007.md` covering those task completions.
- Note any blockers encountered and resolved.

## Guidelines

- Never skip a checkpoint at a phase boundary — this is mandatory.
- Do not edit a checkpoint after the next one is written.
- Resume briefs are ephemeral — generate them on demand, do not store them.
- Record token use only if it was measured (`AGENTS.md` § Token Governance).
- If unsure whether to checkpoint, checkpoint. Over-checkpointing is preferable to context loss.
