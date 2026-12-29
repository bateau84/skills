---
name: evidence-composition
description: "Join evidence across tools and sources. Use when combining MCP or Code Mode results, mapping OKF, Elyx and code-intel paths across roots, resolving ambiguous symbols, interpreting partial or empty graph queries, or sharing lookups across branches. Use code-analysis for tracing code itself and causal-investigation for diagnosing why a failure occurred."
---

# Compose evidence across sources

Start with the decision and the smallest relationship needed to support it. A document can declare an implementation, an index can locate it, and a runtime can show it executed. Keep each claim attached to the evidence that actually establishes it. Stop when one source answers the question.

## Establish identity before joining

1. Inspect the actual input and result contracts. Establish each source's workspace, root, revision or snapshot, local changes and freshness where relevant. Two clean indexes may describe different worktrees. If revisions differ, establish the explicit mapping or keep the results separate.
2. Keep the original locator. Resolve relative paths against the producer's documented root. Check absolute paths for containment by path component in the verified checkout, accounting for symlinks where relevant. Compare canonical repository-relative paths within that checkout. Supply the form the receiving tool expects. Never repair a mismatch by matching a suffix, stripping an assumed prefix or guessing a root.
3. Match the intended entity using file, symbol and relevant kind, signature or enclosing scope. Preserve addresses, fragments, occurrence paths, contexts and coordinate conventions. A supplied file may provide caller context without filtering definitions. Inspect the actual candidates. Accept a unique match only within sufficient coverage. Keep competing candidates unresolved until a discriminating check separates them.

## Interpret the result for this relationship

| Observation | What it supports |
| --- | --- |
| A matching edge | The specific relation the source reports. Verify its destination before promoting a declaration to a resolved link. |
| Complete, supported query with no hits | Absence within the stated revision, filters, direction, keys and scope only. |
| Partial, capped, stale or unresolved | Retain usable observations with their limits. Missing matches remain unknown. |
| Unsupported relationship | Consult a source that covers it, even if the call succeeded or returned other kinds of matches. |
| Failed call | No answer from that call. Correct the input or use an independent source. |

Before interpreting an empty result, establish that the exact source is indexed. Check coverage for the requested relation separately from scan completion. A reverse lookup can share the same omission as the forward query. For a consequential link, reopen the destination and check its meaning against the source. A missing static call path does not rule out rendering through routing or callbacks. Check decisive edges in source. Use runtime evidence for execution claims. Do not attribute a gap to an unresolved reason elsewhere in the project.

## Share work without losing branches

Within a stable read, reuse readiness checks and identical lookups. Include provider, workspace, revision or index generation, operation and all meaningful inputs in the reuse decision. Two calls with the same visible summary may differ in hidden options. Preserve deliberate controls. Invalidate affected results after edits, reindexing or a changed context. Recheck when stability matters and no snapshot is available.

Keep every occurrence and its local values even when several point to one definition. If one branch fails, retry only the affected work and revisit dependent conclusions. Withhold any decision that requires the missing branch. The same method works with files and sequential calls.

For a handoff, keep the accepted source and revision, required changes, unaffected controls and evidence obligations together. Reconcile any narrower summary against that source before judging scope. Distinguish a demonstrated result from continuing regression coverage.

Report the answer, the decisive links, their scope and any gap that changes the decision. Name the smallest observation that would resolve it. A compact [worked example](references/nested-roots.md) shows the distinction between a symbol match and a route.

For review use [ASSESSMENT.md](ASSESSMENT.md). For counterexamples use [QA.md](QA.md).
