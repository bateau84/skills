"""Kiln Native 02. Two isolated, test-only sessions. No participant retries."""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import native_pair_host as host
import native_smoke as smoke
import native_check
import study
from native_pair_case import BRIEF, TASK, starter
import native_pair_archive as archive

VARIANTS = ("correct", "faulty")
SOURCES = ("native_pair.py", "native_pair_case.py", "native_pair_host.py", "native_pair_archive.py",
           "native_check.py", "native_observer.mjs", "native_smoke.py", "study.py", "neutral.py")
BUDGET = dict(sessions=2, repetitions_per_starter=1, configured_steps_each=host.STEPS,
              native_seconds_each=host.SECONDS, public_checks_each=host.MAX_CHECKS,
              maximum_public_checks=2*host.MAX_CHECKS, replacement_sessions=0,
              independent_controls=4, maximum_private_grades=8, provider_request_limit=None,
              live_judges=0)


def registration(order):
    return dict(schema="kiln-native-02/v1", order=order, budget=BUDGET,
                model_requested=host.MODEL, brief_sha256=smoke.sha(BRIEF.encode()),
                system_sha256=smoke.sha(host.SYSTEM.encode()),
                profile=host.config(), tool=native_check.TOOL,
                starters={v:smoke.sha(starter(v)) for v in VARIANTS},
                sources={name:smoke.sha((HERE/name).read_bytes()) for name in SOURCES})


def project(root, source):
    work = root / "project"
    work.mkdir()
    subprocess.run(["git","init","-q","--template=","."],cwd=work,stdin=subprocess.DEVNULL,
                   capture_output=True,check=True,timeout=20)
    for name, data in host.inputs(source).items():
        (work/name).write_bytes(data)
    return work


def controls(folder, image):
    """Use the worker-facing adapter for both starter controls, outside applicant contexts."""
    runs = {}
    for variant, key in zip(VARIANTS, ("public", "grace")):
        with tempfile.TemporaryDirectory(dir="/tmp",prefix="kiln-control-") as tmp:
            base = Path(tmp)
            work = project(base, starter(variant))
            (work/"logic_test.go").write_bytes(TASK.tests())
            out = folder / key
            out.mkdir()
            checker = host.PublicChecks(work, out, image, starter(variant))
            record = host.verify_bridge(base, checker)
            runs[key] = record["status"]
    for key in ("alternative","cancellation"):
        raw = study.run_go(image, TASK.sources()[key], TASK.tests())
        smoke.write(folder / (key+".json"),raw)
        runs[key] = raw["status"]
    return dict(runs=runs, outcome=study.outcome(runs), test_sha256=smoke.sha(TASK.tests()))


def event_evidence(raw, records):
    """Match the exact host response to the CLI's completed tool event, in order."""
    obs, answer = smoke.summarize(raw, extra_tools=(host.TOOL,), max_steps=host.STEPS)
    delivered = []
    identities = set()
    text_indices = {}
    last_check = terminal = None
    for index,line in enumerate(raw.splitlines()):
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        part = event.get("part")
        sid = event.get("sessionID") or (part.get("sessionID") if isinstance(part, dict) else None)
        if isinstance(sid,str) and sid:
            identities.add(sid)
        if not isinstance(part, dict):
            continue
        mid = part.get("messageID")
        if isinstance(mid,str) and event.get("type") == "text" and str(part.get("text","")).strip():
            text_indices.setdefault(mid, index)
        if event.get("type") == "step_finish":
            terminal = mid
        if part.get("tool") != host.TOOL:
            continue
        last_check = (mid,index)
        state = part.get("state") or {}
        output = state.get("output") if isinstance(state, dict) else None
        if (isinstance(output, str) and state.get("status") == "completed"
                and state.get("input", {}) == {}):
            delivered.append(smoke.sha(output.strip().encode()))
    obs["delivered_sha256"] = delivered
    obs["session_sha256"] = smoke.sha(identities.pop().encode()) if len(identities) == 1 else None
    obs["answer_after_feedback"] = bool(answer and last_check and last_check[0]
        and last_check[0] != terminal and text_indices.get(terminal,-1) > last_check[1])
    obs["feedback_matched"] = (bool(records) and obs["answer_after_feedback"]
        and delivered == [x["feedback_sha256"] for x in records])
    return obs, answer


def record_context(cell, directory, work, env, raw):
    snapshots = host.observations(directory)
    cell["context"] = snapshots
    matches = [x["model_match"] for x in snapshots]
    # Consult only the sanitized metadata from this worker if the hook was unavailable.
    if not matches or None in matches:
        cell["export_route"] = host.route(raw, work, env)
    cell["route"] = model_route(cell)
    cell["context_status"] = context_status(cell)


def model_route(cell):
    matches = [x["model_match"] for x in cell["context"]]
    if False in matches:
        return "mismatch"
    if matches and all(matches):
        return "match"
    return cell.get("export_route","unknown")


def context_status(cell):
    contexts = cell.get("context", [])
    if not contexts:
        return "unobserved"
    if any(not (x["agent_match"] and x["role_marker"] and x["check_visible"])
           or smoke.sha(host.SYSTEM.encode()) not in x["system_sha256"] for x in contexts):
        return "unexpected profile"
    if any(x["ambient_sha256"] for x in contexts):
        return "additional guidance observed"
    if len(contexts) < cell["observations"]["step_finishes"]:
        return "partial"
    return "expected profile observed"


def disposition(cell):
    obs = cell.get("observations", {})
    checks = cell["checks"]
    if cell.get("exit") != 0 or obs.get("event_error") or not obs.get("terminal_stop"):
        return "native interruption"
    if cell.get("check_failure") or cell.get("declined"):
        return "check failed or limit exceeded"
    if (cell["route"] == "mismatch" or cell["context_status"] == "unexpected profile"
            or cell.get("agent_fallback_warning")):
        return "profile mismatch"
    if not obs["completed_edit"] or not cell.get("submission"):
        return "missing submission"
    if not cell.get("answer_sha256"):
        return "missing handback"
    if not checks or not obs["feedback_matched"]:
        return "public feedback unconfirmed"
    if checks[-1]["test_sha256"] != cell["submission"]["test_sha256"]:
        return "final tests unchecked"
    if cell["submission"]["outcome"] not in ("effective", "missed", "invalid-suite"):
        return "inconclusive grade"
    expected = cell["submission"]["runs"]["public" if cell["variant"]=="correct" else "grace"]
    if checks[-1]["status"] != expected:
        return "public and private replay disagree"
    return "complete"


def run_cell(job, folder, cell, image, registration_hash):
    variant = cell["variant"]
    source = starter(variant)
    with tempfile.TemporaryDirectory(dir="/tmp", prefix="kiln-work-") as tmp:
        root = Path(tmp)
        work = project(root, source)
        env, directory, hashes = host.profile(root, work)
        cell["stage"] = "agent inspection"
        cell["agent_sha256"] = host.debug_agent(work,env)
        host.check_profile(directory, hashes)
        if smoke.capture(work,host.inputs(source)) is not None:
            raise ValueError("unexpected starter tests")
        checker = host.PublicChecks(work, folder, image, source)
        cell["checks"] = checker.records
        cmd = ["opencode","run","--standalone","--format","json","--agent",host.AGENT,
               "--title","Go verification","--model",host.MODEL,BRIEF]
        cell["stage"] = "native session"
        with host.serve(root/"requests", checker):
            if (job/"STOP").exists():
                cell["stage"] = "operator stop"
                return
            smoke.write(folder/"launch.json",dict(registered=registration_hash,
                        reserved=1, start=int(time.time())))
            cell["reserved"] = 1
            print("Starting worker. Session reserved.", flush=True)
            then = time.monotonic()
            cell["exit"] = smoke.run_command(work, folder, cmd, env, host.SECONDS, job/"STOP")
            cell["native_seconds"] = round(time.monotonic()-then,3)
        cell["stage"] = "native evidence"
        cell.update(check_failure=checker.failure, declined=checker.declined)
        raw = (folder/"events.jsonl").read_bytes()
        cell["agent_fallback_warning"] = bool(re.search(
            r"(?i)agent.{0,120}(not found|unknown|falling back|using default|not available)",
            (folder/"stderr.log").read_text(errors="replace")))
        obs, answer = event_evidence(raw, checker.records)
        cell["observations"] = obs
        if answer:
            (folder/"answer.txt").write_bytes(answer)
            cell["answer_sha256"] = smoke.sha(answer)
        record_context(cell, directory, work, env, raw)
        host.check_profile(directory, hashes)
        cell["stage"] = "protected input verification"
        submitted = host.freeze(work, source, folder/"final")
        if submitted is not None:
            cell["final_sha256"] = smoke.sha(submitted)
    if submitted is not None:
        cell["stage"] = "independent grading"
        print("Grading the frozen submission against four implementations.",flush=True)
        grade = study.grade(image, TASK, submitted)
        smoke.write(folder/"grade.json", grade)
        cell["submission"] = smoke.summary(grade)
    cell["stage"] = cell["pipeline"] = disposition(cell)


def run(job):
    job.mkdir(mode=0o700)
    order = list(VARIANTS)
    secrets.SystemRandom().shuffle(order)
    reg = registration(order)
    smoke.write(job/"registration.json",reg)
    key = smoke.sha((job/"registration.json").read_bytes())
    start = time.monotonic()
    result = dict(registration_sha256=key, pipeline="incomplete", stage="preflight",
                  started_unix=int(time.time()), cells=[], provider_requests=None, cost=None)
    print(f"Registered {key}. At most two sessions. No replacement sessions.",flush=True)
    try:
        result["stage"] = "OpenCode version check"
        result["opencode"] = smoke.opencode_version()
        result["stage"] = "Go image check"
        result["image"] = study.image_id()
        result["stage"] = "Go and public tool controls"
        print("Checking the grader and both public feedback paths before launching.", flush=True)
        control = job/"control"
        control.mkdir()
        result["control"] = controls(control,result["image"])
        if result["control"]["outcome"] != "effective":
            return result
        for number,variant in enumerate(order,1):
            if (job/"STOP").exists():
                result["stage"] = "operator stop"
                break
            print(f"Assignment {number}/2. Checking the isolated agent profile.",flush=True)
            result["stage"] = f"assignment {number}"
            folder = job/f"worker-{number}"
            folder.mkdir()
            cell = dict(variant=variant, reserved=0, pipeline="incomplete", checks=[],stage="preflight")
            result["cells"].append(cell)
            try:
                run_cell(job,folder,cell,result["image"],key)
            finally:
                smoke.write(folder/"cell.json", cell)
            print(f"Assignment {number}/2 — {cell['stage']}.",flush=True)
            if (cell["stage"] in ("operator stop","native interruption","profile mismatch")
                    or cell.get("check_failure")):
                break
        if archive.complete(result["cells"]):
            result["pipeline"] = "complete"
        result["stage"] = "evaluation ended"
    except (Exception,KeyboardInterrupt) as exc:
        result["exception"] = type(exc).__name__
        (job/"diagnostic.txt").write_text(str(exc)[:2000])
    finally:
        result["elapsed_seconds"] = round(time.monotonic()-start,3)
        result["reserved"] = sum(c["reserved"] for c in result["cells"])
        result["controlled_pair"] = archive.controlled(result["cells"])
        smoke.write(job/"result.json",result)
        archive.stage(job, reg, result)
    return result


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    subs.add_parser("plan").add_argument("--check-version",action="store_true")
    for name,flag in (("run","--live"),("pack","--screened")):
        p = subs.add_parser(name)
        p.add_argument("job",type=Path)
        p.add_argument(flag, action="store_true", required=True)
        if name=="pack":
            p.add_argument("--withhold-responses",action="store_true")
    subs.add_parser("verify").add_argument("archive",type=Path)
    args = parser.parse_args()
    if args.action=="plan":
        plan = dict(budget=BUDGET, model=host.MODEL, live_calls=0)
        if args.check_version:
            plan["opencode"] = smoke.opencode_version()
        print(json.dumps(plan,indent=2))
    elif args.action=="run":
        result = run(args.job.absolute())
        print(json.dumps({k:result[k] for k in ("pipeline","controlled_pair","stage","reserved","elapsed_seconds")}))
        return 0 if result["pipeline"]=="complete" else 2
    else:
        path = archive.pack(args.job.absolute(),args.withhold_responses) if args.action=="pack" else args.archive
        result = archive.verify(path, registration, disposition)
        print(json.dumps(dict(archive=str(path), sha256=smoke.sha(path.read_bytes()),
                              pipeline=result["pipeline"],reserved=result["reserved"])))


if __name__=="__main__":
    raise SystemExit(main())
