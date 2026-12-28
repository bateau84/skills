"""Offline end-to-end pair. Only the OpenCode executable and Go execution are scripted."""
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
