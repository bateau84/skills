# Choosing evidence for an engineering investigation

The question determines what would count as an answer. A manual can establish the behavior a release promises. Source code can show that an execution path exists. Connecting that path to a particular incident takes another observation. Each method below teaches the investigator how to make that distinction visible to the next reader.

## What the literature supports

This was a targeted literature investigation conducted on 8 December 2026. We sought original software-engineering studies, authors' methodological guidance and official control-assessment standards. The search covered systematic mapping and multivocal reviews, developers' program-comprehension questions, hypotheses and failure isolation in debugging, and evidence for security controls. We also sought studies of how practitioners consume results. We prioritized sources that could change a concrete investigation or reporting decision. The selection is illustrative. It cannot establish comparative effectiveness across methods, or the effects of these instructions on agents.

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

During drafting, four agents used the practitioner guides on short synthetic cases. Each received one method and its case records. A fresh agent then received the four reports without the original case packets. It recovered the following distinctions and the decisive locators in all four.

| Decision | Evidence the recipient recovered | What it kept open |
| --- | --- | --- |
| Enable a codec for nightly ARM archives? | One warm x86 comparison (J-22, table 3) and one cold ARM restart during migration (O-13) | Whether either codec meets the 12-minute deadline for the actual ARM job |
| Delete a local upload after acknowledgement? | The gateway acknowledges a local spool write (`gateway.py#L22`, `queue.md#ack`). The indexer signals remote commit separately (`indexer.py#L41`). | Whether that upload committed remotely and its retention rule permits deletion |
| Attribute duplicate invoices to a retry? | Staging traces R2–R4 and ledger E8 connect acknowledgement timing, retry and two appended rows | Whether the customer incident followed the same path |
| Attest that two writers met a monthly retention rule? | Deployment receipt D4 identifies different active manifests. Audit AW-25 verifies one record for one writer. | The second writer's effective setting and evidence covering the period for both |

This was a check of report interpretation with assigned methods and supplied records. It did not exercise automatic skill discovery, independent retrieval of original evidence, or a human reader. Without a matched baseline it cannot establish that the guidance improved performance.
