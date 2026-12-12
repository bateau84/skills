# Initial source assessment: documentation information ownership

## Verdict

**Source conformance: PASS within the inspected boundary. Readiness verdict: evidence pending, not approval.** I found no material source defect to classify as CRITICAL, MAJOR or MINOR in the two candidates. The changes give the shared information-ownership method a production home, remove the demonstrated architecture fallback that stored follow-up work in permanent documents, preserve meaningful limitations and history, and leave authority with the existing roles and records.

**Behavioral execution: UNPROVEN in this initial assessment.** I have not yet examined the separately produced validation artifacts. In particular, source inspection and response-only fixtures cannot establish that a real destination saved an obligation or that its intended successor can retrieve it. That is an evidence boundary, not a confirmed implementation defect or an automatic severity escalation.

This report records my observations before reconciliation with any research summary, validation report, or earlier verdict. A later reconciliation should preserve this initial assessment and identify any conclusion changed by new evidence.

## Inspected revisions and context

Both worktrees were on `feat/documentation-information-ownership`, with HEAD still equal to the supplied base:

| Repository | Base / HEAD | Tracked diff SHA-256 at inspection |
| --- | --- | --- |
| `/workspace/scratch/50e5e97aad6e/skills` | `303cba8203a8b3229921db3ffbcbcb9c28417e05` | `18da6ddc6b2682452b8c024186c096f92d835583c48101ab3319a2ff962111a0` |
| `/workspace/scratch/50e5e97aad6e/agents` | `0754a046e8a9970203ad4b4caaed12db29a04226` | `9a58efe6e697bbd62655c936630379f1af7477a63c3bedcef016ece5befecfec` |

I also inspected the untracked `skills/skills/technical-communication/ASSESSMENT.md`, SHA-256 `84fbf45bd098b8653a15aac2c44799d8547a5e34be42c2d2c8a35f033d8e3912`. It is part of the reviewed candidate and must be included with the eventual changes if that candidate is delivered.

The reviewer was created with `fork_turns: none`. The supplied task, raw source, diffs and relevant methodology were the initial inputs; no parent research notes or validation verdicts were read. The same underlying model and shared filesystem remain in use. This is a separate source-first review context, **not** evidence of model independence, anonymized judging, or strict isolation from all possible host context. A status/hash inventory exposed filenames and hashes of validation fixtures being created concurrently; their semantic contents and results were not used here.

Paths below are relative to the two repository roots shown above. `skills/...` paths refer to the skills repository; `agents/...`, `README.md` and `evals/...` refer to the agents repository unless stated otherwise.

## Findings

### Material defects

None demonstrated within the source boundary inspected. No source correction is requested by this initial assessment.

### Open evidence boundary

**U1 — UNPROVEN execution and successor continuity; no assigned defect severity.**

- **Relevant paths:** skills repository `skills/technical-communication/SKILL.md:30–33`, `skills/technical-communication/evals/reader-tasks.json`; agents repository `evals/documentation-maintenance.json` and `evals/README.md:38–47`.
- **Required boundary:** when an unresolved note is removed, the actual authorized destination must contain the obligation and be retrievable by its intended successor. When no such destination exists, relocation remains incomplete and the source obligation remains recoverable.
- **Evidence observed:** the production method explicitly requires this. The response fixtures explicitly prohibit claiming an external write and therefore can test only proposed dispositions. The agent fixture instructions call for materialized source facts and inspection of resulting artifacts/actions, and expressly reject a pass from fixture existence.
- **Consequence:** this review cannot yet support a claim that the combined agents and skills perform the transfer correctly in a real or representative execution, or that the change improves comprehension or cost over the baseline.
- **Owner / next evidence:** the existing validation work should supply its actual inputs, actions, resulting documents/records, successor visibility, and bounded observations. Reconcile those artifacts against the source criteria; do not add a new review stage or a broad benchmark requirement merely to close this note.

## Evidence supporting source conformance

### One shared method owns the distinction

`skills/technical-communication/SKILL.md:10–22` classifies information by its purpose and continuing relevance. It separates system meaning, operational work state and historical execution evidence, while explicitly allowing acceptance/supersession state, release facts, meaningful dates and version constraints in engineering documents. Its table does not make persistence equivalent to system knowledge.

The same section preserves intended versus implemented behavior: accepted requirements establish promises; supported behavior and real limitations remain in their owning implementation or version documentation. Verification criteria and consequential uncertainty stay beside the claim they qualify. This blocks both tempting errors: weakening an accepted requirement to match today's implementation and removing the limitation that tells a reader the capability is not established.

The new `skills/technical-communication/ASSESSMENT.md:5–10` evaluates semantic preservation, actual transfer contents, one authority, meaningful history and scoped work. Its QA companion challenges false confidence through failed writes, inaccessible private notes, mixed paragraphs and dated constraints. Those are distinguishable review and adversarial perspectives, rather than extra producer workflow stages.

### Continuity is checked before deletion

`skills/technical-communication/SKILL.md:26–33` prefers an existing authority, preserves the action, reason, completion condition, evidence and actually assigned owner, and checks that an existing issue still represents the obligation. It does not infer resolution from an old date or invent ownership.

Line 32 requires a saved, successor-retrievable destination before source removal. Failed or merely proposed transfers do not count. If no authorized persistent destination is usable, the producer reports the gap in the current handoff and retains the existing unresolved source. This exception preserves continuity without encouraging new permanent tracking sections.

The fallback is portable: ordinary issues, PRs, work logs and persistent handoffs remain usable without Loom. The method prohibits mirrored changing status, new tracking infrastructure, mandatory files and extra gates. The work-handoff producer and assessment reinforce these boundaries at `skills/work-handoff/SKILL.md:10–12` and `skills/work-handoff/ASSESSMENT.md:15`.

### Demonstrated contradictory production guidance was changed

The baseline architecture skills explicitly told a producer to keep follow-up obligations and known owners in the architecture artifact when no task record existed. The candidate replaces that fallback with the shared continuity method at:

- `skills/architectural-design/SKILL.md:78–88`;
- `skills/architectural-decision/SKILL.md:63–67`;
- `skills/architectural-spec/SKILL.md:60–66`.

These changes preserve the guarantee's verification criterion and reliance limit locally while placing execution assignment, schedule and progress operationally. They retain the distinction between decisive feasibility evidence required to justify a design and implementation conformance that can legitimately occur later. Scheduling a feasibility check still does not make the dependent design ready.

The revised architectural fixtures preserve the original exact interface and cancellation semantics. Their new proposed operational handoffs are explicitly response-only; they do not purport to prove persistence. This is a legitimate change in information placement, not deletion of the load-bearing proof obligation.

### Ordinary production and review can discover the method

The role changes provide short triggers and responsibilities rather than copying the transfer procedure. The substantive-document paths are visible in `agents/architect.md:69`, `agents/coder.md:127`, `agents/specifier.md:55`, and `agents/designer.md:141`. General retains coordination at `agents/general.md:188–196`; Task-manager retains the existing plan/work-record authority at `agents/task-manager.md:171`.

Review remains assessment-only. `agents/reviewer.md:117–125` retains the no-source-edit constraint and points to the shared conformance assessment. `agents/critic.md:80–86` challenges lost obligations and misleading cleanup through QA. No permission fields, new agent, mandatory documentation stage, approval mechanism or registry were introduced.

The agent authoring and skill authoring methods also direct future authoring toward the same shared owner. Their domain companions check loss of meaning and unavailable-tracker composition rather than treating a skill-load declaration as proof.

### History, authority and OKF semantics remain intact

`agents/architect.md:98` preserves a finding's conclusion and revisit trigger in an artifact when they explain the design's limits or rationale, while the finding's workflow disposition stays in its review record. `agents/architect.md:138` narrows `Status` to document/decision acceptance, not delivery progress; it does not delete the field.

The architecture skills retain required metadata, stable references, `Satisfies` and profile-assigned relationship headings (`architectural-design/SKILL.md:94–96`, `architectural-spec/SKILL.md:70–72`, `architectural-decision/SKILL.md:71–73`). `skills/documentation/SKILL.md:51` preserves metadata, anchors and profile-configured relationships and continues treating OKF as optional host integration. The change does not redefine OKF serialization or claim that graph validity proves semantic truth. Actual OKF tooling was not exercised by this review.

### Engineering economy is proportionate in the inspected design

The central procedure is added once. Consumers carry brief domain-specific triggers and invariants. The touched producer guidance keeps the accepted architecture/requirements/design/documentation ownership split; it does not create parallel documents to avoid editing existing ones.

Cleanup is confined to relevant passages during substantive work. Obsolete annotations do not become tasks automatically; only unresolved obligations require a real continuation destination. A legitimate dated ADR, compatibility rule or migration fact can remain. Those limits appear in `skills/technical-communication/SKILL.md:28–33`, `skills/documentation/SKILL.md:18–20`, and `agents/general.md:190`.

I found no demonstrated bad Engineering Economy in the candidate source. This is a structural assessment of the chosen approach, not a measured claim of fewer tokens, faster reading or lower lifetime maintenance cost. More repeated loads or an inadequate ordinary task would need observed evidence before being reported as a performance defect.

## Validation and research limits

The changed research/evidence guidance remains sound at source level: a public API contract is not installed proof; earlier research needs applicable provenance; unresolved feasibility remains locally understandable; current assignments move without taking the claim's conditions with them. No newly introduced empirical claim was found in these instructions.

The edited JSON fixtures contain accepted source facts, consequential traps and negative expectations. Response-only cases honestly limit their output to proposed text, while the agent fixtures require materialized source and output inspection. These are scenario definitions, not observed outcomes. The changed response prompts cannot alone establish a baseline-versus-candidate effect because they directly request the target information placement. An eventual comparative claim would need matched inputs and appropriately independent judging. The existing four-condition reader-comparison guidance is relevant only if that comparative claim is made; it is not a new merge gate for this change.

Checks actually run:

- `git diff 303cba8203a8b3229921db3ffbcbcb9c28417e05 --check` in the skills repository: exit 0.
- `git diff 0754a046e8a9970203ad4b4caaed12db29a04226 --check` in the agents repository: exit 0.
- Python standard-library JSON parsing of the three changed evaluation JSON files: succeeded.
- Direct source/diff inspection of all changed tracked paths, the new technical-communication assessment, the surrounding role boundaries, and relevant producer/authoring guidance.

Not yet checked: separately produced evaluation outputs, external research notes/sources, real Loom or issue/PR services, human reader trials, the OpenCode runtime, empirical comparative improvement, publication/installation order, or repository-wide unchanged guidance outside the affected producer/consumer path. No repository files were edited, and no commit or remote mutation was performed by this reviewer. This report is the sole written review artifact.

## Skills used

- `aos-reviewer`: source-first assessment, bounded verdict, evidence/severity separation, and explicit context limits.
- `skill-authoring`, including ASSESSMENT, QA and authoring/evaluation references: production completeness, composition, proportionality, meaningful evaluation and evidence claims.
- `agent-file-authoring`, including ASSESSMENT and QA: authority, permissions, role-local discovery, floor migration and continuity across handoffs.
- `technical-communication`, including ASSESSMENT and QA: information ownership, semantic preservation, destination verification and historical negative cases.
- Relevant producer guidance consulted to test conformance: `architectural-design`, `architectural-decision`, `architectural-spec`, `behavioral-spec`, `design-specification`, `documentation`, `software-engineering`, `work-handoff`, and the `work-decomposition` completion-and-evidence reference. This was review of their applicable method and changes, not performance of their production roles.
