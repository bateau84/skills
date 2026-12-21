"""Summarize verified pilot failures without rerunning models or sharing raw logs."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_cases import strict_json
from eval_matrix_debug import FAILURE_CODES, host_detail
from eval_reporting import runtime_error_detail, terminal_text
from eval_runner import load_runner, resolve_runner_root
from package_handoff import FOLLOWUP_TASKS, digest, read_file, require_directory, write_archive

ROOT = Path(__file__).resolve().parents[1]
STAGES = FOLLOWUP_TASKS + ("qual-personal", "qual-organization")


def diagnostic_attempt(attempt):
    result = attempt["result"] or {}
    failure = attempt["failure"]
    return {
        "attempt": attempt["attempt"],
        "model": terminal_text(result.get("model") or "", 160),
        "reasoning": terminal_text(result.get("reasoning") or "", 80),
        "host_exit": attempt["host_exit_code"],
        "product_exit": result.get("exit_code"),
        "seconds": attempt["duration_seconds"],
        "failure": (failure["code"] if failure["code"] in FAILURE_CODES else "other-failure") if failure else None,
        # Only integrity-verified and runner-redacted error events. Do not
        # reproduce host exception strings, assistant text or raw log streams.
        "detail": (runtime_error_detail(result) or host_detail(failure["message"])) if failure else None,
        "retry_safe": failure["retry_safe"] if failure else None,
    }


def stage_diagnostics(runner, directory):
    require_directory(directory)
    metrics = runner.eval_metrics.load_verified_metrics(directory)
    store = runner.eval_artifacts.RunArtifactStore(directory, metrics["run_id"])
    cells = []
    for row in metrics["jobs"]:
        if row["pair"] is not None or "matrix" in row or len(row["sides"]) != 1:
            raise ValueError("diagnostics expect a downstream reader or qualification run")
        side = row["sides"][0]
        ref = side["source_artifact"]
        identity = runner.eval_artifacts.ArtifactIdentity(store.run_id, row["case"], row["iteration"])
        artifact = store.read_job_artifact(identity)
        if ref["evidence_id"] != artifact["artifact_evidence_id"]:
            raise ValueError("diagnostic source artifact mismatch")
        project = artifact["project_metadata"]
        if "reader" in project:
            meta = project["reader"]
            label = f"{meta['treatment']}#{meta['source_iteration']}"
        elif "qualification" in project:
            meta = project["qualification"]
            label = f"{meta['question']}#{row['iteration']}/{meta['treatment']}"
        else:
            raise ValueError("unexpected pilot job")
        contract = artifact["judge"].get("contract_failure")
        cells.append({
            "label": terminal_text(label, 160),
            "classification": artifact["classification"],
            "source": ref,
            "readiness": artifact["target"]["evidence_readiness"].get("status"),
            "checks": [{"status": c["status"], "name": terminal_text(c["name"], 80)}
                       for c in artifact["deterministic_checks"]],
            "target": [diagnostic_attempt(a) for a in artifact["target"]["attempts"]],
            "judge": [diagnostic_attempt(a) for a in artifact["judge"]["attempts"]],
            "judge_contract_failure": (contract["code"] if contract["code"] in FAILURE_CODES
                                       else "other-failure") if contract else None,
        })
    counts = Counter(c["classification"] for c in cells)
    return {"schema": "idea/pilot-stage-diagnostics/v1", "run": metrics["run_id"],
            "manifest": metrics["manifest_sha256"], "counts": dict(counts), "cells": cells}


def stage_lines(stage, summary):
    counts = summary["counts"]
    lines = [f"{stage}: {counts.get('pass', 0)} pass, {counts.get('fail', 0)} fail, "
             f"{counts.get('non-evidence', 0)} non-evidence; {len(summary['cells'])} verified jobs."]
    failures = Counter()
    for cell in summary["cells"]:
        for phase in ("target", "judge"):
            for a in cell[phase]:
                if a["failure"]:
                    failures[(phase, a["failure"], a["model"], a["detail"])] += 1
        if cell["judge_contract_failure"]:
            failures[("judge", cell["judge_contract_failure"], "", "judge contract not satisfied")] += 1
    # Print distinct failures, not a long repetition of identical diagnostics.
    for (phase, code, model, detail), count in failures.most_common(10):
        message = f"  {phase} {code}" + (f" ({model})" if model else "")
        lines.append(message + f" ×{count}: {detail or 'no bounded diagnostic available'}")
    if len(failures) > 10:
        lines.append("  Additional failure classes retained in diagnostics.json.")
    return lines


def check_stage(runner, directory):
    summary = stage_diagnostics(runner, directory)
    for line in stage_lines(directory.name, summary):
        print(line, flush=True)
    if not summary["cells"] or any(c["classification"] not in ("pass", "fail") for c in summary["cells"]):
        print("Stopping pilot: missing behavioral evidence; do not spend further inference.", file=sys.stderr)
        return 2
    return 0


def add_report(files, directory, stage, summary):
    folders = sorted(directory.glob(f"{stage}-report-*"))
    if len(folders) != 1:
        return False
    folder = folders[0]
    require_directory(folder)
    body, raw = (read_file(folder / name) for name in ("results.md", "provenance.json"))
    meta = strict_json(raw.decode())
    if stage.startswith("qual-"):
        expected = (meta["source_run"], meta["manifest_sha256"])
    else:
        expected = (meta["reader_run"], meta["reader_manifest_sha256"])
    if expected != (summary["run"], summary["manifest"]) or meta["report_sha256"] != digest(body):
        raise ValueError("report provenance mismatch")
    files[f"{stage}/results.md"] = body
    files[f"{stage}/provenance.json"] = raw
    return True


def package_diagnostics(runner, directory):
    require_directory(directory)
    directory = directory.resolve()
    summaries, files = {}, {}
    lines = ["# Specifier pilot diagnostics", "",
             "This is a diagnostic bundle, not a completed evaluation or a replayable source run.",
             "Only verified job diagnostics and matching published reports are included. "
             "Model errors are bounded and taken from runner-redacted results; review before sharing.",
             "A missing verdict is not a behavioral failure. No models were invoked to create this archive.", ""]
    for stage in STAGES:
        path = directory / stage
        if not path.exists() and not path.is_symlink():
            summaries[stage] = {"status": "not-available"}
            lines.append(f"{stage}: no retained run.")
            continue
        try:
            summary = stage_diagnostics(runner, path)
        except Exception:
            summaries[stage] = {"status": "unverified"}
            lines.append(f"{stage}: no verified finalized stage; diagnostic withheld.")
            continue
        summaries[stage] = summary
        lines.extend(stage_lines(stage, summary))
        try:
            if not add_report(files, directory, stage, summary):
                lines.append("  No unique published report.")
        except (OSError, ValueError, KeyError, TypeError):
            lines.append("  Report unavailable or provenance mismatch; not included.")
    files["diagnostics.json"] = (json.dumps({"schema": "idea/pilot-diagnostics/v1", "stages": summaries},
                                          ensure_ascii=False, indent=2) + "\n").encode()
    files["README.md"] = ("\n".join(lines) + "\n").encode()
    return write_archive(directory.with_name(directory.name + "-diagnostics.tar.gz"), files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--check-stage", action="store_true", help="Verify one stage and require behavioral evidence")
    parser.add_argument("--runner-root", type=Path)
    args = parser.parse_args()
    try:
        runner = load_runner(resolve_runner_root(ROOT.parent / "opencode-eval-runner", args.runner_root))
        if args.check_stage:
            return check_stage(runner, args.directory)
        path = package_diagnostics(runner, args.directory)
    except Exception:
        # Integrity verification does not redact arbitrary host errors.
        print("Could not verify or package pilot diagnostics; retain the local directory.", file=sys.stderr)
        return 2
    print(f"Diagnostic archive (send this file): {path}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
