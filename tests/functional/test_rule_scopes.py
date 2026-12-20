"""plan-237: what every session loads stays short, and what is no longer always loaded stays findable.

- `git-workflow` is the only rule with `applyTo: "**"`, and it is short; its commands are in skill `worktree-isolation`.
- `poc-guidelines` loads for PoC work only; the PoC orchestrator names its path.
- The security constraints and guards are in AGENTS.md; the checklists of `security-guidelines` load with code.
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests._helpers.frontmatter import parse_file
from tests._helpers.repo import implementation_root, knowledge_root, repo_root

RULES = knowledge_root() / "instructions"
SKILLS = knowledge_root() / "skills"
GIT_RULE_MAX_CHARS = 2000


def scope(rule: str) -> str:
    return parse_file(RULES / f"{rule}.md")[0]["applyTo"]


def body(path: Path) -> str:
    return path.read_text(encoding="utf-8").split("\n---\n", 1)[1]


class GitRuleTests(unittest.TestCase):
    def test_the_git_rule_is_always_on_and_short(self):
        self.assertEqual(scope("git-workflow"), "**")
        self.assertLess(len(body(RULES / "git-workflow.md")), GIT_RULE_MAX_CHARS)

    def test_the_git_rule_and_the_worktree_skill_use_no_destructive_command_and_no_local_merge(self):
        for path in (RULES / "git-workflow.md", SKILLS / "worktree-isolation" / "SKILL.md"):
            commands = "\n".join(re.findall(r"```bash\n(.*?)```", path.read_text(encoding="utf-8"), re.S))
            with self.subTest(file=path.name):
                for word in ("--force", "reset --hard", "branch -D", "checkout main", "switch main", "git merge agent/"):
                    self.assertNotIn(word, commands)

    def test_the_names_in_the_skill_are_the_names_in_the_rule(self):
        rule, skill = body(RULES / "git-workflow.md"), body(SKILLS / "worktree-isolation" / "SKILL.md")
        for text in (rule, skill):
            self.assertIn("agent/<agent-slug>/<task-id>", text)
            self.assertIn("../worktrees/agent-<agent-slug>-<task-id>", text)

    def test_the_recovery_commands_keep_the_commit_and_the_working_tree(self):
        """Runs the commands of the skill in a throwaway repository, from the protected branch and from another one."""
        for start in ("develop", "other"):
            with self.subTest(start=start):
                self.run_recovery(start)

    def run_recovery(self, start: str) -> None:
        section = body(SKILLS / "worktree-isolation" / "SKILL.md").split("## Recover a Commit", 1)[1]
        block = re.search(r"```bash\n(.*?)```", section, re.S).group(1).replace("<new-branch-name>", "rescue")
        with tempfile.TemporaryDirectory() as tmp:
            def sh(script: str, cwd: str = "work") -> str:
                env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": tmp, "GIT_CONFIG_NOSYSTEM": "1"}
                done = subprocess.run(["bash", "-euc", script], cwd=Path(tmp) / cwd, env=env, text=True,
                                      capture_output=True, timeout=60)
                self.assertEqual(done.returncode, 0, done.stderr)
                return done.stdout.strip()
            (Path(tmp) / "work").mkdir()
            sh("git init -q --bare ../origin.git; git init -q .; git switch -qc develop; git remote add origin ../origin.git; "
               "git config user.name t; git config user.email t@example.invalid; echo a > a; git add a; git commit -qm one; "
               "git push -qu origin develop; echo b > b; git add b; git commit -qm mistake; echo dirty > c")
            mistake = sh("git rev-parse HEAD")
            sh(f"git switch -q {start} 2>/dev/null || git switch -qc {start} origin/develop")
            sh(block)
            self.assertEqual(sh("git rev-parse develop"), sh("git rev-parse origin/develop"))
            self.assertEqual(sh("git rev-parse rescue"), mistake)
            self.assertEqual(sh("git rev-parse origin/rescue"), mistake)
            self.assertEqual(sh("cat c"), "dirty")


class PocRuleTests(unittest.TestCase):
    # maturity-evidence: instruction/poc-guidelines
    PATHS = {"claude-code": ".claude/rules/poc-guidelines.md",
             "github": ".github/instructions/poc-guidelines.instructions.md",
             "opencode": ".opencode/instructions/poc-guidelines.md",
             "cline": ".clinerules/poc-guidelines.md"}

    def test_the_poc_rule_does_not_load_in_production_work(self):
        self.assertEqual(scope("poc-guidelines"), "**/{POC-DEBT-SCORECARD,TECHNICAL-DEBT}.md")
        for platform, rel in self.PATHS.items():
            front = parse_file(implementation_root() / rel)[0]
            with self.subTest(platform=platform):
                self.assertEqual(front.get("paths") or front.get("applyTo"), scope("poc-guidelines"))
        opencode = json.loads((implementation_root() / ".opencode" / "opencode.json").read_text(encoding="utf-8"))
        self.assertNotIn("instructions/poc-guidelines.md", opencode["instructions"])

    def test_the_poc_orchestrator_names_the_path_on_every_platform_and_passes_it_on(self):
        text = body(knowledge_root() / "agents" / "poc-orchestrator.md")
        section = text.split("## Rule File", 1)[1].split("\n## ", 1)[0]
        for rel in self.PATHS.values():
            self.assertIn(f"`{rel}`", section)
        self.assertRegex(text, r"3\. \*\*Inputs\*\*: The path of the `poc-guidelines` rule")
        for command in ("new-poc", "evaluate-poc", "poc-demo"):
            with self.subTest(command=command):
                self.assertIn("Read the `poc-guidelines` rule first", body(knowledge_root() / "commands" / f"{command}.md"))


class SecurityCoreTests(unittest.TestCase):
    """The constraints and the guards stay always loaded (AGENTS.md); the checklists load with code and configuration."""

    # constraint title in the rule file -> what the always-loaded line must say
    CONSTRAINTS = {
        "No secrets in source control": "No secrets in source control",
        "No real PII in test data": "No real personal data in test or demo data",
        "No disabled security checks": "No security check is disabled or bypassed",
        "No unvalidated external input": "No external input is used before it is validated",
        "No privilege escalation paths": "No agent or service gives itself more permissions",
        "No unencrypted sensitive data at rest": "No sensitive data is stored unencrypted",
    }
    GUARDED = ("git push --force", "git reset --hard", "git clean -fd", "git branch -D", "rm -rf")
    SECRET_FILES = (".env", ".env.*", "credentials.json", "*.pem", "*.key", "id_rsa", "secrets.yaml")

    def core(self) -> str:
        text = (implementation_root() / "AGENTS.md").read_text(encoding="utf-8")
        return text.split("\n## Security\n", 1)[1].split("\n## ", 1)[0]

    def test_the_core_states_every_constraint_of_the_rule_file(self):
        rule = body(RULES / "security-guidelines.md").split("## Immutable Security Constraints", 1)[1].split("\n## ", 1)[0]
        self.assertEqual(re.findall(r"^\d\. \*\*(.+?)\*\*", rule, re.M), list(self.CONSTRAINTS))
        numbered = re.findall(r"^\d\. (.+)$", self.core(), re.M)
        self.assertEqual(len(numbered), len(self.CONSTRAINTS))
        for line, want in zip(numbered, self.CONSTRAINTS.values()):
            self.assertTrue(line.startswith(want), line)

    def test_the_core_states_every_guard_of_the_rule_file(self):
        rule = body(RULES / "security-guidelines.md").split("## Agent Safety Guards", 1)[1].split("\n## ", 1)[0]
        for needle in self.GUARDED + tuple(f"`{name}`" for name in self.SECRET_FILES):
            with self.subTest(needle=needle):
                self.assertIn(needle, rule)
                self.assertIn(needle, self.core())

    def test_the_rule_file_loads_with_code_and_configuration(self):
        names = re.fullmatch(r"\*\*/\{(.+)\}", scope("security-guidelines")).group(1).split(",")
        code = re.fullmatch(r"\*\*/\*\.\{(.+)\}", scope("coding-standards")).group(1).split(",")
        for ext in code + ["sql", "sh", "tf", "yml", "yaml", "json", "toml"]:
            self.assertIn(f"*.{ext}", names)
        self.assertIn("Dockerfile*", names)

    def test_git_is_the_only_rule_that_always_loads(self):
        always = [p.stem for p in sorted(RULES.glob("*.md")) if parse_file(p)[0].get("applyTo", "**") == "**"]
        self.assertEqual(always, ["git-workflow"])


class TokenUseTests(unittest.TestCase):
    def test_no_source_states_a_default_token_budget(self):
        """Budgets were self-reported, had no unit and contradicted each other; a limit is the user's decision."""
        files = [implementation_root() / "AGENTS.md", *sorted(knowledge_root().rglob("*.md")),
                 *(root / name / "_template.md" for root in (repo_root() / "docs", implementation_root() / "docs")
                   for name in ("plans", "checkpoints"))]
        for path in files:
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=str(path.relative_to(repo_root()))):
                self.assertNotRegex(text, r"(?i)(≤|<=)\s*\d+k tokens|\| \d+k (tokens )?\|")
                self.assertNotRegex(text, r"(?i)phase budget|budget variance|token envelope")


class CheckpointTests(unittest.TestCase):
    def test_no_source_tells_an_agent_to_shorten_a_written_checkpoint(self):
        text = body(SKILLS / "checkpoint-protocol" / "SKILL.md")
        self.assertIn("**Keep every checkpoint in full.**", text)
        for path in sorted(knowledge_root().rglob("*.md")):
            with self.subTest(file=path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?i)compress(ed|ion)?\b[^\n]{0,40}checkpoint|checkpoints?[^\n]{0,40}compress")


if __name__ == "__main__":
    unittest.main()
