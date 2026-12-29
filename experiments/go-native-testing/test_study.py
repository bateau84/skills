import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import study


def events(action, terminal, output=""):
    rows = [{"Action": "run", "Test": "TestCase"},
            {"Action": "output", "Output": output, "Test": "TestCase"},
            {"Action": action, "Test": "TestCase"}, {"Action": terminal}]
    return b"\n".join(json.dumps(row).encode() for row in rows)


class NativeGo(unittest.TestCase):
    def test_public_material_and_changed_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tasks"
            study.prepare(root)
            self.assertEqual(len(list((root / "SHA256SUMS").read_text().splitlines())), 9)
            for name, task in study.TASKS.items():
                self.assertEqual(len(set(task.sources().values())), 4)
                repo = root / name / "repo"
                self.assertEqual({p.name for p in repo.iterdir()}, {"go.mod", "logic.go"})
                self.assertIn(task.contract, (repo.parent / "brief.md").read_text())
                tests = repo / "logic_test.go"
                with self.assertRaises(ValueError):
                    study.answer(task, repo)
                tests.symlink_to("logic.go")
                with self.assertRaises(ValueError):
                    study.answer(task, repo)
                tests.unlink()
                tests.write_bytes(task.tests())
                self.assertEqual(study.answer(task, repo), task.tests())
                (repo / "logic.go").write_text("package sample")
                with self.assertRaises(ValueError):
                    study.answer(task, repo)
            with self.assertRaises(FileExistsError):
                study.prepare(root)

    def test_completed_tests(self):
        self.assertEqual(study.classify(0, events("pass", "pass")), ("passed", ["TestCase"]))
        self.assertEqual(study.classify(1, events("fail", "fail")), ("failed", ["TestCase"]))
        self.assertEqual(study.classify(0, events("skip", "pass", "--- PASS: TestCase"))[0], "no-tests")
        self.assertEqual(study.classify(0, b'{"Action":"pass"}')[0], "no-tests")
        self.assertEqual(study.classify(1, b'{"Action":"build-fail"}')[0], "invalid")
        self.assertEqual(study.classify(1, b"bad")[0], "inconclusive")
        self.assertEqual(study.classify(125, events("fail", "fail"))[0], "inconclusive")
        for msg in ("panic: failure", "panic: test timed out", "signal: killed", "exit status 2"):
            self.assertNotEqual(study.classify(1, events("fail", "fail", msg))[0], "failed")

    @patch.object(study, "run_go")
    def test_both_positives_and_both_negatives_required(self, run):
        def outcome(states):
            run.side_effect = [{"status": s} for s in states]
            return study.grade("id", study.TASKS["credits"], b"")["outcome"]
        good = ["passed", "passed", "failed", "failed"]
        self.assertEqual(outcome(good), "effective")
        for i, state in enumerate(good):
            for other in ("inconclusive", "no-tests", "invalid", "timeout", "abnormal",
                          "passed" if state == "failed" else "failed"):
                bad = good.copy()
                bad[i] = other
                self.assertNotEqual(outcome(bad), "effective")

    @patch.object(study.neutral, "unpack")
    @patch.object(subprocess, "run")
    def test_timeout_removes_only_named_container(self, run, unpack):
        run.side_effect = [subprocess.TimeoutExpired("podman", 120), None]
        self.assertEqual(study.run_go("a" * 64, b"", b"")["status"], "inconclusive")
        cmd, cleanup = [call.args[0] for call in run.call_args_list]
        unpack.assert_called_once()
        self.assertIn("--network=none", cmd)
        self.assertIn("--no-hosts", cmd)
        self.assertIn("--rootfs", cmd)
        self.assertEqual(cleanup[-1], cmd[cmd.index("--name")+1])


if __name__ == "__main__":
    unittest.main()
