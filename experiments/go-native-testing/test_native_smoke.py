import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native_smoke as s


def stream(name="patch", answer="Covered the documented cases. The host runs the tests."):
    return b"".join(json.dumps(x).encode() + b"\n" for x in (
        {"type": "tool_use", "sessionID": "ses_example", "part": {"tool": name, "state": {"status":"completed"}}},
        {"type": "text", "part": {"messageID": "last", "text": answer}},
        {"type": "step_finish", "part": {"messageID": "last", "reason": "stop",
                                         "tokens": {"input": 8, "output": 3, "cache": {"read": 2}}}}))


class Smoke(unittest.TestCase):
    def setUp(self):
        self.dir = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.job = self.dir/"attempt"
        self.events, self.exit, self.outcome = stream(), 0, "effective"
        self.version = self.enterContext(patch.object(s.subprocess, "check_output",
                                                      return_value="opencode v2.6.7\n"))
        self.enterContext(patch.object(s.study, "image_id", return_value="e"*64))
        self.enterContext(patch.object(s.study.neutral, "host_names", return_value={"example-local-account"}))
        self.calls = self.enterContext(patch.object(s, "invoke", side_effect=self.simulate))
        self.grades = self.enterContext(patch.object(s.study, "grade", side_effect=self.grade))

    def simulate(self, work, job):
        self.assertFalse((work/"logic_test.go").exists())
        self.assertEqual((work/"logic.go").read_bytes(), s.TASK.sources()["public"])
        self.assertEqual(json.loads((work/"opencode.json").read_bytes()), s.CONFIG)
        (work/"logic_test.go").write_bytes(s.TASK.tests())
        (job/"events.jsonl").write_bytes(self.events)
        return self.exit

    def grade(self, image, task, tests):
        if self.outcome == "inconclusive":
            return dict(outcome=self.outcome, test_sha256=s.sha(tests),
                        runs={k: {"status": "inconclusive"} for k in task.sources()})
        return dict(outcome=self.outcome, test_sha256=s.sha(tests), runs={
            k: {"status": "failed" if k in task.faults else "passed"} for k in task.sources()})

    def test_complete_pack_verify_and_no_replay(self):
        result = s.run(self.job)
        self.assertEqual(result["pipeline"], "complete")
        self.assertEqual(result["opencode"], "2.6.7")
        self.assertEqual(json.loads((self.job/"launch.json").read_bytes())["launches"], 1)
        self.assertEqual(result["observations"]["tokens"]["input"], 8)
        self.assertIsNone(result["observations"]["tokens"]["reasoning"])
        archive = s.pack(self.job)
        self.assertEqual(s.verify(archive), result)
        with tarfile.open(archive) as t:
            self.assertEqual(set(t.getnames()), {s.PREFIX + p for p in s.FILES | {"SHA256SUMS"}})
        with self.assertRaises(FileExistsError):
            s.run(self.job)
        with self.assertRaises(FileExistsError):
            s.pack(self.job)
        self.calls.assert_called_once()

    def test_version_formats(self):
        for output in ("2.6.7", "v2.6.7", "opencode 2.6.7", "OpenCode v2.6.7\r\n"):
            with self.subTest(output=output):
                self.version.return_value = output
                self.assertEqual(s.opencode_version(), "2.6.7")

    def test_unsupported_or_ambiguous_version_preserves_unused_launch(self):
        for i, output in enumerate(("", "opencode v12.6.7", "3.2.6.7", "other v2.6.7",
                                    "opencode v2.6", "v2.6.7.1", "v3.0.0\nv2.6.7")):
            with self.subTest(output=output):
                self.version.return_value = output
                job = self.dir / f"unsupported-{i}"
                result = s.run(job)
                self.assertEqual((result["pipeline"], result["stage"], result["launches"]),
                                 ("incomplete", "OpenCode version check", 0))
                self.assertFalse((job / "launch.json").exists())
                self.assertEqual(s.verify(s.pack(job)), result)
        self.calls.assert_not_called()
        self.grades.assert_not_called()

    def test_failure_is_not_infrastructure(self):
        original = self.grade
        def missed(*args):
            r = original(*args)
            if self.calls.called:
                r["runs"]["boundary"]["status"] = "passed"
                r["outcome"] = "missed"
            return r
        self.grades.side_effect = missed
        result = s.run(self.job)
        self.assertEqual((result["pipeline"],result["submission"]["outcome"]),("complete","missed"))

    def test_controls_deny_launch(self):
        self.outcome = "inconclusive"
        self.assertEqual(s.run(self.job)["launches"], 0)
        self.calls.assert_not_called()
        self.assertEqual(s.verify(s.pack(self.job))["pipeline"], "incomplete")

    def test_tool_out_of_scope_is_incomplete(self):
        self.events = stream("shell")
        self.assertEqual(s.run(self.job)["pipeline"], "incomplete")
        self.assertEqual(self.grades.call_count,1)

    def test_failed_call_remains_private_and_incomplete(self):
        self.exit = 1
        self.events = stream(answer="local directory /home/example/repo")
        result = s.run(self.job)
        self.assertEqual(result["withheld"], ["answer.txt"])
        self.assertTrue((self.job/"answer.txt").exists())
        self.assertFalse((self.job/"export/answer.txt").exists())
        self.assertEqual(s.verify(s.pack(self.job))["pipeline"], "incomplete")
        self.calls.assert_called_once()

    def test_changed_answer_rejected(self):
        s.run(self.job)
        (self.job/"export/answer.txt").write_text("New finding")
        with self.assertRaises(ValueError):
            s.pack(self.job)

    def test_screened_metadata_only(self):
        self.events = stream(answer="example-local-account")
        result = s.run(self.job)
        self.assertEqual(result["withheld"], ["answer.txt"])
        archive = s.pack(self.job, withhold=True)
        self.assertEqual(set(s.verify(archive)["withheld"]), {"answer.txt", "logic_test.go"})
        self.assertTrue((self.job / "export/logic_test.go").is_file())
        with tarfile.open(archive) as t:
            self.assertFalse({s.PREFIX + p for p in ("logic_test.go", "answer.txt")} & set(t.getnames()))

    def test_reject_unsafe_archive(self):
        file = self.dir / "invalid.tar.gz"
        with tarfile.open(file,"w:gz") as t:
            t.addfile(tarfile.TarInfo("../REPORT.md"), io.BytesIO())
        with self.assertRaises(ValueError):
            s.verify(file)

    def test_protected_or_linked_files(self):
        for f, body in s.INPUTS.items():
            (self.dir/f).write_bytes(body)
        (self.dir/"logic_test.go").symlink_to(self.dir/"logic.go")
        with self.assertRaises(ValueError):
            s.capture(self.dir)
        (self.dir/"logic_test.go").unlink()
        (self.dir/"go.mod").write_text("replaced")
        with self.assertRaises(ValueError):
            s.capture(self.dir)

    def test_retries_are_visible_without_inventing_request_counts(self):
        metrics, _ = s.summarize(b'{"type":"retry","error":{"type":"busy"}}\n' + stream())
        self.assertFalse(metrics["event_error"])
        self.assertEqual(metrics["retries_seen"], 1)
        self.assertEqual(metrics["tool_events"], {"patch": 1})
        self.assertTrue(s.summarize(stream() + b'{"sessionID":"other"}\n')[0]["event_error"])

    def test_missing_agent_is_incomplete(self):
        def fallback(work, job):
            (job/"stderr.log").write_text("Agent kiln-smoke not found, falling back")
            return self.simulate(work,job)
        self.calls.side_effect = fallback
        self.assertEqual(s.run(self.job)["pipeline"],"incomplete")

    def test_no_implicit_session_fallback(self):
        self.events = b'{"type":"error"}\n'
        self.assertEqual(s.run(self.job)["pipeline"], "incomplete")
        self.calls.assert_called_once()


    def test_no_completion_from_progress_or_truncated_turn(self):
        for i, raw in enumerate((stream().replace(b'"stop"', b'"length"'),
                                 stream().replace(b'"last"', b'"interim"', 1),
                                 stream("read"))):
            self.events = raw
            self.assertEqual(s.run(self.dir / str(i))["pipeline"], "incomplete")

    def test_changed_private_evidence(self):
        for file in ("events.jsonl", "logic_test.go", "grade.json"):
            job = self.dir / file
            s.run(job)
            (job/file).write_bytes(stream() + b' ' if file == "events.jsonl" else b"[]")
            with self.assertRaises((ValueError, TypeError)):
                s.pack(job)

    def test_cannot_change_exported_test_or_verdict(self):
        data = s.run(self.job)
        folder = self.job / "export"
        (folder/"logic_test.go").write_bytes(b"substitute")
        data["export_hashes"]["logic_test.go"] = s.sha(b"substitute")
        (folder/"result.json").write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "handback"):
            s.pack(self.job)
        (folder/"logic_test.go").write_bytes(s.TASK.tests())
        data["export_hashes"]["logic_test.go"] = s.sha(s.TASK.tests())
        data["submission"]["outcome"] = "missed"
        (folder/"result.json").write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "grade"):
            s.pack(self.job)


class NativeCommand(unittest.TestCase):
    def test_plan_checks_real_cli_banner_without_launching_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            cli = folder / "opencode"
            cli.write_text("#!" + sys.executable + "\nimport sys\n"
                           "assert sys.argv[1:] == ['--version']\nprint('opencode v2.6.7')\n")
            cli.chmod(0o700)
            command = [sys.executable, "-I", "-B", s.__file__, "plan"]
            with patch.dict(os.environ, PATH=str(folder)):
                plan = json.loads(subprocess.check_output([*command, "--check-version"], cwd=folder))
            self.assertEqual(plan["opencode"], "2.6.7")
            self.assertEqual(plan["live_calls_during_plan"], 0)
            cli.unlink()
            with patch.dict(os.environ, PATH=str(folder)):
                self.assertNotIn("opencode", json.loads(subprocess.check_output(command, cwd=folder)))
            self.assertEqual(list(folder.iterdir()), [])

    def test_subprocess_with_scripted_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            cli = folder / "opencode"
            cli.write_text("#!" + sys.executable + "\n"
                           "import sys, json\nfrom pathlib import Path\n"
                           "Path('argv.json').write_text(json.dumps(sys.argv[1:]))\n"
                           "assert sys.stdin.read() == ''\n"
                           f"sys.stdout.buffer.write({stream()!r})\n")
            cli.chmod(0o700)
            with patch.dict(os.environ, PATH=str(folder)):
                self.assertEqual(s.invoke(folder, folder), 0)
            self.assertEqual(json.loads((folder / "argv.json").read_text()),
                             ["run", "--standalone", "--format", "json", "--agent", s.AGENT,
                              "--title", "Native Go smoke", "--model", s.MODEL, s.BRIEF])
            self.assertEqual((folder / "events.jsonl").read_bytes(), stream())


if __name__ == "__main__":
    unittest.main()
