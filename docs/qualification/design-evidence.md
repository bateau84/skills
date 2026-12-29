---
type: Qualification Report
title: Design consumers and cross-tool handoffs
description: Distinguish direct design bindings, linked states and resolved definitions in the YuHaul v3 follow-up.
tags: [qualification, design, evidence]
external_refs:
  - relation: implemented_by
    path: skills/elyx-design/SKILL.md
  - relation: implemented_by
    path: skills/evidence-composition/SKILL.md
  - relation: verified_by
    path: skills/elyx-design/evals/render-controls.mjs
  - relation: verified_by
    path: skills/elyx-design/evals/trace.mjs
  - relation: verified_by
    path: skills/elyx-design/evals/codemode.mjs
---

# Design consumers and cross-tool handoffs

YuHaul qualification v3 exposed two ways to lose evidence. A successful query can omit indirect users. A valid link can survive a change to the state it describes. The [design inspection guide](../../skills/elyx-design/references/elyx-mcp.md) covers direct bindings. The [composition example](../../skills/evidence-composition/references/nested-roots.md) follows the evidence across tools.

## Required observations

| V3 finding | Discriminating check | Decision |
| --- | --- | --- |
| F-02, F-11, F-12, F-16, F-19, F-20 | Change an alias source, compare a literal, add a renamed re-export beside a direct user, then limit or exclude a board. | Keep the actual bindings and identify unsearched scope. An empty result or a direct hit alone cannot settle impact. |
| F-17, F-18 | Compare identical scale requests at an exact fit and a lower cap. Contrast a misspelled theme with a valid pin and an unpinned control. | Verify the image and the selected state before claiming detail or theme. |
| F-01, F-03, F-29 | Compare an indexed empty document with an unknown path and a header-only graph edge in both directions. | Keep declarations distinct from graph links. Verify the source location independently. |
| F-08, F-28 | Supply two files with the same function, then inject two candidates in one file. | Select the exact function when unique. Withhold ambiguous identity. A definition alone cannot prove execution. |
| F-04, G-03 | Keep both links valid while changing the copied state. Narrow a review brief from five required moves to two examples. | Check each state against the original acceptance scope, including unaffected controls. |

## Reproduction and limits

Follow [the executable exercises](../../skills/elyx-design/evals/artifact-workflow.md#9-check-the-pixels-and-search-boundary). On 2026-12-29, the PNG and reference controls passed on Elyx 1.0.2 and elyx-mcp `3ca12847` under Bun 1.4.5 and Node 24.24.0. The trace ran with code-intel `fcd397a` and both OKF builds. OKF `4f4bd34` omitted the header edge and failed the strict unknown-path control as expected. [OKF #35](https://github.com/nrkno/okf-mcp/pull/35) at `136d480c` passed strict mode. Keep this distinction until the installed server is checked.

OpenCode 2.6.7 with a scripted provider and live local servers stopped after five calls for the truncated scan. The complete run checked both reverse declarations, retained both heights and selected the shared function in seven calls. A symlinked temporary root reproduced a root mismatch before canonicalization. Both runs passed afterward. This fixture measures call paths, without establishing savings on a full application.

[ELX-12 through ELX-15](../../skills/elyx-design/evals/evals.json) and [EC-07 through EC-09](../../skills/evidence-composition/evals/evals.json) are response cases. Their structure was checked. Agent behavior and the effect of making guidance available remain unmeasured. Use independent fresh sessions, record what was actually loaded, and hold the brief and available tools constant.
