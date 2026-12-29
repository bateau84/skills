#!/usr/bin/env bash
# All paths are private, pinned by the operator. Only run/resume can dispatch.
set -euo pipefail
umask 077
p=$(cd -- "$(dirname -- "$0")" && pwd -P)
py=(uv run --no-project python -I -B)
mode=${1:?plan | run | resume | status | review | stage | pack | verify}
lab=${2:?supply an absolute private lab path or archive}
[[ "$lab" = /* ]] || { echo "Use an absolute path." >&2; exit 2; }
if [[ "$mode" = run || "$mode" = resume ]]; then
  echo "Native 03 is retired and was never run. Its registration was regenerated after retirement and cannot start sessions. See NATIVE04.md." >&2
  exit 2
fi
unset KILN_ROOTS
export TMPDIR="${KILN_TMPDIR:-/var/tmp}"
export GO_IMAGE=e3c6b02e53225e75dff3e6a3b4c0bf9567fe16564fb20a5f63d4e39361ee32e3
if [[ "$mode" = plan ]]; then
  echo "Checking the registration and scripted fixtures. No live workers."
  for test in "$p"/test_native03*.py; do "${py[@]}" "$test" >/dev/null; done
  pod=(podman --remote=false)
  [[ "$("${pod[@]}" info --format '{{.Host.Security.Rootless}}')" = true ]] || {
    echo "Rootless Podman required." >&2; exit 2;
  }
  if ! "${pod[@]}" image exists "$GO_IMAGE"; then
    "${pod[@]}" pull docker.io/library/golang:1.25-bookworm
    "${pod[@]}" image exists "$GO_IMAGE" || {
      echo "The fetched tag does not match the registered local image. Restore the pinned image." >&2; exit 2;
    }
  fi
fi
exec "${py[@]}" "$p/native03.py" "$@"
