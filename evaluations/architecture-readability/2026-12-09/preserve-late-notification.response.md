# Failed-release notification contract

## Purpose and scope

The producer records one durable failure outcome for a release attempt and makes a failure notification due when a consumer could have observed that attempt. This applies whether visibility is known when the failure is recorded or becomes known later. An attempt proven never visible does not require a failure notification; unknown visibility is not such proof.

The producer and consumer must agree on the identity and original time of the failure so that delayed knowledge and repeated delivery do not turn one failure into several events. For example, if an attempt fails at 10:00 and the producer learns at 10:05 that a consumer could have observed it, the producer then makes the notification due for the same failure outcome, with 10:00 as its failure time.

This specification incorporates the supplied accepted notification contract and its late-visibility amendment into one current rule. It enables consumers to recognize the notification for a failed release attempt and deduplicate repeated deliveries. Transport, delivery schedule, retry count and recipient route are governed elsewhere and are outside this revision.

## Current failure-notification rule

The producer must record **one durable failure outcome for the failed release attempt**, independently of whether its notification is already due. The failure record remains even when notification is not yet due.

| Visibility condition | Producer obligation |
| --- | --- |
| When failure is recorded, the attempt is known to have been potentially observable by a consumer. | Record the failure outcome and make its failure notification due. Actual observation by a consumer is not required; the possibility of observation is sufficient. |
| The attempt is proven never visible to consumers. | Keep the failure outcome recorded. Failure notification is not required. |
| Visibility is unknown when failure is recorded. | Keep the failure outcome recorded. Do not treat uncertainty as proof of invisibility or use it to conclude that notification is not required. The record remains even if notification is not yet due. |
| After failure is recorded, visibility becomes known and shows that the attempt could have been observed. | Then make the failure notification due for the existing failure outcome. Do not create a second failure outcome or a second failure event. |

The late-visibility rule is part of the notification obligation, not a separate event type. Learning about visibility later must not replace the original failure time with the time visibility became known. Repeated delivery attempts likewise refer to the same failure outcome.

Making a notification due establishes the notification obligation. It does not specify a transport deadline, delivery schedule or retry count. These conditions describe behavior; they do not introduce additional envelope fields or prescribe an internal storage schema.

## Notification envelope

The notification is a JSON object with exactly the following four **required fields**, all of type string. Additional optional envelope fields may be present; the consumer must ignore unknown optional fields.

| Field | Type | Required value or meaning |
| --- | --- | --- |
| `event_id` | string | Stable identifier for this failure outcome. The producer must use the same value across repeated delivery attempts for that outcome. The consumer uses this field as its deduplication key. |
| `attempt_id` | string | Identifies the failed release attempt. A notification made due by late visibility still identifies that same attempt. |
| `event_type` | string | Must be exactly `release.failed`. |
| `occurred_at` | string | Original failure time, represented in RFC 3339 UTC. This remains the original failure time when visibility becomes known later and across repeated delivery attempts. |

The accepted contract does not prescribe an identifier format. This revision adds no identifier format or additional required envelope field.

### Consumer validation and compatibility

The consumer must apply the following rules:

- All four required fields must be present and must be strings. An envelope missing a required field or containing a required field of another type is nonconforming.
- `occurred_at` must represent the original failure time in RFC 3339 UTC. A malformed timestamp or a timestamp represented with a non-UTC offset is nonconforming.
- A different `event_type` must be rejected as unsupported, even if the JSON object and its other fields are otherwise valid.
- Unknown optional envelope fields must be ignored. Their presence must not make an otherwise conforming envelope unsupported.
- Repeated notifications with the same `event_id` must be deduplicated by that value. The deduplication key is `event_id`, not `attempt_id`, `occurred_at` or the time of receipt.

A nonconforming envelope cannot be accepted as a conforming notification under this contract. No transport status code or error-response body is defined here. The consumer's timestamp syntax check does not establish that the timestamp is factually the original failure time; supplying that time is the producer's obligation.

## Adapter acceptance and recipient delivery

Successful adapter acceptance must be recorded separately from actual recipient delivery. An acceptance record establishes that the adapter accepted the notification; it does not establish that the recipient received it.

Notification progress does not create another release failure outcome. If delivery is attempted again, the producer must retain the failure outcome's `event_id`, failed `attempt_id`, `release.failed` type and original failure time. This specification does not define how many attempts occur or how they are scheduled.

## Late-visibility example

This example illustrates the contract; its times and identifiers add no scheduling or identifier-format requirements.

1. At `2026-05-01T10:00:00Z`, release attempt `attempt-042` fails. Visibility is unknown. The producer records one durable failure outcome, identified in this example by `failure-042`, with that original failure time. The record remains even though its notification is not yet due.
2. At `2026-05-01T10:05:00Z`, visibility becomes known and shows that a consumer could have observed `attempt-042`. The producer makes the failure notification due for the existing outcome. It does not record another failure event.
3. When the externally governed delivery process attempts notification, it uses this envelope:

```json
{
  "event_id": "failure-042",
  "attempt_id": "attempt-042",
  "event_type": "release.failed",
  "occurred_at": "2026-05-01T10:00:00Z"
}
```

If the adapter accepts this notification, that success is recorded separately from recipient delivery. If the consumer receives repeated deliveries of this failure notification, they carry `event_id` equal to `failure-042`, and the consumer deduplicates by that value. Neither late visibility nor a repeated delivery changes `occurred_at` to `2026-05-01T10:05:00Z` or to the delivery time.

## Conformance verification

These are required verification cases, not reported test results. Producer implementers own the producer obligations; consumer implementers own validation and deduplication. Integration verification must exercise the actual producer and consumer together. **No transport implementation has been tested here.**

| Case | Required observation |
| --- | --- |
| Failure with potential consumer visibility already known | One durable failure outcome is recorded and its notification becomes due. Evidence that a consumer actually observed the attempt is not required. |
| Failure with proof that the attempt was never visible | The durable failure outcome is recorded; failure notification is not required. The test must not turn “not required” into a prohibition on notification. |
| Failure with unknown visibility | The failure outcome remains recorded, including when notification is not yet due. Unknown visibility is not classified as proof of invisibility. |
| Visibility becomes known after failure and shows potential observation | The existing failure outcome's notification becomes due. The number of failure outcomes remains one, and the notification contains the original failure time and identifies the same failed attempt. |
| Repeated delivery attempts for one failure outcome | The producer emits the same `event_id` and the original failure time. The consumer recognizes repeated deliveries with that `event_id` as duplicates. |
| Conforming envelope for a failed attempt | All four required fields are strings, `event_type` is `release.failed`, and `occurred_at` represents the original failure time in RFC 3339 UTC. The consumer accepts the envelope as this supported notification type, subject to deduplication. |
| Otherwise conforming envelope with an unknown optional field | The consumer ignores that field and applies the same required-field, event-type and deduplication rules. |
| Otherwise well-formed envelope with `event_type` equal to `release.succeeded` | The consumer rejects it as unsupported. Valid JSON and string fields do not make another event type supported. |
| A required field is missing or is not a string | The envelope is nonconforming and is not accepted as a conforming notification. Exercise each required field. |
| `occurred_at` is malformed, uses a non-UTC offset, or represents the later visibility time | Malformed or non-UTC representations fail envelope conformance. Substituting the later visibility time violates the producer's original-failure-time obligation even when the timestamp is syntactically valid. |
| Adapter acceptance is recorded without evidence of recipient delivery | Acceptance is recorded separately and is not represented as established recipient delivery. |

The composition check must start with the actual producer recording a failure while visibility is unknown, then supply visibility information showing that the attempt could have been observed. Deliver the producer-generated notification to the actual consumer more than once. Verify the same failure outcome and original failure time throughout, the transition to notification due, and consumer deduplication by the producer's `event_id`. Adapter acceptance and recipient delivery must remain distinguishable in the resulting evidence. Executing this check belongs to implementation and integration work; specifying it does not establish an observed pass.

## Skills used

- architectural-spec
- technical-communication
