"""Independent policy projection of recorded criterion findings. Never mutates grades."""
from collections import Counter
import json

from eval_profile import parse_grade

DIMENSIONS = ("correctness", "completeness", "professional-judgment",
              "collaboration", "communication", "economy")
SIGNIFICANCE = ("essential", "developmental", "observational")


def criteria(data):
    rules = {f"E{i}": value for i, value in enumerate(data["expectations"], 1)}
    rules.update({f"N{i}": value for i, value in enumerate(data["must_not"], 1)})
    if data["trap"]:
        rules["T1"] = data["trap"]
    return rules


def findings(data, grade, policy, classification):
    rules = criteria(data)
    if set(policy) != set(rules):
        raise ValueError("policy must cover every positive, negative and trap criterion exactly once")
    evidence = {}
    if classification in ("pass", "fail"):
        parsed = parse_grade(json.dumps(grade), data)
        if parsed["passed"] != (classification == "pass"):
            raise ValueError("classification disagrees with grade")
        for rule in parsed["expectations"]:
            evidence[rule["id"]] = (rule["met"], rule["evidence"])
        for rule in parsed["violations"]:
            evidence[rule["id"]] = (not rule["violated"], rule["evidence"])
        if data["trap"]:
            evidence["T1"] = (not parsed["trap_observed"], parsed["trap_evidence"])
    elif classification != "non-evidence" or grade is not None:
        raise ValueError("invalid missing verdict")
    rows = []
    for key, text in rules.items():
        entry = policy[key]
        if (not isinstance(entry, dict) or set(entry) != {"dimension", "significance"}
                or entry["dimension"] not in DIMENSIONS or entry["significance"] not in SIGNIFICANCE):
            raise ValueError("invalid criterion policy")
        met, reason = evidence.get(key, (None, None))
        rows.append(dict(entry, id=key, rule=text, met=met, evidence=reason))
    return rows


def project(rows):
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate criterion")
    essential = [r["met"] for r in rows if r["significance"] == "essential"]
    status = ("incomplete" if not essential or None in essential else
              "unmet" if False in essential else "met")
    dimensions = {}
    for dimension in DIMENSIONS:
        items = [r for r in rows if r["dimension"] == dimension]
        dimensions[dimension] = {}
        for level in SIGNIFICANCE:
            counts = Counter(r["met"] for r in items if r["significance"] == level)
            dimensions[dimension][level] = {"met": counts[True], "unmet": counts[False], "unknown": counts[None]}
    return {"essential_outcome": status, "dimensions": dimensions}
