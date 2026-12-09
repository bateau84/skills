# Choosing a first composition

Each pair below uses the same fictional material. Compare where the eye lands, what the reader can learn immediately, and what takes a second look. Open the [offline studies](greenfield-studies.html) in a browser to inspect the compositions at your own width.

## A run report or a decision inspector?

A discovery service finished evaluating 218 records. It accepted 197 and deferred 21. Discovery found zero new records because the daily quota ran out. A person opening this view may be checking the run before leaving for the day. Someone following up a particular item arrives with a different question.

For this study, assume a run-list link opens the report and a direct decision link opens the inspector with *Inlet Cut* already selected. Finding that decision from a name could require search or selection before reaching either view. The preceding lookup cost remains unmeasured. When comparing complete workflows, include those steps from the same starting context.

![The run report leads with 218 evaluations and a quota exception. The inspector leads with Inlet Cut and the missing date behind its deferral.](run-compositions.png)

| Run report | Decision inspector |
| --- | --- |
| Begin with what finished. Keep the counts together so the reader can reconcile them. Give the quota explanation its own line beside the zero it explains. The recorded decisions sit underneath as evidence. | Begin with the item and its recorded reason. Put the identifying name and outcome together. Keep the run totals available as context. A person who came to check the whole run has more reading to do. |

Inspect where each composition answers two questions. What stopped discovery? Why was *Inlet Cut* deferred? The run-level quota and the item's missing recording date answer different questions. Coloring both as errors, or implying that a deferred item can be retried, would give the reader a false account. For the end-of-day brief, choose the report. For direct entry to a particular decision, the inspector is a plausible choice. Its navigation advantage depends on the assumed entry path and needs a complete workflow comparison.

**Try the direction elsewhere.** A read-only terminal summary of the same run could open with:

```text
Run 08 complete     218 evaluated · 197 accepted · 21 deferred
Discovery           0 new · daily quota reached
```

The relationships survive without color. In a TUI, the detail for the selected record can put its name and decision reason together while keeping selection legible in monochrome. In a CLI, the two human-readable lines belong in the human output mode. An established machine-readable format keeps its own field and stream contracts. These are proposed adaptations, not captures of a running service.

## A coastal listening feature or a field index?

A small publication has three field recordings. Each has a title and duration. This edition should encourage an unfamiliar reader to linger. A returning sound editor might instead want to locate *Fog bell at slack tide* quickly.

![The feature gives Shingle after rain a display headline and a shoreline illustration. The index aligns the same three titles, sites, and durations for lookup.](recording-compositions.png)

| Editorial feature | Recording index |
| --- | --- |
| Let a single recording set the pace. Give its title room, use the accompanying visual as a pause, then draw the reader into the remaining recordings. The editor has made a choice about where to begin. | Put the three titles on equal footing. Align their durations, repeat a compact row rhythm, and let a reader compare the entries in one scan. The publication's voice can live in the letterforms and small details. |

For the unfamiliar reader, choose the feature. It costs a little extra scanning to find a named recording. Use the index when that lookup becomes the primary job. Preview the longest title at a narrow width before committing to the type treatment. Audio playback and listener preference require their own evidence.

**Try the direction elsewhere.** On an individual recording page, set *Fog bell at slack tide* as the title and keep its 02:46 duration close. Give the field note room to read. The heading treatment and relationship between title and duration travel well. The cover's large introduction would delay access to the recording if repeated here.

## What to hand over

Link the chosen study. Name the relationship the implementation must preserve, the detail it can vary, and the reason. For the report, a narrow layout may stack the counts while keeping the quota explanation with discovery. For the publication, a heading may wrap while its duration remains identifiable. If the wider product will reuse the language, record the choices that transferred in its design guidance. Keep each view's workflow in the feature handoff.

The original examples here draw on Hallmark's practice of choosing whole-page structures and documenting a settled language. The upstream project records the recurring layout that prompted the method and the later decision to make design-language extraction optional. [Composition history](https://github.com/Nutlope/hallmark/commit/34701de829894206b6ead8422e988419275bd8ef) · [Design-language history](https://github.com/Nutlope/hallmark/commit/6020d445edbf3edb7eaca1a2236a9b9be65f69f4)
