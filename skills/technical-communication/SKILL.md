---
name: technical-communication
description: Write and revise substantial replies, technical documents, review findings, situation reports (SITREPs) and handoffs so readers can understand and apply a rule without the original conversation. Use when asked for a status report or briefing, readers lack context, abbreviations obscure decisions, work status accumulates in system documentation, changes bury current behavior, or answers span several documents.
---

# Technical communication

Lead with any urgent warning or the answer the reader needs. When the subject is unfamiliar, explain what it does, who uses it and what changes for them before introducing technical detail. “Changing your delivery address affects future orders. A parcel already on its way still goes to the old address.” Skip background the reader already knows.

In conversation, ask for clarification only when an unresolved difference changes the outcome. Explain what each choice would mean before asking. If someone is lost, connect the unfamiliar term or action to their goal in familiar words.

## Explain the situation, not the activity

For a status report or situation report (SITREP), synthesize work against the accepted objective. Start from current authoritative operational records, decisions and relevant evidence; when sources conflict or are stale, make the material uncertainty visible and identify the check needed. An accepted design, a local test, independent acceptance and an installed capability are different claims.

Make these questions answerable from the briefing itself:

- **Situation:** What is the goal, where are we against it, and what needs attention?
- **Progress:** What changed, what does it enable, and what is active or blocked?
- **Understanding:** What was learned or decided, why does it matter, and what is still uncertain? Explain unfamiliar mechanisms through one concrete consequence.
- **Next steps:** What comes next, why in that order, and what evidence or outcome will establish progress? Name ownership when known.
- **Your attention:** What decision or action actually belongs to the reader? Explain the consequence of waiting or choosing differently. If asked for a briefing and none is needed, say so when established.

These are reading needs, not mandatory headings. Put the practical answer first; group related facts rather than replaying events. For example, “The recovery check passed locally: the marker survives a worker restart. We still need to connect and test the real queue before promising that cancellation prevents a later start.” Link to the actual evidence rather than reproducing the test log. Keep consequential limitations beside the claim. A narrow status question deserves a narrow answer.

Scale detail to complexity and reader familiarity. Use short labeled paragraphs, bullets, a progress table or a causal diagram only when it improves scanning. Omit routine activity, repeated milestones, unsupported completion percentages and unnecessary identifiers. Use exact references for consequential claims. A briefing is a readout of existing work, not a new tracker, artifact, approval stage or authority to continue executing.

## Separate system knowledge from work state

Choose the home by the information's purpose and continuing relevance, not by words such as “status”, a date, or a reference to implementation. Persistence is separate: a retained Loom record or version-controlled work log can still hold operational state. Split a passage when it mixes these purposes:

| Information | Owning surface |
| --- | --- |
| System behavior, accepted requirements, architecture, design, constraints, rationale and decisions that still explain the system | The existing engineering document that owns that knowledge |
| Pending reviews, implementation or release progress, outstanding checks, unresolved findings, temporary blockers and agent handoffs | The appropriate operational record for the work |
| Reviews, execution results, verification evidence and superseded choices | Existing review/result records, work logs, CI/test artifacts or decision history, according to what later readers need |

Preserve intended versus implemented behavior. Acceptance of a requirement establishes the promise, not delivery. Keep its intended scope explicit; describe actual availability and limitations in the owning implementation or supported-version documentation. Track the work needed to close the gap operationally. A version-specific compatibility constraint or unsupported architecture path can remain essential system knowledge. Keep verification criteria and consequential uncertainty beside the claim they constrain; move the activity of collecting that proof and its progress elsewhere.

Keep dates, decision acceptance/supersession, release facts and historical evidence references when they explain a contract, limitation, migration or material choice. Keep the reasons a choice still matters beside the decision. For an OKF bundle, use `okf-authoring` to move superseded explanations to the governing log. Preserve the original decision record and its links. Keep review progress out of the index.

## Move obligations without losing continuity

Reuse an existing authoritative home before selecting another. Loom can hold agent-oriented work context, concerns, findings and supporting evidence through capabilities actually available in the host. Issues and pull requests hold shared work ownership, commitments and team-visible obligations; existing work logs hold execution history, and CI/test artifacts hold verification evidence. Link to the owning record rather than maintaining parallel status in Loom, an issue and a document. An agent handoff may point to an issue without copying its changing state. Loom is optional: use the existing authorized issue, PR, work log or persistent handoff when it is unavailable. Do not introduce a new tracking system, mandatory file, review stage or approval mechanism.

When substantively creating, reviewing or editing a document, correct relevant passages within that scope:

1. Establish what still matters from available evidence. Preserve decisions, constraints, claim limitations, verification criteria, meaningful history, stable identifiers and necessary evidence links. Do not treat an old date as proof that an obligation is resolved.
2. For unresolved work, find or update its operational home within existing authority. Preserve the required action, why it matters, completion/verification condition, relevant source or evidence, and any actually assigned owner. State an ownership or tracking gap without inventing an assignment. Check an existing record still represents the obligation before relying on it; do not reopen or duplicate already settled work.
3. Confirm that the destination saved the obligation and is retrievable by its intended successor before removing the source annotation. A proposed handoff or unverified write is not a completed transfer. If no authorized persistent destination is usable, report the blocked transfer in the current handoff and retain the existing unresolved source until continuity is secured. This is an incomplete relocation, not a reason to add fresh tracking sections to permanent documentation.
4. Remove obsolete work notes that no longer serve an engineering purpose. Preserve necessary historical evidence in its existing home. Do not turn each old annotation into a new task or start a repository-wide cleanup. Update affected links and profile-configured relationships when material moves; record the disposition in the existing change/review result, without adding a second decision register.

## Write the rule in words

- Start with something the reader already knows. When an outcome depends on a condition, place that condition close to the action it changes. Name who does what and what the reader will observe. Split independent actions. Keep an exception beside the promise it limits.
- Prefer a verb the reader can picture. “When an upload fails, the service keeps the previous report available” tells a reader more than “availability preservation follows upload failure.” Use a table when several conditions lead to different outcomes. Include the case where information arrives late if the source distinguishes it.
- Name a thing by its purpose. Use the vocabulary readers already use. Introduce an unfamiliar term where understanding it first matters. Keep exact field names, values, commands, units and requirement levels wherever a reader or a machine depends on them.
- Put the subject before the reference. “Keep the last published report (BR-008)” works as speech, a link label or a review finding. Put a conversational answer such as “B” back into words while the question and option text are available. A glossary entry for “R4” still makes someone translate “R4” in the middle of a rule.

## Keep the current answer easy to find

Write the accepted choice once in the existing document that owns it. Incorporate an amendment into the current rule under its stable identifier. Give its history, source revision and material trade-offs a discoverable home using project conventions. When the chosen action is known and rejected options are missing, preserve the action. Recover the alternatives only if their absence affects a decision someone needs to make. When the chosen action itself is unknown, mark the question open and seek its source before relying on it.

For a set of documents, group links on the existing starting page by the questions readers ask. “What happens when publishing fails?” can point to the failure rule, the recovery procedure and the notification contract, each with a distinct link label. Keep the exact destination and stable anchors. Split a topic when different readers need independent answers or make repeated searches through unrelated material. Use links back to the rule that owns the answer.

## Make references usable after the session

Refer to records that exist and give readers a descriptive link to the actual document, section, plan item or issue. For another repository, include a usable URL with enough repository and path context to identify the source. Pin a revision when the claim depends on that version. Check that the destination contains the cited material, not merely that its file exists. If access prevents verification, retain the supplied pointer and the support actually available, state that limitation, and do not claim a fresh source check.

If a decision or source is missing, preserve the supported meaning and consequential uncertainty in the document that owns the claim. For example, “The design requires cancellation to prevent a later start; the available evidence establishes request acceptance only.” Route the needed feasibility check through the continuity method above. Do not invent a task number, guessed link, owner assignment or proof. An unresolved dependency must remain understandable without the session transcript. A link checker cannot establish that an external source, section anchor or plain-text task identifier exists or supports the claim unless it actually checks that target.

## Check the result

Compare the authoritative text before and after, one case at a time. Preserve the actor, trigger, obligation, timing, ordering, exceptions and exact values wherever they affect the outcome. Check the reverse direction for new promises. Keep a trace to any material moved elsewhere. Reopen a decision only when the source leaves a consequential question unanswered.

Check your own explanation from the recipient's starting point. Without the original discussion, can they tell what the subject is, what changes for them and where to find the rule? Repair the first missing connection. Report only the checks you performed. A human walkthrough is optional.

The optional [prose check](scripts/check_prose.py) flags possible reply letters and opaque references in selected Markdown files. From this skill directory run `python3 scripts/check_prose.py --current requirement.md`. Use `--record` for notes and historical records. Findings are advisory; the script does not decide information ownership. Read the surrounding text to see whether it explains the choice. A commit hash can be the exact revision an operator must restore. The script exits successfully after checking readable files, including when it prints warnings. Use the [conformance assessment](ASSESSMENT.md) during existing review and the [reader exercises](QA.md) to test understanding across a document set.
