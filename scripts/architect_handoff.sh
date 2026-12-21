#!/usr/bin/env bash
# Run from the Skills checkout. The default is a provider-free plan.
set -eu
umask 077
if [[ $# -lt 1 || $# -gt 2 || ( ${2:-} != "" && ${2:-} != --live ) ]]; then
  echo 'Usage: bash scripts/architect_handoff.sh PRODUCER_RUN [--live]' >&2
  exit 2
fi
source_dir=$(realpath -e -- "$1")
agents=${AGENTS_ROOT:-../agents}
pilot="$agents/evaluations/matrix-pilot"
runner=(uv run --no-project python -I -B scripts/run_evals.py)
matrix=(--matrix-reader-run "$source_dir" --matrix-packet "$pilot/architect-idea-work-sample.v2.json")
tasks=(three-way neutral specifier)
run_reader() {
  local task="$1"
  shift
  local args=()
  if [[ $task == three-way ]]; then
    args=(--reader-packet "$pilot/architect-idea-actionability.v4.json")
  else
    args=(--reader-packet "$pilot/architect-idea-specification.v3.json")
    if [[ $task == specifier ]]; then args+=(--reader-role "$agents/agents/specifier.md"); fi
  fi
  "${runner[@]}" "${matrix[@]}" "${args[@]}" "$@"
}
assessment=(--matrix-report "$source_dir" --independent-assessment "$agents")
"${runner[@]}" "${assessment[@]}" --assessment-focus 'AST#1'
for task in "${tasks[@]}"; do run_reader "$task" --reader-plan; done
echo "Maximum 56 reader and judge invocations for one full eight-cell repetition. No producer or assessment calls."
if [[ ${2:-} != --live ]]; then exit 0; fi
live=(--engine podman --image "${IMAGE:?}" --model "${TARGET_MODEL:?}" --reasoning low
      --judge-model "${JUDGE_MODEL:?}" --judge-reasoning medium)
out=$(mktemp -d -- "$source_dir-handoff-XXXXXXXX")
echo "Handoff directory: $out"
status=0
for task in "${tasks[@]}"; do
  if run_reader "$task" --artifact-dir "$out/$task" "${live[@]}"; then
    :
  else
    code=$?
    if [[ $code != 1 ]]; then exit "$code"; fi
    status=1
  fi
  assessment+=(--assessment-reader "$task" "$out/$task")
done
"${runner[@]}" "${assessment[@]}" --assessment-export "$out/originals"
echo "Local handoff reports and private original answers: $out"
uv run --no-project python -I -B scripts/package_handoff.py "$out"
exit "$status"
