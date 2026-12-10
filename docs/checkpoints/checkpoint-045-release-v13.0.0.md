# checkpoint-045 — Release v13.0.0 published

**Phase:** release (`plan-232`): v13.0.0 audited, prepared, gated and published
**Written:** 2026-12-10
**Author:** orchestrator
**Based on:**
- `checkpoint-044`;
- `docs/plans/plan-232-next-release.md` (Addenda 1 to 13 and Outcome);
- `docs/releases/v13.0.0.md`;
- `docs/artifacts/release-next-audit-v2.md`, `mcp-pin-audit-next-v2.md`, `security-confirmation-t964-…`, `security-confirmation-t974-…`, `security-review-t973-…`, `qa-gate-release-v13-v1.md`, `tech-lead-release-v13-v1.md`, `security-review-t971-release-v13-v1.md`, `independent-check-t972-v1.md`;
- `docs/artifacts/tracked-debt-register-v45.md`;
- plans 183 to 231; MRs !710 to !762.

**Ledger at this checkpoint:** **0 active, 767 completed** (checkpoint-044: 0 active, 678 completed).

## Phase summary

- **v13.0.0 is published.** Annotated tag `v13.0.0` (tag object `eb5f6586`) on the release tip `bcea3927`; GitLab Release created 2026-12-10T07:12:02Z by the `release` job; its body is byte-identical to `docs/releases/v13.0.0.md` at the tag.
- **Merges:** `release/v13.0.0` into `develop` by MR !761 (merge commit `c7b48286`) and into `main` by MR !762 (merge commit `6de28ab2`), both without squash, pinned to `bcea3927`; both trees equal the release tip.
- **Tag pipeline 3178841258:** `release-docs-gate` (18831374881), `main-develop-drift-gate` (18831374882) and `release` (18831374884) all succeeded on runner #59129270 ("via gitlab-runner-16028"). "RELEASE TAG TREE: PASS", "MAIN-DEVELOP DRIFT: PASS". `check-main-develop-drift.py` afterwards: PASS. No `gate` ref on origin.
- **The five observation words** (item 52 point 18.1), read on the probe pipeline 3178398736 and again on the tag pipeline, the same in all four gate jobs: `ca-file-var=yes`, `ca-file-nonempty=yes`, `clone-ca-config=yes`, `clone-ca-is-ca-file=yes`, `git-ssl-cainfo-var=no`. The clone on the release-gate runner trusts exactly the runner's CA file (SEC-T932-03 residue observed closed; point 18.2, one silent fail-closed check, is the next plan for batch X).
- **Verdict:** CONDITIONAL_PASS, issued at `c1579384` (verdict `96e480b1`), independent check PASS by tech-lead (`1bf7db58`). Final suite at the release tip 3100 OK (skipped=25); pipelines green.
- **Version:** first prepared as v12.1.0 (MINOR); changed to v13.0.0 (MAJOR) by the user after the release document listed five changes that stop something that ran on v12.0.0 (A-01 to A-05).
- **ADR-017's first use:** the dated statement (T964 for v12.1.0, then T974 for v13.0.0) came before each question; each question was recorded verbatim in plan-232 and committed and pushed before it was asked (`0f22c3cd`, then `517af016`); the orchestrator's recorded comparison (Addendum 13) passed 15 checks per finding, including id, grade and question date (SEC-T959-01 interim).

## Key decisions (the user's words, verbatim)

- "release preparation go"; "Approve (Recommended)"; "v12.1.0, MINOR (Recommended)"; "Yes, probe first (Recommended)" (2026-12-09).
- SEC-T660-01 and SEC-T665-01 for v12.1.0: "Accept for v12.1.0 (Recommended)" each (2026-12-09; history, not cited for v13.0.0).
- "v13.0.0, MAJOR (Recommended)" (2026-12-10).
- SEC-T660-01 and SEC-T665-01: "Accept for v13.0.0 (Recommended)" each (2026-12-10; plan-232 Addenda 8 and 9).
- "Yes, push the probe tag (Recommended)"; "Yes, merge to develop (Recommended)"; "Yes, merge to main (Recommended)"; "Yes, push the tag (Recommended)" (2026-12-10). The user deleted the probe tag `v13.0.0-gate.1` on origin.

## Open / carried over (for tracked-debt register v46)

- **Accepted for v13.0.0 only:** SEC-T660-01 and SEC-T665-01 (`SECURITY:MEDIUM`), review 2027-01-28 at the token renewal; each returns at the next release that ships it.
- **New tracked LOW:** SEC-T973-01 (mcp-gitlab GHSA-5xhm-p3jx-2fmc; pin ≥ 2.3.7 with the named-tool review), SEC-T973-02 (Node 24.22.3 in CI; image bump, PREREQUISITES Node floors), SEC-T973-03 (OpenSSL 3.5.9 in images) — devops-engineer, first plan after v13.0.0, -02/-03 by 2027-03-19; SEC-T971-01 (T973's deadlines named v12.1.0; record them against v13.0.0); TL-T962-01 (the `BRAVE_MCP_ENABLED_TOOLS` refusal is in no shipped target file); TL-T970-02 (A-04's "40 link hops" was not new; fixed in the document); TL-T970-03 (`run_dry_run` 74 lines, `upsert_page` 6 parameters); QA-T969-01 (fixed in the document; record as fixed). TL-T962-02 (info): the five words were read on both pipelines.
- **Batch X:** point 18.1 done (both pipelines); point 18.2 next (replace the five observation lines with one silent fail-closed check, then a security review); SEC-T947-01/-02 close with it.
- **Batch Q:** its five ids were carried out in the v13.0.0 document; the register decides their status.
- **Item 54:** points 1 to 3 done for v13.0.0. SEC-T959-01 stays in batch R.
- **Batch P:** Brave #377 open, PR #382 unmerged (T963).
- **Housekeeping:** remote `release/v13.0.0` kept, as earlier release branches; a stale local tag `v11.0.0-gate.1` in the main checkout (not on origin) left for the user.

## Token metrics

The harness's counts for plan-232 (subagent totals; resumed agents are cumulative):

| Task | Count (about) |
|---|---|
| T962 | 150k |
| T963 | 127k |
| T964 | 182k |
| T973 | 142k |
| T974 | 117k |
| T966/T967 (v12.1.0, then v13.0.0) and T972 (release manager, one agent) | 227k |
| T969 | 147k |
| T970, with the independent check | 174k |
| T971 | 207k |

Most tasks ran over their budgets, by up to about 2 times (T971 207k against 100k).

## Next steps

Tracked-debt register v46, carrying plan-232 and its gate findings; then batch X point 18.2 and the SEC-T973 image and pin bumps. Each further step needs the user's word.
