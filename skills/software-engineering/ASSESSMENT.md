# Software Engineering — Reviewer Assessment

Review methodology for implementation work produced with `software-engineering`, usable by any agent performing assessment. Review against agreed behavior, the actual diff, and observed evidence. Do not demand abstractions, telemetry, compatibility, or cleanup that the task does not need.

Assess completion against the outcome-specific criteria and shared quality obligations allocated to the claimed boundary. A checked task list cannot excuse a known accepted-behavior violation, and missing proof allocated to the assignment prevents its DONE. Independent review allocated downstream remains mandatory at the parent boundary but need not block a completed implementation handoff. Check that this allocation comes from accepted authority, not an executor moving a failed check to a follow-up. Optional polish does not keep sufficiently evidenced work open. Distinguish a legitimate new counterexample from an unchanged preference before reopening review.

## Review criteria

1. **Defining behavior is correct.** Reconstruct the smallest set of observable outcomes, failures, edge cases, and compatibility obligations that make the change correct, then verify the implementation and tests cover them.
2. **The solution is proportionate.** Flag speculative abstractions, future scaffolding, unused extension points, duplicate compatibility paths, feature flags without an accepted need, or broad refactors unrelated to the accepted change. Also examine added copies of shared rules, caller coordination, and workarounds: a smaller diff can leave greater complexity. Tie maintainability findings to concrete consequences; distinguish a focused in-scope remedy from a broader decision needing its owner. Preference for more refactoring is advisory.
3. **Modules are deep enough.** Judge the full caller contract, not only function signatures or file boundaries. Required ordering, lifecycle/state knowledge, invariants, recovery rules, configuration, and repeated orchestration are interface complexity too. Flag seams where callers reconstruct the same protocol or state machine, as well as needless forwarding layers, wrapper chains, or one behavior scattered across files without a real boundary. Prefer outcome-oriented boundaries when the module can own the coordination without inventing speculative abstraction.
4. **Replacement actually replaces.** When a new path supersedes an old one, verify obsolete implementation was removed or that a concrete remaining consumer, migration, or compatibility obligation justifies keeping it.
5. **Failures remain failures.** Meaningful errors must be surfaced with useful context and must not be silently converted into success, duplicate, fallback, or partial-success states contrary to accepted behavior.
6. **Operational visibility is proportional.** Runtime boundaries, important state transitions, external calls, retries, and failure paths should be diagnosable when operators depend on them. Pure local logic should not be penalized for lacking logs, metrics, or traces.
7. **Green means real behavior.** Tests must exercise the behavior they claim to prove, cover the defining case and material failure/edge paths, and not become green by bypassing the unit under test, hand-injecting its expected output, skipping the hard case, or weakening the assertion. Tests used as correctness evidence must discriminate the accepted outcome from materially plausible wrong outcomes at the same semantic boundary. Test oracles must be independent enough to expose defects in the implementation path: expected results must not come from the implementation under test, traverse the same decision path as the actual result, or be computed by equivalent logic that could reproduce the same defect.
8. **The diff is coherent.** Flag unrelated edits, stale comments, dead code, generated-output mistakes, accidental compatibility layers, or mixed concerns that make the change harder to understand or revert.
9. **Delivery artifacts match the work.** When commits or a PR are part of the task, verify the dedicated Git/PR skill was used and that the artifact accurately explains the change and observed verification rather than overstating proof. For substantive documentation changes, apply `technical-communication`: lasting behavior and limitations remain accurate, work progress uses its operational home, and removal of an annotation neither loses required work nor implies implemented conformance.
10. **Preparation earns its cost.** When a refactor is proposed, check the observed difficulty, direct alternative, total preparation/review/verification/migration cost, and claimed simplification across callers. Distinguish current benefit from assumptions about future work. Verify that preparation preserves accepted observable behavior and stops at its enabling purpose. Direct implementation and justified deferral remain valid; recording deferred required work does not complete it.

11. **Comments are hypotheses, not guarantees.** For comments justifying delays, retries, fallbacks, skipped checks, or incomplete paths, inspect the original constraint, actual behavior, and any accepted obligation. Challenge copied workaround patterns and comment-only completion claims, including TODOs, without treating the presence of a comment as a defect. Removing prose is not a substitute for a root-cause fix. Preserve useful API, invariant, legal, and external-constraint explanations; distinguish in-scope defects from separately owned concerns. Do not use comment counts as a quality threshold.

## Evidence boundaries

- Static inspection can establish source defects and missing coverage; it cannot establish that build, test, runtime, security, or integration checks passed.
- Existing test output supports only the paths it actually exercised.
- A small diff is not evidence of low risk when it changes a public contract, persistence format, concurrency behavior, security boundary, or failure semantics.
- A large diff is not automatically wrong; the defect is unnecessary or incoherent mechanism, not line count itself.
- One implementation can justify a boundary that hides real coordination or owns a cohesive rule. Counts of abstractions, files, or tokens do not establish maintainability.

## False-confidence patterns

Pay particular attention to:

- a one-use abstraction introduced for hypothetical future backends or variants;
- new code added while the superseded path remains reachable without a named obligation;
- "defensive" fallbacks that hide actionable failures;
- mocks that replay the expected answer instead of exercising the behavior;
- logs that announce success before the outcome is known;
- a refactor whose main effect is moving one behavior across more files;
- compatibility code with no identified consumer or migration requirement;
- a "temporary" workaround copied because a nearby comment claims it is necessary, without checking the real ordering or failure contract;
- observability added mechanically to pure local logic while the real operational boundary remains dark.

Do not turn stylistic preference into a finding. Review whether the implementation is correct, proportionate, diagnosable where needed, honestly verified, and easier rather than harder to maintain.
