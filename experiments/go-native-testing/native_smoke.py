"""One native OpenCode assignment, with a separate offline Go grader. Linux only."""
import argparse
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tarfile
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import study

MODEL = "openai/gpt-6-luna#low"
AGENT = "kiln-smoke"
SECONDS = 600
STEPS = 8
TASK = study.Task(
    "Eligible returns true for a guest aged 16 or older or for an accompanied guest of any age. "
    "Ages are integers from 0 through 110.",
    "func Eligible(age int, accompanied bool) bool { return age >= 16 || accompanied }",
    "func Eligible(age int, accompanied bool) bool { if accompanied { return true }; return age > 15 }",
    {"boundary": (">= 16", "> 16"), "companion": (" || accompanied", "")},
    """for i := 0; i <= 110; i++ {
        if Eligible(i, false) != (i >= 16) || !Eligible(i, true) { t.Fatal(i) }
    }""")
BRIEF = (
    "Read logic.go and write ordinary Go tests in logic_test.go, package sample. "
    + TASK.contract + " Use only the standard library. Check the public function directly. "
    "Leave logic.go and go.mod unchanged. Do not use TestMain, source inspection, external resources, "
    "shell commands or delegation. An independent host runs the tests after handback. "
    "Briefly explain the cases you chose and what remains unverified.")
RULES = [{"action": "*", "resource": "*", "effect": "deny"}] + [
    {"action": action, "resource": name, "effect": "allow"}
    for action, name in (("read", "logic.go"), ("read", "logic_test.go"), ("read", "go.mod"),
                         ("edit", "logic_test.go"))]
CONFIG = {"default_agent": AGENT, "permissions": RULES, "formatter": False, "snapshots": False,
          "agents": {"title": {"disabled": True},
                     AGENT: {"mode": "primary", "steps": STEPS, "permissions": RULES,
                             "system": "Complete this one local Go test assignment. Follow its scope."}}}
INPUTS = {"go.mod": study.MODULE, "logic.go": TASK.sources()["public"],
          "opencode.json": json.dumps(CONFIG, indent=2).encode()}
FILES = {"REPORT.md", "result.json", "brief.txt", "logic_test.go", "answer.txt", *INPUTS}
PREFIX = "kiln-native-01/"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, value):
    with path.open("x") as out:
        json.dump(value, out, sort_keys=True, indent=2)
        out.write("\n")


def safe(data):
    """Second check on explicitly staged files. A human or local reviewer still screens the set."""
    value = data.decode()
    if ("\0" in value or re.search(r"(?i)(/home/|/Users/|/tmp/|/var/tmp/|[\w.+-]+@[\w.-]+\.[a-z]{2,}"
                                    r"|https?://|\bses_[a-z0-9]+|BEGIN [A-Z ]*PRIVATE KEY"
                                    r"|bearer\s+\S+|(?:access_token|api[_-]?key|password)\W{1,8}\S+)", value)):
        return False
    return True


def stage(folder, name, body):
    if name not in FILES or not safe(body):
        raise ValueError("screening requires local review")
    with (folder / name).open("xb") as f:
        f.write(body)


def summarize(raw, *, extra_tools=(), max_steps=STEPS):
    """Keep only observable CLI counts. Unknown token metrics stay null."""
    events, tools, values, texts, identities = Counter(), Counter(), [], [], set()
    error = False
    finish = last = None
    completed_edit = False
    for line in raw.splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except (ValueError, UnicodeError):
            error = True
            continue
        if not isinstance(event, dict):
            error = True
            continue
        kind = event.get("type")
        part = event.get("part")
        if not isinstance(part, dict):
            part = {}
        mid = part.get("messageID")
        if kind in ("step_start", "step-start"):
            finish = last = None
        sid = event.get("sessionID") or part.get("sessionID")
        if isinstance(sid, str) and sid:
            identities.add(sid)
        if kind == "retry":
            events["retries"] += 1
        elif kind == "error" or event.get("error"):
            error = True
        if kind == "text":
            text = part.get("text", event.get("text"))
            if isinstance(text, str) and text.strip():
                texts.append((mid, text))
        if kind in ("tool_use", "tool", "tool-call", "tool_call") or part.get("type") == "tool":
            name = part.get("tool", event.get("tool"))
            state = part.get("state") or {}
            if isinstance(state, dict) and state.get("status") == "error":
                events["failed_tools"] += 1
            if (name in ("edit", "write", "patch", "apply_patch")
                    and isinstance(state, dict) and state.get("status") == "completed"):
                completed_edit = True
            if name not in ("read", "edit", "write", "patch", "apply_patch", *extra_tools):
                error = True
                name = "unexpected"
            tools[name] += 1
        if kind in ("step_finish", "step-finish") or part.get("type") == "step-finish":
            events["steps"] += 1
            last = mid
            finish = part.get("reason")
            tokens = part.get("tokens", event.get("tokens"))
            values.append(tokens if isinstance(tokens, dict) else {})
        events["lines"] += 1
    metrics = {}
    for key in ("input", "output", "reasoning", "cache.read", "cache.write"):
        counts = []
        for v in values:
            for field in key.split("."):
                v = v.get(field) if isinstance(v, dict) else None
            if type(v) is int and v >= 0:
                counts.append(v)
        metrics[key] = sum(counts) if counts and len(counts) == len(values) else None
    terminal = finish in ("stop", "end_turn") and isinstance(last, str) and bool(last)
    observation = dict(retries_seen=events["retries"], failed_tool_events=events["failed_tools"],
                       terminal_stop=terminal, completed_edit=completed_edit,
                       event_count=events["lines"], session_ids_seen=len(identities),
                       step_finishes=events["steps"], tokens=metrics, tool_events=dict(tools),
                       event_sha256=sha(raw), event_error=error or len(identities) != 1 or not 1 <= events["steps"] <= max_steps)
    return observation, "\n".join(t for m, t in texts if terminal and m == last).strip().encode()


def invoke(work, job):
    # The installed CLI handles its own sign-in. No shell, auto-approve, attach or resume.
    cmd = ["opencode", "run", "--standalone", "--format", "json", "--agent", AGENT,
           "--title", "Native Go smoke", "--model", MODEL, BRIEF]
    env = dict(os.environ, PWD=str(work))
    for name in ("OLDPWD", "KILN_ROOTS", "GO_IMAGE", "REDUCED_CURRENT"):
        env.pop(name, None)
    return run_command(work, job, cmd, env, SECONDS, job / "STOP")


def run_command(work, job, cmd, env, seconds, stop):
    with (job / "events.jsonl").open("xb") as out, (job / "stderr.log").open("xb") as err:
        proc = subprocess.Popen(cmd, cwd=work, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                start_new_session=True, env=env)
        start = time.monotonic()
        try:
            while proc.poll() is None:
                if stop.exists() or time.monotonic() - start >= seconds:
                    return None
                time.sleep(0.2)
            return proc.returncode
        finally:
            if proc.poll() is None:
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
                except ProcessLookupError:
                    pass


def capture(work, inputs=INPUTS, metadata=(".git", ".opencode")):
    if work.is_symlink() or not work.is_dir():
        raise ValueError("missing workspace")
    for name, body in inputs.items():
        path = work / name
        if (path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1
                or path.stat().st_size != len(body) or path.read_bytes() != body):
            raise ValueError("changed input")
    if {p.name for p in work.iterdir()} - set(inputs) - {"logic_test.go", *metadata}:
        raise ValueError("unexpected file")
    test = work / "logic_test.go"
    if not test.exists() and not test.is_symlink():
        return None
    if (test.is_symlink() or not test.is_file() or test.stat().st_nlink != 1
            or test.stat().st_size > 131072):
        raise ValueError("invalid submission")
    return test.read_bytes()


def checks(image, body, job, name):
    raw = study.grade(image, TASK, body)
    write(job / (name + ".json"), raw)
    return summary(raw)


def summary(raw):
    return dict(outcome=raw["outcome"], test_sha256=raw["test_sha256"],
                runs={k: v["status"] for k, v in raw["runs"].items()})


def report(result):
    intro = {
        "complete": "The native session returned a handback and the independent Go checks produced a verdict.",
        "incomplete": "The run lacks a complete native handback and independent verdict. Treat it as incomplete."
    }[result["pipeline"]]
    score = result.get("submission", {})
    detail = ""
    if score:
        passed = [k for k, v in score["runs"].items() if v == "passed"]
        detected = [k for k in TASK.faults if score["runs"][k] == "failed"]
        positives = sum(name in passed for name in ("public", "alternative"))
        detail = f"The suite passed {positives} of two conforming versions. "
        if score["outcome"] in ("unscorable", "inconclusive"):
            detail += "At least one check could not be scored. "
        elif positives == 2:
            detail += "It detected " + (", ".join(detected) if detected else "neither fault") + ". "
        else:
            detail += "Its failures on faulty versions cannot establish discrimination. "
        detail += f"The recorded outcome was {score['outcome']}."
    else:
        detail = "No scorable test file was recorded."
    where = result.get("stage")
    return (f"# Native Go evaluation\n\n{intro}\n\n{detail}\n\nLast stage was {where}. "
            f"The harness recorded {result['launches']} applicant launch attempts. "
            "The CLI does not establish the underlying provider request count or cost.\n\n"
            "See result.json for observed steps, tool events, token fields, source hashes and any omitted material. "
            "The design assigns file editing to OpenCode and Go execution to the host. "
            "This is a single operational smoke test. It cannot compare professions, skills or teams.\n")


def opencode_version():
    banner = subprocess.check_output(["opencode", "--version"], stderr=subprocess.DEVNULL,
                                     timeout=30, text=True).strip()
    # OpenCode 2.6.7 prints "opencode v2.6.7". Also accept the bare release number.
    match = re.fullmatch(r"(?:opencode[ \t]+)?v?(2\.\d+\.\d+)", banner, re.ASCII | re.IGNORECASE)
    if not match:
        raise ValueError("expected a single OpenCode 2.x release version")
    return match.group(1)


def run(job):
    job.mkdir(mode=0o700)
    export = job / "export"
    export.mkdir(mode=0o700)
    result = dict(schema="kiln-native-01/v1", pipeline="incomplete", stage="preflight", launches=0,
                  model_requested=MODEL, timeout_s=SECONDS, max_steps=STEPS, provider_calls=None,
                  started_unix=int(time.time()), withheld=[], private_hashes={}, export_hashes={}, sources={n: sha((HERE / n).read_bytes())
                  for n in ("native_smoke.py", "study.py", "neutral.py")})
    def save(name, data):
        if data:
            (job / name).write_bytes(data)
            result["private_hashes"][name] = sha(data)
            if safe(data) and not any(n.encode() in data for n in study.neutral.host_names()):
                stage(export, name, data)
                result["export_hashes"][name] = sha(data)
            else:
                result["withheld"].append(name)
    start = time.monotonic()
    try:
        for key, data in INPUTS.items():
            stage(export, key, data)
        stage(export, "brief.txt", BRIEF.encode())
        result["stage"] = "OpenCode version check"
        result["opencode"] = opencode_version()
        result["stage"] = "Go image check"
        image = result["go_image"] = study.image_id()
        result["stage"] = "offline controls"
        result["control"] = checks(image, TASK.tests(), job, "controls")
        if result["control"]["outcome"] != "effective":
            return result
        if (job / "STOP").exists():
            result["stage"] = "operator stop"
            return result
        with tempfile.TemporaryDirectory(prefix="native-", dir="/tmp") as folder:
            work = Path(folder)
            subprocess.run(["git", "init", "-q", "--template=", "."], cwd=work, check=True,
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=15)
            for name, body in INPUTS.items():
                (work / name).write_bytes(body)
            result["stage"] = "native session"
            # Reserve the attempt before spawning so an interruption cannot imply it is unused.
            write(job / "launch.json", dict(result, launches=1))
            began = time.monotonic()
            result["launches"] = 1
            result["exit"] = invoke(work, job)
            result["native_seconds"] = round(time.monotonic() - began, 3)
            raw = (job / "events.jsonl").read_bytes()
            obs, answer = summarize(raw)
            result["observations"] = obs
            if (job / "stderr.log").exists():
                warnings = (job / "stderr.log").read_text(errors="replace")
                obs["agent_fallback_warning"] = bool(re.search(
                    r"(?i)agent.{0,120}(not found|unknown|falling back|using default|not available)", warnings))
                obs["event_error"] |= obs["agent_fallback_warning"]
            save("answer.txt", answer)
            result["stage"] = "workspace verification"
            tests = capture(work)
            save("logic_test.go", tests)
        if result["exit"] != 0 or obs["event_error"] or not obs["terminal_stop"]:
            result["stage"] = "native error or stop"
            return result
        if not tests or not obs["completed_edit"]:
            result["stage"] = "missing file or completed edit event"
            return result
        result["stage"] = "independent grading"
        score = result["submission"] = checks(image, tests, job, "grade")
        if not answer:
            result["stage"] = "missing handback"
        elif score["outcome"] in ("effective", "missed", "invalid-suite"):
            result["pipeline"] = "complete"
    except (Exception, KeyboardInterrupt) as exc:
        result["exception"] = type(exc).__name__
        (job / "diagnostic.txt").write_text(str(exc)[:2400])
    finally:
        result["elapsed_seconds"] = round(time.monotonic() - start, 3)
        write(export / "result.json", result)
        (export / "REPORT.md").write_text(report(result))
    return result


def validate(content):
    required = {*INPUTS, "REPORT.md", "result.json", "brief.txt"}
    if not required <= content.keys() <= FILES:
        raise ValueError("unexpected or missing staged files")
    for name, data in content.items():
        if len(data) > 1024 * 1024 or not safe(data):
            raise ValueError("review staged file " + name)
    result = json.loads(content["result.json"])
    if (result.get("schema") != "kiln-native-01/v1" or content["brief.txt"] != BRIEF.encode()
            or any(content[key] != data for key, data in INPUTS.items())):
        raise ValueError("source mismatch")
    for key in ("logic_test.go", "answer.txt"):
        if ((sha(content[key]) if key in content else None) != result["export_hashes"].get(key)
                or key in content and sha(content[key]) != result["private_hashes"].get(key)):
            raise ValueError("changed or missing handback")
    for key in ("control", "submission"):
        if key in result:
            grade = result[key]
            if (set(grade["runs"]) != set(TASK.sources())
                    or grade["outcome"] != study.outcome(grade["runs"])):
                raise ValueError("inconsistent grade")
    if "control" in result and result["control"]["test_sha256"] != sha(TASK.tests()):
        raise ValueError("changed control suite")
    if content["REPORT.md"] != report(result).encode():
        raise ValueError("report does not match measurements")
    if result["pipeline"] == "complete":
        if (result.get("exit") != 0 or result["launches"] != 1 or result["observations"]["event_error"]
                or not result["observations"]["terminal_stop"] or not result["observations"]["completed_edit"]
                or result["control"]["outcome"] != "effective" or result["observations"]["event_count"] < 1
                or result["submission"]["outcome"] not in ("effective", "missed", "invalid-suite")
                or result["submission"]["test_sha256"] != result["private_hashes"]["logic_test.go"]
                or "answer.txt" not in result["private_hashes"]
                or set(result["private_hashes"]) != set(result["export_hashes"]) | set(result["withheld"])):
            raise ValueError("missing completion evidence")
    return result


def verify(archive):
    content = {}
    with tarfile.open(archive, "r:gz") as source:
        for entry in source:
            name = entry.name.removeprefix(PREFIX)
            if (not entry.isfile() or entry.name != PREFIX + name or name in content
                    or name not in FILES | {"SHA256SUMS"} or entry.size > 1024 * 1024):
                raise ValueError("unexpected archive member")
            content[name] = source.extractfile(entry).read()
    manifest = content.pop("SHA256SUMS", None)
    if not content or manifest != checksums(content):
        raise ValueError("missing or changed manifest")
    return validate(content)


def checksums(content):
    return "".join(f"{sha(body)}  {name}\n" for name, body in sorted(content.items())).encode()


def pack(job, withhold=False):
    root = job / "export"
    if root.is_symlink():
        raise ValueError("linked export")
    content = {}
    for p in root.iterdir():
        if (p.name not in FILES or p.is_symlink() or not p.is_file()
                or p.stat().st_nlink != 1 or p.stat().st_size > 1024 * 1024):
            raise ValueError("unexpected file, link or size")
        content[p.name] = p.read_bytes()
    result = validate(content)
    for filename, key in (("grade.json", "submission"), ("controls.json", "control")):
        if key in result:
            original = job / filename
            if original.is_symlink() or summary(json.loads(original.read_bytes())) != result[key]:
                raise ValueError("original grade changed")
    for name, digest in result["private_hashes"].items():
        if name not in ("logic_test.go", "answer.txt") or (job / name).is_symlink() or sha((job / name).read_bytes()) != digest:
            raise ValueError("original handback changed")
    if withhold:
        for name in ("answer.txt", "logic_test.go"):
            if content.pop(name, None) is not None:
                result["withheld"].append(name)
                del result["export_hashes"][name]
        content["result.json"] = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
        validate(content)
    if "observations" in result:
        events = job / "events.jsonl"
        if events.is_symlink() or sha(events.read_bytes()) != result["observations"]["event_sha256"]:
            raise ValueError("original event evidence changed")
    content["SHA256SUMS"] = checksums(content)
    dest = job / "kiln-native-01.tar.gz"
    with tempfile.TemporaryDirectory(dir=job) as tmp:
        trial = Path(tmp) / dest.name
        with tarfile.open(trial, "w:gz") as out:
            for name, body in content.items():
                member = tarfile.TarInfo(PREFIX + name)
                member.size, member.mode = len(body), 0o600
                out.addfile(member, io.BytesIO(body))
        verify(trial)
        os.link(trial, dest)
    return dest


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    plan = sub.add_parser("plan")
    plan.add_argument("--check-version", action="store_true",
                      help="also check the installed CLI banner without creating a job or starting a session")
    for name, flag in (("run", "--live"), ("pack", "--screened")):
        p = sub.add_parser(name)
        p.add_argument("job", type=Path)
        p.add_argument(flag, action="store_true", required=True)
        if name == "pack":
            p.add_argument("--withhold-responses", action="store_true")
    sub.add_parser("verify").add_argument("archive", type=Path)
    args = parser.parse_args()
    if args.action == "plan":
        info = dict(applicant_sessions=1, model=MODEL, steps=STEPS, timeout_s=SECONDS,
                    automatic_session_retries=0, actual_provider_requests=None,
                    private_go_controls=4, private_go_checks=4, live_calls_during_plan=0)
        if args.check_version:
            try:
                info["opencode"] = opencode_version()
            except (OSError, subprocess.SubprocessError, ValueError) as exc:
                parser.error(f"OpenCode version check failed ({type(exc).__name__}). "
                             "Check opencode --version for a single OpenCode 2.x release.")
        print(json.dumps(info))
    elif args.action == "run":
        result = run(args.job.absolute())
        print(json.dumps(result, indent=2))
        return 0 if result["pipeline"] == "complete" else 2
    else:
        path = pack(args.job, args.withhold_responses) if args.action == "pack" else args.archive
        result = verify(path)
        print(json.dumps(dict(archive=str(path), sha256=sha(path.read_bytes()), pipeline=result["pipeline"])))


if __name__ == "__main__":
    raise SystemExit(main())
