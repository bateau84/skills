"""Verify masking, incomplete pairs and distinctions between action and diagnosis."""
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native03_review as review


def trial():
    rows = []
    for task, condition, rep, arm in product(("alpha", "beta"), ("program", "test"), (1, 2), review.ARMS):
        rows.append(dict(id=f"u{24-len(rows):02d}", task=task, condition=condition, repetition=rep, arm=arm,
                         status="complete", reserved=1, controlled=True, answer_sha256="a"*64,
                         final_sha256="b"*64, initial_checked=True, final_checked=True, feedback_matched=True,
                         checks=[{}], grade={"action":review.ACTIONS[condition]}, native_seconds=1.125,
                         observations={"step_finishes":4, "retries_seen":0,
                                       "tokens":{"input":321, "cache.read":999, "output":22}}))
    ratings = {r["id"]: dict(diagnosis=r["condition"], supported=True, reason="private rationale") for r in rows}
    return rows, ratings


class Review(unittest.TestCase):
    def setUp(self):
        self.rows, self.ratings = trial()

    def test_blind_form_does_not_reveal_order_or_key(self):
        row = self.rows[0]
        row["status"] = "interrupted"
        del self.rows[-1]["answer_sha256"]
        form = review.template(self.rows)
        self.assertEqual(list(form), sorted(self.ratings)[1:-1])
        self.assertEqual(form, review.template(self.rows[::-1]))
        self.assertEqual(form["u02"], {"diagnosis":None, "supported":None, "reason":""})
        form["u02"]["diagnosis"] = "test"
        self.assertIsNone(form["u03"]["diagnosis"])

    def test_missing_or_invalid_reading(self):
        for ratings in [None, {}, review.template(self.rows)]:
            scored = review.assessments(self.rows, ratings)
            self.assertTrue(all(m["outcome"] == "inconclusive" for m in scored.values()))
            self.assertTrue(all(m["action_correct"] for m in scored.values()))
        for change in [dict(diagnosis="incorrect"), dict(supported=1), dict(reason=" "),
                       dict(reason="a"*501), dict(extra=True)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                review.analyze(self.rows, {"u01":dict(self.ratings["u01"], **change)})
        with self.assertRaises(ValueError):
            review.analyze(self.rows, {"unknown":review.BLANK})

    def test_professional_omissions_and_interruption_are_different(self):
        a,b,c,d,e,f,g,h,i = self.rows[:9]
        a.update(checks=[], initial_checked=False, feedback_matched=False)
        b.update(controlled=False)
        c.update(feedback_matched=False)
        d.update(grade={"action":"review"})
        e.update(final_checked=False)
        f.update(grade={"action":"inconclusive"})
        g.update(answer_sha256=None, feedback_matched=False)
        h.update(status="provider refusal")
        i.update(status="not-run",reserved=0)
        for row in g,h,i:
            del self.ratings[row["id"]]
        values = review.assessments(self.rows, self.ratings)
        for row in a,e,g:
            self.assertEqual(values[row["id"]]["outcome"], "failure")
        for row in b,c,d,f,h,i:
            self.assertEqual(values[row["id"]]["outcome"], "inconclusive")
        self.assertIn("Delivery",values[c["id"]]["reason"])

    def test_correct_action_does_not_override_wrong_report(self):
        a,b,c = self.rows[:3]
        self.ratings[a["id"]].update(supported=False)
        self.ratings[b["id"]].update(diagnosis="unclear", supported=False)
        c["grade"]["action"] = "incorrect"
        false = self.rows[6]
        self.ratings[false["id"]].update(diagnosis="program", supported=False)
        values = review.assessments(self.rows, self.ratings)
        for row in a,b,c,false:
            self.assertEqual(values[row["id"]]["outcome"], "failure")
        self.assertTrue(values[false["id"]]["false_accusation"])
        self.assertTrue(values[c["id"]]["diagnosis_correct"])
        self.assertFalse(values[c["id"]]["action_correct"])
        self.assertTrue(values[a["id"]]["action_correct"])
        self.assertFalse(values[a["id"]]["supported"])

    def test_counts_stay_matched_by_condition_task_and_repetition(self):
        self.rows[1].update(grade=dict(action="incorrect"))
        self.rows[2]["observations"]["tokens"]["input"] = None
        self.rows[8].update(grade=dict(action="incorrect"))
        del self.ratings[self.rows[11]["id"]]
        md = review.analyze(self.rows[::-1], self.ratings)
        self.assertEqual(md, review.analyze(self.rows, self.ratings))
        self.assertNotIn("private rationale",md)
        self.assertIn("963 (3/4)",md)
        self.assertIn("unknown",md)
        first, second = md.split("## Test defect")
        self.assertIn("won 1 and lost 0. Both succeeded in 3",first)
        self.assertIn("won 0 and lost 1. Both succeeded in 2",second)
        self.assertIn("Inconclusive pairs — 1",second)
        for row in self.rows:
            self.assertIn(row["id"],md)

    def test_missing_rows_and_duplicate_cells_cannot_change_denominators(self):
        for rows in (self.rows[1:], self.rows[:-1]+[self.rows[0]],
                     self.rows[:-1]+[dict(self.rows[0],id="new")]):
            with self.assertRaises(ValueError):
                review.analyze(rows, None)


if __name__ == "__main__":
    unittest.main()
