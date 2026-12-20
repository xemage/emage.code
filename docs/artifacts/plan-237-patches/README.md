# Patches of plan-237

One tested patch per task, for develop `3fa4b941`. Each patch needs the ones before it in this table. The task brief says how to apply it and what to expect.

| Patch | Brief | Files | Lines | Patch id |
|---|---|---:|---:|---|
| `T997.patch` | [T997](../../tasks/task-T997.md) | 1 | +5 / -2 | `82af553e2ea4e6a02b694dfd781b2de71636f6ba` |
| `T982.patch` | [T982](../../tasks/task-T982.md) | 3 | +148 / -0 | `609d2f275f64ea2ca89a33dd74f617631c8fdbba` |
| `T983.patch` | [T983](../../tasks/task-T983.md) | 3 | +244 / -0 | `04a9d7a19055228158aab32be4c839dc72a23ef9` |
| `T984.patch` | [T984](../../tasks/task-T984.md) | 8 | +23 / -28 | `547dfd249974ac129d37e7ce81f68b366c5ff37f` |
| `T985.patch` | [T985](../../tasks/task-T985.md) | 7 | +137 / -312 | `3723b2d5d22b054d9b1ceeb47214f1a90f1eaae9` |
| `T986.patch` | [T986](../../tasks/task-T986.md) | 11 | +59 / -15 | `ce6c92f4a4648ec9e006b458482bf86c9c1f4464` |
| `T987.patch` | [T987](../../tasks/task-T987.md) | 5 | +77 / -8 | `df19af243083f0306570186dc85914b330eac560` |
| `T988.patch` | [T988](../../tasks/task-T988.md) | 13 | +70 / -130 | `35f7b855b25ced85527340668da990278844f3f7` |
| `T989.patch` | [T989](../../tasks/task-T989.md) | 7 | +38 / -78 | `9c0513dd8ada5fbe376c1afee98b497429546844` |
| `T990.patch` | [T990](../../tasks/task-T990.md) | 3 | +4 / -12 | `d5912b810d762633b8aef8ed6db03ff6c8d5d8bb` |
| `T991.patch` | [T991](../../tasks/task-T991.md) | 23 | +101 / -150 | `168fe165f75dd9562a58bda28709fa8687fa4a1d` |
| `T994.patch` | [T994](../../tasks/task-T994.md) | 4 | +32 / -2 | `879361999c133737977839d900db23b852e4ce3b` |

- The patches contain sources, tests and baselines only. The platform folders and the registry are generated afterwards, as the briefs say.
- T992 and T993 have no patch. They are written by their assignees.
- The patch id comes from `git patch-id --stable`. After a task is done, the orchestrator compares it with the commit and so proves that the reviewed text is what was committed:

```bash
git show <commit> -- $(git apply --numstat docs/artifacts/plan-237-patches/T985.patch | cut -f3) | git patch-id --stable
```

- The files are a record of what was reviewed. Do not edit them. If `develop` changes first, the orchestrator builds new ones.
- **Second version, 2026-12-20:** the security review T995 (`docs/artifacts/security-review-t995-plan-237-v1.md`) asked for changes. T983 to T987, T989, T991 and T994 contain its replacement texts word for word, new ceilings, and three test additions (T983, T985, T994). T997, T982, T988 and T990 are unchanged. The first version is in commit `ec7b20ea`.
