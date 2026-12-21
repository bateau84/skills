"""Stage gating and failure-archive orchestration without provider calls."""
import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pilot_diagnostics as diagnostics

SCRIPT = Path(__file__).resolve().parents[1] / "specifier_pilot.sh"


class PilotGateTests(unittest.TestCase):
    def test_gate_allows_only_behavioral_evidence(self):
        def summary(statuses):
            return {"counts": {s: statuses.count(s) for s in set(statuses)},
                    "cells": [{"classification": s, "target": [], "judge": [],
                               "judge_contract_failure": None} for s in statuses]}
        for statuses, expected in ((["pass", "fail"], 0), (["pass", "non-evidence"], 2),
                                   (["non-evidence"], 2), ([], 2)):
            with patch.object(diagnostics, "stage_diagnostics", return_value=summary(statuses)), (
                    redirect_stdout(io.StringIO())), redirect_stderr(io.StringIO()):
                self.assertEqual(diagnostics.check_stage(None, Path("stage")), expected)

    def exercise(self, mode, gate):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "producer"
            source.mkdir()
            catalog = root / "catalog.json"
            catalog.write_text("{}")
            log = root / "calls"
            uv = root / "uv"
            uv.write_text("""#!/bin/bash
printf '%s\n' "$*" >> "$CALL_LOG"
case "$*" in
  *pilot_diagnostics.py*--check-stage*) exit "$GATE" ;;
  *pilot_diagnostics.py*) exit 0 ;;
  *run_evals.py*--artifact-dir*) exit 1 ;;
  *) exit 0 ;;
esac
""")
            uv.chmod(0o700)
            env = dict(os.environ, PATH=str(root) + os.pathsep + os.environ["PATH"],
                       CALL_LOG=str(log), GATE=str(gate), MODELS_CATALOG=str(catalog),
                       IMAGE="fake", TARGET_MODEL="fake", JUDGE_MODEL="fake")
            result = subprocess.run(["bash", SCRIPT, source, mode], env=env, capture_output=True, text=True)
            return result, log.read_text().splitlines()

    def test_full_pilot_stops_after_non_evidence_calibration(self):
        result, calls = self.exercise("--live", 2)
        self.assertEqual(result.returncode, 2, result.stderr)
        live = [c for c in calls if "--artifact-dir" in c]
        self.assertEqual(len(live), 1)
        self.assertIn("/spec-calibration", live[0])
        self.assertIn("--check-stage", calls[-2])
        self.assertIn("pilot_diagnostics.py", calls[-1])
        self.assertNotIn("--check-stage", calls[-1])

    def test_calibration_only_archives_behavioral_failures(self):
        result, calls = self.exercise("--calibrate", 0)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(sum("--artifact-dir" in c for c in calls), 1)
        self.assertIn("pilot_diagnostics.py", calls[-1])
        self.assertNotIn("--check-stage", calls[-1])
