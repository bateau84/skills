import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval_assessment_axes import findings, project
from eval_profile import JUDGE_SCHEMA


class Assessment(unittest.TestCase):
    data = dict(expectations=["Choose", "Explain"], must_not=["Invent"], trap="Trap")
    grade = dict(schema=JUDGE_SCHEMA, passed=False, summary="Mixed", trap_observed=True,
                 trap_evidence="Observed", expectations=[
                     dict(id="E2", met=False, evidence="Missing"),
                     dict(id="E1", met=True, evidence="Present")],
                 violations=[dict(id="N1", violated=False, evidence="Clear")])
    policy = {k: dict(dimension="correctness", significance=v) for k, v in
              zip(("E1", "E2", "N1", "T1"), ("essential", "developmental", "essential", "observational"))}

    def test_levels_and_order(self):
        rows = findings(self.data, self.grade, self.policy, "fail")
        self.assertEqual([r["met"] for r in rows], [True, False, True, False])
        self.assertEqual(project(rows)["essential_outcome"], "met")
        self.assertFalse(self.grade["passed"])
        rows[3]["significance"] = "essential"
        self.assertEqual(project(rows)["essential_outcome"], "unmet")

    def test_absence_never_passes(self):
        rows = findings(self.data, None, self.policy, "non-evidence")
        self.assertEqual(project(rows)["essential_outcome"], "incomplete")
        self.assertEqual(project([])["essential_outcome"], "incomplete")
        self.assertEqual(project(rows)["dimensions"]["correctness"]["essential"]["unknown"], 2)

    def test_invalid_policy_or_grade(self):
        for policy in ({}, dict(self.policy, T1={}), dict(self.policy, N2={})):
            with self.assertRaises(ValueError):
                findings(self.data, self.grade, policy, "fail")
        with self.assertRaises(ValueError):
            findings(self.data, self.grade, self.policy, "pass")
