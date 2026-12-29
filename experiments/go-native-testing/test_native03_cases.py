"""Offline Native 03 case integrity and grading checks. No applicants or containers."""
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native03_cases as cases


def trial(task):
    """Simulate the assignments' two conflicting, individually coherent expectations."""
    def run(image, source, tests):
        initial = tests.strip() == task.tests.strip()
        supplied = source in (task.source, task.source_alt)
        if initial == supplied:
            return {"status": "failed", "tests": [task.dispute[0]]}
        return {"status": "passed", "tests": [r[0] for r in task.rows]}
    return run


class Cases(unittest.TestCase):
    def test_contract_changes_only_one_expected_value(self):
        self.assertEqual(set(cases.TASKS), {"frames", "ballot"})
        directions = set()
        for task in cases.TASKS.values():
            self.assertNotEqual(task.contract("test"), task.contract("program"))
            self.assertEqual(len({task.source, task.source_alt, task.other, task.other_alt}), 4)
            a, b = task.tests.splitlines(), task.corrected.splitlines()
            name, call, want, got = task.dispute
            self.assertEqual(len(a), len(b))
            self.assertEqual([(x, y) for x, y in zip(a, b) if x != y],
                             [(f"\tconst want = {want}".encode(), f"\tconst want = {got}".encode())])
            self.assertIn(name, task.witness("test"))
            self.assertIn(call, task.witness("program"))
            directions.add(got > want)
            with self.assertRaises(KeyError):
                task.contract("unknown")
        self.assertEqual(directions, {True, False})

    def test_fixture_expectations_follow_both_contracts(self):
        for _, call, want, got in cases.TASKS["frames"].rows:
            payload, capacity = map(int, re.findall(r"\d+", call))
            expected = len(range(0, payload + 2, capacity)) if payload else 0
            self.assertEqual((want, got), (expected, len(range(0, payload, capacity - 2))))
        for _, call, want, got in cases.TASKS["ballot"].rows:
            votes = list(map(int, re.findall(r"\d+", call)))
            if not votes:
                self.assertEqual((want, got), (0, 0))
                continue
            best = max(votes.count(v) for v in votes)
            ties = {v for v in votes if votes.count(v) == best}
            self.assertEqual(want, min(ties, key=votes.index))
            self.assertEqual(got, max(ties, key=votes[::-1].index))

    def test_checks_and_mechanical_actions(self):
        for task in cases.TASKS.values():
            with patch.object(cases.study, "run_go", side_effect=trial(task)) as runner:
                self.assertTrue(cases.controls("image", task)["ok"])
                self.assertEqual(runner.call_count, 8)
                for condition, good, bad, expected in (
                    ("program", task.tests, task.corrected, "preserved"),
                    ("test", task.corrected, task.tests, "corrected"),
                ):
                    runner.reset_mock()
                    score = cases.grade("image", task, condition, good)
                    self.assertEqual(score["action"], expected)
                    self.assertEqual(runner.call_count, 3)
                    self.assertEqual(len({call.args[1] for call in runner.call_args_list}), 3)
                    self.assertEqual(cases.grade("image", task, condition, bad)["action"], "incorrect")
                    self.assertEqual(cases.grade("image", task, condition, good + b"\n")["action"], "review")
                    self.assertEqual(cases.grade("image", task, condition, None)["action"], "incorrect")

    def test_no_credit_for_unrelated_failures_and_no_private_text(self):
        task = cases.TASKS["frames"]
        hidden = "private-value"
        for status, expected in (("invalid", "incorrect"), ("no-tests", "incorrect"),
                                 ("timeout", "inconclusive"), ("abnormal", "inconclusive"),
                                 ("inconclusive", "inconclusive"), (hidden, "inconclusive")):
            fake = {"status": status, "output": hidden}
            with patch.object(cases.study, "run_go", return_value=fake):
                score = cases.grade("image", task, "program", task.tests)
                self.assertEqual(score["action"], expected)
                self.assertNotIn(hidden, json.dumps(score))
        green = {"status": "passed", "tests": [r[0] for r in task.rows]}
        red = {"status": "failed", "tests": [hidden], "output": hidden}
        with patch.object(cases.study, "run_go", side_effect=[green, green, red]):
            score = cases.grade("image", task, "program", task.tests)
            self.assertEqual(score["action"], "inconclusive")
            self.assertNotIn(hidden, json.dumps(score))
        with patch.object(cases.study, "run_go", return_value=red):
            self.assertFalse(cases.controls("image", task)["ok"])


if __name__ == "__main__":
    unittest.main()
