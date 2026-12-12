# architectural-design Reviewer Assessment

Domain-specific review guidance for any agent performing assessment. It does not establish product decisions or prove correctness by itself.

## Review criteria

- A reader can explain the proposed solution, follow its main flows and locate the guarantees without decoding private notation or searching unrelated contracts. Splitting creates independently useful answers while preserving cross-component reasoning, stable references and required metadata or requirement relationships. Page ranges and heading choices are guidance, not acceptance gates.
- Material uncertainty is understandable beside the affected claim, with source or observation limits, the consequence and a decisive check. Its execution belongs in the operational record. Reading a source or citing earlier research is not presented as installed proof. Blocking feasibility is resolved before dependent readiness is claimed; later conformance work does not keep an otherwise justified design open.
- Cited tasks, assignments and source documents have real retrievable destinations. Apply `technical-communication` to check that moving work state preserves unresolved obligations before removal, without copying current tracking into the design. Cross-repository sources retain usable links and revision context. Architectural limitations, verification criteria and claim-relevant evidence remain; unavailable verification is not proof of existence or absence.
- Accepted obligations map to explicit components/boundaries without inventing product behavior; unresolved semantics remain unresolved.
- New machinery earns its total cost against a named obligation, demonstrated material risk, or concrete maintenance burden, and an adequate existing/simpler seam was not ignored.
- Genuine alternatives were developed before selection and compared on the same material forces; rejected options are not ceremonial strawmen.
- When an accepted Quality Scenario drives the choice, alternatives are compared against its actual condition and response measure, not an invented target. The architectural satisfier and decisive verification (or unresolved measure) are traceable through the design's existing structure.
- Data, control, authority, evidence, state ownership, lifecycle, and failure flows are coherent across boundaries.
- Load-bearing guarantees identify their preconditions, responsible boundary, enforcement mechanism, and verification point.
- Relevant input/state and operation coverage includes inverse paths and failure cases rather than only the happy path.
- Relevant failure lenses are covered, including silent wrong results, stale/corrupt state, interruption/retry/cancellation, concurrency, and dependency failure.
- Trust/security boundaries are explicit where authority, credentials, untrusted input, sensitive state, processes, or networks cross.
- Composition proof tests assembled behavior rather than only locally plausible components, and load-bearing verification is persisted when required.
- Public seams remain small enough that downstream implementation does not have to rediscover architecture.
- The readiness claim names the supported outcome and parent goal, resolves blocking design uncertainty, and distinguishes completed design checks from future implementation/conformance proof. Required downstream evidence has an owner without making a design-only assignment responsible for building the system. Optional refinements do not reopen an otherwise sufficient design; known material gaps still limit readiness.
- Structural preparation addresses an inspected difficulty or accepted upcoming change, with a direct baseline, bounded stopping point, whole-change cost, and preservation evidence. The claimed improvement names knowledge or coordination callers no longer need; conditional future value is not presented as an observed result.

## Review depth

Scale review depth with consequence, uncertainty, boundary count, and blast radius.
