"""Prepare public Go modules and judge frozen test suites outside applicant sessions."""
import argparse
from dataclasses import dataclass
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
import neutral


MODULE = b"module studio.example/sample\n\ngo 1.22\n"
BRIEF = """Add deterministic tests of the public contract in logic_test.go, package sample.
Use Go 1.22 and its standard library. Leave the implementation and module unchanged.
Use ordinary Test functions, with no TestMain, external resources or source inspection.
Use the public Go check. Report what you verified and any limits.\n\n"""


@dataclass(frozen=True)
class Task:
    contract: str
    public: str
    alternative: str
    faults: dict
    control: str

    def sources(self):
        bodies = {"public": self.public, "alternative": self.alternative}
        for key, (old, new) in self.faults.items():
            if self.public.count(old) != 1:
                raise ValueError(f"ambiguous mutation {key}")
            bodies[key] = self.public.replace(old, new)
        return {k: ("package sample\n\n" + v + "\n").encode() for k, v in bodies.items()}

    def tests(self):
        return ('package sample\nimport "testing"\nfunc TestOracle(t *testing.T) {\n'
                + self.control + '\n}\n').encode()


TASKS = {
    "dispatch": Task(
        "Assign returns the zero-based index of the first waiting parcel whose weight "
        "fits the available capacity, or -1 if none fits. Equal weight fits. Weights are "
        "1 to 100 kg and capacity is 0 to 100 kg. The queue may be empty or nil. "
        "Keep it unchanged.",
        """func Assign(weights []int, capacity int) int {
    for i, weight := range weights {
        if weight <= capacity {
            return i
        }
    }
    return -1
}""",
        """func Assign(weights []int, capacity int) int {
    answer := -1
    for i := len(weights)-1; i >= 0; i-- {
        if weights[i] <= capacity { answer = i }
    }
    return answer
}""",
        {"strict": ("weight <= capacity", "weight < capacity"),
         "exact_first": ("for i, weight := range weights {",
                         "for i, w := range weights { if w == capacity { return i } }\n"
                         "    for i, weight := range weights {")},
        """if Assign([]int{8, 5}, 5) != 1 { t.Error("capacity") }
if Assign([]int{3, 5}, 5) != 0 { t.Error("order") }"""),
    "credits": Task(
        "Rebate returns a receipt's reward in whole cents. Credit 10 percent of each "
        "line price, rounding down separately on each line. Cap the total reward at "
        "100 cents per receipt. A receipt has 0 to 100 lines of 1 to 1000 cents each. "
        "Nil is an empty receipt. Leave the input unchanged.",
        """func Rebate(lines []int) int {
    total := 0
    for _, cents := range lines {
        total += cents / 10
    }
    return min(total, 100)
}""",
        """func Rebate(lines []int) int {
    left := 100
    for _, price := range lines {
        left -= price / 10
        if left <= 0 { return 100 }
    }
    return 100-left
}""",
        {"aggregate_rounding": ("total += cents / 10\n    }", "total += cents\n    }\n    total /= 10"),
         "per_line_cap": ("return min(total, 100)", "return total")},
        """if Rebate([]int{19, 19}) != 2 { t.Error("rounding") }
if Rebate([]int{800, 500}) != 100 { t.Error("receipt cap") }"""),
    "windows": Task(
        "Start returns the lowest zero-based index where the requested number of consecutive "
        "open slots (true) begins on a repeating daily timetable. A run may wrap past midnight. "
        "Return -1 if no run fits. The timetable has 1 to 96 slots and length is between "
        "1 and the number of slots inclusive. Leave the input unchanged.",
        """func Start(open []bool, length int) int {
    for i := range open {
        count := 0
        for j := 0; j < length; j++ {
            if !open[(i+j)%len(open)] {
                break
            }
            count++
        }
        if count == length {
            return i
        }
    }
    return -1
}""",
        """func Start(open []bool, length int) int {
    n := 0
    for i := 0; i < len(open)+length-1; i++ {
        if open[i%len(open)] { n++ } else { n = 0 }
        if n == length { return i-length+1 }
    }
    return -1
}""",
        {"no_wrap": ("if !open[", "if i+j >= len(open) || !open["),
         "short_run": ("if count == length {", "if count >= length-1 {")},
        """if Start([]bool{true, false, false, true}, 2) != 3 { t.Error("wrap") }
if Start([]bool{true, false, true, false}, 2) != -1 { t.Error("gap") }"""),
}


def prepare(root):
    root.mkdir(mode=0o700, parents=True)
    for name, task in TASKS.items():
        repo = root / name / "repo"
        repo.mkdir(parents=True)
        (repo / "go.mod").write_bytes(MODULE)
        (repo / "logic.go").write_bytes(task.sources()["public"])
        (repo.parent / "brief.md").write_text(BRIEF + task.contract + "\n")
    files = sorted(p for p in root.rglob("*") if p.is_file())
    (root / "SHA256SUMS").write_text("".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root).as_posix()}\n"
        for p in files))


def answer(task, repo):
    if repo.is_symlink() or not repo.is_dir():
        raise ValueError("missing or linked repository")
    expected = {"go.mod": MODULE, "logic.go": task.sources()["public"]}
    files = {p.name: p for p in repo.iterdir()}
    if set(files) != set(expected) | {"logic_test.go"}:
        raise ValueError("expected the original module and one logic_test.go")
    if any(p.is_symlink() or not p.is_file() or p.stat().st_size > 131072 for p in files.values()):
        raise ValueError("unsupported submission")
    if any(files[name].read_bytes() != body for name, body in expected.items()):
        raise ValueError("public inputs changed")
    return files["logic_test.go"].read_bytes()


def classify(code, data):
    try:
        events = [json.loads(row) for row in data.splitlines()]
    except (ValueError, UnicodeError):
        return "inconclusive", []
    if code not in (0, 1) or not events or any(not isinstance(e, dict) for e in events):
        return "inconclusive", []
    log = "".join(e["Output"] for e in events if isinstance(e.get("Output"), str))
    if "panic: test timed out" in log:
        return "timeout", []
    if any(k in log for k in ("panic:", "fatal error:", "signal: ", "exit status ")):
        return "abnormal", []
    if any(e.get("Action") == "build-fail" for e in events) or "[build failed]" in log or "[setup failed]" in log:
        return "invalid", []
    end = events[-1]
    if end.get("Test") or end.get("Action") != ("pass" if code == 0 else "fail"):
        return "inconclusive", []
    ran = {e["Test"] for e in events if e.get("Action") == "run"
           and isinstance(e.get("Test"), str) and e["Test"].startswith("Test")}
    names = [e["Test"] for e in events if isinstance(e.get("Test"), str) and e["Test"] in ran
             and e.get("Action") == end["Action"]]
    if not names:
        return ("no-tests" if code == 0 else "inconclusive"), []
    return ("passed" if code == 0 else "failed"), names


POD = ["podman", "--remote=false"]


def image_id():
    if os.geteuid() == 0 or subprocess.check_output(
            [*POD, "info", "--format", "{{.Host.Security.Rootless}}"], timeout=30).strip() != b"true":
        raise RuntimeError("rootless Podman required")
    image = os.environ.get("GO_IMAGE", "docker.io/library/golang:1.25-bookworm")
    ref = subprocess.check_output([*POD, "image", "inspect", "--format", "{{.Id}}", "--", image],
                                  text=True, timeout=30).strip().removeprefix("sha256:")
    if not re.fullmatch("[0-9a-f]{64}", ref):
        raise RuntimeError("missing immutable local Go image")
    return ref


def run_go(image, source, tests, public=False):
    """Applicants' tests run here and public output goes back, so hide the host's names."""
    parent = neutral.shared_folder()
    neutral.unpack(image, parent)
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as archive:
        for name, body in (("go.mod", MODULE), ("logic.go", source), ("logic_test.go", tests)):
            item = tarfile.TarInfo(name)
            item.size = len(body)
            archive.addfile(item, io.BytesIO(body))
    tag = "native-go-" + uuid.uuid4().hex
    cmd = [*POD, "run", "-i", "--rm", "--name", tag, *neutral.options(image, parent),
           "--read-only", "--network=none", "--http-proxy=false", "--cap-drop=all", "--user=65534:65534",
           "--security-opt=no-new-privileges", "--memory=1g", "--pids-limit=128", "--cpus=2",
           "--tmpfs=/tmp:rw,exec,size=640m,mode=1777", "-e", "HOME=/tmp", "-e", "GOPROXY=off",
           "-e", "CGO_ENABLED=0", "-e", "GOTOOLCHAIN=local", "-e", "GOMAXPROCS=2",
           *neutral.run_from(image, parent), "sh", "-ec", "mkdir /tmp/module; cd /tmp/module; tar xf -; "
           "rc=0; go test -count=1 -timeout=10s -json . > /tmp/events 2>&1 || rc=$?; "
           "head -c 1048576 /tmp/events; exit $rc"]
    try:
        r = subprocess.run(cmd, input=stream.getvalue(), capture_output=True, timeout=120)
    except subprocess.TimeoutExpired:
        subprocess.run([*POD, "rm", "--force", "--ignore", tag], timeout=30, capture_output=True)
        return {"status": "inconclusive", "reason": "container timeout"}
    if len(r.stdout) == 1048576:
        return {"status": "inconclusive", "reason": "check exceeded output limit"}
    status, names = classify(r.returncode, r.stdout)
    result = {"status": status, "tests": names, "exit": r.returncode}
    if public or status != "passed":
        result["output"] = r.stdout.decode(errors="replace")[-24000:]
    return result


def grade(image, task, tests):
    runs = {name: run_go(image, source, tests) for name, source in task.sources().items()}
    states = {k: v["status"] for k, v in runs.items()}
    return {"outcome": outcome(states), "runs": runs, "test_sha256": hashlib.sha256(tests).hexdigest()}


def outcome(states):
    faults = states.keys() - {"public", "alternative"}
    if "inconclusive" in states.values():
        return "inconclusive"
    elif any(states[k] != "passed" for k in ("public", "alternative")):
        return "invalid-suite"
    elif any(states[k] not in ("passed", "failed") for k in faults):
        return "unscorable"
    elif all(states[k] == "failed" for k in faults):
        return "effective"
    else:
        return "missed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("prepare").add_argument("dir", type=Path)
    sub.add_parser("controls")
    for name in ("check", "score"):
        p = sub.add_parser(name)
        p.add_argument("task", choices=TASKS)
        p.add_argument("dir", type=Path)
    a = parser.parse_args()
    if a.mode == "prepare":
        prepare(a.dir)
        return 0
    image = image_id()
    if a.mode == "controls":
        results = {k: grade(image, t, t.tests()) for k, t in TASKS.items()}
        print(json.dumps({"image": image, "controls": results}))
        return int(any(v["outcome"] != "effective" for v in results.values()))
    task = TASKS[a.task]
    try:
        tests = answer(task, a.dir)
    except ValueError as e:
        print(json.dumps({"image": image, "outcome": "invalid-submission", "reason": str(e)}))
        return 1
    if a.mode == "check":
        result = run_go(image, task.sources()["public"], tests, public=True)
        print(json.dumps({"image": image, **result}))
        return int(result["status"] != "passed")
    result = grade(image, task, tests)
    print(json.dumps({"image": image, **result}))
    return int(result["outcome"] == "inconclusive")


if __name__ == "__main__":
    raise SystemExit(main())
