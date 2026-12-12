# GitLab MCP 3.1.2: pin checks and named-tool review (T976)

**Created:** 2026-12-12 by the devops-engineer (T976, batch AD)
**Based on:**
- `docs/plans/plan-234-batch-ad-image-and-pin-bumps.md` (Task Decomposition item 1, Addendum 1: the user's choice "3.1.2 (Recommended)")
- `docs/artifacts/security-review-t973-t963-findings-v1.md` (SEC-T973-01)
- `docs/wiki/mcp-pin-bump-checklist.md` § 1 (steps 1 to 3, 5)
- `tests/functional/test_mcp_package_pins.py` (`EXPECTED_GITLAB_GRANTS`, `GITLAB_EXPECTED_WRITES`) at `c2281733`

**Scope:** the bump of `@zereight/mcp-gitlab` from 2.2.5 to 3.1.2 in `implementation/knowledge/mcp/servers.yaml`. Nothing was run against GitLab: both tarballs were fetched with `npm pack --ignore-scripts` into a scratch directory and read as text. No agent source changed: every grant is a named tool, so the role lists are the same files as before.

## 1. Pin checks

| Check | Result |
|---|---|
| Publication time (`npm view @zereight/mcp-gitlab@3.1.2 time`) | 2026-12-03T13:47:16Z; `audit-mcp-pins.py age` on 2026-12-12: 8 days, ok (rule: at least 7, SEC-T860-01) |
| Provenance | `dist.attestations.provenance` SLSA provenance v1 (`audit-mcp-pins.py provenance`: "provenance yes; latest 3.1.2: provenance yes") |
| Tarball integrity | sha512 of the packed `zereight-mcp-gitlab-3.1.2.tgz` equals the registry's `dist.integrity` |
| Audit before (2.2.5), `audit --audit-level low` | exit 1: one moderate finding, GHSA-5xhm-p3jx-2fmc (`>=2.2.5 <=2.3.6`) |
| Audit after (3.1.2), `audit --audit-level low` | exit 0, "no known vulnerabilities" |
| Audit after, `audit --audit-level low --signatures` | exit 0; 195 packages with verified registry signatures, 42 with verified attestations |
| Extra review (single maintainer) | maintainer unchanged (`zereight`); no `preinstall`, `install` or `postinstall` script (`prepare` runs only for a git install, not for a registry tarball); unpacked size 1,505,150 to 1,908,626 bytes (+27 %, a major version); dependencies: `re2js` 2.10.0 added (exact pin; one maintainer, SLSA provenance v1, published 2026-11-10), `undici` `^6.28.0` to `^6.29.1`, nothing removed; `engines.node` `>=20.0.0` |
| New process, network or file access in `build/` (imports of `child_process`, `net`, `http`, `worker_threads`) | `child_process` only in `oauth.js` (opening a browser, as in 2.2.5); 2.2.5's `utils/version-check.js`, which also imported it, is gone. New `node:net` imports take only `isIP` (redirect and cookie checks), `node:http` adds `STATUS_CODES`, and `node:worker_threads` runs the regular-expression search of the job-log tools, which no agent holds. 3.1.2 also withholds credentials and request bodies on a redirect to an untrusted host (`utils/safe-redirect-fetch.js`) |

## 2. Registry

`build/tools/registry.js`, every `name: "<tool>"`, sorted and de-duplicated: 275 names in 2.2.5, **291 in 3.1.2**. No name was removed. Added (16): `create_group_iteration`, `create_group_iteration_cadence`, `delete_group_iteration`, `delete_group_iteration_cadence`, `get_group_iteration`, `help`, `list_group_iteration_cadences`, `list_issue_label_events`, `list_issue_state_events`, `list_project_iterations`, `rebase_merge_request`, `reorder_issue`, `update_file_patch`, `update_group_iteration`, `update_group_iteration_cadence`, `update_protected_branch`. None is granted to any agent. `tests/_baselines/gitlab-mcp-tool-names.json` is regenerated from the 3.1.2 tarball.

## 3. Named-tool review per role

Method, for each of the 44 distinct granted names, 2.2.5 against 3.1.2:
1. the name exists in the registry;
2. the registry description and the input schema name are the same (3.1.2 wraps every schema in `lazyJSONSchema` instead of `toJSONSchema`, same schema object; three descriptions are reworded without a change of meaning: `get_issue`, `update_issue`, `discover_tools`);
3. the handler's GitLab HTTP methods are the same (the `case "<tool>"` block and the functions it calls; labels, milestones, tags and releases moved from `build/index.js` to `build/tools/{labels,milestones,tags,releases}.js` and were read there);
4. the toolset the tool belongs to is the same (`TOOLSET_DEFINITIONS`), so `discover_tools` still reaches it.

| Role | Tools | Result | Writes (HTTP method) |
|---|---|---|---|
| scrum-master | 24 | all exist; same meaning | `create_issue`, `create_issue_link`, `create_issue_note`, `create_label`, `create_milestone` (POST); `update_issue`, `update_label`, `edit_milestone` (PUT). Everything else GET |
| qa-engineer | 19 | all exist; same meaning | `create_issue`, `create_issue_note` (POST). Everything else GET; no job-output tool |
| orchestrator | 16 | all exist; same meaning | `create_merge_request` (POST). Everything else GET |
| poc-orchestrator | 8 | all exist; same meaning | `create_merge_request` (POST). Everything else GET |
| devops-engineer | 11 | all exist; same meaning | none; `validate_ci_lint` POSTs YAML to the lint endpoint and changes nothing, `validate_project_ci_lint` is a GET |
| release-manager | 17 | all exist; same meaning | `create_merge_request` (POST). `list_tags`, `get_tag`, `list_releases`, `get_release` are GETs |
| poc-devops-engineer | 6 | all exist; same meaning | none (the two CI lint tools as above) |

`discover_tools` (all seven): still answered inside the server without a GitLab call; it lists or activates a toolset for the session, and it refuses the explicit-only `api` toolset, so it cannot register `gitlab_api_request`.

Result: **no role holds a tool that merges, approves, pushes, writes files, deletes, creates a branch, tag or release, or triggers, retries or cancels a pipeline; no role gains a tool; the writes are exactly `GITLAB_EXPECTED_WRITES`.** `tests/functional/test_mcp_grant_pins.py` classifies the 291 names by verb and confirms that `GITLAB_FORBIDDEN_NAME` covers every mutating tool outside the pinned writes, the 16 new ones included.

## 4. The generated entry under 3.1.2

| Key the entry sets | 3.1.2 |
|---|---|
| `GITLAB_PERSONAL_ACCESS_TOKEN`, `GITLAB_PERSONAL_ACCESS_TOKEN_FILE` | read once at start; `build/config-personal-access-token.js` is byte-identical to 2.2.5's `build/personal-access-token.js` (a non-empty inline token wins and the file is ignored with a warning; a set but empty file is an error), so `scripts/check-gitlab-token.py` still reads the token the same way |
| `GITLAB_API_URL` | still read |
| `GITLAB_PERMISSION_MODE: modify` | valid (`readonly`, `modify`, `full`; any other value stops the server); `modify` hides the delete and teardown tools |

The five settings that 3.0.0 removed (`GITLAB_READ_ONLY_MODE`, `GITLAB_ALLOWED_GROUPS`, `USE_GITLAB_WIKI`, `USE_MILESTONE`, `USE_PIPELINE`) are not set by the generated entry. When one of them is active in a user's own entry, the server does not start (`build/removed-config.js`). This is a migration item for the next release document; the replacements are in `implementation/PREREQUISITES.md`, "Server-side limits".

## 5. Limits

- Read from the package text, not observed in a run: no tool was called and no server was started.
- The README statements that `PREREQUISITES.md` cites are from the README in the 3.1.2 tarball, not from the GitHub main branch.
