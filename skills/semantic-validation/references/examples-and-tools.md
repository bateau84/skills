# Examples and proportional tools

These are synthetic examples with explicitly stated policies. Their policies
are not defaults for other products. Use the relevant example; no tool below
is required by this skill.

## Reservation: two valid requests, one invalid result

Accepted rule: active reservations for a tenant never exceed its quota; a
tenant-scoped request key repeats the same result without reserving twice, and
different payloads under that key conflict. Authority must hold at reservation.

With quota 5 and no reservations, A and B each request 4. Both schemas pass;
both preflight reads see 5 available. Committing both creates a total of 8.
An isolated over-quota test need not expose this execution.

The rule covers shared state, not just the request. Keep authority, request
equivalence, the total and insertion consistent at the owning operation.
A single-process store may have an adequate lock; a multi-writer database needs
a mechanism that covers its real writers. Do not prescribe either from the
product rule alone. Exercise the interleaving, same-key retries, different-payload
conflicts, revocation between preflight and commit, and a permitted reservation.
On rejection, check both the returned outcome and unchanged reservation state.

SQL can carry useful semantic rules. For example, a positive required quantity
needs the appropriate nullability and range constraints. In PostgreSQL, a
`CHECK` can succeed when its expression is NULL and cannot provide a general
cross-row guarantee. Choose constraints and transaction behavior according to
their documented scope; see the PostgreSQL sources in the skill's source list.

## Approval: a relationship, not an approved flag

Accepted rule: admit deployment only with a currently effective approval by an
authorized owner of the same tenant, for the exact artifact digest and action.
Any matching current approval is acceptable. Revocation prevents new admissions;
it does not cancel previously admitted jobs in this example.

Distinguish artifact ID from revision, the approval assertion from present
eligibility, and admission from later execution. A valid approval for digest A
does not approve bytes B under the same artifact ID. An earlier allow decision
does not establish eligibility after revocation unless the accepted contract
explicitly grants that decision a durable lifetime.

At admission, resolve the relevant subject, approval and owner authority from
their authoritative sources. Protect that decision against concurrent changes
and retain the checked revision in the admitted job. Tests should cover stale
digests, wrong tenants/actions, revoked owners/approvals and a newly supplied
valid alternative approval. Requiring the original approval would over-constrain
this policy. Post-admission cancellation requires a separate accepted rule.

## Learning: several records, one origin

Accepted example policy: current guidance needs support from two credibly
independent objectives and no unresolved contradiction. Unknown origins cannot
count as independent. This threshold belongs only to this example.

Reports R1 and R2 have different IDs, authors and machines but derive from O1.
R3 has unknown origin. Counting three records does not establish three origins.
A later observation can establish that a choice held or hurt in a new context,
without proving why, or retrospectively making a prior claim verified.

Retain the claim, observed outcome, source and derivation separately. Applying
existing advice can support applicability without being an independent discovery
of that advice. Preserve contradictory outcomes and the affected uncertainty.
PROV can represent origins and activities; determining truth, independence or
causality still requires evidence and the applicable policy. Ordinary records
with explicit links can suffice; a graph database is not required.

## Choose a mechanism for the question

| Need | Start with | Consider stronger machinery when | Remaining obligation |
| --- | --- | --- | --- |
| Shared concepts and relationships | Contextual definitions, examples, relationship/transition table | Several parties need reusable machine-interpretable vocabulary or inference | Check the modeled meaning with domain evidence and owners |
| Local or relational invariant | Types, constructors, domain operations, suitable database constraints | Multiple writers or records require coordinated enforcement | Cover every relevant mutation and failure path |
| Authorization decision | Explicit checks at an existing owner | Independently managed rules justify a declarative policy language such as Cedar | Supply trustworthy current entities and enforce the decision |
| RDF graph conformance | Direct checks or SHACL shapes for the existing RDF data | Reusable graph constraints justify the representation and maintenance cost | State which graph, entailment and completeness assumptions were checked |
| Ontology inference | Explicit relationships and ordinary queries | Classification or logical entailment is itself a requirement | OWL consistency does not establish required-data completeness or source truth |
| Broad values and lifecycle sequences | Examples plus generated properties against a small oracle | Manual cases miss relevant combinations | Exercise forbidden operations too; preserve reproducible counterexamples |
| Difficult relationships or concurrency/recovery | A small explicit model and scenario traces | Consequences and interacting states justify Alloy, TLA+ or similar analysis | Record scope, assumptions and checked properties; verify implementation conformance |
| Mathematical guarantee | An explicit property and adequate ordinary checks | Consequences justify a machine-checked proof, such as with Lean | Validate theorem meaning, assumptions, proof dependencies and the link to the implementation |

No tool makes a wrong product model correct. Distinguish a finite search with no
counterexample, an unbounded proof under assumptions, and real implementation
tests. Evaluate maintenance, integration, diagnostics and model drift alongside
expressiveness. Remove modeling machinery that no longer answers a useful question.
See [Formal verification](formal-verification.md) for the specialized workflow.
