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
