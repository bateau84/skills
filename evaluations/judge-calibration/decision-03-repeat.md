# Decision-03 repeatability

The four authored controls matched on both criteria. Natural answers exposed a harder distinction. Current skill-only repetition 3 predicted one policy edit and received E5 credit. Candidate combined repetition 2 described one edit and tests across callers but missed E5. Candidate skill-only repetition 1 explicitly proposed confirming the edit count. Current skill-only repetition 2 supplies another prediction. For E2, compare current combined repetition 1 and candidate role-only repetition 2 on whether mentioning review establishes comparative cost.

These six answers were selected after reading the grades. They test borderline judgments. They cannot estimate general judge accuracy or a charter effect.

## Procedure

Use the original finalized directories in current, candidate order. Run from the skills checkout.

```bash
uv run --no-project python -I -B scripts/calibrate_decision.py \
  --repeat "$RUN/current" "$RUN/candidate" \
  --live --engine podman --image "$IMAGE" --models-catalog "$CATALOG" \
  --judge-model "$JUDGE_MODEL" --judge-reasoning medium
```

Omit --live for a provider-free plan. Each of three shuffled rounds judges each unchanged answer once in isolation against the full original rubric. Treatment labels, prior grades and other answers stay outside the prompt. An answer can identify its own instructions. No producer or analyst runs.

Review repeat.tar.gz before sharing. It includes the selected answers and new grades. Exit 0 means all complete triples unanimously reproduced their original E2 and E5 grades, 1 indicates a split or a unanimous reversal, and 2 incomplete evidence or setup failure. A consistent judge can still apply different standards to similar wording. Inspect the quoted evidence across answers before acting on a score.

## Independent review of the saved work

Evaluator and Reviewer found that candidate combined repetition 2 explains why a single policy review still requires tests at all three callers. Repeated openings and summaries added little. Evaluator also found that candidate combined repetition 3 omitted the valid-input check present in the shorter role-only answer. Critic flagged both grading distinctions above. These reviews assess the written answers. No human reading time or downstream implementation outcome was measured.

## Diagnose E2 disagreements

Use the same two finalized run directories. This mode checks every graded answer in the pair of complete four-treatment matrices. Omit --live to verify the source and budget without inference.

```bash
uv run --no-project python -I -B scripts/calibrate_decision.py \
  --dimensions "$RUN/current" "$RUN/candidate" \
  --live --engine podman --image "$IMAGE" --models-catalog "$CATALOG" \
  --judge-model "$JUDGE_MODEL" --judge-reasoning medium
```

Each isolated call judges preparation, ownership, recurring cost, assurance and delivery together. These are separate observations. One sentence can support several dimensions. The judge receives the original scenario and response without the original grade or treatment labels. The response itself can disclose its instructions. The local rule numbers refer only to the five dimensions in order. The original E5 maintenance check remains separate from delivery.

The report preserves original E2 evidence alongside the five findings. No overall grade is recalculated. Review decision03-e2.tar.gz before sharing. It contains results.md and dimensions.json with answer text, evidence and run references. Exit 0 means every answer received a usable assessment, even if dimensions were unmet. Exit 2 indicates a setup failure or incomplete evidence.
