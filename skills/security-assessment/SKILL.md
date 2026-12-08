---
name: security-assessment
description: "Assess whether evidence supports a security property. Use when reviewing safeguards in source or configuration, an assurance claim, control effectiveness, or the coverage and limits of a security assessment. Complements broader authorized defensive security investigation; not a complete method for open-ended vulnerability discovery."
---

# Security assessment

Start with the claim someone expects to rely on. “We can restore the signed release archive” identifies an asset, an outcome and a reason to care. “Assess backups” leaves all three open. For a broader review, identify the protected assets and relevant trust boundaries, then prioritize the claims whose failure would most affect the decision.

This method evaluates identifiable security claims. For an open-ended defensive security investigation, establish its broader authorized scope and coverage separately, including assets, trust boundaries and unexamined areas. Use this method to substantiate individual findings and safeguards within that work. A set of passing control assessments does not establish that other weaknesses are absent or that the broader investigation is complete.

## Match evidence to the claim

Record the criterion and its authority, the system or component, and the relevant revision, configuration or period. Use the question to decide how far the evidence needs to reach.

| Question | Evidence to examine | Scope of the conclusion |
| --- | --- | --- |
| Could the control protect the asset as designed? | Agreed property, design, trust assumptions and where responsibility changes hands | Design adequacy under those assumptions |
| Is this mechanism present in the implementation? | Specific entry point, component, configuration precedence and effective selection | Behavior supported by the inspected build or source. A deployment claim also needs a link to the deployed version and effective settings |
| Did it protect the asset in operation? | Dated, attributable records of the relevant outcome under the conditions in question | Named assets, events and time period covered by the observations |

Inspect authorized evidence that can distinguish conformance from a deviation. For a code or configuration review, follow the relevant read or write path to the enforcement point. Check whether callers select it and whether a shared platform control completes the guarantee. For an operational claim, identify who produced the record, what it actually measures, which cases it includes and whether omissions would be visible. A second dashboard sourced from the first is one observation. Where interpretation needs stakeholder context, attribute the explanation and identify separately what the records demonstrate.

Compare the expected and observed state. A counterexample within scope can refute a universal claim. A specific missing record can leave performance unknown. If recording was itself required and the evidence establishes the record is absent, assess that obligation separately. Distinguish unexamined surfaces from examined claims with insufficient evidence. For a material deviation, describe the affected asset, consequence and conditions, then explain confidence in the evidence. An implementation finding and an observed incident are different claims.

Keep evidence collection within the authorized scope. Use redacted locators and excerpts that let an authorized reader recover the evidence. Stop when the decision is supported or the remaining uncertainty depends on a specific unavailable observation. If the next check would change scope, identify the evidence needed.

## Report for reuse

Lead with the bounded conclusion and its practical consequence. A single control can fit in a paragraph. For multiple controls, give the reader one row per material claim and include a scope or coverage note where it affects interpretation.

| Control objective and target | Expected and observed state, with locator | Finding and rationale | Consequence, limitation or next check |
| --- | --- | --- | --- |
| Name the property, subject and applicable version or period | Link to the governing criterion and the most decisive observation | Explain why the evidence supports, contradicts or leaves the claim open | Identify what a consumer can rely on, and what would resolve a consequential gap |

Use existing control IDs, file and symbol references, or redacted record IDs where available. Keep each locator beside the claim it supports. Identify an owner when the evidence establishes who can resolve the finding, and describe what would verify a correction. Risk acceptance is a decision for the responsible owner.

**Example using fictional drill records.** “The restoration drill established that the May 6 release archive was recoverable. Operations restored that archive and matched its digest against the independent release manifest (drill R17, ‘verification’). The June 6 scheduler entry (job J82, ‘completed’) records creation of a later backup. It leaves recovery of the June archive unverified. The record that would resolve this is a June restore with a comparison to its release manifest.”

## Method sources

- NIST SP 800-53A Rev. 5 (§§2.4 and 3.3, Appendix E) explains the choice of assessment objectives, objects, methods, coverage and reporting. Its formal reporting vocabulary belongs to its assessment framework. [NIST publication](https://doi.org/10.6028/NIST.SP.800-53Ar5)
- The GAO/CIGIE Federal Information System Controls Audit Manual, §110.03, distinguishes design, implementation and operating effectiveness. These distinctions help scope software evidence even outside a federal audit. [FISCAM, June 2026](https://www.gao.gov/products/gao-26-108633)
- Weinstock and Lipson explain how the credibility of a security assurance claim depends on the evidence and argument linking them. A systematic review by Mohamad, Steghöfer and Scandariato found limited validation of assurance-case methods in its 51-paper corpus. The report format above adapts this literature to engineering investigations. [SEI report](https://sei.cmu.edu/library/evidence-of-assurance-laying-the-foundation-for-a-credible-security-case/) · [2021 review](https://doi.org/10.1007/s10664-021-09971-7)
