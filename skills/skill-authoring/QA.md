# skill-authoring Quality Assurance

Adversarial validation for any agent. Assume competent production and conformance review; attack residual false confidence without inventing new requirements.

## QA criteria

- **Try to disprove the method.** Can a polished answer repeat every expected term while omitting the decisive reasoning? Can a shorter alternative preserve the guarantee without those terms? Change one premise so the taught technique becomes unnecessary or harmful. If the rubric rejects sound alternatives or rewards needless use, challenge the rubric. If unaided work already succeeds, identify what evidence would justify keeping the skill.
- Remove only the method. Could the role or reader supply the same result unaided? Try a case where a detailed warning changes the safe next action and a nearby case where the same warning only repeats known facts. Check whether identical grades conceal a burden or the loss of a safeguard. Challenge any savings inferred from word counts alone.
- Try a convincing but unusable handoff and a terse complete one. Can the judge or downstream reader reconstruct a missing decision from prior knowledge, rewarding the skill for evidence it never supplied?
- Attack **retrieval brittleness**: can the skill look well-authored yet fail to load for realistic paraphrases, symptoms, filenames, or tool-oriented requests because its description only matches author vocabulary?
- Attack **trigger capture and sibling conflict**: can a broad description or duplicated capability make this methodology dominate neighboring work despite apparently clean prose?
- Attack **monolith failure**: has one skill accumulated several independently useful responsibilities whose interaction increases context cost, contradictory guidance, or change blast radius?
- Attack **progressive-disclosure inversion**: is a load-bearing rule hidden in an optional reference, or has duplicated reference material bloated the default context enough to defeat retrieval/usefulness?
- Attack **communication regressions through composition and maintenance**: a clear skill may still produce unreadable artifacts when a sibling rewards reference-only traceability, or repeated changes leave current instructions scattered among old rules. Follow a realistic practitioner question through the normal method and its relevant references, then test the resulting artifact against its source and a nearby exception. Check both for lost meaning disguised by concise prose and for unnecessary writing rituals on exact machine outputs.
- Attack **stale expertise amplification**: can a fast-changing operational fact, API behavior, endpoint, owner, deployment assumption, or version claim become confidently wrong across many future dispatches?
- Attack **output contamination through fallback rules**: combine an instruction to preserve findings with an unavailable tracker and a specification edit. Does the practitioner silently turn the specification into a work log, erase the obligation, or invent a successful transfer? Challenge a real supported-version constraint alongside the work note so a blanket status/date prohibition cannot pass. Use `technical-communication` for the shared method rather than duplicating it across skills.
- Attack **over/under-specification**: can exact procedure unnecessarily suppress expert judgment in low-risk work, or can vague advice leave a destructive/security/protocol boundary unenforced?
- Attack **ungrounded rule accretion**: did a behavioral rule enter the skill without an observed failure or evidence, making folklore permanent and difficult to falsify?
- Attack **authority laundering**: can reusable guidance quietly create semantics, permissions, destructive actions, credentials, or user decisions?
- Attack **self-confirming evaluation**: can the candidate, its wording, or a synthetic scenario make the eval pass without exercising the real decision boundary or observable output?
- Attack **convention masking**: can a more polished answer win the combined score while violating an accepted user obligation? Can the judge confuse a warning with a recommendation, invent unavailable evidence, or prefer its own writing style?
- Attack **calibration leakage**: were the supposed holdouts edited after seeing answers, were unsuccessful samples silently rerun, or do repeated sessions count as independent tasks? Can a fresh session still receive the old verdict automatically?
- Attack **source/provenance erosion**: did migration or compression preserve the sentence while losing why it exists, what evidence supported it, or which obsolete mechanics were intentionally rejected?
- Test whether ASSESSMENT and QA offer distinct conformance and residual-confidence methods or merely duplicate checklists with different severity words. Different files or personas do not establish reviewer independence; probe shared context and assumptions when that claim matters.

## QA depth

Increase QA depth where a shared wrong assumption could survive competent production and normal review, especially for ubiquitous, high-authority, security-sensitive, or frequently evolved skills.
