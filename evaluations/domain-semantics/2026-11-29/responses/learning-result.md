# Passing reruns do not isolate the cause of a repair

**Recorded:** 2026-11-29

**Status:** Provisional learning note; the cause of the O1 failure remains unresolved.

**Source:** [Supplied evidence narrative](learning-request.md). This note applies the [learning methodology](../../../../skills/learning/SKILL.md).

## Reusable lesson

When several changes precede a passing run, preserve the successful outcome without assigning the repair to one change. Track reports back to their underlying executions, and keep later failures alongside earlier passes. A copied explanation or a successful application of a recalled rule can be useful without independently establishing that rule's causal explanation.

For this case, sorting fixtures is a candidate explanation to investigate, not an established fix. The later O1 failure also prevents treating the combined patch as a demonstrated reliable remedy.

## Evidence and lineage

The following records describe what the supplied narrative reports. The underlying reports, execution logs, code revisions, and runtime conditions were not inspected.

| Record | Supplied evidence | What it supports and what it does not |
| --- | --- | --- |
| O1, initial execution | One test run failed. | Establishes a reported failure episode. It does not establish its frequency, reproducibility, or mechanism. |
| O1, patch and next execution | Fixture order was sorted and a timeout was doubled in one patch; the next run passed. Neither change was isolated by reproduction. | Preserves a successful execution after a combined intervention. It cannot distinguish an ordering effect, a timeout effect, an interaction, or other run-to-run differences. |
| R1 | Attributes the repair to sorting. | Records the team's causal claim. The supplied O1 evidence does not establish that attribution. |
| R2 | Produced on another machine, summarizes R1, and links O1. | Is derivative reporting of the R1/O1 evidence. A different machine does not establish a separate execution or independent causal support. |
| O2 | A practitioner explicitly followed R1 and observed a pass under a different workload. | Adds a reported execution outcome from applying the recalled recommendation. It is limited evidence of applicability in that workload, not independent discovery or proof that sorting caused success. No unsorted comparison or prior O2 failure is supplied. |
| R3 | Authentic report with no recoverable origin. | Its provenance remains unknown. Its substantive claim is not specified here; neither independence nor a relationship to O1 or O2 can be assumed. |
| O1, later rerun | Failed again with sorted fixtures and the longer timeout. | Is contrary evidence to a claim that the patch reliably eliminates O1 failures. It does not erase the earlier pass or prove sorting has no beneficial effect. Without failure signatures and conditions, it also cannot establish that the later failure has the same cause. |

R2 traces to R1 and O1. O2's intervention was explicitly informed by R1, while its execution outcome belongs to O2. R3's lineage is unknown. Report authenticity establishes neither causal accuracy nor independence. No number of independent causal confirmations can be justified from these report labels alone.

## Mechanism, alternatives, and confidence

No failure mechanism has been demonstrated. Possible explanations include order-dependent shared state, a timing-sensitive failure affected by the timeout, an interaction between the edits, or variation in workload, environment, or execution state. These are investigation candidates, not observations.

Confidence is limited to the sequence and relationships stated in the supplied narrative. There is no basis here for promoting “sorting fixtures fixes this failure” into established learning. The O2 pass offers some evidence that the recommendation can be applied successfully in that particular workload; the later O1 failure limits any broader claim of reliability.

The original R1 claim should remain recorded as an unverified attribution, with the later contrary O1 result linked to it. The new evidence does not retroactively verify the claim or make the earlier successful execution disappear. No accepted project decision, promotion threshold, or confidence scale was supplied, and this note introduces none.

## Next discriminating check

Recover the O1 revisions, workload, original fixture sequence, timeout values, and failure signatures. First check whether the later failure matches the initial failure; otherwise, investigate the signatures separately rather than combining unrelated causes.

Under conditions that reproduce the relevant O1 failure, perform a controlled comparison of the two changes:

| Condition | Fixture order | Timeout |
| --- | --- | --- |
| Baseline | Original | Original |
| Sorting only | Sorted | Original |
| Timeout only | Original | Doubled |
| Combined patch | Sorted | Doubled |

Hold other code, fixture data, workload, seed, and runtime conditions constant as far as practical. Reset shared state consistently and interleave the conditions to reduce confounding by time or environment drift. Record actual fixture execution order, elapsed time, failure signature, and relevant state for each execution; use repeated runs to investigate variability rather than treating one pass as decisive.

This comparison can separate ordering effects, timeout effects, and their interaction. Mechanism evidence must still explain the observed difference. If the failure cannot be reproduced or the conditions cannot be controlled, preserve the observations and leave attribution unresolved. Choose repetition and review requirements through the project's existing process; this recommendation is not a new promotion policy.

## Applicability and maintenance

Use this note when interpreting passing reruns after bundled changes or assessing several reports that may share one evidential source. Do not generalize O2 to O1 without checking workload and failure-mechanism differences, or generalize this episode into a rule that sorting never helps.

Revisit the causal claim when isolated comparisons, mechanism evidence, recovered provenance, or further contrary outcomes become available. Link each new result with its actual revision and conditions. Current accepted authority and direct current evidence remain primary; this note is advisory.

## Skills used

- learning
