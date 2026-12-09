# Wiki Sources

These are the **canonical sources** for the project Wiki at
<https://gitlab.com/em-age/emage.code/-/wikis/home>.

Latest release: v12.1.0

The wiki is hand-curated and the source of truth lives here, in version
control. To update a wiki page:

1. Edit the corresponding `.md` file in this directory
2. Validate links and content locally if preparing a release
3. Push to `develop` to trigger CI wiki sync

## Sync to live Wiki

The CI job [`wiki-sync`](../../.gitlab-ci.yml) runs on every `develop` push
that touches `docs/wiki/**` and pushes the pages via the GitLab Wiki API.
A failed sync fails the job and turns the `develop` push pipeline red (the job
has no `allow_failure`, TD-T929-01); merge request pipelines do not run it.
Without `WIKI_TOKEN` the job skips the sync and passes.

**Required CI/CD variable:** `WIKI_TOKEN` — a project access token with role
**Planner** and scope `api` (TD-T929-01). See [Settings → CI/CD → Variables](https://gitlab.com/em-age/emage.code/-/settings/ci_cd).

- **Role Planner:** the least role that can write the wiki. In GitLab's permissions
  table (<https://docs.gitlab.com/user/permissions/>, "Project permissions for wikis")
  Planner, Developer, Maintainer and Owner can create and edit wiki pages; Guest can
  only view the wiki, and Reporter cannot edit it either. A new project access token
  defaults to Maintainer: choose Planner instead.
- **Scope `api`:** the Wiki API needs it; the job token is not accepted there.
- **Protected and Masked:** mark the variable both, so only pipelines on protected
  branches and tags (such as `develop`) receive it and GitLab masks it in job logs.
- **Renew it before it expires:** a project access token has an expiry date. Create the
  replacement and update `WIKI_TOKEN` before that date, then revoke the old token. An
  expired or revoked token makes every page fail with HTTP 401, a role below Planner
  with HTTP 403; `scripts/sync-wiki.py` prints a hint naming the cause, never the token.

Only `wiki-sync` uses it; the `release` job authenticates with `CI_JOB_TOKEN` (T686, see
`CONTRIBUTING.md`, "Release token and permissions").

To sync manually (or to test before pushing):

```bash
CI_PROJECT_ID=82070979 WIKI_TOKEN=glpat-... python3 scripts/sync-wiki.py
```

## Release documentation contract

Before a release tag is published, release documentation must be updated and
verified. Required marker:

```text
Latest release: vX.Y.Z
```

Required release docs:

- `README.md`
- `docs/wiki/README.md`
- `docs/wiki/home.md`
- `docs/releases/vX.Y.Z.md` (Install, Highlights and RELEASE VERDICT for the tagged version)

Local verification command:

```bash
python3 scripts/verify-release-docs.py --tag vX.Y.Z
```

The release pipeline blocks publication if this verification fails.

## Page conventions

- **Slug** = filename without `.md`. e.g. `quick-start.md` → wiki slug `quick-start`.
- **Title** is derived from the slug (`quick-start` → `Quick Start`) **unless**
  the file has YAML frontmatter with an explicit `title:` field. Use frontmatter
  when the auto-derived title is wrong (acronyms, version numbers, etc.):

  ```markdown
  ---
  title: MCP Servers
  ---
  # MCP Servers
  …
  ```

  The frontmatter is stripped before upload.

## Pages

| File | Wiki slug |
|------|-----------|
| `home.md` | `home` |
| `quick-start.md` | `quick-start` |
| `architecture.md` | `architecture` |
| `agents-overview.md` | `agents-overview` |
| `mcp-servers.md` | `mcp-servers` |
| `performance-benchmarks.md` | `performance-benchmarks` |
| `contributing-workflow.md` | `contributing-workflow` |
| `implementation-guide.md` | `implementation-guide` |
| `commands-and-skills-overview.md` | `commands-and-skills-overview` |
| `instructions-overview.md` | `instructions-overview` |
| `severity-and-grade-scales.md` | `severity-and-grade-scales` |

> Wiki pages use the same Markdown flavour as the main repo. Internal wiki
> links use the slug (no `.md` extension), e.g. `[Quick Start](quick-start)`.
