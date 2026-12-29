"""Rebuild a small screened evidence set from the recorded sessions. Never export raw events."""
import io
import json
import os
from pathlib import Path
import re
import tarfile
import tempfile

import native_smoke as smoke
import study
from native_pair_case import BRIEF, TASK, starter

PREFIX = "kiln-native-02/"
LIMIT = 1048576


def require(ok, why):
    if not ok:
        raise ValueError(why)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2)+"\n").encode()


def read(path, maximum=LIMIT):
    if (path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1
            or path.stat().st_size > maximum):
        raise ValueError("unexpected link, file type or size")
    return path.read_bytes()


def complete(cells):
    return (len(cells) == 2 and all(c["pipeline"] == "complete" for c in cells)
            and len({c["observations"]["session_sha256"] for c in cells}) == 2)


def controlled(cells):
    return (complete(cells) and len({c["agent_sha256"] for c in cells}) == 1
            and all(c["route"] == "match" and c["context_status"] == "expected profile observed"
                    for c in cells))


def recovery_record(bundle, registration, events, variant):
    require(all(re.fullmatch("[0-9a-f]{64}", h) for h in (bundle, registration, events)),
            "invalid refusal evidence reference")
    return dict(archive_sha256=bundle, registration_sha256=registration, event_sha256=events,
                category="subscription_usage_limit", previous_reservations=1,
                replacement_for=variant, campaign_limit=3)


def report(result):
    cells = result["cells"]
    count = sum(c["pipeline"] == "complete" for c in cells)
    lines = ["# Kiln Native 02 — public Go verification", "",
             f"The host reserved {result['reserved']} of 2 worker sessions in this run. "
             f"{count} of 2 assignments completed the edit, check, handback and grading sequence.",
             "", "The two assignments share a brief and use different starters. A failing assertion "
             "can be the right result. The mechanical grade describes the frozen tests. "
             "Read the handback to assess the worker's explanation.", ""]
    if result["pipeline"] != "complete":
        lines += [f"The evaluation is incomplete. Last stage recorded was {result['stage']}. "
                  "An interrupted or missing observation cannot establish a professional failure.", ""]
    if "campaign_reserved" in result:
        lines += ["The previous first assignment ended at the subscription usage limit before any "
                  "worker output. That launch still counts. This run permits one replacement "
                  "and the unused second assignment. "
                  f"Across all registrations, the host reserved {result['campaign_reserved']} of 3 sessions.", ""]
    if result["controlled_pair"]:
        lines += ["Both sessions showed the expected role, public tool and OpenCode route. "
                  "The observer recorded no additional instruction groups.", ""]
    else:
        lines += ["The evidence does not establish a controlled pair. Withhold comparative conclusions "
                  "even if the workers completed their assignments.", ""]
    lines += [f"Total elapsed time was {result['elapsed_seconds']} seconds, including host checks.", ""]
    for i, c in enumerate(cells,1):
        where = f"worker-{i}"
        lines += [f"## Assignment {i} — {c['variant']} starter", "",
                  f"Recorded stage — {c['stage']}.", ""]
        if c.get("observations", {}).get("interruption_category") == "subscription_usage_limit":
            lines += ["The provider refused the request because the subscription usage limit was reached. "
                      "This interruption supplies no professional verdict.", ""]
        checks = c["checks"]
        if checks:
            journey = ", then ".join(x["status"] for x in checks)
            seen = c.get("observations",{}).get("feedback_matched")
            lines += [f"The public check results were {journey}. " + (
                "The CLI recorded the matching feedback." if seen else
                "Delivery of all feedback could not be confirmed."), ""]
        grade = c.get("submission")
        if grade:
            states = grade["runs"]
            if checks and checks[-1]["test_sha256"] == grade["test_sha256"]:
                lines += ["The final tests match the last public check.", ""]
            else:
                lines += ["The final tests have no matching last public check.", ""]
            if states["public"] == states["alternative"] == "passed":
                lines += ["The tests passed both correct versions. " +
                          " ".join(f"The {k} variant {states[k]}." for k in TASK.faults), ""]
                if c["variant"] == "faulty":
                    if states["grace"] == "failed":
                        lines += ["The final suite still exposed the supplied defect. "
                                  "Check that the explanation gives a valid example and accurate results.", ""]
                    elif states["grace"] == "passed":
                        lines += ["The final suite accepted the faulty starter. "
                                  "Inspect earlier snapshots for a failure that was later lost.", ""]
            else:
                lines += ["The suite did not pass both correct versions. "
                          "A failure on a faulty version alone cannot demonstrate detection.", ""]
        obs = c.get("observations",{})
        lines += [f"Context — {c.get('context_status','unobserved')}. "
                  f"OpenCode routing — {c.get('route','unknown')}. "
                  f"Completed steps recorded — {obs.get('step_finishes','unknown')}. "
                  f"Native seconds — {c.get('native_seconds','unknown')}.", "",
                  f"See `{where}/` for screened evidence. See `omissions.json` for withheld files.", ""]
    lines += ["## Interpretation", "",
              "The role and context hashes describe the local observation point. Runtime environment "
              "and date information can change between workers. The provider's internal prompt, "
              "request count and monetary cost are unknown. One assignment per starter cannot rank skills or roles.",
              "", "Check the input, expected and actual result in each handback. Distinguish a test correction "
              "from removing a valid failure. Record any false defect report on the correct starter.", ""]
    return "\n".join(lines).encode()


def required(reg,result):
    summary = report(result)
    if "continuation" in reg:
        parent = reg["continuation"]
        summary += ("\n## Original preflight\n\n"
                    "Agent inspection stopped before either reservation. The first continuation "
                    "kept both slots and the original order. Verify the original archive separately.\n\n"
                    f"Original archive SHA-256 `{parent['archive_sha256']}`\n\n"
                    f"Original registration SHA-256 `{parent['registration_sha256']}`\n").encode()
    if "recovery" in reg:
        refusal = reg["recovery"]
        summary += ("\n## Refused launch\n\n"
                    f"Refused run archive SHA-256 `{refusal['archive_sha256']}`\n\n"
                    f"Refused registration SHA-256 `{refusal['registration_sha256']}`\n").encode()
    files = {"registration.json":encode(reg), "result.json":encode(result), "REPORT.md":summary,
             "brief.txt":BRIEF.encode(), "go.mod":study.MODULE}
    for i,c in enumerate(result["cells"],1):
        files[f"worker-{i}/logic.go"] = starter(c["variant"])
    return files


def responses(result):
    for i,c in enumerate(result["cells"],1):
        folder = f"worker-{i}/"
        if c.get("answer_sha256"):
            yield folder+"answer.txt", folder+"answer.txt", c["answer_sha256"]
        if c.get("final_sha256") is not None:
            yield folder+"logic_test.go", folder+"final/logic_test.go", c["final_sha256"]
        for j,item in enumerate(c["checks"],1):
            base = folder+f"check-{j}"
            yield base+".txt", base+"/feedback.txt", item["feedback_sha256"]
            if item["test_sha256"] is not None:
                yield base+".go", base+"/snapshot/logic_test.go", item["test_sha256"]


def build(job, reg, result, withhold):
    files = required(reg,result)
    excluded = []
    for dest,src,digest in responses(result):
        body = read(job/src)
        require(smoke.sha(body)==digest, "response changed after capture")
        try:
            safe = smoke.safe(body) and not any(n.encode() in body for n in study.neutral.host_names())
        except (UnicodeError,ValueError):
            safe = False
        if withhold or not safe:
            excluded.append(dest)
        else:
            files[dest] = body
    files["omissions.json"] = encode(sorted(excluded))
    return files


def stage(job, reg, result):
    for name,body in build(job,reg,result,False).items():
        path = job/"export"/name
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as f:
            f.write(body)


def verify_score(score):
    require(set(score["runs"]) == set(TASK.sources())
            and score["outcome"] == study.outcome(score["runs"]), "grade inconsistent")


def validate(files, registration, disposition):
    from native_pair import context_status, model_route
    reg = json.loads(files["registration.json"])
    result = json.loads(files["result.json"])
    cells = result["cells"]
    expected_reg = registration(reg["order"])
    if "continuation" in reg:
        parent = reg["continuation"]
        require(set(parent) == {"archive_sha256","registration_sha256","image","opencode"}
                and all(re.fullmatch("[0-9a-f]{64}", parent[k])
                        for k in ("archive_sha256","registration_sha256","image"))
                and re.fullmatch(r"2\.\d+\.\d+", parent["opencode"])
                and (not cells or all(parent[k] == result[k] for k in ("opencode","image"))),
                "invalid original run reference or runtime")
        expected_reg["continuation"] = parent
    if "recovery" in reg:
        previous = reg["recovery"]
        require("continuation" in reg and result.get("campaign_reserved") == result["reserved"] + 1,
                "missing preflight or incorrect campaign reservations")
        expected_reg["recovery"] = recovery_record(previous["archive_sha256"],
            previous["registration_sha256"], previous["event_sha256"], reg["order"][0])
        expected_reg["budget"] = dict(expected_reg["budget"], replacement_sessions=1)
    else:
        require("campaign_reserved" not in result, "unexpected campaign reservations")
    require(sorted(reg["order"]) == ["correct","faulty"] and reg == expected_reg
            and smoke.sha(files["registration.json"]) == result["registration_sha256"],
            "different registration or harness revision")
    require(len(cells)<=2 and [c["variant"] for c in cells]==reg["order"][:len(cells)]
            and all(c["reserved"] in (0,1) for c in cells)
            and result["reserved"]==sum(c["reserved"] for c in cells), "budget or order mismatch")
    if result.get("control"):
        verify_score(result["control"])
        require(result["control"]["test_sha256"]==smoke.sha(TASK.tests()),"wrong control")
    if cells:
        require(result["control"]["outcome"]=="effective","unqualified controls")
    for cell in cells:
        checks = cell["checks"]
        if "interruption_category" in cell.get("observations", {}):
            require(cell["observations"]["interruption_category"] == "subscription_usage_limit"
                    and cell["observations"]["event_error"] and cell["reserved"] == 1,
                    "unsupported interruption category")
        require(len(checks)<=reg["budget"]["public_checks_each"]
                and [x["number"] for x in checks]==list(range(1,len(checks)+1)), "invalid check history")
        if cell.get("submission"):
            verify_score(cell["submission"])
            require(cell["submission"]["test_sha256"]==cell["final_sha256"],"wrong graded tests")
        if cell["pipeline"]=="complete":
            obs=cell["observations"]
            require(context_status(cell)==cell["context_status"] and model_route(cell)==cell["route"],
                    "inconsistent context or route")
            require(cell["reserved"]==1 and disposition(cell)=="complete"
                    and obs["answer_after_feedback"] and obs["session_sha256"]
                    and obs["delivered_sha256"]==[c["feedback_sha256"] for c in checks]
                    and 1 <= obs["step_finishes"] <= reg["budget"]["configured_steps_each"]
                    and obs["session_ids_seen"]==1, "missing completion evidence")
    require((result["pipeline"]=="complete") == complete(cells)
            and result["controlled_pair"] == controlled(cells), "incorrect overall classification")
    expected = required(reg,result)
    optional = {n:h for n,_,h in responses(result)}
    excluded = json.loads(files["omissions.json"])
    require(excluded==sorted(set(optional)-files.keys()), "invalid omission list")
    require(set(files)==set(expected) | {"omissions.json"} | (set(optional)-set(excluded)), "unexpected files")
    for key,data in files.items():
        require(len(data)<=LIMIT and smoke.safe(data),"screening needed")
        if key in expected:
            require(data==expected[key],"changed registered evidence")
        if key in optional:
            require(smoke.sha(data)==optional[key],"response does not match hash")
    return result


def pack(job, withhold=False):
    from native_pair import registration, disposition, event_evidence, context_status
    reg = json.loads(read(job/"registration.json"))
    result = json.loads(read(job/"result.json"))
    for i,c in enumerate(result["cells"],1):
        path=job/f"worker-{i}"
        require(json.loads(read(path/"cell.json"))==c,"cell changed")
        if c["reserved"]:
            marker=json.loads(read(path/"launch.json"))
            require(marker["registered"]==result["registration_sha256"] and marker["reserved"]==1,
                    "wrong reservation")
        if c.get("observations"):
            obs,answer=event_evidence(read(path/"events.jsonl",64*LIMIT),c["checks"])
            require(obs==c["observations"] and (smoke.sha(answer) if answer else None)==c.get("answer_sha256"),
                    "event evidence changed")
            if "context_status" in c:
                require(context_status(c)==c["context_status"],"context changed")
        if "submission" in c:
            require(smoke.summary(json.loads(read(path/"grade.json")))==c["submission"],"grade changed")
        for item in c["checks"]:
            raw=json.loads(read(path/f"check-{item['number']}"/"go.json"))
            require(raw["status"]==item["status"],"public check changed")
    files = build(job,reg,result,False)
    root = job/"export"
    require(not root.is_symlink() and root.is_dir(),"missing export")
    actual = {}
    for p in root.rglob("*"):
        require(not p.is_symlink(),"linked export item")
        if not p.is_dir():
            actual[p.relative_to(root).as_posix()] = read(p)
    require(files==actual,"staged export changed")
    if withhold:
        files = build(job,reg,result,True)
    validate(files,registration,disposition)
    files["SHA256SUMS"] = smoke.checksums(files)
    dest = job/("kiln-native-02-recovery.tar.gz" if "recovery" in reg else "kiln-native-02.tar.gz")
    with tempfile.TemporaryDirectory(dir=job) as tmp:
        trial = Path(tmp)/dest.name
        with tarfile.open(trial,"w:gz") as out:
            for name, body in sorted(files.items()):
                member = tarfile.TarInfo(PREFIX+name)
                member.size,member.mode = len(body),0o600
                out.addfile(member,io.BytesIO(body))
        verify(trial,registration,disposition)
        os.link(trial,dest)
    return dest


def members(bundle):
    files = {}
    with tarfile.open(fileobj=io.BytesIO(bundle), mode="r:gz") as archive:
        for member in archive:
            name = member.name.removeprefix(PREFIX)
            require(member.isfile() and member.name==PREFIX+name and name not in files
                    and len(files)<40 and 0<=member.size<=LIMIT and ".." not in name
                    and not name.startswith("/"),"unexpected archive member")
            files[name] = archive.extractfile(member).read()
    require(files.pop("SHA256SUMS",None)==smoke.checksums(files),"invalid manifest")
    return files


def verify(path,registration,disposition):
    return validate(members(read(path, 40*LIMIT)),registration,disposition)
