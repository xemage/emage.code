# Patches of plan-237

One tested patch per task, for develop `3fa4b941`. Each patch needs the ones before it in this table. The task brief says how to apply it and what to expect.

| Patch | Brief | Files | Lines | Patch id |
|---|---|---:|---:|---|
| `T997.patch` | [T997](../../tasks/task-T997.md) | 1 | +5 / -2 | `82af553e2ea4e6a02b694dfd781b2de71636f6ba` |
| `T982.patch` | [T982](../../tasks/task-T982.md) | 3 | +148 / -0 | `609d2f275f64ea2ca89a33dd74f617631c8fdbba` |
| `T983.patch` | [T983](../../tasks/task-T983.md) | 3 | +234 / -0 | `e75d8fe171f5f262ec09e95fc859fc0d93c72506` |
| `T984.patch` | [T984](../../tasks/task-T984.md) | 8 | +22 / -27 | `ffdd8ce45684654bd1d202821c28d0906b7ca6d1` |
| `T985.patch` | [T985](../../tasks/task-T985.md) | 7 | +131 / -312 | `5f157c0fcb9541714e4501e3688b66e0973bf994` |
| `T986.patch` | [T986](../../tasks/task-T986.md) | 10 | +58 / -15 | `a1301d1a5989c7221d91a1ef315744512ae78bcc` |
| `T987.patch` | [T987](../../tasks/task-T987.md) | 5 | +72 / -7 | `9092b5f9cbeab1abd984d70a75f48ef88edc027c` |
| `T988.patch` | [T988](../../tasks/task-T988.md) | 13 | +70 / -130 | `35f7b855b25ced85527340668da990278844f3f7` |
| `T989.patch` | [T989](../../tasks/task-T989.md) | 7 | +37 / -78 | `d257c99e569b276547a62d53f3c822c478db3d97` |
| `T990.patch` | [T990](../../tasks/task-T990.md) | 3 | +4 / -12 | `d5912b810d762633b8aef8ed6db03ff6c8d5d8bb` |
| `T991.patch` | [T991](../../tasks/task-T991.md) | 23 | +97 / -146 | `3c819255fa4d524b85d9a693e37ebe51a4a707c8` |
| `T994.patch` | [T994](../../tasks/task-T994.md) | 4 | +30 / -2 | `7be2137883d1634fb797098fee8c08452c97317b` |

- The patches contain sources, tests and baselines only. The platform folders and the registry are generated afterwards, as the briefs say.
- T992 and T993 have no patch. They are written by their assignees.
- The patch id comes from `git patch-id --stable`. After a task is done, the orchestrator compares it with the commit and so proves that the reviewed text is what was committed:

```bash
git show <commit> -- $(git apply --numstat docs/artifacts/plan-237-patches/T985.patch | cut -f3) | git patch-id --stable
```

- The files are a record of what was reviewed. Do not edit them. If `develop` changes first, the orchestrator builds new ones.
