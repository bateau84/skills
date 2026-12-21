#!/usr/bin/env bash
# All downstream stages reuse the explicitly selected sealed producer run.
set -eu
umask 077
if [[ $# -lt 1 || $# -gt 2 || ( ${2:-} != "" && ${2:-} != --live ) ]]; then
  echo 'Usage: bash scripts/specifier_pilot.sh PRODUCER_RUN [--live]' >&2
  exit 2
fi
source_dir=$(realpath -e -- "$1")
agents=${AGENTS_ROOT:-../agents}
pilot="$agents/evaluations/matrix-pilot"
role="$agents/agents/specifier.md"
spec="$pilot/architect-idea-specification.v4.json"
test_design="$pilot/architect-idea-test-design.v1.json"
runner=(uv run --no-project python -I -B scripts/run_evals.py)
matrix=(--matrix-reader-run "$source_dir" --matrix-packet "$pilot/architect-idea-work-sample.v2.json")
assessment=(--matrix-report "$source_dir" --independent-assessment "$agents")
levels=(personal organization)
tasks=(spec-calibration spec-b spec-a spec-s spec-as test-direct test-handoff)

run_reader() {
  local task=$1
  shift
  local args=(--reader-packet "$spec")
  case "$task" in
    spec-calibration) args+=(--reader-controls-only) ;;
    spec-b) ;;
    spec-a) args+=(--reader-role "$role") ;;
    spec-s) args+=(--reader-skill behavioral-spec) ;;
    spec-as) args+=(--reader-role "$role" --reader-skill behavioral-spec) ;;
    test-direct) args=(--reader-packet "$test_design") ;;
    test-handoff) args=(--reader-packet "$test_design" --reader-from-specification "$out/spec-as" "$spec" "$role") ;;
    *) return 2 ;;
  esac
  "${runner[@]}" "${matrix[@]}" "${args[@]}" "$@"
}
interview() {
  local level=$1
  shift
  "${runner[@]}" --qualification-packet "$agents/evals/qualification/specifier.$level.v1.json" \
    --qualification-role "$role" --cases development "$@"
}

# Offline plans for the fixed inputs; the chained plan requires the not-yet-existing sealed spec-as run.
"${runner[@]}" "${assessment[@]}" --assessment-focus AST#1
for task in "${tasks[@]}"; do
  if [[ $task != test-handoff ]]; then run_reader "$task" --reader-plan; fi
done
for level in "${levels[@]}"; do interview "$level" --qualification-plan; done
echo "Chained test-design upper bound: same number of target + judge calls as test-direct."
echo "Plus up to 2 interview analysts and 4 independent assessment calls. No producer reruns."
if [[ ${2:-} != --live ]]; then exit 0; fi

live=(--engine podman --image "${IMAGE:?Export IMAGE for live execution}" --model "${TARGET_MODEL:?Export TARGET_MODEL}" --reasoning low
      --judge-model "${JUDGE_MODEL:?Export JUDGE_MODEL}" --judge-reasoning medium)
out=$(mktemp -d -- "$source_dir-specifier-XXXXXXXX")
echo "Specifier pilot directory: $out"
catalog=${MODELS_CATALOG:-"$HOME/.cache/opencode/models.json"}
if [[ ! -f $catalog ]]; then echo "Set MODELS_CATALOG to a readable model catalog: $catalog" >&2; exit 2; fi
cp -- "$catalog" "$out/models.json"
live+=(--models-catalog "$out/models.json")
status=0
run_stage() {
  if "$@"; then return 0; else
    local code=$?
    if [[ $code != 1 ]]; then
      echo "Pilot stopped on operational error; retained directory: $out" >&2
      exit "$code"
    fi
    status=1
  fi
}
run_stage run_reader spec-calibration --artifact-dir "$out/spec-calibration" "${live[@]}"
assessment+=(--assessment-reader spec-calibration "$out/spec-calibration")
for level in "${levels[@]}"; do
  run_stage interview "$level" --artifact-dir "$out/qual-$level" "${live[@]}"
  assessment+=(--assessment-qualification "$level" "$out/qual-$level")
done
for task in "${tasks[@]:1}"; do
  if [[ $task == test-handoff ]]; then
    run_reader "$task" --reader-plan
  fi
  run_stage run_reader "$task" --artifact-dir "$out/$task" "${live[@]}"
  assessment+=(--assessment-reader "$task" "$out/$task")
done
"${runner[@]}" "${assessment[@]}" --assessment-export "$out/originals"
# Scope model-written adjudication to AST#1; archive includes every case/reader/control and interview.
assessment_status=0
"${runner[@]}" "${assessment[@]}" --assessment-focus AST#1 \
  --report-model "$JUDGE_MODEL" --report-reasoning medium --engine podman \
  --image "$IMAGE" --models-catalog "$out/models.json" --artifact-dir "$out/assessment" || assessment_status=$?
if [[ $assessment_status != 0 && ! -f "$out/assessment/results.md" ]]; then
  echo "Assessment failed before publication; retained directory: $out" >&2
  exit "$assessment_status"
fi
uv run --no-project python -I -B scripts/package_handoff.py "$out" --specifier-followup
if [[ $assessment_status != 0 ]]; then exit "$assessment_status"; fi
exit "$status"
