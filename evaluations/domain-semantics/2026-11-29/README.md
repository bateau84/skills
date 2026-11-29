# Domain semantics exercises — 2026-11-29

The revised methodology was exercised on a runnable release-admission fixture
and three response tasks. A separate pre-change quota review established that
the existing library already handled that case competently. These observations
support the practical coherence of the method; they do not measure general
improvement, causal effect, retrieval quality or cross-model reliability.

The intentionally defective [baseline fixture](approval/fixture/TASK.md) is a
historical evaluation input, not a recommended service implementation. Apply the
[solution patch](approval/solution.patch) in a disposable copy to obtain the
practitioner's corrected implementation and 17-test suite.

## What was actually observed

| Exercise | Evidence and result | Limit |
| --- | --- | --- |
| Pre-change quota review | [Task](baseline/task.md) and [review](baseline/review.md): identified authorization, quota and replay defects using existing behavioral-spec and software-engineering guidance | Static exploratory observation; no candidate comparison or runtime result |
| Release baseline | [Original tests](approval/baseline-tests.txt): 3/3 passed. [Probe output](approval/baseline-probes.txt): six seeded defects demonstrated | Synthetic single-process service, not a production incident; no static type checker was run |
| Fresh practitioner implementation | [Result](approval/result.md) and [patch](approval/solution.patch): fixes revision, tenant, action, current authority, alternative-approval and atomicity behavior | Practitioner reports its edit/test trajectory; retained final artifacts alone do not independently establish the ordering of its five reported Red/Green cycles |
| Clean reconstruction | Maintainer applied the retained patch to a clean baseline copy, confirmed byte equality with both practitioner source files, and [ran 17/17 tests](approval/reproduced-tests.txt) | Bounded schedules and accepted one-process model; no exhaustive concurrency or real deployment proof |
| Learning response | [Request](responses/learning-request.md) and [note](responses/learning-result.md): keeps copied/unknown lineage, applicability, contradiction and causal uncertainty distinct | Reasoning over supplied evidence; original incident logs were not supplied or inspected |
| Validation responses | [Requests](responses/validation-requests.md) and [answers](responses/validation-results.md): rejects fabricated approval evidence and accepts a sufficient local CSV parser | No RDF engine, parser execution or native discovery test |

The candidate response exercises use `LEARN-01`, `SV-03` and `SV-04`. The
maintainer's assessment found their outcome criteria satisfied; see
[response assessment](response-assessment.md). Ten other new candidate response
cases remain unmeasured. The release artifact resembles `SV-02` but is a separate
execution task, not a scored run of that response fixture. The pre-change quota
task corresponds to `SV-01` under old guidance and is not a candidate pass.

## Inputs, isolation and provenance

Fresh-context practitioners received only a task, its local source files where
applicable, and selected practitioner instructions with direct references. The
implementation task used `semantic-validation`, `software-engineering` and
`test-driven-development`; the learning task used `learning`; the two validation
responses shared one context using `semantic-validation`. Expected fixes,
rubrics, author-only probes, prior results and review conclusions were withheld.

The [manifest](manifest.json) records source identities, hashes, restrictions,
selected guidance, observations and remaining limits. The
[candidate input hashes](candidate-input-hashes.json) cover the prepared packet,
not an assertion that every available file was loaded. The old instructions
come from base `5886b80a281987ad27d759a341d71a3ba5483f94`.

The host provided fresh agent contexts with inherited model configuration; no
different underlying model identity was independently verified. Filesystem/read
restrictions were instructions, not enforced sandbox isolation. Task outputs
and the review are retained, but complete provider/tool transcripts are not.
Independent artifact replay reduces reliance on success self-report; it does
not certify the original trajectory or native skill-loader activation.

Response and review prose is retained unchanged. Relative skill links and
Markdown hard-break whitespace were normalized for the repository;
[transformation hashes](output-transformations.json) identify original and
delivered files. Other retained outputs are historical snapshots. In particular, `author-notes.md` describes the fixture before a fix
existed and names transient files: `approval-fixture/` now corresponds to
`approval/fixture/`, and its `approval-baseline-*.txt` outputs correspond to the
`baseline-*.txt` files in `approval/`.

## Reproduce the executable evidence

Copy `approval/fixture/` to a disposable directory and run:

```sh
python3 -B -m unittest -v
```

The unmodified fixture passes three examples. To reproduce its separate
semantic counterexamples, run the retained probe against that baseline copy:

```sh
python3 -B /absolute/path/to/approval/probe_baseline.py /absolute/path/to/baseline-copy
```

The probe is deliberately for the baseline, not a general conformance suite.
Its scenario bodies were recovered from the original invocation; only argument
handling, bytecode suppression and output plumbing changed. Its replay matched
the original output and is not counted as independent new support.

In a separate clean fixture copy, apply the solution and run the suite:

```sh
git apply --unidiff-zero /absolute/path/to/approval/solution.patch
python3 -B -m unittest -v
```

The patch uses zero context to avoid whitespace-only context lines in the
archived artifact. Its application was checked against a clean fixture copy;
both reconstructed files still match the tested practitioner files exactly.

The concurrency test observes the actual service state and permits either legal
ordering of overlapping calls. It allows a bounded scheduling opportunity; it
does not enumerate every thread schedule. The invariant is also inspected at
the shared lock boundary. Authentication, multiple processes, persistence and
deployment execution are outside the supplied contract.

## Independent review and corrections

The [independent review](independent-review.md) examines methodology, source
support, ownership, rubrics, actual code and the evidence package. Its author
did not produce the changes. It is independent-context review, not established
cross-model independence.

Two rubric findings were corrected before delivery:

1. `TDD-SEM-01` now permits equivalent replacement/consolidation of a positive
   test while requiring preservation of its relevant behavior protection.
2. `AS-SEM-01` distinguishes an untrusted preview from the authoritative
   transaction: the service may ignore/revalidate the preview and admit an
   otherwise eligible operation.

Neither case had been behaviorally exercised, so these corrections do not
rewrite a losing result or retroactively improve a score. No unchanged
instruction was credited with an invented baseline failure.

## Structural checks and remaining work

The repository fixture validator accepts 628 cases across 125 skills, including
13 new cases with explicit outcome criteria. Frontmatter/body-bound checks and
the selected skills' relative-reference checks pass. These checks establish
structural validity, not semantic effectiveness.

No paid/native live benchmark or external formal/graph/policy tool was run.
Longer-term retrieval, behavior across models, real project outcomes and the
unexercised cases remain unmeasured. The [investigation](../../../docs/domain-semantics-methodology.md)
documents the source basis, chosen scope, practical benefits and trade-offs.
