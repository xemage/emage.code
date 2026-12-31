"""scripts/merge-codex-toml.py: the block of emage.code in a user's .codex/config.toml (T1007, ADR-019 D6)."""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from tests._helpers.repo import implementation_root, repo_root

SCRIPT = repo_root() / "scripts" / "merge-codex-toml.py"
SHIPPED = implementation_root() / ".codex" / "config.toml"
START = "# >>> emage.code MCP servers >>>"
END = "# <<< emage.code MCP servers <<<"
SOURCE = """# Generated servers.

[mcp_servers.gitlab]
command = "npx"
args = ["-y", "x@1"]
env = { MODE = "modify" }

[mcp_servers.memory]
command = "npx"

[mcp_servers.hf-mcp-server]
url = "https://example.invalid/mcp"
"""
OURS = {"gitlab", "memory", "hf-mcp-server"}
USER = """# my settings
model = "m"   # kept
ratio = nan

[features]
web = true

[mcp_servers.mine]
command = "mine"
"""


class MergeCase(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="emage-codex-toml-")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.source, self.dest = self.tmp / "generated.toml", self.tmp / "config.toml"
        self.source.write_text(SOURCE, encoding="utf-8")

    def run_script(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, "-I", str(SCRIPT), "--source", str(self.source), "--dest",
                               str(self.dest), *args], capture_output=True, text=True, timeout=60, check=False)

    def merge(self, before: str | bytes | None = None) -> tuple[bytes, str]:
        """(the merged bytes, stderr). A second run must find nothing to do."""
        if before is not None:
            self.dest.write_bytes(before if isinstance(before, bytes) else before.encode("utf-8"))
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        merged, mtime = self.dest.read_bytes(), self.dest.stat().st_mtime_ns
        again = self.run_script()
        self.assertEqual((again.returncode, self.dest.read_bytes()), (0, merged), again.stderr)
        self.assertEqual(self.dest.stat().st_mtime_ns, mtime, "an unchanged file was rewritten")
        self.assertIn("already up to date", again.stdout)
        return merged, proc.stderr

    def refuse(self, before: str | bytes) -> str:
        raw = before if isinstance(before, bytes) else before.encode("utf-8")
        self.dest.write_bytes(raw)
        for args in (("--validate-only",), ("--dry-run",), ()):
            proc = self.run_script(*args)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertTrue(proc.stderr.startswith("error: "), proc.stderr)
            self.assertNotIn("Traceback", proc.stderr)
            self.assertEqual(self.dest.read_bytes(), raw)
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), ["config.toml", "generated.toml"])
        return proc.stderr

    @staticmethod
    def data(raw: bytes) -> dict:
        return tomllib.loads(raw.decode("utf-8").removeprefix("\ufeff"), parse_float=str)

    def assert_block_added(self, merged: bytes, user: bytes, left_out: set[str] = frozenset()) -> None:
        """The user's bytes are a prefix, their data is unchanged, and our tables are there."""
        self.assertTrue(merged.startswith(user))
        data, own = self.data(merged), self.data(user)
        servers = data.pop("mcp_servers", {})
        own_servers = own.pop("mcp_servers", {})
        self.assertEqual(data, own)
        self.assertEqual({k: v for k, v in servers.items() if k in own_servers}, own_servers)
        self.assertEqual(set(servers), set(own_servers) | (OURS - left_out))


class NewBlock(MergeCase):
    def test_no_file_gets_the_block(self) -> None:
        merged, err = self.merge()
        lines = merged.decode("utf-8").splitlines()
        self.assertEqual((lines[0], lines[-1], err), (START, END, ""))
        self.assertEqual(self.data(merged), tomllib.loads(SOURCE))
        self.assertEqual(self.dest.stat().st_mode & 0o022, 0)

    def test_the_block_is_appended_and_the_rest_stays_byte_identical(self) -> None:
        cases = {"plain": USER, "empty": "", "comment only": "# only a comment", "no final newline": USER.rstrip("\n"),
                 "crlf": USER.replace("\n", "\r\n"), "bom": "\ufeff" + USER, "bom only": "\ufeff",
                 "bom and crlf, no final newline": "\ufeff" + USER.replace("\n", "\r\n").rstrip(),
                 "ends in an array of tables": USER + "[[profile]]\nname = 'a'\n", "empty table": "[mcp_servers]\n",
                 "blank lines": USER + "\n\n\n"}
        for name, text in cases.items():
            with self.subTest(case=name):
                self.dest.unlink(missing_ok=True)
                raw = text.encode("utf-8")
                merged, err = self.merge(raw)
                self.assertEqual(err, "")
                self.assert_block_added(merged, raw)
                self.assertEqual(merged.count(b"\n") == merged.count(b"\r\n"), "crlf" in name)

    def test_marker_text_inside_a_string_is_no_marker(self) -> None:
        for quote in ('"""', "'''"):
            for inner in (f"{START}\n[mcp_servers.x]\n{END}\n", f"{START}\n", f"{END}\n{START}\n", f"  {START}\n"):
                with self.subTest(quote=quote, inner=inner):
                    text = f"note = {quote}\n{inner}{quote}\nother = 1\n"
                    merged, _ = self.merge(text)
                    self.assert_block_added(merged, text.encode("utf-8"))

    def test_strings_and_comments_that_could_confuse_the_scanner(self) -> None:
        text = ('a = "# not a comment \\" \'\'\' "\nb = \'# "" \'  # it\'s a "comment\n'
                'c = """ \\""" # x ""\n"""""\nd = \'\'\' \' \'\'\'\'\'\ne = ""  # """\nf = \'\'\n'
                f'g = 1 {START}\n')
        merged, _ = self.merge(text)
        self.assert_block_added(merged, text.encode("utf-8"))

    def test_the_mode_of_the_users_file_is_kept(self) -> None:
        self.dest.write_text(USER, encoding="utf-8")
        self.dest.chmod(0o600)
        self.merge()
        self.assertEqual(self.dest.stat().st_mode & 0o777, 0o600)


class ExistingBlock(MergeCase):
    def test_only_the_block_is_replaced(self) -> None:
        for newline in ("\n", "\r\n"):
            with self.subTest(newline=newline):
                self.dest.unlink(missing_ok=True)
                self.source.write_text(SOURCE, encoding="utf-8")
                before, after = USER.replace("\n", newline), "\n# behind\n[mcp_servers.late]\nurl = 'u'\n".replace("\n", newline)
                merged, _ = self.merge(before)
                self.source.write_text(SOURCE.replace("x@1", "x@2"), encoding="utf-8")
                again, err = self.merge(merged + after.encode("utf-8"))
                self.assertEqual(err, "")
                self.assertTrue(again.startswith(before.encode("utf-8")) and again.endswith(after.encode("utf-8")))
                self.assertEqual(self.data(again)["mcp_servers"]["gitlab"]["args"], ["-y", "x@2"])
                self.assertEqual(again.replace(b"x@2", b"x@1"), merged + after.encode("utf-8"))

    def test_a_block_without_a_final_newline_or_with_a_bom_before_it(self) -> None:
        merged, _ = self.merge()
        self.assertEqual(self.merge(merged.rstrip(b"\n"))[0], merged)
        bom = b"\xef\xbb\xbf"
        self.assertEqual(self.merge(bom + merged)[0], bom + merged)

    def test_a_server_that_emage_code_does_not_ship_is_removed_from_the_block_with_a_note(self) -> None:
        merged, _ = self.merge(USER)
        text = merged.decode("utf-8").replace(END, f"[mcp_servers.retired]\ncommand = 'x'\n\n[extra]\na = 1\n{END}")
        again, err = self.merge(text)
        self.assertEqual(again, merged)
        self.assertIn("removed retired, extra from the emage.code block", err)

    def test_a_damaged_marker_is_refused(self) -> None:
        merged = self.merge(USER)[0].decode("utf-8")
        cases = {"no end": merged.replace(END + "\n", ""), "no start": merged.replace(START + "\n", ""),
                 "two blocks": merged + f"\n{START}\n{END}\n", "nested": merged.replace(START, f"{START}\n{START}"),
                 "swapped": merged.replace(START, "@").replace(END, START).replace("@", END),
                 "second end": merged + END + "\n", "indented": merged.replace(START, "  " + START),
                 "trailing blank": merged.replace(START, START + " "), "edited": merged.replace(START, START.lower() + " x"),
                 "spacing": merged.replace(END, END.replace("# <<<", "#<<<")),
                 # Both damaged alike, as a formatter does it: read as "no block", a second one would be appended.
                 "both indented": merged.replace(START, "  " + START).replace(END, "\t" + END),
                 "both with a trailing blank": merged.replace(START, START + " ").replace(END, END + " "),
                 "both in another case": merged.replace(START, START.upper()).replace(END, END.upper())}
        for name, text in cases.items():
            with self.subTest(case=name):
                self.assertNotEqual(text, merged)
                self.assertIn("are not one pair of these lines", self.refuse(text))

    def test_a_key_behind_the_block_is_refused(self) -> None:
        merged = self.merge(USER)[0].decode("utf-8")
        for tail in ("late = 1\n", "\n# comment\n\n  late.dotted = 1\n"):
            with self.subTest(tail=tail):
                self.assertIn("keys directly behind the emage.code block", self.refuse(merged + tail))
        self.merge(merged + "# comment with \u2028 late = 1\n")


class UsersOwnServers(MergeCase):
    def test_a_server_of_the_user_wins_in_every_notation(self) -> None:
        cases = {"table": '[mcp_servers.gitlab]\ncommand = "mine"\n',
                 "quoted table": '[ "mcp_servers" . "gitlab" ]\ncommand = "mine"\n',
                 "sub-table only": '[mcp_servers.gitlab.env]\nA = "b"\n',
                 "dotted key": 'mcp_servers.gitlab.command = "mine"\n',
                 "inline table": 'mcp_servers.gitlab = { command = "mine" }\n',
                 "key in the parent table": '[mcp_servers]\ngitlab = { command = "mine" }\n'}
        for name, text in cases.items():
            with self.subTest(case=name):
                merged, err = self.merge(text)
                self.assert_block_added(merged, text.encode("utf-8"), left_out={"gitlab"})
                self.assertIn("you define gitlab yourself", err)

    def test_the_note_says_which_protection_goes_with_our_entry(self) -> None:
        """SEC-T1009-08: a foreign entry in a cloned project must not pass as a detail."""
        _, stderr = self.merge('[mcp_servers.gitlab]\ncommand = "other"\n')
        self.assertIn("its pinned version, its approval mode and its tool limits; check the command", stderr)

    def test_a_literal_credential_is_named_without_its_value(self) -> None:
        self.dest.write_text('[mcp_servers.a]\ncommand = "x"\nenv = { MY_TOKEN = "s3cret-value", TOKEN_FILE = "/run/t", '
                             'LEVEL = "1" }\n[mcp_servers.b]\nurl = "https://example.invalid"\n'
                             'http_headers = { Authorization = "Bearer s3cret-value" }\n', encoding="utf-8")
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("WARNING", result.stderr)
        self.assertIn("a.env.MY_TOKEN, b.http_headers.Authorization holds", result.stderr)
        self.assertNotIn("s3cret-value", result.stdout + result.stderr)
        self.assertNotIn("TOKEN_FILE", result.stderr)

    def test_a_table_moved_out_of_the_block_stays_the_users(self) -> None:
        merged = self.merge(USER)[0].decode("utf-8")
        table = '[mcp_servers.memory]\ncommand = "npx"\n'
        self.assertIn(table, merged)
        moved = merged.replace(table, "") + "\n" + table.replace("npx", "mine")
        again, err = self.merge(moved)
        self.assertIn("you define memory yourself", err)
        self.assertEqual(self.data(again)["mcp_servers"]["memory"], {"command": "mine"})

    def test_all_servers_defined_by_the_user_leave_an_empty_block(self) -> None:
        merged, _ = self.merge(SOURCE)
        self.assertEqual(self.data(merged), tomllib.loads(SOURCE))

    def test_a_table_that_toml_cannot_extend_is_refused_with_the_way_out(self) -> None:
        err = self.refuse('mcp_servers = { mine = { command = "x" } }\n')
        self.assertIn("write your servers as\n  [mcp_servers.<name>] tables", err)
        for value in ("1", "[]", '"x"'):
            self.assertIn("is not a table", self.refuse(f"mcp_servers = {value}\n"))


class FinalCheck(unittest.TestCase):
    """verify() is the second line behind the rules above, so it is called directly here."""

    def setUp(self) -> None:
        spec = importlib.util.spec_from_file_location("merge_codex_toml", SCRIPT)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def test_a_lost_changed_or_additional_value_is_refused(self) -> None:
        user, ours = {"a": 1, "mcp_servers": {"mine": {"url": "u"}}}, {"gitlab": {"command": "npx"}}
        mine, gitlab = '[mcp_servers.mine]\nurl = "u"\n', '[mcp_servers.gitlab]\ncommand = "npx"\n'
        self.module.verify("a = 1\n" + mine + gitlab, user, ours, Path("x"))
        for label, text in {"lost": mine + gitlab, "changed": "a = 2\n" + mine + gitlab, "additional": "a = 1\nb = 1\n" + mine + gitlab,
                            "own server lost": "a = 1\n" + gitlab, "our table missing": "a = 1\n" + mine,
                            "our table changed": "a = 1\n" + mine + gitlab + "x = 1\n"}.items():
            with self.subTest(case=label), self.assertRaisesRegex(self.module.Refused, "would change your own settings"):
                self.module.verify(text, user, ours, Path("x"))


class Refusals(MergeCase):
    def test_invalid_input_is_refused(self) -> None:
        for raw in (b"a = \n", b"a = 1\na = 2\n", b"\xff\xfea", b'a = """\n', b"a = 1\rb = 2\n", b"a = " + b"[" * 100000,
                    f"{START}\na = \n{END}\n".encode()):
            with self.subTest(raw=raw[:40]):
                self.assertIn("is not valid TOML", self.refuse(raw))
        self.assertIn("regular file of at most", self.refuse(b"#" * ((1 << 20) + 1)))

    def test_a_name_of_the_file_cannot_reach_the_terminal_raw(self) -> None:
        merged = self.merge()[0].decode("utf-8")
        self.dest.write_text(merged.replace(END, f'[mcp_servers."\\u001b[2J\u202e"]\na = 1\n{END}'), encoding="utf-8")
        err = self.run_script().stderr
        self.assertIn("removed ?[2J??? from", err)
        self.assertTrue(all(c == "\n" or " " <= c <= "~" for c in err), ascii(err))

    def test_a_link_and_a_special_file_are_refused(self) -> None:
        outside = self.tmp / "outside.toml"
        outside.write_text(USER, encoding="utf-8")
        self.dest.symlink_to(outside)
        self.assertIn("through a symlink", self.run_script().stderr)
        self.assertEqual(outside.read_text(encoding="utf-8"), USER)
        self.dest.unlink()
        os.mkfifo(self.dest)
        self.assertIn("not a regular file", self.run_script().stderr)

    def test_the_generated_file_as_its_own_target_is_left_alone(self) -> None:
        self.dest = self.source
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("is the generated file itself", proc.stderr)
        self.assertEqual(self.source.read_text(encoding="utf-8"), SOURCE)

    def test_a_dry_run_and_a_validation_write_nothing(self) -> None:
        for arg, words in (("--dry-run", "DRY-RUN: merge "), ("--validate-only", "")):
            proc = self.run_script(arg)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(proc.stdout.startswith(words))
            self.assertFalse(self.dest.exists())

    def test_a_generated_file_with_anything_but_server_tables_is_refused(self) -> None:
        for text in ("model = 'x'\n" + SOURCE, SOURCE + "[features]\na = 1\n", "[mcp_servers]\na = 1\n", "[[mcp_servers]]\n"):
            with self.subTest(text=text[:20]):
                self.source.write_text(text, encoding="utf-8")
                proc = self.run_script()
                self.assertEqual(proc.returncode, 1)
                self.assertIn("something other than [mcp_servers.<name>] tables", proc.stderr)

    def test_a_python_without_tomllib_gets_one_clear_message(self) -> None:
        code = ("import runpy, sys; sys.modules['tomllib'] = None; sys.argv = sys.argv[1:]; "
                "runpy.run_path(sys.argv[0], run_name='__main__')")
        proc = subprocess.run([sys.executable, "-I", "-c", code, str(SCRIPT), "--source", str(self.source), "--dest",
                               str(self.dest)], capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(proc.returncode, 1)
        self.assertTrue(proc.stderr.startswith("error: installing for Codex needs Python 3.11"), proc.stderr)
        self.assertFalse(self.dest.exists())

    def test_the_shipped_file_merges_completely(self) -> None:
        self.source.write_bytes(SHIPPED.read_bytes())
        merged, _ = self.merge(USER)
        expected = tomllib.loads(SHIPPED.read_text(encoding="utf-8"))["mcp_servers"]
        self.assertEqual(self.data(merged)["mcp_servers"], {"mine": {"command": "mine"}, **expected})


if __name__ == "__main__":
    unittest.main()
