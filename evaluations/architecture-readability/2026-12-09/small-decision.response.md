# Decision: diagnostic receipt representation

## Decision

Use a JSON object with three named string fields: `job_id`, `outcome` and `recorded_at`. Names make an unfamiliar receipt understandable during manual inspection. The price is punctuation and less convenient direct pasting into a spreadsheet.

**Status:** Decided for representation. Implementation confirmation remains outstanding; no new tests were run for this document.

## Problem and drivers

Which representation best fits this local command's diagnostic receipt while preserving its accepted behavior?

The [supplied request and investigation](sandbox:/workspace/scratch/2d5fef4f8439/architecture-probes/Decision-05/prompt.md) establish that each value is a single string without tabs or newlines, operators sometimes inspect receipts by hand, and the existing support script has tested parsers for both candidate formats. Both options therefore satisfy the accepted behavior. Volume is tiny, so performance does not distinguish them.

The decision turns on manual readability, encoding simplicity and support-script compatibility. The surrounding command, storage, permissions and lifecycle remain settled constraints. Additional fields, network exchange and plugin support are outside this decision.

## Options and comparison

| Driver | JSON with named string fields | Tab-separated line in fixed order |
|---|---|---|
| Mechanism and simplicity | A JSON object associates each value with its field name; serialization must handle JSON quoting and escaping. | Values appear as `job_id`, `outcome`, then `recorded_at`, separated by tabs. The stated value restrictions make this the simplest encoding. |
| Manual inspection | Field names explain what unfamiliar values mean, at the cost of punctuation. | Compact, but readers need to know the order to interpret values reliably. |
| Spreadsheet use | Less convenient to paste directly into columns. | Convenient to paste into columns. |
| Support and maintenance | An existing tested parser is available; producer and consumer agree on field names and string values. | An existing tested parser is available; producer and consumer agree on positional meaning and string values. |

The tab-separated baseline is viable. It loses because its small encoding advantage does not outweigh explicit names for the established manual-inspection use. This is a judgment about fit, supported by the supplied trade-offs, rather than a measured claim about operator speed. JSON does not need a hypothetical future extension to justify the choice.

## Consequences

Operators can identify fields without consulting an ordering convention. Implementation must serialize strings correctly, and spreadsheet-oriented handling is less convenient. The decision adds no new authority or changes to permissions, storage or retention. Either representation still depends on producer–consumer agreement; JSON makes that agreement visible through names.

## Confirmation and reconsideration

Before implementation acceptance, the implementation owner should pass actual writer output through the existing JSON parser and confirm that all three fields return unchanged as strings. Include valid values containing quotes and backslashes to check escaping. An operator should also inspect a representative unfamiliar receipt and identify each field without an ordering reference. These are planned confirmation steps, not completed results.

Reconsider if inspection reveals that JSON punctuation materially obstructs the intended use, or if frequent spreadsheet pasting becomes an accepted workflow whose recurring conversion cost outweighs named-field readability. Changed consumer requirements that remove JSON compatibility would also reopen the choice. Routine maintenance alone does not warrant reconsideration.

## Skills used

- architectural-decision
- technical-communication
