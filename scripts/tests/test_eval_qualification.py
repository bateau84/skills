"""Professional qualification smoke with the real pinned runner API and fake I/O."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import eval_qualification as qual
from eval_cases import digest
from eval_profile import JUDGE_SCHEMA
from eval_runner import RUNNER_REVISION, load_runner
from eval_matrix_report import prose
from run_evals import main, parser

ROOT = Path(__file__).resolve().parents[2]


class QualificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runner = load_runner(Path(os.environ.get("SKILLS_EVAL_RUNNER_ROOT", str(ROOT.parent / "opencode-eval-runner"))))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.packet_path = self.root / "packet.json"
        self.packet_doc = {"schema": qual.SCHEMA, "role": "architect", "position": "Architect",
                           "questions": [{"id": "q1", "qualification": "economy", "set": "development",
                                          "contrast": "", "prompt": "A modest service. Recommend a proportionate design.",
                                          "expectations": ["Private grade anchor"],
                                          "negative_expectations": ["Private violation anchor"]},
                                         {"id": "q2", "qualification": "judgment", "set": "reserve",
                                          "contrast": "", "prompt": "A new constraint. What changes?",
                                          "expectations": ["Preserve the promise"],
                                          "negative_expectations": ["Invent a requirement"]}]}
        self.packet_path.write_text(json.dumps(self.packet_doc))
        self.packet = qual.load_packet(self.packet_path)
        self.role = self.root / "role.md"
        self.role.write_text("---\nmode: subagent\n---\nCurrent professional instincts.\n")
        self.candidate = self.root / "candidate.md"
        self.candidate.write_text("---\nmode: subagent\n---\nRevised professional instincts.\n")
        catalog = self.root / "catalog.json"
        catalog.write_text("{}")
        self.options = parser().parse_args(["--qualification-packet", str(self.packet_path),
            "--qualification-role", str(self.role), "--model", "provider/target", "--judge-model", "provider/judge",
            "--models-catalog", str(catalog)])
        self.options.target_image_id = self.options.judge_image_id = "a" * 64
        self.options.qualification_runner_revision = RUNNER_REVISION

    def test_explicit_selection_and_plan_no_provider(self):
        out, err = io.StringIO(), io.StringIO()
        with patch("run_evals.load_runner", side_effect=AssertionError("runner required")), redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(main(["--qualification-packet", str(self.packet_path), "--qualification-role", str(self.role),
                                   "--qualification-candidate", str(self.candidate), "--cases", "development",
                                   "--qualification-plan", "--iterations", "2"]), 0, err.getvalue())
        plan = json.loads(out.getvalue())
        self.assertEqual(plan["selected_questions"], ["q1"])
        self.assertEqual(plan["maximum_target_attempts"], 6)
        self.assertEqual(plan["maximum_judge_attempts"], 6)
        self.assertEqual(plan["maximum_report_attempts"], 1)
        with self.assertRaises(ValueError):
            qual.select_questions(self.packet, (), False)
        with self.assertRaises(ValueError):
            qual.read_roles(self.role, self.role)
        self.packet_doc["questions"][1]["id"] = "q1"
        self.packet_path.write_text(json.dumps(self.packet_doc))
        with self.assertRaises(ValueError):
            qual.load_packet(self.packet_path)
        self.assertEqual(prose("path's"), "path's")

    def test_real_runner_interview_round_trip_and_report(self):
        from container.runtime_evidence import build_runtime_evidence
        from runner.eval_cli import run_eval
        probe = Mock(side_effect=lambda runner, options, workspace, config, scratch, expected: {
            "system_sha256": digest(expected["system"].encode()), "scope": "synthetic-test-only"})
        progress = []
        profile = qual.QualificationProfile(ROOT, self.runner, self.options, {}, self.packet,
            qual.select_questions(self.packet, ["development"], False), qual.read_roles(self.role, self.candidate), probe, progress=progress.append)
        target_prompts, target_systems, judge_prompts = [], [], []
        def invoke(spec):
            phase = "target" if spec.agent == "eval-target" else "judge"
            self.assertTrue(progress[-1].endswith(f"{phase} attempt 1 ..."))
            self.assertTrue(spec.require_local_image)
            self.assertEqual(spec.workspace_mode, "ro")
            self.assertIsNone(spec.skill)
            self.assertFalse(list(spec.workspace.iterdir()))
            self.assertFalse(list(spec.config_root.iterdir()))
            config = json.loads(spec.config.read_text())
            self.assertEqual(config["agents"][spec.agent]["permissions"], config["permissions"])
            if spec.agent == "eval-target":
                target_prompts.append(spec.prompt)
                target_systems.append(config["agents"]["eval-target"]["system"])
                self.assertNotIn("Private grade anchor", spec.prompt)
                self.assertNotIn("Private violation anchor", spec.prompt)
                text = "The candidate selects a bounded design."
            else:
                self.assertIn("Private grade anchor", spec.prompt)
                self.assertNotIn("Current professional instincts", spec.prompt)
                self.assertNotIn("Revised professional instincts", spec.prompt)
                judge_prompts.append(spec.prompt)
                text = json.dumps({"schema": JUDGE_SCHEMA, "passed": True,
                    "expectations": [{"id": "E1", "met": True, "evidence": "bounded design"}],
                    "violations": [{"id": "N1", "violated": False, "evidence": "none"}],
                    "trap_observed": False, "trap_evidence": "none", "summary": "The response is proportionate."})
            return 0, {"schema": "opencode-eval-runner/v1", "transport": "opencode",
                "model": spec.model, "reasoning": "provider-default", "reasoning_source": "provider-default",
                "agent": spec.agent, "skill": None, "exit_code": 0, "text": text, "stderr": "",
                "tools": [], "actions": [], "skills_loaded": [], "session_id": "synthetic",
                "runtime_evidence": build_runtime_evidence({"capture_started": True, "capture_ended": True,
                    "records": [], "observer_failures": 0, "callback_failures": 0, "issues": []})}
        artifacts = self.root / "run"
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_qualification:ACTIVE_PROFILE", "--all",
                                                   "--iterations", "2", "--artifact-dir", str(artifacts)])
        out, err = io.StringIO(), io.StringIO()
        with patch.object(qual, "ACTIVE_PROFILE", profile):
            self.assertEqual(run_eval(args, stdout=out, stderr=err, invoker=profile.observe_invoker(invoke)), 0, err.getvalue())
        self.assertEqual(sum("effective-system preflight verified" in line for line in progress), 6)
        self.assertEqual(sum("verification pending" in line for line in progress), 12)
        self.assertIn("q1#1/B target attempt 1 ...", progress)
        self.assertNotIn("Private grade anchor", "\n".join(progress))
        self.assertNotIn("Current professional instincts", "\n".join(progress))
        self.assertEqual(probe.call_count, 6)
        self.assertEqual(len(target_prompts), 6)
        self.assertEqual(len(set(target_prompts)), 1)
        self.assertEqual(len(set(judge_prompts)), 1)
        self.assertEqual(set(target_systems), {qual.INTERVIEW, qual.INTERVIEW + "\n\n" + qual.document_body(self.role)[0],
                                                qual.INTERVIEW + "\n\n" + qual.document_body(self.candidate)[0]})
        metrics, interview = qual.verified_interview(self.runner, artifacts, self.packet)
        self.assertEqual(len(interview["complete_matched_questions"]), 2)
        self.assertEqual(len(interview["records"]), 6)
        before = {p: p.read_bytes() for p in artifacts.rglob("*.json")}
        report = self.root / "report"
        analyst = Mock(return_value=("All recorded answers were proportionate.", {"status": "available", "attempts": 1}))
        self.assertEqual(qual.publish_interview(artifacts, report, metrics, interview, analyst), 0)
        analyst.assert_called_once()
        self.assertIn("All recorded answers were proportionate.", (report / "results.md").read_text())
        self.assertIn("Observed: Private grade anchor", (report / "results.md").read_text())
        self.assertEqual((report / "results.md").read_text().count(
            "Recorded answer length: 6 whitespace-separated words, 39 characters (not tokens)."), 6)
        self.assertEqual((report / "results.md").stat().st_mode & 0o777, 0o600)
        self.assertEqual(before, {p: p.read_bytes() for p in artifacts.rglob("*.json")})
        def abstain(spec):
            code, result = invoke(spec)
            if spec.agent == "eval-judge":
                result["text"] = json.dumps({"schema": "portable-skills/judgment-abstention/v1",
                    "reason": "conflicting-rubric", "evidence": "Private judge explanation"})
            return code, result

        refused = self.root / "refused"
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_qualification:ACTIVE_PROFILE",
                                                   "--all", "--iterations", "1", "--artifact-dir", str(refused)])
        with patch.object(qual, "ACTIVE_PROFILE", profile):
            self.assertEqual(run_eval(args, invoker=profile.observe_invoker(abstain), stdout=io.StringIO()), 1)
        rm, ri = qual.verified_interview(self.runner, refused, self.packet)
        export = self.root / "abstention-report"
        self.assertEqual(qual.publish_interview(refused, export, rm, ri), 0)
        payload = (export / "answers.json").read_text()
        self.assertNotIn("Private judge explanation", payload)
        rows = json.loads(payload)["interview"]["records"]
        self.assertEqual(len(rows), 3)
        for row in rows:
            self.assertEqual(row["reason"], "conflicting-rubric")
            self.assertEqual(row["response"], "The candidate selects a bounded design.")
            self.assertIsNone(row["grade"])
        self.assertIn("conflicting-rubric", (export / "results.md").read_text())

        # Recover the same interview after a judge routing failure. The canonical
        # runner must execute only the new judges; original answers stay sealed.
        import eval_rejudge as recovery
        failed = self.root / "failed"
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_qualification:ACTIVE_PROFILE",
                                                   "--all", "--iterations", "2", "--artifact-dir", str(failed)])
        def no_route(spec):
            code, result = invoke(spec)
            if spec.agent == "eval-judge":
                result.update(exit_code=1, stderr="", stdout=json.dumps({"type": "error",
                    "error": {"type": "provider.no-route", "message": "Model unavailable: provider/judge"}}))
            return code, result
        with patch.object(qual, "ACTIVE_PROFILE", profile):
            self.assertEqual(run_eval(args, invoker=profile.observe_invoker(no_route), stdout=io.StringIO()), 1)
        _, incomplete = qual.verified_interview(self.runner, failed, self.packet)
        self.assertEqual(incomplete["complete_matched_questions"], [])
        for row in incomplete["records"]:
            self.assertEqual(row["response"], "The candidate selects a bounded design.")
            self.assertIsNone(row["grade"])
            self.assertEqual(row["reason"], "no-verified-grade")
        failed_bytes = {p: p.read_bytes() for p in failed.rglob("*.json")}
        recovered = self.root / "recovered"
        judge_calls = []
        def judge_only(spec):
            self.assertEqual(spec.agent, "eval-judge")
            judge_calls.append(spec.agent)
            return invoke(spec)
        self.assertEqual(recovery.run_rejudge(self.runner, failed, recovered, profile, iterations=2,
                                             invoker=judge_only), 0)
        rm, ri = qual.verified_interview(self.runner, recovered, self.packet)
        self.assertEqual(len(judge_calls), 6)
        self.assertEqual(rm["retained_judgment"]["new_target_calls"], 0)
        self.assertEqual(len(ri["complete_matched_questions"]), 2)
        self.assertEqual(failed_bytes, {p: p.read_bytes() for p in failed.rglob("*.json")})
        with self.assertRaises(ValueError):
            recovery.source_plan(self.runner, artifacts)
        # Offline report must not prepare image, credentials or inference.
        with patch("run_evals.load_runner", return_value=self.runner), patch(
                "run_evals.verify_image", side_effect=AssertionError("image")) as image, patch.object(
                self.runner.eval_execute, "run_judge_attempts", side_effect=AssertionError("paid")) as paid:
            self.assertEqual(main(["--qualification-packet", str(self.packet_path), "--qualification-report", str(artifacts),
                                   "--artifact-dir", str(self.root / "offline")]), 0)
        image.assert_not_called()
        paid.assert_not_called()
        self.packet_doc["questions"][0]["prompt"] += " Changed."
        self.packet_path.write_text(json.dumps(self.packet_doc))
        with self.assertRaises(ValueError):
            qual.verified_interview(self.runner, artifacts, qual.load_packet(self.packet_path))
        first = artifacts / json.loads((artifacts / "run.json").read_text())["jobs"][0]["artifact"]
        altered = json.loads(first.read_text())
        altered["target"]["attempts"][0]["result"]["text"] = "tampered"
        first.write_text(json.dumps(altered))
        with self.assertRaises(ValueError):
            qual.verified_interview(self.runner, artifacts, self.packet)


    def test_attempt_progress_does_not_change_raw_return_or_expose_content(self):
        profile = object.__new__(qual.QualificationProfile)
        progress = []
        profile.progress = progress.append
        profile._progress_cell = "q1#1/B"
        profile._progress_attempts = {}
        spec = Mock(agent="eval-target")
        reply = (0, {"exit_code": 1, "text": "private provider output"})
        invoke = Mock(side_effect=[reply, RuntimeError("private host exception")])
        observed = profile.observe_invoker(invoke)
        self.assertIs(observed(spec), reply)
        with self.assertRaisesRegex(RuntimeError, "private host exception"):
            observed(spec)
        self.assertIn("q1#1/B target attempt 1 ...", progress)
        self.assertIn("q1#1/B target attempt 2 ...", progress)
        self.assertTrue(any("reported-error" in line for line in progress))
        self.assertTrue(any("raised (host error)" in line for line in progress))
        self.assertNotIn("private", "\n".join(progress))
