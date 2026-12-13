---
name: visual-art-direction
description: Shape distinctive, coherent interfaces, graphics, and visual effects through composition, typography, and rendered critique. Use to establish a first design language, refine generic-looking work, design visual assets, polish expressive product design, or adapt an identity across web, mobile, desktop, and terminal surfaces. Not for defining product scope, interaction contracts, or implementing production UI.
---

# Visual Art Direction

Make the product feel deliberately designed for its people, content, and setting. Beauty, clarity, and useful functionality are related goals; none proves the others. An interface can be expressive or restrained and still be excellent.

Use `experience-design` for an unsettled human problem or useful-innovation hypothesis, `visual-interface-design` for visual semantics, the relevant surface and accessibility skills for constraints, `prototyping` for unresolved questions, and `design-specification` for the handoff. Load only what the task needs. This skill supplies visual judgment; it does not expand product scope or authorize implementation.

## Choose the depth

For a bounded refinement within an accepted language, inspect the surrounding interface and improve the affected detail. Do not reopen the brand, produce alternatives, request new approval, or create a design-system document by default.

When starting from a blank brief, check two things independently. Does the team know how people should accomplish the task? Does the product already have a recognizable language in its screens, terminal output, or examples? Use `experience-design` for an open workflow and explore composition here for an open visual direction. A missing `DESIGN.md` alone tells you neither answer.

For an open visual direction, use the following method as an iterative loop. Start with the uncertainty that matters most; visual exploration can reveal an information or interaction problem. Do not defer all visual thinking until behavior is frozen, or let a beautiful mockup settle unresolved behavior.

## Establish the direction

1. **Read the product.** Inspect existing screens or outputs, accepted design guidance, realistic content, audience, main tasks, devices, and constraints. Distinguish observation from assumptions. Preserve a coherent existing language unless changing it is in scope.
2. **Write a compact visual brief.** Connect the desired character to the experience: what should the person feel, notice, and understand here? Translate words such as calm, precise, warm, playful, or editorial into concrete choices about hierarchy, density, type, color, imagery, and motion. Record what would undermine the intent. A few sentences can be enough.
3. **Ground open direction in references.** When direction is open or the current result has been rejected as generic, inspect relevant examples before settling the next candidate. Start with the current product and supplied material; use external sources where they answer a real design question. Match the task and surface: a dense terminal view, a native GUI, an illustration, and an expressive website need different examples. The optional [design resource guide](references/design-resources.md) helps select and inspect sources. Translate each useful observation into a choice about composition, type, density, imagery, or motion; retain its source, why it fits, and what should not transfer. A text catalog is discovery evidence, not visual inspection. If access is unavailable, use the evidence you have and label the direction provisional rather than inventing observations or blocking all design work.
4. **Explore meaningful alternatives when direction is open.** Compare a small set that changes the consequential choices: composition, hierarchy, density, interaction model, or character. Recoloring the same template is weak exploration. A familiar conventional option can be the strongest answer. Use the same content and comparable states so polish or invented data does not bias the choice.
5. **Choose and explain.** Select against the task, intended character, accessibility, platform fit, feasibility evidence, and accepted constraints. State the trade-off. Make ordinary craft decisions within the task's authority and bring a considered recommendation; the user should not need to direct every spacing, grouping, or type adjustment. Preserve any required confirmation for a genuinely new subjective direction, and surface unresolved choices that belong to the user or another owner.

For a first visual language, compose with a representative piece of content before writing tokens. Try a different starting point for the eye, relationship between items, or reading pace. Inspect what each treatment reveals and what becomes harder to find. The [worked composition studies](references/greenfield-compositions.md) show how the same records can support a run report or a decision inspector, and how the same collection can invite browsing or reward a precise lookup.

## Give craft concrete form

Treat the following as lenses for judgment, not a checklist that prescribes one style.

| Lens | Make deliberate choices about |
| --- | --- |
| Composition | A clear attention order, useful grouping, alignment, balance, and the relationship between the whole view and its parts. Use asymmetry or symmetry when it serves the intent. |
| Typography | Family and fallback, roles, weight, size, line height, measure, wrapping, numerals, and optical alignment. One well-used family may be enough. Inspect real labels, long text, localization, and target sizes. |
| Rhythm and density | Spacing within and between groups, repeated proportions, reading pace, and how much information a task needs in view. Dense expert tools and relaxed reading surfaces need different treatment. |
| Color and material | Semantic roles plus the product's emotional and identifying character. Decorative color, texture, gradients, depth, and illustration are allowed when they support intent and preserve readability and state meaning. |
| Content and imagery | Actual product vocabulary and credible content. Use imagery with a clear role and consistent treatment; distinguish illustrative sample data from real metrics, testimonials, and capabilities. |
| Interaction and motion | Feedback, continuity, responsiveness, and appropriate moments of delight. Check repeated-use cost, interruption, user control, and reduced-motion alternatives. A still image cannot establish these. |
| Coherence | A recognizable language across views, components, states, themes, and supported surfaces, with reasoned exceptions rather than compulsory uniformity. |

Use token scales as a shared vocabulary, not a ban on optical corrections. Do not invent universal rules such as a minimum four-pixel type step, mandatory monospace for every numeric table, a fixed font pairing, or a required amount of whitespace. Legibility, meaning, platform requirements, and rendered results decide whether a choice works.

## Diagnose generic output

Translate “AI slop” into a concrete observation and its consequence. The label alone is not a design finding.

- **Interchangeable structure:** Could the logo and nouns change while the same composition purportedly serves an unrelated product? Inspect whether task hierarchy, data shape, and content have affected the design. Shared conventions can still be appropriate.
- **Template-driven hierarchy:** Are all sections equal-sized cards despite different importance or information relationships? Does an oversized heading displace the information people need?
- **Unmotivated effects:** Do gradients, glass, badges, shadows, icons, or animations compete with the task or contradict the intended character?
- **Impersonal content:** Do generic slogans, stock illustrations, fabricated numbers, or repeated placeholder text conceal the product's actual value?
- **Polished fragment:** Does only the hero or empty state look considered while dense content, errors, navigation, and narrow layouts fall apart?

Cards, gradients, popular fonts, rounded corners, and minimalism are not defects by themselves. Keep an effect that earns its place. Correct the observed mismatch; do not replace one fashionable recipe with another or force novelty into familiar controls.

## Graphics and visual effects

Establish what an illustration, icon, diagram, texture, or effect must communicate, where it appears, and the sizes and backgrounds it must survive. Study references for composition, shape, line, contrast, imagery treatment, and consistency with the surrounding experience. Inspect assets both at their intended size and in context. Preserve the supplied facts and relationships in explanatory graphics; visual appeal cannot justify invented data or misleading scale. Keep source and reuse conditions with any selected asset.

For motion or visual effects, inspect the sequence or live behavior, including timing, repetition, interruption, and an appropriate reduced-motion or static treatment. A striking still frame does not establish a good transition. Select available drawing, image, animation, or prototyping tools for the question; a resource recommendation does not require a new tool, rendering engine, or component dependency.

## Adapt the language to the surface

Preserve meaningful identity, vocabulary, states, and outcomes. Adapt the expression to the person's task and the surface's capabilities. Design only the surfaces the product needs.

| Surface | Craft and interaction priorities | Useful direct evidence |
| --- | --- | --- |
| Web | Responsive composition, content flow, browser navigation, zoom, keyboard and touch; no hover-only essential action. | Rendered views at representative widths and zoom, plus browser task interaction. |
| Mobile | Reach, touch, readable scaling, safe areas, keyboard occlusion, interruptions, orientation and available space; adapt the task rather than shrink desktop. | Target-device or simulator views and task interaction; real-device evidence for ergonomic claims. |
| Desktop | Window resizing, multiple panes/documents, keyboard efficiency, native conventions, focus, menus, and system appearance. | Running native views and representative window/input conditions; browser mockups have limited native fidelity. |
| TUI | Character-grid alignment, useful density, stable focus/selection, discoverable keys, resize behavior, terminal palettes and glyph fallbacks. | Actual terminal captures and interaction at supported sizes/themes; include no-color or limited-color conditions as applicable. |
| CLI | Wording, grouping, scannable human output, concise help and errors, progress, quiet operation, and composable streams. | Real transcripts, stderr/stdout and exit status, redirected/non-interactive output; visual ornament must not corrupt machine output. |
| Conversation or voice | Clear turns, concise language, understandable state, repair, interruption, and a usable way to inspect or correct consequential actions. | Representative transcripts and actual interaction; audio/timing evidence for spoken claims. A screenshot cannot prove conversational quality. |

Use current platform guidance when its exact behavior matters. These priorities are a starting point, not a complete platform specification. If a task crosses surfaces, preserve the needed context and progress while adapting navigation and controls.

## Render, inspect, refine

1. Identify what the available tools can actually show. Render or capture the candidate on the target surface when possible. Record whether the evidence is a static mockup, interactive prototype, or real implementation, and its revision, size, state, and content.
2. Inspect the whole composition and a representative task, then the type, spacing, alignment, controls, imagery, and motion that matter. Check realistic content volume and applicable narrow, dense, empty, error, focus, and theme states. Choose coverage by risk, not an exhaustive screenshot quota.
3. Compare with the visual brief and accepted references. Name the specific observation, why it matters, and the smallest useful refinement. Separate a functional or accessibility defect, drift from accepted visual intent, a craft opportunity, and personal preference.
4. Refine the strongest direction and inspect the changed result before handback when the available tools and scope permit it. Correct observable weaknesses within your authority instead of asking the user to repeatedly supply routine art direction. Preserve useful progress and change approach when another pass adds no evidence. Stop when the material questions are resolved and the agreed quality bar is supported, or disclose the specific remaining limit. Do not invent mandatory iteration counts or keep redesigning because another style is possible.
5. Report the evidence boundary. Expert critique can judge an observed composition; it is not proof of user preference, task success, emotional response, accessibility conformance, or implemented capability. Without rendered access, provide a provisional direction and identify the checks that remain.

For evaluating an existing implementation, use `design-validation` and report findings; correction needs the task's existing authority. Do not silently redesign during validation.

## Preserve the intent

Hand off the chosen character and rationale, the consequential visual choices, representative examples, supported surface adaptations, relevant states, and the observed/unverified checks. Keep the link from each consequential reference to the decision it informed in the existing handoff, including what to adapt and what not to copy. Identify selected assets or candidate components and their access, reuse, and implementation constraints; distinguish a suggestion from an accepted dependency. Separate accepted decisions from illustrative references and open choices. Behavior must stand without images; visual intent must also be specific enough that implementation does not have to invent the identity.

When the goal is a reusable language, apply the selected direction to a different representative view, state, or output. Identify which choices still help there and which belonged to the first composition. Carry a representative example and its essential reading order into implementation. When the direction is settled and product-wide documentation is in scope, record the repeatable choices in `DESIGN.md` or the project's equivalent. A one-off screen can end with its feature handoff.

## Deeper guidance

- Read [Design methodology and evidence](references/design-methodology.md) for the research synthesis, source limitations, cross-surface trade-offs, and an evaluation approach. The practical method above does not depend on reading it.
- Use [ASSESSMENT.md](ASSESSMENT.md) for reviewing art-direction work and [QA.md](QA.md) for challenging apparently strong evidence. These are optional review perspectives, not permissions or independent review by themselves.
