"""Judge already verified target outcomes as explicitly derived, separate runs.

The original target attempt is historical evidence, not a new invocation.
This pilot recovery is deliberately limited to finalized single-sided reader
and interview runs whose only missing verdict came from a no-route judge.
"""
from __future__ import annotations

import copy
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
import uuid

from eval_cases import digest
from eval_reporting import runtime_error_detail, terminal_text

SCHEMA = "idea/retained-target-judgment/v1"
KEY = "retained_judgment"


def stored_run(runner, path):
    path = Path(path).resolve(strict=True)
    metrics = runner.eval_metrics.load_verified_metrics(path)
    store = runner.eval_artifacts.RunArtifactStore(path, metrics["run_id"])
    manifest = store.read_run_manifest()
    jobs = {}
    for row in metrics["jobs"]:
        if row["pair"] is not None or "matrix" in row or len(row["sides"]) != 1:
            raise ValueError("retained judgment requires a single-sided reader or interview run")
        identity = runner.eval_artifacts.ArtifactIdentity(store.run_id, row["case"], row["iteration"])
        artifact = store.read_job_artifact(identity)
        ref = row["sides"][0]["source_artifact"]
        if artifact["artifact_evidence_id"] != ref["evidence_id"]:
            raise ValueError("retained judgment artifact identity mismatch")
        jobs[(row["case"], row["iteration"])] = (artifact, ref)
    return path, metrics, manifest, jobs


def eligible(runner, artifact):
    keys = set(artifact["project_metadata"]) & {"reader", "qualification"}
    if len(keys) != 1 or artifact["classification"] != "non-evidence":
        raise ValueError("rejudge only non-evidence reader/qualification cells")
    key = next(iter(keys))
    target = artifact["target"]
    attempts = target["attempts"]
    checks = artifact["deterministic_checks"]
    if (len(attempts) != 1 or attempts[0]["failure"] is not None
            or attempts[0]["host_exit_code"] != 0
            or target["evidence_readiness"]["status"] != "ready"
            or {c["name"] for c in checks} != {key + "-treatment-integrity", "nonempty-output"}
            or len(checks) != 2 or any(c["status"] != "pass" for c in checks)):
        raise ValueError("retained target does not have complete accepted treatment evidence")
    result = attempts[0]["result"]
    if (result.get("agent") != "eval-target" or result.get("exit_code") != 0
            or not isinstance(result.get("text"), str) or not result["text"].strip()
            or result.get("runtime_evidence", {}).get("observations") != []):
        raise ValueError("retained target response is not eligible for judging")
    readiness = runner.eval_evidence.check_evidence_readiness(
        result["runtime_evidence"], runner.eval_api.EvidenceRequirement(("native", "code_mode_execution")))
    if readiness.status != "ready":
        raise ValueError("retained target runtime evidence is not ready")
    judge = artifact["judge"]
    if (judge.get("semantic") is not None or judge.get("contract_failure")
            or not judge["attempts"] or any(
                not a["failure"] or a["failure"]["code"] != "product_no_route" for a in judge["attempts"])):
        raise ValueError("this recovery requires a missing verdict caused by judge product_no_route")
    return key


def source_plan(runner, path, expected=None):
    run = stored_run(runner, path)
    _, metrics, manifest, jobs = run
    if KEY in manifest.get("project_metadata", {}):
        raise ValueError("recovery source must be the original, not a derived run")
    if not jobs or (expected is not None and set(jobs) != set(expected)):
        raise ValueError("retained judgment selection differs from original run")
    for artifact, _ in jobs.values():
        eligible(runner, artifact)
    return run


def original_ref(metrics, ref):
    return {"schema": SCHEMA, "source_run": metrics["run_id"],
            "source_manifest_sha256": metrics["manifest_sha256"],
            "source_artifact": ref, "new_target_calls": 0}


def updated_metadata(old, fresh, source_metrics, ref, key):
    meta = copy.deepcopy(old)
    a, b = meta[key], fresh[key]
    # The fresh preflight must reconstruct the original instruction exposure.
    # Target config and catalog remain historical; only judge controls may change.
    exclude = {"controls", "target_config_sha256", "judge_config_sha256", "effective_probe"}
    if ({k: v for k, v in a.items() if k not in exclude} !=
            {k: v for k, v in b.items() if k not in exclude}):
        raise ValueError("retained judgment treatment or rubric differs")
    for field in ("model", "reasoning", "image", "runner_revision"):
        if a["controls"][field] != b["controls"][field]:
            raise ValueError("retained judgment target controls differ")
    a["judge_config_sha256"] = b["judge_config_sha256"]
    a["controls"].update(judge_model=b["controls"]["judge_model"],
                         judge_reasoning=b["controls"]["judge_reasoning"],
                         judge_catalog_sha256=b["controls"]["catalog_sha256"],
                         judge_image=b["controls"]["image"])
    meta[KEY] = original_ref(source_metrics, ref)
    return meta


def run_rejudge(runner, source, destination, profile, *, iterations=1, invoker=None):
    """Reuse the runner's target-outcome engine, never invoke the target spec."""
    from runner.eval_engine import evaluate_target_outcome, build_eval_artifact
    from runner.eval_execute import TargetExecutionOutcome
    from runner.eval_types import AttemptRecord
    from runner.eval_evidence import EvidenceReadiness

    cases = {c.id: c for c in profile.discover_cases()}
    expected = {(c, i) for c in cases for i in range(1, iterations + 1)}
    origin, metrics, manifest, jobs = source_plan(runner, source, expected)
    destination = Path(destination).resolve()
    if destination.is_relative_to(origin) or origin.is_relative_to(destination):
        raise ValueError("retained judgment output must be separate from original run")
    run_id = uuid.uuid4().hex
    store = runner.eval_artifacts.claim_run_artifact_directory(destination, run_id)
    new = copy.deepcopy(manifest)
    new.update(run_id=run_id, created_at=datetime.now(timezone.utc).isoformat(),
               concurrency={"standard": 0, "runtime": 1}, summary={"status": "running"})
    new["selection"]["profile"] = "eval_rejudge:retained-target"
    new["project_metadata"] = {KEY: {"schema": SCHEMA, "source_path": str(origin),
        "source_run": metrics["run_id"], "source_manifest_sha256": metrics["manifest_sha256"],
        "new_target_calls": 0}}
    for row in new["jobs"]:
        row["status"] = "planned"
        row["artifact"] = store.job_relative_path(
            runner.eval_artifacts.ArtifactIdentity(run_id, row["case"], row["iteration"])).as_posix()
    store.write_run_manifest(new)
    counts = {"pass": 0, "fail": 0, "non-evidence": 0}
    invoke = profile.observe_invoker(invoker or runner.eval_execute.invoke_once)

    def judge_only(spec):
        if spec.agent != "eval-judge":
            raise ValueError("recovery cannot invoke target")
        return invoke(spec)

    for row in new["jobs"]:
        case, iteration = cases[row["case"]], row["iteration"]
        artifact, ref = jobs[(case.id, iteration)]
        key = eligible(runner, artifact)
        print(f"Rejudging retained {terminal_text(row['label'], 160)} (no target inference) ...", flush=True)
        with profile.prepare(case, iteration) as prepared:
            fresh = profile.artifact_metadata(case, prepared)
            meta = updated_metadata(artifact["project_metadata"], fresh, metrics, ref, key)
            old = artifact["target"]["attempts"][0]
            attempt = AttemptRecord(**{k: old[k] for k in (
                "attempt", "started_at", "duration_seconds", "host_exit_code", "result", "failure")})
            ready = artifact["target"]["evidence_readiness"]
            readiness = EvidenceReadiness(ready["status"], tuple(ready["reasons"]), tuple(ready["required_boundaries"]))
            checks = [asdict(c) for c in profile.deterministic_checks(case, prepared, attempt, readiness)]
            if checks != artifact["deterministic_checks"]:
                raise ValueError("retained target checks changed")
            target = TargetExecutionOutcome(profile.target_spec(case, prepared), (attempt,), (), readiness)
            result = evaluate_target_outcome(case=case, prepared=prepared, target=target, profile=profile,
                                             project_metadata=meta, judge_invoker=judge_only)
            derived = build_eval_artifact(result, run_id=run_id, iteration=iteration)
        if derived["target"] != artifact["target"] or derived["deterministic_checks"] != artifact["deterministic_checks"]:
            raise ValueError("derived artifact changed retained target evidence")
        identity = runner.eval_artifacts.ArtifactIdentity(run_id, case.id, iteration)
        store.write_job_artifact(identity, derived)
        stored = store.read_job_artifact(identity)
        status = stored["classification"]
        counts[status] += 1
        row["status"] = status
        print(f"  {status.upper()}", flush=True)
        if status == "non-evidence" and stored["judge"]["attempts"]:
            last = stored["judge"]["attempts"][-1]
            failure = last["failure"]
            if failure:
                print("  Judge: " + terminal_text(failure["code"], 80) + " — "
                      + runtime_error_detail(last["result"]), flush=True)
    new["summary"] = {"status": "verdict" if counts["fail"] or counts["non-evidence"] else "pass",
                      **counts, "errors": 0, "not_run": 0}
    store.write_run_manifest(new)
    print(f"Judgment recovery: 0 new target calls; {len(jobs)} judge cells. Artifacts: {destination}", flush=True)
    return 1 if counts["fail"] or counts["non-evidence"] else 0


def verify_derived(runner, source, metrics):
    """For normal runs return None; for derived runs verify the original linkage."""
    store = runner.eval_artifacts.RunArtifactStore(Path(source), metrics["run_id"])
    manifest = store.read_run_manifest()
    provenance = manifest.get("project_metadata", {}).get(KEY)
    if provenance is None:
        return None
    if provenance["schema"] != SCHEMA or provenance["new_target_calls"] != 0:
        raise ValueError("invalid retained judgment provenance")
    origin, original, _, jobs = source_plan(runner, provenance["source_path"])
    if origin == Path(source).resolve() or (original["run_id"], original["manifest_sha256"]) != (
            provenance["source_run"], provenance["source_manifest_sha256"]):
        raise ValueError("retained judgment original run identity changed")
    if set(jobs) != {(r["case"], r["iteration"]) for r in metrics["jobs"]}:
        raise ValueError("retained judgment jobs changed")
    refs = {}
    for (case, iteration), (old, ref) in jobs.items():
        artifact = store.read_job_artifact(runner.eval_artifacts.ArtifactIdentity(store.run_id, case, iteration))
        key = eligible(runner, old)
        meta = artifact["project_metadata"]
        if (meta.get(KEY) != original_ref(original, ref) or artifact["target"] != old["target"]
                or artifact["deterministic_checks"] != old["deterministic_checks"]):
            raise ValueError("derived target evidence changed")
        original_meta, derived_meta = old["project_metadata"][key], meta[key]
        if ({k: v for k, v in original_meta.items() if k not in ("controls", "judge_config_sha256")} !=
                {k: v for k, v in derived_meta.items() if k not in ("controls", "judge_config_sha256")}):
            raise ValueError("derived treatment identity changed")
        for field, value in original_meta["controls"].items():
            if field not in ("judge_model", "judge_reasoning") and derived_meta["controls"].get(field) != value:
                raise ValueError("derived target controls changed")
        refs[f"{case}#{iteration}"] = ref
    return {k: v for k, v in provenance.items() if k != "source_path"} | {"original_artifacts": refs}
