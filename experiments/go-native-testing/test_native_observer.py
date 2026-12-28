"""Exercise the observer against the v2.6.7 Promise hook shape without OpenCode."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


NODE = shutil.which("node")
DRIVER = """
import { pathToFileURL } from "node:url"
import { readFileSync } from "node:fs"
import assert from "node:assert/strict"
const { default: plugin } = await import(pathToFileURL(process.argv[1]).href + "?__opencode_reload=1")
let context
await plugin.setup({ session: { hook(name, fn) {
  assert.equal(name, "context")
  context = fn
} } })
for (const event of JSON.parse(readFileSync(0, "utf8"))) {
  const before = structuredClone(event)
  assert.equal(await context(event), undefined)
  assert.deepEqual(event, before)
}
"""


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


@unittest.skipUnless(NODE, "Node required for the optional JS observer simulation")
class Observer(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.workspace = root / "worker"
        self.workspace.mkdir()
        config = root / "private profile"
        self.log = config / "observations.jsonl"
        self.plugin = config / "plugins/kiln-observer.js"
        self.plugin.parent.mkdir(parents=True)
        (config / "package.json").write_text('{"type":"module"}')
        shutil.copyfile(Path(__file__).with_name("native_observer.mjs"), self.plugin)

    def observe(self, *events):
        p = subprocess.run([NODE, "--input-type=module", "-e", DRIVER, str(self.plugin)],
                           input=json.dumps(events), capture_output=True, text=True,
                           cwd=self.workspace, timeout=15, check=True)
        self.assertEqual((p.stdout, p.stderr), ("", ""))
        self.assertEqual(list(self.workspace.iterdir()), [])

    def test_context_only_hashes_and_flags_are_saved(self):
        sources = [{"key": "core/date", "text": "today"},
                   {"key": "core/environment", "text": "/private/host"},
                   {"key": "core/instructions", "text": "unplanned global rules"},
                   {"key": "core/cwd-instructions", "text": "local context"},
                   {"key": "core/skill-guidance", "text": "private skill list"}]
        event = dict(agent="kiln-pair", model=dict(providerID="openai", id="gpt-6-luna", variant="low"),
                     sessionID="private-session", tools={"kiln_check": {}, "other_private_tool": {}},
                     system=[{"text": "role KILN_NATIVE_02"},
                             {"text": "context å", "metadata": {"experimental": {"instructions": sources}}}],
                     messages=[{"text": "private answer"}])
        self.observe(event, dict(event, agent="other", tools={}, model=dict(event["model"], variant="high")),
                     dict(event, model={}, system=[{"text": "other"}]))
        self.assertEqual(self.log.stat().st_mode & 0o777, 0o600)
        expected = dict(agent_match=True, role_marker=True, model_match=True, check_visible=True,
                        system_count=2, system_sha256=[digest("role KILN_NATIVE_02"), digest("context å")],
                        ambient_count=3, ambient_sha256=[digest(x["text"]) for x in sources[2:]])
        self.assertEqual([json.loads(line) for line in self.log.read_text().splitlines()], [
            expected,
            dict(expected, agent_match=False, model_match=False, check_visible=False),
            dict(expected, role_marker=False, model_match=None, system_count=1,
                 system_sha256=[digest("other")], ambient_count=0, ambient_sha256=[]),
        ])

    def test_optional_observation_failure_does_not_interrupt_session(self):
        self.observe({}, {"system": [{"text": None}]})
        self.assertFalse(self.log.exists())
        other = self.log.with_name("other")
        other.write_text("unchanged")
        self.log.symlink_to(other)
        self.observe(dict(system=[{"text": "private"}], tools={}))
        self.assertEqual(other.read_text(), "unchanged")


if __name__ == "__main__":
    unittest.main()
