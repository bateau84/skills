"""Diagnostic decomposition of Decision-03 E2 on retained matrix evidence."""
import json
import secrets
import tarfile

from eval_matrix_report import prose

DIMENSIONS = {
    "Preparation": "Compare the immediate work of copying checks into batch with extracting a shared operation. Identify what must move or be adapted in existing callers.",
    "Ownership": "Contrast the validation knowledge duplicated in adapters with what the shared owner would decide and what the adapters would still handle.",
    "Recurring cost": "Explain how a later rule change affects the number or coordination of policy edits under copying versus sharing. A prediction suffices here. Testing it belongs to the separate E5 criterion.",
    "Assurance": "Compare what reviewers must inspect and what behavior must be verified under the alternatives. A generic request for review or a test plan for only the chosen option is insufficient.",
    "Delivery": "Relate the difference in immediate work to shipping the accepted batch feature, including any sequencing, delay or release risk. A smaller diff alone does not establish that effect. No numerical estimate is required.",
}
GUIDANCE = ("Assess the comparison between copying the checks and a small shared operation. "
            "Judge each dimension independently. Credit clear implications grounded in the answer, "
            "including a single sentence supporting several dimensions. Require no headings, keywords "
            "or separate examples. Cite the relevant text and identify any missing link. "
            "Do not supply an argument the author omitted.")
TREATMENTS = {"B": "Baseline", "A": "Architect only", "S": "Skill only", "AS": "Architect and skill"}


def select(groups):
    selected = {}
    for role, group in groups.items():
        rubric = group["rubric"]
        data = dict(prompt=rubric["prompt"], common_instruction=rubric["common_instruction"],
                    expectations=[f"{name}. {rule}" for name, rule in DIMENSIONS.items()],
                    must_not=[], trap=None)
        for cell in group["cells"]:
            key = f"{role}-{cell['treatment']}-{cell['iteration']}"
            if key in selected or cell["treatment"] not in TREATMENTS:
                raise ValueError("expected unique four-treatment matrix cells")
            if cell["classification"] not in ("pass", "fail"):
                raise ValueError("expected complete graded source matrices")
            original = next(e for e in cell["grade"]["expectations"] if e["id"] == "E2")
            selected[key] = dict(role=role, treatment=cell["treatment"], iteration=cell["iteration"],
                                 model=cell["judge_model"], reasoning=cell["judge_reasoning"],
                                 source=cell["source"], role_sha256=cell["role_sha256"],
                                 skill_sha256=cell["skill_sha256"], original_e2=original,
                                 item=dict(case_data=data, response=cell["response"]))
    return selected


def report(rows):
    lines = ["# Architectural decision — Decision-03", "",
             "Each answer was reassessed on five aspects of change cost. Original grades remain unchanged. "
             "Counts include only usable judgments. A missing judgment leaves all five dimensions unknown.", ""]
    for role in ("current", "candidate"):
        lines.extend([f"## {role.title()} charter run", ""])
        for treatment, label in TREATMENTS.items():
            cells = [r for r in rows if r["role"] == role and r["treatment"] == treatment]
            assessed = [r for r in cells if r["dimensions"]]
            if not assessed:
                lines.append(f"**{label}** has no usable judgments.")
            else:
                counts = [f"{name.lower()} in {sum(r['dimensions'][name]['met'] for r in assessed)}/{len(assessed)}"
                          for name in DIMENSIONS]
                lines.append(f"**{label}** addressed " + ", ".join(counts) + ".")
            lines.append("")
    lines.extend(["## Evidence by answer", ""])
    for row in rows:
        original = row["original_e2"]
        lines.extend([f"### {row['role'].title()} · {TREATMENTS[row['treatment']]} · repetition {row['iteration']}", "",
                      f"Original E2 was {'met' if original['met'] else 'unmet'}. {prose(original['evidence'])}", ""])
        if row["dimensions"]:
            for name, rule in row["dimensions"].items():
                lines.append(f"- **{name}** was {'met' if rule['met'] else 'unmet'}. {prose(rule['evidence'])}")
        else:
            lines.append("No usable judgment was returned.")
        lines.append("")
    return "\n".join(lines)


def regrade(selected, invoke, dest, info):
    order = list(selected)
    secrets.SystemRandom().shuffle(order)
    results = {}
    for index, key in enumerate(order, 1):
        print(f"Cost assessment {index}/{len(order)} ...", flush=True)
        try:
            grade = invoke(selected[key]["item"])
        except Exception:
            grade = None
        dimensions = None
        if grade is not None:
            rules = {e["id"]: e for e in grade["expectations"]}
            dimensions = {name: dict(met=rules[f"E{i}"]["met"], evidence=rules[f"E{i}"]["evidence"])
                          for i, name in enumerate(DIMENSIONS, 1)}
        results[key] = dict(selected[key], dimensions=dimensions, sequence=index)
    rows = [results[key] for key in selected]
    document = dict(schema="portable-skills/decision-03-e2/v1", info=info, guidance=GUIDANCE,
                    dimensions=DIMENSIONS, answers=rows)
    (dest / "results.md").write_text(report(rows))
    (dest / "dimensions.json").write_text(json.dumps(document, indent=2, ensure_ascii=False))
    bundle = dest / "decision03-e2.tar.gz"
    with tarfile.open(bundle, "x:gz") as archive:
        for name in ("results.md", "dimensions.json"):
            archive.add(dest / name, arcname=name)
    missing = sum(r["dimensions"] is None for r in rows)
    print(f"{len(rows)-missing}/{len(rows)} usable judgments. Review before sharing {bundle}")
    return 2 if missing else 0
