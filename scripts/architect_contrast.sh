#!/usr/bin/env bash
# Run from any directory using the archived PR 84 launcher.
set -euo pipefail
umask 077
mode=${1:---plan}
[[ "$mode" == --plan || "$mode" == --live ]] || exit 2
base=${BASE:-"$HOME/git/bateau84"}
repo="$base/skills"
pilot=$(git -C "$repo" rev-parse --verify "${PILOT:?set PILOT to the pilot commit}^{commit}")
framework=2a0d7f1afd197bac77c4e60cb319783ad086c8b3
original=${ORIGINAL:-"$repo/.skill-evals/architect-decision03-nV72ua1J"}
catalog=${CATALOG:-"$repo/.skill-evals/architect-v2-20261221-194821-architect-repair-vVVLb75C/models.json"}
verify() {
  [[ -s "$1" && $(sha256sum "$1" | cut -d' ' -f1) == "$2" ]] ||
    { echo "Missing or changed input $1" >&2; exit 2; }
}
verify "$original/current.md" 584edc0f7fcba119bc28b1e46fcbf81dab2810ee67259cf88a28e399d91cad21
verify "$original/candidate.md" 56194857931814317af64495d4a2e4c45e6205553c46aff74acb86cb1062a7a8
if [[ "$mode" == --live ]]; then
  : "${IMAGE:?}" "${TARGET_MODEL:?}" "${JUDGE_MODEL:?}"
  verify "$catalog" 1a0714cb55c30dd564e57b2000c138540820d075596a98a92bfff63fff5899f4
  mkdir -p "$repo/.skill-evals"
  command -v jq >/dev/null
fi
out=$(mktemp -d "$base/.architect-contrast-XXXXXXXX")
bundle="$repo/.skill-evals/${out##*/.}.tar.gz"
echo "Private working directory $out"
git -C "$repo" archive "$framework" scripts | tar -x -C "$out"
git -C "$repo" archive "$pilot" skills/architectural-decision evaluations/architect/decision-contrast.json | tar -x -C "$out"
cp "$original"/{current.md,candidate.md} "$out/"
cd "$out"
printf 'pilot=%s\nframework=%s\n' "$pilot" "$framework" > revisions.txt
sha256sum current.md candidate.md skills/architectural-decision/SKILL.md evaluations/architect/decision-contrast.json >> revisions.txt
package() {
  local rc=$?
  trap - EXIT
  shopt -s nullglob
  printf 'exit=%s\n' "$rc" > status.txt
  tar -czf "$bundle" revisions.txt status.txt current.md candidate.md \
    skills/architectural-decision/SKILL.md evaluations/architect/decision-contrast.json *-report-*/matrix.tar.gz
  echo "Review before sharing $bundle"
  exit "$rc"
}
if [[ "$mode" == --live ]]; then trap package EXIT; fi
echo "Both matrices together allow 48 target, 48 judge and 4 analysis calls. Plan mode uses zero."
for role in current candidate; do
  args=(uv run --no-project python -I -B scripts/run_evals.py
    --matrix-role "$out/$role.md" --matrix-packet "$out/evaluations/architect/decision-contrast.json"
    --cases architectural-decision:Decision-03,architectural-decision:Decision-03-Release --iterations 3)
  echo "Preparing $role charter"
  if [[ "$mode" == --plan ]]; then
    "${args[@]}" --matrix-plan
    continue
  fi
  rc=0
  "${args[@]}" --engine podman --image "$IMAGE" --models-catalog "$catalog" \
    --model "$TARGET_MODEL" --reasoning low --judge-model "$JUDGE_MODEL" --judge-reasoning medium \
    --artifact-dir "$out/$role" || rc=$?
  reports=("$role"-report-*)
  [[ $rc -le 1 && ${#reports[@]} == 1 && -s ${reports[0]}/matrix.tar.gz ]] || exit 2
  jq -e 'length == 24 and all(.[]; (.classification=="pass" or .classification=="fail") and (.dimensions|length)==5)' \
    "${reports[0]}/matrix-answers.json" >/dev/null || incomplete=1
done
exit "${incomplete:-0}"
