---
name: architectural-decision
description: Make one bounded technical realization choice with alternatives, drivers, consequences, and verification. Use for architecture decisions grounded in agreed requirements and constraints.
---

# Architectural Decision

Use this skill for one bounded technical choice: library, representation, persistence mechanism, synchronization pattern, transport, provider, or similar.

## Boundary

Accepted behavior and architecture are constraints, not variables to rewrite. Route the question only when the choice would change observable product meaning, weaken a mandatory guarantee, cross a user-reserved decision, or require explicit material-risk acceptance.

When a choice materially changes autonomy, billing, retention, shared meaning, dependence or control, use `technology-impact` when available. Compare who benefits, bears new burdens or gains authority; carry material conclusions into this decision's consequences and verification, without assuming product or risk-acceptance authority.

## Reader orientation and scope

Lead with the selected option, its main reason and its material cost or limitation. Then give enough context and comparison for someone who missed the discussion to challenge the choice. A proposed or blocked choice must say so beside the recommendation.

For a bounded choice, start with a few coherent paragraphs. Expand where a reader needs to challenge a trade-off, implement a boundary or verify a claim. State the decision once. Move system-wide structure to `architectural-design` and exact interface details to `architectural-spec` when they have an independent purpose. Reuse existing records and keep descriptive links to their authority. Use `technical-communication` for substantial rewrites or decisions whose explanation spans several documents.

## Method

1. **State one decision question.** Name context, accepted obligations, constraints, decision drivers, and what is outside the decision. If several component relationships must be designed together, use `architectural-design`.
2. **Establish the simplest viable baseline.** Start with reuse or the smallest change that could work. If it loses, name the unmet obligation, demonstrated risk, or concrete maintenance cost that makes it worse. For refactoring decisions, inspect the concrete change pressure and compare direct implementation with the smallest useful preparation. Assess the whole affected behavior: a short patch that duplicates policy is not automatically the simpler option.
3. **Develop alternatives before choosing.** Identify at least two genuinely viable alternatives when they exist. Do not decide first and manufacture rejected options afterward. For every viable option use the same relevant lenses:
   - mechanism;
   - benefits;
   - costs/complexity;
   - failure modes and risks;
   - operational/compatibility impact;
   - security/authority impact;
   - coupling/maintainability impact;
   - obligation impact.
   If accepted constraints leave only one viable option, state why rather than inventing straw alternatives.
4. **Compare on the drivers that actually matter.** Eliminate any option that cannot preserve accepted guarantees. Distinguish evidence, assumptions, and preference. When maintainability matters, walk one representative change through each option. Compare what callers must know and who edits, reviews and verifies what. Weigh recurring coordination against preparation, migration risk and any delay to delivery.
5. **Choose the least complex complete option.** State why it wins and why each serious rejected option loses. The decision should be strong enough that downstream implementation does not need to reopen the same question.
6. **Record the price.** State positive, negative, and neutral consequences where material, including migration, operations, security, maintenance, lock-in, and reversibility. When easier evolution drives the choice, separate immediate benefit from benefit conditional on accepted upcoming work or uncertain assumptions. Keep speculative features outside the requirements.
7. **Define falsification.** Name concrete confirmation evidence and the condition that would force reconsideration: benchmark, integration proof, compatibility test, runtime observation, security proof, changed premise, or similar. Verify preserved behavior through the affected callers. Bound preparation by the accepted enabling outcome; a deferred improvement needs a useful revisit condition, not automatic reopening whenever the code is touched.
8. Keep load-bearing confirmation criteria with the decision; track performing those checks in the project's operational records. Use `technical-communication` when substantively creating, reviewing or editing the record to preserve meaningful decision history without accumulating review or implementation progress.

## Choosing modeling and validation tools

Start with the domain question and the guarantee a tool must establish. Compare
ordinary types, domain code, tables, database constraints and tests before adding
a formalism. Stronger machinery can earn its place for reusable graph constraints,
independently managed authorization policy, or consequential relational/concurrent
states that are hard to explore adequately by hand.

Distinguish inference, data conformance, policy evaluation and enforcement.
An OWL consistency result, a SHACL report, an authorization decision and a checked
state model establish different properties. Compare expressiveness, assumptions,
diagnostics, integration/enforcement, operational cost and model drift against
the actual obligation. Record finite scopes and unchecked properties where
applicable. Formal analysis does not remove implementation conformance work.
Use `semantic-validation` and its examples for this comparison; no ontology
language, graph database or policy engine is the default solution.

## Definition of Done for the decision work

Connect the decision question to the parent outcome and state what evidence is needed to settle it. Complete the assignment when the in-scope choice is justified against accepted obligations, decisive uncertainty has been checked, consequences and limits are explicit, and the quality obligations allocated to this assignment are satisfied. Mandatory review or implementation proof allocated to another owner by the accepted request or plan stays open at the parent acceptance boundary. If the assignment permits an investigation or recommendation, an evidence-backed finding that no candidate is suitable can complete that investigation; it does not make dependent implementation ready.

Explain consequential uncertainty locally in ordinary words. Attribute a documented promise, earlier research finding, observed result or inference to its actual support and limits. A code defined in another document is insufficient. For an unresolved premise, state how it could change the choice and what research or observation could settle it; keep its assignment and schedule in the operational record. A public source establishes only the behavior it supports; claims about an installed environment need applicable evidence.

Link a named confirmation task to its existing operational record. Use `technical-communication` to preserve unresolved obligations when that destination is missing or inaccessible; do not erase them or claim transfer before it succeeds. Keep the decision's confirmation criterion, material rationale and reliance limits without a running account of work assignments or pending reviews.

Separate evidence needed to choose now from confirmation that requires the eventual implementation. Name the owner of that remaining proof and do not report a planned check as passed. Stop evaluating alternatives once the accepted decision is sufficiently supported. Reopen it only for a changed premise, new material evidence or authorized scope; a time limit or handoff leaves any unmet decision condition visible rather than certifying completion.

## Durable decision shape

Use the shortest form that lets a human or downstream agent act without reconstructing the argument. Combine context, alternatives and consequences where they explain the choice. Use headings when they aid navigation. Preserve required metadata, status and relationship sections, including `Satisfies` when required. Keep each relationship link under its configured heading when the documentation profile derives link types from headings.

Close with the evidence still needed and what would reopen the choice. For a claimed maintenance saving, turn the comparison into a check. Replay the change, inspect which owners still need to edit policy and say which result would contradict the saving. Keep this distinct from verifying preserved behavior.
