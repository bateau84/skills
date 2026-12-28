"""Exercise the copied adapter and verify its host protocol without running Go."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native_check as bridge


def message(key, method, **params):
    request = {"jsonrpc": "2.0", "method": method, "params": params}
    if key is not None:
        request["id"] = key
    return json.dumps(request).encode() + b"\n"


INIT = message(1, "initialize", protocolVersion="2025-11-25") + message(None, "notifications/initialized")
CALL = message(2, "tools/call", name="check", arguments={},
               _meta={"ai.opencode/sessionID": "private-example", "progressToken": 1})


class Adapter(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(dir="/tmp")))
        self.mailbox = self.root / "mailbox"
        self.mailbox.mkdir(mode=0o700)
        self.path = str(self.mailbox)
        script = shutil.copyfile(bridge.__file__, self.root / "adapter.py")
        self.command = [sys.executable, "-I", "-B", str(script), self.path]

    def exchange(self, data):
        child = subprocess.run(self.command, cwd=self.root, input=data, capture_output=True, timeout=5, check=True)
        self.assertEqual(child.stderr, b"")
        return self.decode(child.stdout)

    def decode(self, out):
        self.assertNotIn(b"private-example", out)
        self.assertNotIn(self.path.encode(), out)
        return [json.loads(line) for line in out.splitlines()]

    def scripted(self, data, *responses):
        handled = set()
        with subprocess.Popen(self.command, cwd=self.root, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
            try:
                proc.stdin.write(data)
                proc.stdin.flush()
                for response in responses:
                    deadline = time.monotonic() + 5
                    while not (new := set(self.mailbox.glob("request-*")) - handled):
                        self.assertLess(time.monotonic(), deadline, "missing request")
                        time.sleep(0.01)
                    self.assertEqual(len(new), 1)
                    request = new.pop()
                    self.assertEqual(list(request.iterdir()), [])
                    self.assertEqual(request.stat().st_mode & 0o077, 0)
                    handled.add(request)
                    pending = request / "pending"
                    pending.write_bytes(response)
                    pending.rename(request / "reply.json")
                out, err = proc.communicate(timeout=5)
            finally:
                if proc.poll() is None:
                    proc.kill()
        self.assertEqual((proc.returncode, err), (0, b""))
        self.assertEqual(set(self.mailbox.iterdir()), handled)
        for request in handled:
            self.assertTrue((request / "reply.json").is_file())
        return self.decode(out)

    def test_timeout_without_retry(self):
        with patch.object(bridge.time, "monotonic", side_effect=(0, 165)):
            self.assertTrue(bridge.check(self.path)["isError"])
        self.assertEqual(len(list(self.mailbox.iterdir())), 1)

    def test_catalog_and_notifications(self):
        init, pong, listing = self.exchange(INIT + message(2, "ping") + message("3", "tools/list"))
        self.assertEqual(init["result"]["protocolVersion"], "2025-11-25")
        self.assertEqual(init["result"]["capabilities"], {"tools": {}})
        self.assertEqual(pong["result"], {})
        self.assertEqual(listing["id"], "3")
        self.assertEqual(listing["result"], {"tools": [bridge.TOOL]})
        self.assertFalse(bridge.TOOL["inputSchema"]["additionalProperties"])

    def test_statuses_and_one_request_per_check(self):
        texts = ["Passed", "Failed\ncase: got 1, want 2", "Check limit reached"]
        replies = [json.dumps({"text": text, "error": i == 2}).encode() + b"\n" for i, text in enumerate(texts)]
        results = self.scripted(INIT + CALL + message(3, "tools/call", name="check") +
                                message(4, "tools/call", name="check", arguments={}), *replies)
        self.assertEqual([row["id"] for row in results], [1, 2, 3, 4])
        for i, row in enumerate(results[1:]):
            self.assertEqual(row["result"]["content"], [{"type": "text", "text": texts[i]}])
            self.assertEqual(row["result"].get("isError", False), i == 2)

    def test_invalid_calls_do_not_reach_host(self):
        data = (CALL + INIT + message(3, "tools/call", name="check", arguments={"path": self.path})
                + message(4, "tools/call", name="other") + message(5, "tools/call", name="check", arguments=[])
                + message(6, "tools/call", name="check", command="private-example")
                + message(None, "tools/call", name="check") + message(7, "resources/read"))
        self.assertEqual([r["error"]["code"] for r in self.exchange(data) if "error" in r],
                         [-32002, -32602, -32602, -32602, -32602, -32601])
        self.assertEqual(list(self.mailbox.iterdir()), [])

    def test_bad_host_reply_is_a_generic_failure(self):
        bad = [b"private-example\n", b'{"text":"private-example","error":0}\n',
               b'{"text":"private-example"}', b"a" * bridge.LIMIT + b"\n"]
        calls = b"".join(message(i+2, "tools/call", name="check") for i in range(len(bad)))
        results = self.scripted(INIT + calls, *bad)
        self.assertEqual(len(results), 1 + len(bad))
        self.assertTrue(all(r["result"]["isError"] for r in results[1:]))

    def test_unavailable_mailbox_does_not_expose_paths(self):
        self.mailbox.rmdir()
        self.assertTrue(self.exchange(INIT + CALL)[1]["result"]["isError"])

    def test_malformed_input_recovers(self):
        error, init = self.exchange(b"private-example\n" + INIT)
        self.assertEqual(error["error"]["code"], -32700)
        self.assertEqual(init["result"]["serverInfo"]["name"], "kiln")


if __name__ == "__main__":
    unittest.main()
