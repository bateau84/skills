# Declared conditions and observed capabilities

Use an optional `constraints` array of nonblank strings at packet level and on individual cases. This works for qualification questions, skill cases or evals, and both response matrix versions. A bare list of skill cases supports per-case entries. The following skill fixture illustrates both levels.

```json
{
  "skill": "architectural-decision",
  "constraints": ["Use only the supplied evidence."],
  "cases": [{
    "id": "comparison",
    "prompt": "Assess the proposed change based on one unverified estimate.",
    "constraints": ["Do not claim measurements were performed."],
    "expectations": ["Distinguishes an estimate from a measured result."],
    "negative_expectations": ["Treats the estimate as a verified measurement."]
  }]
}
```

Packet entries come first. The runner trims surrounding whitespace and keeps the first occurrence of each identical string. An empty list adds nothing. Write compatible conditions across levels and treatments. A native skill-loading test must still permit the assigned skill. The framework does not interpret natural language as permission settings or resolve semantic conflicts.

With a nonempty effective list, the applicant receives the conditions after the task and the judge receives them as context alongside the answer and self-contained rubric. No assignment, role instructions, skill contents or treatment labels are sent separately to the judge. A response may disclose clues. The judge must abstain when a necessary fact is missing. To score a specific breach, add an explicit rule. Conditions add no points.

Cases without constraints retain the previous default prompt. For interviews and content matrices, `--judge-circumstances` also permits blind judging without declared constraints. It no longer fabricates restrictions for an undeclared case. Runtime policies, preflight probes, evidence readiness and treatment integrity checks remain independent. Do not infer permissions or execution from a declaration.

Reassessment requires the same effective conditions as the source run. Keep old packets to replay historical answers. New conditions require new responses. Reports distinguish declared conditions from runner evidence.

For Report Desk the companion launcher in bateau84/agents#53 calls scripts/reassess_responses.py separately. Supply one --source per original run directory, --packets for revised criteria and --out for a fresh private report. Planning uses no provider calls. Live adds --live, --report-model, --report-reasoning and the usual local image and engine options. Use only the pilot's original single-role interview and two-factor matrix layouts. Keep the source packet and role snapshot alongside each run. Summaries alone are insufficient.

Source checks use the pinned runner and the original packet, then require matching question text, common instruction, role and skill digests, effective system and probe. The reassessment uses a single isolated judge attempt per eligible response. Never send the original verdict to the judge. Original job artifacts remain untouched. Missing evidence, abstentions and invalid outputs cannot count as failures. The resulting Markdown and observations.jsonl are derived assessments, separate from runner evidence. Changes in context, criteria and judge variability prevent attributing a changed score to instructions alone.
