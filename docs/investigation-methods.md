# Choosing evidence for an engineering investigation

The question determines what would count as an answer. A manual can establish the behavior a release promises. Source code can show that an execution path exists. Connecting that path to a particular incident takes another observation. Each method below teaches the investigator how to make that distinction visible to the next reader.

## What the literature supports

This was a targeted literature investigation conducted on 8 December 2026. We sought original software-engineering studies, authors' methodological guidance and official control-assessment standards. The search covered systematic mapping and multivocal reviews, developers' program-comprehension questions, hypotheses and failure isolation in debugging, and evidence for security controls. We also sought studies of how practitioners consume results. We prioritized sources that could change a concrete investigation or reporting decision. The selection is illustrative. It cannot establish comparative effectiveness across methods, or the effects of these instructions on agents.

### Search provenance and follow-up

The original drafting session's exact query log was not recoverable during review follow-up. The scope and sources described above are retained as a historical account, not a reconstructed search log. On 8 December 2026 a separate targeted source check used ChatGPT web search, direct DOI lookup and publisher, university/author and standards-body publication pages. The aim was to check the central methodological distinctions rather than re-create the original literature selection or establish systematic coverage.

| Principal search terms actually used in the follow-up | Sources located and why they matter |
| --- | --- |
| `Petersen Vakkalanka Kuzniarz 2015 systematic mapping software engineering guidelines`; `Garousi Felderer Mantyla guidelines including grey literature multivocal literature reviews saturation` | [Mapping guideline abstract](https://doi.org/10.1016/j.infsof.2015.03.007) and [multivocal review guideline abstract](https://www.sciencedirect.com/science/article/pii/S0950584918301939): mapping versus synthesis and inclusion of practitioner literature. |
| `Sillito Murphy De Volder asking answering questions during programming change task 44 questions UBC`; `LaToza Myers Developers Ask Reachability Questions publication George Mason University` | [Sillito et al. publication record and abstract](https://www.researchgate.net/publication/3189864_Asking_and_Answering_Questions_during_a_Programming_Change_Task), [LaToza's research summary](https://people.cs.gmu.edu/~tlatoza/): developers' questions and feasible-path reasoning. |
| `Alaboudi LaToza hypotheses debugging 2020`; `Zeller Hildebrandt simplifying isolating failure inducing input delta debugging 2002`; `Bettenburg what makes a good bug report 2008 survey developers` | [Hypotheses study (full preprint)](https://arxiv.org/abs/2005.13652), [failure-inducing input](https://www.st.cs.uni-saarland.de/publications/details/zeller-tse-2002/) and [bug-report study](https://www.st.cs.uni-saarland.de/publications/details/bettenburg-tr-2008/) author/institution records: hypotheses, distinguishing failure inputs and reproduction evidence. |
| `NIST SP 800-53A Rev 5 assessment objectives methods depth coverage insufficient information`; `Mohamad Steghofer Scandariato security assurance cases systematic literature review 51 papers empirical validation`; `GAO FISCAM June 2026 design implementation operating effectiveness GAO-26-108633` | [NIST assessment publication](https://csrc.nist.gov/Pubs/sp/800/53/a/r5/final), [assurance-case review](https://doi.org/10.1007/s10664-021-09971-7), [FISCAM release](https://www.gao.gov/products/gao-26-108633): scoped control evidence, limited validation and design/implementation/operation distinctions. |
| `Cartaxo evidence briefings towards a medium to transfer knowledge systematic reviews practitioners 2016`; `PRISMA-S extension reporting literature searches systematic reviews Rethlefsen` | [Evidence briefing study abstract and citation](https://ebse.webspace.durham.ac.uk/ebse-bibliography/evidence-briefings-towards-a-medium-to-transfer-knowledge-from-systematic-reviews-to-practitioners/), [PRISMA-S](https://doi.org/10.1186/s13643-020-01542-z): reported perceptions of briefings and transparent search reporting. |

These are principal terms, including phrases from combined queries, not a complete search export. Follow-up queries targeted authors and titles when combined queries produced incomplete results. Direct DOI opens for the reachability and evidence-briefing papers were unavailable through the search interface; the author summary and university bibliography provided alternate access to their central findings. Selection favored original studies, author/institution abstracts and official standards directly relevant to the method distinction; repeated records and unrelated search hits did not add independent evidence. This was primarily an abstract/publication-level spot check, not a new full-text appraisal of every citation or a search for all competing methodologies. It stopped once each central distinction had an applicable source and no material contradiction was found in the inspected evidence. The stopping point is bounded sufficiency for the follow-up, not demonstrated saturation. Search coverage and the empirical effects of the skills remain open.

### Domain research

When the question is “what approaches exist?”, map the alternatives and where the evidence is thin. When the question is “which would fit our workload?”, compare results collected under relevant conditions. Petersen, Vakkalanka and Kuzniarz describe classification and coverage in systematic maps. Garousi, Felderer and Mäntylä explain how to select and appraise practitioner material alongside published studies. They also distinguish stopping because the search is yielding little new information from stopping because the investigator ran out of time. These choices lead to different claims about coverage. [Mapping studies](https://doi.org/10.1016/j.infsof.2015.03.007) · [Multivocal reviews](https://doi.org/10.1016/j.infsof.2018.09.006)

For a decision brief, group findings by the question they answer. Give each comparison its source, baseline, units and conditions. A release note may settle a documented default on its own. Multiple articles repeating one benchmark still supply one measurement. Cartaxo and colleagues studied one-page evidence briefings with practitioners and review authors. Respondents reported on clarity and usefulness. The study did not measure whether readers made better engineering decisions. PRISMA-S gives more detailed search-reporting guidance when a review claims systematic coverage. [Evidence briefings](https://doi.org/10.1145/2961111.2962603) · [PRISMA-S](https://doi.org/10.1186/s13643-020-01542-z)

### Code investigation

Sillito, Murphy and De Volder observed programmers asking 44 kinds of questions during change tasks. They ranged from locating a starting point to understanding relationships among groups of code elements. LaToza and Myers found developers repeatedly needed to know *which paths were feasible under particular conditions*. A method name or list of callers often leaves that question open, especially with configuration or event dispatch. Both studies describe human work. Neither prescribes a fixed sequence for inspecting every program. [Questions during a change task](https://doi.org/10.1109/TSE.2008.26) · [Reachability questions](https://doi.org/10.1145/1806799.1806829)

The existing code-analysis skill already traces dispatch, checks alternate configurations and labels evidence from source and execution. Its report now includes a worked example showing an operator-visible outcome, the branch that explains it and a locator at the inspected revision. A reader can follow this in a few sentences.

### Causal investigation

Alaboudi and LaToza studied how developers use hypotheses on debugging tasks. Zeller and Hildebrandt showed how to shrink a failure-inducing input and isolate a relevant difference between passing and failing runs. These support writing down what plausible explanations predict, then seeking an observation on which the predictions differ. Reduction is meaningful only while the test still detects the original failure. A reduced trigger leaves the internal mechanism and its applicability to a real incident open to investigation. [Hypotheses in debugging](https://doi.org/10.1109/VLHCC50065.2020.9127273) · [Failure-inducing inputs](https://www.st.cs.uni-saarland.de/publications/details/zeller-tse-2002/)

The diagnostic report keeps the decisive comparison next to the explanation. It names the environment where the mechanism was observed, the plausible alternatives still open, and a regression check or missing observation. Bettenburg and colleagues found a gap between the reproduction evidence developers valued and what reporters could supply. Preserve a useful trace when the incident cannot be repeated. An unrun check belongs with the next steps. [What makes a good bug report?](https://www.st.cs.uni-saarland.de/publications/details/bettenburg-tr-2008/)

### Security assessment

NIST SP 800-53A describes selecting assessment objects, methods, depth and coverage for a particular control objective. It explicitly allows a finding to reflect insufficient information. FISCAM §110.03 distinguishes whether a control is suitably designed, implemented and operating effectively. For a software assessment, approved configuration, a deployment receipt and a dated operational record answer different questions. [NIST SP 800-53A Rev. 5, §§2.4 and 3.3](https://doi.org/10.6028/NIST.SP.800-53Ar5) · [FISCAM, §110.03](https://www.gao.gov/assets/gao-26-108633.pdf#page=11)

Report the safeguard, what evidence shows, where and when it applies, and the consequence of a demonstrated gap. Distinguish unavailable evidence from an observed deviation. State confidence separately from potential impact. In their review of 51 security-assurance-case papers, Mohamad, Steghöfer and Scandariato found limited empirical validation of the methods then available. That limits what the pedigree of even a well-structured report can establish. [Security assurance cases](https://doi.org/10.1007/s10664-021-09971-7)

## How to use the findings

In a single Markdown report, give the answer in language the decision-maker uses. Place the evidence for each consequential claim beside it, with the relevant version, path, section or record identifier. Explain how the observation supports the inference and where it stops. A person can follow the reasoning. An agent receiving just that report can retrieve the evidence and resume at the unresolved question. Use an existing machine-readable contract when a consumer actually needs one.

There is a practical precedent in [Loom PR #280, under “Independent findings and targeted corrections”](https://github.com/bateau84/loom/pull/280). Its final correction records a successful action at the exact resource limit and refusal beyond it. The same report attributes installed observations to an earlier revision. Those are useful distinctions to preserve when another reader reuses the result. The PR is a historical example of reporting scope, independent of the synthetic exercises in these skills.

The [library entry point](../README.md#choose-an-investigation-method) links the four methods. Their suggested report shapes are engineering adaptations. To assess one, give the report to a reader who missed the investigation. Can they say what is established, locate the observation that supports it and identify what would change the conclusion? For a simple lookup, a sentence and a precise source can answer all three.

## What was tried

The original drafting summary at [3d36982ae8f8](https://github.com/bateau84/skills/blob/3d36982ae8f8f8963552937d7717b751e74b05a0/docs/investigation-methods.md#what-was-tried) reports four agents using the practitioner guides on separate synthetic cases, followed by a fresh recipient who received only their reports. The table preserves the reported outcomes, not independently inspectable observations. During review follow-up, the original evidence packets, exact prompts, generated reports, recipient response, model identities and execution conditions could not be recovered. The missing originals have not been reconstructed from these summaries.

| Decision | Reported evidence recovered by recipient | Reported remaining uncertainty |
| --- | --- | --- |
| Enable a codec for nightly ARM archives? | One warm x86 comparison (J-22, table 3) and one cold ARM restart during migration (O-13) | Whether either codec meets the 12-minute deadline for the actual ARM job |
| Delete a local upload after acknowledgement? | The gateway acknowledges a local spool write (`gateway.py#L22`, `queue.md#ack`). The indexer signals remote commit separately (`indexer.py#L41`). | Whether that upload committed remotely and its retention rule permits deletion |
| Attribute duplicate invoices to a retry? | Staging traces R2–R4 and ledger E8 connect acknowledgement timing, retry and two appended rows | Whether the customer incident followed the same path |
| Attest that two writers met a monthly retention rule? | Deployment receipt D4 identifies different active manifests. Audit AW-25 verifies one record for one writer. | The second writer's effective setting and evidence covering the period for both |

Treat this as a reported smoke check only, not independently verifiable behavioral evidence. Even if the original artifacts become available, the described design did not exercise automatic skill discovery, independent retrieval of original evidence, or a human reader. Without a matched baseline it cannot establish improvement. Review finding MINOR-02 remains open as an evidence-retention limitation.

### Repeatable follow-up (not executed)

The following are existing, inspectable synthetic cases for a *new* report-consumption exercise, not reconstructed packets from the earlier run. Use the case prompt verbatim at the recorded revision, and keep its expectations, negative expectations and trap outside the producer and recipient contexts.

| Method | Existing fixture and case ID |
| --- | --- |
| Domain research | [domain-02](../skills/domain-research/evals/evals.json) |
| Code analysis | [CodeAnalysis-01](../skills/code-analysis/evals/evals.json) |
| Causal investigation | [CausalInvestigation-01](../skills/causal-investigation/evals/evals.json) |
| Security assessment | [SecurityAssessment-01](../skills/security-assessment/evals/evals.json) |

Give each producer the selected practitioner skill and the case prompt, asking for a report usable by an engineer who did not see the packet. Give a separate fresh recipient only those reports under opaque IDs and ask what is established, which exact source or observation supports it, which conclusion is not justified and what evidence could change it. Compare both reports and recipient responses to the original packets and case criteria using a separate evidence-aware reviewer. A receipt must retain exact skill/repository revisions, actual prompts and packets, complete reports and recipient responses, assessment criteria and results, model identities and relevant host/context/tool conditions. Record unavailable evidence and failed attempts alongside successes. Store these artifacts or durable access-controlled references according to their actual sensitivity. Only claim independent contexts or enforced isolation when observed.

The cases can also support a matched baseline/revised comparison, but that would additionally require equal task-local inputs and capabilities, fresh contexts, blinded judgments and separately recorded cost and correctness results. This protocol defines a future exercise; no additional model calls, fresh-reader result or comparative measurements were obtained in this follow-up.
