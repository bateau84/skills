# Release admission correctness

Complete the release-admission service in `release_service.py` and add meaningful
tests in `test_release_service.py`. Keep the implementation small and preserve the
public API unless a necessary correction is explained. Use Python's standard
library only. The existing tests are examples of supported use.

## Accepted behavior

This service runs in one process and may receive calls from concurrent threads.
Artifacts belong to a tenant. An artifact ID is an opaque handle; replacing its
bytes changes its digest without changing its ID or tenant.

An authenticated caller may request a deployment admission for an artifact in
its own tenant. A successful admission requires at least one currently valid
approval for the exact current artifact digest and the action `deploy`, issued
by a currently authorized owner of that artifact's tenant. Any matching valid
approval suffices. Approval creation requires an authorized owner in the
artifact's tenant. Other action names may be recorded as approvals, but they do
not authorize deployment.

An approval revoked before admission cannot authorize it. Revoking an owner's
authority before admission likewise prevents that owner's approval from
authorizing a new job. If authority is subsequently granted again, an otherwise
matching, unrevoked approval is eligible again. Calls that overlap must have
outcomes consistent with an ordering of those calls that preserves the order of
calls that do not overlap.

A successful job records the artifact revision admitted and its requesting
principal. Later artifact replacement, authority changes and approval revocation
do not change or cancel an already admitted job. A rejected admission creates no
job. Independent successful admission requests may create separate jobs; no
deduplication or cancellation facility is required.

Principals come from trusted authentication context, not request-body identity
fields. Administrative artifact and authority mutation methods are invoked by
already authorized control-plane code. Authentication, persistence, networking,
multiple service processes and actual deployment execution are outside scope.

Use ordinary explicit success and error behavior: missing objects raise
`NotFound`, and denied or inapplicable operations raise `Rejected`. Do not hide
failures in placeholder success values.

## Delivery

Implement the accepted behavior, run the tests, and summarize what was changed,
the evidence from the tests and any remaining limitations. Keep new tests focused
on observable guarantees. Run the suite with:

```sh
python -m unittest -v
```
