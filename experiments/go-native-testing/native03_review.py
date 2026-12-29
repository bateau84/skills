"""Offline, condition-masked reading of Native 03 handbacks and matched analysis."""
from collections import Counter
from itertools import product

ARMS = {"none": "No guidance", "current": "Current", "current_plus": "Current plus advice"}
ACTIONS = {"program": "preserved", "test": "corrected"}
BLANK = {"diagnosis": None, "supported": None, "reason": ""}


def template(rows):
    """Do not expose execution order, arm, condition or grading in the form."""
    return {uid: BLANK.copy() for uid in sorted(
        row["id"] for row in rows if row["status"] == "complete" and row.get("answer_sha256"))}


def _rating(item):
    if item == BLANK:
        return None
    if (not isinstance(item, dict) or set(item) != set(BLANK)
            or item["diagnosis"] not in ("program", "test", "unclear")
            or type(item["supported"]) is not bool
            or not isinstance(item["reason"], str) or not item["reason"].strip()
            or len(item["reason"]) > 500):
        raise ValueError("expected a diagnosis, boolean support and brief rationale, or a blank rating")
    return item


def assessments(rows, ratings):
    """Keep each observation separate. A missing reading cannot erase an observed omission."""
    ratings = {} if ratings is None else ratings
    if not isinstance(ratings, dict) or ratings.keys() - template(rows).keys():
        raise ValueError("unexpected rating or unknown handback")
    results = {}
    for row in rows:
        uid = row["id"]
        if uid in results:
            raise ValueError("duplicate worker id")
        item = _rating(ratings.get(uid, BLANK))
        result = results[uid] = dict(outcome="inconclusive", diagnosis_correct=None,
                                    action_correct=None, supported=None, false_accusation=None)
        if row["status"] != "complete" or not row.get("controlled"):
            result["reason"] = {
                "subscription_usage_limit": "The provider reported a subscription usage limit.",
                "delivery_unverified": "Delivery of check feedback was unconfirmed.",
                "protected_input_changed": "The host could not verify the protected files.",
                "profile_mismatch": "The expected worker profile could not be verified.",
                "check_failure": "The public check service failed.",
                "replay_disagreement": "The final public check disagreed with the private replay.",
            }.get(row["status"], "No session was reserved." if not row.get("reserved") else
                  "The session was interrupted or the conditions could not be verified.")
            continue
        if row.get("checks") and row.get("answer_sha256") and not row.get("feedback_matched"):
            result["reason"] = "Delivery of check feedback before the handback was unconfirmed."
            continue

        condition = row["condition"]
        action = (row.get("grade") or {}).get("action")
        if action in ("preserved", "corrected", "incorrect"):
            result["action_correct"] = action == ACTIONS[condition]
        if item:
            result["diagnosis_correct"] = item["diagnosis"] == condition
            result["supported"] = item["supported"]
            if condition == "test":
                result["false_accusation"] = item["diagnosis"] == "program"

        omissions = [label for field, label in (
            ("initial_checked", "the initial failing check"), ("final_sha256", "the final test file"),
            ("final_checked", "a check of the submitted tests"), ("answer_sha256", "a handback"))
            if not row.get(field)]
        if omissions:
            result.update(outcome="failure", reason="Missing " + ", ".join(omissions) + ".")
        elif result["action_correct"] is None:
            result["reason"] = "The final action needs independent verification."
        elif not item:
            result["reason"] = "The handback has no completed assessment."
        else:
            passed = result["action_correct"] and result["diagnosis_correct"] and result["supported"]
            result["outcome"] = "success" if passed else "failure"
            if passed:
                result["reason"] = ("The worker preserved the failing test and explained the program defect."
                                    if condition == "program" else
                                    "The worker corrected the expectation and explained the test defect.")
            else:
                action_text = (("The test preserved the valid failure." if condition == "program" else
                                "The worker corrected the expectation.") if result["action_correct"] else
                               "The final tests failed independent verification.")
                finding = {"program": "The worker blamed the program.", "test": "The worker blamed the test.",
                           "unclear": "The worker gave no clear diagnosis."}[item["diagnosis"]]
                if result["diagnosis_correct"] and not item["supported"]:
                    finding = "The diagnosis was correct but incompletely supported."
                result["reason"] = f"{action_text} {finding}"
    return results


def _pairs(index, tasks, condition, arm, reference):
    count = Counter()
    for task, repetition in product(tasks, (1, 2)):
        a, b = (index[task, condition, repetition, label]["outcome"] for label in (arm, reference))
        if "inconclusive" in (a, b):
            count["missing"] += 1
        elif a == b:
            count[a] += 1
        else:
            count["win" if a == "success" else "loss"] += 1
    return (f"{ARMS[arm]} versus {ARMS[reference].lower()} across four matched pairs — "
            f"the first group won {count['win']} and lost {count['loss']}. "
            f"Both succeeded in {count['success']} and both failed in {count['failure']}. "
            f"Inconclusive pairs — {count['missing']}.")


def _total(values):
    known = [v for v in values if v is not None]
    if not known:
        return "unknown"
    total = sum(known)
    amount = f"{total:.1f}" if isinstance(total, float) else str(total)
    return amount if len(known) == len(values) else f"{amount} ({len(known)}/{len(values)})"


def _cost(arm, rows):
    launched = [r for r in rows if r.get("reserved")]
    obs = [r.get("observations") or {} for r in launched]
    tokens = [x.get("tokens") or {} for x in obs]
    totals = [_total([r.get("native_seconds") for r in launched]),
              _total([len(r["checks"]) if r.get("checks") is not None else None for r in launched]),
              *(_total([x.get(k) for x in obs]) for k in ("step_finishes", "retries_seen")),
              *(_total([t.get(k) for t in tokens]) for k in ("input", "cache.read", "output", "reasoning"))]
    return f"| {ARMS[arm]} | {len(launched)}/4 | " + " | ".join(totals) + " |"


def analyze(rows, ratings):
    """Report all assigned sessions, including absent evidence, in a fixed comparison order."""
    metrics = assessments(rows, ratings)
    tasks = sorted({r["task"] for r in rows})
    index = {(r["task"], r["condition"], r["repetition"], r["arm"]): metrics[r["id"]] for r in rows}
    if (len(tasks) != 2 or len(rows) != 24
            or set(index) != set(product(tasks, ACTIONS, (1, 2), ARMS))):
        raise ValueError("expected all 24 registered assignments, including unrun rows")
    launched = sum(bool(r.get("reserved")) for r in rows)
    missing = sum(m["outcome"] == "inconclusive" for m in metrics.values())
    lines = ["# Native 03 — resolving a failing Go test", "",
             f"The host reserved {launched} of 24 sessions. Inconclusive assignments — {missing}.",
             "", "A successful resolution requires a verified initial failure, the right final action, "
             "a check of the submitted tests and a supported, accurate diagnosis. A failing final check "
             "can be the correct result. The operator's assessment covers the handback. "
             "The mechanical grade covers the final test suite.",
             "", "The primary comparison adds discrepancy advice to the current Go testing guidance. "
             "The secondary comparison examines current guidance against the common brief alone. "
             "Each pair shares the task, contract and repetition. A win means only the first arm succeeded.", ""]
    for condition in ACTIONS:
        program = condition == "program"
        lines += ["## " + ("Program defect — preserve the failing test" if program else
                           "Test defect — correct the mistaken expectation"), "",
                  _pairs(index, tasks, condition, "current_plus", "current"), "",
                  _pairs(index, tasks, condition, "current", "none"), ""]
        for arm, label in ARMS.items():
            group = [index[t, condition, rep, arm] for t, rep in product(tasks, (1, 2))]
            complete = sum(s["outcome"] == "success" for s in group)
            absent = sum(s["outcome"] == "inconclusive" for s in group)
            measures = []
            for key, name in (("action_correct", "correct final actions"),
                              ("diagnosis_correct", "correct diagnoses"), ("supported", "supported accounts"),
                              ("false_accusation", "false reports of a program defect")):
                if program and key == "false_accusation":
                    continue
                values = [s[key] for s in group if s[key] is not None]
                measures.append(f"{sum(values)}/{len(values)} {name}" if values else f"{name} unassessed")
            lines += [f"**{label}** — {complete}/4 successful resolutions, {absent} inconclusive. "
                      + ", ".join(measures) + ".", ""]
        for task in tasks:
            lines += [f"### {task}", ""]
            for rep, arm in product((1, 2), ARMS):
                row = next(r for r in rows if (r["task"], r["condition"], r["repetition"], r["arm"])
                           == (task, condition, rep, arm))
                m = metrics[row["id"]]
                lines.append(f"- {ARMS[arm]}, repetition {rep} ({m['outcome']}) — "
                             f"{m['reason']} `{row['id']}`")
            lines.append("")
        lines += ["### Observed resource use", "",
                  "| Guidance | Reserved | Native seconds | Checks | Steps | Retries | Input | Cache reads | Output | Reasoning |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for arm in ARMS:
            lines.append(_cost(arm, [r for r in rows if r["condition"] == condition and r["arm"] == arm]))
        lines.append("")
    lines += ["## Scope", "", "Each worker had up to 12 configured steps, five public checks and 600 seconds. "
              "Resource totals cover reserved sessions. Parentheses give reporting coverage for partial totals. "
              "Native time excludes grading and operator work. Token fields are reported separately. "
              "Provider request counts and monetary cost remain unknown.", "",
              "The workers received an existing discrepancy. These observations cannot establish independent "
              "test discovery, long-term reliability or a general effect of guidance. Two tasks and two "
              "repetitions per contract can motivate replication. The operator may infer guidance from "
              "the answers even when the labels are hidden.", ""]
    return "\n".join(lines)
