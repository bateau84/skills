---
name: learning
description: Preserve reusable lessons and heuristics with evidence and provenance without letting memory override current facts or decisions. Use when a lesson will matter beyond the current task or existing learning needs validation, demotion, or retirement.
---

# Learning

Learning preserves experience; it does not create authority.

## Record

Record a lesson only when it is both reusable and supported by observed evidence. Prefer lessons about failure causes, successful engineering patterns, diagnostic traps, review findings, or operational behavior that are likely to recur.

1. Keep current accepted authority and current evidence primary.
2. Write the lesson in the project's chosen durable notes or memory store. Include context, the observed mechanism, supporting evidence/provenance, applicability limits, date, and confidence. No memory service is required.
3. New heuristics are provisional unless independent support justifies stronger status.
4. Optionally index the record for recall if a search/memory integration is available. Index failure does not invalidate the source record; retain a stable path or identifier to it.
5. Never store an unconfirmed theory as established learning.
6. When recorded episodes justify a general rule, document it as a provisional heuristic. Strengthen confidence only with independent support and review appropriate to the consequence.

## Preserve evidence meaning

Separate the observed choice and outcome from a reported outcome, causal
explanation, recommendation and accepted decision. Record what was inspected or
verified, its subject/revision and conditions, and what remains an inference.
Do not retroactively label an earlier unverified claim as verified when a later
observation arrives; link the later evidence and its actual scope.

Trace support to its underlying episodes and sources. Different report IDs,
authors, machines or summaries do not establish independent support when they
copy or continue the same work. Unknown origin remains unknown. Applying a
recalled rule can support its applicability without being an independent
discovery of the rule. Use the project's evidence policy; do not invent a
universal count or score for promotion.

Before attributing an outcome to a change, look for the mechanism and plausible
alternative explanations. A failure followed by a passing rerun does not prove
that an intervening edit fixed its cause. Distinguish reproduction, controlled
comparison and contrary cases from temporal association. When the evidence
cannot discriminate causes, retain the useful observation and a provisional
explanation with that limit rather than discarding the observation or asserting
causality. Preserve supporting and contradicting outcomes and their lineage.

Provenance records make these distinctions inspectable; they do not certify
truth or authority. The [W3C PROV model](https://www.w3.org/TR/prov-dm/)
distinguishes derivation, attribution and activity relationships and explicitly
requires more than usage followed by generation to establish derivation. A
plain record with source links is sufficient when no richer representation is
needed.

## Recall and correction

Semantic recall is advisory. Read the original source record and check applicability and freshness before relying on remembered material.

When direct evidence contradicts recalled learning:
- treat it as stale for the current decision and surface the contradiction;
- update its status through the project's normal editing/review process, preserving the old evidence and reason for correction. No particular agent role owns this operation.

If a heuristic loses enough independent support, demote its confidence rather than pretending it remains validated; loss of support alone does not prove the whole heuristic false.

Memory and heuristics never silently override current accepted authority or direct current evidence.

## Communication lessons

Record what the recipient needed to understand, decide or accomplish and what
the communication helped or prevented. Repeated clarification, rejected proposals,
large handoffs or ignored messages are leads to inspect, not proof of failure.
Distinguish a missing consequential fact from a request for optional depth or a
style preference; retain the recipient, task and observed consequence. Silence
does not establish approval, usefulness or permission to widen autonomy. Preserve
useful intervention and useful silence as well as mistakes. Use `agent-run-audit`
when comparing opportunities and outcomes across work; do not infer a general
brevity rule or causal improvement from message length alone.
