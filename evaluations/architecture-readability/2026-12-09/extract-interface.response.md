# Proposed document text

## `docs/architecture/report-export.md`

```markdown
# Report export

**Status:** accepted

## Satisfies

- [Report export requirements](../requirements/report-export.md)

## Problem and proposed solution

Authenticated callers need to download completed jobs for their scope and a requested time range. The existing HTTP adapter, query module, and CSV formatter provide this flow. The adapter obtains the caller's scope from the authentication boundary, passes that scope and the validated range to the query module, and formats the returned jobs as CSV.

The adapter makes the file available only after the whole query and formatting succeed. It must keep the CSV under construction out of the HTTP response. If formatting fails after processing several rows, the caller receives the specified JSON error and no CSV rows.

For example, a caller requesting the interval from `2026-01-01T00:00:00Z` to `2026-02-01T00:00:00Z` receives completed jobs belonging to its authenticated scope within that half-open interval: the lower boundary is included and the upper boundary is excluded. The download starts only when the complete query result has been formatted successfully.

This realization uses the existing components. It introduces no service, datastore, persistent export lifecycle, or retry guarantee.

## System structure and responsibilities

| Component or boundary | Responsibility |
| --- | --- |
| Existing authentication boundary | Establish the caller's identity and scope. Query parameters cannot supply caller identity. |
| HTTP adapter | Validate the required time range, pass the authenticated scope and range to the query module, invoke the CSV formatter, and select the HTTP response. Keep CSV output private until the whole query and formatting succeed. |
| Existing query module | Apply the supplied scope and time range and return only completed jobs belonging to that scope. |
| Existing CSV formatter | Produce the specified columns and handle fields containing commas, quotes, or newlines. |

The adapter coordinates these components within the request. The query module continues to own data selection, and the formatter continues to own CSV escaping. Callers depend on the HTTP contract rather than the internal query or formatter interfaces.

## Main flow

1. The request reaches the adapter through the existing authentication boundary. The adapter uses the scope established there.
2. The adapter validates that `from` and `to` are present, are RFC 3339 UTC timestamps, and satisfy `from < to`. An invalid or missing range produces the specified JSON error.
3. The adapter calls the existing query module with the authenticated scope and the half-open time range. The query returns only completed jobs belonging to that scope. An unavailable query dependency produces the specified JSON error.
4. The adapter passes the query result to the existing CSV formatter. The formatter handles embedded commas, quotes, and newlines. Output produced during formatting remains private to the request.
5. Once the whole query and formatting have succeeded, the adapter commits the successful response and returns the completed CSV. If formatting fails, the adapter discards the unfinished output and returns the specified JSON error.

The response commitment is the enforcement point for the completion rule. Starting a successful response or writing CSV rows while formatting is still running would bypass that rule. Merely validating the request or checking that the query succeeded is insufficient.

## Invariants and guarantees

| Guarantee and precondition | Owner and enforcement | Required falsification check |
| --- | --- | --- |
| For an authenticated request with a valid range, the export contains only completed jobs belonging to the caller's scope. | The authentication boundary supplies scope; the adapter passes it without accepting a query-parameter identity; the query module enforces scope and completion filters. | Exercise the real path with jobs in another scope and jobs that are not completed. Neither may appear in the downloaded CSV. |
| For a valid range, the interval includes `from` and excludes `to`. | The adapter validates the range and passes it to the query module, which applies the interval. | Exercise records at both boundaries and verify the different inclusion outcomes. |
| The file is returned only after the whole query and formatting succeed; error responses contain no CSV rows. | The adapter owns the response commitment. It retains unfinished CSV privately and admits the successful response only after both operations complete. | Make formatting fail after some rows have been processed. Inspect the actual HTTP response for the specified error and absence of CSV rows or an already committed success response. |
| Fields containing commas, quotes, or newlines remain correctly represented in CSV. | The existing formatter owns escaping; the adapter uses its output. | Export representative fields through the real download path and verify their decoded values. |

These are cross-component obligations. A formatter that reports failure correctly does not satisfy the completion guarantee if the adapter has already sent its earlier rows.

## Export interface

The [report export interface specification](export-interface.md) contains the exact endpoint, parameters, range semantics, success representation, and error responses. Both caller teams should use that specification as the contract for their implementations.

This section retains the existing `#export-interface` anchor so links to this design continue to lead callers to the contract.

## Accepted choice and trade-off

The [accepted CSV-format decision](decisions/csv-format.md) owns the choice of CSV over JSON. The supported partner import accepts CSV, which makes CSV sufficient for the accepted integration. Its costs are escaping complexity and the loss of nested structure. The existing formatter handles the escaping responsibility.

This document preserves that decision. Moving the exact HTTP contract into its existing specification stub changes where readers find the interface, without changing the export behavior or introducing another runtime component.

## Failure handling and security

Invalid or missing ranges, an unavailable query dependency, and formatting failures have the exact JSON responses defined in the [interface specification](export-interface.md#errors). No error response contains CSV rows. A late formatting failure follows the same rule as a failure before any rows have been processed: unfinished CSV stays inside the adapter and is discarded.

The caller's scope is an authorization input from the existing authentication boundary. The adapter must not derive caller identity from query parameters or replace the authenticated scope with caller-controlled input. The query module applies the scope filter before results are passed to the formatter. CSV escaping preserves the representation of selected data; it does not replace authorization filtering.

No retry guarantee is added. The accepted design does not require a new export store or background recovery mechanism.

## Verification and remaining uncertainty

The supplied source review found these responsibilities consistent. That review supports the allocation of work to the existing components; it does not establish that the assembled query-to-download path behaves correctly. No assembled implementation has been exercised.

The integration task owns the real query-to-download check, which remains unexecuted. Its required evidence is an actual HTTP response from the assembled authentication, adapter, query, and formatter path. The check must cover the following obligations:

- A successful download with the specified media type and column order, correct scope and completion filtering, and correct range boundaries.
- Fields containing embedded commas, quotes, and newlines.
- The specified invalid-range and unavailable-source responses, with no CSV rows.
- A formatting failure after some rows have already been processed, yielding the specified JSON error with no partial CSV response.

The decisive evidence for the completion gate must come from the response boundary, where prematurely written rows would be visible. Component-level success or a formatter exception alone cannot prove it.

The accepted design and the extracted contract provide the bounded implementation direction for maintainers and both caller teams. Implemented conformance remains pending the integration task; this document revision does not complete or waive that work.
```

## `docs/architecture/export-interface.md`

```markdown
# Report export interface

This specification records the exact accepted HTTP contract for downloading completed jobs. Caller implementations can use it independently of the component explanation in the [report export design](report-export.md).

The design satisfies the [report export requirements](../requirements/report-export.md). The [accepted CSV-format decision](decisions/csv-format.md) records why the response format is CSV.

## Request

**Method and path:** `GET /exports/completed-jobs`

Caller identity comes from the existing authentication boundary and cannot be supplied in query parameters. The adapter uses the caller's authenticated scope for the query.

| Query parameter | Required | Accepted value |
| --- | --- | --- |
| `from` | Yes | An RFC 3339 UTC timestamp. Inclusive lower boundary of the requested interval. |
| `to` | Yes | An RFC 3339 UTC timestamp. Exclusive upper boundary of the requested interval. |

Both parameters must be present and valid, and `from` must be strictly earlier than `to`. The interval is `[from, to)`. A missing parameter, an invalid timestamp, or a range that does not satisfy `from < to` produces the invalid-range response below.

Example request:

    GET /exports/completed-jobs?from=2026-01-01T00:00:00Z&to=2026-02-01T00:00:00Z

The query applies the authenticated scope and requested interval. It returns only completed jobs belonging to that scope.

## Success

- **HTTP status:** `200`
- **Content-Type:** `text/csv; charset=utf-8`
- **Body:** CSV with columns `job_id,status,finished_at`, in that order.

| Position | Column |
| --- | --- |
| 1 | `job_id` |
| 2 | `status` |
| 3 | `finished_at` |

The existing CSV formatter handles embedded commas, quotes, and newlines.

The adapter returns the file only after the whole query and formatting succeed. It must not expose CSV rows produced before that completion point.

## Errors

| Condition | HTTP status | JSON body |
| --- | --- | --- |
| Missing or invalid range | `400` | `{"error":"invalid_range"}` |
| Unavailable query dependency | `503` | `{"error":"source_unavailable"}` |
| Formatting failure | `500` | `{"error":"format_failed"}` |

No error response contains CSV rows. This includes a formatting failure after some rows have already been processed: the caller receives the `500` JSON response, and none of the unfinished CSV is exposed.

No retry guarantee is part of this contract.
```

## Transition note

Keep `docs/architecture/report-export.md` at its existing path, with status `accepted`, its `Satisfies` link, and the `## Export interface` heading. Populate the existing `docs/architecture/export-interface.md` stub with the specification above. The retained `docs/architecture/report-export.md#export-interface` anchor points readers to the specification, so existing caller links remain usable. New links to the exact contract can target the specification directly. Keep `docs/architecture/decisions/csv-format.md` unchanged as the owner of the accepted format decision.

## Skills used

- architectural-design
- technical-communication
