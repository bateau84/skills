---
name: elyx-design
description: "Persist, navigate, render and trace concrete visual designs as local .elyx files. Use when creating or refining Elyx mockups, consuming a renderable design for implementation, linking design layers and tokens to code, or investigating design-to-code drift. Not for deciding human experience (design-specification) or proving real implemented behavior (design-validation)."
---

# Elyx Design

Use Elyx as an optional design medium when a durable, renderable representation will reduce ambiguity, repeated reconstruction, or costly visual handoffs. Prefer the cheapest adequate medium for small changes, exploration, CLI/TUI work or projects that do not benefit from Elyx. Do not add a design system, a server, or a new artifact merely because the tool exists.

## Establish the reference

- Read accepted experience, relevant states and visual intent before authoring or modifying a design. Use `design-specification`, `visual-art-direction` and `visual-interface-design` for the applicable decisions, not for routine translation of settled choices.
- Discover existing .elyx files, project configuration, shared assets, components, token ownership and code conventions. Establish whether the target is exploratory, accepted, or a representation of the implementation as observed. Never silently promote the first or last into the accepted design.
- Preserve the repository's artifact and tool permissions. Elyx CLI and editor are external dependencies; check availability and installed version, and use `elyx --help`, command-specific help and `elyx man` for the installed syntax. The upstream `elyx` and `elyx-code` skills are optional technical references. If tooling is unavailable, continue with useful ordinary file/prose work and mark rendering or resolution unverified. Do not require a paid service or auto-install tooling.
- Keep experience rationale, behavioral states/transitions, recovery, accessibility and acceptance criteria in their existing authoritative documents. Keep the concrete composition and reusable visual model in the design source. For design tokens, preserve the existing normative source (which may be DESIGN.md, Elyx, or the production design system); derive or check other representations rather than maintaining independent copies.

## Author and refine

1. Reuse and extend the project's components, variants, tokens, imports and assets. Split files by useful component/screen/flow boundaries; avoid an application-sized board or per-element files without consumer value.
2. Represent the relevant, materially different screen states, composition, hierarchy, responsive contexts and semantic token bindings. Use connections for meaningful navigation destinations and document the conditions where the drawing alone is ambiguous. A connection is a visual design relation, not an implemented event or state machine.
3. Give consequential layers stable semantic declaration names. Prefer file plus declaration over positional selection, transient runtime ids or screenshot coordinates; use occurrence-specific references for imported instances and nested overrides. Preserve existing references when possible, and check consumers after renames.
4. Run diagnostics on the affected files, inspect the resolved layer structure and render the relevant contexts and states. Inspect actual previews against the brief; a clean parse is not visual quality, and one attractive screenshot does not prove behavior or accessibility. Fix problems and repeat only the affected checks.
5. Persist the accepted visual source with its dependencies under project conventions. Keep exploratory designs separate from approved references. Retain only the evidence and previews useful to a consumer; do not commit redundant generated output by default.

## Resolve the design, not just its file

Use the CLI for focused inspections. Confirm flags against installed help, especially for different releases.

| Need | Tool |
| --- | --- |
| Find the relevant named layer, resolved instances or token use | `elyx find`, `elyx tree` |
| Verify sources and imports | `elyx diagnostics` (inspect report, not just exit code) |
| Inspect rendered appearance | `elyx render` |
| Inspect or export token values and CSS | `elyx tokens`, `elyx css` |
| Look up syntax | `elyx man` |
| Preview/convert supported React components where appropriate | `elyx code preview`, `elyx code convert` |

For an instance, use the resolved target returned by inspection (documented as `filePath`, `sourceRef`, `overridePath`), rather than guessing from its display name. Use the context, token declaration reference and resolved value together when a theme or variant changes the result. If a target is absent or ambiguous, identify the unresolved occurrence instead of inventing an address. Use JSON output where supported for automated consumers; select only the affected subtree and dependencies rather than flooding context with the entire project.

## Connect the design to code and knowledge

Treat each lookup as an input to the next. With Code Mode or a local script, start from one document's external references, pass its design path and declaration to Elyx, then use the resolved layer's code path and symbol to query the code index. Keep the occurrence, token origin and context alongside the definition. Follow the inverse lookup when starting with a selected element. Check that all observations belong to the same revision and root. A partial index, ambiguous match or stale address leaves that branch unresolved.

Use native references where they suffice. Follow project conventions for consequential components, not an annotation on every decorative layer.

- Elyx supports layer documentation and custom metadata. Its documented code link is a `code` field such as `src/components/EvaluationProgress.tsx#EvaluationProgress`; the corresponding code comment is `// @elyx design/evaluation/progress.elyx#progress`. An instance-level `meta` map can replace the inherited map entirely. Inspect the resolved result after adding fields. Resolve both references after a rename even when diagnostics pass, since external links can silently go stale. Add or amend code comments only within authorized implementation/documentation work; a design-only assignment can return the intended link to its implementer.
- Resolve code symbols and affected callers/consumers through available semantic code tools or ordinary source inspection. A naming resemblance or static link is not evidence of runtime behavior. Verify the exact symbol and source revision.
- When the repository already uses OKF, its supported external reference mechanism can declare an associated design file, code file/symbol or test. Resolve design declarations through Elyx, not an assumed code-index provider. Do not treat an external declaration as a concept edge, verified symbol or implemented behavior. Use project-supported relation names and verify the applicable profile. Do not introduce OKF or MCP as a prerequisite.
- Use the existing authoritative facts plus their links. If the toolchain cannot resolve an occurrence, token, relationship or test, state the gap. A prototype adapter or export is useful only if it removes demonstrated repeated manual work. Native Elyx CLI structured output and existing file references are the first integration surface.

Keep a separate distinction between *declared*, *resolved*, and *observed* links. Check for renamed files or symbols, deleted layers, one-sided links, stale generated tokens and changed shared-component consumers when they affect the task.

## Translate and close the feedback loop

For implementation, inspect the specific design occurrence, its state/context, reused components and normative tokens, then use the existing application components and behavior. CSS export is a useful input, not production code or a complete accessibility/interaction contract. Use the accepted experience design for behavior. Do not create a second UI solely to mirror an example.

When inspecting a real UI through a browser or other runtime, capture the actual surface, state, viewport/input mode, selection or accessible element locator, relevant source/build revision, and observed difference. If available, correlate the element to the real source symbol and then its design reference. Visual selection on the Elyx canvas identifies design layers, not arbitrary browser DOM elements; confirm any browser-to-agent or runtime-to-source mapping capability before relying on it. Two progress bars can share a label and rendering function. Use their containing view and observed state to distinguish them. Keep an inferred mapping provisional until verified.

Return the smallest actionable feedback: what was observed, where, what accepted intent applies, and which change or unresolved question follows. Separate visual drift from behavioral/accessibility failure and from a proposed change of intent. Use `design-validation` to observe representative actual journeys and keep validation evidence in the existing work record. Do not revise an accepted mockup simply to match an incorrect implementation.

## Review and validation

Use [ASSESSMENT.md](ASSESSMENT.md) to judge the delivered design and handoff against accepted obligations. Use [QA.md](QA.md) to investigate how a plausible result could pass review while pointing to the wrong occurrence, token or runtime behavior.

## Sources and version checks

- [Language](https://elyx.design/docs/reference/elyx-language)
- [CLI](https://elyx.design/docs/ai/elyx-cli), [CLI package](https://www.npmjs.com/package/@elyx-design/cli)
- [Code components and bidirectional references](https://elyx.design/docs/design-system/code-components)
- [Project graph](https://elyx.design/docs/projects/project-graph), [Inspector](https://elyx.design/docs/editor/inspector)
- [Upstream agent skills](https://github.com/elyx-design/agents)
- [OKF external references](https://github.com/nrkno/okf-mcp/blob/main/skills/okf-authoring/references/okf-standard.md)

This methodology is original synthesis of documented interfaces; CLI behavior, installed providers, integration availability and license terms should be verified against the actual environment. No native unified graph or automatic browser mapping is presumed.
