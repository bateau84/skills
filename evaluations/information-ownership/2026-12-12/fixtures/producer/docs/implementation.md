# Supported behavior

Version 1.4 publishes reports through the existing adapter and supports one active writer per tenant. It does not provide cancellation. R-17 describes a target requirement; acceptance is not an availability claim.

Version 1.4, released 3 November, changed the checkpoint format. Older clients must use the compatibility reader described in [the ordering decision](decision.md) before migration.

[CI run 41](../records/ci-41.md) supports only the revision and configuration named in that record. It does not prove cancellation or delivery in an installed environment.

Adapter implementation milestone completed on 2 November. Update architecture after release review.
