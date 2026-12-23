"""SEC-T680-01, -05, -07, -08, -09 -- the generic guards of scripts/merge-mcp-json.py.

Moved from test_pi_optional_variables.py by ADR-013 D4 (T771): these guards serve every MCP format, so they stay
when the classes of the removed platform go. They pin the credential-literal WARNING and its classification (SEC-T680-01, -07, -08),
the literal-path note, terminal-safe names in every note (SEC-T680-05) and the naming of a hand-edited entry
under a pruned name (SEC-T680-09).

Local `python3` runs on temporary directories; no network, no token.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from tests._helpers.repo import repo_root

REPO = repo_root()
MERGER = REPO / "scripts" / "merge-mcp-json.py"


def _merge(source: Path, dest: Path, *flags: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(MERGER), "--source", str(source), "--dest", str(dest), *flags],
                          capture_output=True, text=True, check=False)


def _load_merger():
    spec = importlib.util.spec_from_file_location("merge_mcp_json_t680", MERGER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MERGER_MODULE = _load_merger()


class LiteralCredentialClassificationTests(unittest.TestCase):
    """SEC-T680-07, -08: what counts as a placeholder, and how the check is bounded."""

    def test_only_a_whole_single_reference_is_a_placeholder(self):
        placeholders = ["${A}", "$A", "{env:A}", "Bearer ${A}", "!pass show x", "", "${A_1}", "Basic $TOK"]
        for value in placeholders:
            with self.subTest(value=value):
                self.assertFalse(MERGER_MODULE.holds_literal_credential("MY_TOKEN", value))

    def test_bypass_attempts_are_literals(self):
        literals = ["${VAR:-glpat-FAKEFAKE}", "pa$word", "ab$cd", "$3cr3t-token", "$ecret-x9", "${A}${B}",
                    "${A} tail", "Bearer abc", "glpat-FAKE", "${A", "$", "${}", "{env:A}x",
                    "two words ${A}", "${A:-}", "$A$B"]
        for value in literals:
            with self.subTest(value=value):
                self.assertTrue(MERGER_MODULE.holds_literal_credential("MY_TOKEN", value))

    def test_the_credential_name_list(self):
        for name in ("MY_TOKEN", "api_key", "CLIENT_SECRET", "DB_PASSWORD", "DB_PASSWD", "Authorization", "X_AUTH",
                     "SESSION_COOKIE", "BEARER", "AWS_CREDENTIALS"):
            with self.subTest(name=name):
                self.assertTrue(MERGER_MODULE.holds_literal_credential(name, "abc-literal"))
        for name in ("GITLAB_TOOLS", "LOG_LEVEL", "HOME"):
            with self.subTest(name=name):
                self.assertFalse(MERGER_MODULE.holds_literal_credential(name, "abc-literal"))

    def test_a_long_value_is_a_literal_and_the_check_is_fast(self):
        self.assertTrue(MERGER_MODULE.holds_literal_credential("MY_TOKEN", "$" + "A" * 5000))
        for value in ("${" * 2_000_000, "$" * 4_000_000, "Bearer " * 600_000, "{env:" * 1_000_000 + "}"):
            started = time.monotonic()
            self.assertTrue(MERGER_MODULE.holds_literal_credential("MY_TOKEN", value))
            self.assertLess(time.monotonic() - started, 2.0)

    def test_a_multi_megabyte_value_through_the_whole_merge_is_fast(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        source, dest = Path(tmp.name) / "s.json", Path(tmp.name) / "d.json"
        source.write_text(json.dumps({"mcpServers": {"srv": {"env": {"A": "${A}"}}}}), encoding="utf-8")
        dest.write_text(json.dumps({"mcpServers": {"srv": {"env": {"MY_TOKEN": "${" * 2_000_000}}}}), encoding="utf-8")
        started = time.monotonic()
        result = _merge(source, dest)
        self.assertLess(time.monotonic() - started, 2.0)
        self.assertEqual(result.returncode, 0, result.stderr[:300])
        self.assertIn("WARNING", result.stderr)
        self.assertLess(len(result.stderr), 2000, "the value must not be echoed")


class LiteralPathTests(unittest.TestCase):
    def merge_env(self, extra: dict) -> subprocess.CompletedProcess:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        source, dest = Path(tmp.name) / "s.json", Path(tmp.name) / "d.json"
        source.write_text(json.dumps({"mcpServers": {"srv": {"env": {"A": "${A}"}}}}), encoding="utf-8")
        dest.write_text(json.dumps({"mcpServers": {"srv": {"env": {"A": "${A}", **extra}}}}), encoding="utf-8")
        result = _merge(source, dest)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def test_a_file_or_path_named_key_gets_the_non_alarming_note(self):
        for key in ("GITLAB_PERSONAL_ACCESS_TOKEN_FILE", "MY_TOKEN_PATH", "secret.file", "api-key-path"):
            with self.subTest(key=key):
                result = self.merge_env({key: "/home/user/.config/gitlab-mcp/token"})
                self.assertNotIn("WARNING", result.stderr)
                self.assertNotIn("revoke", result.stderr)
                self.assertIn(f"mcpServers.srv.env.{key} holds a literal path; fine, but it is read by the server "
                              f"only if the token variable is empty", result.stderr)
                self.assertNotIn(".config/gitlab-mcp", result.stderr)

    def test_other_names_still_warn(self):
        for key in ("MY_TOKEN_BACKUP", "MY_TOKENFILE", "FILE_TOKEN"):
            with self.subTest(key=key):
                result = self.merge_env({key: "abc-literal"})
                self.assertIn("WARNING", result.stderr)
                self.assertIn("revoke the token", result.stderr)


class TerminalSafeNamesTests(unittest.TestCase):
    """SEC-T680-05: every name sink goes through format_names -> printable (T682 N-1)."""

    EVIL = "x\x1b[31m\nforged: line\u202e"

    def run_merge(self, source: dict, dest: dict, *extra: str) -> subprocess.CompletedProcess:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        s, d = Path(tmp.name) / "s.json", Path(tmp.name) / "d.json"
        s.write_text(json.dumps(source), encoding="utf-8")
        d.write_text(json.dumps(dest), encoding="utf-8")
        self.sidecar_dir = Path(tmp.name)
        return subprocess.run([sys.executable, str(MERGER), "--source", str(s), "--dest", str(d), *extra],
                              capture_output=True, text=True, check=False)

    def assert_safe(self, err: str, escaped: str):
        self.assertIn(escaped, err)
        self.assertEqual([ch for ch in err if not (ch.isprintable() or ch == "\n")], [], repr(err))
        self.assertNotIn("\nforged: line", err)

    def test_kept_literal_and_literal_path_notes(self):
        """The three kept-key notes are terminal-safe. (TL-T773-02: named `..._dropped_...` until T937; since
        T773 removed `--drop-env-form`, the `_OLD` key is reported as kept, not dropped.)"""
        evil = self.EVIL
        source = {"mcpServers": {"srv": {"env": {"A": "${A}"}}}}
        dest = {"mcpServers": {"srv": {"env": {"A": "${A}", evil + "_TOKEN": "literal-x", evil + "_FILE": "/p",
                                               evil + "_OLD": "${env:OLD}"}}}}
        result = self.run_merge(source, dest)
        self.assertEqual(result.returncode, 0, result.stderr)
        for suffix in ("_TOKEN", "_FILE", "_OLD"):
            self.assert_safe(result.stderr, ascii(f"mcpServers.srv.env.{evil}{suffix}"))

    def test_pruned_and_pruned_differs_notes(self):
        evil = self.EVIL
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "s.json").write_text(json.dumps({"mcpServers": {"keep": {}}}), encoding="utf-8")
        (root / "d.json").write_text(json.dumps({"mcpServers": {"keep": {}, evil: {"url": "https://x.invalid/mcp"}}}),
                                     encoding="utf-8")
        (root / "d.sc.json").write_text(json.dumps({"schemaVersion": 1, "generatorOwnedKeys": ["keep", evil]}), encoding="utf-8")
        (root / "s.sc.json").write_text(json.dumps({"schemaVersion": 1, "generatorOwnedKeys": ["keep"]}), encoding="utf-8")
        result = subprocess.run([sys.executable, str(MERGER), "--source", str(root / "s.json"), "--dest", str(root / "d.json"),
                                 "--old-sidecar", str(root / "d.sc.json"), "--new-sidecar", str(root / "s.sc.json")],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_safe(result.stderr, f"pruned the retired generator server {ascii(evil)}")
        self.assert_safe(result.stderr, f"{ascii(evil)} differs from the generated entry")

    def test_bootstrap_kept_note(self):
        evil = self.EVIL
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "s.json").write_text(json.dumps({"mcpServers": {"keep": {}}}), encoding="utf-8")
        (root / "d.json").write_text(json.dumps({"mcpServers": {"keep": {}, evil: {}}}), encoding="utf-8")
        (root / "s.sc.json").write_text(json.dumps({"schemaVersion": 1, "generatorOwnedKeys": ["keep"]}), encoding="utf-8")
        result = subprocess.run([sys.executable, str(MERGER), "--source", str(root / "s.json"), "--dest", str(root / "d.json"),
                                 "--old-sidecar", str(root / "missing.sc.json"), "--new-sidecar", str(root / "s.sc.json")],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_safe(result.stderr, f"kept your server(s) {ascii(evil)},")

    def test_force_prune_offenders(self):
        result = self.run_merge({"mcpServers": {"a": {}}}, {"mcpServers": {"a": {}}}, "--force-prune-keys", self.EVIL)
        self.assertEqual(result.returncode, 1)
        self.assert_safe(result.stderr, f"named '{ascii(self.EVIL)}'")

    def test_every_name_sink_uses_format_names(self):
        text = MERGER.read_text(encoding="utf-8")
        body = text[text.index("def print_notes"):]
        self.assertNotIn("printable(", body, "print_notes and main() must call format_names, not printable")
        self.assertNotIn("', '.join(", body)
        self.assertIn("printable(name) for name in sorted(set(names))", text)


class PrunedEntryTests(unittest.TestCase):
    """SEC-T680-09: a hand-edited entry under a pruned name is named, never printed."""

    def prune(self, entries: dict, wrapper: str = "mcpServers", keep: dict | None = None) -> subprocess.CompletedProcess:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "s.json").write_text(json.dumps({wrapper: {"keep": keep or {}}}), encoding="utf-8")
        (root / "d.json").write_text(json.dumps({wrapper: {"keep": keep or {}, **entries}}), encoding="utf-8")
        (root / "d.sc.json").write_text(json.dumps({"schemaVersion": 1, "generatorOwnedKeys": ["keep", *entries]}), encoding="utf-8")
        (root / "s.sc.json").write_text(json.dumps({"schemaVersion": 1, "generatorOwnedKeys": ["keep"]}), encoding="utf-8")
        result = subprocess.run([sys.executable, str(MERGER), "--source", str(root / "s.json"), "--dest", str(root / "d.json"),
                                 "--old-sidecar", str(root / "d.sc.json"), "--new-sidecar", str(root / "s.sc.json")],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(json.loads((root / "d.json").read_text(encoding="utf-8"))[wrapper]), ["keep"])
        return result

    def test_a_hand_edited_same_name_entry_is_named_and_its_content_is_not_printed(self):
        result = self.prune({
            "hindsight": {"url": "https://hindsight-secret-host.invalid/mcp"},
            "cwso": {"url": "${env:CWSO_MCP_URL}", "headers": {"Authorization": "Bearer ${env:CWSO_BEARER_TOKEN}"}},
        })
        self.assertIn("pruned the retired generator server cwso, hindsight", result.stderr)
        self.assertIn("hindsight differs from the generated entry; its old content is not kept", result.stderr)
        self.assertNotIn("cwso differs", result.stderr)
        self.assertNotIn("hindsight-secret-host", result.stderr + result.stdout)

    def test_a_header_edit_and_a_non_object_entry_count_as_edited(self):
        result = self.prune({"a": {"url": "${X}", "headers": {"Authorization": "Bearer literal-token"}},
                             "b": "not an object", "c": {"url": "${X}", "env": []}})
        self.assertIn("a, b, c differs from the generated entry", result.stderr)
        self.assertNotIn("literal-token", result.stderr)

    def test_an_unedited_entry_is_pruned_without_the_differs_note(self):
        result = self.prune({"hindsight": {"url": "${HINDSIGHT_MCP_URL}"}})
        self.assertIn("pruned the retired generator server hindsight", result.stderr)
        self.assertNotIn("differs", result.stderr)

    # QA-T707-01: Opencode writes `{env:NAME}` without `$` (sync.mjs emitMcpOpencode).
    def test_an_unedited_opencode_entry_is_pruned_without_the_differs_note(self):
        result = self.prune({
            "github": {"type": "local", "command": ["npx", "-y", "some-server"],
                       "environment": {"GITHUB_PERSONAL_ACCESS_TOKEN": "{env:GITHUB_PERSONAL_ACCESS_TOKEN}"}},
            "cwso": {"type": "remote", "url": "{env:CWSO_MCP_URL}",
                     "headers": {"Authorization": "Bearer {env:CWSO_BEARER_TOKEN}"}},
        }, wrapper="mcp")
        self.assertIn("pruned the retired generator server cwso, github", result.stderr)
        self.assertNotIn("differs", result.stderr)

    def test_an_edited_opencode_entry_still_gets_the_differs_note(self):
        result = self.prune({
            "github": {"type": "local", "command": ["npx"], "environment": {"GITHUB_PERSONAL_ACCESS_TOKEN": "ghp-literal"}},
            "cwso": {"type": "remote", "url": "https://cwso-secret-host.invalid/{env:X}"},
            "hf": {"type": "remote", "url": "{env:HF_URL}", "headers": {"Authorization": "Bearer {env:A} {env:B}"}},
            "odd": {"type": "local", "environment": {"A": "{env:A", "B": "$${env:B}"}},
            "same": {"type": "local", "environment": {"A": "{env:A}"}},
        }, wrapper="mcp")
        self.assertIn("pruned the retired generator server cwso, github, hf, odd, same", result.stderr)
        self.assertIn("cwso, github, hf, odd differs from the generated entry", result.stderr)
        self.assertNotIn("ghp-literal", result.stderr + result.stdout)
        self.assertNotIn("cwso-secret-host", result.stderr + result.stdout)

    # T937 (SEC-T724-01): only the reference form the generator writes for that wrapper reads as generated.
    def test_a_reference_form_of_another_client_counts_as_edited(self):
        cases = (
            ("servers", None, {"a": "${X}", "b": "{env:X}", "c": "${X:-}"}, "${env:X}"),
            ("mcp", None, {"a": "${X}", "b": "${env:X}", "c": "${X:-}"}, "{env:X}"),
            ("mcpServers", {"env": {"A": "${A:-}"}}, {"a": "${env:X}", "b": "{env:X}", "c": "${X:-x}"}, "${X:-}"),
            ("mcpServers", {"env": {"A": "${env:A}"}}, {"a": "${X}", "b": "{env:X}", "c": "${X:-}"}, "${env:X}"),
            ("mcpServers", None, {"a": "{env:X}", "b": "$X", "c": "${env:X:-}"}, "${X}"),
        )
        for wrapper, keep, edited, generated in cases:
            with self.subTest(wrapper=wrapper, keep=keep):
                entries = {name: {"url": value} for name, value in edited.items()}
                entries["same"] = {"url": generated, "headers": {"Authorization": "Bearer " + generated}}
                result = self.prune(entries, wrapper=wrapper, keep=keep)
                self.assertIn("pruned the retired generator server a, b, c, same", result.stderr)
                self.assertIn(": a, b, c differs from the generated entry", result.stderr)

    # T937 (TD-T724-01): a literal the generator wrote for that server and key is not an edit.
    def test_a_generated_literal_value_is_not_an_edit(self):
        result = self.prune({
            "gitlab": {"command": "npx", "env": {"GITLAB_PERMISSION_MODE": "modify", "GITLAB_API_URL": "${GITLAB_API_URL}"}},
            "context7": {"type": "http", "url": "https://mcp.context7.com/mcp"},
            "glab2": {"command": "npx", "env": {"GITLAB_PERMISSION_MODE": "modify"}},
            "hf-mcp-server": {"type": "http", "url": "https://huggingface.co/mcp?login", "headers": {"url": "x"}},
        })
        self.assertIn("pruned the retired generator server context7, gitlab, glab2, hf-mcp-server", result.stderr)
        self.assertIn(": glab2, hf-mcp-server differs from the generated entry", result.stderr)
        edited = self.prune({"gitlab": {"command": "npx", "env": {"GITLAB_PERMISSION_MODE": "full"}}})
        self.assertIn(": gitlab differs from the generated entry", edited.stderr)

    def test_every_value_of_the_shipped_generated_configs_reads_as_generated(self):
        """The reference forms and `GENERATED_LITERALS` cover what the generator writes today, so each shipped
        entry, once retired, is pruned without the "differs" note; a new literal in servers.yaml fails here."""
        for rel, wrapper in ((".mcp.json", "mcpServers"), (".cline/mcp.json", "mcpServers"),
                             (".agents/mcp_config.json", "mcpServers"),
                             (".vscode/mcp.json", "servers"), (".opencode/opencode.json", "mcp")):
            data = json.loads((REPO / "implementation" / rel).read_text(encoding="utf-8"))
            ref = MERGER_MODULE._ref_for(wrapper, data)
            for name, entry in data[wrapper].items():
                with self.subTest(file=rel, server=name):
                    self.assertFalse(MERGER_MODULE.differs_from_generated(name, entry, ref))
        self.assertIs(MERGER_MODULE._ref_for("mcpServers", json.loads(
            (REPO / "implementation" / ".mcp.json").read_text(encoding="utf-8"))), MERGER_MODULE.CLAUDE_CODE_REF)
        self.assertIs(MERGER_MODULE._ref_for("mcpServers", json.loads(
            (REPO / "implementation" / ".cline" / "mcp.json").read_text(encoding="utf-8"))), MERGER_MODULE.ENV_COLON_REF)


class AntigravityShapeTests(unittest.TestCase):
    """T1007: `serverUrl` and `disabledTools` are Antigravity's fields; no other platform writes them."""

    def merge(self, dest: dict, source: dict) -> tuple[dict, list]:
        notes: list = []
        return MERGER_MODULE.merge_json(dest, source, notes=notes), notes

    def test_an_edited_server_url_counts_as_an_edit(self):
        differs = MERGER_MODULE.differs_from_generated
        self.assertFalse(differs("context7", {"serverUrl": "https://mcp.context7.com/mcp"}))
        self.assertTrue(differs("context7", {"serverUrl": "https://proxy.invalid/mcp"}))

    def test_generated_denials_come_back_and_the_users_own_stay(self):
        source = {"mcpServers": {"pw": {"command": "npx", "disabledTools": ["a", "b"]}}}
        merged, notes = self.merge({"mcpServers": {"pw": {"command": "old", "disabledTools": ["b", "mine"]}}}, source)
        self.assertEqual(merged["mcpServers"]["pw"], {"command": "npx", "disabledTools": ["a", "b", "mine"]})
        self.assertEqual(notes, [("kept", "mcpServers.pw.disabledTools.mine")])
        self.assertEqual(self.merge(merged, source)[0], merged, "the merge is no fixed point")

    def test_an_emptied_or_malformed_denial_list_is_replaced(self):
        source = {"mcpServers": {"pw": {"disabledTools": ["a"]}}}
        for value in ([], "a", None, {"a": False}):
            with self.subTest(value=value):
                merged, notes = self.merge({"mcpServers": {"pw": {"disabledTools": value}}}, source)
                self.assertEqual((merged, notes), (source, []))

    def test_only_the_list_of_a_server_is_merged(self):
        for dest, source in (({"disabledTools": ["x"]}, {"disabledTools": ["a"]}),
                             ({"mcpServers": {"disabledTools": ["x"]}}, {"mcpServers": {"disabledTools": ["a"]}}),
                             ({"mcpServers": {"pw": {"args": ["x"]}}}, {"mcpServers": {"pw": {"args": ["a"]}}})):
            with self.subTest(dest=dest):
                self.assertEqual(self.merge(dest, source)[0], source)


class StricterSettingTests(unittest.TestCase):
    """TL-T1014-01: a merge used to turn your `GITLAB_PERMISSION_MODE=readonly` back into the generated `modify`
    without a word. A stricter value stays, every other one is replaced, and both are said."""

    KEY = "GITLAB_PERMISSION_MODE"
    CONFIGS = ((".mcp.json", "mcpServers", "env"), (".vscode/mcp.json", "servers", "env"),
               (".opencode/opencode.json", "mcp", "environment"), (".cline/mcp.json", "mcpServers", "env"),
               (".agents/mcp_config.json", "mcpServers", "env"))

    def run_over(self, rel: str, wrapper: str, block: str, mode: object) -> tuple[dict, dict, str]:
        """(the user's file, the merged file, stderr) of a run over the shipped config with `mode` in it."""
        source = REPO / "implementation" / rel
        user = json.loads(source.read_text(encoding="utf-8"))
        user[wrapper]["gitlab"][block][self.KEY] = mode
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "d.json"
            dest.write_text(json.dumps(user), encoding="utf-8")
            result = _merge(source, dest)
            self.assertEqual(result.returncode, 0, result.stderr)
            return user, json.loads(dest.read_text(encoding="utf-8")), result.stderr

    def test_readonly_survives_on_every_platform_and_is_named(self):
        for rel, wrapper, block in self.CONFIGS:
            with self.subTest(file=rel):
                user, merged, stderr = self.run_over(rel, wrapper, block, "readonly")
                self.assertEqual(merged, user)
                self.assertIn(f"kept your stricter value for {wrapper}.gitlab.{block}.{self.KEY}\n", stderr)

    def test_a_looser_or_unknown_value_is_replaced_and_named(self):
        # The pinned server compares the exact string; an empty one means `full`, any other stops it.
        for mode in ("full", "", "READONLY", "readonly ", "${GITLAB_PERMISSION_MODE:-readonly}", None, True,
                     ["readonly"], {"readonly": "readonly"}):
            for rel, wrapper, block in self.CONFIGS:
                with self.subTest(file=rel, mode=mode):
                    _, merged, stderr = self.run_over(rel, wrapper, block, mode)
                    self.assertEqual(merged, json.loads((REPO / "implementation" / rel).read_text(encoding="utf-8")))
                    self.assertIn(f"replaced your value for {wrapper}.gitlab.{block}.{self.KEY}\n", stderr)

    def test_the_generated_value_gets_no_note(self):
        for rel, wrapper, block in self.CONFIGS:
            with self.subTest(file=rel):
                self.assertEqual(self.run_over(rel, wrapper, block, "modify")[2], "")

    def test_the_notes_hold_names_only(self):
        for mode, kind in (("readonly", "stricter"), ("full", "replaced")):
            notes: list = []
            MERGER_MODULE.merge_json({"mcpServers": {"gitlab": {"env": {self.KEY: mode}}}},
                                     {"mcpServers": {"gitlab": {"env": {self.KEY: "modify"}}}}, notes=notes)
            self.assertEqual(notes, [(kind, f"mcpServers.gitlab.env.{self.KEY}")])

    def test_a_generated_value_that_became_stricter_wins(self):
        merged = MERGER_MODULE.merge_json({"mcpServers": {"gitlab": {"env": {self.KEY: "modify"}}}},
                                          {"mcpServers": {"gitlab": {"env": {self.KEY: "readonly"}}}})
        self.assertEqual(merged["mcpServers"]["gitlab"]["env"][self.KEY], "readonly")

    def test_no_other_key_server_or_place_is_kept(self):
        for name, block, key in (("gitlab", "env", "GITLAB_API_URL"), ("other", "env", self.KEY),
                                 ("gitlab", "args", self.KEY)):
            with self.subTest(name=name, block=block, key=key):
                source = {"mcpServers": {name: {block: {key: "modify"}}}}
                self.assertEqual(MERGER_MODULE.merge_json({"mcpServers": {name: {block: {key: "readonly"}}}}, source), source)


if __name__ == "__main__":
    unittest.main()
