import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = (Path(__file__).resolve().parents[2] / "skills" / "technical-communication"
          / "scripts" / "check_prose.py")


class ProseCheckTests(unittest.TestCase):
    def check_text(self, text, mode="--current"):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rules.md"
            path.write_text(text, encoding="utf-8")
            return subprocess.run([sys.executable, str(SCRIPT), mode, str(path)],
                                  capture_output=True, text=True)

    def test_standalone_choices_and_revisions_in_current_rules(self):
        result = self.check_text("- Q-1 = B\n- **Decision:** option C\n- Decision: commit abcdef1")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.count("warning:"), 3)

    def test_condition_and_explicit_project_decision_handles(self):
        result = self.check_text("For partial shipments apply Q-1 = B.\n\n"
                                 "Decision: FR-1 = b\n\nDecision: F-1b = A")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.count("warning:"), 3)

    def test_inline_literal_in_its_own_paragraph(self):
        result = self.check_text("`Q-1 = B`\n\n`Decision: Option C`")
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_selector_and_inline_register_assignment(self):
        result = self.check_text("## Failover selector\n\n"
                                 "Set the hardware selector to the exact register\n"
                                 "assignment below to activate standby mode.\n\n"
                                 "Decision: `Q-1 = B`\n\n"
                                 "The value ``Q-1 = B`` selects standby.")
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_rollback_commit_is_a_valid_target(self):
        result = self.check_text("## Rollback target\n\n"
                                 "Restore the service to this exact approved revision.\n\n"
                                 "Decision: commit abcdef1")
        self.assertEqual(result.returncode, 0)
        self.assertIn(":5: warning:", result.stdout)

    def test_choice_explained_in_adjacent_paragraph(self):
        result = self.check_text("Decision: Q-1 = B\n\n"
                                 "On failure, operators restore the previous snapshot.")
        self.assertEqual(result.returncode, 0)
        self.assertIn(":1: warning:", result.stdout)

    def test_history_and_advisory_labels(self):
        result = self.check_text("Q-1 = B\n\nSee [R4](rule.md).", "--record")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.count("warning:"), 2)

    def test_descriptive_links_and_exact_values(self):
        result = self.check_text("Keep the [last report (BR-008)](retain.md).\n\n"
                                 "Set the `report_id` field to the commit hash provided by the caller.\n\n"
                                 "Use LED mode `B` when the sensor fails.\n\n"
                                 "Decision basis: commit abcdef1")
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_frontmatter_fences_and_source_sections(self):
        result = self.check_text("---\nid: Q-1 = B\n---\n## Sources\nQ-1 = B\n"
                                 "### Note\nQ-1 = B\n## Rule\n~~~~md\nQ-1 = B\n~~~\n"
                                 "Q-1 = B\n~~~~\n\n- N-2 = A")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.count("warning:"), 1)
        self.assertIn(":15: warning:", result.stdout)

    def test_glossary_does_not_excuse_an_opaque_link(self):
        result = self.check_text("See [R4](r4.md).\n\n## Glossary\nR4 means a retained report.")
        self.assertEqual(result.returncode, 0)
        self.assertIn("warning:", result.stdout)

    def test_wrapped_choice_with_meaning_is_advisory(self):
        result = self.check_text("Q-1 = B\n  Keep the previous report available.")
        self.assertEqual(result.returncode, 0)
        self.assertIn("warning:", result.stdout)

    def test_unreadable_input_still_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.md"
            result = subprocess.run([sys.executable, str(SCRIPT), "--current", str(path)],
                                    capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(str(path), result.stderr)
