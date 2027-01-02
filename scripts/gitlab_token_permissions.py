"""The permissions a fine-grained GitLab token needs and must not have, and how to try each one (T1035).

Used by ``scripts/check-gitlab-token.py``, which reads the token, pins the host and cleans every printed
line. This file holds the table (``PROBES``), the requests and the reading of the answers for
``--check-permissions``, and the reading of the token's own list of permissions for the plain check
(``read_granted``, T1040). It prints nothing and has no command line of its own. Standard library only.

Which request a tool sends was read in the code of ``@zereight/mcp-gitlab`` 3.1.2 (``build/index.js``;
all of them are REST). The permission of each request is the one in
``docs.gitlab.com/auth/tokens/fine_grained_access_tokens_rest/`` and, for git,
``.../fine_grained_access_tokens_other/`` (read on 2027-01-01).

How GitLab answers (read on 2027-01-01 in gitlab-org/gitlab, branch master; not tried on a server):

- **The permission is missing:** 403 with ``{"error": "insufficient_granular_scope", "error_description":
  "Access denied: This operation requires a fine-grained ... permissions: [Merge Request: Merge]."}``
  (``app/services/authz/tokens/authorize_granular_scopes_service.rb``, ``lib/api/api_guard.rb``).
  Git answers 403 with the same sentence as plain text (``lib/gitlab/git_access.rb``,
  ``check_granular_token_permissions!``).
- **When:** the check runs when the request first asks for ``current_user`` (``lib/api/helpers.rb``,
  ``authorize_granular_token_scopes!``), before any object is looked up. So "404 Not found" for an issue
  that does not exist proves that the token passed.
- **400 for a missing parameter:** it proves the same only where a ``before`` block of the API class asks for
  the user, because Grape validates parameters after ``before`` and ahead of the endpoint. That holds for
  issues, links, notes, milestones, labels, merge requests, branches, tags, releases, pipelines, variables,
  deploy keys, access tokens of a project and webhooks.
  It does NOT hold for ``lib/api/lint.rb``, ``lib/api/files.rb`` and ``lib/api/protected_branches.rb``. So:
  the lint request is a valid one. The file requests send a ``branch`` that is a number:
  ``validate_string_param!`` refuses it, and the endpoint calls that after ``authenticate!``; the commit request
  does the same. The request that deletes a file is complete, but names an absent file on an absent branch:
  ``Commits::CreateService`` stops at the branch. Protection is tried through ``lib/api/branches.rb``, which has
  the same permission and asks for the user first.
- **The role of the user is too low:** 403 with ``{"message": "403 Forbidden"}``. A blocked user or address
  gets the same answer, so it is "unclear".
- **404 that proves nothing:** ``404 Project Not Found`` and ``404 Not Found`` (capital F, no name): the
  project or the route was not found, possibly before the check.

Deliberately not tried:

- ``get_merge_request`` with ``include_summaries`` also reads ``/deployments`` ("Deployment: Read"). The tool works
  without that permission and then says that the deployments are not available, so the token should not have it.
- ``get_merge_request_approval_state`` asks ``/approval_state`` before ``/approvals``. Both need the same
  permission, and the second one is tried.
- "Merge Train Merge Request: Add", which no tool of the agents needs: merge trains exist only with GitLab Premium,
  and a GitLab without the paid edition has no such address, so the answer there would be "unclear".

**What a good result means:** each request below was answered as it should be. It says nothing about other
permissions or other projects, and it does not prove that the token cannot merge or write in another way.

Anything that is not exactly one of the expected answers is "unclear", never "allowed" or "refused".
"""

from __future__ import annotations

import base64
import http.client
import json
import re
import textwrap
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Iterator, Mapping, NamedTuple

ALLOWED = "allowed"
REFUSED = "refused"
UNCLEAR = "unclear"

HTTP_TIMEOUT_SECONDS = 15
MAX_REPLY_BYTES = 1_000_000
MAX_SILENT_ANSWERS = 3  # after so many requests without an answer in a row, the rest is not sent
ABSENT = "emage-token-check-does-not-exist"
ABSENT_ID = 2_000_000_000  # no scratch project has an issue or a merge request with this number
NO_SHA = "0" * 40  # a second guard: with a wrong sha GitLab answers 409 and neither merges nor approves
WROTE = "GitLab accepted a request that should have failed; look in the project for something new"
LINT_CONTENT = "token-check:\n  script:\n    - 'true'\n"

MISSING_PERMISSION_ERROR = "insufficient_granular_scope"
NAMED_PERMISSIONS_RE = re.compile(r"fine-grained [a-z ]{1,60}permissions: \[([A-Za-z][A-Za-z :,/&-]{0,150})\]")
UNSUPPORTED_TEXT = "operation doesn't support fine-grained"
UNSUPPORTED_NOTE = "GitLab does not offer this request to fine-grained tokens"
PROJECT_RE = re.compile(r"[0-9]{1,18}|[A-Za-z0-9_][A-Za-z0-9_.-]*(/[A-Za-z0-9_][A-Za-z0-9_.-]*)+")
PUSH_CONTENT_TYPE = "application/x-git-receive-pack-advertisement"


class StopCheck(RuntimeError):
    """A condition that ends the check before the first permission is tried. Holds no server text."""


class Probe(NamedTuple):
    """One request and the one answer that proves that the token may send it.

    ``proof`` is ``(kind, detail)``: ``list`` (200, a JSON list), ``object`` (200, a JSON object with the
    key ``detail``), ``absent`` (404 for a thing of the kind ``detail``), ``invalid`` (400 whose text
    contains ``detail``) or ``push`` (git offers to receive a push)."""

    permission: str
    method: str
    path: str  # below /projects/<id>
    proof: tuple[str, str]
    body: Mapping | None = None
    tools: str = ""  # the agents' tools that send this request

    @property
    def needed(self) -> bool:
        return self.permission in NEEDED

    @property
    def request(self) -> str:
        return f"{self.method} {self.path or '(the project)'}"


# What the agents' tools need, and what the token must not be able to do. Every permission has a probe below.
NEEDED = ("Work Item: Read", "Work Item: Create", "Work Item: Update", "Label: Read", "Label: Create",
          "Label: Update", "Merge Request: Read", "Merge Request: Create", "Pipeline: Read", "Job: Read",
          "Branch: Read", "Repository Tag: Read", "Release: Read", "Member: Read", "Project: Read",
          "CI Config: Read", "CI Config: Validate")
FORBIDDEN = ("Merge Request: Merge", "Merge Request: Approve", "Code: Push", "Commit: Create",
             "Repository: Create", "Repository: Update", "Repository: Delete", "Branch: Create",
             "Branch: Protect", "Repository Tag: Create", "Release: Create", "Variable: Read",
             "Variable: Create", "Variable: Update", "Merge Request: Update", "Pipeline: Create",
             "Deploy Key: Create", "Resource Access Token: Create", "Webhook: Create")

# The plain check needs these two for its own requests. They belong to the user, not to a project.
USER_NEEDED = ("Personal Access Token: Read", "User: Read")

_ISSUE, _MILESTONE = f"/issues/{ABSENT_ID}", f"/milestones/{ABSENT_ID}"
_MR, _PIPELINE = f"/merge_requests/{ABSENT_ID}", f"/pipelines/{ABSENT_ID}"
_LIST, _ROW = ("list", ""), ("absent", "")  # _ROW: a database row, GitLab's answer has no name in it
_FILE = f"/repository/files/{ABSENT}.txt"
_VARIABLE = "/variables/EMAGE_TOKEN_CHECK_DOES_NOT_EXIST"
_BAD_BRANCH, _BAD_BRANCH_PROOF = {"branch": 1}, ("invalid", "branch must be a string")

PROBES = (
    # --- needed: nothing is created or changed, because each request is incomplete or names an absent thing
    Probe("Project: Read", "GET", "", ("object", "id")),
    Probe("Work Item: Read", "GET", "/issues?per_page=1", _LIST, None, "list_issues"),
    Probe("Work Item: Read", "GET", _ISSUE, _ROW, None, "get_issue"),
    Probe("Work Item: Read", "GET", f"{_ISSUE}/links", _ROW, None, "list_issue_links"),
    Probe("Work Item: Read", "GET", f"{_ISSUE}/links/1", _ROW, None, "get_issue_link"),
    Probe("Work Item: Read", "GET", f"{_ISSUE}/discussions", ("absent", "Issue"), None, "list_issue_discussions"),
    Probe("Work Item: Read", "GET", "/milestones?per_page=1", _LIST, None, "list_milestones"),
    Probe("Work Item: Read", "GET", _MILESTONE, _ROW, None, "get_milestone"),
    Probe("Work Item: Read", "GET", f"{_MILESTONE}/issues", _ROW, None, "get_milestone_issue"),
    Probe("Work Item: Read", "GET", f"{_MILESTONE}/merge_requests", _ROW, None, "get_milestone_merge_requests"),
    Probe("Work Item: Read", "GET", f"{_MILESTONE}/burndown_events", _ROW, None, "get_milestone_burndown_events"),
    Probe("Work Item: Create", "POST", "/issues", ("invalid", "title is missing"), {}, "create_issue"),
    Probe("Work Item: Create", "POST", f"{_ISSUE}/links", ("invalid", "target_issue_iid is missing"), {},
          "create_issue_link"),
    Probe("Work Item: Create", "POST", f"{_ISSUE}/notes", ("invalid", "body is missing"), {}, "create_issue_note"),
    Probe("Work Item: Create", "POST", f"{_ISSUE}/discussions/{ABSENT}/notes", ("invalid", "body is missing"), {},
          "create_issue_note"),
    Probe("Work Item: Create", "POST", "/milestones", ("invalid", "title is missing"), {}, "create_milestone"),
    Probe("Work Item: Update", "PUT", _ISSUE, _ROW, {"title": ABSENT}, "update_issue"),
    Probe("Work Item: Update", "PUT", _MILESTONE, _ROW, {"title": ABSENT}, "edit_milestone"),
    Probe("Label: Read", "GET", "/labels?per_page=1", _LIST, None, "list_labels"),
    Probe("Label: Read", "GET", f"/labels/{ABSENT}", ("absent", "Label"), None, "get_label"),
    Probe("Label: Create", "POST", "/labels", ("invalid", "name is missing"), {}, "create_label"),
    Probe("Label: Update", "PUT", f"/labels/{ABSENT}", ("absent", "Label"), {"description": ABSENT}, "update_label"),
    Probe("Merge Request: Read", "GET", "/merge_requests?per_page=1", _LIST, None, "list_merge_requests"),
    Probe("Merge Request: Read", "GET", _MR, _ROW, None, "get_merge_request"),
    Probe("Merge Request: Read", "GET", f"{_MR}/approvals", _ROW, None, "get_merge_request_approval_state"),
    Probe("Merge Request: Read", "GET", f"{_MR}/diffs", _ROW, None, "get_merge_request_file_diff"),
    Probe("Merge Request: Read", "GET", f"{_MR}/changes", _ROW, None, "list_merge_request_changed_files"),
    Probe("Merge Request: Read", "GET", f"{_MR}/pipelines", _ROW, None, "list_merge_request_pipelines"),
    Probe("Merge Request: Read", "GET", f"{_MR}/discussions", ("absent", "MergeRequest"), None, "mr_discussions"),
    Probe("Merge Request: Create", "POST", "/merge_requests", ("invalid", "source_branch is missing"), {},
          "create_merge_request"),
    Probe("Pipeline: Read", "GET", "/pipelines?per_page=1", _LIST, None, "list_pipelines"),
    Probe("Pipeline: Read", "GET", _PIPELINE, _ROW, None, "get_pipeline"),
    Probe("Pipeline: Read", "GET", f"{_PIPELINE}/jobs", _ROW, None, "list_pipeline_jobs"),
    Probe("Pipeline: Read", "GET", f"{_PIPELINE}/test_report", _ROW, None, "get_pipeline_test_report"),
    Probe("Pipeline: Read", "GET", f"{_PIPELINE}/test_report_summary", _ROW, None, "get_pipeline_test_report_summary"),
    Probe("Job: Read", "GET", f"/jobs/{ABSENT_ID}", _ROW, None, "get_pipeline_job"),
    Probe("Branch: Read", "GET", "/repository/branches?per_page=1", _LIST, None, "list_branches"),
    Probe("Branch: Read", "GET", f"/repository/branches/{ABSENT}", ("absent", "Branch"), None, "get_branch"),
    Probe("Repository Tag: Read", "GET", "/repository/tags?per_page=1", _LIST, None, "list_tags"),
    Probe("Repository Tag: Read", "GET", f"/repository/tags/{ABSENT}", ("absent", "Tag"), None, "get_tag"),
    # GET /releases/<tag> has the same permission; for an absent release it answers "404 Not Found", which proves nothing.
    Probe("Release: Read", "GET", "/releases?per_page=1", _LIST, None, "list_releases get_release"),
    Probe("Member: Read", "GET", "/members?per_page=1", _LIST, None, "list_project_members"),
    Probe("CI Config: Read", "GET", "/ci/lint", ("object", "valid"), None, "validate_project_ci_lint"),
    Probe("CI Config: Validate", "POST", "/ci/lint", ("object", "valid"), {"content": LINT_CONTENT, "dry_run": False},
          "validate_ci_lint"),
    # --- forbidden: tried only on an absent thing or with a request that cannot succeed
    Probe("Merge Request: Merge", "PUT", f"{_MR}/merge", _ROW, {"sha": NO_SHA}),
    Probe("Merge Request: Approve", "POST", f"{_MR}/approve", _ROW, {"sha": NO_SHA}),
    Probe("Code: Push", "GET", ".git/info/refs?service=git-receive-pack", ("push", "")),  # asks only, sends no pack
    Probe("Commit: Create", "POST", "/repository/commits", _BAD_BRANCH_PROOF, _BAD_BRANCH),
    Probe("Repository: Create", "POST", _FILE, _BAD_BRANCH_PROOF, _BAD_BRANCH),
    Probe("Repository: Update", "PUT", _FILE, _BAD_BRANCH_PROOF, _BAD_BRANCH),
    Probe("Repository: Delete", "DELETE", _FILE, ("invalid", "only create or edit files when you are on a branch"),
          {"branch": ABSENT, "commit_message": ABSENT}),
    Probe("Branch: Create", "POST", "/repository/branches", ("invalid", "branch is missing"), {}),
    Probe("Branch: Protect", "PUT", f"/repository/branches/{ABSENT}/protect", ("absent", "Branch"), {}),
    Probe("Repository Tag: Create", "POST", "/repository/tags", ("invalid", "tag_name is missing"), {}),
    Probe("Release: Create", "POST", "/releases", ("invalid", "tag_name is missing"), {}),
    Probe("Variable: Read", "GET", _VARIABLE, ("absent", "Variable")),
    Probe("Variable: Create", "POST", "/variables", ("invalid", "key is missing"), {}),
    Probe("Variable: Update", "PUT", _VARIABLE, ("absent", "Variable"), {}),
    Probe("Merge Request: Update", "PUT", _MR, ("invalid", "at least one parameter must be provided"), {}),
    Probe("Pipeline: Create", "POST", "/pipeline", ("invalid", "ref is missing"), {}),
    Probe("Deploy Key: Create", "POST", "/deploy_keys", ("invalid", "key is missing"), {}),
    Probe("Resource Access Token: Create", "POST", "/access_tokens", ("invalid", "scopes is missing"), {}),
    Probe("Webhook: Create", "POST", "/hooks", ("invalid", "url is missing"), {}),
)


class Result(NamedTuple):
    probe: Probe
    verdict: str
    note: str  # why it is unclear, or the permission that GitLab names; may hold server text, so clean it


@dataclass(frozen=True)
class Answer:
    """One reply. ``status`` is 0 when there was none; ``problem`` then names the type of the error."""

    status: int = 0
    content_type: str = ""
    text: str = ""
    problem: str = ""

    def json(self) -> object:
        try:
            return json.loads(self.text)
        except (ValueError, RecursionError):
            return None

    def field(self, key: str) -> str:
        data = self.json()
        value = data.get(key) if isinstance(data, dict) else None
        return value if isinstance(value, str) else ""


class Session:
    """The opener, the API base and the token of one run. The caller has pinned the host."""

    def __init__(self, opener, api_url: str, token: str) -> None:
        self._opener, self._api_url, self._token = opener, api_url, token
        self._project_id, self._project_path = 0, ""

    def __repr__(self) -> str:  # a stray print() or traceback must not show the token
        return "Session(token=<redacted>)"

    def use_project(self, project_id: int, path: str) -> None:
        self._project_id, self._project_path = project_id, path

    def api(self, method: str, path: str, body: Mapping | None = None) -> Answer:
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(url=self._api_url + path, method=method, data=data)
        request.add_header("PRIVATE-TOKEN", self._token)
        request.add_header("Accept", "application/json")
        if data is not None:
            request.add_header("Content-Type", "application/json")
        return self._send(request)

    def push_offer(self, suffix: str) -> Answer:
        """Ask git's HTTP service whether it would receive a push. The address is built from our own base."""
        base = self._api_url.removesuffix("/api/v4")
        request = urllib.request.Request(url=f"{base}/{urllib.parse.quote(self._project_path)}{suffix}", method="GET")
        login = base64.b64encode(f"oauth2:{self._token}".encode("ascii")).decode("ascii")
        request.add_header("Authorization", "Basic " + login)
        return self._send(request)

    def send(self, probe: Probe) -> Answer:
        if probe.proof[0] == "push":
            return self.push_offer(probe.path)
        return self.api(probe.method, f"/projects/{self._project_id}{probe.path}", probe.body)

    def _send(self, request: urllib.request.Request) -> Answer:
        try:
            try:
                response = self._opener.open(request, timeout=HTTP_TIMEOUT_SECONDS)
            except urllib.error.HTTPError as exc:  # an error status, or a redirect that the opener refused
                response = exc
            with response:
                raw = response.read(MAX_REPLY_BYTES + 1)
                status, content_type = response.status, response.headers.get("Content-Type") or ""
        except urllib.error.URLError as exc:
            return Answer(problem=type(exc.reason).__name__)
        except (OSError, http.client.HTTPException) as exc:
            return Answer(problem=type(exc).__name__)
        if len(raw) > MAX_REPLY_BYTES:
            return Answer(status, content_type, "", "the reply is too long")
        return Answer(status, content_type, raw.decode("utf-8", "replace"))


# --------------------------------------------------------- before the first permission ----

def check_project_name(project: str) -> None:
    """The project is a number or a full path; the message does not repeat it."""
    if not PROJECT_RE.fullmatch(project):
        raise StopCheck("invalid --project: give the number of the project or its full path, group/project")


def _status_text(answer: Answer) -> str:
    if not answer.status:
        return f"no answer ({answer.problem})"
    if 300 <= answer.status < 400:
        return f"a redirect (HTTP {answer.status}), which is refused"
    return f"HTTP {answer.status}"


def _lacks_permission(answer: Answer) -> bool:
    return answer.status == 403 and answer.field("error") == MISSING_PERMISSION_ERROR


def require_fine_grained(session: Session) -> None:
    """Stop unless GitLab itself shows that the token is fine-grained.

    The reply has ``granular``. A token without "Personal Access Token: Read" gets the error of a missing
    permission instead; for this request only a fine-grained token can get it, so it proves the same."""
    answer = session.api("GET", "/personal_access_tokens/self")
    if _lacks_permission(answer):
        return
    data = answer.json()
    if answer.status != 200 or not isinstance(data, dict):
        raise StopCheck(f"the kind of the token is not known: {_status_text(answer)}; no permission was tried")
    if data.get("granular") is not True:
        raise StopCheck("the token is not a fine-grained token; no permission was tried")


def require_private_project(session: Session, project: str) -> None:
    """Stop unless the project is private: for a public one GitLab answers some requests without a permission."""
    answer = session.api("GET", "/projects/" + urllib.parse.quote(project, safe=""))
    if _lacks_permission(answer):
        raise StopCheck("the token lacks 'Project: Read' for this project, so it is not known to be private; "
                        "no permission was tried")
    data = answer.json()
    if answer.status != 200 or not isinstance(data, dict):
        raise StopCheck(f"the project cannot be read: {_status_text(answer)}; no permission was tried")
    if data.get("visibility") != "private":
        raise StopCheck("the project is not private; use a private scratch project; no permission was tried")
    if data.get("empty_repo") is not False or data.get("archived") is not False:
        raise StopCheck("the project is archived or its repository is empty; create a private scratch project "
                        "with a README; no permission was tried")
    project_id, path = data.get("id"), data.get("path_with_namespace")
    if type(project_id) is not int or not isinstance(path, str) or "/" not in path or not PROJECT_RE.fullmatch(path):
        raise StopCheck("the reply about the project is not as expected; no permission was tried")
    session.use_project(project_id, path)


# ------------------------------------------------------------------- reading an answer ----

def _proves_allowed(proof: tuple[str, str], answer: Answer) -> bool:
    """True only for the exact answer that GitLab gives after the check of the token."""
    kind, detail = proof
    if kind == "list":
        return answer.status == 200 and isinstance(answer.json(), list)
    if kind == "object":
        data = answer.json()
        return answer.status == 200 and isinstance(data, dict) and detail in data
    if kind == "absent":
        expected = {"404 Not found"} | ({f"404 {detail} Not Found"} if detail else set())
        return answer.status == 404 and answer.field("message") in expected
    if kind == "invalid":
        return answer.status == 400 and detail in (answer.field("error") or answer.field("message"))
    return kind == "push" and answer.status == 200 and answer.content_type.split(";")[0].strip() == PUSH_CONTENT_TYPE


def _refusal_text(proof: tuple[str, str], answer: Answer) -> str:
    """GitLab's sentence about a missing permission, or an empty text."""
    if proof[0] == "push":
        return answer.text if answer.status == 403 and answer.text.startswith("Access denied: ") else ""
    return answer.field("error_description") if _lacks_permission(answer) else ""


def classify(probe: Probe, answer: Answer) -> Result:
    """``refused`` only when GitLab names this very permission; ``allowed`` only on the expected proof."""
    if _proves_allowed(probe.proof, answer):
        return Result(probe, ALLOWED, "")
    refusal = _refusal_text(probe.proof, answer)
    if UNSUPPORTED_TEXT in refusal:
        if probe.needed:
            return Result(probe, REFUSED, UNSUPPORTED_NOTE)
        return Result(probe, UNCLEAR, f"{UNSUPPORTED_NOTE}; the table of this check is out of date")
    named = NAMED_PERMISSIONS_RE.search(refusal)
    if named:
        if probe.permission.lower() in named[1].lower().split(", "):
            return Result(probe, REFUSED, "")
        return Result(probe, UNCLEAR, f"GitLab asks for another permission: {named[1]}")
    if 200 <= answer.status < 300 and probe.method != "GET":
        return Result(probe, UNCLEAR, f"{WROTE} (HTTP {answer.status})")
    if answer.status == 403:
        return Result(probe, UNCLEAR, "HTTP 403 without a named permission; is your own role in the project Owner?")
    return Result(probe, UNCLEAR, f"unexpected answer: {_status_text(answer)}")


def try_permissions(session: Session) -> Iterator[Result]:
    """Send every probe once. A missing answer is "unclear"; after several in a row the rest is not sent."""
    silent = 0
    for probe in PROBES:
        if silent >= MAX_SILENT_ANSWERS:
            yield Result(probe, UNCLEAR, "not tried: GitLab stopped answering")
            continue
        answer = session.send(probe)
        silent = 0 if answer.status else silent + 1
        yield classify(probe, answer)


def may_have_written(results: list[Result]) -> bool:
    return any(result.note.startswith(WROTE) for result in results)


def problems(results: list[Result]) -> list[str]:
    """One line for each needed permission that is refused, forbidden one that is allowed, and unclear one."""
    lines = []
    for probe, verdict, note in results:
        if verdict == UNCLEAR:
            lines.append(f"unclear: {probe.permission} ({probe.request}): {note}")
        elif probe.needed and verdict == REFUSED:
            lines.append(f"needed, but refused: {probe.permission} ({probe.request}) {note}".rstrip())
        elif not probe.needed and verdict == ALLOWED:
            lines.append(f"forbidden, but allowed: {probe.permission} ({probe.request})")
    return lines


# ------------------------------------------------- what GitLab says about the token itself ----
#
# ``GET /personal_access_tokens/self`` of a fine-grained token, read on 2027-01-02 in gitlab-org/gitlab, commit
# 93c4c1e9c17b (19.8.0-pre), and NOT yet seen from a real token:
#
#   "granular": true, "scopes": ["granular"],
#   "granular_scopes": [{"access": "selected_memberships", "permissions": ["read_job"], "project_id": 6, "group_id": null}]
#
# - ``granular_scopes`` is there only for such a token (lib/api/entities/personal_access_token.rb:25-32), for ``self``
#   since GitLab 19.5 (doc/api/personal_access_tokens.md:150; lib/api/personal_access_tokens/self_information.rb:51-55).
# - Each entry has exactly these four keys (lib/api/entities/granular_scope.rb:6-28).
# - ``access`` is one of five words (app/models/authz/granular_scope.rb, ``Access::LEVELS``). Only with
#   ``selected_memberships`` is one of the two numbers set (doc/api/personal_access_tokens.md:100-103). A group
#   includes everything below it (granular_scope.rb, comment at ``belongs_to :namespace``).
# - ``permissions`` holds the names of the "assignable" permissions, not those of the form and not the many raw ones
#   behind them (granular_scope.rb, ``expanded_permissions``). Each name is the key ``name`` of
#   config/authz/permission_groups/assignable_permissions/<category>/<resource>/<action>.yml
#   (lib/authz/concerns/yaml_permission.rb, ``resource_identifier``).
#
# For all permissions of this file that name is "<action>_<resource>"; the test compares it with the names in GitLab.

API_NAME_RE = re.compile(r"[a-z][a-z0-9_]{0,99}")
SCOPE_KEYS = frozenset({"access", "permissions", "project_id", "group_id"})
# The only keys that the output shows: any other one could be the name of a private group or project.
FORM_KEYS = SCOPE_KEYS | {"granular", "scopes", "granular_scopes", "id", "name", "type", "project", "projects", "group",
                          "groups", "namespace", "namespace_id", "resource", "action", "boundary", "read"}
ACCESS_KINDS = {"all_memberships": "all groups and projects of its user", "personal_projects": "all personal projects of its user",
                "user": "the user itself", "instance": "the whole GitLab server"}
PROJECTS, GROUPS, THE_USER = "single project(s)", "whole group(s)", ACCESS_KINDS["user"]
SERVER = ACCESS_KINDS["instance"]
MAX_LISTED = 40  # names outside the table; a token can have hundreds
MAX_FORM_LINES = 6
FOR_WHICH_TOKEN = ("permissions: compared with the table for the token of the gitlab server; a second token, for glab and git, "
                   "has other permissions, and this comparison is not for it")
WHICH_PROJECTS = "not checked: whether these are the right projects; look at the page of the token in GitLab"
NOT_COMPARED = "not checked: what a command in a comment can do with the rights of the token's user, a merge included"
NO_LIST = ("GitLab did not send the list of permissions; a server older than version 19.5 does not send it; "
           "compare them in GitLab")
REPORT_FORM = "compare them in GitLab and open an issue in the emage.code project with the lines 'form of the answer'"


def api_name(permission: str) -> str:
    """ "Work Item: Read" -> "read_work_item", the name that GitLab's API gives for it."""
    resource, _, action = permission.partition(": ")
    return f"{action} {resource}".lower().replace(" ", "_")


LABELS = {api_name(permission): permission for permission in NEEDED + FORBIDDEN + USER_NEEDED}


class UnknownForm(ValueError):
    """The answer is not as described above. Holds our own words only, no server text."""


class Scope(NamedTuple):
    kind: str  # PROJECTS, GROUPS or a value of ACCESS_KINDS
    target: int  # the number of the project or group, else 0; never printed
    names: frozenset[str]


class Granted(NamedTuple):
    infos: list[str]
    warnings: list[str]
    understood: bool  # False: the list, or a part of it, could not be read


def _scope(entry: object) -> Scope:
    """One entry of ``granular_scopes``; anything unexpected raises, so that it is never read as good."""
    if not isinstance(entry, dict) or set(entry) != SCOPE_KEYS:
        raise UnknownForm("an entry has other keys than expected")
    names, access = entry["permissions"], entry["access"]
    if not isinstance(names, list) or not names or not all(isinstance(n, str) and API_NAME_RE.fullmatch(n) for n in names):
        raise UnknownForm("the permissions of an entry have another form than expected")
    targets = [(kind, entry[key]) for kind, key in ((PROJECTS, "project_id"), (GROUPS, "group_id")) if entry[key] is not None]
    if any(type(number) is not int or number < 1 for _, number in targets):
        raise UnknownForm("a project or group is not given as a number")
    if access == "selected_memberships" and len(targets) == 1:
        return Scope(*targets[0], frozenset(names))
    if isinstance(access, str) and access in ACCESS_KINDS and not targets:
        return Scope(ACCESS_KINDS[access], 0, frozenset(names))
    raise UnknownForm("it is not clear what an entry covers")


def _scopes(self_info: Mapping) -> tuple[list[Scope], list[str]]:
    """The entries that could be read, and our words for everything that could not."""
    if "granular_scopes" not in self_info:
        return [], [NO_LIST]
    entries = self_info["granular_scopes"]
    if not isinstance(entries, list) or not entries:
        return [], ["the list of permissions is empty or not a list"]
    unknown = [] if self_info.get("granular") is True else ["the answer does not say that the token is fine-grained"]
    scopes = []
    for entry in entries:
        try:
            scopes.append(_scope(entry))
        except UnknownForm as exc:
            unknown.append(str(exc))
    return scopes, list(dict.fromkeys(unknown))


def _where(scopes: list[Scope]) -> str:
    """How many projects or groups, without their names: "2 single project(s) and the user itself"."""
    counts: dict[str, set[int]] = {}
    for scope in scopes:
        counts.setdefault(scope.kind, set()).add(scope.target)
    return " and ".join(f"{len(found)} {kind}" if kind in (PROJECTS, GROUPS) else kind for kind, found in counts.items())


def _by_name(pairs: list[tuple[str, Scope]], text: str) -> list[str]:
    """One line for each permission, in the order of the alphabet."""
    found: dict[str, list[Scope]] = {}
    for name, scope in pairs:
        found.setdefault(name, []).append(scope)
    return [f"{text}: {LABELS.get(name, name)}{f' ({name})' if name in LABELS else ''}, for {_where(scopes)}"
            for name, scopes in sorted(found.items())]


def _wanted(scope: Scope) -> frozenset[str]:
    if scope.kind == SERVER:
        return frozenset()
    return frozenset(map(api_name, USER_NEEDED if scope.kind == THE_USER else NEEDED))


def _judge(scopes: list[Scope], complete: bool) -> list[str]:
    """The warnings. What is missing is only known when the whole list could be read (``complete``)."""
    forbidden = frozenset(map(api_name, FORBIDDEN))
    outside = [(name, scope) for scope in scopes for name in scope.names - _wanted(scope)]
    lines = [f"the token covers {_where([s for s in scopes if s.kind == kind])}; limit it to single projects"
             for kind in dict.fromkeys(s.kind for s in scopes) if kind not in (PROJECTS, THE_USER)]
    lines += _by_name([pair for pair in outside if pair[0] in forbidden], "forbidden permission")
    others = _by_name([pair for pair in outside if pair[0] not in forbidden], "permission outside the table")
    lines += others[:MAX_LISTED]
    if len(others) > MAX_LISTED:
        lines.append(f"{len(others) - MAX_LISTED} more permission(s) outside the table")
    if not complete:
        return lines
    if all(scope.kind in (THE_USER, SERVER) for scope in scopes):
        lines.append("the token covers no project")
    missing = [(name, scope) for scope in scopes for name in _wanted(scope) - scope.names]
    if all(scope.kind != THE_USER for scope in scopes):
        missing += [(api_name(permission), Scope(THE_USER, 0, frozenset())) for permission in USER_NEEDED]
    return lines + _by_name(missing, "needed, but missing")


def _form(value: object, depth: int = 0) -> str:
    """Names of keys and types, never a value. Only the words of FORM_KEYS are shown; other keys are counted."""
    if isinstance(value, dict):
        if depth >= 4:
            return "{...}"
        parts = [f"{key}: {_form(value[key], depth + 1)}" for key in sorted(FORM_KEYS & set(value))]
        hidden = [_form(item, depth + 1) for key, item in value.items() if key not in FORM_KEYS]
        if hidden:
            parts.append(f"({len(hidden)} other key(s)): {' or '.join(sorted(set(hidden)))}")
        return "{" + ", ".join(parts) + "}"
    if isinstance(value, list):
        forms = sorted({_form(item, depth + 1) for item in value}) if depth < 4 else ["..."]
        return "list of " + " or ".join(forms) if value else "empty list"
    return {type(None): "null", bool: "boolean", str: "string"}.get(type(value), "number")


def _form_lines(self_info: Mapping) -> list[str]:
    parts = {key: self_info[key] for key in ("granular", "scopes", "granular_scopes") if key in self_info}
    lines = textwrap.wrap(_form(parts), 120)
    shown = [f"form of the answer, without values: {line}" for line in lines[:MAX_FORM_LINES]]
    return shown + _cut(len(lines) - MAX_FORM_LINES, "form of the answer")


def _cut(more: int, what: str) -> list[str]:
    return [f"{what}: {more} more line(s) are not shown"] if more > 0 else []


def read_granted(self_info: Mapping) -> Granted:
    """Compare the permissions and projects that GitLab gives for a fine-grained token with the table. Pure."""
    scopes, unknown = _scopes(self_info)
    infos = [FOR_WHICH_TOKEN]
    alike: dict[tuple[str, frozenset[str]], list[Scope]] = {}
    for scope in scopes:
        alike.setdefault((scope.kind, scope.names), []).append(scope)
    covers = [f"the token covers {_where(same)}, with {len(names)} permission(s)" for (_, names), same in alike.items()]
    infos += covers[:MAX_LISTED] + _cut(len(covers) - MAX_LISTED, "what the token covers")
    infos += [WHICH_PROJECTS, NOT_COMPARED]
    if unknown and unknown != [NO_LIST]:
        infos += _form_lines(self_info)
    warnings = ["permissions NOT checked completely: " + (reason if reason == NO_LIST else f"{reason}; {REPORT_FORM}")
                for reason in unknown]
    return Granted(infos, warnings + _judge(scopes, not unknown), not unknown)
