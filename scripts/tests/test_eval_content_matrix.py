"""Controlled-content profile smoke: real runner and synthetic invocation only."""
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout, redirect_stderr
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval_cases import discover, digest
from eval_content_matrix import ContentMatrixProfile, COMMON, matrix_system
from eval_runner import load_runner, RUNNER_REVISION
from eval_profile import JUDGE_SCHEMA
from run_evals import parser

ROOT = Path(__file__).resolve().parents[2]


class ContentMatrixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runner = load_runner(Path(os.environ.get("SKILLS_EVAL_RUNNER_ROOT", str(ROOT.parent / "opencode-eval-runner"))))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        role = self.root / "architect.md"
        role.write_text("---\nmode: subagent\n---\nProfessional charter.\n")
        catalog = self.root / "catalog.json"
        catalog.write_text("{}")
        self.options = parser().parse_args(["--matrix-role", str(role), "--cases",
                                            "architectural-decision:Decision-02",
                                            "--model", "provider/target", "--judge-model", "provider/judge",
                                            "--models-catalog", str(catalog)])
        self.options.target_image_id = self.options.judge_image_id = "a" * 64
        self.options.target_image_proof = {"image_id": self.options.target_image_id}
        self.options.matrix_runner_revision = RUNNER_REVISION
        self.options.matrix_judge_relationship = "different-selectors-unverified"
        self.selected = tuple(c for c in discover(ROOT) if "architectural-decision:Decision-02" in c.selectors)
        self.assertEqual(len(self.selected), 1)
        self.probe = Mock(side_effect=lambda runner, options, workspace, config, scratch, expected: {
            "scope": "synthetic-test-only", "system_sha256": digest(expected["system"].encode()),
            "provider_calls": 0})
        self.profile = ContentMatrixProfile(ROOT, self.runner, self.options, {}, self.selected, probe=self.probe)

    def test_matrix_equal_payloads_and_no_case_rubric_in_target_config(self):
        from runner.eval_matrix import plan_matrix_blocks, validate_matrix_cells
        block = plan_matrix_blocks(self.profile.discover_cases(), select_all=True)[0]
        with self.profile.prepare_matrix(block.case, 1, block.order) as cells:
            validate_matrix_cells(block, cells)
            self.assertEqual(self.probe.call_count, 4)
            for name, cell in cells.items():
                system = json.loads(cell.target_spec.config.read_text())["agents"]["eval-target"]["system"]
                self.assertEqual(system, matrix_system(self.profile.role, self.profile.skill, name))
                self.assertTrue(system.startswith(COMMON))
                self.assertNotIn(block.case.project_data["expectations"][0], system)
                self.assertFalse(list(cell.target_spec.workspace.iterdir()))
                self.assertFalse(list(cell.target_spec.config_root.iterdir()))
                self.assertTrue(cell.target_spec.require_local_image)
            self.assertEqual(cells["B"].provenance.role_sha256, None)
            self.assertEqual(cells["A"].provenance.role_sha256, cells["AS"].provenance.role_sha256)
            self.assertEqual(cells["S"].provenance.skills_sha256, cells["AS"].provenance.skills_sha256)

    def test_runner_round_trip_with_criterion_measures(self):
        from container.runtime_evidence import build_runtime_evidence
        from runner.eval_cli import run_eval
        from runner.eval_metrics import load_verified_metrics
        import eval_content_matrix as module

        def fake_invoke(spec):
            checks = self.profile.cases[0].project_data
            text = "synthetic decision"
            if spec.agent == "eval-judge":
                text = json.dumps({"schema": JUDGE_SCHEMA, "passed": True,
                    "expectations": [{"id": f"E{i+1}", "met": True, "evidence": "synthetic"}
                                     for i in range(len(checks["expectations"]))],
                    "violations": [{"id": f"N{i+1}", "violated": False, "evidence": "synthetic"}
                                   for i in range(len(checks["must_not"]))],
                    "trap_observed": False, "trap_evidence": "synthetic", "summary": "synthetic"})
            return 0, {"schema": "opencode-eval-runner/v1", "transport": "opencode",
                       "model": spec.model, "reasoning": "provider-default", "reasoning_source": "provider-default",
                       "agent": spec.agent, "skill": spec.skill, "exit_code": 0, "text": text, "stderr": "",
                       "tools": [], "actions": [], "skills_loaded": [], "session_id": "synthetic",
                       "runtime_evidence": build_runtime_evidence({"capture_started": True, "capture_ended": True,
                           "records": [], "observer_failures": 0, "callback_failures": 0, "issues": []})}
        invoker = Mock(side_effect=fake_invoke)
        artifacts = self.root / "artifacts"
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_content_matrix:ACTIVE_PROFILE",
            "--matrix", "--all", "--target-model", self.options.model, "--artifact-dir", str(artifacts)])
        out, err = io.StringIO(), io.StringIO()
        with patch.object(module, "ACTIVE_PROFILE", self.profile):
            self.assertEqual(run_eval(args, stdout=out, stderr=err, invoker=invoker), 0, err.getvalue())
        self.assertEqual(invoker.call_count, 8)
        result = load_verified_metrics(artifacts)["matrix_contrasts"]["blocks"][0]
        self.assertTrue(result["eligible"])
        measures = result["metrics"]
        self.assertEqual(measures["project.criterion-e1"]["contrasts"]["combined"], 0)
        self.assertEqual(measures["project.rubric-satisfaction"]["values"]["B"], 1)
        from eval_matrix_report import load_cases, publish, analyze
        metrics, groups = load_cases(self.runner, artifacts, self.selected)
        self.assertEqual(len(groups), 1)
        before = {p: p.read_bytes() for p in artifacts.rglob("*.json")}
        destination = self.root / "report"
        analyst = Mock(return_value=("All four responses satisfied the evaluated criteria.", {"status": "available"}))
        self.assertEqual(publish(artifacts, destination, metrics, groups, analyst=analyst), 0)
        analyst.assert_called_once()
        case_report, = (destination / "architectural-decision").glob("*.md")
        text = case_report.read_text()
        self.assertIn("Analytical synthesis", text)
        self.assertIn("All four responses satisfied", text)
        self.assertIn("All four responses satisfied", (destination / "results.md").read_text())
        self.assertIn("Decision-02.md", (destination / "results.md").read_text())
        self.assertIn("All evaluated expectations were satisfied", text)
        self.assertEqual(text.count("Recorded answer length: 2 whitespace-separated words, 18 characters (not tokens)."), 4)
        self.assertIn("1 complete matched repetition", text)
        self.assertEqual(case_report.stat().st_mode & 0o777, 0o600)
        self.assertEqual(before, {p: p.read_bytes() for p in artifacts.rglob("*.json")})
        self.assertEqual(invoker.call_count, 8)
        with self.assertRaises(ValueError):
            publish(artifacts, artifacts / "report", metrics, groups)
        with self.assertRaises(FileExistsError):
            publish(artifacts, destination, metrics, groups)
        from run_evals import main
        with patch("run_evals.load_runner", return_value=self.runner), patch(
                "run_evals.verify_image", side_effect=AssertionError("image execution")) as image, patch.object(
                self.runner.eval_execute, "run_judge_attempts", side_effect=AssertionError("inference")) as paid:
            self.assertEqual(main(["--matrix-report", str(artifacts), "--artifact-dir",
                                   str(self.root / "offline-report")]), 0)
        paid.assert_not_called()
        image.assert_not_called()
        # An explicit analyst uses just one isolated invocation for the whole case.
        group = next(iter(groups.values()))
        self.options.report_model = "provider/analyst"
        self.options.report_reasoning = "medium"
        def report_invoke(spec, **kwargs):
            self.assertEqual(spec.model, "provider/analyst")
            self.assertEqual(kwargs["max_attempts"], 1)
            self.assertEqual(spec.workspace_mode, "ro")
            self.assertTrue(spec.require_local_image)
            self.assertFalse(list(spec.workspace.iterdir()))
            self.assertFalse(list(spec.config_root.iterdir()))
            self.assertIsNone(spec.skill)
            config = json.loads(spec.config.read_text())
            self.assertEqual(config["agents"]["eval-judge"]["permissions"], config["permissions"])
            self.assertIn("synthetic decision", spec.prompt)
            from types import SimpleNamespace
            code, output = fake_invoke(spec)
            output["text"] = "All recorded criteria were satisfied."
            attempt = SimpleNamespace(failure=None, result=output, duration_seconds=0.1)
            return SimpleNamespace(final_attempt=attempt, attempts=[attempt])
        with patch.object(self.runner.eval_execute, "run_judge_attempts", side_effect=report_invoke) as paid:
            analysis, provenance = analyze(self.runner, self.options, {}, group)
            self.assertEqual(analysis, "All recorded criteria were satisfied.")
            self.assertEqual(provenance["attempts"], 1)
            paid.assert_called_once()
        # A non-evidence cell must not be interpreted as a failure or score.
        broken = group["cells"][0]
        broken["classification"], broken["grade"] = "non-evidence", None
        broken["reason"] = "No verified behavioral verdict."
        from eval_matrix_report import complete_iterations, evidence_markdown
        self.assertEqual(complete_iterations(group), [])
        self.assertNotIn("Supporting measurements", evidence_markdown(group))
        self.assertIn("No behavioral verdict", evidence_markdown(group))
        self.assertEqual(evidence_markdown(group).count("Recorded answer length:"), 3)
        # Refuse mismatched fixture identity and tampered retained evidence.
        with self.assertRaises(ValueError):
            load_cases(self.runner, artifacts, [])
        manifest = json.loads((artifacts / "run.json").read_text())
        first = artifacts / manifest["jobs"][0]["artifact"]
        altered = json.loads(first.read_text())
        altered["target"]["attempts"][0]["result"]["text"] = "tampered"
        first.write_text(json.dumps(altered))
        with self.assertRaises(ValueError):
            load_cases(self.runner, artifacts, self.selected)


    def test_matrix_debug_live_progress_and_offline_replay(self):
        from container.runtime_evidence import build_runtime_evidence
        from runner.eval_cli import run_eval
        from runner.cli import RunnerError
        from eval_matrix_debug import MatrixDebug
        from run_evals import main
        import eval_content_matrix as module

        private = "PRIVATE_MODEL_OR_HOST_PAYLOAD"
        def fake_invoke(spec):
            treatment = spec.workspace.parent.name
            text = private
            result = {"schema": "opencode-eval-runner/v1", "transport": "opencode",
                      "model": spec.model, "reasoning": "provider-default", "reasoning_source": "provider-default",
                      "agent": spec.agent, "skill": spec.skill, "exit_code": 0, "text": text, "stderr": "",
                      "tools": [], "actions": [], "skills_loaded": [], "session_id": "synthetic",
                      "runtime_evidence": build_runtime_evidence({"capture_started": True, "capture_ended": True,
                          "records": [], "observer_failures": 0, "callback_failures": 0, "issues": []})}
            if spec.agent == "eval-judge":
                if treatment == "A":
                    raise RunnerError(private)
                if treatment == "S":
                    result.update(exit_code=1, stdout=json.dumps({"type": "error", "error": {
                        "type": "provider.no-route", "message": "Model unavailable: provider/judge"}}),
                        stderr=private)
                else:
                    checks = self.profile.cases[0].project_data
                    result["text"] = json.dumps({"schema": JUDGE_SCHEMA, "passed": treatment != "AS",
                        "expectations": [{"id": f"E{i+1}", "met": not (treatment == "AS" and i == 0),
                                          "evidence": private} for i in range(len(checks["expectations"]))],
                        "violations": [{"id": f"N{i+1}", "violated": False, "evidence": private}
                                       for i in range(len(checks["must_not"]))],
                        "trap_observed": False, "trap_evidence": private, "summary": private})
            return 0, result

        artifacts = self.root / "debug-artifacts"
        args = self.runner.cli.parser().parse_args(["eval", "--profile", "eval_content_matrix:ACTIVE_PROFILE",
            "--matrix", "--all", "--target-model", self.options.model, "--artifact-dir", str(artifacts)])
        out, err, logs = io.StringIO(), io.StringIO(), io.StringIO()
        debug = MatrixDebug(logs)
        invoke = Mock(side_effect=fake_invoke)
        with patch.object(module, "ACTIVE_PROFILE", self.profile):
            self.assertEqual(run_eval(args, stdout=out, stderr=err, invoker=debug.observe_invoker(invoke)), 1)
        self.assertEqual(invoke.call_count, 8)
        self.assertEqual(logs.getvalue().count('"event": "invocation-start"'), 8)
        self.assertNotIn(private, logs.getvalue())
        before = {p: p.read_bytes() for p in artifacts.rglob("*.json")}
        replay = io.StringIO()
        with patch("run_evals.load_runner", return_value=self.runner), patch(
                "run_evals.verify_image", side_effect=AssertionError("image execution")) as image, patch.object(
                self.runner.eval_execute, "invoke_once", side_effect=AssertionError("inference")) as invoker, redirect_stderr(replay):
            self.assertEqual(main(["--matrix-debug-run", str(artifacts)]), 0, replay.getvalue())
        image.assert_not_called()
        invoker.assert_not_called()
        self.assertEqual(before, {p: p.read_bytes() for p in artifacts.rglob("*.json")})
        diagnostics = replay.getvalue()
        self.assertEqual(diagnostics.count('"event": "verified-cell"'), 4)
        self.assertIn('"failure": "product_no_route"', diagnostics)
        self.assertIn("Model unavailable: provider/judge", diagnostics)
        self.assertIn('"unmet": ["E1"]', diagnostics)
        self.assertIn("host diagnostic retained privately", diagnostics)
        self.assertNotIn(private, diagnostics)
        manifest = json.loads((artifacts / "run.json").read_text())
        first = artifacts / manifest["jobs"][0]["artifact"]
        altered = json.loads(first.read_text())
        altered["target"]["attempts"][0]["result"]["text"] = "UNVERIFIED_TAMPERED_PAYLOAD"
        first.write_text(json.dumps(altered))
        rejected = io.StringIO()
        with patch("run_evals.load_runner", return_value=self.runner), redirect_stderr(rejected):
            self.assertEqual(main(["--matrix-debug-run", str(artifacts)]), 2)
        self.assertNotIn("UNVERIFIED_TAMPERED_PAYLOAD", rejected.getvalue())

    def test_wrapper_plan_no_preparation_or_provider(self):
        from run_evals import main
        out, err = io.StringIO(), io.StringIO()
        with patch("run_evals.load_runner", return_value=self.runner), patch(
                "run_evals.verify_image", side_effect=AssertionError("image probe")) as image, patch(
                "eval_content_matrix.ContentMatrixProfile.prepare_matrix",
                side_effect=AssertionError("matrix prepared")) as prepare, redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(main(["--matrix-role", str(self.options.matrix_role), "--matrix-plan",
                "--cases", "architectural-decision:Decision-02", "--iterations", "4"]), 0, err.getvalue())
        image.assert_not_called()
        prepare.assert_not_called()
        plan = json.loads(out.getvalue())
        self.assertEqual(plan["nominal_target_calls"], 16)
        self.assertEqual(plan["maximum_judge_attempts"], 16)
        self.assertEqual(plan["maximum_report_attempts"], 1)

    def test_probe_and_live_fail_once_before_configuration_or_artifacts_on_bad_image_labels(self):
        from run_evals import main
        identity = "a" * 64
        common = ["--matrix-role", str(self.options.matrix_role),
                  "--cases", "architectural-decision:Decision-02", "--engine", "podman",
                  "--image", identity, "--debug"]
        artifacts = self.root / "bad-image-artifacts"
        options = (["--probe"], ["--model", self.options.model, "--judge-model", self.options.judge_model,
                                 "--models-catalog", str(self.options.models_catalog),
                                 "--artifact-dir", str(artifacts)])
        for extra in options:
            out, err = io.StringIO(), io.StringIO()
            with self.subTest(extra=extra), patch.dict(os.environ), patch(
                    "run_evals.load_runner", return_value=self.runner), patch(
                    "run_evals.verify_image", return_value={"image_id": identity}), patch.object(
                    self.runner.cli, "resolve_engine", return_value="podman"), patch.object(
                    self.runner.cli, "verify_local_opencode_image",
                    side_effect=self.runner.cli.ImageSelectionError("untrusted diagnostic")) as verify, patch(
                    "eval_content_matrix.ContentMatrixProfile.prepare_matrix",
                    side_effect=AssertionError("matrix prepared")) as prepare, redirect_stdout(out), redirect_stderr(err):
                self.assertEqual(main(common + extra), 2)
            verify.assert_called_once()
            prepare.assert_not_called()
            self.assertIn("matrix image compatibility preflight failed; verify the immutable local image identity and runtime-version/adapter labels", err.getvalue())
            self.assertNotIn("untrusted diagnostic", err.getvalue())
            self.assertFalse(artifacts.exists())

    def test_curated_response_packet_preserves_negative_rules_and_provenance(self):
        from eval_cases import load_response_matrix_packet
        from run_evals import main
        source = {"revision": "a" * 40, "path": "evals/profession.json", "case": "x"}
        packet = {"schema": "idea/response-matrix-packet/v1", "mode": "response",
            "skill": "architectural-decision", "common_instruction": "Respond only.",
            "cases": [{"id": "professional", "name": "professional decision", "source": source,
                "prompt": "Choose a bounded architecture.", "expectations": ["Preserve given requirements"],
                "negative_expectations": ["No false claim of implementation"],
                "trap": "speculative design", "evaluation": {"mode": "response", "purpose": "boundary",
                    "criterion_types": {"E1": "outcome", "N1": "outcome", "T1": "outcome"}}}]}
        path = self.root / "packet.json"
        path.write_text(json.dumps(packet))
        case, = load_response_matrix_packet(ROOT, path)
        self.assertTrue(case.id.startswith("AGENT-RESPONSE-"))
        self.assertEqual(case.negative, ("No false claim of implementation",))
        self.assertEqual(case.source_origin, source)
        out, err = io.StringIO(), io.StringIO()
        with patch("run_evals.load_runner", return_value=self.runner), redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(main(["--matrix-role", str(self.options.matrix_role), "--matrix-packet",
                str(path), "--matrix-plan", "--cases", "architectural-decision:professional"]), 0, err.getvalue())
        self.assertEqual(json.loads(out.getvalue())["nominal_target_calls"], 4)
        packet["mode"] = "runtime"
        path.write_text(json.dumps(packet))
        with self.assertRaisesRegex(ValueError, "explicit response"):
            load_response_matrix_packet(ROOT, path)

    def test_failed_effective_system_proof_prevents_block(self):
        self.probe.side_effect = None
        self.probe.return_value = {"system_sha256": "wrong"}
        block = self.profile.cases[0]
        with self.assertRaisesRegex(ValueError, "effective system digest mismatch"):
            with self.profile.prepare_matrix(block, 1, ("B", "A", "AS", "S")):
                self.fail("must fail before inference")
