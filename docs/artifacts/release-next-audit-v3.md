# Artifact: release-next-audit-v3.md

> Immutable once produced; revisions bump `<N>`.

# Release-level audit, `v13.0.0..develop`, for v14.0.0

- **Task:** T1014 (plan-241 § Tasks). **Author:** tech-lead, read-only on source. **Date:** 2026-12-23.
- **Range:** `v13.0.0` (tag, commit `bcea3927`) to develop `0db3c1c7`: 27 commits, 14 of them first-parent merges (!761 to !775 without !762), 751 files, 57,002 lines added and 5,877 removed.
- **Based on:** `docs/tasks/task-T1014.md`; `docs/plans/plan-241-release-v14.md`; `docs/tracked-debt.md`; `docs/artifacts/release-next-audit-v2.md` (form) and `docs/artifacts/release-next-audit-v1.md` § 2 (standard for MAJOR); `docs/releases/v13.0.0.md`; plans 232, 234, 235 and 237 to 240; ADR-011, ADR-015 to ADR-019.
- **The user's words** (2026-12-22, verbatim, recorded in plan-241): "start preparing v14.0.0".
- **Line numbers** are on `0db3c1c7`. T1017 and T1023 move some of them, so T1018 re-reads each cited line on `release/v14.0.0`.
- **How claims are marked.** "Tried" means that I ran it on throwaway sample projects (section 6). "Read" means from code, a guide or a vendor page; the source is named. "(T1015)", "(T1016)" and "(T1023)" mean: read in that task's commits (`72f44051`; `dd5a427f`; `4c5324ff` to `c7074cde`) and not checked again by me. I last read the plan-241 branch at `34e08669`.

## Answer in short

- **Can v14.0.0 be prepared? Yes, CONDITIONAL_PASS.** Nothing in the range blocks the release. The conditions are in section 14.
- **Version:** v14.0.0, MAJOR, confirmed (section 4).
- **Breaking:** six changes in the range, and a seventh that comes with T1023 (section 2).
- **Most important for the text:** a user who sets the GitLab server to read-only loses that setting at every update, without a message (TL-T1014-01, section 13).

## 1. The range: every first-parent merge

| Merge | What | Effect on a project (sections 2 and 3) |
|---|---|---|
| `c7b48286` !761 | Merge-back of v13.0.0 | none |
| `fe9b8d7a` !763 | plan-232 closeout | none |
| `b1ee7412` !764 | T975: debt register v46 | none |
| `d9ebedfc` !765 | T976 to T978 (batch AD): GitLab server 3.1.2, Node image, Node floors | B-2, B-5 |
| `bcd67801` !766 | T979, T980: silent CA check in CI | none; maintainers C-11 |
| `3fa4b941` !767 | T981: register v47 | none |
| `75c6d444` !768 | plan-237 documents | none |
| `800aa75b` !770 | T982 to T990: shorter rules and `AGENTS.md`, no default token budgets, Copilot hook removed | C-2, C-3, C-4, C-8, C-9 |
| `a2c09153` !769 | T992: benchmark setup | none |
| `24698f19` !771 | T991: `filesystem`, `git` and `sequential-thinking` removed | B-1, B-6, C-1 |
| `0d9209e6` !772 | T993, T994, T996: one living debt file, review classes, root refresh | C-5 |
| `68416c86` !773 | T998, T999, T1002, T1004: `supabase` removed, Python 3.11 | B-1, B-5 |
| `793ec8d6` !774 | T1003: benchmark reports | none |
| `0db3c1c7` !775 | plan-240 with T1011 and T1013: Codex, Antigravity, user-only commands, tools on demand | B-3, B-4, B-6, C-6, C-7, C-10 |

**Release tooling.** Unchanged since v13.0.0 (`git diff --quiet`): `scripts/verify-release-docs.py`, `publish-release.py`, `run-allowlisted.py`, `check-release-tag-tree.py`, `check-main-develop-drift.py`, `dry-run-publish-release.py`, `sync-wiki.py`, `check-ca-chains.sh`, `check-version-consistency.py`, all of `ci/`, `docs/releases/` and `implementation/runtime/`. Changed: `.gitlab-ci.yml` (+33/−18; the job list and the text of the three tag jobs are the same), `CONTRIBUTING.md` (+38/−7) and `scripts/check-git-ca-pin.sh` (+16/−2). The last one matters: the tag job `main-develop-drift-gate` calls it (`.gitlab-ci.yml:396`).

**After my range, still on branches.** T1023 (`c7074cde`): the Playwright pin, the Node 26 floor and their documents. plan-241 (`34e08669`): T1016's texts, two shipped sources that now also name Codex and Antigravity (`commands/consolidate-memory.md`, `skills/memory-management/SKILL.md`), the bug template and the release template. T1020 and T1024 review them. A trial merge of the two branches conflicts in `implementation/registry/index.json`: run the generator again, do not merge that file by hand.

## 2. Breaking changes

Counting rule, as in v13.0.0: one entry for each change that can make something stop that ran on v13.0.0.

| Id | Who | What stops or can stop | Proof |
|---|---|---|---|
| **B-1** | Users of `filesystem`, `git`, `sequential-thinking`, `supabase` | The four MCP servers are no longer shipped. An update removes the entries with these names, also when the user changed them | Tried (trials 1, 2). `docs/wiki/mcp-servers.md:202-220` |
| **B-2** | Users with own settings in the `gitlab` entry | The pin moves from 2.2.5 to 3.1.2. That server refuses to start when a setting is active that 3.0.0 removed: `GITLAB_READ_ONLY_MODE`, `GITLAB_ALLOWED_GROUPS`, `USE_GITLAB_WIKI`, `USE_MILESTONE`, `USE_PIPELINE`, or their flags | Read: `implementation/PREREQUISITES.md:226`. That the update keeps such a setting: tried (trial 2) |
| **B-3** | Everyone who installs with `--platform all` or without `--platform` | `all` is the default (`scripts/install.sh:114`) and now means six platforms. The run needs Python 3.11 and stops, with nothing written, when an own file is in the way in `.agents/` or `.codex/` or when `.codex/config.toml` is not valid | Tried (trial 3) |
| **B-4** | Claude Code | 13 of the 18 installed commands can be started by the user only. `/sprint-status` and `/team-status` no longer work as the prompt of a session-scoped scheduled task | Count: in an installed project. Effect: read, `docs/artifacts/tech-lead-t1010-codex-antigravity-v1.md:186` (vendor page) |
| **B-5** | Everyone | Higher documented floors: Node 22.24.0, 24.24.0 or 26.15.0 (T1023 makes it 26.15.1), Python 3.11 instead of 3.10. The installer checks only Python, and only for Codex | Read: `implementation/PREREQUISITES.md:4`, `:5`, `:250`, `:251`. Python check: tried |
| **B-6** | Forks that write their own agents, rules or commands | `sync.mjs` stops on an agent token of a removed server, on an own tool name without a mapping and on a rule without `applyTo`. v13.0.0 accepted all three | Tried (trial 6). `implementation/scripts/sync.mjs:857`, `:897`, `:950` |
| **B-7** | Users of the `playwright` server; **comes with T1023, not in my range** | `@playwright/mcp` moves from 0.0.83 to 0.0.87, which needs its own browser version. The first browser call fails until the user installs that browser | Read: commits `4c5324ff` (pin) and `0fd77d17` (`implementation/PREREQUISITES.md`, "After you update to v14.0.0") |

### The same, per platform (four platforms of v13.0.0)

| | Claude Code | GitHub Copilot | Opencode | Cline |
|---|---|---|---|---|
| MCP servers | 16 → 12 | 9 → 8 (only `sequential-thinking` goes) | 16 → 12 | 16 → 12 in `.cline/mcp.json`, which is a template. The client's own global configuration is changed by hand |
| Files that `--update` changes (tried) | 34 | 28, and 1 deleted | 51 | 14 |
| Commands for the user only | 13 of 18 | no change | no change | has no commands |
| `AGENTS.md`, bytes | 20,405 → 10,547 | 20,459 → 10,621 | 20,455 → 10,606 | 20,411 → 10,567 |
| Rules that no longer load each time | PoC and security rules | PoC and security rules | PoC rules only; the security rules still load | PoC and security rules |
| A removed server that the user keeps | Only the main session has it | Only the main session has it | **Open to every agent** | The session has it |
| After `all` | two new folders | the Copilot CLI lists 18 more skills | lists 18 more skills | lists 18 more skills |

**No rule file is gone.** Six rules in v13.0.0, six now. What changed is when they load (C-2).

## 3. Behaviour changes that stop nothing

| Id | Change | Source |
|---|---|---|
| **C-1** | Opencode: the generated agent files no longer deny `filesystem_*`, `git_*`, `sequential-thinking_*` and `supabase_*` (28, 28, 25 and 28 files in v13.0.0, none now) | Counted in the sample projects; SEC-T995-02 |
| **C-2** | Rule scopes. `poc-guidelines` loads with the files `POC-DEBT-SCORECARD.md` and `TECHNICAL-DEBT.md` only, and the PoC orchestrator reads it by path. `security-guidelines` loads with code and configuration files. The six security constraints and the list of guarded Git commands are now in `AGENTS.md`, so they still load each time | `implementation/knowledge/instructions/`; `AGENTS.md` § Security |
| **C-3** | The Git rule is 1,531 instead of 7,029 characters. Worktree cleanup and recovery moved to the skill `worktree-isolation` | `scripts/context_size.py`; the rule's own text |
| **C-4** | No default token budgets. Plan and checkpoint templates changed; an update does not replace the project's old ones | Tried (trial 1) |
| **C-5** | Review depth follows risk. A small change (text for people, comments, formatting, tests) gets one recorded check, not a Tech Lead review | ADR-018, decision 1; `docs/decisions/ADR-018-review-depth-by-risk.md:30-34` |
| **C-6** | Claude Code loads MCP tools on demand: all 12 entries carry `"alwaysLoad": false`. An own `true` becomes `false` at each update, without a note | Tried (trial 2); `docs/wiki/mcp-servers.md:40-47` |
| **C-7** | After `all`, Opencode, Cline and the Copilot CLI also read `.agents/skills` and list 18 more skills | Read in the program files of Opencode 1.18.31, Cline 3.0.77, Copilot CLI 1.0.70; not run. No guide says it (TL-T1014-02) |
| **C-8** | GitLab and Playwright details in `AGENTS.md` became a link to the wiki | `AGENTS.md` § MCP Servers |
| **C-9** | Copilot: `.github/hooks/post-edit-reminder.json` is removed. It "most likely never ran" | `docs/tasks/task-T990.md:20`; deletion tried |
| **C-10** | `disabledTools` lists are merged, not replaced. This concerns only the new `.agents/mcp_config.json`; nothing changes for a v13.0.0 project | `scripts/merge-mcp-json.py:27`, `:189` |
| **C-11** | Maintainers: silent CA check, four more refusals in `check-git-ca-pin.sh`, new Node image, session meter, benchmark runner | !765, !766, !769, !774 |

**Not new, although it can surprise.** The v13.0.0 installer does the same (trial 5): own files in `.github/hooks/`, `.github/skills/` and `.claude/rules/` are deleted, own lines in `AGENTS.md` and `CLAUDE.md` are lost, and `GITLAB_PERMISSION_MODE=readonly` becomes `modify`.

## 4. Version finding

**v14.0.0, MAJOR, is right.** Audit v1 § 2 set the standard: a breaking change of a public contract means MAJOR, also when the reason is security. B-1 takes documented servers out of the generated output, and B-3 can refuse a documented command that ran before. Each is enough alone. No finding argues for a smaller version, so there is no question for the user.

## 5. Migration items for the release document

The commands run from an emage.code clone at the new tag. A project receives no `scripts/`, no `implementation/PREREQUISITES.md` and only two wiki pages, `README.md` and `home.md`.

**Order for the reader.** Before the update: back up or commit, then MI-1, MI-2, MI-3 and MI-4. Then:

```bash
cd <emage.code clone>
git fetch --tags && git checkout v14.0.0
scripts/install.sh --target <your-project> --platform <name> --update
```

After it: read the installer's notes, then MI-2 (read-only), MI-10 (browser), and MI-5 to MI-8 where they apply.

### MI-1. Four MCP servers are gone (B-1)

- **Who:** projects that use `filesystem`, `git`, `sequential-thinking` or `supabase`. On Copilot only `sequential-thinking`.
- **How they notice:** the update prints "pruned the retired generator server filesystem, git, sequential-thinking, supabase".
- **What the merge does (tried).** It compares names only, with the list in the file beside the configuration, for example `.mcp.json.provenance.json`. A listed name is removed, also when the entry was changed. The extra note "differs from the generated entry; its old content is not kept" came for an added environment value, not for changed arguments. Without that file all entries stay, a later update does not remove them either, and the note names them.
- **Before the update:** copy an entry that you still need to a name of your own, for example `filesystem-mine`. It stays (tried). You then pin and update its version yourself. `filesystem` 2.4.0 declares Node 24 or newer.
- **After the update, if old entries stayed:** remove them, one name per call.

```bash
cd <emage.code clone>
python3 scripts/merge-mcp-json.py --source implementation/.mcp.json \
  --dest <your-project>/.mcp.json --force-prune-keys filesystem
```

| Platform | `--source` | `--dest` in the project |
|---|---|---|
| Claude Code | `implementation/.mcp.json` | `.mcp.json` |
| GitHub Copilot (only `sequential-thinking`) | `implementation/.vscode/mcp.json` | `.vscode/mcp.json` |
| Opencode | `implementation/.opencode/opencode.json` | `.opencode/opencode.json` |
| Cline | `implementation/.cline/mcp.json` | `.cline/mcp.json` |

- **If you keep an entry:**
  - Claude Code and Copilot: only the main session can use it, because the agents have fixed tool lists. Nothing more to do.
  - **Opencode: every agent can use it, read-only roles too.** Add `"filesystem-mine_*": "deny"`, with the real name, to the top-level `permission` of `.opencode/opencode.json`. An update keeps it (tried). That Opencode honours it is documented, not observed.
  - Cline: clean up the client's own global configuration by hand (`docs/wiki/cline-setup.md:64-80`).
- **`supabase`:** revoke or unset `SUPABASE_ACCESS_TOKEN` if you no longer use the server.
- **Source:** trials 1, 2 and 4; `docs/wiki/mcp-servers.md:202-220`; checklist item 56.

### MI-2. GitLab server 3.1.2 (B-2)

- **Who:** everyone who uses the `gitlab` server. Only own settings need work.
- **Reason to update:** v13.0.0 ships 2.2.5, which is in the range of two advisories. GHSA-3fwh-c74v-78v3 (high, fixed in 3.1.2): the server passed the token headers on when a request was redirected to another host (T1015 § 3.1). GHSA-5xhm-p3jx-2fmc (moderate): K-44 of v13.0.0.
- **Before the update,** remove the settings that 3.0.0 dropped from your own entry. If you set them in your shell or profile, remove them there too (my conclusion, not tried).

| Old setting | Replacement (`implementation/PREREQUISITES.md:226`) |
|---|---|
| `GITLAB_READ_ONLY_MODE=true` | `GITLAB_PERMISSION_MODE=readonly`, **set after the update**, see below |
| `GITLAB_ALLOWED_GROUPS` | `GITLAB_OAUTH_ALLOWED_GROUPS`; it works only with `GITLAB_MCP_OAUTH=true` |
| `USE_GITLAB_WIKI`, `USE_MILESTONE`, `USE_PIPELINE` | `wiki`, `milestones`, `pipelines` in `GITLAB_TOOLSETS`; if that was unset, write `core,` and the name |

- **How they notice:** the update prints "kept your key" with the setting's name and still moves the pin (tried). No warning says that the server will not start. It then stops with "Removed configuration detected" (read).
- **Read-only users: set `readonly` after every update.** The update writes `GITLAB_PERMISSION_MODE=modify` back each time and prints nothing about it (tried on all four platforms; v13.0.0 did the same). A token with the scope `read_api` is the safer way, because no update changes it.
- **`modify` still allows three tools** that can change a protected branch, force-push a merge request's branch or change a file. Keep the token's role below Maintainer. To block them, add this line to the entry's environment. An update keeps it (tried):

```text
GITLAB_DENIED_TOOLS_REGEX=^(update_protected_branch|rebase_merge_request|update_file_patch)$
```

- **If `GITLAB_API_URL` is an address that redirects to another host,** enter the final address. This follows from the fix above; I did not try it.
- **Cline:** change the entry in the global configuration by hand (`docs/wiki/cline-setup.md:126-132`).
- **Source:** trial 2; `implementation/PREREQUISITES.md:206`, `:212`, `:226`; items 55.1 and 55.2.

### MI-3. `--platform all`, also the default, now means six platforms (B-3, C-7)

- **Who:** everyone who runs the installer with `all` or without `--platform`.
- **What happens (tried):** 91 files are added in `.agents/` and 38 in `.codex/`. The run stops with exit code 1 and writes nothing in three cases:
  - Python is older than 3.11: "installing for Codex needs Python 3.11 or newer (tomllib)".
  - An own file is in the way: "files of your own are in the way of the emage.code install". Move or rename the files that it lists.
  - `.codex/config.toml` is not valid TOML.
- **If you do not want the two new platforms,** update one platform at a time. A list such as `github,opencode` is refused. Put your main platform last, because `AGENTS.md` then names the folders of the last one only.

```bash
for p in github opencode cline claude-code; do
  scripts/install.sh --target <your-project> --platform "$p" --update
done
```

- **Commit** `.agents/.emage-code-files.json` and `.codex/.emage-code-files.json`. Without them the next update cannot tell its own files from yours.
- **More skills in other clients:** after `all`, Opencode, Cline and the Copilot CLI list the 18 `emage-*` skills too. For 9 of the 27 shared skills the folder holds a second, slightly different text. On Opencode `OPENCODE_DISABLE_EXTERNAL_SKILLS=1` stops the reading of `.agents/skills`, and of `.claude/skills` too (read, not run).
- **Source:** trial 3; `docs/wiki/codex-setup.md:172-175`; item 58.

### MI-4. Node and Python (B-5)

- Node 22.24.0, 24.24.0 or **26.15.1** or later in the same line. 26.15.0 is not enough (CVE-2026-143945; plan-241 Addendum 1, T1023). The installer does not check Node.
- Python 3.11 or later. Only the Codex part refuses an older one.
- The GitLab server declares Node 20 or newer (2.2.5: 18.17). An older Node has to move first (item 55.3).

### MI-5. Claude Code: commands and tools on demand (B-4, C-6)

- **Only you can start these 13:** `/batch`, `/bug-report`, `/code-review`, `/handoff`, `/new-feature`, `/new-poc`, `/new-project`, `/plan`, `/poc-demo`, `/skillify`, `/sprint-status`, `/team-status`, `/validate-workflow`. The model can still start `/consolidate-memory`, `/discover-skills`, `/evaluate-poc`, `/security-audit` and `/validate-tasks`.
- **Scheduled tasks:** take `/sprint-status` and `/team-status` out of session-scoped scheduled prompts.
- **A server's tools from the start of a session:** define the server under the same name in your own local scope with `claude mcp add --scope local`. An `alwaysLoad: true` in `.mcp.json` does not survive an update (tried).
- **Source:** installed sample project; `docs/wiki/mcp-servers.md:40-47`; item 58, with the number corrected (TL-T1014-04).

### MI-6. Shorter `AGENTS.md` and rules (C-2, C-3, C-8)

- Nothing to do in most projects. If your own files refer to a passage, this is where it went: Git worktree steps to the skill `worktree-isolation`; GitLab and Playwright details to the wiki page on MCP servers; token budgets are gone.
- Your own lines in `AGENTS.md` and `CLAUDE.md` are replaced, as before (tried with both installers). Save them first.

### MI-7. Two templates stay old (C-4)

- An update does not touch `docs/plans/_template.md` and `docs/checkpoints/_template.md` (tried), so they keep the old token budget tables. To get the new ones, copy both from `implementation/docs/` of the clone.

### MI-8. Review depth (C-5)

- Nothing to do. If you want a Tech Lead review for every change, say so in your task.

### MI-9. New: Codex and Antigravity

- **Install:** `--platform codex` (Python 3.11) or `--platform antigravity`. Guides: `docs/wiki/codex-setup.md`, `docs/wiki/antigravity-setup.md`.
- **Trust:** Codex ignores the project's `.codex/` folder until you trust the project. The Antigravity App starts the servers only in a trusted folder; for its command line version that is not documented. Read the files before you trust the project.
- **Codex:** the limits of a role are mostly text that the client does not enforce. Set `approvals_reviewer = "user"` in your own `~/.codex/config.toml`, so that you answer its questions and not a second model.
- **Antigravity:** no agent has an MCP tool; only the main session has the servers.
- **Both:** ten servers, without `hindsight` and `cwso`. **Nobody has run emage.code in either client** (TD-T1009-01).

### MI-10. Playwright: install the browser again (B-7, with T1023)

```bash
npx -y @playwright/mcp@0.0.87 install-browser chrome-for-testing
```

- The installer prints this command with the right version (`scripts/install.sh:1927`). The download was about 670 MB for the old version.
- The old browser stays on disk until you delete it (on Linux in `~/.cache/ms-playwright`, folders with `1247` in the name).
- An own `playwright-local` entry keeps its old version and its old browser. Change `0.0.83` in it to `0.0.87` by hand.
- **Reason:** the old browser, 155.0.8059.12, lacks the fix for CVE-2026-125350, which is used in attacks (T1015, F-1).

### MI-11. Forks (B-6)

- Remove agent tokens of the four servers. Give each own tool name a mapping and each own rule an `applyTo`.
- Do not name an own skill `emage-` plus the name of a command: it silently replaces that command in `.agents/skills` (TL-T1014-10).

### MI-12. Maintainers of this repository

- Node 24.24.0 in the CI image and Python 3.11. `check-git-ca-pin.sh` also refuses `GIT_SSL_VERSION`, `GIT_SSL_CIPHER_LIST`, `http.sslVersion` and `http.sslCipherList`.

### MI-13. Unchanged

- From v13.0.0: the Opencode versions and Brave's `BRAVE_MCP_ENABLED_TOOLS`. Who comes from v12 or older reads the older guides first.

### Rollback (tried)

The v13.0.0 installer with `--update` over a v14 project ends with exit code 0 and brings the removed servers back (16 again, on Copilot 9). The 129 files in `.agents/` and `.codex/` stay; delete them by hand if you do not want them. `.mcp.json` keeps `"alwaysLoad": false` on 12 entries.

## 6. What I tried

Copies of `v13.0.0` and `0db3c1c7` (`git archive`), sample projects, Python 3.12.3 and Node 24.19.0. Nothing in the repository was changed. No client and no MCP server was started.

| Trial | What | Result |
|---|---|---|
| 1 | Install v13.0.0, then `--update` with the new installer, for each of the four platforms and for `all` | Exit code 0 everywhere. Changed files: see section 2; `all`: 129 added, 124 changed, 1 deleted. A second update changes nothing. Against a fresh install only the two templates differ |
| 2 | The same with hand-changed entries, on the four platforms, with and without the provenance file | With it, the four names are removed, also when edited; own copies stay. Without it, all stay. `GITLAB_READ_ONLY_MODE` and `GITLAB_DENIED_TOOLS_REGEX` are kept. `readonly` becomes `modify` and, on Claude Code, `alwaysLoad: true` becomes `false`, both without a note |
| 3 | Modes, refusals, rollback | `--dry-run` writes nothing. `--projections-only` gives the same result as `--update`. A plain run differs in three files (old hook kept, two new templates). Python 3.10: `all`, the default and `codex` refused; `claude-code` and `antigravity` pass. Own skill in `.agents/`: refused. Invalid TOML: refused. An own `[mcp_servers.gitlab]` wins, with a note that pin, approval and tool limits are left out |
| 4 | `merge-mcp-json.py --force-prune-keys`, for each file and name | Exit code 0 for each name. Several names in one call work only if all are present; otherwise exit code 1 and nothing written |
| 5 | Old installer against new | Same loss of own files and lines, same reset of `readonly` |
| 6 | Generator in a fork, both versions | The three refusals of B-6. An own skill `emage-plan` gives exit code 0 and replaces the command `plan` in `.agents/skills` |

**Repository checks, all passed:** `check-version-consistency.py`; `generate-registry.py --check`; `sync.mjs --check` (440 files); `check-maturity.py`; the test modules `test_ci_hash_pins` (186), `test_install_codex_antigravity` (16), `test_mcp_package_pins` (47), `test_mcp_grant_pins` (30), `test_context_size` (6), `test_root_install_parity` (7), `test_verify_release_docs` (260), `test_install_removed_platform_v11` (52).

## 7. Highlights for users, with numbers and limits

1. **Less text at the start of every session.** On Claude Code the project instructions and the descriptions that load each time went from 59,327 to 24,345 characters (59 % less); on Opencode from 51,965 to 28,140 (46 % less).
   - Source: `python3 scripts/context_size.py --root` on both versions. Limits: it counts the emage.code text, not the client's own prompt or MCP tools; its token figures assume 4 characters per token.
2. **Lower cost than v13.0.0 in one benchmark.** Ten tasks: $6.94 against $9.23, 25 % less. For a small task emage.code added $0.087 instead of $0.166.
   - Source: `docs/benchmarks/tb-delta-pilot-v2.md`. The limits belong in the same paragraph: one round of ten tasks, Claude Code with one model only; about two thirds of the difference is one task, 17 % on the seven tasks that this model answered alone and 9 % without the task `crack-7z-hash`; **emage.code still cost 28 % more than Claude Code alone**; tasks solved, 6, 8 and 7 of 10, is no measurable difference; no skill, agent or MCP tool of emage.code was used; develop was measured at `68416c86`, so !774, !775 and T1023 are not in it.
3. **MCP tools load on demand on Claude Code.** A fresh session went from 33.3k to 31.1k tokens; Claude Code alone needs 23k.
   - Source: plan-240, "Why T1013". Limit: this compares develop before and after one change, **not v13.0.0 with v14.0.0**.
4. **Two new platforms, Codex and Antigravity.** Limit: made from the vendors' documents; nobody has run them yet.
5. **Security updates of two servers:** GitLab 3.1.2 (token no longer passed on at a redirect) and, with T1023, a Playwright version with a patched browser.
6. **Commands with consequences start only when you type them** (Claude Code).
7. **Your own files in `.agents/` and `.codex/` are safe:** the installer stops instead of overwriting them (tried).

## 8. The next-release checklist

44 rows on `0db3c1c7` (`docs/tracked-debt.md:140-188`). T1016 adds item 59 (`dd5a427f`).

| No. | State | Task | Evidence or note |
|---|---|---|---|
| 3 | to do | T1022 | Fields at `docs/releases/_template.md:85`, `:86`; on the plan-241 branch `:87`, `:88` (`34e08669` adds two lines above) |
| 4 | to do | T1018 | Lines in section 12. No line points to v13 or v14, so the document needs no Cursor item |
| 6 | holds | none | `publish-release.py` unchanged |
| 7 | to do | T1018 | Gate unchanged; its 260 tests pass |
| 8 | watch at the tag | orchestrator | Still open and unverified |
| 9 | to do | T1018, T1022 | No plan deadline has passed since v11.0.0 (T1016) |
| 10 | to do | T1018 | The sentence is at `_template.md:88`, on the plan-241 branch `:90`; remove it before the independent check |
| 11 | to do | T1022 | The tech-lead may check only if he edits no release file. This audit is none |
| 12 | to do | T1022 | Closed list for changes after the check |
| 14 | watch at the tag | orchestrator | Tag jobs start at `.gitlab-ci.yml:321`, `:357`, `:408` |
| 15 | met | T1020 confirms | `allow_failure: true` only at `:96` and `:271`, no tag job |
| 16 | to do | T1018 | Install the parser before a local gate run |
| 17 | not applicable | none | On hold; no advisory names one of the six pins (T1015) |
| 18 | met | T1020 confirms | No new job |
| 19 | met for !765 | T1019 | Node digest moved, `test_ci_hash_pins` passes; Python digest unchanged; no bump due (T1015) |
| 20 | to do | T1017, T1019 | Passes on the v13 markers; run again after T1017 |
| 21 | rule, holds | orchestrator | `run-allowlisted.py` unchanged; no new gate variable |
| 22 | to do | T1018 | No HTML except comments |
| 23 | not applicable | none | Release command unchanged |
| 24 | to do | orchestrator | The probe tag needs the user's approval and does not prove `release` |
| 25 | to do | T1018 | Limit 131,072 characters, 20 levels |
| 26 | not applicable | none | `run-allowlisted.py` unchanged |
| 27 | to do | T1018 | Placeholders only in code |
| 28 | to do | orchestrator | `CONTRIBUTING.md:297-308`, `:400`; `main` must not move |
| 29 | rule, holds | orchestrator | plan-241 `:71`: no `docker` in a brief |
| 30 | to do | T1018, T1022 | One heading per verdict section |
| 35 | to do | T1019 | CA stores are not affected (T1015). Both CA jobs must still pass on the release commit |
| 43 | review done | orchestrator, then T1018, T1022 | T1016 confirms both findings as `SECURITY:MEDIUM`, no fix in the harness. The question goes to the user after T1024 |
| 44 | image part met | user, orchestrator | Digest `e064671c` unchanged. The user records Docker Engine and Runner versions (T1015, F-3, F-4) |
| 46 | to do | orchestrator, user | Local: only `v11.0.0-gate.1`. The state on the remote is not checked (no network) |
| 47 | to do | orchestrator | 2027-01-28 must be ahead at the tag |
| 48 | holds | T1021 confirms | No live check was done, so nothing reopens |
| 49 | met | T1024 confirms | 15 agents with `execute`, 13 without: counted by T1016 and by me |
| 50 | met, repeat | T1019 | `age` passes (T1015). Run it again after T1023's pin |
| 51 | to do | T1018 | Drop K-43; reason: the server is removed (!771) |
| 52.18 | **needs a decision** | orchestrator | TL-T1014-07 |
| 54.1 | to do | orchestrator, T1022 | Record the question in plan-241, commit, push, then ask |
| 54.2 | to do | orchestrator, T1022 | Compare id, grade and date for each finding |
| 55.1 | to do | T1018 | MI-2 |
| 55.2 | to do | T1018 | MI-2 |
| 55.3 | to do | T1018 | MI-4, with 26.15.1 (TL-T1014-08) |
| 56 | to do | T1018 | MI-1 |
| 57 | to do | orchestrator, T1018 | Use T1016's new text |
| 58 | to do | T1018 | MI-3, MI-5, MI-9, with 13 of 18 commands (TL-T1014-04) |
| 59 | to do | orchestrator, T1018 | New, from T1016. Plan-241's list of release conditions does not name it yet |

## 9. Batch Q and the release checks

| Id | Route in this release |
|---|---|
| TD-T723-01 | T1018 cites the lines of section 12; T1020 checks them |
| SEC-T735-08 | The orchestrator's question names v14.0.0, the plan and 2027-01-28. T1016 has the text ready |
| SEC-T735-09 | T1018 removes the template sentence before T1022's check |
| TL-T780-09 | The gate reads only the Cursor item, so T1020 checks MI-1 to MI-13 by hand |
| TL-T821-01 | T1018 and T1022 attribute the swap and hibernation clause to T1016 |

- **Batch P** (Brave): still open upstream, PR #382 not merged (T1015).
- **Batch AB** (SEC-T856-02): T1016 repeats the limit in item 49; T1024 looks at it after T1023.
- **TD-T1009-01:** no live check was done. The document says so.
- **QA-T818-04:** open, so the delete procedure of item 46 applies to `v14.0.0-gate.1`.
- **SEC-T950-01 and -02** are due now, but plan-241 puts them after the release. I agree: no installer test change right before a tag.
- **T1021** compares `docs/tracked-debt.md` with register v47 (rule 5 of the debt file).

## 10. Dates

| Date | What |
|---|---|
| 2027-01-27 | **Last possible day for the tag** (T1016). On 2027-01-28 the review of the two token findings and the token renewal are due |
| 2027-01-29 | TD-T697-07 ends; not shipped |
| 2027-03-19 | SEC-T973-03 (both image digests) |
| 2027-04-11 | Last day on which the test of the CI image review date passes |
| 2027-11-30 | `WIKI_TOKEN` expires |

## 11. What the release document must not claim

1. That anything was observed in Codex or Antigravity, or that Codex enforces an agent's limits.
2. That the benchmark measured v14.0.0, that emage.code solves more tasks or costs less than Claude Code alone, or which change saved the money.
3. That 33.3k to 31.1k tokens is the step from v13.0.0 to v14.0.0, or token figures for other platforms.
4. That 14 commands are user-only in a project. It is 13 of 18.
5. That `--update` always removes the four servers, or keeps an edited entry under its old name.
6. That Opencode still denies a removed server that the user keeps.
7. That `readonly` survives an update, or that `modify` blocks the three tools of MI-2.
8. That `all` leaves Opencode, Cline and the Copilot CLI as they were.
9. That a project receives `scripts/`, `implementation/PREREQUISITES.md` or the setup guides. Link them by their GitLab address.
10. That the installer checks Node, or Python for platforms other than Codex.
11. That Node 26.15.0 is enough.
12. That the removed Copilot hook worked.
13. That the acceptances of v13.0.0 carry over, or that SEC-T973-03 is closed.
14. That the silent CA check has run on the release runner, or that the probe tag proves the `release` job.
15. That no advisory is open. `server-memory` 1.0.0 is in the range of three (T1015, F-2).
16. That only agents with a shell can read the GitLab token (T1016, SEC-T1016-01).

## 12. Lines and numbers to cite

**`scripts/install.sh`** (2,043 lines)

| What | Lines |
|---|---|
| Cursor error, names `docs/releases/v9.0.0.md` | `:200`, `:201` |
| Pi error, Gemini error, both name `docs/releases/v11.0.0.md` | `:205`, `:209` |
| Cursor notice for old installs | `:1391` to `:1404`; pointer to M-9 of v8.0.0 `:1397`; `.cursor/mcp.json` advice `:1400`; pointer to v9.0.0 `:1404` |
| Pi notice, Gemini notice | `:1412` to `:1418`, `:1427` to `:1434` |
| Platform list, default | `:21`, `:114` |
| Python note in the help text | `:80` |

**Version markers for T1017** (9 lines in 5 files): `README.md:14`, `:251`; `docs/wiki/README.md:6`; `docs/wiki/home.md:5`; `docs/wiki/implementation-guide.md:5`, `:43`; `implementation/README.md:4`, `:6`, `:68`.

| Number | v13.0.0 | `0db3c1c7` |
|---|---|---|
| Platforms | 4 | 6 |
| Agents, skills, rules | 28, 27, 6 | 28, 27, 6 |
| Commands in the repository, in a project | 19, 18 | 19, 18 |
| MCP servers | 16 | 12 (Copilot 8; Codex and Antigravity 10) |
| Named GitLab tools held by agents | 44 | 44, for seven agents: 16, 8, 24, 19, 11, 17, 6 |
| Tools that the GitLab server registers | 275 | 291 |
| Skills in `.agents/skills` | none | 45: 27 and 18 `emage-*` |
| Files that `all` adds to a v13.0.0 project | | 91 in `.agents`, 38 in `.codex` |
| Maturity | | agents 28 stable; commands 14 stable, 5 experimental; rules 4 and 2; skills 7 and 20 |

**Pins that changed:** `gitlab` 2.2.5 → 3.1.2, and with T1023 `playwright` 0.0.83 → 0.0.87. The other ten MCP entries start the same package, module or address in v13.0.0 and on develop. Python code of the shipped servers (`implementation/runtime/`): unchanged.

**Last generated entries of the removed servers,** for a user who wants to keep one: `npx -y @modelcontextprotocol/server-filesystem@2.4.0 .`; `uvx mcp-server-git@2026.10.10 --repository .`; `npx -y @modelcontextprotocol/server-sequential-thinking@1.0.0`; `npx -y @supabase/mcp-server-supabase@0.13.0 --read-only`.

**Known Issues of v13.0.0 to change:** K-16 (new acceptance and T1016's wider scope), K-20 (add Codex and Antigravity), K-41 (dates), K-43 (drop), K-44 and K-45 (fixed by !765), K-46 (stays, new date 2027-03-19), K-13 (without `supabase`), K-7 (add the two templates), K-32 and K-36 (new probe tag), K-47 (fixed: `implementation/PREREQUISITES.md:81`). K-1: the maturity numbers are the same. New: the 18 extra skills (C-7) and `server-memory` (T1015, F-2).

## 13. Findings

Grades of security findings are proposals; the Security Engineer decides. TL-T1014-01 comes first: it has to be fixed before T1024 ends, and T1017 waits for T1024. The others can run beside T1017 and T1018.

| Id | Severity | Where | What and proof | Route |
|---|---|---|---|---|
| **TL-T1014-01** | `SECURITY:MEDIUM` proposed | `implementation/PREREQUISITES.md:226` | The text tells a user to replace `GITLAB_READ_ONLY_MODE=true` by `GITLAB_PERMISSION_MODE=readonly` before the update. The update then writes `modify` and prints nothing (trials 2 and 5). A read-only server becomes one that can write. `:206` says so only in general terms. MEDIUM, because T1016 graded a similar text gap that way; the reset itself is old, the instruction that leads into it is new. Still open on both branches: the paragraph is unchanged at `34e08669` and at `c7074cde` (there `:227`) | **Plan:** owner devops-engineer; fix one sentence at `:226` ("after every update, or use a `read_api` token"); deadline before T1024 ends, because T1016 must look again when the GitLab part of this file changes. T1018 writes MI-2. Later, as debt: a note of the merge script when it changes this value |
| **TL-T1014-02** | LOW | `docs/decisions/ADR-019-add-codex-and-antigravity.md:57` | Opencode, Cline and the Copilot CLI read `.agents/skills` and list 18 more skills after `all`. T1010 left this open (`docs/artifacts/tech-lead-t1010-codex-antigravity-v1.md:262`). No guide and no debt row has it | T1018: MI-3 and a Known Issue. Orchestrator: a debt row |
| **TL-T1014-03** | info | `README.md:64`; `docs/wiki/mcp-servers.md:276`, `:381`; `implementation/knowledge/commands/skillify.md:51`, `:53` | Old text: ADR-019 "status proposed" (it is accepted), "all 4 platforms", "other three platforms" | `README.md` and wiki with T1017; `skillify` later. All five places are unchanged at `34e08669` |
| **TL-T1014-04** | LOW | `docs/tracked-debt.md:188` (item 58) | Item 58 says 14 commands. A project gets 13 of 18, because `prepare-release` is not installed (counted) | T1018 |
| **TL-T1014-05** | info | `docs/plans/_template.md`, `docs/checkpoints/_template.md` in a project | Old templates keep the budget tables after an update (trial 1) | T1018: MI-7 |
| **TL-T1014-06** | LOW | `scripts/install.sh:114`, `:213` | No single run updates only the four old platforms. Four runs leave an `AGENTS.md` that names the last platform only (trial 3) | T1018: MI-3. Later: allow a list of platforms |
| **TL-T1014-07** | LOW, decide before the probe | `docs/tracked-debt.md:180` (row 52.18) | The row wants "all three tag jobs" to pass the hook on the probe. `release` needs both gates, both fail there by design, so it is skipped (`docs/plans/plan-232-next-release.md:298-302`). The row cannot be met as written | Orchestrator records the reading: two jobs on the probe, `release` at the real tag. T1021 confirms, because the row is a release condition |
| **TL-T1014-08** | LOW | `docs/tracked-debt.md:185` (row 55.3) | The row names Node 26.15.0, which T1015 (F-6) calls vulnerable. T1023 corrects only `PREREQUISITES.md`; the row is unchanged at `34e08669` | Orchestrator corrects the row; T1018 writes 26.15.1 |
| **TL-T1014-09** | vendor high; grade open | v13.0.0, `implementation/.mcp.json` (`@zereight/mcp-gitlab@2.2.5`) | The released version is in the range of GHSA-3fwh-c74v-78v3 (T1015 § 3.1). Fixed on develop. Only T1015 names it, so users of v13.0.0 do not learn why to update | T1024 grades; T1018 names it in MI-2 |
| **TL-T1014-10** | LOW, forks only | `implementation/scripts/sync.mjs:1686` | The check "command … would overwrite …" can never fire for a skill: commands are written at `:1797`, skills at `:1799`. An own skill `emage-plan` replaces the command without a message (trial 6). No test covers the check. No shipped skill has such a name | Orchestrator: a debt row. T1018: MI-11 |

## 14. Verdict

**Verdict: CONDITIONAL_PASS. v14.0.0 can be prepared.** This audit approves no merge and replaces neither the review by area (T1020) nor the Security gate (T1021).

- **Reviewed:** develop `0db3c1c7` against `v13.0.0`.
- **Decisions used:** ADR-011, ADR-015, ADR-016, ADR-017, ADR-018, ADR-019.
- **Blockers in the range:** none found.

**Conditions**

| # | Condition | Owner | Due |
|---|---|---|---|
| 1 | T1023 and T1024 are merged; T1024 is not a FAIL | orchestrator | before T1017 |
| 2 | TL-T1014-01 is fixed in the text and graded | devops-engineer; security-engineer | before T1024 ends |
| 3 | The reading of row 52.18 is recorded (TL-T1014-07) | orchestrator | before the probe tag |
| 4 | Rows 55.3 and 58 are corrected; item 59 is in plan-241's list of release conditions | orchestrator | before T1018 ends |
| 5 | The user accepts SEC-T660-01 and SEC-T665-01 for v14.0.0, one question each | orchestrator, user | after T1024, before the verdict of T1022 |
| 6 | The document has MI-1 to MI-13 and respects section 11 | release-manager; T1020 checks | T1020 |
| 7 | The tag is cut by 2027-01-27 | orchestrator, user | 2027-01-27 |

**This would stop the release:** a FAIL in T1024, T1020 or T1021; no new acceptance of the two findings; a finding graded HIGH that is not fixed; a failed CA check on the probe; a tag after 2027-01-27 without a new decision.

**What to read on the probe `v14.0.0-gate.1`:** both gate jobs on runner #59129270 reach "Fetching changes". The document gate fails with a missing `docs/releases/v14.0.0-gate.1.md`. The drift gate passes the changed `check-git-ca-pin.sh` and the drift check, then fails at the tree check. `release` is skipped.

**Needs the user**

- Both acceptance questions.
- The root refresh after T1023.
- The probe tag, its deletion on the remote, the release merges and the final tag.
- The versions of Docker Engine and GitLab Runner on the CI hosts (T1015, F-3 and F-4).
- Optional: the live check of both new clients; the check of the CI/CD variables.
- Nothing on the version number.

## 15. Method and limits

**Read in full or by diff:** the code changes of the range under `scripts/` (installer, merge scripts, CI helpers), `implementation/platforms/`, `servers.yaml`, agents, commands and rules; the checklist; the release document of v13.0.0; ADR-018 and ADR-019; the plans named above.

**Not checked, and why**

- **No client, no MCP server and no pipeline was run.** So these are read, not observed: that GitLab 3.1.2 refuses to start, that a scheduled command fails, that a kept server is open or denied on Opencode, that other clients list the extra skills.
- **No network.** Advisories, package ages, image digests, Brave's status and the tags on the remote are T1015's or still open. One exception: I ran `git fetch --dry-run` once by mistake inside a longer command. It contacts the remote, printed nothing and writes no refs.
- The Copilot extension of VS Code and Claude Code were not checked for reading `.agents/skills`.
- T1023's change is outside my range. I read its brief, its pin and its document changes, not its tests or its comparison of the two versions. T1020 and T1024 review it.
- T1016's and T1015's statements were read, not repeated.
- Read only in part: the diff of `sync.mjs`, the generated mirrors, `docs/artifacts/security-review-t1009-codex-antigravity-v1.md`. Not read: the benchmark runner, `scripts/session_meter.py`, pilot report v1 and most of `tests/`.
- `tests/run.py` was not run; the orchestrator runs it. `tests/golden/held-out` was not opened.
- Trials used Linux, Python 3.12.3 (3.10.20 for the refusals) and Node 24.19.0. macOS and Windows were not tried.
