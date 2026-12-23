---
name: skill-authoring
description: Author and maintain reusable, agent-neutral skills. Use when creating, porting, editing, auditing, or packaging SKILL.md files and supporting references. Not for agent role policy (use agent-file-authoring).
---

# Skill Authoring

Skills are on-demand methodology. They do not create permissions, orchestration, approval stages, or evidence merely by being loaded. Any agent may use them within the task and host instructions.

## Three-layer skill contract

A skill directory may contain three distinct context layers:

- `SKILL.md` — **required** practitioner methodology: how to do the work well.
- `ASSESSMENT.md` — **optional** review methodology: how to check conformance and domain correctness.
- `QA.md` — **optional** adversarial-validation methodology: how to falsify confidence after competent production and review.

The three files must not become increasingly severe copies of the same checklist.

### SKILL.md ownership

Keep producer/practitioner method here.

Keep optional conformance rubrics and adversarial attack plans in their companions rather than mixing them into practitioner guidance. Keep the checks and failure handling needed to produce sound ordinary work in `SKILL.md`; moving them into an optional companion would make the practitioner path incomplete.

### ASSESSMENT.md ownership

Create it only when the domain has meaningful skill-specific review expertise.

It must answer: **Did this work satisfy its accepted inputs and domain obligations?**

Keep it bounded and evidence-oriented. Put broad red-teaming and systemic confidence attacks in `QA.md`.

### QA.md ownership

Create it only when apparently competent reviewed work can still be materially wrong because of hidden, correlated, systemic, compositional, adversarial, recovery, security, or false-confidence failure modes.

It must answer: **How could this still be wrong even though it looks correct and passed normal review?**

QA may attack assumptions and evidence quality; it does not establish new product or architecture decisions or require redesign as a substitute for validation.

Absence of either companion file is valid. Do not generate boilerplate merely for symmetry.

The same agent may use these perspectives, but doing so is self-review, not automatically independent review. Independence depends on the actual reviewer, context, and evidence, not the filename or a change of persona.

## Interview the practitioner before drafting

Start with a real decision. Use these prompts selectively.

- **Added value.** Where does the same model fall short without the method? Does the intended role already close that gap? What would a recipient be able to decide, verify or do differently?
- **Communication economy.** Which detail prevents a mistake or saves reconstruction? What could move out of the usual path or disappear without losing an obligation? Consider the effort of loading guidance and using its output separately.
- **Method.** What cue should change the approach, why does the technique work, and when should it be skipped or replaced? What judgment stays with the caller?
- **Improvement.** Which outcome must survive a different approach? What result would justify simplifying, replacing or retiring this guidance?

Use available examples, accepted constraints and evidence first. Group unresolved questions for the owner only when their answers would change the method. Translate the answers into a retrieval cue, a transferable technique and a limit where relevant. Keep the contrasts for evaluation. For example, a decision can name a guarantee while leaving a reader unable to explain why it holds. Ask what connects the choice to the guarantee in the hardest case.

## Create or port a skill

When discovery, structure, behavioral guidance, or eval design is load-bearing, read [Portable authoring principles](references/authoring-principles.md) before editing. Evaluation scenarios may be exercised manually or through available host tooling; no particular harness is required.

1. **Start from the job, not the document.** Define what the skill enables, the concrete situations that should retrieve it, nearby sibling territory, and what observable failure or quality gap justifies the skill.
2. **Treat the description as a retrieval contract.** Lead with the capability; include concrete `Use when` verbs, filenames, tools, symptoms, or situations; add a narrow `Not for ...` sibling pointer where territory overlaps. Do not turn the description into a miniature workflow. When editing a proven description, dropped trigger anchors are a reason to re-test discovery, not proof of causality.
3. **Choose a shape that fits the work.** Technique, reference, pattern-recognition, and discipline/governance skills need different bodies. Do not force every skill into one universal section template.
4. **Keep the load-bearing normal path in `SKILL.md`.** Move bulky schemas, API tables, examples, or specialized variants to direct references only when the core method remains understandable without loading them. Avoid reference chains whose real answer is several hops away. Write the method itself for a capable practitioner who has not seen its authoring history: use descriptive headings and links, meaningful domain terms before identifiers, and examples when they clarify a consequential distinction. Integrate amendments into the current method; retain important rationale and provenance in their existing homes rather than layering contradictory instructions.
5. **Match instruction specificity to risk.** Low-risk work with many valid approaches should state goals, constraints, and quality bars. Preferred patterns may use ordered guidance. Fragile, destructive, security-sensitive, or protocol-bound work should use exact sequences and fail-closed conditions where needed.
6. **Prefer durable method over volatile facts.** Encode procedures, heuristics, interpretation rules, invariants, and decision structure. Fast-changing environment facts such as current deployments, owners, incidents, endpoints, versions, or live metrics should come from authoritative runtime sources unless the skill is explicitly a maintained reference and freshness is part of its contract. Apply information ownership to the outputs a skill directs practitioners to create, too: “record the finding” must identify an appropriate operational or evidence home, not default to a permanent specification. Use `technical-communication` for the shared distinction and transfer method; preserve system limitations, verification criteria and meaningful decision history without copying delivery state.
7. **Design for composition.** A skill should be independently useful while avoiding ownership that belongs to siblings. Split monoliths when several reusable capabilities can be selected separately; do not duplicate shared methodology merely to make one skill self-contained. For work that produces substantial human-consumed documents, plans, reviews or handoffs, teach how the domain's meaning should be made understandable and point to `technical-communication` when available for the shared method. Keep essential domain guidance usable without that sibling. Use appropriate information organization for multi-document work; do not impose a universal template, extra approval gate, skill load for routine work, or prose conventions on machine-readable schemas and exact protocol values.
8. **Ground behavioral rules in observed failure.** For a new discipline-enforcing skill, obtain realistic RED evidence before drafting when practical: show the concrete failure without the candidate. For updates, a user counterexample, review finding, production incident, or prior eval failure can supply the RED input. Never invent a baseline result.
9. Put reusable practitioner method in `SKILL.md`; decide independently whether domain-specific assessment and adversarial validation add real discriminating value.
10. Keep terminology agent-neutral. Use activity names such as design, implementation, review, and validation rather than assuming named agents.
11. Treat companion files as optional perspectives any agent can use, not role-exclusive permissions.
12. Keep orchestration and execution policy in the host or project instructions rather than embedding a workflow engine in a skill.
13. Replace framework-specific routing, tool calls, fixed namespaces, and approval choreography with portable methods. State real external dependencies and provide a file-based fallback when appropriate. Audit what a practitioner must actually do, not just vocabulary: trace linked references and adjacent guidance for hidden loader, service, lock, snapshot, or agent assumptions.
14. Make verification concrete. Evals should resemble real work, name the failure being prevented, include positive and negative expectations, and prefer produced artifacts or observed actions over transcript self-report when those are the claimed outputs. Separate useful outcomes from skill-specific conventions; neither a required heading nor a higher combined pass rate proves better work.
15. Preserve licenses and attribution for copied third-party material. Curate sources deliberately: keep the generalizable principle, record meaningful lineage, and discard obsolete workflow mechanics rather than copying them for historical symmetry.
16. Keep external dependencies explicit; do not assume a CLI/service is installed.
17. If a skill changes behavioral decisions rather than merely technical method, add or update a realistic eval for that decision boundary. Prefer real incidents and observed work as scenario sources. Record what was actually exercised; do not imply an evaluation ran because a fixture exists.

## Teach workspace lifetime without hidden dependencies

When a skill creates or coordinates checkouts, worktrees, generated files, preview sessions or other working directories, include the essential distinction in that skill's normal method:

- **Scratch** is disposable after a bounded operation finishes and its required results are preserved. Clean up the owned directory after its consumers finish, including failure and cancellation paths.
- **Work** is state needed to resume unfinished work. Retain it across sessions and restarts; remove it after the owning work completes and needed outputs have a durable home.

A skill must remain usable without a named agent charter, Loom, or another skill supplying these definitions. An agent charter must likewise work without the skill. Repeat this small distinction where behavior depends on it, while keeping specialist mechanics in their proper owner. A test checkout can be scratch; a development worktree normally needs work retention. Directory type, age and session exit do not decide disposability.

Use discovered host workspace capabilities when available and keep outputs inside the returned allocation. Only when that capability is absent, use a standalone fallback under `AGENT_WORKSPACE_ROOT` or `${XDG_DATA_HOME:-$HOME/.local/share}/agent-workspaces`, separated into `scratch/` and `work/`. A denied or failed allocation must not trigger a bypass. Require suitable actual storage, explicit ownership and a cleanup condition; never teach an unconditional `/tmp` fallback or ad-hoc home folders. Preserve unfinished changes, local-only commits and required evidence before deletion, and report retained or blocked cleanup. Update the skill's examples and executable helpers together so they implement the described lifetime. Exercise both immediate scratch cleanup and work that must survive a session; fixtures alone do not prove the behavior.

## Improve a skill from evaluations

First check whether the failure belongs to the work, the rubric, missing inputs,
or the judge. Inspect the actual prompt, output and available evidence where
possible; a report excerpt is a lead, not a replay. Correct an invalid test
without weakening the domain obligation it was intended to protect.

Compare matched outputs before adding instructions. Check the method alone against the unaided model and the combined result against the role alone. Compare revisions with the prior method under the same role. Identify the specific gain, loss or unresolved difference. Test a nearby case where more guidance is needed and one where it gets in the way. Prefer the smallest change that preserves the outcome, including leaving a working method alone.

Keep easy regression cases and rare consequential traps. Label new cases as
unmeasured; baseline success alone does not make a case useless, and baseline
failure alone does not make its criteria correct. Read
[Evaluation design](references/evaluation-design.md) when designing cases,
judges, revision comparisons or claims of improvement.

## Companion quality tests

A useful `ASSESSMENT.md` should fail the Rename Test: renaming the skill should make the criteria obviously wrong for another domain. It should contain domain-specific evidence, boundary, negative-space, and false-confidence checks rather than "check correctness/tests/edge cases."

A useful `QA.md` should expose failure modes that a competent author **and** competent reviewer could plausibly share. If it merely repeats `ASSESSMENT.md` with harsher wording, delete it.

## Port classification

- **Copy/adapt:** reusable domain methodology independent of the source runtime.
- **Rewrite:** useful methodology entangled with old agent/routing/gate semantics.
- **Defer:** niche package/persona/external integration that is not part of the trusted baseline.
- **Reject:** content whose primary purpose bypasses host permissions or duplicates a private runtime rather than teaching reusable method.

A good skill answers: "How should a practitioner do this work well?"
Its companions explain normal review and attacks on residual confidence. None requires a particular agent hierarchy or grants permission to bypass host constraints.

## Portable references

- [Portable authoring principles](references/authoring-principles.md) — discovery/retrieval, progressive disclosure, skill shapes, risk-matched specificity, composability, durable-vs-volatile knowledge, RED grounding, source curation, and eval design.
- [Evaluation design](references/evaluation-design.md) — outcome/convention separation, fixtures, judge calibration, negative space and bounded revision evidence.
- Local `evals/` fixtures, when present, describe realistic requests and expected observations; adapt execution to the available environment.
