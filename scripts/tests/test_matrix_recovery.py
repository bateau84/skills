import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import eval_matrix_recovery as recovery


def gap(phase):
    ok = dict(attempt=1, duration_seconds=1, host_exit_code=0, failure=None,
              result=dict(exit_code=0, text="complete", stderr="private logs"))
    error = dict(ok, failure=dict(code="product_error", retry_safe=False),
                 result=dict(exit_code=1, text="partial", stdout=json.dumps(
                     dict(type="error", error=dict(message="WebSocket closed with code 1006")))))
    return dict(classification="non-evidence", case="matrix-A-id", iteration=1,
                project_metadata=dict(runner_eval_matrix=dict(case="id", treatment="A")),
                target=dict(attempts=[error if phase == "target" else ok],
                            evidence_readiness=dict(status="ready")),
                deterministic_checks=[dict(name=n, status="pass") for n in
                                      ("matrix-treatment-integrity", "nonempty-output")],
                judge=dict(semantic=None, attempts=[error] if phase == "judge" else []))


class Recovery(unittest.TestCase):
    def test_budget(self):
        rows = [(gap("judge"), {}), (gap("target"), {}), (dict(gap("judge"), classification="fail"), {})]
        with patch.object(recovery, "load_cases", return_value=({"run_id": "run"}, {})), \
                patch.object(recovery, "originals", return_value=rows), redirect_stdout(io.StringIO()) as output:
            _, pending = recovery.plan(None, None, None)
        self.assertEqual([kind for kind, *_ in pending], ["judge-only", "replace-target"])
        budget = json.loads(output.getvalue())
        self.assertEqual((budget["maximum_target_calls"], budget["maximum_judge_calls"],
                          budget["automatic_retries"]), (1, 2, 0))

    def test_exclusions(self):
        for status in ("pass", "fail", "error"):
            self.assertIsNone(recovery.action(dict(gap("target"), classification=status)))
        for change in (lambda a: a["target"]["evidence_readiness"].clear(),
                       lambda a: a["deterministic_checks"].pop(),
                       lambda a: a["judge"].update(contract_failure={"code": "bad_grade"}),
                       lambda a: a["judge"]["attempts"][0]["result"].update(stdout="Model unavailable"),
                       lambda a: a["judge"]["attempts"].append({})):
            row = gap("judge")
            change(row)
            self.assertIsNone(recovery.action(row))

    def test_changed_controls(self):
        meta = dict(content_matrix=dict(effective_probe="old", role="a"))
        def fresh(role):
            return dict(content_matrix=dict(effective_probe="new", role=role))
        self.assertEqual(recovery.comparable(meta), recovery.comparable(fresh("a")))
        self.assertNotEqual(recovery.comparable(meta), recovery.comparable(fresh("b")))

    def test_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            (dest / "results.md").write_text("report")
            (dest / "provenance.json").write_text('{"cases":[]}')
            (dest / "private.json").write_text("private")
            with patch.object(recovery, "originals", return_value=[(gap("judge"), {}), (gap("target"), {})]):
                recovery.package_report(None, tmp, dest, {}, {})
            bundle = dest / "matrix.tar.gz"
            self.assertEqual(bundle.stat().st_mode & 0o777, 0o600)
            with tarfile.open(bundle) as archive:
                self.assertEqual(set(archive.getnames()), {"results.md", "provenance.json",
                                                          "matrix-answers.json", "diagnostics.json",
                                                          "ungraded-answers.json"})
                retained = archive.extractfile("ungraded-answers.json").read()
                self.assertEqual([r["response"] for r in json.loads(retained)], ["complete"])
                self.assertNotIn(b"private", retained)
                self.assertNotIn(b"partial", retained)
                data = archive.extractfile("diagnostics.json").read()
                self.assertNotIn(b"private", data)
                self.assertNotIn(b"partial", data)
                self.assertIn(b"1006", data)
            with self.assertRaises(FileExistsError):
                recovery.archive(dest, [], bundle)
