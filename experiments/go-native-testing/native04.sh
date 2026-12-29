#!/usr/bin/env bash
# Only "run --live" can start workers. Pass an absolute private lab directory.
set -euo pipefail
umask 077
p=$(cd -- "$(dirname -- "$0")" && pwd -P)
py=(uv run --no-project python -I -B)
mode=${1:?plan | run | status | review | freeze | stage | pack | verify}
[[ "${2:-}" = /* ]] || { echo "Use an absolute lab or archive path." >&2; exit 2; }
unset KILN_ROOTS
export TMPDIR="${KILN_TMPDIR:-/var/tmp}"
export GO_IMAGE=e3c6b02e53225e75dff3e6a3b4c0bf9567fe16564fb20a5f63d4e39361ee32e3
if [[ "$mode" = plan ]]; then
  echo "Running offline tests with scripted workers."
  "${py[@]}" "$p/test_native04.py" >/dev/null
fi
exec "${py[@]}" "$p/native04.py" "$@"
