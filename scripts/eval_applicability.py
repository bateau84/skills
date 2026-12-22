"""Predeclared dimension policy for v2 response matrix packets."""
import re

from eval_profile import behavior_score
from eval_quality import score_axes


def compile_dimensions(raw):
    if not isinstance(raw, list) or not raw:
        raise ValueError("expected assessment dimensions")
    seen = set()
    result = []
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError("expected dimension object")
        mode = item.get("mode")
        fields = {"name", "mode", "rule"}
        if mode == "conditional":
            fields.update(("condition", "applies"))
            if type(item.get("applies")) is not bool:
                raise ValueError("conditional applicability must be resolved before execution")
        if (mode not in ("required", "observational", "conditional") or set(item) != fields
                or any(not isinstance(item[k], str) or not item[k].strip() for k in fields - {"applies"})
                or not re.fullmatch("[a-z][a-z0-9-]{0,39}", item["name"]) or item["name"] in seen):
            raise ValueError("invalid or duplicate assessment dimension")
        seen.add(item["name"])
        result.append(dict(item, counted=mode == "required" or item.get("applies", False)))
    # Keep the scored judgment IDs contiguous after separating diagnostic observations.
    return sorted(result, key=lambda d: not d["counted"])


def extend_case(case, raw):
    from dataclasses import replace
    dimensions = compile_dimensions(raw)
    rules = list(case.expectations)
    types = dict(case.evaluation["criterion_types"])
    for d in dimensions:
        rules.append(d["rule"])
        d["id"] = f"E{len(rules)}"
        types[d["id"]] = "outcome"
    return replace(case, expectations=tuple(rules), evaluation=dict(
        case.evaluation, dimensions=dimensions, criterion_types=types))


def project(data, rubric):
    """The judge graded every rule. Only the host knows which findings count."""
    policy = rubric["evaluation"]["dimensions"]
    raw = data["grade"]
    items = {x["id"]: x for x in raw["expectations"]}
    findings = [dict(d, **items[d["id"]]) for d in policy]
    excluded = {d["id"] for d in policy if not d["counted"]}
    kept = [x for x in raw["expectations"] if x["id"] not in excluded]
    passed = (all(x["met"] for x in kept) and not any(x["violated"] for x in raw["violations"])
              and not raw["trap_observed"])
    summary = raw["summary"]
    if passed != raw["passed"]:
        summary = "All scored requirements were met. The judge also identified gaps in unscored observations."
    grade = dict(raw, expectations=kept, passed=passed, summary=summary)
    return dict(data, grade=grade, dimensions=findings, raw_grade=raw,
                score=behavior_score(grade, bool(rubric["trap"])), scores=score_axes(grade, rubric))
