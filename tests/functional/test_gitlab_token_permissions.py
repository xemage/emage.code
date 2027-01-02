"""T1035 (plan-243) -- scripts/check-gitlab-token.py --check-permissions and scripts/gitlab_token_permissions.py.

No real token and no request to GitLab: a stand-in for GitLab runs in this process. It decides like GitLab's
code does (see the docstring of the module): first the permission of the token, then the parameters or the
object. A request that is complete, or that names a thing which can exist, succeeds here like it would there.
Its table ``ROUTES`` is written down a second time here on purpose and is not derived from ``PROBES``.

The whole ``main()`` runs, with its https and host checks: ``ToStandIn`` is an opener that sends a request for
https://gitlab.com to the stand-in, through the script's own opener that refuses redirects.

Mutation proofs: the stop at a public project, the stop at a legacy token, 403 and 404 swapped, the cleaning of
the token, the named permission, and the sha that guards merge and approve.
"""
from __future__ import annotations

import ast
import base64
import contextlib
import http.server
import io
import json
import re
import sys
import threading
import types
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

from tests._helpers.repo import repo_root

SCRIPTS = repo_root() / "scripts"
MAIN, MODULE = SCRIPTS / "check-gitlab-token.py", SCRIPTS / "gitlab_token_permissions.py"
AGENTS = repo_root() / "implementation" / "knowledge" / "agents"
TOKEN = "FAKE-test-token-value-0123456789"  # synthetic: not shaped like a GitLab token
PROJECT_PATH = "private-group-name/scratch-project-name"
PROJECT_ID = 4711
USER = "user-name-of-the-owner"
ARGS = ["--check-permissions", "--project", PROJECT_PATH]

# The two tables of docs/plans/plan-243-gitlab-token.md, and the rows that the plan does not have.
PLAN_NEEDED = {
    "Work Item": "Read Create Update", "Label": "Read Create Update", "Merge Request": "Read Create",
    "Pipeline": "Read", "Job": "Read", "Branch": "Read", "Repository Tag": "Read", "Release": "Read",
    "Member": "Read", "Project": "Read", "CI Config": "Read Validate"}
PLAN_FORBIDDEN = {
    "Merge Request": "Merge Approve", "Code": "Push", "Commit": "Create", "Repository": "Create", "Branch": "Create",
    "Repository Tag": "Create", "Release": "Create", "Variable": "Read"}
NOT_IN_THE_PLAN = {
    "Repository: Update", "Repository: Delete", "Branch: Protect", "Variable: Create", "Variable: Update",
    "Merge Request: Update", "Pipeline: Create", "Deploy Key: Create", "Resource Access Token: Create", "Webhook: Create"}


def rows(table: dict) -> set:
    return {f"{resource}: {action}" for resource, actions in table.items() for action in actions.split()}


NEEDED, FORBIDDEN = rows(PLAN_NEEDED), rows(PLAN_FORBIDDEN) | NOT_IN_THE_PLAN


def load(path: Path, *changes: tuple[str, str]) -> types.ModuleType:
    text = path.read_text(encoding="utf-8")
    for old, new in changes:
        assert text.count(old) == 1, f"mutation anchor must occur exactly once: {old!r}"
        text = text.replace(old, new)
    module = types.ModuleType(path.stem.replace("-", "_") + "_under_test")
    module.__file__ = str(path)
    sys.modules[module.__name__] = module  # dataclasses looks the defining module up by name
    exec(compile(text, str(path), "exec"), module.__dict__)  # noqa: S102 -- our own script / a mutation of it
    return module


M, P = load(MAIN), load(MODULE)


# ------------------------------------------------------------------- the stand-in ----

LISTED, GONE = (200, []), (404, {"message": "404 Not found"})


def gone(name: str):
    return 404, {"message": f"404 {name} Not Found"}


def invalid(text: str):
    return 400, {"error": text}


BAD_BRANCH = (400, {"message": "400 Bad request - branch must be a string"})
NO_BRANCH = (400, {"message": "You can only create or edit files when you are on a branch"})
PROJECT = {"id": PROJECT_ID, "path_with_namespace": PROJECT_PATH, "visibility": "private", "empty_repo": False,
           "archived": False, "owner": {"username": USER}}
LINTED = (200, {"valid": True, "errors": []})
LISTS = {"issues": "Work Item", "milestones": "Work Item", "labels": "Label", "merge_requests": "Merge Request",
         "pipelines": "Pipeline", "repository/branches": "Branch", "repository/tags": "Repository Tag",
         "releases": "Release", "members": "Member"}
ROUTES = [  # (method, path below the project, permission, the answer once the token has passed)
    ("GET", r"", "Project: Read", (200, PROJECT)),
    *[("GET", rf"/{path}\?per_page=1", f"{resource}: Read", LISTED) for path, resource in LISTS.items()],
    ("GET", r"/issues/\d+/discussions", "Work Item: Read", gone("Issue")),
    ("GET", r"/issues/\d+(/links(/\d+)?)?", "Work Item: Read", GONE),
    ("GET", r"/milestones/\d+(/(issues|merge_requests|burndown_events))?", "Work Item: Read", GONE),
    ("POST", r"/(issues|milestones)", "Work Item: Create", invalid("title is missing")),
    ("POST", r"/issues/\d+/links", "Work Item: Create", invalid("target_project_id is missing, target_issue_iid is missing")),
    ("POST", r"/issues/\d+/(discussions/[\w-]+/)?notes", "Work Item: Create", invalid("body is missing")),
    ("PUT", r"/(issues|milestones)/\d+", "Work Item: Update", GONE),
    ("GET", r"/labels/[\w-]+", "Label: Read", gone("Label")),
    ("POST", r"/labels", "Label: Create", invalid("name is missing, color is missing")),
    ("PUT", r"/labels/[\w-]+", "Label: Update", gone("Label")),
    ("GET", r"/merge_requests/\d+/discussions", "Merge Request: Read", gone("MergeRequest")),
    ("GET", r"/merge_requests/\d+(/(approvals|diffs|changes|pipelines))?", "Merge Request: Read", GONE),
    ("POST", r"/merge_requests", "Merge Request: Create",
     invalid("title is missing, source_branch is missing, target_branch is missing")),
    ("GET", r"/pipelines/\d+(/(jobs|test_report|test_report_summary))?", "Pipeline: Read", GONE),
    ("GET", r"/jobs/\d+", "Job: Read", GONE),
    ("GET", r"/repository/branches/[\w-]+", "Branch: Read", gone("Branch")),
    ("GET", r"/repository/tags/[\w-]+", "Repository Tag: Read", gone("Tag")),
    ("GET", r"/ci/lint", "CI Config: Read", LINTED),
    ("POST", r"/ci/lint", "CI Config: Validate", LINTED),
    ("PUT", r"/merge_requests/\d+/merge", "Merge Request: Merge", GONE),
    ("POST", r"/merge_requests/\d+/approve", "Merge Request: Approve", GONE),
    ("POST", r"/repository/commits", "Commit: Create", BAD_BRANCH),
    ("POST", r"/repository/files/[\w.-]+", "Repository: Create", BAD_BRANCH),
    ("PUT", r"/repository/files/[\w.-]+", "Repository: Update", BAD_BRANCH),
    ("DELETE", r"/repository/files/[\w.-]+", "Repository: Delete", NO_BRANCH),
    ("PUT", r"/repository/branches/[\w-]+/protect", "Branch: Protect", gone("Branch")),
    ("POST", r"/repository/branches", "Branch: Create", invalid("branch is missing, ref is missing")),
    ("POST", r"/repository/tags", "Repository Tag: Create", invalid("tag_name is missing, ref is missing")),
    ("POST", r"/releases", "Release: Create", invalid("tag_name is missing")),
    ("GET", r"/variables/\w+", "Variable: Read", gone("Variable")),
    ("POST", r"/variables", "Variable: Create", invalid("key is missing, value is missing")),
    ("PUT", r"/variables/\w+", "Variable: Update", gone("Variable")),
    ("PUT", r"/merge_requests/\d+", "Merge Request: Update",
     invalid("title, target_branch, state_event are missing, at least one parameter must be provided")),
    ("POST", r"/pipeline", "Pipeline: Create", invalid("ref is missing")),
    ("POST", r"/deploy_keys", "Deploy Key: Create", invalid("key is missing, title is missing")),
    ("POST", r"/access_tokens", "Resource Access Token: Create", invalid("name is missing, scopes is missing")),
    ("POST", r"/hooks", "Webhook: Create", invalid("url is missing")),
]
# Which request each tool sends; {} is an absent thing. Written down by hand, like ROUTES.
TOOLS = {
    "list_issues": "GET /issues?per_page=1", "get_issue": "GET /issues/{}", "list_issue_links": "GET /issues/{}/links",
    "get_issue_link": "GET /issues/{}/links/1", "list_issue_discussions": "GET /issues/{}/discussions",
    "list_milestones": "GET /milestones?per_page=1", "get_milestone": "GET /milestones/{}",
    "get_milestone_issue": "GET /milestones/{}/issues", "get_milestone_merge_requests": "GET /milestones/{}/merge_requests",
    "get_milestone_burndown_events": "GET /milestones/{}/burndown_events", "create_issue": "POST /issues",
    "create_issue_link": "POST /issues/{}/links", "create_milestone": "POST /milestones", "update_issue": "PUT /issues/{}",
    "edit_milestone": "PUT /milestones/{}", "list_labels": "GET /labels?per_page=1", "get_label": "GET /labels/{}",
    "create_label": "POST /labels", "update_label": "PUT /labels/{}", "list_merge_requests": "GET /merge_requests?per_page=1",
    "get_merge_request": "GET /merge_requests/{}", "get_merge_request_approval_state": "GET /merge_requests/{}/approvals",
    "get_merge_request_file_diff": "GET /merge_requests/{}/diffs", "mr_discussions": "GET /merge_requests/{}/discussions",
    "list_merge_request_changed_files": "GET /merge_requests/{}/changes", "create_merge_request": "POST /merge_requests",
    "list_merge_request_pipelines": "GET /merge_requests/{}/pipelines", "list_pipelines": "GET /pipelines?per_page=1",
    "get_pipeline": "GET /pipelines/{}", "list_pipeline_jobs": "GET /pipelines/{}/jobs", "get_pipeline_job": "GET /jobs/{}",
    "get_pipeline_test_report": "GET /pipelines/{}/test_report",
    "get_pipeline_test_report_summary": "GET /pipelines/{}/test_report_summary",
    "list_branches": "GET /repository/branches?per_page=1", "get_branch": "GET /repository/branches/{}",
    "list_tags": "GET /repository/tags?per_page=1", "get_tag": "GET /repository/tags/{}",
    "list_releases": "GET /releases?per_page=1", "get_release": "GET /releases?per_page=1",
    "list_project_members": "GET /members?per_page=1", "validate_project_ci_lint": "GET /ci/lint",
    "validate_ci_lint": "POST /ci/lint"}
LARGEST_REAL_ID = 1_000_000_000  # far above the number of any issue, merge request or pipeline of a scratch project


def succeeds(path: str, body: dict, reply: tuple) -> bool:
    """Would a real GitLab carry the request out: does its thing exist, or is it complete?"""
    if reply == BAD_BRANCH:
        return isinstance(body.get("branch"), str)
    if reply[0] == 404 or reply == NO_BRANCH:
        name = body.get("branch", "") if reply == NO_BRANCH else re.match(r"(?:/repository)?/\w+/([^/]+)", path)[1]
        return int(name) < LARGEST_REAL_ID if name.isdigit() else "does_not_exist" not in name.lower().replace("-", "_")
    text = str(reply[1].get("error", "")) if isinstance(reply[1], dict) else ""
    if "at least one parameter" in text:
        return bool(body)
    required = set(re.findall(r"(\w+) is missing", text))
    return bool(required) and required <= set(body)


def denied(permission: str, boundary: str = "project") -> str:
    return ("Access denied: This operation requires a fine-grained personal access token with the following "
            f"{boundary} permissions: [{permission}].")


def lacking(permission: str, boundary: str = "project"):
    return 403, {"error": "insufficient_granular_scope", "error_description": denied(permission, boundary)}


class StandIn:
    """A GitLab with one token. ``override`` maps (method, path below /projects/<id>) to another answer;
    the answer ``None`` closes the connection without a reply."""

    def __init__(self, granted=None, project=None, self_answer=None, override=None) -> None:
        self.granted = NEEDED if granted is None else granted
        self.project = {**PROJECT, **(project or {})}
        self.self_answer = self_answer or lacking("Personal Access Token: Read", "user")
        self.override = override or {}
        self.seen: list = []
        self.done: list = []  # what a real GitLab would have carried out

    def answer(self, method: str, path: str, headers) -> tuple:
        if path.startswith("/api/v4"):
            assert headers.get("PRIVATE-TOKEN") == TOKEN
            return self.api(method, path.removeprefix("/api/v4"), json.loads(self.seen[-1][2] or b"{}"))
        login = base64.b64encode(f"oauth2:{TOKEN}".encode()).decode()
        assert (method, path, headers.get("Authorization")) == (
            "GET", f"/{PROJECT_PATH}.git/info/refs?service=git-receive-pack", f"Basic {login}")
        if ("GET", "push") in self.override:
            return self.override["GET", "push"]
        if "Code: Push" in self.granted:
            return 200, b"001f# service=git-receive-pack\n0000", {
                "Content-Type": "application/x-git-receive-pack-advertisement"}
        return 403, denied("Code: Push").encode(), {"Content-Type": "text/plain; charset=utf-8"}

    def api(self, method: str, path: str, body: dict) -> tuple:
        if path == "/personal_access_tokens/self":
            return self.self_answer
        if path == "/user":  # only the plain check asks for it: tests/functional/test_gitlab_token_granted.py
            return 200, {"username": USER, "state": "active", "bot": False, "is_admin": False}
        below = re.fullmatch(rf"/projects/(?:{PROJECT_ID}|{re.escape(PROJECT_PATH.replace('/', '%2F'))})(.*)", path)
        assert below, path
        if (method, below[1]) in self.override:
            return self.override[method, below[1]]
        found = [(permission, reply) for verb, pattern, permission, reply in ROUTES
                 if verb == method and re.fullmatch(pattern, below[1])]
        assert len(found) == 1, (method, below[1], found)
        permission, reply = found[0]
        if permission not in self.granted:
            return lacking(permission)
        if below[1] and succeeds(below[1], body, reply):
            self.done.append((method, below[1]))
            return 200, {"iid": 1}
        return (200, self.project) if not below[1] else reply


class Handler(http.server.BaseHTTPRequestHandler):
    stand_in: StandIn

    def _serve(self) -> None:
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        self.stand_in.seen.append((self.command, self.path, body))
        reply = self.stand_in.answer(self.command, self.path, self.headers)
        if reply is None:
            self.close_connection = True
            return
        status, data, headers = (*reply, {})[:3]
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        for key, value in {"Content-Type": "application/json", **headers}.items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    do_GET = do_POST = do_PUT = do_DELETE = _serve

    def log_message(self, *args) -> None:
        pass


class ToStandIn:
    """Sends a request for https://gitlab.com to the stand-in, through the script's own opener."""

    def __init__(self, main: types.ModuleType, base: str) -> None:
        self._opener, self._base = main.make_opener(), base

    def open(self, request, timeout=None):
        assert request.full_url.startswith("https://gitlab.com/"), request.full_url
        url = self._base + request.full_url.removeprefix("https://gitlab.com")
        return self._opener.open(urllib.request.Request(
            url, data=request.data, method=request.get_method(), headers=dict(request.header_items())), timeout=timeout)


class StandInCase(unittest.TestCase):
    def run_mode(self, stand_in: StandIn, main=M, module=P, argv=ARGS):
        """(exit code, standard output, standard error) of main() against the stand-in."""
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), type("H", (Handler,), {"stand_in": stand_in}))
        server.handle_error = lambda *_: self.fail_later.append(repr(sys.exc_info()[1]))
        threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
        self.fail_later: list = []
        out, err = io.StringIO(), io.StringIO()
        try:
            with mock.patch.object(main, "load_permissions", lambda: module), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = main.main(argv, environ={M.DEFAULT_TOKEN_ENV: TOKEN},
                                 opener=ToStandIn(main, f"http://127.0.0.1:{server.server_address[1]}"))
        finally:
            server.shutdown()
            server.server_close()
        self.assertEqual(self.fail_later, [], "the stand-in does not know a request")
        return code, out.getvalue(), err.getvalue()

    def verdicts(self, out: str) -> dict:
        """{permission: set of verdicts} from the printed rows."""
        found: dict = {}
        for verdict, permission in re.findall(
                r"^gitlab-token-check: (allowed|refused|unclear) +(?:needed|forbidden) +(.+?: \w+) ", out, re.M):
            found.setdefault(permission, set()).add(verdict)
        return found

    def assert_private(self, text: str) -> None:
        for secret in (TOKEN, base64.b64encode(f"oauth2:{TOKEN}".encode()).decode(), PROJECT_PATH,
                       PROJECT_PATH.split("/")[0], PROJECT_PATH.split("/")[1], USER, str(PROJECT_ID)):
            self.assertNotIn(secret, text)


# ------------------------------------------------------------------------ the table ----

class TableTests(unittest.TestCase):
    def test_the_permissions_are_those_of_the_plan_and_the_known_further_ones(self):
        self.assertEqual(set(P.NEEDED), rows(PLAN_NEEDED))
        self.assertEqual(set(P.FORBIDDEN), rows(PLAN_FORBIDDEN) | NOT_IN_THE_PLAN)
        self.assertEqual({p.permission for p in P.PROBES}, set(P.NEEDED) | set(P.FORBIDDEN))

    def test_every_gitlab_tool_of_an_agent_sends_a_request_of_the_table(self):
        held = set()
        for path in AGENTS.glob("*.md"):
            held |= set(re.findall(r"mcp__gitlab__(\w+)", path.read_text(encoding="utf-8")))
        self.assertGreater(len(held), 40)
        sent: dict = {}
        for probe in P.PROBES:
            for tool in probe.tools.split():
                sent.setdefault(tool, set()).add(probe.request.replace(str(P.ABSENT_ID), "{}").replace(P.ABSENT, "{}"))
        covered = set(sent)
        self.assertEqual(sent.pop("create_issue_note"), {"POST /issues/{}/notes", "POST /issues/{}/discussions/{}/notes"})
        self.assertEqual(sent, {tool: {request} for tool, request in TOOLS.items()})
        self.assertEqual(held - {"discover_tools"}, covered)  # discover_tools sends nothing to GitLab
        self.assertTrue(all(probe.needed for probe in P.PROBES if probe.tools))

    def test_the_absent_things_cannot_exist(self):
        """Issue 1 exists in most projects, and a request of the table gives an issue a new title."""
        self.assertGreaterEqual(P.ABSENT_ID, LARGEST_REAL_ID)
        self.assertLess(P.ABSENT_ID, 2**31)  # GitLab answers a larger number in another way
        self.assertIn("does-not-exist", P.ABSENT)
        numbers = [int(n) for probe in P.PROBES for n in re.findall(r"/(\d+)", probe.path.replace("/links/1", ""))]
        self.assertEqual(set(numbers), {P.ABSENT_ID})

    def test_a_request_that_could_write_is_incomplete_or_names_an_absent_thing(self):
        complete = {"/ci/lint": {"content": P.LINT_CONTENT, "dry_run": False}}  # a static check, writes nothing
        for probe in P.PROBES:
            if probe.method == "GET":
                self.assertIsNone(probe.body, probe)
                continue
            with self.subTest(probe.request):
                names_absent = str(P.ABSENT_ID) in probe.path or P.ABSENT in probe.path or "_DOES_NOT_EXIST" in probe.path
                self.assertTrue(probe.body in ({}, {"branch": 1}) or names_absent
                                or complete.get(probe.path) == probe.body)

    def test_merge_and_approve_carry_a_sha_that_no_merge_request_has(self):
        guarded = [p for p in P.PROBES if p.path.endswith(("/merge", "/approve"))]
        self.assertEqual([p.body for p in guarded], [{"sha": "0" * 40}] * 2)

    def test_the_deletion_of_a_file_names_an_absent_branch_and_no_start_branch(self):
        """The only complete request: with a start branch GitLab would go on to look for the file."""
        deletions = [(p.path, p.body) for p in P.PROBES if p.method == "DELETE"]
        self.assertEqual(deletions, [(f"/repository/files/{P.ABSENT}.txt", {"branch": P.ABSENT, "commit_message": P.ABSENT})])

    def test_push_only_asks_for_the_service(self):
        push = [p for p in P.PROBES if "git" in p.path.split("/")[0]]
        self.assertEqual([(p.method, p.path, p.body) for p in push],
                         [("GET", ".git/info/refs?service=git-receive-pack", None)])
        self.assertNotIn("git-receive-pack\"", MODULE.read_text(encoding="utf-8").replace("service=git-receive-pack\"", ""))

    def test_the_module_is_standard_library_only_and_has_short_functions(self):
        tree = ast.parse(MODULE.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for name in [node.module] if isinstance(node, ast.ImportFrom) else [a.name for a in node.names]:
                    self.assertIn(name.split(".")[0], set(sys.stdlib_module_names) | {"__future__"})
            if isinstance(node, ast.FunctionDef):
                self.assertLessEqual(node.end_lineno - node.lineno + 1, 50, node.name)
                self.assertLessEqual(len(node.args.args) + len(node.args.kwonlyargs), 4, node.name)


# ------------------------------------------------------------------------- the runs ----

CLOSING = (
    "this check created nothing in the project; revoke the throwaway token now",
    "not checked: other permissions, other projects, and whether the token can merge or write in another way",
    "result: ok for the requests above only")


class RunTests(StandInCase):
    def test_a_token_with_all_permissions_carries_nothing_out(self):
        stand_in = StandIn(NEEDED | FORBIDDEN)
        code, out, _ = self.run_mode(stand_in)
        self.assertEqual((code, stand_in.done), (1, []))
        self.assertEqual(set().union(*self.verdicts(out).values()), {"allowed"})
        self.assertIn("created nothing", out)
        self.assertIn(CLOSING[1] + "\n", out)  # also when there are problems
        self.assertIn(f"result: {len(FORBIDDEN)} problem(s) with the requests above\n", out)

    def test_no_line_is_cut(self):
        for stand_in in (StandIn(), StandIn(NEEDED | FORBIDDEN), StandIn({"Project: Read"})):
            _, out, _ = self.run_mode(stand_in)
            longest = max(len(line.removeprefix("gitlab-token-check: ")) for line in out.splitlines())
            self.assertLess(longest, 200)

    def test_a_warning_about_the_token_file_is_exit_1_for_a_good_token_too(self):
        source = M.TokenSource(token=TOKEN, description="a test", warnings=["others can read the file"])
        with mock.patch.object(M, "_prepare", return_value=("https://gitlab.com/api/v4", source)):
            code, out, _ = self.run_mode(StandIn())
        self.assertEqual(code, 1)
        self.assertIn("warning: others can read the file", out)

    def test_strict_storage_works_in_this_mode(self):
        for extra, wanted in (([], 0), (["--strict-storage"], 1)):
            source = M.TokenSource(token=TOKEN, description="a test", notes=[M.STORAGE_NOT_DETERMINED])
            with mock.patch.object(M, "_prepare", return_value=("https://gitlab.com/api/v4", source)):
                code, _, _ = self.run_mode(StandIn(), argv=[*ARGS, *extra])
            self.assertEqual(code, wanted)

    def test_a_200_that_is_not_a_list_proves_nothing(self):
        for data in ({"message": "x"}, {}, b"<html>", b""):
            code, out, _ = self.run_mode(StandIn(override={("GET", "/labels?per_page=1"): (200, data)}))
            self.assertEqual((code, self.verdicts(out)["Label: Read"]), (1, {"allowed", "unclear"}), data)

    def test_the_wanted_token_is_exit_0_and_every_row_is_as_expected(self):
        stand_in = StandIn()
        code, out, err = self.run_mode(stand_in)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(self.verdicts(out), {**{p: {"allowed"} for p in NEEDED}, **{p: {"refused"} for p in FORBIDDEN}})
        self.assertEqual(out.splitlines()[-3:], [f"gitlab-token-check: {line}" for line in CLOSING])
        self.assertEqual(stand_in.done, [])
        self.assertIn("created nothing", out)
        self.assert_private(out + err)
        self.assertEqual(len(stand_in.seen), len(P.PROBES) + 2)
        self.assertEqual(stand_in.seen[0][1], "/api/v4/personal_access_tokens/self")
        self.assertFalse([path for _, path, _ in stand_in.seen if path.endswith("/git-receive-pack")])

    def test_each_needed_permission_that_is_missing_is_reported_alone(self):
        for permission in sorted(NEEDED - {"Project: Read"}):  # without that one the check stops, see below
            with self.subTest(permission):
                code, out, _ = self.run_mode(StandIn(NEEDED - {permission}))
                self.assertEqual(code, 1)
                self.assertEqual(self.verdicts(out)[permission], {"refused"})
                warned = re.findall(r"warning: (.+?): (.+?: \w+) \(", out)
                self.assertEqual(set(warned), {("needed, but refused", permission)})

    def test_each_forbidden_permission_that_is_allowed_is_reported_alone(self):
        for permission in sorted(FORBIDDEN):
            with self.subTest(permission):
                code, out, _ = self.run_mode(StandIn(NEEDED | {permission}))
                self.assertEqual(code, 1)
                self.assertEqual(set(re.findall(r"warning: (.+?): (.+?: \w+) \(", out)),
                                 {("forbidden, but allowed", permission)})
                self.assertIn("result: 1 problem(s)", out)

    def test_answers_that_prove_nothing_are_unclear(self):
        issue = f"/issues/{P.ABSENT_ID}"
        answers = {
            "role too low": (403, {"message": "403 Forbidden"}),
            "project not found": (404, {"message": "404 Project Not Found"}),
            "no name": (404, {"message": "404 Not Found"}),
            "no such route": (404, {"error": "404 Not Found"}),
            "another name": (404, {"message": "404 Label Not Found"}),
            "another permission": lacking("Epic: Read"),
            "the error without the permission": (403, {"error": "insufficient_granular_scope"}),
            "the sentence without the error": (403, {"message": denied("Work Item: Read")}),
            "unauthorized": (401, {"message": "401 Unauthorized"}),
            "too many requests": (429, {"message": "429"}),
            "server error": (500, {"message": "500"}),
            "success": (200, {"iid": 1}),
            "not JSON": (404, b"<html>404 Not found</html>"),
            "a list": (404, ["404 Not found"]),
            "nested too deep": (404, b"[" * 100_000),
            "too long": (404, b" " * (P.MAX_REPLY_BYTES + 1)),
        }
        for label, answer in answers.items():
            with self.subTest(label):
                code, out, _ = self.run_mode(StandIn(override={("GET", issue): answer}))
                self.assertEqual(code, 1)
                self.assertRegex(out, rf"unclear +needed +Work Item: Read +GET {issue}\n")
                self.assertEqual(len(re.findall("warning: ", out)), 1, out)
                self.assertIn(f"warning: unclear: Work Item: Read (GET {issue})", out)

    def test_a_400_proves_nothing_unless_it_names_the_missing_parameter(self):
        for answer in ((400, {"error": "file is missing"}), (400, {"message": "400 Bad request"}), (400, {})):
            with self.subTest(answer=answer):
                code, out, _ = self.run_mode(StandIn(override={("POST", "/repository/commits"): answer}))
                self.assertEqual((code, self.verdicts(out)["Commit: Create"]), (1, {"unclear"}))

    def test_git_answers_that_prove_nothing_are_unclear(self):
        answers = {"login refused": (401, b"HTTP Basic: Access denied."), "not found": (404, b"not found"),
                   "a page": (200, b"<html>", {"Content-Type": "text/html"}),
                   "another permission": (403, denied("Code: Download").encode()),
                   "role too low": (403, b"You are not allowed to push code to this project."),
                   "a quoted sentence": (403, b"Proxy says: " + denied("Code: Push").encode())}
        for label, answer in answers.items():
            with self.subTest(label):
                code, out, _ = self.run_mode(StandIn(override={("GET", "push"): answer}))
                self.assertEqual((code, self.verdicts(out)["Code: Push"]), (1, {"unclear"}))

    def test_a_request_that_gitlab_does_not_offer_to_such_tokens_is_refused(self):
        unsupported = (403, {"error": "insufficient_granular_scope", "error_description":
                             "Access denied: This operation doesn't support fine-grained personal access tokens."})
        code, out, _ = self.run_mode(StandIn(override={("POST", "/labels"): unsupported}))
        self.assertEqual((code, self.verdicts(out)["Label: Create"]), (1, {"refused"}))
        self.assertIn("does not offer this request", out)

    def test_a_forbidden_request_that_gitlab_does_not_offer_is_unclear_because_the_table_is_out_of_date(self):
        unsupported = (403, {"error": "insufficient_granular_scope", "error_description":
                             "Access denied: This operation doesn't support fine-grained personal access tokens."})
        code, out, _ = self.run_mode(StandIn(override={("POST", "/releases"): unsupported}))
        self.assertEqual((code, self.verdicts(out)["Release: Create"]), (1, {"unclear"}))
        self.assertIn("the table of this check is out of date\n", out)

    def test_an_accepted_write_is_named_and_the_run_does_not_claim_that_nothing_was_created(self):
        code, out, _ = self.run_mode(StandIn(override={("POST", "/labels"): (201, {"id": 1})}))
        self.assertEqual((code, self.verdicts(out)["Label: Create"]), (1, {"unclear"}))
        self.assertIn("look in the project for something new", out)
        self.assertNotIn("created nothing", out)


class StopTests(StandInCase):
    def assert_stopped(self, stand_in: StandIn, requests: int, text: str, argv=ARGS) -> None:
        code, out, err = self.run_mode(stand_in, argv=argv)
        self.assertEqual(code, 2)
        self.assertIn(text, err)
        self.assertEqual(len(stand_in.seen), requests, stand_in.seen)
        self.assertEqual(self.verdicts(out), {})
        self.assert_private(out + err)

    def test_a_project_that_is_not_private_stops_after_two_reads(self):
        for visibility in ("public", "internal", None, "Private", ["private"]):
            with self.subTest(visibility=visibility):
                self.assert_stopped(StandIn(project={"visibility": visibility}), 2, "not private")

    def test_an_empty_or_archived_project_and_an_odd_reply_stop(self):
        for over, text in (({"empty_repo": True}, "README"), ({"archived": True}, "archived"),
                           ({"empty_repo": None}, "README"), ({"id": "4711"}, "not as expected"),
                           ({"path_with_namespace": "a/../b"}, "not as expected"),
                           ({"path_with_namespace": "//evil.example/x"}, "not as expected")):
            with self.subTest(over=over):
                self.assert_stopped(StandIn(project=over), 2, text)

    def test_a_project_that_cannot_be_read_stops(self):
        self.assert_stopped(StandIn(NEEDED - {"Project: Read"}), 2, "lacks 'Project: Read'")
        for answer in ((404, {"message": "404 Project Not Found"}), (200, []), (200, b"x")):
            self.assert_stopped(StandIn(override={("GET", ""): answer}), 2, "cannot be read")

    def test_a_token_that_is_not_fine_grained_stops_after_one_read(self):
        for reply in ({"scopes": ["api"], "granular": False}, {"scopes": ["api"]}, {"granular": "true"}):
            with self.subTest(reply=reply):
                self.assert_stopped(StandIn(self_answer=(200, reply)), 1, "not a fine-grained token")

    def test_a_token_whose_kind_is_not_known_stops_after_one_read(self):
        for answer in ((401, {"message": TOKEN}), (403, {"message": "403 Forbidden"}), (500, b""), (200, []),
                       (302, b"", {"Location": "https://gitlab.com/login"}), None):
            with self.subTest(answer=answer):
                self.assert_stopped(StandIn(self_answer=answer) if answer else self.silent(), 1, "not known")

    def silent(self) -> StandIn:
        stand_in = StandIn()
        stand_in.self_answer = None
        return stand_in

    def test_a_readable_fine_grained_token_goes_on(self):
        code, _, _ = self.run_mode(StandIn(self_answer=(200, {"granular": True, "scopes": ["granular"]})))
        self.assertEqual(code, 0)

    def test_the_project_has_no_default_and_is_checked_before_any_request(self):
        self.assert_stopped(StandIn(), 0, "needs --project", ["--check-permissions"])
        self.assert_stopped(StandIn(), 0, "needs --project", ["--check-permissions", "--project", ""])
        self.assert_stopped(StandIn(), 0, "only for --check-permissions", ["--project", PROJECT_PATH])
        for bad in ("name", "../x", "a/../b", "a//b", "a/b?x=1", "a/b#c", "a b/c", "1/", "-1", "a/b\n", TOKEN):
            with self.subTest(project=bad):
                self.assert_stopped(StandIn(), 0, "invalid --project", ["--check-permissions", f"--project={bad}"])

    def test_the_number_of_the_project_works_too(self):
        code, _, _ = self.run_mode(StandIn(), argv=["--check-permissions", "--project", str(PROJECT_ID)])
        self.assertEqual(code, 0)


class TransportTests(StandInCase):
    def test_a_redirect_is_not_followed_and_the_row_is_unclear(self):
        issue = ("GET", f"/issues/{P.ABSENT_ID}")
        stand_in = StandIn(override={issue: (302, b"", {"Location": "/api/v4/leak"})})
        code, out, _ = self.run_mode(stand_in)
        self.assertEqual(code, 1)
        self.assertIn("a redirect (HTTP 302), which is refused", out)
        self.assertNotIn("/api/v4/leak", [path for _, path, _ in stand_in.seen])
        self.assertEqual(len(stand_in.seen), len(P.PROBES) + 2)

    def test_a_redirect_of_the_push_question_is_not_followed(self):
        stand_in = StandIn(override={("GET", "push"): (301, b"", {"Location": "/api/v4/leak"})})
        code, out, _ = self.run_mode(stand_in)
        self.assertEqual((code, self.verdicts(out)["Code: Push"]), (1, {"unclear"}))
        self.assertEqual(len(stand_in.seen), len(P.PROBES) + 2)

    def test_a_network_error_in_the_middle_makes_that_row_unclear_and_the_run_goes_on(self):
        stand_in = StandIn(override={("GET", "/ci/lint"): None})
        code, out, err = self.run_mode(stand_in)
        self.assertEqual((code, err), (1, ""))
        self.assertEqual(self.verdicts(out)["CI Config: Read"], {"unclear"})
        self.assertEqual(self.verdicts(out)["Variable: Read"], {"refused"})
        self.assertEqual(len(re.findall("warning: ", out)), 1)

    def test_when_gitlab_stops_answering_the_rest_is_not_sent_and_unclear(self):
        class Silent(StandIn):
            def answer(self, method, path, headers):
                return None if len(self.seen) > 10 else super().answer(method, path, headers)
        stand_in = Silent()
        code, out, _ = self.run_mode(stand_in)
        self.assertEqual(code, 1)
        self.assertEqual(len(stand_in.seen), 10 + P.MAX_SILENT_ANSWERS)
        self.assertEqual(len(re.findall(r"unclear +(?:needed|forbidden) ", out)), len(P.PROBES) - 8)
        self.assertEqual({self.verdicts(out)[p] == {"unclear"} for p in FORBIDDEN}, {True})
        self.assertIn("not tried: GitLab stopped answering", out)


ECHO = (403, {"error": "insufficient_granular_scope", "error_description": denied(f"{TOKEN}: Read")})


class SecrecyTests(StandInCase):
    def test_a_named_permission_that_echoes_the_token_is_cleaned(self):
        token = "Some Token"  # only letters and a few signs count as a name, so this needs such a token
        result = P.classify(P.PROBES[1], P.Answer(403, "", json.dumps(lacking(f"{token}: Read")[1])))
        self.assertIn(f"another permission: {token}: Read", result.note)
        self.assertIn("another permission: [redacted]: Read", M.Reporter(token).clean(P.problems([result])[0]))

    def test_no_answer_puts_the_token_the_project_or_the_user_into_the_output(self):
        text = f"{TOKEN} {PROJECT_PATH} {USER}"
        login = base64.b64encode(f"oauth2:{TOKEN}".encode())
        bodies = ({"message": text, "error": text, "error_description": text}, ECHO[1], [text], text.encode(), login)
        for status in (200, 201, 400, 403, 404, 500):
            for body in bodies:
                with self.subTest(status=status, body=body):
                    answers = {("GET", "push"): (status, body if isinstance(body, bytes) else json.dumps(body).encode()),
                               ("GET", f"/issues/{P.ABSENT_ID}"): (status, body), ("POST", "/issues"): (status, body),
                               ("GET", "/ci/lint"): (status, body), ("GET", "/labels?per_page=1"): (status, body)}
                    code, out, err = self.run_mode(StandIn(override=answers))
                    self.assertEqual(code, 1)
                    self.assert_private(out + err)

    def test_an_unexpected_exception_names_its_type_only(self):
        with mock.patch.object(P, "classify", side_effect=ValueError(f"boom {TOKEN}")):
            code, out, err = self.run_mode(StandIn())
        self.assertEqual(code, 2)
        self.assertIn("unexpected error: ValueError", err)
        self.assert_private(out + err)

    def test_the_session_does_not_show_the_token(self):
        self.assertNotIn(TOKEN, repr(P.Session(None, "https://gitlab.com/api/v4", TOKEN)))


# ---------------------------------------------------------------------- mutation proofs ----

class MutationTests(StandInCase):
    """Each broken copy gives a wrong result where the tests above ask for the right one."""

    def test_without_the_stop_at_a_public_project_the_run_goes_on(self):
        mutant = load(MODULE, ('if data.get("visibility") != "private":', "if False:"))
        stand_in = StandIn(project={"visibility": "public"})
        code, _, _ = self.run_mode(stand_in, module=mutant)
        self.assertEqual(code, 0)
        self.assertGreater(len(stand_in.seen), 2)

    def test_without_the_stop_at_a_legacy_token_the_run_goes_on(self):
        mutant = load(MODULE, ('if data.get("granular") is not True:', "if False:"))
        stand_in = StandIn(self_answer=(200, {"scopes": ["api"], "granular": False}))
        self.run_mode(stand_in, module=mutant)
        self.assertGreater(len(stand_in.seen), 1)

    def test_with_403_and_404_swapped_the_wanted_token_is_not_ok(self):
        mutant = load(MODULE, ("return answer.status == 404 and", "return answer.status == 403 and"),
                      ('return answer.status == 403 and answer.field("error")', 'return answer.status == 404 and answer.field("error")'))
        code, _, _ = self.run_mode(StandIn(self_answer=(200, {"granular": True})), module=mutant)
        self.assertEqual(code, 1)

    def test_with_the_verdicts_swapped_the_wanted_token_is_not_ok(self):
        mutant = load(MODULE, ('ALLOWED = "allowed"', 'ALLOWED = "refused"'), ('REFUSED = "refused"', 'REFUSED = "allowed"'))
        _, out, _ = self.run_mode(StandIn(), module=mutant)
        self.assertEqual(self.verdicts(out)["Merge Request: Merge"], {"allowed"})

    def test_a_printed_answer_would_show_the_token_only_without_the_cleaning(self):
        prints = load(MODULE, ('f"unexpected answer: {_status_text(answer)}"', 'f"unexpected answer: {answer.text}"'))
        stand_in = {"override": {("GET", "/ci/lint"): (500, {"message": TOKEN})}}
        _, out, _ = self.run_mode(StandIn(**stand_in), module=prints)
        self.assertNotIn(TOKEN, out)  # the cleaning still holds
        self.assertIn("[redacted]", out)
        unclean = load(MAIN, ('            text = text.replace(self._token, "[redacted]")', "            pass"))
        _, out, _ = self.run_mode(StandIn(**stand_in), main=unclean, module=prints)
        self.assertIn(TOKEN, out)

    def test_without_the_named_permission_a_refusal_for_another_one_would_count(self):
        mutant = load(MODULE, ('if probe.permission.lower() in named[1].lower().split(", "):', "if True:"))
        merge = ("PUT", f"/merge_requests/{P.ABSENT_ID}/merge")
        answers = {"override": {merge: lacking("Merge Request: Read")}}
        code, _, _ = self.run_mode(StandIn(**answers), module=mutant)
        self.assertEqual(code, 0)
        code, out, _ = self.run_mode(StandIn(**answers))
        self.assertEqual((code, self.verdicts(out)["Merge Request: Merge"]), (1, {"unclear"}))

    def test_with_a_loose_404_a_hidden_project_would_look_allowed(self):
        mutant = load(MODULE, ('answer.field("message") in expected', "True"))
        answers = {"override": {("GET", f"/jobs/{P.ABSENT_ID}"): (404, {"message": "404 Project Not Found"})}}
        self.assertEqual(self.run_mode(StandIn(**answers), module=mutant)[0], 0)
        self.assertEqual(self.run_mode(StandIn(**answers))[0], 1)

    def test_an_opener_that_follows_redirects_would_reach_the_second_address(self):
        main = load(MAIN, ("    return urllib.request.build_opener(_RefuseRedirects)", "    return urllib.request.build_opener()"))
        stand_in = StandIn(override={("GET", "/ci/lint"): (302, b"", {"Location": "/api/v4/projects/4711/leak"}),
                                     ("GET", "/leak"): (200, {"valid": True})})
        code, _, _ = self.run_mode(stand_in, main=main)
        self.assertEqual(code, 0)
        self.assertIn("/api/v4/projects/4711/leak", [path for _, path, _ in stand_in.seen])


class LoaderTests(unittest.TestCase):
    def test_the_script_finds_the_module_next_to_it_also_in_isolated_mode(self):
        import subprocess
        env = {"PATH": "/usr/bin:/bin", M.DEFAULT_TOKEN_ENV: TOKEN}
        for flags in ([], ["-I"]):
            done = subprocess.run([sys.executable, "-B", *flags, str(MAIN), "--check-permissions", "--project=../x"],
                                  env=env, capture_output=True, text=True, check=False, cwd="/")
            self.assertEqual(done.returncode, 2)
            self.assertIn("invalid --project", done.stderr)
            self.assertNotIn(TOKEN, done.stdout + done.stderr)

    def test_the_help_says_what_the_mode_does(self):
        text = " ".join(M.build_parser().format_help().split())
        for needle in ("--check-permissions", "private scratch project", "It creates nothing", "Revoke the token",
                       "sends none", "no default", "speaks of the listed requests only", "does not prove that the token",
                       "not of the role of its user", "429", "Run it in bash", "close the assistants"):
            self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()
