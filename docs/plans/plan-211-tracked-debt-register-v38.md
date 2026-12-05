# plan-211 — Tracked-debt register v38

**Created:** 2026-12-05
**Based on:**
- `docs/artifacts/tracked-debt-register-v37.md` (797 ids);
- `docs/plans/plan-209-brave-2-2-0-pin-bump.md` (Addendum, Outcome; T924, T925, T926);
- `docs/artifacts/security-review-t925-brave-2-2-0-v1.md`, `-v2.md`;
- `docs/plans/plan-210-batch-x-token-tls-follow-ups.md` (Addendum, Addendum 2, Outcome; T927, T928);
- `docs/artifacts/security-review-t928-token-tls-v1.md`, `-v2.md`, `-v3.md`.

**Scopes:** `T929`.

## User request (2026-12-05, verbatim)

> v38 go

## Facts since v37 (the orchestrator's record)

- **Merges:**

  | MR | Plan | Tasks | Develop |
  |---|---|---|---|
  | !736 | plan-208 | T923 | `37537b83` (register v37) |
  | !737 | plan-209 | T924, T925, T926 | `18f3e02a` (pinned `ca849f43`; clean suite 2932 OK, skipped=25; pipelines 3129313445 and 3129313407 green) |
  | !738 | plan-210 | T927, T928 | `70c0bd35` (pinned `7adf3e82`; clean suite 2962 OK, skipped=14, against a develop baseline of 2919, skipped=14, in the same environment: the session had no CWSO variables, so the 11 + 4 live CWSO tests skipped at class level; pipelines 3158064292 and 3158064278 green) |

- **T925** (v1 PASS, v2 PASS): SEC-T925-01 new LOW (unbounded Answers stream and error-body reads; the stream path is unreachable while `brave_answers` is off; the error-body read is the SEC-T702-08 class). SEC-T925-02 new, fixed by the user's choice "Turn it off (Recommended)" (`--disabled-tools brave_answers`). SEC-T925-03 new (new tools are off only by a deny list); the orchestrator added the checklist rule in `cd32ac80` (a decision on each new tool at every bump, compare `dist/tools/index.js`). The T925 record says "fixed by the rule, or tracked, the tech-lead rules".
- **T928** (v1 FAIL, v2 FAIL, v3 PASS): fixed TD-T923-02, SEC-T922-01, SEC-T922-02, SEC-T928-01 (MEDIUM, minted and fixed before !738 merged), SEC-T928-02, -03, -04, SEC-T928-06 (MEDIUM, minted and fixed before !738 merged), -07. Tracked LOW: SEC-T928-05 (the host pin comes from `CI_SERVER_HOST`; the fix is a literal host on both job lines; the user's decision, not yet asked). Informational, no id in the review: the `_normalised_body` docstring in `scripts/sync-wiki.py` is stale; the non-Latin-1 token residue is no finding.
- **Runtime proof of the `wiki-sync` line (2026-12-05):** job 18680387851 (pipeline 3158136863, docker runner `gitlab-runner-16026-docker`) ran the committed line; TLS verified `gitlab.com` against the runner's CA file and the host and token checks passed, but all 13 pages got HTTP 401 "Token was revoked". The `WIKI_TOKEN` CI variable held a revoked token; the earlier `wiki-sync` jobs on 2026-11-29 (18467541361, 18463909385) failed with the same 401, unnoticed because the job has `allow_failure: true`. The user replaced it on 2026-12-05 with a project access token; a first token with role Guest cannot write the wiki (GitLab permissions table: creating and editing wiki pages needs Planner or higher); the active token has role Planner (access level 15), scope `api`, expires 2027-11-30; the Guest token and one Developer token are revoked. The retried job 18683926906 ended "Done. 13 ok, 0 failed." The runtime proof is complete.
- **Runtime proof still pending:** the first `v*` tag pipeline for the T919 and T921 lines and the `OPENSSL_CONF` refusal in `publish-release.py`.
- **Commit range:** `37537b83..70c0bd35`.
- **Ledger:** 0 active, 723 completed before T929.

## Orchestrator observations for the tech-lead to rule on

- **O-1 (orchestrator id TD-T929-01 if minted):** the `wiki-sync` job failed silently for a week (2026-11-29 to 2026-12-05) because `allow_failure: true` keeps the pipeline green and nothing else reports it. Check whether an existing id covers the job's silent failure or the token's role (Planner is the least role that can write the wiki; nothing in the repository says so). If none does, mint TD-T929-01 as tracked-LOW in the batch the tech-lead finds fitting, with remediation options (for example a documented token role and a check that reports a failed `wiki-sync`), without deciding them.
- **O-2:** the stale `_normalised_body` docstring (T928 v3, informational). Rule: no id, or tracked-LOW.
- **O-3:** SEC-T925-03: fixed by the checklist rule in `cd32ac80`, or tracked-LOW. Rule and give the reason.

## The orchestrator's expected delta (for the tech-lead to check, not to copy)

| Change | Ids |
|---|---|
| tracked-LOW → fixed | SEC-T922-01, SEC-T922-02, TD-T923-02 |
| New, fixed | SEC-T925-02; SEC-T928-01, -02, -03, -04, -06, -07 |
| New, fixed or tracked-LOW (O-3) | SEC-T925-03 |
| New, tracked-LOW | SEC-T925-01; SEC-T928-05 |
| tracked-LOW, unchanged | SEC-T756-02 (remainder: the non-tag jobs' fetches) |
| Orchestrator observations | TD-T929-01 as ruled under O-1 |

Expected totals with SEC-T925-03 fixed and before O-1: 807 ids; fixed 635 + 3 + 8 = 646; accepted 47; obsolete 14; open 1 (K-20); tracked-LOW 100 − 3 + 2 = 99. Check: 646 + 47 + 14 + 1 + 99 = 807. If SEC-T925-03 is tracked instead, move 1 from fixed to tracked-LOW. A minted TD-T929-01 adds 1 to the ids and 1 to tracked-LOW. Expected § 5 before O-1 and O-3: 100 items (99 + K-20). Batch X expected: 12 − 3 (SEC-T922-01, -02, TD-T923-02) + SEC-T928-05 = 10. SEC-T925-01 goes to the batch that holds SEC-T702-08, or the one the tech-lead finds fitting. The tech-lead derives the totals and § 5 from v37 and this delta, and reports any difference.

## Task Decomposition

1. **T929** (tech-lead): write `docs/artifacts/tracked-debt-register-v38.md`, a delta on v37, with the same sections as v37:
   - A row for each changed or new id, with source and status.
   - Counts against v37 that add up, and the § 5 batch table.
   - Whether any open item is above LOW (SEC-T928-01 and -06 were MEDIUM and are fixed; say so).
   - The § 1.2 search of the added lines in `37537b83..70c0bd35` for id-like tokens, set against registers v1 to v37.
   - Rulings on O-1, O-2 and O-3.
   - § 4.1: the user's words of plan-209 ("Bump", "Turn it off (Recommended)", "Refresh now (Recommended)") and plan-211 ("v38 go"), verbatim.
   - § 6.1: v37's accepted risks, unchanged unless the record says otherwise.
   - § 6.2: carry v37's items; mark the `wiki-sync` runtime proof done (job 18683926906, 2026-12-05); keep the first `v*` tag pipeline as the runtime proof of T919, T921 and the `OPENSSL_CONF` refusal.
   - § 6.3: v37's dates, today 2026-12-05 (2027-01-28 SEC-T660-01/-T665-01 review, 2027-01-29 TD-T697-07, 2027-03-20 CI image review, and any others v37 holds).
   - § 7: v37's user actions; the `WIKI_TOKEN` replacement done 2026-12-05 (Planner, expires 2027-11-30); SEC-T928-05 as a pending user decision (literal host on both job lines); the scratch-project test job still offered for removal; the Brave 2.2.0 question closed by plan-209.

## Constraints

- Only the register file changes.
- No `docker`.
- Never open `tests/golden/held-out/`.
- Never read secrets or the user's settings files.
- Do not write a link-like text with a parenthesis in the target in prose.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-05)

**T929** (tech-lead, `0b59dcb5`): `docs/artifacts/tracked-debt-register-v38.md`. 808 ids: 646 fixed, 47 accepted, 14 obsolete, 1 open (K-20), 100 tracked-LOW. § 5: 101 items; X 11 (−SEC-T922-01, −SEC-T922-02, −TD-T923-02, +SEC-T928-05, +TD-T929-01), P 2 (+SEC-T925-01 beside SEC-T702-08). Nothing open above LOW; SEC-T928-01 and -06 (MEDIUM) were fixed before !738 merged. The orchestrator re-summed § 5 of v37 and v38 with its own parser (101 each; only P and X differ), checked 646 + 47 + 14 + 1 + 100 = 808, and checked that each of the 14 new or changed ids has its own row.

- **O-1:** TD-T929-01 minted, tracked-LOW, batch X: `wiki-sync` failures go unreported (`allow_failure: true`), and the token's least role is written nowhere. Options (document the role, make a failure reach someone, name the likely cause on 401/403) are listed, not decided.
- **O-2:** no id; added to batch X's trigger text. The docstring is in `tests/functional/test_sync_wiki_ca.py`, not in `scripts/sync-wiki.py` as this plan said; the orchestrator read it at lines 556 to 557 of the T929 tree (the register says 558 to 559; the function starts at 555).
- **O-3:** SEC-T925-03 fixed by the checklist rule in `cd32ac80`, the remediation T925 v2 recommended.
- **Additions by the tech-lead:** plan-210's "continue with the next best step" in § 4.1; the `WIKI_TOKEN` expiry 2027-11-30 in § 6.3; the `OPENSSL_CONF` refusal added to item 52 point 17 (the v33 precedent).
- **Commit attribution:** the register commit carries "Claude Opus 5.5" instead of the brief's "Claude Sonnet 5.5"; the tech-lead followed the session's attribution instruction. Accepted as is.
- **Budget:** about 116k tokens by the harness count against 50k (the tech-lead estimated about 50k).
