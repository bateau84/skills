#!/usr/bin/env bash
set -euo pipefail
umask 077
mode=${1:---plan}
[[ "$mode" == --live || "$mode" == --plan ]] || exit 2
base=${BASE:-"$HOME/git/bateau84"}
repo="$base/skills"
source_run=${SOURCE_RUN:-"$base/.architect-contrast-ciXXcwB4"}
packet="$source_run/evaluations/architect/decision-contrast.json"
catalog=${CATALOG:-"$repo/.skill-evals/architect-v2-20261221-194821-architect-repair-vVVLb75C/models.json"}
commit=$(git -C "$repo" rev-parse --verify "${HANDOFF:?set HANDOFF}^{commit}")
old=3d4901a7933491171d98a1a0d580dee0ab101ec3
new=6c4a0a41eb518acba9b821b861d0599c42af5953
scope=${2:---full}
[[ $# -le 2 && ( "$scope" == --full || "$scope" == --release-revised ) ]] || exit 2
verify() {
  [[ -s "$1" && $(sha256sum "$1" | cut -d' ' -f1) == "$2" ]] ||
    { echo "Missing or changed input $1" >&2; exit 2; }
}
verify "$packet" 9de77e6960cde602e4c0b073b389d9cc96bc52bb189f627dfe8a1f017e419b7a
if [[ "$mode" == --live ]]; then
  : "${IMAGE:?}" "${TARGET_MODEL:?}" "${JUDGE_MODEL:?}"
  verify "$catalog" 1a0714cb55c30dd564e57b2000c138540820d075596a98a92bfff63fff5899f4
fi
out=$(mktemp -d "$base/.decision-handoff-XXXXXXXX")
echo "Private working directory $out"
git -C "$repo" archive "$commit" scripts skills/architectural-decision evaluations/architect-handoff | tar -x -C "$out"
git -C "$base/agents" show "${old}:agents/specifier.md" > "$out/existing.md"
git -C "$base/agents" show "${new}:agents/specifier.md" > "$out/revised.md"
cd "$out"
cp "$packet" decision-contrast.json
printf 'skills=%s\nexisting=%s\nrevised=%s\n' "$commit" "$old" "$new" > revisions.txt
printf 'scope=%s\n' "$scope" >> revisions.txt
run_stage() {
  local phase=$1 arm=$2 scenario=$3 reader=$4 rc=0
  local name="$arm-$scenario-$reader"
  local focus=('AS#3' 'A#1')
  if [[ "$scenario" == release && "$arm" == current ]]; then focus=('S#3' 'AS#1'); fi
  if [[ "$scenario" == release && "$arm" == candidate ]]; then focus=('AS#1' 'A#3'); fi
  local args=(uv run --no-project python -I -B scripts/run_evals.py
      --matrix-reader-run "$source_run/$arm" --matrix-packet "$out/decision-contrast.json"
      --reader-packet "$out/evaluations/architect-handoff/$scenario.json"
      --reader-focus "${focus[0]}" --reader-focus "${focus[1]}")
  if [[ "$reader" != neutral ]]; then args+=(--reader-role "$out/$reader.md"); fi
  echo "$phase $name"
  if [[ "$phase" == plan ]]; then
    "${args[@]}" --reader-plan > "$name.plan.json" </dev/null
    jq -e '.provider_calls==0 and .reader_budget.eligible_reader_cells==5 and .reader_budget.reader_controls==3' "$name.plan.json" >/dev/null
    return
  fi
  "${args[@]}" --engine podman --image "$IMAGE" --models-catalog "$catalog" \
    --model "$TARGET_MODEL" --reasoning low --judge-model "$JUDGE_MODEL" --judge-reasoning medium \
    --artifact-dir "$out/$name" </dev/null || rc=$?
  local reports=("$name"-report-*)
  [[ $rc -le 1 && ${#reports[@]} == 1 && -s ${reports[0]}/answers.json ]] || return 2
  jq -e '.records|length==5 and all(.[]; .classification=="pass" or .classification=="fail")' "${reports[0]}/answers.json" >/dev/null || incomplete=1
}
run_all() {
  local arm scenario reader
  for arm in current candidate; do
    if [[ "$scope" == --release-revised ]]; then
      run_stage "$1" "$arm" release revised
      continue
    fi
    for scenario in ordinary release; do
      for reader in neutral existing revised; do
        run_stage "$1" "$arm" "$scenario" "$reader"
      done
    done
  done
}
command -v jq >/dev/null
run_all plan
if [[ "$scope" == --release-revised ]]; then
  echo "Two verified plans. Four retained decisions and six controls. Maximum 10 reader + 10 judge calls. Zero producer calls."
else
  echo "12 verified plans. Eight original answers, three reader treatments and three controls per stage. Maximum 60 reader + 60 judge calls. Zero producer calls."
fi
[[ "$mode" == --live ]] || exit 0
mkdir -p "$repo/.skill-evals"
bundle="$repo/.skill-evals/${out##*/.}.tar.gz"
package() {
  local rc=$?
  trap - EXIT
  shopt -s nullglob
  local summary=()
  if uv run --no-project python -I -B scripts/decision_handoff_report.py; then summary=(comparison.md); else rc=2; fi
  printf 'exit=%s\n' "$rc" > status.txt
  tar -czf "$bundle" "${summary[@]}" status.txt revisions.txt existing.md revised.md decision-contrast.json \
    evaluations/architect-handoff/*.json *.plan.json *-report-*/{results.md,answers.json,provenance.json}
  echo "Review before sharing $bundle"
  exit "$rc"
}
trap package EXIT
run_all live
exit "${incomplete:-0}"
