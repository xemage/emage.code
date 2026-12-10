"""T676 -- docs/wiki/mcp-pin-bump-checklist.md is the maintained checklist for the register items it names.

The document must name every register id it closes, point only at files that exist, be linked from the short
policies (PREREQUISITES.md, mcp-servers.md, servers.yaml) and keep the two unverified live-check sections.
Each rule has a mutation proof on the checker's input.
"""
from __future__ import annotations

import re
import unittest

from tests._helpers.repo import repo_root

ROOT = repo_root()
DOC = ROOT / "docs" / "wiki" / "mcp-pin-bump-checklist.md"
IDS = ("SEC-T646-03", "SEC-T646-04", "SEC-T646-05", "SEC-T646-06", "SEC-T655-06", "SEC-T655-07", "SEC-T658-02",
       "SEC-014", "T638-L-2", "T638-L-8", "K-17", "K-20", "SEC-T675-03", "SEC-T675-09", "SEC-T860-01", "SEC-T860-02")
# docs/artifacts/brave-audit-acceptance-v4.md (T808, the user's acceptance of 2026-11-12 for v11.0.0 only) is the newest
# record; v3 (T712, the user's renewal of 2026-11-01) set the seven advisories and the one expiry, which v4 leaves unchanged.
# Both are historical since T851 (plan-173, 2026-11-19): the seven were scoped to HISTORICAL_PIN, the bump to 2.1.5 voided
# them, and 2.1.5 audits clean, as does 2.2.0 (T924, plan-209, 2026-11-29). The release gate accepts exactly
# CURRENT_ACCEPTS (none); a new acceptance needs the
# user's decision and a new artifact, and is added both here and to the checklist.
GHSA = ("GHSA-6qxp-vccf-f47h", "GHSA-22jm-h49p-29qw", "GHSA-6prh-2h8m-c8cw", "GHSA-46jr-4wx8-v453", "GHSA-rvq5-wwqv-78pq",
        "GHSA-f897-62hf-6gxq", "GHSA-mrhx-c7xc-m3w5")
EXPIRY = "2027-01-30"
HISTORICAL_PIN = "@brave/brave-search-mcp-server@2.1.4"
CURRENT_ACCEPTS: dict[str, tuple[str, str]] = {}  # advisory -> (expiry, package@version) the release gate must accept
GATE = "`python3 scripts/audit-mcp-pins.py audit --audit-level high --signatures`"
ACCEPTANCE = ROOT / "docs" / "artifacts" / "brave-audit-acceptance-v4.md"
PRIOR_ACCEPTANCE = ROOT / "docs" / "artifacts" / "brave-audit-acceptance-v3.md"  # immutable; still checked below
WARNING = "Never run `opencode debug config` with your real home"
REQUIRED_PHRASES = ("audit-mcp-pins.py audit", "audit-mcp-pins.py provenance", "--generate-hashes", "--require-hashes",
                    "Browser security version", "Blocked-origins re-check", "One-time live checks",
                    "opencode agent list", "(unverified)", WARNING, "ci_images_reviewed_on", "--only-binary=:all:", "--exclude-newer",
                    "brave-audit-acceptance-v4.md", "SEC-T676-11", "SEC-T676-14", "seven days before",
                    "audit-mcp-pins.py age", "**7 days**", "the option may only raise it", "services_limit = 0", "gitlab-runner --version",
                    "gitlab-runner lint --config /etc/gitlab-runner/config.toml", "journalctl -u gitlab-runner",
                    "Out-of-cycle trigger", "the ceiling, not the cadence")
LINKS = {
    "implementation/PREREQUISITES.md": "docs/wiki/mcp-pin-bump-checklist.md",
    "docs/wiki/mcp-servers.md": "mcp-pin-bump-checklist",
    "implementation/knowledge/mcp/servers.yaml": "docs/wiki/mcp-pin-bump-checklist.md",
}


def brave_pin() -> str:
    """The pinned brave package@version of servers.yaml (SEC-T676-11)."""
    spec = re.search(r"@brave/brave-search-mcp-server@\d+\.\d+\.\d+", (ROOT / "implementation/knowledge/mcp/servers.yaml").read_text(encoding="utf-8"))
    assert spec, "brave pin not found in servers.yaml"
    return spec.group(0)


def audit_script():
    """The real scripts/audit-mcp-pins.py, loaded as a module (its parser and its acceptance check)."""
    import importlib.util
    import sys
    spec = importlib.util.spec_from_file_location("audit_mcp_pins_chk", ROOT / "scripts" / "audit-mcp-pins.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["audit_mcp_pins_chk"] = mod
    spec.loader.exec_module(mod)
    return mod


def current_npm_pins() -> set[str]:
    mod = audit_script()
    return {f"{p.name}@{p.version}" for p in mod.load_pins(mod.SERVERS_YAML) if p.kind == "npm"}


def accept_problems(text: str, expected: dict[str, tuple[str, str]], pins: set[str]) -> list[str]:
    """Every `--accept` of the text: exactly the expected advisories, each with its expiry, scoped to its package@version,
    and that package@version a pin of `pins` (SEC-T676-11: a bumped pin voids an acceptance; an unscoped `GHSA:DATE` is
    the old, global form and is refused). `GHSA-xxxx-...` is the syntax placeholder."""
    found = re.findall(r"--accept (GHSA-(?!xxxx)[a-z0-9-]+):(\d{4}-\d{2}-\d{2}):(\S+?)(?=[\s`]|$)", text)
    out = []
    if sorted(i for i, _, _ in found) != sorted(expected):
        out.append(f"the release gate accepts {sorted(i for i, _, _ in found)}, expected exactly {sorted(expected)}")
    if len(re.findall(r"--accept GHSA-(?!xxxx)", text)) != len(found):
        out.append("an --accept in the text lacks the :<package>@<version> scope")
    out += [f"{i} expires {d}, expected {expected[i][0]}" for i, d, _ in found if i in expected and d != expected[i][0]]
    out += [f"{i} is scoped to {pkg}, expected {expected[i][1]}" for i, _, pkg in found if i in expected and pkg != expected[i][1]]
    out += [f"{i} names {pkg}, which is not a current npm pin" for i, _, pkg in found if pkg not in pins]
    return out


def gate_problems(text: str) -> list[str]:
    """The checklist's release gate: the high audit with signatures, accepting exactly CURRENT_ACCEPTS (T851: none)."""
    out = [] if GATE in text else [f"the release gate command {GATE} is missing"]
    return out + accept_problems(text, CURRENT_ACCEPTS, current_npm_pins())


def historical_problems(text: str) -> list[str]:
    """An acceptance artifact of the 2.1.4 pin: exactly the seven advisories, the one expiry, scoped to HISTORICAL_PIN."""
    return accept_problems(text, {g: (EXPIRY, HISTORICAL_PIN) for g in GHSA}, {HISTORICAL_PIN})


def young_problems(text: str) -> list[str]:
    """SEC-T860-01: every `--allow-young` of the checklist names a current npm pin and a reason, and the filesystem pin
    of T859 is recorded as the first exception while it is pinned."""
    found = re.findall(r"--allow-young (?!<)(\S+?@\d+\.\d+\.\d+[^:\s`]*):([^`\n]*)", text)
    pins = current_npm_pins()
    out = [f"--allow-young names {spec}, which is not a current npm pin" for spec, _ in found if spec not in pins]
    out += [f"--allow-young {spec} has no reason" for spec, reason in found if not reason.strip()]
    first = "@modelcontextprotocol/server-filesystem@2.4.0"
    if first in pins and (first not in {spec for spec, _ in found} or "the first exception" not in text):
        out.append(f"{first} is not recorded as the first minimum-age exception")
    return out


AUDITED_LOCKS = ("implementation/runtime/security/requirements-mcp-server.lock.txt",
                 "implementation/runtime/memory/requirements-mcp-server.lock.txt",
                 "ci/requirements-ci.txt", "ci/requirements-gate.txt", "ci/requirements-release.txt")


def audit_scope_problems(text: str) -> list[str]:
    """T880: section 2's audit-scope item runs pip-audit on every runtime and every CI lock (ci/requirements-*.txt)."""
    section = text.split("## 2. ", 1)[-1].split("\n## 3. ", 1)[0]
    item = re.search(r"^- \*\*Audit scope[^\n]*", section, re.M)
    if not item:
        return ["section 2 has no audit-scope item naming the locks pip-audit covers"]
    out = [] if "pip-audit" in item.group(0) else ["the audit-scope item does not run pip-audit"]
    on_disk = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "ci").glob("requirements-*.txt"))
    for lock in sorted(set(AUDITED_LOCKS) | set(on_disk)):
        if f"`{lock}`" not in item.group(0):
            out.append(f"the audit-scope item does not name {lock}")
    return out


def problems(text: str) -> list[str]:
    out = [f"missing id {i}" for i in IDS if i not in text]
    out += [f"missing phrase {p!r}" for p in REQUIRED_PHRASES if p not in text]
    if re.search(r"HOME=\$\(mktemp[^\n]*\$HOME/", text) or re.search(r"HOME=\$\(mktemp", text):
        out.append("the isolated opencode command expands $HOME in the calling shell (SEC-T676-01): use t=$(mktemp -d) first")
    out += gate_problems(text)
    out += young_problems(text)
    out += audit_scope_problems(text)
    for path in set(re.findall(r"`((?:scripts|ci|tests|implementation|docs)/[A-Za-z0-9_./*<>-]+)`", text)):
        if "*" in path or "<" in path or path.endswith("/"):
            continue
        if not (ROOT / path.rstrip(".,")).exists():
            out.append(f"referenced path does not exist: {path}")
    return out


def secret_findings(text: str) -> list[str]:
    patterns = (r"glpat-", r"ctx7sk-", r"ghp_", r"sk-[A-Za-z0-9]{10,}", r"Bearer ", r"(?i)authorization:", r"\b[0-9a-f]{32,}\b")
    return [p for p in patterns if re.search(p, text)]


class TestChecklist(unittest.TestCase):
    def setUp(self):
        self.text = DOC.read_text(encoding="utf-8")

    def test_the_document_is_complete_and_its_paths_exist(self):
        self.assertEqual(problems(self.text), [])

    def test_it_is_linked_from_the_short_policies(self):
        for rel, needle in LINKS.items():
            with self.subTest(rel=rel):
                self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"))

    def test_it_has_no_secret_looking_value(self):
        self.assertEqual(secret_findings(self.text), [])
        for artifact in (ROOT / "docs/artifacts/brave-audit-acceptance-v1.md", ROOT / "docs/artifacts/brave-audit-acceptance-v2.md", PRIOR_ACCEPTANCE, ACCEPTANCE):
            self.assertEqual(secret_findings(artifact.read_text(encoding="utf-8")), [])

    def test_the_secret_check_catches_each_shape(self):
        for sample in ("glpat-abcdefghijklmnopqrst", "ctx7sk-0000", "ghp_" + "a" * 20, "Authorization: Bearer abc",
                       "Bearer ctx7", "authorization: x", "sk-" + "A" * 12, "0123456789abcdef" * 3):
            with self.subTest(sample=sample):
                self.assertTrue(secret_findings("text " + sample + " more"), sample)
        self.assertEqual(secret_findings("sha256:0a1b2c3d... GHSA-6qxp-vccf-f47h `Bearer`-less prose"), [])

    V3_NEEDLES = (EXPIRY, "Renew + force stdio (Recommended)", "BRAVE_MCP_TRANSPORT=http", "BRAVE_MCP_HOST",
                  "--transport stdio", "brave-audit-acceptance-v2.md", "**Based on**", "devops-engineer")
    # T808: the user's words for v11.0.0 as plan-155 and plan-158 record them, the plan as shown, and the scope.
    V4_NEEDLES = (EXPIRY, "Keep the acceptance (Recommended)",
                  "If there is an easy and good replacement for it, replace it, otherwise Accept for v11.0.0",
                  "> 1. Keep the acceptance", "v11.0.0 only", "Remove Brave entirely", "Audit Tavily and Exa first",
                  "owner devops-engineer; fix: bump to the first Brave release above 2.1.4; deadline 2027-01-30 or that release, whichever comes first",
                  "BRAVE_MCP_TRANSPORT=http", "BRAVE_MCP_HOST", "--transport stdio", "brave-audit-acceptance-v3.md",
                  "brave-replacement-scouting-v1.md", "plan-155-v11-release-decisions.md", "**Based on**", "devops-engineer")
    ACCEPT_PATTERN = r"--accept (GHSA-[a-z0-9]{4}-[a-z0-9]{4}-[a-z0-9]{4}:\d{4}-\d{2}-\d{2}:\S+?)(?=[\s`]|$)"

    def test_the_acceptance_artifacts_keep_the_historical_record_and_the_decision(self):
        """The newest record (v4) and the immutable one before it (v3): the same seven, scoped to the 2.1.4 pin."""
        for path, needles in ((ACCEPTANCE, self.V4_NEEDLES), (PRIOR_ACCEPTANCE, self.V3_NEEDLES)):
            with self.subTest(artifact=path.name):
                artifact = path.read_text(encoding="utf-8")
                self.assertEqual(historical_problems(artifact), [])
                for needle in GHSA + needles:
                    self.assertIn(needle, artifact)
        self.assertEqual(re.findall(self.ACCEPT_PATTERN, ACCEPTANCE.read_text(encoding="utf-8")),
                         re.findall(self.ACCEPT_PATTERN, PRIOR_ACCEPTANCE.read_text(encoding="utf-8")))

    def test_the_checklist_accepts_only_current_pins_and_no_void_acceptance(self):
        """T851: the bump voided the seven; the checklist names no --accept for any brave version other than the pin."""
        self.assertNotEqual(brave_pin(), HISTORICAL_PIN)
        self.assertNotIn(HISTORICAL_PIN, current_npm_pins())
        self.assertEqual(re.findall(self.ACCEPT_PATTERN, self.text), [f"{g}:{d}:{p}" for g, (d, p) in CURRENT_ACCEPTS.items()])
        for spec in re.findall(self.ACCEPT_PATTERN, self.text):
            if "@brave/" in spec:
                self.assertTrue(spec.endswith(":" + brave_pin()), spec)

    def test_the_acceptance_artifact_expiry_is_within_ninety_days_of_the_decision(self):
        """SEC-T676-11: the script refuses a date more than 90 days out; each recorded decision must respect the same bound."""
        import datetime as dt
        for path in (ACCEPTANCE, PRIOR_ACCEPTANCE):
            with self.subTest(artifact=path.name):
                artifact = path.read_text(encoding="utf-8")
                decision = dt.date.fromisoformat(re.search(r"\*\*Date\*\*: (\d{4}-\d{2}-\d{2})", artifact).group(1))
                expiry = dt.date.fromisoformat(EXPIRY)
                self.assertLessEqual((expiry - decision).days, 90)
                self.assertGreater(expiry, decision)

    def test_the_current_acceptance_is_the_newest_version_and_the_script_names_it(self):
        """T808: a newer record must move ACCEPTANCE, the checklist and the script's usage text with it."""
        versions = sorted(int(re.search(r"-v(\d+)\.md$", p.name).group(1)) for p in ACCEPTANCE.parent.glob("brave-audit-acceptance-v*.md"))
        self.assertEqual(ACCEPTANCE.name, f"brave-audit-acceptance-v{versions[-1]}.md")
        self.assertEqual(versions, list(range(1, versions[-1] + 1)))
        script = (ROOT / "scripts" / "audit-mcp-pins.py").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r"brave-audit-acceptance-v\d+\.md", script)), {ACCEPTANCE.name})

    def test_mutation_a_record_without_the_users_words_or_with_a_moved_expiry_is_detected(self):
        artifact = ACCEPTANCE.read_text(encoding="utf-8")
        self.assertTrue(all(n in artifact for n in self.V4_NEEDLES))
        self.assertFalse(all(n in artifact.replace("Keep the acceptance (Recommended)", "Keep it") for n in self.V4_NEEDLES))
        moved = artifact.replace("GHSA-mrhx-c7xc-m3w5:2027-01-30:", "GHSA-mrhx-c7xc-m3w5:2027-02-11:")
        self.assertNotEqual(moved, artifact)
        self.assertTrue(any("expires" in p for p in historical_problems(moved)))
        rescoped = artifact.replace(f"GHSA-mrhx-c7xc-m3w5:2027-01-30:{HISTORICAL_PIN}", f"GHSA-mrhx-c7xc-m3w5:2027-01-30:{brave_pin()}")
        self.assertNotEqual(rescoped, artifact)
        self.assertTrue(any("is scoped to" in p for p in historical_problems(rescoped)))

    def test_the_gate_command_parses_and_the_script_refuses_the_void_acceptances(self):
        """The documented acceptances (T851: none) pass the real parser and check; the seven of the 2.1.4 pin, from the
        newest artifact, are refused by the real script now that the pin is no longer 2.1.4 (T851: 2.1.5; T924: 2.2.0; a
        bumped pin voids its acceptance)."""
        import datetime as dt
        mod = audit_script()
        pins = mod.load_pins(mod.SERVERS_YAML)
        today = dt.date(2026, 11, 19)
        specs = re.findall(r"--accept (GHSA-(?!xxxx)\S+?(?=[\s`]|$))", self.text)
        self.assertEqual(len(specs), len(CURRENT_ACCEPTS))
        keyed = mod.check_acceptances([mod.parse_accept(s) for s in specs], pins, today)
        self.assertEqual({k[0] for k in keyed}, set(CURRENT_ACCEPTS))
        void = re.findall(self.ACCEPT_PATTERN, ACCEPTANCE.read_text(encoding="utf-8"))
        self.assertEqual(len(void), len(GHSA))
        for spec in void:
            with self.subTest(spec=spec):
                with self.assertRaisesRegex(mod.AuditError, "is not a current npm pin"):
                    mod.check_acceptances([mod.parse_accept(spec)], pins, today)

    def _with_accept(self, spec: str) -> str:
        self.assertEqual(self.text.count(GATE), 1)
        return self.text.replace(GATE, GATE[:-1] + f" --accept {spec}`")

    def test_mutation_an_unscoped_void_or_foreign_acceptance_is_detected(self):
        unscoped = self._with_accept("GHSA-rvq5-wwqv-78pq:2027-01-30")
        self.assertTrue(any("lacks the" in p for p in problems(unscoped)))
        for spec in (f"GHSA-46jr-4wx8-v453:2027-01-30:{HISTORICAL_PIN}", "GHSA-46jr-4wx8-v453:2027-01-30:@brave/brave-search-mcp-server@2.1.3",
                     "GHSA-46jr-4wx8-v453:2027-01-30:left-pad@1.3.0"):
            with self.subTest(spec=spec):
                self.assertTrue(any("not a current npm pin" in p for p in problems(self._with_accept(spec))))

    def test_mutation_an_acceptance_not_in_the_list_or_with_a_wrong_expiry_or_scope_is_detected(self):
        current = self._with_accept(f"GHSA-46jr-4wx8-v453:2027-01-30:{brave_pin()}")
        self.assertTrue(any("accepts" in p for p in problems(current)))
        self.assertFalse(any("not a current npm pin" in p for p in problems(current)))
        listed = {"GHSA-46jr-4wx8-v453": (EXPIRY, brave_pin())}
        self.assertEqual(accept_problems(current, listed, current_npm_pins()), [])
        self.assertTrue(any("expires" in p for p in accept_problems(current, {"GHSA-46jr-4wx8-v453": ("2027-01-01", brave_pin())}, current_npm_pins())))
        other_pin = sorted(current_npm_pins() - {brave_pin()})[0]
        self.assertTrue(any("is scoped to" in p for p in accept_problems(current, {"GHSA-46jr-4wx8-v453": (EXPIRY, other_pin)}, current_npm_pins())))

    def test_mutation_a_weakened_gate_command_is_detected(self):
        weak = self.text.replace(GATE, "`python3 scripts/audit-mcp-pins.py audit --audit-level high`")
        self.assertNotEqual(weak, self.text)
        self.assertTrue(any("release gate command" in p for p in problems(weak)))

    def test_the_opencode_warning_and_the_safe_command_are_present(self):
        self.assertIn(WARNING, self.text)
        self.assertIn('t=$(mktemp -d); env -i PATH="$PATH" HOME="$t" XDG_CONFIG_HOME="$t/.config"', self.text)
        self.assertEqual(problems(self.text), [])

    def test_mutation_the_leaky_opencode_command_is_detected(self):
        bad = self.text.replace('t=$(mktemp -d); env -i PATH="$PATH" HOME="$t" XDG_CONFIG_HOME="$t/.config"',
                                'env -i PATH="$PATH" HOME=$(mktemp -d) XDG_CONFIG_HOME=$HOME/.config')
        self.assertNotEqual(bad, self.text)
        self.assertTrue(any("SEC-T676-01" in p for p in problems(bad)))

    def test_mutation_a_missing_warning_is_detected(self):
        self.assertTrue(any("missing phrase" in p for p in problems(self.text.replace(WARNING, "Be careful"))))

    def test_mutation_a_dropped_id_is_detected(self):
        self.assertIn("missing id SEC-T655-07", problems(self.text.replace("SEC-T655-07", "SEC-T655-0x")))

    def test_the_minimum_age_exceptions_name_current_pins(self):
        """T924: the bump to 2.2.0 (10 days old when pinned) voided the brave exception of 2.1.5; the filesystem one stays."""
        self.assertEqual(young_problems(self.text), [])
        self.assertEqual(len(re.findall(r"--allow-young (?!<)", self.text)), 1)
        self.assertEqual(re.findall(r"--allow-young (?!<)(\S+?):", self.text), ["@modelcontextprotocol/server-filesystem@2.4.0"])
        self.assertNotIn("--allow-young @brave/", self.text)

    def test_mutation_a_stale_or_dropped_young_exception_is_detected(self):
        stale = self.text.replace("--allow-young @modelcontextprotocol/server-filesystem@2.4.0:",
                                  "--allow-young @modelcontextprotocol/server-filesystem@2.3.0:")
        self.assertNotEqual(stale, self.text)
        self.assertTrue(any("not a current npm pin" in p for p in problems(stale)))
        voided = self.text + "\nCheck: `--allow-young @brave/brave-search-mcp-server@2.1.5:T851 provenance, clean audit, diff read`.\n"
        self.assertIn("--allow-young names @brave/brave-search-mcp-server@2.1.5, which is not a current npm pin", problems(voided))
        dropped = self.text.replace("--allow-young @modelcontextprotocol/server-filesystem@2.4.0:", "--allow-young-x ")
        self.assertTrue(any("first minimum-age exception" in p for p in problems(dropped)))

    def test_mutation_dropping_the_age_rule_is_detected(self):
        for phrase in ("**7 days**", "audit-mcp-pins.py age", "the option may only raise it"):
            with self.subTest(phrase=phrase):
                self.assertIn(f"missing phrase {phrase!r}", problems(self.text.replace(phrase, "x")))

    def test_mutation_dropping_the_runner_checks_is_detected(self):
        for phrase in ("gitlab-runner --version", "Out-of-cycle trigger", "journalctl -u gitlab-runner"):
            with self.subTest(phrase=phrase):
                self.assertIn(f"missing phrase {phrase!r}", problems(self.text.replace(phrase, "x")))

    def test_mutation_a_dead_path_is_detected(self):
        bad = self.text.replace("`ci/requirements-ci.in`", "`ci/requirements-cx.in`")
        self.assertNotEqual(bad, self.text)
        self.assertTrue(any("does not exist" in p for p in problems(bad)))

    def test_mutation_a_ci_lock_dropped_from_the_audit_scope_is_detected(self):
        for lock in ("ci/requirements-ci.txt", "ci/requirements-gate.txt", "ci/requirements-release.txt"):
            with self.subTest(lock=lock):
                head, _, tail = self.text.partition("- **Audit scope")
                line, nl, rest = tail.partition("\n")
                bad = head + "- **Audit scope" + line.replace(f"`{lock}`", "x") + nl + rest
                self.assertNotEqual(bad, self.text)
                self.assertIn(f"the audit-scope item does not name {lock}", problems(bad))

    def test_mutation_a_dropped_section_is_detected(self):
        self.assertTrue(problems(self.text.replace("One-time live checks", "Checks")))


if __name__ == "__main__":
    unittest.main()
