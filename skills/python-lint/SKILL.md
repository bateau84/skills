---
name: python-lint
description: "Linting and formatting for Python projects with Ruff — running `ruff check` and `ruff format`, configuring `[tool.ruff]` in pyproject.toml, selecting and ignoring rule sets, per-file ignores, `# noqa` suppression, and import sorting (isort rules). Use when configuring Ruff, interpreting lint warnings, suppressing a rule, choosing rule sets, or setting up Python code-quality tooling. Also use when the user mentions ruff, flake8, isort, black, pylint, or pycodestyle."
license: MIT
metadata:
  author: Bateau
  version: "1.1.0"
---

> Pair with `python-common-practice` for shared verification guidance.

**Persona:** You are a Python tooling engineer. You let the linter own mechanical correctness so humans review meaning, not whitespace.

# Python Linting with Ruff

Check which formatter, linter and rule sets the repository runs in CI. Ruff can own both formatting and lint when consolidating conflicting tools. A repository using Black for formatting can keep Ruff for non-overlapping lint checks.

## The two commands

```bash
ruff format .            # format (replaces black) — apply
ruff format --check .    # format check only — CI / verify
ruff check .             # lint
ruff check --fix .       # apply safe autofixes
ruff check --statistics .  # count violations by rule — triage a legacy codebase
```

`ruff format` owns layout and `ruff check` owns lint rules. Run the commands configured for each responsibility. In the inner check loop use `--check` so verification never mutates files silently (see `python-common-practice`).

## Configuration — `[tool.ruff]` in pyproject.toml

Update the effective configuration for the affected files. The example below uses `pyproject.toml`. Existing `ruff.toml` and `.ruff.toml` files express the same settings at top level.

```toml
[tool.ruff]
target-version = "py313"   # match requires-python; enables version-aware rules
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM", "ASYNC", "RUF"]
ignore = ["E501"]          # optional: the formatter owns width; keep E501 on to flag lines it can't wrap

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101"]       # asserts are fine in tests
"__init__.py" = ["F401"]   # re-exports
```

Rule-set picks that earn their keep:

| Code | Set | Why |
| --- | --- | --- |
| `E`, `F` | pycodestyle + Pyflakes | the baseline — real errors and undefined names |
| `I` | isort | import ordering, so you never sort by hand |
| `UP` | pyupgrade | rewrites old syntax to your `target-version` |
| `B` | flake8-bugbear | likely-bug patterns (mutable defaults, `except` too broad) |
| `SIM` | flake8-simplify | collapses needless complexity |
| `ASYNC` | flake8-async | blocking calls inside `async def` — critical for async services (→ See `python-async`) |
| `RUF` | Ruff-native | misc correctness, including unused `# noqa` |

Start broad, then `ignore` what produces noise — selecting a set and silencing a few rules beats hand-picking dozens.

## Suppressing warnings

Suppress narrowly and explain why — an unexplained `# noqa` reads as hiding a bug.

```python
import os  # noqa: F401  # re-exported for the public API
value = data[key]  # noqa: S105  # not a password despite the name
```

- Always pin the code: `# noqa: F401`, never a bare `# noqa` (a bare one hides future, unrelated violations).
- Prefer `per-file-ignores` in config over scattering `# noqa` when a rule is wrong for a whole category of files (tests, generated code).
- `RUF100` flags unused `# noqa` — let it clean up suppressions you no longer need.

**Diagnose:** 1- `ruff check --statistics .` — see which rules dominate before mass-fixing; expect a few rules to account for most violations 2- `ruff check --diff .` — preview what `--fix` would change without writing 3- `ruff rule <CODE>` — read the rationale for a rule before silencing it.

## Common mistakes

| Mistake | Fix |
| --- | --- |
| Running black + ruff format together | Run the formatter selected by the project and keep lint rules compatible with it. |
| Treating `ignore = ["E501"]` as mandatory | The formatter wraps most lines (best-effort), so ignoring `E501` is a common convention — but keeping it on to catch lines the formatter can't break (long URLs/strings) is equally valid. Decide per project. |
| Bare `# noqa` | Always pin the rule code so unrelated violations still surface. |
| No `target-version` | Set it; `UP` rules and version-aware checks need it to rewrite safely. |

## References

- [Ruff documentation](https://docs.astral.sh/ruff/)
- [Ruff rules reference](https://docs.astral.sh/ruff/rules/)
- [Ruff formatter](https://docs.astral.sh/ruff/formatter/)
