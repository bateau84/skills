# Primary-source basis

The skill synthesizes established methods; it does not reproduce a third-party
workflow. The applications below are engineering interpretations of the cited
sources. Industrial reports demonstrate feasibility in their settings, not a
measured improvement from this skill or a universal tool recommendation.

## Meaning and contracts

- **Noy and McGuinness, [Ontology Development 101](https://protege.stanford.edu/publications/ontology_development/ontology101.pdf), §§1–3.** Scope a model by the questions it must answer and its intended use; define concepts and relationships iteratively. This supports a small model driven by consequential questions, not compulsory formal ontology development.
- **Eric Evans, [DDD Reference](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf), definitions.** Ubiquitous language connects a model and its users within a bounded context. This supports context-specific meanings rather than a universal glossary. Source coverage for this change was the original-domain indexed definitions and the author's [DDD overview](https://www.domainlanguage.com/training/ddd-overview/); direct PDF retrieval returned 403, so no complete-document review is claimed.
- **Eiffel Software, [Design by Contract](https://www.eiffel.com/values/design-by-contract/introduction/), §§3–7.** Preconditions, postconditions and invariants express different obligations; assertion checking can be configured. Apply the distinction between a stated contract and enabled enforcement. A documented precondition alone does not defend an untrusted entry point.

## Enforcement and representation

- **PostgreSQL 18, [Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html), §5.5.1; [Transaction Isolation](https://www.postgresql.org/docs/18/transaction-iso.html), §13.2.** Checks have specific scope and NULL behavior; cross-row correctness and concurrent transactions require suitable mechanisms. Serializable transactions require handling serialization failures. These are concrete mechanism limits, not an instruction to use PostgreSQL or retry external effects automatically.
- **Cedar, [Policy validation](https://docs.cedarpolicy.com/policies/validation.html) and [Introduction](https://docs.cedarpolicy.com/).** Schema-based policy validation and authorization evaluation are different operations. The application acts on the authorization result. This motivates separate checks for policy meaning, input authority/freshness and actual effect enforcement. Consult the deployed version for integration details.
- **W3C, [OWL 2 Primer](https://www.w3.org/TR/owl2-primer/), §3; [SHACL](https://www.w3.org/TR/shacl/), abstract and validation definition.** OWL uses open-world semantics; SHACL checks an RDF data graph against shapes. Logical consistency, required-data conformance and authorization are different claims. SHACL is not simply JSON Schema, and neither standard guarantees trustworthy real-world inputs.
- **W3C, [PROV-DM](https://www.w3.org/TR/prov-dm/), §§2.1.2–2.1.3 and 5.3.** Entities, activities, derivation, attribution and delegation preserve different relationships. Usage followed by generation is insufficient to establish derivation without actual influence. The skill therefore does not infer causality, truth, independence or permission merely from linked records.
- **NASA, [SWE-047 Traceability Data](https://swehb.nasa.gov/spaces/7150/pages/16449982/SWE-047%2B-%2BTraceability%2BData), rationale.** Traceability connects requirements, design, implementation and verification, exposing omitted or ungrounded work. Reuse that reasoning through existing artifacts; NASA's acquisition process and artifact burden are not requirements of this portable skill.

## Testing and demonstrated use

- **Hypothesis, [Stateful tests](https://hypothesis.readthedocs.io/en/latest/stateful.html).** Generate action sequences and compare behavior with a simpler model; simpler property tests can suffice. This supports proportionate sequence testing with a separate oracle, not a mandatory Python dependency.
- **John Hughes, [Experiences with QuickCheck: testing the hard stuff and staying sane](https://research.chalmers.se/en/publication/232550), 2016.** The author reports industrial stateful acceptance testing for Volvo AUTOSAR code and race detection at Klarna. It is explicitly an experience report, not a controlled effectiveness experiment.
- **Newcombe et al., [How Amazon Web Services Uses Formal Methods](https://www.amazon.science/publications/how-amazon-web-services-uses-formal-methods), 2015; [paper](https://www.cl.cam.ac.uk/teaching/2021/HLog%2BModC/How-Amazon-Web-Services-Uses-Formal-Methods.pdf).** AWS reports consequential design bugs found with TLA+/PlusCal, including a long DynamoDB error trace. It also records a missed liveness bug when liveness was not checked. The lesson is to select properties and assumptions deliberately and keep design analysis distinct from executable-code conformance.
- **FoundationDB, [Simulation and Testing](https://apple.github.io/foundationdb/testing.html) and [Client Testing](https://apple.github.io/foundationdb/client-testing.html).** Repeatable fault simulation is complemented by API/client tests outside the simulator's scope. Match the evidence to the failure surface rather than claiming one test technique establishes every boundary.
- **Alloy, [Language specification](https://alloytools.org/spec.html), commands and scopes.** Counterexample searches use explicit scope, including finite bounds on modeled sets. Record the actual analysis mode and bounds; do not present a bounded absence of counterexamples as an unqualified proof.

## Machine-checked verification

- **Lean, [Validating a Lean Proof](https://lean-lang.org/doc/reference/latest/ValidatingProofs/).** A checked theorem has a specific formal meaning and depends on definitions and assumptions. The reference distinguishes levels of proof validation, including independent checking for untrusted artifacts. Use this to assess proof validity separately from the intended property and implementation correspondence.
- **Google DeepMind, [Introducing AlphaProof Code](https://deepmind.google/blog/introducing-alphaproof-code/), 2026.** The research team reports expert-reviewed specifications, AI-generated proofs and machine checking tied to compiled code for selected Signal properties. This motivates separable specification, proof construction and verification responsibilities. It does not establish turnkey verification of arbitrary repositories or a measured benefit for this skill.

## Inspiration and retrieval limit

The requested inspiration was Frank Coyle's
[Ontologies as Guardrails for Agents](https://www.youtube.com/watch?v=438fSpJ-FjE).
Direct video access failed during this investigation; its full transcript and
slides were not verified. Third-party summaries were discovery leads only, not
technical authority. The method above is grounded in the primary sources listed
here, and makes no claim to reproduce the talk in full.
