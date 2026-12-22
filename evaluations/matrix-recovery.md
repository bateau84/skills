# Recovering a disconnected matrix evaluation

A finished matrix report includes `matrix.tar.gz` in the report directory. It contains the case reports, results, provenance, graded answers and structured attempt diagnostics. Inspect the bundle before sharing. Model text and scenarios can contain private content. Keep the original run locally for verification.

## Inspect the plan offline

From the skills checkout, set RUN to the original single-case run directory and ROLE to the original charter file. The archive alone is insufficient. Use the same skill revision and pinned runner as the original experiment.

```bash
args=(--matrix-recover "$RUN" --matrix-role "$ROLE" --cases architectural-decision:Decision-03)
uv run --no-project python -I -B scripts/run_evals.py "${args[@]}" --matrix-plan
```

The plan verifies the finalized source and fixture and reports a ceiling on additional invocations. Live execution also checks the effective instructions, model catalog, image, and recorded configuration against fresh matrix preparation before sending any requests.

Only a single product error with WebSocket close code 1006 in an ungraded cell qualifies. A disconnected judge can receive the original completed answer after evidence and deterministic checks pass again. A disconnected target with no judge requires a new answer. A partial answer is never sent to the judge. Other gaps remain ungraded.

## Explicitly request new observations

A disconnect can occur after the provider accepted work. Repeating a call can incur another charge. No automatic retries are enabled. Use the original invocation settings and a fresh output directory.

```bash
uv run --no-project python -I -B scripts/run_evals.py "${args[@]}" \
  --engine podman --image "$IMAGE" --models-catalog "$CATALOG" \
  --model "$TARGET_MODEL" --reasoning low \
  --judge-model "$JUDGE_MODEL" --judge-reasoning medium \
  --artifact-dir "$RUN-recovery"
```

The command writes a separate report and prints the path to `$RUN-recovery.tar.gz`. Only the Markdown report and recovery observations go into that archive. Raw invocation artifacts remain private in the output directory. Exit status 1 can mean an evaluated response failed a criterion or a verdict remains unavailable. Inspect the report.

Recovered observations carry source references and new evidence IDs. They never complete an original matched block or change its verdicts. Run a fresh, complete comparison to measure a revised skill or charter.
