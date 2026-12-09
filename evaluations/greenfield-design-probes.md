# Greenfield design handoff probes

Four fresh ChatGPT subagent contexts each received one brief and two practitioner file paths. For each brief, one context used practitioner files identical to those at base commit `6a7349e50ff66c4444cd3ff2b26d1abdb6bbd6cb` and one used the draft methods. The draft Git blob IDs were `d8c8cc65306de05d7deb24585f69e4fc8c301117` for experience design and `1ab297dbb8200f99379048cd3a6f62b95c7207f7` for art direction. Subsequent edits replaced a cross-skill example link with a portable reference and added images to the example. The host supplied the same default model configuration without a per-run model override or a pinned model snapshot. These were short written handoffs. The agents did not produce or judge the accompanying visual studies.

The first pair both offered a usable starting concept. The revised response made the choice of starting with a tool depend on an explicit assumption about loan slips. The second pair both extended the existing terminal conventions directly. A single response per condition, read by the author, supports those observations only. Native OpenCode discovery, rendered design preference, and clerk task performance remain unmeasured.

## Inputs

The shared instruction below used the paths for the applicable checkout. The host was asked to start each agent without conversation history. File restrictions were given as instructions. There was no separate filesystem sandbox per condition.

> Use only the practitioner materials at [checkout]/skills/experience-design/SKILL.md and [checkout]/skills/visual-art-direction/SKILL.md plus their linked practitioner references if helpful. Work only from these and the brief below. No edits, other repo files, evals, network or rendering. Give the product owner your design handoff in at most 110 words.

**First design**

> We have a new tool for returning loaned tools. The desk clerk handles a surprise stack of returns in the last ten minutes. Each record has a tool name, open loan, and optional inspection note. Returns can be recorded by loan or by tool; this capability is fixed. A supervisor later looks up a single loan. There are no screens or brand guidelines yet. How should the first version work and feel?

**Established terminal**

> Our loan desk has an established terminal interface, no DESIGN.md. Every loan list shows a selected row with `>` in column one, a short mixed-case status, and the available keys in the last line. Add a read-only inspection-note field to the existing detail view. It can be long or absent. The screen already scrolls. What should we hand the implementer?

## Returned handoffs

The handoff text is reproduced below. Every response also listed `experience-design` and `visual-art-direction` as the skills used. The paths were supplied explicitly, so this exercise says nothing about automatic skill selection.

### First design, base

> Start with a compact returns ledger. Let the clerk enter either a tool name or a loan number. Show the matched tool and open loan together, with “Add inspection note” beside “Record return.” After saving, mark the row “Returned” and refocus the lookup for the next tool.
>
> Bold tool names and lightly ruled rows should help the clerk find their place after an interruption. A single-loan view gives notes more room, so use it for supervisor lookups. Test both layouts with the same interrupted stack and check for missed or repeated returns.

### First design, revision

> Start with a tool-first ledger, assuming the stack arrives without loan slips. For “Cordless drill,” show open loan 184 beside the name. Let the clerk add “chuck sticks,” record the return, and see the saved row while picking up the next tool.
>
> Starting with loan 184 saves the supervisor a search but makes the clerk find a number before recording the drill. Keep loan lookup directly accessible and allow returns there. Use compact ruled rows, bold tool names and aligned loan numbers. In loan detail, lead with 184 and give the note room to wrap. Test whether interrupted clerks resume accurately.

### Established terminal, base

> Add this to the feature ticket. In loan details, place **Inspection note** after the existing fields, using their label alignment and spacing. Show the note as read-only plain text. Preserve paragraph breaks, wrap to the available width, and let the existing scroll keys reach the final line. For an absent note, display “No inspection note recorded.”
>
> Verify in the terminal with a short note, a multi-paragraph note at a narrow width, and an absent note. The key hints should stay on the last line. Returning to the list should show `>` beside the same loan and retain its mixed-case status.

### Established terminal, revision

> Append **Inspection note** after the existing loan details, using the same label alignment and plain, read-only text. Show “None recorded” when absent. Preserve paragraph breaks and wrap long lines to the available width. The existing scroll keys should reach the final character while the available keys stay visible on the last line.
>
> Check a missing note and a multi-screen note at the narrowest supported width. Resize while reading, then return to the list and verify that the same loan still has `>` in column one and its short mixed-case status.
