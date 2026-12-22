#!/usr/bin/env bash
# Bounded document/reader comparison; no producer regeneration.
set -eu
umask 077
if [[ $# -lt 1 ]]; then
  echo 'Usage: bash scripts/architect_repair.sh PRODUCER_RUN [--live] [--all-recipients | --isolated-recipients | --skill-recipients]' >&2
  exit 2
fi
source_dir=$(realpath -e -- "$1")
shift
live_mode=0
selection=default
for arg in "$@"; do
  case "$arg" in
    --live) live_mode=1 ;;
    --all-recipients|--isolated-recipients|--skill-recipients)
      if [[ $selection != default && $selection != "$arg" ]]; then
        echo 'Choose only one recipient selection.' >&2
        exit 2
      fi
      selection=$arg ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done
agents=${AGENTS_ROOT:-../agents}
pilot="$agents/evaluations/matrix-pilot"
runner=(uv run --no-project python -I -B scripts/run_evals.py)
matrix=(--matrix-reader-run "$source_dir" --matrix-packet "$pilot/architect-idea-work-sample.v2.json")
case "$selection" in
  default) tasks=(spec-b spec-as test-calibration) ;;
  --all-recipients) tasks=(spec-b spec-a spec-s spec-as test-calibration) ;;
  --isolated-recipients) tasks=(spec-a spec-s) ;;
  --skill-recipients) tasks=(spec-s spec-as) ;;
esac
run_reader() {
  local task=$1
  shift
  local args=(--reader-packet "$pilot/architect-idea-repaired-specification.v1.json" --reader-focus AST#1)
  case "$task" in
    spec-b) ;;
    spec-a) args+=(--reader-role "$agents/agents/specifier.md") ;;
    spec-s) args+=(--reader-skill behavioral-spec) ;;
    spec-as) args+=(--reader-role "$agents/agents/specifier.md" --reader-skill behavioral-spec) ;;
    test-calibration) args=(--reader-packet "$pilot/architect-idea-repair-test-design.v1.json") ;;
    *) return 2 ;;
  esac
  "${runner[@]}" "${matrix[@]}" "${args[@]}" "$@"
}
for task in "${tasks[@]}"; do run_reader "$task" --reader-plan; done
if [[ $selection == --isolated-recipients ]]; then
  echo "Specifier alone and behavioral-spec alone. Up to 10 reader and 10 judge calls. No producer or test-design calls."
elif [[ $selection == --skill-recipients ]]; then
  echo "behavioral-spec alone and Specifier with behavioral-spec. Up to 10 reader and 10 judge calls. No producer or test-design calls."
else
  echo "No producer calls. Each specification recipient: five reader and five judge calls; test-design calibration: six each."
fi
[[ $live_mode == 1 ]] || exit 0
live=(--engine podman --image "${IMAGE:?Export IMAGE}" --model "${TARGET_MODEL:?Export TARGET_MODEL}" --reasoning low
      --judge-model "${JUDGE_MODEL:?Export JUDGE_MODEL}" --judge-reasoning medium)
out=$(mktemp -d -- "$source_dir-architect-repair-XXXXXXXX")
echo "Document comparison directory: $out"
on_exit() {
  local rc=$?
  trap - EXIT
  uv run --no-project python -I -B scripts/package_reader_comparison.py "$out" "${tasks[@]}" || {
    echo "Archive unavailable; retain $out" >&2
    exit 2
  }
  exit "$rc"
}
trap on_exit EXIT
catalog_args=()
if [[ -n ${MODELS_CATALOG:-} ]]; then catalog_args+=(--source "$MODELS_CATALOG"); fi
uv run --no-project python -I -B scripts/pin_eval_catalog.py "$out/models.json" "${catalog_args[@]}"
live+=(--models-catalog "$out/models.json")
status=0
for task in "${tasks[@]}"; do
  code=0
  run_reader "$task" --artifact-dir "$out/$task" "${live[@]}" || code=$?
  if [[ $code != 0 && $code != 1 ]]; then exit "$code"; fi
  uv run --no-project python -I -B scripts/pilot_diagnostics.py "$out/$task" --check-stage || exit 2
  if [[ $code == 1 ]]; then status=1; fi
done
exit "$status"
