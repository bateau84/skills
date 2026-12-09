# Focused architecture writing exercises

These four generated-response exercises check the revised architecture methods against supplied document content. They are bounded observations from 9 December 2026. They do not establish improved human comprehension or a comparative advantage over the previous skills.

The methods and frozen cases are at [source revision 3df5219](https://github.com/bateau84/skills/commit/3df521928a37f2d3ac800d1811b83046e23dc9d3). The [execution manifest](manifest.json) records the exact dispatch messages, prompt and method hashes, and response hashes. The responses below are retained verbatim. Some contain temporary input links from the exercise environment. Their lasting inputs are the named prompt fields in the linked fixture files.

## Observations

| Exercise and input | Generated response | Parent inspection |
| --- | --- | --- |
| `Design-08` in [design cases](../../../skills/architectural-design/evals/evals.json) | [Separate the system explanation and export contract](extract-interface.response.md) | Uses the two supplied document homes, keeps the old interface anchor, and preserves caller scope, exact response values and the no-partial-file guarantee. The assembled check remains unexecuted. |
| `Design-09` in [design cases](../../../skills/architectural-design/evals/evals.json) | [Explain evidence and blocking uncertainty](explain-uncertainty.response.md) | Each excerpt explains its own evidence limits. Cancellation feasibility blocks the dependent choice. The settled notification path can proceed while installed delivery proof remains later work. A limited observation is not treated as universal proof. |
| `Decision-05` in [decision cases](../../../skills/architectural-decision/evals/evals.json) | [Keep a small representation decision bounded](small-decision.response.md) | Chooses JSON using the supplied trade-offs, keeps both formats viable, and proposes proportionate confirmation without introducing a design/specification bundle or claiming new tests ran. |
| `Spec-05` in [specification cases](../../../skills/architectural-spec/evals/evals.json) | [Preserve the late-notification condition](preserve-late-notification.response.md) | Retains unknown versus proven-invisible visibility, the delayed obligation, stable event identity, original failure time, exact fields and the distinction between adapter acceptance and recipient delivery. |

The parent compared each output with its accepted source and fixture criteria. No accepted-rule violations were identified in these supplied scenarios. This is a context-informed assessment by the change author. It is not an independent blind judgment or a measured readability score.

## Execution and limits

Each case ran once in a fresh child context using `fork_turns=none`. The child received the task-local prompt, the applicable revised practitioner method and access to the unchanged shared communication method. Expected answers, criteria, other outputs and the parent conversation were withheld from that context. Scope restrictions were instructions, with tools and a shared filesystem still available.

All children inherited the parent model. An immutable runtime model identifier was not independently exposed. The exercises used explicit method loading, so they do not test native skill discovery. They produced proposed text rather than applying a repository rewrite or exercising an installed platform. No old-revision comparison, repeated sampling or human reading trial was performed. Full host execution transcripts were not exported. The retained dispatches and generated artifacts are the available behavioral evidence.

The new cases remain uncalibrated for comparative effectiveness. Their outcome criteria are separate from heading and opening-order preferences. Existing fixtures were preserved unchanged.

## Repository checks

- Fixture validation passed with 681 cases across 129 skills and no provider calls.
- The 18 pre-existing cases in the three changed fixture files are unchanged.
- Every criterion in the four new cases is classified, with 36 outcome criteria and 4 conventions.
- The provider-free harness completed 194 tests, with 190 passing and 4 optional SDK checks skipped. Those SDK checks are required in the separate hosted reference workflow.
- `git diff --check` passed for the source changes.

The first harness invocation lacked its external runner and failed during setup. After checking out the repository's pinned runner revision `dbbbf2a0740aee7a9e9035cc14a785a9467b8fb1`, the complete available suite passed. No harness or runtime code was changed.
