# Do the tests distinguish plausible wrong behavior?

This development experiment compares no specialist text, current golang-testing, the proposed paragraph on revealing data, and current golang-testing with test-driven-development. No production skill is edited. The treatment is injected methodology, independent of Coder and native loading. The paragraph is inserted only in memory after the table-driven test naming advice.

Use a private checkout of this branch. Export TARGET_MODEL (openai/gpt-6-luna for replication), IMAGE (full local immutable OpenCode image), CATALOG (absolute models.json), SKILLS_EVAL_RUNNER_ROOT (clean checkout of f51f63db989b4735bb4c3b8c90e97231f63effea) and optionally GO_IMAGE (defaults to docker.io/library/golang:1.25-bookworm). Pull the Go image with rootless Podman first. Set OUT to a new private directory with a unique name outside the checkout.

```bash
P=experiments/go-test-data
uv run --no-project python -I -B "$P/test_run.py"
uv run --no-project python -I -B "$P/run.py" plan
uv run --no-project python -I -B "$P/run.py" live "$OUT"
```

Plan prints the schedule without model calls. Live verifies the runner image, resolves the local Go image ID, then requires three control test files to accept both correct implementations and kill both defects for each assignment. It makes up to 48 target attempts at low reasoning, one per cell, with no judge. No automatic model retry. Resume using the same invocation and OUT. A previously started cell is never invoked twice, even after an interrupted attempt. Keep unfinished cells as missing evidence. To score retained responses only, run `uv run --no-project python -I -B "$P/run.py" score "$OUT"`. Keep source files and images unchanged. Use an external wall-clock supervisor. Real execution may require 192 cold Go test containers plus 12 preflight containers per launch.

All generated tests run without host mounts, offline, in a separate restricted container per variant. No import repair or extraction. A compiler error is not a detected defect. Timeout and ambiguous Go failures are inconclusive. Treat the oracle as a check on cooperative answers. Inspect anomalies such as TestMain, intentionally printed pass messages or nondeterministic failures manually. The caller verifies the configured system inputs and checks runtime tool evidence. It does not independently capture the provider prompt.

Read results.md and results.json in the sibling OUT.tar.gz. Inspect before sharing. Raw invocations stay private. Separate build/no-test problems from detection. First compare usable test suites, then analyze each defect only for tests accepting both correct variants. A fault is detected when an actual submitted Test fails on that variant. Compare current against neutral, then revised and companion separately against current. The retry task revisits the original failure. Window and route test transfer to boundary and tie-breaking rules. Each repetition changes arm order. Four repeated responses per prompt are not four independent tasks. Do not promote a change based solely on the retry example or the aggregate.

## Follow-up after the first study

Keep the proposed paragraph experimental. The first study gave no basis to adopt it. Use the original revision for historical scoring. A new run uses structured Go test events so printed text and missing line breaks cannot create or conceal a test verdict. A timeout, panic, early exit or missing test earns no detection credit. Inspect unexpected failures against the assertion before drawing conclusions. The summary lists affected submissions by category, which can overlap across implementations.

Rejected answers and failed target calls retain their private directory and a reason category. Continue with independent cells. Exit 2 means incomplete evidence. Never retry a started call automatically. Keep the four planned submissions visible even when an outcome is unavailable.
