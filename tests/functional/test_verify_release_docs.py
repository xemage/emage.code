"""T675 (TL-T649-12): the release-docs gate rejects an unfilled Gate Verdicts / RELEASE VERDICT.

T703 (SEC-T662-01): it also fails when a release document install.sh points users to is missing
or lacks its Cursor migration item.

T715: the anchor counts only outside fenced code and HTML comments (SEC-T703-01), a pointer in a
form the gate cannot parse fails (SEC-T703-02), a pointer to a newer version fails unless
--allow-newer-pointers is given (SEC-T703-03), main() is pinned to call check_section_requirements
(SEC-T677-02), and the gate-wiring tests no longer depend on the current release (TL-T708-04/-05).

T731: more unparsed pointer forms fail (SEC-T715-01), a "vX.Y.Z release notes" phrase on a Cursor line
needs the Cursor item (SEC-T715-02), an anchor in a raw HTML block does not count (SEC-T715-03), and
every printed line is stripped of control and bidi characters (SEC-T715-04).

T738: scripts/install.sh is inside the line-separator refusal (SEC-T731-07), and the end of an HTML
block is searched on the whole start line, so <!--> and <?> close on their own line (SEC-T731-09(a)).

T739 (plan-136): the Migration Guide check reads the document with markdown-it-py. That closes SEC-T731-09(b),
SEC-T738-01, SEC-T738-03 and SEC-T731-08, and a run without the parser exits 1 (ParserMissingTests).

T741 (SEC-T739-01): a file the gate reads that is not valid UTF-8 ends the run with exit 1 (StrictReadTests).
"""
from __future__ import annotations

import ast
import contextlib
import copy
import importlib.util
import io
import itertools
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import yaml

from tests._helpers.repo import repo_root


def _load():
    path = repo_root() / "scripts" / "verify-release-docs.py"
    spec = importlib.util.spec_from_file_location("verify_release_docs", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load verify-release-docs module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def require_parser(case: unittest.TestCase) -> None:
    """The gate's parser. As in test_publish_release_t716.py: with ``CI`` set a missing markdown-it-py FAILS the test
    (ci/requirements-ci.txt provides it); only outside CI does the test skip, and it says so."""
    if case.mod.MarkdownIt is not None:
        return
    if os.environ.get("CI"):
        case.fail("markdown-it-py is not installed although CI is set: ci/requirements-ci.txt must provide it")
    case.skipTest("markdown-it-py is not installed (outside CI only; CI fails here)")


def _run_past_release_without_markers(test: unittest.TestCase, tag: str) -> tuple[int, str]:
    """Run main() for a past release tag on this tree with the marker check patched out.

    ``--allow-newer-pointers`` is passed because this tree's install.sh may name a newer release
    document than the past tag (SEC-T703-03 makes that an error otherwise).

    T704: once the tree's `Latest release:` markers name a newer release, the marker check
    fails for the past tag by design. This helper first proves that the marker check is the
    only reason (it reports exactly the MARKER_FILES for the past tag and nothing for the
    tree's own marker), then runs the rest of the gate for the past tag.
    """
    readme = (repo_root() / "README.md").read_text(encoding="utf-8")
    current = next(line.strip() for line in readme.splitlines() if line.startswith("Latest release:"))
    past: list[str] = []
    test.mod.check_markers(f"Latest release: {tag}", past)
    if current != f"Latest release: {tag}":
        test.assertEqual(past, [f"missing marker 'Latest release: {tag}' in {f}" for f in test.mod.MARKER_FILES])
    own: list[str] = []
    test.mod.check_markers(current, own)
    test.assertEqual(own, [])
    with mock.patch.object(test.mod, "check_markers"):
        return test._run_main(tag, "--allow-newer-pointers")


def _unskippable_pointers(mod, missing: list[str], newest: str) -> list[str]:
    """Of the missing release documents ``missing`` (stems) that install.sh names, those the UTF-8 test may not skip.

    SEC-T773-01: at most one may be skipped, and only the next major, minor or patch release after ``newest`` (any
    pre-release suffix ignored). Two or more are all refused.
    """
    major, minor, patch = mod.tag_core(newest)
    following = {(major + 1, 0, 0), (major, minor + 1, 0), (major, minor, patch + 1)}
    if len(missing) > 1:
        return sorted(missing)
    return [stem for stem in missing if mod.tag_core(stem) not in following]


def _error_lines(output: str) -> list[str]:
    """The error lines of a gate run (notes and the success lines excluded)."""
    return [
        line for line in output.splitlines()
        if line.startswith("release-docs-verify: ") and not line.startswith("release-docs-verify: note: ")
    ]


class _MainRunner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    def _run_main(self, tag: str, *extra: str) -> tuple[int, str]:
        require_parser(self)
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["verify-release-docs.py", "--tag", tag, *extra]), \
                mock.patch.object(self.mod, "check_version_consistency"), \
                contextlib.redirect_stdout(out):
            return self.mod.main(), out.getvalue()

    def _run_with_install_sh(self, tag: str, install: str, *extra: str) -> tuple[int, str]:
        """main() on this tree for ``tag``, markers patched out, with a synthetic install.sh (an absolute INSTALL_SH)."""
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "install.sh"
            script.write_text(install, encoding="utf-8")
            with mock.patch.object(self.mod, "INSTALL_SH", script), mock.patch.object(self.mod, "check_markers"):
                return self._run_main(tag, *extra)


GOOD = """# Release v1.2.3

## Gate Verdicts

- Architecture: PASS on 2026-10-15 (T649)
- Release: CONDITIONAL_PASS on 2026-10-15 (the pending items are tracked)

## RELEASE VERDICT

- **Version**: v1.2.3
- **Status**: CONDITIONAL_PASS
- **Features included**: 3
- **Timestamp**: 2026-10-16T01:19:10Z

## Rollback Plan

Nothing is pending here and YYYY-MM-DD outside the verdict sections is not checked.
"""


# SEC-T741-08: reading a file by any of these goes round read_strict.
_FORBIDDEN_READ_NAMES = {"open", "getattr", "__import__", "eval", "exec"}
_FORBIDDEN_READ_MODULES = {"io", "os", "codecs", "fileinput", "mmap", "tempfile", "importlib", "shutil"}


def _forbidden_read_nodes(tree: ast.AST) -> list[str]:
    """What no function of the gate may hold, read_strict included: a lenient route, or a module that offers one."""
    problems: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in _FORBIDDEN_READ_NAMES:
            problems.append(f"line {node.lineno}: {node.id}")
        elif isinstance(node, ast.Attribute) and node.attr in ("open", "read_text"):
            problems.append(f"line {node.lineno}: .{node.attr}")
        elif isinstance(node, ast.Call) and any(keyword.arg == "errors" for keyword in node.keywords):
            problems.append(f"line {node.lineno}: an errors keyword")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [alias.name for alias in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            problems += [f"line {node.lineno}: import {n}" for n in names if n.split(".")[0] in _FORBIDDEN_READ_MODULES]
    return problems


def _read_route_problems(source: str) -> list[str]:
    """Each way ``source`` reads or decodes a file other than through ``read_strict`` (SEC-T741-08).

    ``read_bytes`` and ``decode`` occur exactly once each, in ``read_strict``, and that decode takes only the codec.
    """
    tree = ast.parse(source)
    problems = _forbidden_read_nodes(tree)
    strict = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == "read_strict"]
    if len(strict) != 1:
        return [*problems, "not exactly one read_strict"]
    inside = {id(node) for node in ast.walk(strict[0])}
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in ("read_bytes", "decode") and id(node) not in inside:
            problems.append(f"line {node.lineno}: .{node.attr} outside read_strict")
    inner = [node for node in ast.walk(strict[0]) if isinstance(node, ast.Attribute)]
    for name in ("read_bytes", "decode"):
        if sum(node.attr == name for node in inner) != 1:
            problems.append(f"read_strict does not hold exactly one .{name}")
    decodes = [node for node in ast.walk(strict[0]) if isinstance(node, ast.Call)
               and isinstance(node.func, ast.Attribute) and node.func.attr == "decode"]
    if any(len(call.args) != 1 or call.keywords for call in decodes):
        problems.append("the decode in read_strict takes more than the codec")
    for node in ast.walk(tree):  # SEC-T745-08: str(raw, "utf-8", "ignore") decodes as leniently as errors="ignore"
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "str" and (
                len(node.args) > 1 or node.keywords):
            problems.append(f"line {node.lineno}: str() with a codec")
    return problems


GATE_IMPORT = "from markdown_it import MarkdownIt\n"


def _parser_import_problems(tree: ast.AST) -> list[str]:
    """The parser is imported once, under its own name, and never reached through its module (SEC-T745-08)."""
    problems: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr == "MarkdownIt":
            problems.append(f"line {node.lineno}: .MarkdownIt")
        elif isinstance(node, ast.Import) and any(alias.name.split(".")[0] == "markdown_it" for alias in node.names):
            problems.append(f"line {node.lineno}: import markdown_it")
        elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "markdown_it":
            if [(alias.name, alias.asname) for alias in node.names] != [("MarkdownIt", None)]:
                problems.append(f"line {node.lineno}: another name from markdown_it")
    return problems


def _parser_route_problems(source: str) -> list[str]:
    """Each route to the parser other than the one call in ``markdown_tokens`` (TD-T739-01, SEC-T745-08).

    Exactly one call, inside exactly one function, which is ``markdown_tokens``. Every other load of the name is refused,
    so neither a module-level parser nor an alias passes; the only exception is ``MarkdownIt is None``, as ``main`` asks.
    """
    tree = ast.parse(source)
    problems = _parser_import_problems(tree)
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Name) and node.func.id == "MarkdownIt"]
    if len(calls) != 1:
        return [*problems, f"{len(calls)} calls of the parser"]
    enclosing = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and calls[0] in ast.walk(node)]
    if [node.name for node in enclosing] != ["markdown_tokens"]:
        problems.append(f"the call sits in {[node.name for node in enclosing]}, not only in markdown_tokens")
    allowed = {id(calls[0].func)}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Compare) and isinstance(node.left, ast.Name) and node.left.id == "MarkdownIt"
                and [type(op) for op in node.ops] == [ast.Is]
                and isinstance(node.comparators[0], ast.Constant) and node.comparators[0].value is None):
            allowed.add(id(node.left))
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id == "MarkdownIt" and isinstance(node.ctx, ast.Load) and id(node) not in allowed:
            problems.append(f"line {node.lineno}: another load of MarkdownIt")
    return problems


class VerdictPlaceholderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    def setUp(self):
        require_parser(self)

    def problems(self, text: str) -> list[str]:
        return self.mod.verdict_placeholder_problems(text)

    def test_a_filled_document_passes(self):
        self.assertEqual(self.problems(GOOD), [])

    def test_the_published_release_documents_pass(self):
        for name in ("v8.0.0", "v7.0.1", "v6.10.0"):
            with self.subTest(tag=name):
                text = (repo_root() / "docs" / "releases" / f"{name}.md").read_text(encoding="utf-8")
                self.assertEqual(self.problems(text), [])

    def test_the_unfilled_template_fails(self):
        text = (repo_root() / "docs" / "releases" / "_template.md").read_text(encoding="utf-8")
        found = " ".join(self.problems(text))
        for marker in ("YYYY-MM-DD", "<count>", "<ISO-8601>", "<PASS/CONDITIONAL_PASS>", "PASS | CONDITIONAL_PASS | FAIL"):
            self.assertIn(marker, found)

    def test_status_pending_fails(self):
        for status in ("pending", "Pending", "**pending**", "`pending`", "pending (T651)"):
            with self.subTest(status=status):
                found = self.problems(GOOD.replace("**Status**: CONDITIONAL_PASS", f"**Status**: {status}"))
                self.assertEqual(len(found), 1)
                self.assertIn("still pending", found[0])

    def test_a_gate_row_that_is_pending_fails(self):
        for row in ("- Security: pending", "- Security: PASS on pending", "* Security: Pending review"):
            with self.subTest(row=row):
                self.assertTrue(self.problems(GOOD.replace("- Architecture: PASS on 2026-10-15 (T649)", row)))

    def test_a_date_placeholder_fails_in_either_section(self):
        for old, new in (
            ("- Architecture: PASS on 2026-10-15 (T649)", "- Architecture: PASS on YYYY-MM-DD"),
            ("**Timestamp**: 2026-10-16T01:19:10Z", "**Timestamp**: YYYY-MM-DD"),
        ):
            with self.subTest(new=new):
                self.assertTrue(self.problems(GOOD.replace(old, new)))

    def test_placeholders_in_a_fenced_block_or_another_section_do_not_count(self):
        fenced = GOOD.replace("## Rollback Plan", "## Rollback Plan\n\n```\n- Status: pending on YYYY-MM-DD\n```\n")
        self.assertEqual(self.problems(fenced), [])
        quoted = GOOD.replace("## Gate Verdicts", "## Gate Verdicts\n\n```\n- x: pending\n```\n")
        self.assertEqual(self.problems(quoted), [])

    def test_prose_that_mentions_pending_is_not_a_field_value(self):
        text = GOOD.replace("- **Version**: v1.2.3", "No pending item remains.\n\n- **Version**: v1.2.3")
        self.assertEqual(self.problems(text), [])

    def test_section_text_stops_at_the_next_level_two_heading(self):
        self.assertIn("Features included", self.mod.section_text(GOOD, "## RELEASE VERDICT"))
        self.assertNotIn("Rollback", self.mod.section_text(GOOD, "## RELEASE VERDICT"))
        self.assertEqual(self.mod.section_text(GOOD, "## Missing"), "")

    def test_more_template_placeholders_fail(self):
        for old, new in (
            ("**Features included**: 3", "**Features included**: TBD"),
            ("**Features included**: 3", "**Features included**: TODO count"),
            ("- Architecture: PASS on 2026-10-15 (T649)", "- Architecture: TBD"),
            ("**Version**: v1.2.3", "**Version**: v1.2.3\n- **Quality gates passed**: [list gates: code-review]"),
            ("**Version**: v1.2.3", "**Version**: v1.2.3\n- **Blocker IDs**: [if FAIL - list blocking issues]"),
        ):
            with self.subTest(new=new[-40:]):
                self.assertTrue(self.problems(GOOD.replace(old, new)))

    def test_a_field_without_a_value_fails_unless_a_sub_list_follows(self):
        empty = GOOD.replace("**Features included**: 3", "**Features included**:")
        self.assertTrue(any("no value" in p for p in self.problems(empty)))
        self.assertTrue(self.problems(GOOD.replace("- Architecture: PASS on 2026-10-15 (T649)", "- Architecture:")))
        nested = GOOD.replace("**Features included**: 3", "**Features included**:\n  - a\n  - b")
        self.assertEqual(self.problems(nested), [])

    def test_the_words_tbd_and_todo_must_stand_alone(self):
        text = GOOD.replace("- **Version**: v1.2.3", "- **Version**: v1.2.3 (subtodo, TBDx, ATODO)")
        self.assertEqual(self.problems(text), [])

    def test_a_present_but_empty_or_fenced_section_is_an_error(self):
        empty = "# R\n\n## RELEASE VERDICT\n\n## Rollback Plan\n\ntext\n"
        self.assertTrue(any("empty or only inside a code block" in p for p in self.problems(empty)))
        fenced = "# R\n\n```\n## RELEASE VERDICT\n\n- **Status**: PASS\n```\n"
        self.assertTrue(any("empty or only inside a code block" in p for p in self.problems(fenced)))
        self.assertTrue(any("empty or only inside a code block" in p for p in self.problems("## Gate Verdicts\n")))
        self.assertEqual(self.problems("# R\n\nno verdict sections at all\n"), [])

    def test_a_heading_with_trailing_spaces_is_still_checked(self):
        text = GOOD.replace("## RELEASE VERDICT", "## RELEASE VERDICT   ").replace("CONDITIONAL_PASS\n- **Features", "pending\n- **Features")
        self.assertTrue(any("still pending" in p for p in self.problems(text)))

    def test_field_matching_does_not_backtrack_on_long_whitespace_lines(self):
        import time
        line = "- " + "a" + " " * 60000 + "x"
        start = time.monotonic()
        self.mod.verdict_placeholder_problems("## RELEASE VERDICT\n\n" + line + "\n")
        self.assertLess(time.monotonic() - start, 1.0)  # a lazy label with [ \\t]* takes ~3 s, \\s* ~5 s here

    def test_a_document_without_a_gate_verdicts_section_is_not_newly_rejected(self):
        self.assertEqual(self.problems(GOOD.replace("## Gate Verdicts", "## Other")), [])


class VerdictSectionTokenTests(unittest.TestCase):
    """T747 (plan-142, SEC-T739-07): the verdict sections come from the parser's tokens, the field logic is unchanged."""

    PENDING = "- Status: pending"
    STILL_PENDING = "RELEASE VERDICT: value is still pending: - Status: pending"
    SECOND_HEADING = "RELEASE VERDICT: 2 top-level headings have this name; the gate reads the first, so keep one"
    EMPTY = "RELEASE VERDICT: the heading is present but the section is empty or only inside a code block"
    ABSENT = "missing required content in doc.md: ## RELEASE VERDICT"
    OPENING = "# Release v9.0.0\n\nLatest release: v9.0.0\n\n## Install\n\nx\n\n## Highlights\n\nx\n\n"

    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    def setUp(self):
        require_parser(self)

    def problems(self, body: str) -> list[str]:
        return self.mod.verdict_placeholder_problems(f"# R\n\n{body}\n")

    def in_section(self, body: str) -> list[str]:
        return self.problems(f"## RELEASE VERDICT\n\n- Version: v9.0.0\n\n{body}")

    def gate_errors(self, body: str) -> list[str]:
        """The errors of check_release_brief, the gate's own route, on a document with ``body`` as its verdict."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "doc.md").write_text(self.OPENING + body + "\n", encoding="utf-8")
            errors: list[str] = []
            with mock.patch.object(self.mod, "ROOT", root):
                self.mod.check_release_brief("v9.0.0", Path("doc.md"), errors)
            return errors

    def unfilled(self, problem: str) -> str:
        return f"unfilled verdict in doc.md: {problem}"

    @staticmethod
    def look_alike(line: int, title: str = "RELEASE VERDICT") -> str:
        return (f"{title}: the heading on line {line} reads as this section's name but is not a top-level '## {title}' "
                "heading; rename it or make it the real one (SEC-T748-05)")

    @staticmethod
    def weak_end(line: int, title: str = "RELEASE VERDICT") -> str:
        return (f"{title}: the section ends at a setext or '# ' heading on line {line}, which may be a paragraph above a "
                "'---' line; end it with a '## ' heading (SEC-T748-03)")

    @staticmethod
    def stray(line: int, title: str = "RELEASE VERDICT") -> str:
        return (f"{title}: line {line} repeats the heading line in a block that is no heading, such as a ~~~ fence, "
                "which a reader may see; remove it (SEC-T748-04)")

    def test_control_a_heading_and_a_pending_field(self):
        self.assertEqual(self.gate_errors(f"## RELEASE VERDICT\n\n{self.PENDING}"), [self.unfilled(self.STILL_PENDING)])

    def test_shape_a_the_heading_first_inside_a_comment(self):
        body = f"<!--\n## RELEASE VERDICT\n-->\n\n## RELEASE VERDICT\n\n{self.PENDING}"
        self.assertEqual(self.gate_errors(body), [self.unfilled(self.STILL_PENDING)])

    def test_shape_b_a_comment_holding_a_heading_line(self):
        body = f"## RELEASE VERDICT\n\n<!--\n## x\n-->\n\n{self.PENDING}"
        self.assertEqual(self.gate_errors(body), [self.unfilled(self.STILL_PENDING)])

    def test_shape_c_two_fence_marks_in_paragraphs_pair_up_around_the_field(self):
        """SEC-T739-07 (c): "FENCED_CODE_RE pairing two ``` in a paragraph"."""
        body = f"## RELEASE VERDICT\n\nSee the ``` mark.\n\n{self.PENDING}\n\nThe other ``` mark."
        self.assertNotIn("Status", self.mod.FENCED_CODE_RE.sub("", body))  # what the line rules read
        self.assertEqual(self.gate_errors(body), [self.unfilled(self.STILL_PENDING)])

    def test_shape_d_a_filled_heading_then_a_second_with_the_pending_field(self):
        body = f"## RELEASE VERDICT\n\n- Status: PASS\n\n## RELEASE VERDICT\n\n{self.PENDING}"
        self.assertEqual(self.gate_errors(body), [self.unfilled(self.SECOND_HEADING)])

    def test_the_first_of_two_headings_is_the_one_read(self):
        body = f"## RELEASE VERDICT\n\n{self.PENDING}\n\n## RELEASE VERDICT\n\n- Status: PASS"
        self.assertEqual(self.gate_errors(body), [self.unfilled(self.SECOND_HEADING), self.unfilled(self.STILL_PENDING)])

    def test_a_repeat_of_the_heading_in_code_or_a_comment_is_no_second_heading(self):
        for repeat in ("```\n## RELEASE VERDICT\n```", "<!--\n## RELEASE VERDICT\n-->"):
            with self.subTest(repeat):
                self.assertEqual(self.gate_errors(f"## RELEASE VERDICT\n\n- Status: PASS\n\n{repeat}"), [])
        # SEC-T748-05: a quoted heading is displayed as a heading, so it is a look-alike now.
        self.assertEqual(self.gate_errors("## RELEASE VERDICT\n\n- Status: PASS\n\n> ## RELEASE VERDICT"),
                         [self.unfilled(self.look_alike(17))])

    def test_shape_f_the_heading_and_a_filled_field_only_in_a_comment(self):
        body = "<!--\n## RELEASE VERDICT\n\n- Status: PASS\n-->"
        self.assertEqual(self.gate_errors(body), [self.ABSENT, self.unfilled(self.EMPTY)])

    def test_shape_h_a_setext_heading_fails_on_the_placeholder(self):
        self.assertEqual(self.gate_errors(f"RELEASE VERDICT\n---\n\n{self.PENDING}"), [self.unfilled(self.STILL_PENDING)])

    def test_shape_i_the_heading_only_in_a_blockquote(self):
        self.assertEqual(self.gate_errors("> ## RELEASE VERDICT\n>\n> - Status: PASS"),
                         [self.ABSENT, self.unfilled(self.look_alike(13))])

    def test_every_form_of_a_real_heading_is_read(self):
        for heading in (" ## RELEASE VERDICT", "## RELEASE VERDICT ##", "##\tRELEASE VERDICT", "## RELEASE&#32;VERDICT",
                        "## `RELEASE VERDICT`", "RELEASE VERDICT\n----"):
            with self.subTest(heading):
                self.assertEqual(self.gate_errors(f"{heading}\n\n{self.PENDING}"), [self.unfilled(self.STILL_PENDING)])

    def test_a_real_heading_with_an_empty_section_stays_a_problem_in_every_form(self):
        for heading in ("## RELEASE VERDICT", " ## RELEASE VERDICT", "RELEASE VERDICT\n---"):
            with self.subTest(heading):
                self.assertEqual(self.gate_errors(f"{heading}\n\n## Next"), [self.unfilled(self.EMPTY)])

    def test_a_section_holding_only_a_heading_that_renders_as_nothing_is_empty(self):
        """SEC-T748-01: the old line rule ended the section at such a heading, which left it empty."""
        for empty in ("## &#32;", "## <!-- x -->", "##", "&#32;\n---", "## &#8203;"):
            with self.subTest(empty):
                self.assertEqual(self.gate_errors(f"## RELEASE VERDICT\n\n{empty}"), [self.unfilled(self.EMPTY)])
        # SEC-T745-03: the gate refuses HTML first, so this shape is guarded on a direct call and refused on the route.
        html = "## <span hidden>x</span>"
        self.assertEqual(self.problems(f"## RELEASE VERDICT\n\n{html}"), [self.EMPTY])
        self.assertIn("holds HTML other than comments", self.gate_errors(f"## RELEASE VERDICT\n\n{html}")[0])

    def test_a_heading_a_reader_cannot_see_does_not_end_a_section(self):
        """SEC-T748-02: format characters survive str.strip, and HTML may hide the heading. Each form, each level."""
        hidden = ("## &#8203;", "## &#8203; &#8203;", "## &shy;", "## &#x2060;", " ## &#8203;", "##\t&#8203;", "# &#8203;", "&#8203;\n---",
                  "&#8203;\n===", "## <span hidden>x</span>", "# <b>x</b>", "<b>x</b>\n---")
        for heading in hidden:
            with self.subTest(heading):
                self.assertEqual(self.in_section(f"{heading}\n\n{self.PENDING}"), [self.STILL_PENDING])

    def test_a_marker_on_the_line_of_a_heading_that_does_not_end_a_section_is_read(self):
        """SEC-T748-10: the old check read these lines, in every form but ``## `` at column 0."""
        for line in ("# <span>TBD</span>", "<span>TBD</span>\n---", " ## <span>TBD</span>", "##\t<span>TBD</span>",
                     "# <b>YYYY-MM-DD</b>", "# <!-- TBD -->", " ## <!-- TBD -->", "# ![TBD](u)", "## <span>TBD</span>"):
            with self.subTest(line):
                self.assertTrue(self.in_section(line))

    def test_a_field_inside_a_setext_heading_that_does_not_end_a_section_is_read(self):
        """SEC-T748-10: a line indented 4 spaces continues the paragraph, so it lies inside the heading's map."""
        self.assertEqual(self.in_section(f"<b>Note</b>\n    {self.PENDING}\n---"), [
            f"RELEASE VERDICT: value is still pending: {self.PENDING}"])

    def test_a_visible_heading_holding_html_ends_the_empty_test(self):
        """SEC-T748-11: an anchor in the next heading must not lend its section's text to an empty verdict."""
        for heading in ('## <a name="x"></a>Rollback Plan', "<b>Rollback Plan</b>\n---"):
            with self.subTest(heading):
                self.assertEqual(self.problems(f"## RELEASE VERDICT\n\n{heading}\n\nSome text"), [self.EMPTY])
                self.assertIn("holds HTML other than comments", self.gate_errors(f"## RELEASE VERDICT\n\n{heading}")[0])

    def test_a_heading_a_reader_can_see_still_ends_a_section(self):
        for heading in ("## Next", "## Next <!-- x -->", "## `Next`"):
            with self.subTest(heading):
                self.assertEqual(self.in_section(f"{heading}\n\n{self.PENDING}"), [])
        for heading in ("# Next", "Next\n---"):  # SEC-T748-03: it ends the section, and that is a problem itself
            with self.subTest(heading):
                self.assertEqual(self.in_section(f"{heading}\n\n{self.PENDING}"), [self.weak_end(7)])

    def test_the_heading_line_in_a_displayed_html_block_is_refused(self):
        """SEC-T748-04: the block's text is shown, and the old check read the section from that line."""
        filled = "## RELEASE VERDICT\n\n- Status: PASS"
        problem = "RELEASE VERDICT: its heading line is inside an HTML block, which a reader may see; move it out"
        for block in ("<div>\n## RELEASE VERDICT\n- Status: pending\n</div>", "<details>\n## RELEASE VERDICT  \n</details>"):
            with self.subTest(block):
                self.assertEqual(self.problems(f"{block}\n\n{filled}"), [problem])
        self.assertEqual(self.problems(f"<div>\n- x: y\n</div>\n\n{filled}"), [], "another line in the block")
        self.assertEqual(self.problems(f"<!--\n## RELEASE VERDICT\n- Status: pending\n-->\n\n{filled}"), [], "a comment is hidden")

    def test_a_heading_of_another_level_is_no_section(self):
        for heading in ("# RELEASE VERDICT", "### RELEASE VERDICT", "RELEASE VERDICT\n==="):
            with self.subTest(heading):
                self.assertIn(self.ABSENT, self.gate_errors(f"{heading}\n\n- Status: PASS"))

    def test_the_name_of_a_section_is_exact(self):
        for heading in ("## The RELEASE VERDICT", "## release verdict", "## RELEASE VERDICTS", "## RELEASE VERDICT draft"):
            with self.subTest(heading):
                self.assertIn(self.ABSENT, self.gate_errors(f"{heading}\n\n- Status: PASS"))

    def test_an_empty_heading_does_not_end_a_section(self):
        for empty in ("## &#32;", "## <!-- x -->", "##", "# &#32;", "## ![alt](u)", "&#32;\n---"):
            with self.subTest(empty):
                self.assertEqual(self.in_section(f"{empty}\n\n{self.PENDING}"), [self.STILL_PENDING])

    def test_a_heading_with_text_ends_a_section_in_either_form_and_at_either_level(self):
        for heading in ("## Next", "## `code`"):
            with self.subTest(heading):
                self.assertEqual(self.in_section(f"{heading}\n\n{self.PENDING}"), [])
        for heading in ("# Next", "Next\n---", "Next\n==="):  # SEC-T748-03: still the end, now reported
            with self.subTest(heading):
                self.assertEqual(self.in_section(f"{heading}\n\n{self.PENDING}"), [self.weak_end(7)])

    def test_what_is_not_a_top_level_level_one_or_two_heading_does_not_end_a_section(self):
        for line in ("### Next", "###### Next", "> ## Next", "- ## Next", "<!--\n## Next\n-->", "```\n## Next\n```",
                     "    ## Next"):
            with self.subTest(line):
                self.assertEqual(self.in_section(f"{line}\n\n{self.PENDING}"), [self.STILL_PENDING])

    def test_a_field_in_a_closed_backtick_fence_is_skipped_at_any_depth_and_a_field_after_it_is_read(self):
        field = "- Date: YYYY-MM-DD"
        for code in (f"```\n{field}\n```", f"```\n{field}\n```  \t", f"```\n{field}\n`````", f"````\n{field}\n````",
                     f"``` info\n{field}\n```", f"Text.\n\n  ```\n{field}\n  ```", f"- item\n\n  ```\n  {field}\n  ```",
                     f"- ```\n  {field}\n  ```", f"> ```\n> {field}\n> ```", f"- item\n\n  > ```\n  > {field}\n  > ```",
                     f"> - ```\n>   {field}\n>   ```", f"1. item\n\n   ```\n   {field}\n   ```"):
            with self.subTest(code):
                self.assertEqual(self.in_section(code), [])
                self.assertEqual(self.in_section(f"{code}\n\nAfter.\n\n{self.PENDING}"), [self.STILL_PENDING])

    def test_a_closed_fence_at_the_very_end_of_the_document_is_skipped(self):
        text = f"## RELEASE VERDICT\n\n- Version: 1\n\n```\n{self.PENDING}\n```"
        self.assertEqual(self.mod.verdict_placeholder_problems(text), [])

    def test_other_code_is_read_like_any_other_lines(self):
        for code in (f"~~~\n{self.PENDING}\n~~~", f"```\n{self.PENDING}", f"```\n{self.PENDING}\n``` trailing",
                     f"````\n{self.PENDING}\n```", f"Text.\n\n    {self.PENDING}", f"- item\n\n      {self.PENDING}",
                     f"- item\n\n  ```\n  {self.PENDING}\n\nAfter.", f"```\n{self.PENDING}\n     ```",
                     f"```\n{self.PENDING}\n> ```", f"~~~\n{self.PENDING}\n```"):
            with self.subTest(code):
                self.assertEqual(self.in_section(code), [self.STILL_PENDING])

    def test_an_unclosed_fence_in_a_blockquote_is_read(self):
        """The field rule does not read a ``> `` line, so a placeholder stands in for the pending field."""
        found = self.in_section("> ```\n> - Date: YYYY-MM-DD\n\nAfter.")
        self.assertEqual(found, ["RELEASE VERDICT: unfilled placeholder 'YYYY-MM-DD': > - Date: YYYY-MM-DD"])

    def test_an_unclosed_fence_at_the_end_of_a_document_with_no_final_newline_is_read(self):
        marker = "RELEASE VERDICT: unfilled placeholder 'YYYY-MM-DD': "
        for tail, line in ((f"```\n{self.PENDING}", None), (f"```\n{self.PENDING}\n   ", None),
                           (f"- ```\n  {self.PENDING}\n  ", None), ("> ```\n> YYYY-MM-DD\n>", "> YYYY-MM-DD")):
            with self.subTest(tail):
                text = f"## RELEASE VERDICT\n\n{tail}"
                wanted = self.STILL_PENDING if line is None else marker + line
                self.assertEqual(self.mod.verdict_placeholder_problems(text), [wanted])

    def test_a_section_with_only_an_indented_block_is_read_as_lines(self):
        self.assertEqual(self.problems("## RELEASE VERDICT\n\n    - Status: PASS"), [])

    def test_a_code_line_outside_the_section_changes_nothing_inside_it(self):
        self.assertEqual(self.problems(f"```\nx\n```\n\n## RELEASE VERDICT\n\n{self.PENDING}"), [self.STILL_PENDING])

    def test_a_block_that_ends_with_its_container_leaves_the_next_line_a_field(self):
        self.assertEqual(self.in_section(f"> ```\n{self.PENDING}"), [self.STILL_PENDING])

    def test_html_lines_stay_scanned(self):
        for html in (f"<!--\n{self.PENDING}\n-->", f"<div hidden>\n{self.PENDING}\n</div>", "<!-- TBD -->"):
            with self.subTest(html):
                self.assertTrue(self.in_section(html))

    def test_a_code_block_is_blanked_and_does_not_join_the_lines_around_it(self):
        """As with the old blanking, a sub-list after a block is not the value of the field before the block."""
        found = self.in_section("- Features:\n```\nx\n```\n  - a")
        self.assertEqual(found, ["RELEASE VERDICT: field has no value: - Features:"])

    def test_a_section_with_only_code_is_empty(self):
        self.assertEqual(self.problems("## RELEASE VERDICT\n\n```\n- Status: PASS\n```"), [self.EMPTY])

    def test_gate_verdicts_stays_optional_and_a_raw_heading_with_no_real_one_is_a_problem(self):
        self.assertEqual(self.problems("no sections"), [])
        empty = "Gate Verdicts: the heading is present but the section is empty or only inside a code block"
        for swallowed in ("```\n## Gate Verdicts\n\n- x: PASS", "<!--\n## Gate Verdicts\n\n- x: PASS"):
            with self.subTest(swallowed):
                self.assertEqual(self.problems(swallowed), [empty])

    def test_a_misspelt_optional_heading_is_a_look_alike(self):
        """SEC-T748-05 replaces plan-142's ruling 5: a heading a reader takes for the section is a problem."""
        self.assertEqual(self.problems("## Gate verdicts\n\n- x: pending"), [
            "Gate Verdicts: the heading on line 3 reads as this section's name but is not a top-level '## Gate Verdicts' "
            "heading; rename it or make it the real one (SEC-T748-05)"])
        self.assertEqual(self.problems("## Gate verdict summary\n\n- x: pending"), [], "another name stays allowed")

    def test_a_heading_past_the_nesting_limit_is_absent(self):
        self.assertEqual(self.gate_errors("- " * 9 + "x\n\n## RELEASE VERDICT\n\n- Status: PASS"), [])
        body = "- " * 10 + "x\n\n## RELEASE VERDICT\n\n- Status: PASS"
        self.assertEqual(self.problems(body), [self.EMPTY], "a direct call fails closed")
        errors = self.gate_errors(body)
        self.assertEqual(len(errors), 1)
        self.assertIn("reaches the parser's limit of 20 nested levels", errors[0])

    def test_a_section_runs_on_past_the_nesting_limit(self):
        self.assertEqual(self.in_section("- " * 9 + f"x\n\n## Next\n\n{self.PENDING}"), [])
        self.assertEqual(self.in_section("- " * 10 + f"x\n\n## Next\n\n{self.PENDING}"), [self.STILL_PENDING])

    def test_a_character_that_only_splitlines_breaks_at_keeps_the_lines_aligned(self):
        """Reached directly; the gate itself refuses such a document in check_line_breaks (SEC-T731-02)."""
        for char in ("\f", "\u2028", "\v", "\x85"):
            with self.subTest(char=hex(ord(char))):
                above = f"a{char * 9}b\n\n## RELEASE VERDICT\n\n{self.PENDING}\n\n## Next\n\nx\n"
                self.assertEqual(self.mod.verdict_placeholder_problems(above), [self.STILL_PENDING])
                inside = f"## RELEASE VERDICT\n\n```\nx{char * 9}\n```\n\n{self.PENDING}\n"
                self.assertEqual(self.mod.verdict_placeholder_problems(inside), [self.STILL_PENDING])

    def test_such_a_character_still_splits_a_field_for_the_field_logic(self):
        """What the old check caught when reached directly stays caught."""
        self.assertEqual(self.in_section(f"text\f{self.PENDING}"), [self.STILL_PENDING])

    def test_a_carriage_return_reached_directly_keeps_the_lines_aligned(self):
        for ending in ("\r", "\r\n"):
            with self.subTest(ending=repr(ending)):
                text = f"a{ending}b{ending}{ending}## RELEASE VERDICT{ending}{ending}{self.PENDING}{ending}"
                self.assertEqual(self.mod.verdict_placeholder_problems(text), [self.STILL_PENDING])

    def test_a_long_line_is_never_parsed_and_the_direct_call_fails_closed(self):
        document = f"## RELEASE VERDICT\n\n- Status: PASS\n\n{'x' * (self.mod.MAX_LINE_CHARS + 1)}\n"
        with mock.patch.object(self.mod, "MarkdownIt", side_effect=AssertionError("the parser ran")):
            found = self.mod.verdict_placeholder_problems(document)
            self.assertEqual(self.mod.section_text(document, "## RELEASE VERDICT"), "")
        self.assertEqual(len(found), 1)
        self.assertIn(f"longer than {self.mod.MAX_LINE_CHARS} characters", found[0])

    def _parses_of_a_run(self, documents: dict[str, str], tag: str) -> int:
        """How often the parser runs over check_migration_pointers and check_release_brief, as run_checks calls them."""
        install = "#!/bin/sh\n" + "".join(f"echo 'the Cursor item in docs/releases/{name}.md'\n" for name in documents)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / self.mod.INSTALL_SH).write_text(install, encoding="utf-8")
            (root / "docs" / "releases").mkdir(parents=True)
            for name, text in documents.items():
                (root / "docs" / "releases" / f"{name}.md").write_text(text, encoding="utf-8")
            self.mod.markdown_tokens.cache_clear()
            errors: list[str] = []
            with mock.patch.object(self.mod, "ROOT", root), \
                    mock.patch.object(self.mod, "MarkdownIt", wraps=self.mod.MarkdownIt) as parser:
                self.mod.check_migration_pointers(tag, errors)
                self.mod.check_release_brief(tag, Path(f"docs/releases/{tag}.md"), errors)
            self.assertEqual(errors, [])
            return parser.call_count

    def _release_document(self, tag: str) -> str:
        return (f"# Release {tag}\n\nLatest release: {tag}\n\n## Install\n\nx\n\n## Highlights\n\nx\n\n"
                "## Gate Verdicts\n\n- Security: PASS\n\n## RELEASE VERDICT\n\n- Status: PASS\n\n"
                "## Migration Guide\n\n### M-3. Cursor removed\n")

    def test_the_document_is_parsed_once_per_run(self):
        self.assertEqual(self._parses_of_a_run({"v9.0.0": self._release_document("v9.0.0")}, "v9.0.0"), 1)

    def test_the_own_document_is_parsed_once_when_another_sorts_after_it(self):
        """'v10.0.0' sorts before 'v9.0.0', so a cache of the last text alone would parse the own document twice."""
        documents = {name: self._release_document(name) for name in ("v10.0.0", "v9.0.0")}
        self.assertEqual(self._parses_of_a_run(documents, "v10.0.0"), 2)

    def test_the_help_and_the_docstring_describe_this_check(self):
        collapsed = " ".join(self.mod.MIGRATION_POINTER_HELP.split())
        for phrase in ("(T747, SEC-T739-07)", "the first top-level level 2 heading", "whose text is not empty", "format characters such as U+200B",
                       "inside an HTML block other than comments",
                       "A second top-level heading with the same name is an error",
                       "Only the lines of a closed ``` fence, at any depth, do not count", "An indented code block",
                       "a ~~~ fence", "an unclosed fence", "trailing text or too few backticks",
                       "inside a section a hidden 'pending' still fails; above a section it does not",
                       "RELEASE VERDICT must be a real top-level heading", "Gate Verdicts is optional",
                       "a '## Gate Verdicts' line at column 0 with no real heading is an error",
                       "which fails closed for RELEASE VERDICT only; an absent Gate Verdicts is not checked",
                       "Plain text, headings and table rows are not fields", "(SEC-T748-03)", "(SEC-T748-04)",
                       "(SEC-T748-05)", "(SEC-T748-06)", "(SEC-T748-12)", "(SEC-T751-08)", "(SEC-T751-06)",
                       "holds a code span with '|' and a code span with '<', the same span or two",
                       "the same text is parsed a second time with the GFM table rule",
                       "adds a second parse, about the same cost as the first if the table rule costs no more (not measured)"):
            with self.subTest(phrase):
                self.assertIn(phrase, collapsed)
        self.assertNotIn("holds a code span with both '|' and '<'", collapsed)  # SEC-T888-04: the old one-span wording
        self.assertNotIn("one span holding both", collapsed)
        docstring = " ".join(self.mod.__doc__.split())
        self.assertIn("``markdown_tokens`` calls it", docstring)
        self.assertIn("the verdict sections", docstring)
        self.assertNotIn("``has_cursor_migration_item`` uses it", docstring)
        self.assertNotIn("both fail closed", collapsed)  # SEC-T748-08: true for the required section only
        self.assertNotIn("a row or field that is still", docstring)  # a table row is no field
        self.assertIn("table rows included, that carries a template placeholder", docstring)
        self.assertNotIn("one span holding both", docstring)
        self.assertNotIn("Pinned on markdown-it-py 3.0.0 and 4.2.0", self.mod.is_closed_backtick_fence.__doc__)  # -07
        self.assertIn("Tested on the locked version", " ".join(self.mod.is_closed_backtick_fence.__doc__.split()))


class GateWiringTests(_MainRunner):
    """main() applies the placeholder check to the release document of the tag."""

    def test_the_published_v8_document_passes_the_gate(self):
        code, output = _run_past_release_without_markers(self, "v8.0.0")
        self.assertEqual((code, "all documentation checks passed" in output), (0, True))

    def test_an_unfilled_verdict_fails_the_gate_with_a_clear_message(self):
        """TL-T708-04: the placeholder error must be the ONLY error, whatever the tree's current release is."""
        real = self.mod.verdict_placeholder_problems
        with mock.patch.object(
            self.mod, "verdict_placeholder_problems",
            side_effect=lambda text: real(text.replace("**Status**: CONDITIONAL_PASS", "**Status**: pending")),
        ):
            code, output = _run_past_release_without_markers(self, "v8.0.0")
        self.assertEqual(code, 1)
        errors = _error_lines(output)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("unfilled verdict in docs/releases/v8.0.0.md", errors[0])
        self.assertIn("still pending", errors[0])

    def test_main_calls_check_section_requirements(self):
        """SEC-T677-02: dropping the call from main() makes this test fail."""
        def inject(errors):
            errors.append("missing required content in README.md: <injected by the test>")

        with mock.patch.object(self.mod, "check_section_requirements", side_effect=inject) as section_check:
            code, output = _run_past_release_without_markers(self, "v8.0.0")
        section_check.assert_called_once()
        self.assertEqual(code, 1)
        self.assertEqual(_error_lines(output), ["release-docs-verify: missing required content in README.md: <injected by the test>"])

    def test_the_real_section_requirements_hold_on_this_tree(self):
        errors: list[str] = []
        self.mod.check_section_requirements(errors)
        self.assertEqual(errors, [])


CURSOR_ITEM_DOC = """# Release v9.0.0

## Migration Guide

**Migration from v8.0.0 to v9.0.0.** Do the steps in order.

**Migration Guide item M-3. Cursor is no longer supported.**

- What changed: `--platform cursor` exits 1.

## Changelog
"""

INSTALL_SH = (
    'echo "error: platform \'cursor\' was removed in v9.0.0 (see the Cursor migration item in docs/releases/v9.0.0.md)."\n'
    'echo "  see the Cursor migration item in docs/releases/v9.0.0.md." >&2\n'
)


class MarkerTokenTests(_MainRunner):
    """T717-D2: the `Latest release:` marker is a whole token, so a leftover rc marker fails the final tag."""

    def test_has_marker_matches_the_whole_tag_only(self):
        marker = "Latest release: v9.0.0"
        for text in ("Latest release: v9.0.0\n", "Latest release: v9.0.0", "x (Latest release: v9.0.0).",
                     "Latest release: v9.0.0. Next line", "`Latest release: v9.0.0`"):
            with self.subTest(text=text):
                self.assertTrue(self.mod.has_marker(text, marker))
        for text in ("Latest release: v9.0.0-rc.1\n", "Latest release: v9.0.0-rc1", "Latest release: v9.0.01",
                     "Latest release: v9.0.0.1", "Latest release: v9.0.0rc1", "Latest release: v9.0"):
            with self.subTest(text=text):
                self.assertFalse(self.mod.has_marker(text, marker))

    def test_an_rc_marker_fails_the_final_tag_in_check_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for relative in self.mod.MARKER_FILES:
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                (root / relative).write_text("# Doc\n\nLatest release: v9.1.0-rc.1\n", encoding="utf-8")
            errors: list[str] = []
            with mock.patch.object(self.mod, "ROOT", root):
                self.mod.check_markers("Latest release: v9.1.0", errors)
                self.assertEqual(len(errors), len(self.mod.MARKER_FILES), errors)
                rc_errors: list[str] = []
                self.mod.check_markers("Latest release: v9.1.0-rc.1", rc_errors)
                self.assertEqual(rc_errors, [])

    def test_an_rc_marker_in_the_release_document_fails_the_final_tag(self):
        doc = (repo_root() / "docs" / "releases" / "v8.0.0.md").read_text(encoding="utf-8")
        self.assertIn("Latest release: v8.0.0\n", doc)
        broken = doc.replace("Latest release: v8.0.0\n", "Latest release: v8.0.0-rc.1\n")
        with mock.patch.object(self.mod, "read_strict", return_value=broken):
            errors: list[str] = []
            self.mod.check_release_brief("v8.0.0", "docs/releases/v8.0.0.md", errors)
        self.assertEqual(errors, ["missing required content in docs/releases/v8.0.0.md: Latest release: v8.0.0"])

    def test_the_current_tree_markers_pass(self):
        readme = (repo_root() / "README.md").read_text(encoding="utf-8")
        current = next(line.strip() for line in readme.splitlines() if line.startswith("Latest release:"))
        errors: list[str] = []
        self.mod.check_markers(current, errors)
        self.assertEqual(errors, [])


class MigrationPointerTests(_MainRunner):
    """T703 (SEC-T662-01): a release document install.sh points users to exists and carries its Cursor item."""

    allow_newer = False  # passed to check_migration_pointers; a test sets it on its own instance

    def _pointer_errors(self, tag: str, document: str | None, install: str = INSTALL_SH) -> list[str]:
        require_parser(self)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / "scripts" / "install.sh").write_text(install, encoding="utf-8")
            if document is not None:
                (root / "docs" / "releases").mkdir(parents=True)
                (root / "docs" / "releases" / "v9.0.0.md").write_text(document, encoding="utf-8")
            errors: list[str] = []
            with mock.patch.object(self.mod, "ROOT", root), contextlib.redirect_stdout(io.StringIO()):
                self.mod.check_migration_pointers(tag, errors, self.allow_newer)
            return errors

    def test_install_sh_on_this_tree_points_to_the_v9_document_for_cursor(self):
        text = (repo_root() / "scripts" / "install.sh").read_text(encoding="utf-8")
        self.assertEqual(self.mod.install_sh_pointers(text).get("docs/releases/v9.0.0.md"), True)

    def test_main_fails_when_a_pointed_document_is_missing(self):
        """TL-T708-05: replaces the test that skipped once v9.0.0.md existed; a synthetic install.sh names an
        older, never-written document, so main() fails on any tree."""
        code, output = self._run_with_install_sh("v8.0.0", "see docs/releases/v7.99.0.md\n", "--allow-newer-pointers")
        self.assertEqual(code, 1)
        self.assertEqual(len(_error_lines(output)), 1, output)
        self.assertIn("points users to docs/releases/v7.99.0.md, which does not exist", output)

    def test_main_fails_on_a_newer_pointer_unless_allowed(self):
        """SEC-T703-03 through main(): the CI job passes no flag, so a dead pointer fails the tag pipeline."""
        install = "see docs/releases/v99.0.0.md\n"
        code, output = self._run_with_install_sh("v8.0.0", install)
        self.assertEqual(code, 1)
        self.assertIn("docs/releases/v99.0.0.md, a version newer than v8.0.0", output)
        code, output = self._run_with_install_sh("v8.0.0", install, "--allow-newer-pointers")
        self.assertEqual(code, 0, output)
        self.assertIn("release-docs-verify: note: ", output)

    def test_the_ci_job_does_not_allow_newer_pointers(self):
        ci = (repo_root() / ".gitlab-ci.yml").read_text(encoding="utf-8")
        self.assertNotIn("--allow-newer-pointers", ci)

    def test_a_missing_pointed_document_fails(self):
        errors = self._pointer_errors("v9.0.0", None)
        self.assertEqual(len(errors), 1)
        self.assertIn("docs/releases/v9.0.0.md, which does not exist", errors[0])

    def test_an_unclosed_comment_is_refused_and_gives_no_anchor(self):
        """It runs to the end of the document, so a reader sees nothing below it. SEC-T745-03 refuses it as HTML."""
        document = "# Release v9.0.0\n\n## Migration Guide\n\n<!-- draft\n### M-3. Cursor removed\n"
        self.assertFalse(self.mod.has_cursor_migration_item(document))
        errors = self._pointer_errors("v9.0.0", document)
        self.assertEqual(len(errors), 1)
        self.assertIn(":5 the block that starts on this line holds HTML other than comments", errors[0])

    def test_a_document_without_the_cursor_item_fails(self):
        for document in (
            CURSOR_ITEM_DOC.replace("Cursor is no longer", "The platform is no longer"),
            CURSOR_ITEM_DOC.replace("## Migration Guide", "## Upgrading"),
            "# Release v9.0.0\n\n## Highlights\n\n**Cursor is no longer supported.**\n\n## Migration Guide\n\nNone.\n",
            "# Release v9.0.0\n\n## Migration Guide\n\nCursor users: see below.\n```\n### Cursor\n```\n",
            "# Release v9.0.0\n\n## Migration Guide\n\n**M-3. Platform removal.** Cursor is gone.\n",
            # SEC-T703-01: an anchor a reader does not see does not count
            "# Release v9.0.0\n\n## Migration Guide\n\n~~~\n### Cursor\n~~~\n",
            "# Release v9.0.0\n\n## Migration Guide\n\n````md\n**Cursor removed.**\n```\nstill code\n````\n",
            "# Release v9.0.0\n\n## Migration Guide\n\n<!--\n**Migration Guide item M-3. Cursor is no longer supported.**\n-->\n",
            "# Release v9.0.0\n\n## Migration Guide\n\n```\nunclosed\n### M-3. Cursor removed\n",
        ):
            with self.subTest(document=document[:60]):
                errors = self._pointer_errors("v9.0.0", document)
                self.assertEqual(len(errors), 1)
                self.assertIn("lacks its Cursor migration item", errors[0])

    def test_a_document_with_the_cursor_item_passes(self):
        for document in (
            CURSOR_ITEM_DOC,
            CURSOR_ITEM_DOC.replace("**Migration Guide item M-3. Cursor is no longer supported.**", "### M-3. Cursor removed"),
            CURSOR_ITEM_DOC.replace("**Migration Guide item M-3.", "- **Migration Guide item M-3."),
            CURSOR_ITEM_DOC.replace("## Migration Guide\n", "## Migration Guide\n\n<!-- note -->\n~~~\ncode\n~~~\n"),
            CURSOR_ITEM_DOC.replace("## Migration Guide\n", "## Migration Guide\n\nUse ```inline``` code.\n"),
        ):
            with self.subTest(document=document[40:120]):
                self.assertEqual(self._pointer_errors("v9.0.0", document), [])

    def test_the_adr_010_appendix_a_item_satisfies_the_anchor(self):
        require_parser(self)
        adr = next((repo_root() / "docs" / "decisions").glob("ADR-010-*.md")).read_text(encoding="utf-8")
        item = next(line for line in adr.splitlines() if line.startswith("**Migration Guide item"))
        self.assertTrue(self.mod.has_cursor_migration_item(f"## Migration Guide\n\n{item}\n"))

    def test_a_pointer_without_cursor_on_its_line_needs_only_existence(self):
        install = "see docs/releases/v9.0.0.md\n"
        self.assertEqual(self._pointer_errors("v9.0.0", "# Release v9.0.0\n", install), [])

    def test_a_pointer_to_a_newer_version_fails_unless_allowed(self):
        """SEC-T703-03: it used to be skipped silently."""
        for tag in ("v8.0.0", "v8.9.9", "v8.0.1-rc.1"):
            with self.subTest(tag=tag):
                errors = self._pointer_errors(tag, None)
                self.assertEqual(len(errors), 1, errors)
                self.assertIn(f"a version newer than {tag}", errors[0])
                self.allow_newer = True
                self.assertEqual(self._pointer_errors(tag, None), [])
                self.allow_newer = False

    def test_a_pointer_in_a_form_the_gate_cannot_parse_fails(self):
        """SEC-T703-02: such a pointer used to make the gate pass vacuously."""
        for line in (
            'echo "see docs/releases/${VERSION}.md"',
            "see docs/releases/v9.0.md",
            "see releases/v9.0.0.md for Cursor",
            "see Docs/Releases/v9.0.0.md",
            "see the release notes for Cursor",
            "the docs/releases folder",
        ):
            with self.subTest(line=line):
                errors = self._pointer_errors("v9.0.0", CURSOR_ITEM_DOC, install=INSTALL_SH + line + "\n")
                self.assertEqual(len(errors), 1, errors)
                self.assertIn("scripts/install.sh:3 names a release document in a form the gate cannot check", errors[0])

    def test_a_release_notes_phrase_with_a_version_must_name_an_existing_document(self):
        install = INSTALL_SH + "see M-9 of the v8.0.0 release notes\n"
        errors = self._pointer_errors("v9.0.0", CURSOR_ITEM_DOC, install=install)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("docs/releases/v8.0.0.md, which does not exist", errors[0])
        self.assertNotIn("Cursor", errors[0])

    def test_install_sh_on_this_tree_has_only_parsed_pointers(self):
        text = (repo_root() / "scripts" / "install.sh").read_text(encoding="utf-8")
        self.assertEqual(self.mod.unparsed_pointer_lines(text), [])
        self.assertEqual(self.mod.install_sh_pointers(text).get("docs/releases/v8.0.0.md"), False)

    def test_a_pointer_to_the_same_or_an_older_version_is_enforced(self):
        for tag in ("v9.0.0", "v9.0.0-rc.1", "v9.1.0", "v10.0.0", "not-a-tag"):
            with self.subTest(tag=tag):
                self.assertEqual(len(self._pointer_errors(tag, None)), 1)

    def test_develop_is_unaffected_v8_still_passes_on_this_tree(self):
        require_parser(self)
        errors: list[str] = []
        with contextlib.redirect_stdout(io.StringIO()):
            self.mod.check_migration_pointers("v8.0.0", errors, allow_newer=True)
        self.assertEqual(errors, [])
        code, output = _run_past_release_without_markers(self, "v8.0.0")
        self.assertEqual((code, "all documentation checks passed" in output), (0, True))

    def test_the_gate_runs_in_ci_only_on_release_tag_pipelines(self):
        ci = yaml.safe_load((repo_root() / ".gitlab-ci.yml").read_text(encoding="utf-8"))
        callers = {
            name: job for name, job in ci.items()
            if isinstance(job, dict) and "verify-release-docs.py" in str(job.get("script", ""))
        }
        self.assertEqual(sorted(callers), ["release-docs-gate"])
        rules = callers["release-docs-gate"]["rules"]
        self.assertEqual(len(rules), 1)
        self.assertIn("$CI_COMMIT_TAG =~", rules[0]["if"])
        self.assertNotIn("when", rules[0])



UNSAFE_SAMPLES = "\x00\x07\t\x1b\x7f\x85\x9b\u061c\u200b\u200e\u200f\u2028\u2029\u202a\u202e\u2060\u2066\u2069\ufeff"


class PointerFormTests(_MainRunner):
    """T731 (SEC-T715-01, SEC-T715-02): more pointer forms fail; a prose pointer on a Cursor line needs the item."""

    allow_newer = False
    _pointer_errors = MigrationPointerTests._pointer_errors

    def test_more_pointer_forms_the_gate_cannot_parse_fail(self):
        """SEC-T715-01: each of these forms used to pass unchecked."""
        for line in (
            "see v9.0.0.md for Cursor",
            "see the release-notes",
            "see RELEASE_NOTES.md",
            "see doc/releases",
            "see docs\\releases\\v9.0.0.md",
            'echo "see $REL_DOC"',
            'echo "see ${RELEASE_NOTES} for Cursor"',
            'echo "see $release_doc"',
            "see https://gitlab.com/emage/emage.code/-/wikis/Release-v9",
            "see https://example.org/wiki/Migration",
            "see gitlab.com/emage/emage.code/-/wikis/home",
            "see https://gitlab.com/emage/emage.code/-/releases/v9.0.0",
        ):
            with self.subTest(line=line):
                errors = self._pointer_errors("v9.0.0", CURSOR_ITEM_DOC, install=INSTALL_SH + line + "\n")
                self.assertEqual(len(errors), 1, errors)
                self.assertIn("scripts/install.sh:3 names a release document in a form the gate cannot check", errors[0])

    def test_lines_that_name_no_release_document_still_pass(self):
        for line in (
            'for e in "${DOCS_EXCLUDES[@]}"; do',
            'rel="$rel/x"; req_rel="$req_rel"',
            "the v8.x releases are the last that support it",
            "see AGENTS.md and docs/wiki/quick-start.md",
            "see M-9 of the v8.0.0 release notes and docs/releases/v8.0.0.md",
        ):
            with self.subTest(line=line):
                self.assertEqual(self.mod.unparsed_pointer_lines(line + "\n"), [])

    def test_a_release_notes_phrase_on_a_cursor_line_needs_the_cursor_item(self):
        """SEC-T715-02: the phrase form used to be checked for existence only."""
        install = "see the Cursor item in the v9.0.0 release notes\n"
        self.assertEqual(self.mod.install_sh_pointers(install), {"docs/releases/v9.0.0.md": True})
        broken = CURSOR_ITEM_DOC.replace("Cursor is no longer", "The platform is no longer")
        errors = self._pointer_errors("v9.0.0", broken, install=install)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("lacks its Cursor migration item", errors[0])
        self.assertEqual(self._pointer_errors("v9.0.0", CURSOR_ITEM_DOC, install=install), [])

    def test_no_prose_pointer_on_this_tree_sits_on_a_cursor_line(self):
        """T723 reworded install.sh so the v8.0.0 phrase is on a line without the word Cursor."""
        text = (repo_root() / "scripts" / "install.sh").read_text(encoding="utf-8")
        prose = [line for line in text.splitlines() if self.mod.PROSE_POINTER_RE.search(line)]
        self.assertTrue(prose)
        self.assertEqual([line for line in prose if self.mod.CURSOR_WORD_RE.search(line)], [])


class HtmlBlockAnchorTests(unittest.TestCase):
    """T731 (SEC-T715-03): an anchor inside a CommonMark raw HTML block does not count. T739: the parser decides."""

    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    def setUp(self):
        require_parser(self)

    def has_item(self, body: str) -> bool:
        return self.mod.has_cursor_migration_item(f"# Release v9.0.0\n\n## Migration Guide\n\n{body}\n\n## Changelog\n")

    def test_an_anchor_inside_an_html_block_does_not_count(self):
        for body in (
            "<details>\n**Migration Guide item M-3. Cursor is no longer supported.**\n</details>",
            "<div>\n### M-3. Cursor removed",
            "  <DIV class=\"x\">\n**Cursor removed.**",
            "<pre>\n### Cursor\n</pre>",
            "<script type=\"text/plain\">\n\n### Cursor\n\n</script>",
            "<?php\n### Cursor\n?>",
            "<!DOCTYPE note\n### Cursor\n>",
            "<![CDATA[\n### Cursor\n]]>",
            "<!-- x\n### Cursor\n-->",
            "<span class=\"note\">\n### M-3. Cursor removed",
            "<custom-tag data-x='1'/>\n**Cursor removed.**",
            "</section>\n**Cursor removed.**",
            # SEC-T731-01: a type 7 block may follow any block that is not a paragraph
            "***\n<span>\n**Migration Guide item M-3. Cursor removed.**",
            "Title\n=====\n<span>\n**Migration Guide item M-3. Cursor removed.**",
            "    indented code\n<span>\n**Migration Guide item M-3. Cursor removed.**",
        ):
            with self.subTest(body=body[:40]):
                self.assertFalse(self.has_item(body))

    def test_a_tag_line_after_a_line_that_is_no_paragraph_hides_the_anchor(self):
        """SEC-T731-01: these previous lines end the paragraph, so the tag line opens a type 7 block."""
        for previous in ("> ---", "> # h", "> ```", "*", "+", "1.", ">>>"):
            with self.subTest(previous=previous):
                self.assertFalse(self.has_item(f"{previous}\n<span>\n**M-3. Cursor removed.**"))
                self.assertFalse(self.has_item(f"{previous}\n<span>\n- a\n- **M-3. Cursor removed.**"))
                self.assertFalse(self.has_item(f"{previous}\n<span>\n### h\n**M-3. Cursor removed.**"))
                self.assertFalse(self.has_item(f"{previous}\n<span>\n### h\n### M-3. Cursor removed"))

    def test_a_table_row_is_a_paragraph_line_and_a_tag_line_after_it_is_live_html(self):
        """T739: the commonmark preset has no tables. '| a | b |' is a paragraph, and '<span>' cannot interrupt one.
        So the tag is inline HTML in that paragraph, and any such HTML gives False (SEC-T745-03)."""
        self.assertFalse(self.has_item("| a | b |\n<span>\n**M-3. Cursor removed.**"))  # one paragraph: no lead
        self.assertFalse(self.has_item("| a | b |\n<span>\n- a\n- **M-3. Cursor removed.**"))
        self.assertFalse(self.has_item("| a | b |\n<span>\n### h\n**M-3. Cursor removed.**"))
        self.assertFalse(self.has_item("| a | b |\n<span>\n### h\n### M-3. Cursor removed"))
        self.assertTrue(self.has_item("| a | b |\n- a\n- **M-3. Cursor removed.**"))
        self.assertTrue(self.has_item("| a | b |\n### M-3. Cursor removed"))

    def test_an_anchor_inside_a_multi_line_inline_construct_does_not_count(self):
        """SEC-T731-06: the reader sees no bold lead; the closing part is on the line after the anchor."""
        for body in (
            '[x]: /u "\n**M-3. Cursor removed.**\n"',
            '<a title="\n**M-3. Cursor removed.**\n">',
            "x <?\n**M-3. Cursor removed.**\n?>",
            "![\n**M-3. Cursor removed.**\n](u)",
            "x <?\n2. a\n3. **M-3. Cursor removed.**\n?>",
            "x <?\n    <!-- c -->\n**M-3. Cursor removed.**\n?>",
            "x <?  <!--\nc -->\n**M-3. Cursor removed.**\n?>",
            "x <?\n``` a ```\n**M-3. Cursor removed.**\n?>",
            *(f"x <?\n{char}\n**M-3. Cursor removed.**\n?>" for char in ("\v", "\f", "\x85", "\u2028")),
        ):
            with self.subTest(body=body[:30]):
                self.assertFalse(self.has_item(body))

    def test_a_lead_inside_a_paragraph_is_not_a_lead(self):
        """The line joins the paragraph, so the strong span does not open it (T731's false FAIL, now by the parser)."""
        for body in ("Some text\n<span>\n**M-3. Cursor removed.**", "Some text\n**M-3. Cursor removed.**"):
            with self.subTest(body=body[:30]):
                self.assertFalse(self.has_item(body))

    def test_a_heading_or_a_list_that_interrupts_a_paragraph_counts(self):
        """T739: batch G's deliberate false FAILs are gone: CommonMark renders these as a heading and a list."""
        for body in ("Some text\n### M-3. Cursor removed", "x\n- a\n- **M-3. Cursor removed.**"):
            with self.subTest(body=body[:30]):
                self.assertTrue(self.has_item(body))

    def test_an_anchor_outside_an_html_block_still_counts(self):
        for body in (
            "<!-- note -->\n### M-3. Cursor removed",
            "- a\n- **M-3. Cursor removed.**",
            "1. a\n2. **M-3. Cursor removed.**",
            "### h\n**M-3. Cursor removed.**",
            "```\n<div>\n```\n### M-3. Cursor removed",
        ):
            with self.subTest(body=body[:40]):
                self.assertTrue(self.has_item(body))

    def test_a_block_whose_end_overlaps_its_start_closes_on_the_start_line(self):
        """SEC-T731-09(a): CommonMark searches the whole start line; the gate stayed open and hid too much."""
        for opener, end in (("<!-->", "-->"), ("<!--->", "-->"), ("<?>", "?>")):
            with self.subTest(opener=opener):
                self.assertFalse(self.has_item(f'{opener}\n<a title="\n{end}\n**M-3. Cursor removed.**\n">'))
                # SEC-T739-03: a raw block that is not a comment stops the search, even one that closes at once.
                self.assertIs(self.has_item(f"{opener}\n### M-3. Cursor removed"), opener != "<?>")

    def test_other_html_block_ends_are_unchanged_by_the_whole_line_search(self):
        for body in ("<!-- x\n### Cursor\n-->", "<!--\n### Cursor\n-->", "<?php\n### Cursor\n?>"):
            with self.subTest(spans_lines=body[:20]):
                self.assertFalse(self.has_item(body))
        for body in (
            "<!-- x\n-->\n### M-3. Cursor removed",
            "<!-- note -->\n### M-3. Cursor removed",
        ):
            with self.subTest(closes=body[:20]):
                self.assertTrue(self.has_item(body))
        for body in (  # SEC-T739-03: these close too, and they are not comments, so nothing after them counts
            "<?php x ?>\n### M-3. Cursor removed",
            "<pre>code</pre>\n### M-3. Cursor removed",
            "<![CDATA[x]]>\n### M-3. Cursor removed",
            "<!DOCTYPE x>\n### M-3. Cursor removed",
        ):
            with self.subTest(raw=body[:20]):
                self.assertFalse(self.has_item(body))

    def test_a_non_blank_start_line_does_not_end_a_block_of_type_6_or_7(self):
        for line in ("<div>", "  <div>  ", "</div>", "<span>", "<custom-tag data-x='1'/>"):
            with self.subTest(line=line):
                self.assertFalse(self.has_item(f"{line}\n### M-3. Cursor removed"))

    def test_the_former_false_passes_are_refused(self):
        """CommonMark hides each anchor, and the hand-written rules counted it (T739 flipped these asserts)."""
        for name, body in (
            ("SEC-T731-09(b), fence", "- a\n  ```\nx\n  ```\n**M-3. Cursor removed.**"),
            ("SEC-T731-09(b), no fence", "- a\n  <!--\nx\n<? -->\n\n**M-3. Cursor removed.**\n?>"),
            ("SEC-T738-01, fence", "Some text\n<span>\n```\n\n**M-3. Cursor removed.**\n```"),
            ("SEC-T738-01, <?", "Some text\n<span>\n<?\n\n**M-3. Cursor removed.**\n?>"),
        ):
            with self.subTest(name):
                self.assertFalse(self.has_item(body))

    def test_only_commonmark_line_ends_end_a_line(self):
        """SEC-T731-02: str.splitlines() also split at these, which ended the block or made a line start."""
        for char in ("\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"):
            with self.subTest(char=hex(ord(char))):
                body = f"<details>\n{char}\n**Migration Guide item M-3. Cursor removed.**\n</details>"
                self.assertFalse(self.has_item(body))
                self.assertFalse(self.has_item(f"Some text{char}**Migration Guide item M-3. Cursor removed.**"))
        for end in ("\n", "\r\n", "\r"):
            with self.subTest(end=repr(end)):
                self.assertTrue(self.has_item(f"Some text{end}{end}**M-3. Cursor removed.**"))
                self.assertFalse(self.has_item(f"Some text{end}**M-3. Cursor removed.**"))
                self.assertTrue(self.has_item(f"<!-- x{end}-->{end}### M-3. Cursor removed"))
                self.assertFalse(self.has_item(f"<!-- x{end}### M-3. Cursor removed{end}-->"))

    def test_a_long_tag_line_does_not_slow_the_gate(self):
        import time
        start = time.monotonic()
        lines = ("<a" + " " * 60000 + "!", "<a" + " b=c" * 16000 + " !", "<a" + " b" * 30000 + "!",
                 "<a" + ' x="y"' * 10900 + "!")
        for line in lines:
            self.assertLessEqual(len(line), self.mod.MAX_LINE_CHARS)  # past the limit nothing is parsed (TD-T739-01)
            self.assertFalse(self.has_item(line))
        # Catches a hang, not a slow runner: this took 1.23 s under load in CI (pipeline 3031259271), about 0.2 s locally.
        self.assertLess(time.monotonic() - start, 5.0)

    def test_the_v9_document_keeps_its_cursor_item(self):
        text = (repo_root() / "docs" / "releases" / "v9.0.0.md").read_text(encoding="utf-8")
        self.assertTrue(self.mod.has_cursor_migration_item(text))


def _section(body: str) -> str:
    return f"# Release v9.0.0\n\n## Migration Guide\n\n{body}\n"


class ParserAnchorTests(unittest.TestCase):
    """T739 (plan-136): what the parser gives for each listed shape, on the section and on the anchor."""

    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    def setUp(self):
        require_parser(self)

    def _assert_all(self, wanted: bool, documents: dict[str, str]) -> None:
        for name, document in documents.items():
            with self.subTest(name):
                self.assertIs(self.mod.has_cursor_migration_item(document), wanted)

    def test_the_section_ends_at_the_next_top_level_heading_of_any_form(self):
        """SEC-T731-08, SEC-T738-03: the anchor is visible, in the wrong section."""
        self._assert_all(False, {
            "setext h2": _section("Next\n---\n\n### M-3. Cursor removed"),
            "setext h1": _section("Next\n===\n\n### M-3. Cursor removed"),
            "indented ATX": _section(" ## Next\n\n### M-3. Cursor removed"),
            "tab after the marks": _section("##\tNext\n\n### M-3. Cursor removed"),
            "level 1": _section("# Next\n\n### M-3. Cursor removed"),
            "x <!--> then a section": _section("x <!-->\n## Other\n-->\n\n### M-3. Cursor removed"),
            "x <!-- then a section": _section("x <!--\n## Other\n-->\n\n### M-3. Cursor removed"),
            "x <!---> then a section": _section("x <!--->\n## Other\n-->\n\n### M-3. Cursor removed"),
            "x <!--> then a section, lead": _section("x <!-->\n## Other\n-->\n\n**M-3. Cursor removed.**"),
            "x <!-- then a section, lead": _section("x <!--\n## Other\n-->\n\n**M-3. Cursor removed.**"),
        })

    def test_a_nested_heading_neither_opens_nor_ends_the_section(self):
        self._assert_all(True, {
            "in a blockquote": _section("> ## Next\n\n### M-3. Cursor removed"),
            "in a list": _section("- ## Next\n\n### M-3. Cursor removed"),
            "in a fence": _section("```\n## Next\n```\n\n### M-3. Cursor removed"),
            "in a comment": _section("<!--\n## Next\n-->\n\n### M-3. Cursor removed"),
            "level 3": _section("### Next\n\n### M-3. Cursor removed"),
        })
        self._assert_all(False, {
            "open in a blockquote": "> ## Migration Guide\n\n### M-3. Cursor removed\n",
            "open in a list": "- ## Migration Guide\n\n### M-3. Cursor removed\n",
            "open in a fence": "```\n## Migration Guide\n```\n\n### M-3. Cursor removed\n",
        })

    def test_only_the_first_exact_level_two_heading_is_the_section(self):
        self._assert_all(True, {
            "setext": "Migration Guide\n---\n\n### M-3. Cursor removed\n",
            "closing marks": "## Migration Guide ##\n\n### M-3. Cursor removed\n",
            "inline comment": "## Migration Guide <!-- x -->\n\n### M-3. Cursor removed\n",
            "a later section after the anchor": _section("### M-3. Cursor removed\n\n## Next\n\nText."),
        })
        self._assert_all(False, {
            "a second section": "## Migration Guide\n\nNone.\n\n## Migration Guide\n\n### M-3. Cursor removed\n",
            "level 1": "# Migration Guide\n\n### M-3. Cursor removed\n",
            "level 3": "### Migration Guide\n\n### M-3. Cursor removed\n",
            "more text": "## Migration Guide notes\n\n### M-3. Cursor removed\n",
            "another case": "## migration guide\n\n### M-3. Cursor removed\n",
            "image alt": "## ![Migration Guide](u)\n\n### M-3. Cursor removed\n",
            "before the section": "### M-3. Cursor removed\n\n## Migration Guide\n\nNone.\n",
            "no section": "### M-3. Cursor removed\n",
        })

    def test_an_anchor_is_a_top_level_heading_or_a_lead_with_only_list_containers(self):
        self._assert_all(True, {
            "heading": _section("### M-3. Cursor removed"),
            "level 6": _section("###### M-3. Cursor removed"),
            "lead": _section("**M-3. Cursor removed.**"),
            "lead and more": _section("**M-3. Cursor removed.** Do this."),
            "bullet": _section("- **M-3. Cursor removed.**"),
            "tight list, second item": _section("- a\n- **M-3. Cursor removed.**"),
            "ordered": _section("1. **M-3. Cursor removed.**"),
            "nested lists": _section("- a\n  1. **M-3. Cursor removed.**"),
            "second paragraph of an item": _section("- a\n\n  **M-3. Cursor removed.**"),
        })
        self._assert_all(False, {
            "blockquote lead": _section("> **M-3. Cursor removed.**"),
            "blockquote heading": _section("> ### M-3. Cursor removed"),
            "list in a blockquote": _section("> - **M-3. Cursor removed.**"),
            "blockquote in a list": _section("- > **M-3. Cursor removed.**"),
            "heading in a list": _section("- ### M-3. Cursor removed"),
            "__bold__": _section("__M-3. Cursor removed.__"),
            "*em*": _section("*M-3. Cursor removed.*"),
            "plain": _section("Cursor removed."),
            "another case": _section("### M-3. cursor removed"),
            "part of a word": _section("### M-3. Cursors removed"),
        })

    def test_only_the_text_inside_the_opening_span_counts(self):
        self._assert_all(True, {
            "nested em": _section("**M-3. *Cursor* removed.**"),
            "nested link": _section("**M-3. [Cursor](u) removed.**"),
            "nested code": _section("**M-3. `Cursor` removed.**"),
            "nested strong, name after it": _section("**a **b** Cursor**"),
            "soft break": _section("**M-3.\nCursor removed.**"),
            "hard break": _section("**M-3.  \nCursor removed.**"),
            "entity": _section("**&#67;ursor removed.**"),
        })
        self._assert_all(False, {
            "name after the span": _section("**M-3.** Cursor removed."),
            "name after a nested span": _section("**a **b** c** Cursor"),
            "span not first": _section("M-3. **Cursor removed.**"),
            "escaped": _section("\\*\\*Cursor removed.\\*\\*"),
            "entity space first": _section("&#32;**Cursor removed.**"),
            "unclosed": _section("**Cursor removed."),
            "an inline tag first": _section("<span></span>**Cursor removed.**"),
            "broken word": _section("**Curs\nor removed.**"),
        })

    def test_image_alt_text_and_inline_html_never_count(self):
        self._assert_all(False, {
            "alt in a lead": _section("**![Cursor](u)**"),
            "alt as a paragraph": _section("![**Cursor**](u)"),
            "alt in a heading": _section("### ![Cursor](u)"),
            "comment in a lead": _section("**M-3 <!-- Cursor -->**"),
            "comment in a heading": _section("### M-3 <!-- Cursor -->"),
            "attribute in a heading": _section('### <span title="Cursor">x</span>'),
        })
        self.assertTrue(self.mod.has_cursor_migration_item(_section("### ![x](u) Cursor <!-- y -->")))

    def test_a_real_anchor_after_a_block_that_closes_on_its_start_line_counts(self):
        """The review's <!--> and <?> shapes (SEC-T731-09(a)): the true results stay, and the hidden one stays hidden."""
        self._assert_all(True, {
            "<!-->": _section("<!-->\n### M-3. Cursor removed"),
            "<!--> and a lead": _section("<!-->\n\n**M-3. Cursor removed.**"),
            "SEC-T738-03's false FAIL": _section("x <!-->\n\n### M-3. Cursor removed\n\n-->"),
            "the same with <!--->": _section("x <!--->\n\n### M-3. Cursor removed\n\n-->"),
            "the same in a list item": _section("- x <!-->\n\n### M-3. Cursor removed\n\n-->"),
            "the same in a blockquote": _section("> x <!-->\n\n### M-3. Cursor removed\n\n-->"),
        })
        self._assert_all(False, {
            "<!-->, hidden": _section('<!-->\n<a title="\n-->\n**M-3. Cursor removed.**\n">'),
            "<?>, hidden": _section('<?>\n<a title="\n?>\n**M-3. Cursor removed.**\n">'),
            "<?>, SEC-T739-03": _section("<?>\n### M-3. Cursor removed"),
            "<?> and a lead, SEC-T739-03": _section("<?>\n\n**M-3. Cursor removed.**"),
        })

    def test_an_anchor_holding_inline_html_does_not_count(self):
        """SEC-T739-02. Both sides of the word, and a tag inside a link, which is in the same flat token list."""
        self._assert_all(False, {
            "the finding, a lead": _section("**<span hidden>Cursor</span>**"),
            "the finding, a heading": _section('### <span style="display:none">Cursor</span>'),
            "in a list": _section("- **<span hidden>Cursor</span>**"),
            "tag after the word": _section("**Cursor <span hidden>x</span>**"),
            "tag before the word": _section("**<span hidden>x</span> Cursor**"),
            "a closing tag": _section("### Cursor </span>"),
            "opened inside, closed outside": _section("**<span hidden>Cursor**</span>"),
            "in a link": _section("**[<span hidden>Cursor</span>](u)**"),
            "nested strong": _section("**a **<b>**b** Cursor**"),
            "a void tag": _section("**<br>Cursor**"),
            "a processing instruction": _section("**<?x y?> Cursor**"),
            "a declaration": _section("**<!X y> Cursor**"),
            "a CDATA section": _section("**<![CDATA[x]]> Cursor**"),
            "a comment an HTML parser ends early": _section("**Cursor <!-- x --!> <b> y -->**"),
        })

    def test_what_is_not_inline_html_stays_allowed(self):
        self._assert_all(True, {
            "a comment before the word": _section("**<!-- x --> Cursor**"),
            "a comment in a heading": _section("### Cursor <!-- y -->"),
            "a code span in a lead": _section("**`<span hidden>` Cursor**"),
            "a code span in a heading": _section("### `<br>` Cursor"),
            "a code span holding the word": _section("**`Cursor`**"),
            "alt text with a tag": _section("**![<span>x</span>](u) Cursor**"),
            "alt text with a tag, heading": _section("### ![<b>x</b>](u) Cursor"),
            "a link": _section("**[Cursor](u)**"),
            "a link title with a tag": _section('**[x](u "<span hidden>") Cursor**'),
            "an autolink": _section("**<https://example.com> Cursor**"),
            "an escaped tag": _section("**\\<span hidden> Cursor**"),
            "an entity": _section("**&lt;span hidden&gt; Cursor**"),
        })

    def test_an_anchor_after_a_raw_html_block_does_not_count(self):
        """SEC-T739-03, fail closed: no tag balancing, so a block that closes itself stops the search as well."""
        self._assert_all(False, {
            "the finding": _section("<div hidden>\n\n### M-3. Cursor removed"),
            "details": _section("<details>\n\n**M-3. Cursor removed.**"),
            "closed": _section("<details>\n<summary>x</summary>\n</details>\n\n**M-3. Cursor removed.**"),
            "a closing tag": _section("</details>\n\n### M-3. Cursor removed"),
            "a comment first": _section("<!-- x -->\n<div hidden>\n\n### M-3. Cursor removed"),
            "a tag after a comment": _section("<!-- x --> <div hidden>\n\n### M-3. Cursor removed"),
            "a tag after the short comment": _section("<!--> <div hidden>\n\n### M-3. Cursor removed"),
            "a tag in a short comment": _section("<!--><div hidden>-->\n\n### M-3. Cursor removed"),
            "a tag after --!>": _section("<!-- x --!> <div hidden> -->\n\n### M-3. Cursor removed"),
            "in a blockquote": _section("> <div hidden>\n\n### M-3. Cursor removed"),
            "in a list": _section("- <div hidden>\n\n**M-3. Cursor removed.**"),
        })

    def test_a_comment_or_code_or_a_later_block_does_not_trip_the_raw_block_rule(self):
        self._assert_all(True, {
            "a comment": _section("<!-- x -->\n\n### M-3. Cursor removed"),
            "over lines": _section("<!-- x\ny\n-->\n\n**M-3. Cursor removed.**"),
            "two on a line": _section("<!-- a --><!-- b -->\n\n### M-3. Cursor removed"),
            "empty": _section("<!---->\n\n### M-3. Cursor removed"),
            "short": _section("<!-->\n\n### M-3. Cursor removed"),
            "short, a dash more": _section("<!--->\n\n### M-3. Cursor removed"),
            "in a fence": _section("```\n<div hidden>\n```\n\n### M-3. Cursor removed"),
            "indented code": _section("    <div hidden>\n\n### M-3. Cursor removed"),
            "a code span": _section("`<div hidden>`\n\n### M-3. Cursor removed"),
        })

    def test_holds_only_comments(self):
        for html in ("", " \n", "<!-- x -->", "<!---->", "<!-->", "<!--->", "<!-- a --> <!-- b -->\n", "<!-- <!-- -->"):
            with self.subTest(html):
                self.assertTrue(self.mod.holds_only_comments(html))
        for html in ("<b>", "x", "<!-- x", "<!-- x --> y", "y <!-- x -->", "<!-- x --!>", "<!-- x --!> y -->",
                     "<!-->x-->", "<!--->x-->", "<!-- x --><b>", "<?x?>", "<!X y>", "<![CDATA[x]]>"):
            with self.subTest(html):
                self.assertFalse(self.mod.holds_only_comments(html))

    def test_a_long_comment_does_not_slow_the_check(self):
        import time
        start = time.monotonic()
        self.assertTrue(self.mod.holds_only_comments("<!--" + "-" * 65000 + " -->"))
        self.assertFalse(self.mod.holds_only_comments("<!--" + "- " * 32000))
        self.assertFalse(self.mod.holds_only_comments("<!-- -->" * 8000 + "<b>"))
        self.assertLess(time.monotonic() - start, 5.0)  # catches a hang, not a slow runner

    def test_live_html_anywhere_before_the_anchor_ends_the_search(self):
        """The orchestrator's ruling on T743: one rule from the start of the document, not a list of dangerous places."""
        anchor = "### M-3. Cursor removed"
        self._assert_all(False, {
            "a paragraph in the section": _section(f"text <div hidden>\n\n{anchor}"),
            "a raw block above the section": f"<div hidden>\n\n{_section(anchor)}",
            "the section's own title": f"# R\n\n## <span hidden>Migration Guide</span>\n\n{anchor}\n",
            "a tag after the title": f"# R\n\n## Migration Guide <span>x</span>\n\n{anchor}\n",
            "a paragraph above the section": f"text <div hidden>\n\n{_section(anchor)}",
            "a list item above the section": f"- text <div hidden>\n\n{_section(anchor)}",
            "a blockquote above the section": f"> text <div hidden>\n\n{_section(anchor)}",
            "a raw block in a list above": f"- <div hidden>\n\n{_section(anchor)}",
            "the level 1 heading above": f"# <b>R</b>\n\n## Migration Guide\n\n{anchor}\n",
            "a level 2 heading above": f"# R\n\n## <b>Other</b>\n\n## Migration Guide\n\n{anchor}\n",
            "a level 3 heading above": f"### <b>x</b>\n\n{_section(anchor)}",
            "a list item in the section": _section(f"- text <b>x</b>\n\n{anchor}"),
            "a blockquote in the section": _section(f"> text <b>x</b>\n\n{anchor}"),
            "a closed tag in the section": _section(f"Text with <span>inline</span> HTML.\n\n{anchor}"),
            "before a lead": _section("text <b>x</b>\n\n**M-3. Cursor removed.**"),
        })

    def test_html_after_the_anchor_gives_false(self):
        """SEC-T745-03: '<style>h3{display:none}</style>' after the anchor hides it, so where the HTML lies does not matter."""
        anchor = "### M-3. Cursor removed"
        self._assert_all(False, {
            "the finding": _section(f"{anchor}\n\n<style>h3{{display:none}}</style>"),
            "a block after": _section(f"{anchor}\n\n<div hidden>"),
            "inline after": _section(f"{anchor}\n\ntext <div hidden>"),
            "in the lead's paragraph, after its span": _section("**M-3. Cursor removed.** <div hidden>"),
            "a tag after the span": _section("**Cursor** <span>x</span>"),
            "after the section": f"{_section(anchor)}\n## Other\n\n<div hidden>\n",
        })

    def test_only_comments_or_not_html_stays_true(self):
        anchor = "### M-3. Cursor removed"
        self._assert_all(True, {
            "a comment in the title": f"# R\n\n## Migration Guide <!-- x -->\n\n{anchor}\n",
            "a comment block above": f"<!-- x -->\n\n{_section(anchor)}",
            "a comment inline above": f"text <!-- x -->\n\n{_section(anchor)}",
            "a comment inline in a list above": f"- text <!-- x -->\n\n{_section(anchor)}",
            "a code span above": f"`<div hidden>`\n\n{_section(anchor)}",
            "a fence above": f"```\n<div hidden>\n```\n\n{_section(anchor)}",
            "alt text above": f"![<div hidden>](u)\n\n{_section(anchor)}",
            "an autolink above": f"<https://example.com>\n\n{_section(anchor)}",
        })

    def test_an_anchor_above_the_section_does_not_count(self):
        """Control: an anchor only counts inside the section."""
        self.assertFalse(self.mod.has_cursor_migration_item("### M-3. Cursor removed\n\n" + _section("No item.")))
        self.assertFalse(self.mod.has_cursor_migration_item("**M-3. Cursor removed.**\n\n" + _section("No item.")))
        self.assertFalse(self.mod.has_cursor_migration_item("# R\n\nNo section, **Cursor**.\n\n### Cursor\n"))

    def test_nesting_past_the_limit_fails_closed(self):
        """SEC-T739-09. The word '20' in --help is this limit; a parser release that changes it fails here."""
        self.assertEqual(self.mod.MarkdownIt("commonmark").options.maxNesting, 20)
        self._assert_all(False, {"a lead": _section("- " * 25 + "**M-3. Cursor removed.**"),
                                 "a heading": _section("- " * 25 + "### M-3. Cursor removed"),
                                 "a blockquote": _section("> " * 25 + "**M-3. Cursor removed.**")})
        self.assertTrue(self.mod.has_cursor_migration_item(_section("- " * 9 + "**M-3. Cursor removed.**")))
        self.assertFalse(self.mod.has_cursor_migration_item(_section("- " * 10 + "**M-3. Cursor removed.**")))
        # The parser skips the rest of the document there, so an anchor after it is gone too. A nest above the limit
        # fails closed; one below it hides nothing.
        self.assertTrue(self.mod.has_cursor_migration_item(_section("- " * 9 + "x\n\n### M-3. Cursor removed")))
        self.assertFalse(self.mod.has_cursor_migration_item(_section("- " * 10 + "x\n\n### M-3. Cursor removed")))

    def test_an_anchor_in_a_reference_definition_title_does_not_count(self):
        """SEC-T739-09: a definition renders nothing."""
        self._assert_all(False, {"a lead": _section('[x]: /u "**Cursor**"'), "a heading": _section('[x]: /u "### Cursor"'),
                                 "on the next line": _section('[x]: /u\n"**Cursor**"')})

    def test_lazy_continuation(self):
        """SEC-T739-09: a lazy line joins the paragraph above it, so it opens nothing, and a span may run through it."""
        self._assert_all(False, {"a blockquote": _section("> text\n**M-3. Cursor removed.**"),
                                 "a list item": _section("- text\n**M-3. Cursor removed.**"),
                                 "a span lazily out of a blockquote": _section("> **M-3.\nCursor removed.**")})
        self.assertTrue(self.mod.has_cursor_migration_item(_section("- **M-3.\nCursor removed.**")))

    def test_the_real_v9_document(self):
        text = (repo_root() / "docs" / "releases" / "v9.0.0.md").read_text(encoding="utf-8")
        self.assertTrue(self.mod.has_cursor_migration_item(text))


class ParserMissingTests(unittest.TestCase):
    """T739: without the parser the gate exits 1 with one clear error, on every run. There is no fallback and no skip."""

    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    def _main_without_parser(self, root: Path) -> tuple[int, str]:
        out = io.StringIO()
        with mock.patch.object(self.mod, "MarkdownIt", None), mock.patch.object(self.mod, "ROOT", root), \
                mock.patch.object(sys, "argv", ["verify-release-docs.py", "--tag", "v9.0.0"]), \
                contextlib.redirect_stdout(out):
            return self.mod.main(), out.getvalue()

    def _assert_only_the_parser_error(self, code: int, output: str) -> None:
        self.assertEqual(code, 1, output)
        self.assertEqual(_error_lines(output), [f"release-docs-verify: {self.mod.PARSER_MISSING}"])
        self.assertIn("markdown-it-py", output)
        self.assertIn(self.mod.PARSER_INSTALL_COMMAND, output)
        self.assertNotIn("Traceback", output)

    def test_a_tree_with_no_cursor_pointer_still_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / "scripts" / "install.sh").write_text("#!/bin/sh\necho hello\n", encoding="utf-8")
            self._assert_only_the_parser_error(*self._main_without_parser(root))

    def test_a_tree_with_a_cursor_pointer_fails_the_same_way(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / "scripts" / "install.sh").write_text(INSTALL_SH, encoding="utf-8")
            self._assert_only_the_parser_error(*self._main_without_parser(root))

    def test_this_tree_fails_the_same_way(self):
        self._assert_only_the_parser_error(*self._main_without_parser(repo_root()))

    def test_a_real_process_without_the_module_exits_1_with_no_traceback(self):
        """The import itself fails here (sys.modules[name] = None), so this also proves the guarded import."""
        code = (
            "import runpy, sys\n"
            "sys.modules['markdown_it'] = None\n"
            "sys.argv = ['verify-release-docs.py', '--tag', 'v9.0.0']\n"
            f"runpy.run_path({str(repo_root() / 'scripts' / 'verify-release-docs.py')!r}, run_name='__main__')\n"
        )
        run = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertNotIn("Traceback", run.stdout + run.stderr)
        self.assertEqual(_error_lines(run.stdout), [f"release-docs-verify: {self.mod.PARSER_MISSING}"])

    def test_the_help_still_prints_without_the_module(self):
        code = (
            "import runpy, sys\n"
            "sys.modules['markdown_it'] = None\n"
            "sys.argv = ['verify-release-docs.py', '--help']\n"
            f"runpy.run_path({str(repo_root() / 'scripts' / 'verify-release-docs.py')!r}, run_name='__main__')\n"
        )
        run = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60, check=False)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("markdown-it-py", run.stdout)


class HelpTextTests(unittest.TestCase):
    """T739 (SEC-T738-04): --help describes the parser, drops the blank-line rule and says what stays open."""

    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    def _collapsed_help(self) -> str:
        return " ".join(self.mod.MIGRATION_POINTER_HELP.split())

    def test_the_help_states_what_stays_open(self):
        text = self._collapsed_help()
        for phrase in ("markdown-it-py", "GitLab's renderer may differ", "(unverified, SEC-T716-03)",
                       "What stays open.", "do not defend against a crafted script",
                       "they catch an omission on one line"):
            with self.subTest(phrase):
                self.assertIn(phrase, text)

    def test_the_help_states_each_rule_of_batch_s(self):
        text = self._collapsed_help()
        for phrase in (
            "(SEC-T745-03, SEC-T739-02, SEC-T739-03)", "the gate does not balance tags, so it refuses rather than models",
            "may hold no HTML other than comments, anywhere", "before or after an anchor", "'<details>'",
            "'text <div hidden>'", "'<style>'", "at any depth", "even if the tag closes itself",
            "<your-project> outside code counts too: put it in a code span", "in six cases, in this order",
            "If it reaches the nesting limit", "so no HTML, anchor or verdict there has tokens",
            "(SEC-T745-01)", "longer than 131072 characters", "the line its block starts on",
            "markdown-it-py 4.2.0", "unclosed '<?' repeated in one paragraph", "took 48 s", "a measurement, not a bound",
            "An anchor that holds a tag does not count", "A comment is allowed",
            "a tag in a code span is code, not HTML", "an image's alt text",
            "(SEC-T739-09)", "20 nested levels (maxNesting)", "a list item counts as two",
            "skips the rest of the document", "which fails closed",
            "(SEC-T739-04)", "'---', '+++' or ';;;'", "front matter", "in the Release description too (unverified)",
            "(TD-T739-01)", "longer than 65536 characters", "no content", "before any parsing",
            "(SEC-T738-02)", "must hold no CR, CRLF included", "names the line",
            "(SEC-T741-07)", "checked for existence only", "the gate does not read it",
        ):
            with self.subTest(phrase):
                self.assertIn(phrase, text)

    def test_the_limit_in_the_help_is_the_limit_in_the_code(self):
        self.assertIn(f"longer than {self.mod.MAX_LINE_CHARS} characters", self._collapsed_help())

    def test_the_old_claims_are_gone(self):
        text = self._collapsed_help()
        for phrase in ("are ignored", "the line before it is blank", "at the start of a line", "up to the next '## '",
                       "(SEC-T738-04)", "counts because CommonMark parses it as live", "inline HTML never count",
                       "are not modelled", "Raw HTML above the section", "inline HTML in an earlier paragraph"):
            with self.subTest(phrase):
                self.assertNotIn(phrase, text)


class LineBreakCharacterTests(_MainRunner):
    """T731 (SEC-T731-02 follow-up), T738 (SEC-T731-07): a checked file holding one of these line separators fails."""

    CHARS = ("\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029")

    def _errors(self, relative: str, text: str) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / relative).parent.mkdir(parents=True, exist_ok=True)
            (root / relative).write_text(text, encoding="utf-8")
            errors: list[str] = []
            with mock.patch.object(self.mod, "ROOT", root):
                self.mod.check_line_breaks(
                    [*self.mod.MARKER_FILES, Path("docs/releases/v9.0.0.md"), self.mod.INSTALL_SH], errors
                )
            return errors

    def _main_on_crafted_tree(self, install: str) -> tuple[int, str]:
        """main() in its real call order: this tree's required files, ``install``, and a v9.0.0 document with no Cursor item.

        The links, the markers and the version consistency check are patched out; they read the rest of the tree.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for relative in self.mod.REQUIRED_FILES:
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                (root / relative).write_bytes((repo_root() / relative).read_bytes())
            (root / self.mod.INSTALL_SH).write_text(install, encoding="utf-8", newline="")
            (root / "docs/releases/v9.0.0.md").write_text(
                f"Latest release: v9.0.0\n\n## Install\n\n## Highlights\n\n## Migration Guide\n\nNo item.\n\n{GOOD}",
                encoding="utf-8",
            )
            with mock.patch.object(self.mod, "ROOT", root), mock.patch.object(self.mod, "check_links"), \
                    mock.patch.object(self.mod, "check_markers"):
                return self._run_main("v9.0.0")

    def test_each_character_in_the_release_document_fails(self):
        for char in self.CHARS:
            with self.subTest(char=hex(ord(char))):
                text = f"# R\r\n\n## RELEASE VERDICT\r- **Status**: PASS{char}- **Status**: pending\n{char}\n"
                errors = self._errors("docs/releases/v9.0.0.md", text)
                self.assertEqual(errors, [
                    f"docs/releases/v9.0.0.md:4 holds U+{ord(char):04X}, which str.splitlines() treats as a line end "
                    "and neither Markdown nor a shell does; remove it (SEC-T731-02, SEC-T731-07)"
                ])
                self.assertNotIn(char, errors[0])

    def test_a_marker_file_with_the_character_fails(self):
        errors = self._errors("docs/wiki/home.md", "# Home\n\nLatest release: v9.0.0\u2028\n")
        self.assertEqual(len(errors), 1, errors)
        self.assertTrue(errors[0].startswith("docs/wiki/home.md:3 holds U+2028"), errors[0])

    def test_an_install_sh_with_the_character_fails(self):
        for char in self.CHARS:
            with self.subTest(char=hex(ord(char))):
                errors = self._errors("scripts/install.sh", f"#!/bin/sh\necho 'a{char}b'\n")
                self.assertEqual(len(errors), 1, errors)
                self.assertTrue(errors[0].startswith(f"scripts/install.sh:2 holds U+{ord(char):04X}, "), errors[0])
                self.assertIn("a shell", errors[0])
                self.assertNotIn(char, errors[0])

    def test_main_refuses_a_pointer_split_from_cursor_in_install_sh(self):
        """SEC-T731-07: the split pointer passes check_migration_pointers, so check_line_breaks must refuse it."""
        for char in self.CHARS:
            with self.subTest(char=hex(ord(char))):
                code, output = self._main_on_crafted_tree(f"#!/bin/sh\necho 'docs/releases/v9.0.0.md{char}Cursor'\n")
                self.assertEqual(code, 1, output)
                self.assertNotIn("lacks its Cursor migration item", output)
                self.assertIn(f"scripts/install.sh:2 holds U+{ord(char):04X}, ", output)
                self.assertNotIn(char, output)

    def test_the_crafted_tree_fails_only_for_the_reason_under_test(self):
        """Controls for the test above: the same pointer on one plain line needs the item; without Cursor it passes."""
        code, output = self._main_on_crafted_tree("#!/bin/sh\necho 'docs/releases/v9.0.0.md Cursor'\n")
        self.assertEqual(code, 1, output)
        self.assertIn("docs/releases/v9.0.0.md lacks its Cursor migration item", output)
        code, output = self._main_on_crafted_tree("#!/bin/sh\necho 'docs/releases/v9.0.0.md'\n")
        self.assertEqual(code, 0, output)

    def test_the_install_sh_of_this_tree_holds_none(self):
        errors: list[str] = []
        self.mod.check_line_breaks([self.mod.INSTALL_SH], errors)
        self.assertEqual(errors, [])

    def test_clean_documents_pass(self):
        self.assertEqual(self._errors("README.md", "# R\r\n\tok\n"), [])
        errors: list[str] = []
        self.mod.check_line_breaks([*self.mod.MARKER_FILES, Path("docs/releases/v9.0.0.md")], errors)
        self.assertEqual(errors, [])

    def test_main_checks_the_release_document_the_marker_files_and_install_sh(self):
        with mock.patch.object(self.mod, "check_line_breaks") as check:
            code, output = _run_past_release_without_markers(self, "v8.0.0")
        self.assertEqual(code, 0, output)
        check.assert_called_once()
        self.assertEqual(
            check.call_args.args[0], [*self.mod.MARKER_FILES, Path("docs/releases/v8.0.0.md"), self.mod.INSTALL_SH]
        )


RELEASE_DOC = (
    b"Latest release: v9.0.0\n\n## Install\n\n## Highlights\n\n## Migration Guide\n\n### M-3. Cursor removed\n\n"
    + GOOD.encode("utf-8")
)
# SEC-T739-01: the invalid byte is dropped, so the comment closes on its first line and the anchor below it counts.
# A renderer that replaces the byte keeps the comment open down to the last line, and the anchor is hidden.
HIDDEN_ANCHOR_DOC = RELEASE_DOC.replace(
    b"### M-3. Cursor removed\n", b"<!-- x --\xff>\n\n### M-3. Cursor removed\n\n-->\n"
)


def _refusal(relative: object, offset: int) -> str:
    return (f"{relative} is not valid UTF-8: the first invalid byte is at file offset {offset} (from 0); "
            "the gate refuses this file, fix its encoding (SEC-T739-01)")


class StrictReadTests(_MainRunner):
    """T741 (SEC-T739-01): a file the gate reads that is not valid UTF-8 ends the run with exit 1, and that is all."""

    TAG = "v9.0.0"
    DOC = Path("docs/releases/v9.0.0.md")
    MARKER_LINE = b"\nLatest release: v9.0.0\n"

    def _tree(self, root: Path, overrides: dict[object, bytes]) -> None:
        """This tree's required files with a v9.0.0 marker, a Cursor pointer in install.sh, its document, overrides."""
        files: dict[object, bytes] = {
            relative: (repo_root() / relative).read_bytes() for relative in self.mod.REQUIRED_FILES
        }
        for relative in self.mod.MARKER_FILES:
            files[relative] += self.MARKER_LINE
        files[self.mod.INSTALL_SH] = b"#!/bin/sh\necho 'see the Cursor item in docs/releases/v9.0.0.md'\n"
        files[self.DOC] = RELEASE_DOC
        files.update(overrides)
        for relative, raw in files.items():
            (root / relative).parent.mkdir(parents=True, exist_ok=True)
            (root / relative).write_bytes(raw)

    def _main(self, overrides: dict[object, bytes]) -> tuple[int, str]:
        """main() on a crafted tree. Its links are patched out, because they point into the rest of this tree."""
        with tempfile.TemporaryDirectory() as tmp:
            self._tree(Path(tmp), overrides)
            with mock.patch.object(self.mod, "ROOT", Path(tmp)), mock.patch.object(self.mod, "check_links"):
                return self._run_main(self.TAG)

    def _assert_refused(self, overrides: dict[object, bytes], relative: object, offset: int) -> None:
        code, output = self._main(overrides)
        self.assertEqual(code, 1, output)
        self.assertEqual(_error_lines(output), [f"release-docs-verify: {_refusal(relative, offset)}"])
        self.assertNotIn("Traceback", output)

    def _spoiled(self, relative: object) -> tuple[bytes, int]:
        """The bytes of a required file that passes every check if the invalid byte is dropped, and that byte's offset."""
        raw = (repo_root() / relative).read_bytes() + self.MARKER_LINE
        return raw + b"\xff", len(raw)

    def test_the_crafted_tree_passes_without_an_invalid_byte(self):
        code, output = self._main({})
        self.assertEqual((code, _error_lines(output)[0]), (0, "release-docs-verify: all documentation checks passed"))

    def test_the_hidden_comment_shape_is_refused(self):
        offset = HIDDEN_ANCHOR_DOC.index(b"\xff")
        self._assert_refused({self.DOC: HIDDEN_ANCHOR_DOC}, self.DOC, offset)

    def test_the_hidden_comment_shape_is_the_finding(self):
        """Control: the two decodings of this fixture really do disagree on the anchor."""
        require_parser(self)
        self.assertTrue(self.mod.has_cursor_migration_item(HIDDEN_ANCHOR_DOC.decode("utf-8", "ignore")))
        self.assertFalse(self.mod.has_cursor_migration_item(HIDDEN_ANCHOR_DOC.decode("utf-8", "replace")))

    def test_invalid_bytes_in_install_sh_are_refused(self):
        raw = b"#!/bin/sh\necho 'see the Cursor item in docs/releases/v9.0.0.md'\n# \xff\n"
        self._assert_refused({self.mod.INSTALL_SH: raw}, self.mod.INSTALL_SH, raw.index(b"\xff"))

    def test_invalid_bytes_in_a_marker_file_are_refused(self):
        relative = Path("docs/wiki/home.md")
        raw, offset = self._spoiled(relative)
        self._assert_refused({relative: raw}, relative, offset)

    def test_invalid_bytes_in_a_document_install_sh_points_to_are_refused(self):
        older = Path("docs/releases/v8.0.0.md")
        raw = b"## Migration Guide\n\n### Cursor removed\n\xff\n"
        self._assert_refused(
            {self.mod.INSTALL_SH: f"echo 'the Cursor item in {older.as_posix()}'\n".encode(), older: raw},
            older, raw.index(b"\xff"),
        )

    def test_invalid_bytes_in_a_file_read_only_for_its_sections_are_refused(self):
        for relative in (Path("CONTRIBUTING.md"), Path("docs/wiki/quick-start.md"), Path("implementation/README.md")):
            with self.subTest(str(relative)):
                raw, offset = self._spoiled(relative)
                self._assert_refused({relative: raw}, relative, offset)

    def test_each_read_of_the_gate_refuses_on_its_own(self):
        """main() reads most files several times and the first read hides the others, so each call is taken alone."""
        template, section = Path("docs/releases/_template.md"), Path("implementation/README.md")
        home, install = Path("docs/wiki/home.md"), self.mod.INSTALL_SH
        reads = {
            "check_links": (template, lambda root, errors: self.mod.check_links(root / template, errors)),
            "check_markers": (home, lambda root, errors: self.mod.check_markers("Latest release: v9.0.0", errors)),
            "check_section_requirements": (section, lambda root, errors: self.mod.check_section_requirements(errors)),
            "check_line_breaks": (self.DOC, lambda root, errors: self.mod.check_line_breaks([self.DOC], errors)),
            "check_release_brief": (
                self.DOC, lambda root, errors: self.mod.check_release_brief(self.TAG, self.DOC, errors)
            ),
            "install.sh": (install, lambda root, errors: self.mod.check_migration_pointers(self.TAG, errors, False)),
            "pointed document": (
                self.DOC, lambda root, errors: self.mod.check_migration_pointers(self.TAG, errors, False)
            ),
        }
        for name, (relative, call) in reads.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                raw = b"Latest release: v9.0.0 \xff\n"
                self._tree(Path(tmp), {relative: raw})
                with mock.patch.object(self.mod, "ROOT", Path(tmp)), \
                        self.assertRaises(self.mod.NotUtf8Error) as refused:
                    call(Path(tmp), [])
                self.assertEqual(str(refused.exception), _refusal(relative, raw.index(b"\xff")))

    def test_the_offset_past_the_first_decoding_chunk_is_exact(self):
        """A byte offset in the file: the padding is two bytes a character, so a character count is off by half."""
        for size in (8192, 8193, 70000):
            with self.subTest(size):
                raw = RELEASE_DOC + "é".encode("utf-8") * (size // 2) + b"\xff tail\n"
                offset = len(RELEASE_DOC) + 2 * (size // 2)
                self.assertGreater(offset, 8192)
                self._assert_refused({self.DOC: raw}, self.DOC, offset)

    def test_the_first_invalid_byte_is_the_one_named(self):
        raw = RELEASE_DOC + b"\xff middle \xfe\n"
        self._assert_refused({self.DOC: raw}, self.DOC, len(RELEASE_DOC))

    def test_each_form_of_invalid_utf8_is_refused(self):
        forms = {"a bad lead byte": b"\xff", "an overlong form": b"\xc0\xaf", "a surrogate": b"\xed\xa0\x80",
                 "a stray continuation": b"\x80", "a sequence cut at the end of the file": b"\xe2\x82"}
        for name, bad in forms.items():
            with self.subTest(name):
                self._assert_refused({self.DOC: RELEASE_DOC + bad}, self.DOC, len(RELEASE_DOC))

    def test_the_error_holds_no_byte_of_the_content(self):
        raw = RELEASE_DOC + b"SECRET-BEFORE \xfe SECRET-AFTER\n"
        code, output = self._main({self.DOC: raw})
        self.assertEqual(code, 1, output)
        for piece in ("SECRET", "0xfe", "xfe", "�", "Install", "Highlights"):
            with self.subTest(piece):
                self.assertNotIn(piece, output)

    def test_no_later_check_runs_after_a_refusal(self):
        relative = Path("docs/wiki/README.md")
        raw, _ = self._spoiled(relative)
        with tempfile.TemporaryDirectory() as tmp:
            self._tree(Path(tmp), {relative: raw})
            with mock.patch.object(self.mod, "ROOT", Path(tmp)), \
                    mock.patch.object(self.mod, "check_line_breaks") as line_breaks, \
                    mock.patch.object(self.mod, "check_section_requirements") as sections, \
                    mock.patch.object(self.mod, "check_release_brief") as brief, \
                    mock.patch.object(self.mod, "check_links") as links, \
                    mock.patch.object(self.mod, "check_version_consistency") as version:
                with self.assertRaises(self.mod.NotUtf8Error):
                    self.mod.run_checks(self.TAG, False, [])
        for later in (line_breaks, sections, brief, links, version):
            later.assert_not_called()

    def test_errors_found_before_the_refusal_are_still_reported(self):
        home = Path("docs/wiki/home.md")
        raw = b"# no marker\n"
        spoiled = RELEASE_DOC + b"\xff"
        code, output = self._main({home: raw, self.mod.INSTALL_SH: b"#!/bin/sh\n", self.DOC: spoiled})
        self.assertEqual(code, 1, output)
        self.assertEqual(_error_lines(output), [
            f"release-docs-verify: missing marker 'Latest release: v9.0.0' in {home}",
            f"release-docs-verify: {_refusal(self.DOC, len(RELEASE_DOC))}",
        ])

    def test_a_real_process_exits_1_with_one_line_and_no_traceback(self):
        require_parser(self)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._tree(root, {self.DOC: HIDDEN_ANCHOR_DOC})
            script = root / "scripts" / "verify-release-docs.py"
            script.write_bytes((repo_root() / "scripts" / "verify-release-docs.py").read_bytes())
            run = subprocess.run([sys.executable, str(script), "--tag", self.TAG], capture_output=True, text=True,
                                 timeout=60, check=False)
        self.assertEqual((run.returncode, run.stderr), (1, ""), run.stdout + run.stderr)
        offset = HIDDEN_ANCHOR_DOC.index(b"\xff")
        self.assertEqual(run.stdout.splitlines(), [f"release-docs-verify: {_refusal(self.DOC, offset)}"])

    def test_a_path_outside_the_root_is_shown_whole(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as other:
            outside = Path(other) / "install.sh"
            outside.write_bytes(b"\xff")
            with mock.patch.object(self.mod, "ROOT", Path(tmp)), self.assertRaises(self.mod.NotUtf8Error) as refused:
                self.mod.read_strict(outside)
        self.assertEqual(str(refused.exception), _refusal(outside, 0))

    def test_newlines_are_read_as_text_mode_reads_them(self):
        """Control: read_text without an errors argument, on CRLF, CR and mixed ends, one across the 8192 boundary."""
        samples = (b"a\r\nb\rc\nd", b"\r", b"\r\n", b"\n\r", b"\r\r\n\n", b"x" * 8191 + b"\r\ny", b"x" * 8192 + b"\ry",
                   b"\xef\xbb\xbfa\r\nb\r", "é\r\n\u2028\r".encode("utf-8"), b"")
        for raw in samples:
            with self.subTest(raw[:20]), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "f"
                path.write_bytes(raw)
                text = self.mod.read_strict(path)
                self.assertEqual(text, path.read_text(encoding="utf-8"))
                self.assertNotIn("\r", text)

    def test_a_tree_with_crlf_still_passes(self):
        """Control: only the invalid bytes are refused. A valid file with CRLF ends passes as it did."""
        crlf = {self.DOC: RELEASE_DOC.replace(b"\n", b"\r\n")}  # install.sh keeps LF: SEC-T738-02 refuses a CR in it
        for relative in self.mod.MARKER_FILES:
            raw = (repo_root() / relative).read_bytes() + self.MARKER_LINE
            crlf[relative] = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        code, output = self._main(crlf)
        self.assertEqual(code, 0, output)
        self.assertEqual(_error_lines(output)[0], "release-docs-verify: all documentation checks passed")

    def test_a_cr_in_install_sh_is_refused_and_names_the_line(self):
        """SEC-T738-02, flipped from test_a_cr_in_install_sh_still_splits_its_line: this shape used to exit 0."""
        document = RELEASE_DOC.replace(b"### M-3. Cursor removed\n", b"No item.\n")
        for name, install, line in (
            ("alone", b"#!/bin/sh\necho 'docs/releases/v9.0.0.md\rCursor'\n", 2),
            ("first line", b"\r#!/bin/sh\n", 1),
            ("CRLF", b"#!/bin/sh\r\necho 'the Cursor item in docs/releases/v9.0.0.md'\r\n", 1),
            ("last byte", b"#!/bin/sh\n\n\r", 3),
        ):
            with self.subTest(name):
                code, output = self._main({self.DOC: document, self.mod.INSTALL_SH: install})
                self.assertEqual(code, 1, output)
                self.assertEqual(_error_lines(output), [
                    f"release-docs-verify: {self.mod.INSTALL_SH}:{line} holds a CR (U+000D): a shell does not end a line "
                    "there, and the gate's per-line rules would, so a pointer could be split from the word 'Cursor'; "
                    "use LF line ends only (SEC-T738-02)"])
                self.assertNotIn("echo", output)

    def test_the_same_install_sh_without_the_cr_fails_for_the_missing_item(self):
        """Control for the test above: the crafted tree holds a real omission, which the CR used to hide."""
        document = RELEASE_DOC.replace(b"### M-3. Cursor removed\n", b"No item.\n")
        code, output = self._main({self.DOC: document, self.mod.INSTALL_SH: b"#!/bin/sh\necho 'docs/releases/v9.0.0.md Cursor'\n"})
        self.assertEqual(code, 1, output)
        self.assertIn("lacks its Cursor migration item", output)

    def test_invalid_bytes_are_named_before_a_cr(self):
        code, output = self._main({self.mod.INSTALL_SH: b"a\rb\xff\n"})
        self.assertEqual(code, 1, output)
        self.assertEqual(_error_lines(output), [f"release-docs-verify: {_refusal(self.mod.INSTALL_SH, 3)}"])

    def test_keep_cr_is_the_only_way_a_cr_comes_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "f"
            path.write_bytes(b"a\r\nb\rc\n")
            self.assertEqual(self.mod.read_strict(path), "a\nb\nc\n")
            self.assertEqual(self.mod.read_strict(path, keep_cr=True), "a\r\nb\rc\n")

    def test_the_install_sh_of_this_tree_holds_no_cr(self):
        self.assertNotIn(b"\r", (repo_root() / self.mod.INSTALL_SH).read_bytes())

    def test_every_file_the_gate_reads_on_this_tree_is_valid_utf8(self):
        reads = {*self.mod.REQUIRED_FILES, *map(Path, self.mod.install_sh_pointers(self.mod.read_strict(
            repo_root() / self.mod.INSTALL_SH)))}
        # T771 (ADR-013 D5.1): install.sh may point at the release document of the release that will ship the
        # change (the Pi removal message named docs/releases/v11.0.0.md before that document existed). The gate
        # skips such a pointer for every older tag (pointer_applies); at its own tag the gate reads it. SEC-T773-01:
        # the tree skips at most one such pointer, and only the next release after the newest document present.
        present = [f.stem for f in (repo_root() / "docs" / "releases").glob("v*.md")
                   if self.mod.tag_core(f.stem) is not None]
        newest = max(present, key=self.mod.tag_core)
        missing = [relative for relative in reads if not (repo_root() / relative).exists()
                   and relative.parent == Path("docs/releases") and self.mod.tag_core(relative.stem) is not None]
        self.assertEqual(_unskippable_pointers(self.mod, [r.stem for r in missing], newest), [])
        for relative in sorted(reads):
            if relative in missing:
                continue
            with self.subTest(str(relative)):
                self.assertEqual(self.mod.read_strict(repo_root() / relative),
                                 (repo_root() / relative).read_text(encoding="utf-8"))

    def test_only_the_single_next_release_pointer_may_be_skipped(self):
        """SEC-T773-01: the negative cases of the skip above."""
        for missing, expected in ((["v12.0.1"], []), (["v12.1.0"], []), (["v13.0.0"], []), ([], []),
                                  (["v13.0.0-rc.1"], []),
                                  (["v99.0.0"], ["v99.0.0"]), (["v12.2.0"], ["v12.2.0"]), (["v14.0.0"], ["v14.0.0"]),
                                  (["v12.0.0"], ["v12.0.0"]), (["v11.0.0"], ["v11.0.0"]),
                                  (["v12.0.1", "v13.0.0"], ["v12.0.1", "v13.0.0"])):
            with self.subTest(missing):
                self.assertEqual(_unskippable_pointers(self.mod, missing, "v12.0.0"), expected)

    def test_the_script_has_one_way_to_read_a_file(self):
        """SEC-T741-08: an AST walk, so a comment or a docstring cannot trip it and quote style cannot hide a call."""
        source = (repo_root() / "scripts" / "verify-release-docs.py").read_text(encoding="utf-8")
        self.assertEqual(_read_route_problems(source), [])

    def test_the_walk_catches_each_way_around_it(self):
        strict = 'def read_strict(path):\n    raw = path.read_bytes()\n    return raw.decode("utf-8")\n'
        self.assertEqual(_read_route_problems(strict), [])
        for name, snippet in {
            "open": 'def f(path):\n    return open(path, errors="replace").read()\n',
            "open, single quotes": "def f(path):\n    return open(path, errors='ignore').read()\n",
            "open, kept as a name": "reader = open\n",
            "a method named open": "def f(path):\n    return path.open().read()\n",
            "read_text": "def f(path):\n    return path.read_text()\n",
            "read_text, kept as a name": "def f(path):\n    reader = path.read_text\n",
            "read_bytes elsewhere": "def f(path):\n    return path.read_bytes()\n",
            "decode elsewhere": 'def f(raw):\n    return raw.decode("utf-8", "ignore")\n',
            "decode at module level": 'value = b"x".decode("utf-8", "ignore")\n',
            "an errors keyword anywhere": 'def f(raw):\n    return str(raw, errors="ignore")\n',
            "import io": "import io\n",
            "from codecs": "from codecs import open as o\n",
            "getattr": 'def f(path):\n    return getattr(path, "read_text")()\n',
        }.items():
            with self.subTest(name):
                self.assertNotEqual(_read_route_problems(strict + snippet), [])
        for name, body in {
            "lenient decode in read_strict": 'raw = path.read_bytes()\n    return raw.decode("utf-8", "ignore")\n',
            "a keyword in read_strict": 'raw = path.read_bytes()\n    return raw.decode("utf-8", errors="replace")\n',
            "two reads in read_strict": 'raw = path.read_bytes()\n    path.read_bytes()\n    return raw.decode("utf-8")\n',
            "no read in read_strict": 'return path.decode("utf-8")\n',
        }.items():
            with self.subTest(name):
                self.assertNotEqual(_read_route_problems(f"def read_strict(path):\n    {body}"), [])

    def test_a_comment_or_a_string_does_not_trip_the_walk(self):
        source = ('def read_strict(path):\n    """path.read_text() and open(path)."""\n'
                  '    raw = path.read_bytes()  # open(path, errors="ignore")\n    return raw.decode("utf-8")\n')
        self.assertEqual(_read_route_problems(source), [])

    def test_the_parser_has_one_call_site(self):
        """TD-T739-01: no route to the parser goes round the limits."""
        source = (repo_root() / "scripts" / "verify-release-docs.py").read_text(encoding="utf-8")
        self.assertEqual(_parser_route_problems(source), [])

    def test_a_second_route_to_the_parser_is_seen(self):
        """SEC-T745-08: each of these passed the old walk, which only looked inside the functions that hold a call."""
        call = 'def markdown_tokens(text):\n    return MarkdownIt("commonmark").parse(text)\n'
        self.assertEqual(_parser_route_problems(f"{GATE_IMPORT}{call}"), [])
        for name, extra in (
            ("at module level", 'PARSER = MarkdownIt("commonmark")\n'),
            ("an alias", "Parser = MarkdownIt\n"),
            ("an alias in a function", "def f():\n    p = MarkdownIt\n"),
            ("an alias of the module", "import markdown_it as m\n"),
            ("another import name", "from markdown_it import MarkdownIt as Parser\n"),
            ("through the module", 'def f(m):\n    return m.MarkdownIt("commonmark")\n'),
            ("a second call", 'def f():\n    return MarkdownIt("commonmark")\n'),
            ("a load in a test of something else", "def f():\n    return MarkdownIt is not None\n"),
        ):
            with self.subTest(name):
                self.assertNotEqual(_parser_route_problems(f"{GATE_IMPORT}{call}{extra}"), [])
        for name, source in (
            ("no call", GATE_IMPORT),
            ("two enclosing functions", f'{GATE_IMPORT}def outer():\n    {call.replace(chr(10) + "    ", chr(10) + "        ")}'),
            ("in another function", f'{GATE_IMPORT}def other(text):\n    return MarkdownIt("commonmark").parse(text)\n'),
        ):
            with self.subTest(name):
                self.assertNotEqual(_parser_route_problems(source), [])

    def test_str_with_a_codec_is_a_lenient_decode(self):
        """SEC-T745-08: ``str(raw, "utf-8", "ignore")`` decodes as leniently as ``errors=`` and passed the old walk."""
        strict = 'def read_strict(path):\n    raw = path.read_bytes()\n    return raw.decode("utf-8")\n'
        self.assertEqual(_read_route_problems(strict), [])
        self.assertEqual(_read_route_problems(f"{strict}def f(x):\n    return str(x)\n"), [])
        for snippet in ('str(raw, "utf-8", "ignore")', 'str(raw, "utf-8")', 'str(raw, encoding="utf-8")', 'str(object=raw)'):
            with self.subTest(snippet):
                self.assertNotEqual(_read_route_problems(f"{strict}def f(raw):\n    return {snippet}\n"), [])
                inside = strict.replace('raw.decode("utf-8")', f'raw.decode("utf-8") + {snippet}')
                self.assertNotEqual(_read_route_problems(inside), [])

    def test_the_only_call_of_the_parser_sits_behind_the_long_line_check(self):
        tree = ast.parse((repo_root() / "scripts" / "verify-release-docs.py").read_text(encoding="utf-8"))
        helper = next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == "markdown_tokens")
        guard = next(node for node in helper.body if isinstance(node, ast.If))
        self.assertIn("long_line_number", ast.dump(guard.test))
        self.assertIn("MAX_DOCUMENT_CHARS", ast.dump(guard.test))
        self.assertTrue(any(isinstance(node, ast.Return) for node in guard.body))
        self.assertNotIn("MarkdownIt", ast.dump(guard))

    def test_the_help_and_the_docstring_say_so(self):
        for name, text in (("--help", self.mod.MIGRATION_POINTER_HELP), ("docstring", self.mod.__doc__)):
            collapsed = " ".join(text.split())
            for phrase in ("(SEC-T739-01)", "reads in this process must be valid UTF-8", "exits 1",
                           "file offset of the first invalid byte", "never its content", "CRLF and CR become LF",
                           "scripts/check-version-consistency.py", "does not cover them"):
                with self.subTest(name=name, phrase=phrase):
                    self.assertIn(phrase, collapsed)


class DocumentRefusalTests(_MainRunner):
    """SEC-T739-04 (front matter) and TD-T739-01 (a long line): the document is refused, by path, on both routes."""

    TAG = "v9.0.0"
    DOC = Path("docs/releases/v9.0.0.md")
    INSTALL = "#!/bin/sh\necho 'see the Cursor item in docs/releases/v9.0.0.md'\n"
    GOOD_DOC = "# Release v9.0.0\n\n## Migration Guide\n\n### M-3. Cursor removed\n"

    def _routes(self, document: str) -> dict[str, list[str]]:
        """The errors of ``document`` as the pointed document and as the tag's own document."""
        require_parser(self)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / self.mod.INSTALL_SH).write_text(self.INSTALL, encoding="utf-8")
            (root / "docs" / "releases").mkdir(parents=True)
            (root / self.DOC).write_bytes(document.encode("utf-8"))
            pointed: list[str] = []
            own: list[str] = []
            with mock.patch.object(self.mod, "ROOT", root):
                self.mod.check_migration_pointers(self.TAG, pointed)
                self.mod.check_release_brief(self.TAG, self.DOC, own)
            return {"pointed": pointed, "own": own}

    def _assert_refused(self, document: str, wanted: str) -> None:
        for route, errors in self._routes(document).items():
            with self.subTest(route):
                self.assertEqual(errors, [wanted])

    def test_each_front_matter_opening_is_refused(self):
        wanted = (f"{self.DOC} opens with a front matter delimiter ('---', '+++' or ';;;'); GitLab may read what follows "
                  "as front matter and hide it, so start the document with '# Release' (SEC-T739-04)")
        for opening in ("---\n", "+++\n", ";;;\n", "---", "--- \n", "--- yaml\n", "---yaml\n", "----\n", "\ufeff---\n",
                        "\n\n---\n", "  \n---\n", "\ufeff\n---\n", "# coding: utf-8\n---\n", "\ufeffcoding: x\n\n+++\n"):
            with self.subTest(opening):
                self._assert_refused(f"{opening}\n{self.GOOD_DOC}", wanted)

    def test_crlf_and_cr_are_read_as_lf_before_the_check(self):
        for opening in ("---\r\n", "---\r", "\r\n;;;\r\n"):
            with self.subTest(opening):
                self.assertIn("front matter delimiter", self._routes(f"{opening}{self.GOOD_DOC}")["pointed"][0])

    def test_a_delimiter_elsewhere_is_not_refused(self):
        for document in (f"{self.GOOD_DOC}\n---\n", "# Release\n---\n", "  ---\n", "-- x\n", "+ a\n", "; a\n", "\ufeff# R\n"):
            with self.subTest(document):
                self.assertIsNone(self.mod.document_refusal(self.DOC, document))

    def test_a_line_over_the_limit_is_refused_by_path_and_line_with_no_content(self):
        limit = self.mod.MAX_LINE_CHARS
        document = f"{self.GOOD_DOC}\nSECRETWORD{'x' * limit}\n"
        self._assert_refused(document, (
            f"{self.DOC}:7 is longer than {limit} characters; the gate refuses it before parsing, "
            "because parsing time grows worse than linearly with such a line (TD-T739-01)"))

    def test_the_limit_is_exact_and_counts_characters(self):
        limit = self.mod.MAX_LINE_CHARS
        self.assertIsNone(self.mod.long_line_number("x" * limit))
        self.assertIsNone(self.mod.long_line_number("\U0001F600" * limit))
        self.assertEqual(self.mod.long_line_number("x" * (limit + 1)), 1)
        self.assertEqual(self.mod.long_line_number("a\n\n" + "x" * (limit + 1) + "\n" + "y" * (limit + 1)), 3)
        self.assertEqual(limit, 65536)

    def test_the_long_line_is_refused_before_the_parser_runs(self):
        document = f"{self.GOOD_DOC}\n{'x' * (self.mod.MAX_LINE_CHARS + 1)}\n"
        with mock.patch.object(self.mod, "MarkdownIt", side_effect=AssertionError("the parser ran")):
            self.assertIs(self.mod.has_cursor_migration_item(document), False)
            self.assertIn("is longer than", self._routes(document)["pointed"][0])

    def test_a_document_at_the_limit_is_parsed(self):
        document = f"{self.GOOD_DOC}\n{'x' * self.mod.MAX_LINE_CHARS}\n"
        self.assertEqual(self._routes(document)["pointed"], [])
        self.assertTrue(self.mod.has_cursor_migration_item(document))

    def test_the_gate_as_a_whole_refuses_with_one_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for relative in self.mod.REQUIRED_FILES:
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                (root / relative).write_bytes((repo_root() / relative).read_bytes())
            (root / self.mod.INSTALL_SH).write_text(self.INSTALL, encoding="utf-8")
            (root / self.DOC).write_text(f"---\n{self.GOOD_DOC}", encoding="utf-8")
            with mock.patch.object(self.mod, "ROOT", root):
                code, output = self._run_main(self.TAG)
        self.assertEqual(code, 1, output)
        self.assertEqual(len(_error_lines(output)), 1, output)
        self.assertIn("(SEC-T739-04)", output)

    def test_a_document_on_a_line_without_cursor_is_not_read(self):
        """SEC-T741-07: existence only. Neither its bytes nor these rules reach it, as --help says."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / self.mod.INSTALL_SH).write_text("#!/bin/sh\necho 'docs/releases/v9.0.0.md'\n", encoding="utf-8")
            (root / "docs" / "releases").mkdir(parents=True)
            (root / self.DOC).write_bytes(b"---\n\xff\n" + b"x" * (self.mod.MAX_LINE_CHARS + 1))
            errors: list[str] = []
            with mock.patch.object(self.mod, "ROOT", root):
                self.mod.check_migration_pointers(self.TAG, errors)
        self.assertEqual(errors, [])

    def test_no_release_document_of_this_tree_is_refused(self):
        for path in sorted((repo_root() / "docs" / "releases").glob("v*.md")):
            with self.subTest(path.name):
                self.assertIsNone(self.mod.document_refusal(path, self.mod.read_strict(path)))


    def _html_refusal(self, number: int) -> str:
        return (f"{self.DOC}:{number} the block that starts on this line holds HTML other than comments, which can hide "
                "text from a reader; a release document may hold none, so remove the tag or replace the placeholder with its "
                "value, and put only literal text in a code span (SEC-T745-03)")

    def test_html_anywhere_is_refused_by_line_on_both_routes(self):
        """SEC-T745-03, SEC-T748-13, the wrappers of SEC-T748-04, -12: the anchor is there, and the document is refused."""
        for name, html in {
            "the finding": "<style>h3{display:none}</style>",
            "a wrapper": "<div hidden>\n\n## RELEASE VERDICT\n\n- Status: PASS\n\n</div>",
            "a hidden heading": "## <span hidden>x</span>",
            "a tag that closes itself": "<br/>",
            "inline": "text <div hidden>",
            "a placeholder in prose": "Run it with <your-project> as the target.",
            "in a list": "- <div hidden>",
            "in a blockquote": "> text <b>x</b>",
            "in link text": "[<b>x</b>](u)",
            "a processing instruction": "<?x y?>",
            "a declaration": "<!X y>",
            "CDATA": "<![CDATA[x]]>",
            "an unclosed comment": "<!-- x",
            "a comment an HTML parser ends early": "<!-- x --!> <b> y -->",
            "a tag after a comment": "<!-- x --> <b>",
        }.items():
            with self.subTest(name):
                self._assert_refused(f"{self.GOOD_DOC}\n{html}\n", self._html_refusal(7))
        with self.subTest("above the section"):
            self._assert_refused(f"<details>\n\n{self.GOOD_DOC}", self._html_refusal(1))

    def test_what_is_not_html_is_not_refused(self):
        for name, text in {
            "a comment": "<!-- <b>x</b> -->",
            "a comment over lines": "<!-- x\n<b>\n-->",
            "two comments": "<!-- a --> <!-- b -->",
            "a comment inline": "text <!-- x --> text",
            "a code span": "`<your-project>`",
            "a fence": "```\n<div hidden>\n```",
            "indented code": "    <div hidden>",
            "alt text": "![<div hidden>](u)",
            "a link title": '[x](u "<span hidden>")',
            "an autolink": "<https://example.com>",
            "an escaped tag": "\\<span hidden>",
            "an entity": "&lt;span hidden&gt;",
            "a lone angle bracket": "a < b and c > d",
        }.items():
            with self.subTest(name):
                self.assertIsNone(self.mod.document_refusal(self.DOC, f"{self.GOOD_DOC}\n{text}\n"))

    def test_the_html_message_holds_no_content(self):
        require_parser(self)
        refusal = self.mod.document_refusal(self.DOC, f"{self.GOOD_DOC}\n<zq-secret-word title='zq-value'>\n")
        self.assertNotIn("zq-", refusal)

    def test_the_limits_and_the_front_matter_come_before_the_parser(self):
        """SEC-T745-11: the refusal parses only for HTML, and only after the rules that read the text as it is."""
        over = "x\n" * (self.mod.MAX_DOCUMENT_CHARS // 2 + 1)
        for name, text in {"size": over, "line": "x" * (self.mod.MAX_LINE_CHARS + 1), "front matter": "---\n"}.items():
            with self.subTest(name), mock.patch.object(self.mod, "MarkdownIt", side_effect=AssertionError("parsed")):
                self.mod.markdown_tokens.cache_clear()
                self.assertIsNotNone(self.mod.document_refusal(self.DOC, text))

    def test_the_docstring_says_where_the_refusal_parses(self):
        doc = " ".join(self.mod.document_refusal.__doc__.split())
        self.assertNotIn("before reading it for anything else", doc)
        self.assertIn("before any parsing", doc)
        self.assertIn("Only the nesting and HTML rules then parse it", doc)

    def test_the_document_is_parsed_once_in_a_run(self):
        require_parser(self)
        real = self.mod.MarkdownIt
        with mock.patch.object(self.mod, "MarkdownIt", side_effect=real) as parser:
            self.mod.markdown_tokens.cache_clear()
            routes = self._routes(f"{self.GOOD_DOC}\n## RELEASE VERDICT\n\n- Status: PASS\n")
        self.assertEqual(routes["pointed"], [])
        self.assertEqual(parser.call_count, 1)

    def test_a_document_over_the_cap_is_refused_on_both_routes_and_never_parsed(self):
        """SEC-T745-01, TD-T739-01: the lines are short, so the line limit alone passes this."""
        cap = self.mod.MAX_DOCUMENT_CHARS
        self.assertEqual(cap, 131072)
        document = self.GOOD_DOC + "\n" + "x\n" * (cap // 2)
        self.assertGreater(len(document), cap)
        self._assert_refused(document, (
            f"{self.DOC} is longer than {cap} characters; the gate refuses it before parsing, because parsing time "
            "grows worse than linearly with the size of a paragraph (SEC-T745-01)"))
        with mock.patch.object(self.mod, "MarkdownIt", side_effect=AssertionError("parsed")):
            self.mod.markdown_tokens.cache_clear()
            self.assertIsNone(self.mod.markdown_tokens(document))
            self.assertFalse(self.mod.has_cursor_migration_item(document))
            found = self.mod.verdict_placeholder_problems(document)
        self.assertEqual(len(found), 1)
        self.assertIn(f"longer than {cap} characters", found[0])

    def test_a_document_at_the_cap_is_read(self):
        cap = self.mod.MAX_DOCUMENT_CHARS
        padding = "\n" + "x\n" * (cap // 2)
        document = (self.GOOD_DOC + padding)[:cap]
        self.assertEqual(len(document), cap)
        require_parser(self)
        self.assertIsNone(self.mod.document_refusal(self.DOC, document))
        self.assertTrue(self.mod.has_cursor_migration_item(document))
        self.assertIsNotNone(self.mod.document_refusal(self.DOC, document + "x"))

    def test_a_long_line_still_comes_after_the_size_in_the_message(self):
        document = "x" * (self.mod.MAX_DOCUMENT_CHARS + 1)
        self.assertIn(f"longer than {self.mod.MAX_DOCUMENT_CHARS} characters", self.mod.document_refusal(self.DOC, document))

    def _nesting_refusal(self, number: int) -> str:
        return (f"{self.DOC}:{number} reaches the parser's limit of {self.mod.MAX_NESTING} nested levels, where a list item "
                "counts as two; the gate cannot read what lies past it, so nest less (SEC-T739-09)")

    def test_a_document_that_reaches_the_nesting_limit_is_refused_on_both_routes(self):
        """The list route hid the HTML after it from the tokens, so such a document passed the gate. Each route, then mixed."""
        html = "\n\n<style>h3{display:none}</style>\n"
        for name, deep, line in (
            ("a list, the finding", "- " * 15 + "x" + html, 7),
            ("a list at the limit", "- " * 10 + "x" + html, 7),
            ("an ordered list", "1. " * 10 + "x" + html, 7),
            ("indented items", "".join("  " * i + "- a\n" for i in range(10)) + html, 16),
            ("a blockquote, HTML inside", ">" * 25 + " x\n" + ">" * 25 + "\n" + ">" * 25 + " <b>y</b>\n", 7),
            ("a blockquote, no HTML", ">" * 25 + " x\n", 7),
            ("a blockquote in a list", "- " * 8 + ">" * 6 + " x" + html, 7),
            ("a list in a blockquote", ">" * 5 + " " + "- " * 9 + "x" + html, 7),
        ):
            with self.subTest(name):
                self._assert_refused(f"{self.GOOD_DOC}\n{deep}", self._nesting_refusal(line))

    def test_one_level_short_is_read(self):
        self.assertIsNone(self.mod.document_refusal(self.DOC, f"{self.GOOD_DOC}\n{'- ' * 9}x\n"))
        self.assertIsNone(self.mod.document_refusal(self.DOC, f"{self.GOOD_DOC}\n{'>' * 18} x\n"))
        # One level strict: nothing is skipped for this paragraph, and it is refused all the same.
        self.assertEqual(self.mod.document_refusal(self.DOC, f"{self.GOOD_DOC}\n{'>' * 19} x\n"), self._nesting_refusal(7))

    def test_the_limit_is_the_parser_s_own(self):
        require_parser(self)
        self.assertEqual(self.mod.MarkdownIt("commonmark").options["maxNesting"], self.mod.MAX_NESTING)
        real = self.mod.MarkdownIt
        with mock.patch.object(self.mod, "MarkdownIt", side_effect=real) as parser:
            self.mod.markdown_tokens.cache_clear()
            self.mod.markdown_tokens("x\n")
        self.assertEqual(parser.call_args.args[1]["maxNesting"], self.mod.MAX_NESTING)

    def test_below_the_limit_nothing_is_skipped(self):
        """What the rule rests on: a document it passes parses the same with no effective limit, on every mix tried."""
        require_parser(self)
        free = self.mod.MarkdownIt("commonmark", {"maxNesting": 10000})
        kinds = lambda tokens: [(token.type, token.level) for token in tokens]
        passed = refused = 0
        for quotes, items, tail in itertools.product(range(23), range(13), ("x\n\n<b>y</b>\n", "x\n\n- z\n", "x\n> z\n")):
            for text in (">" * quotes + " " + "- " * items + tail, "- " * items + ">" * quotes + " " + tail):
                tokens = self.mod.markdown_tokens(text)
                if self.mod.nesting_limit_line(tokens) is None:
                    passed += 1
                    self.assertEqual(kinds(tokens), kinds(free.parse(text)), repr(text))
                else:
                    refused += 1
        self.assertGreater(passed, 100)
        self.assertGreater(refused, 100)

    def test_the_depth_cannot_make_the_refusal_skip_an_earlier_rule(self):
        """The text rules read the source, and past the limit the document is refused whatever the tokens lack."""
        deep = "- " * 15 + "x\n"
        self.assertIn("front matter delimiter", self.mod.document_refusal(self.DOC, f"---\n\n{deep}"))
        self.assertIn(f"longer than {self.mod.MAX_LINE_CHARS}", self.mod.document_refusal(self.DOC, f"{deep}\n{'x' * (self.mod.MAX_LINE_CHARS + 1)}\n"))
        self.assertIn("longer than 131072", self.mod.document_refusal(self.DOC, deep + "x\n" * (self.mod.MAX_DOCUMENT_CHARS // 2)))
        for html in (f"<b>x</b>\n\n{deep}", f"{deep}\n<b>x</b>\n"):
            with self.subTest(html[:8]):
                self.assertIn("nested levels", self.mod.document_refusal(self.DOC, html))

    def test_a_direct_call_still_fails_closed_on_nesting(self):
        deep = "- " * 15 + "x\n\n"
        self.assertFalse(self.mod.has_cursor_migration_item(f"{deep}{self.GOOD_DOC}"))
        self.assertFalse(self.mod.has_cursor_migration_item(f"{self.GOOD_DOC}\n<b>x</b>\n\n{deep}"), "HTML above the limit")
        self.assertEqual(self.mod.section_heading_indexes(self.mod.markdown_tokens(f"{deep}## RELEASE VERDICT\n"), "RELEASE VERDICT"), [])

    def test_no_release_document_is_refused_and_the_template_is(self):
        """Every v*.md under docs/releases passes each rule; the template's first placeholder that reads as HTML is refused."""
        require_parser(self)
        documents = sorted((repo_root() / "docs" / "releases").glob("v*.md"))
        self.assertGreater(len(documents), 30)
        for path in documents:
            with self.subTest(path.name):
                self.assertIsNone(self.mod.document_refusal(Path(path.name), path.read_text(encoding="utf-8")))
        template = (repo_root() / "docs" / "releases" / "_template.md").read_text(encoding="utf-8")
        self.assertIn("holds HTML other than comments", self.mod.document_refusal(Path("_template.md"), template))
        self.assertIn("Replace every `<placeholder>`", template)

    def test_the_front_matter_check_gives_the_old_answer(self):
        """SEC-T745-02: the old pattern is kept here as the reference, on crafted shapes and every short combination."""
        old = re.compile(r"\A(?:[^\n]*coding:[^\n]*\n)?\s*^(?:---|\+\+\+|;;;)", re.MULTILINE)
        pieces = ("---", "+++", ";;;", "\n", " ", "\t", "\v", "\x85", " ", "coding:", "x", "﻿", "--", "\r")
        for length in range(5):
            for combination in itertools.product(pieces, repeat=length):
                text = "".join(combination)
                self.assertEqual(self.mod.opens_with_front_matter(text),
                                 old.match(text.removeprefix("﻿")) is not None, repr(text))

    def test_the_front_matter_check_on_the_slow_shape_is_fast(self):
        """SEC-T745-02: 12.75 s measured on the old pattern. This shape does not open with front matter."""
        shape = "coding:" * 9362 + "\n" + "\n" * 100000 + "x"
        started = time.monotonic()
        self.assertFalse(self.mod.opens_with_front_matter(shape))
        self.assertLess(time.monotonic() - started, 1.0)


class BatchVThirdRoundTests(unittest.TestCase):
    """T887 (plan-186, batch V third round): SEC-T751-08 (residual), SEC-T885-01 and SEC-T885-02; each has a mutation
    recorded in the task report."""

    setUp = VerdictSectionTokenTests.setUp
    OPENING = VerdictSectionTokenTests.OPENING
    PENDING = VerdictSectionTokenTests.PENDING
    FILLED = "## RELEASE VERDICT\n\n- Status: PASS"
    BYPASS = "| `a|` `<b>` |"

    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    problems, in_section = VerdictSectionTokenTests.problems, VerdictSectionTokenTests.in_section
    gate_errors = VerdictSectionTokenTests.gate_errors
    look_alike = staticmethod(VerdictSectionTokenTests.look_alike)

    # SEC-T751-08
    def test_sec_t751_08_a_pipe_span_and_a_tag_span_in_one_table_paragraph_are_refused(self):
        for table in (f"{self.BYPASS}\n|---|", f"{self.BYPASS}\n|---|---|", f"| h | h2 |\n|---|---|\n{self.BYPASS}",
                      f"> {self.BYPASS}\n> |---|---|", "| `a\\|` `<b>` |\n|---|"):
            with self.subTest(table):
                found = self.gate_errors(f"{table}\n\n{self.FILLED}")
                self.assertEqual(len(found), 1, found)
                self.assertIn("doc.md:13 the paragraph that starts on this line may be a table and holds a code span with "
                              "'|' and a code span with '<'", found[0])
        for allowed in ("| a | `<dir>` |\n|---|---|", "text `a|` `<b>` text", "| `a|b` | c |\n|---|---|"):
            with self.subTest(allowed):
                self.assertEqual(self.gate_errors(f"{allowed}\n\n{self.FILLED}"), [])

    def test_sec_t751_08_the_table_rule_parse_shows_the_tag_a_split_cell_leaves(self):
        text = f"x\n\n| h | h2 |\n|---|---|\n{self.BYPASS}\n"
        self.assertIsNone(self.mod.live_html_line(self.mod.markdown_tokens(text)), "commonmark sees two code spans")
        self.assertEqual(self.mod.live_html_line(self.mod.markdown_tokens(text, True)), 5)
        refusal = self.mod.table_html_refusal(Path("doc.md"), self.mod.markdown_tokens(text, True))
        self.assertTrue(refusal.startswith("doc.md:5 read as a GFM table, the block that starts on this line holds HTML"))
        for allowed in ("| a | `<dir>` |\n|---|---|\n", "| `a\\|` `<b>` |\n|---|\n", "| h |\n|---|\n<!-- c -->\n"):
            with self.subTest(allowed):
                self.assertIsNone(self.mod.table_html_refusal(Path("doc.md"), self.mod.markdown_tokens(allowed, True)))

    def test_sec_t751_08_the_table_rule_parse_is_on_the_gate_route_and_checks_its_nesting(self):
        text = f"x\n\n| h | h2 |\n|---|---|\n{self.BYPASS}\n"
        with mock.patch.object(self.mod, "table_code_html_line", return_value=None):
            self.assertIn("doc.md:5 read as a GFM table", self.mod.document_refusal(Path("doc.md"), text))
        deep = "x\n\n" + "> " * 16 + "| a |\n" + "> " * 16 + "|---|\n"
        self.assertIsNone(self.mod.nesting_limit_line(self.mod.markdown_tokens(deep)))
        self.assertIn("doc.md:3 read as GFM tables, the document reaches the parser's limit",
                      self.mod.document_refusal(Path("doc.md"), deep))
        self.assertIsNone(self.mod.markdown_tokens("x" * (self.mod.MAX_DOCUMENT_CHARS + 1), True))

    def test_sec_t751_08_the_second_parse_runs_once_and_only_for_a_text_with_a_pipe(self):
        real = self.mod.MarkdownIt
        for text, parses in (("# R\n\nno table here\n", 1), ("| a |\n|---|\n", 2)):
            with self.subTest(text), mock.patch.object(self.mod, "MarkdownIt", side_effect=real) as parser:
                self.mod.markdown_tokens.cache_clear()
                for _ in range(2):
                    self.assertIsNone(self.mod.document_refusal(Path("doc.md"), text))
                self.assertEqual(parser.call_count, parses)

    # SEC-T885-01
    def test_sec_t885_01_a_run_of_open_links_costs_linear_time(self):
        cap = self.mod.MAX_DOCUMENT_CHARS
        for shape in ("[a](", "[a](\n", "[a](" + "x" * 60):
            text = (shape * (cap // len(shape) + 1))[:cap]
            with self.subTest(shape):
                start = time.monotonic()
                self.assertEqual(list(self.mod.LINK_RE.finditer(text)), [])
                self.assertLess(time.monotonic() - start, 1.0)
        old = re.compile(r"\[[^\[\]]+\]\(([^)]+)\)")
        for text in ("[a](b)", "[![i](x)](y)", "[a [b] c](d)", "[a\nb](c)", "[a](b.md#c) and [d](../e.md)", "[a]( b )"):
            with self.subTest(text):
                self.assertEqual([m.group(1) for m in self.mod.LINK_RE.finditer(text)],
                                 [m.group(1) for m in old.finditer(text)])

    # SEC-T885-02
    def test_sec_t885_02_a_cyrillic_or_greek_look_alike_heading_is_a_problem(self):
        for heading in ("## RELEASE V\u0415RDICT", "## \u0420ELEASE VERDICT", "## RELEASE VERDI\u0421T",
                        "## R\u0395L\u0395\u0391S\u0395 V\u0395RDICT", "### Release Verdict\u0301",
                        "## \uff32\uff25\uff2c\uff25\uff21\uff33\uff25 VERDICT", "## RELEASE \u2164ERD\u2160CT"):
            with self.subTest(heading):
                self.assertIn(self.look_alike(7), self.in_section(f"{heading}\n\n{self.PENDING}"))
        for heading in ("## Gate V\u0435rdicts", "## Gate Verdict\u0455", "## \u0393ate Verdicts", "## Gate V\u03b5rdicts"):
            with self.subTest(heading):
                self.assertIn(self.look_alike(3, "Gate Verdicts"), self.problems(f"{heading}\n\n- x: pending"))
        for allowed in ("## RELEASE VERDICTS\n\n- x: y", "## RELEASE VERDICT notes\n\n- x: y"):
            with self.subTest(allowed):
                self.assertEqual(self.in_section(allowed), [], "another name stays allowed")
        self.assertEqual(self.problems("## Gate Verdict\n\n- x: y"), [], "another name stays allowed")
        self.assertFalse(self.mod.reads_as("RELEASE VERD1CT", "RELEASE VERDICT"), "an ASCII digit is no wildcard")
        self.assertFalse("\u2164".isalpha(), "a Roman numeral is no letter: only NFKC makes it a 'V'")

    # SEC-T888-02(a)
    def test_sec_t888_02a_case_and_compatibility_expansions_read_as_the_name(self):
        for heading in ("## RELEASE VERD\u0130CT", "## RELEASE VERDI\u0307CT", "## RELEASE VERD\u0131CT"):
            with self.subTest(heading):
                self.assertIn(self.look_alike(7), self.in_section(f"{heading}\n\n{self.PENDING}"))
        for heading in ("## Gate Verd\u0130cts", "## Gate Verdict\u0455"):
            with self.subTest(heading):
                self.assertIn(self.look_alike(3, "Gate Verdicts"), self.problems(f"{heading}\n\n- x: pending"))
        folded = self.mod.folded
        self.assertEqual(folded("RELEASE VERD\u0130CT"), "release verdict")
        self.assertEqual(folded("Gate Verd\u0130cts"), "gate verdicts")
        for text, expected in (("\u00df", "ss"), ("\ufb01", "fi"), ("\u01c6", "dz"), ("\u01c4", "dz")):
            with self.subTest(text):
                self.assertEqual(folded(text), expected)
        for name, shown in (("RELEASE VERDICT", "RELEASE VERD\u0130\u0421T"), ("Gate Verdicts", "Gate Verd\u0130ct\u0455")):
            # an expanding character plus a look-alike: still the length of the name, so still caught (SEC-T894-03)
            with self.subTest(name):
                self.assertNotEqual(shown, name)
                self.assertTrue(self.mod.reads_as(shown, name))
                self.assertEqual(len(folded(shown)), len(name))
        self.assertTrue(self.mod.reads_as("\u0420ELEASE VERDICT", "RELEASE VERDICT"))
        for shown, name in (("RELEASE VERDICTS", "RELEASE VERDICT"), ("RELEASE VERDICT notes", "RELEASE VERDICT"),
                            ("Gate Verdict", "Gate Verdicts"), ("RELEASE VERDICT\u00df", "RELEASE VERDICT")):
            with self.subTest(shown):
                self.assertFalse(self.mod.reads_as(shown, name))
        for filler in ("\u3164", "\u115f", "\uffa0", "\u2800", "\u034f"):
            with self.subTest(filler):
                self.assertEqual(folded(f"A{filler}B"), "a b")
        self.assertEqual(folded("Release Verdict\u0301"), "release verdict")
        self.assertEqual(folded("\uff32\uff25\u2164"), "rev")

    # SEC-T894-01
    def test_sec_t894_01_a_capital_made_by_decomposition_is_folded_to_lower_case(self):
        folded = self.mod.folded
        self.assertEqual(folded("\U0001D415ERDICT"), "verdict")
        self.assertEqual(folded("\u211bELEASE"), "release")
        self.assertEqual(folded("\u1d3fELEASE"), "release")
        for shown, name in (("RELEASE \U0001D415ERDICT", "RELEASE VERDICT"), ("\u211bELEASE VERDICT", "RELEASE VERDICT"),
                            ("\u1d3fELEASE VERDICT", "RELEASE VERDICT"), ("\U0001D406ate Verdicts", "Gate Verdicts"),
                            ("Gate \U0001D415erdicts", "Gate Verdicts"), ("\u1d33ate Verdicts", "Gate Verdicts"),
                            ("Gate Verdict\U0001D412", "Gate Verdicts")):
            with self.subTest(shown):
                self.assertTrue(self.mod.reads_as(shown, name))
        for heading in ("## RELEASE \U0001D415ERDICT", "## \u211bELEASE VERDICT", "## \u1d3fELEASE VERDICT"):
            with self.subTest(heading):
                self.assertIn(self.look_alike(7), self.in_section(f"{heading}\n\n{self.PENDING}"))
        for heading in ("## \U0001D406ate Verdicts", "## Gate \U0001D415erdicts"):
            with self.subTest(heading):
                self.assertIn(self.look_alike(3, "Gate Verdicts"), self.problems(f"{heading}\n\n- x: pending"))


class AnchorWordingTests(unittest.TestCase):
    """SEC-T739-08: the words a release author reads match the parser, and the gate's commands name the install."""

    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    def test_the_template_and_the_error_say_paragraph(self):
        template = " ".join((repo_root() / "docs/releases/_template.md").read_text(encoding="utf-8").split())
        script = " ".join((repo_root() / "scripts/verify-release-docs.py").read_text(encoding="utf-8").split())
        for name, text in (("template", template), ("script", script)):
            with self.subTest(name):
                self.assertNotIn("lead line", text)
                self.assertNotIn("a line that starts with a bold lead", text)
        self.assertIn("a paragraph that opens with a `**` span holding the word, optionally in a list", template)
        self.assertIn("a paragraph that opens with a '**' span holding the word, optionally in a", script)

    def test_the_error_says_it_too(self):
        require_parser(self)
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "v9.md").write_text("# R\n", encoding="utf-8")
            with mock.patch.object(self.mod, "ROOT", Path(tmp)):
                problem = self.mod.cursor_item_problem("v9.md")
        self.assertIn("a paragraph that opens with a '**' span holding the word, optionally in a list", problem)
        self.assertNotIn("HTML", problem, "document_refusal names HTML; this message is for a document that has none")

    def test_contributing_points_each_gate_command_to_the_install(self):
        text = " ".join((repo_root() / "CONTRIBUTING.md").read_text(encoding="utf-8").split())
        self.assertIn("Then run step 4 again, in the virtual environment that holds step 4's install of `markdown-it-py`:", text)
        self.assertIn("Install `markdown-it-py` as in step 4, then run `python3 scripts/verify-release-docs.py --tag vX.Y.Z-rc.N`", text)


class RawSeparatorTests(unittest.TestCase):
    """SEC-T738-06: this file writes U+2028 and U+2029 as escapes, and the samples still hold them."""

    def test_this_file_holds_neither_character(self):
        raw = Path(__file__).read_bytes()
        self.assertNotIn(b"\xe2\x80\xa8", raw)
        self.assertNotIn(b"\xe2\x80\xa9", raw)

    def test_the_samples_still_hold_them(self):
        self.assertEqual(LineBreakCharacterTests.CHARS[-2:], (chr(0x2028), chr(0x2029)))
        for code in (0x2028, 0x2029, 0x061c, 0x200b, 0x202e, 0x2066, 0xfeff):
            with self.subTest(hex(code)):
                self.assertIn(chr(code), UNSAFE_SAMPLES)

    def test_each_sample_line_of_the_file_is_ascii(self):
        for line in Path(__file__).read_text(encoding="utf-8").splitlines():
            if line.startswith("UNSAFE_SAMPLES = ") or line.lstrip().startswith("CHARS = "):
                self.assertTrue(line.isascii(), line[:40])


class PrintableOutputTests(_MainRunner):
    """T731 (SEC-T715-04): no control or bidi character of a checked file reaches the CI log."""

    def assert_clean(self, output: str) -> None:
        self.assertEqual([c for c in UNSAFE_SAMPLES if c in output.replace("\n", "")], [])

    def test_printable_replaces_each_unsafe_character(self):
        self.assertEqual(self.mod.printable("a" + UNSAFE_SAMPLES + "b"), "a" + "?" * len(UNSAFE_SAMPLES) + "b")
        self.assertEqual(self.mod.printable("plain v9.0.0 text: ok"), "plain v9.0.0 text: ok")

    def test_the_pattern_matches_check_release_tag_tree(self):
        path = repo_root() / "scripts" / "check-release-tag-tree.py"
        spec = importlib.util.spec_from_file_location("check_release_tag_tree", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(self.mod.UNSAFE_RE.pattern, module.UNSAFE_RE.pattern)

    def test_an_install_sh_line_is_printed_without_control_characters(self):
        install = "see \x1b[2Jdocs/releases‮/v9.0.md\x07 now\n"
        code, output = self._run_with_install_sh("v8.0.0", install, "--allow-newer-pointers")
        self.assertEqual(code, 1)
        self.assertIn("names a release document in a form the gate cannot check", output)
        self.assertIn("see ?[2Jdocs/releases?/v9.0.md? now", output)
        self.assert_clean(output)

    def test_a_verdict_line_is_printed_without_control_characters(self):
        real = self.mod.verdict_placeholder_problems
        dirty = "**Status**: pending \x1b]8;;https://x\x07⁦x⁩"
        with mock.patch.object(
            self.mod, "verdict_placeholder_problems",
            side_effect=lambda text: real(text.replace("**Status**: CONDITIONAL_PASS", dirty)),
        ):
            code, output = _run_past_release_without_markers(self, "v8.0.0")
        self.assertEqual(code, 1)
        self.assertIn("still pending", output)
        self.assert_clean(output)

if __name__ == "__main__":
    unittest.main()


class BatchVGateTests(unittest.TestCase):
    """T883 (plan-184, batch V): one test per finding; each has a mutation recorded in the task report."""

    PENDING, STILL_PENDING, OPENING = (VerdictSectionTokenTests.PENDING, VerdictSectionTokenTests.STILL_PENDING,
                                       VerdictSectionTokenTests.OPENING)
    setUp = VerdictSectionTokenTests.setUp

    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    problems, in_section = VerdictSectionTokenTests.problems, VerdictSectionTokenTests.in_section
    gate_errors, unfilled = VerdictSectionTokenTests.gate_errors, VerdictSectionTokenTests.unfilled
    look_alike = staticmethod(VerdictSectionTokenTests.look_alike)
    weak_end = staticmethod(VerdictSectionTokenTests.weak_end)
    stray = staticmethod(VerdictSectionTokenTests.stray)

    FILLED = "## RELEASE VERDICT\n\n- Status: PASS"

    def test_sec_t748_03_a_section_ending_at_a_setext_or_h1_heading_is_a_problem(self):
        for heading in ("Text\n---", "Text\n===", "# Next"):
            with self.subTest(heading):
                self.assertEqual(self.in_section(f"{heading}\n\n{self.PENDING}"), [self.weak_end(7)])
        self.assertEqual(self.in_section(f"## Next\n\n{self.PENDING}"), [], "a '## ' end stays allowed")
        self.assertEqual(self.in_section(f"### Next\n\n{self.PENDING}"), [self.STILL_PENDING], "h3 does not end it")

    def test_sec_t748_04_the_heading_line_in_a_tilde_fence_or_unclosed_fence_is_refused(self):
        for block, line in (("~~~\n## RELEASE VERDICT\n- Status: pending\n~~~", 4),
                            ("~~~~\n## RELEASE VERDICT\n~~~~", 4)):
            with self.subTest(block):
                self.assertEqual(self.problems(f"{block}\n\n{self.FILLED}"), [self.stray(line)])
        self.assertEqual(self.problems(f"{self.FILLED}\n\n```\n## RELEASE VERDICT\n```"), [], "closed ``` stays code")
        self.assertEqual(self.problems(f"{self.FILLED}\n\n<!--\n## RELEASE VERDICT\n-->"), [], "a comment is hidden")

    def test_sec_t748_04_a_reference_title_cannot_hide_the_heading_line(self):
        """On the locked parser the heading ends the reference definition, so the line is a real second heading."""
        found = self.problems(f'[x]: /u "\n## RELEASE VERDICT\n- Status: pending\n"\n\n{self.FILLED}')
        self.assertIn("RELEASE VERDICT: 2 top-level headings have this name; the gate reads the first, so keep one", found)

    def test_sec_t748_05_a_look_alike_heading_at_any_level_or_depth_is_a_problem(self):
        for heading, line in (("## Release Verdict", 7), ("## RELEASE&nbsp;VERDICT", 7), ("## RELEASE VERDICT&#8203;", 7),
                              ("### RELEASE VERDICT", 7), ("> ## RELEASE VERDICT", 7), ("- ## RELEASE VERDICT", 7),
                              ("# RELEASE  verdict", 7), ("## RELEASE&#x3164;VERDICT", 7)):
            with self.subTest(heading):
                self.assertIn(self.look_alike(line), self.in_section(f"{heading}\n\n{self.PENDING}"))
        self.assertEqual(self.in_section("## RELEASE VERDICT notes\n\n- x: y"), [], "another name stays allowed")

    def test_sec_t748_06_more_list_markers_are_fields(self):
        for line in ("> - Status: pending", "1. Status: pending", "+ Status: pending", "2) Status: pending",
                     "> > * Status: pending"):
            with self.subTest(line):
                self.assertEqual(self.in_section(line), [f"RELEASE VERDICT: value is still pending: {line}"])

    def test_sec_t748_06_the_value_is_normalised(self):
        for value in ("_pending_", "__pending__", "(pending)", "&#112;ending", "&#32;pending", "~~pending~~",
                      "[pending]", "'pending'", '"pending"'):
            with self.subTest(value):
                self.assertEqual(self.in_section(f"- Status: {value}"),
                                 [f"RELEASE VERDICT: value is still pending: - Status: {value}"])
        self.assertEqual(self.in_section("- Status: PASS (no item pending)"), [])

    def test_sec_t748_06_an_empty_field_takes_its_sub_items_as_value(self):
        pending = "RELEASE VERDICT: value is still pending in a sub-item: - Status:"
        self.assertEqual(self.in_section("- Status:\n  - pending"), [pending])
        self.assertEqual(self.in_section("- Status:\n  1. _pending_"), [pending])
        self.assertEqual(self.in_section("- Status:\n  -"), ["RELEASE VERDICT: field has no value: - Status:"])
        self.assertEqual(self.in_section("- Status:\n- Other: PASS"), ["RELEASE VERDICT: field has no value: - Status:"],
                         "a sibling is no sub-item")
        self.assertEqual(self.in_section("- Status:\n  - PASS"), [])

    def test_sec_t748_06_the_field_pattern_stays_linear(self):
        for line in ("> " * 30000 + "x", "- " + "a" + " " * 60000 + "x", "1" * 60000 + ". x"):
            start = time.monotonic()
            self.mod.verdict_placeholder_problems("## RELEASE VERDICT\n\n" + line + "\n")
            self.assertLess(time.monotonic() - start, 1.0)

    def test_sec_t748_07_a_fence_is_closed_only_if_its_last_line_ends_with_the_markup(self):
        tokens = self.mod.markdown_tokens("```\nx\n```\n")
        fence = next(token for token in tokens if token.type == "fence")
        self.assertTrue(self.mod.is_closed_backtick_fence(fence, ["```", "x", "```", ""]))
        self.assertFalse(self.mod.is_closed_backtick_fence(fence, ["```", "x", "- Status: pending", ""]),
                         "numbers that disagree with the source read the fence")

    def test_sec_t748_09_install_and_highlights_must_be_real_headings(self):
        ok = self.gate_errors(self.FILLED)
        self.assertEqual(ok, [])
        for old, new in (("## Install\n", "<!-- ## Install -->\n"), ("## Highlights\n", "`## Highlights`\n"),
                         ("## Install\n", "### Install\n"), ("## Highlights\n", "> ## Highlights\n")):
            with self.subTest(new):
                with mock.patch.object(self, "OPENING", self.OPENING.replace(old, new)):
                    self.assertIn(f"missing required content in doc.md: {old.strip()}", self.gate_errors(self.FILLED))

    def test_sec_t748_12_a_heading_of_invisible_letters_or_punctuation_does_not_end_a_section(self):
        for heading in ("&#x2800;\n---", "## &#x3164;", "## &#xFFA0;", "## &#x115F;&#x1160;", "## &#x34F;",
                        "## &#xFE0F;", "## ---", "## ***"):
            with self.subTest(heading):
                self.assertEqual(self.in_section(f"{heading}\n\n{self.PENDING}"), [self.STILL_PENDING])
        self.assertEqual(self.in_section(f"## Ä1\n\n{self.PENDING}"), [], "a letter or digit is text")

    def test_sec_t751_06_link_pattern_is_linear_and_a_refused_document_is_not_link_checked(self):
        start = time.monotonic()
        self.assertEqual(list(self.mod.LINK_RE.finditer("[" * 200000)), [])
        self.assertLess(time.monotonic() - start, 1.0)
        for text in ("[a](b)", "[![i](x)](y)", "[a [b] c](d)", "[a\nb](c)"):
            with self.subTest(text):
                old = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
                self.assertEqual([m.group(1) for m in self.mod.LINK_RE.finditer(text)],
                                 [m.group(1) for m in old.finditer(text)])
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(self.mod, "ROOT", Path(tmp)):
            (Path(tmp) / "doc.md").write_text("---\n" + self.OPENING, encoding="utf-8")
            with mock.patch.object(self.mod, "release_brief_path", return_value=Path("doc.md")), \
                    mock.patch.object(self.mod, "REQUIRED_FILES", []), \
                    mock.patch.object(self.mod, "check_migration_pointers"), \
                    mock.patch.object(self.mod, "check_markers"), mock.patch.object(self.mod, "check_line_breaks"), \
                    mock.patch.object(self.mod, "check_section_requirements"), \
                    mock.patch.object(self.mod, "check_version_consistency"), \
                    mock.patch.object(self.mod, "check_links") as links:
                errors: list[str] = []
                self.mod.run_checks("v9.0.0", False, errors)
            links.assert_not_called()
            self.assertIn("opens with a front matter delimiter", errors[0])

    def test_sec_t751_08_a_code_span_with_a_pipe_and_a_tag_in_a_table_is_refused(self):
        for table, line in (("| a | `x|<b>` |\n|---|---|", 13), ("a | b\n--- | ---\n`x|<b>` | c", 13),
                            ("> | `<s|x>` |", 13)):
            with self.subTest(table):
                found = self.gate_errors(f"{table}\n\n{self.FILLED}")
                self.assertEqual(len(found), 1, found)
                self.assertIn(f"doc.md:{line} the paragraph that starts on this line may be a table", found[0])
        for allowed in ("| a | `<dir>` |\n|---|---|", "text `x|<b>` text", "| a | `x|y` |"):
            with self.subTest(allowed):
                self.assertEqual(self.gate_errors(f"{allowed}\n\n{self.FILLED}"), [])

    def test_sec_t751_09_the_tech_lead_placeholder_fails(self):
        line = "- **Independent check**: PASS at abc, by <tech-lead | orchestrator | top-level session>"
        found = self.in_section(line)
        self.assertTrue(any(p.startswith("RELEASE VERDICT: unfilled placeholder '<tech-lead': ") for p in found), found)


class BatchVFourthRoundTests(unittest.TestCase):
    """T899: SEC-T888-03, SEC-T888-02(b), SEC-T888-01."""

    PENDING = VerdictSectionTokenTests.PENDING
    FILLED = "## RELEASE VERDICT\n\n- Status: PASS"

    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    def setUp(self):
        require_parser(self)

    problems, in_section = VerdictSectionTokenTests.problems, VerdictSectionTokenTests.in_section
    gate_errors = VerdictSectionTokenTests.gate_errors
    look_alike = staticmethod(VerdictSectionTokenTests.look_alike)
    OPENING = VerdictSectionTokenTests.OPENING

    def link_errors(self, text: str) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("# a\n", encoding="utf-8")
            (root / "doc.md").write_text(text, encoding="utf-8")
            errors: list[str] = []
            with mock.patch.object(self.mod, "ROOT", root):
                self.mod.check_links(root / "doc.md", errors)
            return errors

    # SEC-T888-03
    def test_sec_t888_03_a_link_the_pattern_cannot_read_is_refused(self):
        for text in ("[a](b_(c).md)", "[a](\nb.md)", '[a](a.md "t (x)")', "[a](<b (c).md>)", "x](y"):
            with self.subTest(text):
                errors = self.link_errors(f"# d\n\n{text}\n")
                self.assertEqual(len(errors), 1, errors)
                self.assertTrue(errors[0].startswith("cannot check a link in doc.md: "), errors)
                self.assertIn("SEC-T888-03", errors[0])

    def test_sec_t888_03_a_link_the_pattern_reads_is_not_refused(self):
        for text in ("[a](a.md)", "[![i](https://x.test/i.svg)](https://x.test/)", "[`a.md`](a.md)", "[a](a.md#s) [b](a.md)",
                     "```\n[a](b_(c).md)\n```", "`[a](b_(c).md)`", "[![i](a.md)](a.md)"):
            with self.subTest(text):
                self.assertEqual(self.link_errors(f"# d\n\n{text}\n"), [])
        self.assertEqual(self.link_errors("[a](missing.md)"), ["broken link in doc.md: missing.md"])
        self.assertEqual(self.link_errors("[`a`](missing.md)"), [], "the target of a link with code text is not looked up")

    def test_sec_t888_03_the_link_check_stays_linear_on_the_worst_shapes(self):
        cap = self.mod.MAX_DOCUMENT_CHARS
        for shape in ("[a](", "[a](\n", "[a](" + "x" * 60, "](", "![a](b)](", "[![a](b)](", "[" * 50 + "](", "[a]( (" ):
            text = (shape * (cap // len(shape) + 1))[:cap]
            with self.subTest(shape):
                start = time.monotonic()
                errors = self.link_errors(text)
                self.assertLess(time.monotonic() - start, 2.0)
                self.assertTrue(all(error.startswith(("cannot check a link in doc.md: ", "broken link in doc.md: "))
                                    for error in errors), errors[:3])

    # SEC-T888-02(b)
    def test_sec_t888_02_b_a_symbol_look_alike_in_a_heading_is_a_problem(self):
        for heading in ("## RELEASE \u2228ERDICT", "## RELEASE VERD\u2223CT", "## RELEASE \u2228ERD\u2223CT"):
            with self.subTest(heading):
                self.assertTrue(self.mod.reads_as(heading[3:], "RELEASE VERDICT"))
                self.assertIn(self.look_alike(7), self.in_section(f"{heading}\n\n{self.PENDING}"))
        self.assertIn(self.look_alike(3, "Gate Verdicts"), self.problems("## Gate Verd\u2223cts\n\n- x: pending"))
        for heading in ("RELEASE VERDICT notes", "RELEASE VERDICTS", "RELEASE VERD1CT", "RELEASE VERDIC"):
            with self.subTest(heading):
                self.assertFalse(self.mod.reads_as(heading, "RELEASE VERDICT"))

    # SEC-T888-01
    def test_sec_t888_01_a_pipe_and_a_tag_outside_code_in_a_table_paragraph_are_refused(self):
        for table in ('| h | h2 |\n|---|---|\n| [x](y "|<b>") | c |', '| [x](y "|<b>") |\n|---|', '> | [x](y "|<b>") |\n> |---|',
                      "| a | b <i |\n|---|---|", "a | b\n--- | ---\nc | d<e"):
            with self.subTest(table):
                found = self.gate_errors(f"{table}\n\n{self.FILLED}")
                self.assertEqual(len(found), 1, found)
                self.assertIn("the paragraph that starts on this line may be a table and holds a '|' and a '<' outside any "
                              "code span or comment", found[0])
        for allowed in ("| a | `<dir>` |\n|---|---|", "| a | `x|y` |\n|---|---|", "text | with <!-- c --> pipe",
                        "| a |\n|---|\n<!-- x|<y -->", "x < y and a | b", "| a | b |\n|---|---|\n| &lt;b&gt; | c |"):
            with self.subTest(allowed):
                self.assertEqual(self.gate_errors(f"{allowed}\n\n{self.FILLED}"), [])

    # SEC-T900-01
    def test_sec_t900_01_the_pipe_and_tag_rule_stays_linear_on_backticks_and_comments(self):
        cap = self.mod.MAX_DOCUMENT_CHARS
        for shape in ("`" + "\n" * 60, "`\n", "``" + "a\n", "<!--", "<!-- ", "<!--|<", "`a|<` ``", "`" * 7 + "\n"):
            text = (shape * (cap // len(shape) + 1))[:cap]
            with self.subTest(shape[:12]):
                start = time.monotonic()
                self.mod.pipe_and_tag_outside_code(text)
                self.assertLess(time.monotonic() - start, 2.0)

    def test_sec_t900_01_code_spans_and_comments_are_cut_as_before(self):
        cut = self.mod.pipe_and_tag_outside_code
        # SEC-T955-01 (T954 follow-up): "<!-- a|<b -->" moved from this list to the next: a comment that holds a '|' is no
        # longer cut, since a GFM cell split at that '|' can leave the rest of it live.
        for text in ("`a|<b`", "``a|`<b``", "`a|`\n`<b>`", "a|b <!-- x --> `<`", "a|b <!-- x <b> -->"):
            with self.subTest(text):
                self.assertFalse(cut(text))
        # SEC-T900-04 (T954): "``a` |<" became "``a` |<b": a '<' at the end, with no letter after it, starts no tag.
        for text in ("`a|<b", "a|<!-- b", "| `<b>", "``a` |<b", "a | <b>", "<!-- a|<b -->"):
            with self.subTest(text):
                self.assertTrue(cut(text))


class BatchVFifthRoundTests(unittest.TestCase):
    """T954 (plan-227): SEC-T900-02, SEC-T900-04, SEC-T900-06."""

    FILLED = BatchVFourthRoundTests.FILLED
    TABLE_RULE = "may be a table and holds a '|' and a '<' outside any code span or comment"

    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    def setUp(self):
        require_parser(self)

    gate_errors = VerdictSectionTokenTests.gate_errors
    OPENING = VerdictSectionTokenTests.OPENING
    link_errors = BatchVFourthRoundTests.link_errors

    def table_rule_line(self, text: str):
        return self.mod.table_pipe_tag_line(self.mod.markdown_tokens(text), self.mod.markdown_lines(text))

    # SEC-T900-02
    def test_sec_t900_02_what_the_text_cut_hides_and_the_parser_reads_is_refused(self):
        for table in ('| [x](y "\\`|<b>\\`") |\n|---|', '| a | [x](y "\\`") | [z](w "|<b>\\`") |\n|---|---|---|',
                      '| a | [x](y "<!--") [z](w "<b> -->") |\n|---|---|', '> | a | [x](y "<!--") [z](w "<b> -->") |\n> |---|---|',
                      '| ![`c`](y "\\`|<b>\\`") |\n|---|'):
            with self.subTest(table):
                self.assertFalse(self.mod.pipe_and_tag_outside_code(table.split("\n")[0]), "the text cut alone hides it")
                self.assertEqual(self.table_rule_line(table), 1)
                found = self.gate_errors(f"{table}\n\n{self.FILLED}")
                self.assertEqual(len(found), 1, found)
                self.assertIn(self.TABLE_RULE, found[0])
                self.assertIn("SEC-T900-02", found[0])
        # T900's own comment shape: since SEC-T955-01 the text cut no longer cuts its '<!--' ... '-->' (it holds a '|'), so
        # both cuts refuse it; the shapes above, whose false comment holds no '|', keep the parsed cut's own test.
        for table in ('| [x](y "<!--") | [z](w "|<b> -->") |\n|---|---|', '> | [x](y "<!--") | [z](w "|<b> -->") |\n> |---|---|'):
            with self.subTest(table):
                found = self.gate_errors(f"{table}\n\n{self.FILLED}")
                self.assertEqual(len(found), 1, found)
                self.assertIn(self.TABLE_RULE, found[0])

    def test_sec_t900_02_code_spans_and_comments_the_parser_finds_are_still_cut(self):
        for allowed in ("| a | `<dir>` |\n|---|---|", "| a | ``x`<b>`` |\n|---|---|", "| a | ` <b> ` |\n|---|---|",
                        "| a | `<b>\nc` |\n|---|---|", "| a | <!-- <b> --> |\n|---|---|",
                        "| a | `x` <!-- <b> --> `<y>` |\n|---|---|", "| ![`<b>`](a.png) | `<c>` |\n|---|---|",
                        "| a | \\\\`<b>` |\n|---|---|"):
            with self.subTest(allowed):
                token = next(t for t in self.mod.markdown_tokens(allowed) if t.type == "inline")
                self.assertFalse(self.mod.pipe_and_tag_outside_parsed_code(token), self.mod.without_parsed_code(token))
                self.assertEqual(self.gate_errors(f"{allowed}\n\n{self.FILLED}"), [])
        # An escaped backtick before a span: the parser's cut places the span, the text cut does not and still refuses,
        # so the union refuses it as before (the union never refuses less).
        for text in ("| a | \\``<b>` |", "| a | \\`x `<b>` |"):
            with self.subTest(text):
                token = next(t for t in self.mod.markdown_tokens(text) if t.type == "inline")
                self.assertFalse(self.mod.pipe_and_tag_outside_parsed_code(token))
                self.assertTrue(self.mod.pipe_and_tag_outside_code(token.content))

    def test_sec_t900_02_a_span_the_cut_cannot_place_keeps_the_rest(self):
        # The tokens are lru_cached and shared, so each is copied before it is changed.
        token = copy.deepcopy(next(t for t in self.mod.markdown_tokens("| a | `x` |<b") if t.type == "inline"))
        token.children[1].content = "not in the source"
        self.assertTrue(self.mod.without_parsed_code(token).endswith("`x` |<b"))
        for text in ("| a | `x` `|<b>` |", "| a | `x` <!-- |<b> --> |"):
            with self.subTest(text):
                token = copy.deepcopy(next(t for t in self.mod.markdown_tokens(text) if t.type == "inline"))
                token.children[1].content = "not in the source"
                self.assertEqual(self.mod.without_parsed_code(token), text, "nothing later is cut either")
                self.assertTrue(self.mod.pipe_and_tag_outside_parsed_code(token))

    def test_sec_t900_02_the_parsed_cut_stays_linear(self):
        cap = self.mod.MAX_DOCUMENT_CHARS
        for shape in ("`a` ", "\\``a` ", "`` `a` ", "<!-- a --> ", "`a` <!-- --> ", "``a`` `b` ", "`" * 7 + "x ",
                      "![`a`](b) ", "\\" * 9 + "``a` "):
            text = "| h |\n|---|\n" + ("| " + shape * (900 // len(shape)) + "|\n") * (cap // 1000)
            tokens = self.mod.markdown_tokens(text)
            with self.subTest(shape):
                start = time.monotonic()
                self.mod.table_pipe_tag_line(tokens, self.mod.markdown_lines(text))
                self.assertLess(time.monotonic() - start, 2.0)

    # SEC-T900-04
    def test_sec_t900_04_a_plain_less_than_sign_in_a_table_is_allowed(self):
        for allowed in ("| p95 | < 100 ms |\n|---|---|", "| a | <= b |\n|---|---|", "| a | b<1 |\n|---|---|",
                        "| a | b <\n|---|", "| a | <- b |\n|---|---|", "| a | << b |\n|---|---|"):
            with self.subTest(allowed):
                self.assertEqual(self.gate_errors(f"{allowed}\n\n{self.FILLED}"), [])
        cut = self.mod.pipe_and_tag_outside_code
        for text in ("``a` |<", "a | < 100", "a | <=", "a|<1", "a | <_x", "a | < b>"):
            with self.subTest(text):
                self.assertFalse(cut(text))

    def test_sec_t900_04_a_tag_shaped_less_than_sign_is_still_refused(self):
        cut = self.mod.pipe_and_tag_outside_code
        for text in ("a | <b>", "a | </b>", "a | <!--", "a | <?x", "a | <!X", "a | <https://x.test>", "a | <Z", "a|</"):
            with self.subTest(text):
                self.assertTrue(cut(text))
        for table in ('| [x](y "|<!X") |\n|---|', '| [x](y "|<?x") |\n|---|', '| [x](y "|</b>") |\n|---|',
                      "| a | <https://x.test> |\n|---|---|"):
            with self.subTest(table):
                found = self.gate_errors(f"{table}\n\n{self.FILLED}")
                self.assertEqual(len(found), 1, found)
                self.assertIn(self.TABLE_RULE, found[0])

    def test_sec_t900_04_the_help_says_which_less_than_sign_counts(self):
        text = " ".join(self.mod.MIGRATION_POINTER_HELP.split())
        for phrase in ("A '<' counts only when an ASCII letter, '/', '!' or '?' follows it", "a URI autolink, which therefore "
                       "still counts", "an email autolink that starts with a digit or a symbol, as in <1@example.com>, does "
                       "not count, since it makes only a mailto link (SEC-T955-02)", "The target of a link whose text is only "
                       "a code span, and of a link written in HTML, is not checked (SEC-T955-04)",
                       "it only needs to be shorter or to nest less (SEC-T900-06, SEC-T955-03)", "'< 100 ms' or '<=' does not count", "'&lt;' writes a tag-shaped one",
                       "(SEC-T900-04)", "(SEC-T900-02)", "(SEC-T900-06)", "'<missing.md>' is text, not a link",
                       "The link check parses every Markdown file it checks, each required .md file included (SEC-T900-06)"):
            with self.subTest(phrase):
                self.assertIn(phrase, text)

    # SEC-T900-06
    def test_sec_t900_06_links_the_patterns_miss_are_checked(self):
        for text, target in (("\\` [a](missing.md) \\`", "missing.md"), ("``a```b`` [x](missing_(c).md) ```", "missing_(c).md"),
                             ("[a][r]\n\n[r]: missing.md", "missing.md"), ("[a]\n\n[a]: <no file.md>", "no%20file.md"),
                             ("![i][r]\n\n[r]: missing.png", "missing.png"), ("![[a][r]][s]\n\n[r]: missing.md\n[s]: a.md", "missing.md")):
            with self.subTest(text):
                self.assertEqual(self.link_errors(f"# d\n\n{text}\n"), [f"broken link in doc.md: {target}"])

    def test_sec_t900_06_real_targets_and_other_shapes_pass(self):
        for text in ("\\` [a](a.md) \\`", "[a][r]\n\n[r]: a.md", "[a][r]\n\n[r]: ./a.md#s", "<https://x.test/m.md>",
                     "<ssh://host/x>", "<mailto:x@example.com>", "[a][r]\n\n[r]: https://x.test/", "[a][r]\n\n[r]: %61.md",
                     "```\n[a][r]\n\n[r]: missing.md\n```", "    [r]: missing.md\n    [a][r]", "`[a][r]`\n\n`[r]: m.md`"):
            with self.subTest(text):
                self.assertEqual(self.link_errors(f"# d\n\n{text}\n"), [])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a b.md").write_text("# a\n", encoding="utf-8")
            (root / "\u00fc.md").write_text("# u\n", encoding="utf-8")
            (root / "doc.md").write_text("[u](\u00fc.md) [r] [s]\n\n[r]: <a b.md>\n[s]: \u00fc.md\n", encoding="utf-8")
            errors: list[str] = []
            with mock.patch.object(self.mod, "ROOT", root):
                self.mod.check_links(root / "doc.md", errors)
            self.assertEqual(errors, [], "the parser's percent-encoding is decoded before the lookup")

    def test_sec_t900_06_a_link_whose_text_is_only_code_stays_unchecked_as_before(self):
        # v3.0.0.md and v3.0.1.md, published, hold '[`v3/implementation/README.md`](../../v3/implementation/README.md)'.
        for text in ("[`a`](missing.md)", "![`a`](missing.png)", "[`a`]\n\n[`a`]: missing.md",
                     "[`a`][r]\n\n[r]: missing.md"):
            with self.subTest(text):
                self.assertEqual(self.link_errors(f"# d\n\n{text}\n"), [])
        for text in ("[see `a`][r]\n\n[r]: missing.md", "[`a`][r] [b][r]\n\n[r]: missing.md"):
            with self.subTest(text):
                self.assertEqual(self.link_errors(f"# d\n\n{text}\n"), ["broken link in doc.md: missing.md"])

    def test_sec_t900_06_a_relative_autolink_does_not_exist_in_commonmark(self):
        for text in ("<missing.md>", "<./missing.md>", "<missing.md#s>"):
            with self.subTest(text):
                tokens = self.mod.markdown_tokens(text)
                self.assertEqual(self.mod.parsed_link_targets(tokens), [], "no link token, so nothing to check")
                self.assertEqual(self.link_errors(f"# d\n\n{text}\n"), [])

    def test_sec_t900_06_a_text_the_parser_cannot_read_in_full_is_not_passed(self):
        cap, deep = self.mod.MAX_DOCUMENT_CHARS, "".join(">" * 25 + " x\n")
        for text in ("[a][r]\n\n[r]: missing.md\n" + "x" * cap, "a\n" + "x" * (self.mod.MAX_LINE_CHARS + 1) + "\n", deep):
            with self.subTest(text[:12]):
                errors = self.link_errors(text)
                self.assertEqual(len(errors), 1, errors)
                self.assertTrue(errors[0].startswith("cannot check a link in doc.md: the parser cannot read"), errors)
                self.assertIn("SEC-T900-06", errors[0])
        with mock.patch.object(self.mod, "MarkdownIt", None):
            self.assertIn("SEC-T900-06", " ".join(self.link_errors("[a][r]\n\n[r]: missing.md\n")))


class T955FollowUpTests(unittest.TestCase):
    """T954 follow-up to the T955 review: SEC-T955-01, SEC-T955-03."""

    FILLED = BatchVFourthRoundTests.FILLED
    TABLE_RULE = BatchVFifthRoundTests.TABLE_RULE

    @classmethod
    def setUpClass(cls):
        cls.mod = _load()

    def setUp(self):
        require_parser(self)

    gate_errors = VerdictSectionTokenTests.gate_errors
    OPENING = VerdictSectionTokenTests.OPENING
    link_errors = BatchVFourthRoundTests.link_errors

    # SEC-T955-01
    def test_sec_t955_01_a_comment_holding_a_pipe_is_not_cut(self):
        for text in ("| a | <!-- x | <b> --> |", "| a | <!--|<b>--> |", "> | a | <!-- x | <b> --> |"):
            with self.subTest(text):
                self.assertNotIn("table_open", [t.type for t in self.mod.markdown_tokens(text, True)], "no table parse")
                self.assertTrue(self.mod.pipe_and_tag_outside_code(text.lstrip("> ")))
                token = next(t for t in self.mod.markdown_tokens(text) if t.type == "inline")
                self.assertTrue(self.mod.pipe_and_tag_outside_parsed_code(token))
                found = self.gate_errors(f"{text}\n\n{self.FILLED}")
                self.assertEqual(len(found), 1, found)
                self.assertIn(self.TABLE_RULE, found[0])

    def test_sec_t955_01_a_comment_without_a_pipe_is_still_cut(self):
        for text in ("| a | <!-- <b> --> |", "| a | b <!-- x <b> --> | c |"):
            with self.subTest(text):
                self.assertFalse(self.mod.pipe_and_tag_outside_code(text))
                self.assertEqual(self.gate_errors(f"{text}\n\n{self.FILLED}"), [])

    # SEC-T955-03
    def test_sec_t955_03_a_file_that_is_not_markdown_is_not_parsed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "install.sh").write_text("echo '[a][r]'\n\n[r]: missing.md\n" + "x" * 70000 + "\n", encoding="utf-8")
            errors: list[str] = []
            with mock.patch.object(self.mod, "ROOT", root):
                self.mod.check_links(root / "install.sh", errors)
            self.assertEqual(errors, [])
        self.assertEqual(self.link_errors("[a][r]\n\n[r]: missing.md\n"), ["broken link in doc.md: missing.md"])

    def test_sec_t955_03_each_required_markdown_file_stays_well_inside_the_limits(self):
        for relative in [path for path in self.mod.REQUIRED_FILES if path.suffix == ".md"]:
            with self.subTest(str(relative)):
                text = self.mod.read_strict(self.mod.ROOT / relative)
                self.assertLess(len(text), self.mod.MAX_DOCUMENT_CHARS * 0.8, "shorten it before the gate refuses it")
                tokens = self.mod.markdown_tokens(text)
                self.assertIsNotNone(tokens)
                self.assertIsNone(self.mod.nesting_limit_line(tokens))

    def test_sec_t955_03_the_cannot_check_message_says_what_to_do(self):
        errors = self.link_errors("a\n" + "x" * (self.mod.MAX_LINE_CHARS + 1) + "\n")
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("nothing in it is wrong, it only needs to be shorter or to nest less (SEC-T900-06, SEC-T955-03)",
                      errors[0])

