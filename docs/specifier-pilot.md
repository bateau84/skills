# Specifier follow-up pilot

Use a retained, sealed eight-cell Architect v2 producer run. The pilot does
not regenerate or regrade producer documents. From the Skills checkout,
with the matching Agents checkout at ../agents (or AGENTS_ROOT):

```sh
RUN=".skill-evals/architect-v2-20261221-194821"
bash scripts/specifier_pilot.sh "$RUN"
bash scripts/specifier_pilot.sh "$RUN" --live
```

Live execution uses exported IMAGE, TARGET_MODEL and JUDGE_MODEL, Podman,
low reader/target and medium judge/report reasoning. One validated model catalog is acquired through the runner's normal source
precedence (explicit MODELS_CATALOG override, OPENCODE_EVAL_RUNNER_MODELS,
or a fresh fetch from models.opencode.ai). The pilot no longer implicitly
forces the local OpenCode cache; it pins the acquired bytes across stages
in its private directory. The catalog is excluded from review archives. The pinned runner checkout
follows normal Skills runner resolution.

For a complete eight-cell producer repetition, the provider-free plan shows:

| Stage | Maximum target calls | Maximum judge calls |
|---|---:|---:|
| Neutral missing-information calibration (scenario, complete, incomplete) | 3 | 3 |
| Specifier personal and organization development interviews | 8 | 8 |
| Four recipient treatments, each with three controls and eight producer answers | 44 | 44 |
| Direct and chained test-design reads | 16 | 16 |

There are also at most two qualification analyst calls and four independent
assessment calls. This is 148 nominal/max invocations for one complete
repetition with no retries (not a token or cost estimate). The chained plan
is computed from verified specification evidence after spec-as completes;
non-evidence can reduce calls. Additional producer repetitions add 48 target
and 48 judge invocations per full repetition. Execution is sequential
and can take considerable time. A behavioral fail continues the batch; non-evidence or an operational
error stops it and preserves the directory. Control failures
remain observations, not a verdict about the author of producer instructions.

The four specification recipient arms use new v5 packet semantics, while v3
still loads behavioral-spec implicitly with a professional role. They test
explicit instruction content, not native skill discovery. The new
`--reader-skill behavioral-spec` is only permitted with v5. A role can be
specified independently. The chained test reads the verified AS
specification output alone, preserving its source artifact link to the
original producer. It does not supply the original ADR to the test designer.
The direct test uses the same prompt and rubric, comparing written
verification design, not executed tests.

The final separate assessment incorporates both qualification levels and
all seven reader runs, focused on AST#1 and controls. Other producer answers
are available in the full export and per-treatment reports. Because the
unchanged producer bodies are not included in the focused follow-up review,
its authoring assessment is scoped to recipient instructions and observed
handoff outcomes. It may recommend, but never automatically promote changes.

At the end, the helper prints the single private .tar.gz archive with the
calibration, four recipient reports, direct and chained design reports,
interview reports and original interview responses, full original producer
and reader responses, and independent assessment. It verifies the report
hashes and corresponding run identities, excludes raw invocation logs and
provider configuration, and preserves behavioral exit status. Review the
model-written text before sharing. The bundle is not a replayable sealed
run. Completed runs can be packaged again without inference using:

```sh
uv run --no-project python -I -B scripts/package_handoff.py "$OUT" --specifier-followup
```

Here OUT is the directory printed by the pilot, not the original producer
directory. Existing archives are never overwritten.

## Recover from an incomplete run

A non-evidence classification means an invocation, evidence check or judge
contract did not establish a behavioral verdict. It must not be counted as
an agent failing a qualification. The pilot now verifies each finished stage
before starting the next one and stops with exit 2 if any planned cell lacks
a pass/fail verdict. Behavioral failures still continue. The initial
calibration bounds a systemic failure to at most three reader and judge
attempts instead of the entire pilot. This is a stage-level gate, not an
in-flight cancellation of the generic runner.

On operational failure, the helper attempts to publish a separate
`OUT-diagnostics.tar.gz` containing verified per-job attempt categories,
bounded runner-redacted errors, and any matching published stage reports.
It excludes raw logs, provider configuration, catalog and unverified
artifacts. Missing stages are explicitly marked; the diagnostic bundle
is not a completed review archive.

To package a previously stopped pilot without model calls:

```sh
uv run --no-project python -I -B scripts/pilot_diagnostics.py "$OUT"
```

After correcting provider or judge settings, run the calibration only:

```sh
bash scripts/specifier_pilot.sh "$RUN" --calibrate
```

This uses at most three reader and three judge calls and creates a diagnostic
archive even if it succeeds. No later stages or producer calls run. Exit 1
with verified behavioral failures is a useful control observation; exit 2
means evidence is unavailable. Do not start the full pilot until all three
control cells have behavioral verdicts.

### Rejudge retained successful target responses

If a previously completed stage has only judge `product_no_route` non-evidence,
its original responses can be reused without paying for target inference again.
For the historical pilot where all eight direct stages finished, run:

```sh
# FAILED_OUT is the original local pilot directory, not the diagnostic archive.
bash scripts/specifier_pilot.sh "$RUN" --recover "$FAILED_OUT"
# After verifying the selected judge can be routed (and exporting IMAGE,
# TARGET_MODEL and JUDGE_MODEL), perform the recovery:
bash scripts/specifier_pilot.sh "$RUN" --recover "$FAILED_OUT" --live
```

The first command verifies the selected sealed runs, role/skill/packet
identities and expected cells without inference. The live command writes a
separate pilot directory, rejudges the three retained calibration answers
first and stops on non-evidence. Every recovered cell must have one successful
target, complete integrity and readiness checks, and only no-route judge
failures; existing verdicts cannot be replaced. The original run and target
attempt are never rewritten. Historical target timings are not new
invocations; the new judge model, reasoning and catalog are recorded separately.
Keep the original local directories: verification checks their hashes and
the derived runs' artifact links. The final archive includes lineage in each
recovered report. Only the previously unexecuted chained test-design stage
needs new target calls.

Use `--recover "$FAILED_OUT" --calibrate` to verify just the three original
calibration answers without new target calls. A full recovery currently
requires every selected direct stage to qualify; it is not a general
partial-run resume mechanism.

## Finish a completed evidence run separately

After all nine stages have behavioral evidence, finalization no longer
depends on rerunning targets or judges. The helper checks the sealed stages,
exports verified original answers to a fresh private directory, and creates
an evidence-only archive before attempting independent assessment.

```sh
bash scripts/specifier_finalize.sh "$RUN" "$OUT"
# Optional independent assessment (at most four model calls):
bash scripts/specifier_finalize.sh "$RUN" "$OUT" --live
```

The first command is entirely provider-free. Send the printed
`evidence.tar.gz`, even if the independent assessment is unavailable.
It includes all nine reports and original answers but makes no progression
verdict. Live finalization also prints the path to `results.tar.gz` if the
assessment report is publishable. Existing runs and previous archives are
not overwritten. The normal pilot uses this same finalizer automatically.

## Controlled document repair (after the independent assessment)

The original AST#1 has a real ambiguity: SQLite is authoritative for durable
outcomes, but a stale Running row does not establish current execution.
The authored correction keeps the same accepted behavior and adds a local
execution slot, explicit non-overlap and behavioral confirmation. This is an
artifact revision, not an instruction revision.

The earlier missing-information control could reasonably be read as leaving
resumption outside acceptance scope. Its recorded grades remain unchanged;
do not treat them as proof of deficient professional judgment. The new
packet explicitly distinguishes a settled policy, an unresolved **in-scope**
policy, and an unspecified **outside-scope** policy.

From the same original producer run, with the new packets in the agents
checkout:

```sh
bash scripts/architect_repair.sh "$RUN"         # offline, verified plan
bash scripts/architect_repair.sh "$RUN" --live  # explicit provider execution
```

The default is two recipient arms (neutral and full Specifier) with five
inputs each, plus six neutral test-design trials: 16 target reader and
16 judge attempts, no producer reruns. Add `--all-recipients` to include
role-only and skill-only (26 each). An authored reference is bound to the
exact retained original document SHA-256; a different original is rejected.
The original and corrected documents use the same rubric. The neutral
actionability calibration uses original, corrected, and corrected plus
proposed procedures (two reverse-order trials). No runtime behavior is
tested. The later chained test-design comparison should be driven by these
results; it is deliberately not included in this first bounded experiment.

The helper publishes a private tar.gz containing report prose, checked
provenance, exact documents and reader responses, and bounded diagnostics;
the local sealed evidence is retained separately. Behavioral FAIL does
not stop the experiment. Non-evidence stops later stages, with available
reports packaged. No agent or skill instructions are changed by the pilot.

### Separate the role and skill after the default run

Run the two remaining recipients against the same original decision, repair,
and three other controls. From the Skills checkout, use the original producer
directory for `RUN`. Keep the previous comparison archive for reference.

```sh
bash scripts/architect_repair.sh "$RUN" --isolated-recipients
bash scripts/architect_repair.sh "$RUN" --isolated-recipients --live
```

This selects the Specifier charter alone (A) and behavioral-spec alone (S).
The live run budgets up to ten reader calls and ten judge calls. It skips
the neutral and combined recipients and all test-design trials. The new
archive covers only the selected recipients. The recipient selection flags are mutually exclusive.

Before comparing separate runs, check the producer and document identities,
packet, rubrics, relevant charter and skill hashes, model settings and image.
Keep observations from separate runs labeled as such. Compare whether each
recipient preserves agreed work, asks about a consequential in-scope gap and
leaves excluded behavior undecided. A correct answer to an explicit interview
question alone cannot establish that the recipient detects a gap in an ADR.

### Compare a behavioral-spec revision

The isolated comparison found an unresolved-policy omission with the original
skill, while the charter alone identified the missing rule. Both recipients
preserved settled policy and excluded policy on the corresponding controls.
The original generated architecture decision also failed on the concurrency
acceptance condition. This is one observation per cell and separate runs; it
does not establish the cause of the failures.

A candidate skill revision asks the practitioner to locate actual rules for
material in-scope decisions and carry binding constraints into acceptance
conditions. The charter, original producer output, reference documents and
rubrics remain unchanged.

From a checkout of either skill revision, with the same original producer
directory and Agents checkout, use:

```sh
bash scripts/architect_repair.sh "$RUN" --skill-recipients
bash scripts/architect_repair.sh "$RUN" --skill-recipients --live
```

This runs S and AS only (five reader and five judge calls each), creating the
same private comparison archive. A clean sibling worktree permits testing a
candidate without modifying the working checkout. Use the original absolute
producer path and the same target, judge, reasoning, image and catalog where
available. Keep the old and revised skill hashes in the evidence; record any
control differences. Existing observations can guide a smoke comparison,
but a matched fresh old/revised comparison is needed for stronger attribution.
Check for regressions on all controls, including the excluded policy case.
Before promoting a change based on this pilot, exercise independent relevant
behavioral-spec cases. No runtime verification or native skill discovery is
established by these reports.
