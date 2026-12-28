"""Standalone legacy MCP stdio adapter for one host-owned public Go check."""
import json
from pathlib import Path
import stat
import sys
import tempfile
import time


TOOL = {
    "name": "check",
    "description": "Run the public Go check on the current logic_test.go and return the test results.",
    "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
}
REVISIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
LIMIT = 65536


def check(address):
    # A new empty directory is the entire request. The host chooses the workspace
    # and command and atomically publishes a reply. Keep both until host cleanup.
    try:
        request = Path(tempfile.mkdtemp(prefix="request-", dir=address))
        reply = request / "reply.json"
        deadline = time.monotonic() + 165
        while True:
            try:
                info = reply.lstat()
                break
            except FileNotFoundError:
                if time.monotonic() >= deadline or not request.is_dir():
                    raise TimeoutError
                time.sleep(0.1)
        if not stat.S_ISREG(info.st_mode) or info.st_size > LIMIT:
            raise ValueError
        result = json.loads(reply.read_bytes())
        if (not isinstance(result, dict) or set(result) != {"text", "error"}
                or not isinstance(result["text"], str) or not isinstance(result["error"], bool)):
            raise ValueError
    except (OSError, ValueError, RecursionError):
        result = {"text": "Public Go check unavailable.", "error": True}
    response = {"content": [{"type": "text", "text": result["text"]}]}
    # A failed test is an ordinary check result. Only the host/bridge can fail the tool.
    if result["error"]:
        response["isError"] = True
    return response


def reply(request_id, **payload):
    print(json.dumps({"jsonrpc": "2.0", "id": request_id, **payload}), flush=True)


def serve(address):
    ready = False
    for line in sys.stdin.buffer:
        try:
            request = json.loads(line)
        except (ValueError, RecursionError):
            reply(None, error={"code": -32700, "message": "Parse error"})
            continue
        if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
            reply(None, error={"code": -32600, "message": "Invalid request"})
            continue
        if "id" not in request:
            continue  # Notifications, including notifications/initialized.
        key = request["id"]
        method = request.get("method")
        params = request.get("params", {})
        if type(key) not in (str, int) or not isinstance(method, str):
            reply(None, error={"code": -32600, "message": "Invalid request"})
        elif not isinstance(params, dict):
            reply(key, error={"code": -32602, "message": "Invalid params"})
        elif method == "initialize":
            version = params.get("protocolVersion")
            ready = True
            reply(key, result={
                "protocolVersion": version if version in REVISIONS else REVISIONS[0],
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "kiln", "version": "1.0.0"},
            })
        elif method == "ping":
            reply(key, result={})
        elif not ready:
            reply(key, error={"code": -32002, "message": "Not initialized"})
        elif method == "tools/list":
            reply(key, result={"tools": [TOOL]})
        elif method == "tools/call":
            if (params.get("name") == TOOL["name"] and params.get("arguments", {}) == {}
                    and params.keys() <= {"name", "arguments", "_meta"}):
                reply(key, result=check(address))
            else:
                reply(key, error={"code": -32602, "message": "Expected check with no arguments"})
        else:
            reply(key, error={"code": -32601, "message": "Method not found"})


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(2)
    try:
        serve(sys.argv[1])
    except BrokenPipeError:
        raise SystemExit(1)
