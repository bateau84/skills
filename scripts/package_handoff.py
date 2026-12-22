"""Package an existing Architect handoff for review, without model calls."""
import argparse
import hashlib
import io
import json
import os
import sys
import tarfile
import tempfile
from pathlib import Path

TASKS = ("three-way", "neutral", "specifier")
FOLLOWUP_TASKS = ("spec-calibration", "spec-b", "spec-a", "spec-s", "spec-as", "test-direct", "test-handoff")
QUALIFICATIONS = ("personal", "organization")


def digest(content):
    return hashlib.sha256(content).hexdigest()


def read_file(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")
    return path.read_bytes()


def require_directory(path):
    if path.is_symlink() or not path.is_dir():
        raise ValueError(f"Expected a directory: {path}")


def verify_answers(entries):
    for entry in entries:
        answer = entry["answer"]
        expected = None if answer is None else digest(answer.encode("utf-8"))
        if entry["sha256"] != expected:
            raise ValueError(f"Original answer hash mismatch: {entry['label']}")


def collect(directory, *, followup=False, evidence_only=False, originals_dir=None, assessment_dir=None):
    """Allowlist review files; bind each report to the original-answer export."""
    if evidence_only and not followup:
        raise ValueError("evidence-only packaging requires a Specifier follow-up")
    originals_dir = originals_dir or directory / "originals"
    require_directory(originals_dir)
    originals = read_file(originals_dir / "answers.json")
    answers = json.loads(originals)
    tasks = FOLLOWUP_TASKS if followup else TASKS
    if answers["schema"] != "idea/original-answers/v1" or set(answers["readers"]) != set(tasks):
        raise ValueError("Expected a complete Architect handoff original-answer export")
    verify_answers(answers["producer"])
    files = {"originals/answers.json": originals}
    for task in tasks:
        reader = answers["readers"][task]
        verify_answers(reader["answers"])
        reports = sorted(directory.glob(f"{task}-report-*"))
        if len(reports) != 1:
            raise ValueError(f"Expected exactly one {task} report directory; found {len(reports)}")
        report_dir = reports[0]
        require_directory(report_dir)
        report = read_file(report_dir / "results.md")
        provenance = read_file(report_dir / "provenance.json")
        meta = json.loads(provenance)
        expected = {
            "schema": "portable-skills/downstream-reader-report/v1",
            "dimension": "actionability" if task == "three-way" or task.startswith("test-") else "specification",
            "producer_run": answers["producer_run"],
            "producer_manifest_sha256": answers["producer_manifest"],
            "reader_run": reader["run"],
            "reader_manifest_sha256": reader["manifest"],
            "reader_packet_sha256": reader["packet"],
            "report_sha256": digest(report),
        }
        for key, value in expected.items():
            if meta.get(key) != value:
                raise ValueError(f"{task} report provenance mismatch: {key}")
        files[f"{task}/results.md"] = report
        files[f"{task}/provenance.json"] = provenance
    files["README.md"] = (
        "# Architect handoff review\n\n"
        "Read the results.md files in three-way (actionability calibration), "
        "neutral (neutral-reader specification), and specifier (professional handoff). "
        "Their provenance.json files retain recorded measurements and evidence references.\n\n"
        "originals/answers.json contains the original written producer and reader responses. "
        "Null answers are retained as missing evidence.\n\n"
        "This is a review bundle, not a replayable run or independent assessment. "
        "Source run artifacts and raw invocation logs are not included. "
        "Report and original-answer hashes and report-to-export identities were checked; "
        "the original sealed runs are needed for full evidence verification. "
        "Review the contents before sharing; model answers may contain private text.\n"
    ).encode("utf-8")
    if followup:
        for level in QUALIFICATIONS:
            reports = sorted(directory.glob(f"qual-{level}-report-*"))
            if len(reports) != 1:
                raise ValueError(f"Expected exactly one {level} qualification report")
            folder = reports[0]
            require_directory(folder)
            values = {name: read_file(folder / name)
                      for name in ("results.md", "provenance.json", "answers.json")}
            meta, raw = json.loads(values["provenance.json"]), json.loads(values["answers.json"])
            if (meta["schema"] != "portable-skills/qualification-report/v1"
                    or raw["schema"] != "idea/qualification-answers/v1"
                    or meta["report_sha256"] != digest(values["results.md"])
                    or meta["answers_sha256"] != digest(values["answers.json"])
                    or raw["source_run"] != meta["source_run"]
                    or raw["manifest_sha256"] != meta["manifest_sha256"]):
                raise ValueError(f"{level} qualification report provenance mismatch")
            files.update({f"qualification/{level}/{name}": content for name, content in values.items()})
        if evidence_only:
            files["README.md"] = (
                "# Specifier follow-up evidence\n\n"
                "All evaluation reports, original producer and reader answers, and qualification answers "
                "are included. No independent assessment or progression verdict is included. "
                "Read the individual results.md and provenance.json files. These are written evaluations, "
                "not implemented or executed tests. Report and answer hashes and report-to-export identities "
                "were checked. Full evidence verification requires the original local sealed runs. "
                "Review model-written text before sharing. No raw logs, provider config or model catalog are included.\n"
            ).encode("utf-8")
            return files
        assessment = assessment_dir or directory / "assessment"
        require_directory(assessment)
        body, raw = (read_file(assessment / name) for name in ("results.md", "provenance.json"))
        meta = json.loads(raw)
        if (meta["schema"] != "idea/independent-assessment/v1"
                or meta["run"] != answers["producer_run"] or meta["manifest"] != answers["producer_manifest"]
                or meta["report_sha256"] != digest(body) or type(meta["complete"]) is not bool
                or set(meta["readers"]) != set(tasks)):
            raise ValueError("assessment report provenance mismatch or incomplete assessment")
        for task in tasks:
            for key in ("run", "manifest", "packet"):
                if meta["readers"][task][key] != answers["readers"][task][key]:
                    raise ValueError(f"assessment reader provenance mismatch: {task}")
        for level in QUALIFICATIONS:
            q = json.loads(files[f"qualification/{level}/provenance.json"])
            if meta["qualifications"][level] != {"run": q["source_run"], "manifest": q["manifest_sha256"],
                                                    "packet": q["packet_sha256"]}:
                raise ValueError(f"assessment qualification provenance mismatch: {level}")
        files.update({"assessment/results.md": body, "assessment/provenance.json": raw})
        stages = {"discovery", "effectiveness", "conformance", "adjudication"}
        if (not set(meta["stage_sha256"]) <= stages
                or meta["complete"] != ("adjudication" in meta["stage_sha256"])
                or (meta["complete"] and set(meta["stage_sha256"]) != stages)):
            raise ValueError("Assessment stage provenance mismatch")
        for stage in meta["stage_sha256"]:
            original = read_file(assessment / (stage + ".txt"))
            if digest(original) != meta["stage_sha256"][stage]:
                raise ValueError(f"Assessment text hash mismatch: {stage}")
            files[f"assessment/{stage}.txt"] = original
        files["README.md"] = (
            "# Specifier follow-up review\n\n"
            "Start with assessment/results.md (independent focused discovery, evaluation, conformance "
            "and adjudication, when available). An incomplete assessment states that no progression verdict "
            "is available. qualification/ contains the two interviews, their original answers and "
            "reports. spec-calibration is the control-only neutral run; spec-b/a/s/as are the four "
            "recipient treatments, always on unchanged producer documents. test-direct and test-handoff "
            "compare test designs from those documents and the combined Specifier responses alone. "
            "These are written plans, not executed tests. Original producer and reader responses are in "
            "originals/answers.json. Each report retains its own provenance and verdicts. "
            "Review model-written text before sharing. This bundle is not a replayable sealed run.\n"
        ).encode("utf-8")
    return files


def package(directory, *, followup=False, evidence_only=False, originals_dir=None, assessment_dir=None, destination=None):
    require_directory(directory)
    directory = directory.resolve(strict=True)
    destination = destination or directory.with_name(directory.name + ("-evidence.tar.gz" if evidence_only else ".tar.gz"))
    files = collect(directory, followup=followup, evidence_only=evidence_only,
                    originals_dir=originals_dir, assessment_dir=assessment_dir)
    return write_archive(destination, files)


def write_archive(destination, files):
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"Archive already exists: {destination}")
    # Build privately and publish only the complete archive, without overwriting.
    with tempfile.NamedTemporaryFile(dir=destination.parent, prefix=".handoff-", delete=False) as temp:
        temporary = Path(temp.name)
    try:
        with tarfile.open(temporary, "w:gz") as archive:
            for name, content in sorted(files.items()):
                member = tarfile.TarInfo(name)
                member.size = len(content)
                member.mode = 0o600
                archive.addfile(member, io.BytesIO(content))
        os.link(temporary, destination)
    finally:
        temporary.unlink()
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handoff_directory", type=Path)
    parser.add_argument("--specifier-followup", action="store_true", help="Package the complete Specifier pilot")
    parser.add_argument("--evidence-only", action="store_true", help="Package Specifier evidence without requiring assessment")
    parser.add_argument("--originals-dir", type=Path, help="Separate verified answer export directory")
    parser.add_argument("--assessment-dir", type=Path, help="Separate assessment report directory")
    parser.add_argument("--destination", type=Path, help="New archive path; never overwrite")
    args = parser.parse_args()
    try:
        destination = package(args.handoff_directory, followup=args.specifier_followup,
                              evidence_only=args.evidence_only, originals_dir=args.originals_dir,
                              assessment_dir=args.assessment_dir, destination=args.destination)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"Could not package handoff: {exc}", file=sys.stderr)
        return 2
    print(f"Review archive (send this file): {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
