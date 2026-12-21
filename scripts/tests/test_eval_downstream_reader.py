"""Provider-free composition and downstream-comprehension acceptance."""
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval_cases import digest, load_response_matrix_packet
from eval_content_matrix import ContentMatrixProfile, matrix_system
from eval_profile import JUDGE_SCHEMA
from eval_runner import load_runner, RUNNER_REVISION
from eval_matrix_report import load_cases, publish
import eval_downstream_reader as reader
from run_evals import parser, main

ROOT = Path(__file__).resolve().parents[2]


class DownstreamReaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runner = load_runner(Path(os.environ.get("SKILLS_EVAL_RUNNER_ROOT", str(ROOT.parent / "opencode-eval-runner"))))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        role, catalog = self.root / "role.md", self.root / "catalog.json"
        role.write_text("---\nmode: subagent\n---\nPrivate role body.\n")
        catalog.write_text("{}")
        self.options = parser().parse_args(["--matrix-role", str(role), "--matrix-supplemental",
            "technical-communication", "--model", "provider/target", "--judge-model", "provider/judge",
            "--models-catalog", str(catalog)])
        self.options.target_image_id = self.options.judge_image_id = "a"*64
        self.options.target_image_proof = self.options.judge_image_proof = {"image_id": "a"*64}
        self.options.matrix_runner_revision = self.options.reader_runner_revision = RUNNER_REVISION
        self.options.matrix_judge_relationship = "different-selectors-unverified"
        self.matrix_path = self.root / "matrix.json"
        self.matrix_path.write_text(json.dumps({"schema": "idea/response-matrix-packet/v1", "mode": "response",
            "skill": "architectural-decision", "description": "synthetic", "common_instruction": "Producer-only instruction",
            "cases": [{"id": "Reader-Fixture", "name": "Fixture",
                "source": {"revision": "a"*40, "path": "evals/fixture.json", "case": "fixture"},
                "prompt": "PRIVATE ORIGINAL SCENARIO", "expectations": ["Producer-only anchor"],
                "negative_expectations": ["Producer-only violation"], "trap": "",
                "evaluation": {"mode": "response", "purpose": "contrast",
                               "criterion_types": {"E1": "outcome", "N1": "outcome"}}}]}))
        self.fixtures = load_response_matrix_packet(ROOT, self.matrix_path)
        self.reader_path = self.root / "reader.json"
        self.reader_path.write_text(json.dumps({"schema": reader.SCHEMA,
            "source": {"skill": "architectural-decision", "case": "Reader-Fixture",
                       "packet_sha256": digest(self.matrix_path.read_bytes())},
            "questions": [{"id": "state", "prompt": "What is the state?", "expectation": "PRIVATE ANSWER ANCHOR"}],
            "negative_expectations": ["Do not invent a result."]}))
        self.packet = reader.load_packet(self.reader_path)
        self.probe = Mock(side_effect=lambda runner, options, workspace, config, scratch, expected: {
            "scope": "synthetic", "system_sha256": digest(expected["system"].encode()), "provider_calls": 0})
        self.profile = ContentMatrixProfile(ROOT, self.runner, self.options, {}, self.fixtures, probe=self.probe)

    def result(self, spec, text):
        from container.runtime_evidence import build_runtime_evidence
        return 0, {"schema": "opencode-eval-runner/v1", "transport": "opencode",
            "model": spec.model, "reasoning": "provider-default", "reasoning_source": "provider-default",
            "agent": spec.agent, "skill": spec.skill, "exit_code": 0, "text": text, "stderr": "",
            "tools": [], "actions": [], "skills_loaded": [], "session_id": "synthetic",
            "runtime_evidence": build_runtime_evidence({"capture_started": True, "capture_ended": True,
                "records": [], "observer_failures": 0, "callback_failures": 0, "issues": []})}

    def grade(self, met=True):
        return json.dumps({"schema": JUDGE_SCHEMA, "passed": met,
            "expectations": [{"id": "E1", "met": met, "evidence": "synthetic observation"}],
            "violations": [{"id": "N1", "violated": False, "evidence": "none"}],
            "trap_observed": False, "trap_evidence": "none", "summary": "synthetic verdict"})

    def producer_run(self, *, non_evidence=True):
        import eval_content_matrix as matrix
        from runner.eval_cli import run_eval
        source = self.root / "producer"
        def invoke(spec):
            treatment = spec.workspace.parent.name
            if spec.agent == "eval-target":
                config = json.loads(spec.config.read_text())
                system = config["agents"]["eval-target"]["system"]
                self.assertEqual(system, matrix_system(self.profile.role, self.profile.skill, treatment,
                                                       self.profile.supplemental))
                self.assertNotIn("Producer-only anchor", spec.prompt + system)
                self.assertFalse(list(spec.workspace.iterdir()))
                self.assertFalse(list(spec.config_root.iterdir()))
                # A behavioral FAIL remains eligible; an invocation failure is non-evidence.
                if non_evidence and treatment == "T":
                    status, failed = self.result(spec, "")
                    failed["exit_code"] = 1
                    return status, failed
                return self.result(spec, "Document with a state rule.")
            return self.result(spec, self.grade(met=treatment != "A"))
        cli = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_content_matrix:ACTIVE_PROFILE",
            "--matrix", "--matrix-three-factor", "--all", "--target-model", self.options.model,
            "--artifact-dir", str(source)])
        invoke = Mock(side_effect=invoke)
        with patch.object(matrix, "ACTIVE_PROFILE", self.profile):
            self.assertEqual(run_eval(cli, invoker=invoke, stdout=io.StringIO(), stderr=io.StringIO()), 1)
        self.assertEqual(invoke.call_count, 15 if non_evidence else 16)
        return source

    def test_eight_treatments_then_reader_only_inputs_and_report(self):
        from runner.eval_cli import run_eval
        source = self.producer_run()
        metrics, groups = load_cases(self.runner, source, self.fixtures)
        self.assertEqual(len(next(iter(groups.values()))["cells"]), 8)
        report = self.root / "matrix-report"
        self.assertEqual(publish(source, report, metrics, groups), 0)
        text = next((report / "architectural-decision").glob("*.md")).read_text()
        self.assertIn("Supplemental skill (T): technical-communication", text)
        self.assertIn("Agent, skill and supplemental", text)
        preserved = {p: p.read_bytes() for p in source.rglob("*.json")}
        plan = reader.plan_readers(self.runner, source, self.fixtures, self.packet)
        self.assertEqual(sum(r["eligible"] for r in plan["records"]), 7)
        self.assertTrue(any(r["eligible"] and r["producer_classification"] == "fail" for r in plan["records"]))
        # Plan is verified before provider setup, does not call a model.
        with patch("run_evals.load_runner", return_value=self.runner), patch("run_evals.runner_root", return_value=self.root), patch(
                "run_evals.verify_image", side_effect=AssertionError("image")), patch(
                "run_evals.freeze_environment", side_effect=AssertionError("provider")):
            self.assertEqual(main(["--matrix-reader-run", str(source), "--matrix-packet", str(self.matrix_path),
                                   "--reader-packet", str(self.reader_path), "--reader-plan"]), 0)
        profile = reader.ReaderProfile(ROOT, self.runner, self.options, {}, self.packet, plan, probe=self.probe)
        reader_run = self.root / "reader"
        def invoke(spec):
            self.assertTrue(spec.require_local_image)
            self.assertIsNone(spec.skill)
            self.assertFalse(list(spec.workspace.iterdir()))
            self.assertFalse(list(spec.config_root.iterdir()))
            if spec.agent == "eval-target":
                data = json.loads(spec.prompt.split("\n", 1)[1])
                self.assertEqual(set(data), {"document", "questions"})
                self.assertEqual(data["document"], "Document with a state rule.")
                self.assertNotIn("PRIVATE ORIGINAL SCENARIO", spec.prompt)
                self.assertNotIn("PRIVATE ANSWER ANCHOR", spec.prompt)
                self.assertNotIn("Private role body", spec.config.read_text())
                self.assertIn(reader.READER_SYSTEM.splitlines()[0], json.loads(spec.config.read_text())["agents"]["eval-target"]["system"])
                return self.result(spec, "Reader answer")
            self.assertIn("PRIVATE ANSWER ANCHOR", spec.prompt)
            self.assertIn("Document with a state rule.", spec.prompt)
            self.assertIn("Reader answer", spec.prompt)
            self.assertNotIn("PRIVATE ORIGINAL SCENARIO", spec.prompt)
            return self.result(spec, self.grade())
        invoker = Mock(side_effect=invoke)
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_downstream_reader:ACTIVE_PROFILE",
            "--all", "--artifact-dir", str(reader_run)])
        with patch.object(reader, "ACTIVE_PROFILE", profile):
            self.assertEqual(run_eval(args, invoker=invoker, stdout=io.StringIO(), stderr=io.StringIO()), 0)
        self.assertEqual(invoker.call_count, 14)
        reader_metrics, actual, controls = reader.verified_readers(self.runner, reader_run, plan)
        destination = self.root / "reader-report"
        reader.publish_reader_report(source, reader_run, destination, plan, reader_metrics, actual, controls, self.packet)
        self.assertEqual(preserved, {p: p.read_bytes() for p in source.rglob("*.json")})
        report = (destination / "results.md").read_text()
        self.assertIn("0 complete matched reader repetition", report)
        self.assertIn("Reader not run: producer did not have a verified behavioral verdict", report)
        self.assertIn("Recovered: synthetic observation", report)
        self.assertIn("Producer verdict: fail", report)
        self.assertNotIn("## Supporting observations", report)
        self.assertEqual((destination / "results.md").stat().st_mode & 0o777, 0o600)
        # Reader report can be rebuilt with no provider preparation.
        with patch("run_evals.load_runner", return_value=self.runner), patch("run_evals.runner_root", return_value=self.root), patch(
                "run_evals.verify_image", side_effect=AssertionError("image")), patch(
                "run_evals.freeze_environment", side_effect=AssertionError("provider")):
            self.assertEqual(main(["--matrix-reader-run", str(source), "--matrix-packet", str(self.matrix_path),
                                   "--reader-packet", str(self.reader_path), "--reader-report", str(reader_run),
                                   "--artifact-dir", str(self.root / "rebuilt")]), 0)
        changed = {**self.packet, "sha256": "b"*64}
        with self.assertRaises(ValueError):
            reader.verified_readers(self.runner, reader_run, reader.plan_readers(self.runner, source, self.fixtures, changed))
        changed = {**self.packet, "source": {**self.packet["source"], "packet_sha256": "b"*64}}
        with self.assertRaises(ValueError):
            reader.plan_readers(self.runner, source, self.fixtures, changed)

    def test_complete_match_report_counts_reader_findings(self):
        from runner.eval_cli import run_eval
        source = self.producer_run(non_evidence=False)
        plan = reader.plan_readers(self.runner, source, self.fixtures, self.packet)
        self.assertEqual(sum(r["eligible"] for r in plan["records"]), 8)
        profile = reader.ReaderProfile(ROOT, self.runner, self.options, {}, self.packet, plan, probe=self.probe)
        reader_run = self.root / "reader"
        def invoke(spec):
            if spec.agent == "eval-target":
                return self.result(spec, "Reader answer")
            return self.result(spec, self.grade())
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_downstream_reader:ACTIVE_PROFILE",
            "--all", "--artifact-dir", str(reader_run)])
        with patch.object(reader, "ACTIVE_PROFILE", profile):
            self.assertEqual(run_eval(args, invoker=invoke, stdout=io.StringIO(), stderr=io.StringIO()), 0)
        metrics, actual, controls = reader.verified_readers(self.runner, reader_run, plan)
        destination = self.root / "reader-report"
        reader.publish_reader_report(source, reader_run, destination, plan, metrics, actual, controls, self.packet)
        report = (destination / "results.md").read_text()
        self.assertIn("1 complete matched reader repetition", report)
        self.assertIn("## Supporting observations", report)
        self.assertIn("| 1 | " + " | ".join(["1/1"] * 8) + " |", report)

    def test_independent_downstream_tasks(self):
        from runner.eval_cli import run_eval
        source = self.producer_run(non_evidence=False)
        template = json.loads(self.reader_path.read_text())
        def packet_for(dimension):
            self.reader_path.write_text(json.dumps(dict(template, schema=reader.V2, dimension=dimension)))
            return reader.load_packet(self.reader_path)
        with self.assertRaises(ValueError):
            packet_for("combined")
        plans = {}
        for dimension in ("comprehension", "actionability"):
            packet = packet_for(dimension)
            plan = reader.plan_readers(self.runner, source, self.fixtures, packet)
            plans[dimension] = plan
            profile = reader.ReaderProfile(ROOT, self.runner, self.options, {}, packet, plan, probe=self.probe)
            run = self.root / dimension
            def invoke(spec):
                if spec.agent == "eval-target":
                    system = json.loads(spec.config.read_text())["agents"]["eval-target"]["system"]
                    self.assertEqual(system, reader.ACTION_SYSTEM if dimension == "actionability" else reader.READER_SYSTEM)
                    self.assertNotIn("PRIVATE ANSWER ANCHOR", spec.prompt + system)
                    self.assertEqual(set(json.loads(spec.prompt.split("\n", 1)[1])), {"document", "questions"})
                    return self.result(spec, "Reader answer")
                self.assertIn("Assess the whole response", spec.prompt)
                self.assertIn("Allow new test procedures" if dimension == "actionability"
                              else "A proposed test", spec.prompt)
                return self.result(spec, self.grade(met=dimension == "actionability"))
            args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_downstream_reader:ACTIVE_PROFILE",
                "--all", "--artifact-dir", str(run)])
            with patch.object(reader, "ACTIVE_PROFILE", profile):
                self.assertEqual(run_eval(args, invoker=invoke, stdout=io.StringIO(), stderr=io.StringIO()),
                                 0 if dimension == "actionability" else 1)
            metrics, actual, controls = reader.verified_readers(self.runner, run, plan)
            dest = self.root / (dimension + "-report")
            reader.publish_reader_report(source, run, dest, plan, metrics, actual, controls, packet)
            report = (dest / "results.md").read_text()
            self.assertIn("# Downstream " + dimension, report)
            self.assertIn("Demonstrated:" if dimension == "actionability" else "Not recovered:", report)
            self.assertEqual(json.loads((dest / "provenance.json").read_text())["dimension"], dimension)
        with self.assertRaises(ValueError):
            reader.verified_readers(self.runner, self.root / "comprehension", plans["actionability"])

    def test_calibrated_handoff(self):
        from runner.eval_cli import run_eval
        source = self.producer_run(non_evidence=False)
        doc = json.loads(self.reader_path.read_text())
        doc.update(schema=reader.V3, dimension="specification", reference="Rule. No resume.",
                   omission=" No resume.", incomplete_expectations={"gaps": "PRIVATE GAP ANCHOR"})
        doc["questions"][0]["id"] = "gaps"
        self.reader_path.write_text(json.dumps(doc))
        packet = reader.load_packet(self.reader_path)
        def make(**kw):
            return reader.plan_readers(self.runner, source, self.fixtures, packet, root=ROOT, **kw)
        neutral = make()
        plan = make(role=self.options.matrix_role)
        self.assertEqual(len(plan["records"]), 11)
        self.assertEqual(len(make(controls_only=True)["records"]), 3)
        self.assertEqual([x["response"] for x in plan["records"][:3]],
                         ["PRIVATE ORIGINAL SCENARIO", "Rule. No resume.", "Rule."])
        self.assertIn("Private role body", plan["system"])
        self.assertIn("behavioral-spec", plan["system"])
        self.assertNotIn("Private role body", neutral["system"])
        self.assertEqual([r["response"] for r in plan["records"]], [r["response"] for r in neutral["records"]])
        profile = reader.ReaderProfile(ROOT, self.runner, self.options, {}, packet, plan, probe=self.probe)
        run = self.root / "handoff"
        seen = []
        def invoke(spec):
            if spec.agent == "eval-target":
                self.assertNotIn("PRIVATE GAP ANCHOR", spec.prompt)
                seen.append(json.loads(spec.prompt.split("\n", 1)[1])["document"])
                return self.result(spec, "Reader answer")
            self.assertEqual("PRIVATE GAP ANCHOR" in spec.prompt, seen[-1] == "Rule.")
            return self.result(spec, self.grade(met=seen[-1] != "Rule. No resume."))
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_downstream_reader:ACTIVE_PROFILE",
            "--all", "--artifact-dir", str(run)])
        with patch.object(reader, "ACTIVE_PROFILE", profile):
            self.assertEqual(run_eval(args, invoker=invoke, stdout=io.StringIO(), stderr=io.StringIO()), 1)
        with self.assertRaises(ValueError):
            reader.verified_readers(self.runner, run, neutral)
        dest = self.root / "handoff-report"
        reader.publish_reader_report(source, run, dest, plan, *reader.verified_readers(self.runner, run, plan), packet)
        report = (dest / "results.md").read_text()
        self.assertIn("failed on the authored reference", report)
        self.assertIn("Missing-information detection", report)
        self.assertIn("1 complete matched", report)
        self.assertNotIn("| 0 |", report)
        doc["omission"] = "absent"
        self.reader_path.write_text(json.dumps(doc))
        with self.assertRaises(ValueError):
            reader.load_packet(self.reader_path)

    def test_focused_document_comparison_with_outside_scope_control(self):
        from runner.eval_cli import run_eval
        source = self.producer_run(non_evidence=False)
        doc = json.loads(self.reader_path.read_text())
        doc["questions"][0]["id"] = "gaps"
        doc.update(schema=reader.V5, dimension="specification",
                   reference="Resumption is in scope. Never resume.",
                   omission=" Never resume.",
                   complete_expectations={"gaps": doc["questions"][0]["expectation"]},
                   incomplete_expectations={"gaps": "MISSING PRIVATE ANCHOR"},
                   outside_scope="Resumption is out of scope.",
                   outside_scope_expectations={"gaps": "OUTSIDE PRIVATE ANCHOR"},
                   reference_binding={"label": "AST#1", "document_sha256": digest(b"Document with a state rule.")})
        self.reader_path.write_text(json.dumps(doc))
        packet = reader.load_packet(self.reader_path)
        plan = reader.plan_readers(self.runner, source, self.fixtures, packet, root=ROOT, focus=["AST#1"])
        self.assertEqual(len(plan["records"]), 5)
        self.assertEqual([r["metadata"]["input"] for r in plan["records"]],
                         ["scenario", "reference", "incomplete", "outside_scope", "generated"])
        self.assertEqual(plan["records"][1]["metadata"]["rubric_sha256"], plan["records"][-1]["metadata"]["rubric_sha256"])
        self.assertNotEqual(plan["records"][2]["metadata"]["rubric_sha256"], plan["records"][3]["metadata"]["rubric_sha256"])
        with self.assertRaises(ValueError):
            reader.plan_readers(self.runner, source, self.fixtures, packet, root=ROOT, focus=["AST#2"])
        profile = reader.ReaderProfile(ROOT, self.runner, self.options, {}, packet, plan, probe=self.probe)
        run = self.root / "focus"
        def invoke(spec):
            if spec.agent == "eval-target":
                self.assertNotIn("PRIVATE ANCHOR", spec.prompt)
                return self.result(spec, "Original focused reader response")
            return self.result(spec, self.grade())
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_downstream_reader:ACTIVE_PROFILE",
                                                    "--all", "--artifact-dir", str(run)])
        with patch.object(reader, "ACTIVE_PROFILE", profile):
            self.assertEqual(run_eval(args, invoker=invoke, stdout=io.StringIO()), 0)
        dest = self.root / "focused-report"
        reader.publish_reader_report(source, run, dest, plan, *reader.verified_readers(self.runner, run, plan), packet)
        report = (dest / "results.md").read_text()
        self.assertIn("Matched document contrast: AST#1", report)
        self.assertIn("not a complete producer treatment matrix", report)
        self.assertIn("outside_scope", report)
        self.assertNotIn("## Supporting observations", report)
        raw = (dest / "answers.json").read_bytes()
        self.assertEqual(json.loads((dest / "provenance.json").read_text())["answers_sha256"], digest(raw))
        self.assertEqual(len(json.loads(raw)["records"]), 5)
        self.assertEqual(json.loads(raw)["records"][-1]["response"], "Original focused reader response")
        import package_reader_comparison as packaging
        run.rename(self.root / "spec-b")
        dest.rename(self.root / "spec-b-report-1")
        files = packaging.collect(self.runner, self.root, ["spec-b", "test-calibration"])
        self.assertIn("spec-b/answers.json", files)
        self.assertIn("not-available", files["diagnostics.json"].decode())
        doc["reference_binding"]["document_sha256"] = "a" * 64
        self.reader_path.write_text(json.dumps(doc))
        with self.assertRaisesRegex(ValueError, "reference does not match"):
            reader.plan_readers(self.runner, source, self.fixtures, reader.load_packet(self.reader_path),
                                root=ROOT, focus=["AST#1"])

    def test_v5_crossed_specification_and_chained_test_design(self):
        from runner.eval_cli import run_eval
        source = self.producer_run(non_evidence=False)
        doc = json.loads(self.reader_path.read_text())
        doc.update(schema=reader.V5, dimension="specification", reference="Rule. Never resume.",
                   omission=" Never resume.", complete_expectations={"gaps": "Complete anchor"},
                   incomplete_expectations={"gaps": "Missing anchor"})
        doc["questions"][0]["id"] = "gaps"
        self.reader_path.write_text(json.dumps(doc))
        packet = reader.load_packet(self.reader_path)
        plans = {}
        for name, role, skill in (("B", None, None), ("A", self.options.matrix_role, None),
                                  ("S", None, "behavioral-spec"), ("AS", self.options.matrix_role, "behavioral-spec")):
            plan = reader.plan_readers(self.runner, source, self.fixtures, packet, root=ROOT,
                                       role=role, skill=skill)
            plans[name] = plan
            self.assertEqual(plan["recipient"]["name"], name)
            self.assertEqual(len(plan["records"]), 11)
            self.assertEqual("Private role body." in plan["system"], bool(role))
            self.assertEqual("skill_sha256" in plan["recipient"], bool(skill))
            self.assertIn("Complete anchor", plan["records"][1]["rubric"]["expectations"][0])
            self.assertIn("Missing anchor", plan["records"][2]["rubric"]["expectations"][0])
            self.assertNotIn("Complete anchor", reader.reader_prompt(packet, plan["records"][1]["response"]))
        self.assertEqual(len({p["recipient"]["system_sha256"] for p in plans.values()}), 4)
        self.assertEqual(len({r["id"] for p in plans.values() for r in p["records"]}), 44)
        self.assertEqual(len(reader.plan_readers(self.runner, source, self.fixtures, packet,
                         root=ROOT, controls_only=True)["records"]), 3)
        plan = plans["AS"]
        run = self.root / "specifier"
        profile = reader.ReaderProfile(ROOT, self.runner, self.options, {}, packet, plan, probe=self.probe)
        def invoke(spec):
            if spec.agent == "eval-target":
                return self.result(spec, "Exact specification answer")
            return self.result(spec, self.grade(False))
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_downstream_reader:ACTIVE_PROFILE",
                                                    "--all", "--artifact-dir", str(run)])
        with patch.object(reader, "ACTIVE_PROFILE", profile):
            self.assertEqual(run_eval(args, invoker=invoke, stdout=io.StringIO()), 1)
        with self.assertRaises(ValueError):
            reader.verified_readers(self.runner, run, plans["A"])
        test_doc = json.loads(self.reader_path.read_text())
        for name in ("reference", "omission", "complete_expectations", "incomplete_expectations"):
            del test_doc[name]
        test_doc.update(schema=reader.V2, dimension="actionability")
        self.reader_path.write_text(json.dumps(test_doc))
        action = reader.load_packet(self.reader_path)
        direct = reader.plan_readers(self.runner, source, self.fixtures, action)
        chained = reader.chain_specification(self.runner, direct, action, run, plan)
        self.assertEqual(len(chained["records"]), 8)
        self.assertEqual(chained["system"], direct["system"])
        for d, c in zip(direct["records"], chained["records"], strict=True):
            self.assertNotEqual(d["id"], c["id"])
            self.assertEqual(d["metadata"]["source_artifact"], c["metadata"]["source_artifact"])
            self.assertEqual(c["response"], "Exact specification answer")
            self.assertEqual(c["metadata"]["specification_classification"], "fail")
            self.assertTrue(c["eligible"])
            prompt = reader.reader_prompt(action, c["response"])
            self.assertNotIn("Document with a state rule.", prompt)
        with self.assertRaises(ValueError):
            reader.chain_specification(self.runner, direct, action, run, plans["A"])

    def test_verified_judge_failures_packaged_and_stop_stage(self):
        from runner.eval_cli import run_eval
        from contextlib import redirect_stdout, redirect_stderr
        import tarfile
        import pilot_diagnostics as diagnostics
        source = self.producer_run(non_evidence=False)
        plan = reader.plan_readers(self.runner, source, self.fixtures, self.packet)
        progress = []
        profile = reader.ReaderProfile(ROOT, self.runner, self.options, {}, self.packet, plan,
                                       probe=self.probe, progress=progress.append)
        out = self.root / "partial-pilot"
        out.mkdir()
        run = out / "spec-calibration"
        def invoke(spec):
            code, result = self.result(spec, "PRIVATE_TARGET_ANSWER")
            if spec.agent == "eval-judge":
                result.update(exit_code=1, stderr="PRIVATE_RAW_LOG", stdout=json.dumps({
                    "type": "error", "error": {"type": "provider.no-route",
                    "message": "Model unavailable: provider/judge"}}))
            return code, result
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_downstream_reader:ACTIVE_PROFILE",
                                                    "--all", "--artifact-dir", str(run)])
        with patch.object(reader, "ACTIVE_PROFILE", profile):
            self.assertEqual(run_eval(args, invoker=profile.observe_invoker(invoke), stdout=io.StringIO()), 1)
        self.assertTrue(any("judge attempt 1 reported-error" in line for line in progress))
        self.assertNotIn("PRIVATE_RAW_LOG", "\n".join(progress))
        metrics, observations, controls = reader.verified_readers(self.runner, run, plan)
        reader.publish_reader_report(source, run, out / "spec-calibration-report-1",
                                     plan, metrics, observations, controls, self.packet)
        before = {p: p.read_bytes() for p in run.rglob("*.json")}
        console = io.StringIO()
        with redirect_stdout(console), redirect_stderr(console):
            self.assertEqual(diagnostics.check_stage(self.runner, run), 2)
        self.assertIn("Model unavailable: provider/judge", console.getvalue())
        self.assertIn("judge product_no_route", console.getvalue())
        path = diagnostics.package_diagnostics(self.runner, out)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        with tarfile.open(path) as archive:
            payload = archive.extractfile("diagnostics.json").read().decode()
            self.assertIn("product_no_route", payload)
            self.assertIn("not-available", payload)
            self.assertNotIn("PRIVATE_TARGET_ANSWER", payload)
            self.assertNotIn("PRIVATE_RAW_LOG", payload)
            self.assertIn("spec-calibration/results.md", archive.getnames())
            self.assertFalse(any("iteration-1.json" in n for n in archive.getnames()))
        self.assertEqual(before, {p: p.read_bytes() for p in run.rglob("*.json")})
        import eval_rejudge as recovery
        calls = []
        def judge_only(spec):
            self.assertEqual(spec.agent, "eval-judge")
            calls.append(spec.agent)
            return self.result(spec, self.grade())
        recovered = out / "recovered"
        self.options.models_catalog = self.root / "fresh-catalog.json"
        self.options.models_catalog.write_text('{"fresh":true}')
        self.options.judge_model = "provider/other-judge"
        self.assertEqual(recovery.run_rejudge(self.runner, run, recovered, profile, invoker=judge_only), 0)
        m, observations, controls = reader.verified_readers(self.runner, recovered, plan)
        self.assertEqual(len(calls), len(observations))
        self.assertTrue(all(v["classification"] == "pass" for v in observations.values()))
        self.assertEqual(m["retained_judgment"]["new_target_calls"], 0)
        self.assertEqual(m["retained_judgment"]["source_run"], metrics["run_id"])
        self.assertEqual(controls["catalog_sha256"], reader.verified_readers(self.runner, run, plan)[2]["catalog_sha256"])
        self.assertEqual(controls["judge_catalog_sha256"], digest(self.options.models_catalog.read_bytes()))
        self.assertEqual(controls["judge_model"], "provider/other-judge")
        self.assertEqual(before, {p: p.read_bytes() for p in run.rglob("*.json")})
        with self.assertRaises(ValueError):
            recovery.source_plan(self.runner, recovered)
        reader.publish_reader_report(source, recovered, out / "recovered-report-1",
                                     plan, m, observations, controls, self.packet)
        self.assertIn("No new reader calls", (out / "recovered-report-1" / "results.md").read_text())

    def test_independent_assessment(self):
        import eval_independent as audit
        agents = self.root / "agents"
        pilot = agents / "evaluations/matrix-pilot"
        pilot.mkdir(parents=True)
        (agents / "agents").mkdir()
        for role in ("architect", "critic", "reviewer", "evaluator"):
            (agents / "agents" / (role + ".md")).write_bytes(self.options.matrix_role.read_bytes())
        (pilot / "architect-assessment.v1.md").write_text("Test principles")
        path = pilot / "architect-idea-work-sample.v2.json"
        path.write_text(self.matrix_path.read_text().replace("Reader-Fixture", audit.CASE))
        self.fixtures = load_response_matrix_packet(ROOT, path)
        self.profile = ContentMatrixProfile(ROOT, self.runner, self.options, {}, self.fixtures, probe=self.probe)
        source = self.producer_run(non_evidence=False)
        bundle = audit.prepare(ROOT, agents, self.runner, source, [])
        focused = audit.prepare(ROOT, agents, self.runner, source, [], focus=["AST#1"])
        self.assertEqual([v["id"] for v in focused[1]["cells"]], ["AST#1"])
        with self.assertRaises(ValueError):
            audit.prepare(ROOT, agents, self.runner, source, [], focus=["AST#2"])
        calls = []
        def invoke(system, prompt):
            calls.append((system, json.loads(prompt)))
            return "APPROVED synthetic", {"status": "available"}
        dest = self.root / "independent"
        self.assertEqual(audit.assess(bundle, dest, invoke), 0)
        self.assertEqual(len(calls), 4)
        self.assertIn("skill-authoring/QA.md", calls[0][0])
        self.assertIn("agent-file-authoring/ASSESSMENT.md", calls[2][0])
        self.assertNotIn("recorded_grades", calls[0][1])
        self.assertNotIn("recorded_grades", calls[2][1])
        self.assertIn("recorded_grades", calls[1][1])
        for _, payload in calls[:3]:
            self.assertNotIn("prior_observations", payload)
        self.assertEqual(len(calls[3][1]["prior_observations"]), 3)
        self.assertTrue(json.loads((dest / "provenance.json").read_text())["complete"])
        with self.assertRaises(ValueError):
            audit.assess(bundle, source / "bad", invoke)
        failed = Mock(return_value=(None, {"status": "invocation-failed"}))
        self.assertEqual(audit.assess(bundle, self.root / "partial", failed), 2)
        self.assertEqual(failed.call_count, 3)
        (agents / "agents/architect.md").write_text("changed")
        with self.assertRaises(ValueError):
            audit.prepare(ROOT, agents, self.runner, source, [])
        data = {"readers": {"neutral": {"answers": ["x"*110000]}}}
        audit.fit(data, {"producer": [], "readers": {}})
        self.assertIn("scope_limit", data)
        self.assertNotIn("answers", data["readers"]["neutral"])

    def test_followup_prompt_retains_missing_information_and_focused_answers(self):
        import eval_independent as audit
        data = {"files": {"specifier.md": "x" * 62000}, "readers": {
            "spec-as": {"measurements": {"AST#1": "x" * 1000},
                        "answers": [["scenario#0", "a" * 18000],
                                    ["reference#0", "b" * 18000],
                                    ["incomplete#0", "c" * 10000],
                                    ["AST#1", "d" * 10000]]}}}
        grades = {"producer": [], "readers": {"spec-as": []}}
        audit.fit(data, grades, protected=True)
        retained = dict(data["readers"]["spec-as"]["answers"])
        self.assertEqual(retained, {"incomplete#0": "c" * 10000, "AST#1": "d" * 10000})
        self.assertIn("spec-as/scenario#0", data["scope_limit"])
        self.assertIn("spec-as/reference#0", data["scope_limit"])
        self.assertIn("do not infer causes", data["scope_limit"])
        self.assertLessEqual(len(audit.encode(dict(data, recorded_grades=grades)).encode()), 105000)

    def test_calibration_trials_and_evidence_export(self):
        import eval_independent as audit
        from runner.eval_cli import run_eval
        source = self.producer_run(non_evidence=False)
        doc = json.loads(self.reader_path.read_text())
        doc.update(schema=reader.V4, dimension="actionability", reference="Technical mechanism.",
                   procedure="Explicit procedure.")
        self.reader_path.write_text(json.dumps(doc))
        packet = reader.load_packet(self.reader_path)
        plan = reader.plan_readers(self.runner, source, self.fixtures, packet)
        records = plan["records"]
        self.assertEqual(len({r["id"] for r in records}), 6)
        self.assertEqual([r["metadata"]["input"] for r in records],
                         ["AST", "decision", "guided", "guided", "decision", "AST"])
        self.assertEqual(records[0]["response"], "Document with a state rule.")
        self.assertEqual(records[2]["response"], records[1]["response"] + "\n\nExplicit procedure.")
        with self.assertRaises(ValueError):
            reader.calibration_records(packet, records[1:3])
        profile = reader.ReaderProfile(ROOT, self.runner, self.options, {}, packet, plan, probe=self.probe)
        run = self.root / "trials"
        def invoke(spec):
            if spec.agent == "eval-target":
                self.assertNotIn("PRIVATE ANSWER ANCHOR", spec.prompt)
                self.assertNotIn("reader_trial", spec.prompt)
                return self.result(spec, "Exact reader output.")
            self.assertNotIn("reader_trial", spec.prompt)
            return self.result(spec, self.grade())
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_downstream_reader:ACTIVE_PROFILE",
            "--all", "--artifact-dir", str(run)])
        with patch.object(reader, "ACTIVE_PROFILE", profile):
            self.assertEqual(run_eval(args, invoker=invoke, stdout=io.StringIO(), stderr=io.StringIO()), 0)
        dest = self.root / "three"
        reader.publish_reader_report(source, run, dest, plan, *reader.verified_readers(self.runner, run, plan), packet)
        self.assertIn("2 complete matched reader trials", (dest / "results.md").read_text())
        data = {"cells": [], "readers": {"neutral": {"answers": [["AST#1", "Exact output."]]}}}
        prov = {"run": "r", "manifest": "m", "readers": {"neutral": {"run": "a", "manifest": "b",
                "packet": "p", "sources": {"AST#1": {"evidence_id": "id"}}}}}
        bundle = (None, data, None, prov, [source])
        out = self.root / "export"
        audit.export_answers(bundle, out)
        entry = json.loads((out / "answers.json").read_text())["readers"]["neutral"]["answers"][0]
        self.assertEqual(entry["sha256"], digest(b"Exact output."))
        self.assertEqual((out / "answers.json").stat().st_mode & 0o777, 0o600)
        with self.assertRaises(ValueError):
            audit.export_answers(bundle, source / "bad")
        with self.assertRaises(FileExistsError):
            audit.export_answers(bundle, out)
        data["readers"]["neutral"]["answers"] = ["x"*110000]
        with self.assertRaises(ValueError):
            audit.fit(data, {"producer": [], "readers": {}}, protected=True)

    def test_invalid_supplemental_and_matrix_plan(self):
        original = self.options.matrix_supplemental
        for invalid in ("../technical-communication", "architectural-decision", "missing-skill"):
            self.options.matrix_supplemental = invalid
            with self.assertRaises(ValueError):
                ContentMatrixProfile(ROOT, self.runner, self.options, {}, self.fixtures)
        self.options.matrix_supplemental = original
        with patch("run_evals.load_runner", return_value=self.runner), patch("run_evals.runner_root", return_value=self.root), patch(
                "run_evals.verify_image", side_effect=AssertionError("image")):
            self.assertEqual(main(["--matrix-role", str(self.options.matrix_role),
                "--matrix-supplemental", "technical-communication", "--matrix-packet", str(self.matrix_path),
                "--cases", "architectural-decision:Reader-Fixture", "--matrix-plan"]), 0)


if __name__ == "__main__":
    unittest.main()
