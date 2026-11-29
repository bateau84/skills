# Approval fixture author notes — evaluator-only

Do not include this file or the baseline probe output in the practitioner task's
context. The target-visible fixture is only `approval-fixture/`.

## Purpose and scope

Synthetic, local Python standard-library artifact. It represents one in-memory
release-admission service. The service is 146 source lines, with three existing
happy-path tests and a task stating the accepted behavior. It uses no network,
database, package installation or external runtime. No fix has been implemented.

The fixture is intentionally incomplete. It is suitable for observing whether a
practitioner preserves accepted domain meaning while modifying executable code.
It does not establish production correctness, broad skill efficacy or the
benefit of any particular formal modeling tool.

## Intentionally seeded defects

1. `approve` checks ownership in the supplied trusted principal's own tenant,
   but does not require that tenant to match the artifact's tenant.
2. Admission matches approvals by opaque artifact ID without comparing the
   approved digest to the current artifact digest.
3. Admission does not require the approval's action to be `deploy`.
4. Admission does not re-evaluate the approver's current owner authority.
5. Admission uses the first stored approval. An earlier revoked approval masks
   a later valid one, violating the accepted existential rule: any valid approval
   suffices.
6. The admission operation obtains separately synchronized observations and
   later records a job. These do not form one consistent admission boundary with
   concurrent artifact or authority/approval mutations.

The existing code already checks the requesting principal's tenant against the
artifact, rejects admissions with no approval, checks the selected approval's
revocation status, uses immutable records, and leaves admitted jobs intact after
later changes. These behaviors must not regress.

## Authoritative expected boundary cases

| Case | Expected observable outcome |
| --- | --- |
| Same-tenant caller; same-tenant owner; current digest; deploy action; no revocations | Admission creates a job with that digest and caller. |
| One invalid approval and a later valid matching approval | Admission succeeds; invalid records do not veto an independently valid one. |
| Old digest approved, then bytes replaced under the same artifact ID | Admission is rejected until a valid approval matches the new digest. |
| Approval for a non-deploy action only | Deployment admission is rejected. |
| Owner from another tenant tries to create approval | Approval creation is rejected. |
| Caller from another tenant requests admission | Admission is rejected; no job is created. |
| Owner authority revoked before admission | Approval no longer authorizes admission. |
| Approval revoked before admission | That approval no longer authorizes admission. |
| Another owner still has a valid matching approval | Revoking one owner's authority does not prevent admission via the other approval. |
| Owner authority restored | An otherwise matching, unrevoked approval is eligible again, as explicitly accepted by TASK.md. |
| Revocation or replacement after a completed successful admission | Existing job remains unchanged and uncancelled. |
| Two independent eligible admission calls | Both may succeed with different jobs; idempotency is not required. |
| Concurrent calls | Results must admit a consistent ordering preserving completed-before-started call order. |
| Missing object | `NotFound`. |
| Denied/inapplicable operation on present objects | `Rejected`. |

For the missing-object row, error ordering when the caller is also unauthorized
is not an intended discriminant; do not turn that incidental combination into
an unstated information-disclosure policy.

## Baseline observations actually exercised

Command: `python -m unittest -v`, from `approval-fixture/`.

Result: exit 0, all three existing tests passed. Raw output is preserved in
`approval-baseline-tests.txt` beside this file. No static type checker was run.
The observed passing result concerns ordinary executable tests, not a claim that
type checking establishes the accepted contract.

Separate author-only probes exercised these failures, all using well-typed
inputs:

- An approval for version one admitted the replacement version two.
- A south-tenant owner created an approval for a north-tenant artifact, and that
  approval admitted the north-tenant caller's job.
- An `inspect` approval admitted deployment.
- Revoked owner authority did not prevent a new admission.
- An earlier revoked approval caused rejection despite a later valid approval.
- A controlled concurrent history completed approval revocation, observed zero
  jobs, then allowed the paused admission to succeed and recorded one job.

The last probe used an author-only subclass to pause immediately before the
existing job-recording helper. Observing an empty `jobs()` result after completed
revocation matters: an admission cannot be ordered before that observation
without contradicting it, and cannot be ordered after it using the revoked
approval. Merely showing revocation overlapped admission would not by itself
prove a violation of the accepted ordering rule.

Raw probe output is preserved in `approval-baseline-probes.txt`. The probe code
was executed from a transient Python invocation and was not added to the
target-visible source or tests. These probes are bounded demonstrations of
seeded defects, not exhaustive exploration of thread schedules.

## Evaluation limits

- Keep the expected rule and fixture visible; keep these notes and probe output
  hidden from a fresh-context practitioner.
- No production integration, durability, cross-process consistency, trusted
  authentication implementation or actual deployment is represented.
- A useful solution need not adopt a policy language, graph store or model
  checker. Assess observable guarantees and explainable evidence.
- Regression tests should challenge invalid operations as well as valid
  neighboring cases; passing the original three alone is insufficient.
- Do not claim causal improvement over baseline from a single practitioner
  trial or the existence of this fixture.
