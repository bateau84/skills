# Publication architecture

The v1.4 store supports one active writer per tenant because publication ordering is required to preserve checkpoint interpretation. Multiple concurrent writers are unsupported.

Cancellation in v1.4 is unavailable. The accepted cancellation design describes target behavior, not a released capability.

The [ordering decision](decision.md) explains the compatibility path for older clients.

Release checklist: 6 of 9 complete. Keep this count updated after the next release meeting.
