"""Package verified reader-comparison reports and original output; no inference."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_runner import load_runner, resolve_runner_root
from package_handoff import digest, read_file, require_directory, write_archive
from pilot_diagnostics import stage_diagnostics, stage_lines

ROOT = Path(__file__).resolve().parents[1]
TASKS = ("spec-b", "spec-a", "spec-s", "spec-as", "test-calibration")


def collect(runner, directory, tasks):
    require_directory(directory)
    files, summaries = {}, {}
    lines = ["# Architect document repair comparison", "",
             "Original responses, authored controls, and recorded judgments. Written plans only; no tests executed.",
             "Review the answers before sharing. The archive excludes raw logs, auth, and model catalogs.", ""]
    for task in tasks:
        path = directory / task
        if not path.exists():
            summaries[task] = {"status": "not-available"}
            lines.append(task + ": not available.")
            continue
        try:
            summary = stage_diagnostics(runner, path)
        except Exception:
            summaries[task] = {"status": "unverified"}
            lines.append(task + ": no verified finalized stage.")
            continue
        summaries[task] = summary
        lines.extend(stage_lines(task, summary))
        reports = sorted(directory.glob(task + "-report-*"))
        if len(reports) != 1:
            lines.append("  No unique report.")
            continue
        folder = reports[0]
        require_directory(folder)
        values = {n: read_file(folder / n) for n in ("results.md", "provenance.json", "answers.json")}
        meta, raw = (json.loads(values[n]) for n in ("provenance.json", "answers.json"))
        identity = (summary["run"], summary["manifest"])
        if (meta["schema"] != "portable-skills/downstream-reader-report/v1"
                or raw["schema"] != "idea/downstream-reader-answers/v1"
                or (meta["reader_run"], meta["reader_manifest_sha256"]) != identity
                or (raw["reader_run"], raw["reader_manifest_sha256"]) != identity
                or raw["producer_run"] != meta["producer_run"]
                or meta["report_sha256"] != digest(values["results.md"])
                or meta["answers_sha256"] != digest(values["answers.json"])):
            raise ValueError(task + " report or answer identity mismatch")
        expected = {c["source"]["evidence_id"]: c["classification"] for c in summary["cells"]}
        seen = {}
        for row in raw["records"]:
            for key in ("document", "response"):
                value = row[key]
                if row[key + "_sha256"] != (digest(value.encode()) if value is not None else None):
                    raise ValueError(task + " answer hash mismatch")
            if row["document_sha256"] != row["metadata"]["document_sha256"]:
                raise ValueError(task + " document identity mismatch")
            if row["source"]:
                ref = row["source"]["evidence_id"]
                if ref in seen:
                    raise ValueError(task + " duplicate answer")
                seen[ref] = row["classification"]
        if seen != expected:
            raise ValueError(task + " answers do not match the retained verdicts")
        files.update({f"{task}/{n}": value for n, value in values.items()})
    files["README.md"] = ("\n".join(lines) + "\n").encode()
    files["diagnostics.json"] = (json.dumps({"schema": "idea/reader-comparison-diagnostics/v1",
                                           "stages": summaries}, ensure_ascii=False, indent=2) + "\n").encode()
    return files


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("tasks", nargs="+", choices=TASKS)
    args = p.parse_args()
    directory = args.directory.resolve(strict=True)
    try:
        runner = load_runner(resolve_runner_root(ROOT.parent / "opencode-eval-runner"))
        path = write_archive(directory.with_name(directory.name + ".tar.gz"), collect(runner, directory, args.tasks))
    except Exception:
        print("Could not verify and publish reader comparison; retain local reports.", file=sys.stderr)
        return 2
    print(f"Reader comparison archive (send this file): {path}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
