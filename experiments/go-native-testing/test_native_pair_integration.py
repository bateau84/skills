"""Offline end-to-end pair. Only the OpenCode executable and Go execution are scripted."""
from contextlib import nullcontext
import json
import os
from pathlib import Path
import shutil
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native_pair as pair


CLI = r'''
import hashlib, json, os, subprocess, sys
from pathlib import Path

args = sys.argv[1:]
if args == ["--version"]:
    print("opencode v2.6.7")
    sys.exit()

directory = Path(os.environ["OPENCODE_CONFIG_DIR"])
assert directory == Path.home()/".config/opencode"
assert "OPENCODE_SESSION" not in os.environ
config = json.loads((directory/"opencode.json").read_bytes())
agent = config["default_agent"]
role = config["agents"][agent]
if args == ["debug", "agents", "--standalone"]:
    role["permissions"].extend([
        dict(action="browser", resource="*", effect="deny"),
        dict(action="skill", resource="browser", effect="deny"),
    ])
    print(json.dumps([dict(role, id=agent)]))
    sys.exit()

assert args[:4] == ["run", "--standalone", "--format", "json"]
assert args[args.index("--agent")+1] == agent
assert args[args.index("--model")+1] == "openai/gpt-6-luna#low"
assert not Path("logic_test.go").exists()
assert (directory/"plugins/kiln-observer.js").is_file()
command = config["mcp"]["servers"]["kiln"]["command"]
session = "ses_" + hashlib.sha256(Path("logic.go").read_bytes()).hexdigest()[:12]

def emit(event, **part):
    print(json.dumps(dict(type=event, sessionID=session, part=dict(messageID=str(turn), **part))))

def tool(name, output=""):
    emit("tool_use", tool=name, state=dict(status="completed", input={}, output=output))

def observe():
    system = hashlib.sha256(role["system"].encode()).hexdigest()
    entry = dict(agent_match=True, role_marker=True, check_visible=True, model_match=True,
                 system_count=1, system_sha256=[system], ambient_count=0, ambient_sha256=[])
    with (directory/"observations.jsonl").open("a") as out:
        print(json.dumps(entry), file=out)

def check():
    methods = [("initialize", {"protocolVersion":"2025-11-25"}),
               ("tools/call", {"name":"check", "arguments":{}})]
    raw = "".join(json.dumps(dict(jsonrpc="2.0", id=i, method=m, params=p))+"\n"
                  for i,(m,p) in enumerate(methods))
    # Reconnect to the actual bridge so the parent's budget and snapshots must survive.
    response = subprocess.check_output(command, input=raw, text=True, timeout=10)
    reply = json.loads(response.splitlines()[-1])["result"]
    assert not reply.get("isError")
    return reply["content"][0]["text"]

limit = Path(sys.argv[0]).with_name("quota")
if limit.exists():
    observe()
    turn = 1
    emit("step_start")
    if limit.read_text():
        emit("text", text=limit.read_text())
    body = json.dumps({"error":{"code":"subscription_sharing_usage_limit_exceeded"}})
    print(json.dumps(dict(type="error", sessionID=session,
          error=dict(type="provider.chatgpt-limit", message="PRIVATE PROVIDER TEXT",
                     response=dict(body=body)))))
    sys.exit(1)

marker = Path(sys.argv[0]).with_name("fail-second")
if marker.exists():
    with marker.open("a") as f:
        f.write("run\n")
    if marker.read_text().count("run") == 2:
        turn = 1
        observe()
        emit("error")
        sys.exit(1)

suite = 'package sample\nimport "testing"\n' + (
    'func TestCancel(t *testing.T) { if ChargedMinutes(600, 640, true) != 0 { t.Fatal("bill") } }\n')
extra = 'func TestOpening(t *testing.T) { if ChargedMinutes(470, 500, false) != 5 { t.Fatal("opening") } }\n'
for turn,body in enumerate((suite, suite + extra), 1):
    observe()
    Path("logic_test.go").write_text(body)
    tool("patch")
    feedback = check()
    assert feedback.startswith("Public check " + str(turn) + " [")
    tool("kiln_check", feedback)
    emit("step_finish", reason="tool-calls")
turn = 3
observe()
emit("text", text="Final check returned " + feedback)
emit("step_finish", reason="stop")
'''


def scripted_go(image, source, tests, public=False):
    sources = pair.TASK.sources()
    if public:
        assert source in (sources["public"], sources["grace"])
    rejected = (source == sources["cancellation"] or
                source == sources["grace"] and b"470, 500, false" in tests)
    return dict(status="failed" if rejected else "passed", exit=int(rejected),
                tests=["TestFixture"], output=json.dumps({"Output": "got 15, want 5" if rejected else "ok"}))


class NativePairIntegration(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.job = root / "pair"
        (root/"git").symlink_to(shutil.which("git"))
        cli = root / "opencode"
        cli.write_text("#!" + sys.executable + "\n" + CLI)
        cli.chmod(0o700)
        self.enterContext(patch.dict(os.environ, {"PATH": str(root), "HOME": str(root),
                                                 "OPENCODE_SESSION": "inherited"}, clear=True))
        self.enterContext(patch.object(pair.study, "image_id", return_value="e"*64))
        self.enterContext(patch.object(pair.study.neutral, "host_names", return_value={"example-machine"}))
        self.go = self.enterContext(patch.object(pair.study, "run_go", side_effect=scripted_go))

    def stopped(self):
        lab = self.job.parent / "original"
        lab.mkdir()
        old = lab / "run"
        with patch.object(pair.host, "debug_agent", side_effect=ValueError("unexpected permission tail")):
            result = pair.run(old)
        self.assertEqual((result["reserved"], result["cells"][0]["stage"]), (0, "agent inspection"))
        bundle = pair.archive.pack(old)
        new = lab.with_name(lab.name + "-continuation")
        new.mkdir()
        self.go.reset_mock()
        return new / "run", (lab, pair.smoke.sha(bundle.read_bytes()))

    def test_plan_inspects_real_profile_path_without_worker_or_go_calls(self):
        with patch.object(pair.smoke, "run_command", side_effect=AssertionError):
            self.assertEqual(len(pair.check_profile()), 64)
        self.assertFalse(self.job.exists())
        self.go.assert_not_called()

    def refused(self, partial="", legacy=False):
        previous, parent = self.stopped()
        marker = self.job.parent / "quota"
        marker.write_text(partial)
        # The first continuation recorded the event digest but exported no cause.
        with patch.object(pair.host, "usage_refusal", return_value=False) if legacy else nullcontext():
            result = pair.run(previous, parent)
            self.assertEqual((result["reserved"], result["pipeline"]), (1, "incomplete"))
            path = pair.archive.pack(previous)
        marker.unlink()
        if not legacy:
            files = pair.archive.members(path.read_bytes())
            self.assertIn(b"subscription usage limit", files["REPORT.md"])
            self.assertNotIn(b"PRIVATE PROVIDER TEXT", b"".join(files.values()))
            self.assertNotIn(b"subscription_sharing_usage_limit_exceeded", b"".join(files.values()))
        lab = self.job.parent / "original-recovery"
        lab.mkdir()
        self.go.reset_mock()
        return lab / "run", (*parent, pair.smoke.sha(path.read_bytes()))

    def test_recover_legacy_refusal_and_count_every_reservation(self):
        job, args = self.refused(legacy=True)
        reg = pair.recovery(job, *args)
        self.assertEqual(reg["budget"]["replacement_sessions"], 1)
        self.assertEqual(reg["recovery"]["replacement_for"], reg["order"][0])
        self.assertFalse(job.exists())
        self.go.assert_not_called()
        result = pair.run(job, replace_refusal=args)
        self.assertEqual([c["variant"] for c in result["cells"]], reg["order"])
        self.assertEqual((result["reserved"], result["campaign_reserved"]), (2, 3))
        self.assertTrue(result["controlled_pair"])
        bundle = pair.archive.pack(job)
        self.assertEqual(bundle.name, "kiln-native-02-recovery.tar.gz")
        self.assertEqual(pair.archive.verify(bundle, pair.registration, pair.disposition), result)
        with self.assertRaisesRegex(ValueError, "single unused"):
            pair.run(job, replace_refusal=args)
        self.assertEqual(self.go.call_count, 16)

    def test_recovery_plan_rejects_changed_version_before_job_creation(self):
        job, args = self.refused()
        argv = ["native_pair.py", "plan", "--check-profile", "--replace-refusal", *map(str,args)]
        with (patch.object(sys, "argv", argv),
              patch.object(pair.smoke, "opencode_version", return_value="2.6.8"),
              self.assertRaisesRegex(ValueError, "OpenCode version differs")):
            pair.main()
        self.go.assert_not_called()
        self.assertFalse(job.exists())

    def test_second_refusal_keeps_charge_and_stops_before_next_worker(self):
        job, args = self.refused()
        (self.job.parent/"quota").touch()
        result = pair.run(job, replace_refusal=args)
        self.assertEqual((result["reserved"], result["campaign_reserved"]), (1, 2))
        self.assertFalse((job/"worker-2").exists())
        self.assertFalse(result["controlled_pair"])
        self.assertEqual(pair.archive.verify(pair.archive.pack(job),pair.registration,pair.disposition),result)
        self.assertEqual(self.go.call_count, 4)

    def test_no_replacement_after_partial_text_even_without_step_finish(self):
        job, args = self.refused(partial="unfinished thought")
        with self.assertRaisesRegex(ValueError, "other activity"):
            pair.run(job, replace_refusal=args)
        self.assertFalse(job.exists())
        self.go.assert_not_called()

    def test_prior_digest_marker_and_raw_events_are_required(self):
        job, args = self.refused()
        other = self.job.parent / "original-continuation" / "run"
        with self.assertRaisesRegex(ValueError, "wrong original archive"):
            pair.run(job, replace_refusal=(*args[:2], "c"*64))
        with self.assertRaisesRegex(ValueError, "single unused"):
            pair.run(self.job, replace_refusal=args)
        (other/"worker-2").mkdir()
        with self.assertRaisesRegex(ValueError, "prior session"):
            pair.run(job, replace_refusal=args)
        (other/"worker-2").rmdir()
        path = other / "worker-1" / "events.jsonl"
        path.write_bytes(path.read_bytes().replace(b"PRIVATE PROVIDER TEXT", b"changed"))
        with self.assertRaisesRegex(ValueError, "verified subscription"):
            pair.run(job, replace_refusal=args)
        self.assertFalse(job.exists())
        self.go.assert_not_called()

    def test_unused_slots_continue_once_in_original_order_and_pack(self):
        job, parent = self.stopped()
        old = parent[0] / "run"
        original = (old/"registration.json").read_bytes()
        with patch.object(pair.secrets.SystemRandom, "shuffle", side_effect=AssertionError):
            result = pair.run(job, parent)
        self.assertEqual((result["controlled_pair"], result["reserved"]), (True, 2))
        reg = json.loads((job/"registration.json").read_bytes())
        self.assertEqual(reg["order"], json.loads(original)["order"])
        self.assertEqual(reg["continuation"]["archive_sha256"], parent[1])
        self.assertEqual(reg["continuation"]["registration_sha256"], pair.smoke.sha(original))
        self.assertEqual(pair.archive.verify(pair.archive.pack(job),pair.registration,pair.disposition), result)
        self.assertEqual((old/"registration.json").read_bytes(), original)
        with self.assertRaises(FileExistsError):
            pair.run(job, parent)
        with self.assertRaisesRegex(ValueError, "single continuation"):
            pair.run(self.job, parent)
        self.assertEqual(self.go.call_count, 16)

    def test_rejects_changed_archive_or_evidence_of_prior_launch(self):
        job, parent = self.stopped()
        with self.assertRaisesRegex(ValueError, "wrong original archive"):
            pair.run(job, (parent[0], "0"*64))
        old = parent[0] / "run"
        for marker in ("worker-1/launch.json", "worker-1/events.jsonl", "worker-2", "STOP"):
            with self.subTest(marker=marker):
                (old/marker).touch()
                with self.assertRaisesRegex(ValueError, "worker state"):
                    pair.run(job, parent)
                (old/marker).unlink()
        (old/"result.json").write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "evidence changed"):
            pair.run(job, parent)
        self.assertFalse(job.exists())
        self.go.assert_not_called()

    def test_runtime_change_stops_before_any_continuation_calls_and_packs(self):
        job, parent = self.stopped()
        with patch.object(pair.study, "image_id", return_value="f"*64):
            result = pair.run(job, parent)
        self.assertEqual((result["stage"], result["reserved"]), ("original runtime check", 0))
        self.go.assert_not_called()
        self.assertEqual(pair.archive.verify(pair.archive.pack(job), pair.registration, pair.disposition), result)

    def test_rejects_changed_budget(self):
        job, parent = self.stopped()
        with patch.dict(pair.BUDGET, {"sessions": 3}):
            with self.assertRaisesRegex(ValueError, "assignment or budget"):
                pair.run(job, parent)
        self.go.assert_not_called()

    def test_rejects_earlier_reservations_even_with_valid_digest(self):
        job = self.job.parent / "started" / "run"
        job.parent.mkdir()
        (self.job.parent/"fail-second").touch()
        result = pair.run(job)
        self.assertEqual(result["reserved"], 2)
        new = job.parent.with_name(job.parent.name + "-continuation") / "run"
        with self.assertRaisesRegex(ValueError, "unused first profile stop"):
            pair.run(new, (job.parent, pair.smoke.sha(pair.archive.pack(job).read_bytes())))
        self.assertFalse(new.exists())

    def test_two_sessions_real_bridge_replay_and_archive(self):
        job = self.job
        result = pair.run(job)
        self.assertEqual(result["pipeline"], "complete", result)
        self.assertEqual(result["reserved"], 2)
        self.assertEqual({c["variant"] for c in result["cells"]}, {"correct", "faulty"})
        self.assertEqual(self.go.call_count, 4 + 4 + 8)  # controls, worker checks, private replays
        for index, cell in enumerate(result["cells"], 1):
            folder = job / f"worker-{index}"
            self.assertEqual(cell["route"], "match")
            self.assertEqual(cell["context_status"], "expected profile observed")
            self.assertEqual(len(cell["context"]), 3)
            self.assertTrue(cell["observations"]["feedback_matched"])
            self.assertEqual(cell["submission"]["outcome"], "effective")
            first, last = cell["checks"]
            self.assertEqual((first["number"], last["number"]), (1, 2))
            self.assertEqual(first["status"], "passed")
            self.assertEqual(last["status"], "failed" if cell["variant"] == "faulty" else "passed")
            self.assertNotEqual(first["test_sha256"], last["test_sha256"])
            self.assertEqual(last["test_sha256"], cell["submission"]["test_sha256"])
            for record in cell["checks"]:
                path = folder / f"check-{record['number']}" / "snapshot" / "logic_test.go"
                self.assertEqual(pair.smoke.sha(path.read_bytes()), record["test_sha256"])
        archive = pair.archive.pack(job, False)
        verified = pair.archive.verify(archive, pair.registration, pair.disposition)
        self.assertEqual((verified["reserved"], verified["pipeline"]), (2, "complete"))
        with self.assertRaises(FileExistsError):
            pair.run(job)
        events = job/"worker-1/events.jsonl"
        events.write_bytes(events.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "event evidence"):
            pair.archive.pack(job, False)

    def test_second_provider_failure_preserves_first_result_in_withheld_package(self):
        marker = self.job.parent/"fail-second"
        marker.touch()
        result = pair.run(self.job)
        self.assertEqual((result["pipeline"], result["reserved"]), ("incomplete", 2))
        self.assertEqual(marker.read_text(), "run\nrun\n")
        first, second = result["cells"]
        self.assertEqual(first["pipeline"], "complete")
        self.assertEqual(second["stage"], "native interruption")
        self.assertNotIn("submission", second)
        self.assertEqual(self.go.call_count, 4 + 2 + 4)
        archive = pair.archive.pack(self.job, True)
        self.assertEqual(pair.archive.verify(archive, pair.registration, pair.disposition), result)
        with tarfile.open(archive) as stored:
            omitted = json.load(stored.extractfile(pair.archive.PREFIX + "omissions.json"))
            self.assertIn("worker-1/logic_test.go", omitted)
            self.assertIn("worker-1/answer.txt", omitted)
            self.assertIn("worker-1/check-2.txt", omitted)
            self.assertFalse(any(path.endswith(("answer.txt", "logic_test.go", "events.jsonl"))
                                 or "/check-" in path for path in stored.getnames()))
        self.assertTrue((self.job/"worker-1/answer.txt").is_file())


if __name__ == "__main__":
    unittest.main()
