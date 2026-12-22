import contextlib
import io
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from calibrate_decision import FIXTURE, load_cases, run
from eval_calibration import judgment_template


class Calibration(unittest.TestCase):
    def test_controls(self):
        cases = load_cases(FIXTURE.with_name("decision-03.json"))
        expected = {c["response"]: c["expected"]["met"] for c in cases}
        self.assertEqual(set(map(tuple, expected.values())), {(False, False), (False, True),
                                                            (True, False), (True, True)})
        for code in (0, 1, 2):
            seen = []
            def invoke(item):
                seen.append(item)
                if code == 2:
                    raise ValueError("private exception")
                grade = judgment_template(item["case_data"])
                values = expected[item["response"]] if code == 0 else [True, True]
                for rule, value in zip(grade["expectations"], values):
                    rule["met"] = value
                grade["passed"] = all(values)
                return grade
            with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
                dest = Path(tmp)
                self.assertEqual(run(cases, invoke, dest, {}), code)
                self.assertEqual(len(seen), 4)
                for item in seen:
                    self.assertEqual(set(item), {"id", "case_data", "response"})
                    self.assertTrue(item["id"].startswith("c-"))
                with tarfile.open(dest / "calibration.tar.gz") as archive:
                    self.assertEqual(set(archive.getnames()), {"calibration.json", "results.md"})
                    for name in archive.getnames():
                        self.assertNotIn(b"private exception", archive.extractfile(name).read())


class Repeatability(unittest.TestCase):
    def test_repeat(self):
        from calibrate_decision import SELECTION, repeat, select_answers
        import json
        groups = {role: dict(rubric={}, cells=[
            dict(treatment=t, iteration=i, classification="fail", response=f"{role}{t}{i}",
                 source={}, judge_model="p/j", judge_reasoning="medium", grade={"expectations": [
                     {"id": "E2", "met": True}, {"id": "E5", "met": False}]})
            for t, i in keys]) for role, keys in SELECTION.items()}
        selected = select_answers(groups)
        for code, reversal in ((0, False), (1, False), (2, False), (1, True)):
            calls = []
            def invoke(item):
                calls.append(item)
                if code == 2 and len(calls) == 1:
                    raise ValueError("private diagnostic")
                return {"expectations": [{"id": "E2", "met": True},
                                         {"id": "E5", "met": reversal or (code == 1 and len(calls) == 1)}]}
            with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
                dest = Path(tmp)
                self.assertEqual(repeat(selected, invoke, dest, {}), code)
                self.assertEqual(len(calls), 18)
                self.assertTrue(all(set(i) == {"case_data", "response"} for i in calls))
                for i in range(0, 18, 6):
                    self.assertEqual(len({c["response"] for c in calls[i:i+6]}), 6)
                with tarfile.open(dest / "repeat.tar.gz") as archive:
                    raw = archive.extractfile("repeat.json").read()
                    self.assertNotIn(b"private", raw)
                    if reversal:
                        self.assertEqual(json.loads(raw)["unanimous"], 12)
                        self.assertEqual(json.loads(raw)["reproduced"], {"E2": 6, "E5": 0})
                        self.assertIn(b"(reversal)", archive.extractfile("results.md").read())
                    self.assertEqual(json.loads(raw)["assessable"], 10 if code == 2 else 12)
        groups["current"]["cells"][0]["classification"] = "non-evidence"
        with self.assertRaises(ValueError):
            select_answers(groups)
