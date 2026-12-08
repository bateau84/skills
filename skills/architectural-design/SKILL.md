---
name: architectural-design
description: Design multi-component structure, boundaries, data/control flow, lifecycle, and invariants from agreed behavior. Use for architecture work spanning several components.
---

# Architectural Design

Use this skill when several components or boundaries must fit together coherently.

## Boundary

Architecture owns technical realization, not product semantics. Accepted behavioral guarantees are constraints. Do not add retry/recovery policy, user-visible failure meaning, guarantees, or lifecycle semantics that accepted authority has not defined.

For material capability or control changes, use `technology-impact` when available to examine burdens, shared meanings, authority and plausible repurposing across components. Reuse accepted analysis and record only new material conclusions in this design.

## Start with the reason and the result

For substantial designs, explain the proposed system in plain language before diagrams and internal mechanisms. State the problem, the selected approach, why it is sufficient, one real example of how it will behave, and important limitations. Keep exact invariants and integration details in the technical sections. If the explanation depends on a new product promise, send that meaning to its owner rather than quietly designing around it.

An additional review concern earns redesign only when it threatens an accepted guarantee or exposes a credible material failure under the actual operating conditions. Record unsupported stronger guarantees as advisory rather than reopening settled choices; do not ignore actual safety, data-loss, or incorrect-outcome risks.

## Improve existing architecture documents

When modifying or relying on an existing architecture document whose explanation obscures why a decision was made or what the system will actually do, rewrite the **relevant sections in place**. Start from the accepted goal and current decision, make the reasoning and example understandable, and simplify unnecessary prose rather than layering a new overview on top. Preserve interfaces, invariants, failure guarantees, deployment limits, recorded trade-offs, and references unless an authorized design change explicitly replaces them.

Describe each component by what it does before referring to a task or decision number. Use `technical-communication` when an amendment changes how readers follow a decision through several sections.

An opaque description of a load-bearing decision needs clarification before dependent implementation relies on it. Minor writing quality elsewhere is not a new review blocker or authority to redesign the system. Leave unrelated old documents alone unless documentation improvement is itself the task.

## Method

1. **Ground the design.** Load accepted behavioral/design authority, relevant existing architecture, and current-system facts the design depends on. Separate verified facts from assumptions.
2. **Map obligations.** For each applicable obligation, identify the component or boundary that realizes it, or name where it is already satisfied, deferred by accepted authority, or blocked by an unresolved semantic gap. For each Quality Scenario, preserve its stimulus, operating environment, required response, and response measure in that mapping; an open target is an upstream question, not a license to assume a number.
3. **Start from the minimum-sufficient baseline.** Reuse adequate components, state, protocols, and seams. Every new service, store, lifecycle state, synchronization mechanism, compatibility layer, or integrity mechanism must earn its cost against a named obligation, demonstrated material risk, or concrete maintenance burden that a simpler option cannot address adequately.
4. **Name the forces and attack failure.** Consider the forces that materially matter: correctness, operability, security, performance, compatibility, cost, maintainability, and coupling. When evolution matters, name the current difficulty or accepted upcoming change: duplicated rules, repeated caller coordination, or hard-to-discover dependencies. Keep benefits for uncertain future capabilities conditional. For load-bearing promises, test relevant failure lenses: explicit error/crash; silent wrong result; stale/corrupt state; concurrent mutation; partial execution/retry/cancellation; unavailable or backpressured dependency; authority/credential misuse. At a durable-acceptance or authorized-effect boundary, sweep crash points before the durable decision, after it but before scheduling/effect start, during the effect, and during completion recording. Name the recovery/ownership evidence at each point; do not invent missing retry or cancellation policy.
5. **Develop real alternatives before selecting.** When genuine alternatives exist, develop at least two viable options and compare them symmetrically using the same relevant lenses below. Include an accepted Quality Scenario’s actual condition and response measure when it distinguishes the options, rather than relying on generic claims that one is "faster" or "more resilient":
   - mechanism and ownership;
   - obligations/invariants satisfied;
   - benefits;
   - complexity and costs;
   - failure modes;
   - operational, security, compatibility, and coupling effects.
   Do not backfill straw alternatives after choosing. Give each viable option a concrete mechanism, material cost and failure path; a one-sentence dismissal is not a developed comparison. If only one option is viable, explain which accepted constraints eliminate the others.
6. **Decide the least complex complete realization.** Compare the viable options against the named forces and obligations, then choose. More machinery wins only when it addresses a named obligation or demonstrated material risk that the simpler option cannot, or reduces a concrete maintenance burden enough to justify its total cost. For structural preparation, compare the direct path with the smallest useful change across all affected callers and owners; include preparation, review, verification, migration risk, delayed delivery, and ongoing maintenance. Define where preparation stops. Keeping an adequate boundary or deferring an optional improvement can be the best choice.
7. **Make guarantees executable.** For each load-bearing invariant record: guarantee, precondition, responsible component/boundary, enforcement mechanism, and falsification/verification point. State persistent-state ownership and lifecycle transitions explicitly.
8. **Check coverage, inverse paths, and composition.** Cover the meaningful inputs/states and operations, not only the happy path. Reason about reverse/paired operations where material: write/read, encode/decode, acquire/release, publish/reconcile, dispatch/cancel, create/delete. Check that individually sound components still satisfy the invariant when assembled.
9. **Model trust when needed.** For credentials, authorization, untrusted input, persistence of sensitive state, external tools/plugins/MCPs, network/process/privilege boundaries, name the assets crossing the boundary, realistic threats, enforcement point, and required evidence. Trace data, control, authority and evidence flows across each boundary, including which channels are model-visible and where an effect-start fence prevents unauthorized action.
10. **Define downstream proof.** Identify the real integration, recovery, compatibility, or security evidence required to prove the design. Record load-bearing verification requirements in the design or project's tracking system. For a claimed improvement in ease of change, identify a representative change and what would show that the new boundaries failed to reduce caller knowledge or repeated policy. Preserve relevant behavior during preparation and state which changed premise warrants reconsideration. Raise open questions for missing semantics instead of inventing product meaning. For applicable QS obligations, connect each scenario to its architectural satisfier and decisive proof (or a documented gap) through the design's existing obligation-mapping and verification surfaces, for example `Satisfies` and `Verification and composition` in the suggested template. Equivalent document structures are valid; do not require particular headings, create another QS contract, or add an extra document.

Prefer deep modules and small public seams. Exact fields, methods, messages, and schemas belong in `architectural-spec`.

## Preserve the rule at the effect boundary

For a load-bearing invariant, distinguish advisory preflight validation from
the decision that commits state or admits an effect. Identify the authoritative
facts, their identity/revision and required freshness there. Explain how the
real concurrency boundary preserves them between check and use, including
relevant alternate writers. A locally valid component or an allow result from
a policy service is insufficient if another path can bypass it or mutate its
premises before the effect.

Keep enforcement proportional: existing domain operations and suitable storage
constraints may be sufficient. Model interactions more formally only for a
named question the simpler method cannot adequately answer. Use
`semantic-validation` to challenge the guarantee; do not import new product
policy from that challenge. Post-effect detection does not establish prevention.

## Definition of Done for the design work

State the bounded outcome this design enables and its contribution to the parent goal. The design assignment is done when its accepted scope has a justified realization, load-bearing obligations have coherent owners and enforcement, material interfaces and failure paths fit together, and the applicable artifact-quality conditions are met. Downstream work must be able to proceed without inventing a reserved product or structural decision. Complete any feasibility check needed to justify the choice now; merely scheduling it does not resolve a blocking uncertainty.

Keep **design readiness** separate from **implemented conformance**. Identify the real evidence that will prove each load-bearing claim, who or which work item owns that proof, and which checks have actually run. Planned integration or recovery checks remain unexecuted. A ready design does not establish a working product, and a design-only assignment need not implement that product to finish.

Finish when the acceptance criteria and quality obligations allocated to the design assignment by the accepted request or plan are satisfied. Mandatory review or conformance proof allocated to another owner remains open at the parent acceptance boundary; completing this assignment neither satisfies nor waives it. Reopen affected choices for changed accepted meaning, a failed premise, or credible evidence of a material defect; record optional improvements without making them new completion conditions. Unresolved dependent scope stays incomplete, even after a handoff or time limit.

## Durable design shape

A substantial Architecture Design should normally make these perspectives explicit; omit one only when genuinely irrelevant and make that obvious:

```markdown
## Derived from
## Satisfies
## Problem
## Constraints and forces
## Invariants and guarantees
## Options considered
## Decision
## Structure and flows
## Input / operation coverage
## Failure and recovery
## Security / trust boundaries
## Verification and composition
## Readiness and remaining proof
## Consequences
## Open questions
```

The headings are reasoning prompts, not ceremony. Keep sections proportional to the decision.
