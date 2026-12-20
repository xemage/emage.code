---
name: worktree-isolation
description: "Manage git worktrees for parallel agent work. Use when running batch operations, isolating agent work into separate branches, or managing parallel development streams."
maturity: experimental
---

# Worktree Isolation

## Purpose

Give each agent its own working directory and branch, so that parallel tasks do not overwrite each other. The branch names, commit format and merge request rules are in the `git-workflow` rule; this skill has the commands.

## When to Use

- Several agents work at the same time
- A risky change must stay away from the integration branch
- A commit was made on `develop` or `main` by mistake (§ Recover a Commit Made on a Protected Branch)

## Names

| Item | Form | Example |
|------|------|---------|
| Branch | `agent/<agent-slug>/<task-id>` | `agent/backend-developer/T021` |
| Worktree | `../worktrees/agent-<agent-slug>-<task-id>` | `../worktrees/agent-backend-developer-T021` |

`<agent-slug>` is the file name of the agent without its extension.

## Procedures

### 1. Create a Worktree for an Agent

```bash
# From the main repository root
git fetch origin
git worktree add ../worktrees/agent-backend-developer-T021 -b agent/backend-developer/T021 origin/develop
```

### 2. Assign File Ownership

Name in the task brief the files that the agent may change and the files that it may only read. Agents MUST NOT modify files outside their ownership scope without coordination.

### 3. Work Within a Worktree

```bash
cd ../worktrees/agent-backend-developer-T021
git add <the files of the task>
git commit -m "feat(api): add token bucket rate limiter"
```

### 4. Merge After Task Completion

`develop` and `main` change only through a merge request. Do not merge locally.

```bash
git push -u origin agent/backend-developer/T021
```

Then open a merge request to `develop`. For a batch, open one merge request for each branch and merge them in dependency order (skill `dependency-graphing`). After each merge, the next branch takes over the new `develop` before its own merge:

```bash
git fetch origin
git merge origin/develop
```

If a conflict occurs, the orchestrator decides who resolves it.

### 5. Clean Up Worktree

After the merge request is merged:

```bash
git worktree remove ../worktrees/agent-backend-developer-T021
git branch -d agent/backend-developer/T021
```

After a squash merge `git branch -d` can refuse, because the squashed commit has another id. Then compare the branch with the merged `develop`, and ask the user before you use `-D`.

### 6. List Active Worktrees

```bash
git worktree list
```

## Recover a Commit Made on a Protected Branch

The commit is on your local `develop` (or `main`) and the remote rejects the push. These commands keep the commit and the working tree, and need no `reset --hard` and no force-push:

```bash
# 1. Keep the commit on a new branch. Uncommitted changes come along.
git switch -c <new-branch-name> develop

# 2. Set the local protected branch back to the remote one, only if the new branch holds the commit.
git fetch origin
git merge-base --is-ancestor develop <new-branch-name> && git branch -f develop origin/develop

# 3. Push the new branch, then open a merge request.
git push -u origin <new-branch-name>
```

For a commit on `main`, write `main` instead of `develop` in steps 1 and 2. If step 1 fails, stop and do not run step 2.

## Guidelines

- One worktree, one agent, one task.
- Remove a worktree promptly after its merge.
