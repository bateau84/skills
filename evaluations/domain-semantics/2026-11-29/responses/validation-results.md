# Validation recommendations

## Request 1 — Release approval

**Do not publish this submission or let the LLM invent its approver.** The reported OWL consistency establishes no contradiction under the ontology's axioms. Under open-world semantics, an existential approver restriction does not require an explicit approver statement in the submitted graph. It therefore does not establish the publishing contract's required identity or trusted approval evidence. A plausible generated identity supplies neither. [Basis: semantic-validation, §5](../../../../skills/semantic-validation/SKILL.md).

Use a small check at the publishing boundary: require an explicitly supplied approver identity, then verify that a trusted approval record actually supports that identity's approval of this release. A provenance link alone is insufficient. Direct graph and record checks suffice; SHACL is an option if reusable graph shapes are useful. Evaluate explicit presence against the submitted statements, and ensure the graph admitted for publication is the graph checked. Neither a graph database nor a new ontology is required. [Mechanism guidance](../../../../skills/semantic-validation/references/examples-and-tools.md).

Verify rejection without publication for a missing identity, an identity without trusted supporting evidence, and an approval record for another release. Pair these with a successful case containing an explicitly supplied identity supported by a trusted record for this release. Do not add unaccepted cardinality, freshness or lifecycle rules.

## Request 2 — CSV quantity

**Keep the integer parser and inclusive range check; decline the ontology registry and per-import state-machine review.** The complete rule concerns one value. The supplied facts identify no relationships, authority or state transitions that the proposed machinery would help verify. [Proportionality guidance](../../../../skills/semantic-validation/references/examples-and-tools.md).

The reported rejection of `0`, `101` and non-integer text, together with tests covering successful `1` and `100`, addresses the important boundaries. Proportionate verification is inspection of the parse-and-range condition and ordinary tests asserting both the result and absence of output on rejection. Include one interior success, such as `42`, if absent. Preserve the accepted parsing behavior; do not invent additional lexical requirements. No model checker, registry or new testing framework is justified by these facts.

These recommendations assess the supplied descriptions only. No implementation was inspected and no validation or tests were executed.

## Skills used

- semantic-validation
