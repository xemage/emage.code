Based on: `docs/artifacts/tech-lead-t1010-codex-antigravity-v1.md`; `docs/artifacts/security-review-t1009-codex-antigravity-v1.md`; `docs/plans/plan-240-codex-antigravity.md`; `docs/decisions/ADR-019-add-codex-and-antigravity.md` (proposed); merge request !775, head e39f2513bb742e4445b04afb10bda54d81516183, delta from 5901728a

# Code review T1010, re-check: Codex and Antigravity (plan-240)

## VERDICT: CONDITIONAL_PASS

**Gate:** implementation. Decision IDs: ADR-019 (proposed), ADR-014, ADR-018. Review mode: read-only.

**Merge permitted: Yes, with conditions tracked**, once the pipeline is green and the Security Engineer has confirmed the T1009 fixes. Both blockers of v1 are fixed.

**Conditions** (owner: orchestrator, T1012; due before the release gate):
- [ ] TL-T1010-11 (Major). Better in this merge request: it is one sentence, and it affects the start that the guide recommends.
- [ ] TL-T1010-12 to -14 (Minor)
- [ ] The two open remainders of -07 and -08

## Status of the ten findings

| Finding | Status | Checked by |
|---|---|---|
| -01 failing test | Fixed | The module passes |
| -02 `inheritMcp` | Fixed | `false` in all 28 agents; a test pins it; guide, ADR and `PREREQUISITES.md` agree. Decision recorded: also `false` for the two orchestrators |
| -03 missing tools | Fixed for the agent itself | Each file lists its real tools. The same text misleads a session that only acts in the role: -11 |
| -04 dead references | Fixed for a single platform | No unprefixed command reference is left in `.agents/` or `.codex/`. Two remainders: -12, -13 |
| -05 Codex deny list | Fixed | My mutation now fails a test |
| -06 role line | Fixed | My mutation now fails a test; all 19 skills name an existing file on both clients |
| -07 T1013 texts | Fixed, except the release note | See "Open remainders" |
| -08 guides | Fixed, except one value | See "Open remainders" |
| -09 CRLF | Fixed | New test; retired files go and no false note appears |
| -10 comments | Fixed | Read |

**Open remainders**
- **-07:** no document says that the 14 user-only commands can no longer be the prompt of a session-scoped scheduled task on Claude Code. Add to item 58 of `docs/tracked-debt.md`: "It also says that on Claude Code only the user can start 14 of the commands, so `/sprint-status` and `/team-status` no longer work as the prompt of a session-scoped scheduled task."
- **-08:** `codex-setup.md:67` still says "How the 45 skills fit is not measured". Replace with: "Names and locations of the 45 skills are about 4,400 characters, with descriptions about 11,200."

## New findings

### TL-T1010-11 (Major): on Antigravity the recommended start is told that it has no servers
`implementation/scripts/sync.mjs:1570` (`antigravityNote`)

**Problem.**
- The guide says to start in the default agent with `/emage-new-project`, because "that session has the MCP servers".
- The skill's first line then says: act as the `orchestrator` agent, "first read `.agents/agents/orchestrator.md`".
- That file now begins: "You have only these tools ... you have no MCP tool ... Ask the agent that started you, or the user".

So the only session that has the servers reads that it has none. All 19 command skills lead to such a file. `/emage-security-audit` is another example: the session that could run the audit tools is told to ask for their results. This comes from my own proposals -03 and -06, which I did not check together.

**Insert after the line `'Read `AGENTS.md` in the project root; ...'` and its following `''`:**
```js
    'The points below are for the agent that the client starts from this file. If a skill told you to read this file and act in the role, you keep the tools and the MCP servers of your own session, within the rules of the role.',
    '',
```
**Test**, after the `Read AGENTS.md` assertion:
```python
                self.assertIn("you keep the tools and the MCP servers of your own session", note)
```

### TL-T1010-12 (Minor): `--platform all` still sends a Codex user to the wrong folder
`scripts/render_installed_agents.py:80-105,142`

**Problem.** The fixes for the PoC guidelines and the Git workflow apply to a single platform only. With `all`, `AGENTS.md` still says "your platform's rules folder", which on Codex is `.codex/rules/`, the command rules. It does not name `git-workflow.md` at all. No test pins either text: I removed the PoC path for single platforms and `test_install_codex_antigravity` passed.

**Replace** in `_refs_for_all`:
```python
    code_ref = (
        "- See "
        + ", ".join(f"`{p}`" for p in standards_paths)
        + ". Codex: read `git-workflow.md` there before Git."
    )
```
```python
    poc_ref = "read `poc-guidelines` in your rules folder (Codex: `.codex/instructions/`) first."
    return {"skills": skills_ref, "code": code_ref, "sec": sec_ref, "readme": readme_ref, "mcp": mcp_ref, "poc": poc_ref}
```
In `render`, make the `poc` pair a normal entry of `replacements` and delete the `if "poc" in refs:` block.

**Test**, in `test_paths_of_each_platform_exist_and_all_names_each_folder_once`:
```python
            named = {"codex": (".codex/instructions/poc-guidelines.md", ".codex/instructions/git-workflow.md"),
                     "antigravity": (".agents/rules/poc-guidelines.md",), "all": (".codex/instructions/",)}
            self.assertLessEqual(set(named[platform]), paths)
```
The size check still passes: 28,498 of 28,500 characters for Opencode. The next addition there needs a cut or a higher ceiling.

### TL-T1010-13 (Minor): `commands/<name>.md` does not exist on the new clients
Six places: `emage-batch` (2), `memory-management`, `skillify` and the `orchestrator` agent of each client

**Problem.** The texts name `commands/plan.md`, `commands/skillify.md` or `commands/consolidate-memory.md`. There these are skills. The two places in `emage-batch` come from my proposal -07.

**Replace the `return` of `commandsAsSkills`:**
```js
  const skill = (all, name, form) => (manifest.commandNames.has(name) ? form(manifest.commandPrefix + name) : all);
  return text
    .replace(/`commands\/([a-z][a-z-]*)\.md`/g, (all, name) => skill(all, name, (s) => `\`.agents/skills/${s}/SKILL.md\``))
    .replace(/(?<![A-Za-z0-9_.\/>-])\/([a-z][a-z-]*)(?![A-Za-z0-9_\/.-])/g, (all, name) => skill(all, name, (s) => s));
```
**Test**, first line after `names` in `as_skills`:
```python
    text = re.sub(rf"`commands/({names})\.md`", r"`.agents/skills/emage-\1/SKILL.md`", text)
```

### TL-T1010-14 (Minor): the credential warning names the wrong field for a header
`scripts/merge-codex-toml.py:245`

**Problem.** For a literal value in `http_headers` the message advises `env_vars`. That key forwards variables to a server that Codex starts, not to a header.

**Replace the end of the message:**
```python
                     "secret, remove it from the file, revoke it and name the variable in `env_vars` instead (for a header: "
                     "`env_http_headers` or `bearer_token_env_var`)")
```

## What I ran at this head

| Check | Result |
|---|---|
| 21 test modules, one by one | all pass |
| `sync.mjs --check`, `generate-registry.py --check` | no drift in 440 files |
| `.codex/config.toml` and the 28 agent files (without `name` and `description`) against the vendor's schema | 0 errors; a misspelled feature name gives 1 |
| Update from 5901728a to this head, both platforms | changed files replaced, no false note; the trees equal a fresh install |
| Codex `AGENTS.md` | 11,370 of 32,768 bytes |
| Proposals -11 to -14, in a copy | projection, function size, context size, release text, TOML merge, platform projections and the path test pass |

**Mutations on a copy:**

| Mutation | Found by a test? |
|---|---|
| Codex deny list cut (missed in v1) | Yes |
| Role line dropped (missed in v1) | Yes |
| `inheritMcp` removed | Yes |
| Skill texts without the prefix | Yes |
| Retired files always removed | Yes |
| PoC path not rendered | **No** (-12) |

**Read as a user:**
- Antigravity: `context-retriever`, `security-engineer`, `orchestrator`, `tech-lead`.
- Codex: `qa-engineer`, `release-manager`, `context-retriever`, `poc-orchestrator`.
- Skills, shared by both: `emage-plan`, `emage-batch`, `emage-security-audit`, `emage-discover-skills`.

Apart from -11 and -13 the instructions can be followed.

## What is good
- `enabled_tools` is derived from the agents' own tool lists, so it cannot drift from them, and a test compares the two.
- The merge of both reviews gives one short block for each agent instead of two.
- The guides now name what the main session loses on Codex (merge, push, tag, release) and what to use instead.
- The debt file holds the live check as concrete steps with dummy values.

## What I could not check
- Nothing ran in Codex or Antigravity. TD-T1009-01 covers the live check. Two points from v1 are not in it: whether `run_command` handles long commands without `manage_task`, and whether a Codex agent can start others.
- The new security settings (`[features]`, `approvals_reviewer`, the Antigravity deny rules) were read or checked against the schema, not judged; that is the Security Engineer's part.
- `tests/run.py` as a whole and the held-out tests.
