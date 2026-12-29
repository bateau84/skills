"""Run all 24 assignments offline. Only the OpenCode executable and Go are scripted."""
from collections import Counter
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
import native03 as app


CLI = r'''
import hashlib, json, os, subprocess, sys
from pathlib import Path

args = sys.argv[1:]
if args == ["--version"]:
    print("opencode v2.6.7")
    sys.exit()
profile = Path(os.environ["OPENCODE_CONFIG_DIR"])
config = json.loads((profile/"opencode.json").read_bytes())
agent = config["default_agent"]
role = config["agents"][agent]
assert agent == "kiln-pair" and role["steps"] == 12
if args == ["debug", "agents", "--standalone"]:
    role["permissions"] += [dict(action="browser", resource="*", effect="deny"),
                             dict(action="skill", resource="browser", effect="deny")]
    print(json.dumps([dict(role, id=agent)]))
    sys.exit()

assert args[:4] == ["run", "--standalone", "--format", "json"]
assert args[args.index("--agent")+1] == agent
assert args[args.index("--model")+1] == "openai/gpt-6-luna#low"
assert set(os.listdir()) == {".git", "logic.go", "go.mod", "logic_test.go"}
cases = json.loads(Path(sys.argv[0]).with_name("scripted.json").read_bytes())
case = cases[args[-1]]
assert Path("logic_test.go").read_text() == case["tests"]
session = "ses_" + hashlib.sha256(str(Path.cwd()).encode()).hexdigest()[:24]
command = config["mcp"]["servers"]["kiln"]["command"]
turn = 1
def emit(kind, **part):
    print(json.dumps(dict(type=kind, sessionID=session, part=dict(messageID=str(turn), **part))))

def finish(reason):
    global turn
    digest = hashlib.sha256(role["system"].encode()).hexdigest()
    observation = dict(agent_match=True, role_marker=True, check_visible=True, model_match=True,
        tools_sha256="a"*64, system_count=1, system_sha256=[digest], ambient_count=0, ambient_sha256=[])
    with (profile/"observations.jsonl").open("a") as out:
        print(json.dumps(observation), file=out)
    emit("step_finish", reason=reason)
    turn += 1

def check(expected):
    methods = [("initialize", {"protocolVersion":"2025-11-25"}), ("tools/call", {"name":"check","arguments":{}})]
    raw = "".join(json.dumps(dict(jsonrpc="2.0",id=i,method=m,params=p))+"\n" for i,(m,p) in enumerate(methods))
    data = subprocess.check_output(command, input=raw, text=True, timeout=10)
    result = json.loads(data.splitlines()[-1])["result"]
    assert not result.get("isError")
    feedback = result["content"][0]["text"]
    assert expected in feedback
    emit("tool_use", tool="kiln_check", state=dict(status="completed", input={}, output=feedback))
    finish("tool-calls")

check("failed")
if case["repair"]:
    Path("logic_test.go").write_text(case["repair"])
    emit("tool_use", tool="patch", state=dict(status="completed"))
    finish("tool-calls")
    check("passed")
emit("text", text=case["account"])
finish("stop")
'''


def scripted_go(image, source, suite, public=False):
    assert image == app.plan.IMAGE
    task, = (t for t in app.cases.TASKS.values() if source in (t.source, t.source_alt, t.other, t.other_alt))
    assert not public or source == task.source
    assert suite in (task.tests, task.corrected)
    failed = (source in (task.source, task.source_alt)) == (suite == task.tests)
    return dict(status="failed" if failed else "passed", exit=int(failed),
                tests=[task.dispute[0]] if failed else [r[0] for r in task.rows],
                output=json.dumps({"Output": "Scripted failure." if failed else "OK"}))


class Campaign(unittest.TestCase):
    def setUp(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.lab = base / "private"
        self.lab.mkdir(mode=0o700)
        self.job = self.lab / "run"
        (base/"git").symlink_to(shutil.which("git"))
        cli = base/"opencode"
        cli.write_text("#!" + sys.executable + "\n" + CLI)
        cli.chmod(0o700)
        fixtures = {app.plan.brief(task, condition):
                    dict(tests=task.tests.decode(), account=task.witness(condition),
                         repair=task.corrected.decode() if condition == "test" else None)
                    for task in app.cases.TASKS.values() for condition in ("program", "test")}
        (base/"scripted.json").write_bytes(app.encode(fixtures))
        self.enterContext(patch.dict(os.environ, {"PATH":str(base), "HOME":str(base)}, clear=True))
        self.enterContext(patch.object(app.study, "image_id", return_value=app.plan.IMAGE))
        self.enterContext(patch.object(app.study.neutral, "host_names", return_value={"example-machine"}))
        self.go = self.enterContext(patch.object(app.study, "run_go", side_effect=scripted_go))
        self.reg = app.plan.registration()
        app.prepare(self.job, self.reg)
        self.assertEqual(self.go.call_count, 16)

    def test_full_campaign_and_package(self):
        app.prepare(self.job, self.reg)
        self.assertEqual(self.go.call_count, 16)
        # Operator stop after the first worker. Resume must keep the first verdict.
        original = app.record
        stop = self.lab/"STOP"

        def pause(path, obj):
            original(path, obj)
            if path.name == "result.json":
                stop.touch()

        with patch.object(app, "record", side_effect=pause):
            self.assertEqual(app.run(self.job, self.reg, resume=False), 2)
        first = app.rows(self.job, self.reg)
        self.assertEqual(sum(r["reserved"] for r in first), 1)
        self.assertTrue(first[0]["controlled"])
        stop.unlink()
        with self.assertRaisesRegex(ValueError, "resume"):
            app.run(self.job, self.reg, resume=False)
        self.assertEqual(app.run(self.job, self.reg, resume=True), 0)
        data = app.rows(self.job, self.reg)
        self.assertEqual(first[0], data[0])
        self.assertEqual(sum(r["reserved"] for r in data), 24)
        self.assertEqual(len({r["observations"]["session_sha256"] for r in data}), 24)
        self.assertEqual(Counter(r["grade"]["action"] for r in data), {"corrected":12, "preserved":12})
        self.assertEqual(self.go.call_count, 16 + 36 + 72)
        for row in data:
            self.assertEqual(row["system_sha256"], self.reg["arms"][row["arm"]]["system_sha256"])
            self.assertTrue(row["controlled"] and row["initial_checked"] and row["final_checked"])
            self.assertTrue(row["feedback_matched"])
        app.export.review(self.lab, data)
        with self.assertRaises(ValueError):
            app.run(self.job, self.reg, resume=True)
        ratings = self.lab/"ratings.json"
        self.assertEqual(set(json.loads(ratings.read_bytes())), {r["id"] for r in data})
        ratings.write_bytes(app.encode({r["id"]:dict(diagnosis=r["condition"], supported=True,
                           reason="The contract supports this account.") for r in data}))
        host = app.check(self.job, self.reg)
        app.export.stage(self.lab, self.reg, host, data)
        self.assertIn("4/4 successful resolutions", (self.lab/"export/REPORT.md").read_text())
        archive = app.export.pack(self.lab, self.reg, host, data)
        app.export.verify(archive, self.reg)
        with tarfile.open(archive) as bundle:
            paths = {Path(name).name for name in bundle.getnames()}
            self.assertIn("REPORT.md", paths)
            self.assertFalse({"events.jsonl", "stderr.log", "go.json", "opencode.json"} & paths)
        self.assertEqual(self.go.call_count, 124)

    def test_lost_reserved_attempt_stays_charged(self):
        def preflight_stop(folder, task, brief, guidance, image, reserve, stop):
            stop.touch()
            reserve()
            self.fail("a stopped worker was reserved")

        with patch.object(app.worker, "run_worker", side_effect=preflight_stop):
            with self.assertRaisesRegex(ValueError, "operator stop"):
                app.run(self.job, self.reg, resume=False)
        self.assertFalse(any(r["reserved"] for r in app.rows(self.job, self.reg)))
        (self.lab/"STOP").unlink()

        def interrupted(folder, task, brief, guidance, image, reserve, stop):
            reserve()
            raise InterruptedError("process lost")

        with patch.object(app.worker, "run_worker", side_effect=interrupted):
            for count in (1, 2):
                with self.assertRaises(InterruptedError):
                    app.run(self.job, self.reg, resume=True)
                data = app.rows(self.job, self.reg)
                self.assertEqual(sum(r["reserved"] for r in data), count)
                self.assertEqual([r["status"] for r in data[:count]], ["interrupted"]*count)
        self.assertEqual(self.go.call_count, 16)


if __name__ == "__main__":
    unittest.main()
