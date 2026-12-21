"""Review archives contain only the reports and exported answers."""
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from package_handoff import FOLLOWUP_TASKS, TASKS, package

SCRIPT = Path(__file__).resolve().parents[1] / "architect_handoff.sh"


class HandoffArchiveTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name) / "handoff"
        self.root.mkdir()
        (self.root / "originals").mkdir()
        self.archive = self.root.with_suffix(".tar.gz")
        entry = {"label": "AST#1", "answer": "verbatim answer",
                 "sha256": hashlib.sha256(b"verbatim answer").hexdigest()}
        self.answers = {
            "schema": "idea/original-answers/v1", "producer_run": "producer",
            "producer_manifest": "producer-manifest", "producer": [entry],
            "readers": {},
        }
        for task in TASKS:
            self.answers["readers"][task] = {
                "run": task + "-run", "manifest": task + "-manifest",
                "packet": task + "-packet", "answers": [entry,
                    {"label": "missing", "answer": None, "sha256": None}],
            }
            report = self.root / (task + "-report-0123456789ab")
            report.mkdir()
            body = b"# Recorded observations\n\nFAIL\n"
            (report / "results.md").write_bytes(body)
            (report / "provenance.json").write_text(json.dumps({
                "schema": "portable-skills/downstream-reader-report/v1",
                "dimension": "actionability" if task == "three-way" else "specification",
                "producer_run": "producer", "producer_manifest_sha256": "producer-manifest",
                "reader_run": task + "-run", "reader_manifest_sha256": task + "-manifest",
                "reader_packet_sha256": task + "-packet",
                "report_sha256": hashlib.sha256(body).hexdigest(),
            }))
            (report / "raw.log").write_text("not for sharing")
        self.originals = self.root / "originals" / "answers.json"
        self.originals.write_text(json.dumps(self.answers))
        (self.root / "auth.json").write_text("not for sharing")

    def test_complete_archive_is_private_and_allowlisted(self):
        self.assertEqual(package(self.root), self.archive)
        self.assertEqual(self.archive.stat().st_mode & 0o777, 0o600)
        with tarfile.open(self.archive, "r:gz") as archive:
            expected = {"README.md", "originals/answers.json"} | {
                f"{task}/{name}" for task in TASKS for name in ("results.md", "provenance.json")}
            self.assertEqual(set(archive.getnames()), expected)
            for member in archive.getmembers():
                self.assertTrue(member.isfile())
                self.assertEqual(member.mode, 0o600)
            self.assertEqual(archive.extractfile("originals/answers.json").read(), self.originals.read_bytes())
            for task in TASKS:
                for name in ("results.md", "provenance.json"):
                    self.assertEqual(archive.extractfile(f"{task}/{name}").read(),
                                     (self.root / (task + "-report-0123456789ab") / name).read_bytes())
        # Existing archive is never overwritten.
        before = self.archive.read_bytes()
        with self.assertRaises(FileExistsError):
            package(self.root)
        self.assertEqual(self.archive.read_bytes(), before)

    def test_followup_archive_links_interviews_and_independent_stages(self):
        # Retain the same producer and transform the fixture into the seven
        # separately bound follow-up reports.
        import shutil
        source = self.root / "neutral-report-0123456789ab"
        sources = {}
        for task in FOLLOWUP_TASKS:
            report = self.root / (task + "-report-0123456789ab")
            shutil.copytree(source, report)
            meta = json.loads((report / "provenance.json").read_text())
            entry = dict(self.answers["readers"]["neutral"], run=task, manifest=task + "-manifest",
                         packet=task + "-packet")
            sources[task] = entry
            meta.update(reader_run=task, reader_manifest_sha256=entry["manifest"],
                        reader_packet_sha256=entry["packet"],
                        dimension="actionability" if task.startswith("test-") else "specification")
            (report / "provenance.json").write_text(json.dumps(meta))
        self.answers["readers"] = sources
        self.originals.write_text(json.dumps(self.answers))
        qualifications = {}
        for level in ("personal", "organization"):
            folder = self.root / ("qual-" + level + "-report-123")
            folder.mkdir()
            result = b"Recorded interview"
            raw = json.dumps({"schema": "idea/qualification-answers/v1",
                              "source_run": level, "manifest_sha256": level + "-manifest"}).encode()
            (folder / "results.md").write_bytes(result)
            (folder / "answers.json").write_bytes(raw)
            (folder / "provenance.json").write_text(json.dumps({
                "schema": "portable-skills/qualification-report/v1",
                "source_run": level, "manifest_sha256": level + "-manifest",
                "packet_sha256": level + "-packet", "report_sha256": hashlib.sha256(result).hexdigest(),
                "answers_sha256": hashlib.sha256(raw).hexdigest()}))
            qualifications[level] = {"run": level, "manifest": level + "-manifest", "packet": level + "-packet"}
        # Original responses and qualification reports must be shareable even
        # before the independent assessment exists or if its provider fails.
        evidence = package(self.root, followup=True, evidence_only=True)
        self.assertEqual(evidence.name, "handoff-evidence.tar.gz")
        with tarfile.open(evidence) as archive:
            self.assertEqual(len(archive.getnames()), 22)
            self.assertIn("originals/answers.json", archive.getnames())
            self.assertIn("qualification/personal/answers.json", archive.getnames())
            self.assertFalse(any(n.startswith("assessment/") for n in archive.getnames()))
            self.assertIn("No independent assessment", archive.extractfile("README.md").read().decode())
            self.assertNotIn("auth.json", archive.getnames())
        # A separate finalization directory can be used without touching the
        # completed pilot or its existing export.
        new = self.root.parent / "finalizing"
        new.mkdir()
        export = new / "originals"
        shutil.copytree(self.root / "originals", export)
        separate = package(self.root, followup=True, evidence_only=True, originals_dir=export,
                           destination=new / "evidence.tar.gz")
        self.assertTrue(separate.is_file())
        assessment = new / "assessment"
        assessment.mkdir()
        body = b"Advisory result"
        (assessment / "results.md").write_bytes(body)
        stages = {}
        for stage in ("discovery", "effectiveness", "conformance", "adjudication"):
            raw = stage.encode()
            (assessment / (stage + ".txt")).write_bytes(raw)
            stages[stage] = hashlib.sha256(raw).hexdigest()
        (assessment / "provenance.json").write_text(json.dumps({
            "schema": "idea/independent-assessment/v1", "run": "producer",
            "manifest": "producer-manifest", "complete": True, "stage_sha256": stages,
            "report_sha256": hashlib.sha256(body).hexdigest(), "qualifications": qualifications,
            "readers": {name: {k: v[k] for k in ("run", "manifest", "packet")} for name, v in sources.items()}}))
        self.assertEqual(package(self.root, followup=True, originals_dir=export, assessment_dir=assessment), self.archive)
        with tarfile.open(self.archive) as archive:
            self.assertEqual(len(archive.getnames()), 28)
            self.assertIn("qualification/personal/answers.json", archive.getnames())
            self.assertIn("assessment/adjudication.txt", archive.getnames())
            self.assertNotIn("auth.json", archive.getnames())
        self.archive.unlink()
        (assessment / "adjudication.txt").write_text("tampered")
        with self.assertRaisesRegex(ValueError, "Assessment text hash mismatch"):
            package(self.root, followup=True, originals_dir=export, assessment_dir=assessment)
        self.assertFalse(self.archive.exists())

    def test_finalize_packages_before_assessment_even_when_plan_fails(self):
        script = SCRIPT.with_name("specifier_finalize.sh")
        bin_dir = self.root.parent / "final-bin"
        bin_dir.mkdir()
        log = self.root.parent / "final-calls"
        stub = bin_dir / "uv"
        stub.write_text("""#!/bin/bash
printf '%s\\n' "$*" >> "$CALL_LOG"
case "$*" in
  *--assessment-focus*) exit 2 ;;
esac
exit 0
""")
        stub.chmod(0o700)
        env = dict(os.environ, PATH=str(bin_dir) + os.pathsep + os.environ["PATH"], CALL_LOG=str(log))
        completed = subprocess.run(["bash", str(script), str(self.root), str(self.root)],
                                   env=env, capture_output=True, text=True)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        text = log.read_text()
        self.assertEqual(text.count("--check-stage"), 9)
        self.assertIn("--assessment-export", text)
        self.assertIn("--evidence-only", text)
        self.assertNotIn("--assessment-focus", text)
        self.assertNotIn("--report-model", text)
        log.unlink()
        failed = subprocess.run(["bash", str(script), str(self.root), str(self.root), "--live"],
                                env=env, capture_output=True, text=True)
        self.assertEqual(failed.returncode, 2)
        text = log.read_text()
        self.assertLess(text.index("--evidence-only"), text.index("--assessment-focus"))
        self.assertNotIn("--report-model", text)

    def test_corrupt_report_refused(self):
        (self.root / "neutral-report-0123456789ab" / "results.md").write_text("changed")
        with self.assertRaisesRegex(ValueError, "report_sha256"):
            package(self.root)
        self.assertFalse(self.archive.exists())

    def test_wrong_run_refused(self):
        self.answers["readers"]["specifier"]["run"] = "different run"
        self.originals.write_text(json.dumps(self.answers))
        with self.assertRaisesRegex(ValueError, "reader_run"):
            package(self.root)
        self.assertFalse(self.archive.exists())

    def test_corrupt_answer_refused(self):
        self.answers["producer"][0]["answer"] = "changed"
        self.originals.write_text(json.dumps(self.answers))
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            package(self.root)
        self.assertFalse(self.archive.exists())

    def test_missing_or_ambiguous_report_refused(self):
        report = self.root / "specifier-report-0123456789ab"
        moved = self.root / "moved"
        report.rename(moved)
        with self.assertRaisesRegex(ValueError, "found 0"):
            package(self.root)
        moved.rename(report)
        (self.root / "specifier-report-duplicate").mkdir()
        with self.assertRaisesRegex(ValueError, "found 2"):
            package(self.root)
        self.assertFalse(self.archive.exists())

    def test_symlink_refused(self):
        report = self.root / "three-way-report-0123456789ab" / "results.md"
        report.unlink()
        report.symlink_to(self.root / "auth.json")
        with self.assertRaisesRegex(ValueError, "regular file"):
            package(self.root)
        self.assertFalse(self.archive.exists())

    def test_live_helper_packages_even_with_failed_verdict(self):
        # Stub uv: plans succeed, live readers report behavioral failures,
        # export succeeds, and packaging executes as a separate final step.
        bin_dir = self.root.parent / "bin"
        bin_dir.mkdir()
        log = self.root.parent / "calls"
        uv = bin_dir / "uv"
        uv.write_text("""#!/bin/bash
printf '%s\\n' "$*" >> "$CALL_LOG"
case "$*" in
  *--assessment-export*) exit 0 ;;
  *--artifact-dir*) exit 1 ;;
  *) exit 0 ;;
esac
""")
        uv.chmod(0o700)
        env = dict(os.environ, PATH=str(bin_dir) + os.pathsep + os.environ["PATH"],
                   CALL_LOG=str(log), IMAGE="fake", TARGET_MODEL="fake", JUDGE_MODEL="fake")
        planned = subprocess.run(["bash", SCRIPT, self.root], env=env, capture_output=True, text=True)
        self.assertEqual(planned.returncode, 0, planned.stderr)
        self.assertNotIn("package_handoff.py", log.read_text())
        log.unlink()
        live = subprocess.run(["bash", SCRIPT, self.root, "--live"], env=env, capture_output=True, text=True)
        self.assertEqual(live.returncode, 1, live.stderr)
        calls = log.read_text().splitlines()
        self.assertEqual(sum("--artifact-dir" in x for x in calls), 3)
        self.assertIn("--assessment-export", calls[-2])
        self.assertIn("package_handoff.py", calls[-1])
