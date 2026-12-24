import json
import os
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


class Study(unittest.TestCase):
    def test_order(self):
        jobs = list(run.plan())
        self.assertEqual(len({j[0] for j in jobs}), 48)
        self.assertEqual(len(set(run.systems().values())), 4)
        for task in run.CASES:
            arms = [arm for _, name, arm in jobs if name == task]
            for i in range(4):
                self.assertEqual(set(arms[i::4]), set(run.systems()))

    def test_controls(self):
        for task in run.CASES.values():
            outcomes = {k: "failed" if k in task.faults else "passed" for k in task.sources()}
            self.assertTrue(run.passed(task, outcomes))
            for key in outcomes:
                self.assertFalse(run.passed(task, dict(outcomes, **{key: "invalid"})))

    def test_resume(self):
        def fake_invoke(runner, live, config, case, folder):
            run.write(folder / "result.json", {"text": "tests", "private": "exclude-me"})
            return "tests"

        def fake_score(image, task, tests):
            return {k: "failed" if k in task.faults else "passed" for k in task.sources()}

        env = dict(TARGET_MODEL="openai/gpt-6-luna", IMAGE="image", CATALOG=__file__, SKILLS_EVAL_RUNNER_ROOT="fake")
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, env), \
                patch.object(run, "load_runner"), patch.object(run, "verify_image", return_value={"image_id": "id"}), \
                patch.object(run.subprocess, "check_output", return_value="go"), \
                patch.object(run, "invoke", side_effect=fake_invoke) as calls, \
                patch.object(run, "score", side_effect=fake_score):
            root = Path(temp) / "trial"
            root.mkdir()
            self.assertEqual(run.run("live", root), 0)
            self.assertEqual(calls.call_count, 48)
            self.assertEqual(run.run("score", root), 0)
            self.assertEqual(run.run("live", root), 0)
            self.assertEqual(calls.call_count, 48)
            with tarfile.open(str(root) + ".tar.gz") as archive:
                self.assertEqual(set(archive.getnames()), {"manifest.json", "results.json", "results.md", "cases.py", "run.py"})
                data = archive.extractfile("results.json").read()
                self.assertNotIn(b"exclude-me", data)
                self.assertEqual(len(json.loads(data)), 48)


if __name__ == "__main__":
    unittest.main()
