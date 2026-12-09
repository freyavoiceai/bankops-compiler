import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from bankops import ScopeError, compile_scope

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/card-delivery.scope.json"


class CompilerTests(unittest.TestCase):
    def setUp(self):
        self.scope = json.loads(EXAMPLE.read_text())

    def test_example_is_linear_with_fail_closed_verification(self):
        compiled = compile_scope(self.scope)
        self.assertEqual(compiled["entry"], "intro")
        intro, verify, lookup, end = compiled["nodes"]
        self.assertEqual([intro["next"], verify["next"], lookup["next"]], ["verify", "lookup", "done"])
        self.assertEqual(verify["on_failure"], {"action": "stop"})
        self.assertEqual(lookup["on_failure"], {"action": "stop"})
        self.assertEqual(lookup["source"], "policy-card-status")
        self.assertNotIn("next", end)

    def test_duplicate_step_ids(self):
        self.scope["steps"][1]["id"] = "intro"
        with self.assertRaisesRegex(ScopeError, "duplicate steps"):
            compile_scope(self.scope)

    def test_tool_registry(self):
        self.scope["steps"][2]["tool"] = "card.read_all"
        with self.assertRaisesRegex(ScopeError, "unregistered"):
            compile_scope(self.scope)

    def test_verification_must_precede_private_lookup(self):
        steps = self.scope["steps"]
        steps[1], steps[2] = steps[2], steps[1]
        with self.assertRaisesRegex(ScopeError, "verification required"):
            compile_scope(self.scope)

    def test_public_guidance_can_run_without_verification(self):
        self.scope["steps"].pop(1)
        self.scope["steps"][1]["tool"] = "card.delivery_guidance"
        self.assertEqual(compile_scope(self.scope)["nodes"][1]["tool"], "card.delivery_guidance")

    def test_unresolved_conflict_blocks_output(self):
        self.scope["conflicts"] = [{"id": "policy-dispute", "status": "open"}]
        with self.assertRaisesRegex(ScopeError, "unresolved conflict"):
            compile_scope(self.scope)

    def test_resolved_conflict_requires_evidence(self):
        conflict = {"id": "wording", "status": "resolved", "resolution": "Use the reviewed wording.", "source": "missing"}
        self.scope["conflicts"] = [conflict]
        with self.assertRaisesRegex(ScopeError, "unknown conflict source"):
            compile_scope(self.scope)
        conflict["source"] = "design-review"
        self.assertEqual(compile_scope(self.scope)["id"], "card-delivery-status")

    def test_step_requires_known_evidence(self):
        self.scope["steps"][0]["source"] = "invented"
        with self.assertRaisesRegex(ScopeError, "unknown source"):
            compile_scope(self.scope)

    def test_rejects_input_defined_jump(self):
        self.scope["steps"][0]["next"] = "lookup"
        with self.assertRaisesRegex(ScopeError, "requires exactly"):
            compile_scope(self.scope)

    def test_terminal_step_required(self):
        self.scope["steps"].pop()
        with self.assertRaisesRegex(ScopeError, "final step"):
            compile_scope(self.scope)

    def run_cli(self, path):
        return subprocess.run([sys.executable, str(ROOT / "bankops.py"), str(path)], capture_output=True)

    def test_cli_emits_reproducible_json(self):
        first = self.run_cli(EXAMPLE)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(json.loads(first.stdout), compile_scope(self.scope))
        self.assertEqual(first.stdout, self.run_cli(EXAMPLE).stdout)

    def test_cli_rejects_duplicate_json_keys_without_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "duplicate.json"
            path.write_text('{"id":"first","id":"second"}')
            result = self.run_cli(path)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"duplicate JSON key", result.stderr)


if __name__ == "__main__":
    unittest.main()
