import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval_cases import applicant_prompt, constraints_for, load_response_matrix_packet, normalize_document
from eval_profile import SkillsProfile
from eval_qualification import load_packet, rubric
from reassess_responses import check_task


class CaseConstraints(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name) / "packet.json"
        self.case = dict(id="test", prompt="Private prompt", expectations=["Observable outcome"],
                         negative_expectations=["Invented evidence"], constraints=["Local", "Shared"])
        self.common = dict(constraints=[" Shared "])

    def packet(self, doc):
        self.path.write_text(json.dumps(doc))
        return self.path

    def assert_delivery(self, data):
        self.assertEqual(data["constraints"], ["Shared", "Local"])
        self.assertTrue(applicant_prompt(data).endswith("- Shared\n- Local"))
        prompt = SkillsProfile.judgment_prompt(data, "Answer")
        self.assertNotIn("Private prompt", prompt)
        packet = json.loads(prompt.splitlines()[-1])
        self.assertEqual(packet["constraints"], data["constraints"])
        self.assertEqual(len(packet["positive_rules"]), 1)
        self.assertEqual(len(packet["forbidden_rules"]), 1)
        self.assertNotIn("applicant_restrictions", packet)

    def test_interview(self):
        q = dict(self.case, qualification="reasoning", set="reserve", contrast="")
        doc = dict(self.common, schema="idea/professional-qualification/v1", role="architect",
                   position="Architect", questions=[q])
        parsed = load_packet(self.packet(doc))
        self.assert_delivery(rubric(parsed, parsed["questions"][0]))
        for owner in (q, doc):
            prior = owner["constraints"]
            owner["constraints"] = "bad"
            with self.assertRaises(ValueError):
                load_packet(self.packet(doc))
            owner["constraints"] = prior

    def test_skill(self):
        for field in ("cases", "evals"):
            doc = dict(self.common, **{field: [self.case, dict(self.case, id="other", constraints=[])]})
            a, b = normalize_document(doc, "skill", "test", "hash")
            self.assert_delivery(a.data())
            self.assertEqual(b.data()["constraints"], ["Shared"])
        legacy = normalize_document([dict(self.case, constraints=[])], "skill", "test", "hash")[0].data()
        self.assertNotIn("constraints", legacy)
        self.assertEqual(applicant_prompt(legacy), self.case["prompt"])

    def test_matrix(self):
        skill = self.path.parent / "skills/skill/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.touch()
        case = dict(self.case, name="test", trap="", source=dict(revision="a"*40, path="doc", case="test"),
                    evaluation=dict(mode="response", purpose="contrast",
                                    criterion_types={"E1":"outcome","N1":"outcome"}))
        doc = dict(self.common, skill="skill", mode="response", cases=[case])
        for version in ("v1", "v2"):
            doc["schema"] = "idea/response-matrix-packet/" + version
            if version == "v2":
                case["dimensions"] = [dict(name="cost", mode="observational", rule="Observe cost")]
            data = load_response_matrix_packet(self.path.parent, self.packet(doc))[0].data()
            self.assertEqual(data["constraints"], ["Shared", "Local"])
            if version == "v1":
                self.assert_delivery(data)

    def test_invalid_and_replay(self):
        for bad in (None, True, {}, "text", [1], ["  "]):
            with self.assertRaises(ValueError):
                constraints_for({}, {"constraints": bad})
        with self.assertRaisesRegex(ValueError, "changed constraints"):
            check_task(self.case, dict(self.case, constraints=[]))
