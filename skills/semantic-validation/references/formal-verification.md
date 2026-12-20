# Formal verification

Use formal methods to answer a consequential, precisely stated correctness
question when ordinary evidence leaves material uncertainty. Match the method
to the claim, available tooling and the value of stronger assurance. Examples
include concurrent transitions, recovery guarantees, duplicate execution and
resource lifetimes. A simple local rule with adequate tests rarely needs a
formal model. Installing a verifier or adding a build dependency is a separate
implementation choice within existing project authority.

## Choose the assurance you need

| Method | What success can establish |
| --- | --- |
| Property and state-sequence testing | The exercised implementation behaved as expected for generated inputs and sequences. |
| Model checking (e.g. TLA+ with TLC, or Alloy) | The selected properties hold over the analyzed model and exploration scope, subject to assumptions. A bounded search has a bounded conclusion. |
| Theorem proving (e.g. Lean) | The specific formal theorem follows from its definitions and permitted assumptions, if the proof is soundly checked. |
| Implementation-level formal verification | The stated property holds for code within the verified semantics, assumptions and covered scope. Establish the link from the proof to that code. |

Start with the smallest method that resolves the important question. Consider
modeling and proof effort, maintainability, execution cost and available
language semantics. Escalate when the unresolved consequence justifies it.
A checked model can be useful without a verified implementation.

## From accepted intent to checked evidence

1. **Specify the property.** Recover the accepted requirement and observation
   boundary. Express permitted initial states, transitions, identities,
   quantifiers and relevant environmental assumptions. Separate safety (what
   must never happen) from progress (what must eventually happen) and state
   bounds explicitly. Resolve materially ambiguous intent through its owner.
2. **Challenge the formalization.** Independently compare the proposed property
   with the accepted examples and constraints. Check a permitted execution and
   a forbidden outcome. Look for unreachable states, overly restrictive
   assumptions, vacuous implications, and excluded transitions. An accurate
   proof of a mistranslated requirement establishes the wrong guarantee.
3. **Build the evidence.** Construct the focused model or proof using an
   appropriate supported tool. Preserve the property while resolving
   counterexamples or failed proof attempts. Do not silently weaken it, add
   unjustified assumptions, or treat a proof sketch as machine-checked
   evidence. Distinguish a model counterexample from an observed product bug.
4. **Check the result.** Execute the appropriate tool and inspect its outcome
   for the intended property. For proof assistants, verify completeness,
   dependencies, admitted axioms and the trusted checking boundary; use the
   tool's documented independent validation method for untrusted proofs.
   For example, consult Lean's
   [proof validation guidance](https://lean-lang.org/doc/reference/latest/ValidatingProofs/).
   A build or successful agent report alone is insufficient. Check that any
   model search completed and record actual bounds or other analysis limits.
5. **Connect to implementation.** Trace formal states and transitions to the
   real code and relevant runtime boundaries. Where the claim is a proof of
   implementation correctness, establish a justified correspondence or prove
   the property against a faithful semantics of the implementation, including
   external assumptions. Otherwise use focused code review and executable
   tests to assess correspondence and label the formal result as model-level.
6. **Preserve the result.** Reuse the existing evidence record. Include the
   property and accepted source, model/proof and code revisions, actual
   verifier/toolchain identity and execution result, assumptions, bounds,
   implementation correspondence and material exclusions. If the checker is
   unavailable or the proof is incomplete, report the limited evidence and
   remaining check. Revalidate affected proofs and correspondence when code,
   requirements, definitions, dependencies or assumptions change.

Specification and design establish the intended rule and appropriate scope.
Implementation work produces the proof or model artifacts. Independent review
checks the meaning, assumptions, proof evidence and implementation connection,
using the verifier where available and authorized. Review can return defects
for correction without taking over implementation ownership. These activities
can use existing roles and tools; they do not require a new role, gate, report
format or fixed pipeline.

## Example: completing a file copy

Accepted behavior: a completed copy remains associated with the original
destination even if the user selects a different destination while copying.
A permitted copy can complete, and a cancelled copy must not be reported as
complete. A small state model can distinguish the current selection from the
destination captured for each copy and explore selection changes, completion
and cancellation in different orders.

Check the original-destination invariant and legal completion behavior
separately. A model that prevents every completion could satisfy the invariant
vacuously. A passing finite search supports the modeled cases in its scope.
A theorem about all modeled transitions may strengthen that conclusion under
its assumptions. Neither establishes that the actual copy handler captures and
retains the destination unless the connection to the implementation is verified.
Inspect or test that real behavior, including changing the selection during a
copy, and keep the implementation claim at the resulting evidence boundary.

## Sources

See the [primary-source basis](sources.md) for industrial model-checking
experience, analysis scope, proof validation and AI-assisted verification.
