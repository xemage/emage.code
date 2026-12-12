# plan-234 — Batch AD: CI image and GitLab MCP pin bumps

**Created:** 2026-12-12
**Based on:**
- `docs/artifacts/tracked-debt-register-v46.md` (§ 3 rows SEC-T973-01 to -03, § 5 rows AD and Y, § 6.2 items 19, 35, 50);
- `docs/artifacts/security-review-t973-t963-findings-v1.md` (SEC-T973-01 to -03, remediations);
- `docs/artifacts/security-review-t904-batch-y-v1.md` (SEC-T904-01);
- `docs/artifacts/release-next-audit-v2.md` § 10 (TL-T962-01);
- `docs/wiki/mcp-pin-bump-checklist.md` (§ 1 minimum release age, § 3 image bumps, release-gate runner rule).

**Scopes:** `T976`, `T977`, `T978`; a root refresh afterwards (its own approval).

## User request (2026-12-12, verbatim)

> AD go

## Upstream facts (read by the orchestrator on 2026-12-12; the agents re-read them)

- **`@zereight/mcp-gitlab`** (pinned 2.2.5): npm `latest` is **3.1.2** (published 2026-12-03, 9 days old). The 2.x line ends at **2.3.31** (2026-11-21, 21 days old). Both pass the 7-day minimum age (SEC-T860-01) and both contain the GHSA-5xhm-p3jx-2fmc fix (2.3.7).
  - **3.1.2** also carries a security fix that 2.3.31 lacks: "Withhold credentials and request bodies when GitLab requests are redirected to untrusted hosts". 3.1.1 masks snippet tools under the managed policy.
  - **3.0.0 removed** `GITLAB_READ_ONLY_MODE`, `GITLAB_ALLOWED_GROUPS`, `USE_GITLAB_WIKI`, `USE_MILESTONE`, `USE_PIPELINE` and their flags: "An active removed setting stops the server from starting". The generated entry sets none of them (it sets `GITLAB_PERMISSION_MODE=modify`), but `implementation/PREREQUISITES.md` (lines 193 to 203) documents `GITLAB_READ_ONLY_MODE` as an operator control. A user who added one to their own entry gets a server that does not start: a migration item for the next release document.
  - 3.0.0 adds `update_file_patch`; 3.1.0 adds an optional line range to `get_file_contents`. The tool count is 291.
- **`node:24-alpine`**: the tags `24.24.0-alpine3.24` and `24.24.0-alpine` exist (24-alpine last updated 2026-12-09).
- **Alpine 3.24 main** (APKINDEX): `nodejs` 24.24.0-r0, `libssl3` 3.5.10-r0. Alpine 3.25 ships `nodejs` 26.15.0 (not 24), so `unit-tests` stays on Alpine 3.24.
- **`python:3.12-alpine`**: the tag jobs' image. Moving its digest requires **the user** to change `allowed_images` on the release-gate runner before the next tag, or the three tag jobs fail closed (checklist § 3, T810). An agent does not touch the runner.

## Decision for the user (asked with the approval)

Which `@zereight/mcp-gitlab` version to pin: **3.1.2** (recommended: the newest release, with the redirect credential fix; 2.x gets no more releases; costs a migration note for the five removed settings) or **2.3.31** (the last 2.x release; no removed settings; lacks the redirect fix).

## Task Decomposition

1. **T976** (devops-engineer), worktree `../worktrees/agent-devops-engineer-T976`, branch `agent/devops-engineer/T976`:
   - **SEC-T973-01:** pin `@zereight/mcp-gitlab` to the chosen version in the source (`implementation/`), following `docs/wiki/mcp-pin-bump-checklist.md` (age, provenance, `npm audit` before and after, the row in its log table). **Named-tool review:** every named GitLab tool of the seven roles (scrum-master, qa-engineer, orchestrator, poc-orchestrator, devops-engineer, release-manager, poc-devops-engineer) exists in the new version with the same name and meaning, none of them merges, pushes, deletes, tags or releases, and no role gains a tool; record the result. Update the `PREREQUISITES.md` citation and the operator-control text (for 3.x: the five removed settings stop the server).
   - **SEC-T973-02 / -03:** `node:24-alpine` digest to Node 24.24.0 on Alpine 3.24 (OpenSSL 3.5.10); `python:3.12-alpine` digest to one whose Alpine base ships `libssl3` 3.5.10; `unit-tests` `nodejs` to 24.24.x; `DRIFT_GATE_APK` and the CA-chain jobs as needed; the `.gitlab-ci.yml` header and `ci_images_reviewed_on`; `PREREQUISITES.md` Node floors raised (with SEC-T784-01's line). Registry API only, no `docker` (checklist § 3).
   - Regenerate the mirrors and the registry; the suite and the drift gates pass; declare the root drift.
2. **T977** (technical-writer), from T976's tip: **SEC-T904-01** (the checklist's `docker run` line; before or with the image bump), **TL-T962-01** (the `BRAVE_MCP_ENABLED_TOOLS` refusal in `implementation/PREREQUISITES.md`), and the wiki pages that name the GitLab server version or its settings. The orchestrator commits, regenerates and tests (the writer has no shell).
3. **T978** (security-engineer): review of the MR: the pin and its checks, the named-tool review, both digests and package pins, the CA-chain jobs on the MR pipeline (item 35), the pin age (item 50), SEC-T904-01, TL-T962-01. Verdict before the merge.
4. **Root refresh** after the merge: its own question to the user, at that moment.

## Constraints

- No `docker`; registry and npm metadata only.
- Nobody changes the runner, its host, CI variables or project settings. The `allowed_images` change is a user action, listed in the Outcome and in the next register.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.
- Subagents do not push or merge.

## Approval

- [ ] Approved by the user

## Addendum 1 — approval and version (2026-12-12)

The user's answers, verbatim, to the two questions asked after `15b30dbe` was pushed:

- Plan approval: "Approve (Recommended)" (the options were "Approve (Recommended)", "Approve, but skip the python image", "Not now").
- GitLab pin: "3.1.2 (Recommended)" (the options were "3.1.2 (Recommended)" and "2.3.31").

So T976 pins `@zereight/mcp-gitlab@3.1.2` and bumps both images. The approval checkbox above is left for the user; this addendum records the words.

## Addendum 2 — T976 result and the root refresh (2026-12-12)

- **T976** (devops-engineer): `99364576` (GitLab pin 3.1.2, named-tool review `docs/artifacts/gitlab-mcp-3-1-2-named-tool-review-v1.md`: all 44 granted names unchanged in meaning, no role gains a tool, the registry grows from 275 to 291) and `0078b517` (`node:24-alpine3.24@sha256:0a86784c…`, Node 24.24.0; `unit-tests` `nodejs~=24.24`; `ci_images_reviewed_on: 2026-12-12`). The orchestrator re-read the node digest from the registry (both `24.24.0-alpine3.24` and `24-alpine3.24` resolve to it).
- **SEC-T973-03 only partly met:** no Alpine 3.24 image with `libssl3` 3.5.10 exists yet; the python pin did not move, so **no `allowed_images` change is needed** on the release-gate runner. Jobs that `apk add 'openssl~=3.5'` get 3.5.10. Waits for an upstream Alpine 3.24 rebuild (deadline 2027-03-19) or a move to Alpine 3.25.
- **Suite:** 3100 tests, 2 failures, both the `agents-root` subtests of `test_mcp_grant_pins` (the root `AGENTS.md`, a derived file, still says 275 tools).
- **The user's answer, verbatim**, to "How should I get to a green merge?" (options: "Refresh the root in this MR (Recommended)", "Temporary drift-gated exemption", "Hold"): "Refresh the root in this MR (Recommended)".
- So the orchestrator runs `bash scripts/install.sh --target <T976 worktree> --platform all --projections-only` in this worktree, checks that only the declared drift paths change, empties the drift baseline, and commits the result to this MR.

## Addendum 3 — T977, T978 and the merge conditions (2026-12-12)

- **T977** (technical-writer), committed by the orchestrator as `cef0898c`: SEC-T904-01 (the printed command is `env -u DOCKER_HOST docker --context <local context> run …`, with `docker context inspect` as the check), TL-T962-01 (the `BRAVE_MCP_ENABLED_TOOLS` refusal in `PREREQUISITES.md`, Core, `BRAVE_API_KEY`; the stale Brave pin line 2.1.5 corrected to 2.2.0), the wiki names 3.1.2 and the five removed settings. The orchestrator's sweep `grep -rnE "mcp-gitlab@2|2\.2\.5|275 tools|README on main"` over `docs/wiki/`, `implementation/*.md`, `AGENTS.md`, `README.md` finds only a dated log row. Regeneration and both drift checks pass; `--print-drift` is `[]`.
- **T978** (security-engineer): `docs/artifacts/security-review-t978-batch-ad-v1.md`, **CONDITIONAL_PASS**. SEC-T973-01 fixed; SEC-T973-02 fixed subject to C2; SEC-T973-03 partly fixed (stays tracked-LOW in AD, deadline 2027-03-19, fixed date); SEC-T904-01 fixed; TL-T962-01 fixed. New `SECURITY:LOW`: SEC-T978-01 (`modify` does not block `update_protected_branch`, new in 3.x; docs and the next release's migration item), SEC-T978-02 (the "jobs that `apk add openssl` get 3.5.10" claim is not shown for `libssl3`), SEC-T978-03 (`PREREQUISITES.md` still says Python 3.10+, now end of life). O-1: SEC-T904-03's trigger fired in this MR; it carries to register v47.
- **Merge conditions (checked by the orchestrator before the merge):** C1 both CA-chain jobs pass on the MR pipeline at the final sha; C2 `verify-knowledge-drift` prints Node v24.24.0 and `unit-tests` is green; C3 suite and drift gates green, the root paths in the MR diff are only the five, O-2 checked (the branch is based on develop `b1ee7412`).

## Outcome (2026-12-12)

**Merge conditions of T978, checked by the orchestrator at `c371d7ff`** (MR !765; pipelines 3189172724, merge request, and 3189172525, branch: all seven jobs green in each):
- **C1 met:** `ca-chain-check-node` (job 18908914656) and `ca-chain-check-python` (18908914655): every store run prints `compromised chains and certificates validating: 0 of 19; controls validating: 1 of 1` and `RESULT: PASS`; `--ca-release` ran in both.
- **C2 met:** `verify-knowledge-drift` (18908914653) prints `v24.24.0`; `unit-tests` (18908914652) green.
- **C3 met:** clean-worktree suite at `c371d7ff`: 3087 tests, OK (skipped=14). Develop `b1ee7412` in the same environment gives the identical result, test by test. Earlier sessions counted 3100 (skipped=24/25). The difference is environmental: since the devcontainer restart `CWSO_JWT_SECRET` is not in the orchestrator's shell, so three live CWSO classes skip in `setUpClass` (one skip per class instead of one per test). `sync.mjs --check` and `generate-registry.py --check` pass; `--print-drift` gives `[]`; the root projection paths in the diff against develop are exactly `.cline/mcp.json`, `.mcp.json`, `.opencode/opencode.json`, `.vscode/mcp.json`, `AGENTS.md`. O-2: the branch is based on develop `b1ee7412`.
- **SEC-T978-02 shown:** in `unit-tests` and both CA-chain jobs, `apk add 'openssl~=3.5'` prints "Upgrading libcrypto3 (3.5.9-r0 -> 3.5.10-r0)" and "Upgrading libssl3 (3.5.9-r0 -> 3.5.10-r0)". The header sentence holds; register v47 decides the id's status.

**Statuses for register v47:** SEC-T973-01, SEC-T973-02, SEC-T904-01, TL-T962-01 fixed (T978); SEC-T973-03 partly fixed, tracked-LOW in AD, deadline 2027-03-19 (fixed date); SEC-T978-01, -03 new tracked-LOW; SEC-T978-02 new, evidence above; SEC-T904-03's trigger fired (O-1), carried.

**For the next release document:** a migration item for `@zereight/mcp-gitlab` 3.x (the five removed settings stop the server; SEC-T978-01's `update_protected_branch` note).

**No user action on the release-gate runner:** the python digest did not move.

**Tokens (harness counts):** T976 about 264k against 150k; T977 about 190k against 80k; T978 about 202k against 100k.
