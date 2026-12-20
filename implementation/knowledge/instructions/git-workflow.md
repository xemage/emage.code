---
description: "Use when working with Git: committing, branching, merging, creating merge requests, or working with agent worktrees. States the protected branches, branch names, commit format and merge request rules."
applyTo: "**"
maturity: stable
---

# Git Workflow

## Rails
**Inputs**: Every Git operation by any agent, including the orchestrator in its own checkout.

**Out of scope**: Release versioning and CI configuration. Worktree commands, the cleanup steps and the recovery commands are in skill `worktree-isolation`.

**Failure mode**: The remote rejects a direct push to a protected branch. Do not force-push and do not drop the commit: move it to a new branch and open a merge request (skill `worktree-isolation` § Recover a Commit Made on a Protected Branch).

## Protected Branches — No Direct Commits, Ever
`main` and `develop` change only through a merge request with a green pipeline. Docs, task ledger and checkpoint edits are no exception.

## Branches
- From `develop`: `feature/*`, `bugfix/*`, `release/*`. From `main`: `hotfix/*`, merged to `main` and `develop`.
- Name: `type/[issue-number]-short-description`, for example `feature/42-user-authentication`.

## Agent Worktree Branch Naming
`agent/<agent-slug>/<task-id>` from `develop`, in its own worktree `../worktrees/agent-<agent-slug>-<task-id>`. One task, one agent, one worktree.

## Commits and Merge Requests
- Conventional Commits: `type(scope): description`, imperative, lowercase, no final period. Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `ci`, `chore`, `perf`, `revert`. A breaking change has a `BREAKING CHANGE:` footer.
- A merge request needs at least 1 approval, green checks and an up-to-date branch. Squash feature branches and delete the source branch after the merge.
