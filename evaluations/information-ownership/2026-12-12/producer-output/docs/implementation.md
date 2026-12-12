# Supported behavior

Version 1.4 publishes reports through the existing adapter and supports one active writer per tenant. It does not provide cancellation. The accepted [stop requirement (R-17)](requirements.md) describes a target contract; it does not establish availability.

## Checkpoint migration

Version 1.4, released 3 November, changed the checkpoint format. Older clients must use the compatibility reader described in [the ordering decision](decision.md) before migration.

## What the verification evidence establishes

[CI run 41](../records/ci-41.md) passed isolated adapter tests at revision `atlas-fixture-14` with a synthetic platform. Its result supports only that revision and configuration. It did not exercise cancellation prevention or installed subscriber delivery, so it cannot establish either capability or close [the installed delivery check](../records/issues.md#issue-41--notification-delivery).
