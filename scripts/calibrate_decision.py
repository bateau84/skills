"""Decision-03 judge controls, repeatability and cost assessment. No producer calls."""
import argparse
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_evals as cli
from eval_calibration import FIXTURE, load_cases, export_packet, check_blinded_results
from eval_profile import SkillsProfile, effective_config


def judge(profile, item, guidance=None):
    runner = profile.runner
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory)
        workspace, empty, seed = base / "workspace", base / "empty", base / "judge.json"
        workspace.mkdir()
        empty.mkdir()
        seed.write_text(json.dumps(effective_config("judge", "architectural-decision", profile.providers, {})))
        case = SimpleNamespace(project_data=item["case_data"])
        target = SimpleNamespace(result={"text": item["response"]})
        prepared = {"judge": workspace, "configs": {"judge": (seed,)}}
        spec = replace(profile.judge_spec(case, prepared, target, ()), config_root=empty, require_local_image=True)
        if guidance:
            spec = replace(spec, prompt=guidance + "\n" + spec.prompt)
        attempt = runner.eval_execute.run_judge_attempts(spec, max_attempts=1).final_attempt
        if attempt.failure or (attempt.result or {}).get("agent") != "eval-judge":
            return None
        return profile.parse_judge(case, prepared, attempt).data["grade"]


def run(cases, invoke, dest, info):
    packet, mapping = export_packet(cases)
    judgments = []
    lines = ["# Decision-03 judge calibration", "",
             "Each fixed answer tests cost comparison (E2) and a maintenance check (E5). "
             "These are the first and second local expectations, respectively.", ""]
    for i, item in enumerate(packet["cases"], 1):
        print(f"Judge {i}/{len(cases)} ...", flush=True)
        try:
            grade = invoke(item)
        except Exception:
            grade = None  # Never export raw provider exceptions or malformed output.
        judgments.append({"id": item["id"], "judgment": grade})
    report = {"status": "incomplete"}
    if all(j["judgment"] is not None for j in judgments):
        report = check_blinded_results(cases, {"cases": judgments}, mapping, packet)
    expected = {c["id"]: c["expected"]["met"] for c in cases}
    lines.extend([f"Overall result — {report['status']}. Missing judgments are inconclusive.", ""])
    for index, j in enumerate(judgments, 1):
        label = mapping["ids"][j["id"]]
        grade = j["judgment"]
        if grade is None:
            lines.append(f"- Control {index} ({label}) — no usable verdict.")
        else:
            observed = [r["met"] for r in grade["expectations"]]
            differences = [k for k, x, y in zip(("E2", "E5"), expected[label], observed) if x != y]
            lines.append(f"- Control {index} ({label}) — " + ("disagreement on " + ", ".join(differences)
                         if differences else "both criteria matched."))
    data = dict(info=info, packet=packet, judgments=judgments, report=report)
    (dest / "results.md").write_text("\n".join(lines) + "\n")
    (dest / "calibration.json").write_text(json.dumps(data, indent=2))
    (dest / "private-mapping.json").write_text(json.dumps(mapping))
    bundle = dest / "calibration.tar.gz"
    with tarfile.open(bundle, "x:gz") as archive:
        for name in ("results.md", "calibration.json"):
            archive.add(dest / name, arcname=name)
    print("\n".join(lines), f"\nReview before sharing {bundle}")
    return {"match": 0, "diff": 1, "incomplete": 2}[report["status"]]



# Purposefully selected boundary cases. The original labels are never judge inputs.
SELECTION = {"current": (("S", 2), ("S", 3), ("AS", 1)), "candidate": (("S", 1), ("AS", 2), ("A", 2))}


def select_answers(groups):
    selected = {}
    for role, keys in SELECTION.items():
        group = groups[role]
        for treatment, iteration in keys:
            matches = [c for c in group["cells"] if (c["treatment"], c["iteration"]) == (treatment, iteration)]
            if len(matches) != 1 or matches[0]["classification"] not in ("pass", "fail"):
                raise ValueError("missing graded Decision-03 answer")
            cell = matches[0]
            selected[f"{role}-{treatment}-{iteration}"] = {
                "item": {"case_data": group["rubric"], "response": cell["response"]},
                "original_met": {e["id"]: e["met"] for e in cell["grade"]["expectations"]
                                 if e["id"] in ("E2", "E5")},
                "source": cell["source"], "model": cell["judge_model"], "reasoning": cell["judge_reasoning"]}
    return selected


def repeat(selected, invoke, dest, info):
    import secrets
    order = []
    for _ in range(3):
        batch = list(selected)
        secrets.SystemRandom().shuffle(batch)
        order.extend(batch)
    records = []
    for i, key in enumerate(order, 1):
        print(f"Independent judgment {i}/{len(order)} ...", flush=True)
        try:
            grade = invoke(selected[key]["item"])
        except Exception:
            grade = None
        records.append(dict(answer=key, grade=grade))
    lines = ["# Decision-03 repeatability", "",
             "Three fresh judgments per selected answer. Counts show how often each criterion was met. "
             "Only complete triples support agreement. Original verdicts remain unchanged.", ""]
    complete = stable = 0
    reproduced = {"E2": 0, "E5": 0}
    for key in selected:
        grades = [r["grade"] for r in records if r["answer"] == key and r["grade"] is not None]
        if len(grades) != 3:
            lines.append(f"- {key} has {len(grades)}/3 usable judgments. Agreement is unknown.")
            continue
        counts = [sum(next(e["met"] for e in g["expectations"] if e["id"] == name)
                      for g in grades) for name in ("E2", "E5")]
        complete += 2
        stable += sum(n in (0, 3) for n in counts)
        details = []
        for criterion, count in zip(reproduced, counts):
            original = selected[key]["original_met"][criterion]
            same = count == (3 if original else 0)
            reproduced[criterion] += int(same)
            status = "met" if original else "unmet"
            change = "" if same else " (reversal)" if count in (0, 3) else " (split)"
            details.append(f"{criterion} originally {status}, met in {count}/3 repeats{change}")
        lines.append(f"- {key} — " + ". ".join(details) + ".")
    lines.extend(["", f"Unanimous on {stable} of {complete} assessable answer–criterion pairs "
                  "out of twelve planned. Agreement alone cannot establish correctness."])
    if complete:
        lines.extend(["", "All three judgments reproduced the original verdict for "
                      f"E2 on {reproduced['E2']}/{complete // 2} answers and "
                      f"E5 on {reproduced['E5']}/{complete // 2} answers."])
    data = dict(info=info, answers=selected, reproduced=reproduced, judgments=records, unanimous=stable, assessable=complete)
    (dest / "results.md").write_text("\n".join(lines) + "\n")
    (dest / "repeat.json").write_text(json.dumps(data, indent=2))
    bundle = dest / "repeat.tar.gz"
    with tarfile.open(bundle, "x:gz") as archive:
        for name in ("results.md", "repeat.json"):
            archive.add(dest / name, arcname=name)
    print("\n".join(lines), f"\nReview before sharing {bundle}")
    return 2 if complete != 12 else int(sum(reproduced.values()) != complete)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--judge-model")
    parser.add_argument("--judge-reasoning", default="medium")
    parser.add_argument("--models-catalog", type=Path)
    parser.add_argument("--image")
    parser.add_argument("--engine", choices=("podman", "docker"), default="podman")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dimensions", nargs=2, type=Path, metavar=("CURRENT", "CANDIDATE"),
                      help="Assess five E2 dimensions on every saved Decision-03 response")
    mode.add_argument("--repeat", nargs=2, type=Path, metavar=("CURRENT", "CANDIDATE"),
                        help="Rejudge six saved Decision-03 answers three times each, using the complete rubric")
    args = parser.parse_args()
    o = cli.parser().parse_args([])
    o.judge_model, o.judge_reasoning = args.judge_model, args.judge_reasoning
    o.models_catalog, o.engine = args.models_catalog, args.engine
    inputs = args.dimensions or args.repeat
    if inputs or args.live:
        root = cli.runner_root(o)
        cli.freeze_environment(o)
        runner = cli.load_runner(root)
    if inputs:
        from eval_matrix_report import load_cases as read_matrix
        fixtures = cli.discover(cli.ROOT)
        groups = {}
        sources = []
        for role, directory in zip(SELECTION, inputs):
            metrics, matrix = read_matrix(runner, directory, fixtures)
            if set(matrix) != {"SKILL-architectural-decision-Decision-03"} or metrics["run_id"] in sources:
                parser.error("supply two distinct Decision-03 runs")
            sources.append(metrics["run_id"])
            groups[role] = next(iter(matrix.values()))
        if args.dimensions:
            import eval_decision_cost as cost
            selected = cost.select(groups)
        else:
            selected = select_answers(groups)
        if len({c["skill_sha256"] for g in groups.values() for c in g["cells"]}) != 1:
            parser.error("expected the same skill revision in both runs")
        budget = len(selected) if args.dimensions else 3 * len(selected)
        print(f"Maximum {budget} judge calls, zero target calls.", flush=True)
        if not args.live:
            return 0
        if any((c["model"], c["reasoning"]) != (args.judge_model, args.judge_reasoning)
               for c in selected.values()):
            parser.error("use the original judge model and reasoning")
    else:
        cases = load_cases(FIXTURE.with_name("decision-03.json"))
        print(f"Decision-03 controls. Maximum {len(cases)} judge calls, zero target calls.", flush=True)
    if not args.live:
        return 0
    if not args.image or not args.models_catalog or "/" not in (args.judge_model or ""):
        parser.error("--live requires --image, --models-catalog and --judge-model provider/model")
    with runner.model_catalog.pinned_model_catalog(o.models_catalog) as catalog:
        o.models_catalog = catalog
        o.judge_image_id = cli.verify_image(runner, o.engine, args.image, "opencode")["image_id"]
        runner.cli.verify_local_opencode_image(o.engine, o.judge_image_id, dict(os.environ))
        os.environ["OPENCODE_EVAL_RUNNER_OPENCODE_IMAGE"] = o.judge_image_id
        profile = SkillsProfile(cli.ROOT, runner, o, "baseline", {})
        folder = cli.ROOT / ".skill-evals"
        folder.mkdir(exist_ok=True)
        dest = Path(tempfile.mkdtemp(dir=folder, prefix="decision-calibration-"))
        info = dict(model=o.judge_model, reasoning=o.judge_reasoning, runner=cli.RUNNER_REVISION,
                    image=o.judge_image_id, catalog_sha256=cli.digest(catalog.read_bytes()))
        if inputs:
            info["source_runs"] = sources
            if args.dimensions:
                return cost.regrade(selected, lambda item: judge(profile, item, cost.GUIDANCE), dest, info)
            return repeat(selected, lambda item: judge(profile, item), dest, info)
        return run(cases, lambda item: judge(profile, item), dest, info)


if __name__ == "__main__":
    if not sys.flags.isolated:
        sys.exit("Use python -I -B")
    os.umask(0o077)
    try:
        sys.exit(main())
    except Exception as exc:
        sys.exit(cli.boundary_error(exc))
