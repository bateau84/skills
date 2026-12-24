#!/usr/bin/env python3
"""Optional paired skill eval tooling. Launch with python3 -I -B."""
from __future__ import annotations

import argparse
import json
import os
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

# -I removes cwd/PYTHONPATH. Add only this known project implementation root.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_cases import blind_rubric_warnings, discover, digest, strict_json, load_response_matrix_packet
from eval_profile import METADATA_SCHEMA, SkillsComparison, SkillsProfile, compile_provider_settings, reasoning_control, sanitized_environment
from eval_quality import judge_relationship, public_axes
from eval_runner import RUNNER_REVISION, load_runner, resolve_runner_root, verify_image
from eval_reporting import EvalReporter, boundary_error, invocation_return_state, terminal_text
from eval_matrix_debug import MatrixDebug, host_detail
from eval_matrix_report import load_cases as load_matrix_cases, publish as publish_matrix_report, analyze as analyze_matrix_case
from eval_markdown import LATEST_NAME, ReportPublicationError, publish_report, read_report_evidence, validate_latest_destination

ROOT = Path(__file__).resolve().parents[1]


def check_blind_rubric(data, options):
    for label in blind_rubric_warnings(data, options.judge_circumstances):
        print(f"Blind judge preflight {terminal_text(data['source_id'], 100)} {label} — "
              "check whether the rubric supplies the referenced facts. "
              "The judge cannot see the prompt or common instruction.", file=sys.stderr)


def parser():
    p = argparse.ArgumentParser(description="Explicit-load paired skill evals using the pinned external runner; live calls spend inference.")
    p.add_argument("--judge-circumstances", action="store_true",
                   help="Judge only the answer, self-contained rubric and shared restrictions. Withhold task and treatment instructions.")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="List fixtures; never invokes models")
    mode.add_argument("--validate", action="store_true", help="Validate fixture corpus; never invokes models")
    mode.add_argument("--harness-test", action="store_true", help="Run provider-free stdlib tests (including pinned API integration)")
    mode.add_argument("--qualification-plan", action="store_true", help="Plan selected professional interview questions without inference")
    mode.add_argument("--qualification-report", type=Path, help="Read a finalized qualification run and generate a report")
    mode.add_argument("--matrix-plan", action="store_true", help="Plan an explicit role/skill content matrix without preparation or inference")
    mode.add_argument("--probe", action="store_true", help="Check existing immutable images without provider inference or acquisition")
    mode.add_argument("--matrix-debug-run", type=Path, help="Read-only bounded diagnostics from an existing finalized matrix run; no inference")
    mode.add_argument("--matrix-report", type=Path, help="Generate a prose report from an existing finalized matrix run; optional analyst inference")
    mode.add_argument("--matrix-reader-run", type=Path, help="Assess comprehension or actionability of answers in an existing finalized matrix run")
    p.add_argument("--independent-assessment", type=Path, metavar="AGENTS_ROOT",
                   help="With --matrix-report, verify Architect evidence and plan four calls. Supply --report-model to execute.")
    p.add_argument("--assessment-focus", action="append", default=[], metavar="CELL",
                   help="Keep original responses for a producer label like AST#1 and associated readers")
    p.add_argument("--assessment-export", type=Path, metavar="DIR",
                   help="Export original verified answers to a fresh private directory without inference")
    p.add_argument("--assessment-qualification", nargs=2, action="append", default=[], metavar=("LEVEL", "RUN"),
                   help="Include verified Specifier personal/organization interview in assessment")
    p.add_argument("--assessment-reader", nargs=2, action="append", default=[], metavar=("KIND", "RUN"),
                   help="Include a verified downstream run in the independent assessment")
    analysis = p.add_mutually_exclusive_group()
    analysis.add_argument("--report-model", help="Analyst provider/model; defaults to judge model for live matrices; explicit for retained-run inference")
    analysis.add_argument("--no-report-inference", action="store_true", help="Write recorded observations only, without a separate analyst invocation")
    p.add_argument("--report-reasoning", help="Reasoning control for the optional report model")
    output = p.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="Live JSONL events with artifact/report locations; human notices on stderr")
    output.add_argument("--verbose", "--debug", action="store_true", help="Live human results plus bounded attempt/preflight diagnostics (no payload dumps)")
    p.add_argument("--rejudge-source", type=Path, help="Reuse a finalized reader or qualification run with judge routing failures; no new target calls")
    p.add_argument("--qualification-packet", type=Path, help="Explicit professional qualification interview JSON")
    p.add_argument("--qualification-role", type=Path, help="Current role Markdown body for qualification")
    p.add_argument("--qualification-candidate", type=Path, help="Optional revised role Markdown body for qualification")
    p.add_argument("--matrix-packet", type=Path, help="Curated explicit response-matrix-packet/v1 JSON; requires --matrix-role or --matrix-report")
    p.add_argument("--matrix-recover", type=Path, metavar="RUN",
                   help="Explicit one-shot recovery of matrix WebSocket 1006 gaps in a separate report")
    p.add_argument("--matrix-role", type=Path, help="Explicit agent Markdown body for response-only content matrix")
    p.add_argument("--matrix-supplemental", help="One distinct installed supplemental skill for eight-treatment content matrix")
    p.add_argument("--reader-role", type=Path, help="Specification charter (v3 also loads behavioral-spec; v5 role alone)")
    p.add_argument("--reader-skill", choices=("behavioral-spec",), help="Explicit v5 reader skill treatment")
    p.add_argument("--reader-from-specification", nargs=3, metavar=("RUN", "PACKET", "ROLE"),
                   help="Test design from a verified v5 role+skill specification run rather than the producer")
    p.add_argument("--reader-controls-only", action="store_true", help="Run only authored calibration inputs")
    p.add_argument("--reader-focus", action="append", default=[], metavar="TREATMENT#ITERATION",
                   help="Select original generated reader inputs while preserving authored controls")
    p.add_argument("--reader-packet", type=Path, help="Fixed question/rubric packet bound to the source matrix packet")
    reader = p.add_mutually_exclusive_group()
    reader.add_argument("--reader-plan", action="store_true", help="Verify source and plan downstream reader calls without provider inference")
    reader.add_argument("--reader-report", type=Path, help="Rebuild report from an existing verified reader run without new inference")
    p.add_argument("--runner-root", type=Path, help="Exact clean checkout; default SKILLS_EVAL_RUNNER_ROOT or pinned worktree from local sibling")
    p.add_argument("--cases", help="Comma-separated canonical IDs or skill:source-id selectors")
    p.add_argument("--target", "--skills", dest="target", help="Comma-separated skill names; optionally intersect --cases")
    p.add_argument("--all", action="store_true", help="Explicitly select all cases in selected targets (or entire corpus)")
    p.add_argument("--target-kind", choices=("skill",), default="skill")
    p.add_argument("--comparison", choices=("skill", "revision", "assessment", "qa"), default="skill",
                   help="skill: no skill vs practitioner; revision: old vs current practitioner; assessment/qa: practitioner vs selected companion")
    p.add_argument("--baseline-skill-root", type=Path, help="Old skills checkout root, required only with --comparison revision")
    p.add_argument("--target-transport", choices=("opencode",), default="opencode")
    p.add_argument("--model", help="Required live target model ID: provider/model (for example openai/gpt-6.1)")
    p.add_argument("--judge-model", help="Explicit judge provider/model ID; choose a different underlying model for comparative evidence")
    p.add_argument("--allow-same-model-judge", action="store_true",
                   help="Explicitly allow target-model judging for a bounded regression run; does not establish independent judging")
    p.add_argument("--judge-transport", choices=("opencode", "github-copilot-cli"), default="opencode")
    for name in ("reasoning", "target-reasoning", "judge-reasoning"):
        p.add_argument("--" + name)
    p.add_argument("--iterations", type=int, default=1)
    p.add_argument("--parallel", type=int, default=1, help="Bounded concurrent pairs; sides always sequential; >=1")
    p.add_argument("--transport-retries", type=int, default=0, help="0–5; runner replay-safe provider.no-route/Model unavailable policy only")
    p.add_argument("--timeout-seconds", "--inner-timeout", dest="timeout_seconds", type=int, default=240)
    p.add_argument("--container-timeout", "--outer-timeout", dest="container_timeout", type=int, default=300)
    p.add_argument("--engine", choices=("auto", "podman", "docker"), default="auto")
    p.add_argument("--network", help="OCI network mode; live networking is not an offline eval; host weakens isolation")
    p.add_argument("--image", "--opencode-image", dest="opencode_image", help="Required immutable full local OpenCode image ID/digest")
    p.add_argument("--copilot-image", help="Immutable local Copilot judge image ID/digest")
    p.add_argument("--artifact-dir", "--output", dest="artifact_dir", type=Path, help="Fresh single-run directory; default .skill-evals/<run-id>")
    p.add_argument("--provider-config", type=Path, help="V2 provider-only JSON; runtime policy/config inheritance is forbidden")
    for name in ("auth", "database", "models-catalog"):
        p.add_argument("--" + name, type=Path)
    p.add_argument("--env", action="append", default=[], help="Intentional extra provider env variable name; never logs values")
    return p


def csv(value, label):
    if value is None:
        return ()
    values = tuple(s.strip() for s in value.split(","))
    if not all(values):
        raise ValueError(f"{label} contains an empty selector")
    return values


def select(cases, options):
    targets, selectors = csv(options.target, "--target/--skills"), csv(options.cases, "--cases")
    unknown = set(targets) - {c.skill for c in cases}
    if unknown:
        raise ValueError("unknown skill target(s): " + ", ".join(sorted(unknown)))
    candidates = tuple(c for c in cases if not targets or c.skill in targets)
    known = {s for c in candidates for s in c.selectors}
    unknown = set(selectors) - known
    if unknown:
        raise ValueError("unknown case selector(s) for selected targets: " + ", ".join(sorted(unknown)))
    if not (targets or selectors or options.all):
        raise ValueError("explicit --cases, --target/--skills, or --all required; --target-kind skill is NOT selection")
    selected = tuple(c for c in candidates if options.all or not selectors or set(selectors).intersection(c.selectors))
    if not selected:
        raise ValueError("selection matched no cases")
    return selected


def validate_comparison(options):
    if options.comparison == "revision":
        source = options.baseline_skill_root
        if source is None:
            raise ValueError("revision comparison requires --baseline-skill-root")
        if source.is_symlink() or not source.is_dir() or not (source / "skills").is_dir():
            raise ValueError("baseline-skill-root must be a real skills checkout directory")
    elif options.baseline_skill_root is not None:
        raise ValueError("--baseline-skill-root is only valid with --comparison revision")


def validate_live(options, selected):
    validate_comparison(options)
    def validate_model_id(value, option):
        if not value or not value.strip() or value != value.strip():
            raise ValueError(f"live execution requires explicit {option} provider/model ID (for example openai/gpt-6.1)")
        provider, separator, model = value.partition("/")
        if not separator or not provider or not model or any(c.isspace() for c in value):
            raise ValueError(f"{option} must be a qualified provider/model ID (for example openai/gpt-6.1); got an unqualified or malformed ID")

    validate_model_id(options.model, "--model")
    if options.judge_model is not None:
        validate_model_id(options.judge_model, "--judge-model")
    relationship = judge_relationship(options.model, options.judge_model or options.model)
    if relationship == "same-model-selector" and not options.allow_same_model_judge:
        raise ValueError("choose a distinct --judge-model provider/model or explicitly use --allow-same-model-judge for regression checks")
    if not selected:
        raise ValueError("empty live selection")
    for name in ("iterations", "parallel", "timeout_seconds"):
        if getattr(options, name) < 1:
            raise ValueError(f"{name} must be >=1")
    if not 0 <= options.transport_retries <= 5:
        raise ValueError("transport-retries must be 0–5")
    if options.container_timeout < max(300, options.timeout_seconds + 60):
        raise ValueError("outer timeout must be >=300 and at least inner timeout +60 seconds")
    if options.judge_transport != "opencode" and not options.judge_model:
        raise ValueError("cross-transport judge requires explicit --judge-model")
    for name in ("reasoning", "target_reasoning", "judge_reasoning", "judge_model"):
        value = getattr(options, name)
        if value is not None and (not value.strip() or value != value.strip()):
            raise ValueError(f"{name} must be nonempty without surrounding whitespace")
    if "#" in options.model and (options.target_reasoning or options.reasoning):
        raise ValueError("target model#variant conflicts with explicit reasoning")
    if "#" in (options.judge_model or options.model) and (options.judge_reasoning or options.reasoning):
        raise ValueError("judge model#variant conflicts with explicit reasoning")


def call_budget(case_count, options):
    pairs = case_count * options.iterations
    return {"pairs": pairs, "nominal_target_calls": pairs * 2, "nominal_judge_calls": pairs * 2,
            "maximum_target_calls": pairs * 2 * (options.transport_retries + 1),
            "maximum_judge_calls": pairs * 2 * (options.transport_retries + 1)}


def runner_root(options):
    return resolve_runner_root(ROOT.parent / "opencode-eval-runner", options.runner_root)


def freeze_environment(options):
    # Resolve intentional seeds BEFORE dropping inherited runtime-control env.
    for attr, env in (("auth", "OPENCODE_EVAL_RUNNER_AUTH"), ("database", "OPENCODE_EVAL_RUNNER_DB"), ("models_catalog", "OPENCODE_EVAL_RUNNER_MODELS")):
        value = getattr(options, attr) or os.environ.get(env)
        if value:
            try:
                path = Path(value).expanduser().resolve(strict=True)
            except (OSError, RuntimeError) as exc:
                if attr == "models_catalog":
                    raise ValueError("model catalog source is unavailable; check --models-catalog or OPENCODE_EVAL_RUNNER_MODELS") from None
                raise
            if not path.is_file():
                if attr == "models_catalog":
                    raise ValueError("model catalog source is unavailable; check --models-catalog or OPENCODE_EVAL_RUNNER_MODELS")
                raise ValueError(f"{attr} seed is not a file")
            setattr(options, attr, path)
    clean = sanitized_environment(dict(os.environ), tuple(options.env))
    os.environ.clear()
    os.environ.update(clean)


def execute_pair(runner, baseline, candidate, job, run_id, invoker=None, reporter=None):
    with ExitStack() as stack:
        bp = stack.enter_context(baseline.prepare(job.case, job.iteration))
        cp = stack.enter_context(candidate.prepare(job.case, job.iteration))
        if baseline.options.comparison != "revision" and bp["practitioner_files"] != cp["practitioner_files"]:
            raise ValueError("skill working-tree bytes changed during pair preparation; no inference started")
        retry = runner.eval_execute.TransientProviderRetryPolicy()
        sides = []
        for profile, prepared in ((baseline, bp), (candidate, cp)):
            sides.append(runner.eval_paired.PairedSideExecution(
                case=job.case, prepared=prepared, target_spec=profile.target_spec(job.case, prepared),
                evidence_requirement=profile.target_evidence_requirement(job.case, prepared), profile=profile,
                project_metadata=profile.artifact_metadata(job.case, prepared),
                target_retry_policy=retry, judge_retry_policy=retry,
                target_max_attempts=profile.options.transport_retries + 1,
                judge_max_attempts=profile.options.transport_retries + 1,
            ))
        invoke = invoker or runner.eval_execute.invoke_once
        if reporter is not None:
            roles = {prepared[phase]: (side, phase) for side, prepared in (("baseline", bp), ("candidate", cp))
                     for phase in ("target", "judge")}
            attempts = {}
            def reporting_invoker(spec):
                side, phase = roles[spec.workspace]
                key = (side, phase)
                attempts[key] = attempts.get(key, 0) + 1
                # Progress describes entry into the invocation boundary, not a
                # completed provider request or an evidence-backed result.
                reporter.invocation(job.case.id, job.iteration, side, phase, attempts[key])
                started = perf_counter()
                try:
                    reply = invoke(spec)
                except Exception:
                    reporter.invocation_finished(job.case.id, job.iteration, side, phase, attempts[key],
                                                 max(0.0, perf_counter() - started), "raised")
                    raise
                elapsed = max(0.0, perf_counter() - started)
                reporter.invocation_finished(job.case.id, job.iteration, side, phase, attempts[key],
                                             elapsed, invocation_return_state(reply))
                return reply
        else:
            reporting_invoker = invoke
        result = runner.eval_paired.run_paired_evaluation(
            run_id=run_id, iteration=job.iteration, baseline=sides[0], candidate=sides[1],
            comparison_extension=SkillsComparison(runner),
            target_invoker=reporting_invoker,
            judge_invoker=reporting_invoker,
        )
        return runner.eval_paired.build_paired_eval_artifact(result)


def summarize(runner, artifacts):
    records = []
    for raw in artifacts:
        artifact = runner.eval_artifacts.validate_paired_eval_artifact(raw)
        sides = artifact["sides"]
        treatment = all(any(check["name"] == "treatment-integrity" and check["status"] == "pass"
                            for check in sides[s]["deterministic_checks"]) for s in ("baseline", "candidate"))
        comparison = artifact["comparison"]
        complete = (treatment and all(sides[s]["classification"] != "non-evidence" for s in sides)
                    and comparison["status"] == "compared"
                    and comparison["decision"]["data"]["treatment_integrity"] is True)
        record = {"case": artifact["case"], "iteration": artifact["iteration"],
                  "paired_artifact_evidence_id": artifact["paired_artifact_evidence_id"],
                  "baseline": sides["baseline"]["classification"], "candidate": sides["candidate"]["classification"],
                  "candidate_absolute_pass": sides["candidate"]["classification"] == "pass",
                  "complete_pair_evidence": complete, "comparison": comparison,
                  "failure_codes": {s: {
                      phase: [attempt["failure"]["code"] for attempt in sides[s][phase]["attempts"] if attempt["failure"]]
                      for phase in ("target", "judge")} for s in sides},
                  "judge_contract_failures": {s: sides[s]["judge"].get("contract_failure", {}).get("code") for s in sides},
                  "checks": {s: sides[s]["deterministic_checks"] for s in sides},
                  "timing": {s: sides[s]["timing"] for s in sides},
                  "attempts": {s: {phase: len(sides[s][phase]["attempts"]) for phase in ("target", "judge")} for s in sides}}
        # Add independent per-side axes only when the saved semantics contain
        # them. Legacy artifacts retain their original summary shape on replay.
        semantics = {s: sides[s]["judge"]["semantic"] for s in sides}
        if any(value and "scores" in value["data"] for value in semantics.values()):
            record["scores"] = {s: public_axes(value["data"].get("scores")) if value else {}
                                for s, value in semantics.items()}
        records.append(record)
    return {"schema": "portable-skills/eval-summary/v1", "pairs": records,
            "complete_pairs": sum(r["complete_pair_evidence"] for r in records),
            "candidate_passes": sum(r["candidate_absolute_pass"] for r in records),
            "all_pass": bool(records) and all(r["candidate_absolute_pass"] and r["complete_pair_evidence"] for r in records),
            "cost": "not-estimated; nominal/maximum invocation counts are spend bounds, not token or monetary cost"}


def run_plan(root, runner, options, plan, providers, invoker=None, reporter=None, *, report_root=None):
    # Prepare metadata and runner-owned path identities BEFORE claiming a run.
    # This store value is only a pure path builder until the actual claim below.
    # Malformed input/preflight never fabricates an evaluation report.
    options.artifact_dir = artifact_directory(root, options, plan.run_id)
    path = options.artifact_dir
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("artifact directory must not traverse symlinks")
    store = runner.eval_artifacts.RunArtifactStore(path, plan.run_id)
    identities = [runner.eval_artifacts.artifact_identity_for_job(plan.run_id, job) for job in plan.jobs]
    manifest = {
        "schema": runner.eval_artifacts.EVAL_RUN_SCHEMA, "run_id": plan.run_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "selection": {"cases": [j.case.id for j in plan.jobs], "explicit": True}, "iterations": options.iterations,
        "concurrency": {"standard": 0, "runtime": min(options.parallel, len(plan.jobs))},
        "jobs": [{"case": j.case.id, "iteration": j.iteration, "artifact": store.paired_job_relative_path(i).as_posix()}
                 for j, i in zip(plan.jobs, identities)], "summary": {"status": "running"},
        "project_metadata": {"schema": METADATA_SCHEMA, "runner_revision": RUNNER_REVISION,
                             "implementation_sha256": {p.name: digest(p.read_bytes()) for p in sorted((root / "scripts").glob("*.py"))},
                              "repository_head": runner_git_head(root), "working_tree_bytes": True,
                              "report_sources": [{"case": j.case.id, "source_id": j.case.project_data["source_id"],
                                                  "source": j.case.metadata["source"], "source_sha256": j.case.metadata["source_sha256"]}
                                                 for j in plan.jobs],
                              "report_controls": {"comparison": options.comparison,
                                   "model": options.model, "target_transport": options.target_transport,
                                  "judge_model": options.judge_model or options.model, "judge_transport": options.judge_transport,
                                  "judge_relationship": judge_relationship(options.model, options.judge_model or options.model),
                                  "reasoning": reasoning_control(options.model, options.target_reasoning or options.reasoning),
                                  "judge_reasoning": reasoning_control(options.judge_model or options.model, options.judge_reasoning or options.reasoning),
                                  "parallel": options.parallel, "inner_timeout": options.timeout_seconds,
                                  "outer_timeout": options.container_timeout, "transport_retries": options.transport_retries,
                                  "engine": options.engine, "network": options.network or "engine-default-live",
                                  "sampling": "provider-default/uncontrolled"},
                              "budget": call_budget(len({j.case.id for j in plan.jobs}), options)},
    }
    sanitizer = runner.evidence_safety.Sanitizer.from_runtime(
        os.environ, json_sources=[options.auth or runner.cli.default_auth_path(),
                                  *([options.provider_config] if options.provider_config else [])],
        database_sources=[options.database or runner.cli.default_database_path()],
        model_catalog_sources=[options.models_catalog] if options.models_catalog else [])
    # report_root is injectable filesystem I/O for provider-free tests, not a CLI
    # option. Normal commands always use the repository root, never the cwd.
    latest_root = Path(report_root or root).resolve(strict=True)
    validate_latest_destination(latest_root)
    store = runner.eval_artifacts.claim_run_artifact_directory(options.artifact_dir, plan.run_id)
    if any(p != store.owner_path for p in store.root.iterdir()):
        raise ValueError("evaluation run already has history; use a fresh artifact directory")
    store.write_run_manifest(manifest)
    options.latest_report_path = latest_root / LATEST_NAME

    def publish():
        try:
            options.report_path = publish_report(runner, store, identities, manifest, summarize, sanitizer, latest_root=latest_root)
        except ReportPublicationError as exc:
            # The output failure must not hide valid evaluation evidence, but it
            # also must not promote an in-memory or now-tampered summary. Reread
            # ownership, every included pair/hash and the aggregate once more.
            _, _, verified, incomplete = read_report_evidence(runner, store, identities, manifest, summarize)
            evaluation_code = None if incomplete else 2 if verified["orchestration_errors"] else 0 if verified["all_pass"] else 1
            if reporter is not None:
                reporter.summary(verified, len(plan.jobs), store.root, report_path=exc.retained_report,
                                 publication=exc.presentation(), evaluation_finalized=not incomplete,
                                 evaluation_exit_code=evaluation_code)
            raise
    try:
        if reporter is not None:
            reporter.start(plan, options, artifact_dir=store.root, latest_report_path=options.latest_report_path)
        outcome = _run_claimed_plan(root, runner, options, plan, providers, store, identities, manifest, invoker, reporter)
    except Exception:
        # Recovery reads only existing verified artifacts. A still-running manifest
        # cannot be promoted into complete run proof; publication fails closed if
        # storage/ownership/integrity cannot be established.
        publish()
        if reporter is not None:
            reporter.report(options.report_path, artifact_dir=store.root, latest_report_path=options.latest_report_path)
        raise
    publish()
    return outcome


def _run_claimed_plan(root, runner, options, plan, providers, store, identities, manifest, invoker, reporter):
    baseline = SkillsProfile(root, runner, options, "baseline", providers)
    candidate = SkillsProfile(root, runner, options, "candidate", providers)
    for profile in (baseline, candidate):
        runner.eval_api.validate_eval_profile(profile)

    def execute(item):
        job, identity = item
        artifact = execute_pair(runner, baseline, candidate, job, plan.run_id, invoker, reporter)
        store.write_paired_job_artifact(identity, artifact)
        durable = store.read_paired_job_artifact(identity)
        if durable["paired_artifact_evidence_id"] != artifact["paired_artifact_evidence_id"]:
            raise ValueError("durable pair differs from just-written evidence")
        return durable

    errors = []
    # Capture completion/failure for every selected job; never cancel on a
    # behavioral negative. Pair sides remain sequential inside the runner.
    with ThreadPoolExecutor(max_workers=options.parallel) as pool:
        futures = {pool.submit(execute, item): item[0] for item in zip(plan.jobs, identities)}
        for future in as_completed(futures):
            job = futures[future]
            try:
                artifact = future.result()
                if reporter is not None:
                    record = summarize(runner, [artifact])["pairs"][0]
                    reporter.pair(runner, artifact, record)
            except Exception as exc:
                error = {"case": job.case.id, "iteration": job.iteration, "error_type": type(exc).__name__}
                errors.append(error)
                if reporter is not None:
                    reporter.orchestration_error(error)
    # Preserve plan order in durable summaries/JSON even though human progress
    # and verified-pair events now report in completion order.
    job_order = {(j.case.id, j.iteration): i for i, j in enumerate(plan.jobs)}
    errors.sort(key=lambda e: job_order[e["case"], e["iteration"]])
    # Re-read again immediately before summary; storage validates nested and pair
    # identities/hashes. No summary relies on the transient in-memory outcome.
    artifacts = [store.read_paired_job_artifact(identity) for identity in identities
                 if not any(e["case"] == identity.case_id and e["iteration"] == identity.iteration for e in errors)]
    summary = summarize(runner, artifacts)
    summary["orchestration_errors"] = errors
    if len(artifacts) != len(plan.jobs) or errors:
        summary["all_pass"] = False
    manifest["summary"] = summary
    store.write_run_manifest(manifest)
    durable = store.read_run_manifest()["summary"]
    if durable != summary:
        raise ValueError("durable summary mismatch")
    return (2 if errors else 0 if durable["all_pass"] else 1), durable


def runner_git_head(root):
    import subprocess
    return subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()


def artifact_directory(root, options, run_id):
    root = Path(root).absolute()
    path = options.artifact_dir or root / ".skill-evals" / run_id
    if not path.is_absolute():
        path = root / path
    if any(path.resolve().is_relative_to(p) for p in (root / "skills", root / "evaluations" / "selective-enrichment")):
        raise ValueError("output must not contaminate skill directories or historical evidence")
    return path


def run_probe(root, runner, options, case, probe=None):
    from eval_probe import probe_configs
    run_id = "probe-" + uuid.uuid4().hex
    path = artifact_directory(root, options, run_id)
    options.artifact_dir = path
    store = runner.eval_artifacts.claim_run_artifact_directory(path, run_id)
    summary = {"schema": "portable-skills/probe/v1", "status": "running", "observations": {},
               "provider_calls": 0, "credential_mounts": False, "network": "none"}
    manifest = {
        "schema": runner.eval_artifacts.EVAL_RUN_SCHEMA, "run_id": run_id,
        "created_at": datetime.now(timezone.utc).isoformat(), "selection": {"case": case.id},
        "iterations": 1, "concurrency": {"standard": 0, "runtime": 1}, "jobs": [], "summary": summary,
        "project_metadata": {"schema": METADATA_SCHEMA, "runner_revision": RUNNER_REVISION,
                             "target_image": options.target_image_proof, "case": case.metadata,
                             "implementation_sha256": {p.name: digest(p.read_bytes()) for p in sorted((root / "scripts").glob("*.py"))}},
    }
    store.write_run_manifest(manifest)
    print("Probe artifacts: " + terminal_text(store.root, 800), file=sys.stderr, flush=True)
    def record(side, observation):
        summary["observations"][side] = observation
        store.write_run_manifest(manifest)
    try:
        summary["configs"] = (probe or probe_configs)(root, runner, options, case, record)
        summary["status"] = "verified"
    except Exception as exc:
        summary.update(status="failed", error_type=type(exc).__name__, error=str(exc))
        store.write_run_manifest(manifest)
        if store.read_run_manifest()["summary"] != summary:
            raise ValueError("failed probe durable manifest mismatch") from exc
        # Probe callbacks/host parsers can fail with raw private payloads. Keep
        # those in the unchanged private manifest, not an exception sent to CLI.
        print("retained probe evidence: " + terminal_text(store.run_manifest_path, 800), file=sys.stderr)
        raise ValueError("provider-free probe failed; retained probe evidence") from exc
    store.write_run_manifest(manifest)
    durable = store.read_run_manifest()
    if durable != manifest or store.run_manifest_path.stat().st_mode & 0o777 != 0o600:
        raise ValueError("probe durable manifest/permissions mismatch")
    return {"artifact": str(store.run_manifest_path), "summary": durable["summary"]}


def report_matrix(root, runner, options, source, fixtures, providers, *, destination=None):
    metrics, groups = load_matrix_cases(runner, source, fixtures)
    destination = destination or artifact_directory(root, options, "report-" + uuid.uuid4().hex)
    analyst = None
    if options.report_model:
        print(f"Matrix analysis: at most {len(groups)} additional model invocation(s); no target/judge reruns.", flush=True)
        analyst = lambda group: analyze_matrix_case(runner, options, providers, group)
    from eval_matrix_recovery import package_report
    failures = publish_matrix_report(source, destination, metrics, groups, analyst=analyst)
    package_report(runner, source, destination, metrics, groups)
    print(f"Matrix report: {destination / 'results.md'}", flush=True)
    if failures:
        print(f"Analytical synthesis unavailable for {failures} case(s); recorded observations retained.", file=sys.stderr)
    return 2 if failures else 0


def validate_report_options(options):
    if options.report_reasoning is not None and not options.report_model:
        raise ValueError("--report-reasoning requires --report-model")
    if options.report_model is not None:
        model = options.report_model
        provider, sep, name = model.partition("/")
        if not provider or not sep or not name or any(c.isspace() for c in model):
            raise ValueError("--report-model requires a qualified provider/model ID")
        if options.report_reasoning is not None and (not options.report_reasoning.strip()
                or options.report_reasoning != options.report_reasoning.strip() or "#" in model):
            raise ValueError("invalid --report-reasoning or model variant conflict")
        if options.timeout_seconds < 1 or options.container_timeout < max(300, options.timeout_seconds + 60):
            raise ValueError("outer timeout must be >=300 and at least inner timeout +60 seconds")


def qualification_command(root, options, catalog_lifetime):
    """Separate from skill evaluation; share provider setup and generic runner."""
    import eval_qualification as qual
    if (not options.qualification_packet or options.matrix_role or options.matrix_packet or options.matrix_supplemental
            or options.matrix_plan or options.matrix_report or options.matrix_debug_run or options.probe
            or options.harness_test or options.json or options.verbose or options.target or options.baseline_skill_root
            or options.comparison != "skill" or options.judge_transport != "opencode" or options.parallel != 1):
        raise ValueError("qualification requires an explicit packet, OpenCode judge and sequential execution; no skill/matrix options")
    packet = qual.load_packet(options.qualification_packet)
    if options.list or options.validate:
        if options.rejudge_source:
            raise ValueError("rejudge requires a qualification selection or plan")
        if options.qualification_role or options.qualification_candidate or options.report_model or options.artifact_dir:
            raise ValueError("qualification list and validation accept packet and selection only")
        questions = (qual.select_questions(packet, csv(options.cases, "--cases"), options.all)
                     if options.cases or options.all else packet["questions"])
        if options.list:
            for q in questions:
                print(f"{q['id']}\t{q['qualification']}\t{q['set']}")
        else:
            print(json.dumps({"status": "valid", "role": packet["role"], "questions": len(questions), "provider_calls": 0}))
        return 0

    if options.rejudge_source and (options.qualification_report or options.list or options.validate or options.transport_retries):
        raise ValueError("rejudge requires a qualification selection or plan and no retries")
    if options.qualification_report:
        if (options.qualification_role or options.qualification_candidate or options.cases or options.all
                or options.model or options.judge_model):
            raise ValueError("qualification report reads an existing run; no target selection or role files")
        questions = roles = None
    else:
        if options.qualification_role is None:
            raise ValueError("qualification requires --qualification-role")
        questions = qual.select_questions(packet, csv(options.cases, "--cases"), options.all)
        if not options.rejudge_source:
            for question in questions:
                check_blind_rubric(qual.rubric(packet, question), options)
        roles = qual.read_roles(options.qualification_role, options.qualification_candidate)
        if options.iterations < 1 or not 0 <= options.transport_retries <= 5:
            raise ValueError("qualification iterations must be positive and transport retries 0–5")
        cells = len(questions) * len(roles) * options.iterations
        budget = {"questions": len(questions), "treatments": list(roles), "repetitions": options.iterations,
                  "nominal_target_calls": cells, "nominal_judge_calls": cells,
                  "maximum_target_attempts": cells * (1 + options.transport_retries),
                  "maximum_judge_attempts": cells * (1 + options.transport_retries),
                  "maximum_report_attempts": 0 if options.no_report_inference else 1}
        if options.rejudge_source:
            import eval_rejudge as recovery
            retained_runner = load_runner(runner_root(options))
            _, original = qual.verified_interview(retained_runner, options.rejudge_source, packet)
            if original["roles"] != {k: v[1] for k, v in roles.items()}:
                raise ValueError("retained role identities differ")
            recovery.source_plan(retained_runner, options.rejudge_source,
                {(qual.cell_id(packet["role"], q["id"], t), i)
                 for q in questions for t in roles for i in range(1, options.iterations + 1)})
            budget.update(nominal_target_calls=0, maximum_target_attempts=0, retained_target_cells=cells)
        if options.qualification_plan:
            if options.artifact_dir:
                raise ValueError("qualification plan does not write artifacts")
            print(json.dumps({**budget, "selected_questions": [q["id"] for q in questions]}, indent=2))
            return 0
        validate_live(options, questions)
        if not options.no_report_inference and not options.report_model:
            options.report_model = options.judge_model or options.model
            if options.report_reasoning is None:
                options.report_reasoning = options.judge_reasoning or options.reasoning
        print(json.dumps({"qualification_budget": budget}), flush=True)
    validate_report_options(options)
    live = not options.qualification_report or bool(options.report_model)
    providers = {}
    if live:
        print("Preparing qualification provider configuration ...", flush=True)
        provider_doc = strict_json(options.provider_config.read_text()) if options.provider_config else {}
        freeze_environment(options)
    print("Checking pinned evaluation runner ...", flush=True)
    runner = load_runner(runner_root(options))
    if options.qualification_report:
        metrics, interview = qual.verified_interview(runner, options.qualification_report, packet)
    if live:
        print("Acquiring and validating model catalog ...", flush=True)
        try:
            options.models_catalog = catalog_lifetime.enter_context(runner.model_catalog.pinned_model_catalog(options.models_catalog))
        except Exception:
            raise ValueError("model catalog acquisition or validation failed") from None
        providers = compile_provider_settings(provider_doc, runner, os.environ, options.env)
        options.engine = runner.cli.resolve_engine(options.engine)
        print("Checking local immutable runner image ...", flush=True)
        options.target_image_proof = verify_image(runner, options.engine, options.opencode_image, "opencode")
        options.target_image_id = options.judge_image_id = options.target_image_proof["image_id"]
        options.judge_image_proof = options.target_image_proof
        runner.cli.verify_local_opencode_image(options.engine, options.target_image_id, dict(os.environ))
        os.environ["OPENCODE_EVAL_RUNNER_OPENCODE_IMAGE"] = options.target_image_id
        print("Live network/provider execution; not an offline evaluation.", flush=True)
        if options.network == "host":
            print("WARNING: --network host shares the host network namespace and weakens isolation.", file=sys.stderr)
    if options.qualification_report:
        source = options.qualification_report
        destination = artifact_directory(root, options, "qualification-report-" + uuid.uuid4().hex)
        code = 0
    else:
        from runner.eval_cli import run_eval
        options.qualification_runner_revision = RUNNER_REVISION
        source = artifact_directory(root, options, "qualification-" + uuid.uuid4().hex)
        def progress(message):
            print(message, flush=True)

        print(f"Qualification artifacts: {terminal_text(source, 800)}", flush=True)
        qual.ACTIVE_PROFILE = qual.QualificationProfile(
            root, runner, options, providers, packet, questions, roles, progress=progress)
        args = runner.cli.parser().parse_args(["eval", "--profile", "eval_qualification:ACTIVE_PROFILE", "--all",
            "--iterations", str(options.iterations), "--transport-retries", str(options.transport_retries),
            "--artifact-dir", str(source)])
        if options.rejudge_source:
            import eval_rejudge as recovery
            code = recovery.run_rejudge(runner, options.rejudge_source, source, qual.ACTIVE_PROFILE,
                                        iterations=options.iterations)
        else:
            code = run_eval(args, invoker=qual.ACTIVE_PROFILE.observe_invoker(runner.eval_execute.invoke_once))
        if code not in (0, 1):
            return code
        metrics, interview = qual.verified_interview(runner, source, packet)
        destination = source.parent / (source.name + "-report-" + uuid.uuid4().hex[:12])
    def analyze(evidence):
        print("Generating analytical qualification report from verified evidence ...", flush=True)
        return qual.analyze_interview(runner, options, providers, evidence)

    analyst = analyze if options.report_model else None
    report_code = qual.publish_interview(source, destination, metrics, interview, analyst)
    print(f"Qualification report: {destination / 'results.md'}", flush=True)
    if report_code:
        print("Analytical synthesis unavailable; recorded observations retained.", file=sys.stderr)
    return report_code or code


def reader_command(root, options, catalog_lifetime):
    import eval_downstream_reader as reader
    if (not options.reader_packet or not options.matrix_packet or options.matrix_role or options.matrix_supplemental
            or options.qualification_packet or options.qualification_role or options.qualification_candidate
            or options.cases or options.target or options.all or options.baseline_skill_root
            or options.comparison != "skill" or options.judge_transport != "opencode"
            or options.parallel != 1 or options.iterations != 1 or options.json
            or options.report_model or options.report_reasoning or options.no_report_inference):
        raise ValueError("reader evaluation requires explicit source matrix and reader packets; no producer selection or analyst options")
    if not 0 <= options.transport_retries <= 5:
        raise ValueError("reader transport retries must be 0–5")
    if (options.reader_plan or options.reader_report) and (
            options.model or options.judge_model or options.provider_config or options.auth or options.database
            or options.env or options.opencode_image or options.models_catalog):
        raise ValueError("reader plan/report are provider-free; omit live configuration")
    if options.reader_plan and options.artifact_dir:
        raise ValueError("reader plan does not write artifacts")
    source = options.matrix_reader_run
    packet = reader.load_packet(options.reader_packet)
    fixtures = load_response_matrix_packet(root, options.matrix_packet)
    runner = load_runner(runner_root(options))
    plan = reader.plan_readers(runner, source, fixtures, packet, root=root, role=options.reader_role,
                               controls_only=options.reader_controls_only, skill=options.reader_skill,
                               focus=options.reader_focus)
    if options.reader_from_specification:
        if options.reader_role or options.reader_skill or options.reader_controls_only or options.reader_focus:
            raise ValueError("chained test design requires the existing full neutral reader selection")
        upstream_run, upstream_packet, upstream_role = map(Path, options.reader_from_specification)
        upstream = reader.load_packet(upstream_packet)
        if upstream["schema"] != reader.V5:
            raise ValueError("chained test design requires a v5 specification packet")
        upstream_plan = reader.plan_readers(runner, source, fixtures, upstream, root=root,
                                            role=upstream_role, skill="behavioral-spec")
        plan = reader.chain_specification(runner, plan, packet, upstream_run, upstream_plan)
    if options.rejudge_source:
        if options.reader_report or options.reader_from_specification or options.transport_retries:
            raise ValueError("rejudge requires direct reader selection or plan and no retries")
        import eval_rejudge as recovery
        reader.verified_readers(runner, options.rejudge_source, plan)
        recovery.source_plan(runner, options.rejudge_source,
                             {(r["id"], 1) for r in plan["records"] if r["eligible"]})
    count = sum(r["eligible"] for r in plan["records"])
    budget = {"dimension": packet.get("dimension", reader.COMPREHENSION), "producer_cells": len(plan["records"]), "eligible_reader_cells": count,
              "skipped_non_evidence": len(plan["records"]) - count, "nominal_reader_calls": count,
              "maximum_reader_attempts": count * (1 + options.transport_retries),
              "maximum_judge_attempts": count * (1 + options.transport_retries)}
    if packet["schema"] == reader.V4:
        budget.update(producer_cells=1, conditions=3, trials_per_condition=2)
    if packet["schema"] in (reader.V3, reader.V5):
        controls = sum("source_artifact" not in r["metadata"] for r in plan["records"])
        budget.update(reader_controls=controls, producer_cells=len(plan["records"]) - controls,
                      recipient=plan["recipient"]["name"])
    if options.reader_focus:
        budget["focus"] = options.reader_focus
    if options.rejudge_source:
        budget.update(nominal_reader_calls=0, maximum_reader_attempts=0, retained_reader_cells=count)
    if options.reader_plan:
        print(json.dumps({"reader_budget": budget, "provider_calls": 0}, indent=2))
        return 0
    if not count:
        raise ValueError("source matrix has no eligible producer answers")
    if options.reader_report:
        reader_run = options.reader_report
        destination = artifact_directory(root, options, "reader-report-" + uuid.uuid4().hex)
        code = 0
    else:
        validate_live(options, plan["records"])
        if not options.judge_model:
            raise ValueError("reader evaluation requires explicit --judge-model")
        print(json.dumps({"reader_budget": budget}), flush=True)
        # Fail before provider setup or artifact claims if the destination would
        # modify producer evidence.
        reader_run = artifact_directory(root, options, "reader-" + uuid.uuid4().hex)
        source_root, reader_root = source.resolve(), reader_run.resolve()
        protected = [source_root]
        if options.reader_from_specification:
            protected.append(Path(options.reader_from_specification[0]).resolve())
        if any(reader_root.is_relative_to(p) or p.is_relative_to(reader_root) for p in protected):
            raise ValueError("reader run must be separate from the producer run")
        print("Preparing isolated downstream reader configuration ...", flush=True)
        provider_doc = strict_json(options.provider_config.read_text()) if options.provider_config else {}
        freeze_environment(options)
        try:
            options.models_catalog = catalog_lifetime.enter_context(runner.model_catalog.pinned_model_catalog(options.models_catalog))
        except Exception:
            raise ValueError("model catalog acquisition or validation failed") from None
        providers = compile_provider_settings(provider_doc, runner, os.environ, options.env)
        options.engine = runner.cli.resolve_engine(options.engine)
        options.target_image_proof = verify_image(runner, options.engine, options.opencode_image, "opencode")
        options.target_image_id = options.judge_image_id = options.target_image_proof["image_id"]
        options.judge_image_proof = options.target_image_proof
        runner.cli.verify_local_opencode_image(options.engine, options.target_image_id, dict(os.environ))
        os.environ["OPENCODE_EVAL_RUNNER_OPENCODE_IMAGE"] = options.target_image_id
        print("Live downstream reader and judge calls; original producer answers are not rerun.", flush=True)
        if options.network == "host":
            print("WARNING: --network host shares the host network namespace and weakens isolation.", file=sys.stderr)
        print(f"Reader artifacts: {terminal_text(reader_run, 800)}", flush=True)
        options.reader_runner_revision = RUNNER_REVISION
        reader.ACTIVE_PROFILE = reader.ReaderProfile(root, runner, options, providers, packet, plan,
                                                   progress=lambda message: print(message, flush=True))
        from runner.eval_cli import run_eval
        args = runner.cli.parser().parse_args(["eval", "--profile", "eval_downstream_reader:ACTIVE_PROFILE", "--all",
            "--transport-retries", str(options.transport_retries), "--artifact-dir", str(reader_run)])
        if options.rejudge_source:
            import eval_rejudge as recovery
            code = recovery.run_rejudge(runner, options.rejudge_source, reader_run, reader.ACTIVE_PROFILE)
        else:
            code = run_eval(args, invoker=reader.ACTIVE_PROFILE.observe_invoker(runner.eval_execute.invoke_once))
        if code not in (0, 1):
            return code
        destination = reader_run.parent / (reader_run.name + "-report-" + uuid.uuid4().hex[:12])
    if options.reader_from_specification:
        upstream_path = Path(options.reader_from_specification[0]).resolve()
        if destination.resolve().is_relative_to(upstream_path) or upstream_path.is_relative_to(destination.resolve()):
            raise ValueError("reader report must be separate from specification run")
    metrics, observations, controls = reader.verified_readers(runner, reader_run, plan)
    reader.publish_reader_report(source, reader_run, destination, plan, metrics, observations, controls, packet)
    print(f"Reader report: {destination / 'results.md'}", flush=True)
    return code


def main(argv=None, *, report_root=None):
    options = parser().parse_args(argv)
    # Preserve an intentional explicit root before provider environment filtering.
    if options.runner_root is None and os.environ.get("SKILLS_EVAL_RUNNER_ROOT"):
        options.runner_root = Path(os.environ["SKILLS_EVAL_RUNNER_ROOT"])
    reporter = EvalReporter(json_output=options.json, verbose=options.verbose)
    catalog_lifetime = ExitStack()
    try:
        if options.judge_circumstances and (not (options.qualification_role or options.matrix_role)
                or options.rejudge_source or options.matrix_recover or options.matrix_reader_run):
            raise ValueError("judge circumstances require a fresh interview or content matrix")
        if options.matrix_recover is not None:
            if (not options.matrix_role or options.matrix_reader_run or options.rejudge_source
                    or options.matrix_report or options.matrix_debug_run or options.report_model
                    or options.qualification_packet or options.qualification_report or options.qualification_plan
                    or options.probe or options.harness_test or options.transport_retries or options.iterations != 1):
                raise ValueError("--matrix-recover requires --matrix-role, source repetitions and no retries or other modes")
            import eval_matrix_recovery as recovery
            options.no_report_inference = True
        if not sys.flags.isolated:
            raise ValueError("launch with python3 -I -B (or the Bun aliases); non-isolated imports are not supported")
        if (options.assessment_reader or options.assessment_focus or options.assessment_export or options.assessment_qualification) and not options.independent_assessment:
            raise ValueError("assessment options require --independent-assessment")
        if options.assessment_export and (options.report_model or options.artifact_dir):
            raise ValueError("assessment export is offline and requires its own directory")
        if options.independent_assessment and (not options.matrix_report or options.matrix_packet
                or options.qualification_packet or options.qualification_role or options.qualification_candidate
                or options.no_report_inference or options.transport_retries or not options.report_model and options.artifact_dir):
            raise ValueError("use --matrix-report RUN --independent-assessment AGENTS_ROOT with optional --report-model and no retries")
        if options.matrix_reader_run is not None:
            return reader_command(ROOT, options, catalog_lifetime)
        if options.reader_packet or options.reader_plan or options.reader_report or options.reader_role or options.reader_controls_only or options.reader_skill or options.reader_from_specification or options.reader_focus:
            raise ValueError("reader options require --matrix-reader-run")
        if (options.qualification_packet or options.qualification_role or options.qualification_candidate
                or options.qualification_plan or options.qualification_report):
            return qualification_command(ROOT, options, catalog_lifetime)
        if options.rejudge_source:
            raise ValueError("--rejudge-source requires a qualification or downstream reader evaluation")
        if options.matrix_supplemental is not None and not options.matrix_role:
            raise ValueError("--matrix-supplemental requires --matrix-role")
        if options.harness_test:
            import unittest
            # Pin default resolution for integration tests; tests inject the
            # invocation boundary, never an actual model/provider call.
            os.environ["SKILLS_EVAL_RUNNER_ROOT"] = str(runner_root(options))
            suite = unittest.defaultTestLoader.discover(str(ROOT / "scripts" / "tests"))
            return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
        # Live matrices produce an analytical report by default. The report-only
        # command stays provider-free unless the user explicitly selects a model.
        if (options.matrix_role and not options.no_report_inference and not options.report_model
                and not (options.matrix_plan or options.probe or options.list or options.validate or options.harness_test)):
            options.report_model = options.judge_model or options.model
            if options.report_reasoning is None:
                options.report_reasoning = options.judge_reasoning or options.reasoning
        validate_report_options(options)
        if options.report_model and (not (options.matrix_role or options.matrix_report)
                or options.list or options.validate or options.harness_test or options.probe
                or options.matrix_debug_run):
            raise ValueError("--report-model requires a live content matrix or --matrix-report")
        if options.matrix_report is not None:
            if (options.matrix_role or options.cases or options.target or options.all or options.json
                    or options.model or options.judge_model or options.comparison != "skill"):
                raise ValueError("--matrix-report reads a finalized run; do not supply live selection or target/judge models")
            runner = load_runner(runner_root(options))
            if options.independent_assessment:
                import eval_independent as independent
                bundle = independent.prepare(ROOT, options.independent_assessment, runner, options.matrix_report,
                                             options.assessment_reader, focus=options.assessment_focus,
                                             export=bool(options.assessment_export), qualifications=options.assessment_qualification)
                if options.assessment_export:
                    independent.export_answers(bundle, options.assessment_export)
                    print("Private answer export: " + terminal_text(options.assessment_export / "answers.json", 800))
                    return 0
                print(json.dumps({"assessment": {"maximum_calls": 4, "producer_run": bundle[3]["run"],
                      "readers": list(bundle[1]["readers"]), "scope_limit": bundle[3]["scope_limit"], "original_reader_answers": bundle[3]["answer_labels"], "stages": list(independent.STAGES),
                      "plan_only": not bool(options.report_model)}}), flush=True)
                if not options.report_model:
                    return 0
            else:
                fixtures = (load_response_matrix_packet(ROOT, options.matrix_packet) if options.matrix_packet else discover(ROOT))
                load_matrix_cases(runner, options.matrix_report, fixtures)
            providers = {}
            if options.report_model:
                provider_doc = strict_json(options.provider_config.read_text()) if options.provider_config else {}
                freeze_environment(options)
            if options.report_model:
                try:
                    options.models_catalog = catalog_lifetime.enter_context(
                        runner.model_catalog.pinned_model_catalog(options.models_catalog))
                except Exception:
                    raise ValueError("model catalog acquisition or validation failed") from None
                providers = compile_provider_settings(provider_doc, runner, os.environ, options.env)
                options.engine = runner.cli.resolve_engine(options.engine)
                options.target_image_proof = verify_image(runner, options.engine, options.opencode_image, "opencode")
                options.target_image_id = options.target_image_proof["image_id"]
                runner.cli.verify_local_opencode_image(options.engine, options.target_image_id, dict(os.environ))
                os.environ["OPENCODE_EVAL_RUNNER_OPENCODE_IMAGE"] = options.target_image_id
                print("Live network/provider analysis; original target and judge results remain unchanged.", flush=True)
            if options.independent_assessment:
                destination = artifact_directory(ROOT, options, "assessment-" + uuid.uuid4().hex)
                def invoke(system, prompt):
                    return independent.analyze_evidence(runner, options, providers, prompt=prompt, system=system,
                                                        subject="architectural-decision", has_evidence=True)
                code = independent.assess(bundle, destination, invoke)
                print(f"Assessment report: {terminal_text(destination / 'results.md', 800)}", flush=True)
                return code
            return report_matrix(ROOT, runner, options, options.matrix_report, fixtures, providers)
        if options.matrix_debug_run is not None:
            if options.matrix_role or options.matrix_packet or options.cases or options.target or options.all or options.artifact_dir:
                raise ValueError("--matrix-debug-run reads an existing run; do not supply live selection or output options")
            runner = load_runner(runner_root(options))
            try:
                MatrixDebug().replay(runner, options.matrix_debug_run)
            except Exception:
                print("matrix debug: cannot read verified finalized matrix artifacts; no inference performed", file=sys.stderr)
                return 2
            return 0
        matrix = options.matrix_role is not None
        debug = MatrixDebug() if matrix and options.verbose else None
        if options.matrix_packet is not None and not matrix:
            raise ValueError("--matrix-packet requires --matrix-role")
        if options.matrix_plan and not matrix:
            raise ValueError("--matrix-plan requires --matrix-role")
        if matrix and (options.validate or options.list or options.comparison != "skill"
                       or options.baseline_skill_root is not None or options.judge_transport != "opencode"
                       or options.parallel != 1 or options.json
                       or not options.cases or options.all):
            raise ValueError("content matrix requires explicit --cases, one skill, OpenCode judge, sequential execution and no paired/report options")
        if matrix and options.probe and (options.provider_config or options.auth or options.database
                                         or options.env or options.artifact_dir):
            raise ValueError("matrix --probe does not accept credentials, provider settings or artifact-dir; redirect JSON to a private file")
        cases = (load_response_matrix_packet(ROOT, options.matrix_packet) if options.matrix_packet
                 else discover(ROOT))
        if options.validate:
            if options.target is not None or options.cases is not None or options.all:
                cases = select(cases, options)
            print(json.dumps({"status": "valid", "fixture_cases": len(cases), "skills": len({c.skill for c in cases}), "provider_calls": 0}))
            return 0
        if options.list:
            if options.target is not None or options.cases is not None or options.all:
                cases = select(cases, options)
            for case in cases:
                print(f"{case.id}\tskill:{case.skill}\t{case.skill}:{case.source_id}")
            return 0
        selected = select(cases, options)
        validate_comparison(options)
        if matrix and not options.matrix_recover:
            for case in selected:
                check_blind_rubric(case.data(), options)
        if matrix and len({case.skill for case in selected}) != 1:
            raise ValueError("content matrix requires cases from exactly one skill")
        root = runner_root(options)
        if options.matrix_recover and len(selected) != 1:
            raise ValueError("recover a single-case matrix at a time")
        if matrix and options.matrix_plan:
            if options.artifact_dir is not None:
                raise ValueError("--matrix-plan does not write artifacts")
            runner = load_runner(root)
            if options.matrix_recover:
                recovery.plan(runner, options.matrix_recover, selected)
                return 0
            from eval_content_matrix import ContentMatrixProfile
            import eval_content_matrix as module
            module.ACTIVE_PROFILE = ContentMatrixProfile(ROOT, runner, options, {}, selected)
            from runner.eval_cli import run_eval
            args = runner.cli.parser().parse_args([
                "eval", "--profile", "eval_content_matrix:ACTIVE_PROFILE", "--matrix", "--matrix-plan",
                "--all", "--iterations", str(options.iterations),
                "--transport-retries", str(options.transport_retries),
                *(["--matrix-three-factor"] if options.matrix_supplemental else [])])
            import io
            output = io.StringIO()
            code = run_eval(args, stdout=output)
            if code:
                print(output.getvalue(), end="")
                return code
            plan = json.loads(output.getvalue())
            plan["maximum_report_attempts"] = 0 if options.no_report_inference else len(selected)
            print(json.dumps(plan, indent=2))
            return code
        if options.probe and options.judge_transport != "opencode":
            raise ValueError("--probe verifies OpenCode configuration only; Copilot runtime proof is separate")
        if not options.probe:
            validate_live(options, selected)
            budget = call_budget(len(selected), options)
            if options.matrix_recover:
                pass  # Exact budget follows source verification.
            elif matrix:
                blocks = budget.pop("pairs")
                budget = {"blocks": blocks, **{key: (4 if options.matrix_supplemental else 2) * value for key, value in budget.items()}}
                budget["maximum_report_calls"] = len(selected) if options.report_model else 0
                print(json.dumps({"matrix_budget": budget}), flush=True)
            else:
                reporter.budget(budget)
        provider_doc = strict_json(options.provider_config.read_text()) if options.provider_config else {}
        if debug:
            debug.event("configuration-start", mode="probe" if options.probe else "live",
                        runner_revision=RUNNER_REVISION,
                        catalog_source=("none" if options.probe else "explicit" if options.models_catalog
                                        else "environment" if os.environ.get("OPENCODE_EVAL_RUNNER_MODELS") else "public"),
                        target=terminal_text(options.model or "", 160),
                        judge=terminal_text(options.judge_model or options.model or "", 160),
                        target_reasoning=terminal_text(options.target_reasoning or options.reasoning or "provider-default", 80),
                        judge_reasoning=terminal_text(options.judge_reasoning or options.reasoning or "provider-default", 80))
        freeze_environment(options)  # once, before any runner imports or parallel work
        runner = load_runner(root)
        if options.matrix_recover:
            planned = recovery.plan(runner, options.matrix_recover, selected)
        if debug:
            debug.event("runner-loaded")

        if not options.probe:
            try:
                options.models_catalog = catalog_lifetime.enter_context(
                    runner.model_catalog.pinned_model_catalog(options.models_catalog)
                )
            except Exception:
                raise ValueError("model catalog acquisition or validation failed") from None
        if debug and not options.probe:
            debug.event("catalog-pinned", sha256=digest(options.models_catalog.read_bytes()))
        providers = compile_provider_settings(provider_doc, runner, os.environ, options.env)
        options.engine = runner.cli.resolve_engine(options.engine)
        if debug:
            debug.event("image-preflight-start", engine=options.engine,
                        image=terminal_text(options.opencode_image or "", 200))

        options.target_image_proof = verify_image(runner, options.engine, options.opencode_image, "opencode")
        options.target_image_id = options.target_image_proof["image_id"]
        if debug:
            debug.event("image-adapter-verified", image=options.target_image_id,
                        cli_version=terminal_text(options.target_image_proof.get("cli_version", ""), 80))
        if matrix:
            # Match the live matrix invoker's stricter local-image contract
            # before any effective-config probes, artifact claims or inference.
            try:
                runner.cli.verify_local_opencode_image(options.engine, options.target_image_id, dict(os.environ))
            except runner.cli.ImageSelectionError as exc:
                if debug:
                    debug.event("image-metadata-failed", detail=host_detail(str(exc)))
                raise ValueError("matrix image compatibility preflight failed; verify the immutable local image identity and runtime-version/adapter labels") from exc
            if debug:
                debug.event("image-metadata-verified")
        if options.judge_transport == "opencode":
            options.judge_image_proof = options.target_image_proof
        else:
            options.judge_image_proof = verify_image(runner, options.engine, options.copilot_image, "github-copilot-cli")
        options.judge_image_id = options.judge_image_proof["image_id"]
        if options.probe and matrix:
            import tempfile
            from eval_content_matrix import ContentMatrixProfile
            from runner.eval_matrix import plan_matrix_blocks, validate_matrix_cells
            options.model = options.judge_model = "unused/probe"
            options.auth = options.database = None
            options.matrix_runner_revision = RUNNER_REVISION
            options.matrix_judge_relationship = "no-judge-invocation"
            with tempfile.TemporaryDirectory(prefix="skills-matrix-probe-catalog-") as scratch:
                catalog = Path(scratch) / "empty.json"
                catalog.write_text("{}")
                options.models_catalog = catalog
                profile = ContentMatrixProfile(ROOT, runner, options, {}, selected)
                if debug:
                    profile.probe = debug.observe_probe(profile.probe)
                block = plan_matrix_blocks(profile.discover_cases(), select_all=True, three_factor=bool(options.matrix_supplemental))[0]
                with profile.prepare_matrix(block.case, block.iteration, block.order) as cells:
                    validate_matrix_cells(block, cells)
                    print(json.dumps({"status": "effective-content-config-verified",
                                      "schema": "portable-skills/content-matrix-probe/v2" if options.matrix_supplemental else "portable-skills/content-matrix-probe/v1",
                                      "provider_calls": 0, "network": "none",
                                      "credential_mounts": False,
                                      "case": block.case.id, "order": list(block.order),
                                      "treatments": {name: cell.project_metadata["content_matrix"]
                                                     for name, cell in cells.items()}}))
            return 0
        if options.probe:
            normalized = SkillsProfile(ROOT, runner, options, "candidate", {}).discover_cases()
            case = next(c for c in normalized if c.id == selected[0].id)
            proof = run_probe(ROOT, runner, options, case)
            configs = {side: {k: v for k, v in result.items() if k != "runner_runtime_evidence"}
                       | {"runtime_evidence_status": result["runner_runtime_evidence"]["status"]}
                       for side, result in proof["summary"]["configs"].items()}
            print(json.dumps({"status": "image-and-effective-config-verified", "target": options.target_image_proof,
                              "artifact": proof["artifact"], "configs": configs,
                              "credential_mounts": False, "network": "none", "provider_calls": 0}))
            return 0
        print("Live network/provider execution; not an offline evaluation.",
              file=sys.stderr if options.json else sys.stdout, flush=True)
        if options.network == "host":
            print("WARNING: --network host shares the host network namespace and weakens isolation.", file=sys.stderr)
        run_id = uuid.uuid4().hex
        options.artifact_dir = artifact_directory(ROOT, options, run_id)
        if matrix:
            import eval_content_matrix as module
            from runner.eval_cli import run_eval
            options.matrix_runner_revision = RUNNER_REVISION
            options.matrix_judge_relationship = judge_relationship(options.model, options.judge_model or options.model)
            module.ACTIVE_PROFILE = module.ContentMatrixProfile(ROOT, runner, options, providers, selected)
            if debug:
                module.ACTIVE_PROFILE.probe = debug.observe_probe(module.ACTIVE_PROFILE.probe)
            os.environ["OPENCODE_EVAL_RUNNER_OPENCODE_IMAGE"] = options.target_image_id
            if options.matrix_recover:
                return recovery.recover(module.ACTIVE_PROFILE, options.matrix_recover,
                                        options.artifact_dir, planned, runner.eval_execute.invoke_once)
            args = runner.cli.parser().parse_args([
                "eval", "--profile", "eval_content_matrix:ACTIVE_PROFILE", "--matrix", "--all",
                "--target-model", options.model, "--iterations", str(options.iterations),
                "--transport-retries", str(options.transport_retries),
                "--artifact-dir", str(options.artifact_dir),
                *(["--matrix-three-factor"] if options.matrix_supplemental else [])])
            code = (run_eval(args, invoker=debug.observe_invoker(runner.eval_execute.invoke_once))
                    if debug else run_eval(args))
            if debug:
                try:
                    debug.replay(runner, options.artifact_dir)
                except Exception:
                    debug.event("retained-diagnostics-unavailable")
            if code in (0, 1):
                destination = options.artifact_dir.parent / (options.artifact_dir.name + "-report-" + uuid.uuid4().hex[:12])
                report_code = report_matrix(ROOT, runner, options, options.artifact_dir, selected, providers,
                                            destination=destination)
                if report_code:
                    return report_code
            return code
        normalized = SkillsProfile(ROOT, runner, options, "candidate", providers).discover_cases()
        plan = runner.eval_plan.build_run_plan(run_id, normalized, selectors=tuple(c.id for c in selected),
                                               iterations=options.iterations, runtime_parallelism=options.parallel)
        code, summary = run_plan(ROOT, runner, options, plan, providers, reporter=reporter, report_root=report_root)
        reporter.summary(summary, len(plan.jobs), options.artifact_dir, report_path=options.report_path,
                         latest_report_path=options.latest_report_path)
        return code
    except ReportPublicationError as exc:
        failure = exc.presentation()["failure"]
        print(f"eval report publication error ({failure['code']}): {failure['message']}", file=sys.stderr)
        return 2
    except (ValueError, OSError, RuntimeError) as exc:
        print(f"eval configuration/orchestration error: {boundary_error(exc)}", file=sys.stderr)
        return 2
    except Exception as exc:
        # Final process boundary: unexpected/storage/subprocess failures must be
        # exit 2, never an accidental success or behavioral negative. Don't dump
        # arbitrary dependency exception payloads that might contain secrets.
        print(f"eval orchestration error ({type(exc).__name__}); no complete run proof", file=sys.stderr)
        return 2
    finally:
        catalog_lifetime.close()


if __name__ == "__main__":
    raise SystemExit(main())
