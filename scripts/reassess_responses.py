"""Separate, treatment-blind assessment of verified interview and two-factor matrix answers."""
import argparse
from contextlib import ExitStack, contextmanager
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_evals as cli
import eval_qualification as qual
from eval_cases import digest, load_response_matrix_packet
from eval_content_matrix import document_body, matrix_system
from eval_matrix_report import analyze_evidence, load_cases, prose
from eval_profile import SkillsProfile, JUDGE_SYSTEM, JudgeAbstention, parse_grade


def check_task(old, new):
    if old.get("constraints", []) != new.get("constraints", []):
        raise ValueError("changed constraints require a new response")
    for field in ("prompt", "common_instruction", "source_id"):
        if old[field] != new[field]:
            raise ValueError("changed applicant task cannot be reassessed")


def select(runner, source, revised, role):
    original = source.parent / (role + ".json")
    updated = revised / original.name
    body, role_hash = document_body(source.parent / (role + ".md"))
    if role == "architect":
        fixtures = load_response_matrix_packet(cli.ROOT, original)
        metrics, groups = load_cases(runner, source, fixtures)
        new = {c.id: c.data() for c in load_response_matrix_packet(cli.ROOT, updated)}
        skill, skill_hash = document_body(cli.ROOT / "skills/architectural-decision/SKILL.md")
        rows = []
        for key, group in groups.items():
            if group["skill"] != "architectural-decision" or group["supplemental"] or key not in new:
                raise ValueError("expected a matched architectural-decision matrix")
            check_task(group["rubric"], new[key])
            for cell in group["cells"]:
                if (role_hash, skill_hash) != (cell["role_sha256"], cell["skill_sha256"]):
                    raise ValueError("matrix source body changed")
                rows.append((cell, new[key], matrix_system(body, skill, cell["treatment"])))
        namespace = "content_matrix"
    else:
        packet, replacement = qual.load_packet(original), qual.load_packet(updated)
        metrics, interview = qual.verified_interview(runner, source, packet)
        if packet["role"] != role or replacement["role"] != role or interview["roles"] != {"A": role_hash, "B": None}:
            raise ValueError("interview role changed")
        previous = {q["id"]: qual.rubric(packet, q) for q in packet["questions"]}
        new = {q["id"]: qual.rubric(replacement, q) for q in replacement["questions"]}
        rows = []
        for cell in interview["records"]:
            key = cell["question"]
            if key not in new:
                raise ValueError("missing interview question")
            check_task(previous[key], new[key])
            system = qual.INTERVIEW + ("\n\n" + body if cell["treatment"] == "A" else "")
            rows.append((cell, new[key], system))
        namespace = "qualification"
    store = runner.eval_artifacts.RunArtifactStore(source, metrics["run_id"])
    proofs = {}
    evidence = {}
    for job in metrics["jobs"]:
        identity = runner.eval_artifacts.ArtifactIdentity(store.run_id, job["case"], job["iteration"])
        artifact = store.read_job_artifact(identity)
        meta = artifact["project_metadata"][namespace]
        check = "qualification-treatment-integrity" if namespace == "qualification" else "matrix-treatment-integrity"
        evidence[artifact["artifact_evidence_id"]] = {
            "readiness": artifact["target"]["evidence_readiness"]["status"],
            "integrity": next((item["status"] for item in artifact["deterministic_checks"]
                               if item["name"] == check), None),
        }
        proofs[artifact["artifact_evidence_id"]] = (meta["effective_system_sha256"], meta["effective_probe"]["system_sha256"])
    for cell, data, system in rows:
        sha = digest(system.encode())
        if proofs[cell["source"]["evidence_id"]] != (sha, sha):
            raise ValueError("effective instruction mismatch")
        observed = evidence[cell["source"]["evidence_id"]]
        if cell["classification"] in ("pass", "fail") and observed != {"readiness": "ready", "integrity": "pass"}:
            raise ValueError("incomplete runner evidence")
        yield dict(runner_evidence=observed, constraints=data.get("constraints", []),
                   source_run=metrics["run_id"], role=role, question=data["source_id"],
                   iteration=cell["iteration"], treatment=cell["treatment"], original=cell["classification"],
                   source=cell["source"], system_sha256=sha, rubric_sha256=qual.rubric_sha(data),
                   data=data, answer=cell.get("response"))


def assess(row, invoke):
    data, answer = row["data"], row["answer"]
    result = {k: v for k, v in row.items() if k not in ("data", "answer", "system")}
    result.update(classification="non-evidence", reason="no verified answer")
    if not answer or row["original"] not in ("pass", "fail"):
        return result
    result["answer_sha256"] = digest(answer.encode())
    prompt = SkillsProfile.judgment_prompt(data, answer, restrictions=True)
    raw, proof = invoke(prompt)
    result.update(judge=proof, reason=proof["status"])
    if raw:
        try:
            grade = parse_grade(raw, data)
        except JudgeAbstention as exc:
            result["reason"] = str(exc)
        except (ValueError, TypeError, KeyError):
            result["reason"] = "invalid judgment"
        else:
            result.pop("reason")
            result.update(classification="pass" if grade["passed"] else "fail", grade=grade)
    return result


def render(record, data):
    heading = " · ".join(str(record[k]) for k in ("role", "question", "treatment", "iteration", "source_run"))
    lines = ["## " + prose(heading), "", "Original " + record["original"] + ". Reassessment " + record["classification"] + ".", ""]
    if record.get("constraints"):
        lines.extend(["**Declared constraints**", "", *("- " + prose(c) for c in record["constraints"]), ""])
    if "grade" not in record:
        return lines + [prose(record["reason"]), ""]
    grade = record["grade"]
    lines.extend([prose(grade["summary"]), ""])
    for field, key in (("expectations", "expectations"), ("violations", "must_not")):
        for rule in grade[field]:
            missed = rule.get("violated", False) or not rule.get("met", True)
            label = data[key][int(rule["id"][1:]) - 1]
            lines.append("- " + ("Unmet" if missed else "Satisfied") + " · " + prose(label) + " — " + prose(rule["evidence"]))
    if grade["trap_observed"]:
        lines.append("- Trap observed — " + prose(grade["trap_evidence"]))
    return lines + [""]


@contextmanager
def isolated_judge(runner, options):
    """Share the existing one-attempt judge boundary with supplemental assessments."""
    cli.freeze_environment(options)
    with ExitStack() as stack:
        options.models_catalog = stack.enter_context(runner.model_catalog.pinned_model_catalog(options.models_catalog))
        providers = cli.compile_provider_settings({}, runner, os.environ, options.env)
        options.engine = runner.cli.resolve_engine(options.engine)
        options.target_image_id = cli.verify_image(runner, options.engine, options.opencode_image, "opencode")["image_id"]
        runner.cli.verify_local_opencode_image(options.engine, options.target_image_id, dict(os.environ))
        os.environ["OPENCODE_EVAL_RUNNER_OPENCODE_IMAGE"] = options.target_image_id

        def invoke(prompt):
            return analyze_evidence(runner, options, providers, prompt=prompt, system=JUDGE_SYSTEM,
                                    subject="report-desk", has_evidence=True)

        yield invoke


def main():
    if not sys.flags.isolated:
        raise ValueError("use python -I -B")
    p = argparse.ArgumentParser()
    p.add_argument("--source", action="append", type=Path, required=True)
    p.add_argument("--packets", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--live", action="store_true")
    args, controls = p.parse_known_args()
    options = cli.parser().parse_args(controls)
    runner = cli.load_runner(cli.runner_root(options))
    rows = []
    seen = set()
    for source in args.source:
        source = source.resolve(strict=True)
        if source.name not in {"general", "designer", "specifier", "architect"} or args.out.resolve().is_relative_to(source):
            raise ValueError("expected separate Report Desk source and output")
        batch = list(select(runner, source, args.packets, source.name))
        if not batch or batch[0]["source_run"] in seen:
            raise ValueError("empty or duplicate run")
        seen.add(batch[0]["source_run"])
        rows.extend(batch)
    print(f"{len(rows)} observations. Zero target calls. Maximum {sum(bool(r['answer']) for r in rows)} judge calls live.", flush=True)
    if not args.live:
        return 0
    if not options.report_model:
        raise ValueError("supply --report-model for the independent judge")
    cli.validate_report_options(options)
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    with isolated_judge(runner, options) as invoke:
        report = args.out / "results.md"
        report.write_text("# Reassessment under recorded circumstances\n\nThe judge received the answer, rubric and shared restrictions only. "
                          "The criteria changed. Original verdicts remain intact. A changed grade cannot isolate the cause. "
                          "No applicant was rerun.\n\n")
        incomplete = False
        for index, row in enumerate(rows, 1):
            print(f"{index}/{len(rows)} {row['role']} {row['question']} {row['treatment']}", flush=True)
            result = assess(row, invoke)
            incomplete |= result["classification"] == "non-evidence"
            with (args.out / "observations.jsonl").open("a") as stream:
                print(json.dumps(result), file=stream)
            with report.open("a") as stream:
                print("\n".join(render(result, row["data"])), file=stream)
        return int(incomplete)


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(main())
