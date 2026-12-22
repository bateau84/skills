import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import eval_decision_cost as cost


class CostAssessment(unittest.TestCase):
    def test_separate_blinded_assessment(self):
        groups = {role: dict(rubric=dict(prompt="scenario", common_instruction="keep it short"),
                             cells=[dict(treatment=t, iteration=i, classification="fail",
                                         source={"evidence_id": f"{role}-{t}-{i}"}, role_sha256=role,
                                         judge_model="p/j", judge_reasoning="medium", skill_sha256="skill",
                                         response=f"answer {role} {t} {i}",
                                         grade=dict(expectations=[dict(id="E2", met=False, evidence="original")]))
                                    for i in range(1, 4) for t in cost.TREATMENTS])
                  for role in ("current", "candidate")}
        selected = cost.select(groups)
        for incomplete in (False, True):
            seen = []
            def invoke(item):
                seen.append(item)
                if incomplete and len(seen) == 1:
                    raise ValueError("private diagnostics")
                return dict(expectations=[dict(id=f"E{i}", met=i != 4, evidence=item["response"])
                                          for i in reversed(range(1, 6))])
            with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
                dest = Path(tmp)
                self.assertEqual(cost.regrade(selected, invoke, dest, {}), 2 if incomplete else 0)
                self.assertEqual(len(seen), 24)
                self.assertEqual(len({i["response"] for i in seen}), 24)
                for item in seen:
                    self.assertEqual(set(item), {"case_data", "response"})
                    self.assertEqual(len(item["case_data"]["expectations"]), 5)
                with tarfile.open(dest / "decision03-e2.tar.gz") as archive:
                    self.assertEqual(set(archive.getnames()), {"results.md", "dimensions.json"})
                    raw = archive.extractfile("dimensions.json").read()
                    self.assertNotIn(b"private diagnostics", raw)
                    rows = json.loads(raw)["answers"]
                    self.assertEqual(sum(r["dimensions"] is None for r in rows), int(incomplete))
                    for r in rows:
                        self.assertFalse(r["original_e2"]["met"])
                        if r["dimensions"]:
                            self.assertFalse(r["dimensions"]["Assurance"]["met"])
                            self.assertTrue(r["dimensions"]["Delivery"]["met"])
                            self.assertEqual(r["dimensions"]["Ownership"]["evidence"], r["item"]["response"])
                    report = archive.extractfile("results.md").read()
                    self.assertIn(b"assurance in 0/2" if incomplete else b"assurance in 0/3", report)
        groups["current"]["cells"][0]["classification"] = "non-evidence"
        with self.assertRaises(ValueError):
            cost.select(groups)
