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


def collect(directory):
    """Allowlist review files; bind each report to the original-answer export."""
    require_directory(directory / "originals")
    originals = read_file(directory / "originals" / "answers.json")
    answers = json.loads(originals)
    if answers["schema"] != "idea/original-answers/v1" or set(answers["readers"]) != set(TASKS):
        raise ValueError("Expected a complete Architect handoff original-answer export")
    verify_answers(answers["producer"])
    files = {"originals/answers.json": originals}
    for task in TASKS:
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
            "dimension": "actionability" if task == "three-way" else "specification",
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
    return files


def package(directory):
    require_directory(directory)
    directory = directory.resolve(strict=True)
    destination = directory.with_name(directory.name + ".tar.gz")
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"Archive already exists: {destination}")
    files = collect(directory)
    # Build privately and publish only the complete archive, without overwriting.
    with tempfile.NamedTemporaryFile(dir=directory.parent, prefix=".handoff-", delete=False) as temp:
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
    args = parser.parse_args()
    try:
        destination = package(args.handoff_directory)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"Could not package handoff: {exc}", file=sys.stderr)
        return 2
    print(f"Review archive (send this file): {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
