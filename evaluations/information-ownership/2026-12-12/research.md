# Information ownership research

This is a historical investigation and validation record for the documentation-ownership change. It is not a current work tracker or a second methodology. The reusable method lives in `skills/technical-communication`.

## Scope and evidence

Inspected `bateau84/skills` at `303cba8203a8b3229921db3ffbcbcb9c28417e05` and `bateau84/agents` at `0754a046e8a9970203ad4b4caaed12db29a04226`. Bounded reference inspection covered Loom at `785c3dfb34104a70f1d7f71389208eb63c8e1d4d` and OKF-MCP at `7392e71e76852ebb96e69b6be402b27b4b6299ec`. Neither reference repository was changed or runtime-qualified here.

The investigation read the shared communication and documentation methods, requirements/architecture/design/implementation methods, authoring guidance, relevant assessment and QA companions, eight affected agent charters, existing handoff/concern/plan conventions and relevant evaluation inputs and retained outputs. Searches of other roles did not reveal another permanent-document destination requiring a role-specific edit. This is a scoped review, not a claim that every instruction in all four repositories was audited.

## Findings

### 1. The shared fallback explicitly permits operational state in a system document

The baseline [technical-communication method](https://github.com/bateau84/skills/blob/303cba8203a8b3229921db3ffbcbcb9c28417e05/skills/technical-communication/SKILL.md#L23-L27) groups missing tasks, decisions and sources together. It directs the author to preserve their meaning in the current authorized document. Its example is a pending cancellation-platform check before design readiness, with no task or owner assigned.

The continuity intent is sound. The destination instruction is the conflict: missing work tracking becomes a reason to put work tracking into the design. The correction separates claim-relevant uncertainty from the experiment or assignment needed to resolve it, and preserves the source obligation until a retrievable transfer succeeds.

### 2. Architecture methods and normal assessment reinforce the same fallback

The baseline [architectural-design method](https://github.com/bateau84/skills/blob/303cba8203a8b3229921db3ffbcbcb9c28417e05/skills/architectural-design/SKILL.md#L76-L88), [architectural-spec method](https://github.com/bateau84/skills/blob/303cba8203a8b3229921db3ffbcbcb9c28417e05/skills/architectural-spec/SKILL.md#L60-L68) and [architectural-decision method](https://github.com/bateau84/skills/blob/303cba8203a8b3229921db3ffbcbcb9c28417e05/skills/architectural-decision/SKILL.md#L61-L67) explicitly retain missing-task obligations and ownership gaps in the artifact. Their assessment companions reward that behavior. Thus an author and reviewer can both follow their instructions while leaving operational information in permanent architecture.

The previous [durable-references case](https://github.com/bateau84/skills/blob/303cba8203a8b3229921db3ffbcbcb9c28417e05/skills/technical-communication/evals/reader-tasks.json) expressly requests a handoff that remains in `docs/architecture/release-control.md`. Its [retained response](https://github.com/bateau84/skills/blob/303cba8203a8b3229921db3ffbcbcb9c28417e05/evaluations/architecture-readability/2026-12-09/durable-references.response.md) contains an unassigned feasibility check and pending notification verification. This is inspectable evidence of that instruction/output pattern in a supplied-input exercise. It is not a new baseline run or proof of causation for a user's production document.

The method and corresponding future fixture expectations are corrected together. Historical inputs, responses and earlier results remain unchanged.

### 3. Several role instructions leave the meaning of status or artifact unclear

[Specifier's requirement-index instruction](https://github.com/bateau84/agents/blob/0754a046e8a9970203ad4b4caaed12db29a04226/agents/specifier.md#L63-L67) includes unqualified status and open questions. [Architect](https://github.com/bateau84/agents/blob/0754a046e8a9970203ad4b4caaed12db29a04226/agents/architect.md#L93-L106) sends review conclusions/revisit triggers and readiness/conformance boundaries into the artifact, and its [format rule](https://github.com/bateau84/agents/blob/0754a046e8a9970203ad4b4caaed12db29a04226/agents/architect.md#L133-L140) requires an unqualified Status field.

These are demonstrated ambiguities, not evidence that acceptance states or readiness distinctions should disappear. The changes retain acceptance/supersession, meaningful rationale, reliance limits and proof criteria, and move current review dispositions and execution progress to existing work/result records.

### 4. Existing review guidance protects truth but does not explicitly ask who owns the information

The baseline [documentation assessment](https://github.com/bateau84/skills/blob/303cba8203a8b3229921db3ffbcbcb9c28417e05/skills/documentation/ASSESSMENT.md) protects supported behavior, accepted intent, evidence and OKF boundaries. [Reviewer](https://github.com/bateau84/agents/blob/0754a046e8a9970203ad4b4caaed12db29a04226/agents/reviewer.md#L120-L128) routes substantial writing to comprehension exercises. These are useful safeguards, but do not explicitly test whether a true statement about pending work belongs in the system description.

The new shared assessment checks information purpose, truth, actual transfer, single authority, history and proportionality. QA challenges apparent cleanup success: an accepted promise mistaken for implementation, a failed write treated as continuity, a private inaccessible handoff, a legitimate dated constraint removed, and duplicate state that later diverges. Specialist companions add only domain-specific contrasts.

### 5. Operational continuity already has appropriate homes

[General](https://github.com/bateau84/agents/blob/0754a046e8a9970203ad4b4caaed12db29a04226/agents/general.md#L186-L194) reuses one result/handoff and supports existing repository-note or handback fallback. [Task-manager's host-plan-store path](https://github.com/bateau84/agents/blob/0754a046e8a9970203ad4b4caaed12db29a04226/agents/task-manager.md#L204-L208) already separates work contracts from progress/findings/review records. The [handoff method](https://github.com/bateau84/skills/blob/303cba8203a8b3229921db3ffbcbcb9c28417e05/skills/work-handoff/SKILL.md) preserves unfinished work, evidence limits, actual owners and destination honesty. These are the foundation, rather than a reason to add another state system.

The [inspected Loom guide](https://github.com/bateau84/loom/blob/785c3dfb34104a70f1d7f71389208eb63c8e1d4d/src/skills/loom/SKILL.md) already supports ordinary result/claim/concern records, exact reads, appended follow-ups and explicit result handoffs. It says a handed-off concern is unresolved. Its [record implementation](https://github.com/bateau84/loom/blob/785c3dfb34104a70f1d7f71389208eb63c8e1d4d/src/store.ts#L480-L526) labels ordinary records as agent-reported, not independently validated. References are pointers, not proof of access or resolution.

When an issue already owns a concern's work, Loom can preserve context and point to that issue without mirroring its changing state. This preserves existing concern-recording duties. No future concern lifecycle, scheduler, automatic routing or notification guarantee is assumed. Without Loom, use the existing authorized issue, PR, work log or persistent handoff. Persistence and purpose differ: a permanent issue or retained Loom record can still hold operational state.

### 6. OKF representation does not require a new semantic gate

The maintained [okf-authoring method](https://github.com/nrkno/okf-mcp/blob/7392e71e76852ebb96e69b6be402b27b4b6299ec/skills/okf-authoring/SKILL.md) is outside the two changed repositories. It separates accepted intent, proposals, history and implementation; optional lifecycle metadata does not create acceptance authority. Its [format reference](https://github.com/nrkno/okf-mcp/blob/7392e71e76852ebb96e69b6be402b27b4b6299ec/skills/okf-authoring/references/okf-standard.md#L84-L95) already puts navigation in the index, current rules at their destinations and document-change history in the log.

No inspected conflict justifies a third-repository change. Preserve valid metadata, stable anchors, profile-configured relationships and repository change-log duties. Neither graph validity nor a date/status keyword determines information ownership.

## Causal confidence

The missing-record fallback, its specialist copies, their assessment criteria and the old fixture/output are directly demonstrated. Broad status/artifact wording and missing ownership questions are directly observable gaps. It remains a hypothesis that these mechanisms caused any particular real project annotation, that agents use permanent documents primarily to compensate for memory limits, or that a new Loom feature is necessary. No loaded-skill trace from those reported runs was supplied. The correction does not depend on those stronger claims.

## Change selection and engineering economy

One shared method owns destination selection and safe relocation. Requirements retain promises; architecture retains constraints/rationale; designs retain intended behavior and acceptance criteria; implementation guides retain supported reality. The agent changes name responsibilities and discover the shared method rather than copy its destination table.

Existing authoring guidance now checks the destinations that new skills/charters prescribe, including fallback instructions and eval expectations. It asks future authors to inspect the same destination conflict in otherwise sensible instructions to preserve every finding; its long-term effectiveness is unmeasured.

`product-acceptance`, `risk-driven-planning` and `design-implementation` were inspected and left unchanged because no direct conflict justified further reminders. Other agent roles retain their existing diagnostic/research/result homes. The prose checker remains advisory and gains no contamination keyword rules. No executable runtime, schema, permission, mandatory review stage, documentation role, approval mechanism, decision register or parallel system document set is added.

The main maintenance cost is shared-method discovery plus short specialist checks. Evaluation files below are historical evidence and reusable scenarios, not a new production workflow. Effectiveness beyond the recorded exercises remains unmeasured.
