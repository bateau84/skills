"""Run one Go suite in the isolated container. Only host faults count as infrastructure errors."""
import io
import json
import re
import subprocess
import tarfile
import uuid

import neutral
import study

CAP = 32 * 1024 * 1024
KINDS = ("Test", "Fuzz", "Example")


def classify(code, data):
    """An ordinary suite always gets a verdict, however noisy or badly written it is."""
    if code not in (0, 1) or not data:
        return "infrastructure", []
    if len(data) >= CAP:
        return "flooded", []
    try:
        events = [json.loads(row) for row in data.splitlines()]
    except (ValueError, UnicodeError):
        return "infrastructure", []
    if not events or any(not isinstance(e, dict) for e in events):
        return "infrastructure", []
    lines = "".join(e["Output"] for e in events if isinstance(e.get("Output"), str)).splitlines()
    # Go indents test messages. Only the runtime writes these at the start of a line.
    if any(row.startswith("panic: test timed out") for row in lines):
        return "timeout", []
    if any(re.match(r"(panic|fatal error|signal|exit status)(:| \d)", row) for row in lines):
        return "abnormal", []
    if any(e.get("Action") == "build-fail" for e in events) or any(
            row.startswith("FAIL") and row.endswith(("[build failed]", "[setup failed]")) for row in lines):
        return "invalid", []
    end = "pass" if code == 0 else "fail"
    names = sorted({e["Test"] for e in events if isinstance(e.get("Test"), str)
                    and e["Test"].startswith(KINDS) and e.get("Action") == end})
    if not names:
        return ("no-tests" if code == 0 else "abnormal"), []
    return ("passed" if code == 0 else "failed"), names


def run(image, source, tests):
    """The same container limits as the earlier studies, with room for verbose suites."""
    parent = neutral.shared_folder()
    neutral.unpack(image, parent)
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as archive:
        for name, body in (("go.mod", study.MODULE), ("logic.go", source), ("logic_test.go", tests)):
            item = tarfile.TarInfo(name)
            item.size = len(body)
            archive.addfile(item, io.BytesIO(body))
    tag = "native-go-" + uuid.uuid4().hex
    cmd = [*study.POD, "run", "-i", "--rm", "--name", tag, *neutral.options(image, parent),
           "--read-only", "--network=none", "--http-proxy=false", "--cap-drop=all", "--user=65534:65534",
           "--security-opt=no-new-privileges", "--memory=1g", "--pids-limit=128", "--cpus=2",
           "--tmpfs=/tmp:rw,exec,size=640m,mode=1777", "-e", "HOME=/tmp", "-e", "GOPROXY=off",
           "-e", "CGO_ENABLED=0", "-e", "GOTOOLCHAIN=local", "-e", "GOMAXPROCS=2",
           *neutral.run_from(image, parent), "sh", "-ec", "mkdir /tmp/module; cd /tmp/module; tar xf -; "
           f"rc=0; go test -count=1 -timeout=10s -json . 2>&1 | head -c {CAP} > /tmp/events; "
           # The pipe hides Go's exit code. The last package event records it.
           "tail -n 1 /tmp/events | grep -q '\"Action\":\"pass\"' || rc=1; cat /tmp/events; exit $rc"]
    try:
        r = subprocess.run(cmd, input=stream.getvalue(), capture_output=True, timeout=120)
    except subprocess.TimeoutExpired:
        subprocess.run([*study.POD, "rm", "--force", "--ignore", tag], timeout=30, capture_output=True)
        return dict(status="infrastructure", tests=[], output="", reason="container timeout")
    status, names = classify(r.returncode, r.stdout)
    return dict(status=status, tests=names, exit=r.returncode, output=r.stdout[-24000:].decode(errors="replace"))
