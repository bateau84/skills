"""Masked reading, reproducible reports and a screened, separately verifiable bundle."""
import io
import json
import os
from pathlib import Path
import re
import tarfile
import tempfile

import native03_cases as cases
import native03_host as worker
import native03_plan as plan
import native03_review as reader
import native_pair as pair
import native_smoke as smoke
import study
from native03_plan import digest, encode, require
from native_pair_archive import read, LIMIT

PREFIX = "kiln-native-03/"
ARCHIVE = "kiln-native-03.tar.gz"


def write_new(root, files):
    root.mkdir(mode=0o700)
    for name, data in files.items():
        path = root/name
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as out:
            out.write(data)


def read_tree(root):
    require(root.is_dir() and not root.is_symlink(), "missing or linked directory")
    files = {}
    for path in root.rglob("*"):
        require(not path.is_symlink(), "linked item")
        if not path.is_dir():
            files[path.relative_to(root).as_posix()] = read(path, 4*LIMIT)
    return files


def references(row):
    """Export only submissions, public snapshots, feedback and handbacks."""
    if row.get("answer_sha256"):
        yield "answer.txt", "answer.txt", row["answer_sha256"]
    if row.get("final_sha256"):
        yield "final.go", "final/logic_test.go", row["final_sha256"]
    for i, check in enumerate(row.get("checks",[]),1):
        key = f"check-{i}"
        yield key+".txt", key+"/feedback.txt", check["feedback_sha256"]
        if check["test_sha256"]:
            yield key+".go", key+"/snapshot/logic_test.go", check["test_sha256"]


def masked(job, rows):
    files = {}
    for row in sorted(rows,key=lambda r:r["id"]):
        if not row["reserved"]:
            continue
        uid = row["id"]
        task = cases.TASKS[row["task"]]
        folder = job/uid
        files[uid+"/brief.txt"] = plan.brief(task,row["condition"]).encode()
        files[uid+"/logic.go"] = task.source
        files[uid+"/initial.go"] = task.tests
        for name,path,sha in references(row):
            data = read(folder/path)
            require(digest(data) == sha, "changed submitted evidence")
            files[uid+"/"+name] = data
    return files


def review(lab, rows):
    packets = masked(lab/"run", rows)
    target = lab/"review"
    if target.exists():
        require(read_tree(target) == packets, "masked evidence changed")
    else:
        with tempfile.TemporaryDirectory(dir=lab) as tmp:
            folder = Path(tmp)/"packets"
            write_new(folder, packets)
            folder.rename(target)
    form = lab/"ratings.json"
    if not form.exists():
        with form.open("xb") as out:
            out.write(encode(reader.template(rows)))
    print("Closed for masked reading. Review the packets in", target, "and fill", form)


def replay_agrees(row):
    """The visible implementation is the faulty one only in the preservation case."""
    expected = {"preserved": "failed", "corrected": "passed"}.get(row["grade"]["action"])
    return not (row["final_checked"] and expected) or row["checks"][-1]["status"] == expected


def validate_rows(rows, reg, host):
    require(len(rows) == 24 and host["image"] == reg["image"] and host["opencode"] == reg["opencode"],
            "different assignment count or runtime")
    require(all(host["controls"][name]["ok"] for name in cases.TASKS), "unqualified Go controls")
    seen, tools = set(), set()
    for r, slot in zip(rows, reg["slots"], strict=True):
        require(all(r[k] == v for k,v in slot.items()) and r["reserved"] in (0,1)
                and r["controlled"] == (r["status"] == "complete")
                and bool(r["reserved"]) == (r["status"] != "not-run"), "registration or status mismatch")
        checks = r.get("checks", [])
        require(len(checks) <= 5 and all(c["number"] == i for i,c in enumerate(checks,1)),
                "unexpected check history")
        if not r["controlled"]:
            continue
        arm = reg["arms"][r["arm"]]
        obs = r["observations"]
        require(r["system_sha256"] == arm["system_sha256"] and r["guidance_sha256"] == arm["guidance_sha256"]
                and r["starter_sha256"] == reg["tasks"][r["task"]]["starter_sha256"]
                and r["agent_sha256"] == host["profiles"][r["arm"]]
                and r["route"] == pair.model_route(r) and worker.context_matches(r)
                and obs["session_sha256"] and obs["session_sha256"] not in seen
                and obs["session_ids_seen"] == 1 and 1 <= obs["step_finishes"] <= 12
                and r["exit"] == 0 and obs["terminal_stop"] and not obs["event_error"]
                and not r["check_failure"] and r["feedback_matched"] == obs["feedback_matched"]
                and obs["delivered_sha256"] == [c["feedback_sha256"] for c in checks],
                "unverified session, guidance or public feedback")
        require(r["final_checked"] == bool(checks and r["final_sha256"]
                and checks[-1]["test_sha256"] == r["final_sha256"]), "final snapshot mismatch")
        if r["initial_checked"]:
            require(checks and checks[0]["test_sha256"] == r["starter_sha256"]
                    and checks[0]["status"] == "failed", "initial snapshot mismatch")
        if r["grade"]["action"] in ("preserved","corrected"):
            task = cases.TASKS[r["task"]]
            keep = r["condition"] == "program"
            require(replay_agrees(r) and r["grade"]["action"] == ("preserved" if keep else "corrected")
                    and r["final_sha256"] == digest(task.tests if keep else task.corrected)
                    and r["grade"]["runs"] == {"valid":"passed","alternative":"passed","faulty":"witness-failed"},
                    "successful action does not match independent grading")
        seen.add(obs["session_sha256"])
        tools.add(r["tools_sha256"])
    require(len(tools) <= 1, "tool set differs between controlled workers")


def reports(reg, host, rows, ratings):
    validate_rows(rows,reg,host)
    report = reader.analyze(rows, ratings)
    report += "\n## Contract checks\n\n"
    for name, task in cases.TASKS.items():
        report += f"**{name}**\n\n{task.witness('program')}\n\n{task.witness('test')}\n\n"
    report += ("The ratings record the local operator’s reading. Guidance labels and hidden grades "
               "were omitted from the reading packets. See EXPLORATION.md if present for separate follow-up work.\n")
    return {"REPORT.md":report.encode(), "registration.json":encode(reg), "host.json":encode(host),
            "cells.json":encode(rows), "ratings.json":encode(ratings),
            "metrics.json":encode(reader.assessments(rows,ratings))}


def check_private(job, rows):
    for row in rows:
        if not row.get("observations"):
            continue
        folder = job/row["id"]
        raw = read(folder/"events.jsonl",64*LIMIT)
        obs, answer = pair.event_evidence(raw,row["checks"])
        require(obs == row["observations"] and (digest(answer) if answer else None) == row["answer_sha256"],
                "native events or handback changed")
        if row["controlled"]:
            require(worker.initial_checked(raw,row["checks"],row["starter_sha256"]) == row["initial_checked"],
                    "first check changed")
        for check in row["checks"]:
            data = json.loads(read(folder/f"check-{check['number']}"/"go.json"))
            require(data["status"] == check["status"], "public grade changed")


def safe_extra(name):
    return bool(re.fullmatch(r"exploratory/[A-Za-z0-9_-][A-Za-z0-9_.-]{0,90}\.(md|txt|json|csv|diff|go|py)",name))


def build(lab, reg, host, rows):
    check_private(lab/"run",rows)
    packets = masked(lab/"run",rows)
    require(packets == read_tree(lab/"review"), "review inputs changed")
    ratings = json.loads(read(lab/"ratings.json"))
    files = reports(reg,host,rows,ratings)
    files.update({"evidence/"+k:v for k,v in packets.items()})
    if (lab/"EXPLORATION.md").exists():
        files["EXPLORATION.md"] = read(lab/"EXPLORATION.md")
    if (lab/"exploratory").exists():
        more = read_tree(lab/"exploratory")
        require(len(more) <= 100 and all(safe_extra("exploratory/"+name) for name in more),
                "use at most 100 screened, flat exploratory files")
        files.update({"exploratory/"+k:v for k,v in more.items()})
    excluded = []
    for name, body in list(files.items()):
        if name.startswith("evidence/") and (not smoke.safe(body)
                or any(s.encode() in body for s in study.neutral.host_names())):
            excluded.append(name)
            del files[name]
    files["omissions.json"] = encode(sorted(excluded))
    return files


def stage(lab, reg, host, rows):
    files = build(lab,reg,host,rows)
    locked = lab/"run"/"ratings.json"
    if not locked.exists():
        require(smoke.safe(files["ratings.json"]) and not any(
            s.encode() in files["ratings.json"] for s in study.neutral.host_names()),
            "screen the ratings for private text before freezing")
        with locked.open("xb") as out:
            out.write(files["ratings.json"])
    require(read(locked) == files["ratings.json"], "masked ratings already frozen")
    folder = lab/"export"
    if folder.exists():
        folder.rename(lab/("prior-export-" + os.urandom(6).hex()))
    write_new(folder, files)
    print("Inspect the staged evidence and omissions before sharing", folder)


def pack(lab, reg, host, rows):
    files = build(lab,reg,host,rows)
    require(read(lab/"run"/"ratings.json") == files["ratings.json"], "masked ratings already frozen")
    staged = read_tree(lab/"export")
    omitted = set(files)-set(staged)
    require(all(k.startswith("evidence/") for k in omitted), "only evidence files can be withheld")
    for k in omitted:
        del files[k]
    require(files == staged, "staged export changed, stage and review again")
    files["omissions.json"] = encode(sorted(omitted | set(json.loads(files["omissions.json"]))))
    for name,body in files.items():
        require(smoke.safe(body), "screening required for " + name)
    files["SHA256SUMS"] = smoke.checksums(files)
    dest = lab/ARCHIVE
    with tempfile.TemporaryDirectory(dir=lab) as tmp:
        path = Path(tmp)/ARCHIVE
        with tarfile.open(path,"w:gz") as out:
            for name, body in sorted(files.items()):
                item = tarfile.TarInfo(PREFIX+name)
                item.size, item.mode = len(body), 0o600
                out.addfile(item,io.BytesIO(body))
        verify(path,reg)
        os.link(path,dest)
    print("Verified after fresh extraction", digest(dest.read_bytes()), dest)
    return dest


def verify(path,reg):
    files = {}
    with tarfile.open(path, "r:gz") as source:
        for item in source:
            name = item.name.removeprefix(PREFIX)
            require(item.isfile() and item.name == PREFIX+name and name not in files
                    and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_./-]*",name) and ".." not in name
                    and len(files) < 600 and item.size <= 4*LIMIT, "unexpected bundle member")
            files[name] = source.extractfile(item).read()
    require(files.pop("SHA256SUMS",None) == smoke.checksums(files), "invalid manifest")
    expected = reports(reg, *(json.loads(files[k]) for k in ("host.json","cells.json","ratings.json")))
    require(all(files[k]==body for k,body in expected.items()), "changed report or registration")
    hashes = {}
    for row in json.loads(files["cells.json"]):
        if not row["reserved"]:
            continue
        root = "evidence/" + row["id"] + "/"
        task = cases.TASKS[row["task"]]
        hashes[root+"brief.txt"] = digest(plan.brief(task,row["condition"]).encode())
        hashes[root+"logic.go"] = digest(task.source)
        hashes[root+"initial.go"] = digest(task.tests)
        for key,_,value in references(row):
            hashes[root+key] = value
    require(sorted(hashes.keys()-files.keys()) == json.loads(files["omissions.json"]),
            "unaccounted evidence omission")
    for k,v in files.items():
        require(k in expected or k in ("omissions.json","EXPLORATION.md") or safe_extra(k)
                or (k in hashes and digest(v)==hashes[k]), "unknown or changed evidence")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)/"verified"
        write_new(root,files)
        require(read_tree(root)==files, "fresh extraction differs")
