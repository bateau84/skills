# Choose and use design references

Use references to answer a design question and make a concrete choice across web UI, native GUI, TUI, graphics, effects and user journeys. Start with the existing product, accepted examples, and supplied captures or recordings. Reach for external sources when they can resolve an open direction or a specific weakness. A small refinement within an established language can use the surrounding interface as its reference.

Use `experience-design` and `user-flow-design` for unresolved goals and journeys, and the relevant surface skill for interaction constraints. This guide helps select and interpret evidence; it does not replace those methods or expand accepted behavior.

## Match the source to the question

| Design question | Useful evidence | Selection guidance |
| --- | --- | --- |
| How should a person complete the task? | A real journey, its entry/exit points, decisions, interruptions and recovery | Compare tasks and context before visual style. A screen sequence can explain a proposed flow; observed interaction or user research is needed for claims about task success or ease. |
| How should the whole screen support the task? | Complete views, realistic content, related states and flows | Match audience, task frequency, information density, input method and surface. A dense operator tool and an expressive product website need different references. |
| What fits this native GUI or terminal? | Target-platform guidance and actual application or terminal behavior | Inspect focus, commands, resize behavior and input conventions. A browser mockup has limited fidelity for native GUI or TUI claims. |
| What gives this product its character? | Composition, type relationships, spacing, imagery and repeated treatment across views | Study how the parts work together. A component gallery alone cannot establish the overall language. |
| How should a particular control or region behave? | A relevant live example, documented states and source where accessible | Compare with the project's existing components first. Carry useful behavior into one coherent language. |
| What should a graphic communicate? | The actual icon, illustration or diagram in its surrounding content | Give it a role: identify, explain, orient or establish tone. Check scale, meaning and treatment together; decorative imagery cannot stand in for product evidence or exact data. |
| How should a change feel? | Live interaction or a recording showing timing, interruption and recovery | Inspect the actual transition and its reduced-motion alternative. A screenshot supports an appearance judgment only. |

Select references for what they can teach about this task. Popularity, a familiar library name, or the availability of an integration does not establish suitability.

## Optional sources for journeys and surfaces

These are starting points, not a required bundle. Open a relevant example and inspect it; search results, catalog summaries and source code alone do not establish its rendered appearance or behavior.

| Source | What to inspect or retrieve | Useful scope |
| --- | --- | --- |
| Current product and supplied evidence | Screens, recordings, terminal captures, representative content and accepted journey descriptions | The first source for established identity and actual constraints. These remain usable offline. Record what was observed versus only described. |
| [Mobbin](https://mobbin.com/) and [GOV.UK patterns](https://design-system.service.gov.uk/patterns/) | Shipped screens/flows in Mobbin, with [optional MCP access](https://mobbin.com/mcp); task-focused guidance and examples in GOV.UK | Whole-screen composition and workflow questions such as checking answers, completing multiple tasks or recovering from validation errors. Adapt to the actual domain and audience. |
| [GNOME HIG](https://developer.gnome.org/hig/) and [Apple HIG](https://developer.apple.com/design/human-interface-guidelines/) | Relevant platform patterns, navigation, typography, controls and input guidance; Apple also provides [Markdown documentation](https://developer.apple.com/design/human-interface-guidelines.md) | Native GUI work on the corresponding platform. Confirm behavior in the target runtime before claiming native fidelity. |
| [Textual widget gallery](https://textual.textualize.io/widget_gallery/) and [Charm Bubble Tea](https://github.com/charmbracelet/bubbletea) | Terminal widgets, documented examples and their source; inspect permitted runnable examples in an actual terminal | TUI composition and interaction references. Check the applicable terminal sizes, focus/selection, key discovery, palette and glyph constraints; these are examples, not a framework mandate. |
| [Lucide](https://lucide.dev/) and [unDraw](https://undraw.co/) | Icon previews and [usage guidance](https://lucide.dev/how-to/); illustration previews and available assets | Supporting graphics. Prefer the existing icon or illustration family when coherent. Check meaning, stroke/shape treatment, actual display size and current asset terms before reuse. |

## Optional sources for web composition, components and effects

The clip-inspired collection below is mostly web-oriented. Borrow transferable principles for other surfaces while using their native evidence and constraints.

| Source | What to inspect or retrieve | Useful scope |
| --- | --- | --- |
| [BoardUI](https://www.boardui.com/) | Foundations, tables, forms, navigation, charts and templates; [source and usage examples through MCP](https://www.boardui.com/mcp) | A possible coherent application system when its structure and stack fit. Inspect the complete view as well as individual components. |
| [beUI](https://beui.dev/) | Relevant live components and blocks; [agent guide](https://beui.dev/docs/ai-agents) for Markdown documentation, registry, source and optional skill/MCP access | Controls, interactions and agent-interface details. Retrieve the specific component's dependencies and states before considering reuse. |
| [affectUI](https://www.affectui.com/) | Agent activity, tool calls, approvals and application components; [public source](https://github.com/flohoeller/affectui) and [AI documentation](https://www.affectui.com/docs/ai) | Agent interfaces where the displayed state matches a real product capability. The public repository excludes components marked Pro. |
| [Transitions.dev](https://transitions.dev/) | Named transition previews, CSS/React examples and the [optional motion skill](https://github.com/Jakubantalik/transitions.dev/tree/main/skills/transitions-dev) | State changes, panels, menus and feedback. Compare the recipe with existing motion and preserve reduced-motion handling. |
| [HorizonX](https://horizonx.so/) | Relevant templates, sections and assets; [format documentation](https://horizonx.so/docs) | An established visual starting point. Check the specific asset: Figma, code and mixed formats differ. |
| [Osmo](https://www.osmo.supply/) | Creative web examples and [HTML/CSS/JavaScript documentation described in its FAQ](https://www.osmo.supply/faq) | Expressive websites and interactions. Adapt the technique to the product's reading pace and repeated-use needs. |
| [Bencho](https://bencho.dev/) | Adjustable live interactions, [component documentation](https://bencho.dev/docs) and available source | Exploring the feel of a particular interaction before adopting it. |
| [Originkit](https://www.originkit.dev/) | [Background examples](https://www.originkit.dev/category/background-animation), their controls and available source | Backgrounds and effects when the visual brief gives them a useful role. |

For voice or orb treatments, [OrbUI](https://orbui.dev/) is another candidate identified by [its maker](https://aashish.me/). Its detailed documentation was not verified for this guide; establish access and fit before relying on it.

Catalogs may mix public and paid examples, design files and executable source. Check current access, the exact asset's license, dependencies and framework fit before reusing source. Keep source attribution; do not redistribute third-party or premium asset code as part of a shared skill. Studying an example grants no authority to install packages, connect services, change project policy or introduce production dependencies. Use available product captures or supplied files when external access is unavailable; disclose the narrower evidence instead of treating paid access as a prerequisite.

## Turn an example into a design decision

For each reference that materially affects the direction, preserve a short explanation in the existing design notes or handoff:

1. **Observation:** identify the source and the particular view, state or interaction actually examined.
2. **Mechanism:** explain how its composition or behavior helps a relevant human task.
3. **Adaptation:** state the choice it supports here and what will change for this product's content, language and constraints.
4. **Comparison:** inspect that choice in the rendered candidate using representative content. Explain whether it improved the identified weakness and what remains uncertain.

Keep illustrative references distinct from accepted decisions. Compare the whole candidate for coherence after introducing a borrowed detail; individually attractive pieces can compete for attention when assembled. A reference board or separate report is unnecessary when the existing handoff can retain the source, reasoning and observed result.

### Worked example: inspecting a run without losing the list

Suppose the accepted task is to compare many agent runs and inspect one run's details. A supplied screenshot of another operational tool shows aligned records, restrained state markers and an adjacent detail region.

The transferable mechanism is continuity: the list remains available while details change, and aligned fields support comparison. A candidate might therefore keep the run list beside the selected run, use consistent columns for comparable values, and reserve stronger emphasis for the selected item and its next relevant action. Its exact colors, corner radius and branding need not transfer. Motion examples become useful only for a specific transition, such as opening details without obscuring the current selection.

Adapt the expression to the surface. A native GUI might use its established list/detail convention. A TUI might show aligned records with one clear focus region, discoverable inspection keys and a return path that preserves the selected row. An icon may reinforce the run's state, but an unfamiliar symbol needs a readable label. These are candidate treatments to judge against the accepted task, not new product requirements.

Render the candidate with representative long labels and mixed states. Check whether the selected run is still easy to locate and whether details crowd out comparison fields at the target size. Refine the observed mismatch before presenting the recommendation. These observations support a craft judgment; actual interaction is needed for claims about focus, keyboard use, retained selection or the complete journey. If the product cannot provide the proposed behavior, record that capability dependency rather than presenting the mockup as implemented functionality.

## Carry useful evidence forward

Link the relevant source or accessible capture, the decision it informed and a representative candidate in the existing handoff. Retain the content, size and state needed for a meaningful implementation comparison. Record selected component candidates and any material format, access or dependency uncertainty without making illustrative choices mandatory. The implementing practitioner can then preserve the intended relationships while using the project's accepted conventions.

Resource notes were checked on **2026-12-13** against public first-party documentation linked above, except for the stated OrbUI limit. This was a documentation check, not hands-on validation of every preview, integration, accessibility claim or project compatibility. Recheck consequential access and reuse details when selecting a resource.
