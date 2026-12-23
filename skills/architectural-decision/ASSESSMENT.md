# architectural-decision Reviewer Assessment

Domain-specific review guidance for any agent performing assessment. It does not establish product decisions or prove correctness by itself.

## Review criteria

- The reader can find the chosen option, reason, material cost and readiness limitation directly. Context and genuine alternatives remain sufficient to challenge it. One small choice does not acquire unnecessary documents or ceremonial sections, and suggested page ranges do not excuse missing rationale or evidence.
- Consequential assumptions and evidence limits are explained locally in words, with their effect on the choice; execution ownership and timing belong in operational records. A source report, inference and installed observation are distinguished accurately. Required metadata and source or requirement relationships survive simplification.
- Cited confirmation tasks, assignments and sources are retrievable records. Apply `technical-communication` to check that moving work state preserves unresolved obligations before removal and keeps meaningful rationale, supersession history and confirmation criteria in their owning records. Cross-repository sources retain usable links and revision context; inaccessible evidence remains unverified.
- The artifact is one real technical choice inside Architect authority; product semantics were not silently converted into an engineering preference.
- The simplest viable/reused baseline was considered before introducing additional machinery.
- Genuine alternatives were developed before selection, are materially plausible, and receive symmetric treatment on the relevant drivers.
- Each serious option exposes mechanism, benefits, costs, failure modes, operational/compatibility effects, security/authority effects, coupling, and obligation impact where relevant.
- The comparison uses accepted constraints and evidence rather than preference or post-hoc justification; options that violate guarantees are rejected explicitly.
- The selected option is the least complex complete realization, and each serious rejected option has a concrete losing reason.
- Consequences, migration/operational cost, lock-in, reversibility, and material assumptions are explicit.
- An evolution-driven choice identifies concrete change pressure, compares useful preparation with the direct path, and includes preparation, review, verification, and migration cost. Immediate benefit is separate from conditional future benefit; preparation has a bounded purpose rather than an open-ended cleanup mandate.
- Can a reader explain why the chosen mechanism preserves the decisive guarantee? Distinguish a missing causal step from an implementation detail that can vary safely. A proposed test alone cannot supply that step.
- Confirmation is falsifiable and states what evidence or changed premise would force reconsideration.
- Decision completion answers the bounded question with enough evidence for its claimed readiness; it does not confuse a future confirmation plan with an executed result. A supported no-go can finish an investigation while leaving implementation blocked. Further alternatives need a material unresolved question or new evidence, not a search for perfection.

## Review depth

Scale review depth with consequence, uncertainty, irreversibility, and blast radius.
