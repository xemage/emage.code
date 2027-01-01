# Contributing to emage.code

Thanks for your interest! This document describes how to propose changes to the
project. **Please read it before opening a merge request.**

> Just want to **use** emage.code in your own project rather than contribute to
> this repo? See the [Quick Start guide](https://gitlab.com/em-age/emage.code/-/wikis/quick-start)
> instead.

## Code of conduct

By participating you agree to follow the collaboration and review expectations documented in this guide.

## Where to make changes

| If you want to … | Edit … | Then … |
|------------------|--------|--------|
| Update an agent, skill, command, instruction, or MCP server | `implementation/knowledge/**` | re-run sync (see "Working with implementation") |
| Update workspace conventions | `AGENTS.md` (root) and `implementation/AGENTS.md` | — |
| **Never** edit by hand | `.github/`, `.opencode/`, `.claude/`, `.cline/`, `.clinerules/`, `.codex/`, `.agents/` (generated under `implementation/`) | these are generated |

## Workflow

```
1. Open / pick up a GitLab issue
2. git checkout develop && git pull
3. git checkout -b feature/<issue-id>-<slug>
4. Edit files under implementation/knowledge/
5. make sync && make verify
6. git add . && git commit -m "feat(scope): …"
7. git push -u origin HEAD
8. Open MR  →  develop
9. Wait for CI  →  request review  →  squash-merge
```

### Branch naming
```
feature/<issue-id>-short-description    e.g. feature/42-add-rust-platform
bugfix/<issue-id>-short-description
release/v<MAJOR.MINOR.PATCH>
hotfix/v<MAJOR.MINOR.PATCH>
```

### Commit messages — [Conventional Commits](https://www.conventionalcommits.org/)
```
type(scope): short description

[optional body — explain what and why, not how]

[optional footer]
Refs #<issue>
```

| Type | Use for |
|------|---------|
| `feat` | New capability |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `refactor` | Restructuring without behaviour change |
| `test` | Test additions / fixes |
| `ci` | CI configuration changes |
| `chore` | Tooling, deps, config |
| `perf` | Performance |
| `revert` | Revert previous commit |

## Sync engine — required before every commit

The platform folders (`.github/`, `.opencode/`, `.claude/`,
`.cline/`, `.clinerules/`, `.codex/`, `.agents/`) are **generated**. CI fails if they drift from `knowledge/`.

From the repository root:

```bash
make sync      # node implementation/scripts/sync.mjs --root implementation
make verify    # node implementation/scripts/verify.mjs --root implementation
```

## Working with implementation

The `implementation/` tree is the schema-first release stream. Use it for
managed cookbooks, triggers, packaging, and adapter workflows.

Validate from the repository root:

```bash
python3 implementation/scripts/check.py --root implementation --required --schemas --cookbooks --handoff-security --hook-policy --telemetry --benchmarks --registry --maturity --packaging --triggers --adapters
node implementation/scripts/verify.mjs --root implementation
```

If you change docs, update the wiki sources in `docs/wiki/` as well and ensure
the release docs gate still passes.

## Measured use, not estimates

- `python3 scripts/session_meter.py --match T982` prints one line per agent of the newest Claude Code
  session: turns, context, tokens, estimated cost and time. Copy that line into the plan's Outcome; do not
  ask an agent to estimate its own use.

## Merge request checklist

- [ ] Branch is up to date with `develop`
- [ ] Commits follow Conventional Commits
- [ ] `make sync` was run and generated changes are committed
- [ ] CI is green
- [ ] At least one approval
- [ ] No secrets / tokens / PII anywhere in the diff
- [ ] If you added or changed an agent / skill / instruction, the change is
      reflected in `implementation/knowledge/` and projections are regenerated
- [ ] Review class chosen from the changed files (docs/decisions/ADR-018-review-depth-by-risk.md)
- [ ] docs/tracked-debt.md updated if this change opens or closes an item, or fires the trigger of one ("On trigger" rows: search the file for the paths you changed)

We use **squash-and-merge** for feature branches and delete the source branch
on merge.

## Reporting issues

- **Bugs** — open an issue with reproduction steps, expected vs actual, env
- **Security** — see [`implementation/SECURITY.md`](implementation/SECURITY.md);
  do **not** open a public issue for vulnerabilities
- **Ideas / discussion** — start a thread in the wiki or open an issue tagged `discussion`

## Adding a new platform

1. Create `implementation/platforms/<name>.json` (use an existing manifest such as `claude-code.json` as a template)
2. Run `make sync`
3. Verify the generated `<name>/` folder
4. Add a row to the README "Supported platforms" table
5. Document any platform-specific quirks in a new ADR under `docs/decisions/`
6. Add a setup guide under `docs/wiki/` (for example [Codex Setup](docs/wiki/codex-setup.md) and
   [Antigravity Setup](docs/wiki/antigravity-setup.md)) that says what the client enforces and what is only an
   instruction, and that marks every statement not yet observed in a running client as not verified
7. The platform's folder belongs to the user's project: the installer replaces and deletes only files it wrote
   (ADR-020). Add the folder and its generated subfolders to `OWNED_DIRS` in `scripts/install-owned-tree.py`

Most platforms are fully manifest-driven and need no script changes. If the
platform's subagent `tools` frontmatter or MCP config shape doesn't match an
existing mode in `implementation/scripts/sync.mjs` (see the `tools` and MCP
`format` branches — e.g. `claude-code` added a `"string"` tools mode and a
`"claude-code"` MCP format), add a new branch there first, as its own commit,
before writing the manifest.

**Lesson from a real regression (see `docs/tasks/task-T360.md`):** a platform's
remote-server (`transport: remote`) encoding can require its own field name or
discriminator even when nothing else about the platform justifies a new MCP
`format` branch — this is a narrower axis than the `format` value itself. VS
Code required an undocumented-in-this-repo `"type": "http"` field, Opencode
takes `"type": "remote"` (and `"type": "local"` for a command-launched server;
the form `implementation/scripts/sync.mjs` writes), and Cline requires
`"type": "streamableHttp"`, not `"http"` — three
platforms, three different requirements, none discoverable by analogy to
another platform already wired up. Never assume a new platform's remote-server
shape by copying a sibling platform's `format` branch verbatim (a `format`
value that is named after one platform but silently reused by another is
exactly that mistake, which is why each `format` value now names its own
platform, as `cline.json` does with `"cline"`) without checking that platform's *own* current
official MCP docs for the `context7`/`hf-mcp-server` remote-transport case
specifically — training-data memory and cross-platform analogy are exactly
what caused this drift in the first place. See
[MCP Servers § Remote-server transport encoding differs per platform](https://gitlab.com/em-age/emage.code/-/wikis/mcp-servers)
for the current per-platform reference.

## Releasing

The project uses **Semantic Versioning** (`vMAJOR.MINOR.PATCH`) and
**Conventional Commits** to drive automated changelog generation.

### Cutting a release

1. Branch from `develop`: `release/vX.Y.Z`
2. Bump versions / finalise documentation as needed
3. Create the per-release document `docs/releases/vX.Y.Z.md` (copy
   `docs/releases/_template.md`). It is the release's one document: it carries the **Install**,
   **Highlights** and **RELEASE VERDICT** sections that step 4's gate checks, and the sections
   skill `release-workflow` § 4 prescribes (Summary, Migration Guide, Changelog, Known Issues,
   Gate Verdicts, Rollback Plan). The `## RELEASE VERDICT` block is the release gate outcome
   required by step 7 of `/prepare-release`; the release notes document is its declared home.
4. Run the local docs verification gate for the target tag. The gate reads the release document with
   `markdown-it-py` and exits 1 without it, so install it first, in a virtual environment:
   ```bash
   python3 -m pip install --require-hashes --only-binary=:all: -r ci/requirements-release.txt
   python3 scripts/verify-release-docs.py --tag vX.Y.Z
   ```
   This must pass before opening the release MR. A system package of another version also runs the gate;
   the locked run in the `release-docs-gate` job is the one that decides.
5. Open two MRs from `release/vX.Y.Z`: first `release/vX.Y.Z → develop`, then
   `release/vX.Y.Z → main` using the **Release** MR template. Both are merged (step 6) before
   the tag is created, `develop` first, because the `main-develop-drift-gate` fails a tag push
   while `main` is ahead of `develop`.
6. Merge the `develop` MR first, then the `main` MR. Neither is squashed: use the PUT-first
   sequence below for both, with `should_remove_source_branch=false` on the `develop` MR (the
   `main` MR still needs the branch) and `true` on the `main` MR. For `release/*→main` merges
   specifically (not the generic squash-and-merge convention used for `feature/*`/`bugfix/* →
   develop` MRs elsewhere in this doc), use this PUT-first sequence as the standard merge step:
   ```bash
   # Update the MR resource's own persisted squash attribute BEFORE merging — confirm the
   # response shows "squash": false.
   glab api -X PUT projects/:id/merge_requests/:iid -f squash=false
   # No squash param needed here — the MR resource itself now already carries the correct value.
   glab api -X PUT projects/:id/merge_requests/:iid/merge -f should_remove_source_branch=true
   # Still required immediately after, as the safety net — a FAIL here means it squashed anyway
   # and the recovery procedure below is needed.
   python3 scripts/verify-main-sync-merge.py <mr_iid>
   ```
   Passing `squash: false` only in the `/merge` call's own body (the previous documented step)
   failed to prevent squashing on all 3 attempts made this session (MR !103, !109, !125). Updating
   the MR resource's `squash` attribute via `PUT` first, then calling `/merge` with no `squash`
   param, held on the one attempt made (MR !126). **Confidence:** 1 confirmed success against 3
   prior failures of the old sequence — adopted as the new standard now anyway because it is a
   strict superset of the old step (adds one call, changes nothing else) with a plausible mechanism
   (the `/merge` endpoint appears to read the MR's persisted `squash` field rather than honoring a
   same-call body override). See `docs/tasks/task-T348.md` § Outcome, Steps 5–7 for the full
   evidence trail.
7. After both merges, tag the release branch's tip. It is an ancestor of `origin/develop` and
   of `origin/main` and has the same tree as `origin/main`; check that, then push the tag.
   There is no separate back-merge: `main` and `develop` are protected (`git-workflow.md`),
   and the release content reached `develop` in step 6.
   ```bash
   git fetch origin
   sha=$(git rev-parse origin/main^2)   # the release branch tip, when step 6 did not squash
   git merge-base --is-ancestor "$sha" origin/develop && git merge-base --is-ancestor "$sha" origin/main
   git diff --exit-code "$sha" origin/main
   git tag -a vX.Y.Z -m "Release vX.Y.Z" "$sha"
   git push origin vX.Y.Z
   ```
8. The tag push triggers the `release` CI job which:
   - Runs `release-docs-gate` and `scripts/verify-release-docs.py` to verify required docs, marker alignment (`Latest release: vX.Y.Z`), per-release brief (`docs/releases/vX.Y.Z.md`), required content sections, local/internal links, and repo-wide version consistency (via `scripts/check-version-consistency.py`, Gate G0 — fails the tag if any non-archived doc still references a stale release)
   - Verifies the implementation documentation surface (`docs/wiki/implementation-guide.md`, `implementation/README.md`, `scripts/install.sh`) alongside the root and wiki release docs
   - Publishes `docs/releases/vX.Y.Z.md`, whole, as the GitLab Release description (the same text the `glab release create ... -F` command below publishes; the body starts with `# Release vX.Y.Z`)
   - Regenerates [`CHANGELOG.md`](CHANGELOG.md) as a job artifact (not committed) from Conventional Commits since the previous tag, merge commits excluded (full git history; `GIT_DEPTH: 0` on release job)
   - Creates the [GitLab Release](https://gitlab.com/em-age/emage.code/-/releases)

   The `release-docs-gate` fails when the release document's Gate Verdicts or RELEASE VERDICT section
   still holds `pending`, `YYYY-MM-DD` or another template placeholder (fill every row and field before
   the tag). It also refuses a release document longer than 131072 characters, one with a line longer than
   65536 characters, one that opens like front matter, one that reaches the parser's nesting limit, and one
   that holds HTML other than comments, anywhere.
   The parser decides what is HTML, so many `<placeholder>`s left outside code count, though not all:
   replace each one with its value. A code span is for literal text that keeps its angle brackets: an
   unfilled placeholder in one passes this rule. Since T686 the `release` job authenticates with the GitLab job token: it reads
   `CI_JOB_TOKEN` through `--token-env CI_JOB_TOKEN --token-header JOB-TOKEN`, so the value is never
   in argv, is sent only in the `JOB-TOKEN` header (the script accepts only `PRIVATE-TOKEN` and
   `JOB-TOKEN` as header names, and never follows a redirect), and the API host is pinned to the
   literal `gitlab.com` (`--expected-host gitlab.com`, SEC-T928-05; moving the project to another
   GitLab host needs that job line changed). The `git` and `apk` child processes get an allowlisted environment, and no
   variable whose value contains the job token is passed to either of them, whatever the variable is
   called (the same token also appears as `CI_REGISTRY_PASSWORD` and inside `CI_REPOSITORY_URL`). The job no longer uses
   `WIKI_TOKEN`; see "Release token and permissions" below.

If you must manually create or repair a GitLab release entry, always source notes from the release brief file:

```bash
glab release create vX.Y.Z --ref vX.Y.Z --name vX.Y.Z -F docs/releases/vX.Y.Z.md
```

Do not use ad-hoc inline `--notes`, as that can drift from `docs/releases/vX.Y.Z.md`.

### Release token and permissions

The tag pipeline creates the GitLab Release with the job token of the user who pushed the tag
(T686; `docs/artifacts/security-review-t685-supply-chain-residuals-v1.md`, the `WIKI_TOKEN` section).
A job token acts with the permissions of that user, so:

- The pushing user needs at least the **Developer role** on the project and the permission to
  create the tag (GitLab's Releases API requires the Developer role to create or update a release).
  That role may be higher than the role the old `WIKI_TOKEN` carried: the release now acts with the
  pusher's role, not with the token's.
- Protected `v*` tags should be **restricted to Maintainers** ("Allowed to create"). Whoever can push
  a release tag runs the tagged commit's scripts in the release job, with the job token of that
  user in its environment. Tag protection limits who runs the release job; it does **not** limit
  who holds a Releases-capable token: every job of every pipeline has a job token, so any Developer
  job holds one. The real controls are the protected `v*` tags (Maintainers) and GitLab's job token
  permission and allowlist settings (on newer GitLab versions, fine-grained job token permissions).
- `WIKI_TOKEN` is used **only by the `wiki-sync` job** (the Wiki API does not accept job tokens). It
  must be a **protected and masked** CI/CD variable holding a project access token with role
  **Planner**, the least role that can edit the wiki (Guest and Reporter cannot; TD-T929-01, see
  `docs/wiki/README.md`), and the `api` scope that wiki pages need, renewed before it expires. The release job does
  not use it; its `git` and `apk` child processes also never see it.
- What the child-process filter does, exactly: `git` and `apk` get only allowlisted variable names
  (`PATH`, `HOME`, locale, temp directory, proxy and CA-bundle variables, and the few `GIT_*` names
  git needs), and no variable whose value contains the job token, `WIKI_TOKEN` or the token that was
  passed is handed to either of them. It does not hide the token from the script itself, from the
  runner's clone credential (on GitLab Runner 19.5.2 `.git/config` reaches it through a file in
  `$CI_PROJECT_DIR.tmp`, by source reading, T750) or from other jobs.
- Keep the manual fallback above (`glab release create ...`) until a real tag pipeline has confirmed
  the job token. If the `release` job fails with a 401 or 403 from the Releases API (for example
  because a job token permission or allowlist setting denies it), create the release with the
  fallback and report the status code in the release record.
- Not changed by T686 and not checked by any agent: the GitLab settings themselves (tag protection,
  the variable flags, the token's role and scope, the job token permissions) belong to the user.
- **(unverified)** Whether job tokens work in tag pipelines on protected tags in this GitLab
  instance, whether the Releases API accepts the job token here (the GitLab documentation says it
  does, read 2026-10-22), whether protected tags also restrict release create, update and delete,
  and whether `CI_JOB_TOKEN` is masked in job logs.

Two rules for the tag itself (TL-T761-12, TL-T819-03):

- **Do not move `main` between the tag and the end of `main-develop-drift-gate`.** That job's last
  line (`scripts/check-release-tag-tree.py`) compares the tag's tree with `origin/main`, so a merge
  into `main` in that window fails it. `develop` may move: the drift check beside it compares only
  the `README.md` markers.
- **The three tag jobs (`release-docs-gate`, `main-develop-drift-gate`, `release`) run only on the
  runner that carries the tag `release-gate`**, the dedicated project runner. That runner's
  `config.toml` lists the one image it allows (`allowed_images`), and the digest of
  `python:3.12-alpine` in `.gitlab-ci.yml` must equal that entry. If a release changes the digest,
  the user changes `allowed_images` to the new digest first; otherwise the three jobs fail closed
  and nothing is published. The step, and when a new digest needs it, are in
  `docs/wiki/mcp-pin-bump-checklist.md` § 3 ("Release-gate runner at every bump of the tag jobs'
  image"); do not repeat it here, and an agent does not change the runner.

**Runner prerequisite: the CA pin (T919, SEC-T756-02).** The tag jobs' own `git fetch` calls, and the
`release` job's Releases API calls (T921, SEC-T920-01), send the job token over TLS, so they trust only the CA file the release-gate runner provides as
`CI_SERVER_TLS_CA_FILE`. With `tls-ca-file` set in that runner's `[[runners]]` section of `config.toml`,
that file is the user's pin. Without it, the runner still provides a file, holding the chain of its own
connection to GitLab (`docs/artifacts/ca-check-t765-v1.md`; runner source read at v19.5.2, unverified at
19.5.3), and the pin then rests on the runner's own trust store. `main-develop-drift-gate` checks that variable before its fetches and
passes it to each as `http.sslCAInfo`, with `http.sslCAPath` set to an empty directory the job creates
(libcurl in the image is built with `/etc/ssl/certs` as its default CA path and would otherwise load the
image's whole store beside the file); `release` passes it to `scripts/publish-release.py` as
`--git-ca-file`, which refuses an empty value or anything but a regular, non-empty file before any git
or API call. Despite its name the argument pins both: the script builds its Releases API opener from that
file alone (an `ssl.SSLContext` that loads no default store and ignores `SSL_CERT_FILE`/`SSL_CERT_DIR`,
with hostname checking, `CERT_REQUIRED` and `VERIFY_X509_PARTIAL_CHAIN`, because the runner's file ends in
a cross-signed root; redirects stay refused) before its first git call. It also refuses `OPENSSL_CONF`
and `OPENSSL_CONF_INCLUDE` when either is set (even empty), naming the variable and never its value: an
OpenSSL configuration could set a verify store beside the file (T927, SEC-T922-01). **A tag pipeline on a runner that provides no CA file fails closed**: the drift gate stops at its
guard and `release` at the argument check, and nothing is published. The guard proves that the file
exists, not that `tls-ca-file` is set, so the user's check that `tls-ca-file` is set in the runner's
`config.toml` stays required. The fix is on the runner (set
`tls-ca-file`, `gitlab-runner verify`, restart), not in the pipeline: do not drop the guard, and do not
widen `scripts/run-allowlisted.py`'s allowlist to pass `GIT_SSL_*` or `CI_SERVER_TLS_CA_FILE` through.
No CI/CD variable named `CI_SERVER_TLS_CA_FILE` may exist at project, group or instance level: it would
replace the runner's file, and no test reads those settings.

**The other fetches and the runner's clone (T931, plan-212).** `unit-tests` and `main-develop-drift-check`
fetch the same way (SEC-T756-02): `mkdir /tmp/ca-path-empty`, then `sh scripts/check-git-ca-pin.sh`, then
`git -c http.sslCAInfo="${CI_SERVER_TLS_CA_FILE:?}" -c http.sslCAPath=/tmp/ca-path-empty fetch …`; the drift
gate runs the same check before its fetches. The check fails the job closed when the CA file is unset, empty
or not a regular, non-empty file, and when a URL-specific `http.<url>.sslCAInfo` or `sslCAPath` in any git
configuration would outrank the `-c` keys or holds another value (SEC-T920-04; it is given
`"${CI_PROJECT_URL}.git"`, never the clone URL, and prints no path, key or value). It also fails closed when
any of `GIT_SSL_CAINFO`, `GIT_SSL_CAPATH`, `GIT_SSL_NO_VERIFY`, `GIT_SSL_CERT`, `GIT_SSL_KEY` or
`GIT_SSL_CERT_PASSWORD_PROTECTED` is set, even empty (git reads them after its configuration), and when an
`http.sslVerify` or `http.<url>.sslVerify` in any scope is not `true` (T933, SEC-T932-01). It also fails closed
when `GIT_SSL_VERSION` or `GIT_SSL_CIPHER_LIST` is set, even empty, and when any `http.sslVersion`,
`http.sslCipherList` or URL-specific form of them exists in any scope, whatever its value (T979, SEC-T934-01;
the names are those of git-config(1), where an empty variable makes git ignore the key); it tests the variable's
name only and discards the keys' output. `scripts/publish-release.py`
makes the same URL-specific and `sslVerify` checks in Python before its fetches (T933, SEC-T920-04); it already
withholds `GIT_SSL_*` from git. Whether the `dind` runner
of `unit-tests` provides `CI_SERVER_TLS_CA_FILE` is proven only by its pipeline; if it does not, the job
fails and the fix is on that runner, not a fallback to the image's store. The runner's own clone, which
pins `http.<host>.sslCAInfo` to the same file itself, gets an empty `http.sslCAPath` from the `default:`
`hooks: pre_get_sources_script` (SEC-T920-03), so libcurl does not add its compiled-in CA directory; no
job may set its own `hooks` or `inherit`. The same hook's last line is one silent, fail-closed check (T979,
SEC-T932-03, the user's decision of 2026-12-08): the job stops before the clone unless git resolves
`http.sslCAInfo` for the token-free `"${CI_PROJECT_URL}.git"` to exactly `CI_SERVER_TLS_CA_FILE`, that file is
a regular, non-empty file, and neither `GIT_SSL_CAINFO` nor `GIT_SSL_CAPATH` is set (even empty). It prints nothing
and changes no trust. A runner whose clone is not pinned to its CA file this way, a shell executor included
(which writes the key to another file), fails every job there; the fix is on the runner.
`tests/functional/test_ci_hash_pins.py` pins these lines (the hook's lines also against an allowlist of shapes), the
exact `python:3.12-alpine` digest (SEC-T918-03; also for a registry-prefixed form, T933), the lines of the
branch jobs that name git with one of the network subcommands listed in `NETWORK_GIT_SUBCOMMANDS` (T933; T979 added
`fetch-pack`, `http-fetch`, `send-pack`, `http-push` and the dashed `git-fetch` form), and the sha256 of every `*.py` or `*.sh` file the pinned jobs call, in any directory, and
of `tests/fixtures/ca-chains/SHA256SUMS` (SEC-T918-01, -02): a change to one of those files fails that
test until its hash is updated there, and that update is reviewed by the Security Engineer. The network git and
script checks are tripwires over closed sets, not proofs (SEC-T934-02). The git check does not match a git alias
defined outside the line, a split, quoted or computed word (`g''it fetch`, `"$G" fetch`, `eval`), git plumbing or
helpers outside the list (`upload-pack`, `remote-https`), a lazy fetch from a promisor remote, or another program that
reaches the network (`curl`, `wget`, Python). The script check sees only `*.py` and `*.sh` paths, so not a
`python -m` module, a `.js` or `.mjs` file, or the tests that `tests/run.py` discovers. In the three tag jobs every
line is pinned exactly anyway. In the branch jobs only the fetch lines are, so a form outside these sets passes there,
and review of `.gitlab-ci.yml` is the control.

**`wiki-sync` trusts the same kind of file (T927, TD-T923-02).** The `wiki-sync` job sends `WIKI_TOKEN`
in `PRIVATE-TOKEN`, so it runs `python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}" --expected-host gitlab.com`.
The script makes the same checks as `publish-release.py` (a regular, non-empty file given by an absolute
path; `OPENSSL_CONF` and `OPENSSL_CONF_INCLUDE` refused; `CI_API_V4_URL` and `CI_PROJECT_ID` checked by
`validate_api_target`, with the host pinned, SEC-T928-01) before its first API call, and
builds its opener from that file alone, with redirects and plain `http://` refused; without the option it reads `CI_SERVER_TLS_CA_FILE` itself.
The host pin is the literal `gitlab.com` in both token jobs, `wiki-sync` and `release` (SEC-T928-05, the user's
choice of 2026-12-06), so no CI/CD variable chooses the host that receives a token; moving the project to another
GitLab host needs those two job lines and their pins in `tests/functional/test_ci_hash_pins.py` changed. Without
`--expected-host` the scripts still fall back to `CI_SERVER_HOST` (and refuse to run in CI with neither), for a
manual run.
The code is duplicated, not shared, because `publish-release.py` runs under `python3 -I` and imports
nothing from `scripts/`; `tests/functional/test_sync_wiki_ca.py` keeps the two equivalent. `wiki-sync`
has no `tags:`, so it runs on the `docker` runner, not on the release-gate runner, and whether that
runner provides `CI_SERVER_TLS_CA_FILE` is not proven by a test. A missing file fails the job visibly
and, since TD-T929-01 (b) (the job has no `allow_failure`), turns the `develop` push pipeline red; it never
falls back to the image's store. The fix is then on that runner, by the user, not in the pipeline. Any
other failed sync (a page answered HTTP 401 or 403, or a GitLab wiki outage) turns that pipeline red too;
merge request pipelines do not run the job. An unset `WIKI_TOKEN` is still a skip that exits 0.

- [ ] Runtime proof (T927, the first `wiki-sync` run on `develop` after the merge): the job passed and
      the log shows the pages `[updated]` or `[created]`. That proves that the `docker` runner provides a CA
      file that verifies the GitLab host. If it failed with `ERROR: invalid --ca-file` or
      `--ca-file or CI_SERVER_TLS_CA_FILE is required`, that runner provides no file: report it to the
      user (a runner change is theirs), and do not edit the job to fall back to the image's store.

First-tag rehearsal checklist (the user runs it on the first real tag pipeline):

- [ ] The `release` job succeeded, or failed with a status code you wrote down (then use the fallback).
- [ ] Search the whole job log of the `release` job and of `release-docs-gate` for the job token value
      (it is not printed by the script, and masking of `CI_JOB_TOKEN` in job logs is unverified).
- [ ] The GitLab Release shows the text of `docs/releases/vX.Y.Z.md`.
- [ ] `git fetch` in the `release` job worked with the allowlisted environment (the runner's clone
      credential is reached through `.git/config`); if it did not, report the log line, do not widen the
      allowlist to the job token.
      Note (TL-T761-11): on a runner with `FF_GIT_URLS_WITHOUT_TOKENS` on, this fetch has no credential,
      because the runner's helper reads `CI_JOB_TOKEN` and `release` withholds it. It works while the project
      is public and fails closed if it is not. The rule above is right: do not widen the allowlist; report
      the flag and re-open A-21 (`docs/wiki/mcp-pin-bump-checklist.md` § 3).
- [ ] `release-docs-gate` ran `rm -rf .git "${CI_PROJECT_DIR}.tmp"`, pip and the gate through
      `scripts/run-allowlisted.py`, and the runner's later stages survived the removal.
- [ ] `main-develop-drift-gate` ran `apk`, both fetches and both scripts through
      `scripts/run-allowlisted.py`, and the fetches worked with `--keep CI_JOB_TOKEN`. If a fetch failed,
      report the log line.
- [ ] T884 (SEC-T768-04): `main-develop-drift-gate` ran the CA-chain check before its fetches, and each
      store run ended in `RESULT: PASS` (four runs, as in `ca-chain-check-python`); `--ca-release` passed in all
      three tag jobs.
- [ ] T884 (SEC-T751-01): `main-develop-drift-gate` ran `rm -rf "${CI_PROJECT_DIR}.tmp"` after the second
      fetch, and both scripts after it passed (local git needs nothing in that directory).
- [ ] T919 (SEC-T756-02): `main-develop-drift-gate` passed its CA guard (`test -f ... || { ...; exit 1; }`)
      and `mkdir /tmp/ca-path-empty`, and both fetches, which carry `-c http.sslCAInfo=... -c
      http.sslCAPath=/tmp/ca-path-empty`, worked; the `release` job's fetch and its Releases API calls (T921) worked with `--git-ca-file`.
      This is the runtime proof that the runner's CA file alone verifies the GitLab host; it does not
      show that the file came from `tls-ca-file` (without it the runner provides the chain of its own
      connection). If the guard or the argument check failed, the runner provided no CA file: fix the
      runner, report it, and do not edit the pipeline. Write down that `tls-ca-file` is set in the
      release-gate runner's `config.toml` (user check, not proven by the guard) and that no CI/CD variable
      named `CI_SERVER_TLS_CA_FILE` exists at project, group or instance level.
- [ ] T884 (SEC-T751-07): pip and the three gate scripts ran as `python3 -I`, and the version check
      inside `scripts/verify-release-docs.py` reported no import error.
- [ ] SEC-T751-05: the job log of `release-docs-gate` shows the clone in `CI_PROJECT_DIR` as GitLab sets
      it (the checkout lines of the log name that path, and `GIT_STRATEGY` is
      `clone`). No CI/CD variable named `GIT_STRATEGY` or `CI_PROJECT_DIR` may exist at project, group or
      instance level: such a variable outranks the job's own `variables`, and no test reads those settings.
      Check the three settings pages and write down that none holds either name.

### Drift detection

`main` and `develop` are checked for content drift on every release and on every push to
`develop`, using `scripts/check-main-develop-drift.py`. The check compares the
`Latest release: vX.Y.Z` marker in `README.md` on each branch and counts how many tagged
releases separate them.

- **Grace window:** `main` may lag `develop` by up to 1 release. In the order of "Cutting a
  release" both branches carry the release before the tag, so the window is a tolerance, not a
  step. `main` ahead of `develop` is always a failure. **The duty is yours, not the gate's:**
  merge `release/vX.Y.Z` to `develop` and to `main` before you push the tag. A tag pushed while
  `main` is exactly one release behind still passes the gate (the grace window is unchanged);
  the gate prints a `NOTE` line in that case, and you check that line in the tag pipeline.
- **An offline run proves nothing:** the check compares the `Latest release` marker on the two
  refs it is given. Without `git fetch origin main develop` first (or with the same ref twice) it
  reports `releases_behind=0` and passes without having seen the real `main`.
- **Blocking gate (`main-develop-drift-gate`, `release` stage):** runs on every tag push. If
  `main` is already more than 1 release behind at the moment a new release is tagged, this job
  fails and blocks the `release` job (CHANGELOG + GitLab Release publish) until the outstanding
  `release/vX.Y.Z → main` MR is merged.
- **Tag tree check (same job, T685):** after the marker check the job runs
  `python3 scripts/check-release-tag-tree.py --tag vX.Y.Z --main-ref origin/main`. The tag's commit
  must have the same tree (the same files, byte for byte) as `origin/main`; this is the check that
  "the release is on `main` before the tag" actually holds, and it has no grace window. It compares
  tree ids, not commit ancestry, because GitLab's API merge makes a new commit with the same tree,
  so the tag commit is not an ancestor of `main` even for a correct release; it works in the
  depth-1 clone of the tag job. It fails when `main` was not fetched (an offline run proves nothing),
  when the tag was pushed before the `main` merge, and on a re-run of the tag pipeline after `main`
  has moved on (see "Moving or deleting a pushed tag (retag)" below). Run it locally the same way after
  `git fetch origin main` and with the tags fetched.
- **Informational check (`main-develop-drift-check`, `verify` stage):** runs on every push to
  `develop`, non-blocking (`allow_failure: true`), for earlier visibility between releases.

**If the gate fails:** the job output lists exactly which release tags are missing from `main`.
Resolve it the normal way — branch `release/vX.Y.Z` from `develop` for the oldest missing
release, open an MR to `main` per the "Cutting a release" steps above, get it merged, then retry
the tag push (or re-run the pipeline once `main` is caught up).

See `docs/tasks/task-T331.md` for the incident this gate was built to prevent, and
`docs/plans/plan-019-main-develop-drift-detection.md` for the full design rationale (why content
comparison instead of `git merge-base --is-ancestor`, why a 1-release grace window, why a
blocking release-time gate instead of a scheduled pipeline).

### Post-merge squash verification

GitLab's `/merge` API has twice (`docs/tasks/task-T331.md`, `docs/tasks/task-T339.md`) squashed a
`release/vX.Y.Z → main` merge despite an explicit `squash: false` override passed in the request
body, on this project's `squash_option: default_on` setting. When that happens, `main`'s new merge
commit gets GitLab's own `squash_commit_sha` as its second parent instead of the release branch's
real tip — content-identical, but not a genuine ancestor of it — which corrupts
`git merge-base(main, develop)` for the *next* sync and can resurface stale conflicts that were
never actually there (exactly what happened in `docs/tasks/task-T339.md`, discovered a full release
cycle later). `docs/tasks/task-T340.md` § Findings independently confirmed the mechanism: this is
GitLab's documented squash-then-merge behavior, not a bug, but the `squash: false` override
demonstrably does not reliably take effect on this project.

**When to run it:** immediately after every `release/vX.Y.Z → main` merge (step 6 above), before
considering the sync complete:

```bash
python3 scripts/verify-main-sync-merge.py <mr_iid>
```

It fetches the just-merged MR's own record (`GET projects/:id/merge_requests/:iid`) and asserts
`squash == false` and `squash_commit_sha == null` — the two fields GitLab itself uses to report
that a squash occurred.

**What a failure means:** GitLab squashed the merge despite the override. The merge has already
happened — this check cannot prevent it, only catch it immediately instead of a release cycle
later. See `docs/tasks/task-T340.md` § Findings §2–3 for why this can happen even with an explicit
`squash: false` in the request.

**Recovery procedure:** `main` is push-protected (`push_access_levels: ['No one']`, identical to
`develop` — confirmed via `glab api projects/:id/protected_branches/main`, see
`docs/tasks/task-T348.md` § Outcome, Step 6), so a direct `git push` to `main` **cannot work**.
Instead, open a small "ancestry restore" follow-up MR so the *next* sync's `merge-base` resolves
correctly — a no-op commit on `main` with the true source-branch tip as an explicit second parent:

```bash
git fetch origin
git checkout -b chore/restore-ancestry-vX.Y.Z origin/main
git merge --no-ff <true-source-branch-tip-sha> -s ours -m "chore(release): restore true ancestry after GitLab squash"
git diff origin/main HEAD                                                    # must be empty
git merge-base --is-ancestor <true-source-branch-tip-sha> HEAD && echo ok    # must exit 0
git push -u origin chore/restore-ancestry-vX.Y.Z
```

Open an MR `chore/restore-ancestry-vX.Y.Z → main` and merge it using the same PUT-first sequence
documented in "Cutting a release" step 6 above, then re-run
`python3 scripts/verify-main-sync-merge.py <mr_iid>` against that MR too.

(`docs/tasks/task-T340.md` § Findings §4, option 1, for the original rationale;
`docs/tasks/task-T348.md` § Outcome, Step 6 for the exact branch+MR sequence that worked in
production, adapted here from that incident's actual commands.) This is deliberately the cheapest
remediation — bypassing the `/merge` API via direct push is not possible on this project's branch
protection, and disabling `squash_option` project-wide is a heavier option deferred until this one
is shown insufficient on a real sync.

### Hotfixes

1. Branch from `main`: `hotfix/vX.Y.Z+1`
2. Fix, test; bump the `Latest release:` marker and write `docs/releases/vX.Y.Z+1.md`
3. MR to `develop` first, then MR to `main`, merged as in "Cutting a release" step 6
4. Tag `vX.Y.Z+1` as in step 7 (the same gates run: `main` must not be ahead of `develop`)

If a `release/*` branch is open at the same time, also follow "Hotfix during an open release" below.

### Hotfix during an open release

Sometimes a hotfix must ship from `main` while a `release/vX.Y.Z` branch is still open. Below,
`vH` is the hotfix version (the patch after the release that `main` carries now).

1. **Do not interleave the merges.** Finish the hotfix completely (its two MRs and its tag,
   "Hotfixes" steps 1 to 4) before step 5 of "Cutting a release", or start it after step 7.
   Between the two step 6 merges, `develop` carries the marker `Latest release: vX.Y.Z`, but the
   tag `vX.Y.Z` does not exist yet. The drift gate fails when a marker names a tag that does not
   exist, and it fails when the marker on `main` sorts after the one on `develop`.
2. **Bring the hotfix into the release branch.** After the hotfix tag, merge `origin/main` into
   `release/vX.Y.Z`. Both branches changed the `Latest release:` marker line, so expect a conflict
   in `README.md`, `docs/wiki/README.md` and `docs/wiki/home.md`. Keep `vX.Y.Z`. Then run step 4
   again, in the virtual environment that holds step 4's install of `markdown-it-py`:
   ```bash
   git fetch origin
   git checkout release/vX.Y.Z
   git merge origin/main        # on a marker conflict, keep vX.Y.Z
   python3 scripts/verify-release-docs.py --tag vX.Y.Z
   git push origin release/vX.Y.Z
   ```
3. **Continue with steps 5 to 7 unchanged.** The release branch tip now contains the hotfix. After
   step 6 it has the same tree as `origin/main`, so the step 7 checks and the tag tree check pass.
4. **If the release branch did not take the hotfix:** after step 6, `main` holds the hotfix and the
   release, but the release branch tip (`origin/main^2`) does not hold the hotfix. Step 7's
   `git diff --exit-code "$sha" origin/main` is then not empty, and `check-release-tag-tree.py`
   fails for a tag on that commit. Do not tag `origin/main^2` in this case. The T685 security review
   (`docs/artifacts/security-review-t685-supply-chain-residuals-v1.md`, SEC-T685-03) suggests
   tagging the `main` merge commit instead; its tree equals `origin/main`, but it is not an
   ancestor of `origin/develop`, so step 7's ancestry check fails for it. This case is **not
   ruled**: stop and ask the user before you tag any commit other than the release branch tip.
5. **The hotfix tag pipeline cannot be re-run** after the release reached `main`: the tag tree
   check then fails by design (see "Moving or deleting a pushed tag (retag)").

### Pre-release tags

The tag rule accepts a pre-release suffix. The jobs `release-docs-gate`, `main-develop-drift-gate`
and `release` run on tags that match `^v[0-9]+\.[0-9]+\.[0-9]+(-[A-Za-z0-9.-]+)?$`, and
`check-release-tag-tree.py` and `publish-release.py` check the tag name against the same pattern.

- Accepted: `vX.Y.Z-rc.1`, `vX.Y.Z-beta.2` (letters, digits, dots and hyphens after one `-`).
- Refused: a build suffix (`vX.Y.Z+build.1`), a short version (`vX.Y`), a name without the
  leading `v`. A refused name starts no release job, and both scripts fail on it.

A pre-release tag goes through the same steps 1 to 8 as a release, with the full tag name in place
of `vX.Y.Z`. There is no lighter path:

- **Docs gate:** `docs/releases/vX.Y.Z-rc.N.md` must exist. The marker
  `Latest release: vX.Y.Z-rc.N` must be in `README.md`, `docs/wiki/README.md`, `docs/wiki/home.md`
  and in that release document. Install `markdown-it-py` as in step 4, then run
  `python3 scripts/verify-release-docs.py --tag vX.Y.Z-rc.N`.
  A migration pointer in `install.sh` to a release document newer than the tag fails the gate;
  `--allow-newer-pointers` turns that into a note and is only for checking a past tag on a later
  tree (the CI job does not pass it).
- **Tag tree check:** a pre-release tag must have the same tree as `origin/main`, like every
  release tag. So the pre-release content is merged to `develop` and to `main` before the tag
  (steps 5 and 6), and `main` then says `Latest release: vX.Y.Z-rc.N`.
- **Drift gate:** the markers on `main` and on `develop` must each name an existing tag. The gate
  sorts a pre-release before its final release, and it counts each pre-release tag as one release
  in the grace window.
- **Release job:** it creates the GitLab Release for a pre-release tag with the same request as for
  a release (name, tag, description, ref). It sets no pre-release flag. **(unverified)** How GitLab
  shows such a release, and whether the GitLab UI then treats it as the latest release.

Check these points by hand:

- **Marker of the final release.** Before the final tag, change every marker from
  `vX.Y.Z-rc.N` to `vX.Y.Z`. The docs gate matches the marker as a whole token, so a leftover
  `Latest release: vX.Y.Z-rc.N` fails the gate for the tag `vX.Y.Z` (T715).
- **Changelog range.** The release job sorts the tags itself, with a pre-release before its final
  release (as the drift gate does), so the first release after `vX.Y.Z` lists the commits since
  `vX.Y.Z`, not since the last `vX.Y.Z-rc.N` (T716). Check the "Commits since" line of the
  `CHANGELOG.md` artifact all the same.
- **Branch.** No branch name is ruled for a pre-release. The step 6 `main` MR deletes the release
  branch, so each further pre-release needs a new branch and two new MRs. **(unverified)** Whether a
  pre-release tag was ever cut in this repository (the tag list was not checked).

### Moving or deleting a pushed tag (retag)

Moving or deleting a tag that is already on `origin` is a **destructive operation**. It needs the
user's explicit approval, given in the current session, before anyone runs it; treat it like the
destructive operations in the security guidelines (Agent Safety Guards). By policy the top-level
session creates release tags with the user's approval (`AGENTS.md`, MCP Servers); no subagent
deletes, moves or re-creates a tag. Anyone who already fetched the old tag keeps it: a plain
`git fetch` does not replace an existing local tag (the CI jobs fetch tags with `--force`).

**When a retag is the fix:** the tag is on the wrong commit. For example, it was pushed before the
step 6 `main` merge, or on a commit whose tree differs from `origin/main`. The
`main-develop-drift-gate` job then fails at `check-release-tag-tree.py`, and the `release` job does
not run (it needs both gate jobs), so no GitLab Release is created.

**When a retag is not the fix:** the tag is right, but `main` has moved on (a hotfix, the next
release), and a re-run of the tag pipeline now fails the tag tree check. This is by design: the
check states that the tag matched `main` when the pipeline ran. No commit holds both the release
content and the current `main`, so moving the tag would change what the release contains. Do not
move the tag; how to release in this case is **not ruled**, ask the user. If only the GitLab Release is missing, the manual fallback above
(`glab release create ... -F docs/releases/vX.Y.Z.md`) creates it from the existing tag.

**Procedure** (only after the user's approval):

```bash
git fetch origin
sha=RIGHT_COMMIT_SHA                 # for a release: the release branch tip, as in step 7
git merge-base --is-ancestor "$sha" origin/develop && git merge-base --is-ancestor "$sha" origin/main
git diff --exit-code "$sha" origin/main
git push origin --delete refs/tags/vX.Y.Z    # destructive: needs the user's approval
git tag -d vX.Y.Z
git tag -a vX.Y.Z -m "Release vX.Y.Z" "$sha"
git push origin vX.Y.Z
```

- The new tag push starts a new tag pipeline, and all three release-stage jobs run again.
- If a GitLab Release for the tag still exists, `publish-release.py` updates it: it reads the
  release first and sends a `PUT` when one exists, otherwise a `POST`.
- Record the old commit, the new commit, the reason and the user's approval in the release record.
- **(unverified)** Whether GitLab accepts a push that deletes a protected `v*` tag, or requires the
  Maintainer role and the UI or the Tags API for it; and whether deleting a tag also deletes its
  GitLab Release.

### What goes in the changelog

Determined by your commit type (see Commit messages above):

| Commit type | Changelog group |
|---|---|
| `feat` | Features |
| `fix` | Bug Fixes |
| `perf` | Performance |
| `refactor` | Refactor |
| `docs` | Documentation |
| `test` | Tests |
| `ci` | CI |
| `chore(deps)` | Dependencies |
| `chore` (other) | Chores |
| `revert` | Reverts |
| Any commit body containing `BREAKING CHANGE:` | Breaking Changes |

Configure groups in [`cliff.toml`](cliff.toml).

## Questions?

Open a discussion issue or check the [project Wiki](https://gitlab.com/em-age/emage.code/-/wikis/home).
