"""The permissions a fine-grained GitLab token needs and must not have, and how to try each one (T1035).

Used by ``scripts/check-gitlab-token.py --check-permissions``, which reads the token, pins the host and
cleans every printed line. This file holds the table (``PROBES``), the requests and the reading of the
answers. It prints nothing and has no command line of its own. Standard library only.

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
