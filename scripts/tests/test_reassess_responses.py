from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reassess_responses import assess, check_task, render
from eval_profile import JUDGE_SCHEMA, SkillsProfile


class Circumstances(unittest.TestCase):
    def setUp(self):
        self.data = dict(prompt="Choose", common_instruction="Interview", source_id="q",
                         expectations=["Choose"], must_not=["Invent"], trap="")
        self.row = dict(data=self.data, answer="Answer", system="Referenced guidance only",
                        role="general", question="q", original="fail", source_run="test",
                        treatment="A", iteration=1)

    def test_same_question_only(self):
        check_task(self.data, dict(self.data, expectations=["Different"]))
        for field in ("prompt", "source_id", "common_instruction"):
            with self.assertRaises(ValueError):
                check_task(self.data, {**self.data, field: "changed"})

    def test_context_is_separate_and_optional(self):
        plain = SkillsProfile.judgment_prompt(self.data, "Answer")
        self.assertNotIn("applicant_instructions", plain)
        contextual = SkillsProfile.judgment_prompt(self.data, "Answer", restrictions=True)
        packet = json.loads(contextual.splitlines()[-1])
        self.assertEqual(set(packet), {"positive_rules", "forbidden_rules", "trap", "response",
                                       "criterion_types", "evidence_mode", "applicant_restrictions"})
        self.assertEqual(packet["applicant_restrictions"], dict(load_skills=False, call_tools=False,
                                                               external_resources=False, live_delegation=False))
        changed = dict(self.data, prompt="Hidden assignment", common_instruction="Hidden role", treatment="AS")
        self.assertEqual(contextual, SkillsProfile.judgment_prompt(changed, "Answer", restrictions=True))

    def test_replay_does_not_disclose_private_context(self):
        prompts = []
        for label in ("A", "B", "AS", "S", "C"):
            def capture(prompt):
                prompts.append(prompt)
                return None, {"status": "missing"}
            assess(dict(self.row, treatment=label, system="Private " + label), capture)
        self.assertEqual(len(set(prompts)), 1)
        self.assertNotIn("Private", prompts[0])
        self.assertNotIn("Interview", prompts[0])

    def test_no_answer_no_call(self):
        self.assertEqual(assess(dict(self.row, original="non-evidence"), self.fail)["classification"], "non-evidence")

    def test_invalid_output(self):
        for raw in (None, "no grade", "{}"):
            result = assess(self.row, lambda prompt: (raw, {"status": "unknown"}))
            self.assertEqual(result["classification"], "non-evidence")

    def test_independent_result(self):
        grade = dict(schema=JUDGE_SCHEMA, passed=True, summary="Fine", trap_observed=False,
                     trap_evidence="None", expectations=[dict(id="E1", met=True, evidence="Yes")],
                     violations=[dict(id="N1", violated=False, evidence="No")])
        result = assess(self.row, lambda prompt: (json.dumps(grade), {"status": "available"}))
        self.assertEqual((result["original"], result["classification"]), ("fail", "pass"))
        self.assertNotIn("system", result)
        self.assertIn("Fine", render(result, self.data))
