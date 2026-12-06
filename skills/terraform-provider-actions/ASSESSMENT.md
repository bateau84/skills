# terraform-provider-actions Reviewer Assessment

Domain-specific review guidance for any agent performing assessment. It does not establish product decisions or prove correctness by itself.

## Review criteria

Reviewer treats Terraform Provider Actions as imperative side effects inside a declarative lifecycle, where **uncertain completion and repeatability** are central:

- check registration, required/optional configuration, validators and model types against the pinned action API. For an optional input, verify how the implementation handles an omitted or unknown value. Check the evidence for completion in diagnostics, progress events or the observable remote effect.
- lifecycle hook placement (before/after create/update/destroy) cannot observe/modify an object in an invalid phase or violate Terraform ordering assumptions;
- action side effects are idempotent or carry a safe duplicate/retry strategy; provider/API timeout after remote success has a defined outcome;
- context timeout/cancellation reaches API calls/pollers and does not leave detached operations silently running;
- progress events are truthful and bounded; “completed” means remote final state, not request accepted;
- polling handles terminal failure, transient state, not-found and deadline without infinite wait/thundering queries;
- diagnostics retain enough resource/action identity without leaking secrets;
- destructive/irreversible actions expose guardrails and cannot be retried blindly;
- tests exercise repeated invocation, failure/timeout, lifecycle placement and real/provider semantics where mocks cannot prove side effects.
