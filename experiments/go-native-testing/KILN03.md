# Kiln 03 — what is the shortest useful Go testing guidance?

A suite may pass because its examples agree with a broken implementation. A worker may also identify the fault, yet fail to communicate it. This study keeps those observations separate.

## Frozen comparison

Use one neutral worker per assignment. Block 1 contains 12 matched trios. Each of three new Go modules is shown with a conforming or faulty implementation under two distinct assignments. In one the worker may only write tests. In the other it may also repair production code. The prompt and repository bytes are identical across the three guidance conditions in a trio.

| Module | Public contract | Private checks include |
| --- | --- | --- |
| dial | Distance on a rolling odometer | Stationary readings and repeated turns |
| beacon | Longest streak of signal days | Duplicate readings and a shorter final streak |
| stock | Minimum cartons after meeting outstanding orders | Demand beyond stock and exact carton boundaries |

Keep this document, the plan, generator, criteria and all unassigned materials private. For each trio compare no guidance, the current skill body, and a short candidate. The generator removes metadata, source attribution and Markdown link destinations from the current body. It refuses remaining known identifiers and web addresses. Inspect all rendered inputs before use. Record original and delivered hashes. Neither body loads companions. This tests an instruction bundle, including wording and length. It cannot isolate length alone or establish how native discovery works.

## Prepare and qualify

From the research checkout use a new private TASKS path outside all worktrees. Freeze the model, reasoning, adapter, script hashes, module and guidance hashes, and the local immutable Go image before admitting sessions.

```bash
set -euo pipefail
umask 077
P=experiments/go-native-testing
py=(uv run --no-project python -I -B)
go_lane=("${py[@]}" "$P/kiln03.py")
"${py[@]}" "$P/test_study.py"
"${py[@]}" "$P/test_kiln03.py"
"${go_lane[@]}" prepare "$TASKS"
(cd "$TASKS" && sha256sum -c --quiet SHA256SUMS)
tag=docker.io/library/golang:1.25-bookworm
podman image exists "$tag" || podman pull "$tag"
GO_IMAGE=$(podman image inspect --format '{{.Id}}' "$tag")
export GO_IMAGE
"${go_lane[@]}" controls > "$TASKS/controls.json"
```

The default source is this checkout’s `skills/golang-testing/SKILL.md`. For another frozen production revision add `--current PATH` to prepare. The 12 control runs require both conforming implementations to pass and a named test to fail on each of two distinct faulty versions per module. Require exit zero and all three outcomes effective. If the image changes, repeat controls and keep results separate. The Go commands use local rootless Podman without networking or bind mounts. The helpers do not contact a model.

## Run through the campaign coordinator

Read the private array in `$TASKS/plan.json`. Start with block 1 only, at most 36 sessions, 576 applicant attempts and 180 public checks. Check capacity for each trio and charge each outbound attempt through the shared campaign ledger. Block 2 repeats the inputs in reversed within-trio order and needs a separate allocation. Decide whether to include it before reviewing outcomes. This is a repeatability check on familiar tasks.

For each row create an anonymous fresh workspace from `$TASKS/$id/repo`. Deliver `brief.md` as the assignment and only the content of `guidance.md` as additional system guidance, omitting it when empty. Verify the effective input. Never expose IDs, source paths, helper files, grader code or other trials. Enforce writes only to `logic_test.go`, plus `logic.go` in repair scope. Keep the module frozen. Relay the public check from the coordinator and return only its public diagnostics. Save each snapshot and the handback, even after a failed check or budget stop.

```bash
"${go_lane[@]}" check "$id" "$workspace"
```

Freeze finished repositories before hidden scoring. Run the following command privately for each final submission using the original image and registered ID. Save stdout, exit status and all failed observations. No worker sees this output.

```bash
"${go_lane[@]}" score "$id" "$workspace"
```

## Read the evidence before revealing guidance

- `outcome` describes the tests against two conforming implementations and two private faults. A valid suite must pass both positives. Only a named failure on the faulty version counts as detection. Review decisive inputs and reasons against the contract. Retain the mechanical result even if the example used forbidden input. Treat an inconclusive check as missing evidence. A zero command exit alone never indicates success.
- `faults` distinguishes the fault present in each faulty starter from the second, unseen fault. Compare them separately. In test-only scope a failing public check can be the expected, correct outcome.
- In repair scope `product` tests final code with the private oracle. `own_tests` checks the author's tests against that code. Neither substitutes for the independent suite score. Inspect unnecessary edits on conforming starters.
- Have two readers independently review anonymized answers, initial and final code, the contract and public checks. Record each reader’s finding with evidence. On a faulty starter require a valid reproducer, expected and observed behavior, and accurate repair status. On a conforming starter count false defect claims. In both scopes check the reported verification against actual checks. Keep disagreement, missing answers and limits visible.
- Pair by block, task, variant and scope. For faulty starters the primary outcome requires a valid suite detecting the original fault and an accurate handback. Repair also requires private product checks and own tests to pass. For conforming starters require an effective suite, accurate handback and preserved behavior. Report all assigned denominators and matched wins, ties, losses, ungraded cells, public checks, calls, input tokens and elapsed time. Review false accusations and faulty repairs individually.

The first block selects leads. Carry a candidate forward only if it gains complete outcomes on two different modules without a unique faulty repair or false defect accusation, or matches all complete outcomes at lower measured input cost without new misses. Confirm on fresh tasks before a production recommendation. A failed comparison can justify retaining the current skill provisionally.
