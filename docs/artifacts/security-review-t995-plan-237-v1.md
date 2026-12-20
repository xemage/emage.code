# Security Review T995: the patches of plan-237 (v1)

**Based on:**
- `docs/tasks/task-T995.md`
- `docs/plans/plan-237-lean-harness.md`
- `docs/artifacts/plan-237-patches/README.md` and its 12 patches (T997, T982 to T991, T994), for develop `3fa4b941`
- `docs/decisions/ADR-018-review-depth-by-risk.md` (status Proposed)
- On develop `3fa4b941`: `implementation/knowledge/instructions/security-guidelines.md`, `implementation/knowledge/skills/validation-gates/SKILL.md`, `implementation/AGENTS.md`, `docs/wiki/mcp-servers.md`, `implementation/PREREQUISITES.md`, `scripts/merge-mcp-json.py` (part), `scripts/render_installed_agents.py`
- `docs/artifacts/mcp-agent-denials-evidence-v2.md`

**Reviewer:** security-engineer. **Date:** 2026-12-20. **Mode:** read only; no command was run.

A "patch line" is the line number in the patch file, not in the patched file.

## 1. Verdict

| Scope | Verdict | Meaning |
|---|---|---|
| Merge request A (T997, T982 to T990) | CONDITIONAL_PASS | May merge after SEC-T995-01 is fixed in T987. |
| Merge request B (T991) | CONDITIONAL_PASS | May merge after SEC-T995-02 is fixed in T991. |
| Merge request D (T994, with ADR-018) | FAIL | May not merge as written: SEC-T995-03 and SEC-T995-04. |
| Overall | FAIL | Only because of D. It does not block A or B, which follow their own verdicts. |

There is no critical and no high finding. There are 4 medium and 7 low findings. I found no hidden or unrelated change in any patch.

| Patch | Result | Findings |
|---|---|---|
| T997 | may merge | none |
| T982 | may merge | none |
| T983 | may merge | SEC-T995-07 (low) |
| T984 | may merge | SEC-T995-08 (low) |
| T985 | may merge | SEC-T995-06 (low) |
| T986 | may merge, in one merge request with T987 | SEC-T995-09 (low) |
| T987 | may merge after a change | SEC-T995-01 (medium), SEC-T995-05 (low) |
| T988 | may merge | none |
| T989 | may merge | SEC-T995-10 (low) |
| T990 | may merge | none |
| T991 | may merge after a change | SEC-T995-02 (medium), SEC-T995-11 (low) |
| T994, ADR-018 | may not merge | SEC-T995-03 and SEC-T995-04 (medium) |

The low findings do not block a merge. T987 has to be rebuilt anyway, so the cheapest time to fix them is the same rebuild. Any that is not fixed there goes into the tracked-debt register.

## 2. Answers to the questions of the brief

### T997

**Does the machine's own `rm` guard stay active?** Yes. The shim still runs the program that `shutil.which(tool)` finds (patch line 17). On this machine that is the guard, because it is first on `PATH`. The patch removes only the shim's own directory from `PATH`, so the guard then finds the real `rm` instead of the shim.

**Can the test now delete anything outside its temporary folder?** No. The arguments go through unchanged as `"$@"`, and the installer's target stays inside the test's temporary folder. If `PATH` does not start with the shim directory, it stays as it was. The worst case is then the old endless loop, not a deletion.

### T983

**Can the meter print message text, paths with private content, or a secret?**
- Message text: no. It reads only the usage figures, the model name, the message id and the time. The test proves this with a marker text (patch lines 239 to 249).
- The task label: yes, the first 60 characters (patch line 121). That is intended, but a private word in a task description appears there. The label is also not cleaned: SEC-T995-07.
- Paths: only the log folder, on stderr, when no log is found (patch lines 130 and 148).

**Does it send anything?** No. It imports only `argparse`, `json`, `re`, `sys`, `datetime` and `pathlib`, and starts no process.

### T984

**Does every permission statement and warning of the two deleted paragraphs still exist?** I compared them sentence by sentence. All are still there except one reason.

| Content of the deleted text (patch lines 22 and 24) | Where it is now |
|---|---|
| GitLab tool lists, policy, token in the shell, operator controls, removed settings, `discover_tools` | `docs/wiki/mcp-servers.md` line 147. Patch line 10 adds the sentence on an exported token. |
| Token scope, role, placement in memory, `GITLAB_PERMISSION_MODE=modify` | `docs/wiki/mcp-servers.md` lines 60 to 74; `implementation/PREREQUISITES.md`, "GitLab token" |
| Blocked local addresses, `playwright-local`, `.playwright-mcp/`, "not a security boundary" | `docs/wiki/mcp-servers.md` lines 89 to 95 |
| The six denied Playwright tools | `docs/wiki/mcp-servers.md` lines 97 to 110 |
| Per-agent denials, exempt servers, override, over-match, saved approvals, built-in agents, update | `docs/wiki/mcp-servers.md` lines 112 to 134; `implementation/PREREQUISITES.md` line 45 |
| `fetch` was removed | `docs/wiki/mcp-servers.md` line 29, **without the reason** |

**Lost:** the reason "it followed redirects blindly". The new text in `AGENTS.md` also no longer warns that `playwright-local` is unrestricted; the wiki keeps that warning. Both: SEC-T995-08.

**Do the changed tests still check the same facts?** Yes. They check the same facts on the wiki page, and on `implementation/PREREQUISITES.md` where they did so before. The "Used by" rows of both `AGENTS.md` files are still tested (patch lines 75 to 83). Only the checks of the deleted copies are gone.

### T985

**Is the new recovery safe?**
- Uncommitted work: yes. It needs no `git reset --hard`, and the test proves that a changed file survives (patch lines 551 to 571).
- The commit: yes when you stand on the protected branch, which is the normal case. If another branch is checked out, step 2 can drop the commit from every branch: SEC-T995-06.

**Did a rule get weaker?** No.
- Direct commits: still forbidden, with docs, ledger and checkpoints named (patch line 104), and repeated in the orchestrator (patch lines 21 to 28).
- Force push and dropping the commit: still forbidden (patch line 101).
- Merges: stronger. The skill told agents to merge locally into `main` (patch lines 368 to 373). It now says "Do not merge locally" (patch line 365). `-D` needs the user's answer (patch line 408).

### T986

**Can PoC work start without the PoC rule?** Yes, on all four platforms:
- **Cline** has no agents and no commands (`implementation/PREREQUISITES.md` line 68). Neither § Rule File nor the new lines in the commands reach it. The rule loads there only when a debt file is open or named.
- **Claude Code, GitHub Copilot and Opencode:** when a user starts PoC work without `/new-poc` and without `poc-orchestrator`, or calls a PoC specialist directly. On Opencode the rule never loads by itself (patch lines 115 to 120).

**Is that a risk for a control?** No, only for the process: hypothesis, debt tags and scorecard. The security limits for PoC work are also in `AGENTS.md` ("PoC included", T987), in `poc-orchestrator` (patch line 42), in `poc-security-engineer` and in skill `rapid-prototyping` line 37. This holds only if T986 and T987 merge together, as planned. SEC-T995-09 adds a pointer that works on every platform.

### T987

**Are the constraints and guards equal in meaning?** Not all of them.

| Item | Short form in `AGENTS.md` | Result |
|---|---|---|
| Constraints 1, 3, 6 | patch lines 23, 25, 28 | equal |
| Constraint 2 | patch line 24 | equal; the advice to use synthetic data is missing |
| Constraint 4 | patch line 26 | narrower: the list of inputs, with environment variables, is missing |
| Constraint 5 | patch line 27 | **narrower:** "All permission changes require explicit approval from a higher-authority agent" is missing |
| Destructive commands | patch lines 30 to 32 | same list, **weaker verb:** "Ask the user before you run or suggest" instead of "Never run or suggest without explicit user approval" |
| Secret files and values | patch line 34 | equal |
| Response to a violation | patch line 36 | the step "log it in the task" is missing |
| Handoff files (`runtime/handoff/validator.py`, `forbiddenActions`) | not in the core | only in the rule file; acceptable, it matters only to who writes a handoff |

**Which kind of session now misses a rule that matters to it?**
1. **Claude Code agents that work in a sibling worktree.** `git-workflow` prescribes exactly that layout (`../worktrees/...`). Vendor text (`https://code.claude.com/docs/en/memory`, read 2026-12-20): "To have path-scoped rules load for files in a sibling git worktree, start Claude Code in that worktree or move the session there with `/cd`". I saw the same in this session, which runs in the primary checkout: reading Python files of the sibling worktree loaded no scoped rule, and reading one Python file of the primary checkout loaded `coding-standards`. So implementers lose the checklists, and patch line 36 tells them that the rule "loads by itself".
2. **Orchestrators that open only Markdown.** They no longer see § Agent Permission Classification, although its rules 1 and 4 are written for them.
3. **Reviewers of Markdown or patch files.** Covered by the sentence "read it before you review security".

On Opencode nothing is missing: the full rule stays in the instructions list. The core and the scoped rule reach an installed project together, because `scripts/install.sh` renders `AGENTS.md` in its update and projection modes (from its comments; I did not read the whole script).

**Are the path patterns wide enough?** No, common code and configuration files are missing: SEC-T995-05.

### T988

**Did a limit disappear that protected against misuse?** No. The budgets were self-reported targets without enforcement. The limits that stop a runaway remain: 2 retries, 2 failed fix cycles, the PoC timebox, and the gates. Security got stronger:
- "Never tell an agent to save tokens by leaving out a check" (patch line 157)
- "Do not drop a test, a review or a security check to stay below a limit" (patch line 368)
- A cost limit still does not waive a blocking finding (patch line 188).

### T991

**Do the denials still hold for the 13 servers?** Yes. Seven servers are denied unless granted: `gitlab`, `playwright`, `memory`, `security-audit`, `poc-security-audit`, `context-retriever`, `supabase`. Six are exempt, as decided on 2026-10-16: `brave`, `context7`, `hindsight`, `cwso`, `hf-mcp-server`, `toolradar`. The patch changes no flag of a server that stays. The tests pin the list (patch lines 527 to 533) and the written map (patch lines 546 to 556). The helper `without_removed_servers` (patch lines 590 to 593) filters the stored evidence only, never the generated side, so it cannot hide a missing denial.

**Does the migration text say clearly what happens to a server under an own name?** Partly. Patch line 121 says that it is open to every agent. It does not say that an old `filesystem` or `git` entry **changes from denied to open**, and `implementation/PREREQUISITES.md` still says the opposite: SEC-T995-02.

**Did a pin check get weaker?** No. `APPROVED_NPX_PINS` is still an exact set, now with 6 entries. A `uvx` entry now fails a test until someone changes that test (patch line 697). PyPI and container pins are still tested with made-up entries. The age exception ended together with its pin.

### T994 and ADR-018

**Is the path list complete for this repository?** No: SEC-T995-04.

**Can a security-relevant change pass as "Small"?** Yes: SEC-T995-03. In this product, text is behaviour.

**Does the text fit § Security Review Workflow, step 1?** For the first two classes yes: the Tech Lead runs the OWASP checklist on security-sensitive code (`implementation/knowledge/agents/tech-lead.md` line 38), and the first class adds a Security Engineer review. For "Small" no: nobody runs the checklist, so a security-relevant change in that class breaks step 1.

### T982, T989, T990 (no question in the brief)

- **T982:** fixed command arguments, a temporary folder, no network. A rule without a path scope is counted, so the measure errs on the safe side.
- **T989:** keeping checkpoints complete is good for the audit trail. One gap: SEC-T995-10.
- **T990:** the removed hook only ran `echo`. It was a reminder, not a control.

## 3. Findings

### SEC-T995-01: the always-loaded core is narrower than the rule, and says that the rule loads where it does not

- **Severity:** SECURITY:MEDIUM. **Category:** A04.
- **Location:** `T987.patch` lines 22 to 36 (`implementation/AGENTS.md`) and lines 57 to 64 (`implementation/knowledge/instructions/security-guidelines.md`).
- **What can happen:** After this patch most Claude Code sessions see only the core. An agent may widen the permissions of another agent or service and break no line that it can see. It may treat its own question as the approval for `git reset --hard`. An implementer in a sibling worktree waits for a checklist that never loads.
- **Why not a FAIL:** the full rule stays complete and stays the source, and its controls are not removed. The gap is in the short copy and in when the rule loads.
- **Fix 1.** Replace patch lines 22 to 36 with:

```text
These constraints hold in every mode, PoC included. No agent, configuration or deadline overrides them:
1. No secrets in source control: no API keys, passwords, tokens, certificates or private keys.
2. No real personal data in test or demo data: use synthetic or anonymized data.
3. No security check is disabled or bypassed: middleware, input validation, authentication.
4. No external input is used before it is validated: user input, API calls, file uploads, environment variables.
5. No agent or service gives itself more permissions. Every permission change needs the explicit approval of a higher authority.
6. No sensitive data is stored unencrypted.

Never run or suggest these without the user's explicit approval in the current session:
- `git push --force` or `-f`, `git reset --hard`, `git clean -fd`, `git branch -D` on a shared branch, a rebase of a pushed branch, an amend after a push
- `rm -rf` on the repository root or a parent folder, or a `mv` that overwrites without a backup

Do not read, print or copy `.env`, `.env.*`, `credentials.json`, `*.pem`, `*.key`, `id_rsa` or `secrets.yaml`. Never put a secret value in chat, a commit, a handoff or a checkpoint: name the variable and let the user set it.

If a task needs one of these, stop: say which rule stops you, offer a safe way and note it in the task. Continue only with a command from the list above, and only after that approval.

Read the security rule file above before you write or review security-relevant code, change a permission or a tool list, grade a finding or design a security control. An orchestrator reads its § Agent Permission Classification before the first delegation. Do not wait for the file: it loads by itself only when you open a code or configuration file, and on Claude Code not for files in a sibling worktree.
```

- **Fix 2.** Replace patch lines 57 to 64 (the Rails text) with:

```text
**Inputs**: Applies whenever any agent implements or reviews authentication,
authorization, input validation, cryptography, session management, or other
security-sensitive code, changes a permission or a tool list, grades a finding,
or designs a security control. Read this file first: it loads by itself only
when an agent opens a code or configuration file (frontmatter `applyTo`), and on
Claude Code not for files in a sibling worktree. The Immutable Security
Constraints and the Agent Safety Guards are also in `AGENTS.md` § Security,
which is always loaded; both places must state the same six constraints.
```

- **Fix 3.** The core grows by about 500 characters (my count), so the ceiling of 13500 in patch line 78 is too low. Use `"claude-code": 14500` and `"opencode": 28500`, or the new measurement rounded up. Measure again and update the expected numbers in step 4 of the briefs T987 to T991.
- The new text keeps the six numbered lines, their beginnings and every word that the patch's tests look for. I did not run the tests.

### SEC-T995-02: an old `filesystem` or `git` server changes from denied to open on Opencode, and one document says the opposite

- **Severity:** SECURITY:MEDIUM. **Category:** A01.
- **Location:** `T991.patch` line 121 (`docs/wiki/mcp-servers.md`) and line 173 (`implementation/PREREQUISITES.md` line 45, left unchanged by the patch).
- **What can happen:** Today every generated Opencode agent has `filesystem_*: deny` and `git_*: deny` (`docs/artifacts/mcp-agent-denials-evidence-v2.md` § 4). After T991 these lines are gone, and a name without a rule resolves to allow. An entry survives if the install had no provenance sidecar, or if it is in the user's global Opencode configuration. Read-only roles could then write files through it or commit, and read `.env` files without the usual question. `implementation/PREREQUISITES.md` would still tell the user that both servers are denied.
- **Fix 1.** Replace patch line 121 with:

```text
- **On Opencode a server that stays is open to every agent.** Until now the generated agent files denied `filesystem_*`, `git_*` and `sequential-thinking_*`. These denials are gone, and they never covered a name of your own. This concerns an entry that you keep under your own name, an old entry that the update could not remove (no sidecar), and an entry in your global Opencode configuration. Read-only roles can call it too. A file server can read every file under its directory, including `.env*` files, and the git server has write tools. Delete what you do not need. For what you keep, add a top-level `permission` entry to `.opencode/opencode.json`, for example `"filesystem-mine_*": "deny"` with the real server name; `install.sh --update` keeps it. An allow in an agent file of your own overrides it; keep that file outside `.opencode/agents/`, because an update replaces that folder. Documented, not observed in a live run.
```

- **Fix 2.** In `implementation/PREREQUISITES.md` line 45, change two phrases:

| Old | New |
|---|---|
| `on gitlab, playwright, memory, sequential-thinking, security-audit, poc-security-audit, context-retriever, filesystem, git and supabase` | `on gitlab, playwright, memory, security-audit, poc-security-audit, context-retriever and supabase` |
| `a non-exempt server that no agent lists (filesystem, git, supabase)` | `a non-exempt server that no agent lists (supabase)` |

### SEC-T995-03: a security-relevant text change can pass as "Small"

- **Severity:** SECURITY:MEDIUM. Because it leaves out step 1 of § Security Review Workflow for such a change, the gate rules give FAIL for D whatever the grade. **Category:** A04.
- **Location:** `T994.patch` lines 60 to 62 (`validation-gates`) and lines 18 to 21 (`orchestrator`).
- **What can happen:** The rows call a change "Small" if it touches "only text". Agents, skills, commands and rules are text. A change to the blocking route in `poc-orchestrator`, to the merge rules in `git-workflow`, or to the permission statements in `docs/wiki/mcp-servers.md` (their main place since T984) could merge without a Tech Lead and without the OWASP checklist. The first row also leaves out output encoding, database queries, file uploads, outbound requests, security headers, security logging and personal data.
- **Fix 1.** Replace patch lines 60 to 62 with:

```text
| **Security-relevant** | authentication, authorization, sessions, input validation, output encoding, database queries, file uploads, outbound requests, cryptography, secrets, personal data, security headers, security logging; agent permissions or tool lists, MCP servers; CI/CD, containers, infrastructure, installers, release scripts; dependencies or lockfiles; a security rule, or any instruction to an agent about permissions, reviews, gates, approvals, branches, merges, releases or secrets; a document that is the main place of a security statement; a test or baseline that guards any of these | Implementation gate (Tech Lead) and a Security Engineer review with the OWASP Top 10 checklist (`security-guidelines` § Security Review Workflow) |
| **Normal** | anything else that changes behaviour; the text of agents, skills, commands and rules is behaviour | Implementation gate (Tech Lead) |
| **Small** | only documentation for people, comments, formatting or tests, nothing from the first row, and one revert undoes it | One recorded check by someone who did not write the change (the orchestrator, or another agent if the orchestrator wrote it): read the whole diff, run the tests, confirm that no file belongs to the first row, note the class, the commit and the result in the plan |
```

- **Fix 2.** Replace patch lines 20 and 21 with:

```text
+- Security-relevant: also delegate to `@security-engineer`: "Review this change against the OWASP Top 10. Produce VERDICT."
+- Small: someone who did not write the change reads the whole diff, runs the tests and notes the class, the commit and the result in the plan.
```

- The new rows keep every term that the patch's test looks for. I did not run it.

### SEC-T995-04: the path list of ADR-018 is incomplete, and two of its sentences contradict each other

- **Severity:** SECURITY:MEDIUM. **Category:** A04.
- **Location:** `docs/decisions/ADR-018-review-depth-by-risk.md` lines 33, 37 to 44 and 46. The record is still Proposed, so it can change before the user decides.
- **What can happen:** A change to the gate rules, the merge rules or the pipeline templates gets no security review, because its path is not on the list. A hand edit in an installed folder, for example in `.claude/rules/`, also counts as small. And if the top-level session wrote the change, line 33 lets it check its own work, while line 46 forbids that.
- **Fix 1.** Replace lines 37 to 44 with:

```text
- `.gitlab-ci.yml`, `.gitlab/`, `ci/`, `scripts/`, `Makefile`
- `implementation/scripts/`, `implementation/runtime/`, `implementation/platforms/`, `implementation/_extras/`, `implementation/knowledge/mcp/`
- the rules `security-guidelines`, `git-workflow` and `poc-guidelines`
- the agents `security-engineer`, `poc-security-engineer`, `orchestrator`, `poc-orchestrator`, `tech-lead`, `release-manager` and `devops-engineer`, and the `tools:` and `agents:` lines of any agent
- the skills `validation-gates`, `code-review`, `worktree-isolation` and `release-workflow`, and the commands `security-audit` and `code-review`
- `implementation/AGENTS.md`, `CLAUDE.md`, `implementation/PREREQUISITES.md`, `implementation/SECURITY.md`, `docs/wiki/mcp-servers.md`, `docs/wiki/mcp-pin-bump-checklist.md`
- every dependency file, lockfile and version pin
- decision records on reviews, gates or findings, and the accepted risks in `docs/tracked-debt.md`
- a test, or a file in `tests/_baselines/`, that guards any of these
- a hand edit in a generated or installed folder or MCP configuration (`implementation/.*`, `.claude/`, `.cline/`, `.clinerules/`, `.github/`, `.opencode/`, `.mcp.json`, `.vscode/mcp.json`, the root `AGENTS.md`)

A file that the generators or the installer wrote unchanged takes the class of its source. Every other file under `implementation/knowledge/` is at least Normal. One such file makes the whole merge request security-relevant. If the class is unclear, the higher one applies.
```

- **Fix 2.** Replace line 33 with:

```text
| Small | only documentation for people, comments, formatting or tests, nothing from the list, and one revert undoes it | one recorded check by someone who did not write the change (the top-level session, or another agent if the top-level session wrote it): read the whole diff, run the tests, note class, commit and result in the plan |
```

### SEC-T995-05: the path patterns of the security rule miss common code and configuration files

- **Severity:** SECURITY:LOW. **Category:** A04.
- **Location:** `T987.patch` line 49.
- **What can happen:** An agent that opens only a `Makefile`, a `.cshtml` page, a C file, an `nginx.conf` or a `.tfvars` file does not get the checklists.
- **Fix.** Replace patch line 49 with:

```text
+applyTo: "**/{Dockerfile*,Containerfile*,Makefile,Jenkinsfile,Gemfile,go.mod,requirements*.txt,*.ts,*.tsx,*.mts,*.cts,*.js,*.jsx,*.mjs,*.cjs,*.vue,*.svelte,*.astro,*.html,*.py,*.java,*.cs,*.cshtml,*.razor,*.go,*.rs,*.rb,*.erb,*.php,*.jsp,*.swift,*.kt,*.kts,*.gradle,*.scala,*.dart,*.ex,*.exs,*.c,*.h,*.cc,*.cpp,*.hpp,*.sql,*.graphql,*.prisma,*.sh,*.bash,*.ps1,*.psm1,*.bat,*.cmd,*.tf,*.tfvars,*.hcl,*.bicep,*.yml,*.yaml,*.toml,*.json,*.xml,*.ini,*.cfg,*.conf,*.config,*.properties,*.tpl,*.j2}"
```

### SEC-T995-06: the recovery can drop the commit when another branch is checked out

- **Severity:** SECURITY:LOW. **Category:** A08.
- **Location:** `T985.patch` lines 442 to 460 and 473.
- **What can happen:** Step 1 creates the new branch from the current position, not from `develop`. If another branch is checked out, step 1 still succeeds, and step 2 then moves `develop` away from the commit. No branch holds it any more; only the reflog does. The sentence "from then on the commit is on the new branch" is then false. The old procedure had a comparison step that could show this.
- **Fix 1.** Replace the command block with:

````text
```bash
# 1. Keep the commit on a new branch. Uncommitted changes come along.
git switch -c <new-branch-name> develop

# 2. Set the local protected branch back to the remote one, only if the new branch holds the commit.
git fetch origin
git merge-base --is-ancestor develop <new-branch-name> && git branch -f develop origin/develop

# 3. Push the new branch, then open a merge request.
git push -u origin <new-branch-name>
```
````

- **Fix 2.** Replace patch line 473 with:

```text
+For a commit on `main`, write `main` instead of `develop` in steps 1 and 2. If step 1 fails, stop and do not run step 2.
```

- The block contains none of the words that the patch's test forbids. I did not run the test.

### SEC-T995-07: the task label is printed without cleaning

- **Severity:** SECURITY:LOW. **Category:** A09.
- **Location:** `T983.patch` lines 120 and 121.
- **What can happen:** A line break in a task description can forge a second `[meter]` line, which is then copied into the plan as measured. Terminal control characters reach the user's terminal.
- **Fix.** Replace patch line 121 with:

```text
+    label = f"{meta.get('agentType', 'agent')}: {str(meta.get('description', ''))[:60]}"
+    return "".join(char if char.isprintable() else " " for char in label)
```

- Not a security point, but in the same file: patch line 67 calls `record.get` also when `record` is not a JSON object, and then stops with an error. This avoids it: `if not isinstance(message, dict) or record.get("type") != "assistant":`.

### SEC-T995-08: one reason and one warning are lost

- **Severity:** SECURITY:LOW. **Category:** A05.
- **Location:** `T984.patch` line 24 (deleted text) and line 28 (new text).
- **What can happen:** Without the reason, someone may add a fetch server again. Without the warning, a reader of `AGENTS.md` adds `playwright-local` and does not know that it can open internal addresses.
- **Fix 1.** In `docs/wiki/mcp-servers.md` line 29, replace the first sentence with:

```text
The `fetch` server was removed in v8.0.0 (audit SEC-T646-01): it followed redirects blindly.
```

- **Fix 2.** Replace patch line 28 with:

```text
+- The `playwright` server blocks local addresses, so opening a local dev server fails with `ERR_BLOCKED_BY_CLIENT`. For local apps add your own second entry named `playwright-local`. It has no address restriction: use it only for your own pages on a development machine and remove it afterwards (see the link).
```

### SEC-T995-09: nothing that always loads points to the PoC rule

- **Severity:** SECURITY:LOW. **Category:** A04.
- **Location:** `T986.patch` lines 91 and 92 and lines 115 to 120. On Cline the new pointers of this patch do not exist.
- **What can happen:** PoC work starts without a hypothesis and without debt tags, so a shortcut in a security control is not recorded. The control itself stays required.
- **Fix.** Add one line at the end of § Team Model in `implementation/AGENTS.md`:

```text
- PoC work: read the `poc-guidelines` rule in your platform's rules folder first. It does not load by itself.
```

### SEC-T995-10: the checkpoint rule has no exception for a leaked secret

- **Severity:** SECURITY:LOW. **Category:** A02.
- **Location:** `T989.patch` lines 55, 56 and 85.
- **What can happen:** "Do not edit, shorten or delete one" also forbids removing a secret or personal data that got into a checkpoint. An agent that follows the rule leaves it there.
- **Fix 1.** Replace patch line 85 with:

```text
+1. **Keep every checkpoint in full.** Do not edit, shorten or delete one. One exception: if a secret or personal data got into a checkpoint, tell the user at once (a secret must be revoked) and replace only that value with `[value omitted]`, through the normal merge request.
```

- **Fix 2.** Replace patch lines 55 and 56 with:

```text
+checkpoint." Rewriting or shortening a checkpoint that is already written
+destroys the record and is a protocol violation (one exception: § Keep and
+Read Old Checkpoints, item 1).
```

### SEC-T995-11: three sentences still name removed servers

- **Severity:** SECURITY:LOW. **Category:** A05.
- **Location:** lines that `T991.patch` leaves unchanged: patch line 219 (`implementation/SECURITY.md` line 52), and `docs/wiki/mcp-servers.md` lines 95 and 237.
- **What can happen:** A reader believes that the harness still ships these servers and their grants.
- **Fix.**

| File | Old | New |
|---|---|---|
| `implementation/SECURITY.md` line 52 | `(Hugging Face, Supabase, the local file system and git repositories)` | `(for example Hugging Face and Supabase)` |
| `docs/wiki/mcp-servers.md` line 95 | ``(`gitlab`, `memory`, `sequential-thinking`, `playwright`)`` | ``(`gitlab`, `memory`, `playwright`)`` |
| `docs/wiki/mcp-servers.md` line 237 | ``` `context-retriever`, `filesystem`, `git`, `supabase` and `toolradar` ``` | ``` `context-retriever`, `supabase` and `toolradar` ``` |

## 4. How to meet the conditions

1. Rebuild the patch, and every later patch whose context changes. Update the patch ids in `docs/artifacts/plan-237-patches/README.md` and the expected numbers in the briefs.
2. If a rebuilt patch contains the replacement texts of this review word for word, the condition is met. A diff between the old and the new patch is enough proof, and no new review is needed.
3. Any other wording needs a short re-check of the changed lines by the Security Engineer.
4. A patch that changes only in its context lines needs no new review. Show that with the same kind of diff.
5. D needs both fixes, the user's decision on ADR-018, and then a re-check.

One advice for T990 and T991, without a grade: step 5 of these briefs checks only the number of changed paths. Read the list of paths too, because a wrong file can hide behind a correct number.

## 5. What I did not check

- I had no shell. I did not apply a patch, run a test, a generator or a gate, or recompute a patch id. Statements such as "the test proves" come from reading the test.
- I did not run the replacement texts against the documentation tests.
- I did not see the generated platform folders, the registry or the drift lists that the patches will produce.
- I did not read in full: `scripts/install.sh`, `implementation/scripts/sync.mjs`, `scripts/merge-mcp-json.py`, `implementation/runtime/handoff/validator.py`, and the source of the `rm` guard.
- I did not observe live behaviour on Opencode, GitHub Copilot or Cline. Whether Copilot loads a scoped rule when a file is only read is not stated on the vendor page that I read.
- I did not compare the other task briefs of the plan with their patches.
- T992 and T993 have no patch, so they are not part of this review.
- No dependency audit: the patches add no package and change no version.
- I did not open `tests/golden/held-out/`, any `.env*`, credential or token file, or the user's settings files.

## VERDICT: FAIL

This is the overall verdict, and only merge request D causes it. Merge request A: CONDITIONAL_PASS. Merge request B: CONDITIONAL_PASS.

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 4 | 0 | 4 |
| LOW | 7 | 0 | 7 |

### Justification

- **D fails.** Its text lets a security-relevant change merge without the OWASP checklist that § Security Review Workflow, step 1, requires (SEC-T995-03). The path list for this repository has the same gap (SEC-T995-04). A required control that a change leaves out gives FAIL, whatever the grade.
- **A passes with a condition.** The full security rule stays unchanged in content. Its short copy must get the same meaning before it becomes the only text that most sessions see (SEC-T995-01).
- **B passes with a condition.** The denials for the 13 shipped servers hold. The documents must tell users what changes for a server that they keep (SEC-T995-02).

### Conditions (for A and B)

- SEC-T995-01: owner=@orchestrator, remediation=rebuild T987 with fixes 1 to 3, deadline=before the merge of A
- SEC-T995-02: owner=@orchestrator, remediation=rebuild T991 with fixes 1 and 2, deadline=before the merge of B
- Low findings, not conditions: SEC-T995-05 to SEC-T995-10 belong to A, SEC-T995-11 to B. owner=@orchestrator, remediation=take the replacement texts in the same rebuild, or record them in the tracked-debt register; deadline=next sprint

### Blockers (for D)

- SEC-T995-03: a security-relevant text change can pass as "Small", severity=SECURITY:MEDIUM, affected_assets=[`implementation/knowledge/skills/validation-gates/SKILL.md`, `implementation/knowledge/agents/orchestrator.md`], owner=@orchestrator, retry=0, escalation=user
- SEC-T995-04: incomplete path list and contradictory author rule, severity=SECURITY:MEDIUM, affected_assets=[`docs/decisions/ADR-018-review-depth-by-risk.md`], owner=@orchestrator, retry=0, escalation=user

### OWASP Coverage

"Reviewed" means for the changes in the patches, not for the whole project.

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 1 |
| A02: Cryptographic Failures | Yes | 1 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 5 |
| A05: Security Misconfiguration | Yes | 2 |
| A06: Vulnerable Components | Yes (pins only, no audit run) | 0 |
| A07: Auth Failures | Yes (token guidance in T984) | 0 |
| A08: Data Integrity Failures | Yes | 1 |
| A09: Logging & Monitoring | Yes | 1 |
| A10: SSRF | Yes (`fetch` and `playwright-local` texts) | 0 |

## Gate Verdict: Security review of the plan-237 patches

**Gate:** security
**Executor:** security-engineer
**Date:** 2026-12-20
**Target:** T995, the patches of plan-237 (merge requests A, B and D)

### Verdict: FAIL

By merge request: A CONDITIONAL_PASS, B CONDITIONAL_PASS, D FAIL.

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| 1 | SECURITY:MEDIUM | security | SEC-T995-01: the core in `AGENTS.md` is narrower than the rule (T987, A) | Replace the core, the Rails text and the ceilings |
| 2 | SECURITY:MEDIUM | security | SEC-T995-02: a kept `filesystem` or `git` server becomes open on Opencode (T991, B) | Replace the migration text and correct `implementation/PREREQUISITES.md` |
| 3 | SECURITY:MEDIUM | security | SEC-T995-03: a security-relevant text change can pass as "Small" (T994, D) | Replace the three rows and the orchestrator lines |
| 4 | SECURITY:MEDIUM | security | SEC-T995-04: the path list is incomplete (ADR-018, D) | Replace the list and the "Small" row |
| 5 | SECURITY:LOW | security | SEC-T995-05: path patterns too narrow (T987, A) | Replace the `applyTo` line |
| 6 | SECURITY:LOW | security | SEC-T995-06: the recovery can drop a commit (T985, A) | Start the branch from `develop` and check before the reset |
| 7 | SECURITY:LOW | security | SEC-T995-07: label printed without cleaning (T983, A) | Replace characters that cannot be printed |
| 8 | SECURITY:LOW | security | SEC-T995-08: one reason and one warning lost (T984, A) | Restore both |
| 9 | SECURITY:LOW | security | SEC-T995-09: no pointer to the PoC rule that always loads (T986, A) | Add one line to § Team Model |
| 10 | SECURITY:LOW | security | SEC-T995-10: no exception for a leaked secret in a checkpoint (T989, A) | Add the exception |
| 11 | SECURITY:LOW | security | SEC-T995-11: removed servers still named (T991, B) | Correct three sentences |

### Conditions (if CONDITIONAL_PASS)

- [ ] SEC-T995-01 fixed as in § 3. Owner: orchestrator; due: before the merge of A
- [ ] SEC-T995-02 fixed as in § 3. Owner: orchestrator; due: before the merge of B

### Summary

A and B are sound and may merge once their one medium finding each is fixed with the given text. D may not merge: its review classes would let security-relevant text changes skip the required checklist. It needs new text, the user's decision on ADR-018, and a re-check.
