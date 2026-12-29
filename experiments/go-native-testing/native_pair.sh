#!/usr/bin/env bash
# Run from a pinned checkout. Give this script a private directory outside the checkout.
set -euo pipefail
umask 077
p=$(cd -- "$(dirname -- "$0")" && pwd -P)
py=(uv run --no-project python -I -B)
runner=("${py[@]}" "$p/native_pair.py")
case "${1:-}" in
  plan)
    shift
    echo "Running offline tests with scripted workers."
    for test in "$p"/test_native*.py; do "${py[@]}" "$test" >/dev/null; done
    echo "Inspecting the installed OpenCode version and isolated agent. No applicant will run."
    "${runner[@]}" plan --check-profile "$@"
    exit 0
    ;;
  run|pack) ;;
  *) echo "Usage: bash native_pair.sh plan | run PRIVATE_DIR --live [--continue-from LAB SHA | --replace-refusal LAB SHA REFUSED_SHA] | pack PRIVATE_DIR --screened [--withhold-responses]" >&2; exit 2 ;;
esac
lab=${2:?supply a private parent directory}
[[ "$lab" = /* && -d "$lab" && ! -L "$lab" && -O "$lab" && $(stat -c %a "$lab") == 700 ]] || {
  echo "Expected an absolute private directory owned by the operator with mode 0700." >&2; exit 2;
}
job="$lab/run"
if [[ "$1" = run ]]; then
  [[ ( $# = 3 || ( $# = 6 && "$4" = --continue-from ) || ( $# = 7 && "$4" = --replace-refusal ) )
     && "$3" = --live && ! -e "$job" && ! -L "$job" ]] || {
    echo "Supply --live once. Never overwrite or repeat an existing job." >&2; exit 2;
  }
  pod=(podman --remote=false)
  image=e3c6b02e53225e75dff3e6a3b4c0bf9567fe16564fb20a5f63d4e39361ee32e3
  if [[ $("${pod[@]}" info --format '{{.Host.Security.Rootless}}' 2>/dev/null || true) = true ]]; then
    if ! "${pod[@]}" image exists "$image"; then
      image=docker.io/library/golang:1.25-bookworm
      # Even an unavailable image should leave a zero-session preflight record.
      "${pod[@]}" image exists "$image" || "${pod[@]}" pull "$image" || true
    fi
  fi
  printf 'Native 02 evidence %s\n' "$job"
  exec env -u KILN_ROOTS GO_IMAGE="$image" TMPDIR="${KILN_TMPDIR:-/var/tmp}" "${runner[@]}" run "$job" "${@:3}"
fi
[[ "${3:-}" == --screened ]] || { echo "Review the staged export before packaging." >&2; exit 2; }
packed=$("${runner[@]}" pack "$job" "${@:3}")
archive=$("${py[@]}" -c 'import json,sys; print(json.load(sys.stdin)["archive"])' <<<"$packed")
printf '%s\n' "$packed"
"${runner[@]}" verify "$archive"
destination=$(mktemp -d "$lab/verified-XXXXXXXX")
tar --no-same-owner -xzf "$archive" -C "$destination"
(cd "$destination/kiln-native-02" && sha256sum -c SHA256SUMS)
sha256sum "$archive"
