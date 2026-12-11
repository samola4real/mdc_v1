# Errors, concurrency and recovery

| HTTP | Interpretation | Action |
| --- | --- | --- |
| 400 | Invalid JSON, version disagreement, invalid fields or restricted gear-quality use. Conditional headers may be malformed or conflicting. Validation has its own `valid:false` field error response. | Correct the indicated field or header. Explain an unsupported mandatory requirement to the user. |
| 403 | Disabled publication, target outside the pilot scope, prohibited status or evidence change, or emergency edge denial. | Check explicit v2 and the designated ID. Escalate an edge stop to the operator. |
| 404 | Resource absent or outside visible scope. Offering ownership is checked against the actual parent. | Confirm the exact provider/offering ID and refresh local views. After deletion, verify absence. |
| 409 | Duplicate provider or offering identity. | Read the known resource and reconcile. |
| 412 | Strong ETag is stale, belongs to another resource, or differs from the selected representation. | GET the same resource again. Reconcile concurrent edits before attempting a new request. |
| 428 | Required precondition is missing. | GET the target and use its complete quoted strong ETag. |
| 503 | Authoritative catalogue or publication is unavailable, or a committed mutation is pending publication. | Inspect the structured response and follow the procedure below. |

Read [error examples](examples/04_Errors.json) for approved shapes. A normal v2 failure uses `error.code` and `error.message`, with applicable field errors. A malformed version may fail before the v2 envelope is selected. Vercel can send its own edge response. Treat any non-2xx as a failure.

## ETag reference

A strong `ETag` is an opaque concurrency precondition tied to the exact resource and versioned representation. Keep the quotes. Never treat it as an authentication or authorization token. Use `X-MDC-If-Match` from the exact resource GET or applicable completed receipt. Reject weak tags, wildcard and list syntax. Read provider ETags again after offering changes. On successful deletion, clear the stored ETag. Postman maintains separate provider and spur offering tokens. Manual clients should key cached ETags by base URL, contract variant, resource kind and identifier and observe server cache directives.

## Pending publication

A lifecycle HTTP 503 with `status: "publication_pending"` and `error.code: "catalogue_publication_incomplete"` means the mutation committed. Record the operation, entity IDs and any safe request correlation ID for MDC support. Hold further writes on that resource until the operator reconciles the recorded publication. The response exposes no public retry endpoint or internal recovery ID. Discovery may temporarily fail closed while PostgreSQL and Fuseki revisions differ.

`catalogue_publication_unavailable` is a precommit configuration failure. An ambiguous timeout needs reconciliation before retrying. An authoritative search failure can return `service_discovery_search_unavailable`. Keep that distinct from an empty successful result.

The MDC operator finds the original durable internal publication ID, runs the existing recovery command `python backend/manage.py sync_service_discovery_catalogue --publication-id <original-existing-id>` with authorized recovery access, and confirms the PostgreSQL/Fuseki revision and projection marker before reopening. This is operator-side forward repair. Never replay a committed lifecycle mutation. The verified emergency firewall rule is available to the operator independently of Postman and leaves catalogue reads available.
