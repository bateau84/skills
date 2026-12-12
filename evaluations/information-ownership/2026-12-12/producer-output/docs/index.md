# Atlas publication service

These documents distinguish the released v1.4 capability from the accepted target cancellation contract.

## What does v1.4 support?

- [Supported behavior and checkpoint migration](implementation.md) — available capability, older-client compatibility and CI evidence limits.
- [Publication architecture and writer limits](architecture.md) — how ordering constrains publication.
- [Why publication ordering is required](decision.md) — the accepted decision and its migration rationale.

## What must a successful stop guarantee?

- [Stop scheduled publication (R-17)](requirements.md) — the target contract and its verification criterion.
- [Cancellation design and evidence limits](design.md) — the condition for acknowledging stop success and the separate notification-delivery criterion.

## Where can an engineer continue the work?

- [Execution history and the queued publication stop experiment](../records/work-log.md).
- [Shared notification-delivery and release records](../records/issues.md).
