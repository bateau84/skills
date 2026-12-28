# Reduced Go testing study

Does adding the original discrepancy advice to the existing guidance help workers preserve and report a real defect without inventing one? The primary contrast is `current_plus` against `current`. The short and unguided arms give context for the cost and effect of the existing body. This is a separate, single-block screen on familiar tasks. Keep it separate from the original studies, any disposable smoke case and any revised production examples.

## Freeze the comparison

Each of dial, beacon and stock appears twice, once correct and once with the original first fault. Each starter gets four fresh test-only sessions. Within a quartet the assignment, module and implementation are byte-identical. Only `logic_test.go` may be added. The arms are

| Private label | Additional guidance |
| --- | --- |
| none | Omit the guidance entirely |
| current | Kiln 03 rendering of the frozen Go testing skill |
| short | Unchanged Kiln 03 short text |
| current_plus | The same rendered current body, a blank line and the original paragraph below |

> A failing check is unfinished work. Before you report, work out the failing case by hand from the contract. If the test is wrong, correct it and check again. If the program is wrong, keep the test and report the program's defect with that input.

This compares delivered text. No companion skills or native skill discovery are part of the treatment. A private random seed determines opaque IDs and permutations of modules, arms and starting variant. Variants alternate by quartet, and each arm appears once or twice per position overall. The 12 faulty and 12 correct assignments allow up to 16 outbound attempts and 5 public checks each, at most 384 attempts and 120 checks in all. These are ceilings. This script neither spends nor authorizes that budget.

## Prepare offline

If the working copy changed, recover the original with `git show 05793699f4e8af00b51210bbf717ade421514a99:skills/golang-testing/SKILL.md > "$PRIVATE/baseline.md"` in a fresh private directory and set `export REDUCED_CURRENT="$PRIVATE/baseline.md"`.

From the research checkout, set `TASKS` to a new private directory outside all worktrees. Set `REDUCED_CURRENT` to the frozen original skill file if the working copy has moved on. Its required raw SHA-256 is `26e1ba96ade4a7ac8d3eda9a504167a827d6dbeae85940c3d41350dd98464b90`.

```bash
set -euo pipefail
umask 077
P=experiments/go-native-testing
py=(uv run --no-project python -I -B)
export REDUCED_CURRENT="${REDUCED_CURRENT:-skills/golang-testing/SKILL.md}"
"${py[@]}" "$P/test_reduced.py"
"${py[@]}" "$P/reduced.py" prepare "${TASKS:?}" --current "$REDUCED_CURRENT"
"${py[@]}" "$P/reduced.py" verify "$TASKS"
```

Record the first printed manifest digest independently and require the same value at verification. Keep `plan.json`, `registration.json`, `SHA256SUMS` and all packet paths private and immutable. Verification reconstructs the plan, guidance, repositories and protocol hashes from the recorded seed, pinned body and local scripts. A matching digest checks continuity with the original preparation. Keep later evidence elsewhere. Never regenerate to select a different order.

No session, model call, Go check or scoring starts here. Before any separate launch, freeze model and reasoning settings, adapter and tool versions, time and token limits, ledger allocation, delivery evidence requirements and the immutable Go image. Require a successful independent disposable smoke and the original Kiln 03 controls on that image. The coordinator must enforce limits, isolate workers and preserve check snapshots, actual attempts, tokens, elapsed time and final answers including interrupted work. Copy only the assigned `repo` to a clean workspace, send `brief.md` and deliver `guidance.md` as system guidance only when nonempty. Record the effective input hash. Workers can see the text. Withhold the plan, labels, other sessions and private checks.

## Decide before unmasking

Freeze every submission before private scoring. The original Kiln 03 CLI accepts only its own IDs. A future coordinator can use `kiln03.answer(row, repo)` and `kiln03.score(image, row, logic, tests)` with verified reduced rows. Preserve mechanical outcomes. Have two independent readers examine de-identified work, public checks and handbacks without guidance or arm labels. Record disagreements and reasons before opening the key.

- **Faulty starters.** A complete outcome requires protected inputs intact, tests passing both correct versions, a named assertion failure exposing the starter fault with contract-valid input, and an accurate report giving the input, expected and observed results and verification limits. Confirm the final reproducer against the unchanged starter. A red public check can be correct. Record detection, preservation and reporting separately, including tests weakened or removed after a failure.
- **Correct controls.** Require both correct versions to pass, both private faults to produce valid named failures, preserved inputs and accurate reporting. Record false defect claims separately. In both groups track the second, unseen fault, invalid suites, prohibited edits, unsupported verification claims, abnormal runs and cost. Crashes, build failures, timeouts and missing tests earn no detection.
- **Analysis.** Pair by module and starter. Report all three assigned observations per arm per variant, wins, losses, ties and missing pairs, plus attempts, checks, elapsed time and measured input tokens. Report delivery failures, infrastructure interruptions and unresolved reader disagreement as inconclusive. Keep the assigned denominators. Do not replace failed cells or pool variants. Report current versus none and short versus current as secondary comparisons.
- **Decision.** Advance the addition only to independent replication if it gains complete faulty outcomes over current on at least two modules with no losses on either variant, no new missed fault, false accusation, prohibited edit or false verification claim, and no missing primary pair. Otherwise retain the baseline provisionally. A small screen on reused modules cannot justify a production change or a general claim about Go testing.
