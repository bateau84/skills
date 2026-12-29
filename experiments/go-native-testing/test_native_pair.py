"""Failure, budget, routing and evidence tests. No provider, Go or Podman access."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native_pair as pair

host = pair.host
smoke = pair.smoke


class Pair(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.work = self.root/"work"
        self.work.mkdir()
        self.source = pair.starter("correct")
        for name, body in host.inputs(self.source).items():
            (self.work/name).write_bytes(body)
        self.checks = host.PublicChecks(self.work,self.root,"a"*64,self.source)

    def test_controlled_profile_and_agent_rules(self):
        with patch.dict(os.environ, {"OPENCODE_CONFIG_CONTENT":"ignored","OPENCODE_SESSION":"parent",
                                     "OPENCODE_TEST_HOME":"/other","HOME":"/home/owner"},clear=True):
            env, directory, hashes = host.profile(self.root,self.work)
        self.assertEqual(env["XDG_DATA_HOME"],"/home/owner/.local/share")
        self.assertEqual(env["OPENCODE_CONFIG_DIR"],str(directory))
        self.assertEqual(env["HOME"],str(self.root/"home"))
        self.assertFalse({"OPENCODE_TEST_HOME","OPENCODE_SESSION","OPENCODE_CONFIG_CONTENT"} & env.keys())
        role = dict(host.config()["agents"][host.AGENT],id=host.AGENT)
        with patch.object(subprocess,"check_output",return_value=json.dumps([role])):
            self.assertEqual(len(host.debug_agent(self.work,env)),64)
        role["permissions"] = role["permissions"] + [{"action":"shell","resource":"*","effect":"allow"}]
        with patch.object(subprocess,"check_output",return_value=json.dumps([role])):
            with self.assertRaises(ValueError):
                host.debug_agent(self.work,env)
        host.check_profile(directory,hashes)
        (directory/"AGENTS.md").touch()
        with self.assertRaises(ValueError):
            host.check_profile(directory,hashes)

    def test_opencode_267_browser_denials_preserve_resolved_hash(self):
        role = dict(host.config()["agents"][host.AGENT], id=host.AGENT)
        role["permissions"] = [{"action":"read","resource":"*","effect":"allow"}, *host.RULES,
                               {"action":"browser","resource":"*","effect":"deny"},
                               {"action":"skill","resource":"browser","effect":"deny"}]
        resolved = {k: role[k] for k in ("id", "system", "steps", "permissions")}
        with patch.object(subprocess,"check_output",return_value=json.dumps([role])):
            self.assertEqual(host.debug_agent(self.work,{}),
                             smoke.sha(json.dumps(resolved,sort_keys=True).encode()))

    def test_agent_rejects_changed_rules_and_unrecognized_suffixes(self):
        browser = dict(action="browser",resource="*",effect="deny")
        skill = dict(action="skill",resource="browser",effect="deny")
        role = dict(host.config()["agents"][host.AGENT], id=host.AGENT)
        for rules in (None, [browser,skill], host.RULES[1:]+[browser,skill],
                      host.RULES+[browser], host.RULES+[skill,browser],
                      host.RULES+[dict(browser,effect="allow"),skill],
                      host.RULES+[browser,dict(skill,effect="ask")],
                      host.RULES+[browser,dict(skill,resource="*")],
                      host.RULES+[browser,skill,dict(action="shell",resource="*",effect="deny")]):
            with self.subTest(rules=rules), patch.object(
                    subprocess,"check_output",return_value=json.dumps([dict(role,permissions=rules)])):
                with self.assertRaisesRegex(ValueError,"permission"):
                    host.debug_agent(self.work,{})

    def test_model_evidence_and_no_broad_export(self):
        raw = b'{"sessionID":"ses_example"}'
        info = dict(id="ses_example")
        msg = dict(type="assistant",agent="kiln-pair",
                   model=dict(providerID="openai",id="gpt-6-luna",variant="low"))
        with patch.object(subprocess,"check_output") as call:
            self.assertEqual(host.route(b"{}",self.work,{}),"unknown")
            self.assertEqual(host.route(raw+b'\n{"sessionID":"ses_2"}',self.work,{}),"unknown")
            call.assert_not_called()
            call.return_value = json.dumps(dict(info=info,messages=[msg]))
            self.assertEqual(host.route(raw,self.work,{}),"match")
            self.assertIn("--sanitize",call.call_args[0][0])
            msg["model"]["variant"]="high"
            call.return_value=json.dumps(dict(info=info,messages=[msg]))
            self.assertEqual(host.route(raw,self.work,{}),"mismatch")
            call.side_effect=subprocess.TimeoutExpired("fixture",1)
            self.assertEqual(host.route(raw,self.work,{}),"unknown")

    def test_context_is_distinct_from_worker_result(self):
        cell = dict(context=[],observations=dict(step_finishes=2))
        self.assertEqual(pair.context_status(cell),"unobserved")
        sample=dict(agent_match=True,role_marker=True,check_visible=True,
                    system_sha256=[smoke.sha(host.SYSTEM.encode())],ambient_sha256=[])
        cell["context"].append(sample)
        self.assertEqual(pair.context_status(cell),"partial")
        cell["context"].append(dict(sample,ambient_sha256=["0"*64]))
        self.assertEqual(pair.context_status(cell),"additional guidance observed")
        cell["context"][1]["agent_match"]=False
        self.assertEqual(pair.context_status(cell),"unexpected profile")

    def test_check_cap_and_frozen_files(self):
        (self.work/".git").mkdir()
        (self.work/"logic_test.go").write_bytes(b"submitted")
        with patch.object(pair.study,"run_go", return_value={"status":"failed"}) as go:
            for _ in range(host.MAX_CHECKS):
                self.assertFalse(self.checks.call()["error"])
            self.assertTrue(self.checks.call()["error"])
            self.assertEqual(go.call_count,5)
        self.assertEqual(self.checks.declined,1)
        self.assertEqual({p.name for p in (self.root/"check-1/snapshot").iterdir()},
                         {"logic.go","logic_test.go","go.mod"})

    def test_changed_starter_never_runs(self):
        (self.work/"logic.go").write_bytes(b"changed")
        with patch.object(pair.study,"run_go") as go:
            self.assertTrue(self.checks.call()["error"])
            self.assertTrue(self.checks.failure)
            go.assert_not_called()

    def test_linked_tests_never_run(self):
        (self.work/"logic_test.go").symlink_to("go.mod")
        with patch.object(pair.study,"run_go") as go:
            self.assertTrue(self.checks.call()["error"])
            go.assert_not_called()

    def test_delivery_and_final_bytes(self):
        partial = [dict(test_sha256="a"*64,feedback_sha256=smoke.sha(b"Passed"),status="passed")]
        event = json.dumps(dict(type="tool_use",part=dict(tool="kiln_check",
                           state=dict(status="completed",input={},output="Different")))).encode()
        self.assertFalse(pair.event_evidence(event,partial)[0]["feedback_matched"])
        obs = dict(terminal_stop=True,completed_edit=True,feedback_matched=True,event_error=False)
        cell=dict(observations=obs,checks=partial,exit=0,route="match",variant="correct",
                  context_status="unobserved",answer_sha256="a"*64,
                  submission=dict(test_sha256="b"*64,outcome="missed",runs=dict(public="passed")))
        self.assertEqual(pair.disposition(cell),"final tests unchecked")
        cell["submission"]["test_sha256"]="a"*64
        self.assertEqual(pair.disposition(cell),"complete")
        cell["submission"]["runs"]["public"]="failed"
        self.assertEqual(pair.disposition(cell),"public and private replay disagree")

    def test_matching_feedback_must_precede_a_new_answer_turn(self):
        records = [dict(feedback_sha256=smoke.sha(b"red"))]
        proof = dict(type="tool_use",sessionID="ses_one",part=dict(
            tool="kiln_check",messageID="before",state=dict(status="completed",output="red")))
        text = dict(type="text",part=dict(messageID="end",text="Checked."))
        stop = dict(type="step_finish",part=dict(messageID="end",reason="stop"))
        def matched(*events):
            stream = b"\n".join(json.dumps(e).encode() for e in events)
            return pair.event_evidence(stream,records)[0]["feedback_matched"]
        self.assertTrue(matched(proof,text,stop))
        self.assertFalse(matched(text,proof,stop))
        proof["part"]["messageID"]="end"
        self.assertFalse(matched(proof,text,stop))

    def test_failed_control_spends_no_session_and_packs(self):
        job = self.root/"pair"
        broken=dict(outcome="inconclusive",runs={k:"inconclusive" for k in pair.TASK.sources()},
                    test_sha256=smoke.sha(pair.TASK.tests()))
        with (patch.object(smoke,"opencode_version",return_value="2.6.7"),
              patch.object(pair.study,"image_id",return_value="a"*64),
              patch.object(pair,"controls",return_value=broken),patch.object(pair,"run_cell") as start):
            result = pair.run(job)
            self.assertEqual(result["reserved"],0)
            start.assert_not_called()
        self.assertEqual(pair.archive.verify(pair.archive.pack(job),pair.registration,pair.disposition),result)
        with self.assertRaises(FileExistsError):
            pair.run(job)
        (job/"export/REPORT.md").write_text("changed")
        with self.assertRaises(ValueError):
            pair.archive.pack(job)


if __name__ == "__main__":
    unittest.main()
