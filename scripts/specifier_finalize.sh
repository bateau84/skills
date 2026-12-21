#!/usr/bin/env bash
# Finalize a completed pilot without executing or rejudging any evaluation cells.
set -eu
umask 077
if [[ $# -lt 2 || $# -gt 3 || ( ${3:-} != "" && ${3:-} != --live ) ]]; then
  echo 'Usage: bash scripts/specifier_finalize.sh PRODUCER_RUN COMPLETED_PILOT [--live]' >&2
  exit 2
fi
source_dir=$(realpath -e -- "$1")
pilot_dir=$(realpath -e -- "$2")
agents=${AGENTS_ROOT:-../agents}
runner=(uv run --no-project python -I -B scripts/run_evals.py)
diagnostics=(uv run --no-project python -I -B scripts/pilot_diagnostics.py)
pack=(uv run --no-project python -I -B scripts/package_handoff.py)
assessment=(--matrix-report "$source_dir" --independent-assessment "$agents")
for task in spec-calibration spec-b spec-a spec-s spec-as test-direct test-handoff; do
  "${diagnostics[@]}" "$pilot_dir/$task" --check-stage
  assessment+=(--assessment-reader "$task" "$pilot_dir/$task")
done
for level in personal organization; do
  "${diagnostics[@]}" "$pilot_dir/qual-$level" --check-stage
  assessment+=(--assessment-qualification "$level" "$pilot_dir/qual-$level")
done
out=$(mktemp -d -- "$pilot_dir-finalize-XXXXXXXX")
echo "Finalization directory: $out"
echo "Exporting verified original answers (no provider calls) ..."
"${runner[@]}" "${assessment[@]}" --assessment-export "$out/originals"
echo "Packaging evaluation evidence before any model-written assessment ..."
"${pack[@]}" "$pilot_dir" --specifier-followup --evidence-only \
  --originals-dir "$out/originals" --destination "$out/evidence.tar.gz"
if [[ ${3:-} != --live ]]; then
  echo "Evidence archive: $out/evidence.tar.gz. No model calls."
  exit 0
fi
# Validate scope and prompt size before acquiring provider configuration.
echo "Planning independent assessment (at most four model calls) ..."
"${runner[@]}" "${assessment[@]}" --assessment-focus AST#1
assessment_status=0
catalog=()
# Reuse the same verified catalog as the successful judges if retained.
if [[ -f "$pilot_dir/models.json" ]]; then
  catalog=(--models-catalog "$pilot_dir/models.json")
fi
"${runner[@]}" "${assessment[@]}" --assessment-focus AST#1 \
  --report-model "${JUDGE_MODEL:?Export JUDGE_MODEL}" --report-reasoning medium --engine podman \
  --image "${IMAGE:?Export IMAGE}" "${catalog[@]}" --artifact-dir "$out/assessment" || assessment_status=$?
if [[ ! -f "$out/assessment/results.md" ]]; then
  echo "Assessment unavailable. Send the evidence archive instead: $out/evidence.tar.gz" >&2
  exit 2
fi
"${pack[@]}" "$pilot_dir" --specifier-followup --originals-dir "$out/originals" \
  --assessment-dir "$out/assessment" --destination "$out/results.tar.gz"
echo "Final review archive: $out/results.tar.gz"
exit "$assessment_status"
