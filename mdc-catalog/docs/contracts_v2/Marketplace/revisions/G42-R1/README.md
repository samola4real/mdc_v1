# G4.2-R1 â€” Restricted v2 lifecycle supplement

This supplements the approved [20D.1 Marketplace package](../20D1/README.md) and [G4.1-R1 restricted read profile](../G41-R1/README.md). The wire version stays `2.0`. The original examples, OpenAPI and schemas retain their approved bytes. These rules describe a later separately authorized writer-only configuration. G4.1 production remains read-only.

## Request and receipt rules

Restricted lifecycle admission requires API v2, the restricted gear-quality setting and publication explicitly enabled, authenticated service calls with required actor attribution, and the existing paired authoritative synchronization configuration with Graph Store authentication. The operator sets `MDC_RESTRICTED_LIFECYCLE_ADMIN_ACTORS` to an explicit list of trusted external actor identifiers for restricted provider status changes and both DELETE routes. The default list is empty. The intermediary must set the actor from its verified server-side user session and enforce tenant, provider, offering and administrator authorization. A trusted token holder could supply an arbitrary actor; the backend allowlist does not establish that the Marketplace verified the actor.

Both header and body negotiation can select v2 where the endpoint has a contract body. Use the header for DELETE. Explicit v1 and omitted/default version writes remain disabled under the restricted policy. Current v1 filters, discovery, trusted reads and validation stay available under their existing rules. The restricted profile keeps empty gear-quality standards and suppresses declarations from public and trusted v2 responses.

| Case | Expected response |
| --- | --- |
| Valid registration or add offering | 201 completed receipt and strong restricted representation ETag for the newly created resource. |
| Valid provider or offering PATCH | 200 completed receipt and updated strong restricted ETag. Send the matching current resource token from GET or the preceding completed receipt. |
| Eligible authorized DELETE | 200 completed receipt with applicable identifiers, and the existing redaction/tombstone path. The deleted resource has no new ETag. |
| Publication disabled or v1/default mutation under the restriction | 403 `provider_publication_disabled`. Existing v1 error shape applies when v1 is selected. |
| Quality explicitly set, changed or removed | 400 `invalid_provider_publication` in the lifecycle envelope with an approved field error. Trusted validation continues to report its distinct 400 `valid:false` shape. |
| Restricted administrator required | 403 `restricted_lifecycle_admin_required` with `This operation requires an authorized lifecycle administrator.` |
| Protected evidence or applicability affected | 403 `restricted_gear_quality_evidence` with `This operation would affect protected gear-quality evidence.` |
| Missing, stale or wrong representation precondition | 428 for missing, 412 for stale or mismatched strong token. Keep standard rejection of invalid conditional headers. Treat quoted tokens as opaque; never convert unrestricted or v1 tokens to restricted tokens. |
| Committed but projection not visible | 503 `publication_pending` with `catalogue_publication_incomplete` and the existing applicable IDs. No public recovery ID or new ETag. Reconcile with the operator; do not replay the lifecycle request. A 503 `catalogue_publication_unavailable` failure from the precommit configuration guard is distinct. |

## Examples

These snippets illustrate changes to an already published restricted v2 offering. Use the approved 20D.1 full registration and add payloads with the prohibited technical capability omitted.

```http
PATCH /api/offerings/example_spur_gear_manufacturing
X-MDC-Contract-Version: 2.0
X-MDC-If-Match: "<current restricted offering ETag>"

{"offering_name":"Spur gear manufacturing, revised"}
```

A quality removal attempt such as `{"family_capabilities":{"gear_quality":null}}` returns:

```json
{
  "contract_version": "2.0",
  "status": "failed",
  "error": {
    "code": "invalid_provider_publication",
    "message": "The provider lifecycle payload is invalid."
  },
  "errors": [
    {
      "field": "family_capabilities.gear_quality",
      "message": "Gear quality is unavailable in this deployment."
    }
  ]
}
```

Use a sparse PATCH. The server preserves omitted technical evidence and rejects edits to a protected offering's family/type capability scope or its material/process scope. Changing the name, or deactivating an offering without removing its evidence, is supported under the existing authorization rules. Reactivating a protected offering or its inactive provider is denied pending a separate approved policy. A protected current declaration, protected child offering, or historical evidence that the actual delete redaction would erase makes a hard DELETE ineligible. This includes raw historical aggregate evidence that would be lost while redacting a sibling's delete.

## Marketplace delivery checklist

- Keep the bearer in the trusted server only. Derive and replace the actor header from the verified MaaSAI identity, bind provider registration to the tenant, check the actual parent of each offering and require a verified administrator for provider status and DELETE.
- Prove owner/tenant/admin allow cases. Prove missing or invalid bearer, missing actor, cross-tenant access, forged parent/status/actor, unapproved administrator, direct origin, legacy relay and v1/default write denials. Verify concurrency and restricted ETags with the actual intermediary. Credential exclusivity, direct-access protection and verified actor/tenant authority are independent prerequisites.
- Refresh the restricted filters and construct forms from supported profiles. Do not retry a quality-rejected search after removing a user's mandatory requirement. Preserve the existing exclusion of unvalidated cross-system and cross-edition conversions.
- Route pending receipts to recovery using the operator's original internal publication identifier and the accepted synchronization command. Confirm the current authoritative revision, singleton marker and resuming search before reporting completion. Keep partner audit free of raw credentials and private evidence.


### Authorization acceptance matrix

Run the partner-owned cases against the real Marketplace server and a protected isolated MDC deployment. Use distinct accounts from two tenants, an operator-associated account for administrator operations and synthetic providers. Compare catalogue, audit, outbox and semantic fingerprints across rejected calls.

| Flow | Allow case | Deny case and boundary |
| --- | --- | --- |
| Registration and add offering | Verified Marketplace user registers to its authorized tenant and adds to a provider the server proves it owns. The server sends explicit v2. | Unverified user or tenant mismatch is rejected by Marketplace before it forwards. MDC rejects a missing/invalid bearer or a missing actor, and rejects duplicate identities using the existing conflict policy. |
| Provider and offering PATCH | Verified owner updates permitted fields with the current scoped ETag. | Cross-tenant or wrong-parent attempts are rejected by Marketplace. MDC rejects invalid/old representation tokens, explicit quality edits and protected scope changes. |
| Status and DELETE | Verified administrator with an explicitly mapped actor may use eligible operations with the current ETag. | Marketplace rejects ordinary users and mismatched tenant/roles. MDC rejects an actor outside the administrator list, protected-evidence reactivation and protected current, child or historical evidence deletion. |
| Direct and legacy clients | Trusted server reaches MDC through the approved boundary. Current v1 read, discovery and validation consumers continue under their existing access rules. | Browser/direct origin and legacy relay cannot obtain or forward writer credentials. A caller-supplied actor or tenant header cannot select another user in Marketplace. MDC denies restricted v1/default mutations. |
| Pending and concurrent writes | One of two same-token updates commits. The operator recovers one pending request by its original internal publication identifier and verifies the authoritative graph. | Stale writes return 412. Marketplace avoids automatic mutation replay after 503. It rejects attempts to present the previous semantic revision as current. |
