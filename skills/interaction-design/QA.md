# interaction-design Quality Assurance

Adversarial validation for any agent. Assume competent production and normal review; attack residual false confidence without inventing new requirements.

## QA criteria

Critic attacks the state machine: repeat an action before the previous response, fail halfway, cancel during work, change context while loading, lose/recover focus, use keyboard only, and attempt recovery from every material error.

Compose individually valid transitions: let an older response arrive after a newer request or a context change. Check that it cannot revive an obsolete selection or report completion for the wrong task. A correct arrow in isolation can still violate the interaction's invariant in sequence.

Block when a required scenario has an ambiguous/impossible transition, a destructive action is unsafe, the UI can signal success while work failed, users can become trapped in a mode/state, or recovery cannot reach a valid state. Do not block for missing irrelevant generic states or aesthetic treatment owned by visual design.

## QA depth

Increase depth with state-transition count, asynchronous/concurrent events, destructive consequence, modal/mode behavior, input modalities, long latency, and cross-surface handoffs.
