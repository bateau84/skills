---
name: elyx-design
description: "Persist, navigate, render and trace concrete visual designs as local .elyx files. Use when creating or refining Elyx mockups, reusing React components on the canvas, consuming a renderable design for implementation, inspecting designs via elyx-mcp, linking design layers and tokens to code, or investigating design-to-code drift. Not for deciding human experience (design-specification) or proving real implemented behavior (design-validation)."
---

# Elyx Design

Use Elyx as an optional design medium when a durable, renderable representation will reduce ambiguity, repeated reconstruction, or costly visual handoffs. Prefer the cheapest adequate medium for small changes, exploration, CLI/TUI work or projects that do not benefit from Elyx. Do not add a design system, a server, or a new artifact merely because the tool exists.

## Establish the reference

- Read accepted experience, relevant states and visual intent before authoring or modifying a design. Use `design-specification`, `visual-art-direction` and `visual-interface-design` for the applicable decisions, not for routine translation of settled choices.
- Discover existing .elyx files, project configuration, shared assets, components, token ownership and code conventions. Establish whether the target is exploratory, accepted, or a representation of the implementation as observed. Never silently promote the first or last into the accepted design.
- Preserve the repository's artifact and tool permissions. Elyx CLI and editor are external dependencies; check availability and installed version, and use `elyx --help`, command-specific help and `elyx man` for the installed syntax. The upstream `elyx` and `elyx-code` skills are optional technical references. If tooling is unavailable, continue with useful ordinary file/prose work and mark rendering or resolution unverified. Do not require a paid service or auto-install tooling.
- Read `DESIGN.md` where present for visual identity, principles, rationale and any values it governs. Use `.elyx` for concrete compositions, occurrences and representative states. A rendered example cannot silently revise a design rule. Flag conflicts with accepted intent and identify which source needs a decision.
- Keep behavior, recovery, accessibility and acceptance criteria in their existing specifications. For each shared value, follow the project's authoritative source (`DESIGN.md`, Elyx or the production design system). Derive or check other representations. Avoid copying the same rules and values into every artifact.

## Reuse existing React components

In a trusted React project, try the existing export before redrawing it. Opening or rendering a code component executes project code. Check `elyx man code` and preview a representative case with `elyx code preview Meter.tsx#Meter --prop height=5`. Import the module directly in the `.elyx` file:

```elyx
import "Meter.tsx" as meter
main = frame : meter.Meter { left: 0px, top: 0px, width: 100px, height: 12px, props: {height: 5} }
dialog = frame : meter.Meter { left: 0px, top: 20px, width: 100px, height: 12px }
```

React supplies the drawing and default height. Elyx places the instances and selects a local height for `main`. A `meta.code` link alone does not render React. Converted layers and snapshots need a separate update path.

Use a preview root for existing CSS or providers and deterministic adapters for complex data where needed. Keep preview setup out of production behavior. Inspect the rendered instance for clipping even when it emits no warnings. Elyx 1.0.2 can report warnings from other states in the file. If the props analyzer is unavailable, check the packaged CLI launcher. Try rendering the imported instance with explicit props before redrawing it. Report any unverified prop or default separately from what rendered. Use a bounded native approximation or derived asset only where useful, naming its source and how to refresh it. Verify motion, live data and interactions in the running application.

For a React handoff, follow the [React inspection guide](references/react-evidence.md). Keep the direct export (`code`), declared product symbol (`meta.code`) and CSS source distinct. Verify the actual sheet props, links and resulting state against the scenario. Reject unknown scenarios before installing fixtures and verify isolation on teardown. A successful renderer exit can still hide an application error. Check stderr and inspect the PNG. Compare independent checkouts for revision claims because Git previews may share dependencies.

For typography drift, check the installed version and available fonts. Elyx 1.0.2 React previews can ignore `font: 700 32px/40px var(--face)` while accepting a literal family. [Reproduce the warning](evals/artifact-workflow.md#6-qualify-react-font-shorthand) before proposing a change. For affected rules with a defined family token, try `font: 700 32px/40px sans-serif; font-family: var(--face);` to retain shorthand resets. Verify token changes in Elyx and browser equivalence under inherited styles. Avoid blanket rewrites.

## Author and refine

1. Reuse and extend the project's components, variants, tokens, imports and assets. Split files by useful component/screen/flow boundaries; avoid an application-sized board or per-element files without consumer value.
2. Represent the relevant, materially different screen states, composition, hierarchy, responsive contexts and semantic token bindings. Use connections for meaningful navigation destinations and document the conditions where the drawing alone is ambiguous. A connection is a visual design relation, not an implemented event or state machine.
3. Give consequential layers stable semantic declaration names. Prefer file plus declaration over positional selection, transient runtime ids or screenshot coordinates; use occurrence-specific references for imported instances and nested overrides. Preserve existing references when possible, and check consumers after renames.
4. Run diagnostics on the affected files, inspect the resolved layer structure and render the relevant contexts and states. Inspect actual previews against the brief; a clean parse is not visual quality, and one attractive screenshot does not prove behavior or accessibility. Fix problems and repeat only the affected checks.
5. Persist the accepted visual source with its dependencies under project conventions. Keep exploratory designs separate from approved references. Retain only the evidence and previews useful to a consumer; do not commit redundant generated output by default.

## Inspect a specific occurrence

Discover the host's catalog. When [elyx-mcp](https://github.com/bateau84/elyx-mcp) is available for the intended trusted checkout, use its read-only tools for focused inspection. Use the installed CLI directly when appropriate. No server is required. Keep edits in the authorized design source or editor.

| Question | MCP tool | CLI fallback |
| --- | --- | --- |
| Which layer did the designer mean? | `design_find` by `ref`, board point `at`, rectangle `in` or name/metadata `query` | `elyx find` or inspect `elyx tree` |
| What does this use inherit or override? | `design_tree` with only the needed `fields` | `elyx tree` |
| Which exported Elyx token supplies this value? | `design_tokens` by file and qualified `name` | `elyx tokens` |
| Which states directly use this React export? | Incoming `design_references` on `path/from/root.tsx#Export`, keeping `rendered_by` matches. A `design_find` text query only searches names and metadata. | Inspect `code.file` and `code.export` in resolved trees |
| What else might change? | `design_references` by `address` and `direction` | Inspect resolved trees and importer candidates |
| Are imports and expressions valid? | `design_diagnostics` with optional `importers` for a file | `elyx diagnostics` |
| What changed visually? | `design_render` per occurrence. Treat `base` as an unverified preview | `elyx render` |

Carry board, `target.filePath`, `sourceRef`, `overridePath` and context together. Convert a verified in-root file to a project-relative `path` and pass `sourceRef` as `ref`. Keep token file, declaration and resolved value together. A board point is only a candidate. Confirm the intended view. Inspect both images when comparing revisions.

For a visual context claim, check the axis spelling and declaration, including any pin. Elyx can echo an unknown key like `appearence` even in an older server's `effectiveContext`. Compare a property known to change on an unpinned control under both valid settings, then check that property on the target. Leave the effect unverified if the control fails. Check PNG dimensions, legibility and `working.sizeLimitReached`. Even a small layout can paint beyond the cap.

## Connect the design to code and knowledge

For cross-system work, use the [inspection and Code Mode guide](references/elyx-mcp.md). Use `evidence-composition` for differing roots, ambiguous symbols or shared lookups. Keep each occurrence and check whether the tool supports the requested relationship. Before claiming absence, confirm which boards, relations and keys were actually covered. Check `failed`, `truncated` and `resolutionIssues`. Even `partial: false` can exclude hidden folders and symlinks. Direct matches can miss token aliases and React re-exports. Verify those indirections in source even when the scan returns some consumers. Keep observed matches on timeout or partial scans and name the gap. Require a common checkout and a fresh, complete, unique definition match before reporting a resolved link.

Use native references where they suffice. Follow project conventions for consequential components, not an annotation on every decorative layer.

- Elyx supports layer documentation and custom metadata. The adapter reads the resolved `meta.code` link such as `src/components/EvaluationProgress.tsx#EvaluationProgress`; the corresponding code comment is `// @elyx design/evaluation/progress.elyx#progress`. An instance-level `meta` map can replace the inherited map entirely. Inspect the resolved result after adding fields. A copied occurrence can also inherit a valid scenario address while changing the props or text that made it accurate. Check the actual state against the scenario. Resolve both references after a rename even when diagnostics pass, since external links can silently go stale. Add or amend code comments only within authorized implementation/documentation work; a design-only assignment can return the intended link to its implementer.
- Resolve code symbols and affected callers/consumers through available semantic code tools or ordinary source inspection. A naming resemblance or static link is not evidence of runtime behavior. Verify the exact symbol and source revision.
- When the repository already uses OKF, its supported external reference mechanism can declare an associated design file, code file/symbol or test. Resolve design declarations through Elyx, not an assumed code-index provider. Do not treat an external declaration as a concept edge, verified symbol or implemented behavior. Use project-supported relation names and verify the applicable profile. Do not introduce OKF or MCP as a prerequisite.
- Use the existing authoritative facts plus their links. If the toolchain cannot resolve an occurrence, token, relationship or test, state the gap.

Keep a separate distinction between *declared*, *resolved*, and *observed* links. Check for renamed files or symbols, deleted layers, one-sided links, stale generated tokens and changed shared-component consumers when they affect the task.

## Translate and close the feedback loop

For implementation, inspect the specific design occurrence, its state/context, reused components and normative tokens, then use the existing application components and behavior. CSS export is a useful input, not production code or a complete accessibility/interaction contract. Use the accepted experience design for behavior. Do not create a second UI solely to mirror an example.

When inspecting a real UI through a browser or other runtime, capture the actual surface, state, viewport/input mode, selection or accessible element locator, relevant source/build revision, and observed difference. If available, correlate the element to the real source symbol and then its design reference. Visual selection on the Elyx canvas identifies design layers, not arbitrary browser DOM elements; confirm any browser-to-agent or runtime-to-source mapping capability before relying on it. Two progress bars can share a label and rendering function. Use their containing view and observed state to distinguish them. Keep an inferred mapping provisional until verified.

For a handoff, give the exact occurrence and revision, the observed difference, the accepted expectation, the proposed change, what must stay unchanged and how to verify both. Flag missing evidence. Separate visual drift from behavioral/accessibility failure and from a proposed change of intent. Use `design-validation` to observe representative actual journeys and keep validation evidence in the existing work record. Do not revise an accepted mockup simply to match an incorrect implementation.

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
