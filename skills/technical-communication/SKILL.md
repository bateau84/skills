---
name: technical-communication
description: Write and revise substantial technical documents, review findings and handoffs so readers can find a rule, explain it and act on it without the original conversation. Use when abbreviations obscure decisions, changes bury current behavior, or answers span several documents.
---

# Technical communication

Start with the question the reader came to answer. Write the answer where they will look for it. A requirement describes promised behavior. An operating guide describes what someone can do. Keep the structure that serves that job.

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

If a task, decision or source has not been recorded, preserve the needed meaning in the current authorized document. For example, write “Cancellation still needs a platform check before this design is ready. No task or owner has been assigned.” Do not invent a task number, guessed link or owner assignment. Reuse an existing record when one is available, and replace conversational shorthand with its durable destination. An unresolved dependency must remain understandable without the session transcript. A link checker cannot establish that an external source, section anchor or plain-text task identifier exists or supports the claim unless it actually checks that target.

## Check the result

Compare the authoritative text before and after, one case at a time. Preserve the actor, trigger, obligation, timing, ordering, exceptions and exact values wherever they affect the outcome. Check the reverse direction for new promises. Keep a trace to any material moved elsewhere. Reopen a decision only when the source leaves a consequential question unanswered.

For a substantial revision, give a reader unfamiliar with the work a realistic question and the same starting page they would normally have. Ask what happens, under what conditions, and where the rule comes from. Record the answer and the route taken. Repair the first misleading label, missing condition or unexplained term. When a human reading trial has yet to happen, report the checks you actually performed.

The optional [prose check](scripts/check_prose.py) flags possible reply letters and opaque references in selected Markdown files. From this skill directory run `python3 scripts/check_prose.py --current requirement.md`. Use `--record` for notes and historical records. Findings are advisory. Read the surrounding text to see whether it explains the choice. A commit hash can be the exact revision an operator must restore. The script exits successfully after checking readable files, including when it prints warnings. Use the [reader exercises](QA.md) to test understanding across a document set.
