---
name: work-decomposition
description: Define useful milestones, completion contracts, coherent context-bounded work groups, change surfaces, and dependencies before creating a delivery plan. Use when agreed work needs a Definition of Done, intermediate goals, task boundaries, or evidence and stopping conditions, including oversized execution units, one-task-per-file fragmentation, hidden integration work, or shared-state parallelism risks. Not for inventing product requirements or fixed scheduling policy.
---

# Work Decomposition

**Analyze finely; dispatch coherently.** Keep each task small enough that its owner can understand, perform and verify it without keeping several largely separate problems in mind. Ten concerns may need three tasks, or one broad concern may need several. Task count is not the goal: too many fragments add handoffs; oversized tasks cause repeated reading, lost context and expensive retries.

This skill proposes work groups and dependency/coordination facts for the project's delivery plan; it does not require a planner agent, scheduler, or plugin. Ordinary implementation choices remain within implementation scope. Accepted product meaning, design, architecture, constraints, and exclusions remain inputs: ask their decision owner about unresolved meaning, and do not hide a changed promise inside an implementation task. A decision update needs authorization and a named owner, not just a writable requirements file.

## Define the completion contract

Keep **Definition of Done** and **acceptance criteria** complementary. The Definition of Done is the applicable shared quality baseline for completed work; acceptance criteria describe the particular outcome. Reuse established engineering, compatibility, documentation, review, and verification obligations where they apply. If there is no named DoD document, use the existing applicable obligations; its absence is not a gate. Do not invent universal coverage targets, new approval gates, or stronger product promises to fill a checklist.

For each bounded assignment, preserve a short completion contract in the existing plan or handoff:

- **Purpose and boundary:** what becomes true, how it contributes to the parent goal, and what this assignment does not own.
- **Acceptance and quality:** observable outcome-specific conditions and the shared quality obligations allocated to this assignment, with references to their authority.
- **Evidence and ownership:** how each required condition can be checked, its responsible owner and acceptance boundary, including any mandatory downstream review or assembly proof. A test name alone does not explain the expected result.
- **Stopping point:** return when the criteria and quality obligations allocated to this assignment have sufficient current evidence. Identify any permission, unresolved decision, or unavailable prerequisite that prevents its own completion.

Allocate obligations through the accepted request, plan or responsible caller. A local assignment is complete when its allocated acceptance criteria and quality obligations are satisfied. Mandatory downstream obligations remain open at the parent acceptance boundary; local completion neither satisfies nor waives them. For example, implementation, regression tests and documentation may belong to one assignment while independent review belongs to a subsequent reviewer. The implementer can return DONE for its work so review can start; the parent outcome remains incomplete until review and every other required parent condition are evidenced.

Do not let an executor move a failed or unavailable check to a follow-up merely to claim completion. A material gap in allocation belongs with the responsible caller or decision owner; continue independent work while clarifying it. Allocation changes who establishes each condition, not the binding guarantees or the need to address a known defect in the assigned outcome.

A small fix may express this in a few sentences. A product goal can outlive many completed tasks; state the bounded change, increment, or investigation being completed rather than pretending an evolving product is finished forever. A plan or specification can be complete for its purpose while its proposed implementation remains unbuilt and unproven. Match delivery to the assignment: preparing a reviewable PR does not imply permission to merge or deploy it.

Completion is not a license to ignore a real defect. Address an observed in-scope failure or material risk to the accepted outcome; if relevance is uncertain, choose the smallest check that could change the completion decision. Keep optional improvements advisory. Discovery alone does not authorize more work. Reopen a satisfied condition only when changed requirements, changed relevant artifacts, or new evidence undermine it. A timebox ending, task split, or handoff preserves progress but does not satisfy unmet criteria.

## 1. Discover the work before drawing task lines

Start from outcomes and guarantees, not a file list. Inventory mandatory requirements, rules that must remain true, agreed scenarios, interfaces, and exclusions. Use these questions only when they change the work:

- **Capability:** what distinct outcomes must become true?
- **Ownership:** which module or responsibility naturally owns each concern?
- **Boundary:** where do data, control, permissions, state, evidence, or failures cross between components? What must both sides agree on?
- **Composition:** which user-visible outcomes need several real product-owned parts? Record which groups together enable each scenario; a scenario is not automatically another task.
- **Change surface:** inspect current producers, consumers, schemas, configuration, generated sources, tests, and documentation relevant to the outcome. Ground paths and resources in current inspection; mark guesses `[unverified]`. Include shared databases, test ports, caches, and indexes.
- **Preservation:** what must stay true during rollout and afterward? Check migration, compatibility, safety, and recovery where they matter.

Carry accepted consequence analysis, including `technology-impact` conclusions when present, into mitigation outcomes, owners, dependencies and observable checks. A risk acknowledgement is not mitigation. Newly discovered material consequences go to their existing decision owner; do not invent policy or a separate task for each question.

Read-only discovery can extend beyond likely write paths. A likely change surface is not proof that no other consumer matters, nor permission to edit outside scope. Inspect important neighbors before handing off executable work. Request the smallest needed write scope through the host's normal process. Planning-only work may leave exact paths unresolved when the uncertainty and discovery owner are clear.

### Choose the next meaningful milestone

For substantial product work, identify intermediate goals before grouping implementation tasks. Prefer a narrow usable increment through the real product: a person can perform a meaningful task, inspect its result, and learn whether the product serves the overall goal. Reuse agreed milestones when they exist. A local fix or one coherent change does not need an added milestone structure.

A **milestone** is a checkpoint reached through evidence of an outcome. An **increment** is the working addition it demonstrates. A phase may group work toward a goal; a wave only schedules work that can proceed together. These are useful distinctions, not a mandatory hierarchy. Completed tasks or waves alone do not establish a milestone.

For each proposed milestone, state what becomes possible, how it advances the parent goal, the demonstration or other acceptance evidence, and its scope and required guarantees. Identify who assembles the result and who checks the evidence. A controlled demonstration need not be a public release; its acceptance must not imply that later capabilities or release obligations are satisfied.

Choose the smallest complete path that can produce that evidence. A prerequisite earns its place by explaining what would fail in that path, or which material uncertainty would invalidate dependent work, if it were postponed. Preserve real safety, compatibility, migration, and architectural dependencies. Completing an entire subsystem's later capabilities is not automatically a prerequisite to using its narrower capability now. An early technical milestone can instead resolve a decisive uncertainty; name the question, discriminating evidence, and the product outcome it enables, without presenting the experiment as usable product delivery.

Detail the next milestone enough to execute and verify it. Keep later outcomes and accepted obligations visible with owners, proof paths, dependencies, and a point at which to refine them; do not freeze speculative task detail merely to fill a complete graph. A smaller increment changes sequencing, not accepted end-state scope. Changes to product promises or guarantees still belong to their decision owner.

## 2. Group, then test every proposed separation

Prefer a **merge** when concerns have the same natural owner, dependency position, closely related files, and verification story; fit one focused task; and gain no meaningful independent execution or context reduction from separation. Route registration, validation, handler, serialization, and API documentation for one small endpoint usually belong together. Separate bullets, names, files, clauses, or stories are not reasons to split.

Keep groups **separate** when merging would hide an important boundary:

| Boundary test | Why it matters |
| --- | --- |
| Different natural owner or module responsibility | Prevents duplicate implementation and ambiguous handoff. |
| Hard dependency or independently landing contract sides | Prevents downstream work assuming a capability that does not exist yet. |
| Safety, irreversible migration, or separate rollout/rollback | Keeps a hazardous operation from disappearing inside routine edits. |
| Shared mutable resource requiring coordinated publication | Prevents lost writes, incompatible snapshots, or unsafe tests. |
| Multiple independently delivered product stages | Makes integration and proof prerequisites visible; does not require one task per connection. |
| Meaningful independent parallelism | Allows genuinely independent progress, not repeated coordination. |
| Context needed to understand and verify the task | Avoids requiring several independent investigations or a large changing working set at once. |

For each boundary, name what breaks if it is removed. If nothing material breaks, consider merging. Conversely, split a broad group when it hides a safety, dependency, ownership, or context problem. One coherent task can own implementation, tests, and docs across several files; it need not be one task per layer.

### Size by execution fit, not by task count

Estimate what the owner must hold in context together, including source, examples, tool output and acceptance criteria. Leave room to interpret a failed check, correct the work and verify it again. Use the host's context estimate and the task's declared budget when available. The time a build spends running says little about the context its owner needs.

Separate an investigation or decision from dependent implementation when its answer could reshape that implementation. For example, deciding what restart must mean can be one task; implementing the agreed behavior can be the next. A small implementation and its regression tests normally stay together. Many mechanical edits with the same context may also fit one task.

Do not impose a fixed maximum for files, tokens, steps, tasks, or session resumes. Repeated rereading, lost constraints, new unrelated questions, or resumed runs without a useful result are reasons to inspect task size—not proof by themselves that work is wasted. Preserve sound work and narrow the unfinished part before dispatching again. A fresh session with the same oversized assignment does not fix the task.

If execution reveals more scope, uncertainty or context than planning could know, **split only the remaining work**. Keep completed evidence attached to the result it actually proves. Update dependencies and remaining verification; do not mark the original task complete merely because its unfinished work was handed over.

### Sequence accepted preparation

When the accepted realization includes preparatory refactoring, make its enabling outcome, preserved behavior, and dependent feature visible. Small local preparation, the feature, and their checks can stay in one coherent task. Separate them only when a real decision, ownership, context, migration, or rollout boundary warrants it; neither a refactor nor multiple steps automatically requires an extra planning stage or separate pull request.

For wider preparation, assign the needed compatibility work, migration, caller updates, obsolete-path removal, and verification to actual owners. Order them using the accepted rollout constraints; deletion depends on the remaining consumers and recovery obligations, not just the new path compiling. Stop preparation at its agreed purpose. A structural question discovered while decomposing work goes to its decision owner rather than becoming an invented implementation task. Preserve any agreed deferral's current limitation and useful revisit trigger in existing records; a deferred required outcome remains incomplete.

### Handoffs that let the next task start fresh

At meaningful task boundaries, identify what the next owner needs without requiring the old conversation. Use one short entry in the existing result store or project notes: goal and revision, decisions or changes, evidence and limits, unresolved work, and next useful step. Link to code, documents and full evidence. No new report file, schema, plugin or approval stage is required.

A reference must be retrievable, and a sampled excerpt may omit important qualifications. The recipient should read essential records in full and check their revision and applicability. A handoff does not certify completion or create authority. Preserve an important rejected option and its reason when that prevents reopening the same discussion; do not carry every speculative branch forward.

A continuation may use earlier conclusions. An independent first assessment instead needs accepted requirements, current artifacts and source evidence before prior opinions. Keep earlier finding references available for reconciliation before its final verdict. Session choice and host context settings remain the caller's responsibility.

## 3. Preserve guarantees and the assembled proof path

Assign each obligation to an outcome, constraint and testable verification, not merely a label. Across groups, name both sides, the shared guarantee, and who integrates and proves it. Keep local verification distinct from whole-product proof. Separate UI and backend tests do not establish that the real UI and backend work together.

For each accepted assembled scenario, record the required groups, the milestone it supports when applicable, and its proof owner. The sibling `product-acceptance` is optional guidance when available. Without it, state the accepted claim, meaningful entry, real product-owned stages, where state comes from, external substitutions and their limits, and an externally meaningful assertion. Record evidence or mark the check unexecuted. The [worked example](references/boundaries-and-example.md) illustrates milestones, prerequisites and proof ownership. Integration or acceptance can stay in an existing group when coherent. Place proof at the earliest useful increment and at uncertain connections whose failure could invalidate dependent work, not as a ritual for every group.

Review a demonstrated milestone against both its own criteria and the parent goal. Check whether relevant earlier capabilities still work and whether actual use exposes a missing workflow step, confusing behavior, or an assumption that should change later work. Preserve valid results and revise only affected remaining groups, dependencies and proof. Route changes to accepted meaning to their owner. Record what was learned and the next useful outcome in the existing plan or result; no new approval stage or report format is required.

## 4. Describe safe parallelism without assuming a runtime

Dependency independence is necessary but not sufficient. Check contracts, files, generated outputs, shared test state, caches, databases, ports, and publication steps. Inspect the host's actual coordination facilities; **do not assume file locks exist or that a lock makes overlapping work correct**. A lock on one edit may still allow stale reads, incompatible changes or test interference.

Overlap needs coordination, not a blanket ban on parallelism. Use disjoint ownership or isolated worktrees/test resources, an agreed interface, or an integrator who publishes changes in order. Before an overlapping edit, reread after intervening changes, reconcile with the current contract, and verify the combined result. Order conflicting operations when safe coordination is unavailable. Independent analysis or disjoint changes can still proceed. Keep the logical dependency separate from the host's coordination limits.

Give created directories an owner and lifetime. **Scratch** is disposable after a bounded operation and preservation of required results; remove it once its consumers finish. **Work** is state needed to continue unfinished work; retain it across worker exits and restarts until the owning work completes and required changes, commits and evidence are durable. A shared development worktree usually needs work retention, even if its creating worker finishes first. Pass its path and cleanup condition to the continuing owner; session end is a checkpoint, not deletion authority.

Use discovered workspace capabilities and their returned allocation or, only when that capability is absent, `AGENT_WORKSPACE_ROOT` with `${XDG_DATA_HOME:-$HOME/.local/share}/agent-workspaces` as the default and separate `scratch/` and `work/` areas. Do not bypass a denied or failed manager operation. Verify the filesystem and capacity instead of assuming `/tmp` is suitable. At completion, resolve each owned directory as removed, retained with a reason, or blocked with a next action. Preserve other consumers and required files/local-only commits; use Git-aware removal for worktrees.

## Output: compact candidate groups

For substantial delivery work, lead with the milestone outcomes, their contribution to the overall goal, and the next demonstration and evidence gaps. Keep this readable without task IDs; references can provide the detail. Distinguish an achieved outcome from planned or unexecuted proof.

Name each task and dependency by the outcome it delivers. Keep its tracking number available for lookup. In a design document, refer to the resulting behavior and link to the task only when its history matters.

Write each assignment so a fresh owner can tell what to achieve and recognize success. Use the existing plan or handoff format.

- Lead with one observable outcome and the parent goal it advances.
- Give the owner the binding requirements, authorized scope, and any prerequisite or ordering constraint that affects their work. Explain what the prerequisite establishes. Identify the owner of any required downstream integration or review.
- State what would demonstrate the outcome. Where a plausible wrong implementation could pass a superficial check, name a case that distinguishes it. Keep required commands or verification conditions exact. The owner chooses the implementation and adapts it in response to what the checks reveal.
- Point to the relevant source, accepted decision or dependency result where the owner can retrieve the full details. Keep qualifications that affect the next decision in the brief. Include a skill suggestion when it helps the owner choose an approach. A suggestion alone supplies no evidence that the owner loaded or used it.

Keep the reasoning behind a split or merge in the plan when it matters for coordination or later revision. A small assignment can fit in a paragraph.

## References and evaluation

- [Completion and evidence](references/completion-and-evidence.md): shared terminology, bounded examples, status distinctions, and primary practice sources.
- [Worked boundaries and task brief](references/boundaries-and-example.md): endpoint merging, migration separation, usable increments, and combined proof.
- [ASSESSMENT.md](ASSESSMENT.md): normal conformance checks.
- [QA.md](QA.md): residual coupling and false-confidence attacks.
- [Portable evaluation cases](evals/cases.md): bundled prompts and standalone execution instructions.
- [Context and handoff cases](evals/context-and-handoffs.json): task sizing, preserving work, and useful result references. These are fixtures, not executed results.
- [Preparation cases](evals/strategic-programming.json): coherent local preparation and accepted migration dependencies; these are decision exercises, not executed results.
- [Completion cases](evals/completion.json): parent-goal links, shared quality, proof ownership, and unfinished work preserved across task splits; fixtures are not executed results.

**Standalone package:** copy this complete directory, including `references/` and `evals/`. No sibling skill is required. Optional collection-only maintenance resources, when using the full library checkout, are `evaluations/selective-enrichment/README.md` (matched comparison protocol) and `evaluations/selective-enrichment/PROVENANCE.md` (baseline identities/adaptation mapping), relative to the collection root. They are not standalone dependencies; without the preserved comparison materials, run the bundled cases as decision exercises rather than claiming a four-variant comparison.

**Source lineage:** selectively adapted from `nrkno/mats-opencode-setup`, `skills/work-decomposition/{SKILL.md,ASSESSMENT.md,evals/evals.json}`, revision `3f26d834d84e4f24e14366864a9319f81201e6cb`. Original SKILL SHA-256: `2c9e7b190e1863a937e302dc1593fe19b578bb184db52a73893ba3e1681c64d2`; no separate license field was declared there. This is not a verbatim copy: grouping, guarantee, and composition methods were retained; fixed agent/scheduling routing removed; host-dependent stale-read/shared-state coordination made explicit. No external checkout is required to use this package.
