# Domain meaning and semantic validation methodology

## Decision

Add one narrowly scoped `semantic-validation` skill and strengthen the eight
existing owners identified in the request. Do not introduce a broad ontology or
domain-modeling workflow. The reusable job is to examine whether accepted domain
meaning survives representation, operations, enforcement and evidence, especially
when ordinary types, schemas and familiar examples already pass.

The starting library was inspected at
[`5886b80a281987ad27d759a341d71a3ba5483f94`](https://github.com/bateau84/skills/commit/5886b80a281987ad27d759a341d71a3ba5483f94).
An independent source audit found strong existing treatment of authority,
invariants, lifecycle, composition and evidence. Missing wording was not treated
as a demonstrated agent failure. A pre-change practitioner review of a quota
example already identified its main semantic defects. The improvement is a
clearer reusable method and retrieval boundary, not a claim that the old library
could not reason about these problems.

## Ownership and changes

| Owner | Existing foundation | Focused change |
| --- | --- | --- |
| [ubiquitous-language](../skills/ubiquitous-language/SKILL.md) | Scoped definitions, unresolved meaning, provenance and no unauthorized renames | Model consequential relationships, identity/revision distinctions and questions the vocabulary must answer |
| [behavioral-spec](../skills/behavioral-spec/SKILL.md) | Accepted obligations, invariant/progress distinction, omission/invention/composition checks | Express relevant preconditions, transitions, postconditions and failure preservation; distinguish unknown facts without choosing implementation |
| [architectural-design](../skills/architectural-design/SKILL.md) | Invariant owner, enforcement and downstream proof | Preserve authoritative facts through the effect boundary and cover real alternate writers |
| [architectural-spec](../skills/architectural-spec/SKILL.md) | Exact interfaces, atomicity, lifecycle, compatibility and two-implementer test | Distinguish field conformance from eligibility, including authoritative inputs and allowed caller inference |
| [architectural-decision](../skills/architectural-decision/SKILL.md) | Minimum sufficient realization, serious alternatives and falsification | Select formalism by the question it answers, with enforcement, cost and model-drift limits |
| [test-driven-development](../skills/test-driven-development/SKILL.md) | Discriminating examples, invariants, mutation checks and honest green | Add practical generated-property and state-sequence methodology with independent oracles and invalid operations |
| [software-engineering](../skills/software-engineering/SKILL.md) | Accepted authority, cohesive rule owners and real behavior evidence | Carry domain checks into the shared operation rather than relying on caller discipline |
| [learning](../skills/learning/SKILL.md) | Provisional evidence-backed lessons, correction and current authority | Preserve origin/derivation, distinguish applicability from independent discovery, and separate outcomes from causal explanations |
| [semantic-validation](../skills/semantic-validation/SKILL.md) | New independently selectable diagnostic method | Connect accepted rule, minimal model, enforcement, counterexample and bounded evidence without taking ownership of the surrounding lifecycle |

The new skill is useful for a request such as "the schema and tests pass; can
this operation still violate the domain rule?" It is not a required phase of
every change. The existing skills retain the minimum guidance needed for their
ordinary work and point to the deeper method when relevant. Learning's optional
assessment and QA were strengthened because normal source review and challenges
to correlated evidence are materially different activities.

## Evidence and engineering implications

These are primary-source findings and the specific applications drawn from them.
They are not evidence that this skill has improved general agent performance.
The [source reference](../skills/semantic-validation/references/sources.md)
records retrieval limits and the relationship to each technique.

| Source-supported finding | Methodological implication |
| --- | --- |
| Noy and McGuinness's [Ontology Development 101](https://protege.stanford.edu/publications/ontology_development/ontology101.pdf) scopes modeling through useful questions and application needs | Begin with consequential questions, identity and relationships; stop before modeling unrelated domain detail |
| Evans's [DDD reference definitions](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf) place ubiquitous language within a bounded context | Clarify meaning at boundaries without forcing a universal glossary or silently merging identities |
| [Design by Contract](https://www.eiffel.com/values/design-by-contract/introduction/) distinguishes caller conditions, promised results and invariants | State which guarantee must hold and who owns it; a documented or disabled assertion is not automatically runtime enforcement |
| PostgreSQL documents [constraint scope](https://www.postgresql.org/docs/18/ddl-constraints.html) and [transaction isolation](https://www.postgresql.org/docs/18/transaction-iso.html) | Identify whether a rule spans values, records or concurrent operations before selecting its enforcement; a prior read/check is not an atomic reservation |
| Cedar separates [policy validation](https://docs.cedarpolicy.com/policies/validation.html) from [authorization and application action](https://docs.cedarpolicy.com/) | Validate policy meaning, trusted inputs and the operation controlled by the decision separately |
| [OWL](https://www.w3.org/TR/owl2-primer/) uses open-world reasoning; [SHACL](https://www.w3.org/TR/shacl/) validates a supplied RDF data graph against shapes | Do not confuse consistency, required-data presence, business eligibility, source truth and enforcement |
| [PROV-DM](https://www.w3.org/TR/prov-dm/) separates provenance relationships and says usage plus generation alone is insufficient to establish derivation | Preserve evidence lineage without inferring causation, independent support or authority merely from a link |
| [Hypothesis stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html) generates action sequences and compares with simpler models | Test lifecycle guarantees through sequences, including forbidden attempts and useful successful paths; make the oracle independent of the disputed implementation |
| [NASA traceability guidance](https://swehb.nasa.gov/spaces/7150/pages/16449982/SWE-047%2B-%2BTraceability%2BData) connects obligations through realization and verification | Reuse existing links to inspect missing or unsupported work; link presence alone does not establish evidence or acceptance |

### Demonstrated practical use

[AWS's formal-methods experience](https://www.amazon.science/publications/how-amazon-web-services-uses-formal-methods)
reports subtle design defects found in production-service designs, including
multi-step concurrency failures. Its missed liveness defect when liveness was
not checked supports explicit property selection and honest limits. It does not
establish that every application needs TLA+, or that a checked design proves
its implementation.

[Hughes's QuickCheck experience report](https://research.chalmers.se/en/publication/232550)
describes stateful acceptance testing for Volvo AUTOSAR code and a race detected
at Klarna. This demonstrates practical use beyond toy examples; the author
explicitly describes an experience account rather than a controlled experiment.

[FoundationDB's simulation](https://apple.github.io/foundationdb/testing.html)
and [client-testing guidance](https://apple.github.io/foundationdb/client-testing.html)
show complementary validation of different failure surfaces. That supports
matching the evidence to the claim and retaining real boundary checks alongside
models. No industrial effect size is transferred to this library.

## Alternatives and trade-offs

**Only extend existing skills.** This is viable and preserves the familiar
ownership model. It would leave the standalone semantic-checking task split
between vocabulary, specification, architecture and testing, or duplicate the
same checklist in several places. The selected approach keeps additions to each
owner short and gives the diagnostic technique one home.

**Add a broad domain-modeling or ontology skill.** This would overlap existing
product and architecture authority and could make a technology choice look like
a universal prerequisite. Rejected for this change. No ontology language, graph
database, policy engine, central registry or orchestration framework is required.

**Add the narrow semantic-validation skill.** Selected because it has a distinct
task and outcome: identify a domain counterexample and determine whether the
enforcement/evidence actually addresses it. The costs are one additional discovery
entry and a reference surface to maintain. Descriptions, sibling boundaries and
negative-space scenarios limit over-selection. Native discovery effectiveness
still needs separate measurement; explicit file loading cannot establish it.

**Adopt formal models everywhere.** Rejected. Types, schemas, domain code and
database constraints can encode real semantic rules. Use them when sufficient.
Graph validation, declarative policy, property testing and model checking answer
different questions and impose maintenance and integration costs. A formal model
can precisely encode the wrong meaning; its assumptions, explored scope and
implementation correspondence remain part of the evidence obligation.

## Validation design

The [evaluation record](../evaluations/domain-semantics/2026-11-29/README.md)
retains the actual tasks, source fixtures, practitioner outputs, patch, hashes,
review and observed checks.

Thirteen response cases were added to the normal skill-local fixtures. They
cover reservation admission, revision-bound approval, incomplete RDF evidence,
a fully adequate local parser, correlated learning, independent support,
relationship vocabulary, unknown authorization, alternate writers, untrusted
preview tokens, proportional tooling, generated-test oracles and a shared
implementation boundary. All new criteria are outcome criteria; no particular
heading, wording or modeling tool is rewarded. Unexercised cases remain unmeasured.

A separate runnable fixture tests actual edits. Three original example tests
pass while well-typed inputs expose six deliberately seeded defects involving
revision, tenant, action, authority, valid alternative approvals and concurrent
admission. A fresh practitioner receives only the task, fixture and selected
candidate methodology. Expected fixes, author-only probes, rubrics and earlier
outputs are excluded from its task context. Instructions limiting filesystem
reads are not a sandbox; the actual limits are recorded rather than overstated.

The pre-change quota review, candidate implementation and candidate response
exercises are distinct observations. They are not matched randomized trials and
cannot establish causal improvement, a general pass-rate increase or cross-model
reliability. Passing fixture JSON establishes fixture validity only. A runnable
local exercise establishes only its tested behavior and schedules, not production
authentication, distributed consistency or deployment execution.

## Research and validation limits

- Direct access to the requested [video](https://www.youtube.com/watch?v=438fSpJ-FjE)
  failed. No complete transcript or slide review is claimed. Secondary summaries
  were discovery leads; the technical method uses primary sources above.
- The DDD PDF's original-domain indexed definitions were available, but direct
  retrieval returned 403. The report uses that narrow evidence, not a claimed
  complete reading of the book or reference.
- The scenarios are synthetic and the original library already handled the
  quota case competently. No production failure or broad baseline weakness was
  invented to justify the change.
- Fresh contexts separate practitioner work from author conclusions. They do
  not establish different underlying-model independence. Independent review is
  separate from authorship; its evidence and remaining limits are recorded.
- No native OpenCode live benchmark, ontology reasoner, SHACL engine, policy
  engine, property-testing framework or formal checker was exercised. The
  portable method and local Python exercise do not depend on those tools.
- The changes synthesize original guidance and cite its basis; they do not copy
  third-party skill text or change existing source attribution and licenses.
