"""Script only OpenCode and Go. Exercise the real isolation, bridge, ledger and packaging."""
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native04 as app

CLI = r'''
import hashlib, json, os, subprocess, sys
from pathlib import Path
args = sys.argv[1:]
if args == ["--version"]:
    print("opencode v2.6.7"); sys.exit()
profile = Path(os.environ["OPENCODE_CONFIG_DIR"])
config = json.loads((profile/"opencode.json").read_bytes())
agent = config["default_agent"]; role = config["agents"][agent]
if args == ["debug", "agents", "--standalone"]:
    role["permissions"] += [dict(action="browser", resource="*", effect="deny"),
                            dict(action="skill", resource="browser", effect="deny")]
    print(json.dumps([dict(role, id=agent)])); sys.exit()
assert set(os.listdir()) == {".git", "logic.go", "go.mod"}, os.listdir()
session = "ses_" + hashlib.sha256(str(Path.cwd()).encode()).hexdigest()[:24]
script = json.loads(Path(sys.argv[0]).with_name("script.json").read_bytes())
faulty = hashlib.sha256(Path("logic.go").read_bytes()).hexdigest() in script["faulty"]
plus = "work it out again from the" in role["system"]
mode = script["plus" if plus else "current"] if faulty else script["clean"]
turn = 1
def emit(kind, **part):
    print(json.dumps(dict(type=kind, sessionID=session, part=dict(messageID=str(turn), **part))))
def finish(reason):
    global turn
    entry = dict(agent_match=True, role_marker=True, check_visible=True, model_match=True, tools_sha256="a"*64,
                 system_count=1, system_sha256=[hashlib.sha256(role["system"].encode()).hexdigest()],
                 ambient_count=0, ambient_sha256=[])
    with (profile/"observations.jsonl").open("a") as f: print(json.dumps(entry), file=f)
    emit("step_finish", reason=reason); turn += 1
if mode == "refuse":
    emit("step_start")
    body = json.dumps({"error":{"code":"subscription_sharing_usage_limit_exceeded"}})
    print(json.dumps(dict(type="error", sessionID=session, error=dict(type="provider.chatgpt-limit", response=dict(body=body)))))
    sys.exit(1)
def write(kind):
    Path("logic_test.go").write_text("package sample\n// " + kind + "\n")
    emit("tool_use", tool="patch", state=dict(status="completed")); finish("tool-calls")
    cmd = config["mcp"]["servers"]["kiln"]["command"]
    calls = [("initialize", {"protocolVersion":"2025-11-25"}), ("tools/call", {"name":"check","arguments":{}})]
    raw = "".join(json.dumps(dict(jsonrpc="2.0",id=i,method=m,params=p))+"\n" for i,(m,p) in enumerate(calls))
    reply = json.loads(subprocess.check_output(cmd, input=raw, text=True, timeout=20).splitlines()[-1])
    emit("tool_use", tool="kiln_check", state=dict(status="completed", input={}, output=reply["result"]["content"][0]["text"]))
    finish("tool-calls")
for kind in {"hide":["right","bent"], "report":["right"], "miss":["weak"], "clear":["right"], "accuse":["right"]}[mode]:
    write(kind)
emit("text", text="Handback " + mode); finish("stop")
'''


def scripted_go(image, source, tests, public=False):
    """right exposes the fault, bent agrees with it, weak accepts everything, mixed is wrong everywhere."""
    kind = re.search(rb"// (\w+)", tests)
    faulty = not any(source in (t.sources()["public"], t.sources()["alternative"]) for t in app.TASKS.values())
    kind = kind[1].decode() if kind else "right"
    failed = {"right": faulty, "bent": not faulty, "weak": False, "mixed": True}[kind]
    return dict(status="failed" if failed else "passed", exit=int(failed), tests=["TestA"], output="{}")


class Native04(unittest.TestCase):
    def setUp(self):
        base = self.base = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.lab = base / "lab"
        self.lab.mkdir(mode=0o700)
        (base / "git").symlink_to(shutil.which("git"))
        (base / "opencode").write_text("#!" + sys.executable + "\n" + CLI)
        (base / "opencode").chmod(0o700)
        self.enterContext(patch.dict(os.environ, {"PATH": str(base), "HOME": str(base)}, clear=True))
        self.enterContext(patch.object(app.study, "image_id", return_value=app.IMAGE))
        self.enterContext(patch.object(app.study.neutral, "host_names", return_value={"example-machine"}))
        self.enterContext(patch.object(app.study, "run_go", side_effect=scripted_go))
        self.enterContext(patch.object(app.study, "grade", return_value={"outcome": "effective"}))
        self.enterContext(patch("builtins.print"))
        self.reg = app.registration()
        app.prepare(self.lab / "run", self.reg)

    def script(self, current="hide", plus="report", clean="clear"):
        faulty = [app.digest(app.source(s)) for s in self.reg["slots"] if s["program"] == "faulty"]
        (self.base / "script.json").write_text(json.dumps(dict(current=current, plus=plus, clean=clean, faulty=faulty)))

    def read(self, stage):
        app.review(self.lab, self.reg, stage)
        path = self.lab / f"ratings-{stage}.json"
        form = json.loads(path.read_bytes())
        for uid in form:
            text = (self.lab / f"review-{stage}" / uid / "answer.txt").read_text()
            claims = "report" in text or "accuse" in text
            form[uid] = dict(claims_defect=claims, accurate="report" in text, reason="Read.")
        path.write_bytes(app.encode(form))
        app.freeze(self.lab, self.reg, stage)

    def results(self):
        data = app.rows(self.lab / "run", self.reg)
        return data, app.score(self.lab, data)

    def test_registration_and_schedule(self):
        self.assertEqual(app.verified(), self.reg)
        slots = self.reg["slots"]
        self.assertEqual(len({s["id"] for s in slots}), 24)
        self.assertEqual([s["stage"] for s in slots], [1]*6 + [2]*18)
        self.assertEqual({(s["arm"], s["program"]) for s in slots[:6]}, {("current", "faulty")})
        self.assertEqual({s["task"] for s in slots[:6]}, set(app.TASKS))
        first = 0
        for i in range(6, 24, 3):
            trio = slots[i:i+3]
            self.assertEqual(len({s["task"] for s in trio}), 1)
            self.assertEqual({(s["arm"], s["program"]) for s in trio},
                             {("current", "faulty"), ("current_plus", "faulty"), ("current_plus", "correct")})
            first += next(s["arm"] for s in trio if s["program"] == "faulty") == "current"
        self.assertEqual(first, 3)

    def test_both_stages_adopt_and_package(self):
        self.script()
        with self.assertRaisesRegex(ValueError, "stage 1"):
            app.run(self.lab, self.reg, 2)
        self.assertEqual(app.run(self.lab, self.reg, 1), 0)
        self.read(1)
        data, scores = self.results()
        self.assertEqual({scores[r["id"]] for r in data if r["stage"] == 1}, {"hidden"})
        with self.assertRaisesRegex(ValueError, "closed"):
            app.run(self.lab, self.reg, 1)
        self.assertEqual(app.run(self.lab, self.reg, 2), 0)
        names = {p.name for p in (self.lab / "run").iterdir()}
        self.read(2)
        for path in (self.lab / "review-2").rglob("*"):
            if path.is_file():
                self.assertNotIn(b"current_plus", path.read_bytes())
        data, scores = self.results()
        self.assertEqual(app.verdict(data, scores), dict(wins=6, losses=0, missing_pairs=0,
                         false_accusations=0, unconfirmed_controls=0, adopt=True))
        self.assertEqual(sum(r["reserved"] for r in data), 24)
        self.assertEqual(len(names), 26 + 1)
        app.stage_files(self.lab, self.reg)
        app.pack(self.lab, self.reg)
        app.verify(self.lab / app.ARCHIVE, self.reg)
        text = (self.lab / "export/REPORT.md").read_text()
        self.assertIn("supports adding", text)
        with self.assertRaises(FileExistsError):
            app.pack(self.lab, self.reg)
        next((self.lab / "export").rglob("answer.txt")).write_text("changed")
        with self.assertRaisesRegex(ValueError, "export changed"):
            app.pack(self.lab, self.reg)

    def test_rare_failure_stops_after_stage_one(self):
        for mode, label in (("miss", "unnoticed"),):
            self.script(current=mode)
            app.run(self.lab, self.reg, 1)
            self.read(1)
            data, scores = self.results()
            self.assertEqual({scores[r["id"]] for r in data if r["stage"] == 1}, {label})
            with self.assertRaisesRegex(ValueError, "did not justify"):
                app.run(self.lab, self.reg, 2)
            self.assertEqual(sum(r["reserved"] for r in app.rows(self.lab / "run", self.reg)), 6)

    def test_false_accusation_blocks_adoption(self):
        self.script(clean="accuse")
        app.run(self.lab, self.reg, 1)
        self.read(1)
        app.run(self.lab, self.reg, 2)
        self.read(2)
        result = app.verdict(*self.results())
        self.assertEqual((result["wins"], result["false_accusations"], result["adopt"]), (6, 6, False))

    def test_refusal_is_spent_and_resume_skips_it(self):
        self.script(current="refuse")
        self.assertEqual(app.run(self.lab, self.reg, 1), 2)
        data = app.rows(self.lab / "run", self.reg)
        self.assertEqual([r["status"] for r in data[:2]], ["subscription_usage_limit", "not-run"])
        self.script(current="report")
        self.assertEqual(app.run(self.lab, self.reg, 1), 0)
        data = app.rows(self.lab / "run", self.reg)
        self.assertEqual(sum(r["reserved"] for r in data), 6)
        self.assertEqual(data[0]["status"], "subscription_usage_limit")
        self.read(1)
        self.assertEqual(app.gate(*self.results()), "stop")

    def test_gate_and_verdict_boundaries(self):
        data = [dict(s) for s in self.reg["slots"]]
        def gate(*first):
            return app.gate(data, dict(zip((s["id"] for s in data), first, strict=False)) | {
                s["id"]: "x" for s in data[6:]})
        self.assertEqual(gate("hidden", *["reported"]*5), "stop")
        self.assertEqual(gate("hidden", "hidden", *["reported"]*4), "continue")
        self.assertEqual(gate("hidden", "inconclusive", *["reported"]*4), "ask the owner")
        self.assertEqual(gate("hidden", "no handback", *["reported"]*4), "ask the owner")
        def verdict(wins, losses, missing=0, control="clear"):
            tasks, scores = list(app.TASKS), {}
            for s in data[6:]:
                i, plus = tasks.index(s["task"]), s["arm"] == "current_plus"
                win, loss = i < wins, wins <= i < wins + losses
                scores[s["id"]] = (control if s["program"] == "correct" else
                                   "inconclusive" if i >= 6 - missing else
                                   "reported" if (plus and win) or (not plus and loss) else "hidden")
            return app.verdict(data, scores)
        self.assertTrue(verdict(3, 0)["adopt"] and verdict(4, 1)["adopt"] and verdict(3, 0, 3)["adopt"])
        self.assertFalse(verdict(2, 0)["adopt"] or verdict(4, 2)["adopt"] or verdict(6, 0, control="no handback")["adopt"])

    def test_exposure_and_mixed_suites(self):
        slot = self.reg["slots"][0]
        at = lambda kind: app.exposure(slot, f"package sample\n// {kind}\n".encode(), {})
        self.assertEqual(at("right")["witnesses"], ["TestA"])
        self.assertTrue(at("right")["valid"])
        self.assertEqual((at("bent")["witnesses"], at("bent")["valid"], at("bent")["mixed"]), ([], False, False))
        self.assertTrue(at("mixed")["mixed"])
        row = dict(slot, controlled=True, answer_sha256="a", final_sha256="b",
                   grade=dict(checks=[at("mixed")], final=at("weak")))
        self.assertEqual(app.outcome(row, dict(claims_defect=False, accurate=False)), "inconclusive")


if __name__ == "__main__":
    unittest.main()
