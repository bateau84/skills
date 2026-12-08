---
name: anchor-authoring
description: Capture and maintain a durable, user-accepted product or change Anchor that preserves intent, scope, and observable outcomes for independent agents and later sessions. Use when a material outcome needs shared semantic authority; not for technical architecture, task plans, or premature first-principles documents.
---

# Anchor Authoring

An Anchor preserves **what the user means and why it matters**, in a form that another agent can understand without the initiating conversation. It is product intent, not an implementation plan, an exhaustive specification, or an automatic approval gate.

Use for a new capability, a material change in intended behavior, or an ambiguity that will affect independent work. Reuse or amend an existing Anchor for smaller changes instead of creating a new one by default.

For material capability or control changes, use `technology-impact` when available to examine beneficiaries and consequences. Preserve agreed constraints, material trade-offs and unresolved owner decisions in this Anchor, not a duplicate checklist; proposals remain proposals.

## Method

1. **Discover before drafting.** Read applicable existing product intent, requirements, design, and decisions through the repository's knowledge system. Inspect current behavior when it matters. An implementation is evidence of current reality, not authority to redefine the user's goal.
2. **Recover the user's actual request.** Preserve the intended benefit, affected users or actors, relevant context, and meaningful wording. Distinguish the user's explicit decisions from agent recommendations and inferred consequences. Do not paste a conversation transcript.
3. **Separate outcomes from solutions.** State what must be possible or observable, what is excluded, and which constraints are already accepted. Keep ordinary technology, component, or task choices open to later specialists.
4. **Resolve consequential ambiguity.** First consult existing sources. Ask the user only about unresolved choices they own and that materially change success, scope, guarantees, or risk acceptance. Explain the trade-off and recommend an option when useful; do not demand an interview when the request is already clear.
5. **Define the done state.** For the accepted product goal or bounded change, state a small set of observable completion conditions and what evidence would distinguish fulfillment from activity. Keep the intended benefit, outcome-specific acceptance, and applicable shared quality Definition of Done distinct. Reference an existing quality baseline when relevant; do not invent numeric targets or guarantees. Exclusions bound the work but cannot substitute for positive conditions of success.
6. **Preserve decision lineage.** Record material choices, their reason, rejected alternatives when relevant, and outstanding questions. Mark proposals as proposals; do not silently convert exploratory language into commitments.
7. **Check for parallel-use ambiguity.** Ask whether independent agents could implement mutually incompatible meanings while still claiming they followed this Anchor. Resolve important semantic differences before relying on the Anchor for delegation; defer implementation detail.
8. **Present the interpreted intent.** Give the user a concise opportunity to correct material misunderstandings. Record acceptance only when it actually occurred. Do not claim acceptance from silence or a tool result. Small, already clear changes may use previously accepted authority without an extra ceremony.
9. **Publish to the repository's chosen location.** Follow its `AGENTS.md` (or equivalent), artifact naming rules, and `okf-authoring` if available. Make provenance and relevant relationships discoverable. No global folder structure, ID format, or harness command is imposed by this skill.
10. **Run the fresh-session test.** Another agent should understand the parent purpose, bounded outcome, completion conditions, constraints, accepted decisions, and genuinely unresolved questions without the originating chat. They should know what evidence would justify stopping, without assuming every possible future improvement is part of this change.

Reuse the existing home for a decision. When it began as a numbered question, record the accepted choice in words so a reader can understand the Anchor on its own.

## Proportional artifact

Use only the sections required to retain meaning:

```markdown
# <Descriptive product or change outcome>

## Context and motivation
<The problem and who needs the result.>

## Intended outcome
<What the user wants to accomplish.>

## Completion conditions (done when)
- <Externally meaningful, falsifiable outcome and evidence that would establish it>
<Reference the applicable shared Definition of Done when one exists; keep detailed
requirements and verification mechanics in their owning artifacts.>

## Scope and exclusions
<Relevant in-scope / out-of-scope boundaries.>

## Constraints and reserved decisions
<Accepted limits and decisions that require the user's authority.>

## Decisions and rationale
<Only material decisions already made, with their basis.>

## Open questions
<Only remaining unresolved, consequential questions.>

## Sources and acceptance
<Durable source references; accepted, proposed, or unconfirmed status,
with acceptance evidence when applicable.>
```

Do not copy placeholders or create empty sections. The repository's document-format skill owns frontmatter, index/log updates, and graph representation; this skill owns **substantive Anchor quality**.

The Anchor-writing assignment is complete when this intent can be understood and checked without inventing material meaning, with acceptance and unresolved decisions represented truthfully. That does not establish that the product has achieved its completion conditions. Preserve the accepted goal as work is refined; reopen affected conditions for an authorized change or material new evidence, not because another enhancement can be imagined.

## First principles emerge later

**Do not generate a `first-principles.md` while establishing an Anchor.**

First principles are broader lessons recognized **after** enough project work makes them apparent: repeated requirements, design trade-offs, architecture decisions, implementation outcomes, and real-use evidence. A candidate principle should be backed by more than a convenient early assumption. Record observations in their normal owning artifacts, then synthesize a separate first-principles document later if the recurring principle has lasting value.

Do not turn the synthesis into an unapproved new product constraint. When a proposed principle would restrict later work or alter accepted outcomes, seek the appropriate user decision.

## Boundary

- An Anchor defines product/change direction; Behavioral Requirements, Scenarios, and other specialist artifacts refine its meaning when useful.
- Neither this skill nor document formatting grants permission to implement, approve, or change user-owned intent.
- Different control planes may route or persist Anchors differently; their commands, states, and roles are not requirements of this skill.

## Optional review perspectives

[conformance review](ASSESSMENT.md), [residual-confidence challenges](QA.md). Load for the corresponding review activity; these are not extra producer permissions or mandatory context.

An `okf-authoring` reference denotes an optional host integration, not a skill guaranteed to exist in this library. Discover its availability before loading it; when absent, preserve the same content/provenance in the authorized repository document without claiming an OKF write occurred.
