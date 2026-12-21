#!/usr/bin/env python3
"""Offline measurements of existing skill evaluations through the pinned runner."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_runner import load_runner
from eval_reporting import boundary_error

ROOT = Path(__file__).resolve().parents[1]


def _isolated_launch():
    return sys.flags.isolated


def main(argv=None):
    parser = argparse.ArgumentParser(description="Export offline metrics from an existing verified evaluation run.")
    parser.add_argument("run_directory", type=Path)
    parser.add_argument("--runner-root", type=Path,
                        help="Clean pinned checkout; default SKILLS_EVAL_RUNNER_ROOT or local sibling")
    parser.add_argument("--output", type=Path, help="JSON destination outside the source run (default stdout)")
    options = parser.parse_args(argv)
    if not _isolated_launch():
        print("launch with python3 -I -B or bun run eval:metrics", file=sys.stderr)
        return 2
    root = options.runner_root or Path(
        os.environ.get("SKILLS_EVAL_RUNNER_ROOT", str(ROOT.parent / "opencode-eval-runner"))
    )
    try:
        runner = load_runner(root)
    except ValueError as exc:
        # The existing loader provides fixed, actionable checkout diagnostics.
        print(f"eval metrics: {boundary_error(exc)}", file=sys.stderr)
        return 2
    try:
        runner.eval_metrics.write_metrics(options.run_directory, options.output, sys.stdout)
    except Exception as exc:
        # Do not disclose arbitrary retained private result or dependency data.
        print(f"eval metrics: cannot export verified measurements ({type(exc).__name__})",
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
