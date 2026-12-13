---
name: software-engineering
description: "Baseline engineering discipline for changing software. Use when authoring or editing application and library code, services, CLIs, APIs, scripts, tests, build logic, generators, migration code, infrastructure-as-code, or code-bearing configuration, including one-line fixes, refactors, algorithms, and code deletion. Not for docs-only, research-only, design-only, commit-only, PR-only, or technical operations that do not change program-bearing source. Combine with task-relevant language/framework/domain guidance."
license: MIT
metadata:
  author: Bateau
  version: "1.6.0"
---

# Software Engineering

This is the baseline discipline for changing software. It does not replace language, framework, testing, security, observability, Git, or domain skills. Load those when the task needs them.

## Core rules

- **Correctness first.** Clever code that is wrong has no value. Verify the defining behavior, important edge cases, failure paths, and compatibility obligations that actually apply.
- **Prefer the smallest complete solution.** Solve the accepted problem fully with the least new mechanism. Do not add speculative abstractions, extensibility, compatibility layers, feature flags, scaffolding, or TODO architecture for imagined future work.
- **Deletion beats coexistence.** When a replacement makes implementation obsolete, remove the obsolete path once its remaining uses are checked. Do not keep dead code "for later."
- **Make intent explicit.** Names, interfaces, state transitions, errors, and important decisions should reveal what the code means without requiring archaeology.
- **Fail visibly.** Surface and preserve actionable errors. Do not silently swallow failures, convert them into success, or hide partial failure behind fallback behavior unless accepted semantics explicitly require that behavior.
- **Respect accepted authority.** Implementation realizes accepted product, design, specification, security, lifecycle, and architecture meaning. It does not invent missing meaning.

## Enforce domain meaning

A successful type, schema or parse check establishes only the properties it
actually encodes. Preserve accepted identity, relationship, lifecycle and
authority rules at the operation that owns the state change or effect. Check
relevant alternate callers and concurrent changes; do not rely on every caller
remembering a preflight protocol. Distinguish trusted current facts from supplied
claims, and preserve the accepted rejection and partial-failure behavior.

For a consequential rule, use a structurally valid counterexample and a nearby
permitted case to test the distinction. Use `semantic-validation` for deeper
analysis when the rule spans state, authority, time or evidence. Ordinary changes
with no such question do not need an extra modeling step.

## Comments, obligations, and workarounds

Treat comments as clues about intent and constraints, not proof that an implementation is correct. This is **not** a no-comments rule.

- Let code, names, types, and tests explain *what* happens. Keep comments where *why* matters and cannot reasonably be expressed there: non-obvious invariants, concurrency or security reasoning, external protocol constraints, and compatibility decisions. Preserve required public API documentation, licenses, and language-specific comment conventions.
- A `TODO`, `FIXME`, explanatory placeholder, or comment calling a workaround "temporary" does not satisfy an accepted requirement. Implement and verify required behavior. If it cannot be completed within authorized scope, explicitly report the unmet obligation, consequence, evidence, and appropriate owner; do not delete the marker or report completion to conceal the gap.
- Before copying or removing a comment-backed delay, retry, fallback, skipped check, or other workaround, verify the original constraint and trace the actual behavior. Fix the underlying cause when it is in scope and authorized. An existing explanation is neither approval of the pattern nor permission for unrelated redesign.
- Remove obsolete or misleading comments after the corresponding code is corrected. Preserve necessary rationale in a focused comment or an appropriate contract or decision record, with a traceable reference when useful. Deleting comments alone is not a root-cause fix.
- When implementation changes require substantive documentation work, use `technical-communication` to keep supported behavior and lasting limitations distinct from work progress. Preserve unresolved findings and verification work in their operational home before removing annotations; keep claim-relevant evidence references and do not turn accepted intent into a claim of shipped behavior.
- Comment counts and TODO counts may help identify review candidates, but neither is a correctness metric or a basis for blanket deletion.

## Deep modules and information locality

Prefer **deep modules**: substantial behavior behind a small, stable interface.

The interface is **everything a caller must know to use the module correctly**. This includes not only functions and parameters, but also required ordering, invariants, state transitions, error modes, configuration, and other protocol knowledge.

- **Depth is a property of the interface, not implementation size.** A large implementation composed from many internal modules can still present one small external seam.
- **Hide coordination, not only code.** If callers must perform the same multi-step sequence, track internal state, understand lifecycle rules, or preserve invariants themselves, that complexity is part of the interface. Prefer moving that protocol behind the module.
- **Prefer outcome-oriented operations over mechanism-oriented choreography.** Let callers state what they need; let the owning module perform the required transitions, validation, recovery, and bookkeeping when those mechanics belong together.
- **Watch for repeated orchestration.** If several callers must know `A → B → C`, inspect B's state, recover through D, then retry C, consider whether that sequence should become one deeper operation.
- **Keep behavior that changes together close together.** A rule should ideally have one owning implementation rather than being reconstructed across callers.
- **Keep implementation detail behind the narrowest useful boundary.**
- **Avoid shallow indirection.** Wrappers, managers, factories, helpers, adapters, or interfaces that mostly forward calls without hiding complexity add surface without adding leverage.
- **Do not split one behavior across many files or modules merely to make pieces smaller.**
- **Use the deletion test.** If removing a seam forces callers to absorb meaningful coordination, decisions, invariants, or protocol knowledge, the seam is hiding useful complexity. If callers can use the underlying capability correctly with no material new knowledge or choreography, the seam may only be pass-through indirection.
- **Treat the interface as the primary test surface.** Important behavior should normally be verifiable through the same seam callers use rather than by reaching through it into implementation details.
- If a small behavior change requires tracing unrelated layers or widespread implementation knowledge, first consider whether the module boundary is too shallow or the information is too scattered.
- Preserve an existing good boundary rather than introducing a new abstraction simply because the change touches it.
- Do not introduce speculative seams merely for architectural neatness. A seam should hide real complexity, isolate meaningful variation, or improve locality.
- A boundary can earn its place with one implementation when it hides cohesive coordination or owns a real rule. The implementation count alone does not establish its value.

A short function or small file is not automatically simple. Likewise, a module containing substantial internal machinery can be simple to use when callers only need to understand a small, stable contract.

## Keep the code easy to change

Strategic programming means making bounded design investments so the code remains easy to change. Use this method when accepted work exposes duplicated rules, repeated caller coordination, hidden dependencies, or recurring workarounds. When the existing design fits the change clearly, implement directly; no refactor or alternatives report is required.

When a change also alters autonomy, permissions, billing, retention, shared meaning or human control, use `technology-impact` to examine its wider consequences if available. Otherwise surface those consequences to their existing decision owners. Routine behavior-preserving preparation does not require this assessment.

1. **Ground the difficulty.** Inspect the affected rule, callers, and constraints. Distinguish a problem in current work, preparation for accepted upcoming work, and an imagined future feature.
2. **Compare the useful paths.** Consider direct implementation and the smallest preparation that removes the difficulty. Judge complexity across the affected behavior, not only the immediate diff. Include preparation, review, verification, migration risk, and delayed delivery. Direct implementation or deliberate deferral can be sound when accepted guarantees still hold.
3. **Keep decisions within authority.** Make ordinary internal design and local refactoring choices within the task. Route substantive changes to shared contracts, component responsibilities, persistence, or product meaning to their owner. A refactor preserves observable behavior; changed success, failure, retry, or cancellation meaning is a behavioral decision.
4. **Preserve and verify.** Separate behavior-preserving preparation from the intended functional change so tests and review can distinguish them. Reuse relevant checks and add evidence for material gaps, including failure, ordering, and compatibility behavior where applicable. Do not rewrite correct expectations merely to fit a new structure.
5. **Stop at useful preparation.** Stop when the accepted change can be implemented clearly. Check consumers before removing superseded paths. Do not finish an imagined future architecture or expand into unrelated cleanup.

For a material choice, use the existing result, PR explanation, or decision record: concrete difficulty, chosen path and reason, immediate benefit versus conditional future benefit, preservation evidence, and a useful revisit trigger when deferring. A recorded concern remains unresolved; it cannot make unmet required work complete. No extra stage, report, or fixed refactoring budget is required.

## Tests and honest green

Tests are part of implementation when behavior changes.

- Inspect affected tests and assertions before adding cases. Add or extend protection for changed behavior and credible regressions; an existing discriminating test can already cover a bug.
- Test the defining behavior before exotic cases.
- Maintain tests with the code: consolidate redundant protection or retire obsolete cases while preserving accepted behavior and meaningful boundary evidence. Prefer the least costly adequate test; include execution frequency, reliability, and maintenance in material choices.
- Prefer real inputs through the real code path. Mock external boundaries when needed; do not mock away the behavior being verified.
- A test that passes because expected pipeline output was hand-injected, the component under test was bypassed, the hard case was skipped, or the assertion was weakened is not evidence of correctness.
- Do not claim build, test, lint, security, runtime, or integration success without observed evidence.
- Use focused checks while editing, broaden for affected risks and required gates, and reuse applicable recorded evidence instead of repeating expensive checks mechanically. Do not skip assigned verification or replace independent review with someone else's verdict.
- Load `test-driven-development` for test-first implementation or shared test selection, consolidation, and lifecycle guidance; load the applicable language testing skill for mechanics. A trivial change does not need an elaborate test process.

## Errors and operational visibility

Operational behavior should be diagnosable at the boundary where it matters.

- For runtime boundaries, important decisions, retries, external calls, state transitions, and failure paths, add structured signals that let an operator understand what happened.
- Prefer useful, bounded signals over logging everything. Pure local computations do not need artificial telemetry.
- Use logs for discrete events and failure context, metrics for aggregate health/volume/latency, and traces when cross-boundary causality matters.
- Load an applicable observability skill when the task introduces or materially changes operational behavior.

Observability is part of behavior when operators depend on it; it is not decorative instrumentation added after the feature.

## Change hygiene

Keep the change easy to understand, review, revert, and maintain.

- Follow established repository conventions unless the task intentionally changes them.
- Keep unrelated cleanup out of the change. Local cleanup that directly removes complexity introduced or exposed by the change is appropriate.
- Do not edit generated output directly when the source generator owns it.
- Do not preserve obsolete compatibility by default. Preserve it only when an accepted contract or migration obligation requires it.
- Before declaring the implementation done, inspect the resulting diff for accidental complexity, duplicate paths, dead code, stale comments, and missing tests.

## Scratch and work directories

Choose a workspace's lifetime before creating it. These definitions apply even without a particular agent configuration or workspace plugin:

- **Scratch** is disposable data for a bounded operation, such as a checkout used only to run a targeted test. Preserve the required result, then remove the task-owned directory as soon as its users and processes finish, including after failure or cancellation.
- **Work** is state needed to continue an unfinished task, such as a development worktree or investigation evidence. Keep it across turns, subagent exits and restarts. Remove it when its owning work is complete and required changes, commits and evidence have a durable home.

Use the host's discovered workspace capability when available and place outputs inside its returned allocation. Only when that capability is absent, use `AGENT_WORKSPACE_ROOT`, or `${XDG_DATA_HOME:-$HOME/.local/share}/agent-workspaces`, with `scratch/` and `work/` beneath it. A denied or failed allocation is not permission to bypass the manager. Verify the actual filesystem is suitable and has capacity; the path alone does not establish disk backing. Do not silently fall back to `/tmp`, place ad-hoc folders directly in the home directory, or evict unfinished work when storage is full. Keep the owner, purpose, exact path and cleanup condition in the existing task record or handoff; no particular service is required.

Classify by what may be lost, not by whether a directory is a clone or Git worktree. If useful work emerges in scratch, retain or move it before releasing scratch. A session ending, an old timestamp, or a clean `git status` does not establish safe deletion: check other users, needed ignored/untracked files and local-only commits. Remove Git worktrees through Git's worktree operation. Before returning, resolve every created workspace as removed, retained with an owner and reason, or blocked with the next cleanup action. Delete only directories owned by this task; report an unresolved cleanup accurately.

When subprocesses need temporary storage, scope `TMPDIR` and tool-specific output/cache settings to the owned operation. Reusable shared caches have a separate eviction policy; do not remove them as if they belonged to one task.

## Commits and pull requests

Commits and PRs are engineering artifacts, not afterthoughts.

- When the task includes creating commits, load `git-commit-discipline` before committing. Keep commits coherent, reviewable, and independently understandable.
- When the task includes creating or updating a pull request, load `pr-educational-body` before composing the PR body. Explain why the change exists, the conceptual delta, the important implementation concerns, and observed verification.
- Do not mix unrelated work into a commit or PR simply because it is nearby.

The detailed commit and PR formats live in those skills; do not duplicate them here.

## Definition of Done and completion

Use the project's applicable **Definition of Done** as the shared quality baseline, alongside the assignment's outcome-specific acceptance criteria. The rules above supply engineering discipline; they do not create unaccepted features or universal numeric targets. Understand the parent outcome, bounded responsibility, and evidence needed to finish before expanding implementation. The existing request and repository rules can provide this contract without a named DoD document. Match the delivery boundary to the assignment; PR completion does not imply merge or deployment authority.

Use the accepted request, plan or responsible caller's allocation of quality and proof obligations. Independent review may belong to a later reviewer even though it is mandatory in the shared Definition of Done. Complete the implementation assignment when its own allocated criteria, tests, documentation and other quality obligations are evidenced; report the pending review and its owner without treating it as either satisfied or a blocker to that local handoff. The parent remains incomplete until every obligation required at its acceptance boundary is satisfied. Do not unilaterally move an assigned failing or unavailable check downstream to claim DONE; clarify material allocation gaps with the responsible owner while continuing independent work.

Before returning implementation work, ask:

1. Does the code implement the accepted behavior, including important failure and edge cases?
2. Is there a smaller complete solution across the affected behavior, and did any preparation remove a concrete difficulty without expanding beyond its purpose?
3. Did the change leave obsolete code, duplicate paths, speculative scaffolding, or shallow indirection behind?
4. What must a caller know to use this correctly? Are ordering rules, lifecycle/state mechanics, invariants, recovery, or repeated orchestration leaking through an interface that should own them?
5. Are errors surfaced and operational signals appropriate to the behavior?
6. Do tests exercise the real behavior and explain why the result is green?
7. Is the resulting diff focused and understandable?
8. If committing or opening a PR is in scope, were the dedicated Git/PR skills loaded?

Report completion only when the outcome and quality obligations allocated to this assignment have current, sufficient evidence. Name the evidence and its limits; a passing local test cannot stand in for required integration proof at either the local or parent boundary. If work or proof allocated to this assignment remains, preserve completed work and report a partial or blocked result with the exact unmet condition and next useful step. Mandatory downstream work stays open at the parent boundary; local DONE neither satisfies nor waives it. Use the host's existing result format. A session ending or a recorded deferral is not completion.

Once the contract is satisfied, stop. A concrete in-scope defect or credible material risk to accepted behavior warrants correction or the smallest decisive check; optional refactoring, speculative hardening, and unrelated baseline failures do not automatically extend the task. Report useful follow-up separately without implying authorization. Reopen completed work for a relevant change or new counterevidence, not repeated preferences or an imagined stronger guarantee.

## Evaluation

Optional maintainer exercises: [decision cases](evals/evals.json) test judgment, while the [two-change artifact exercise](evals/artifact-workflow.md) examines actual edits and a fresh recipient's follow-up work. Neither is required during normal implementation. Fixtures and proposed checks are not executed results.
