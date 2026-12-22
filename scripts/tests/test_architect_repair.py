"""Verify the repair helper's selections without a provider or runner."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class RepairSelectionTests(unittest.TestCase):
    def run_helper(self, *args):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source"
            source.mkdir()
            stub = root / "uv"
            stub.write_text("""#!/usr/bin/env python3
import json, os, sys
with open(os.environ['CALLS'], 'a') as stream:
    print(json.dumps(sys.argv[1:]), file=stream)
""")
            stub.chmod(0o700)
            calls = root / "calls"
            env = dict(os.environ, PATH=temp + os.pathsep + os.environ["PATH"],
                       CALLS=str(calls), IMAGE="image", TARGET_MODEL="target", JUDGE_MODEL="judge")
            script = Path(__file__).resolve().parents[1] / "architect_repair.sh"
            result = subprocess.run(["bash", str(script), str(source), *args], env=env,
                                    capture_output=True, text=True)
            return result, [json.loads(line) for line in calls.read_text().splitlines()] if calls.exists() else []

    def test_isolated(self):
        result, calls = self.run_helper("--isolated-recipients", "--live")
        self.assertEqual(result.returncode, 0, result.stderr)
        readers = [c for c in calls if "scripts/run_evals.py" in c]
        self.assertEqual(len(readers), 4)
        for index, cmd in enumerate(readers):
            self.assertEqual("--reader-plan" in cmd, index < 2)
            self.assertEqual("--reader-role" in cmd, index % 2 == 0)
            self.assertEqual("--reader-skill" in cmd, index % 2 == 1)
            self.assertEqual(cmd[cmd.index("--reader-focus") + 1], "AST#1")
            self.assertTrue(cmd[cmd.index("--reader-packet") + 1].endswith("repaired-specification.v1.json"))
        self.assertIn("scripts/package_reader_comparison.py", calls[-1])
        self.assertEqual(calls[-1][-2:], ["spec-a", "spec-s"])

    def test_skill_recipients(self):
        result, calls = self.run_helper("--skill-recipients", "--live")
        self.assertEqual(result.returncode, 0, result.stderr)
        readers = [c for c in calls if "scripts/run_evals.py" in c]
        self.assertEqual(len(readers), 4)
        for index, cmd in enumerate(readers):
            self.assertEqual("--reader-plan" in cmd, index < 2)
            self.assertTrue("--reader-skill" in cmd)
            self.assertEqual("--reader-role" in cmd, index % 2 == 1)
            self.assertEqual(cmd[cmd.index("--reader-focus") + 1], "AST#1")
        self.assertIn("scripts/package_reader_comparison.py", calls[-1])
        self.assertEqual(calls[-1][-2:], ["spec-s", "spec-as"])

    def test_plans_and_conflict(self):
        for args, count in [((), 3), (("--all-recipients",), 5), (("--isolated-recipients",), 2), (("--skill-recipients",), 2)]:
            result, calls = self.run_helper(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(calls), count)
            self.assertTrue(all("--reader-plan" in c for c in calls))
        result, calls = self.run_helper("--all-recipients", "--isolated-recipients", "--live")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(calls, [])


    def test_skill_selection_conflict(self):
        for other in ("--all-recipients", "--isolated-recipients"):
            result, calls = self.run_helper("--skill-recipients", other, "--live")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
