"""Acquire one validated model catalog using the pinned runner's normal precedence."""
import argparse
import hashlib
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_runner import load_runner, resolve_runner_root

ROOT = Path(__file__).resolve().parents[1]


def snapshot_catalog(runner, destination, source=None):
    # Use the same validated source selection as a normal live runner call:
    # explicit override, OPENCODE_EVAL_RUNNER_MODELS, or fresh catalog fetch.
    with runner.model_catalog.pinned_model_catalog(source) as snapshot:
        raw = snapshot.read_bytes()
        with os.fdopen(os.open(destination, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as out:
            out.write(raw)
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--runner-root", type=Path)
    args = parser.parse_args()
    try:
        runner = load_runner(resolve_runner_root(ROOT.parent / "opencode-eval-runner", args.runner_root))
        sha = snapshot_catalog(runner, args.destination, args.source)
    except Exception:
        print("Could not acquire validated model catalog; check runner/catalog source.", file=sys.stderr)
        return 2
    print(f"Pilot model catalog pinned (sha256 {sha}).", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
