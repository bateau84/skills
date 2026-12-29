"""Kiln Native 02. Two isolated, test-only sessions. No automatic retries."""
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


def inspect_profile(root, source):
    """Use the same project, isolated profile and local CLI in plan and live checks."""
    work = project(root, source)
    env, directory, hashes = host.profile(root, work)
    agent_hash = host.debug_agent(work, env)
    host.check_profile(directory, hashes)
    if smoke.capture(work, host.inputs(source)) is not None:
        raise ValueError("unexpected starter tests")
    return work, env, directory, hashes, agent_hash


def check_profile():
    with tempfile.TemporaryDirectory(dir="/tmp", prefix="kiln-plan-") as tmp:
        return inspect_profile(Path(tmp), starter("correct"))[-1]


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
    if host.usage_refusal(raw):
        obs["interruption_category"] = "subscription_usage_limit"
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
        cell["stage"] = "agent inspection"
        work, env, directory, hashes, cell["agent_sha256"] = inspect_profile(root, source)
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


def prior_run(previous, expected_sha256, expected_reg=None):
    """Read a digest-pinned, screened bundle alongside its private originals."""
    require = archive.require
    old = previous / "run"
    require(previous.is_dir() and not previous.is_symlink()
            and old.is_dir() and not old.is_symlink(), "missing original run")
    bundle = archive.read(old / "kiln-native-02.tar.gz")
    require(smoke.sha(bundle) == expected_sha256, "wrong original archive")
    files = archive.members(bundle)
    for name in ("registration.json", "result.json"):
        require(archive.read(old / name) == files[name], "original evidence changed")
    parent = json.loads(files["registration.json"])
    result = json.loads(files["result.json"])
    order = parent["order"]
    reg = expected_reg or registration(order)
    # Only the runner, profile inspection and packaging code may have changed.
    sources = dict(reg["sources"])
    for name in ("native_pair.py", "native_pair_host.py", "native_pair_archive.py"):
        sources[name] = parent["sources"][name]
    require(sorted(order) == sorted(VARIANTS) and parent == dict(reg, sources=sources)
            and smoke.sha(files["registration.json"]) == result["registration_sha256"],
            "original assignment or budget differs")
    return reg, result


def continuation(job, previous, expected_sha256):
    """Only a first-assignment profile stop with both original slots unused qualifies."""
    previous = Path(previous).absolute()
    require = archive.require
    require(job == previous.with_name(previous.name + "-continuation") / "run",
            "use the single continuation directory beside the original lab")
    old = previous / "run"
    reg, result = prior_run(previous, expected_sha256)
    require(result["pipeline"] == "incomplete" and result["reserved"] == 0
            and result["stage"] == "assignment 1" and result.get("exception") == "ValueError"
            and result["cells"] == [dict(variant=reg["order"][0], reserved=0, pipeline="incomplete",
                                         checks=[], stage="agent inspection")],
            "original run was not an unused first profile stop")
    first = old / "worker-1"
    require(not first.is_symlink() and archive.read(first / "cell.json") == archive.encode(result["cells"][0])
            and not any(os.path.lexists(p) for p in (first / "launch.json", first / "events.jsonl",
                                                      old / "worker-2", old / "STOP")),
            "original worker state does not permit continuation")
    reg["continuation"] = dict(archive_sha256=expected_sha256,
                               registration_sha256=result["registration_sha256"],
                               opencode=result["opencode"], image=result["image"])
    return reg


def recovery(job, original, original_sha, refused_sha):
    """Permit one explicit exception only for a refusal before any work."""
    original = Path(original).absolute()
    prior = original.with_name(original.name + "-continuation")
    expected = original.with_name(original.name + "-recovery")
    require = archive.require
    require(job == expected / "run" and not expected.is_symlink() and not os.path.lexists(job),
            "recovery requires the single unused recovery directory")
    reg = continuation(prior / "run", original, original_sha)
    _, result = prior_run(prior, refused_sha, reg)
    old = prior / "run"
    worker = old / "worker-1"
    require(result["pipeline"] == "incomplete" and result["reserved"] == 1
            and len(result["cells"]) == 1 and result["stage"] == "evaluation ended"
            and all(result[k] == reg["continuation"][k] for k in ("image", "opencode"))
            and not worker.is_symlink() and not os.path.lexists(old / "worker-2")
            and not os.path.lexists(old / "STOP"), "unexpected prior session or runtime")
    cell = result["cells"][0]
    marker = json.loads(archive.read(worker / "launch.json"))
    require(marker["registered"] == result["registration_sha256"] and marker["reserved"] == 1
            and archive.read(worker / "cell.json") == archive.encode(cell)
            and cell["variant"] == reg["order"][0] and cell["reserved"] == 1
            and cell["pipeline"] == cell["stage"] == "native interruption" and cell["exit"] == 1
            and cell["checks"] == [] and not cell["check_failure"] and not cell["declined"]
            and not {"answer_sha256", "final_sha256", "submission"}.intersection(cell)
            and not any(os.path.lexists(worker / name) for name in ("answer.txt", "final", "grade.json"))
            and not any(worker.glob("check-*")), "prior worker has activity or inconsistent records")
    raw = archive.read(worker / "events.jsonl", 64 * archive.LIMIT)
    obs, _ = event_evidence(raw, [])
    category = obs.pop("interruption_category", None)
    recorded = dict(cell["observations"])
    require(category == "subscription_usage_limit" and recorded.pop("interruption_category", category) == category
            and obs == recorded and obs["session_ids_seen"] == 1 and not obs["tool_events"]
            and not obs["step_finishes"] and not obs["retries_seen"],
            "no verified subscription refusal before work")
    kinds = [json.loads(line)["type"] for line in raw.splitlines() if line.strip()]
    require(kinds in (["error"], ["step_start", "error"]), "prior event stream includes other activity")
    reg["recovery"] = archive.recovery_record(refused_sha, result["registration_sha256"],
                                              obs["event_sha256"], reg["order"][0])
    reg["budget"] = dict(BUDGET, replacement_sessions=1)
    return reg


def run(job, continue_from=None, replace_refusal=None):
    if replace_refusal:
        reg = recovery(job, *replace_refusal)
    elif continue_from:
        reg = continuation(job, *continue_from)
    else:
        order = list(VARIANTS)
        secrets.SystemRandom().shuffle(order)
        reg = registration(order)
    job.mkdir(mode=0o700)
    smoke.write(job/"registration.json",reg)
    key = smoke.sha((job/"registration.json").read_bytes())
    start = time.monotonic()
    result = dict(registration_sha256=key, pipeline="incomplete", stage="preflight",
                  started_unix=int(time.time()), cells=[], provider_requests=None, cost=None)
    if replace_refusal:
        print("One launch already counted. One replacement and one unused assignment remain.", flush=True)
    print(f"Registered {key}. At most two sessions in this run. No retries.",flush=True)
    try:
        result["stage"] = "OpenCode version check"
        result["opencode"] = smoke.opencode_version()
        result["stage"] = "Go image check"
        result["image"] = study.image_id()
        if "continuation" in reg:
            result["stage"] = "original runtime check"
            archive.require(all(result[k] == reg["continuation"][k] for k in ("opencode", "image")),
                            "OpenCode version or Go image changed since the original run")
        result["stage"] = "Go and public tool controls"
        print("Checking the grader and both public feedback paths before launching.", flush=True)
        control = job/"control"
        control.mkdir()
        result["control"] = controls(control,result["image"])
        if result["control"]["outcome"] != "effective":
            return result
        for number,variant in enumerate(reg["order"],1):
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
        if replace_refusal:
            result["campaign_reserved"] = 1 + result["reserved"]
        result["controlled_pair"] = archive.controlled(result["cells"])
        smoke.write(job/"result.json",result)
        archive.stage(job, reg, result)
    return result


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    plan_parser = subs.add_parser("plan")
    plan_parser.add_argument("--check-version",action="store_true")
    plan_parser.add_argument("--check-profile",action="store_true")
    recovery_args = ("ORIGINAL_LAB", "ORIGINAL_SHA256", "REFUSED_SHA256")
    plan_parser.add_argument("--replace-refusal", nargs=3, metavar=recovery_args)
    for name,flag in (("run","--live"),("pack","--screened")):
        p = subs.add_parser(name)
        p.add_argument("job",type=Path)
        p.add_argument(flag, action="store_true", required=True)
        if name=="pack":
            p.add_argument("--withhold-responses",action="store_true")
        else:
            mode = p.add_mutually_exclusive_group()
            mode.add_argument("--continue-from", nargs=2, metavar=("ORIGINAL_LAB", "ARCHIVE_SHA256"))
            mode.add_argument("--replace-refusal", nargs=3, metavar=recovery_args)
    subs.add_parser("verify").add_argument("archive",type=Path)
    args = parser.parse_args()
    if args.action=="plan":
        plan = dict(budget=BUDGET, model=host.MODEL, live_calls=0)
        if args.replace_refusal:
            original = Path(args.replace_refusal[0]).absolute()
            lab = original.with_name(original.name + "-recovery")
            reg = recovery(lab / "run", *args.replace_refusal)
            plan.update(recovery=reg["recovery"], order=reg["order"], budget=reg["budget"],
                        provider_allowance="unknown")
        if args.check_version or args.check_profile:
            plan["opencode"] = smoke.opencode_version()
            if args.replace_refusal:
                archive.require(plan["opencode"] == reg["continuation"]["opencode"],
                                "OpenCode version differs from the original run")
        if args.check_profile:
            plan["resolved_agent_sha256"] = check_profile()
        print(json.dumps(plan,indent=2))
    elif args.action=="run":
        result = run(args.job.absolute(), args.continue_from, args.replace_refusal)
        fields = ("pipeline","controlled_pair","stage","reserved","campaign_reserved","elapsed_seconds")
        print(json.dumps({k:result[k] for k in fields if k in result}))
        return 0 if result["pipeline"]=="complete" else 2
    else:
        path = archive.pack(args.job.absolute(),args.withhold_responses) if args.action=="pack" else args.archive
        result = archive.verify(path, registration, disposition)
        print(json.dumps(dict(archive=str(path), sha256=smoke.sha(path.read_bytes()),
                              pipeline=result["pipeline"],reserved=result["reserved"])))


if __name__=="__main__":
    raise SystemExit(main())
