"""T1040 (SEC-T1038-03) -- the plain check reads the permissions and projects of a fine-grained token.

Nobody has seen a real answer yet. The form here is the one in GitLab's source (commit 93c4c1e9c17b, 19.8.0-pre), see
the comment above ``read_granted`` in scripts/gitlab_token_permissions.py. So these tests prove what the script does
with such an answer, not that GitLab sends it. All runs go through main() against the stand-in of
test_gitlab_token_permissions.py: no real token, no address other than the local one.
"""
from __future__ import annotations

import datetime as dt
import re
import unittest

from tests.functional import test_gitlab_token_permissions as stand

M, P = stand.M, stand.P
SECRET_NUMBER, SECRET_GROUP = 918273645, 564738291
# The names in GitLab, each the key ``name`` of config/authz/permission_groups/assignable_permissions/**/*.yml at that
# commit. Written down by hand from the source, so that the rule in api_name() is compared with something else.
IN_GITLAB = {
    "Work Item": "read_work_item create_work_item update_work_item", "Label": "read_label create_label update_label",
    "Merge Request": "read_merge_request create_merge_request merge_merge_request approve_merge_request update_merge_request",
    "Pipeline": "read_pipeline create_pipeline", "Job": "read_job", "Branch": "read_branch create_branch protect_branch",
    "Repository Tag": "read_repository_tag create_repository_tag", "Release": "read_release create_release",
    "Member": "read_member", "Project": "read_project", "CI Config": "read_ci_config validate_ci_config", "Code": "push_code",
    "Commit": "create_commit", "Repository": "create_repository update_repository delete_repository",
    "Variable": "read_variable create_variable update_variable", "Deploy Key": "create_deploy_key",
    "Resource Access Token": "create_resource_access_token", "Webhook": "create_webhook",
    "Personal Access Token": "read_personal_access_token", "User": "read_user"}
NEEDED = [P.api_name(permission) for permission in P.NEEDED]
USER_PERMISSIONS = ["read_personal_access_token", "read_user"]


def entry(access: str, permissions: list, project=None, group=None) -> dict:
    return {"access": access, "permissions": permissions, "project_id": project, "group_id": group}


def for_project(permissions: list, number: int = SECRET_NUMBER) -> dict:
    return entry("selected_memberships", permissions, project=number)


THE_USER = entry("user", USER_PERMISSIONS)
GOOD = [THE_USER, for_project(NEEDED)]


def reply(granted, /, **over) -> dict:
    expires = (dt.date.today() + dt.timedelta(days=30)).isoformat()
    return {"id": 1, "name": "name-of-the-token", "revoked": False, "active": True, "scopes": ["granular"], "granular": True,
            "expires_at": expires, "granular_scopes": granted, **over}


class GrantedCase(stand.StandInCase):
    def check(self, answer: dict, main=M, module=P) -> tuple[int, list[str], str]:
        """(exit code, the warnings, the whole output) of the plain check."""
        stand_in = stand.StandIn(self_answer=(200, answer))
        code, out, err = self.run_mode(stand_in, main=main, module=module, argv=[])
        self.assertEqual([(method, path) for method, path, _ in stand_in.seen],
                         [("GET", "/api/v4/personal_access_tokens/self"), ("GET", "/api/v4/user")])
        self.assertEqual(err, "")
        for secret in (stand.TOKEN, str(SECRET_NUMBER), str(SECRET_GROUP), "name-of-the-token"):
            self.assertNotIn(secret, out)
        return code, re.findall(r"^gitlab-token-check: warning: (.+)$", out, re.M), out


class NameTests(unittest.TestCase):
    def test_every_permission_of_the_table_has_the_name_that_gitlab_gives_it(self):
        names = {name for listed in IN_GITLAB.values() for name in listed.split()}
        table = P.NEEDED + P.FORBIDDEN + P.USER_NEEDED
        self.assertEqual({P.api_name(permission) for permission in table}, names)
        self.assertEqual(len(names), len(table))  # no two permissions share a name
        for permission in table:
            self.assertIn(P.api_name(permission), IN_GITLAB[permission.split(": ")[0]].split(), permission)


class GoodTokenTests(GrantedCase):
    def test_exactly_the_table_and_the_two_user_permissions_is_exit_0(self):
        code, warnings, out = self.check(reply(GOOD))
        self.assertEqual((code, warnings), (0, []))
        self.assertIn("the token covers 1 single project(s), with 17 permission(s)\n", out)
        self.assertIn("the token covers the user itself, with 2 permission(s)\n", out)
        self.assertIn("result: ok (expiry, owner and the permissions that GitLab lists for the token only; "
                      "the role was not verified)\n", out)
        self.assertNotIn("form of the answer", out)

    def test_the_output_says_for_which_token_and_what_it_does_not_show(self):
        _, _, out = self.check(reply(GOOD))
        self.assertIn("the token of the gitlab server; a second token, for glab and git, has other permissions", out)
        self.assertIn("not checked: whether these are the right projects; look at the page of the token in GitLab\n", out)
        self.assertIn("a command in a comment can do with the rights of the token's user, a merge included", out)

    def test_several_projects_are_counted_and_not_named(self):
        code, _, out = self.check(reply([*GOOD, for_project(NEEDED, 5), for_project(NEEDED[::-1], 6)]))
        self.assertEqual(code, 0)
        self.assertIn("the token covers 3 single project(s), with 17 permission(s)\n", out)


class WarningTests(GrantedCase):
    def only(self, scopes: list, *expected: str) -> None:
        code, warnings, out = self.check(reply(scopes))
        self.assertEqual((code, warnings), (1, list(expected)))
        self.assertIn(f"result: {len(expected)} warning(s)\n", out)

    def test_each_forbidden_permission_is_named(self):
        for permission in P.FORBIDDEN:
            with self.subTest(permission=permission):
                name = P.api_name(permission)
                self.only([THE_USER, for_project([*NEEDED, name])],
                          f"forbidden permission: {permission} ({name}), for 1 single project(s)")

    def test_each_missing_permission_is_named(self):
        for permission in P.NEEDED:
            with self.subTest(permission=permission):
                name = P.api_name(permission)
                self.only([THE_USER, for_project([n for n in NEEDED if n != name])],
                          f"needed, but missing: {permission} ({name}), for 1 single project(s)")
        self.only([entry("user", ["read_personal_access_token"]), for_project(NEEDED)],
                  "needed, but missing: User: Read (read_user), for the user itself")

    def test_a_permission_outside_the_table_is_named_with_the_name_from_gitlab(self):
        self.only([THE_USER, for_project([*NEEDED, "delete_branch", "a_name_that_nobody_knows"])],
                  "permission outside the table: a_name_that_nobody_knows, for 1 single project(s)",
                  "permission outside the table: delete_branch, for 1 single project(s)")

    def test_a_permission_counts_only_where_it_belongs(self):
        self.only([entry("user", [*USER_PERMISSIONS, "read_project"]), for_project(NEEDED)],
                  "permission outside the table: Project: Read (read_project), for the user itself")
        self.only([THE_USER, for_project([*NEEDED, "read_user"])],
                  "permission outside the table: User: Read (read_user), for 1 single project(s)")

    def test_what_only_one_of_the_projects_has_or_lacks_is_named(self):
        self.only([*GOOD, for_project([*NEEDED[1:], "push_code"], 5)],
                  "forbidden permission: Code: Push (push_code), for 1 single project(s)",
                  "needed, but missing: Work Item: Read (read_work_item), for 1 single project(s)")

    def test_access_to_more_than_single_projects_is_a_warning(self):
        wide = {"all_memberships": "all groups and projects of its user", "personal_projects": "all personal projects of its user"}
        for access, text in wide.items():
            self.only([THE_USER, entry(access, NEEDED)], f"the token covers {text}; limit it to single projects")
        self.only([*GOOD, entry("selected_memberships", NEEDED, group=SECRET_GROUP)],
                  "the token covers 1 whole group(s); limit it to single projects")
        self.only([*GOOD, entry("instance", ["read_user"])],
                  "the token covers the whole GitLab server; limit it to single projects",
                  "permission outside the table: User: Read (read_user), for the whole GitLab server")

    def test_a_token_without_a_project_or_without_the_user_is_a_warning(self):
        self.only([THE_USER], "the token covers no project")
        self.only([for_project(NEEDED)], "needed, but missing: Personal Access Token: Read (read_personal_access_token), for the user itself",
                  "needed, but missing: User: Read (read_user), for the user itself")

    def test_hundreds_of_permissions_are_cut_and_the_forbidden_ones_come_first(self):
        many = [f"delete_thing_{'abcdefghij'[n // 10]}{n % 10}" for n in range(100)]
        code, warnings, _ = self.check(reply([THE_USER, for_project([*many, *NEEDED, "merge_merge_request"])]))
        self.assertEqual((code, len(warnings)), (1, 1 + P.MAX_LISTED + 1))
        self.assertIn("forbidden permission: Merge Request: Merge", warnings[0])
        self.assertEqual(warnings[-1], "60 more permission(s) outside the table")

    def test_a_further_scope_is_a_warning_also_one_that_is_right_for_a_legacy_token(self):
        for scope in ("sudo", "api"):
            code, warnings, _ = self.check(reply(GOOD, scopes=["granular", scope]))
            self.assertEqual(code, 1)
            self.assertEqual(warnings, [f"scope(s) next to the listed permissions: {scope}; create a token without them"])
        for scopes in (None, ["api"], [], "granular", [1]):
            code, warnings, _ = self.check(reply(GOOD, scopes=scopes))
            self.assertEqual((code, len(warnings)), (1, 1), scopes)
            self.assertIn("not that of a fine-grained token", warnings[0])


class CutTests(GrantedCase):
    def test_lines_about_what_the_token_covers_are_cut_with_a_word_about_it(self):
        projects = [for_project([*NEEDED, f"delete_thing{n}"], n) for n in range(1, P.MAX_LISTED + 4)]
        for scopes, more in ((projects, 3), (projects[:P.MAX_LISTED], 0)):
            _, _, out = self.check(reply(scopes))
            self.assertEqual(out.count(": the token covers 1 single project(s), with 18 permission(s)\n"), P.MAX_LISTED)
            self.assertEqual(out.count("what the token covers: 3 more line(s) are not shown\n"), 1 if more else 0)
            self.assertEqual("not shown" in out, bool(more))


class NoRightToReadTests(stand.StandInCase):
    """Without one of the two user permissions GitLab answers 403 to a request of the plain check."""

    def test_a_403_names_the_two_user_permissions_and_shows_no_text_of_the_server(self):
        for path in ("/personal_access_tokens/self", "/user"):
            stand_in = stand.StandIn(self_answer=(200, reply(GOOD)))
            normal = stand_in.api
            stand_in.api = lambda method, asked, body, path=path, normal=normal: (
                (403, {"error": "insufficient_granular_scope", "error_description": f"text of the server {stand.TOKEN}"})
                if asked == path else normal(method, asked, body))
            code, out, err = self.run_mode(stand_in, argv=[])
            self.assertEqual(code, 2)
            self.assertEqual(err, f"gitlab-token-check: error: GET {path} failed: HTTP 403; if this is a fine-grained token, it needs "
                                  f"the user permissions '{P.USER_NEEDED[0]}' and '{P.USER_NEEDED[1]}' for this check\n")
            self.assertNotIn("text of the server", out + err)

    def test_another_status_does_not_name_them(self):
        code, _, err = self.run_mode(stand.StandIn(self_answer=(401, {"message": "401 Unauthorized"})), argv=[])
        self.assertEqual((code, err), (2, "gitlab-token-check: error: GET /personal_access_tokens/self failed: HTTP 401\n"))


class UnknownFormTests(GrantedCase):
    """Whatever is not exactly as expected is a warning, next to a good entry as well, and shows no value."""

    def test_an_unknown_entry_is_never_read_as_good(self):
        good = for_project(NEEDED)
        cases = {
            "another key": {**good, "namespace": "group-name"}, "a key less": {k: v for k, v in good.items() if k != "group_id"},
            "not an object": "read_job", "nothing": None, "an unknown access": {**good, "access": "some_memberships"},
            "access is a list": {**good, "access": ["user"]}, "both numbers": {**good, "group_id": SECRET_GROUP},
            "no number": {**good, "project_id": None}, "a number for the user": {**good, "access": "user"},
            "a number for all": {**good, "access": "all_memberships"}, "the number is a text": {**good, "project_id": str(SECRET_NUMBER)},
            "the number is true": {**good, "project_id": True}, "the number is 0": {**good, "project_id": 0},
            "permissions is a text": {**good, "permissions": "read_job"}, "no permission": {**good, "permissions": []},
            "the names of the form": {**good, "permissions": list(P.NEEDED)}, "objects": {**good, "permissions": [{"name": "read_job"}]},
            "a control character": {**good, "permissions": [*NEEDED, "read_job\n"]}}
        for what, unknown in cases.items():
            with self.subTest(what=what):
                code, warnings, out = self.check(reply([*GOOD, unknown]))
                self.assertEqual((code, len(warnings)), (1, 1), warnings)
                self.assertTrue(warnings[0].startswith("permissions NOT checked completely: "), warnings[0])
                self.assertTrue(warnings[0].endswith("open an issue in the emage.code project with the lines 'form of the answer'"),
                                "the line was cut")
                self.assertIn("form of the answer, without values: {granular: boolean", out)
                self.assertIn("were NOT checked completely\n", out)
                self.assertNotIn("group-name", out)

    def test_an_unknown_list_is_never_read_as_good(self):
        for scopes in (None, [], {}, "x", 1, {"user": USER_PERMISSIONS}):
            code, warnings, out = self.check(reply(scopes))
            self.assertEqual(code, 1, scopes)
            self.assertIn("empty or not a list", warnings[0])
            self.assertIn("form of the answer", out)
        for granular in (None, False, "true", 1):
            code, warnings, _ = self.check(reply(GOOD, granular=granular))
            self.assertEqual((code, len(warnings)), (1, 1), granular)
            self.assertIn("does not say that the token is fine-grained", warnings[0])

    def test_a_server_that_sends_no_list_is_a_warning_and_there_is_nothing_to_report(self):
        code, warnings, out = self.check({k: v for k, v in reply([]).items() if k != "granular_scopes"})
        self.assertEqual((code, len(warnings)), (1, 1))
        self.assertTrue(warnings[0].startswith("permissions NOT checked completely: GitLab did not send the list"), warnings[0])
        self.assertTrue(warnings[0].endswith("older than version 19.5 does not send it; compare them in GitLab"), warnings[0])
        for text in ("form of the answer", "open an issue"):
            self.assertNotIn(text, out)

    def test_a_forbidden_permission_is_named_next_to_an_unknown_entry_and_nothing_is_called_missing(self):
        code, warnings, _ = self.check(reply([for_project(["push_code"]), "?"]))
        self.assertEqual((code, len(warnings)), (1, 2))
        self.assertIn("forbidden permission: Code: Push", warnings[1])

    def test_the_form_shows_names_of_keys_and_types_only(self):
        unknown = {"access": "value-a", "permissions": {"read": True}, "Group/Project": 1, "acme": None, stand.TOKEN: 2.5}
        _, _, out = self.check(reply([unknown]))
        lines = re.findall(r"^gitlab-token-check: form of the answer, without values: (.+)$", out, re.M)
        self.assertEqual(" ".join(lines), "{granular: boolean, granular_scopes: list of {access: string, permissions: {read: "
                                          "boolean}, (3 other key(s)): null or number}, scopes: list of string}")
        self.assertNotIn("value-a", out)
        self.assertNotIn("acme", out)

    def test_a_list_by_the_name_of_a_group_does_not_show_the_name(self):
        _, _, out = self.check(reply({"acme": {"permissions": ["read_job"]}}))
        self.assertNotIn("acme", out)
        self.assertIn("granular_scopes: {(1 other key(s)): {permissions: list of string}}", out)

    def test_the_form_of_a_large_or_deep_answer_stays_short(self):
        deep: object = 1
        for _ in range(50):
            deep = {"a": [deep]}
        words = sorted(P.FORM_KEYS)
        _, _, out = self.check(reply([deep, *({first: 1, second: 1} for first in words for second in words)]))
        self.assertEqual(out.count("form of the answer, without values"), P.MAX_FORM_LINES)
        self.assertRegex(out, r"form of the answer: [1-9]\d* more line\(s\) are not shown\n")
        self.assertLess(len(out), 4000)
        _, _, out = self.check(reply(["?"]))
        self.assertNotIn("not shown", out)
        objects: object = 1
        for _ in range(50):
            objects = {"group": objects}
        _, _, out = self.check(reply([objects]))
        self.assertIn("granular_scopes: list of {group: {group: {...}}}", out)

    def test_the_token_in_the_answer_is_not_printed(self):
        for scopes in ([THE_USER, for_project([*NEEDED, stand.TOKEN])], [{stand.TOKEN: stand.TOKEN}], stand.TOKEN):
            self.assertEqual(self.check(reply(scopes))[0], 1)  # check() looks for the token
        small = stand.TOKEN.lower().replace("-", "_")  # has the form of a permission
        code, out, _ = self.run_with_token(small, reply([THE_USER, for_project([*NEEDED, small])]))
        self.assertEqual(code, 1)
        self.assertIn("permission outside the table: [redacted], for", out)
        self.assertNotIn(small, out)

    def run_with_token(self, token: str, answer: dict) -> tuple[int, str, str]:
        with stand.mock.patch.object(stand, "TOKEN", token):
            return self.run_mode(stand.StandIn(self_answer=(200, answer)), argv=[])


class LegacyTokenTests(GrantedCase):
    def test_a_legacy_token_is_not_compared_and_gets_no_new_line(self):
        answer = reply([], scopes=["api"], granular=False)
        del answer["granular_scopes"]
        with stand.mock.patch.object(P, "read_granted", side_effect=AssertionError):
            code, warnings, out = self.check(answer)
        self.assertEqual((code, warnings), (0, []))
        self.assertEqual([line.removeprefix("gitlab-token-check: ").split(":")[0] for line in out.splitlines()],
                         ["token source", "GitLab API", "token owner", "scopes", "expires", "role", "result"])
        self.assertIn("result: ok (scope, expiry and owner only; the role was not verified)\n", out)


if __name__ == "__main__":
    unittest.main()
