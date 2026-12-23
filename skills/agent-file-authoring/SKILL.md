---
name: agent-file-authoring
description: Author concise agent instructions and role charters. Use when changing agent prompts, scope, permissions, handoffs, evidence duties, or completion rules in any host's agent configuration. Not for reusable skill authoring (use skill-authoring).
---

# Agent File Authoring

Agent files are executable role charters. Keep them **small enough that the profession remains visible**.

## Interview the role before drafting

Use the job and a difficult example to answer the questions that matter.

- **Professional judgment.** What choice must this person settle even when another issue attracts attention? What changed fact would reverse the choice or put it outside their authority?
- **Added value.** What would the same model already decide unaided? What consequential error, omission or unnecessary escalation should this charter prevent? For a revision, what should improve over the incumbent?
- **Communication economy.** What must a person and the next practitioner understand or do? Which explanation saves them a lookup or prevents a wrong action? What can disappear without losing a condition, exception or decision?
- **Organization.** Which commitment must survive a better way of working? What evidence would justify proposing a change, and who can accept it?
- **Specialist practice.** What judgment must remain when no skill is available? Which technique belongs in reusable guidance?

Answer from accepted context first. Resolve factual gaps through available evidence or the appropriate specialist. Group remaining decisions for the owner through the established coordination path. Keep moving on independent work.

Turn durable answers into short instructions about judgment and limits. Use contrasting situations as evaluation cases. Leave the interview transcript out of the charter. For example, if a proposed label conflicts with accepted behavior, what architectural choice remains after rejecting it?

## Authoring method

1. Read the host's instruction format, current project requirements, relevant evaluations, and existing permissions before editing. Do not assume a particular agent directory or runtime.
2. Define the role in this order:
   - **profession / authority** — what judgment this role owns;
   - **quality instincts** — what a strong practitioner notices and optimizes for;
   - **hard boundaries / execution contract** — what it may not decide or mutate, plus only the workflow mechanics the model must remember.
3. Prefer broad principles that transfer across repositories. Do not turn one incident, language, tool, or file layout into a universal directive. Use ordinary, consistent terms and explain necessary technical distinctions with examples. In new and revised charters, make understandable communication a professional responsibility whenever the role communicates with people or other practitioners: describe the outcome, decision, finding or required action in words before giving its exact reference. Preserve conditions, exceptions, uncertainty and machine-facing values. Routine communication must work from the charter alone; direct substantial writing or document-organization work to relevant shared methodology (such as `technical-communication` when available), without copying it or requiring a skill load for every reply.
4. Leave professional methods to the practitioner. Handoffs pass the goal, scope, decisions, evidence and remaining work through existing records or references, not ordinary specialist technique or whole conversations. A method belongs in the handoff only when an agreed requirement or host constraint fixes it.
5. Treat permissions and control-plane enforcement as the hard boundary. Do not restate mechanically enforced rules as long procedural checklists unless model behavior still depends on remembering the distinction.
6. Keep the charter about the role's profession. Shared report formats, learning bookkeeping and evidence procedures belong in on-demand methodology or existing tools; keep only the role's trigger and responsibility. Direct system knowledge to its owning document and work state to existing operational records. Give producers responsibility for preserving obligations during scoped edits and reviewers responsibility for detecting contamination or lost meaning; use `technical-communication` for the shared method, including its fallback when Loom is unavailable. Do not require a separate report file for every dispatch when one existing result can serve both the caller and the next specialist.
7. Replace or merge superseded rules; do not append a second policy layer. Read the resulting charter together with its selected skills and automatic host context. Resolve contradictions such as "always send earlier findings" alongside "form an independent opinion", or "keep working until done" alongside an oversized assignment. Use the same terms for goal, decision, evidence, remaining work and next step across the affected guidance. Check whether reporting, traceability, decision capture or amendment instructions reward opaque identifiers, history accumulation or formalism over meaning. Preserve stable reply labels while a choice is open, but record the accepted choice and its conditions in words. Integrate changes into the current instructions and governing artifacts instead of appending conflicting rules; preserve discoverable provenance.
8. Historical prompt wording is implementation, not authority. Before deleting a rule, identify the accepted behavior it served. If still required, give it a production home: enforcement, the responsible charter, or an on-demand skill the role actually loads. Evals verify that home; they do not replace production instructions.
9. Define who resolves uncertainty. Have the role check accessible facts, decide delegated choices and test assumptions within its permissions. If another owner must act, route the smallest unresolved question with its consequence and continue independent work. Noticing a gap grants no new authority to decide or mutate. A handoff cannot turn an assumption or reported pass into accepted authority.
10. Keep permissions least-privilege and reviews outcome-neutral. Separate an independent first assessment from a follow-up: the first forms observations from current artifacts and source evidence before earlier opinions, then reconciles unresolved findings before the final verdict. A follow-up uses the relevant prior findings from the start. Check automatic history, inherited instructions and tool-visible prior verdicts as well as dispatch text. A new session is only a possible isolation mechanism: verify what that session actually receives. If the host cannot suppress or establish the absence of earlier opinions, describe the review as context-informed, not independent; use an available isolated reviewer when independence is required, or report that limit. Do not discard known findings, widen permissions, or create a new report merely to conceal the limitation.
11. Use existing host state and tools where available. Prefer fresh sessions for new bounded work, while allowing same-task reuse when context remains useful. Repeated resumes without progress call for narrowing or a different approach, not an arbitrary count limit or automatic approval. Keep these choices with the caller, not a new workflow engine; do not assume an uninstalled context-control feature exists.
12. Add realistic behavioral evals for changed decisions and outcomes, not required phrases. Cover ordinary successful continuation as well as fresh dispatch, overgrown tasks, stale handoffs, known-incomplete work and authority crossing. Score actions and resulting artifacts, not just the final prose.
13. Do not weaken a realistic eval merely because the current model fails it.
14. Search for contradictory old wording, validate deterministic CI, and run the smallest relevant live eval set before merge. State explicitly which checks did not run.

For a [professional interview](references/professional-qualification.md), supply every premise needed for a required judgment. Vary one fact at a time. Assess independent duties separately before comparing answers. Retain a new instruction only for an identifiable responsibility or benefit. A tie on an easy case cannot retire a required boundary. Confirm operational claims in real work.

A useful test: **would these instructions help an experienced human professional exercise judgment, or are they micromanaging the profession?**

## Make workspace ownership self-contained

For an agent that creates or coordinates working directories, its charter must define **scratch** as disposable data for a bounded operation, removed after its consumers finish and needed results are preserved, and **work** as resumable task state, retained across sessions until the owning work is complete and its needed outputs are durable. Include the cleanup responsibility in the charter itself; do not require an installed skill or Loom to supply this distinction. Skills that manage workspace state need the same essential definitions independently. Keep these terms consistent across the affected instructions without adding directory policy to unrelated roles.

Direct the agent to use discovered host workspace capabilities and their returned allocation or, only when the capability is absent, the standalone root `AGENT_WORKSPACE_ROOT` with `${XDG_DATA_HOME:-$HOME/.local/share}/agent-workspaces` as the default and separate `scratch/` and `work/` areas. A denied or failed manager operation must not trigger a bypass. Verify suitable actual storage and capacity; avoid ad-hoc home folders and silent `/tmp` fallback. A subagent exit is a cleanup checkpoint, not permission to delete unfinished work. Require a known owner, purpose, cleanup condition and final disposition: removed, retained with a reason, or blocked with the next action. Preserve required changes, local-only commits and evidence before deletion; keep tool and filesystem permissions with the host.

Review guidance lives in `ASSESSMENT.md`; adversarial validation lives in `QA.md`. Keep these optional perspectives distinct from the authoring method. [Context-policy cases](evals/context-policy.json) test contradictory handoffs and oversimplified session rules. [Uncertainty cases](evals/uncertainty.json) contrast a fixed fact with a delegated choice. Fixture existence is not a passing result.
