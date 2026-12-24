# Assess an Elyx design or handoff

Judge the delivered product against the accepted change. Start with the affected user task and the decision the next consumer must be able to make. Establish which revision, screens, states and contexts are in scope, which examples are illustrative, and what must stay unchanged. A design-only delivery can pass without a running application.

## Inspect the product

- **Composition and meaning.** Inspect the rendered screen in context with representative content. Can a person find the primary action, distinguish materially different states and understand the next step? Check hierarchy, density, legibility, clipping and responsive changes against the brief. Compare the full view as well as the changed layer. Allow harmless rendering differences and distinguish preference from an accepted constraint.
- **Scope and reuse.** Compare the diff and resolved tree. Identify the containing view, target file, declaration and override path. Determine whether the edit belongs to a shared component, variant or single occurrence. Inspect an affected consumer and a consumer intended to stay unchanged when reuse makes spillover plausible.
- **Design authority.** Trace one material rule from `DESIGN.md` or its project equivalent to the composition. For claimed React reuse, inspect the module import, export, instance props and rendered result. Distinguish defaults from overrides. Check how a derived copy stays current and whether a fixture conceals a conflict with accepted intent. A matching screenshot alone leaves reuse unverified.
- **React evidence.** Check that the direct export, product symbol and document addresses agree with their respective sources. Inspect relevant CSS bindings, effective context and legible output at the needed scale. Require state-specific evidence for warning attribution. Distinguish the frame from painted overflow. Require independent revision inputs for regression claims. Check the sheet's actual props and clock against the scenario, including derived timestamps and daily counts. Verify that preview adaptations stay out of production.
- **Typography compatibility.** For a proposed CSS workaround, compare the affected preview with a known working control and the browser with its own baseline. Check computed font properties, line breaks and clipping at relevant widths. Separate missing fonts from unsupported declarations.
- **Token and asset fidelity.** Follow significant bindings to the authoritative declaration and compare resolved values in the applicable theme or variant. Check imported assets and fonts where substitution would change the result. A matching color alone cannot establish a required semantic binding.
- **Handoff and traceability.** Follow the references the consumer needs from the accepted document to the exact layer, then to the implementation if claimed. Check effective metadata, source path, symbol, reverse links where expected and the checkout used. A link to a shared definition can be correct even when it cannot identify an individual occurrence. Verify that behavior, recovery and accessibility decisions remain discoverable outside the drawing.
- **Implementation claims.** For a shipped UI, compare the real surface and exercise the relevant transition with the intended input method. Use `design-validation` for journey-level findings. Distinguish design renders, synthetic states, source inspection and observed runtime behavior.

- **Discovery coverage.** Confirm the direct export address against the checkout and inspect the actual sheets, relations and metadata keys covered. Require separate verification of each claimed destination. A partial search supports observed matches only. Require both endpoints of a nested containment handoff to reopen the intended parent and child. Verify code links in the same checkout against a fresh, complete index or inspect the exact source directly.

## Adjudicate each material claim

Use the existing review record. Give the expected result, observed evidence and user or downstream consequence. Locate the affected occurrence precisely enough to reproduce the finding.

- **Supported** when direct evidence satisfies the accepted obligation within allowed variation.
- **Contradicted** when an observable difference violates the obligation. Identify whether the correction belongs to the design, its links or the implementation.
- **Unverified** when the evidence cannot decide the claim. Name the smallest missing observation. If accepted sources conflict, identify the decision that needs clarification.

A confirmed material defect requires correction. Withhold an overall pass if a required claim remains unverified. Keep optional opportunities separate. For example, a visually correct bar with a stale mandatory code link passes the appearance check and fails the handoff check. An unavailable optional index alone does not invalidate a design whose required links were resolved directly.
