"""Bounded matrix diagnostics; no raw prompts, config, environment or log dumps."""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

from eval_cases import strict_json
from eval_reporting import invocation_return_state, runtime_error_detail, terminal_text

TREATMENTS = {"B", "A", "S", "AS", "T", "AT", "ST", "AST"}
HOST_DETAILS = {
    "built-in eval requires an immutable local OpenCode image identity",
    "built-in eval image identity must be a full image ID or digest-qualified reference",
    "built-in eval requires a compatible local OpenCode image",
    "built-in eval image selection changed after preflight",
    "built-in eval requires a local Docker Unix socket",
    "built-in eval requires a supported local OCI engine",
    "built-in eval could not inspect the selected local image",
    "built-in eval image identity is not present in the local OCI engine",
    "built-in eval could not verify local image metadata",
    "built-in eval image identity does not match local image metadata",
    "built-in eval image is missing runner compatibility metadata",
    "built-in eval image is incompatible with this runner release",
    "invoke completed without a result file",
}
FAILURE_CODES = {
    "product_no_route", "product_error", "product_timeout", "invoke_host_error",
    "invoke_outer_timeout", "invoke_preflight_failed", "invoke_invalid_result",
    "evidence_incomplete", "evidence_unsupported", "evidence_invalid",
    "evidence_readiness_check_failed", "judge_spec_invalid", "judge_contract_invalid",
}


def host_detail(message):
    return message if isinstance(message, str) and message in HOST_DETAILS else "host diagnostic retained privately"


def _treatment(workspace):
    label = Path(workspace).parent.name
    return label if label in TREATMENTS else "unknown"


def _failure(failure):
    if not failure:
        return None
    code = failure["code"]
    return code if code in FAILURE_CODES else "other-failure"


class MatrixDebug:
    def __init__(self, stream=None):
        self.stream = stream if stream is not None else sys.stderr

    def event(self, event, **fields):
        # Callers deliberately project only bounded, known fields. JSON escaping
        # also prevents multi-line or terminal control injection from identifiers.
        print("matrix-debug " + json.dumps({"event": event, **fields}, ensure_ascii=True),
              file=self.stream, flush=True)

    def observe_probe(self, probe):
        def observed(runner, options, workspace, seed, scratch, expected):
            treatment = _treatment(workspace)
            start = time.monotonic()
            self.event("effective-config-start", treatment=treatment)
            try:
                proof = probe(runner, options, workspace, seed, scratch, expected)
            except Exception:
                self.event("effective-config-failed", treatment=treatment,
                           seconds=round(time.monotonic() - start, 3))
                raise
            self.event("effective-config-returned", treatment=treatment,
                       seconds=round(time.monotonic() - start, 3),
                       system_sha256=terminal_text(proof.get("system_sha256", ""), 80))
            return proof
        return observed

    def observe_invoker(self, invoker):
        def observed(spec):
            treatment = _treatment(spec.workspace)
            phase = "judge" if spec.agent == "eval-judge" else "target"
            start = time.monotonic()
            self.event("invocation-start", treatment=treatment, phase=phase,
                       model=terminal_text(spec.model, 160),
                       reasoning=terminal_text(spec.reasoning or "provider-default", 80))
            try:
                reply = invoker(spec)
            except Exception as exc:
                self.event("invocation-exception", treatment=treatment, phase=phase,
                           seconds=round(time.monotonic() - start, 3),
                           detail=host_detail(str(exc)))
                raise
            # Provisional only. Raw results/diagnostic strings are not presented
            # until the runner has verified and durably sealed the artifact.
            self.event("invocation-returned", treatment=treatment, phase=phase,
                       seconds=round(time.monotonic() - start, 3),
                       state=invocation_return_state(reply))
            return reply
        return observed

    def replay(self, runner, directory):
        root = Path(directory).resolve(strict=True)
        owner_path = root / ".eval-run-owner.json"
        if owner_path.is_symlink():
            raise ValueError("unsafe owner")
        owner = strict_json(owner_path.read_text(encoding="utf-8"))
        store = runner.eval_artifacts.RunArtifactStore(root, owner["run_id"])
        manifest = store.read_run_manifest()
        blocks = manifest.get("project_metadata", {}).get("runner_eval_matrix", {}).get("blocks")
        if not isinstance(blocks, list) or not blocks or manifest["summary"].get("status") == "running":
            raise ValueError("not a finalized matrix run")
        cells = {}
        for block in blocks:
            for treatment, cell in block["cells"].items():
                key = (cell, block["iteration"])
                if treatment not in TREATMENTS or key in cells:
                    raise ValueError("invalid matrix block")
                cells[key] = treatment
        seen = set()
        self.event("retained-run", run_id=terminal_text(store.run_id, 80), jobs=len(manifest["jobs"]))
        for job in manifest["jobs"]:
            key = (job["case"], job["iteration"])
            if key not in cells or key in seen:
                raise ValueError("matrix job identity mismatch")
            seen.add(key)
            treatment = cells[key]
            status = job["status"]
            identity = runner.eval_artifacts.ArtifactIdentity(store.run_id, *key)
            path = store.job_relative_path(identity).as_posix()
            if path != job["artifact"]:
                raise ValueError("matrix artifact path mismatch")
            if status in {"not-run", "error", "planned", "running"}:
                self.event("unresolved-cell", treatment=treatment, iteration=key[1], status=status)
                continue
            artifact = store.read_job_artifact(identity)
            if (artifact["classification"] != status or
                artifact.get("project_metadata", {}).get("runner_eval_matrix", {}).get("treatment") != treatment):
                raise ValueError("matrix classification/treatment mismatch")
            self._cell(treatment, key[1], artifact, path)
        if seen != set(cells):
            raise ValueError("matrix jobs incomplete")

    def _cell(self, treatment, iteration, artifact, path):
        checks = artifact["deterministic_checks"]
        self.event("verified-cell", treatment=treatment, iteration=iteration,
                   classification=artifact["classification"], artifact=terminal_text(path, 300),
                   readiness=artifact["target"]["evidence_readiness"].get("status"),
                   checks={status: sum(c["status"] == status for c in checks)
                           for status in ("pass", "fail", "non-evidence")})
        for phase in ("target", "judge"):
            for attempt in artifact[phase]["attempts"]:
                result = attempt["result"] or {}
                failure = attempt["failure"]
                detail = None
                if failure:
                    detail = runtime_error_detail(result) or host_detail(failure["message"])
                self.event("verified-attempt", treatment=treatment, iteration=iteration,
                           phase=phase, attempt=attempt["attempt"], seconds=attempt["duration_seconds"],
                           host_exit=attempt["host_exit_code"], product_exit=result.get("exit_code"),
                           model=terminal_text(result.get("model") or "", 160),
                           reasoning=terminal_text(result.get("reasoning") or "", 80),
                           evidence_status=result.get("runtime_evidence", {}).get("status"),
                           failure=_failure(failure), detail=detail,
                           retry_safe=failure["retry_safe"] if failure else None)
        semantic = artifact["judge"].get("semantic")
        data = semantic.get("data", {}) if isinstance(semantic, dict) else {}
        grade = data.get("grade")
        if isinstance(grade, dict):
            # Rubric IDs and booleans only. In particular, do not echo judge
            # evidence/rationales, which may quote target or scenario content.
            def ids(key, field, value, pattern):
                return [item["id"] for item in grade.get(key, [])
                        if isinstance(item, dict) and isinstance(item.get("id"), str)
                        and re.fullmatch(pattern, item["id"])
                        and item.get(field) is value]
            score = data.get("score")
            self.event("verified-rubric", treatment=treatment, iteration=iteration,
                       score=score if type(score) in (int, float) and 0 <= score <= 1 else None,
                       unmet=ids("expectations", "met", False, r"E[1-9][0-9]{0,5}"),
                       violations=ids("violations", "violated", True, r"N[1-9][0-9]{0,5}"),
                       trap_observed=grade.get("trap_observed") if type(grade.get("trap_observed")) is bool else None)
        contract = artifact["judge"].get("contract_failure")
        if contract:
            self.event("judge-contract-failure", treatment=treatment, iteration=iteration,
                       failure=_failure(contract), detail=host_detail(contract["message"]))
