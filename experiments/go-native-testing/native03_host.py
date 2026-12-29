"""One isolated Native 03 assignment. Registration and grading belong to the coordinator."""
from collections.abc import Callable
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import native_pair as pair
import native_pair_host as host
import native_smoke as smoke


def system(guidance: bytes) -> str:
    """Keep all guidance bytes inside the role. Even the last newline is interior."""
    shared = host.SYSTEM.replace("KILN_NATIVE_02", "KILN_NATIVE_03")
    extra = "\n\n" + guidance.decode("utf-8") if guidance else ""
    return shared + extra + "\n\nFollow the assignment's scope and limits."


def _inspect(root, task, guidance):
    work = pair.project(root, task.source)
    (work / "logic_test.go").write_bytes(task.tests)
    env, directory, hashes = host.profile(root, work)

    # Adapt only this disposable copy. Keep the earlier protocol and its source pins intact.
    config = directory / "opencode.json"
    data = json.loads(config.read_bytes())
    role = data["agents"][host.AGENT]
    role["system"] = system(guidance)
    config.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
    hashes[config] = smoke.sha(config.read_bytes())
    plugin = directory / "plugins/kiln-observer.js"
    script = plugin.read_text()
    if script.count("KILN_NATIVE_02") != 1 or script.count("    check_visible:") != 1:
        raise ValueError("unexpected observer template")
    script = script.replace("KILN_NATIVE_02", "KILN_NATIVE_03").replace(
        "    check_visible:", "    tools_sha256: digest(JSON.stringify(Object.keys(tools).sort())),\n    check_visible:")
    plugin.write_text(script)
    hashes[plugin] = smoke.sha(plugin.read_bytes())

    listing = json.loads(subprocess.check_output(
        ["opencode", "debug", "agents", "--standalone"], cwd=work, env=env,
        stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60))
    agents = [item for item in listing if item.get("id") == host.AGENT]
    if len(agents) != 1:
        raise ValueError("isolated agent missing or ambiguous")
    resolved = agents[0]
    rules = resolved.get("permissions")
    allowed = (host.RULES, host.RULES + host.BROWSER_DENIALS)
    if (resolved.get("instructions") or any(resolved.get(k) != role[k] for k in ("mode", "system", "steps"))
            or not isinstance(rules, list) or not any(rules[-len(tail):] == tail for tail in allowed)):
        raise ValueError("resolved role, guidance or permissions differ")
    host.check_profile(directory, hashes)
    if smoke.capture(work, host.inputs(task.source)) != task.tests:
        raise ValueError("starter tests changed during inspection")
    selected = {key:resolved[key] for key in ("id", "system", "mode", "steps", "permissions")}
    return work, env, directory, hashes, smoke.sha(json.dumps(selected, sort_keys=True).encode())


def profile_check(task, guidance: bytes) -> str:
    with tempfile.TemporaryDirectory(dir="/tmp", prefix="kiln-plan-") as tmp:
        return _inspect(Path(tmp), task, guidance)[-1]


def _context(directory):
    snapshots = host.observations(directory)
    if snapshots:
        lines = (directory / "observations.jsonl").read_bytes().splitlines()
        for entry, line in zip(snapshots, lines, strict=True):
            digest = json.loads(line)["tools_sha256"]
            if not re.fullmatch("[0-9a-f]{64}", digest):
                raise ValueError("invalid tool fingerprint")
            entry["tools_sha256"] = digest
    return snapshots


def context_matches(record):
    snapshots = record["context"]
    return (bool(snapshots) and len(snapshots) == record["observations"]["step_finishes"]
            and record["route"] == "match" and not record["agent_fallback_warning"]
            and all(s["agent_match"] and s["role_marker"] and s["check_visible"]
                    and s["system_sha256"].count(record["system_sha256"]) == 1
                    and s["tools_sha256"] == record["tools_sha256"]
                    and s["model_match"] is not False and not s["ambient_sha256"]
                    for s in snapshots))


def initial_checked(raw, checks, starter_sha256):
    """An edit followed by a restoration is not a check before editing."""
    if not checks or checks[0]["status"] != "failed" or checks[0]["test_sha256"] != starter_sha256:
        return False
    for line in raw.splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except ValueError:
            return False
        part = event.get("part") if isinstance(event, dict) else None
        if not isinstance(part, dict):
            continue
        state = part.get("state")
        if not isinstance(state, dict) or state.get("status") != "completed":
            continue
        if part.get("tool") == host.TOOL:
            return True
        if part.get("tool") in ("edit", "write", "patch", "apply_patch"):
            return False
    return False


def _status(record):
    obs = record["observations"]
    if obs.get("interruption_category") == "subscription_usage_limit":
        return "subscription_usage_limit"
    if record["check_failure"]:
        return "check_failure"
    if record["exit"] != 0 or obs["event_error"] or not obs["terminal_stop"]:
        return "native_interruption"
    if not context_matches(record):
        return "profile_mismatch"
    if obs["delivered_sha256"] != [c["feedback_sha256"] for c in record["checks"]]:
        return "delivery_unverified"
    # No public check, missing handback, late or missing edits are worker outcomes.
    return "complete"


def run_worker(folder: Path, task, brief: str, guidance: bytes, image: str,
               reserve: Callable[[], None], stop: Path) -> dict:
    """Resolve and inspect before charging. Preserve observations even when no answer arrives."""
    if stop.exists():
        raise InterruptedError("operator stop")
    if not folder.is_dir() or folder.is_symlink() or any(
            (folder / name).exists() for name in ("events.jsonl", "stderr.log", "answer.txt", "final")):
        raise ValueError("expected a fresh evidence directory")
    with tempfile.TemporaryDirectory(dir="/tmp", prefix="kiln-work-") as tmp:
        root = Path(tmp)
        work, env, directory, hashes, agent = _inspect(root, task, guidance)
        checker = host.PublicChecks(work, folder, image, task.source)
        cmd = ["opencode", "run", "--standalone", "--format", "json", "--agent", host.AGENT,
               "--title", "Go verification", "--model", host.MODEL, brief]
        record = dict(status="native_interruption", controlled=False, agent_sha256=agent,
                      system_sha256=smoke.sha(system(guidance).encode()), tools_sha256=None,
                      guidance_sha256=smoke.sha(guidance), starter_sha256=smoke.sha(task.tests),
                      answer_sha256=None, final_sha256=None, checks=checker.records,
                      context=[], observations={}, route="unknown", initial_checked=False,
                      final_checked=False, feedback_matched=False, exit=None)
        with host.serve(root / "requests", checker):
            if stop.exists():
                raise InterruptedError("operator stop")
            reserve()
            start = time.monotonic()
            try:
                record["exit"] = smoke.run_command(work, folder, cmd, env, host.SECONDS, stop)
            except OSError:
                record["native_seconds"] = round(time.monotonic() - start, 3)
                return record
            record["native_seconds"] = round(time.monotonic() - start, 3)
        record.update(check_failure=checker.failure, declined=checker.declined)
        raw = (folder / "events.jsonl").read_bytes()
        record["agent_fallback_warning"] = bool(re.search(
            r"(?i)agent.{0,120}(not found|unknown|falling back|using default|not available)",
            (folder / "stderr.log").read_text(errors="replace")))
        obs, answer = pair.event_evidence(raw, checker.records)
        record.update(observations=obs, feedback_matched=obs["feedback_matched"])
        if answer:
            (folder / "answer.txt").write_bytes(answer)
            record["answer_sha256"] = smoke.sha(answer)
        try:
            final = host.freeze(work, task.source, folder / "final")
        except (ValueError, OSError):
            record["status"] = "protected_input_changed"
            return record
        if final is not None:
            record["final_sha256"] = smoke.sha(final)
        if checker.records:
            record["initial_checked"] = initial_checked(raw, checker.records, record["starter_sha256"])
            record["final_checked"] = (final is not None
                                       and checker.records[-1]["test_sha256"] == record["final_sha256"])
        try:
            host.check_profile(directory, hashes)
            snapshots = _context(directory)
        except (ValueError, KeyError, TypeError, OSError):
            record["status"] = "profile_mismatch"
            return record
        record["context"] = snapshots
        if snapshots:
            record["tools_sha256"] = snapshots[0]["tools_sha256"]
        if not snapshots or any(s["model_match"] is None for s in snapshots):
            record["export_route"] = host.route(raw, work, env)
        record["route"] = pair.model_route(record)
        record["status"] = _status(record)
        record["controlled"] = record["status"] == "complete"
        return record
