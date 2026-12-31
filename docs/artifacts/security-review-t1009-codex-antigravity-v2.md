Based on: merge request !775 at `e39f2513bb742e4445b04afb10bda54d81516183`, delta to `5901728a`; `docs/artifacts/security-review-t1009-codex-antigravity-v1.md`; `docs/artifacts/tech-lead-t1010-codex-antigravity-v1.md`; `docs/decisions/ADR-019-add-codex-and-antigravity.md` (proposed); `docs/tracked-debt.md`; the vendor page "Build plugins" (Antigravity, downloaded 2026-12-22)

# Security review T1009, re-check: Codex and Antigravity (v2)

**Reviewer:** security-engineer, read-only, 2026-12-22. I read the delta, the generated samples and seven files at this head. No shell: no test, generator, installer or client was run.

## Summary

- **Result:** all eight findings of v1 are fixed. SEC-T1009-02 leaves the LOW remainder that v1 announced; it is in the debt file.
- **New:** SEC-T1009-09 (MEDIUM, the `inheritMcp` default, fixed at this head), SEC-T1009-10 and SEC-T1009-11 (both LOW, open, exact text below).
- **Verdict:** CONDITIONAL_PASS. The one condition is small: fix the two LOW findings in this merge request, or enter their rows in the debt file. With either, it is a PASS and I need no further round.

## Status of the findings of v1

| Id | Grade | Status | Checked |
|---|---|---|---|
| SEC-T1009-01 | MEDIUM, constraint 6 | **Fixed** | All six places. The texts allow a plaintext secret only on an encrypted disk, and offer the token path and a wrapper instead. The breach is gone |
| SEC-T1009-02 | MEDIUM | **Fixed**, remainder LOW | `enabled_tools` holds the 44 GitLab names; no merge, push, tag, release or raw API tool. Four more servers are cut the same way; `memory` is not, because an agent holds it as a whole. The sampled agent file has the three switches, and a test checks all 28. The debt row is right |
| SEC-T1009-03 | MEDIUM | **Fixed** | Guide row, deny rules, both items in `PREREQUISITES.md`, item 57 |
| SEC-T1009-04 | MEDIUM | **Fixed** | The section is in all three agent files I read, and a test checks all 28. See SEC-T1009-10 for a side effect |
| SEC-T1009-05 | LOW | **Fixed** | `approvals_reviewer`, `--yolo`, scripts that are not split, three new rules. One table still lists the old six commands (below) |
| SEC-T1009-06 | LOW | **Fixed** | Both documents |
| SEC-T1009-07 | LOW | **Fixed** | All eight rows |
| SEC-T1009-08 | LOW | **Fixed** | The note names the lost limits, the warning names keys and no value (tested), and `inspect()` runs before `chmod`. O-3 and O-4 of v1 are done too |

Text left over from -02 and -05, `docs/wiki/mcp-servers.md:60-61`, Codex column:

> | What one agent may call | Every agent has the servers of the session, cut to the tools that at least one role holds (`enabled_tools`; 44 for GitLab, `memory` whole). Connectors, plugins and requests for more permissions are off in each agent file. The other limits of a role are text, and Codex does not enforce them |

> | Command rules | `.codex/rules/emage-code.rules`: `prompt` before `git push`, `git reset --hard`, `git clean`, `git branch -D` or `--delete`, `git rebase`, `git commit --amend`, `git tag`, `glab mr merge`, `glab release create` |

## The points that were new to me

### 1. SEC-T1009-09 Antigravity agents inherit every MCP server by default

- **Severity:** SECURITY:MEDIUM in the state before the fix. **Status: fixed at this head.**
- **Category:** A01
- **Location:** `implementation/platforms/antigravity.json`, `addToAll`
- **Description:** "Build plugins" documents `inheritMcp`, default `true`: "Controls whether the agent inherits workspace MCP servers". It also calls `tools` an "Allowlist of **built-in** tools". So the list does not speak about MCP tools. At the first head only the sentence on `excludeDefaultComponents` stood against the inheritance, and the two pages do not say which one wins. Our documents stated that an agent has no server.
- **Grade:** the class of SEC-T658-01, and closer to ADR-014 than Codex is: the client has an enforced switch, and we did not set it. A question per call was the only other limit, and Turbo removes it.
- **Correction to v1:** v1 called the reading of `tools` and `excludeDefaultComponents` right. It was incomplete. I had the page "Subagents", which does not list the field, and not this one. The Tech Lead found it (TL-T1010-02).
- **Does the fix close it?** Yes, by the documentation. `inheritMcp: false` is in all three agent files I read, and a test checks all 28. Two things stay open until someone runs the client:
  - The text says "workspace MCP servers". Whether servers from the personal file or from a plugin count is not stated, and our guide advises an own GitLab entry in the personal file.
  - The page describes agents of a plugin. "Subagents" does not list the field for workspace agents.

  Both belong to the live check (text below).
- **The two orchestrators:** keep `false`. The field is all or nothing, so `true` would open every tool of every server to them.
- **`inheritCustomizations`, default `true`:** right as it is. It gives an agent the rules, `AGENTS.md` probably included, and the user's hooks. `false` could switch off a hook with which the user blocks a command.

### 2. One block in `antigravityNote`
Good. It names the tools that exist, the ones that do not, and forbids reporting a check that nobody ran. It has one side effect:

### SEC-T1009-10 In the recommended flow, the session with the servers is told that it has none

- **Severity:** SECURITY:LOW
- **Category:** A04
- **Location:** `implementation/scripts/sync.mjs:1563-1580` (`antigravityNote`)
- **Description:** The guide says to start in the client's default agent and to use the skills. `emage-security-audit` then says: "Act as the `security-engineer` agent: first read `.agents/agents/security-engineer.md`". That file begins with "You have only these tools", "You cannot list or search files" and "In this client you have no MCP tool". None of that is true for the default session, which has the servers, the audit tools included. The same holds for `emage-new-project` and GitLab.
- **Impact:** Dependency audit, secret scan and content search are reported as not run although the session could run them. It fails closed, so LOW. The way by delegation works.
- **Remediation:** In `antigravityNote`, after the paragraph that begins with "Read `AGENTS.md`" and its empty line, insert:

```js
    'The points below hold when you were started as this agent. If a skill told you to read this file and to act in this role, you keep the tools of your own session: use them within the limits of the role, and of the MCP tools only those that this section names.',
    '',
```

Test, next to the other assertions on `note`:

```python
                self.assertIn("you keep the tools of your own session", note)
```

- **Owner and due:** devops-engineer; in this merge request, otherwise before the Security gate of the next release.

### 3. `commandsAsSkills`
Fine. It replaces only an exact command name, and not inside a path, a tag or a file name (`commands/plan.md` and `</plan>` stay). The older platforms have no prefix, so their texts pass through unchanged. A bare `/name` directly before a full stop stays as it is; that is cosmetic. Its counterpart in the installed `AGENTS.md` has a gap:

### SEC-T1009-11 `--platform all` leaves out the Codex Git rule and the names of the skills

- **Severity:** SECURITY:LOW
- **Category:** A05
- **Location:** `scripts/render_installed_agents.py:69-105` (`_refs_for_all`); `docs/wiki/codex-setup.md`, row `.codex/instructions/*.md`
- **Description:** With `--platform codex` the installed `AGENTS.md` now says that `main` and `develop` change only through a merge request, and that a `/command` is the skill `emage-<command>`. With `--platform all`, which is also the root refresh of this repository, neither sentence is written. Codex loads no Git rule by itself, so there it never sees the rule on protected branches. The order to run `/validate-tasks` before a checkpoint or a release names nothing that exists on the two clients. The guide states the first sentence without this limit.
- **Impact:** Small: the command rules still ask before a push, and the server protects the branches.
- **Remediation:** In `_refs_for_all`:

```python
        + ") (or invoke `/discover-skills`). On Codex and Antigravity every `/command` named here is the skill "
        "`emage-<command>`."
```

```python
        + ". On Codex, before any Git operation read `.codex/instructions/git-workflow.md`: `main` and `develop` "
        "change only through a merge request."
```

The first replaces the end of `skills_ref`, the second the `+ "."` of `code_ref`. In the guide, write "The installed `AGENTS.md` names … there (after an install with `codex` or `all`; it describes the platform that was installed last)". The PoC guidelines are named only after `--platform codex`; say so in the same row.
- **Owner and due:** devops-engineer and technical-writer; in this merge request, otherwise before the Security gate of the next release.

### 4. `unchanged()` in the installer
Fine. It takes a file as ours only if its content equals the recorded one apart from CRLF line ends. A file with any other change is still kept or named. Adoption still needs the exact bytes, so an unrecorded CRLF copy stops the run instead of becoming ours. A hostile record gains nothing over v1.

### 5. `docs/tracked-debt.md`
The rows are as I gave them, and the LOW remainder is right. No accepted risk got a later date or a lower grade. Three additions that v1 did not ask for:

- Paragraph "By due point": after "the migration items of items 55 and 56" insert ", and items 57 and 58"; and "release checks: batches P and AB" becomes "release checks: batches P and AB, and TD-T1009-01".
- TD-T1009-01, Codex: "the reduced GitLab list" becomes "the reduced GitLab list, also after a call of `discover_tools`". The server adds tools during the session, and whether Codex filters them again is not stated.
- TD-T1009-01, Antigravity: "no custom agent can call an MCP tool" becomes "no custom agent can call an MCP tool, neither of the project file nor of the personal file (`inheritMcp: false`)".

In `antigravity-setup.md`, "Not verified", the last sentence of the item on MCP tools becomes: "The generated files set `inheritMcp: false` and `excludeDefaultComponents: true`. Check it for a server of the project file and for one of your personal file."

Rows for the two new findings, only if they are not fixed in this merge request:

| Id | Batch | What | Owner | Due |
|---|---|---|---|---|
| SEC-T1009-10 | — | SECURITY:LOW. Antigravity: a skill tells the default session to read an agent file whose first section says that no MCP tool exists. The session has the servers, so audits and scans may be reported as not run. | devops-engineer | Release condition: before the Security gate of the next release |
| SEC-T1009-11 | — | SECURITY:LOW. `AGENTS.md` installed with `--platform all` does not name the Git rule for Codex or the `emage-` skills for Codex and Antigravity. | devops-engineer; technical-writer | Release condition: before the Security gate of the next release |

## Observation

- **O-1** `antigravity-setup.md:98` says that the vendor documents "no other way to pass this header". That sentence was mine, and it is too wide: a plugin can declare `variables` that the client asks the user for. Write "outside a plugin the vendor documents no other way to pass this header". Where the client keeps such a value is not stated on the page.

## What must happen before the release gate

1. SEC-T1009-10 and SEC-T1009-11 are fixed, if they are not fixed here.
2. The user is asked again about SEC-T660-01 and SEC-T665-01, with the scope of items 49 and 57 (item 43). **This review is not the statement that item 43 needs.** I make a dated one for that release before the question is put.
3. TD-T1009-01 is done, or the release document says that nothing was observed in a running client (item 58).
4. The user accepts or changes ADR-019, which is still "proposed".
5. SEC-T950-01 and SEC-T950-02 are looked at; they are due now.
6. The remainder of SEC-T1009-02 is LOW and needs no acceptance. It returns to MEDIUM if `enabled_tools` or the approval mode is removed before the release.

## VERDICT: CONDITIONAL_PASS

**Gate:** security-relevant change, Security Engineer review before the merge (ADR-018). **Target:** !775 at `e39f2513`.

### Findings summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 5 | 5 | 0 |
| LOW | 6 | 4 | 2, and the tracked remainder of SEC-T1009-02 |

### Justification
No Immutable Security Constraint is breached, no required control is missing, and no MEDIUM finding remains. Two new LOW findings are neither fixed nor tracked yet, which is the only reason that this is not a PASS.

### Conditions
- SEC-T1009-10, SEC-T1009-11: owner=@devops-engineer, remediation=the texts above, or the two rows in `docs/tracked-debt.md`, deadline=before this merge request merges

### OWASP coverage of the delta
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 1 (-09, fixed) |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes (text rewriting, messages) | 0 |
| A04: Insecure Design | Yes | 1 (-10) |
| A05: Security Misconfiguration | Yes | 1 (-11) |
| A06: Vulnerable Components | No dependency or pin change in the delta | 0 |
| A07: Auth Failures | Not applicable | 0 |
| A08: Data Integrity Failures | Yes (record, CRLF) | 0 |
| A09: Logging & Monitoring | Yes (warning without a value) | 0 |
| A10: SSRF | No URL change in the delta | 0 |

## What I could not check
- Nothing was run: no test, `sync --check`, installer, pipeline or client. I have not seen a green pipeline for this head.
- Of the generated agents I read three for Antigravity and one for Codex, partly in the diff. For the rest I rely on the tests as written.
- The vendor page "CLI reference", which the guide cites for `agy --agent`, I did not read; "Build plugins" says the same.
- The code proposed here was not run.
