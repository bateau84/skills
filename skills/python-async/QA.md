# python-async Quality Assurance

Adversarial validation for any agent. Assume competent production and normal review; attack residual false confidence without inventing new requirements.

## QA criteria

Choose a cancellation point where ownership or effects change, such as after a remote request is accepted but before its result is recorded, or while resources are being released. Check what happens to the effect, sibling tasks and cleanup. Probe a slow consumer, a shielded timeout or blocking work when it exercises a different failure in the actual schedule.

Block when a plausible schedule/cancellation can violate a mandatory invariant, leak unbounded work/resources, duplicate protected side effects, or make the service unresponsive. Choice of async construct is non-blocking when lifecycle semantics are sound.

## QA depth

Increase depth with task fan-out, background tasks, nested timeouts, queues/backpressure, external side effects, async resource management, and consequence of cancellation/duplicate work.
