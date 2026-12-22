"""Four independent Decision-03 judge controls. No producer calls."""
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


def judge(profile, item):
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--judge-model")
    parser.add_argument("--judge-reasoning", default="medium")
    parser.add_argument("--models-catalog", type=Path)
    parser.add_argument("--image")
    parser.add_argument("--engine", choices=("podman", "docker"), default="podman")
    args = parser.parse_args()
    cases = load_cases(FIXTURE.with_name("decision-03.json"))
    print(f"Decision-03 controls. Maximum {len(cases)} judge calls, zero target calls.", flush=True)
    if not args.live:
        return 0
    if not args.image or not args.models_catalog or "/" not in (args.judge_model or ""):
        parser.error("--live requires --image, --models-catalog and --judge-model provider/model")
    o = cli.parser().parse_args([])
    o.judge_model, o.judge_reasoning = args.judge_model, args.judge_reasoning
    o.models_catalog, o.engine = args.models_catalog, args.engine
    root = cli.runner_root(o)
    cli.freeze_environment(o)
    runner = cli.load_runner(root)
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
        return run(cases, lambda item: judge(profile, item), dest, info)


if __name__ == "__main__":
    if not sys.flags.isolated:
        sys.exit("Use python -I -B")
    os.umask(0o077)
    try:
        sys.exit(main())
    except Exception as exc:
        sys.exit(cli.boundary_error(exc))
