"""Provider-free local Git checkout resolution; never changes the source HEAD."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import eval_runner as runner


class RunnerWorktreeTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.source), *args],
                                       text=True, stderr=subprocess.DEVNULL).strip()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "runner"
        self.source.mkdir()
        self.git("init", "-b", "main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Worktree test")
        (self.source / "source.txt").write_text("pinned\n")
        self.git("add", "source.txt")
        self.git("commit", "-m", "pinned")
        self.pin = self.git("rev-parse", "HEAD")
        (self.source / "source.txt").write_text("main\n")
        self.git("commit", "-am", "main")
        self.head = self.git("rev-parse", "HEAD")
        (self.source / "source.txt").write_text("uncommitted main\n")
        self.cache = self.root / "cache"

    def test_cache_is_pinned_reused_and_does_not_touch_source(self):
        before = self.git("status", "--porcelain")
        with patch.object(runner, "RUNNER_REVISION", self.pin):
            cached = runner.cached_runner_checkout(self.source, cache_root=self.cache)
            self.assertEqual(runner.git(cached, "rev-parse", "HEAD"), self.pin)
            self.assertEqual(runner.git(cached, "status", "--porcelain", "--ignored", "--untracked-files=all"), "")
            self.assertEqual((cached / "source.txt").read_text(), "pinned\n")
            self.assertEqual(self.git("rev-parse", "HEAD"), self.head)
            self.assertEqual(self.git("symbolic-ref", "--short", "HEAD"), "main")
            self.assertEqual(self.git("status", "--porcelain"), before)
            self.assertEqual((self.source / "source.txt").read_text(), "uncommitted main\n")
            with patch.object(runner.subprocess, "run", wraps=subprocess.run) as run:
                self.assertEqual(runner.cached_runner_checkout(self.source, cache_root=self.cache), cached)
                # Git inspection is allowed, worktree creation is not repeated.
                self.assertFalse(any("worktree" in call.args[0] for call in run.call_args_list))
            (cached / "untracked").write_text("cache conflict")
            with self.assertRaisesRegex(ValueError, "must be clean"):
                runner.load_runner(runner.cached_runner_checkout(self.source, cache_root=self.cache))
            self.assertTrue((cached / "untracked").exists())

    def test_missing_pin_does_not_create_cache(self):
        with patch.object(runner, "RUNNER_REVISION", "f" * 40):
            with self.assertRaisesRegex(ValueError, "not present locally"):
                runner.cached_runner_checkout(self.source, cache_root=self.cache)
        self.assertFalse(self.cache.exists())
        self.assertEqual(self.git("rev-parse", "HEAD"), self.head)

    def test_explicit_roots_bypass_cache(self):
        with patch.dict(os.environ, {"SKILLS_EVAL_RUNNER_ROOT": str(self.root / "env-pin")}), \
                patch.object(runner, "cached_runner_checkout", side_effect=AssertionError("cache")):
            self.assertEqual(runner.resolve_runner_root(self.source, self.root / "explicit"), self.root / "explicit")
            self.assertEqual(runner.resolve_runner_root(self.source), self.root / "env-pin")


if __name__ == "__main__":
    unittest.main()
