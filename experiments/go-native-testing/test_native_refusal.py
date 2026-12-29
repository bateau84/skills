"""Reproduce OpenCode 2.6.7's terminal ChatGPT errors without any live provider."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native_pair_host import usage_refusal


CODE = "subscription_sharing_usage_limit_exceeded"


def event(body, kind="error", cause="provider.chatgpt-limit"):
    response = {"body": body if isinstance(body, str) else json.dumps(body)}
    return (json.dumps(dict(type=kind, sessionID="synthetic", timestamp=1,
                            error=dict(type=cause, status=429, message=CODE, response=response)))
            + "\n").encode()


class UsageRefusal(unittest.TestCase):
    def test_terminal_http_and_stream_codes(self):
        http = {"error": {"code": CODE}}
        stream = {"type": "response.failed", "response": http}
        for body in (http, stream):
            with self.subTest(body=body):
                self.assertIs(usage_refusal(b'{"type":"step_start"}\n' + event(body) + b"\n"), True)

    def test_only_terminal_error_with_matching_provider_type(self):
        body = {"error": {"code": CODE}}
        for raw in (event(body, kind="retry"), event(body, kind="tool_use"),
                    event(body, kind="text"), event(body, cause="provider.rate-limit"),
                    event(body, cause="provider.chatgpt-workspace-limit"),
                    event(body) + b'{"type":"step_finish"}\n'):
            with self.subTest(raw=raw):
                self.assertIs(usage_refusal(raw), False)

    def test_reject_missing_malformed_and_misleading_codes(self):
        for body in (CODE, "{}", "null", "{", {"error": None}, {"error": {"message": CODE}},
                     {"error": {"code": CODE + "_other"}}, {"error": {"code": "usage_limit_exceeded"}},
                     {"type": "response.failed", "response": {"error": {"message": CODE}}}):
            with self.subTest(body=body):
                self.assertIs(usage_refusal(event(body)), False)
        for raw in (b"", b"\xff", b"[]", b'{"type":"error","error":{"type":"provider.chatgpt-limit"}}'):
            self.assertIs(usage_refusal(raw), False)


if __name__ == "__main__":
    unittest.main()
