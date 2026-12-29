"""Trusted host for one file-only OpenCode worker. Only this process starts Podman."""
import contextlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import native_smoke as smoke
import study

AGENT = "kiln-pair"
TOOL = "kiln_check"
MODEL = smoke.MODEL
STEPS = 12
SECONDS = 600
MAX_CHECKS = 5
SYSTEM = ("KILN_NATIVE_02. Complete this one Go test assignment. "
          "Use kiln_check with no arguments to run your current tests against the provided code. "
          "The host runs the check for you. You have up to five public checks.")
RULES = [*smoke.RULES, {"action": TOOL, "resource": "*", "effect": "allow"}]
# OpenCode 2.6.7's browser plugin appends this pair during agent configuration.
BROWSER_DENIALS = [{"action": "browser", "resource": "*", "effect": "deny"},
                   {"action": "skill", "resource": "browser", "effect": "deny"}]


def config(python="<python>", bridge="<bridge>", endpoint="<endpoint>"):
    return dict(default_agent=AGENT, permissions=RULES, formatter=False, snapshots=False,
                agents={"title": {"disabled": True}, AGENT: dict(mode="primary",
                        system=SYSTEM, steps=STEPS, permissions=RULES)},
                mcp={"servers": {"kiln": dict(type="local", codemode=False, protocol="legacy",
                       command=[python, "-I", "-B", bridge, endpoint], timeout={"execution": 180000})}})


def profile(root, work):
    """Private instructions and skill discovery. Leave ordinary CLI data in its original location."""
    env = dict(os.environ)
    for key in list(env):
        if key.startswith("OPENCODE_") or key in ("OLDPWD", "KILN_ROOTS", "GO_IMAGE", "REDUCED_CURRENT"):
            del env[key]
    for key, default in (("XDG_DATA_HOME", ".local/share"), ("XDG_CACHE_HOME", ".cache")):
        env[key] = str(Path(env.get(key) or Path.home()/default).absolute())
    home = root / "home"
    directory = home / ".config/opencode"
    plugins = directory / "plugins"
    plugins.mkdir(parents=True)
    bridge = root / "check.py"
    observer = plugins / "kiln-observer.js"
    shutil.copyfile(HERE / "native_check.py", bridge)
    shutil.copyfile(HERE / "native_observer.mjs", observer)
    cmd = [sys.executable, str(bridge), str(root / "requests")]
    file = directory / "opencode.json"
    smoke.write(file, config(*cmd))
    env.update(HOME=str(home), PWD=str(work), XDG_CONFIG_HOME=str(directory.parent),
               XDG_STATE_HOME=str(home / ".local/state"), OPENCODE_CONFIG_DIR=str(directory),
               OPENCODE_DISABLE_CLAUDE_CODE="1", OPENCODE_CONFIG_PROJECT_DISABLE="1")
    return env, directory, {p: smoke.sha(p.read_bytes()) for p in (file, observer, bridge)}


def check_profile(directory, hashes):
    if any(p.is_symlink() or smoke.sha(p.read_bytes()) != h for p,h in hashes.items()):
        raise ValueError("profile files changed")
    if any((directory / p).exists() for p in ("AGENTS.md", "CLAUDE.md", "opencode.jsonc")):
        raise ValueError("unexpected instruction file")


def debug_agent(work, env):
    data = json.loads(subprocess.check_output(
        ["opencode", "debug", "agents", "--standalone"], cwd=work, env=env,
        stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60))
    role = next((item for item in data if item.get("id") == AGENT), {})
    if (role.get("system") != SYSTEM or role.get("steps") != STEPS
            or role.get("mode") != "primary" or role.get("instructions")):
        raise ValueError("effective agent, instructions or steps differ")
    permissions = role.get("permissions")
    if not isinstance(permissions, list) or not any(
            permissions[-len(tail):] == tail for tail in (RULES, RULES + BROWSER_DENIALS)):
        raise ValueError("effective permission rules differ from the permitted agent profiles")
    return smoke.sha(json.dumps({k: role[k] for k in ("id", "system", "steps", "permissions")},
                                sort_keys=True).encode())


def observations(directory):
    """Admit only booleans, counts and text hashes from the local observer."""
    p = directory / "observations.jsonl"
    if not p.exists():
        return []
    if p.is_symlink() or p.stat().st_size > 1048576:
        raise ValueError("invalid context record")
    snapshots = []
    for line in p.read_bytes().splitlines():
        entry = json.loads(line)
        selected = {}
        for k in ("agent_match", "role_marker", "check_visible", "model_match"):
            if type(entry[k]) is not bool and not (k == "model_match" and entry[k] is None):
                raise ValueError("invalid context marker")
            selected[k] = entry[k]
        for key in ("system", "ambient"):
            values = entry[key+"_sha256"]
            if (not isinstance(values, list) or len(values) != entry[key+"_count"]
                    or not all(re.fullmatch("[0-9a-f]{64}", h) for h in values)):
                raise ValueError("invalid context hashes")
            selected[key+"_sha256"] = values
        snapshots.append(selected)
    return snapshots


def route(raw, work, env):
    """Read only routing matches from the CLI's sanitized export of this one session."""
    try:
        ids = {e["sessionID"] for line in raw.splitlines() if line
               for e in (json.loads(line),) if e.get("sessionID")}
        if len(ids) != 1:
            return "unknown"
        sid = ids.pop()
        if not re.fullmatch(r"ses_[a-zA-Z0-9_-]{1,120}", sid):
            return "unknown"
        data = json.loads(subprocess.check_output(
            ["opencode", "session", "export", "--standalone", "--sanitize", sid],
            cwd=work, env=env, timeout=45, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        if data["info"]["id"] != sid:
            return "unknown"
        turns = [m for m in data["messages"] if m["type"] == "assistant"]
        if not turns:
            return "unknown"
        for turn in turns:
            model = turn["model"]
            actual = model["providerID"] + "/" + model["id"] + "#" + model["variant"]
            if actual != MODEL or turn["agent"] != AGENT:
                return "mismatch"
        return "match"
    except (KeyError, ValueError, TypeError, AttributeError, OSError, subprocess.SubprocessError):
        return "unknown"


def inputs(source):
    return {"logic.go": source, "go.mod": study.MODULE}


def freeze(work, source, target):
    """Verify the live workspace. Project metadata cannot enter the three-file scorer."""
    if any((work/n).is_symlink() or ((work/n).exists() and not (work/n).is_dir())
           for n in (".git", ".opencode")):
        raise ValueError("invalid project metadata")
    body = smoke.capture(work, inputs(source))
    if body is None:
        return None
    target.mkdir()
    for name, data in {**inputs(source), "logic_test.go": body}.items():
        (target/name).write_bytes(data)
    return body


def diagnostic(result):
    lines = []
    for raw in result.get("output", "").splitlines():
        try:
            event = json.loads(raw)
        except ValueError:
            continue
        if isinstance(event, dict) and isinstance(event.get("Output"), str):
            lines.append(event["Output"])
    value = "".join(lines).strip()[-4000:]
    if not smoke.safe(value.encode()) or any(n in value for n in study.neutral.host_names()):
        value = "Details withheld by local screening."
    return value


class PublicChecks:
    """Serialize all check requests, even after an MCP client reconnects."""
    def __init__(self, work, folder, image, source):
        self.work, self.folder, self.image, self.source = work, folder, image, source
        self.records = []
        self.failure = False
        self.declined = 0

    def call(self):
        if len(self.records) >= MAX_CHECKS or self.failure:
            self.declined += 1
            return dict(error=True, text="No further checks available.")
        number = len(self.records)+1
        folder = self.folder / f"check-{number}"
        started = time.monotonic()
        try:
            folder.mkdir()
            body = freeze(self.work, self.source, folder / "snapshot")
            digest = smoke.sha(body) if body is not None else None
            if body is None:
                raw = {"status": "missing"}
                details = "Create logic_test.go first."
            else:
                raw = study.run_go(self.image, self.source, body, public=True)
                details = diagnostic(raw)
            smoke.write(folder / "go.json", raw)
            if raw["status"] == "inconclusive":
                self.failure = True
            text = f"Public check {number} [{digest or 'no file'}] {raw['status']}.\n{details}".strip()
            (folder / "feedback.txt").write_bytes(text.encode())
            self.records.append(dict(number=number, test_sha256=digest, status=raw["status"],
                                     feedback_sha256=smoke.sha(text.encode()),
                                     seconds=round(time.monotonic()-started, 3)))
            return dict(error=self.failure, text=text)
        except Exception as exc:
            self.failure = True
            (self.folder / "check-error.txt").write_text(type(exc).__name__)
            return dict(error=True, text="Check infrastructure failed. Report the limitation.")


@contextlib.contextmanager
def serve(path, checks):
    """Process empty request directories. The client cannot supply any execution options."""
    path.mkdir(mode=0o700)
    stopping = threading.Event()

    def poll():
        while not stopping.wait(0.05):
            for request in sorted(path.glob("request-*")):
                if stopping.is_set():
                    return
                if (request.is_symlink() or not request.is_dir()
                        or (request / "reply.json").exists()):
                    continue
                try:
                    data = checks.call()
                    smoke.write(request / "pending.json", data)
                    (request / "pending.json").rename(request / "reply.json")
                except Exception:
                    checks.failure = True
                    return

    thread = threading.Thread(target=poll, daemon=True)
    thread.start()
    try:
        yield
    finally:
        stopping.set()
        thread.join()


def verify_bridge(root, checks):
    """Drive the real stdio adapter against a known suite before either live launch."""
    rpc = [("initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                           "clientInfo": {"name": "kiln", "version": "1"}}),
           ("notifications/initialized", {}), ("tools/list", {}),
           ("tools/call", {"name": "check", "arguments": {}})]
    raw = b"".join((json.dumps({"jsonrpc": "2.0", "method": method, "params": params,
                    **({} if i == 1 else {"id": i})})+"\n").encode()
                   for i,(method,params) in enumerate(rpc))
    path = root / "requests"
    with serve(path, checks):
        reply = subprocess.check_output([sys.executable, "-I", "-B", str(HERE/"native_check.py"),
                                         str(path)], input=raw, timeout=185, stderr=subprocess.DEVNULL)
    calls = {item["id"]:item["result"] for line in reply.splitlines() for item in (json.loads(line),)}
    if (len(checks.records) != 1 or checks.failure or calls[3].get("isError")
            or [t["name"] for t in calls[2]["tools"]] != ["check"]
            or smoke.sha(calls[3]["content"][0]["text"].encode()) != checks.records[0]["feedback_sha256"]):
        raise ValueError("public Go-check delivery failed")
    return checks.records[0]


def usage_refusal(raw: bytes) -> bool:
    """Recognize the terminal OpenCode 2.6.7 usage refusal without exporting any provider text."""
    try:
        event = json.loads(raw.rstrip().rpartition(b"\n")[2])
        if event["type"] != "error" or event["error"]["type"] != "provider.chatgpt-limit":
            return False
        # OpenCode sets the type by substring. Confirm the exact HTTP or stream error code.
        body = json.loads(event["error"]["response"]["body"])
        if not isinstance(body, dict):
            return False
        if body.get("type") == "response.failed":
            body = body["response"]
        return body["error"]["code"] == "subscription_sharing_usage_limit_exceeded"
    except (KeyError, TypeError, ValueError, RecursionError):
        return False
