---
name: semantic-validation
description: Check whether well-typed, schema-valid operations and records satisfy accepted domain meaning. Use when correctness depends on relationships, identity, lifecycle, current authority, provenance, cross-record invariants, or state at an effect boundary despite passing validation or tests. Also use for model checking, formal specifications, and machine-checked correctness claims. Not for deciding product behavior (behavioral-spec), choosing architecture (architectural-design or architectural-decision), or ordinary identifier style.
---

# Semantic Validation

Establish what a consequential operation means, which accepted rule governs it,
and whether the implementation and evidence actually establish that rule.
Types and schemas can encode semantic constraints; a successful check proves
only the properties that particular check expresses and enforces.

Use this method for a concrete correctness question. A short rule, example and
test may be enough. Reuse existing requirements, design notes, code and evidence;
do not introduce a mandatory model, registry, report, review stage or tool.

## Preserve the owning decisions

Start from accepted intent and contracts. Keep observations, assumptions,
interpretations, proposals and accepted decisions distinguishable, with their
basis. Implementation describes current behavior; it does not decide intended
behavior. If a missing rule changes the answer, identify that decision and its
owner, continue independent work, and leave the affected claim unresolved.

`ubiquitous-language` clarifies concepts; `behavioral-spec` establishes product
obligations; architecture realizes them; implementation enforces them; testing
supplies evidence; `product-acceptance` judges the delivered outcome. This skill
checks the connections without taking over those responsibilities.

## 1. Ask the domain question

Choose a question that matters to the accepted outcome: "May this principal
admit this revision now?", "Can these two reservations coexist?", or "Do these
records independently support this lesson?" Identify the rule's source and the
observation that would contradict it. Do not model the entire domain first.

Establish the smallest model needed to answer:

- **Identity and context:** distinguish an object, its revision, an attempt,
  a request key and an observation when they have different lifetimes. Name
  relevant tenant, unit, time and bounded-context distinctions.
- **Relationships:** say who did what to which subject, in which direction,
  scope and period. Preserve supported cardinality and ownership. A generic
  `relatedTo` edge, matching label or shared identifier proves no stronger relation.
- **States and transitions:** identify allowed and forbidden changes, terminal
  states, preserved invariants, and any separately accepted progress obligation.
- **Knowledge and authority:** distinguish missing, false, stale and conflicting
  facts when the decision depends on them. Identify who can establish the fact
  or grant authority, its source/revision, and when it must be current.

Do not turn examples into universal cardinalities, infer permission from an
attribution link, or treat unknown lineage as independent evidence. An inference
or imported statement retains its basis and uncertainty; recording it does not
make it verified or accepted. Unknown inputs are handled by the accepted policy,
not an invented universal deny, allow or recovery rule.

## 2. Express the guarantee

For the relevant operation, state its preconditions, allowed transition,
postcondition, and what must remain unchanged on failure. Identify the invariant's
scope: one value, one object, several records, a transaction, or an execution
history. Name the observation boundary and material environmental assumptions.

Keep invariants separate from progress. Rejecting every reservation preserves
a quota but does not implement a reservation capability. Conversely, a safety
rule does not imply automatic retry or eventual success.

One existing clause or a compact row can connect:

| Accepted rule | Necessary facts | Owner and enforcement | Counterexample / evidence |
| --- | --- | --- | --- |
| Active reservations stay within each tenant's quota | Tenant identity, current active reservations, requested quantity, quota | The operation that atomically admits a reservation | Two individually eligible requests whose combined quantity exceeds quota |

This is a reasoning aid, not a required artifact. Preserve the actual policy's
quantifiers: "a valid current approval" need not mean "the original approval."

## 3. Locate authoritative enforcement

Trace a request from input through the operation that commits state or permits
the effect. For each consequential rule determine:

1. Which component owns the rule and its authoritative facts?
2. Which callers or writers can reach the effect, including batch, import,
   retry, recovery and administrative paths that are actually in scope?
3. Does the check still hold when the effect is admitted? Can another operation
   change state, revoke authority or replace the subject between check and use?
4. What makes the decision and protected change atomic, or binds the effect to
   the checked version? Verify the chosen transaction, lock, constraint, conditional
   update or other mechanism against the real concurrency and failure model.
5. How are rejection, missing facts, conflict and partial failure surfaced under
   the accepted contract? What state or external effect can already have changed?

Preflight checks can improve feedback. They establish authoritative eligibility
only when the accepted design preserves their relevant facts through the effect
boundary. A mutable or caller-constructible "validated" object is not such proof.
A policy engine's decision must govern the action; an ontology or validation
report is not an enforcement boundary merely because it exists.

Distinguish prevention from detection. A postcondition check can detect a wrong
effect after it happened; it cannot alone prevent an irreversible forbidden
effect. Do not add unaccepted rollback or cancellation semantics to hide this gap.
Keep one coherent rule owner, with complementary checks where different boundaries
need protection, rather than relying on every caller to remember the protocol.

## 4. Try to falsify it

Construct a well-typed, structurally valid operation or sequence that would
violate the accepted rule. Pair it with a nearby permitted case so reject-all,
overly strict matching and unreachable test conditions cannot pass as correctness.

Select relevant attacks: wrong subject/revision/tenant, stale approval,
cross-record totals, duplicate or reordered requests, invalid transitions,
concurrent contenders, unknown facts, copied evidence, and alternate writers.
Use concrete values and an event order; "test edge cases" is not a counterexample.

Check both the result and protected state/effects. For lifecycle guarantees,
exercise operation sequences and invariants at the promised observation points.
Use `test-driven-development` for independent oracles, generated properties,
state-sequence tests and minimal reproductions; use specialist testing guidance
for the actual language, storage engine or boundary.

A model and implementation can share the same wrong rule. Challenge the oracle
against accepted examples, a forbidden example and a plausible defective
implementation. Test actual composition when mocks, a model or a local lock do
not exercise the boundary being claimed.

## 5. Choose sufficient rigor and report the evidence

Begin with domain examples, a relationship or transition table, and ordinary
executable checks. Use stronger representation or analysis when a named question
requires it: graph constraints for graph data, a policy language for independently
managed authorization rules, property testing for broad input/sequence spaces,
model checking for consequential interactions difficult to enumerate by hand, or
machine-checked proofs when an important property warrants mathematical assurance.
Use `architectural-decision` for a material tool or realization choice.

Distinguish logical consistency, data conformance, authorization and runtime
enforcement. In particular, OWL's open-world reasoning does not require every
fact to be present, while SHACL validates a supplied RDF graph against shapes.
Neither establishes that source claims are true or that an operation uses fresh
facts. A relational representation can preserve relationships and provenance too.

Trace the accepted obligation to its realization and the evidence that addresses
it. State what was inspected or executed, the tested revision and conditions,
the result, and remaining assumptions or paths. A link to a test is not a test
pass; a passing model establishes only the checked properties within its model
and search bounds. Do not infer implementation conformance, independent review,
product acceptance or a causal explanation from that result alone.

When stronger assurance is justified, use [Formal verification](references/formal-verification.md).
Derive the formal property from accepted intent; check its scope, assumptions
and permitted behavior independently of the proof. Distinguish bounded search,
proof about a model, and proof about the implementation. Use an appropriate
verifier and preserve the actual result with the checked revisions and limits.
An unavailable checker, incomplete proof or unverified implementation link leaves
that stronger claim unestablished. Ordinary work needs no new proof obligation.

## References

- [Examples and proportional tools](references/examples-and-tools.md) — use for
  approval, reservation and evidence cases, or to compare levels of formalism.
- [Primary-source basis](references/sources.md) — use to verify mechanisms,
  industrial experience and the limits of the supporting evidence.
