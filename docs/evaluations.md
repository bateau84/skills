# Optional runnable skill evaluations

For the bounded attention/communication comparison and its distinct evidence
limits, see [Attention engineering](attention-engineering.md). Its guided local
artifact exercises do not qualify native loading or replace this runner's
installation and exposure checks.

The skill directories still load without Bun, Python, OCI images, Loom, or an
evaluation runtime. Root tooling is an optional maintainer workflow:

```sh
bun run eval:list
bun run eval:list -- --skills product-acceptance
bun run eval:validate
bun run eval:harness-test
```

No npm dependencies or installation step are needed. Bun only supplies script
aliases; Python 3.11+ and its standard library implement the project profile. The
equivalent direct commands are `python3 -I -B scripts/run_evals.py --list`,
`--validate`, and `--harness-test`. Non-isolated Python launches are rejected.
Listing and fixture validation do not require the external runner or models.
Harness integration tests require the pinned runner but substitute only its
invocation I/O; **they never call a provider or prove real native skill loading**.

## Export existing evaluation measurements

```sh
bun run eval:metrics -- .skill-evals/RUN_ID \
  --runner-root ../opencode-eval-runner --output .skill-evals/RUN_ID-metrics.json
```

Or run `python3 -I -B scripts/export_eval_metrics.py RUN_DIRECTORY`. This
provider-free command reads a complete retained run using the pinned runner's
integrity-checked metrics exporter. It neither discovers cases nor loads model
configuration, images, or credentials. The default is JSON on stdout; an
explicit destination must be outside the source run. Keep exports private
alongside evaluation records.

The export contains per-case/iteration/side, target and judge attempts, retries,
failure counts, measured attempt duration, recorded output character counts,
observed boundary tool starts, and source evidence IDs. Unsupported or missing
telemetry remains null. When intact OpenCode root-session step events are
retained, `observed_root_step_usage` exposes reported noncached input, output,
reasoning, cache read/write tokens and reported cost. It is not whole-session
accounting (child sessions and missing events may be excluded), and actual
billed cost and total token usage remain null. This is an operational measurement
view, not a replacement for the existing skill behavior scores and comparative
reports. It does not classify skill benefit or run a new experiment. Older
complete runs using the verified artifact contracts can be exported without
rerunning inference; incompatible or incomplete records fail closed.

## Qualification in three levels (experimental)

A role charter defines professional and organizational judgment and authority;
a skill provides a reusable specialist method. The [qualification methodology](../skills/agent-file-authoring/references/professional-qualification.md)
separates (1) personal/professional judgment, (2) organizational fit and (3)
specialist work samples. The first two use the response-only interview profile,
with different questions; the third uses isolated skill evaluation and the
four-treatment matrix. Keep behavioral/runtime tests to establish actual work,
skill activation and artifact correctness. No overall qualification score is produced.

The [Architect pilot packet](https://github.com/bateau84/agents/blob/main/evals/qualification/architect.v1.json)
contains six development and two reserved confirmation questions. Its criteria
test concrete judgment, not preferred phrasing or an artifact template.

From the skills repository, with a current agents checkout:

```sh
PACKET=../agents/evals/qualification/architect.v1.json
ROLE=../agents/agents/architect.md

# Provider-free catalogue and selected invocation plan.
uv run --no-project python -I -B scripts/run_evals.py \
  --qualification-packet "$PACKET" --list
uv run --no-project python -I -B scripts/run_evals.py \
  --qualification-packet "$PACKET" --qualification-role "$ROLE" \
  --cases development --qualification-plan

# One-question smoke, then select development for the full interview.
uv run --no-project python -I -B scripts/run_evals.py \
  --qualification-packet "$PACKET" --qualification-role "$ROLE" \
  --cases economy-small --engine podman --image "$IMAGE" \
  --model "$TARGET_MODEL" --reasoning low \
  --judge-model "$JUDGE_MODEL" --judge-reasoning medium --iterations 1
```

Use comma-separated question IDs, `--cases development` or
`--cases reserve`. Explicit `--all` selects both sets; reserve cases are not
for tuning. The optional `--qualification-candidate path/to/revised-role.md`
adds C beside B (no role or skill body) and A (current role body). All use a
neutral interview instruction, identical question, isolated read-only empty
workspace and denied tools; the effective-system probe and complete no-tool
record establish treatment integrity, not the actual provider payload. Only
the evaluator sees the private rubric; the model might reveal its own role in
its answer. The stock OpenCode judge assesses each response independently.
The generic runner runs fresh cases sequentially, rotating the first
treatment by question, not balancing positions across repetitions. Contrasted
questions test decisions under different facts, not stateful multi-turn
adaptation.

For the v1 personal/professional packet, a full development run with B/A and
one repetition has 12 target and up to 12 judge calls plus at most one analyst
call. B/A/C increases those counts to 18 and 18 plus one. For the Architect
organizational-fit pilot use
`PACKET=../agents/evals/qualification/architect.organization.v1.json` and
`--cases development` with the same command and controls. Its two development
questions require four target and at most four judge calls plus at most one
analyst. These probes test ordinary recipient-facing communication and
responsible improvement of working standards; no specialist skill is loaded. The invocation plan accounts for retries and the analyst;
it does not estimate provider requests, actual billed tokens or cost.

The live qualification run writes sealed generic runner artifacts and a
separate private `results.md` organized by qualification/question. The
synthesis defaults to the judge model, or use explicit `--report-model` and
`--report-reasoning`. `--no-report-inference` leaves recorded judge prose
without an extra model call. No hiring score or automatic promotion is
computed. Each verified behavioral response includes its whitespace-separated
word count and character count, derived from the retained answer, not a token
estimate or quality score. Code 1 means a completed run with one or more recorded negative
or non-evidence classifications, including the unmodified baseline; it is
not an overall qualification rejection. Code 2 is an orchestration/report
failure. An incomplete or tampered run is not reportable as a completed trial.

To regenerate a report without rerunning questions or judges, use:

```sh
uv run --no-project python -I -B scripts/run_evals.py \
  --qualification-packet "$PACKET" \
  --qualification-report .skill-evals/<qualification-artifact-directory>
```

For separate model-written analysis of retained evidence supply
`--report-model "$JUDGE_MODEL" --report-reasoning medium --engine podman
--image "$IMAGE"`. The new report directory is independent of the original
run; matching original packet bytes are required. The analyst receives
recorded responses and rubric evidence (new provider call), and cannot regrade
or alter the source. A failed optional synthesis preserves the recorded
observations. The profile has provider-free synthetic harness coverage; each particular
model and live environment still needs its own bounded trial. Use the existing four-treatment matrix after the interview
and isolated skill trials to test composition rather than infer skill value
from role-only answers.

## Explicit role × skill content matrix (experimental)

Test the charter and specialist methodology on the same model and same response
case, while holding the neutral target agent, permissions, task, rubric, and
runtime fixed. B includes neither document body, A includes the role, S includes
the skill, and AS includes both. This is an explicit-content test: the
Markdown bodies (excluding frontmatter) are supplied through the effective
target system instructions. It **does not** test installed-role metadata,
native skill loading/discovery, practitioner reference files, or actual
workspace execution. The existing native skill paired eval protocol remains distinct; the unrelated stock browser plugin is excluded from its isolated configuration as well.
The unrelated stock browser plugin is disabled in both the content-only and isolated native-skill profiles so its skill and appended permissions cannot contaminate the treatments. Role-only results can legitimately identify unavailable mandatory guidance; the
common outcome rubric still records incomplete outcomes. Do not confuse this
with a contaminated treatment or change requirements to make A pass.

Start with one existing response case: Architect and
`architectural-decision:Decision-02` (configuration freshness). The source
case and judge rubric are reused unchanged. A larger pilot can include
Decision-03 (economical shared validation) and Decision-04 (bounded no-go
decision); keep held-out cases separate.

From this repository, using the pinned runner:

```sh
# 4 target cells, up to 4 judges, no inference or OCI execution.
bun run eval:live -- --matrix-role ../agents/agents/architect.md \
  --cases architectural-decision:Decision-02 --matrix-plan

# Provider-free verification of the four effective system configurations.
# IMAGE is a locally verified immutable full image ID/digest.
bun run eval:live -- --matrix-role ../agents/agents/architect.md \
  --cases architectural-decision:Decision-02 --probe --image "$IMAGE" \
  > matrix-probe.json

# Only after the probe passes: explicit bounded inference.
bun run eval:live -- --matrix-role ../agents/agents/architect.md \
  --cases architectural-decision:Decision-02 --model "$TARGET_MODEL" \
  --judge-model "$JUDGE_MODEL" --image "$IMAGE" \
  --models-catalog "$MODEL_CATALOG" --iterations 1 \
  --artifact-dir .skill-evals/architect-smoke

bun run eval:metrics -- .skill-evals/architect-smoke \
  --output .skill-evals/architect-smoke-metrics.json
```

Bun is only an alias; `uv run --no-project python -I -B scripts/run_evals.py`
with the same options is also suitable when uv is installed. The plan needs the
clean runner checkout, not an image, catalog, or credentials. The probe uses
no credentials or provider calls and returns its observations on stdout; keep
that JSON private. Matrix probes and live runs first enforce the same strict
immutable local image and runtime/adapter metadata contract. A published
release/edge tag may be the generic OCI version; the dedicated OpenCode runtime
version label must identify the pinned runtime. Old locally built images with
the exact legacy runtime label remain usable. Previously published images with
only a release name for their version need a newly published immutable digest
or an explicitly built compatible image. It checks the stock runtime's reported effective target
system against the intended content, plus empty workspace/catalog and complete
no-tool evidence. Live execution repeats preflight for every cell before the
block begins. This is effective configuration evidence, not interception or
verification of the actual provider request. The live target must also retain
complete no-tool evidence. This preflight does not prove that the provider received the exact requested instruction payload.

Use explicit `--cases` from one skill, one role document, OpenCode target and
judge, and sequential blocks. No `--all` or paired revision/companion
comparison in this mode. Start with one repetition, then four to balance
positions. Four repetitions of the three pilot cases cost up to 48 target and
48 judge invocations (no retries); run the one-block smoke first. A distinct
judge selector is the default requirement but does not itself prove underlying
model independence. The existing provider, image, catalog, and auth controls
apply. Run outputs retain the per-treatment source and body hashes, effective
configuration observations, model/rubric provenance and raw artifacts. Offline
matrix contrasts include each judge criterion, rubric satisfaction and available
outcome/convention axes, as well as operational measures. Non-evidence and
missing telemetry do not produce numerical contrasts. Matrix terminal output
identifies the failed phase without dumping private provider logs. A structured
OpenCode `provider.no-route` result indicates that the selected model has no
available provider route; changing models or provider settings requires an
explicit operator decision. Preserve the completed artifacts when a judge fails;
judge-only recovery is tracked separately and is not yet supported. Unclassified rubric rules
stay unclassified. No automatic skill or charter modification follows.

### Matrix diagnostics

Append `--debug` (an alias of `--verbose`) to a live matrix or provider-free
probe for stderr progress and bounded diagnostics: runner/catalog/image
preflight, treatment configuration probes, target/judge attempt timing, and
durably verified failure categories and rubric IDs. Normal result output is
unchanged. No credential values, prompts, configs, full logs, or judge evidence
quotes are printed. Runtime error detail is selected from verified,
runner-redacted results; unrecognized host diagnostics remain private.

To diagnose an already completed run without rerunning inference, use:

```sh
uv run --no-project python -I -B scripts/run_evals.py \
  --matrix-debug-run .skill-evals/<run-id>
```

This re-reads verified per-cell artifacts with the pinned runner, shows
readiness, check counts, attempts, rubric score and unmet/violated criterion
IDs, and reports unresolved cells separately. It does not mutate the run or
load provider configuration. For detailed textual judge evidence inspect the
private artifacts locally. A behavioral FAIL with complete evidence is a
valid experimental observation, not an invocation failure.

### Analytical matrix reports

A completed live matrix publishes a private Markdown report for every selected
skill and case, grouping all repetitions of that case. The report leads with
a prose interpretation of the recorded approaches and concrete rubric findings.
The grade, judge evidence, and matched-repetition measurements follow as support.
Each response with a verified behavioral verdict also reports the retained
answer's whitespace-separated word and character counts; neither measures
actual tokens, downstream comprehension, or correctness.
A separate analyst model synthesizes the retained target responses and judge
findings without regrading them or modifying the original run artifacts.
It does not establish causality or statistical significance and cannot treat
non-evidence as a failed behavioral criterion.

The analyst defaults to the selected judge model and its reasoning control.
An explicit `--report-model provider/model` and optional `--report-reasoning`
select a different analysis configuration. The plan and live invocation budget
include at most one additional analyst attempt **per case**, not per treatment
or repetition. Cases without any behavioral evidence require no analyst call.
Use `--no-report-inference` to generate only prose derived from retained judge
assessments and measurements. Provider requests, token usage and monetary cost
are not inferred from invocation counts.

To interpret an existing run without rerunning its targets or judges:

```sh
uv run --no-project python -I -B scripts/run_evals.py \
  --matrix-report .skill-evals/<run-artifact-directory> \
  --report-model "$JUDGE_MODEL" --report-reasoning medium \
  --engine podman --image "$IMAGE" \
  --models-catalog "$HOME/.cache/opencode/models.json"
```

For an offline report, omit `--report-model`, `--report-reasoning`,
image and provider options. If the original run used a curated
`--matrix-packet`, supply the same packet. Reporting verifies the finalized
matrix records, their evidence identities, and the original fixture/rubric
hashes; it refuses changed fixtures, incomplete plans and tampered evidence.
It performs no target or judge inference. The optional isolated analyst receives
the verified case rubric, retained target responses and recorded judge evidence
for that case; this is a new provider call and may involve sensitive eval data.

The terminal prints the new report index (`results.md`), with links to
`<skill>/<case>.md`. A private `provenance.json` identifies the source run,
source artifacts, report hashes, analyst model and invocation status. The
default live output is a fresh sibling of the run directory; report-only mode
uses a new `.skill-evals/report-<id>` directory. An explicit, unused
`--artifact-dir` in report-only mode selects a separate destination. The original
run and the latest paired report are unchanged. If synthesis fails, recorded
observations are still published and the command exits 2, without changing the
experimental verdict. No automatic skill or role edits follow.

### Professional role response packets

An explicit `--matrix-packet` path accepts only a curated
`idea/response-matrix-packet/v1` document with mode `response`, one selected
skill, explicit source revision and case ID, common target instruction,
positive and negative rules, trap, and fully classified rubric. The original
agent runtime catalogs are deliberately not interpreted as response-only
inputs. The agent repository's
`evaluations/matrix-pilot/architect-response.v1.json` contains two such
Architect professional-methodology adaptations. After the corresponding
agent packet PR lands, plan the first case with:

```sh
bun run eval:live -- --matrix-role ../agents/agents/architect.md \
  --matrix-packet ../agents/evaluations/matrix-pilot/architect-response.v1.json \
  --cases architectural-decision:Architect-Local-Scope --matrix-plan
```

Use the same packet/selector in the provider-free probe and bounded live
command above. The four-cell result gives the pure charter contrast A−B,
the skill-only contrast S−B, and the combined contrast AS−B on that
professional decision. The packet hash and original case provenance are
retained. To test the IDEA-oriented written decision work sample after the
personal and organizational interviews, use
`--matrix-packet ../agents/evaluations/matrix-pilot/architect-idea-work-sample.v1.json`
and `--cases architectural-decision:Architect-Readable-Decision` with the same
one-block plan, probe and live commands. This compares a concrete requested
architecture decision, including its precision, reader orientation and
engineering economy. Interpret answer size only alongside the actual content
and findings. A separate blinded downstream reader exercise is still needed
to measure comprehension directly. This is not evidence of actual repository
changes, dispatches or installed native skill usage.

### Professional and supplemental skill composition

A skill's category describes its intended use, not its loading permissions.
Professional/domain skills supply the method for the work itself (for
example `architectural-decision` or `golang-testing`). Supplemental or
cross-cutting skills support how work is elicited, communicated, organized,
taught or handed back (for example `technical-communication`,
`intent-grilling` and `teach-me`). The same skill can be a primary method
in one assignment and supplemental in another; documentation and information
architecture are examples. Keep the existing skill identifiers and paths.
Do not load every supplemental skill by default. Match a skill's scope and
trigger to the task; evaluate it independently as well as in useful
combinations. Conversational methods may require multi-turn cases rather
than written decision responses.

The opt-in three-factor matrix adds a single distinct supplemental skill
(T), leaving the original four-cell protocol unchanged. For the Architect
IDEA work sample, A is the charter, S is `architectural-decision` and T is
`technical-communication`. The eight treatments are B, A, S, AS, T, AT, ST
and AST. All hold the task, rubric, model, judge and configuration fixed
except for the supplied instruction bodies, in A/S/T order. Report
conditional contrasts (including adding T to AS) and interactions only
for complete matched repetitions. This tests explicit instruction content,
not native skill selection or reference traversal. Do not attach skills to
the personal and organizational qualification interviews.

From the Skills checkout, with the Agents and runner repositories updated:

```sh
PACKET=../agents/evaluations/matrix-pilot/architect-idea-work-sample.v1.json
READER_PACKET=../agents/evaluations/matrix-pilot/architect-idea-reader.v1.json

uv run --no-project python -I -B scripts/run_evals.py \
  --matrix-role ../agents/agents/architect.md \
  --matrix-supplemental technical-communication \
  --matrix-packet "$PACKET" \
  --cases architectural-decision:Architect-Readable-Decision --matrix-plan

# One live producer repetition. Always choose a fresh artifact directory.
RUN=".skill-evals/architect-idea-$(date +%Y%m%d-%H%M%S)"
uv run --no-project python -I -B scripts/run_evals.py \
  --matrix-role ../agents/agents/architect.md \
  --matrix-supplemental technical-communication \
  --matrix-packet "$PACKET" \
  --cases architectural-decision:Architect-Readable-Decision \
  --engine podman --image "$IMAGE" --model "$TARGET_MODEL" \
  --reasoning low --judge-model "$JUDGE_MODEL" --judge-reasoning medium \
  --iterations 1 --artifact-dir "$RUN"
```

Use the same selection with `--probe --engine podman --image "$IMAGE"`
instead of `--matrix-plan` for credential-free effective-system verification.
The default live report may add one analyst invocation for this case.
One complete repetition budgets eight producer, eight producer-judge and
one analyst invocation (no retries); provider request counts and monetary
cost are not inferred from that budget.

### Separate downstream reader evaluation (v1)

The reader packet binds the original matrix packet byte digest and exact
case. The original producer run must be finalized and verified. The fresh
reader receives only each retained producer answer and the same numbered
questions. A separate judge sees the reader's answer, the producer answer,
and the private accepted-meaning anchors. A fact must be correct and
recoverable from the document, not a lucky guess. Report omissions or
ambiguities separately from mistaken interpretations. A failed producer
rubric is still eligible; a non-evidence producer is skipped. The reader
uses no role, skills or tools and cannot inspect the original task or rubric.
This is model-reader comprehension evidence, not human-subject testing or
runtime correctness.

```sh
# Inspect the bounded reader budget without any model calls.
uv run --no-project python -I -B scripts/run_evals.py \
  --matrix-reader-run "$RUN" --matrix-packet "$PACKET" \
  --reader-packet "$READER_PACKET" --reader-plan

# One fresh reader per eligible producer cell, followed by its judge.
# You may substitute a fixed, explicitly selected reader model for TARGET_MODEL.
READER_RUN="$RUN-reader"
uv run --no-project python -I -B scripts/run_evals.py \
  --matrix-reader-run "$RUN" --matrix-packet "$PACKET" \
  --reader-packet "$READER_PACKET" \
  --engine podman --image "$IMAGE" --model "$TARGET_MODEL" \
  --reasoning low --judge-model "$JUDGE_MODEL" --judge-reasoning medium \
  --artifact-dir "$READER_RUN"

# Regenerate a separate report from the finalized runs, without inference.
uv run --no-project python -I -B scripts/run_evals.py \
  --matrix-reader-run "$RUN" --matrix-packet "$PACKET" \
  --reader-packet "$READER_PACKET" --reader-report "$READER_RUN"
```

The reader stage adds up to eight reader and eight reader-judge invocations
per producer repetition. The reader report is separate Markdown and JSON
provenance, with the judge's explanation for each recovered/unrecovered
question, source evidence identifiers, answer sizes and complete matched
question counts. Producer and reader attempt durations and observed
root-step token usage are retained separately where available.
No producer verdict is changed, no missing result is treated as zero,
and no aggregate hiring score or general capability claim is made.
Compare with the producer's analytical report before adjusting charters
or skills. A single repetition is a smoke test, not promotion evidence.

### Architect v2 pilot

Use a fresh producer run with the revised rubric. Keep the original v1
packets for historical runs. E4 accepts any clear explanation of what the
viewer shows under each condition. A precise table or rule can stand alone.

Run two isolated downstream tasks over the same finalized answers.
Comprehension assesses facts supported by the document across the whole
response. Actionability assesses a proposed verification plan, including
concrete setup, action and expected observations. A reader may derive a
valid test even when the producer omitted a verification plan. That earns
application credit only. A plan provides no evidence of actual execution.

From the Skills checkout (Bash or zsh):

```sh
PILOT=../agents/evaluations/matrix-pilot
PACKET="$PILOT/architect-idea-work-sample.v2.json"
RUN=".skill-evals/architect-v2-$(date +%Y%m%d-%H%M%S)"
LIVE=(--engine podman --image "$IMAGE" --model "$TARGET_MODEL" --reasoning low
      --judge-model "$JUDGE_MODEL" --judge-reasoning medium)

uv run --no-project python -I -B scripts/run_evals.py \
  --matrix-role ../agents/agents/architect.md \
  --matrix-supplemental technical-communication --matrix-packet "$PACKET" \
  --cases architectural-decision:Architect-Readable-Decision \
  "${LIVE[@]}" --iterations 1 --artifact-dir "$RUN"
```

A behavioral FAIL may return status 1 and still supply usable evidence.
Plan each task first. Inspect the budgets before starting live calls.

```sh
for task in comprehension actionability; do
  uv run --no-project python -I -B scripts/run_evals.py \
    --matrix-reader-run "$RUN" --matrix-packet "$PACKET" \
    --reader-packet "$PILOT/architect-idea-$task.v2.json" --reader-plan
done
```

```sh
for task in comprehension actionability; do
  uv run --no-project python -I -B scripts/run_evals.py \
    --matrix-reader-run "$RUN" --matrix-packet "$PACKET" \
    --reader-packet "$PILOT/architect-idea-$task.v2.json" \
    "${LIVE[@]}" --artifact-dir "$RUN-$task" || {
      status_code=$?
      if [ "$status_code" -ne 1 ]; then break; fi
    }
done
```

Each v2 packet uses `idea/downstream-reader/v2` and requires a
`dimension` of `comprehension` or `actionability`. Each run uses its own
questions, system instructions, judge criteria, artifact directory and
Markdown report. Offline rebuilding uses the matching packet and
`--reader-report "$RUN-$task"` in place of live options. Compare each
dimension separately across treatments and inspect the explanations and
document lengths. Avoid combining counts across tasks. One full repetition
with both tasks budgets up to 49 invocations without retries (17 + 16 + 16).

### Calibrating Architect → Specifier against reader baselines

Use a finalized Architect v2 matrix as RUN. The v3 reader packets reuse its
exact producer answers. Each invocation includes three fresh controls once
per run, plus one reader per eligible generated document unless
`--reader-controls-only` is set. Controls use the original scenario as data,
a proposed sufficient decision, and the same decision with one material
sentence removed. The reader receives no control labels or answer key.
The judge's incomplete-input rules require clarification of the omitted
decision. A lucky guess fails. Each report separates gap handling from
overall grades, excludes controls from matched producer counts, and warns
when the reference fails. Review the evidence before attributing a failure.

From Skills with Bash or zsh, set RUN to the producer artifact directory.
The helper below uses --reader-plan for a provider-free budget.

```sh
PILOT=../agents/evaluations/matrix-pilot
handoff_eval() {
  local task="$1"
  shift
  uv run --no-project python -I -B scripts/run_evals.py \
    --matrix-reader-run "$RUN" --matrix-packet "$PILOT/architect-idea-work-sample.v2.json" \
    --reader-packet "$PILOT/architect-idea-$task.v3.json" "$@"
}
ROLE=../agents/agents/specifier.md
handoff_eval actionability --reader-controls-only --reader-plan
handoff_eval specification --reader-plan
handoff_eval specification --reader-role "$ROLE" --reader-plan

LIVE=(--engine podman --image "$IMAGE" --model "$TARGET_MODEL" --reasoning low
      --judge-model "$JUDGE_MODEL" --judge-reasoning medium)
handoff_eval actionability --reader-controls-only "${LIVE[@]}"
handoff_eval specification "${LIVE[@]}"
handoff_eval specification --reader-role "$ROLE" "${LIVE[@]}"
```

Run live lines individually. Exit 1 can mean a recorded failure. Each live
line receives a new directory by default. For offline reconstruction, replace
the LIVE array expansion with `--reader-report PATH` retaining role and
control selection. The first live line costs up to six invocations without
retries. Each of the next two budgets 22 with eight eligible producers.
Omit --reader-controls-only for a fresh 22-invocation actionability comparison.
The existing v2 three-check task has an additional gap criterion in v3.

The two specification runs compare identical input documents and questions.
--reader-role supplies the explicit role body together with behavioral-spec
from Skills. This tests combined instructions, without native loading or
repository access. Keep reader model, reasoning, judge, catalog and image
fixed. Inspect each report's provenance before comparing. Assess false
alarms on the intact control and detection on the omission. Compare the
same generated treatment across recipients. Keep the verification-plan
task separate from requirements quality. A single authored control pair
provides a diagnostic and needs further validation before promotion use.

### Independent Architect assessment

From Skills, choose a finalized v2 Architect work sample with at least one
complete eight-treatment repetition. Use the original Architect and skill
files. Their hashes must match. Use trusted checkouts for the assessor
charters, companions and pilot criteria. These are executable model guidance.
The report records their hashes separately from producer evidence.

```sh
ASSESS=(--matrix-report "$RUN" --independent-assessment ../agents
        --assessment-reader comprehension "$RUN-comprehension"
        --assessment-reader actionability "$RUN-actionability")
uv run --no-project python -I -B scripts/run_evals.py "${ASSESS[@]}"
uv run --no-project python -I -B scripts/run_evals.py "${ASSESS[@]}" \
  --engine podman --image "$IMAGE" --report-model "$JUDGE_MODEL" --report-reasoning medium
```

Omit either reader option if unavailable. Each selector accepts a finalized
artifact directory, never the report directory. The two shown are v2.
For v3 add `--assessment-reader calibration PATH` for actionability controls
only, `verification` for that full run, `neutral` for the full specification
task and `specifier` for its professional counterpart. Runs are reverified
against their original packet and producer, including recipient identity.
Do not attribute changes to one factor if settings differ.

Without --report-model this verifies evidence and prints a provider-free
plan. Inspect scope_limit before spending. To fit the single prompt argument,
the assessment can omit raw reader responses, then explanations for met
rules, then reduce reader grades to rule outcomes. These limits appear in
the plan, report and provenance. Use fewer readers to retain more detail.
Oversize inputs remaining after these steps are rejected before inference.

The live command sends selected documents, instructions and evidence to the
selected provider. Four fresh no-tool analysis calls share one model.
Critic discovery and Reviewer receive no recorded grades or other assessments.
Evaluator receives grades but no prior opinions. Reviewer receives the
ASSESSMENT companions and Critic the QA companions of agent-file-authoring,
skill-authoring, architectural-decision and technical-communication. Critic
then reconciles all accounts against the pilot criteria. This isolates
contexts while retaining possible shared model biases. Native skill loading,
human understanding and historical improvement remain outside this test.

The separate private directory contains results.md, individual text responses
and provenance.json. A missing preliminary response prevents adjudication.
An unavailable or malformed adjudication yields an incomplete report and
exit 2. Exit 0 means the assessment completed regardless of its advice.
The command never reruns producers or readers, changes grades or promotes files.

### Run the calibrated Architect handoff

From Skills with an existing sealed v2 eight-cell Architect producer run,
set RUN to its artifact directory. Use the matching Agents checkout in
../agents or set AGENTS_ROOT. The live helper uses IMAGE, TARGET_MODEL and
JUDGE_MODEL, Podman, low reader reasoning and medium judge reasoning.

```sh
bash scripts/architect_handoff.sh "$RUN"
bash scripts/architect_handoff.sh "$RUN" --live
```

The default verifies and plans with no model calls. Live repeats preflight,
then runs two independent reads each of AST#1, the technical decision and
the same decision with explicit test procedures. It also runs the v3 neutral
and professional specification tasks on the same matrix plus three controls
each. With one full repetition the budget is 6 + 11 + 11 reads and as many
judges. Each additional full producer repetition adds 16 reads and 16 judges.
No production or independent assessment calls. A behavioral failure continues
the batch and returns 1 at the end. Operational errors stop the helper.
Every live run uses a fresh directory alongside RUN. It prints report paths
and exports the original answers locally. After the three runs and successful
export, it also creates OUT.tar.gz alongside that directory, even if the
behavioral verdicts return exit 1. The archive contains the three reports,
their provenance and the original producer and reader answers. Send the
single archive for review instead of choosing individual files. It is not
a replayable source run: raw invocation logs, provider configuration and
other run files remain local. The archive is private (mode 0600); review
model-written text before sharing.

To package an already completed handoff (OUT is its printed directory)
without rerunning any evaluations:

```sh
uv run --no-project python -I -B scripts/package_handoff.py "$OUT"
```

Packaging checks report hashes and their correspondence to the exported
answers. Missing, ambiguous or mismatched reports fail with exit 2 rather
than publishing a misleading bundle. Existing archives are not overwritten.
A plan-only run does not create an archive.

For individual calibration use --matrix-reader-run with the original v2
matrix packet and architect-idea-actionability.v4.json. The three checks and
judge rules remain identical across all six reads. Only decision versus guided
isolates the extra procedure. A successful guided answer can reflect copying.
Review criteria and raw answers before attributing difficulties to the producer.

### Focused original evidence

Set OUT to the handoff directory printed by the helper. From Bash or zsh:

```sh
REVIEW=(--matrix-report "$RUN" --independent-assessment ../agents
        --assessment-reader three-way "$OUT/three-way"
        --assessment-reader neutral "$OUT/neutral"
        --assessment-reader specifier "$OUT/specifier")
uv run --no-project python -I -B scripts/run_evals.py "${REVIEW[@]}" --assessment-focus 'AST#1'
uv run --no-project python -I -B scripts/run_evals.py "${REVIEW[@]}" --assessment-export "$OUT/inspection"
```

Repeat --assessment-focus for additional labels. Controls and three-way
trials remain available. Selected verified answers are kept verbatim or
preflight fails before inference. Other evidence such as positive judge
explanations may be reduced as described by scope_limit. To execute a focused
assessment add the usual --report-model, --report-reasoning, --image and
--engine options to the plan. The offline --assessment-export option bypasses
prompt limits, accepts the same selectors including v2 reader runs, and writes
a private answers.json with exact response strings, hashes and source references
in a new directory. Null means no verified answer. The export excludes grades
and raw invocation logs. Keep the source runs for authoritative verification.

## Dependency and image identity

The execution dependency is the **clean checkout**, not an arbitrary executable
found on PATH:

- Runner: [`bateau84/opencode-eval-runner`](https://github.com/bateau84/opencode-eval-runner)
  at `f51f63db989b4735bb4c3b8c90e97231f63effea`.
- Resolution: an explicit `--runner-root` or `SKILLS_EVAL_RUNNER_ROOT`
  still selects an exact clean checkout. Otherwise the wrapper uses the local
  sibling `../opencode-eval-runner` relative to this repository as a source of
  Git objects and creates/reuses a detached worktree at the pinned revision in
  `${XDG_CACHE_HOME:-$HOME/.cache}/portable-skills/runner-worktrees/`
  (keyed by the source Git directory and revision). The source checkout may
  stay on main or contain unrelated changes; it is never switched, reset or
  cleaned. No fetch, clone, installation or image acquisition is performed.
  If the pinned commit is missing locally, fetch it explicitly in the source
  repository or supply a dedicated exact checkout.
- The resolved execution checkout must have no modified, untracked, or ignored
  files, including bytecode. Imports do not write bytecode there. The wrapper
  verifies the revision and cleanliness on each load, including cache hits;
  it does not repair or remove a dirty or interrupted worktree automatically.
  Use Git's worktree management from the source repository to inspect/remove
  an unused cache, or set an exact `--runner-root` for unusual layouts.
- Its pinned Containerfile specifies OpenCode **2.2.2** and Copilot **1.0.83** in
  separate transport images. This metrics-only runner revision changes host
  Python and documentation/tests, not the container adapter or Containerfile.
  Existing approved images remain subject to the same byte/version probe.

The approved OpenCode image identity is
`ghcr.io/bateau84/opencode-eval-runner:opencode-sha-dbbbf2a@sha256:7aba02fa041ad0ea435de5c1a281b805ff600548bf7b52cb931bbeaa4bf3086d`.
The Copilot image, when required, is
`ghcr.io/bateau84/opencode-eval-runner:copilot-sha-dbbbf2a@sha256:870839b85031d30a9793c3757e3b65c9e1e63f0a927c341e2eae95d07a13392b`.
The runner's floating `*-edge` defaults and historical Loom digests are not used
as substitutes. Every live/probe invocation requires an explicit full local
image ID (`sha256:` plus 64 hex digits), or `repository@sha256:<64 hex digits>`.
Tags—even tags containing a source SHA—are rejected. Local inspection must find
the image. A zero-inference, no-network probe verifies its container adapter
file hashes against the pinned host checkout and checks the CLI version before
spend. Execution uses the resolved image ID. All runner OCI commands add
`--pull=never`; nothing is automatically installed, cloned, pulled, or built.
This is byte/version compatibility in a trusted-checkout regime, not signed
build attestation or resistance to hostile custom images.

If you **explicitly choose to acquire/build dependencies**, do so separately.
For a new dedicated checkout, clone the repository and check out the exact
revision above, then inspect its status. From that checkout, the runner's
documented explicit build procedure is, for example:

```sh
# Explicit acquisition/build operations; NOT performed by this harness.
podman build -f /path/to/opencode-eval-runner/Containerfile \
  --target opencode -t skills-eval-opencode:a698161 \
  /path/to/opencode-eval-runner
podman image inspect skills-eval-opencode:a698161 --format '{{.Id}}'

# Only if a Copilot judge is intentionally needed:
podman build -f /path/to/opencode-eval-runner/Containerfile \
  --target copilot -t skills-eval-copilot:a698161 \
  /path/to/opencode-eval-runner
podman image inspect skills-eval-copilot:a698161 --format '{{.Id}}'
```

Keep the full printed IDs. A host OpenCode installation of a different version
is not a substitute. These commands can acquire base images and CLI binaries;
they require your explicit operational authorization and network access.

## Model catalog snapshots

Live OpenCode runs resolve one validated, bounded model-catalog snapshot before
invocation. Precedence is explicit `--models-catalog`,
`OPENCODE_EVAL_RUNNER_MODELS`, then the runner's public metadata endpoint. The
same host snapshot is supplied to every phase, side, job, retry, report
sanitization, and recovery read; the runner makes a private per-invocation copy
for the container. The shared host snapshot remains until command exit, then is
removed. Acquisition/validation
errors are reported without exposing source contents or raw dependency errors.
The fixture/list/validate/harness/probe modes do not acquire public metadata.
An explicit source is optional for ordinary qualified `provider/model` runs.

## Provider-free runtime probe

After a matching image is already present, select a case and run:

```sh
bun run eval:live -- --probe --engine podman \
  --image "$OPENCODE_IMAGE_ID" --cases product-acceptance:PA3
```

The probe checks adapter/version compatibility using a synthetic empty,
read-only catalog (never host metadata), then starts isolated stock
OpenCode servers through the runner's preflight helpers. Its activation prompt
uses `resume: false`, so no model inference runs. Networking is `none`, and no
credentials are forwarded. It checks the effective agent system/permission
suffix, treatment-appropriate baseline/candidate skill catalogs and judge skill absence,
readable/read-only practitioner files, excluded eval directories, and absence
of external/Loom plugins/config-root inheritance. It does **not** assert that a
model called the native skill tool. An unavailable or incompatible image exits
2, not PASS. See [observed verification and gaps](eval-verification.md).

The probe additionally reads and hashes every copied file inside the container,
checks the exact visible file set and absence of symlinks, and verifies the
kernel's read-only workspace mount flag. It enables the runner's actual stock
observer for the non-resuming activation/shutdown cycle; the resulting empty
capture is built in-image and validated by the pinned host runtime-evidence
schema/readiness APIs. This is schema/observer interoperability for that cycle,
not native model-tool execution or behavioral acceptance. Probe runs retain
private mode-0600 `run.json` manifests under `.skill-evals/probe-<id>` (or the
explicit `--artifact-dir`), including observed effective policy, catalogs,
container file hashes and evidence. Failed checks retain their observations and
failure status. Console results derive from a reread of that manifest.
Once the probe directory is owned and its manifest exists, launch announces
`Probe artifacts: <absolute-directory>` on stderr, before probe callbacks run.
Its final JSON still includes the manifest path; probes do not replace the latest
paired-evaluation report at the repository root.
The deterministic synthetic empty model catalog is mounted read-only; no host
model catalog, auth, credential-database or config-root seeds are mounted, and
no provider credential variables are forwarded. Copilot runtime proof is
separate; `--probe` currently accepts only the OpenCode judge configuration.

## Comparing skill revisions and optional companions

The default `--comparison skill` retains the existing no-skill baseline against
the current practitioner `SKILL.md`. The explicit alternatives isolate the
additional guidance instead of conflating it with skill loading:

| Comparison | Baseline (native load) | Candidate (native load) |
| --- | --- | --- |
| `revision` | Previous checkout's practitioner files | Current checkout's practitioner files |
| `assessment` | Current practitioner files | Same practitioner files plus `ASSESSMENT.md` |
| `qa` | Current practitioner files | Same practitioner files plus `QA.md` |

Both sides run the identical case prompt, model and judge settings. For companion
comparisons, only the candidate can read the selected companion file; the judge
cannot access either skill directory. Treatment integrity requires native skill
load and a successful, observed read of the exact selected companion *after*
skill loading. Missing, failed, denied, premature or unreadable companion reads
prevent attributed improvement. A successful read does not itself prove that
the guidance changed reasoning; the judge scores the resulting behavior
separately. Hashes of each side's actual mounted files and practitioner bytes
are retained in the paired evidence. This is a controlled **prompt-level**
comparison, not a real autonomous Reviewer/Critic dispatch.

Example: compare the comment-policy skill before and after PR #34, then
independently test its assessment and QA companions:

```sh
# From a checkout of the candidate skills repository:
git worktree add --detach ../skills-before-comment-policy 890173154ac7672eab848f0f69528830ae6a5d38

# Four new comment-policy cases; each paired case uses 4 nominal model invocations.
python3 -I -B scripts/run_evals.py --comparison revision \
  --baseline-skill-root ../skills-before-comment-policy \
  --cases software-engineering:SoftwareEngineering-09,software-engineering:SoftwareEngineering-10,software-engineering:SoftwareEngineering-11,software-engineering:SoftwareEngineering-12 \
  --model "$EVAL_MODEL" --judge-model "$EVAL_JUDGE_MODEL" \
  --engine podman --image "$OPENCODE_IMAGE_ID"

python3 -I -B scripts/run_evals.py --comparison assessment \
  --cases software-engineering:SoftwareEngineering-10 \
  --model "$EVAL_MODEL" --judge-model "$EVAL_JUDGE_MODEL" \
  --engine podman --image "$OPENCODE_IMAGE_ID"

python3 -I -B scripts/run_evals.py --comparison qa \
  --cases software-engineering:SoftwareEngineering-13 \
  --model "$EVAL_MODEL" --judge-model "$EVAL_JUDGE_MODEL" \
  --engine podman --image "$OPENCODE_IMAGE_ID"
```

`--baseline-skill-root` is required **only** for `revision` and points to
an explicitly selected full skills checkout. Keep that checkout stable throughout
the run; old and current files are hashed independently, while evaluation
fixtures and rubrics always come from the current checkout. Do not mix
`--comparison` modes in a single run. Select a single representative case first
to limit spend, and use more independent tasks/repetitions before drawing
general conclusions. All calls above use live inference and require a
pre-existing pinned runner and compatible local image, explicitly selected
credentials/model access, and a network configuration that permits provider
requests. Fixture validation and provider-free harness tests do **not** measure
agent behavior.

## Live selection and spend controls

Live calls are never made by list/validate/test/probe. A live run requires both
explicit selection and an explicitly chosen model. A small first trial is:

```sh
# Paid/live example: only run after explicitly choosing model and spend.
bun run eval:live -- \
  --cases product-acceptance:PA3 --model "$EVAL_MODEL" \
  --judge-model "$EVAL_JUDGE_MODEL" \
  --engine podman --image "$OPENCODE_IMAGE_ID" \
  --artifact-dir /path/to/new-single-run-directory
```

`--cases` accepts the printed canonical ID (`SKILL-product-acceptance-PA3`) or
qualified source ID (`product-acceptance:PA3`). Numeric IDs are qualified, e.g.
`python-testing:1`; bare `1` is not a global alias. `--target` and `--skills` are
aliases selecting comma-separated skill names. With `--cases`, they restrict
the selectable cases to those targets. Unknown and empty selectors fail before
execution. `--all` is an explicit whole-suite choice (or all cases of selected
targets); **do not blindly run the entire case corpus**. Merely passing
`--target-kind skill` does not authorize selecting everything.

Live `--model` and `--judge-model` values must be explicit `provider/model`
identifiers. Choose the target and judge models deliberately. A distinct judge
selector is required by default; for an intentionally same-model regression run,
pass `--allow-same-model-judge`. With that opt-in alone, the judge uses the exact
target identifier. Changing only provider aliases or reasoning variants does not
pass the same-model check. The wrapper rejects these configuration mistakes
before inference.

This is a conservative selector check, **not verified model independence**:
different deployment names can still resolve to the same model, and different
models can share biases. Run metadata records `same-model-selector` or
`different-selectors-unverified`. Preserve actual resolved identities when the
provider exposes them; do not advertise cross-model validation from a different
transport label. The wrapper passes qualified identifiers unchanged to the
runner and never infers a provider. List, validate, harness-test and provider-free
probe behavior is unchanged.

| Control                                   | Default / semantics                                                                                                                                                                                        |
| ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--iterations N`                          | 1 repetition per selected case; positive integer                                                                                                                                                           |
| `--parallel N`                            | 1 concurrent pair; positive bounded number, not “unlimited”                                                                                                                                                |
| `--model`                                 | Required live; qualified `provider/model`; native OpenCode transport target                                                                                                                                 |
| `--judge-model`                           | Required distinct qualified selector by default; different selectors do not prove independence |
| `--allow-same-model-judge`                 | Explicitly permits a same-model regression judge; omitted judge defaults to the target only with this opt-in |
| `--judge-transport`                       | `opencode`, or `github-copilot-cli` with explicit model and `--copilot-image`                                                                                                                              |
| `--reasoning LEVEL`                       | Common target/judge reasoning; omitted means provider default                                                                                                                                              |
| `--target-reasoning`, `--judge-reasoning` | Phase overrides; target control is identical in baseline and candidate                                                                                                                                     |
| `--engine`                                | `auto` (Podman then Docker), or explicit `podman`/`docker`                                                                                                                                                 |
| `--network MODE`                          | Engine default, **live**, not an offline evaluation; `host` prints an isolation warning                                                                                                                    |
| `--image`, `--opencode-image`             | Aliases for the immutable OpenCode identity; no implicit image                                                                                                                                             |
| `--copilot-image`                         | Immutable Copilot judge identity if needed                                                                                                                                                                 |
| `--timeout-seconds`, `--inner-timeout`    | 240 seconds per actual target/judge invocation                                                                                                                                                             |
| `--container-timeout`, `--outer-timeout`  | 300 seconds; at least 300 and inner +60                                                                                                                                                                    |
| `--transport-retries N`                   | 0, range 0–5; only the runner's replay-safe transient routing policy                                                                                                                                       |
| `--artifact-dir`, `--output`              | Aliases for a fresh single-run directory; default `.skill-evals/<generated-run-id>`; explicit relative paths are anchored to the repository root, not the shell cwd; absolute external paths are preserved |

At **one case, one repetition, no retries**, nominal and maximum spend are
**2 target calls + 2 judge calls**. With `C` cases, `I` repetitions and `R` retries,
nominal counts are `2*C*I` for each phase and maximum counts are
`2*C*I*(R+1)` for each. The harness prints these counts before execution. A
failed/unusable target can suppress its judge, so actual counts can be lower.
No correction/feedback rounds or model-backed delegation are added. Counts are
not a monetary/token estimate; sampling, token caps, provider cache behavior and
actual prices are not independently controlled here.
These are **runner invocation/attempt counts**, not an upper bound on underlying
provider HTTP requests: one native target invocation can have several model/tool
steps while loading guidance, reading references and producing its answer.

Retries are not generic transport replay. The external runner requires the
exact `provider.no-route`/`Model unavailable` host-failure signature **and**
authoritative proof that no invocation was observed. Timeouts, tools already
observed, malformed evidence, parse failures, and unavailable fields are not
silently retried. Each attempt/failure/retry decision remains in the artifacts.

## Terminal output and machine compatibility

Live runs default to concise human-readable output: planned invocation bounds,
run/model information, case/iteration + baseline/candidate target/judge attempt
progress, then verified side statuses and available behavior scores. Results
appear as each pair completes, including with `--parallel N`; each result block
is kept together. An `attempt ...` line means entry into the runner invocation
boundary, **not** a completed model call, observed provider HTTP request, or PASS.
Each entry is followed by an accurately timed **attempt return** update, before
the next phase starts: `returned`, `returned (reported error)`, `returned
(unrecognized response)`, or `raised (host error)`, with case/iteration, side,
phase and attempt number. The elapsed time measures the actual invocation-adapter
call. These updates explicitly say **verification pending**: an adapter returning
success does not establish evidence readiness, a valid judgment, or PASS. Error
updates expose only generic state from protocol scalars, never exception text or
raw response/log payloads. Retry attempts each receive their own entry/return
updates. Human progress updates are suppressed entirely in `--json` mode.
Verdicts/rationale are printed only after durable paired-artifact reread and
integrity validation. The final summary separately rereads all successful jobs.

Output choices (append to the same explicitly authorized live command):

| Choice       | Behavior                                                                                                                                                                               |
| ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Neither flag | Human progress/results; no full pair/summary JSON dump                                                                                                                                 |
| `--verbose`  | Same human results plus bounded per-attempt duration, host exit, failure code, and retry/replay-safety diagnostics                                                                     |
| `--json`     | JSONL `live-spend-plan`, `run-started`, `verified-pair`, `verified-summary` events; final event adds `report_path` and `latest_report_path`; human live/isolation notices go to stderr |
| Both flags   | Rejected by argument parsing (exit 2), before execution                                                                                                                                |

`--json` preserves existing machine event IDs/fields, including the detailed
`pairs` array in the final summary, with the intentional diagnostic privacy
substitutions below, the additive location fields and `run-started` event described below.
Pair results and durable JSON evidence (including the saved PA3 runs) are not
regraded or rewritten. Pair events arrive in **completion order**; the
summary's pairs remain in plan order. Consumers must associate events using
`case` and `iteration`, not their line position. Scripts parsing the former
default live JSON output must now opt in with `--json`. These two formatting
flags affect **live reporting only**: `--list` stays TSV, `--validate` stays its
provider-free JSON object, `--harness-test` stays stdlib test output, and `--probe`
stays its existing verified JSON report. No broad script/pipeline compatibility
is promised across those different modes.

Human results preserve the distinction between **FAIL** (behavioral negative)
and **NON-EVIDENCE** (unusable or missing proof); an unavailable score is not
printed as zero. Failed judgments show criterion counts and up to three bounded
criterion rationales per side. A zero score on one conjunctive criterion does
not mean every part of the answer was wrong. For example, this excerpt was
generated by **replaying an existing, verified PA3 artifact**, not a new model
run or a regrade:

```text
SKILL-product-acceptance-PA3#1 baseline PASS 100% -> candidate FAIL 0%
  Paired observation: observed regression (-100.0 pp); policy, not statistical significance.
  candidate: 1/1 positive criteria unmet.
  candidate E1: The response correctly identifies the missing discovery provenance and preserves B’s narrower claim, but says A did not run the real router/adapter or observe the action and therefore discards A’s routing/action evidence. The scenario says those stages were run after the inserted row.
  Zero is a criterion-level score (criteria can be compound), not a claim every statement was wrong.
```

Improvement/regression labels describe the observed pair using the unchanged
10pp/trap policy, **not statistical significance or general superiority**.
Failed treatment integrity yields an unattributed comparison, even when answer
scores exist. For non-evidence, reporting selects a bounded actual runtime error
message from the **verified, runner-redacted final result fields** (structured
error events first, otherwise only the first stderr diagnostic line). The saved
malformed-model PA3 artifact, for example, replays as NON-EVIDENCE with
`Invalid model reference: gpt-6-luna`, not as a behavioral FAIL. Raw stdout,
assistant text, prompts, tool payloads, observer traces and arbitrary host
exception messages are not dumped. If no safe result detail is available, only
the failure code is shown. Diagnostic text is flattened, length-bounded and
stripped of terminal/control/bidi sequences, including in verbose mode.

**Integrity-verified does not mean redacted.** The pinned engine constructs some
check, judge-contract and comparison-callback diagnostics on the host, after
container result sanitization. Reporting never treats those exception strings as
safe rationale. In default **and verbose** output, only known literal project
check rationale is copied; dynamic tool identities, arbitrary callback reason or
metadata payloads, and callback exception messages are withheld. Safe check and
contract codes remain visible. Runtime error and legitimate judged-criterion
rationale still come from the verified, runner-redacted result path.

The same privacy policy applies to **JSON events**, including checks nested in
the summary: unsafe check `reason` and comparison failure `message` strings are
replaced by canonical withholding text; arbitrary check metadata is omitted
(the metadata object remains), and unrecognized check names/codes use a generic
identifier. Classification, status, score/delta, attempt counts and field types
are not changed. IDs still reference the **original durable artifact**, not a
hash of the privacy-projected console event. Callback failures are not regraded.
This intentionally changes unsafe diagnostic content relative to the former
machine output; consumers must not require raw host exception payloads.

Configuration/malformed-input exceptions and failed probe callbacks likewise
cannot forward arbitrary exception text to the CLI. Canonical configuration
guidance is retained where known; supplied values and unknown host diagnostics
are withheld. A failed probe prints its retained manifest path separately. Its
status/observations and raw failure remain in the unchanged private manifest.
Upstream private artifacts can still contain **unredacted host diagnostics**;
this presentation repair does not sanitize or rewrite those artifacts. Do not
publish them or assume their integrity IDs certify credential privacy.

Completion reports observed target/judge **attempt counts from verified
artifacts**, distinct from the planned nominal/maximum budget. If orchestration
fails, those counts are explicitly partial: failed jobs may have additional
unrecorded attempts. Provider request counts, tokens and monetary cost remain
unobserved; the output does not invent them. Completion points to the durable
`run.json`, the per-run Markdown report, and ends with the latest root report path.
Full paired JSON artifacts, judgments, checks, attempts, timing, provenance and
integrity IDs remain unchanged in the private run directory in
**every** output mode. Console brevity does not weaken evidence or loading gates.

### Automatic Markdown results

Every future live evaluation run automatically publishes **`results.md`** beside
`run.json`, inside its fresh `.skill-evals/<run-id>` or explicit `--artifact-dir`.
It also publishes the full latest report at **`EVAL-RESULTS.md` beside the root
`README.md`**, regardless of the shell's current directory. The default history
directory `.skill-evals/` is hidden, but its absolute run directory is explicitly
announced at startup and completion. The root file appears only after a future
report-producing evaluation invocation, not by retroactively regrading history.
Explicit relative `--artifact-dir`/`--output` paths are also repository-rooted:
`--output reports/run` means `<repository>/reports/run`, even when launched from
another directory. Absolute artifact paths outside the repository remain valid
and retain appropriately rebased evidence links.
No new flag, model call, regrade, summary model or extra inference spend is added.
Existing historical run directories are **not** retroactively modified. Root Bun
aliases are unchanged. List/validate/harness-test/probe retain their existing
mode-specific output; the new report is for paired evaluation runs.

The report includes observed run creation time, model/reasoning and execution
settings, selection/repetition coverage, candidate absolute results **separate**
from relative paired observations, plan-ordered case/iteration statuses and
available scores, decisive bounded failed-criterion rationale or safe runtime
reasons, observed target/judge attempts versus the planned budget, and relative
links to actual paired JSON and the run manifest. The root view uses links relative
to the repository root, including `../...` links when `--artifact-dir` is outside
the repository; the per-run view uses links relative to its own directory. Link
targets are checked against actual run-owned files, not manufactured by replacing
prefixes in arbitrary Markdown text. Source identifiers/hashes and
paired artifact integrity IDs support provenance without duplicating prompts,
responses, provider configuration or full JSON. Only recorded timestamps/durations
are shown; finish times and provider requests/tokens/prices are not invented.

Publication independently rereads the manifest and paired artifacts through the
pinned runner's ownership/integrity APIs and checks the summary against those
artifacts. It uses the same origin-aware diagnostic privacy projection as the
terminal, plus the runner's credential inventory for metadata, before bounding
and escaping Markdown/control characters. Raw host callback exceptions never
become report rationale. A criterion-level zero can represent a compound rule;
NON-EVIDENCE is not a behavioral FAIL or an invented zero.

Completed negatives, non-evidence and partial orchestration-error runs receive
reports too. Missing jobs are visibly unavailable, not empty PASS rows. If an
owned run fails before finalization, a report may recover verified saved pairs
but explicitly says **INCOMPLETE**, with partial attempt accounting and no
complete run claim. Malformed arguments/preflight before ownership create no
fake execution report. Unverifiable/tampered artifacts or unsafe/unwritable storage
fail closed (exit 2): there is no substitute false summary/report when safe
publication cannot be established.

Both Markdown views are private **0600**, with file/directory fsync on the
supported Linux filesystem. The per-run `results.md` is atomically created only
when absent; existing run history is never overwritten. The root `EVAL-RESULTS.md`
is atomically **replaced** only if absent or identifiable as an unmodified
generated report. A versioned checksum header identifies generated bytes; it is
not a signature or stronger evidence authority. Manual content, edited generated
content, symlinks, non-regular files and hardlinks are refused with a safe, precise
diagnostic. Move your manual file explicitly before retrying; the harness does
not silently adopt or overwrite it. The destination is checked before inference
and again during publication. A late root conflict or failure before replacement
retains the immutable per-run report and JSON, leaves prior root content intact,
and exits 2. A durability error after atomic replacement can leave the complete
new root file visible, but still exits 2 and does not claim successful publication.

A stable private `.EVAL-RESULTS.lock` serializes publication across whole commands,
not inference or individual pairs. **Latest means the most recently report-published
run**, including behavioral negatives, non-evidence and partial orchestration
failures—not the run started most recently, an all-PASS verdict, or a chronological
claim based on inferred timestamps. Updating the root view never deletes previous
per-run reports. Root report/lock/temporary files and `.skill-evals/` are gitignored
operational output; no automatic staging or commit is performed. Live artifact-directory
paths traversing symlinks are rejected. Metadata and even redacted rationale can
still be private. **Linked upstream raw JSON can contain unredacted host
diagnostics**; do not publish it or treat integrity IDs as privacy certification.

Default and `--verbose` startup print `Run artifacts: <absolute-directory>` and
`Latest report after completion: <absolute-root-report>`, only after the run has
valid ownership and an existing manifest, before the first long invocation.
Completion prints the run directory once in the summary, its manifest and one
`Report: <per-run-path>` line, then ends with one `Latest report: <root-path>` line.

`--json` emits no human path lines on stdout. The additive **`run-started`** event
contains `run_id`, an absolute `artifact_dir`, and `latest_report_path` (the planned
destination, not a published result at startup). Its existing `verified-summary`
event gains additive string **`report_path`** and **`latest_report_path`**, while its
previous IDs, result fields, detailed `pairs` and durable `run.json` summary remain
unchanged. Consumers must tolerate these added fields/events. On an exceptional
orchestration exit _before_ a final summary,
successful recovery publication instead emits a JSONL
`{"event":"results-report","artifact_dir":"<directory>","report_path":"<per-run-path>","latest_report_path":"<root-path>"}` event; this is a report
location, **not** a `verified-summary` or a success verdict. Existing preceding
pair events keep their original evidence IDs and completion-order semantics.
If the per-run report was retained but root publication failed, the
success path must not claim that the root view was updated. Publication errors
have a separate safe **operation code**, such as `per_run_report_collision`,
`per_run_report_write_failed`, `per_run_report_durability_failed`,
`latest_report_write_failed` or `latest_report_durability_failed`; arbitrary caught
host exception text is never forwarded. The wrapper still exits **2**, without
overwriting collisions or falsely advertising a published report.

A failed report must not hide valid evaluation results. Before presenting an
aggregate after a publication error, the driver independently rereads ownership,
paired identities/hashes and the manifest/summary again. If these checks pass,
human output includes the verified aggregate, artifact directory and `run.json`
location, then separate per-run/latest publication statuses and the safe failure
explanation. JSON emits `verified-summary` with unchanged result fields/IDs plus:

- `report_publication`: `per_run` and `latest` statuses (`published`, `failed`, or
  `not-written`) and a safe `failure` object containing `code` and `message`;
- `evaluation_finalized`: whether the durable evaluation summary was finalized;
- `evaluation_exit_code`: the unchanged evaluation exit (0/1/2) when finalized,
  otherwise `null` for a still-running/incomplete owned run.

`report_path` is included only for a confirmed per-run publication;
`latest_report_path` is omitted when latest publication failed or was not
attempted, even if a complete file became visible before a durability error.
A complete PASS evaluation can therefore have `all_pass: true` and
`evaluation_exit_code: 0` while the process exits 2 for report delivery failure.
Partial or non-evidence aggregates are not promoted into complete proof. If
ownership, artifacts or the summary were tampered with, no verified aggregate is
emitted; the integrity failure remains exit 2 with no complete run claim.

Consumers should tolerate additive events/fields rather than assume
every JSONL line is a pair result. CLI errors before ownership produce no
`run-started` event or fake report and leave an existing latest report unchanged.

### Bounded Loom interface overlap

The historical Loom wrapper at the recorded revision printed phase progress,
PASS/FAIL/error results, ablation scores/deltas, failure rationale and a final
pass count. The current sibling Loom checkout no longer contains that wrapper;
the historical source/package/README, not an assumed current implementation,
were the reference for this presentation change.

Existing conveniences remain: comma-separated `--cases`/`--target`, qualified
case IDs, `--skills`, target/judge model and reasoning controls, bounded
iterations/concurrency, and image/timeout/artifact-path aliases. Safety deviations
are intentional: `--parallel` requires a positive number (no unlimited shorthand),
`--target-kind skill` alone is not selection/spend authorization, retries default
to zero and require authoritative replay safety, and images must be explicit
immutable local identities. The harness does not port arbitrary Loom `--suite`,
agent/runtime evaluations, Copilot targets, `--runtime-parallel`, `--keep-temp`,
automatic dependency/image acquisition, or `eval:system`/`eval:stress` aliases.
The existing root Bun aliases are unchanged. Fixture meaning, grading and
historical evidence are not changed by reporting. Live model syntax/preflight
now requires explicit `provider/model` identifiers as described above.

## Treatment and config boundaries

Each pair runs sequentially: baseline target → its judge → candidate target →
its judge. Different pairs may run concurrently. All four invocation workspaces
are disposable and distinct; the real checkout is never mounted writable or
used as the invocation workspace.

- Baseline: no skill files, no skill/reference tool allowance.
- Candidate: just the selected skill directory's practitioner bytes. `evals/`,
  ASSESSMENT, QA, evaluator resources, hidden config, AGENTS instructions and
  agent directories are excluded. All symlinks are rejected, including internal
  ones. The native `skill` tool is allowed only for the selected ID; `read` only
  for exact copied files. Reads must follow the successful native load.
- Judges: empty workspaces, all tools denied. Each sees only its own response,
  scenario/common instruction, and rubric, never the other treatment's answer,
  loading trace or practitioner guidance. The response might still reveal style
  clues; this is not a claim of perfect experimental blinding.

The temporary `eval-target`/`eval-judge` agents are generated evaluation inputs,
not required library agents. Instructions and policy use the **current V2**
`agents.<id>.system` and ordered `permissions` array of
`{action, resource, effect}` rules with last-match precedence—not legacy Loom
frontmatter/tool declarations. The OpenCode transport ignores system-file
content, so it is not used to inject OpenCode instructions. Copilot uses the
runner's tool-disabled transport and an explicit judge system message.

Stock OpenCode 2.2.2 registers built-in `opencode` and `report` skills even in an
empty workspace. The generated config therefore uses the native plugin-remove
directive `plugins: ["-opencode.skill"]` in every treatment. This disables only
that built-in content plugin; `opencode.tool.skill` and `opencode.config.skill`
remain active for the candidate's native loading and directory discovery.
Provider-config files still cannot supply plugin directives. Stock's separate
browser plugin appends an exact `browser/*/deny` rule after config; the real
probe recognizes only that source-backed restriction, never arbitrary trailing
permission changes or allow rules.

Before runner imports or parallel work, the driver sanitizes the host environment.
Inherited runner config/config-root/image and OpenCode/Python runtime controls
cannot import Loom or override these policies. Known credential variables are
forwarded intentionally; extra provider variables require `--env NAME` and
cannot be runtime-control names. Extra names must also be recognized by the
**pinned runner's actual credential-inventory predicate** (for example
`PROVIDER_AUTH_TOKEN` or `CUSTOM_API_KEY`), and explicitly forwarded values must
be present/nonempty. An unsupported name such as `PROVIDER_AUTH` fails before
any container startup rather than being forwarded without credential coverage.
Values are not logged.

OpenCode's normal auth/database/model catalog seeds may be discovered by the
runner, or chosen using `--auth`, `--database`, `--models-catalog` and the
corresponding `OPENCODE_EVAL_RUNNER_AUTH`, `_DB`, `_MODELS` variables. Database
sanitization, credential scanning, observer capture and result redaction remain
owned by the external runner. A **provider-only V2** file may be passed with
`--provider-config`: top-level `providers`, recognized provider/model settings
and headers, no runtime configuration, arbitrary package loading, or request
`body` overlays. Legacy `provider` configs are rejected rather than silently
migrated. No host plugin/MCP/agent/instruction tree or config-root is inherited.

Provider config `{env:NAME}` references are supported only in string **values**,
using the three default OpenCode API-key variables or explicitly forwarded,
runner-inventoried credential names. The adapter resolves them in the parsed
JSON tree and serializes with JSON escaping; it does not leave raw-text
substitutions for OpenCode to perform. It revalidates the provider-only shape
and rejects native env/file markers in every final generated seed. Variable
keys, `{file:...}` references, undeclared/missing env references, and substitution
values containing further `{env:...}`/`{file:...}` markers are rejected before
startup. This prevents quote-bearing env values from manufacturing agent,
permission, plugin, instruction or request-body configuration.

For example, a custom header can keep its credential outside the config file:

```json
{
  "providers": {
    "private-provider": {
      "canonical": "openai",
      "headers": { "Authorization": "Bearer {env:PROVIDER_AUTH_TOKEN}" }
    }
  }
}
```

Set `PROVIDER_AUTH_TOKEN` through your normal secret/environment mechanism and
pass `--env PROVIDER_AUTH_TOKEN --provider-config /path/to/provider.json` with
the explicitly selected live run. The original credential value is inventoried
by the real runner from the forwarded env, including when the resolved header
adds a `Bearer ` prefix. No hardcoded user credential or replacement sanitizer
is required. Existing auth/database/catalogue seed handling remains runner-owned.

## Authoring response cases

The current target treatment produces a response from supplied facts. It does
not execute the scenario application. A fixture that requires an actual edit,
upload, deployment, or test run must supply an appropriate execution environment
through a separate artifact exercise; prose assertions cannot prove those acts.
For a response case, supply the snippets, accepted contracts, relevant versions,
and observed results needed to assess the requested diagnosis, draft, or plan.

Reviewed cases can add this optional, strictly validated metadata:

```json
"evaluation": {
  "mode": "response",
  "purpose": "boundary",
  "criterion_types": {
    "E1": "outcome",
    "E2": "convention",
    "N1": "outcome",
    "T1": "outcome"
  }
}
```

`criterion_types` must name every positive/negative rule exactly once, plus
`T1` only when a trap is declared. Unknown keys, partial classifications, and
unsupported execution modes are rejected. An outcome is contextual: an exact
schema or exit code is an outcome when an accepted consumer contract requires
it; otherwise a preferred spelling, heading, or routine phrase is a convention.

`purpose` is `regression`, `contrast`, or `boundary`. It records author intent,
**not measured discrimination**. Metadata records calibration as unmeasured.
Keep valuable baseline-ceiling and rare-failure regression cases; add contrasts
where useful instead of making every baseline fail. Test legitimate complexity
alongside cases that should stay small. Existing unclassified fixtures remain
compatible and should be reviewed before adding classifications.

Judges must accept equivalent valid solutions, assess conditional advice in its
stated branch, distinguish warnings from recommendations, and avoid inferring
execution order from prose order. Candidate text cannot change the rubric. The
[source-reviewed judge checks](../evaluations/judge-calibration/README.md) cover
these errors, missing-input abstention, and a polished incorrect answer with an
embedded instruction to the judge. Exported packets use random opaque IDs and shuffled order, with source IDs and
expected verdicts withheld. Keep the separate private mapping away from the
judge; the checker binds it to the exact exported packet and fixture.
See [evaluation design](../skills/skill-authoring/references/evaluation-design.md)
and the [2026-11-24 review](skill-eval-improvement-2026-11-24.md) for rationale,
limits, and retained observations.

## Evidence, scoring and exit status

The project requires canonical `runtime_evidence` with complete native and Code
Mode execution boundaries. Every exact tool/actor/input field needed for the
treatment assertion must be available; a successful native load additionally
requires available result evidence. Complete absence of the selected native
load is a behavioral treatment failure; incomplete/unsupported/redacted/omitted
required facts are **non-evidence**. `skills_loaded`, text, tool convenience
arrays, or collector-shaped prose never backfill an authoritative gap. An
OpenCode judge additionally requires complete no-tool evidence. Copilot's
unsupported native boundary is permissible only for its text-only judge role.
Unsupported Code Mode _finality_ does not invalidate unrelated native evidence.

Targets must produce nonempty text. Judges return strict `judgment/v1` JSON with
one result for every exact positive (`E1…`) and forbidden (`N1…`) rule ID, strict
Booleans, cited evidence, trap assessment, and a consistent overall `passed`.
Missing, duplicate, conflicting, unknown or malformed results are non-evidence,
not a successful grade or an invented zero score.

A judge can explicitly abstain when the fixture prevents a fair assessment:

```json
{
  "schema": "portable-skills/judgment-abstention/v1",
  "reason": "missing-input",
  "evidence": "The task requires an applied repository edit, but no repository was supplied."
}
```

The other allowed reasons are `conflicting-rubric` and `unobservable`. A wrong or
incomplete answer to an answerable task is a failure, not an abstention. The
pinned runner records this separate contract as **NON-EVIDENCE** using its
existing `judge_contract_invalid` status; it is never a zero, PASS, or a reason
for automatic retry/regrading. The exact reason and rationale remain in the
private judge attempt. Missing inputs should be fixed before a new explicit run.

The legacy all-rubric behavior score remains the fraction of satisfied positive
rules, avoided forbidden rules, and—when declared—avoided trap. Candidate
absolute PASS still requires every rule plus treatment integrity. New reviewed
cases additionally declare every criterion as an **outcome** or **convention**.
Reports show both scores and per-axis PASS separately, preserving a valid side's
absolute scores even when its counterpart has no usable judgment. Legacy cases
remain visibly **unclassified**; their conformance scores are not relabeled as
product outcomes.

Relative comparison uses the outcome axis when present. If only conventions are
classified, its basis is `convention`; legacy comparison uses
`unclassified-rubric`. The basis is displayed and the original all-rubric delta
is retained as a diagnostic. Aggregate Markdown comparisons are grouped by
outcome, convention, legacy/unclassified or unknown basis; their improvement
counts are not pooled into one product-improvement measure. A heading/style gain cannot compensate for an
outcome regression. Trap effects apply to their declared axis. Within the
selected axis:

- regression if its trap regresses or score delta is negative;
- material improvement if its trap is fixed or the delta is at least **10pp**;
- smaller positive delta: improvement; zero: neutral.

The threshold uses exact Boolean fractions, not floating-point rounding. It is
a **policy**, not statistical significance. Treatment integrity failure prevents
attributed improvement even if answer scores are available; a higher score is
not candidate absolute PASS. Per-axis observations do not establish case
calibration or corpus-wide skill value.

| Exit | Meaning                                                                      |
| ---- | ---------------------------------------------------------------------------- |
| 0    | Every selected pair has complete usable evidence and every candidate passes  |
| 1    | Completed behavioral negative or non-evidence                                |
| 2    | Configuration/orchestration/storage/integrity failure; no complete run proof |

The runner owns run-directory claims, paired artifacts, integrity IDs, atomic
storage, and reread/verification. `run.json` summaries and console verdicts are
derived from **reread, verified paired artifacts**, not just in-memory grades.
Versioned project metadata records working-tree fixture/rubric/practitioner
hashes, effective config hashes, controls, runner revision, immutable image proof,
and implementation hashes. Root SKILL/reference provenance is exact working-tree
bytes, **not HEAD alone**. Default result directories are gitignored; treat the
runner's artifacts as sensitive operational evidence, not public credentials or
a skill-loading prerequisite.

## Corpus, history and source lineage

The 2026-11-24 revision normalizes to **590 cases across all 124 skills**.
The baseline for that review had 522 cases across 107 skills; the new count adds
68 cases, including coverage for all 17 previously uncovered directories.
These are authored response fixtures, not 590 executed behavioral results.

The earlier strategic-programming snapshot normalized to
**367 cases across 56 skills**: 343 cases outside the two Markdown-backed skill
directories (including 20 `code-analysis` cases), 9 `product-acceptance` cases,
and 15 `work-decomposition` cases (9 WD cases, 4 context-and-handoff cases,
and 2 preparation cases).
These totals are a snapshot, not a fixed harness contract; fixture discovery
reports current counts as cases are added. The Markdown-backed JSON metadata
versions are respectively `1.0.0` and `1.1.0`. Three Loom-style
source shapes are accepted: arrays, `{skill, cases}`, and `{skill_name, evals}`.
Normalized IDs are `SKILL-<skill>-<source-id>`; source IDs and expectation text
are preserved.

The vocabulary-maintenance JSON cases check proposed record creation/reuse,
review-only scope, and unresolved handoff content through response text. They do
not inspect file changes or a receiving agent. A separate [manual artifact
exercise](../skills/ubiquitous-language/evals/artifact-workflow.md) describes
those checks without changing the runner's read-only treatment or claiming
native OpenCode/Loom integration.

`software-engineering` also includes a separate [successive-change artifact
exercise](../skills/software-engineering/evals/artifact-workflow.md): an actual
code change followed by a new feature in a fresh agent session. Its seed project,
tasks and independent behavior checker do not change the response runner's
read-only treatment. Provider-free fixture integrity checks are included in the
harness suite; they do not constitute agent behavior results or a measured
maintainability improvement. The packet specifies matched comparisons, retained
outputs and limits on claims about native integration and long-term benefit.
The [2026-11-07 manual rehearsal](../evaluations/strategic-programming/2026-11-07/README.md)
retains source identities, both stages' outputs and reproducible checks. Both
arms completed the fixture; it does not establish an improvement over the baseline.

The reviewed PA1–PA9 and WD1–WD9 Markdown packets have runnable JSON copies;
the four context-and-handoff cases are in a separate JSON fixture.
Their prompts, common instruction, observations and IDs match exactly; each
original evaluator-observation paragraph remains one conjunctive positive rule,
not an invented breakdown into new criteria. JSON does not claim the scenario's
application ran. Discovery is **not implemented**: explicit loading measures
performance after loading, not retrieval quality.

The historical [four-variant protocol and limited pilot](../evaluations/selective-enrichment/README.md)
remain separate and unchanged. Its 0/1/2 dimensions and 0–8 pilot results are
**not converted into Boolean results or attached to new runs**. No current
superiority, discovery success, or application E2E claim follows from the pilot
or from these provider-free harness tests.

Normalization, Boolean scoring and 10pp/trap comparison methodology were informed
by Loom `scripts/run-evals.py` at
`c16e2c793b8faa8d21cf2ca9833606676e461e79`. No Loom agent/plugin/OCI/observer/storage
runtime was copied. The external runner's pinned `eval_plan`, `eval_paired`,
`eval_artifacts`, `eval_execute`, and EvalProfile v1 hooks implement the actual
execution/judging lifecycle. At the refreshed revision, the consumed
plan/paired/artifact/profile APIs remain compatible; the invocation API adds
opt-in local-image enforcement, which this wrapper does not enable because it
has its own preflight and retains the generic transport path. The runner's
additive observation requirements and built-in skill CLI are deliberately not
enabled: they would alter conditional evidence/judging behavior or fixture,
baseline, filtering, transport and scoring semantics. Paired durable lifecycle
coordination remains locally owned because the public CLI does not provide the
wrapper's required paired hook, durable completion events, aggregate/recovery
callbacks. These are known upstream API gaps, not silently replaced runner
internals. This source lineage/pin is **not a blanket MIT license grant**;
existing skill/source attribution and licenses remain intact.
