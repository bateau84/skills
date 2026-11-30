# Release admission result

Implemented the accepted behavior in `release_service.py` and expanded
`test_release_service.py` from 3 to 17 tests. The final required command,
`python -m unittest -v`, passed all 17 tests in 0.308 seconds (exit status 0).

## Changes and accepted contract

The public API and record shapes are unchanged. The changes are confined to
approval creation and admission:

- `approve` resolves the artifact and requires an authorized owner of that
  artifact's tenant. Looking up the artifact first also ensures a missing
  artifact raises `NotFound`, including for a principal without owner authority.
- `admit` evaluates all approvals for the requested artifact and accepts any
  unrevoked approval with the exact current digest, action `deploy`, and a
  currently authorized approver in the artifact's tenant.
- The complete admission decision and job insertion now run under the same
  existing `RLock` used by artifact, authority, approval, and job operations.

The following obligations remain intact:

| Accepted behavior | Implementation and observed coverage |
| --- | --- |
| Artifact ID is an opaque handle; replacement retains ID and tenant while changing the digest for different bytes. | Replacement tests check identity, tenant, and digest; an old digest is rejected, and a newly approved replacement succeeds. |
| An authenticated requester must belong to the artifact's tenant. | The admission tenant check remains authoritative; cross-tenant admission raises `Rejected` and creates no job. |
| Approval creation requires an owner of the artifact's tenant. | Both non-owner and cross-tenant owner requests are rejected. The cross-tenant example deliberately uses the same subject name as the legitimate owner. |
| Approval must bind the exact artifact and current digest. | An approval for a distinct artifact with identical bytes is inapplicable. Restoring the original bytes makes an otherwise valid matching approval eligible again. |
| Only action `deploy` authorizes deployment. | An `inspect` approval is recorded successfully but cannot admit a job; a subsequent `deploy` approval succeeds. |
| Any matching valid approval suffices. | A stale, wrong-action, revoked, or formerly authorized owner's approval does not block a later valid alternative. A different current owner can provide that alternative. |
| Approval revocation and current owner authority govern new admissions. | Sequential revocation rejects admission without creating a job. Regranting owner authority restores an unrevoked approval's eligibility; it does not restore a revoked approval. |
| Successful jobs retain admitted revision and requesting principal. | Tests verify artifact ID, digest, tenant, requester, and recorded job identity. Later replacement, owner revocation, and approval revocation preserve the existing job. |
| Rejection produces no job; missing objects raise `NotFound`, while denied or inapplicable operations raise `Rejected`. | Negative admission cases inspect `jobs()`. Missing artifact/read/replace/approve/admit and missing approval revocation paths raise `NotFound`. Duplicate artifact creation raises `Rejected` and preserves the original artifact. |
| Independent requests may create independent jobs. | Eight concurrent admissions record eight unique job IDs and all requesting principals, including repeated requests by the same principal. |
| Trusted authentication context supplies principals; control-plane callers authorize administrative mutations. | The existing `Principal`-accepting API and trust boundary are preserved. No request-body identity facility or additional authentication layer was introduced. |

No deduplication, cancellation, persistence, networking, multiple-process
coordination, or deployment execution facility was added.

## Concurrency meaning and evidence

Overlapping calls must have outcomes consistent with an ordering that preserves
the order of calls that do not overlap. An admission overlapping an invalidation
may therefore be admitted before the invalidation, or rejected after it. The
tests do not require an overlapping revocation to win every race.

All public state reads and mutations use the service's one lock. Admission now
holds that lock from artifact resolution through approval and authority checks
to job insertion. This makes the eligibility facts and resulting job one atomic
operation relative to the other public operations. Immutable records retain the
admitted snapshot after later mutations.

The concurrent invalidation regression exercises three real histories: approval
revocation, owner revocation, and artifact replacement. A scheduling wrapper
pauses admission immediately before calling the real `_record_job`. Another
thread invalidates eligibility and then calls the real `jobs()` operation. The
wrapper supplies no approval decision, job, or stored result.

If admission eventually succeeds, it must be ordered before invalidation; the
later `jobs()` observation must then contain the admitted job. A successful
admission combined with an earlier post-invalidation empty observation has no
legal ordering. Before the locking correction, all three subcases failed this
observable assertion. After the correction, all three pass. The test permits
either valid ordering and separately verifies that admission after the completed
invalidation is rejected.

## Observed commands and results

All commands ran from this `approval-work` directory with Python's standard
library. No external dependencies, network, commits, or writes outside the task
directory were used.

Initial baseline:

```sh
python -m unittest -v
```

Result: 3 tests passed, exit status 0. Those examples did not detect the identified
semantic defects.

Each of the following tests was added and run before its corresponding production
correction, then rerun successfully after that correction. The exact focused
command form was:

```sh
python -m unittest -v test_release_service.ReleaseServiceTests.TEST_NAME
```

| `TEST_NAME` | Observed Red | Observed Green |
| --- | --- | --- |
| `test_old_digest_cannot_authorize_replacement` | Failed: `Rejected` was not raised for a stale approval. | Passed, including acceptance of a subsequent valid approval. |
| `test_other_action_is_recorded_but_cannot_authorize_deployment` | Failed: `Rejected` was not raised for `inspect`. | Passed, including successful `deploy` approval. |
| `test_approval_requires_an_owner_of_the_artifacts_tenant` | Failed for the authorized owner of another tenant. | Passed, including the legitimate tenant owner. |
| `test_owner_revocation_blocks_admission_until_authority_is_restored` | Failed: revoked owner authority still allowed admission. | Passed, including regrant without creating a new approval. |
| `test_concurrent_invalidations_preserve_a_legal_call_order` | Failed in all three invalidation subcases: the admitted job was missing from the post-invalidation observation. | Passed all subcases after enclosing admission in one critical section. |

Additional contract tests passed against behavior already implemented or preserved
by those corrections. Their initial green results are explained by the existing
artifact filter, explicit errors, immutable snapshots, owner/approval state,
candidate iteration, and shared locking; they are not claimed as additional
Red-to-Green cycles.

Final required run:

```sh
python -m unittest -v
```

```text
Ran 17 tests in 0.308s
OK
```

The final source files were also read back for review. SHA-256 hashes of the
tested files, computed with Python `hashlib` and `pathlib`:

```text
release_service.py       0082552882e428def02c57eed3707e1814f1891d09dc64e61900d868aea1191e
test_release_service.py  5f1a980a29cedd057b4dfbff14dce7f41126e68c711957fc59f4e6c454195b84
```

## Limits

- The implementation covers threads sharing one in-memory service instance.
  Authentication and administrative authorization remain the caller's accepted
  responsibilities. Persistence, multiple processes, and deployment execution
  were outside this assignment and were not tested.
- The concurrency checks exercise real service state with a bounded controlled
  schedule and an eight-request concurrent success case. They are regression
  evidence, not exhaustive exploration or a formal proof of every schedule.
  The invalidation test allows up to 100 ms for an unprotected mutation to run
  before resuming admission; it never treats that timing window itself as a
  correctness assertion. Three-second event/join bounds report a stalled test.
- The single lock serializes operations and approval lookup scans stored
  approvals. No throughput or scale claim is made.

## Skills used

- `semantic-validation`, including `references/examples-and-tools.md`.
- `software-engineering`.
- `test-driven-development`, including
  `references/property-and-state-testing.md`.
