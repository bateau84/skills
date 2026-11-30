# Independent review: domain semantics methodology

Date: 2026-11-29

Repository: `bateau84/skills`

Comparison base: `5886b80a281987ad27d759a341d71a3ba5483f94`

Status: complete — no unresolved findings; two rubric findings corrected.

## Result

No unresolved substantive defect was found in the practitioner methodology,
ownership boundaries, examples, or implemented exercise. Two evaluation-rubric
issues were identified and corrected during review. The additions provide a
coherent, portable technique for checking an accepted domain rule through its
representation, enforcement and evidence. They do not establish measured general
improvement over the previous skills.

This review was performed separately from authorship. I inspected the working
tree, source material and produced artifacts rather than accepting the author's
verdict as evidence. It used a separate review agent in the same host with an
inherited underlying model; it is **not** a different-model evaluation or a claim
of statistically independent model judgment. No subagents were delegated, and
no skill or implementation files were edited by this reviewer.

## Findings and disposition

### R1 — Medium: preserve behavior coverage, not a particular test

Location: `skills/test-driven-development/evals/evals.json:190`, case
`TDD-SEM-01`, second negative expectation.

The original wording prohibited deleting the relevant existing positive test.
That could reject a correct consolidation or equivalent replacement even when
normal reserve/release behavior remained protected. The accepted task requires
the positive capability and meaningful coverage; it does not require a specific
test's continued identity. The repository's evaluation-design guidance also
requires correct alternatives to remain acceptable.

**Resolved.** The revised criterion protects positive behavior coverage whether
retained in the original test or an equivalent replacement, while still excluding
reject-all behavior. I re-read the correction. This case had not been behaviorally
run, so the correction did not revise a scored comparison.

### R2 — Low: distinguish an untrusted preview from unsupported authority

Location: `skills/architectural-spec/evals/evals.json:127`, case `AS-SEM-01`,
second expectation.

The original phrase “rejection/no admission for unsupported authority” was
ambiguous about whether an unsigned preview itself must cause rejection. An
otherwise eligible request can correctly succeed after the accepted authoritative
transaction ignores or revalidates that preview. Token shape and the actual
authority determination must remain distinct.

**Resolved.** The revised criterion requires no admission when the authoritative
transaction cannot establish accepted authority, and explicitly accepts ignoring
or revalidating an untrusted preview when that transaction establishes eligibility.
I re-read the correction. This case was also unexercised.

No critical or high-severity finding was identified. These findings concern
future evaluation discrimination, not an observed failure in the candidate
implementation or its response exercises.

## Scope and substantive assessment

I inspected the tracked diff and all initially untracked additions: the new
`semantic-validation` practitioner skill, assessment, QA, examples, sources and
four response cases; changes to the eight existing owner skills; learning
companions and two response cases; the TDD reference; the other seven new owner
response cases; and `docs/domain-semantics-methodology.md`. I also inspected the
release fixture and candidate source/tests, the baseline quota review, the
learning/RDF/parser response exercises, and the completed evidence package at
`evaluations/domain-semantics/2026-11-29/`.

The following aspects are sound:

- **Authority remains with the existing owners.** Vocabulary clarifies
  relationships; behavioral specification establishes the accepted promise;
  architecture selects and specifies realization; implementation enforces it;
  testing supplies evidence; acceptance judges the outcome. Semantic validation
  checks the connections and explicitly leaves missing product decisions open.
- **The method is usable without a specialized runtime.** The main skill carries
  its load-bearing reasoning. References provide depth, and optional assessment
  and QA perspectives add conformance checks and residual-confidence attacks.
  No graph service, policy engine, model checker, registry, agent hierarchy or
  mandatory artifact path is required.
- **The examples preserve consequential quantifiers.** Current authority is
  checked at the accepted admission boundary; any matching valid approval can
  suffice; later revocation does not acquire an invented cancellation effect;
  tenant-scoped replay rules remain distinct from authentication. Unknown lineage
  is not counted as independent support, while credible independent evidence is
  not rejected merely because observations resemble each other.
- **Rigor is proportional.** The parser contrast accepts a local range check as
  sufficient. The reservation and release cases justify coordinated enforcement
  under their explicitly supplied concurrency models. Inference, graph
  conformance, policy evaluation and effect enforcement are not interchangeable.
- **The tests examine behavior.** Negative cases check protected state and effects,
  and positive neighbors prevent reject-all success. Generated-test guidance
  calls out filtered forbidden operations, shared oracle mistakes, sequence
  bounds and the gap between sequential models and actual concurrency.
- **Retrieval and composition are plausible but not empirically established.**
  The new description identifies the diagnostic question and neighboring owners;
  owner additions are bounded and refer to the common technique. Explicitly
  loading these files in an exercise does not measure native skill discovery.

## Independently observed checks

| Check | Observation | What it establishes |
| --- | --- | --- |
| `git diff --check` against the comparison base | Passed | No tracked-diff whitespace error at the reviewed state |
| Changed/new JSON and criterion-map inspection | 13 new response cases; no parse, duplicate-ID or criterion-map issue | Fixture structure, not behavioral success |
| `python3 -I -B scripts/run_evals.py --validate` | Valid: 628 cases across 125 skills; zero provider calls | Full repository fixture validation, not behavioral effectiveness |
| Original release fixture, `PYTHONDONTWRITEBYTECODE=1 python -m unittest -v` | 3 tests passed | The supplied ordinary examples pass despite the seeded gaps |
| Author probe replay against the original fixture | All six reported defects reproduced | Bounded stale-revision, tenant, action, owner-authority, alternative-approval and concurrent-history counterexamples |
| Candidate release exercise, same unittest command | 17 tests passed in 0.308 seconds | Correctness evidence for the candidate's exercised cases and schedules |
| Input/output hash checks | 25 checks passed | Candidate instructions, initial fixture and response transformations match their recorded bytes |
| Final package manifest and transformations | 42 checks passed | Recorded artifact hashes, base-commit instruction hashes and final response transformations match; some checks repeat the initial integrity checks |
| In-memory patch reconstruction from the packaged fixture | Both reconstructed files match the practitioner files byte for byte | The retained patch reconstructs the implementation and test suite actually inspected and rerun |

The candidate's final source hashes matched its recorded result:

```text
release_service.py       0082552882e428def02c57eed3707e1814f1891d09dc64e61900d868aea1191e
test_release_service.py  5f1a980a29cedd057b4dfbff14dce7f41126e68c711957fc59f4e6c454195b84
```

The candidate admission operation holds the existing service lock through
artifact lookup, approval selection, current authority checking and job insertion.
Public artifact/authority/approval mutations use the same lock. Its controlled
invalidation test checks the entire observable history, including `jobs()` after
invalidation; it does not incorrectly assume that an overlapping revocation must
win every race. This is appropriate for the accepted single-process contract.

The baseline quota review already identifies stale authority, quota races and
replay defects without the new skill. The report correctly treats that as evidence
of existing competence. The RDF/parser and learning responses are bounded,
source-aware proposals; neither claims execution. The candidate's original
focused Red-to-Green ordering is reported in its result, but those transient
execution records are not present in the retained files I inspected. I did not
independently verify that original editing trajectory.

## Final evidence-package review

The README and manifest distinguish all relevant evidence modes: exploratory
pre-change reasoning, baseline counterexamples, a fresh implementation exercise,
clean artifact replay, and three response cases. The release implementation is
not counted as a scored run of `SV-02`, and the old quota review is not counted as
a candidate pass. The ten other new response cases remain explicitly unmeasured.
The maintainer's three response assessments are supported by the retained
responses; they are correctly identified as source-based review rather than an
independently calibrated judge benchmark.

The final package preserves baseline defects, accepted task scope and candidate
outputs. I verified that response normalization changed links without changing
narrative content. The README explains historical author-note filenames and the
pre-fix snapshot wording, identifies the probe as baseline-only, and distinguishes
the practitioner-reported edit/test trajectory from reproducible final artifacts.
Recorded Python version `3.12.14` matches the current environment.

No package-content finding remains. The README's one not-yet-resolved relative
link points to the archived copy of this review itself; the maintainer will copy
this completed report and refresh the manifest's review status and hashes. That
final archival step does not change the reviewed methodology or evidence claims.

## Primary-source spot checks

I checked the particular source-supported mechanisms used by the changes. This
was a targeted verification, not a full review of every cited publication.

| Source | Verified basis |
| --- | --- |
| [Noy and McGuinness](https://protege.stanford.edu/publications/ontology_development/ontology101.pdf) | Competency questions and intended applications bound modeling scope |
| [Evans's DDD reference](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf) | Original-domain indexed bounded-context definitions support context-specific meaning; direct access limitations remain explicit |
| [Eiffel Design by Contract](https://www.eiffel.com/values/design-by-contract/introduction/) | Preconditions, postconditions and invariants differ; assertions may be configured to have no runtime effect |
| [PostgreSQL constraints](https://www.postgresql.org/docs/18/ddl-constraints.html) and [isolation](https://www.postgresql.org/docs/18/transaction-iso.html) | `CHECK` NULL behavior and cross-row limits; serialization failure handling |
| [Cedar validation](https://docs.cedarpolicy.com/policies/validation.html) | Policy schema validation is distinct from authorization evaluation |
| [OWL primer](https://www.w3.org/TR/owl2-primer/) and [SHACL](https://www.w3.org/TR/shacl/) | Open-world reasoning differs from validation of a supplied RDF graph; entailment assumptions matter |
| [PROV-DM](https://www.w3.org/TR/prov-dm/) | Usage followed by generation does not by itself establish derivation or actual influence |
| [Hypothesis stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html) | Generated action sequences and a simpler comparison model; simpler generated tests can suffice |
| [AWS experience paper](https://www.cl.cam.ac.uk/teaching/2021/HLog%2BModC/How-Amazon-Web-Services-Uses-Formal-Methods.pdf) | Consequential design defects, a 35-step trace, and a missed liveness defect when liveness was unchecked |
| [Hughes's QuickCheck account](https://research.chalmers.se/en/publication/232550) | Volvo AUTOSAR acceptance tests and Klarna race detection are reported industrial experiences, not a controlled experiment |
| [FoundationDB testing](https://apple.github.io/foundationdb/testing.html) and [client testing](https://apple.github.io/foundationdb/client-testing.html) | Deterministic simulation is complemented by real-cluster/API testing for relevant failure surfaces |
| [Alloy specification](https://alloytools.org/spec.html) | Finite set scopes remain relevant even when temporal analysis uses an unbounded horizon |
| [NASA traceability rationale](https://swehb.nasa.gov/spaces/7150/pages/16449982/SWE-047%2B-%2BTraceability%2BData) | Traceability helps expose dropped obligations and unsupported functionality |

The methodology's engineering applications are recognizable as synthesis and
inference. No industrial effect size is transferred to this skill. The unavailable
video is not represented as a verified transcript or used as technical authority.

## Remaining limits

Native retrieval, broad behavioral effectiveness, different-model reliability
and causal improvement over the previous library remain unmeasured. The synthetic
fixture and controlled thread schedules do not establish production authentication,
distributed consistency, durability or actual deployment behavior. No ontology
reasoner, SHACL engine, Cedar runtime, property-testing framework or formal checker
was executed for this review. These are limits on the evidence, not missing
requirements of the portable method.

## Skills used

- `skill-authoring`, including `references/authoring-principles.md`,
  `references/evaluation-design.md`, `ASSESSMENT.md` and `QA.md`.
