---
name: design-implementation
description: Implement accessible, state-complete UI from a design specification. Use when building or modifying components or pages from agreed interaction, responsive, visual, and content requirements.
license: MIT
metadata:
  author: Bateau
  version: "2.1.0"
---

# Design Implementation

Translate the agreed design into working UI using the project's components, tokens, and framework conventions. No external design cookbook or theme plugin is required.

## Establish the contract

Read the relevant design and existing implementation patterns. Identify user goals, interactions, states, responsive behavior, accessibility, copy, and capability dependencies. Resolve material ambiguity before inventing user-visible behavior. Use `design-specification` for an incomplete handoff and `accessibility-implementation` for implementation mechanics.

## State completeness

Consider each reachable state; implement the ones meaningful to the component rather than forcing every element into a fixed quota:

| State | Treatment |
| --- | --- |
| Default | Clear purpose, label, and affordance |
| Hover | Additional feedback only where hover is available |
| Focus | Visible keyboard focus and sensible focus order |
| Active | Truthful pressed/selected feedback |
| Disabled | Explain unavailability when needed; native semantics or correctly enforced ARIA behavior |
| Loading | Prevent accidental duplicates, expose progress, and retain a readable label |
| Error | Identify the problem and recovery action; associate field errors with their inputs |
| Success | Confirm hidden effects where needed; avoid redundant or prematurely dismissed feedback |
| Empty/interrupted/stale | Explain what happened, what remains, and how to continue |

Do not rely on color alone. Use native controls where possible. Preserve user input and focus appropriately through async transitions.

## Preserve the behavioral contract in code

Trace accepted states, events, transition conditions, rejected actions, and invariants into an identifiable implementation owner. When several controls change together or asynchronous results can invalidate later actions, a pure transition function or reducer can keep those decisions coherent. Use the project's existing mechanism when it already provides this boundary.

Keep decisions separate from rendering and effect execution. Handlers or existing adapters perform requests, navigation, and focus changes, then feed relevant results back into the model. Derive labels and action availability from authoritative state instead of synchronizing redundant flags. Keep independent toggles and inputs local; preserve state already owned by a router, form, query cache, or established store rather than creating a competing owner. Use `typescript-common-practice` for concrete TypeScript transition patterns.

## Responsive behavior

- Test at narrow widths, zoom, long content, and alternate input modes.
- Use content-driven breakpoints and flexible sizing rather than fixed device assumptions.
- Avoid accidental horizontal overflow; fix its cause instead of globally clipping meaningful content or focus indicators.
- Allow labels and controls to wrap when needed for localization or zoom.
- Use dynamic/small viewport units and safe-area insets when the surface requires them.
- Verify layout changes preserve task completion and reading/focus order.

Use `web-ui-design` or the relevant surface skill for deeper guidance.

## Motion and asynchronous feedback

Motion should clarify, guide, or confirm, and respect reduced-motion preferences. Every hover affordance needs a keyboard equivalent. Use optimistic updates only when failure can be detected and state truthfully restored; define pending, rollback, retry, and cancellation behavior.

For irreversible actions, distinguish immediate feedback from completed effect. Show a prompt pending state, prevent duplicate submission, and announce success only after authoritative confirmation. Restoring a row in a client cache does not undo a server deletion. Use an accepted confirmation or reversible waiting period when the design provides one; never invent a working Undo when the backend cannot restore the data. If a material design choice remains unsettled, identify it and provide the safe pending/error path without presenting a speculative interaction as accepted. A timeout can leave the outcome unknown: reconcile it through the available read path before claiming either success or restoration. Move focus after confirmed removal only when the removed row owned focus; do not steal focus from someone who moved on while the request was pending.

## Components, tokens, and copy

Reuse existing components and documented design tokens. If a component catalog is present, load only relevant examples. Add or adjust tokens through project conventions; do not assume append-only themes or mandatory source-file stamps.

Follow the handoff's links from references to accepted decisions. Inspect relevant source and behavior before adopting an external component or effect; check current access, reuse conditions, dependencies, and fit with the project's stack. Preserve the existing language, semantics, states, and accessibility behavior when adapting it. For native GUI and TUI work, use native or terminal evidence and conventions rather than imposing a web component. A catalog entry, optional MCP integration, or suggested asset does not authorize installation, a new dependency, or a design-system replacement.

Use specific action labels and self-contained link text. Errors should state what happened and what the user can do without blaming them. Never fabricate product capabilities or metrics; use agreed content or explicit placeholders.

## Verify the implemented experience

Exercise the real interaction path, keyboard navigation, focus transitions, error/recovery states, and relevant responsive conditions. Use available browser, terminal, or desktop tools; record actual observations and unverified limits. Compare the result with the design, not just a screenshot. Use `design-validation` for a fuller experience check.

Where transitions were modeled, check representative event sequences and invariants, including rejected actions and recovery. Checks of pure decisions do not establish that rendered controls, effects, and focus are correctly wired; verify those boundaries through the actual interaction as well.

When the handoff includes a chosen composition, compare the built view or transcript with its representative example using the same content. Check what someone sees first, what stays grouped, and where supporting evidence is available. Matching the tokens can still turn a chronological report into a wall of equally prominent cards. Preserve the specified relationships while adapting the details to the surface and available space.

Inspect graphics at their intended size and background in the real experience. Check effects and transitions through actual motion, including interruption and reduced-motion behavior where relevant. Report unavailable observation separately from confirmed implementation fidelity.

## Boundary and verification

Not for deciding a new interaction design or independently defining accessibility conformance. Implement the accepted design; use `accessibility-implementation` for concrete keyboard, focus, announcement, reflow and target-size checks under the selected WCAG level. Verify the actual rendered states rather than declaring a checklist completed from source alone.
