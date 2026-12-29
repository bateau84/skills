"""Offline checks of the reduced Go registration and masked packets."""
from collections import Counter
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reduced as r


class Registration(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "packets"
        self.current = Path(os.environ.get("REDUCED_CURRENT", r.CURRENT))

    def test_complete_balanced_replay(self):
        arms = {"none", "current", "short", "current_plus"}
        rows = list(r.schedule("0" * 64))
        self.assertEqual(rows, list(r.schedule("0" * 64)))
        ids = {row["id"] for row in rows}
        self.assertEqual(len(ids), 24)
        self.assertTrue(ids.isdisjoint(row["id"] for row in r.schedule("1" * 64)))
        self.assertTrue(ids.isdisjoint(row["id"] for row in r.k.schedule()))
        self.assertEqual({(x["scope"], x["attempts"], x["checks"]) for x in rows},
                         {("test", 16, 5)})
        self.assertEqual(Counter(x["variant"] for x in rows), {"clean": 12, "fault": 12})
        self.assertEqual({(x["variant"], x["task"], x["guidance"]) for x in rows},
                         {(v, n, a) for v in ("fault", "clean")
                          for n in ("dial", "beacon", "stock") for a in arms})
        for i in range(0, 24, 4):
            quartet = rows[i:i+4]
            self.assertEqual(len({(x["task"], x["variant"]) for x in quartet}), 1)
            self.assertEqual({x["guidance"] for x in quartet}, arms)
        for offset in range(4):
            slot = rows[offset::4]
            self.assertEqual(sorted(Counter(x["guidance"] for x in slot).values()), [1, 1, 2, 2])
            self.assertEqual(len({(x["variant"], x["guidance"]) for x in slot}), 6)

    @patch("subprocess.Popen", side_effect=AssertionError("unexpected process"))
    @patch("socket.socket", side_effect=AssertionError("unexpected network"))
    def test_frozen_packets_and_receipt(self, *_):
        receipt = r.prepare(self.root, self.current)
        self.assertEqual(receipt, r.verify(self.root))
        sums = (self.root / "SHA256SUMS").read_bytes()
        self.assertEqual(receipt, r.k.digest(sums))
        self.assertEqual(len(sums.splitlines()), 98)
        self.assertEqual(self.root.stat().st_mode & 0o077, 0)
        reg = json.loads((self.root / "registration.json").read_bytes())
        self.assertEqual((reg["sessions"], reg["max_attempts"], reg["max_public_checks"]),
                         (24, 384, 120))
        rows = json.loads((self.root / "plan.json").read_bytes())
        self.assertEqual(rows, list(r.schedule(reg["seed"])))
        current = r.k.current(self.current).encode()
        self.assertEqual(reg["guidance_sha256"]["current_plus"],
                         "288011a428c0cc915a9bd5beade0ea89e58d2c73fcd6616658e0600a5a16181e")
        bodies = {"current": current, "short": r.k.SHORT.encode(), "none": b"",
                  "current_plus": current + b"\n" + r.ADDITION.encode() + b"\n"}
        for row in rows:
            packet = self.root / row["id"]
            repo = packet / "repo"
            self.assertEqual({p.name for p in repo.iterdir()}, {"logic.go", "go.mod"})
            self.assertEqual((repo / "logic.go").read_bytes(), r.k.source(row))
            self.assertEqual((repo / "go.mod").read_bytes(), r.k.study.MODULE)
            self.assertEqual((packet / "guidance.md").read_bytes(), bodies[row["guidance"]])
            self.assertEqual((packet / "brief.md").read_text(), r.k.BRIEF.format(
                scope=r.k.SCOPES["test"], contract=r.k.TASKS[row["task"]].contract))
        with self.assertRaises(FileExistsError):
            r.prepare(self.root, self.current)
        self.assertEqual(receipt, r.verify(self.root))

    def test_refuse_mutated_baseline_or_packets(self):
        wrong = self.root.parent / "changed.md"
        wrong.write_bytes(self.current.read_bytes() + b"\n")
        with self.assertRaises(ValueError):
            r.prepare(self.root, wrong)
        self.assertFalse(self.root.exists())
        r.prepare(self.root, self.current)
        for file in ("registration.json", "plan.json", "SHA256SUMS", "*/brief.md",
                     "*/guidance.md", "*/repo/logic.go"):
            path = next(self.root.glob(file))
            original = path.read_bytes()
            path.write_bytes(original + b"\n")
            with self.assertRaises(ValueError):
                r.verify(self.root)
            path.write_bytes(original)
        extra = self.root / "extra"
        extra.mkdir()
        with self.assertRaises(ValueError):
            r.verify(self.root)
        extra.rmdir()
        extra.symlink_to("plan.json")
        with self.assertRaises(ValueError):
            r.verify(self.root)


if __name__ == "__main__":
    unittest.main()
