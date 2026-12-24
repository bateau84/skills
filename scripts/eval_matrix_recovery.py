"""Explicit one-shot recovery. Keep derived observations outside matched blocks."""
from contextlib import ExitStack
from dataclasses import asdict, replace
import json
from pathlib import Path
import tarfile
import uuid

from eval_matrix_report import load_cases, prose
from eval_reporting import runtime_error_detail


def disconnect(attempt):
    return (attempt.get("host_exit_code") == 0 and (attempt.get("result") or {}).get("exit_code") == 1
            and (attempt.get("failure") or {}).get("code") == "product_error"
            and runtime_error_detail(attempt.get("result")) == "WebSocket closed with code 1006")


def diagnostics(artifact):
    rows = []
    for phase in ("target", "judge"):
        for attempt in artifact[phase]["attempts"]:
            failure = attempt["failure"] or {}
            rows.append(dict(phase=phase, attempt=attempt["attempt"],
                             seconds=attempt["duration_seconds"], host_exit=attempt["host_exit_code"],
                             product_exit=(attempt["result"] or {}).get("exit_code"),
                             failure=failure.get("code"), retry_safe=failure.get("retry_safe"),
                             websocket_close=1006 if disconnect(attempt) else None))
    return rows


def action(artifact):
    target = artifact["target"]["attempts"]
    judge = artifact["judge"]
    if (artifact["classification"] != "non-evidence" or len(target) != 1
            or judge.get("semantic") or judge.get("contract_failure")):
        return None
    if disconnect(target[0]) and not judge["attempts"]:
        return "replace-target"
    if (not target[0]["failure"] and target[0]["host_exit_code"] == 0
            and (target[0]["result"] or {}).get("exit_code") == 0
            and artifact["target"]["evidence_readiness"].get("status") == "ready"
            and len(judge["attempts"]) == 1 and disconnect(judge["attempts"][0])
            and len(artifact["deterministic_checks"]) == 2
            and {c["name"] for c in artifact["deterministic_checks"] if c["status"] == "pass"}
            == {"matrix-treatment-integrity", "nonempty-output"}):
        return "judge-only"
    return None


def originals(runner, source, metrics):
    store = runner.eval_artifacts.RunArtifactStore(source.resolve(), metrics["run_id"])
    for row in metrics["jobs"]:
        identity = runner.eval_artifacts.ArtifactIdentity(store.run_id, row["case"], row["iteration"])
        old = store.read_job_artifact(identity)
        ref = row["sides"][0]["source_artifact"]
        if old["artifact_evidence_id"] != ref["evidence_id"]:
            raise ValueError("matrix source changed")
        yield old, ref


def plan(runner, source, fixtures):
    metrics, _ = load_cases(runner, source, fixtures)
    pending = []
    for old, ref in originals(runner, source, metrics):
        kind = action(old)
        if kind:
            pending.append((kind, old, ref))
    if not pending:
        raise ValueError("no eligible disconnected cells in this matrix")
    print(json.dumps({"source": metrics["run_id"], "matrix_recovery": [
        [old["project_metadata"]["runner_eval_matrix"]["treatment"], old["iteration"], kind] for kind, old, _ in pending],
        "maximum_target_calls": sum(k == "replace-target" for k, _, _ in pending),
        "maximum_judge_calls": len(pending), "automatic_retries": 0}), flush=True)
    return metrics, pending


def retained(profile, case, cell, old):
    from runner.eval_execute import TargetExecutionOutcome
    from runner.eval_types import AttemptRecord
    from runner.eval_evidence import EvidenceReadiness
    attempt = AttemptRecord(**old["target"]["attempts"][0])
    raw = old["target"]["evidence_readiness"]
    ready = EvidenceReadiness(raw["status"], tuple(raw["reasons"]), tuple(raw["required_boundaries"]))
    observed = profile.runner.eval_evidence.check_evidence_readiness(
        attempt.result["runtime_evidence"], cell.evidence_requirement)
    checks = profile.deterministic_checks(case, cell.prepared, attempt, observed)
    if observed != ready or [asdict(c) for c in checks] != old["deterministic_checks"]:
        raise ValueError("retained target evidence differs")
    return TargetExecutionOutcome(cell.target_spec, (attempt,), (), ready)


def comparable(meta):
    body = dict(meta["content_matrix"])
    body.pop("effective_probe")  # fresh probe has new runtime observations
    return dict(meta, content_matrix=body)


def recover(profile, source, destination, planned, invoke):
    from runner.eval_matrix import _MatrixCallbacks, MatrixBlock, matrix_metadata, validate_matrix_cells
    from runner.eval_engine import run_evaluation_phase, evaluate_target_outcome, build_eval_artifact
    metrics, pending = planned
    dest = destination.resolve()
    if dest.is_relative_to(source.resolve()) or source.resolve().is_relative_to(dest):
        raise ValueError("recovery requires a separate destination")
    if dest.exists() or dest.with_name(dest.name + ".tar.gz").exists():
        raise ValueError("matrix recovery needs a fresh output path")
    cases = {c.id: c for c in profile.discover_cases()}
    run = uuid.uuid4().hex
    results = []
    with ExitStack() as stack:
        tasks = []
        for kind, old, ref in pending:
            original = old["project_metadata"]
            m = original["runner_eval_matrix"]
            block = MatrixBlock(cases[m["case"]], old["iteration"], tuple(m["order"]))
            cells = stack.enter_context(profile.prepare_matrix(block.case, block.iteration, block.order))
            validate_matrix_cells(block, cells)
            treatment = m["treatment"]
            cell = cells[treatment]
            meta = dict(cell.project_metadata, runner_eval_matrix=matrix_metadata(block, treatment, cell))
            if comparable(json.loads(json.dumps(meta))) != comparable(original) or block.cell_id(treatment) != old["case"]:
                raise ValueError("matrix recovery requires unchanged case, instructions and controls")
            target = retained(profile, block.case, cell, old) if kind == "judge-only" else None
            link = dict(source_run=metrics["run_id"], source_manifest_sha256=metrics["manifest_sha256"],
                        original=ref, action=kind, original_attempts=diagnostics(old))
            meta["matrix_recovery"] = link
            tasks.append((block, treatment, cell, meta, target, old))
        dest.mkdir(mode=0o700, parents=True, exist_ok=False)
        print(f"Separate recovery evidence: {dest}", flush=True)
        for i, (block, treatment, cell, meta, target, old) in enumerate(tasks):
            args = dict(case=block.case, prepared=cell.prepared, profile=_MatrixCallbacks(profile),
                        project_metadata=meta, judge_invoker=invoke)
            print(f"{treatment} #{block.iteration} {meta['matrix_recovery']['action']} ...", flush=True)
            if target is None:
                result = run_evaluation_phase(**args, target_spec=cell.target_spec,
                    evidence_requirement=cell.evidence_requirement, target_invoker=invoke)
            else:
                result = evaluate_target_outcome(**args, target=target)
            if (result.judge_contract_failure
                    or any(c.status == "non-evidence" for c in result.deterministic_checks)
                    or not any(
                    c.name == "matrix-treatment-integrity" and c.status == "pass"
                    for c in result.deterministic_checks)):
                result = replace(result, classification="non-evidence")
            job = block.jobs()[block.order.index(treatment)]
            artifact = build_eval_artifact(replace(result, case=job.case), run_id=run,
                                           iteration=block.iteration)
            if target and artifact["target"] != old["target"]:
                raise ValueError("retained answer changed")
            with (dest / f"private-{i}.json").open("x") as stream:
                json.dump(artifact, stream)
            semantic = artifact["judge"]["semantic"] or {}
            results.append(dict(meta["matrix_recovery"], case=block.case.id,
                treatment=treatment, iteration=block.iteration, classification=artifact["classification"],
                evidence_id=artifact["artifact_evidence_id"], grade=semantic.get("data", {}).get("grade"),
                response=(artifact["target"]["attempts"][-1]["result"] or {}).get("text")
                if artifact["classification"] in ("pass", "fail") else None,
                new_attempts=[r for r in diagnostics(artifact) if not target or r["phase"] == "judge"]))
            print(treatment, block.iteration, artifact["classification"], flush=True)
    (dest / "recovery.json").write_text(json.dumps(dict(run=run, observations=results), indent=2))
    (dest / "results.md").write_text("# Separate matrix recovery observations\n\n"
        "Original grades and matched comparisons remain unchanged.\n\n" +
        "\n".join(f"- {r['case']} #{r['iteration']} {r['treatment']} ({r['action']}): "
                  f"{r['classification']} — {prose((r['grade'] or {}).get('summary', 'No verified verdict'))}"
                  for r in results))
    archive(dest, ["results.md", "recovery.json"])
    return int(any(r["classification"] != "pass" for r in results))


def archive(dest, names, path=None):
    path = path or dest.with_name(dest.name + ".tar.gz")
    with path.open("xb") as stream:
        path.chmod(0o600)
        with tarfile.open(fileobj=stream, mode="w:gz") as out:
            for name in names:
                if Path(name).is_absolute() or ".." in Path(name).parts:
                    raise ValueError("invalid report member")
                item = dest / name
                if not item.resolve().is_relative_to(dest.resolve()) or item.is_symlink() or not item.is_file():
                    raise ValueError("invalid report member")
                out.add(item, arcname=name, recursive=False, filter=private_member)
    print(f"Review before sharing: {path}")


def private_member(info):
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    info.mode = 0o600
    return info


def ungraded_answer(old, ref):
    """Accept only a verified, single successful target with intact treatment."""
    if old["classification"] != "non-evidence" or old["judge"].get("semantic"):
        return None
    target = old["target"]
    attempts = target["attempts"]
    checks = old["deterministic_checks"]
    if (len(attempts) != 1 or (target.get("evidence_readiness") or {}).get("status") != "ready"
            or len(checks) != 2 or {c["name"] for c in checks if c["status"] == "pass"}
            != {"matrix-treatment-integrity", "nonempty-output"}):
        return None
    attempt = attempts[0]
    result = attempt.get("result") or {}
    text = result.get("text")
    if (attempt["failure"] is not None or attempt.get("host_exit_code") != 0
            or result.get("exit_code") != 0 or not isinstance(text, str) or not text.strip()):
        return None
    matrix = old["project_metadata"]["runner_eval_matrix"]
    message = (old["judge"].get("contract_failure") or {}).get("message") or ""
    return dict(case=matrix["case"], iteration=old["iteration"], treatment=matrix["treatment"],
                source=ref, classification="non-evidence", grade=None, response=text,
                reason="judge-abstained" if message.startswith("JudgeAbstention: judge abstained: ")
                else "no-verified-grade")


def package_report(runner, source, dest, metrics, groups):
    provenance = json.loads((dest / "provenance.json").read_text())
    names = ["results.md", "provenance.json", *(c["report"] for c in provenance["cases"])]
    rows, ungraded = [], []
    for old, ref in originals(runner, Path(source), metrics):
        answer = ungraded_answer(old, ref)
        if answer is not None:
            ungraded.append(answer)
        m = old["project_metadata"]["runner_eval_matrix"]
        rows.append(dict(case=m["case"], iteration=old["iteration"], treatment=m["treatment"],
                         source=ref, classification=old["classification"],
                         recovery=action(old), attempts=diagnostics(old)))
    answers = [dict(case=g["case"], **cell) for g in groups.values() for cell in g["cells"]]
    outputs = [("diagnostics.json", rows), ("matrix-answers.json", answers)]
    if ungraded:
        outputs.append(("ungraded-answers.json", ungraded))
        print(f"Archive includes {len(ungraded)} ungraded target answers for separate inspection.")
    for name, data in outputs:
        with (dest / name).open("x") as stream:
            stream.write(json.dumps(data, indent=2, ensure_ascii=False))
        names.append(name)
    archive(dest, names, dest / "matrix.tar.gz")
