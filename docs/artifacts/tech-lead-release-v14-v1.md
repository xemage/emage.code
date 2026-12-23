# Artifact: tech-lead-release-v14-v1.md

> Immutable once produced; a revision is `tech-lead-release-v14-v2.md`.

# Tech lead review of the release v14.0.0 (T1020)

## Metadata

- **Executor:** tech-lead, read-only. I changed no source, release file, document or ledger. This file is the only one that I wrote, on `agent/tech-lead/T1020`.
- **Gates:** Implementation and Architecture of the release (skill `validation-gates`). **Date:** 2026-12-23.
- **Target:** `release/v14.0.0` at `6c333609`. After the audit: `0db3c1c7..6c333609` (87 files, +2,651/-166), read by area. Whole range: `v13.0.0..6c333609` (783 files, +59,587/-5,977), read where the release document depends on it. T1014 read the range up to `0db3c1c7`.
- **Based on:** `docs/tasks/task-T1020.md`; `docs/plans/plan-241-release-v14.md` (Addenda 1 to 6); `docs/releases/v14.0.0.md` (T1018, `6bbe2a30`); `docs/artifacts/release-next-audit-v3.md` (T1014, "the audit"); `docs/tasks/task-T1018.md`; `docs/tracked-debt.md`; `docs/artifacts/tech-lead-release-v13-v1.md` (form).
- **The user's words:** "Accept for v14.0.0 (Recommended)", 2026-12-23, once for SEC-T660-01 and once for SEC-T665-01 (plan-241 Addendum 4).
- **Decision IDs:** ADR-011, ADR-015, ADR-016, ADR-017, ADR-018, ADR-019.
- **How claims are marked:** "run" is a check of this repository on `6c333609`. "Tried" is the installer or the generator on sample projects in a throwaway folder (Python 3.12.3, Node 24.19.0). "Read" is from the named source and was not run. A line number without a file is a line of `docs/releases/v14.0.0.md`.
- **Two scales:** "gate" is the severity of skill `validation-gates` (critical, high, medium, low). "Review" is the level of skill `code-review` (Must Fix, Should Fix, Nice to Have). Neither is a security grade; those are T1021's.

## Verdict: CONDITIONAL_PASS

- **The change is sound.** No code has to change before the tag. B-1 to B-7 match the code, and none is missing. The architecture is as accepted.
- **The release document is true in nearly every statement that I could check, and a user can follow it.** One gap must be closed before the tag. A user of Cline who follows the document keeps the old `gitlab` and `playwright` servers, while the document says that the update installs the new ones (TL-T1020-01).
- **Three findings are about security** (TL-T1020-02 to -04), and TL-T1020-01 has a security consequence. They have no grade here. T1021 grades them.
- **The other ten** are low on the gate scale. Nine of them are texts of the release document, one is about other files.
- **Why not FAIL:** TL-T1020-01 is high on the gate scale, because it must be corrected before the release. That scale allows CONDITIONAL_PASS for such a finding outside the security category when its mitigation is documented. It is: the text, the owner and the due point are here, `docs/wiki/cline-setup.md:126-132` has the step already, and the release verdict comes after the commit that corrects the text. No finding is a Must Fix. The code has no defect, and a user of Cline is not worse off than with v13.0.0. If T1021 grades the consequence HIGH, the verdict is FAIL until it is fixed.
- **All texts are ready to use** (section 10). I put them into a trial copy together: `verify-release-docs.py` prints the same 13 pending verdict lines and nothing else, and the document grows from 35,489 to 37,537 bytes. That of v13.0.0 has 54,344.

## What I ran

- `check-version-consistency.py`: PASS, v14.0.0. `generate-registry.py --check`: up to date. `sync.mjs --check`: no drift, 440 files. `check-maturity.py`: 80 components, 0 fail, with the numbers of K-1.
- `verify-release-docs.py --tag v14.0.0`: only the 13 pending verdict lines.
- Ten test modules, 372 tests, OK, 1 skipped: `test_merge_mcp_json_guards`, `test_mcp_package_pins`, `test_mcp_server_denials`, `test_mcp_grant_pins`, `test_blocked_origins_matcher`, `test_root_install_parity`, `test_ci_hash_pins`, `test_context_size`, `test_mcp_platform_conformance`, `test_link_integrity`. The full suite is T1019's.
- Function sizes of the changed Python files: within the limits, except one new test function of 51 lines (limit 50). Not worth a finding.
- Tried: the update from v13.0.0 on the four older platforms with changed entries, `all`, `codex`, `antigravity`, each refusal, the rollback and the way forward again, ten forks for `sync.mjs`, and the installer with Python 3.10.20.

## 1. After the audit: PASS

| Area | Result |
|---|---|
| T1025, `scripts/merge-mcp-json.py` | Correct. Only `GITLAB_PERMISSION_MODE` of `gitlab` is compared, against the fixed order `readonly`, `modify`, `full`. A stricter value stays, every other one is replaced, and both are named without the value. If a later release generates a stricter value, that one wins. Six new tests cover the five JSON files, unknown values and wrong places (run, tried) |
| T1023, Playwright 0.0.87 and Node 26.15.1 | The same 25 tools as before (T1023's list). No test became weaker: the tests changed the version and one name, and gained a check that every blocked address is plain ASCII. No old pin is left in a generated file (run, read) |
| T1016 and T1024, texts | They match the release document: who can read the token, `readonly` on Codex, what a hostile folder can do (read) |
| Root refresh, 20 paths | The root equals the generated files, and the drift list is empty (`test_root_install_parity`, run). The user's words are in `tests/_baselines/root-install-drift.json` |
| Release branch | Nine version markers, all v14.0.0 (run) |

**The two passages that changed after T1018:**

- `docs/tracked-debt.md:107`, `:108`: correct. The path of the older release document became "of that version's release document". The sentence still begins with "For v13.0.0:", so it stays clear. The new acceptance is quoted with the user's words, the date, Addendum 3, `aa812aec`, Addendum 4 and T1016, version 2.
- `docs/wiki/mcp-servers.md:42-54`: correct against the vendor page (`code.claude.com/docs/en/mcp`, read 2026-12-23). An entry in the user's own settings wins over the project's file, and "the entire server entry from that source is used". The passage leaves out one consequence (TL-T1020-03).

## 2. The whole range together: PASS

- **No two changes contradict each other.** ADR-019 D1 to D6 hold in the generated files. The 28 Antigravity agents have `inheritMcp: false` and no MCP tool in their list. The 28 Codex agents begin with "Limits of this role" and switch off apps, plugins and the request for more permissions. On Codex six servers ask before each call, and `.codex/config.toml` holds only `mcp_servers` (read). ADR-018 and the texts of MI-8 agree. T1025 does not touch the merge provenance of ADR-002.
- **Old texts:** I searched the living documents for old pins, old Node and Python floors, "four platforms", removed servers and token budgets (`git grep`, run). What is left is history or an update step, except four places (TL-T1020-14).

## 3. Breaking changes: PASS

| No. | Proof | Result |
|---|---|---|
| B-1 | Tried on four platforms with changed entries | True |
| B-2 | Read in the code of `@zereight/mcp-gitlab` 3.1.2: five settings, `Removed configuration detected` | True |
| B-3 | Tried: 91 and 38 files, and the refusals | True |
| B-4 | Read: 13 of the 18 installed commands have `disable-model-invocation: true` | True |
| B-5 | Read: `implementation/PREREQUISITES.md:4-5` | True |
| B-6 | Tried with ten forks | True, but "three cases" are too few (TL-T1020-07) |
| B-7 | Read: revision 1259 instead of 1247. Tried: the installer's note | True |

**None is missing.** The installer has only new options. The generated configurations differ only as the document says. The only deleted file that a project had is `.github/hooks/post-edit-reminder.json`. The GitLab server has the same 24 tool sets and the same 38 default tools in both versions (read in both packages). The merge requests at :188 and the ids and tasks of the changelog are correct.

## 4. The Migration Guide by hand (TL-T780-09)

| Item | How | Result |
|---|---|---|
| Steps 1 to 4 | Tried on Claude Code, GitHub Copilot, Opencode, Cline and `all` | True for the files of the project. Cline needs one more step (TL-T1020-01) |
| MI-1 | Tried, also without the installer's record and with `--force-prune-keys` | True, except the last sentence of :82 (TL-T1020-02) |
| MI-2 | Tried: `readonly` stays, an older installer changes it back, old flags go without a message, a change in the Codex block is lost. Read: code of 2.2.5 and 3.1.2 | True. TL-T1020-01 and -04 |
| MI-3 | Tried, also the loop and Python 3.10.20 (`all` and `codex` stop with the quoted message, the project stays unchanged) | True. The list is not complete (TL-T1020-06) |
| MI-4 | Read: `PREREQUISITES.md`, both packages, the installer | True |
| MI-5 | Read: the generated commands, two vendor pages | The commands are right. Tools on demand: TL-T1020-03 and -05 |
| MI-6, MI-8 | Read: the shipped rules, skills and `AGENTS.md` | True |
| MI-7 | `git diff`: only the two templates changed | True. One clause is not needed (TL-T1020-13) |
| MI-9 | Read: both guides, the generated files | True, except :161 (TL-T1020-11) |
| MI-10 | Tried: the installer prints the command | True |
| MI-11 | Tried with ten forks on both generators | True. TL-T1020-07 |
| MI-12 | All eight lines of `scripts/install.sh` read again (section 6); `scripts/check-git-ca-pin.sh:65-66`, `:117`; `.gitlab-ci.yml` | True |
| MI-13 | Compared with v13.0.0 | True |
| Rollback Plan | Tried for Claude Code, GitHub Copilot and `all`, then forward again | True |

## 5. What the document must not claim: PASS

All 16 points of § 11 of the audit are respected, points 1 and 7 as T1018's brief changes them:

| Point | Where the document has it right |
|---|---|
| 1 Codex, Antigravity | :5, :40, :61, :160, :240. Seen in Codex: the skill list and the server list only |
| 2, 3 Benchmark, tokens | :36 to :39, with the limits in the same place |
| 4 13 of 18 commands | :54, :141 |
| 5, 6 Removed servers, Opencode | :82, :85 |
| 7 `readonly`, three tools | :108 to :110 |
| 8 Other assistants after `all` | :120, :241 |
| 9 What a project receives | :61; links go to GitLab |
| 10, 11 Node and Python | :29, :134, :137 |
| 12 The removed Copilot hook | :202, "most likely never ran" |
| 13, 14 Acceptances, SEC-T973-03, CI, test tag | :208, :233, :256, :258 |
| 15 Advisories of `server-memory` | :242 |
| 16 Who can read the token | :225 to :230 |

The browser is not called current or fully patched (:172, :243). Neither new assistant is called tested, verified or supported.

## 6. Lines, numbers and batch Q: PASS

- **Lines of `scripts/install.sh`** (item 4): `:200`, `:205`, `:209`, `:1397`, `:1400`, `:1404`, `:1418` and `:1434` hold what :183 says. No message of the installer names v14.0.0 (read).
- **Text sizes** (:35): 59,327 to 24,345 and 51,965 to 28,140 characters, `scripts/context_size.py` (run). What the second pair leaves out: TL-T1020-08.
- **Benchmark** (:36, :37): 9.23, 6.94 and 5.44 USD; 0.166 and 0.087 USD per small task: `docs/benchmarks/tb-delta-pilot-v2.md:31`, `:64`, `:116-117`. 25 %, 28 %, 9 % and 17 % computed again. **Tokens** (:39): `docs/plans/plan-240-codex-antigravity.md:63`.
- **Files** (:114, :298): 91 + 38 = 129 (tried). **Dates** (:255): 2026-12-12 + 120 days = 2027-04-11 (computed).
- **Known Issues:** K-16's table equals items 49, 57 and 59. "9 of the 27 skills" is right (compared). Every id that was dropped is a closed one, and the four new ones are K-49 to K-52. The commits `aa812aec`, `ced57aa8` and `9f765ab7` exist and hold what the document says. The 16 links to this repository lead to an existing file and heading.

| Batch Q | Result |
|---|---|
| TD-T723-01 | Met: the eight lines above |
| SEC-T735-08 | Met: both questions name v14.0.0, the plan and the review on 2027-01-28 (plan-241 Addendum 3) |
| SEC-T735-09 | Met: the document has no sentence that points to a template |
| TL-T780-09 | Met: section 4 |
| TL-T821-01 | Met at :232. T1022 must do the same in its Conditions line |

## 7. Items 15 and 18: PASS

- **Item 15:** `allow_failure: true` stands only at `.gitlab-ci.yml:96` and `:271`, on jobs that do not run on a tag. No tag job has it.
- **Item 18:** the list of jobs is the same as in v13.0.0, so no new job needs a condition. `test_ci_hash_pins` passes (run).

## 8. The reader: PASS

- **What stops, and what to do:** the table under Breaking changes answers this in under a minute. Each row starts with the condition that concerns the reader and ends with the step.
- **Shorter than v13.0.0:** 35,489 bytes and 5,433 words against 54,344 and 7,609. The mean sentence has 11 words against 15, and 4 sentences have more than 35 words against 44.
- **Said twice:** only a table row and its step, and the warning that no agent has run in the new assistants (Summary, Highlights, K-20). Both are useful there.
- **For a user of Cline the document is not enough:** TL-T1020-01 and TL-T1020-10.

## 9. Security checklist

The release touches security-sensitive code: the merge script, the versions of two servers, and what agents may do. T1021 is the Security gate. This is the checklist that skill `code-review` asks of me, for the change after the audit and for the release document. T1024 has reviewed the code of T1025 and T1023.

| OWASP | Result |
|---|---|
| A01 Access control | Code: none. A stricter `readonly` stays, and no agent gained a tool (`test_mcp_grant_pins`, run). Text: TL-T1020-02, -04 |
| A02 Cryptography | Not applicable: nothing changed |
| A03 Injection | None. The merge script starts no program, and its new note prints only fixed names |
| A04 Design | None. The stricter value wins, and an unknown value never counts as stricter |
| A05 Configuration | None. No generated default became wider after the audit. What Opencode no longer denies for a server that the user keeps is at :82 |
| A06 Vulnerable components | `gitlab` and `playwright` move to versions without a known advisory (T1015, T1023). K-51 names those of `server-memory`, and K-52 the limit of the browser. Text: TL-T1020-01, -03 |
| A07 Login and tokens | No change. The two accepted findings are in K-16, for v14.0.0 only |
| A08 Integrity | None. Exact versions (`test_mcp_package_pins`) and checksums of the registry (run) |
| A09 Logging | None. The notes hold names and no values (`test_the_notes_hold_names_only`, run) |
| A10 Server-side requests | None. The list of blocked addresses is unchanged and was tested against the new matcher (`test_blocked_origins_matcher`, run) |

## 10. Findings

The release manager decides on the words and writes them; I have not edited the release document (item 11). Texts are given as old and new. **Shared places:** the security review T1021 also has texts for :77 to :82, :143 and :297 and for `docs/wiki/mcp-servers.md:47-48` and `:214`. Mine for :82, :143 and `:47-48` are marked "shared". I have none for :297 and `:214`.

### TL-T1020-01. Gate: high. Review: Should Fix. Cline keeps the old servers, and the document says otherwise

- **Place:** :71 (step 4), :95 (MI-2) and :293 (Rollback Plan).
- **What is wrong:** :95 says "The update installs the new version. You have work only if you added settings of your own". This is not so for Cline. Cline reads only its own configuration for all projects. The file in the project is a copy that a person merges by hand.
- **Proof:** :83 of the document itself; `docs/wiki/cline-setup.md:64-80`, `:126-132`; `README.md:60`. The audit has the step (`release-next-audit-v3.md:157`), and the document lost it. The installer prints no hint for Cline (tried).
- **Effect:** the user goes on starting `gitlab` 2.2.5 and `playwright` 0.0.83, with the flaws of MI-2 and MI-10, and believes that they are gone. T1021 judges this consequence.
- **Fix:** for Cline only the two version numbers changed between v13.0.0 and v14.0.0 (`git diff`, `implementation/.cline/mcp.json`). Changing them by hand is safer than copying the entries, which would replace a user's own `readonly`.

Step 4, after "do MI-10 if you use the browser.", insert:

```text
**With Cline,** also change two versions in Cline's own configuration (MI-1 says where it is): `@zereight/mcp-gitlab@2.2.5` to `@zereight/mcp-gitlab@3.1.2`, and `@playwright/mcp@0.0.83` to `@playwright/mcp@0.0.87`. Cline does not read the file in your project, so without this step it goes on starting the old versions (not tried).
```

:95, in place of "The update installs the new version. You have work only if":

```text
The update installs the new version; only in Cline you change it by hand (step 4). With the other assistants you have work only if
```

For the same reason, at the end of step 1 of the Rollback Plan (:293):

```text
With Cline, also change the two versions of step 4 back by hand.
```

### TL-T1020-02. Security, no grade, for T1021. Who can use a server that the user keeps

- **Place:** :82, last sentence (shared): "With the other assistants only your main session can use the server."
- **What is wrong:** on Claude Code the built-in agents can use it too, and so can the user's own agents that have no list of tools.
- **Proof:** vendor page `code.claude.com/docs/en/sub-agents` (read 2026-12-23): Explore and Plan "includes Bash and MCP tools"; "Subagents inherit the built-in tools and MCP tools available in the main conversation".

In place of this sentence:

```text
On Claude Code, GitHub Copilot and Cline no agent of emage.code can use the server. Your main session can, and on Claude Code also the built-in agents and your own agents that have no list of tools.
```

### TL-T1020-03. Security, no grade, for T1021. An own entry gets no more updates

- **Place:** :143 (MI-5) and `docs/wiki/mcp-servers.md:47-48` (both shared).
- **What is wrong:** both advise an entry in the user's own settings and do not say that an update never changes it. Done for `gitlab` or `playwright`, it silently keeps an old version and old limits. That is the state that this release repairs.
- **Proof:** the vendor page of section 1 (the whole own entry is used). The installer writes only the project's `.mcp.json` (read).
- **Fix for :143:** in the text of TL-T1020-05. **Fix for the wiki,** after "in the project's file.":

```text
From then on this entry is yours: an update no longer changes its version or its settings. For a server with a fixed version, such as `gitlab` or `playwright`, change the version yourself at each release.
```

### TL-T1020-04. Security, no grade, for T1021. The three GitLab tools are new, and the document does not say so

- **Place:** :110: "Three tools stay allowed with `modify`".
- **What is wrong:** "stay" sounds like the old state. The update brings these tools.
- **Proof:** none of the three names is in the code of 2.2.5; all three are in the code of 3.1.2 (searched in both packages). `docs/wiki/mcp-servers.md:103` says "new in 3.x".

In place of the start of :110, up to "can weaken" (the rest stays):

```text
- **`modify`, the value that emage.code sets, does not block three tools that are new in this version.** `update_protected_branch`, `rebase_merge_request` and `update_file_patch` can weaken
```

A hint for the known point about Codex's TOML form: a Codex user does not need the line. The entry of emage.code offers 44 tools there, also to the main session, and the three are not among them (`.codex/config.toml`; `docs/wiki/codex-setup.md:142`). Moving the table only for this line would end its updates. A text could be: "On Codex you do not need this line: the entry of emage.code offers only the tools that an agent holds, and the three are not among them."

### TL-T1020-05. Gate: low. Review: Should Fix. Tools on demand: wrong cause, and too wide

- **Place:** :39, :143 (shared), :194.
- **What is wrong:** Claude Code loads MCP tools on demand by default, also with v13.0.0. `"alwaysLoad": false` changes only tools that a server's author marked to load at the start. Of our servers this was `context7`, and it makes up the whole saving of 2.2k tokens.
- **Proof:** the vendor page ("Tool search is enabled by default"); `docs/plans/plan-240-codex-antigravity.md:64`; `docs/wiki/mcp-servers.md:42-45`, which has it right.

:39, first sentence (the rest stays):

```text
- **The tools of `context7` no longer load at the start of every session,** on Claude Code.
```

:143, up to the example (with TL-T1020-03):

```text
- **Tools on demand:** Claude Code loads the description of an MCP tool only when it needs it. Until now the tools of `context7` were an exception and loaded at the start of every session. Each server of emage.code in `.mcp.json` now has `"alwaysLoad": false`, which ends this (from Claude Code 2.1.287 on). If you change this to `true`, the next update changes it back without a message. To have the tools of a server from the start, add its entry with `true` to your own settings for this project. Claude Code then uses your whole entry instead of the one in `.mcp.json` ([vendor page](https://code.claude.com/docs/en/mcp); not tried). From then on this entry is yours: an update no longer changes its version or its settings. For a server with a fixed version, such as `gitlab` or `playwright`, change the version yourself at each release. For example, run this in your project:
```

:194:

```text
- Claude Code no longer loads the tools of `context7` at the start of a session: MI-5 (T1013; !775).
```

### TL-T1020-06. Gate: low. Review: Should Fix. The installer stops in more than three cases

- **Place:** :114 to :118 (MI-3).
- **What is wrong:** two more cases stop it, and v13.0.0 installed in the first one. (a) `.agents`, `.codex` or a folder in them is a symbolic link, for example `.agents/skills` to `.claude/skills`. (b) `.codex/config.toml` has `mcp_servers = { ... }` in one line.
- **Proof:** tried: exit 1 with `refusing to write through a symlink` (`scripts/install.sh:443`) and `cannot add the emage.code servers` (`scripts/merge-codex-toml.py:197`). With both instructions below the installer then ran.

:114, in place of "It stops and writes nothing in three cases:":

```text
It stops, writes nothing and names the reason, above all in these cases:
```

In place of :118:

```text
- Your `.codex/config.toml` is `not valid TOML`, or has `mcp_servers = { ... }` in one line (`cannot add the emage.code servers`). Correct it, or write each server as a table of its own: `[mcp_servers.<name>]`.
- A symbolic link is in the place of `.agents`, `.codex` or a folder in them, for example `.agents/skills` that points to `.claude/skills` (`refusing to write through a symlink`). Remove the link. The installer makes the folder itself.
```

### TL-T1020-07. Gate: low. Review: Should Fix. Forks: a wrong example and a missing case

- **Place:** :56 (B-6), :178, :179, :181 (MI-11).
- **What is wrong:** agent sources write a tool as `mcp__<server>__<tool>`. The example `filesystem/read_file` is another case and gives the error of the second point. An agent without `description` also stops the generator now.
- **Proof:** `docs/wiki/mcp-servers.md:171`; tried on both generators ("Codex needs a description").

| Line | Old | New |
|---|---|---|
| :56 | "stops in three cases that v13.0.0 accepted" | "stops in some cases that v13.0.0 accepted" |
| :178 | "now stops with an error in three cases:" | "now stops with an error, above all in these cases:" |
| :179 | `filesystem/read_file` | `mcp__filesystem__read_file` |
| after :181 | | "  - An agent has no `description`. Add one." |

### TL-T1020-08. Gate: low. Review: Should Fix. The figure for Opencode leaves something out

- **Place:** :35.
- **What is wrong:** for Claude Code the figure counts the lists of agents and skills, for Opencode it does not, and Opencode sends them too. With them the saving is about 39 %, not 46 %.
- **Proof:** `scripts/context_size.py:75` counts the descriptions only for Claude Code. Counted by me: 5,116 characters for the agents in both versions, 4,766 and 4,723 for the skills, so 61,847 to 37,979. Vendor pages of Opencode, read 2026-12-23: the descriptions of the `skill` and `task` tools hold these lists.

In place of the last sentence:

```text
This does not count the assistant's own prompt or the MCP tools, and on Opencode also not the lists of agents and skills (about 9,850 characters in both versions).
```

### TL-T1020-09. Gate: low. Review: Should Fix. K-20 lost an open check

- **Place:** :240.
- **What is wrong:** K-20 of v13.0.0 also named "the Cline and Opencode platform identity of v11.0.0 M-4". The new K-20 leaves it out and gives no reason. `docs/tracked-debt.md:77` and `:219` point to "the rest of release document K-20", so the check would now stand nowhere.

In place of "and the sandbox of the browser on computers other than our test host.":

```text
the sandbox of the browser on computers other than our test host, and that the server `context-retriever` gives Opencode and Cline only the shared notes that are meant for them (v11.0.0, M-4).
```

### TL-T1020-10. Gate: low. Review: Should Fix. "To start" is not right for Cline and Antigravity

- **Place:** :30.
- **What is wrong:** Cline gets no commands, so `/new-project` does not exist there, and it does not read the MCP file that the installer wrote. Antigravity's file names no environment variable.
- **Proof:** `docs/wiki/cline-setup.md:21-40`; no `new-project` under `implementation/.cline` or `implementation/.clinerules`; `docs/wiki/antigravity-setup.md:104`; `implementation/.agents/mcp_config.json`.

In place of :30:

```text
- **To start,** set the environment variables that are named in the MCP configuration that the installer wrote, for Claude Code `.mcp.json` (Antigravity's file names none: see its setup guide, MI-9). Then type `/new-project "Your idea"` in your assistant, in Codex `$emage-new-project`, in Antigravity `/emage-new-project`. `scripts/install.sh --help` lists every option.
- **With Cline,** first read the [setup guide](https://gitlab.com/em-age/emage.code/-/blob/v14.0.0/docs/wiki/cline-setup.md). Cline gets no commands, and it does not read the MCP file in your project.
```

### TL-T1020-11. Gate: low. Review: Should Fix. Antigravity: not every main session has the MCP tools

- **Place:** :161: "Only your main session has them."
- **Proof:** a session that the user starts as `orchestrator` or `poc-orchestrator` has no MCP server (`docs/wiki/antigravity-setup.md:61`).

In place of :161:

```text
- **Antigravity: no agent of emage.code has MCP tools.** Only a session with Antigravity's default agent has them, not one that you start as `orchestrator` or `poc-orchestrator`.
```

### TL-T1020-12. Gate: low. Review: Should Fix. The audit does not list every merge

- **Place:** :188: "lists every merge since v13.0.0".
- **Proof:** the audit ends at `0db3c1c7`, !775 (`release-next-audit-v3.md:8`). !776 (`b91e1ac9`) came after it.

In place of these words:

```text
lists every merge from v13.0.0 up to !775. !776 prepared this release.
```

### TL-T1020-13. Gate: low. Review: Nice to Have. A clause without use

- **Place:** :148. `docs/tasks/validate-tasks.py`, `docs/wiki/README.md` and `docs/wiki/home.md` are the same in both versions (`git diff v13.0.0 6c333609 -- implementation/docs` shows only the two templates). That an update does not replace them has no effect now.
- **Fix:** end the sentence after "which still have tables for token budgets."

### TL-T1020-14. Gate: low. Review: Should Fix, after the release. Four old texts outside the release document

Do these after the release. A change of these files right before the tag would make T1019's result old.

| Place | What is old | Fix | Owner (proposal) |
|---|---|---|---|
| `scripts/install.sh:86-89` (`--help`) | "A note on stderr names exactly:" leaves out both notes of T1025 and the removed servers | Name the three notes too, or write "for example" in place of "exactly" | devops-engineer |
| `README.md:126-128`, `:148-150` | "every generator-known key is refreshed": not a stricter `GITLAB_PERMISSION_MODE` since T1025. "every note it prints" is in the Quick Start: `pruned the retired generator server` is not | Add "except a stricter `GITLAB_PERMISSION_MODE` of yours"; add the note to the table at `docs/wiki/quick-start.md:59` | technical-writer |
| `docs/wiki/commands-and-skills-overview.md:31` | "token spend telemetry" | "the measured token use, or 'not measured'" (`implementation/knowledge/commands/sprint-status.md:57-60`) | technical-writer |
| `README.md:58` | Opencode agents "(object `tools`)": all 28 have a `permission` map; it was old in v13.0.0 already | "(`permission` map)" | technical-writer |

## 11. Conditions

| No. | Condition | Owner | Due |
|---|---|---|---|
| C-1 | TL-T1020-01 is corrected in the release document | release-manager | T1022's first commit, before the release verdict |
| C-2 | T1021 grades TL-T1020-02 to -04 and the consequence of -01, and says whether the sentence for `docs/wiki/mcp-servers.md` (TL-T1020-03) has to come before the tag. The release document is corrected as it decides | security-engineer (grade), release-manager (text) | T1022's first commit, before the release verdict |
| C-3 | TL-T1020-05 to -13 are worked in, or the release verdict names what is left out | release-manager | T1022's first commit |
| C-4 | K-32 and K-36 (:256) carry the result of the test tag `v14.0.0-gate.1` (already in T1022's brief) | release-manager | T1022's first commit |

**Tracked, not a condition of this gate.** The orchestrator records both in `docs/tracked-debt.md` or as a task:

- TL-T1020-14: owners as in its table; due in the first merge request after the release.
- The sentence for `docs/wiki/mcp-servers.md`, unless T1021 asks for it before the tag: technical-writer (proposal); due as TL-T1020-14. T1022 may change only the release document, so it cannot do this.

**On the day of the tag:** a green pipeline on the tip of the release branch; no `gate` tag on the remote (the user deletes it); the tag by 2027-01-27 (K-16); no known attack on a Chrome flaw that was fixed after 2026-12-09 (SEC-T1024-03).

## Gate Verdict: Architecture Review

**Gate:** architecture. **Executor:** tech-lead. **Date:** 2026-12-23. **Target:** `release/v14.0.0` at `6c333609`.

### Verdict: PASS

The generated files follow ADR-019 D1 to D6, and the review texts follow ADR-018. The two accepted token findings are recorded as ADR-011 and ADR-015 to ADR-017 ask. No change contradicts an accepted decision. No condition.

## Gate Verdict: Implementation Review

**Gate:** implementation

**Executor:** tech-lead

**Date:** 2026-12-23

**Target:** `release/v14.0.0` at `6c333609`, ranges `0db3c1c7..6c333609` and `v13.0.0..6c333609`

### Verdict: CONDITIONAL_PASS

### Findings

| # | Severity | Category | Description | Recommendation |
|---|---|---|---|---|
| TL-T1020-01 | high | Migration step | With Cline the old servers stay, and the document says otherwise | Section 10; before the release verdict |
| TL-T1020-02 to -04 | T1021 grades | Security, texts | Three statements that are wrong or not complete | Section 10; as T1021 decides |
| TL-T1020-05 to -12 | low | Texts of the release document | Statements that are too wide, or not right for one assistant | Section 10; before the release verdict |
| TL-T1020-13 | low | Text | A clause without use | Section 10 |
| TL-T1020-14 | low | Other documents | Four old texts | After the release |

### Conditions

C-1 to C-4 of section 11.

### Summary

The code can ship as it is. The release document needs the corrected step for Cline before the verdict. The other texts make it more exact.

## VERDICT: CONDITIONAL_PASS

### Reviewed Artifacts

- Implementation: `release/v14.0.0` at `6c333609`; release document `docs/releases/v14.0.0.md` (T1018, `6bbe2a30`)
- Against requirements: `docs/plans/plan-241-release-v14.md` (Addenda 1 to 6), `docs/artifacts/release-next-audit-v3.md`, `docs/tracked-debt.md` (next release checklist)
- Against architecture: ADR-011, ADR-015 to ADR-019

### Decision IDs Referenced

- ADR-011, ADR-015, ADR-016, ADR-017, ADR-018, ADR-019

### Conditions (for CONDITIONAL_PASS)

- [ ] **C-1** TL-T1020-01 corrected. Owner release-manager; T1022's first commit
- [ ] **C-2** TL-T1020-02 to -04 and the consequence of -01 graded by security-engineer, and the texts corrected by release-manager; T1022's first commit. The plan for each: owner release-manager, fix as in section 10, deadline T1022's first commit
- [ ] **C-3** TL-T1020-05 to -13 worked in, or named in the release verdict. Owner release-manager; T1022's first commit
- [ ] **C-4** The result of the test tag in K-32 and K-36. Owner release-manager; T1022's first commit

T1021's verdict governs the security side of TL-T1020-01 to -04. A HIGH or CRITICAL grade stops the release until the finding is fixed.

### Blocking Issues (for FAIL)

- None.

### Merge Authorization

- Merge permitted: Yes, with conditions tracked. C-1 to C-4 are due before the release verdict, and so before the merge. This review merges nothing. The top-level session merges, and the tag and the release need the user's approval.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

## Not checked

- **Any running assistant or MCP server.** What the document says about their behaviour is read, not observed.
- **The full suite and the golden suite** (T1019). `tests/golden/held-out/` was not opened.
- **Pipelines, job logs and the test tag** `v14.0.0-gate.1`.
- **The browser:** no download, and not its size of about 670 MB.
- **`claude mcp add-json`:** I did not run the command of :143.
- **Vendor pages:** I read those of Claude Code (MCP, scheduled tasks, subagents) and Opencode on 2026-12-23. I did not read those of Codex, Antigravity, GitHub Copilot and Cline again; I compared with our guides.
- **Advisories, the Chrome and Node flaws and their dates, OpenSSL in the CI images:** compared with T1015, T1023 and T1024 only.
- **macOS and Windows.**
- **The range before the audit,** beyond what the release document depends on (T1014).
- **The grade of a security finding** (T1021).

[VERDICT] gate=code-review | result=CONDITIONAL_PASS | reviewer=tech-lead | artifact_ref=tech-lead-release-v14-v1.md | date=2026-12-23
