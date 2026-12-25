import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval_cases import blind_rubric_warnings
import eval_matrix_recovery as recovery


class BlindEvidence(unittest.TestCase):
    def test_ungraded_interview(self):
        from eval_qualification import ungraded_interview
        job = self.job
        job["deterministic_checks"][0]["name"] = "qualification-treatment-integrity"
        failure = job["judge"]["contract_failure"]
        failure["message"] = "JudgeAbstention: judge abstained: conflicting-rubric"
        self.assertEqual(ungraded_interview(job), dict(response="answer", reason="conflicting-rubric"))
        failure["message"] = "sensitive data"
        self.assertEqual(ungraded_interview(job), dict(response="answer", reason="no-verified-grade"))
        target = job["target"]
        target["attempts"].append(target["attempts"][0])
        self.assertNotIn("response", ungraded_interview(job))
        target["attempts"].pop()
        job["deterministic_checks"][0]["status"] = "non-evidence"
        self.assertNotIn("response", ungraded_interview(job))

    def setUp(self):
        self.ref = {"evidence_id": "123"}
        self.job = dict(classification="non-evidence", iteration=1,
                        project_metadata={"runner_eval_matrix": {"case": "sample", "treatment": "A"}},
                        target={"attempts": [dict(failure=None, host_exit_code=0, attempt=1, duration_seconds=1,
                                                  result=dict(text="answer", exit_code=0, stderr="private"))],
                                "evidence_readiness": {"status": "ready"}},
                        deterministic_checks=[dict(name=n, status="pass") for n in
                                              ("matrix-treatment-integrity", "nonempty-output")],
                        judge={"attempts": [], "contract_failure": {"message":
                               "JudgeAbstention: judge abstained: missing-input"}})

    def test_archive_does_not_backfill(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(
                recovery, "originals", return_value=[(self.job, self.ref)]):
            dest = Path(temp)
            (dest / "results.md").write_text("report")
            (dest / "provenance.json").write_text('{"cases":[]}')
            recovery.package_report(None, dest, dest, {}, {})
            with tarfile.open(dest / "matrix.tar.gz") as archive:
                self.assertEqual(json.load(archive.extractfile("matrix-answers.json")), [])
                raw = archive.extractfile("ungraded-answers.json").read()
                self.assertNotIn(b"private", raw)
                row, = json.loads(raw)
                self.assertEqual((row["response"], row["reason"], row["source"], row["grade"]),
                                 ("answer", "judge-abstained", self.ref, None))

    def test_reject_invalid_or_graded(self):
        for key, value in (("classification", "pass"), ("classification", "fail"),
                           ("deterministic_checks", []), ("judge", {"semantic": {"grade": {}}})):
            self.assertIsNone(recovery.ungraded_answer(dict(self.job, **{key: value}), self.ref))
        for change in (dict(host_exit_code=1), dict(failure={"code": "failed"}),
                       dict(result={"text": " ", "exit_code": 0})):
            with patch.dict(self.job["target"]["attempts"][0], change):
                self.assertIsNone(recovery.ungraded_answer(self.job, self.ref))
        self.job["target"]["evidence_readiness"]["status"] = "missing"
        self.assertIsNone(recovery.ungraded_answer(self.job, self.ref))

    def test_warning_only_when_hidden(self):
        data = dict(expectations=["Uses the specified package, type, function."],
                    must_not=["Changes behavior as defined in the prompt."], trap="")
        self.assertEqual(blind_rubric_warnings(data, False), [])
        self.assertEqual(blind_rubric_warnings(data, True), ["E1", "N1"])
        data.update(constraints=["No tools"], expectations=["Uses package sample."])
        self.assertEqual(blind_rubric_warnings(data, False), ["N1"])


if __name__ == "__main__":
    unittest.main()
