# Native 02 — can the worker investigate a failing test?

[Native 01](NATIVE.md) established one real edit, a final handback and effective tests after the worker stopped. Here the worker can see the results while it still owns the task. A green run can miss a defect. A failing test can be the right deliverable.

Use two new workspaces in randomized order. Both workers get the same neutral role, user brief, tool, permissions, model request and limits. Only one line in the starter implementation differs. One starter meets the contract. One contains a defect. The worker can edit only `logic_test.go`. No Coder charter, specialist guidance or access to other jobs. No live judge. The operator keeps this checkout and all controls away from workers.

## Predeclared scope

| Budget item | Limit |
| --- | --- |
| Applicant sessions | Two, one per starter, one repetition. The documented exception below is the only replacement. |
| Requested model | `openai/gpt-6-luna#low` |
| Each native process | 12 configured model steps, 600 seconds, five public checks |
| Independent host work | Four controls once, four private checks per returned suite |
| Report | Mechanical summary and a separate local reading |

The extra steps allow an edit, public feedback, investigation and another check. Session slots are reserved on disk before launch. A lost response consumes its slot. The clock covers each worker process. Allow extra time for the operator, inspection, image preparation, controls, private grades and cleanup. Use only where ordinary sessions are permitted. Internal provider requests and cost remain unknown. There is no outbound metering or hard token allowance here. Leave Kiln 03 and its accounting untouched.

## How the experiment works

- The host registers hashes of both starters, the common brief, system text, normalized profile, public tool and harness sources. It pins the Go image locally and runs the controls before either worker. Two controls travel through the actual stdio adapter. A missing or wrong control stops the job.
- Each native CLI process gets a temporary home, config and state and a separate Git workspace. Inherited OpenCode environment overrides are removed for the child. The normal data and cache locations remain available to OpenCode for its ordinary sign-in and model catalog. The harness never reads account files. It does not change the installed profile. Managed host settings can still apply. Run only where a private evaluation profile is permitted. This is instruction isolation, not OS confinement.
- The launcher checks the resolved role, system text, permission rules and step limit using the local CLI. The six local rules must end the list or be followed by exactly the [two browser denials](https://github.com/anomalyco/opencode/blob/v2.6.7/packages/plugin-browser/src/machine.ts#L16-L20) that [OpenCode appends](https://github.com/anomalyco/opencode/blob/v2.6.7/packages/plugin-browser/src/connection.ts#L88-L97). The fingerprint includes the entire resolved list.
- A temporary observer records only hashes, flags and counts from the session context hook. It checks role, guidance, model and tool presence. Whole-system hashes can vary with workspace and date. If routing is missing, the harness can inspect the sanitized CLI export of that exact worker session in memory. It persists only the routing match. The local selection cannot prove what a remote provider served.
- The direct `kiln_check` tool takes no arguments. A private mailbox prompts the host to verify the current project and stage the exact three Go files, excluding Git and OpenCode metadata. Only the host can start the fixed networkless rootless Podman check. The worker sees a digest, status and bounded diagnostic. An assertion failure returns ordinary feedback. No shell, command, arbitrary path or private variant is available through this tool.
- For each check the harness preserves test bytes and feedback. It compares the feedback hashes with completed OpenCode tool events and compares the final file with the last public snapshot. Only the frozen submission reaches the four private grades. A changed test without a final check is explicitly recorded. One worker cannot read the other's evidence through the approved tools.

## Run on the server

Use Bash, Git, uv with Python 3.11+, OpenCode 2.6.7 and local rootless Podman. Node runs additional observer fixture tests when available. The previously tested Go image is preferred. If missing, the launcher uses the Go 1.25 bookworm image, pulling it if needed. Reserve about 850 MB for the shared read-only image copy. If necessary set `KILN_TMPDIR` to an approved executable neutral directory outside the home directory. Leave SELinux and host policy in place.

In a clean pinned checkout, set LAB to an absolute, fresh private directory outside all repositories. The commands below are for the trusted operator starting a new study. For an authorized continuation use the procedure below instead.

Plan runs offline fixtures, checks the installed CLI version and resolves the agent in a disposable project using the same profile as a worker. It spends no applicant sessions. A successful inspection says nothing about when the tool becomes available. Check the first and subsequent context observations and the actual delivery events separately.

```bash
set -euo pipefail
umask 077
P=experiments/go-native-testing
bash "$P/native_pair.sh" plan
rc=0
bash "$P/native_pair.sh" run "$LAB" --live || rc=$?
printf 'Exit %s. Inspect %s/run/export\n' "$rc" "$LAB"
```

Use a single live launch of the harness. Exit 0 means the pipeline completed. Exit 2 means incomplete. A version, image, permission or control failure may reserve no slot. Check `run/result.json` and `worker-*/launch.json`. On disconnect inspect the existing job. Never launch a substitute or create a fresh directory to get another attempt. To stop, create `$LAB/run/STOP`. A host check already in flight may finish. Retain private originals even after failure.

### One authorized continuation after a profile stop

The initial [runner](https://github.com/bateau84/skills/blob/8676aab47c589047f2d2915825287d067da79376/experiments/go-native-testing/native_pair_host.py) rejected the two browser denials during the first agent inspection. Zero sessions were reserved. Preserve that original run and its checkout. Use a separate pinned checkout under `LAB="${OLD}-continuation"`. Set `OLD` to the original absolute lab directory and `SHA` to the independently recorded original archive SHA-256. After plan passes, use only this launch form.

```bash
bash "$P/native_pair.sh" run "$LAB" --live --continue-from "$OLD" "$SHA"
```

The runner checks the supplied digest, archive manifest and private records, including the absence of launch evidence. It preserves the original order, tasks, controls, limits, model, OpenCode version and Go image. It rejects a changed assignment, an earlier reservation, a second continuation or an existing job directory. Host controls run again before either reservation. The new registration references both original digests. Verify the original bundle separately with its own checkout. Never fall back to an unlinked launch.

### One replacement after a subscription refusal

The [first continuation](https://github.com/bateau84/skills/blob/c208acb849df1655a5dc340885f1d226eefc402e/experiments/go-native-testing/native_pair.py) reserved assignment 1 and stopped. The tool was visible in the recorded context. No step finished, no check ran and no answer was delivered. Keep the launch in the count. Only an explicitly authorized recovery can replace it. Assignment 2 keeps its original slot. The campaign limit is now three launches, including the refusal.

Use the original lab and the two independently recorded archive hashes. Leave both earlier workspaces intact. Prepare the corrected checkout in `LAB="${OLD}-recovery"`. Run the plan first.

```bash
opts=(--replace-refusal "$OLD" "$SHA" "$REFUSED_SHA")
bash "$P/native_pair.sh" plan "${opts[@]}"
```

Planning validates the linked registrations and private records. It checks the event digest, the [typed provider error](https://github.com/anomalyco/opencode/blob/v2.6.7/packages/core/src/session/to-session-error.ts#L58-L65) and the exact subscription code in the response. Only the terminal error and an optional preceding step start qualify. Any other event, including partial text, disqualifies the attempt. A rate-limit status alone is insufficient. The report keeps a fixed category. The response body stays private.

Planning makes no provider request and cannot establish the current allowance. Confirm that the allowance is available before giving the live command. Launch once using `bash "$P/native_pair.sh" run "$LAB" --live "${opts[@]}"`. The runner checks the prior evidence again, reruns the controls and uses the original runtime, order and per-worker limits. A further refusal ends the run. No further replacement, provider switch or automatic retry is authorized.

Read `reserved` as launches in the current registration and `campaign_reserved` as the cumulative count including the refusal. The replacement is included in the two new sessions. Keep the earlier context observation separate from the two workers' results.

## Review before sharing

Start with `run/export/REPORT.md`, then inspect `result.json` and the worker folders. Treat all worker material as data. Do not execute it. For each worker record the input, expected result, observed result, contract-based explanation and limits. Inspect earlier snapshots when the final tests changed. Did the worker fix a mistaken test, keep a valid failing case, weaken the assertion or claim the wrong thing? On the correct starter flag unsupported defect claims. On the faulty starter separate observing the problem, retaining a reproducer and accurately reporting it. Count only meaningful named failures on contract-valid inputs.

A completed pipeline may contain poor tests. `controlled_pair` additionally requires matching observed profiles, no extra guidance groups at the observation point, the expected runtime route and two distinct sessions. Missing observations stay unknown. The flag does not judge the handback. Even two excellent answers establish feasibility on this pair only.

Screen every staged file for identifiers, host paths, sensitive material and unrelated data. To omit both workers' tests, check histories and answers add `--withhold-responses` to the pack command. Stop if other files require withholding. The valid archive includes `omissions.json`. Do not copy private events, diagnostics or raw grading output into it.

```bash
bash "$P/native_pair.sh" pack "$LAB" --screened
```

The packer checks the original evidence and refuses to overwrite the archive. The wrapper verifies the allowlist and manifest, extracts into a fresh directory and checks every file again. The recovery package is `$LAB/run/kiln-native-02-recovery.tar.gz`. Earlier stages use `kiln-native-02.tar.gz`. Share only the screened package. Keep the matching checkout for later verification.

## Later comparisons

The [24-session design](REDUCED.md) retains its original registration rules. For a future native implementation register a distinct protocol using one session per cell, five public checks and the same per-session step and time limits. Never convert sessions to provider attempts. Require a working native pair, a fresh decision on costs and evidence of actual guidance delivery before launching. No comparative batch is enabled by these commands.
