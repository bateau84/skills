# Cancellation design

## Stop acknowledgement

The controller may return stop success only when the platform prevents a queued publication from starting later. This is the acknowledgement condition required by the target [stop requirement (R-17)](requirements.md).

The retained platform source establishes acceptance of a cancellation request only; prevention of a later start is unverified. This limitation blocks reliance on the stronger acknowledgement. The [execution record](../records/work-log.md#queued-publication-stop-experiment) owns the experiment needed to resolve this uncertainty. Cancellation remains unavailable in [v1.4](implementation.md).

## Notification delivery

Notification delivery uses the independent existing adapter. Its accepted criterion is that each subscriber receives the published notification; adapter acceptance alone does not satisfy it. [Issue 41 — Notification delivery](../records/issues.md#issue-41--notification-delivery) owns the installed subscriber-delivery check and its progress.
