---
name: context-window-management
description: Compact orchestration context and checkpoint summaries for long-running multi-agent workflows.
maturity: experimental
---

## Purpose
Keep delegations focused and token-efficient while preserving decision continuity.

## Minimal Delegation Packet
Use only:
- objective
- dependency slice
- artifact references
- active blockers
- expected outputs

## Checkpoint Summary Format
After each phase or gate, publish:
- `[CHECKPOINT] id=<phase_or_gate> | done=[...] | in_flight=[...] | blocked=[...] | decisions=[...] | artifact_refs=[...] | next=[...]`

## Compaction Rules
- Do not replay full transcripts when checkpoint summaries exist.
- Carry forward only unresolved blockers, active tasks, and decision deltas.
- Keep summaries terse and reference immutable artifacts by version.

---

## Protocol-Aware Enhancements

### What Enters a Delegation

- The newest checkpoint and the task brief. Not the conversation, and not older checkpoints.
- For older facts, the path and the search word, so that the agent reads them only if it needs them.
- Checkpoint files stay in full on disk (skill `checkpoint-protocol` § Keep and Read Old Checkpoints). Nothing here allows shortening them.

### Skill References Over Inline Policy

To minimize context window consumption, follow this principle:

> **Never inline full policy text when a skill reference suffices.**

Instead of copying policy rules into a delegation or checkpoint, use a skill reference:

```
[SKILL-REF] skill=context-window-management | section=what-enters-a-delegation
[SKILL-REF] skill=code-review | section=verdict-format
[SKILL-REF] skill=cost-token-governance | section=measured-use
```

**When to inline vs. reference:**
| Situation | Action |
|-----------|--------|
| Agent needs to apply the rule right now | Inline the minimal relevant excerpt |
| Agent needs to be aware a rule exists | Use `[SKILL-REF]` |
| Checkpoint summary mentions a policy | Use `[SKILL-REF]` |
| Delegation to a sub-agent | Include only the objective + skill references, not full skill text |

This reduces per-delegation token cost by 60-80% compared to inlining full skill content.
