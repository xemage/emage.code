"""Arm B agent for the Terminal-Bench delta harness (T419, repaired in T992).

``EmageCodeClaudeCode`` is a **minimal** subclass of Harbor's built-in
``ClaudeCode`` agent (``harbor.agents.installed.claude_code.ClaudeCode``). It
overrides exactly one method -- ``setup()`` -- to copy what emage.code installs
into a project into the task workspace (``/app``, Terminal-Bench's standard
task ``WORKDIR`` -- see ``docs/benchmarks/tb-delta-runner.md`` for how this was
confirmed) before the stock agent's own ``setup()``/``run()`` do anything else.

What is uploaded, and where it goes:

* ``.claude/``  -> ``/app/.claude``
* ``.mcp.json`` -> ``/app/.mcp.json``
* ``AGENTS.md`` -> ``/app/AGENTS.md``
* ``CLAUDE.md`` -> ``/app/CLAUDE.md``

Where it comes from: the folder named by the environment variable
``TB_DELTA_PROJECTION_ROOT``, an absolute path. ``scripts/tb-delta.sh`` sets
it to a temporary folder (removed when the script ends) that it fills with
``git archive`` of one commit
(``--projection-ref``, default ``HEAD``) and from which it removes
``.claude/settings.json``, which belongs to the user and is not installed. So
arm B never sees uncommitted files or the user's own settings. If the variable
is unset, or is not an absolute path to an existing folder, ``setup()`` raises
``ValueError``; a missing file raises ``FileNotFoundError``. Nothing is
uploaded in either case, and there is no fallback to the working tree.

Nothing else is overridden. ``run()`` (the actual `claude` CLI invocation,
its flags, its model resolution, its env-var handling) is inherited
byte-for-byte from ``ClaudeCode``. This is deliberate: the ONLY behavioral
difference between Arm A (``-a claude-code``) and Arm B
(``-a scripts.tb_delta_agent:EmageCodeClaudeCode``) is that Arm B's
workspace has the projection files present before the agent starts --
"Workspace: bare | emage.code projection applied", per
``docs/plans/plan-035-roadmap-v7-ground-up.md`` §2.2.1's arm table. Everything
else (model, CLI flags, timeouts, resources, dataset, `-k`) is controlled
identically by ``scripts/tb-delta.sh`` for both arms and is not touched here.

Why subclassing rather than one of Harbor's ``--skill``/``--mcp-config``
flags: those flags exist and were considered, but they only cover two of the
projection's five parts (Claude Code Skills and MCP servers) -- they have no
mechanism for project-scoped subagents (``.claude/agents/``), slash commands
(``.claude/commands/``), or path-scoped rules (``.claude/rules/``). Custom
agent subclassing is Harbor's own documented mechanism for exactly this case
(``BaseInstalledAgent``/``BaseAgent`` subclassing, cited in plan-035 §2.2.1
and confirmed against the installed Harbor 0.21.0 source at
``harbor/agents/installed/base.py`` and ``harbor/agents/base.py`` -- see the
runner doc for the full research trail). It also has the useful property that
the *only* CLI-visible difference between the two arms' ``harbor run``
invocations is the ``--agent`` value itself, which keeps
``scripts/tb-delta.sh``'s config-diff proof (criterion 2) simple to reason
about.

Docker layer used to place the files: ``BaseEnvironment.upload_dir`` /
``upload_file`` (the same primitives Harbor's own skill-injection path uses
internally, see ``harbor/trial/trial.py::_upload_injected_skills``) -- not a
shell hack, not a modified task Dockerfile, not a bind mount. The task's own
``environment/Dockerfile`` is never read or modified by this module.
"""

from __future__ import annotations

import os
from pathlib import Path

from harbor.agents.installed.claude_code import ClaudeCode
from harbor.environments.base import BaseEnvironment

PROJECTION_ROOT_ENV = "TB_DELTA_PROJECTION_ROOT"

# Terminal-Bench task images consistently set `WORKDIR /app` (verified across
# the local task cache at ~/.cache/harbor/tasks/packages/terminal-bench/*/
# environment/Dockerfile, per T417/T418's prior work; also the `cwd` Claude
# Code itself records in its session transcripts, per
# harbor/agents/installed/claude_code.py's `"-app"` project-dir slug). This is
# the task's own workspace, not a Harbor-internal path -- copying into it adds
# files an agent operating in that workspace would see, exactly the
# "workspace: bare | projection applied" difference plan-035 §2.2.1 specifies.
WORKSPACE_DIR = "/app"
UPLOAD_DIRS = (".claude",)
UPLOAD_FILES = (".mcp.json", "AGENTS.md", "CLAUDE.md")


def projection_root() -> Path:
    """The folder to upload from; ValueError if the variable is not usable."""
    value = os.environ.get(PROJECTION_ROOT_ENV)
    if not value:
        raise ValueError(
            f"{PROJECTION_ROOT_ENV} is not set -- Arm B needs the folder that "
            "scripts/tb-delta.sh fills with `git archive` of the projection "
            "commit. Runner defect, not a task-level failure."
        )
    root = Path(value)
    if not root.is_absolute() or not root.is_dir():
        raise ValueError(
            f"{PROJECTION_ROOT_ENV} must be an absolute path to an existing "
            f"folder, got {value!r}."
        )
    return root


def _check_sources(root: Path) -> None:
    for name in UPLOAD_DIRS:
        if not (root / name).is_dir():
            raise FileNotFoundError(f"projection folder missing: {root / name}")
    for name in UPLOAD_FILES:
        if not (root / name).is_file():
            raise FileNotFoundError(f"projection file missing: {root / name}")


class EmageCodeClaudeCode(ClaudeCode):
    """Stock ``claude-code`` + what emage.code installs, copied into /app.

    See module docstring for what is (and is not) overridden and why.
    """

    @staticmethod
    def name() -> str:
        return "emage-code-claude-code"

    async def setup(self, environment: BaseEnvironment) -> None:
        # Check first: a runner defect should not cost an install.
        root = projection_root()
        _check_sources(root)

        # Stock install/version-detection behavior, unmodified.
        await super().setup(environment)

        for name in UPLOAD_DIRS:
            await environment.upload_dir(root / name, f"{WORKSPACE_DIR}/{name}")
        for name in UPLOAD_FILES:
            await environment.upload_file(root / name, f"{WORKSPACE_DIR}/{name}")
