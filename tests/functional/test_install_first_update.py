"""The rules of ADR-020 for the user's own files, on the synthetic source of test_install_owned_tree.py (T1032).

Every row of D2, with and without a record; the saved copies of D4; AGENTS.md and CLAUDE.md (D5); the limits of D6;
an old version put back and a lost record (D7). Updates from real releases: test_install_from_releases.py.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import stat
import struct
import subprocess
import unittest
from pathlib import Path
from unittest import mock

from tests.functional.test_install_owned_tree import CLAUDE_FILES, MARKER, RECORD, OwnedTreeCase, digest, load_helper, state

SAVED, SUFFIX = ".emage-code-saved", ".before-emage-code"
# What old releases had in .claude/: qa.md is still shipped, the others are not.
SHIPPED = {".claude": {"agents/qa.md": ["qa 0\n", "qa 1\n"], "agents/gone.md": ["gone\n"],
                       "commands/release.md": ["release 1\n"]},
           ".clinerules": {"style.md": ["style 1\n"], "old.md": ["old\n"]}}
CLAUDE, CLINE = ("claude-code",), ("cline",)
ALL = ("claude-code", "cline", "codex", "antigravity")


class FirstUpdateCase(OwnedTreeCase):
    def setUp(self) -> None:
        super().setUp()
        self.write_shipped(SHIPPED)

    def have(self, rel: str, text: str = "mine\n") -> Path:
        return self.put(self.target / rel, text)

    def text(self, rel: str) -> str:
        return (self.target / rel).read_text(encoding="utf-8")

    def copies(self) -> dict[str, str]:
        return {p.relative_to(self.target).as_posix(): p.read_text(encoding="utf-8")
                for p in self.target.rglob(f"*{SUFFIX}*") if p.is_file() and not p.is_symlink()}

    def run_in_process(self, helper, *names: str) -> int:
        """A writing run of a loaded (and patched) helper; its stderr is in self.err."""
        platforms = [x for name in names or ("claude-code", "cline") for x in ("--platform", name)]
        with contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(helper, "__file__", str(self.scripts / "install-owned-tree.py")):
            code = helper.main(["--implementation", str(self.impl), "--target", str(self.target), *platforms])
        self.err = err.getvalue()
        return code


class WithoutARecord(FirstUpdateCase):
    def test_our_unchanged_files_are_replaced_or_removed_in_silence(self) -> None:
        for old in ("qa 0\n", "qa 1\n", "qa 1\r\n"):
            with self.subTest(old=old):
                shutil.rmtree(self.target)
                (self.target / ".claude/agents").mkdir(parents=True)
                (self.target / ".claude/agents/qa.md").write_bytes(old.encode())
                self.have(".claude/agents/gone.md", "gone\n")
                self.have(".claude/commands/release.md", "release 1\n")
                self.assertEqual(self.install(*CLAUDE).stderr, "")
                self.assertEqual(self.files(".claude"), {MARKER, RECORD, "agents/qa.md", "rules/new.md"})
                self.assertEqual(self.text(".claude/agents/qa.md"), "qa 2\n")
                self.assertFalse((self.target / SAVED).exists())

    def test_what_it_cannot_judge_is_saved_named_and_replaced_once(self) -> None:
        """Our agent file with a shortened tool list, or a file of the user: nobody can know."""
        self.have(".claude/agents/qa.md", "qa 1, fewer tools\n")
        copy = f"{SAVED}/.claude/agents/qa.md{SUFFIX}"
        note = (f"note: replacing the existing {self.target}/.claude/agents/qa.md with the generated one; its content "
                f"is saved as {self.target}/{copy}.")
        dry = self.install(*CLAUDE, "--dry-run")
        self.assertIn(note, dry.stderr)
        self.assertEqual((self.text(".claude/agents/qa.md"), self.copies()), ("qa 1, fewer tools\n", {}))
        self.assertEqual(self.install(*CLAUDE, "--check").stderr, "")
        proc = self.install(*CLAUDE)
        self.assertEqual(proc.stderr.count(note), 1)
        self.assertEqual(self.copies(), {copy: "qa 1, fewer tools\n"})
        self.assertEqual(self.text(".claude/agents/qa.md"), "qa 2\n")
        before = state(self.target)
        self.assertEqual(self.install(*CLAUDE).stderr, "")
        self.assertEqual(state(self.target), before)

    def test_an_own_file_at_a_retired_path_stays_and_is_named_once(self) -> None:
        """The prepare-release of the user, which the installer deleted by its name."""
        own = {"commands/release.md": "mine\n", "agents/gone.md": "qa 1\n"}  # the second: our text of another path
        for rel, text in own.items():
            self.have(f".claude/{rel}", text)
        proc = self.install(*CLAUDE)
        for rel, text in own.items():
            self.assertEqual(self.text(f".claude/{rel}"), text)
            self.assertIn(f"no longer ships .claude/{rel}, and it is not as emage.code wrote it; it stays, and your "
                          "assistant still reads it", proc.stderr)
            self.assertNotIn(rel, self.record(".claude")["files"])
        self.assertEqual(self.copies(), {})
        self.assertEqual(self.install(*CLAUDE).stderr, "")

    def test_an_own_file_at_a_path_that_no_old_release_had_stops_the_run(self) -> None:
        self.have(".claude/rules/new.md")
        self.have(".claude/agents/qa.md", "changed\n")
        err = self.refuse(*CLAUDE)
        self.assertIn(f"    {self.target}/.claude/rules/new.md\n", err)
        self.assertNotIn("qa.md", err)

    def test_the_rule_does_not_hold_for_a_folder_without_a_list(self) -> None:
        self.have(".agents/skills/plan/SKILL.md")
        self.assertIn(".agents/skills/plan/SKILL.md", self.refuse("codex"))

    def test_any_other_file_is_not_touched_recorded_or_named(self) -> None:
        mine = {rel: self.have(rel) for rel in (
            ".claude/agents/mine.md", ".claude/settings.json", ".claude/settings.local.json", ".claude/hooks/x.sh",
            ".claude/rules/mine.md", ".clinerules/mine.md", ".clinerules/mine/x.md", ".cline/skills/mine/SKILL.md")}
        # Our content at another path is the user's, also when the path is in the list of another folder.
        mine |= {rel: self.have(rel, text) for rel, text in (
            (".claude/agents/copy.md", "qa 1\n"), (".claude/rules/old.md", "old\n"), (".cline/skills/old.md", "old\n"))}
        before = state(self.target)
        proc = self.install(*CLAUDE, *CLINE)
        after = state(self.target)
        for rel in mine:
            self.assertEqual(after[rel], before[rel], rel)
            self.assertNotIn(Path(rel).name, proc.stderr + proc.stdout)
        recorded = {f"{tree}/{rel}" for tree in (".claude", ".cline", ".clinerules") for rel in self.record(tree)["files"]}
        self.assertEqual(recorded & set(mine), set())

    def test_a_link_at_a_retired_path_is_the_users(self) -> None:
        outside = self.put(self.tmp / "outside.md", "gone\n")
        (self.target / ".claude/agents").mkdir(parents=True)
        (self.target / ".claude/agents/gone.md").symlink_to(outside)
        self.assertEqual(self.install(*CLAUDE).stderr, "")
        self.assertTrue((self.target / ".claude/agents/gone.md").is_symlink())
        self.assertEqual(outside.read_text(encoding="utf-8"), "gone\n")

    def test_the_manifest_in_the_project_is_not_believed(self) -> None:
        mine = self.have(".claude/agents/mine.md")
        self.have(f".claude/{MARKER}", json.dumps({"platform": "claude-code", "files": ["agents/mine.md", "../victim"],
                                                   "authoringOnly": ["agents/mine.md"]}))
        self.write_shipped({".claude": {**SHIPPED[".claude"], MARKER: ["{}"]}})
        self.have("victim")
        self.install(*CLAUDE)
        self.assertTrue(mine.is_file())
        self.assertEqual(self.text("victim"), "mine\n")
        self.assertIn(f"{SAVED}/.claude/{MARKER}{SUFFIX}", self.copies())

    def test_the_rules_folder_of_cline_follows_the_same_rules(self) -> None:
        self.have(".clinerules/style.md", "changed\n")
        self.have(".clinerules/old.md", "old\n")
        proc = self.install(*CLINE)
        self.assertEqual(self.files(".clinerules"), {"style.md", RECORD})
        self.assertEqual(self.copies(), {f"{SAVED}/.clinerules/style.md{SUFFIX}": "changed\n"})
        self.assertIn("there was no .clinerules/.emage-code-files.json", proc.stderr)
        self.assertEqual(self.record(".clinerules"), {"schemaVersion": 1, "platforms": ["cline"],
                                                      "files": {"style.md": digest("style\n")}})


class WithARecord(FirstUpdateCase):
    def setUp(self) -> None:
        super().setUp()
        self.install(*CLAUDE)

    def test_a_changed_file_is_replaced_with_a_note_and_no_copy(self) -> None:
        self.have(".claude/agents/qa.md", "fewer tools\n")
        self.assertIn("note: you changed .claude/agents/qa.md, a file of emage.code", self.install(*CLAUDE).stderr)
        self.assertEqual((self.text(".claude/agents/qa.md"), self.copies()), ("qa 2\n", {}))

    def test_a_path_of_the_list_that_is_not_recorded_stops_the_run(self) -> None:
        """A record exists, so a file that is not in it is the user's: no copy, no replacement."""
        self.claude["agents/gone.md"] = "gone 2\n"
        self.write_source()
        self.have(".claude/agents/gone.md")
        self.assertIn(f"    {self.target}/.claude/agents/gone.md\n", self.refuse(*CLAUDE))

    def test_an_own_file_at_a_retired_path_is_not_named(self) -> None:
        self.have(".claude/commands/release.md")
        self.assertEqual(self.install(*CLAUDE).stderr, "")
        self.assertEqual(self.text(".claude/commands/release.md"), "mine\n")

    def test_an_old_version_put_back_is_ours_and_named(self) -> None:
        """D7: the user, or an older installer, put it back; the record holds another checksum."""
        self.claude["agents/qa.md"] = "qa 3\n"
        self.write_source()
        self.have(".claude/agents/qa.md", "qa 1\n")
        proc = self.install(*CLAUDE)
        self.assertIn("note: .claude/agents/qa.md is an older version of emage.code than .claude/.emage-code-files.json "
                      "says", proc.stderr)
        self.assertNotIn("you changed", proc.stderr)
        self.assertEqual((self.text(".claude/agents/qa.md"), self.copies()), ("qa 3\n", {}))

    def test_an_old_version_at_a_retired_path_is_removed(self) -> None:
        self.have(".claude/commands/release.md", "release 1\n")
        self.assertEqual(self.install(*CLAUDE).stderr, "")
        self.assertFalse((self.target / ".claude/commands").exists())
        self.have(".claude/agents/qa.md", "qa 1\n")
        self.claude.pop("agents/qa.md")
        self.write_source()
        self.assertIn("the install removes it", self.install(*CLAUDE).stderr)
        self.assertFalse((self.target / ".claude/agents").exists())

    def test_a_lost_record_says_where_to_get_it(self) -> None:
        """The list does not know what a release after v14.0.0 wrote."""
        self.claude |= {"agents/qa.md": "qa 3\n", "rules/new.md": "new\n"}
        self.write_source()
        (self.target / ".claude" / RECORD).unlink()
        proc = self.install(*CLAUDE)
        self.assertIn("restore the record from version control", proc.stderr)
        self.assertEqual(self.copies()[f"{SAVED}/.claude/agents/qa.md{SUFFIX}"], "qa 2\n")
        (self.target / ".claude" / RECORD).unlink()
        self.claude["rules/new.md"] = "new 2\n"
        self.write_source()
        err = self.refuse(*CLAUDE)
        self.assertIn(".claude/rules/new.md", err)
        self.assertIn("restore that file\n  from version control", err)

    def test_a_record_never_makes_settings_ours(self) -> None:
        cases = {".claude": ("settings.json", "settings.local.json", "../.mcp.json", "workflows/ci.yml", "hooks/x"),
                 ".clinerules": ("x/y.md", "../x.md", ".hidden.md", "x.txt", RECORD)}
        self.install(*CLINE)
        for tree, rels in cases.items():
            good = (self.target / tree / RECORD).read_text(encoding="utf-8")
            for rel in rels:
                with self.subTest(tree=tree, rel=rel):
                    data = json.loads(good)
                    data["files"][rel] = digest("mine\n")
                    self.have(f"{tree}/{RECORD}", json.dumps(data))
                    self.assertIn("which emage.code never writes", self.refuse(*CLAUDE, *CLINE))
            self.have(f"{tree}/{RECORD}", good)

    def test_what_goes_without_a_copy_is_named_even_when_a_later_write_fails(self) -> None:
        """TL-T1032-02. The next run finds our text there and is silent, so this run is the only one to tell."""
        for text, note in (("fewer tools\n", "note: you changed .claude/agents/qa.md,"),
                           ("qa 0\n", "note: .claude/agents/qa.md is an older version")):
            with self.subTest(text=text):
                self.have(".claude/agents/qa.md", text)
                (self.target / ".claude/rules/new.md").unlink()
                helper = load_helper()
                real = helper.replace_file

                def fail(path, data, mode):
                    if path.name == "new.md":
                        raise OSError("no space left")
                    real(path, data, mode)
                with mock.patch.object(helper, "replace_file", fail):
                    self.assertEqual(self.run_in_process(helper, *CLAUDE), 1)
                self.assertEqual(self.text(".claude/agents/qa.md"), "qa 2\n", "replaced before the failure")
                self.assertIn(note, self.err)
                self.assertEqual(self.install(*CLAUDE).stderr, "")


class SavedCopies(FirstUpdateCase):
    BASE = f"{SAVED}/.claude/agents/qa.md{SUFFIX}"

    def setUp(self) -> None:
        super().setUp()
        self.qa = self.have(".claude/agents/qa.md", "changed\n")

    def test_a_taken_name_is_never_used(self) -> None:
        outside = self.tmp / "outside.md"
        for kind in ("file", "link", "dangling", "folder"):
            with self.subTest(kind=kind):
                shutil.rmtree(self.target)
                self.have(".claude/agents/qa.md", "changed\n")
                taken = self.have(self.BASE, "an earlier copy\n")
                outside.write_text("changed\n", encoding="utf-8")  # equal content behind a link is no copy
                if kind != "file":
                    taken.unlink()
                if kind in ("link", "dangling"):
                    taken.symlink_to(outside if kind == "link" else self.tmp / "nowhere")
                if kind == "folder":
                    taken.mkdir()
                before = state(self.target / SAVED)
                proc = self.install(*CLAUDE)
                self.assertIn(f"{self.BASE}.2.", proc.stderr)
                self.assertEqual(self.text(f"{self.BASE}.2"), "changed\n")
                after = state(self.target / SAVED)
                self.assertEqual({rel: after[rel] for rel in before}, before)
                self.assertFalse((self.tmp / "nowhere").exists())

    def test_a_name_held_by_a_file_that_cannot_be_read_is_taken(self) -> None:
        taken = self.have(self.BASE, "an earlier copy\n")
        taken.chmod(0)
        self.assertIn(f"{self.BASE}.2.", self.install(*CLAUDE).stderr)
        taken.chmod(0o600)
        self.assertEqual(self.copies(), {self.BASE: "an earlier copy\n", f"{self.BASE}.2": "changed\n"})

    @unittest.skipIf(os.geteuid() == 0, "root may write everywhere")
    def test_a_closed_folder_of_the_copies_stops_the_run(self) -> None:
        folder = self.target / SAVED
        folder.mkdir()
        folder.chmod(0o555)
        self.addCleanup(folder.chmod, 0o755)
        self.assertIn(f"no permission to write in:\n    {folder}\n", self.refuse(*CLAUDE))

    def test_an_equal_copy_is_enough(self) -> None:
        self.have(self.BASE, "another\n")
        self.have(f"{self.BASE}.2", "changed\n")
        self.assertIn(f"{self.BASE}.2.", self.install(*CLAUDE).stderr)
        self.assertEqual(len(self.copies()), 2)

    def test_a_link_or_a_file_on_the_way_to_the_copy_stops_the_run(self) -> None:
        outside = self.tmp / "outside"
        outside.mkdir()
        for rel in (SAVED, f"{SAVED}/.claude", f"{SAVED}/.claude/agents"):
            for kind in ("link", "file"):
                with self.subTest(rel=rel, kind=kind):
                    shutil.rmtree(self.target / SAVED, ignore_errors=True)
                    path = self.target / rel
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.symlink_to(outside) if kind == "link" else path.write_text("mine\n", encoding="utf-8")
                    self.assertIn(str(path), self.refuse(*CLAUDE))
                    path.unlink()
        self.assertEqual(list(outside.iterdir()), [])

    def test_no_copy_lies_in_a_folder_that_an_assistant_reads(self) -> None:
        self.have(".clinerules/style.md", "changed\n")
        self.install(*CLAUDE, *CLINE)
        self.assertEqual({rel.split("/")[0] for rel in self.copies()}, {SAVED})
        self.assertTrue(all(rel.endswith(SUFFIX) for rel in self.copies()))

    def test_a_name_taken_after_the_look_is_not_overwritten(self) -> None:
        helper = load_helper()
        real, outside = helper.find_copy_name, self.put(self.tmp / "outside.md", "not ours\n")

        def plant(target, tree, rel):
            name, present = real(target, tree, rel)
            if name == self.BASE:
                (target / name).parent.mkdir(parents=True, exist_ok=True)
                (target / name).symlink_to(outside)
            return name, present
        tree = helper.Tree(".claude", self.target / ".claude")
        with mock.patch.object(helper, "find_copy_name", plant), contextlib.redirect_stderr(io.StringIO()):
            helper.save_copy(self.target, tree, "agents/qa.md")
        self.assertEqual(tree.copies, {"agents/qa.md": f"{self.BASE}.2"})
        self.assertEqual(outside.read_text(encoding="utf-8"), "not ours\n")
        self.assertEqual(self.text(f"{self.BASE}.2"), "changed\n")

    def test_the_name_of_a_copy_is_on_disk_before_the_original_is_replaced(self) -> None:
        helper, synced, real = load_helper(), [], os.fsync

        def record(fd):
            if stat.S_ISDIR(os.fstat(fd).st_mode):
                synced.append((os.fstat(fd).st_ino, self.qa.read_text(encoding="utf-8")))
            real(fd)
        with mock.patch.object(helper.os, "fsync", record):
            self.assertEqual(self.run_in_process(helper), 0)
        folders = (f"{SAVED}/.claude/agents", f"{SAVED}/.claude", SAVED, ".")
        self.assertEqual(synced, [((self.target / rel).stat().st_ino, "changed\n") for rel in folders])

    def test_a_copy_that_fails_half_way_leaves_nothing_and_was_closed(self) -> None:
        """TL-T1034-02. The second of two copies fails after its content is written: both files stay."""
        rules = self.have(".clinerules/style.md", "changed rules\n")
        helper, modes, real = load_helper(), [], None
        real, umask = helper.set_access, os.umask(0)
        self.addCleanup(os.umask, umask)

        def fail_second(fd, mode, old):
            modes.append((os.fstat(fd).st_mode & 0o777, os.fstat(fd).st_size))
            if len(modes) == 2:
                raise OSError("no space left")
            real(fd, mode, old)
        with mock.patch.object(helper, "set_access", fail_second):
            self.assertEqual(self.run_in_process(helper), 1)
        self.assertEqual(modes, [(0o600, len("changed\n")), (0o600, len("changed rules\n"))])
        self.assertEqual((self.qa.read_text(), rules.read_text()), ("changed\n", "changed rules\n"))
        self.assertEqual(self.copies(), {self.BASE: "changed\n"})
        self.assertEqual([p.name for p in self.target.rglob("*.tmp")], [])
        self.assertNotIn("style.md" + SUFFIX, self.err)
        self.assertIn("no space left", self.err)


class AgentsAndClaude(FirstUpdateCase):
    """D5: the two files in the root folder and their record."""

    def run_all(self, *names: str) -> subprocess.CompletedProcess[str]:
        return self.install(*(names or ALL), "--instructions")

    def test_without_a_record_a_different_file_is_saved_once(self) -> None:
        for name in ("AGENTS.md", "CLAUDE.md"):
            self.have(name, "# ours or theirs\n")
        proc = self.run_all()
        self.assertEqual(self.copies(), {f"{n}{SUFFIX}": "# ours or theirs\n" for n in ("AGENTS.md", "CLAUDE.md")})
        for name in ("AGENTS.md", "CLAUDE.md"):
            self.assertIn(f"its content is saved as {self.target}/{name}{SUFFIX}.", proc.stderr)
        record = self.record(".")
        self.assertEqual(record, {"schemaVersion": 1, "platforms": [], "files": {
            n: digest(self.text(n)) for n in ("AGENTS.md", "CLAUDE.md")}})
        before = state(self.target)
        self.assertEqual(self.run_all().stderr, "")
        self.assertEqual(state(self.target), before)

    def test_our_unchanged_file_is_replaced_in_silence_and_a_changed_one_is_saved(self) -> None:
        self.run_all()
        self.assertEqual(self.run_all("cline").stderr, "", "another text for another assistant is no change")
        self.assertIn("CLAUDE.md", self.record(".")["files"])
        self.have("AGENTS.md", self.text("AGENTS.md") + "Always answer in Welsh.\n")
        changed = self.text("AGENTS.md")
        self.assertIn(f"AGENTS.md{SUFFIX}", self.run_all("cline").stderr)
        self.assertEqual(self.copies(), {f"AGENTS.md{SUFFIX}": changed})
        (self.target / "CLAUDE.md").write_bytes((self.target / "CLAUDE.md").read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(self.run_all().stderr, "")

    def test_a_claude_file_of_the_user_stays_when_claude_code_is_not_selected(self) -> None:
        self.have("CLAUDE.md")
        self.run_all("cline")
        self.assertEqual(self.text("CLAUDE.md"), "mine\n")
        self.assertIn(f"CLAUDE.md{SUFFIX}", self.run_all("claude-code").stderr)

    def test_the_root_record_may_name_only_the_two_files(self) -> None:
        self.run_all()
        self.have("README.md")
        good = self.text(RECORD)
        for rel in ("README.md", "../x", ".mcp.json", "docs/x.md", ".claude/agents/qa.md", MARKER):
            with self.subTest(rel=rel):
                data = json.loads(good)
                data["files"][rel] = digest("mine\n")
                self.have(RECORD, json.dumps(data))
                self.assertIn("never writes in the root folder", self.refuse(*ALL, "--instructions"))
        for text in ("", "[]", '{"schemaVersion": 1, "platforms": ["cline"], "files": {}}'):
            self.have(RECORD, text)
            self.assertIn("cannot use the record", self.refuse(*ALL, "--instructions"))

    def test_a_link_or_a_folder_at_one_of_them_stops_the_run(self) -> None:
        for rel in ("AGENTS.md", "CLAUDE.md", RECORD):
            for kind in ("link", "folder"):
                with self.subTest(rel=rel, kind=kind):
                    path = self.target / rel
                    path.symlink_to(self.tmp / "nowhere") if kind == "link" else path.mkdir()
                    self.assertIn(str(path), self.refuse(*ALL, "--instructions"))
                    path.unlink() if kind == "link" else path.rmdir()


class Limits(FirstUpdateCase):
    """D6."""

    def test_a_link_in_each_folder_is_refused(self) -> None:
        for tree, name, inner in ((".claude", "claude-code", "agents/qa.md"), (".cline", "cline", "skills/plan/SKILL.md"),
                                  (".clinerules", "cline", "style.md"), (".codex", "codex", "agents/qa.toml"),
                                  (".agents", "antigravity", "skills/plan/SKILL.md")):
            for rel in (tree, f"{tree}/{inner.split('/')[0]}", f"{tree}/{inner}", f"{tree}/{RECORD}"):
                with self.subTest(rel=rel):
                    shutil.rmtree(self.target)
                    path = self.target / rel
                    path.parent.mkdir(parents=True)
                    outside = self.tmp / "outside"
                    outside.mkdir(exist_ok=True)
                    path.symlink_to(outside)
                    self.assertIn(f"refusing to write through a symlink: {path}", self.refuse(name))
                    self.assertEqual(list(outside.iterdir()), [])

    def test_a_refusal_of_one_assistant_stops_all(self) -> None:
        self.have(".codex/agents/qa.toml")
        self.have(".claude/agents/qa.md", "changed\n")
        self.refuse(*ALL, "--instructions")
        self.assertEqual(self.copies(), {})

    def test_a_folder_at_the_place_of_a_configuration_stops_the_run(self) -> None:
        (self.target / ".mcp.json").mkdir()
        self.assertIn(f"    {self.target}/.mcp.json\n", self.refuse(*CLAUDE))

    @unittest.skipIf(os.geteuid() == 0, "root may write everywhere")
    def test_a_closed_folder_of_a_new_configuration_stops_the_run(self) -> None:
        self.install(*CLAUDE)  # .mcp.json is now the only file that is missing
        self.target.chmod(0o555)
        self.addCleanup(self.target.chmod, 0o755)
        self.assertIn(f"no permission to write in:\n    {self.target}\n", self.refuse(*CLAUDE))

    def test_a_link_that_appears_after_the_plan_is_not_followed(self) -> None:
        """One run has to write in the folder, one only to change a mode, one only to remove."""
        outside = self.tmp / "outside"
        for kind in ("write", "chmod", "remove"):
            with self.subTest(kind=kind):
                for path in (self.target / ".claude", outside):
                    shutil.rmtree(path, ignore_errors=True)
                self.claude = {**CLAUDE_FILES}
                self.write_source()
                self.install(*CLAUDE)
                if kind == "write":
                    self.have(".claude/agents/qa.md", "qa 1\n")
                elif kind == "chmod":
                    (self.target / ".claude/agents/qa.md").chmod(0o666)
                else:
                    self.claude.pop("agents/qa.md")
                    self.write_source()
                shutil.copytree(self.target / ".claude/agents", outside)
                before, helper = state(outside), load_helper()
                real = helper.refuse_conflicts

                def plant(trees):
                    real(trees)
                    shutil.rmtree(self.target / ".claude/agents")
                    (self.target / ".claude/agents").symlink_to(outside)
                with mock.patch.object(helper, "refuse_conflicts", plant):
                    self.assertEqual(self.run_in_process(helper, *CLAUDE), 1)
                self.assertIn("refusing to write through a symlink", self.err)
                self.assertEqual(state(outside), before)

    def test_the_record_is_written_last(self) -> None:
        """A run that stops must leave the old record: the new one would claim files that are not there."""
        self.install(*CLAUDE)
        self.claude.pop("rules/new.md")
        self.claude["agents/qa.md"] = "qa 3\n"
        self.write_source()
        for name in ("replace_file", "remove_empty_parents"):  # in the writes, and in the removals
            with self.subTest(name=name):
                before, helper = self.text(f".claude/{RECORD}"), load_helper()
                real = getattr(helper, name)

                def fail(path, *args):
                    if name == "remove_empty_parents" or path.name == "qa.md":
                        raise OSError("no space left")
                    real(path, *args)
                with mock.patch.object(helper, name, fail):
                    self.assertEqual(self.run_in_process(helper, *CLAUDE), 1)
                self.assertEqual(self.text(f".claude/{RECORD}"), before)

    def test_closed_folders_and_files_stay_closed(self) -> None:
        self.have(".claude/agents/qa.md", "qa 1\n").chmod(0o600)
        for rel in (".claude/agents", ".claude"):
            (self.target / rel).chmod(0o700)
        self.install(*CLAUDE)
        modes = {rel: (self.target / rel).stat().st_mode & 0o777
                 for rel in (".claude", ".claude/agents", ".claude/agents/qa.md")}
        self.assertEqual(modes, {".claude": 0o700, ".claude/agents": 0o700, ".claude/agents/qa.md": 0o600})
        (self.target / ".claude" / RECORD).chmod(0o600)
        self.claude["agents/qa.md"] = "qa 3\n"
        self.write_source()
        self.install(*CLAUDE)
        self.assertEqual((self.target / ".claude" / RECORD).stat().st_mode & 0o777, 0o600)

    def test_a_copy_and_a_replacement_are_not_more_readable(self) -> None:
        for mode, copy, new in ((0o600, 0o600, 0o600), (0o640, 0o640, 0o640), (0o604, 0o604, 0o604),
                                (0o666, 0o644, 0o644), (0o444, 0o444, 0o644)):
            with self.subTest(mode=oct(mode)):
                shutil.rmtree(self.target)
                path = self.have(".claude/agents/qa.md", "changed\n")
                path.chmod(mode)
                os.utime(path, ns=(10**18, 10**18))
                self.install(*CLAUDE)
                saved = (self.target / SavedCopies.BASE).stat()
                self.assertEqual((saved.st_mode & 0o777, saved.st_mtime_ns), (copy, 10**18))
                self.assertEqual(path.stat().st_mode & 0o777, new)
                self.assertEqual((self.target / SAVED).stat().st_mode & 0o777, 0o700, "the old folder may be closed")

    def test_a_group_that_cannot_be_kept_gets_no_access(self) -> None:
        groups = [g for g in os.getgroups() if g != os.getegid()]
        if not groups:
            self.skipTest("this user is in one group only")
        helper, path = load_helper(), self.have("x", "x")
        os.chown(path, -1, groups[0])
        for mode, kept, lost in ((0o640, 0o640, 0o600), (0o644, 0o644, 0o644)):
            path.chmod(mode)
            access = helper.read_with_access(path)[1]
            for refused, wanted in ((False, kept), (True, lost)):
                with self.subTest(mode=oct(mode), refused=refused):
                    patch = mock.patch.object(helper.os, "fchown", side_effect=OSError) if refused \
                        else contextlib.nullcontext()
                    with patch:
                        helper.atomic_write(self.target / "y", b"y", 0o644, access)
                    info = (self.target / "y").stat()
                    self.assertEqual(info.st_mode & 0o777, wanted)
                    self.assertEqual(info.st_gid, os.getegid() if refused else groups[0])

    def test_an_access_list_is_kept(self) -> None:
        """With one, the group bits of a file are its mask, not what its group may do."""
        path = self.have(".claude/agents/qa.md", "changed\n")
        entries = ((0x01, 6, 2**32 - 1), (0x02, 4, 12345), (0x04, 0, 2**32 - 1), (0x10, 4, 2**32 - 1), (0x20, 0, 2**32 - 1))
        acl = struct.pack("<I", 2) + b"".join(struct.pack("<HHI", *entry) for entry in entries)
        try:
            os.setxattr(path, "system.posix_acl_access", acl)
        except (AttributeError, OSError) as exc:
            self.skipTest(f"no access lists here: {exc}")
        self.install(*CLAUDE)
        for file in (path, self.target / SavedCopies.BASE):
            self.assertEqual(os.getxattr(file, "system.posix_acl_access"), acl)
            self.assertEqual(file.stat().st_mode & 0o777, 0o640)

    def test_nothing_is_removed_from_a_folder_that_is_the_sources_own(self) -> None:
        """SEC-T725-01: a bind mount of our source below the project; the same folder is stood in for here."""
        helper, old = load_helper(), self.have(".claude/commands/release.md", "release 1\n")
        with mock.patch.object(helper, "__file__", str(self.scripts / "install-owned-tree.py")), \
                mock.patch.object(helper, "same_folder", lambda one, other: one == old), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(helper.main(["--implementation", str(self.impl), "--target", str(self.target),
                                          "--platform", "claude-code"]), 0)
        self.assertTrue(old.is_file())
        self.assertTrue(helper.same_folder(old, old.parent / "other.md"))
        self.assertFalse(helper.same_folder(old, self.impl / ".claude/agents/qa.md"))

    def test_every_path_of_the_list_is_one_that_we_may_own(self) -> None:
        self.write_shipped({".claude": {"settings.json": ["x"]}})
        self.assertIn("settings.json", self.refuse(*CLAUDE))


if __name__ == "__main__":
    unittest.main()
