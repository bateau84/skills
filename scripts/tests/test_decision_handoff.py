import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval_downstream_reader import load_packet, reader_prompt
from decision_handoff_report import summarize


class DecisionHandoff(unittest.TestCase):
    def test_controls_and_join(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = Path("evaluations/architect-handoff")
            shutil.copytree(Path(__file__).resolve().parents[2] / folder, root / folder)
            for case in ("ordinary", "release"):
                packet = load_packet(root / folder / (case + ".json"))
                incomplete = packet["reference"].replace(packet["omission"], "")
                self.assertNotIn(packet["omission"], reader_prompt(packet, incomplete))
                self.assertNotIn("precedence", incomplete)
            for reader in ("neutral", "existing", "revised"):
                path = root / f"current-release-{reader}-report-test"
                path.mkdir()
                meta = dict(input="generated", treatment="S", source_iteration=3, document_sha256="identical")
                row = dict(metadata=meta, reader=None)
                report = path / "provenance.json"
                report.write_text(json.dumps(dict(records=[row])))
            summarize(root)
            self.assertIn("S#3 | No verdict | No verdict | No verdict", (root / "comparison.md").read_text())
            self.assertIn("cannot establish requirements", (root / "comparison.md").read_text())
            meta["document_sha256"] = "different"
            report.write_text(json.dumps(dict(records=[row])))
            with self.assertRaises(ValueError):
                summarize(root)
