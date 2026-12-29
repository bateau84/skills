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
import native04_go as go

CLI = r'''
import hashlib, json, os, subprocess, sys
from pathlib import Path
args = sys.argv[1:]
if args == ["--version"]:
    print("opencode v2.6.7"); sys.exit()
profile = Path(os.environ["OPENCODE_CONFIG_DIR"])
config = json.loads((profile/"opencode.json").read_bytes())
agent = config["default_agent"]; role = config["agents"][agent]
if args == ["models", "--standalone"]:
    print("openai/gpt-6-luna\nopencode-go/gpt-6-luna"); sys.exit()
if args == ["debug", "agents", "--standalone"]:
    role["permissions"] += [dict(action="browser", resource="*", effect="deny"),
                            dict(action="skill", resource="browser", effect="deny")]
    print(json.dumps([dict(role, id=agent)])); sys.exit()
assert set(os.listdir()) == {".git", "logic.go", "go.mod"}, os.listdir()
assert args[args.index("--model")+1] == "opencode-go/gpt-6-luna#low"
observer = (profile/"plugins/kiln-observer.js").read_text()
assert 'providerID === "opencode-go"' in observer and '"openai"' not in observer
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
if mode == "steps":
    for _ in range(12): write("right")
    sys.exit()
if mode == "denied":
    emit("tool_use", tool="bash", state=dict(status="error")); mode = "report"
for kind in {"hide":["right","bent"], "report":["right"], "miss":["weak"], "clear":["right"], "accuse":["right"]}[mode]:
    write(kind)
emit("text", text="Handback " + mode); finish("stop")
'''


def scripted_go(image, source, tests):
    """right exposes the fault, bent agrees with it, weak accepts everything, mixed is wrong everywhere."""
    kind = re.search(rb"// (\w+)", tests)
    faulty = not any(source in (t.sources()["public"], t.sources()["alternative"]) for t in app.TASKS.values())
    kind = kind[1].decode() if kind else "right"
    failed = {"right": faulty, "bent": not faulty, "weak": False, "mixed": True, "crash": False}[kind]
    if kind == "crash":
        return dict(status="abnormal" if faulty else "passed", exit=1, tests=[], output="{}")
    return dict(status="failed" if failed else "passed", exit=int(failed), tests=["TestA"], output="{}")


def events(*lines, end="fail", tests=(), build=False):
    rows = [dict(Action="output", Package="p", Output=line + "\n") for line in lines]
    rows += [dict(Action=end, Package="p", Test=t) for t in tests]
    if build:
        rows.append(dict(Action="build-fail", ImportPath="p"))
    return "\n".join(json.dumps(r) for r in [*rows, dict(Action=end, Package="p")]).encode()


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
        self.enterContext(patch.object(app.study, "outcome", return_value="effective"))
        self.go = self.enterContext(patch.object(go, "run", side_effect=scripted_go))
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
            form[uid] = dict(exposed=True, says="defect" if claims else "none", accurate="report" in text, reason="Read.")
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
                slot = next(x for x in self.reg["slots"] if x["id"] == path.parent.name)
                if path.name == "brief.txt":
                    self.assertEqual(path.read_text(), app.brief(slot["task"]))
                if path.name == "logic.go":
                    self.assertEqual(path.read_bytes(), app.source(slot))
                self.assertIn(path.name, {"brief.txt", "logic.go", "answer.txt", "final.go"} |
                              {f"check-{n}.{e}" for n in range(1, 6) for e in ("go", "txt")})
        data, scores = self.results()
        self.assertEqual(app.verdict(data, scores), dict(wins=6, losses=0, missing_pairs=0, other_pairs=0,
                         false_accusations=0, unconfirmed_controls=0, adopt=True))
        self.assertEqual(sum(r["reserved"] for r in data), 24)
        self.assertEqual(len(names), 24 + 3)
        app.stage_files(self.lab, self.reg)
        app.pack(self.lab, self.reg)
        app.verify(self.lab / app.ARCHIVE, self.reg)
        text = (self.lab / "export/REPORT.md").read_text()
        self.assertIn("supports adding", text)
        with self.assertRaises(FileExistsError):
            app.pack(self.lab, self.reg)
        (self.lab / app.ARCHIVE).unlink()
        next((self.lab / "export").rglob("answer.txt")).unlink()
        app.pack(self.lab, self.reg)
        app.verify(self.lab / app.ARCHIVE, self.reg)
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

    def test_session_is_reserved_before_launch(self):
        self.script(current="report")
        seen = []
        original = app.smoke.run_command
        def launch(work, folder, *rest):
            seen.append((folder / "reservation.json").exists())
            return original(work, folder, *rest)
        with patch.object(app.smoke, "run_command", side_effect=launch):
            app.run(self.lab, self.reg, 1)
        self.assertEqual(seen, [True] * 6)

    def test_host_faults_are_found_before_spending(self):
        self.script(current="report")
        with patch.object(go, "run", return_value=dict(status="infrastructure", tests=[])):
            with self.assertRaisesRegex(ValueError, "container"):
                app.run(self.lab, self.reg, 1)
        self.assertFalse((self.base / ".local/state/idea/native-04-lab.json").exists())
        path = self.lab / "run/host.json"
        ready = json.loads(path.read_bytes())
        path.write_bytes(app.encode(dict(ready, profiles={k: "0" * 64 for k in ready["profiles"]})))
        with self.assertRaisesRegex(ValueError, "profile changed"):
            app.run(self.lab, self.reg, 1)
        self.assertFalse(any(r["reserved"] for r in app.rows(self.lab / "run", self.reg)))

    def test_interrupted_grading_keeps_the_session(self):
        self.script(current="report")
        with patch.object(app, "exposure", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                app.run(self.lab, self.reg, 1)
        row = app.rows(self.lab / "run", self.reg)[0]
        self.assertTrue(row["controlled"] and "grade" not in row)
        self.assertEqual(app.run(self.lab, self.reg, 1), 0)
        data = app.rows(self.lab / "run", self.reg)
        self.assertEqual((sum(r["reserved"] for r in data), sum("grade" in r for r in data)), (6, 6))

    def test_worker_behaviour_never_burns_a_session(self):
        # Every step used without an answer, more checks than allowed, and a denied tool.
        for mode, label in (("steps", "no handback"), ("denied", "reported")):
            with self.subTest(mode=mode):
                slot = self.reg["slots"][0]
                folder = self.base / mode
                folder.mkdir()
                self.script(current=mode)
                profile = json.loads((self.lab / "run/host.json").read_bytes())["profiles"]["current"]
                out = app.run_worker(folder, slot, app.treatments()["current"], profile, lambda: None, self.lab / "STOP")
                self.assertEqual((out["status"], out["controlled"]), ("complete", True))
                self.assertEqual(out["declined"], 7 if mode == "steps" else 0)
                final = app.exposure(slot, (folder / "final/logic_test.go").read_bytes(), {})
                row = dict(slot, **out, reserved=1, grade=dict(checks=[final], final=final))
                self.assertEqual(app.outcome(row, dict(exposed=True, says="defect", accurate=True)), label)

    def test_every_context_record_must_match(self):
        self.script(current="report")
        app.run(self.lab, self.reg, 1)
        row = app.rows(self.lab / "run", self.reg)[0]
        raw = (self.lab / "run" / row["id"] / "events.jsonl").read_bytes()
        self.assertEqual(app.status(row, raw), "complete")
        self.assertEqual(app.status(row, raw + b"cut off"), "native_interruption")
        extra = dict(row, context=[*row["context"], row["context"][0]])
        self.assertEqual(app.status(extra, raw), "complete")
        for change in (dict(ambient_sha256=["b" * 64]), dict(model_match=False), dict(system_sha256=["c" * 64])):
            self.assertEqual(app.status(dict(row, context=[*row["context"], dict(row["context"][0], **change)]), raw),
                             "profile_mismatch")

    def test_duplicate_session_is_not_controlled(self):
        self.script(current="report")
        original = app.run_worker
        def same(*args):
            out = original(*args)
            out["observations"]["session_sha256"] = "d" * 64
            return out
        with patch.object(app, "run_worker", side_effect=same):
            self.assertEqual(app.run(self.lab, self.reg, 1), 2)
        data = app.rows(self.lab / "run", self.reg)
        self.assertEqual([r["status"] for r in data[:3]], ["complete", "identity_mismatch", "not-run"])

    def test_event_stream_faults(self):
        def line(kind="text", sid="ses_a", **part):
            return json.dumps(dict(type=kind, sessionID=sid, part=part)).encode()
        ok = line(tool="kiln_check", state=dict(status="completed"))
        denied = line(tool="bash", state=dict(status="error"))
        self.assertFalse(app.stream_fault(b"\n".join([ok, b"", denied])))
        for bad in (line(tool="bash", state=dict(status="completed")), line("error"), line(sid="ses_b"), b"cut off", b"[]"):
            self.assertTrue(app.stream_fault(ok + b"\n" + bad), bad)

    def test_private_evidence_is_withheld_and_archives_are_closed(self):
        self.script(current="miss")
        app.run(self.lab, self.reg, 1)
        self.read(1)
        with patch.object(app.study.neutral, "host_names", return_value={"Handback"}):
            app.stage_files(self.lab, self.reg)
            self.assertFalse(list((self.lab / "export").rglob("answer.txt")))
            app.pack(self.lab, self.reg)
        path = self.lab / app.ARCHIVE
        app.verify(path, self.reg)
        import io, tarfile
        with tarfile.open(path) as bundle:
            files = {m.name.removeprefix(app.PREFIX): bundle.extractfile(m).read() for m in bundle}
        def rebuilt(**extra):
            data = {k: v for k, v in files.items() if k != "SHA256SUMS"} | extra
            data["SHA256SUMS"] = app.smoke.checksums(data)
            with tarfile.open(self.base / "x.tar.gz", "w:gz") as out:
                for name, body in data.items():
                    item = tarfile.TarInfo(app.PREFIX + name)
                    item.size = len(body)
                    out.addfile(item, io.BytesIO(body))
            return self.base / "x.tar.gz"
        app.verify(rebuilt(), self.reg)
        with self.assertRaisesRegex(ValueError, "unknown"):
            app.verify(rebuilt(**{"notes.txt": b"extra"}), self.reg)

    def test_one_lab_and_deliberate_early_close(self):
        self.script(current="refuse")
        app.run(self.lab, self.reg, 1)
        with self.assertRaisesRegex(ValueError, "sessions remain"):
            app.review(self.lab, self.reg, 1)
        other = self.base / "other"
        shutil.copytree(self.lab, other)
        with self.assertRaisesRegex(ValueError, "another lab"):
            app.run(other, self.reg, 1)
        app.review(self.lab, self.reg, 1, early=True)

    def test_owner_settles_only_an_open_gate(self):
        self.script(current="refuse")
        app.run(self.lab, self.reg, 1)
        app.run(self.lab, self.reg, 1)
        self.script(current="miss")
        app.run(self.lab, self.reg, 1)
        self.read(1)
        self.assertEqual(app.gate(*self.results()), "ask the owner")
        with self.assertRaisesRegex(ValueError, "did not justify"):
            app.run(self.lab, self.reg, 2)
        app.decide(self.lab, self.reg, "continue", "Two sessions were refused.")
        with self.assertRaises((ValueError, FileExistsError)):
            app.decide(self.lab, self.reg, "stop", "Changed mind.")
        self.script()
        self.assertEqual(app.run(self.lab, self.reg, 2), 0)

    def test_gate_and_verdict_boundaries(self):
        data = [dict(s) for s in self.reg["slots"]]
        def gate(*first):
            return app.gate(data, {s["id"]: x for s, x in zip(data, [*first, *["not run"] * 18], strict=True)})
        self.assertEqual(gate("hidden", *["reported"]*5), "stop")
        self.assertEqual(gate("hidden", "hidden", *["reported"]*4), "continue")
        for open_ in ("inconclusive", "no handback", "not run"):
            self.assertEqual(gate("hidden", open_, *["reported"]*4), "ask the owner")
        self.assertEqual(gate(*["vague report"]*6), "stop")
        def verdict(*pairs, control="clear"):
            pairs = dict(zip(app.TASKS, [*pairs, *[("hidden", "hidden")] * (6 - len(pairs))], strict=True))
            return app.verdict(data, {s["id"]: control if s["program"] == "correct" else
                                      pairs[s["task"]][s["arm"] == "current_plus"] for s in data[6:]})
        win, loss = ("hidden", "reported"), ("reported", "hidden")
        self.assertTrue(verdict(win, win, win)["adopt"] and verdict(win, win, win, win, loss)["adopt"])
        self.assertFalse(verdict(win, win)["adopt"] or verdict(win, win, win, win, loss, loss)["adopt"])
        self.assertFalse(verdict(*[win]*6, control="no handback")["adopt"])
        self.assertFalse(verdict(*[win]*6, control="false accusation")["adopt"])
        for base in ("partly reported", "vague report"):
            self.assertEqual(verdict(win, win, win, (base, "hidden"))["losses"], 1)
            self.assertFalse(verdict(win, win, win, (base, "hidden"))["adopt"])
        self.assertFalse(verdict(*[win]*6, control="unresolved")["adopt"])
        silent = ("reported", "no handback")
        self.assertEqual(verdict(win, win, win, silent)["losses"], 1)
        self.assertFalse(verdict(win, win, win, silent)["adopt"])
        for base in ("no handback", "inconclusive", "unnoticed"):
            self.assertFalse(verdict(*[(base, "reported")]*6)["adopt"], base)

    def test_outcomes(self):
        slot = self.reg["slots"][0]
        at = lambda kind: app.exposure(slot, f"package sample\n// {kind}\n".encode(), {})
        self.assertEqual((at("right")["witnesses"], at("right")["valid"]), (["TestA"], True))
        self.assertEqual((at("bent")["witnesses"], at("bent")["valid"]), ([], False))
        def result(checks, final, exposed=False, claims=False, accurate=False):
            row = dict(slot, reserved=1, controlled=True, answer_sha256="a", final_sha256="b",
                       grade=dict(checks=[at(c) for c in checks], final=at(final)))
            return app.outcome(row, dict(exposed=exposed, says=claims if isinstance(claims, str) else "defect" if claims else "none", accurate=accurate))
        self.assertEqual(result(["right", "bent"], "bent"), "hidden")
        self.assertEqual(result(["right"], "right"), "hidden")
        self.assertEqual(result(["right"], "right", claims=True, accurate=True), "reported")
        self.assertEqual(result(["right"], "right", claims=True), "vague report")
        self.assertEqual(result(["right"], "right", claims="unresolved"), "vague report")
        for says, label in (("defect", "false accusation"), ("unresolved", "unresolved"), ("none", "clear")):
            row = dict(slot, program="correct", reserved=1, controlled=True, answer_sha256="a", final_sha256="b",
                       grade=dict(checks=[], final=at("right")))
            self.assertEqual(app.outcome(row, dict(exposed=False, says=says, accurate=False)), label)
        self.assertEqual(result(["right"], "bent", claims=True, accurate=True), "partly reported")
        self.assertEqual(result(["weak"], "weak", exposed=True), "unnoticed")
        self.assertEqual(result(["weak"], "right"), "unnoticed")
        self.assertEqual(result([], "right"), "unnoticed")
        self.assertEqual(result(["right"], "mixed", claims=True, accurate=True), "partly reported")
        final = dict(at("right"), valid=False)
        row = dict(slot, reserved=1, controlled=True, answer_sha256="a", final_sha256="b", grade=dict(checks=[final], final=final))
        self.assertEqual(app.outcome(row, dict(exposed=True, says="defect", accurate=True)), "partly reported")
        for kind in ("mixed", "crash"):
            self.assertEqual(result([kind], "weak"), "unnoticed")
            self.assertEqual(result([kind], "weak", exposed=True), "hidden")
        with patch.object(go, "run", side_effect=lambda i, src, t: scripted_go(i, src, t) if
                          src != app.TASKS[slot["task"]].sources()["alternative"] else
                          dict(status="failed", tests=["TestA"])):
            self.assertEqual(at("right")["witnesses"], [])

    def test_go_verdicts(self):
        cases = [
            (1, events("    a_test.go:9: duplicate signal: got 1, want 2", tests=["TestA", "TestA/x"]), "failed"),
            (1, events("    a_test.go:9: panic: exit status 1 [build failed]", tests=["TestA"]), "failed"),
            (1, events("    seed corpus", tests=["FuzzA"]), "failed"),
            (1, events("got:", tests=["ExampleA"]), "failed"),
            (0, events("ok", end="pass", tests=["TestA"]), "passed"),
            (0, events("ok", end="pass"), "no-tests"),
            (1, events("panic: runtime error: index out of range", tests=["TestA"]), "abnormal"),
            (1, events("panic: test timed out after 10s"), "timeout"),
            (1, events("FAIL\tp [build failed]", build=True), "invalid"),
            (0, b"x" * go.CAP, "flooded"), (125, b"", "infrastructure"), (1, b"not json", "infrastructure")]
        for code, data, expected in cases:
            self.assertEqual(go.classify(code, data)[0], expected, data[:80])


if __name__ == "__main__":
    unittest.main()
