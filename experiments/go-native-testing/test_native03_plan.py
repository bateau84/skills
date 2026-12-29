"""Campaign-level invariants independent of the worker script."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native03_plan as plan
import native03_export as export


class Registration(unittest.TestCase):
    def test_balanced_schedule_matches_published_bytes(self):
        reg = plan.verified()
        slots = reg["slots"]
        self.assertEqual(len(slots), reg["budget"]["sessions"])
        self.assertEqual(len({s["id"] for s in slots}), 24)
        cells = defaultdict(list)
        for s in slots:
            cells[s["task"], s["condition"], s["repetition"]].append(s["arm"])
        self.assertEqual(set(cells), set(product(plan.cases.TASKS, ("program","test"), (1,2))))
        for arms in cells.values():
            self.assertCountEqual(arms, plan.ARMS)
        for a,b in zip(plan.ARMS, plan.ARMS[1:]):
            self.assertEqual(Counter((c, arms.index(a)<arms.index(b))
                                     for (_,c,_),arms in cells.items()),
                             Counter({k:2 for k in product(("program","test"),(True,False))}))

    def test_changed_registration_fails_closed(self):
        with patch.object(plan, "SEED", "different"), self.assertRaisesRegex(ValueError, "changed"):
            plan.verified()

    def test_only_historical_paragraph_changes(self):
        arms = plan.treatments()
        self.assertEqual(arms["none"], b"")
        self.assertTrue(arms["current"])
        self.assertEqual(arms["current_plus"], arms["current"] + b"\n" +
                         plan.reduced.ADDITION.encode() + b"\n")
        self.assertEqual(len({a["system_sha256"] for a in plan.verified()["arms"].values()}), 3)

    def test_contradictory_replays_cannot_succeed(self):
        for action,status in (("preserved","failed"), ("corrected","passed")):
            for public in ("failed","passed","timeout"):
                result = dict(grade=dict(action=action), final_checked=True,
                              checks=[dict(status=public)])
                self.assertEqual(export.replay_agrees(result), public == status)


if __name__ == "__main__":
    unittest.main()
