---
name: accessibility-implementation
description: Use when designing, implementing, or reviewing user interfaces, web components, dialogs, or any code that produces visual or interactive output — when keyboard navigation, screen reader support, or WCAG 2.2 AA compliance could be affected by implementation choices.
license: MIT
metadata:
  author: Bateau
  version: "2.0.0"
---

> Cross-cutting accessibility guidance for design, implementation, and review. Apply the parts relevant to the current task; no agent-specific hooks are required.

## When to load

- **Designer** — producing a Design Spec with any user-facing UI
- **Implementer** — implementing components, pages, forms, or interactive flows
- **Reviewer** — auditing a PR that touches HTML, JSX, or any UI code
- **Problem** — investigating a reported a11y incident

## The 8 non-negotiables

1. **Use native `<dialog>` + `showModal()`.** You get focus trap, Escape, and inert background for free. Do not build a modal from `<div>` unless you have a reason that survives a 5-minute audit. (Native `<dialog>` has implicit modal semantics — do NOT add `aria-modal='true'`; the browser handles it.)

2. **Give focus a destination.** On open, move focus into the dialog. On close, return focus to the invoking control if it still exists, or to a logical next control when the action removed it.

3. **Never `autoFocus` a destructive action.** Delete, Remove, Reset dialogs must deliberately focus the least destructive control (normally Cancel) or an appropriate focusable introductory element. Leaving focus unspecified is not safe: `showModal()` can focus the first focusable element, including Delete. autoFocusing Delete means a screen-reader user who hits Enter reflexively destroys their data. Destructive buttons must specify the object: "Delete account" not "Delete".

4. **ARIA fills gaps semantic HTML cannot.** `aria-labelledby` and `aria-describedby` on dialogs. `aria-live` for state changes. `aria-expanded` for disclosure widgets. If semantic HTML covers it, do not add ARIA.

5. **Every mouse interaction needs a keyboard equivalent.** Backdrop click to close = close button or Escape. Drag-to-reorder = keyboard alternative. Hover-to-show = focus-to-show. If you cannot describe the keyboard path, it is not accessible.

6. **Focus must be visible.** Override `outline: none` only if you replace it with a `:focus-visible` style that meets 3:1 contrast. A focus ring is a feature for keyboard users, not a design flaw.

7. **Respect `prefers-reduced-motion`.** Any animation >150ms or any parallax/motion must have a `no-preference`-only version. No exceptions.

8. **In forced-colors mode** (Windows High Contrast), use `forced-color-adjust: auto` on borders/icons and let the system palette drive the color.

## Triage

Start with the changed user journey. Trace its keyboard path, accessible names, focus and feedback, then check the applicable contrast, motion and presentation requirements. Prioritize a barrier that prevents completing the task and preserve the other applicable requirements.

## Rationalization table

| Excuse | Reality |
| --- | --- |
| "It's a simple modal" | A modal that drops focus on close is broken, not simple |
| "It works for the mouse user" | 15-20% of users rely on keyboard or assistive tech |
| "ARIA covers it" | ARIA on top of wrong HTML compounds the problem |
| "We'll add a11y in a follow-up" | The follow-up never comes |
| "The user can see it" | 8% of men have red-green color blindness. Never rely on color alone |
| "Outline ruins the design" | A focus ring IS the design for keyboard users. Replace it, never delete it |

## Verify the changed interaction

- Follow the keyboard path through changed controls. Check tab order, visible focus and accessible names, including for icon-only actions.
- For a dialog, verify its announced title, initial focus, keyboard dismissal and return destination. In a destructive dialog, verify that the least destructive action or introductory text receives initial focus.
- For changed content and forms, check labels, image alternatives and meaning conveyed without color alone. Use the relevant screen reader, zoom, motion or forced-colors settings to check the affected behavior.
- Preserve regression coverage for distinct keyboard and focus behavior, reusing existing tests where they exercise the changed path.

## Cross-references

For accessibility incident observability, load the `observability` skill. For TDD with ARIA assertions, load the `test-driven-development` skill.
