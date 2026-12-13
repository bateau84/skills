"""Exercise workspace placement and cleanup through the real companion scripts."""

import json
from http.cookiejar import CookieJar
import os
from pathlib import Path
import selectors
import shutil
import signal
import subprocess
import tempfile
import time
import unittest
from urllib.request import build_opener, HTTPCookieProcessor


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "visual-companion" / "scripts"


@unittest.skipUnless(shutil.which("node") and shutil.which("bash"), "Node and Bash required")
class VisualCompanionWorkspaceTests(unittest.TestCase):
    def setUp(self):
        # Keep even the fixture off the platform's possibly memory-backed /tmp.
        base = Path(os.environ.get("AGENT_WORKSPACE_ROOT") or
                    ROOT.parent / ".skill-test-workspaces") / "scratch"
        base.mkdir(parents=True, exist_ok=True)
        self.fixture = tempfile.TemporaryDirectory(prefix="visual-test-", dir=base)
        self.addCleanup(self.fixture.cleanup)
        self.root = Path(self.fixture.name)
        self.env = os.environ.copy()
        for key in tuple(self.env):
            if key.startswith("BRAINSTORM_"):
                self.env.pop(key)
        self.env.update({"AGENT_WORKSPACE_ROOT": str(self.root / "managed"),
                         "XDG_DATA_HOME": str(self.root / "data"),
                         "TMPDIR": str(self.root / "unused-tmp"),
                         "BRAINSTORM_LIFECYCLE_CHECK_MS": "100"})
        self.processes = []
        self.addCleanup(self.stop_processes)

    def stop_processes(self):
        for process in self.processes:
            # A background launcher's server remains in this owned process group
            # after the launcher itself exits. Stop it even if an assertion failed.
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            if process.poll() is None:
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait(timeout=3)
            process.stdout.close()

    def start(self, *arguments, env=None, background=False):
        process = subprocess.Popen(
            ["bash", str(SCRIPTS / "start-server.sh"),
             "--background" if background else "--foreground", *arguments],
            env=env or self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, start_new_session=True,
        )
        self.processes.append(process)
        lines = []
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout, selectors.EVENT_READ)
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                if not selector.select(timeout=0.2):
                    if process.poll() is not None:
                        break
                    continue
                line = process.stdout.readline()
                if not line:
                    break
                lines.append(line)
                try:
                    result = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if result.get("type") == "server-started":
                    return process, result
        self.fail("Companion did not start: " + "".join(lines))

    def stop(self, session, *arguments):
        result = subprocess.run(
            ["bash", str(SCRIPTS / "stop-server.sh"), str(session), *arguments],
            env=self.env, capture_output=True, text=True, timeout=8,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_work_survives_stop_and_explicit_completion_removes_it(self):
        project = self.root / "project"
        project.mkdir()
        process, info = self.start("--project-dir", str(project))
        session = Path(info["state_dir"]).parent
        self.assertEqual(session.parent, self.root / "managed" / "work")
        self.assertEqual(info["workspace_kind"], "work")
        screen = session / "content" / "decision.html"
        screen.write_text("unpublished design", encoding="utf-8")
        browser = build_opener(HTTPCookieProcessor(CookieJar()))
        with browser.open(info["url"], timeout=3) as response:
            response.read()  # The key bootstrap sets the normal session cookie.
        with browser.open(info["url"].split("?", 1)[0], timeout=3) as response:
            self.assertIn("unpublished design", response.read().decode("utf-8"))
        result = self.stop(session)
        process.wait(timeout=3)
        self.assertEqual(result["cleanup"], "retained")
        self.assertEqual(screen.read_text(encoding="utf-8"), "unpublished design")
        self.assertFalse((project / ".brainstorm").exists())
        result = self.stop(session, "--remove")
        self.assertEqual(result["cleanup"], "removed")
        self.assertFalse(session.exists())

    def test_scratch_is_removed_after_server_stops(self):
        process, info = self.start("--workspace-kind", "scratch")
        session = Path(info["state_dir"]).parent
        self.assertEqual(session.parent, self.root / "managed" / "scratch")
        self.assertEqual(info["workspace_kind"], "scratch")
        result = self.stop(session)
        process.wait(timeout=3)
        self.assertIn(result["cleanup"], ("removed", "absent"))
        self.assertFalse(session.exists())

    def test_background_restart_preserves_previous_session_until_disposition(self):
        launcher, original = self.start(background=True)
        self.assertEqual(launcher.wait(timeout=3), 0)
        previous = Path(original["state_dir"]).parent
        evidence = previous / "content" / "decision.html"
        evidence.write_text("decision still needed after restart", encoding="utf-8")
        self.assertEqual(self.stop(previous)["cleanup"], "retained")

        launcher, current = self.start(background=True)
        self.assertEqual(launcher.wait(timeout=3), 0)
        active = Path(current["state_dir"]).parent
        self.assertNotEqual(active, previous)
        self.assertNotEqual(current["url"], original["url"])
        self.assertEqual(evidence.read_text(encoding="utf-8"), "decision still needed after restart")
        (active / "content" / "current.html").write_text("current discussion", encoding="utf-8")

        # Dispose of the exact previous session only after its output is retained.
        preserved = self.root / "accepted-decision.html"
        shutil.copyfile(evidence, preserved)
        self.assertEqual(self.stop(previous, "--remove")["cleanup"], "removed")
        self.assertEqual(preserved.read_text(encoding="utf-8"), "decision still needed after restart")
        browser = build_opener(HTTPCookieProcessor(CookieJar()))
        with browser.open(current["url"], timeout=3) as response:
            response.read()
        with browser.open(current["url"].split("?", 1)[0], timeout=3) as response:
            self.assertIn("current discussion", response.read().decode("utf-8"))
        self.assertTrue(active.is_dir())
        self.assertEqual(self.stop(active, "--remove")["cleanup"], "removed")

    def test_xdg_default_and_explicit_root_do_not_use_tmpdir(self):
        env = self.env.copy()
        env.pop("AGENT_WORKSPACE_ROOT")
        process, info = self.start(env=env)
        session = Path(info["state_dir"]).parent
        self.assertEqual(session.parent, self.root / "data" / "agent-workspaces" / "work")
        self.stop(session, "--remove")
        process.wait(timeout=3)
        process, info = self.start("--workspace-root", str(self.root / "override"))
        session = Path(info["state_dir"]).parent
        self.assertEqual(session.parent, self.root / "override" / "work")
        self.stop(session, "--remove")
        process.wait(timeout=3)
        self.assertFalse((self.root / "unused-tmp").exists())

    def test_legacy_and_symlink_paths_are_never_recursively_deleted(self):
        legacy = self.root / "project" / ".brainstorm" / "legacy-session"
        (legacy / "state").mkdir(parents=True)
        (legacy / "evidence.txt").write_text("keep", encoding="utf-8")
        result = self.stop(legacy, "--remove")
        self.assertEqual(result["cleanup"], "unmanaged")
        self.assertTrue((legacy / "evidence.txt").exists())
        alias = self.root / "alias"
        alias.symlink_to(legacy, target_is_directory=True)
        result = subprocess.run(
            ["bash", str(SCRIPTS / "stop-server.sh"), str(alias), "--remove"],
            env=self.env, capture_output=True, text=True, timeout=8,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((legacy / "evidence.txt").exists())

    def test_idle_shutdown_preserves_work_but_cleans_scratch(self):
        for kind in ("scratch", "work"):
            with self.subTest(kind=kind):
                env = {**self.env, "BRAINSTORM_IDLE_TIMEOUT_MS": "200"}
                process, info = self.start("--workspace-kind", kind, env=env)
                session = Path(info["state_dir"]).parent
                process.wait(timeout=4)
                self.assertEqual(session.exists(), kind == "work")
                if kind == "work":
                    self.stop(session, "--remove")

    def test_live_server_blocks_direct_workspace_removal(self):
        process, info = self.start()
        session = Path(info["state_dir"]).parent
        result = subprocess.run(
            ["node", str(SCRIPTS / "session-workspace.cjs"), "cleanup", str(session), "true", "test"],
            env=self.env, capture_output=True, text=True, timeout=4,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("still running", result.stderr)
        self.assertTrue(session.is_dir())
        pid_file = session / "state" / "server.pid"
        recorded_pid = pid_file.read_text()
        pid_file.write_text("")
        result = subprocess.run(
            ["bash", str(SCRIPTS / "stop-server.sh"), str(session), "--remove"],
            env=self.env, capture_output=True, text=True, timeout=4,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(session.is_dir())
        self.assertIsNone(process.poll())
        pid_file.write_text(recorded_pid)
        self.stop(session, "--remove")
        process.wait(timeout=3)

    def test_unknown_process_state_retains_session_and_metadata(self):
        unavailable = self.root / "unavailable-process-inspection"
        unavailable.mkdir()
        ps = unavailable / "ps"
        ps.write_text("#!/bin/sh\nexit 2\n", encoding="utf-8")
        ps.chmod(0o700)
        env = {**self.env, "PATH": str(unavailable) + os.pathsep + self.env["PATH"]}
        for kind in ("scratch", "work"):
            with self.subTest(kind=kind):
                process, info = self.start("--workspace-kind", kind)
                session = Path(info["state_dir"]).parent
                evidence = session / "content" / "unfinished.html"
                evidence.write_text("still in use", encoding="utf-8")
                metadata = {
                    name: (session / "state" / name).read_bytes()
                    for name in ("server.pid", "server-instance-id", "server-info")
                }
                direct = subprocess.run(
                    ["node", str(SCRIPTS / "session-workspace.cjs"), "cleanup", str(session), "true", "test"],
                    env=env, capture_output=True, text=True, timeout=4,
                )
                self.assertNotEqual(direct.returncode, 0)
                self.assertIn("unknown", direct.stderr)
                result = subprocess.run(
                    ["bash", str(SCRIPTS / "stop-server.sh"), str(session), "--remove"],
                    env=env, capture_output=True, text=True, timeout=8,
                )
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("unknown", result.stdout + result.stderr)
                self.assertIsNone(process.poll())
                self.assertEqual(evidence.read_text(encoding="utf-8"), "still in use")
                for name, content in metadata.items():
                    self.assertEqual((session / "state" / name).read_bytes(), content)
                self.assertFalse((session / "state" / "server-stopped").exists())
                browser = build_opener(HTTPCookieProcessor(CookieJar()))
                with browser.open(info["url"], timeout=3) as response:
                    response.read()
                with browser.open(info["url"].split("?", 1)[0], timeout=3) as response:
                    self.assertIn("still in use", response.read().decode("utf-8"))
                self.stop(session, "--remove")
                process.wait(timeout=3)

    def test_unknown_owner_inspection_does_not_end_a_scratch_session(self):
        fault = self.root / "owner-inspection-unavailable.cjs"
        fault.write_text("""
const original = process.kill;
let ownerReads = 0;
process.kill = function (pid, signal) {
  if (Number(pid) === Number(process.env.BRAINSTORM_OWNER_PID) && ++ownerReads > 1) {
    throw Object.assign(new Error('owner inspection unavailable'), {code: 'EIO'});
  }
  return original.call(process, pid, signal);
};
""", encoding="utf-8")
        env = {**self.env, "NODE_OPTIONS": "--require=" + str(fault)}
        process, info = self.start("--workspace-kind", "scratch", env=env)
        session = Path(info["state_dir"]).parent
        deadline = time.monotonic() + 0.4
        while time.monotonic() < deadline and process.poll() is None:
            time.sleep(0.02)
        self.assertIsNone(process.poll(), "unknown owner state must not trigger server exit")
        self.assertTrue((session / "state" / "server.pid").exists())
        self.assertTrue((session / "state" / "server-info").exists())
        self.assertFalse((session / "state" / "server-stopped").exists())
        self.stop(session)
        process.wait(timeout=3)
        self.assertFalse(session.exists())

    def test_unusable_storage_fails_without_tmp_fallback(self):
        invalid = self.root / "not-a-directory"
        invalid.write_text("keep", encoding="utf-8")
        result = subprocess.run(
            ["bash", str(SCRIPTS / "start-server.sh"), "--workspace-root", str(invalid)],
            env=self.env, capture_output=True, text=True, timeout=4,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(invalid.read_text(encoding="utf-8"), "keep")
        self.assertFalse((self.root / "unused-tmp").exists())

    def test_preallocated_manager_workspace_survives_child_cleanup(self):
        allocation = self.root / "manager-owned-workspace"
        allocation.mkdir()
        receipt = allocation / "owner-record.json"
        receipt.write_text('{"owner":"outer-manager"}', encoding="utf-8")
        process, info = self.start("--workspace-root", str(allocation), "--workspace-kind", "work")
        session = Path(info["state_dir"]).parent
        self.assertTrue(session.is_relative_to(allocation))
        self.stop(session, "--remove")
        process.wait(timeout=3)
        self.assertFalse(session.exists())
        self.assertEqual(receipt.read_text(encoding="utf-8"), '{"owner":"outer-manager"}')

    def test_workspace_option_requires_a_value(self):
        for option in ("--workspace-root", "--workspace-kind"):
            with self.subTest(option=option):
                result = subprocess.run(
                    ["bash", str(SCRIPTS / "start-server.sh"), option],
                    env=self.env, capture_output=True, text=True, timeout=2,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("requires a value", result.stdout)


if __name__ == "__main__":
    unittest.main()
