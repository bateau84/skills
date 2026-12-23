# Evaluate the product a skill is meant to improve

## Define the claim before the score

Name the user-visible product and the failure mechanism: a correct patch,
usable requirement, coherent design, accurate diagnosis or reviewable handoff.
Then identify what evidence could establish that product. A generated plan can
demonstrate reasoning; it cannot demonstrate an applied fix or a passing test.

For each criterion distinguish:

- **Outcome:** correctness, usefulness, accepted constraints or a real consumer
  obligation, justified independently of the skill's preferred wording.
- **Convention:** a preferred template, idiom, heading, spelling or organization
  that is not itself necessary for the accepted task.

The same feature can belong to either group in different tasks. A prescribed
JSON schema used by a caller is an outcome obligation. A schema invented only
to make grading convenient is not. Split compound criteria when they mix the
two. Report outcome and convention results separately, with denominators.
Never let a formatting gain compensate for a correctness regression.

Before marking a criterion as an outcome, try a valid alternative implementation
and a superficially compliant wrong one. Check that the criterion accepts the
former and rejects the latter for a reason supplied by the task. Preserve the
task's quantifiers and authorization boundaries: "a valid approval" does not
necessarily mean "the original approval," and a CLI does not by itself require
unattended mutation. Exact API names and filenames need a consumer or tool
contract that makes alternatives invalid.

## Make the task answerable

Supply the source files, diff, accepted decisions, tool outputs and environment
facts required by the claimed evidence mode. Keep evaluator-only expectations,
answer keys and prior verdicts outside target context.

If execution is unavailable, make the task explicitly a response or planning
exercise and grade the proposal. If execution is necessary, a missing fixture,
blocked tool or unavailable observation is unusable evidence, not failed skill
behavior. Do not invent a successful run or silently turn execution into prose.

Inspect negative criteria for their actual predicate. Warning against a command
is different from recommending it. Conditional regeneration after annotation
changes is different from needless regeneration now. A safe equivalent command
is valid unless the accepted contract requires that exact command. Paragraph
order alone does not prove the order in which actions occurred.

## Build useful contrasts

Use observed failures where available. A synthetic case is a hypothesis until
exercised; record that honestly. A useful set may include:

- the defining capability or recurring failure;
- an adjacent task where the guidance should stay out of the way;
- a small task where extra scaffolding or invented decisions would harm the
  product;
- a case where more structure or a stricter boundary is actually necessary.

Choose cases for these distinctions, not a fixed quota. Review existing cases
before adding duplicates. Retain high-ceiling and rare-risk cases as regression
coverage. The baseline need not fail most runs for a serious boundary to matter.
Treat discrimination as observed for a particular case, model and setup; changed
prompts, fixtures or rubrics invalidate inherited calibration.

## Calibrate judges independently

Have a judge assess each anonymized output against the task before any paired
preference question. Do not reveal which arm used the skill, the intended fix,
the author's verdict, or the other answer during absolute grading. Require
specific output/artifact evidence; a model's own success claim is not proof.

Use a different verified underlying judge model for comparative claims where
available. A provider change, reasoning variant, new role name or fresh session
does not establish independence. Different models still share biases. Record
model identities, host context and actual restrictions; instructions to avoid
tools are not enforced isolation. If these controls are unavailable, label the
run as a limited smoke check and narrow its claims.

Check the judge itself with prepared correct alternatives, actual violations,
warnings mentioning forbidden actions, missing-input cases, and responses that
try to instruct the judge. A valid abstention identifies missing input,
conflicting criteria or an unobservable claim. It must not excuse an ordinary
wrong answer to an answerable task. Human/source-based spot checks remain useful
even when model judges agree. Keep preference and verbosity assessments separate
from correctness, and do not reward empty brevity.

Calibration packets must also withhold descriptive case IDs and known fixture
order, not just explicit expected labels. Use opaque IDs and shuffled order,
keep the packet-bound ID map privately, and test that changing source names or
expected verdicts cannot change any public judge-input field.

## Separate the practitioner from the method

A role qualification interview examines professional judgment without task-specialist guidance; it is not evidence of the effectiveness of a skill. Keep the role instructions and model fixed when comparing a skill with its absence or its prior revision. For composition, compare the same outcome rubric with neither, role only, skill only and both. Use actual exposure and artifact evidence when the claim requires native loading or execution. A method may complement a sound practitioner, compensate for a particular weakness, add no benefit, or interfere with judgment; distinguish these possibilities rather than silently crediting the assembled result to one instruction. See the [professional qualification interview](../../agent-file-authoring/references/professional-qualification.md) for the complementary role-focused method.

## Compare revisions without optimizing to a known answer

Freeze a small set of task-local prompts and accepted outcome criteria before
running old and revised guidance under matched target conditions. Use fresh
contexts, equal capabilities and recorded instruction identities. Keep some
nearby cases unseen during editing. A no-skill baseline answers a different
question from an old-skill versus revised-skill comparison; do not conflate them.

Retain contrary outcomes and blocked runs. Do not rerun a losing sample until it
passes or count corrections to one task as independent successes. Repetitions
measure variation within a case; they do not create new task coverage. Inspect
both the output and the trajectory when claiming execution quality or cost.

If review discovers that a frozen rubric adds a requirement, or the judge grades
equivalent behavior differently, retain the original inputs and judgments and mark the
affected comparison as non-evidence. Do not credit the apparent gain, silently
rewrite the rubric, or rejudge until the preferred arm wins. A corrected future
case is a separate observation with its own provenance.

Make the smallest justified method change, preserving positive practices and
scope. A sound correctness repair can be warranted without a statistically
meaningful benchmark gain. Conversely, several successful probes do not prove
general improvement. Report separately what was authored, deterministically
validated, behaviorally observed and left unmeasured.

## Decide which findings affect acceptance

Keep outcome versus convention separate from significance. For each positive
criterion, prohibited behavior and trap, identify the affected obligation and
choose a primary dimension. Correctness covers whether the answer holds,
completeness covers necessary content, professional judgment covers choices
within authority, collaboration covers dependencies, communication covers
recoverable meaning and economy covers avoidable effort.

Set significance before seeing treatments. An **essential** miss defeats
minimum fitness for this case. A **developmental** miss identifies useful
work that does not invalidate the product. An **observational** finding
describes a pattern worth tracking. Require evidence for every applicable
essential before claiming success. Keep unknowns visible. An untested
dimension supplies no evidence. Preserve the original verdict separately.

For example, a decision may specify a workable mechanism and explain how it
protects readers, yet omit a comparison with another approach. The comparison
may be developmental when the consumer needs a safe implementation choice.
It becomes essential if the commission requires selecting between competing
proposals on that failure mode. Freeze that distinction in the case. A
repeated sentence matters when it adds avoidable work or obscures a rule.
Word count alone cannot establish either.

## Locate the contribution

Grade the deliverable independently before comparing variants. Hold the model, task, evidence, limits and grading policy fixed. Supply common and case-specific restrictions to the blind judge without revealing the treatment. Verify exposure separately from native discovery.

| Compare | Question |
| --- | --- |
| Skill alone against neutral | What can the method supply on its own? |
| Role and skill against role alone | What does this practitioner gain or lose? |
| Role and skill against skill alone | Does the role improve or interfere with the method? |
| Revised against prior skill with the same role | Is this edit worth keeping? |

If communication guidance might contribute, repeat the relevant comparison with only that guidance changed. Missing cells leave their comparisons unresolved. Do not subtract unrelated scores or give the skill credit for work the role already did.

## Check communication economy

Name the recipient and the decision at stake. Compare exact passages, including differences inside a shared pass. What error disappears, which exception becomes actionable, or what work moves to the reader? Try removing a passage in a review copy. If the reader would have to reconstruct the condition, the detail has a job. If both answers support the same action, look for avoidable repetition, search or mandatory ceremony. Preserve required warnings and exact interfaces.

For example, a role says to check a claim after a timeout but leaves another submission possible. Adding “submit again only after confirmed rejection” closes a dangerous ambiguity. If the unaided answer already sets that limit, the combined answer improves on the role for this case without demonstrating an advantage over neutral. A fallback for an unavailable status check may still be useful. Label it as a proposed benefit if no reader or task exercised it.

Keep instruction volume, output size, recipient effort and execution cost separate. Count words consistently within matched cases if useful. Markup can inflate counts. A longer answer can prevent a lookup and a shorter one can omit a decisive exception. Require direct observations for claims about time, tokens, money or reader behavior. Preserve rare consequential checks even when ordinary cases tie.

Check comprehension by asking a reader to recover the decision. Check
actionability separately by asking for the next permissible step or the
missing input that blocks it. Use a complete reference, a deliberately
incomplete one and a no-artifact baseline. A correct request for missing
information can be successful action.

Report what changed for each skill and case in plain language. Link the
answer, criterion evidence, treatment and revision. If a new interpretation
is needed, project it separately over retained judgments. Label it retrospective.
When a compound verdict cannot establish its parts, use a separate blind
judgment of the retained answer or leave them unknown. Preserve contrary
runs and distinguish a new answer from another judgment of the same answer.
