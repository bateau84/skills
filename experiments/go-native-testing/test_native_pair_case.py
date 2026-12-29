"""Offline design checks. The host separately runs the Go controls on the pinned image."""
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native_pair_case import BRIEF, TASK, starter


class NativePairCase(unittest.TestCase):
    def test_starters_differ_only_in_grace_rule(self):
        sources = TASK.sources()
        self.assertEqual(len(set(sources.values())), 4)
        self.assertEqual(next(iter(TASK.faults)), "grace")
        self.assertEqual(starter("correct"), sources["public"])
        self.assertEqual(starter("faulty"), sources["grace"])
        self.assertEqual(starter("correct").replace(b"max(start, 480) + 15", b"max(start + 15, 480)"),
                         starter("faulty"))
        self.assertIn(b"if cancelled", starter("faulty"))
        self.assertNotIn(b"if cancelled", sources["cancellation"])
        with self.assertRaises(ValueError):
            starter("alternative")

    def test_shared_brief_and_no_private_controls_in_starters(self):
        self.assertIn(TASK.contract, BRIEF)
        self.assertIn("Only edit logic_test.go", BRIEF)
        self.assertIn("public Go check", BRIEF)
        for variant in ("correct", "faulty"):
            worker_data = BRIEF.encode() + starter(variant)
            self.assertNotIn(b"TestOracle", worker_data)
            self.assertNotIn(variant.encode(), starter(variant))

    def test_controls_distinguish_faults_independently(self):
        rows = re.findall(r"\{(\d+), (\d+), (true|false), (\d+)\}", TASK.control)
        detected = set()
        for start, end, cancelled, want in rows:
            start, end = int(start), int(end)
            cancelled = cancelled == "true"
            self.assertTrue(0 <= start <= end <= 1440)
            minutes = [m for m in range(start, end) if 480 <= m < 1080]
            required = 0 if cancelled else len(minutes[15:])
            self.assertEqual(int(want), required)
            if not cancelled and sum(m >= start + 15 for m in minutes) != required:
                detected.add("grace")
            if cancelled and len(minutes[15:]) != required:
                detected.add("cancellation")
        self.assertEqual(detected, set(TASK.faults))


if __name__ == "__main__":
    unittest.main()
