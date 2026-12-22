Based on: `docs/plans/plan-240-codex-antigravity.md`; `docs/decisions/ADR-019-add-codex-and-antigravity.md` (proposed); `docs/tasks/task-T1006.md`, `task-T1007.md`, `task-T1011.md`, `task-T1013.md`; merge request !775, head 5901728ae3eab9fef5f1f879784ee22bb134fec4, base 793ec8d6

# Code review T1010: Codex and Antigravity (plan-240)

## VERDICT: FAIL

**Gate:** implementation. Decision IDs: ADR-019 (proposed), ADR-014, ADR-018. Review mode: read-only.

**Merge permitted: No**, until TL-T1010-01 and -02 are fixed:

- **-01:** a test fails at this head, so the pipeline cannot be green.
- **-02:** the claim that Antigravity agents have no MCP server rests on a setting whose documented default says the opposite. T1006 requires every limit to be enforced or stated.

Both fixes are small. The other findings can be conditions: owner orchestrator (T1012), due before the release gate. The installer helpers and the benchmark part are good; I found no logic error there.

## Findings

### TL-T1010-01 (Major, blocks the merge): a test fails at head
`tests/functional/test_install_command_audience.py:222`, `test_repository_root_is_an_authoring_checkout`

**Problem.** T1007 subtracts every declared drift path from the expected files. T1013 then declared `.claude/commands/prepare-release.md`, which exists in the root and only differs. The test fails each time, in the worktree and in a copy.

**Replace line 222 with** (passes in the copy):
```python
        # A declared path can also be a file that is there and only differs; just the absent ones are not expected.
        absent = {rel for rel in declared if not (repo_root() / rel).exists()}
        self.assertEqual(withheld_present(repo_root()), all_withheld() - absent)
```

### TL-T1010-02 (Major, blocks the merge): Antigravity agents may inherit every MCP server
`implementation/platforms/antigravity.json:27`; `docs/wiki/antigravity-setup.md:61,125`

**Problem.**
- The vendor page "Build plugins" (`docs-agy/more/build-plugins.md:440`) documents `inheritMcp`, default `true`: "Controls whether the agent inherits workspace MCP servers". The page "Subagents" does not list the field.
- The generated files do not set it. The guide, `PREREQUISITES.md` and `mcp-servers.md` say that an agent has no MCP server, on the basis of `excludeDefaultComponents` alone. No document names the field.
- The guide tells the user to start with `orchestrator` as the main agent. By our own `tools` list that session has no server either, so "the main session has the servers" is wrong in the recommended flow.

**Replace line 27 with:**
```json
      "addToAll": { "subagent": true, "mainAgent": false, "excludeDefaultComponents": true, "inheritMcp": false },
```
**Test**, after the `excludeDefaultComponents` assertion:
```python
                self.assertIs(data["inheritMcp"], False, "the vendor's default is true")
```
**Guide, line 61:**
> **Agents.** Start in the client's default agent and use the skills (`/emage-new-project`): that session has the MCP servers and can start every agent. You can also select `orchestrator` or `poc-orchestrator` as the main agent: in the App, with `/agents` in the CLI, or with `agy --agent orchestrator` (vendor pages "Build plugins" and "CLI reference"). Such a session has only the tools of that agent's list and **no MCP server**: no GitLab, memory, browser or security scan. The other 26 agents are subagents.

**Guide, line 125:**
> **Who has the servers.** Agents list no MCP tool and set `inheritMcp: false` (vendor page "Build plugins"; the default is `true`). Only a session in the client's default agent has the servers (ADR-019 D3). Not observed.

Add the field to ADR-019 D3 and to the live check. **Open decision for the Solution Architect or the user:** whether the two orchestrators get `inheritMcp: true`. That would open every server to them, so I recommend `false`.

### TL-T1010-03 (Major): Antigravity agents are told to use tools they do not have
`implementation/scripts/sync.mjs:1539-1567` (`syncAgents`)

**Problem.** The Codex files state each role's limits; the Antigravity files do not.
- 13 of 28 agents have no `run_command`, and the client documents no search or list tool. They can only read a file whose path they already know. `security-engineer`, `product-owner` and `solution-architect` are among them. The guide does not say so.
- `context-retriever` must use `mcp__context-retriever__retrieve` as "the ONLY way", and does not have it.
- `poc-security-engineer` has no scan tool. Its text says that a scan that did not complete is `FAIL`, so the PoC security gate cannot pass.
- `scrum-master` cannot create an issue.

**Add before `syncCodexAgents`:**
```js
// ADR-019 D3 (Antigravity): the shared agent texts expect a project search and MCP tools that an agent does not
// have there, so each file begins with what it has and how to get the rest.
function antigravityLimits(tools, listed) {
  const quote = (names) => names.map((t) => `\`${t}\``).join(', ');
  const mcp = tools.filter((t) => splitMcpToolName(t) !== null);
  return [
    '## Tools of this role on Antigravity',
    '',
    `- You have only these tools: ${quote(listed)}.`,
    ...(listed.includes('run_command') ? [] : ['- You cannot list or search files. Ask for the paths and the diff you need; never guess a path.']),
    ...(mcp.length > 0 ? [`- Not available to you, also where the text below names them: ${quote(mcp)}. Ask the session that started you, or the user, for the result. A check that nobody ran is reported as not run, never as passed.`] : []),
    '',
    '',
  ].join('\n');
}
```
**In `syncAgents`, replace `await emitFile(outPath, fm + body);`** (`commandsAsSkills` comes from -04):
```js
    const limits = agentCfg.tools === 'list' ? antigravityLimits(sourceToolList(data), newData.tools) : '';
    await emitFile(outPath, fm + limits + commandsAsSkills(limits ? body.trimStart() : body, manifest));
```
**Guide, new row in § Limits:** "**Missing tool** | The client documents no tool that lists or searches files. The 13 agents without `run_command` need the paths in their task | Vendor page "Hooks", "Supported tools"".

### TL-T1010-04 (Major): instructions that lead nowhere on the new clients

| Where | Problem |
|---|---|
| `implementation/knowledge/agents/poc-orchestrator.md:29` | The table of the mandatory rule file has no row for Codex or Antigravity |
| Installed `AGENTS.md`, line 7 | "in your platform's rules folder": on Codex `.codex/rules/` holds command rules only |
| Installed `AGENTS.md` on Codex | Nothing names the path of `git-workflow.md`, and the file does not load there. `AGENTS.md` itself does not say that `main` and `develop` change only through a merge request |
| `implementation/knowledge/commands/discover-skills.md:18` | Names four folders, not `.agents`; on Codex it leads to `.codex/skills/`, which does not exist |
| `commands/skillify.md:39`, `skills/skillify/SKILL.md:31` | List no folder that exists in a project with only the new clients |
| 28 places in `.agents/`, 4 in `.codex/` | `/plan`, `/security-audit`, `/evaluate-poc` and others lack the prefix. `/plan` is Antigravity's own command (vendor page "Slash commands") |

**Replacement text:**
- `poc-orchestrator.md`, after line 29:
```
| Codex | `.codex/instructions/poc-guidelines.md` |
| Antigravity | `.agents/rules/poc-guidelines.md` |
```
- `discover-skills.md:18`: "(`.claude`, `.cline`, `.github`, `.opencode`, or `.agents` for both Codex and Antigravity)".
- `skillify.md:39`: add ", `.agents/` (Codex and Antigravity)" to the folder list, and write "replaces each of those trees except `.agents/` wholesale". Same change in `skills/skillify/SKILL.md:31`.
- `scripts/render_installed_agents.py`, `"codex"` entry:
```python
        "git": " Before any Git operation read `.codex/instructions/git-workflow.md`: `main` and `develop` change only through a merge request.",
```
- Same file, `_refs_for_platform`:
```python
        "code": f"- See `{cfg['standards']}` for coding standards projected for this platform.{cfg.get('git', '')}",
        "poc": f"read `{cfg['standards'].replace('coding-standards', 'poc-guidelines')}` first.",
```
- Same file, `render`, before `text = source_text`:
```python
    if "poc" in refs:
        replacements += ((r"read the `poc-guidelines` rule in your platform's rules folder first\.", refs["poc"]),)
```
- `sync.mjs`, new functions; call `await nameCommandSkills(manifests);` after `validateSharedSkills(manifests);`:
```js
// ADR-019 D2: where commands are skills, `/plan` in a text would name the client's own command or nothing.
function commandsAsSkills(text, manifest) {
  if (!manifest.commandPrefix) return text;
  return text.replace(/(?<![A-Za-z0-9_.\/>-])\/([a-z][a-z-]*)(?![A-Za-z0-9_\/.-])/g,
    (all, name) => (manifest.commandNames.has(name) ? manifest.commandPrefix + name : all));
}

// ADR-019 D2: the prefix and the names of the commands that a platform reads as skills, its own or the shared ones.
async function nameCommandSkills(manifests) {
  const names = new Set((await fs.readdir(path.join(KNOWLEDGE, 'commands'))).map((f) => path.basename(f, '.md')));
  for (const manifest of manifests) {
    const owner = manifests.find((m) => m.platform === manifest.fileMap.skills.sharedWith) || manifest;
    manifest.commandPrefix = owner.fileMap.commands?.skillPrefix;
    manifest.commandNames = names;
  }
}
```
Wrap the body in `commandsAsSkills(..., manifest)` in `syncCodexAgents`, `syncCommands` (skills only) and `syncSkills`.

**Side effects:**
- The source edits change a few lines in the four older platforms, against the literal T1006 criterion. The orchestrator must accept that.
- Two pins need the new form: `test_every_agent_states_its_limits`, and `test_release_workflow_names_the_authoring_command` for the `.agents` copy.
- The root drift list grows.

### TL-T1010-05 (Major): no test pins the Codex deny list
`tests/functional/test_codex_antigravity_projection.py:80`

**Problem.** I cut `disabled_tools` from six names to one, regenerated, and ran ten modules: all passed. `--check` finds only a tree that was not regenerated. This list is the only tool denial that Codex enforces.

**Add to `CodexTests`** (passes now, fails with the mutation):
```python
    def test_every_denied_tool_of_the_source_is_denied_on_both_clients(self):
        source = (IMPL / "knowledge/mcp/servers.yaml").read_text(encoding="utf-8")
        denied = [t.strip() for t in re.search(r"^    denyTools: \[(.*)\]$", source, re.M).group(1).split(",")]
        self.assertEqual(len(denied), 6)
        self.assertEqual(self.config["mcp_servers"]["playwright"]["disabled_tools"], denied)
        antigravity = json.loads((AGENTS / "mcp_config.json").read_text(encoding="utf-8"))["mcpServers"]
        self.assertEqual(antigravity["playwright"]["disabledTools"], denied)
```

### TL-T1010-06 (Minor): "Act as the X agent" does not say where the role is
`implementation/scripts/sync.mjs:1601`; `docs/wiki/codex-setup.md:72`

**Problem.** The main session has not loaded an agent's text. No test covers the line: I removed it from all 19 skills and the projection tests passed. The Codex guide's example starts `orchestrator` as a subagent that must start others; the pages read do not say whether that works.

**Replace the function:**
```js
// The main session does not know the text of an agent, so the line names its file on both clients.
function commandSkillBody(data, body) {
  const agent = typeof data.agent === 'string' ? data.agent : '';
  const role = agent ? `Act as the \`${agent}\` agent: first read \`.agents/agents/${agent}.md\` (Antigravity) or \`.codex/agents/${agent}.toml\` (Codex). Or delegate the task to that agent.\n` : '';
  return role + body.replaceAll('{{input}}', "(the user's input: the text given together with this skill)");
}
```
**Guide example:** "Have qa-engineer review the last change." Add: "Start a workflow with a skill, so that the main session is the orchestrator."

### TL-T1010-07 (Minor): three texts do not fit user-only commands (T1013)

**Result of check 4.** No agent or skill tells a model to run one of the 14 commands. The five visible ones are the ones that texts do point a model to. Three texts need a change:
- `implementation/CLAUDE.md:17` is loaded into every session and reads as an order to the model, whose call Claude Code would block. Replace with: "- A new project starts when the user types `/new-project`; you cannot start it yourself. `/discover-skills` you can run."
- `commands/batch.md:20,47` need the content of `/plan`. Name the file: "`/plan` (`commands/plan.md`)".
- `commands/validate-workflow.md:20` and `skills/testing-strategy/SKILL.md:167`: five of the six listed commands are now user-only. Write: "Command regression checks (read the command file; on Claude Code only the user can start most of them):".

**Release notes:** `/sprint-status`, `/team-status` and the other 12 can no longer be the prompt of a session-scoped scheduled task (vendor page "Skills").

**Possible later:** Codex has `policy.allow_implicit_invocation: false` in `agents/openai.yaml` for the same purpose.

### TL-T1010-08 (Minor): wrong or outdated statements in the guides

| Place | Replace with |
|---|---|
| `antigravity-setup.md:24` | "Five have `trigger: "glob"` with `globs`; `git-workflow.md` has `model_decision`, so the agent reads it when the description fits" |
| `antigravity-setup.md:25`, `codex-setup.md:27` | "18 commands" (`prepare-release` stays in the emage.code repository) |
| `antigravity-setup.md:177`, `codex-setup.md:67` | "45 skills" |
| `codex-setup.md:22` | "The installed file has 11,261 bytes, about a third of the limit; your own files add to it" |
| `codex-setup.md:26` | "`AGENTS.md` names the coding standards, the security guidelines, the Git workflow and the PoC guidelines" (true after -04) |
| `codex-setup.md:67`, "not measured" | "Names and locations of the 45 skills are about 4,400 characters; with descriptions about 11,200" |
| `codex-setup.md:109` | "To set up a generated server yourself, move its table out of the marked block; the installer then leaves its own entry out. Never define one name twice: Codex and the installer refuse the file" |
| `README.md:139`, `implementation/README.md:31` | delete "not yet tested" |
| `mcp-servers.md:392` | "The generated file validates against the vendor's schema (read 2026-12-22); no client was run" |

### TL-T1010-09 (Minor): a clone with CRLF line ends looks like user changes
`scripts/install-owned-tree.py`, `plan_wanted`, `plan_retired`

**Problem.** With `core.autocrlf`, the next `--update` printed 116 "replacing your changed" notes in my test, and three retired skills stayed as "yours now".

**Fix.** Use one test in both places:
```python
def unchanged(data: bytes, digest: str) -> bool:
    """Git can write CRLF line ends on checkout (core.autocrlf); that is no change of the user's."""
    return digest in (sha256(data), sha256(data.replace(b"\r\n", b"\n")))
```
I did not run this change.

### TL-T1010-10 (Minor): two comments in the wrong
- `test_codex_antigravity_projection.py:187` says that the generator stops "before the first write". It does not: three refusals left 10, 47 and 48 new files. Write: "The generator stops with an error when a source or manifest cannot be expressed; files written before that stay."
- `sync.mjs:1495-1496`: the T677 comment belongs to `syncAgents` and now stands above `TOOL_WORDS`. Move it back.

## What I ran

| Check | Result |
|---|---|
| 21 test modules, one by one: every changed module plus `test_root_install_parity` | 20 pass, 1 fails (-01) |
| `sync.mjs --check`, `generate-registry.py --check` | no drift in 440 files |
| Older platforms | only the 14 Claude Code commands and `.mcp.json` differ, all from T1013 |
| `.codex/config.toml` against `config-schema.json` | 0 errors; a deliberate typo gives 1 |
| Agent TOML files | all 28 parse, exactly the three required fields |
| Codex sizes | `AGENTS.md` 11,261 of 32,768 bytes; skill list about 4,400 characters (limit 8,000 when the window is unknown) |
| Antigravity sizes | largest rule 10,382 of 24,000 bytes; all rules and `AGENTS.md` 53,148 bytes, about 13,000 to 18,000 tokens if all were loaded; skills and agents about 4,000 to 5,400 tokens, without MCP tools |
| One-level scan | all agents, rules and skills are at the right depth |
| Installer scenarios | see below |
| `config.toml` merge, 19 inputs | user text kept, second run identical, clear refusals |
| `tb_delta_scorecard.py`, 9 logs of my own; `--probe-task`, 5 calls | classification as documented; four calls refused, three of them by the new checks; the fifth stopped earlier because harbor is not installed |

**Installer scenarios, all as ADR-019 D6 says:** both orders give equal trees; a second run and `--update` change nothing; an own file in the way stops `--platform all` before the first write; five damaged records, a missing record, a read-only folder, a linked `skills` folder and a path with a space are handled; retired files go, changed ones and own neighbours stay.

**Mutations on a copy:**

| Mutation | Found by a test? |
|---|---|
| Codex deny list cut | **No** (-05) |
| Antigravity deny list cut | Yes, by the installer test |
| Role line dropped | **No** (-06) |
| Second brace group not expanded; `"""` not escaped | No, but no source uses either, so the output is the same |
| Helper: recorded platforms forgotten; only the first tree checked; note inverted | Yes, all three |
| TOML merge: direct write; line ends always LF; key behind the block accepted | Yes, all three |

The proposals in -01 to -06 were applied in a copy, except the guide texts. There the projection and audience tests that they touch pass, and so do function size, context size and four related modules. The release-text pin named in -04 still needs its new form.

## What is good
- The installer checks everything first, names every file in the way, and writes the record last. Its messages say what to do next.
- The TOML merge edits text, keeps the user's bytes, and compares the parsed result with what it must be.
- An unknown tool name or an instruction without a trigger stops the generator instead of producing a file that the client drops.
- The guides separate "enforced", "asks" and "instruction only", and list what nobody has observed.
- The refusal fields in the scorecard are additive and use `null` for "unknown".

## What I could not check
- Nothing ran in Codex or Antigravity. Open: whether workspace agents honour `inheritMcp`; whether `run_command` works for long commands without `manage_task`, which we do not list; whether a Codex subagent can start others.
- The `/context` figures of T1013: not repeated.
- With `--platform all`, other clients may read `.agents/skills/` as well and list skills twice. Their documentation was not in the folder.
- `tests/run.py` as a whole, a paid benchmark run, and the held-out tests.
