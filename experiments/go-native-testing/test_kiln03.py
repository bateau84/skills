from collections import Counter
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kiln03 as k


class SkillEconomy(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "packets"
        self.skill = Path(temp.name) / "SKILL.md"
        self.skill.write_text("---\nauthor: Anonymous\n---\n> Adapted from `user/repo`. "
                              "Pair with test-driven-development.\nSee [source](https://example.org).")
        self.rows = list(k.schedule())

    def test_balanced_matches_and_blind_inputs(self):
        k.prepare(self.root, self.skill)
        self.assertEqual(json.loads((self.root / "plan.json").read_text()), self.rows)
        self.assertEqual(len({row["id"] for row in self.rows}), 72)
        self.assertEqual({(r["attempts"], r["checks"]) for r in self.rows}, {(16, 5)})
        for i in range(0, 36, 3):
            trio = self.rows[i:i+3]
            roots = [self.root / r["id"] for r in trio]
            self.assertEqual({r["guidance"] for r in trio}, {"none", "short", "current"})
            self.assertEqual([r["guidance"] for r in reversed(trio)],
                             [r["guidance"] for r in self.rows[36+i:39+i]])
            for filename in ("brief.md", "repo/logic.go", "repo/go.mod"):
                self.assertEqual(len({(p / filename).read_bytes() for p in roots}), 1)
            for row, packet in zip(trio, roots):
                self.assertEqual({p.name for p in (packet / "repo").iterdir()}, {"logic.go", "go.mod"})
                body = (packet / "guidance.md").read_text()
                self.assertEqual(body, {"short": k.SHORT, "none": "",
                                       "current": "> Pair with test-driven-development.\nSee source."}
                                 [row["guidance"]])
                self.assertNotIn(row["id"], (packet / "brief.md").read_text() + body)
        self.assertEqual(sorted(Counter(r["guidance"] for r in self.rows[:36:3]).values()), [4]*3)
        with self.assertRaises(FileExistsError):
            k.prepare(self.root, self.skill)

    def test_unsafe_guidance(self):
        for skill in ("No header", "---\nkey: 1\n---\nhttps://example.org"):
            self.skill.write_text(skill)
            with self.assertRaises(ValueError):
                k.prepare(self.root, self.skill)
            self.assertFalse(self.root.exists())

    def test_controls_and_variant_sources(self):
        for name, task in k.TASKS.items():
            sources = task.sources()
            self.assertEqual(len(set(sources.values())), 4)
            self.assertIn(b"func TestOracle", task.tests())
            for row in self.rows:
                if row["task"] == name:
                    self.assertEqual(k.source(row), sources[
                        "public" if row["variant"] == "clean" else next(iter(task.faults))])

    def test_write_boundaries(self):
        k.prepare(self.root, self.skill)
        for scope in ("test", "repair"):
            row = next(r for r in self.rows if r["variant"] == "fault" and r["scope"] == scope)
            repo = self.root / row["id"] / "repo"
            (repo / "logic_test.go").write_bytes(b"sample")
            self.assertEqual(k.answer(row, repo), (k.source(row), b"sample"))
            (repo / "logic.go").write_bytes(k.TASKS[row["task"]].sources()["public"])
            if scope == "test":
                with self.assertRaises(ValueError):
                    k.answer(row, repo)
            else:
                self.assertTrue(k.answer(row, repo)[0])
            (repo / "go.mod").write_bytes(b"module other")
            with self.assertRaises(ValueError):
                k.answer(row, repo)

    @patch.object(k.study, "run_go")
    def test_hidden_suite_separated_from_repair_and_report(self, run):
        row = next(r for r in self.rows if r["scope"] == "repair" and r["task"] == "dial")
        states = ["passed", "passed", "failed", "passed", "failed", "passed"]
        run.side_effect = [{"status": state} for state in states]
        result = k.score("image", row, b"repair", b"suite")
        self.assertEqual(result["outcome"], "missed")
        self.assertEqual(result["faults"], {"stationary": "detected", "multi_turn": "missed"})
        self.assertEqual(result["product"]["status"], "failed")
        self.assertEqual(result["own_tests"]["status"], "passed")
        self.assertEqual(result["handback"], "requires-blind-reading")
        self.assertEqual(run.call_args_list[-2].args, ("image", b"repair", k.TASKS["dial"].tests()))

    @patch.object(k.study, "run_go")
    def test_invalid_suite_cannot_earn_detections(self, run):
        run.side_effect = [{"status": state} for state in ["passed", "failed", "failed", "failed"]]
        result = k.score("image", self.rows[0], b"logic", b"suite")
        self.assertEqual(result["outcome"], "invalid-suite")
        self.assertEqual(set(result["faults"].values()), {"unscored"})
        self.assertNotIn("product", result)


if __name__ == "__main__":
    unittest.main()
