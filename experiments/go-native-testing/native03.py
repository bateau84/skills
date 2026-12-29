"""Trusted Native 03 coordinator. Only run and resume may start applicants."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import native03_export as export
import native03_cases as cases
import native03_host as worker
import native03_plan as plan
import native_pair_archive as archive
import native_smoke as smoke
import study
from native03_plan import digest, encode, require


def record(path, data):
    """Publish a new record exactly once, including across competing coordinators."""
    tmp = path.with_name("." + path.name + ".pending")
    with tmp.open("xb") as f:
        f.write(encode(data))
        f.flush()
        os.fsync(f.fileno())
    os.link(tmp, path)
    tmp.unlink()


def runtime():
    version = smoke.opencode_version()
    require(version == plan.VERSION, "OpenCode version differs from registration")
    image = study.image_id()
    require(image == plan.IMAGE, "Go image differs from registration")
    return dict(opencode=version, image=image)


def prepare(job, reg):
    """Real local controls before any reservation. Reuse intact successful preflight."""
    now = runtime()
    if job.exists():
        check(job, reg, now)
        return
    then = time.monotonic()
    profiles = {}
    for arm, guidance in plan.treatments().items():
        profiles[arm] = worker.profile_check(next(iter(cases.TASKS.values())), guidance)
    require(len(set(profiles.values())) == 3, "the three agent profiles must differ")
    controls = {}
    for name, task in cases.TASKS.items():
        print(f"Checking both interpretations of {name} with the pinned Go image ...", flush=True)
        controls[name] = cases.controls(now["image"], task)
        require(controls[name]["ok"], "Go fixture control failed for " + name)
    tmp = job.parent / ("preflight-" + str(time.time_ns()))
    tmp.mkdir(mode=0o700)
    record(tmp/"registration.json", reg)
    record(tmp/"host.json", dict(**now, profiles=profiles, controls=controls,
          preflight_seconds=round(time.monotonic()-then,3)))
    tmp.rename(job)


def check(job, reg, now=None):
    require(job.is_dir() and not job.is_symlink(), "run plan first")
    require(archive.read(job/"registration.json") == encode(reg), "registration changed")
    host = json.loads(archive.read(job/"host.json"))
    require(all(host[k] == v for k,v in (now or {"image":plan.IMAGE,"opencode":plan.VERSION}).items())
            and all(host["controls"][t]["ok"] for t in cases.TASKS)
            and len(set(host["profiles"].values())) == 3, "different or unqualified host")
    return host


def slot_state(job, slot, reg_hash):
    """An interrupted reservation is still charged. Unreserved preflights do not count."""
    folder = job/slot["id"]
    require(not folder.is_symlink(), "linked evidence directory")
    marker = folder/"reservation.json"
    require(not marker.is_symlink(), "linked reservation")
    if not marker.exists():
        require(not folder.exists() or not any((folder/n).exists() for n in
                ("result.json","events.jsonl","stderr.log","answer.txt","final","grade.json")),
                "missing reservation for existing evidence")
        return dict(**slot, reserved=0, status="not-run", controlled=False)
    receipt = json.loads(archive.read(marker))
    require(receipt["id"] == slot["id"] and receipt["registration_sha256"] == reg_hash,
            "reservation does not match registration")
    row = dict(slot, reserved=1, started=receipt["started"])
    if not (folder/"result.json").exists():
        return dict(row, status="interrupted", controlled=False)
    result = json.loads(archive.read(folder/"result.json"))
    require(not row.keys() & result.keys(), "unexpected slot identity")
    return dict(row, **result)


def rows(job, reg):
    key = digest(encode(reg))
    result = [slot_state(job,s,key) for s in reg["slots"]]
    require([r["reserved"] for r in result] == sorted((r["reserved"] for r in result), reverse=True),
            "gap in the reservation ledger")
    return result


def run(job, reg, resume):
    host = check(job, reg, runtime())
    key = digest(encode(reg))
    require(not (job.parent/"review").exists(), "already closed for assessment")
    before = rows(job, reg)
    require(resume or not any(r["reserved"] for r in before), "use resume for remaining slots")
    guidance = plan.treatments()
    prior = [r for r in before if r["controlled"]]
    seen = {r["observations"]["session_sha256"] for r in prior}
    tools = prior[0]["tools_sha256"] if prior else None
    stop = job.parent/"STOP"
    for index, slot in enumerate(reg["slots"], 1):
        if before[index-1]["reserved"]:
            continue
        if stop.exists():
            return 2
        uid = slot["id"]
        task = cases.TASKS[slot["task"]]
        folder = job/uid
        if folder.exists():
            folder.rename(job / ("unused-" + uid + "-" + str(time.time_ns())))
        folder.mkdir()
        print(f"Worker {index}/24 ({uid}) preparing ...", flush=True)

        def reserve():
            require(not stop.exists(), "operator stop")
            record(folder/"reservation.json", dict(id=uid, registration_sha256=key, started=int(time.time())))
            print(f"Worker {index}/24 reserved.", flush=True)

        result = worker.run_worker(folder, task, plan.brief(task,slot["condition"]),
                                    guidance[slot["arm"]], plan.IMAGE, reserve, stop)
        require((folder/"reservation.json").is_file(), "missing reservation")
        if result["controlled"]:
            session = result["observations"]["session_sha256"]
            if (not session or session in seen or result["agent_sha256"] != host["profiles"][slot["arm"]]
                    or tools not in (None, result["tools_sha256"])):
                result.update(status="identity_mismatch", controlled=False)
            else:
                seen.add(session)
                tools = result["tools_sha256"]
        if result["status"] == "complete":
            start = time.monotonic()
            final = archive.read(folder/"final/logic_test.go") if result["final_sha256"] else None
            require(final is None or digest(final) == result["final_sha256"], "submission changed")
            try:
                grade = cases.grade(plan.IMAGE, task, slot["condition"], final)
            except Exception as exc:
                grade = {"action":"inconclusive", "error": type(exc).__name__}
            result.update(grade=grade, grading_seconds=round(time.monotonic()-start,3))
            if not export.replay_agrees(result):
                result.update(status="replay_disagreement", controlled=False)
        record(folder/"result.json", result)
        print(f"Worker {index}/24 recorded. {result['status']}", flush=True)
        if not result["controlled"] or "error" in result.get("grade", {}):
            return 2
    return 0 if all(r["controlled"] and "error" not in r.get("grade", {})
                    for r in rows(job,reg)) else 2


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("verify").add_argument("path", type=Path)
    for mode in ("plan","run","resume","status","review","stage","pack"):
        p = sub.add_parser(mode)
        p.add_argument("path", type=Path)
        if mode in ("run","resume"):
            p.add_argument("--live", action="store_true", required=True)
        if mode == "pack":
            p.add_argument("--screened", action="store_true", required=True)
    args = parser.parse_args()
    action = args.action
    if action in ("run", "resume"):
        raise SystemExit("Native 03 stopped. This study is retired and cannot start sessions. See NATIVE04.md.")
    reg = plan.verified()
    path = args.path.absolute()
    if action == "verify":
        export.verify(path, reg)
        print("Verified", digest(path.read_bytes()), path)
        return 0
    require(path.is_dir() and not path.is_symlink() and path.stat().st_uid == os.getuid()
            and path.stat().st_mode & 0o777 == 0o700, "use a private lab directory with mode 0700")
    job = path / "run"
    with (path/".coordinator.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if action == "plan":
            prepare(job,reg)
            print(json.dumps(dict(registration_sha256=digest(encode(reg)), budget=reg["budget"],
                                  live_sessions=0, provider_allowance="unknown")))
            return 0
        host = check(job,reg)
        if action in ("run","resume"):
            return run(job,reg,action=="resume")
        data = rows(job,reg)
        if action == "status":
            print(json.dumps(dict(reserved=sum(r["reserved"] for r in data),
                controlled=sum(r["controlled"] for r in data),
                interruptions=[r["status"] for r in data if r["reserved"] and not r["controlled"]])))
        elif action == "review":
            export.review(path, data)
        elif action == "stage":
            export.stage(path, reg, host, data)
        else:
            export.pack(path, reg, host, data)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError) as exc:
        raise SystemExit(f"Native 03 stopped. {exc}") from None
