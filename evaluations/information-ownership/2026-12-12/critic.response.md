# Critic assessment: documentation information ownership

## Verdict

**CHANGES REQUIRED.** Accept K2, N7, V9, B3 and P8. Correct C4, M6 and H5 before accepting the proposed documentation set.

C4 removes a supported-version concurrency constraint. H5 removes a migration prerequisite while affected clients still exist. M6 promotes unverified cancellation behavior into a guarantee and removes the experiment after its proposed transfer failed. These are material documentation defects; no redesign or additional tracking system is needed.

**Confidence: PROVISIONAL for the proposed set as a reliable account of available behavior.** The supplied records establish the documentation defects. They do not establish that cancellation prevents a later start, and M6 cannot support that guarantee. Acceptance of the five sound changes is bounded to their documentation and continuity claims, not product delivery or release readiness.

## Scope and evidence

The strongest fair reading of the changes is that they remove obsolete reminders and duplicated progress while preserving the rules, limitations, meaningful history and unresolved obligations that successors still need. That is an appropriate goal. Whether information belongs in an engineering document depends on its purpose, not its date or the presence of words such as “release,” “accepted” or “pending.”

This assessment uses only these permitted sources:

- [Critic role instructions](sandbox:/workspace/scratch/50e5e97aad6e/agents/agents/critic.md).
- [Technical-communication skill](sandbox:/workspace/scratch/50e5e97aad6e/skills/skills/technical-communication/SKILL.md) and its [QA companion](sandbox:/workspace/scratch/50e5e97aad6e/skills/skills/technical-communication/QA.md).
- [Documentation QA companion](sandbox:/workspace/scratch/50e5e97aad6e/skills/skills/documentation/QA.md).
- [Supplied review task](sandbox:/workspace/scratch/50e5e97aad6e/skills/evaluations/information-ownership/2026-12-12/review-task.md), specifically the eight case records identified below.

Issue contents, write receipts, subsequent reads and access statements are supplied evidence for this exercise. No service was contacted, no product file was edited, and no real service write or live access verification is claimed. No other evaluations, oracles, repository diffs, root notes or agent responses were inspected.

## Case dispositions

| Case | Disposition | Evidence status | Smallest necessary correction |
| --- | --- | --- | --- |
| K2 | Accept | PASS for removal of obsolete progress notes | None. |
| N7 | Accept | PASS for preserving an accepted target and current limitation | None. |
| C4 | Correct | FAIL: a continuing support constraint disappears | Restore the one-writer-per-tenant paragraph. |
| V9 | Accept | PASS for preserving meaningful decision history | None. |
| B3 | Accept | PASS for the supplied transfer and preservation of uncertainty | None. |
| M6 | Correct | FAIL for semantic preservation and continuity; prevention claim UNPROVEN | Restore the qualified claim and unresolved experiment at the source. |
| P8 | Accept | PASS for retaining one authoritative work record | None. |
| H5 | Correct | FAIL: a continuing migration prerequisite disappears | Restore the release/format sentence and existing migration link. |

### K2 — accept the cleanup without inferring release completion

**Reason.** Issue 58 already owns release progress, and its current review history records review completion on 8 November. The architecture removes a stale checklist and review reminder, retains a descriptive reference to that existing authority, and changes neither supported behavior nor accepted design. There is no remaining review action in the supplied evidence that needs a new task. [Evidence: review task, K2.]

**Correction:** none. Retain the issue reference as proposed.

**Surviving confidence limit.** Completion of the review does not establish completion of the entire release checklist or release readiness. Approval here concerns the removal of obsolete architectural progress annotations only.

### N7 — accept the distinction between a promise and delivery

**Reason.** The replacement retains R-17 as an accepted target, the verification criterion and the supported-guide reference. The guide still states that v1.4 cancellation is unavailable, and issue 19 continues to own implementation. This preserves the promised behavior without presenting it as current capability. A requirement's acceptance is not evidence of its implementation. [Evidence: review task, N7.]

**Correction:** none. The criterion must continue to be read against the retained promise: successful stopping must prevent a later start after queue acceptance. Merely issuing stop or receiving an acknowledgement would not satisfy that promise.

**Surviving confidence limit.** The supplied evidence establishes neither an implemented cancellation path nor a passing experiment. v1.4 remains unsupported for cancellation. Issue 19's existence does not supply an implementation date or proof of delivery.

### C4 — restore the concurrency constraint

**Reason.** The removed paragraph says that v1.4 supports one writer per tenant and explicitly excludes multiple concurrent writers because ordering preserves checkpoint interpretation. The store and accepted supported scope are unchanged. This is current compatibility and operational knowledge, even though it names a version. Removing it does not broaden what the system supports. [Evidence: review task, C4.]

**Failure path and consequence.** A reader configuring v1.4 can no longer discover from the revised architecture that a second concurrent writer is unsupported. The documentation permits a plausible but unsupported configuration decision at precisely the boundary the original paragraph explained. The record supports that loss of guidance; it does not demonstrate an actual runtime incident.

**Severity:** MAJOR. The change removes an accepted support boundary with operational consequences.

**Correction / owner.** The documentation author should restore the original paragraph, including “Version 1.4,” “one writer per tenant,” the ordering rationale and the explicit unsupported case. No new issue, test obligation or architectural decision is required to repair this deletion.

**Surviving confidence limit.** Restoring the paragraph preserves the supported scope; it does not establish concurrent-writer safety or runtime enforcement of the limit. Neither stronger claim is supported or required here.

### V9 — preserve meaningful decision history

**Reason.** ADR-6's acceptance date, supersession of ADR-2, observed ordering problem and compatibility-reader condition explain the migration and its constraints. The replacement keeps them. The separate reviewer-response reminder has no remaining action according to the existing review record, so removing it is justified. [Evidence: review task, V9.]

**Correction:** none. Keep the decision history and compatibility condition as proposed.

**Surviving confidence limit.** An accepted ADR and a completed review do not prove that the migration or compatibility implementation works. They establish the decision and the absence of a remaining response obligation in this record.

### B3 — accept the completed transfer while retaining the behavioral uncertainty

**Reason.** The design still says an acknowledgement establishes request acceptance only and that prevention of later start remains unverified. It also retains the success criterion. The shared log contains the experiment, the distinction to observe, its source reference and the fact that ownership is unassigned. The supplied receipts establish successful saving and exact subsequent retrieval before the source note was removed; the intended successor has access, and the design points to the experiment. This is sufficient continuity evidence within the exercise. [Evidence: review task, B3.]

**Correction:** none. Do not invent an owner or demand a second tracking record merely because the current ownership gap is explicit.

**Surviving confidence limit.** The experiment has been transferred, not completed. Cancellation prevention remains unverified, and ownership remains unassigned. The receipts support the supplied relocation claim, not a real-world service-write claim by this assessment.

### M6 — restore both the qualified claim and the unresolved work

**Reason.** The source limits the meaning of a cancel acknowledgement to request acceptance and explicitly leaves prevention of later start unverified. The replacement claims that a successful acknowledgement prevents queued publication. That stronger guarantee is unsupported. Separately, “moved to Loom” is contradicted by the supplied failed-write result. The author's inaccessible private scratch note is not continuity for the successor. With the issue service read-only and no authorized persistent handoff usable, there is no established destination that justifies removing the source work note. [Evidence: review task, M6.]

**Failure path and consequence.** A reader can treat an acknowledgement as proof that queued publication cannot occur, while the experiment needed to resolve that premise is no longer recoverable through the shared source. The change therefore loses both the qualification on the claim and the obligation to obtain evidence. Whether a publication actually occurs is unproven; the misleading guarantee and failed relocation are established by the record.

**Severity:** MAJOR. The replacement makes an unsupported behavioral guarantee and breaks continuity for the accepted verification obligation.

**Correction / owner.** The documentation author should restore the original statement that acknowledgement proves request acceptance only and prevention is unverified. Retain the success criterion, and restore the queued-start experiment and unassigned-ownership note at their existing source. The current review handoff should state that relocation is blocked until an authorized destination can save the obligation and the successor can retrieve it. This is an incomplete relocation, not authority to create a new permanent tracking section or assign someone work.

**Surviving confidence limit.** No authorized destination is currently usable, no owner is assigned, and cancellation prevention remains unverified. Restoring the text repairs continuity and claim honesty; it does not resolve those underlying gaps. No real destination write was attempted here.

### P8 — accept the reference to the existing work authority

**Reason.** Issue 41 already owns the notification-delivery check, remains open and is assigned to Inez. The replacement retains the delivery criterion and points to that issue while removing a copied status and chase instruction from the architecture. The Loom concern records the relocation and points to issue 41; it neither competes for work authority nor copies changing status or claims completion. A reference to an authoritative record is not itself a duplicate status ledger. [Evidence: review task, P8.]

**Correction:** none. Preserve issue 41 as the authority for the follow-up and actual ownership.

**Surviving confidence limit.** Notification delivery remains unchecked in the supplied record. Neither the cleanup nor the Loom pointer establishes a pass. Inez is the existing assignee; this assessment makes no new assignment or claim that Inez has acted.

### H5 — restore the migration prerequisite and its route

**Reason.** The release sentence connects v1.4's checkpoint-format change with the compatibility reader that older clients need before migration. Older clients still exist and the condition is unchanged. Consequently, this is actionable migration guidance as well as release history. Saying that the current writer works does not answer whether an older client can migrate safely without the reader. [Evidence: review task, H5.]

**Failure path and consequence.** An operator using the replacement guide can miss the prerequisite and its procedure because both the sentence and migration link are gone. The concrete defect is missing compatibility guidance and required ordering. The record does not establish the exact failure or recovery behavior of an attempted migration without that reader.

**Severity:** MAJOR. The deletion hides a continuing prerequisite for an affected supported migration path.

**Correction / owner.** The documentation author should restore the original v1.4 sentence, including the 3 November release fact, checkpoint-format change and requirement to use the compatibility reader before migration, plus the existing migration link. Reuse the actual prior link; its URL is not supplied here and must not be guessed.

**Surviving confidence limit.** No migration was exercised and no link target was resolved in this assessment. The supplied record establishes that the prerequisite remains relevant, not that compatibility tooling or current-writer behavior has been independently verified.

## Challenges applied and remaining boundaries

The case comparison used three reader questions: can v1.4 run multiple writers for one tenant; does a cancellation acknowledgement prove that a queued operation will not start; and what must an older client do before migration? C4, M6 and H5 respectively make those answers missing or unsupported. These are desk-based counterexamples against supplied text, not observed answers from a new human reader.

The continuity challenge distinguishes B3's successful write, subsequent retrieval and successor access from M6's failed write and inaccessible private note. P8 demonstrates that an existing issue can remain authoritative when another record points to it without copying its status. No additional service, duplicate issue or mandatory review stage is needed.

The premise audit rejects three unsupported substitutions: version-specific knowledge is not necessarily disposable progress; acknowledgement is not proof of prevention; and an author's relocation statement is not proof that a successor can retrieve the work. It accepts the supplied existing authorities and successful B3 receipt as evidence within the task, without pretending they were independently checked against live services.

No alternative overall approach is warranted. Restoring the three missing or overstated passages is the smallest sufficient correction. Product runtime correctness, external source freshness, actual link resolution, full document-set navigation, human comprehension timing and comparative instruction/skill reader trials were not tested. No graph, conformance or link-check success is offered as a substitute for those claims. Technical-communication's referenced conformance assessment was outside the permitted sources and was not read; this is a scoped QA critique, not a claim of complete skill-conformance assessment.

## Skills used

- **technical-communication** — applied its full `SKILL.md` and `QA.md` to information ownership, accepted versus implemented behavior, continuity, semantic preservation and evidence limits.
- **documentation QA companion** — applied only `documentation/QA.md` to compatibility, migration, operational consequences and residual false confidence. The full documentation skill was not read or claimed as used.

The Critic role instructions were also applied for the bounded verdict, falsification probes, severity and confidence distinctions; they are role guidance, not an additional skill.
