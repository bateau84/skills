"""The offline wrapper must not discover cases, profiles or provider configuration."""
import io
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import export_eval_metrics as wrapper


class MetricsWrapperTests(unittest.TestCase):
    def test_delegates_only_to_pinned_runner_metrics(self):
        write = Mock()
        runner = SimpleNamespace(eval_metrics=SimpleNamespace(write_metrics=write))
        with patch.object(wrapper, "load_runner", return_value=runner) as load, \
                patch.object(wrapper, "_isolated_launch", return_value=True), \
                patch.object(wrapper.sys, "stdout", io.StringIO()) as stdout:
            self.assertEqual(wrapper.main(["run", "--runner-root", "runner", "--output", "metrics.json"]), 0)
            load.assert_called_once_with(Path("runner"))
            write.assert_called_once_with(Path("run"), Path("metrics.json"), stdout)

    def test_failure_is_not_a_pass_or_payload_dump(self):
        write = Mock(side_effect=ValueError("PRIVATE_RESULT"))
        runner = SimpleNamespace(eval_metrics=SimpleNamespace(write_metrics=write))
        with patch.object(wrapper, "load_runner", return_value=runner), \
                patch.object(wrapper, "_isolated_launch", return_value=True), \
                patch.object(wrapper.sys, "stderr", io.StringIO()) as stderr:
            self.assertEqual(wrapper.main(["run", "--runner-root", "runner"]), 2)
            self.assertNotIn("PRIVATE_RESULT", stderr.getvalue())

    def test_live_options_rejected_before_runner_or_provider_access(self):
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(Path(wrapper.__file__)), "run", "--model", "provider/model"],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("unrecognized arguments", result.stderr)


if __name__ == "__main__":
    unittest.main()
