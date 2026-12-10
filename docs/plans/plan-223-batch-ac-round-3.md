# plan-223 — Batch AC round 3: exact-text pins end the scan chase

**Created:** 2026-12-08
**Based on:**
- `docs/artifacts/tracked-debt-register-v41.md` § 5 (batch AC: SEC-T943-01 to -05) and § 7 question 1;
- `docs/artifacts/security-review-t943-batch-ac-round-2-v1.md` § 2 and § 3;
- `docs/plans/plan-218-batch-ac-round-2.md` (Outcome).

**Scopes:** `T949`, `T950`.

## User request (2026-12-08, verbatim)

> Batch AC third round

This answers v41 § 7 question 1 with option (b), a third round. The orchestrator had recommended stopping.

## Approach (orchestrator)

Each source-scan round closed its ids and found new, narrower bypass forms (2 ids, then 3, then 5). This round changes the kind of control instead of adding more patterns:

1. **Exact-text pins** (allowlist) for the five removed-platform notice function bodies and for the 17-line Python manifest reader in `scripts/install.sh`. A test compares each with an expected text kept in the test file, or with its sha256 pinned there, in the same way as `SCRIPT_SHA256` and `DEFAULT_HOOKS`. A deliberate change must then update the pin, and the control is that the reviewer sees it. This closes SEC-T943-04 (the reviewer's own remediation). It also closes SEC-T943-02 and -03 for the pinned bodies, because no unpinned line can enter them.
2. **SEC-T943-01**: refuse any `&` on a non-echo body line that is not part of `&&`; no notice body uses one.
3. **SEC-T943-05**: the Gemini scan reads the full line instead of cutting at the first `#`; no `.gemini` line has a comment today.
4. **Nothing is weakened.** The existing heuristics (`WRITE_OR_DELETE`, `SHELL_COMMANDS`, `ECHO_MESSAGE`, `_reader_violations`, the runtime snapshot and FIFO tests) stay as a second layer behind the pins.

## Task Decomposition

| ID | Title | Owner | Depends on |
|---|---|---|---|
| T949 | Batch AC round 3: exact-text pins, `&` refusal, full-line Gemini scan, with mutation cases | devops-engineer | — |
| T950 | Security review of T949 | security-engineer | T949 |

Then the orchestrator verifies the change, runs a clean-worktree suite, waits for the pipelines and merges.

## Outcome (2026-12-08)

**T949** (devops-engineer, `71c851e1`; test-only, `scripts/install.sh` unchanged):
- **Notice bodies:** sha256 pins (`NOTICE_BODY_SHA256`) for the five removed-platform notice bodies.
- **Reader:** the exact text `EXPECTED_READER` for the `PY_MANIFEST` reader.
- **New checks:**
  - each pinned function is defined once;
  - its closing line is exactly `}`;
  - a lone `&` is refused (SEC-T943-01);
  - the Gemini and Pi scans read the full line (SEC-T943-05).
- **New tests:** mutation cases for every T943 example and for each one-character change.
- **Old logic, for comparison:** 21 of 25 finding lines and 17 of 17 reader write calls passed it, and so did every redefinition and every trailer after `}`.
- **Tokens:** about 111k against 100k (over budget).

**T950** (security-engineer): `docs/artifacts/security-review-t950-batch-ac-round-3-v1.md`, **CONDITIONAL_PASS**.
- **SEC-T943-01 to -05 are fixed**, -02 and -03 for the pinned bodies. The reviewer confirmed the developer's point that T943's literal SEC-T943-02 line was already refused; the variant without inner quotes kept the finding real.
- **New LOW for register v42** (batch AC, owner devops-engineer):
  - SEC-T950-01: the pins bind the text, not what the name runs. A redefinition not at the start of a line, an alias, a trap, shadowing of `echo`, `test` or `python3`, or a call-site redirection would not change a pinned text.
  - SEC-T950-02: the Pi line scan still uses its short word list instead of `WRITE_OR_DELETE`.
- **O-1** (no grade): the reader assertion prints a diff on mismatch.
- **C1** is met by this Outcome. **C2** is met by the clean-worktree suite at the closeout commit (MR !751).

**Open for the user (not decided here):** T950 § 4 recommends closing batch AC with this round. Its source-scan cycle is ended for the pinned bodies. The remaining class is closed only by review and the runtime tests, and the cheap static assertions of SEC-T950-01 and -02 can go into ordinary maintenance instead of a round 4.
