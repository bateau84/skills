"""Compare verified reader reports within a single Decision-03 pilot directory."""
import json
from pathlib import Path


def summarize(root):
    revisions = root / "revisions.txt"
    focused = revisions.exists() and "scope=--release-revised" in revisions.read_text().splitlines()
    index = {}
    for folder in sorted(root.glob("*-report-*")):
        source, scenario, recipient = folder.name.split("-report-")[0].split("-")
        data = json.loads((folder / "provenance.json").read_text())
        packet = json.loads((root / "evaluations/architect-handoff" / (scenario + ".json")).read_text())
        questions = [q["id"] for q in packet["questions"]]
        for row in data["records"]:
            meta = row["metadata"]
            label = meta["input"]
            if label == "generated":
                label = f"{meta['treatment']}#{meta['source_iteration']}"
            record = index.setdefault((source, scenario, label), (meta["document_sha256"], {}))
            if record[0] != meta["document_sha256"] or recipient in record[1]:
                raise ValueError("unmatched source or duplicate recipient")
            grade = (row["reader"] or {}).get("grade")
            if grade is None:
                result = "No verdict"
            else:
                misses = [q for q, rule in zip(questions, grade["expectations"], strict=True) if not rule["met"]]
                misses.extend(r["id"] for r in grade["violations"] if r["violated"])
                result = ", ".join(misses) if misses else "All met"
            record[1][recipient] = result
    lines = ["# Historical decision reading exercise", "",
             "Cells list unmet criteria. Read each row across the same input. Check reference and omission controls before attributing a failure to a source. Each reader saw each selected document once.",
             "", "The neutral reader received the same specification task without a charter. No skill was added. The revised Architect was not run.",
             "", "| Producer run | Case | Input | Neutral | Existing Specifier | Revised Specifier |",
             "|---|---|---|---|---|---|"]
    if focused:
        lines = ["# Historical release reading exercise", "",
                 "Only the revised Specifier ran. Four decisions and six repeated control trials were planned. "
                 "Compare the same source documents in the earlier report. No new Architect responses were generated.",
                 "", "Cells list unmet criteria. A missing verdict supplies no evidence.", "",
                 "| Producer run | Case | Input | Revised Specifier |", "|---|---|---|---|"]
    for key, (_, recipients) in sorted(index.items()):
        results = [recipients.get(k, "Missing") for k in (("revised",) if focused else ("neutral", "existing", "revised"))]
        lines.append("| " + " | ".join([*key, *results]) + " |")
    lines[2:2] = [
        "These readers saw no independently accepted upstream baseline. The results measure reading a decision in isolation. They cannot establish requirements, test reconciliation or qualify a Specifier for production.", ""
    ]
    lines.extend(["", "N1 denotes invented obligations or savings. N2 denotes unsupported execution or release authority. The individual reports explain each judgment. The selected answers cannot establish a general role advantage."])
    (root / "comparison.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    summarize(Path.cwd())
