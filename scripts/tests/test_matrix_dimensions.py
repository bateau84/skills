import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval_cases import load_response_matrix_packet
from eval_applicability import compile_dimensions, project


class Dimensions(unittest.TestCase):
    def test_policy(self):
        d = dict(name="delay", mode="conditional", condition="deadline", rule="compare delivery")
        for bad in ([d], [dict(d, applies=1)], [dict(d, applies=True)] * 2, [], [dict(d, mode="unknown")]):
            with self.assertRaises(ValueError):
                compile_dimensions(bad)

    def test_projection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "skills/demo/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.touch()
            packet = root / "case.json"
            row = dict(id="C", name="choice", prompt="decide", expectations=["choose"],
                       negative_expectations=["invent"], trap="trap",
                       source=dict(path="case", revision="a"*40, case="C"),
                       evaluation=dict(mode="response", purpose="contrast",
                                       criterion_types=dict(E1="outcome", N1="outcome", T1="outcome")))
            doc = dict(schema="idea/response-matrix-packet/v1", mode="response", skill="demo", cases=[row])
            packet.write_text(json.dumps(doc))
            self.assertNotIn("dimensions", load_response_matrix_packet(root, packet)[0].evaluation)
            row["dimensions"] = [dict(name="style", rule="clear", mode="observational"),
                                 dict(name="owner", rule="name owner", mode="required"),
                                 dict(name="delay", rule="explain", mode="conditional",
                                      condition="deadline", applies=False)]
            packet.write_text(json.dumps(doc))
            with self.assertRaises(ValueError):
                load_response_matrix_packet(root, packet)
            doc["schema"] = "idea/response-matrix-packet/v2"
            for applies in (False, True):
                row["dimensions"][2]["applies"] = applies
                packet.write_text(json.dumps(doc))
                data = load_response_matrix_packet(root, packet)[0].data()
                raw = dict(passed=False, summary="missing observations", trap_observed=False,
                           violations=[dict(id="N1", violated=False)], expectations=[
                               dict(id=f"E{i}", met=i<=2, evidence="e") for i in range(1,5)])
                result = project(dict(grade=raw), data)
                self.assertEqual(result["grade"]["passed"], not applies)
                self.assertEqual(result["score"], 4/5 if applies else 1)
                self.assertEqual(result["scores"]["outcome"]["total"], 4+int(applies))
                self.assertEqual(len(result["dimensions"]), 3)
                self.assertFalse(raw["passed"])
                for item, flag in ((raw, "trap_observed"), (raw["violations"][0], "violated"),
                                   (raw["expectations"][1], "met")):
                    item[flag] = not item[flag]
                    self.assertFalse(project(dict(grade=raw), data)["grade"]["passed"])
                    item[flag] = not item[flag]
