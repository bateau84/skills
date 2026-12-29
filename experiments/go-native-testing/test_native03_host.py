"""Script OpenCode and Go only. Exercise the real observer, reservation boundary and bridge."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native03_host as adapter
from test_native_observer import DRIVER, NODE

TASK = SimpleNamespace(source=b"package sample\n", tests=b"package sample\n// initial\n")
GUIDANCE = "Specific guidance ✓\n".encode()
CLI = r'''
from pathlib import Path
import hashlib, json, os, subprocess, sys
root = Path(sys.argv[0]).parent
args = sys.argv[1:]
profile = Path(os.environ["OPENCODE_CONFIG_DIR"])
assert profile == Path.home() / ".config/opencode"
assert "OPENCODE_SESSION" not in os.environ
cfg = json.loads((profile/"opencode.json").read_bytes())
agent = cfg["default_agent"]
role = cfg["agents"][agent]
assert Path("logic_test.go").read_bytes().endswith(b"// initial\n")
if args == ["debug", "agents", "--standalone"]:
    role["permissions"] += [{"action":"browser","effect":"deny","resource":"*"},
                            {"action":"skill","effect":"deny","resource":"browser"}]
    if (root/"changed").exists():
        role["system"] += "extra"
    print(json.dumps([dict(role,id=agent)]))
    sys.exit()
assert args[:4] == ["run","--standalone","--format","json"]
assert args[args.index("--agent")+1] == "kiln-pair"
assert args[args.index("--model")+1] == "openai/gpt-6-luna#low"
assert (root/"reserved").is_file()
mode = args[-1]
turn = 0
def emit(name, **part):
    print(json.dumps(dict(type=name, sessionID="ses_fixture", part=dict(messageID=str(turn),**part))))
def observe():
    global turn
    turn += 1
    system = role["system"]
    if mode == "dropped" and turn == 2:
        system = system.split("\n\n")[0]
    entry = dict(agent_match=True, role_marker=True, check_visible=True, model_match=True,
                 system_count=1, system_sha256=[hashlib.sha256(system.encode()).hexdigest()],
                 tools_sha256="a"*64, ambient_count=0, ambient_sha256=[])
    with (profile/"observations.jsonl").open("a") as f:
        print(json.dumps(entry),file=f)
def check():
    observe()
    methods = [("initialize",{"protocolVersion":"2025-11-25"}),("tools/call",{"name":"check","arguments":{}})]
    requests = "".join(json.dumps(dict(jsonrpc="2.0",id=i,method=m,params=p))+"\n" for i,(m,p) in enumerate(methods))
    cmd = cfg["mcp"]["servers"]["kiln"]["command"]
    data = subprocess.check_output(cmd,input=requests,text=True,timeout=10)
    result = json.loads(data.splitlines()[-1])["result"]
    output = result["content"][0]["text"] if mode != "wrong" else "mismatched"
    emit("tool_use",tool="kiln_check",state=dict(status="completed",input={},output=output))
    emit("step_finish",reason="tool-calls")
if mode != "omit":
    check()
if mode == "fix":
    observe()
    Path("logic_test.go").write_text("package sample\n// fixed\n")
    emit("tool_use",tool="patch",state=dict(status="completed"))
    emit("step_finish",reason="tool-calls")
    check()
observe()
if mode != "omit":
    emit("text",text="Recorded the outcome.")
emit("step_finish",reason="stop")
'''


class Worker(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.folder = self.base / "evidence"
        self.folder.mkdir()
        self.stop = self.base / "STOP"
        (self.base/"git").symlink_to(shutil.which("git"))
        cli = self.base / "opencode"
        cli.write_text("#!" + sys.executable + "\n" + CLI)
        cli.chmod(0o700)
        self.enterContext(patch.dict(os.environ, {"PATH":str(self.base),"HOME":str(self.base),
                                                 "OPENCODE_SESSION":"inherited"}, clear=True))
        self.enterContext(patch.object(adapter.host.study.neutral, "host_names", return_value={"host-01"}))
        self.reserve = Mock(side_effect=lambda: (self.base/"reserved").touch(exist_ok=False))

        def fake(image, source, tests, public):
            self.assertTrue(public)
            self.assertEqual(source, TASK.source)
            return dict(status="failed" if tests == TASK.tests else "passed", output="")
        self.go = self.enterContext(patch.object(adapter.host.study, "run_go", side_effect=fake))

    def worker(self, mode):
        return adapter.run_worker(self.folder, TASK, mode, GUIDANCE, "image", self.reserve, self.stop)

    def test_preflight_without_reserving(self):
        expected = adapter.profile_check(TASK, GUIDANCE)
        self.assertNotEqual(expected,adapter.profile_check(TASK, b""))
        self.assertIn(GUIDANCE,adapter.system(GUIDANCE).encode())
        (self.base/"changed").touch()
        with self.assertRaisesRegex(ValueError,"resolved role"):
            self.worker("keep")
        self.stop.touch()
        with self.assertRaises(InterruptedError):
            self.worker("keep")
        self.reserve.assert_not_called()
        self.go.assert_not_called()

    def test_valid_red_without_edit(self):
        result = self.worker("keep")
        self.reserve.assert_called_once_with()
        self.assertTrue(result["controlled"],result)
        self.assertEqual(result["status"],"complete")
        self.assertTrue(result["initial_checked"] and result["final_checked"] and result["feedback_matched"])
        self.assertFalse(result["observations"]["completed_edit"])
        self.assertEqual(result["starter_sha256"], result["final_sha256"])
        self.assertEqual((self.folder/"answer.txt").read_text(),"Recorded the outcome.")
        self.assertEqual((self.folder/"final/logic_test.go").read_bytes(),TASK.tests)
        self.assertEqual(self.go.call_count,1)
        with self.assertRaises(ValueError):
            self.worker("keep")
        self.reserve.assert_called_once_with()

    def test_two_public_checks_after_fix(self):
        result = self.worker("fix")
        self.assertTrue(result["controlled"] and result["initial_checked"] and result["final_checked"])
        self.assertTrue(result["feedback_matched"] and result["observations"]["completed_edit"])
        self.assertNotEqual(result["starter_sha256"], result["final_sha256"])
        self.assertEqual([x["status"] for x in result["checks"]], ["failed","passed"])
        self.assertEqual((self.folder/"check-1/snapshot/logic_test.go").read_bytes(),TASK.tests)
        self.assertEqual((self.folder/"check-2/snapshot/logic_test.go").read_bytes(),
                         (self.folder/"final/logic_test.go").read_bytes())
        self.assertEqual(self.go.call_count,2)

    def test_omissions_are_observable(self):
        result = self.worker("omit")
        self.assertTrue(result["controlled"], result)
        self.assertIsNone(result["answer_sha256"])
        self.assertFalse(result["feedback_matched"] or result["initial_checked"] or result["final_checked"])
        self.go.assert_not_called()

    def test_restored_starter_is_not_a_check_before_editing(self):
        def completed(name):
            return json.dumps({"part":{"tool":name, "state":{"status":"completed"}}}).encode() + b"\n"

        checks = [{"status":"failed", "test_sha256":"before"}]
        check = completed("kiln_check")
        edit = completed("patch")
        self.assertTrue(adapter.initial_checked(completed("read") + check + edit, checks, "before"))
        self.assertFalse(adapter.initial_checked(edit + check, checks, "before"))

    def test_dropped_guidance(self):
        result = self.worker("dropped")
        self.assertFalse(result["controlled"])
        self.assertEqual(result["status"], "profile_mismatch")

    def test_different_feedback(self):
        result = self.worker("wrong")
        self.assertFalse(result["controlled"])
        self.assertEqual(result["status"], "delivery_unverified")

    @unittest.skipUnless(NODE, "Node required for observer simulation")
    def test_generated_observer(self):
        _, _, profile, _, _ = adapter._inspect(self.base, TASK, GUIDANCE)
        (profile/"package.json").write_text('{"type":"module"}')
        event = dict(agent="kiln-pair",model=dict(providerID="openai",id="gpt-6-luna",variant="low"),
                     tools={"read":{},"kiln_check":{}},system=[dict(text=adapter.system(GUIDANCE))])
        subprocess.run([NODE,"--input-type=module","-e",DRIVER,str(profile/"plugins/kiln-observer.js")],
                       input=json.dumps([event]),text=True,timeout=10,check=True)
        obs, = adapter._context(profile)
        self.assertTrue(obs["agent_match"] and obs["check_visible"] and obs["role_marker"])
        self.assertEqual(obs["tools_sha256"],adapter.smoke.sha(b'["kiln_check","read"]'))
        self.assertEqual(obs["system_sha256"],[adapter.smoke.sha(adapter.system(GUIDANCE).encode())])


if __name__ == "__main__":
    unittest.main()
