# First native OpenCode evaluation

Can a worker in a fresh project return an actual edit and a final explanation, and can an independent host distinguish an ineffective test from broken infrastructure? Use one throwaway Go assignment. This is a separate operational trial. Leave Kiln 03 stopped and preserve its original registration, clock, ledger and evidence.

## Bound the run

Use a trusted Linux operator account already set up for ordinary OpenCode 2.x use. Check the operator's own policy allows an ordinary session. The invocation requests `openai/gpt-6-luna#low`, one fresh primary agent, eight model steps and a 600-second native process deadline. There is no automatic session retry, fallback or live judge. CLI retries, provider requests, invisible support work and cost are not capped by the harness. Decline this run where a hard per-request limit is required. The native timer excludes image preparation, Go checks and operator work.

The worker receives only a short assignment and a disposable project from this harness. Project permissions request reads of three files and writes to one test file. The host alone runs Go. The project is separate from the checkout, original studies, prepared results and grading sources. Use the normal CLI sign-in, never inspect or copy account material. Leave sharing off. Do not attach to an existing session, grant automatic approvals, install plugins, relax host policy or run applicant commands. Project permissions do not provide OS isolation. Existing managed settings, plugins or instructions may still affect behavior. Record any observed interference. Native session history may persist locally.

## Launch once

Use Bash in a clean checkout at the recorded revision with Git, Python 3.11+, uv, GNU tar, rootless local Podman and the installed OpenCode CLI. Keep LAB private and outside any checkout. The Go image needs about 850 MB of working space in addition to image storage. The unpack directory must be executable and compatible with the [host policy](README.md). Set TMPDIR for this command only to an appropriate neutral location if the default is unsuitable. Do not change labels or disable security features. Prefer a previously approved immutable image. If absent, fetch the standard Go image and record its local ID.

```bash
set -euo pipefail
umask 077
base="$HOME/.local/state/idea/research"
mkdir -p "$base"
LAB=$(mktemp -d "$base/kiln-native-01-XXXXXXXX")
RUN="$LAB/run"
P=experiments/go-native-testing
py=(uv run --no-project python -I -B)
smoke=("${py[@]}" "$P/native_smoke.py")
"${py[@]}" "$P/test_native_smoke.py"
"${smoke[@]}" plan --check-version
pod=(podman --remote=false)
tag=docker.io/library/golang:1.25-bookworm
test "$("${pod[@]}" info --format '{{.Host.Security.Rootless}}')" = true
"${pod[@]}" image exists "$tag" || "${pod[@]}" pull "$tag"
GO_IMAGE=$("${pod[@]}" image inspect --format '{{.Id}}' "$tag")
export GO_IMAGE
printf 'Run directory %s\n' "$RUN"
rc=0
env -u KILN_ROOTS TMPDIR=/var/tmp "${smoke[@]}" run "$RUN" --live || rc=$?
printf 'Runner exit %s\n' "$rc"
```

Plain `plan` works without OpenCode. Adding `--check-version` runs only `opencode --version` and uses the same parser as the live preflight. Both `opencode v2.6.7` and `2.6.7` report `2.6.7`. The check creates no job and makes no provider call.

The runner creates RUN exclusively. Four offline controls must succeed before the one CLI launch. A control failure consumes no applicant session. To interrupt, create `$RUN/STOP`. The launcher checks it before and during the CLI invocation. Keep the run private even on failure. A second invocation must never be used to replace an inconvenient result.

For a separately authorized continuation after a preflight failure, verify the original archive and confirm zero launches. Check the original private job for `launch.json` and `events.jsonl`. Either file means an attempt may have started, even if an older marker reports zero. In that case stop and reconcile the existing job. Otherwise preserve the original directory, use one fixed fresh sibling directory and repeat the controls with the corrected pin. After a disconnect inspect that same job. Never generate another directory to retry an applicant.

## Review and package

Exit 0 means the session completed and the grader produced a verdict. A suite can still miss a defect or be invalid. Exit 2 means incomplete evidence. Inspect `export/REPORT.md`, `export/result.json` and the other staged files as untrusted data. Inspect tool counts, grade validity, unsupported verification claims and whether the explanation matches the delivered tests. If the CLI or infrastructure failed, inspect diagnostics locally. Never copy event streams, stderr, model thoughts, identifiers, host paths, account data or other study files into the export.

Screen the staged files before packaging any complete or partial run. Use `--withhold-responses` to omit both the answer and tests if either needs further screening. Preserve the private originals. Stop if any other file is unsuitable.

```bash
"${smoke[@]}" pack "$RUN" --screened
archive="$RUN/kiln-native-01.tar.gz"
"${smoke[@]}" verify "$archive"
mkdir "$LAB/verified"
tar -xzf "$archive" -C "$LAB/verified"
(cd "$LAB/verified/kiln-native-01" && sha256sum -c SHA256SUMS)
sha256sum "$archive"
```

The packer checks the private grade summaries, event digest when recorded, original answers and input bytes. The verifier checks a flat allowlist, manifest, registered inputs and score consistency. These detect mistakes in collection and transfer. They cannot authenticate the host, prove the effective prompt, or replay the provider. Keep the original directory for audit and share only the screened archive by explicit choice.

## Interpret the evidence

A complete result requires a single observed session, terminal handback, completed edit, intact inputs and a mechanical verdict. A named test must fail on each faulty version while the suite passes both correct versions to be effective. Review the original test to confirm it failed for the intended reason. A clean compile alone earns no credit. Missing metrics stay unknown. An incomplete result requires diagnosis, never an automatic retest.

One success establishes feasibility on this host. Even a perfect suite cannot qualify a charter, rank a skill, demonstrate native skill discovery, establish ordinary Coder practice with a compiler or authorize the [reduced comparison](REDUCED.md).
