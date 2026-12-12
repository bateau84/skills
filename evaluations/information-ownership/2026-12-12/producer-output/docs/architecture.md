# Publication architecture

The v1.4 store supports one active writer per tenant. Publication ordering is required to interpret checkpoints correctly, so multiple concurrent writers for the same tenant are unsupported.

Cancellation in v1.4 is unavailable. The accepted [cancellation design](design.md) describes target behavior, not a released capability.

The [ordering decision](decision.md) explains why ordering is required and why older clients need the compatibility reader during checkpoint migration. See [supported behavior](implementation.md) for the v1.4 migration requirement.
