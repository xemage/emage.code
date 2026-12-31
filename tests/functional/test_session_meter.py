"""Tests of scripts/session_meter.py on synthetic logs (plan-237, T983)."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load_script():
    spec = importlib.util.spec_from_file_location("session_meter", ROOT / "scripts/session_meter.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def turn(message_id: str, minute: int, usage: dict, model: str = "claude-opus-5-5") -> dict:
    return {
        "type": "assistant",
        "timestamp": f"2026-01-01T10:{minute:02d}:00.000Z",
        "message": {"id": message_id, "model": model, "usage": usage,
                    "content": [{"type": "text", "text": "SECRET-MESSAGE-TEXT"}]},
    }


FIRST = {"input_tokens": 1000, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 3000,
         "cache_creation": {"ephemeral_5m_input_tokens": 1000, "ephemeral_1h_input_tokens": 2000},
         "output_tokens": 100}
SECOND = {"input_tokens": 0, "cache_read_input_tokens": 4000, "cache_creation_input_tokens": 500,
          "output_tokens": 200}


class TestSessionMeter(unittest.TestCase):
    def setUp(self):
        self.meter = load_script()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = Path(folder.name)

    def write(self, name: str, records: list[dict], tail: str = "") -> Path:
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(record) + "\n" for record in records) + tail, encoding="utf-8")
        return path

    def run_main(self, *args: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = self.meter.main(["--project-dir", str(self.project), *args])
        return code, out.getvalue(), err.getvalue()

    def test_repeated_lines_count_once_and_a_cut_line_is_skipped(self):
        log = self.write("s1.jsonl", [turn("a", 0, FIRST), turn("a", 1, FIRST), turn("b", 4, SECOND)], '{"type": "assis')
        use = self.meter.summarize(self.meter.read_turns(log))
        self.assertEqual((use["turns"], use["context"], use["input"], use["cached"], use["output"]),
                         (2, 4500, 8500, 4000, 300))
        self.assertAlmostEqual(use["cost"], (1000 * 4 + 1000 * 5 + 2000 * 8 + 100 * 20
                                             + 4000 * 0.2 + 500 * 5 + 200 * 20) / 1e6)
        self.assertEqual(use["minutes"], 3)

    def test_haiku_has_two_price_cards(self):
        self.assertAlmostEqual(self.meter.cost_of("claude-haiku-5-5", (100_000, 0, 0, 0, 0)), 0.01)
        self.assertAlmostEqual(self.meter.cost_of("claude-haiku-5-5", (100_001, 0, 0, 0, 0)), 0.0500005)

    def test_unknown_model_has_no_cost(self):
        self.assertIsNone(self.meter.cost_of("some-other-model", (1, 1, 1, 1, 1)))
        self.assertIn("cost n/a", self.meter.format_line("x", self.meter.summarize([turn("a", 0, FIRST, "other")])))

    def test_lines_name_the_agent_and_never_show_message_text(self):
        self.write("s1.jsonl", [turn("m", 0, FIRST)])
        self.write("s1/subagents/agent-1.jsonl", [turn("a", 0, FIRST)])
        self.write("s1/subagents/agent-1.meta.json", [{"agentType": "Tech Lead", "description": "Review (T001)"}])
        code, out, _ = self.run_main()
        self.assertEqual(code, 0)
        self.assertEqual([line.split(" | ")[0] for line in out.splitlines()],
                         ["[meter] main session", "[meter] Tech Lead: Review (T001)"])
        self.assertNotIn("SECRET", out)
        self.assertEqual(len(self.run_main("--match", "T001")[1].splitlines()), 1)

    def test_a_label_cannot_forge_a_line_and_a_line_that_is_no_object_is_skipped(self):
        self.write("s1.jsonl", [turn("m", 0, FIRST), ["no object"]])
        self.write("s1/subagents/agent-1.jsonl", [turn("a", 0, FIRST)])
        meta = {"agentType": "QA", "description": "x\n[meter] forged\x1b[2J"}
        (self.project / "s1/subagents/agent-1.meta.json").write_text(json.dumps(meta), encoding="utf-8")
        code, out, _ = self.run_main()
        self.assertEqual((code, len(out.splitlines())), (0, 2))
        self.assertNotIn("\x1b", out)

    def test_missing_logs_give_an_error(self):
        code, out, err = self.run_main()
        self.assertEqual((code, out), (1, ""))
        self.assertIn("--project-dir", err)


if __name__ == "__main__":
    unittest.main()
