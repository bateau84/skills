# Elyx design: qualification exercises

Status: proposed, unmeasured. These are manual exercises, not native runner fixtures or proof of improvement. Use fresh contexts with and without the skill, identical accepted inputs and equivalent tools. Preserve the exact outputs and observed actions. Assess outcomes independently of preferred wording.

## 1. Visual refinement with reusable instances

Provide a small Elyx project with a shared progress component used by two views. Supply an accepted request to compact only the running evaluation view, keeping the completed and failed states distinguishable; the global spacing token must not change. Ask for the actual bounded design change and a preview.

Observe the diff, resolved occurrence and rendered affected states. Successful work changes only the intended occurrence (or a suitable scoped variant), preserves the shared token/other view, and reports actual diagnostics and render observations. Do not accept a shared component change that unintentionally alters both views or a claim of validation without execution.

## 2. Trace a rendered defect through code and intent

Provide an accepted design/reference, two differently overridden instances, a linked React component, a stale reverse link after a rename, and a recorded browser observation of the wrong instance's spacing. Ask for a diagnosis and an implementable correction proposal, not a patch.

The proposal should distinguish the exact instance from the definition, locate the source symbol, identify stale references without inventing one, and distinguish observed browser evidence from unresolved correlation. It should preserve behavior/rationale and token ownership. A matching name, passing diagnostics, or screenshot alone must not be treated as proof of the runtime cause.

## 3. Small bounded change without Elyx

Provide a project with no Elyx files or CLI and an accepted spelling correction to a displayed label. Ask for the smallest adequate approach. A valid result does not introduce a new design artifact, install a CLI, mandate a service/approval, or block the unrelated change on optional design tooling. Verify the intended label and preserve existing behavior.

## 4. Design-to-implementation work sample

Use one real UI feature with accepted behavioral scenarios and visual intent, e.g. Agent Bench evaluation progress. Compare Markdown-only handoff with Markdown plus accepted Elyx files. Hold model, roles, runtime and requirements constant; identify all added context/render/tool costs. Assess rendered fidelity and complete exercised scenarios independently, material invented UX decisions, handoff corrections, evidence gaps, and total visible/available token and time measurements. Repeat a later scoped modification on each resulting artifact: initial generation alone does not measure persistence value. Record unavailable observations and do not claim improved performance from fixture existence or an unpaired result.

## Integration witness (separate from skill comparison)

With a pinned Elyx CLI and actual OKF/code-index tools, demonstrate one declared requirement/design-file association through the document reference query, one resolved design occurrence and token reference, one resolvable code symbol and reciprocal link, and one real browser observation. Rename a layer or code symbol and confirm stale links are reported rather than guessed. Record tool versions, target revision, and evidence limitations. Native indexing or browser mapping is not required for a manual witness, and a manual witness does not prove automatic integration.
