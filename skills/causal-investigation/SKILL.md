---
name: causal-investigation
description: "Investigate why a specific outcome occurred. Use for root-cause analysis of regressions, intermittent failures, anomalous measurements, CI incidents, or unexpected agent behavior. Use code-analysis to explain an implementation and performance for measurement of a latency or throughput problem."
---

# Causal investigation

Start with an observable difference. What happened, what did someone expect, and under which conditions? Establish the source of that expectation. A failing test, a user report, and a production trace can refer to different events. Identify the particular event the explanation must account for.

## Find an observation that separates explanations

- Pick a comparable success or prior state when available. Record the revision, input, configuration, state, or timing differences that could affect the outcome. Reuse the supplied evidence first.
- State plausible mechanisms that fit the facts. For each serious alternative, predict an observation that would differ if it were true. Choose an accessible check on which those predictions disagree. A direct observation can settle a simple case without a hypothesis table.
- Follow the affected input or state across the relevant boundaries. Locate the first divergence you can establish and explain how it produces the reported symptom. Where several conditions interact, retain each one's contribution. A restart can restore service while leaving several causes plausible.
- Prefer a comparison from existing records when it distinguishes the alternatives. For an authorized experiment, preserve a comparable control and vary the suspected factor. If multiple factors changed together, isolate them or limit the conclusion. For intermittent effects, compare occurrences and observation opportunities under stated conditions. A single quiet rerun carries little information about a rare failure.
- When reducing a failing case, define the signature that identifies this particular failure. A different exception or a broken test setup is inconclusive. A reduced input establishes a trigger at that granularity. To locate a defect, trace where the system processes the trigger incorrectly.

Update or discard a hypothesis when its prediction fails **and the check could have detected the predicted event**. If no candidate explains the observations, revise the set. Stop when the mechanism accounts for the scoped outcome with evidence that distinguishes it from credible alternatives, or when a named missing observation blocks further progress within the assignment.

## Write a diagnosis someone else can check

1. **Finding and scope.** Give the conclusion in plain language. Use *confirmed* when a discriminating observation establishes the mechanism for the stated case, *probable* when evidence favors it but a material alternative survives, and *unresolved* when the evidence cannot distinguish the causes. Calibrate each context separately when the same symptom occurs in a fixture and in production.
2. **Mechanism and evidence.** Connect the trigger, relevant state or decision, and consequence. For a contested step, pair each prediction with the observed result, conditions, and a retrievable locator such as a trace event, test record, or source symbol at a revision. Say which evidence came from a supplied record, inspection, or a check performed during this investigation.
3. **Remaining work.** If the finding is established, identify where correction belongs when supported and the narrow check that would catch recurrence. Derive the expected outcome of that check from the accepted behavior. Several fixes may satisfy it. If uncertainty matters, identify the surviving alternative and the specific observation that would change the diagnosis. Distinguish recovery already observed from proposed correction or verification.

For a simple diagnosis, these can be three sentences. If a case turns on several comparisons, a table with *comparison, prediction, observation, evidence* makes the reasoning easier to follow. Include each material result once.

**Illustrative handoff using fictional records.** The local export fixture at revision `r8` drops the final partial page. This is confirmed for the fixture. With five queued rows and a page size of two, trace `export-17/page-3` records one row fetched and zero rows written. The `exportPages` loop exits on a short page before calling the writer. An exhausted source would instead have returned zero rows. With four queued rows, trace `export-18/summary` records four writes. The exporter owns the correction. A regression check should assert that the fifth row reaches the destination. The customer report contains only a row count, so its cause remains unresolved until a fetch/write trace distinguishes early exit from a short source.

## Research behind the method

- In a study of twenty developers on three small API-related debugging tasks, access to plausible hypotheses helped participants find fixes. This supports teaching explanations with testable consequences. The study did not evaluate investigative agents. [Alaboudi and LaToza, 2020](https://doi.org/10.1109/VLHCC50065.2020.9127273)
- Delta debugging isolates failure-inducing differences under a defined test. The resulting minimality depends on the input units and test outcome. Controlled comparisons of intermediate states can then trace how relevant differences propagate. [Zeller and Hildebrandt, 2002](https://www.st.cs.uni-saarland.de/publications/details/zeller-tse-2002/) · [Zeller, 2002](https://www.st.cs.uni-saarland.de/publications/files/zeller-fse-2002.pdf)
- A survey of developers and users across three open-source projects found that developers valued reproduction details, traces, and test cases that reporters often found difficult to supply. This informs the handoff above. The report format is a practical adaptation. [Bettenburg et al., 2008](https://www.st.cs.uni-saarland.de/publications/details/bettenburg-tr-2008/)
