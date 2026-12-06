# M6.6 v1 bracket demonstration dataset

This fictional dataset follows the approved M6 bracket scenario and can be rehearsed offline. Marketplace traffic and deployed writes require the separately approved joint-test target and disposable records. The verifier uses transient SQLite and the established M4 in-memory RDF test double, with no external endpoints.

## Files and identities

- [Registration](registration.json) is a v1.0 body for one fictional provider with two offerings in `precision_metal_parts` / `metal_part` / `bracket`.
- [Second offering](second-offering.json) is the same flexible offering as the second element in the registration fixture, formatted as a single add-offering request.
- [PATCH bodies](patches.json) contains three individual request bodies under `provider`, `offering` and `remove_capability`. Send the selected object only.
- [Discovery requests](discovery.json) contains nine steps. Send each step's `request` object only, using a fresh `request_id`. The expected IDs cover the disposable provider. Other catalogue results may legitimately appear on an approved shared target.
- [Local verifier](verify_local.py) uses the current v1 serializers, lifecycle API, RDFLib matcher and recovery command without a live catalogue.

The checked-in provider template ID is `marketplace_m6_demo_template`. For an approved session, choose a fresh lower-snake-case ID such as `marketplace_m6_<utcdate>_<randomhex>`. Replace the template prefix on the provider ID, both offering IDs, request paths and expected results. Keep suffixes `_bracket_primary` and `_bracket_flexible`. Record the assigned identities and confirm all three GETs return 404 before registration. The synthetic primary offering has horizontal/vertical maxima of 140/75 mm and the flexible offering starts at 160/75 mm. These match the current M6 Postman collection. The guide's illustrative flexible value of 80 mm is separate from the executable replay value.

## Step through the approved scenario

Use the [joint-test checklist](../MaaSAI_MDC_M6_Marketplace_Joint_Test_Checklist.md) and [plenary runbook](../MaaSAI_MDC_M6_Plenary_Runbook.md) for target approval, evidence collection, conditional headers and cleanup. Use only the approved demonstration identities. On detail reads request `Accept-Encoding: identity`. Send its quoted strong ETag in the approved conditional header, `If-Match` or `X-MDC-If-Match`.

1. Check health, filters and absent IDs. Run `initial`. For the split demonstration, make a copy of `registration.json` with only the primary offering in `offerings`. Validate that copy, register it once, and run `after_registration`. The complete registration fixture can instead be used to validate both offerings together. If both are registered in a single alternative run, skip adding the flexible offering again.
2. POST the separate second offering to `/api/providers/{provider_id}/offerings`. Run `after_second_offering`; both offering IDs must appear independently.
3. GET the provider, apply the `provider` PATCH with its current strong ETag and run `after_provider_update`. GET the flexible offering, apply the `offering` PATCH with its current strong ETag and run `after_offering_update`. The combined horizontal 170 mm and vertical 70 mm query then finds only the renamed flexible offering with published maxima of 180/90 mm.
4. GET the flexible offering again. Apply `remove_capability` with its current strong ETag. This replaces the whole selected maps. It drops the vertical flange capability and the optional `remove_after_patch` custom marker while retaining the horizontal flange and `retained_marker`. Confirm with GET. Run both removal searches. The combined query excludes the flexible offering, while the horizontal-only query still finds it.
5. Where required by the approved test, verify a stale ETag produces 412 and a missing required ETag produces 428. Check that the records and revision did not change.
6. Read the flexible offering for its latest strong ETag, then DELETE it and run `after_offering_delete`. Flexible must be absent and primary must remain. Read the provider for its latest strong ETag, DELETE it and run `after_provider_delete`. GET the provider and both offerings and require 404. Operational records disappear while minimal redacted audit and outbox history remain.

Record `provider_id`, both `offering_id` values, HTTP statuses, `publication_id` and the strong ETag used or returned at each relevant step. Under automatic synchronization, continue the live sequence only after `completed / synced / succeeded`, operator confirmation of the current query-visible revision, and immediate canonical discovery for the exact expected offering IDs.

## Recovery

Follow the existing [recovery procedure](../MaaSAI_MDC_M6_Plenary_Runbook.md#recovery-and-failure-procedure). For a post-commit 503, record its publication ID, use GET to confirm the operational outcome and hand off to the MDC operator. The operator checks `ProviderPublication` by publication ID and its associated `CatalogueSyncEvent` records for status, operation, target, attempt count and sanitized failure code. Once the paired query and Graph Store endpoints are healthy, use the existing management command for that recorded ID:

```text
python manage.py sync_service_discovery_catalogue --publication-id <uuid>
```

Confirm the publication is `synced`, the events are `succeeded`, and the revision returned by the canonical query agrees with the current PostgreSQL watermark. If an event remains in `processing`, defer to the established stale-lease procedure. A repeat command on the successfully processed publication is a no-op. Marketplace resumes with GET and discovery only. Replaying a committed write can create conflicts, change the aggregate ETag, or produce a new publication unnecessarily.

## Offline verification

With the existing backend test dependencies installed, run from `mdc-catalog/backend`:

```text
python ../docs/Partner_API/M6_Demo_Dataset/verify_local.py
```

The runner removes inherited database and Fuseki settings and reuses the M4 test double for the query and Graph Store transports. Local observations validate the fixture sequence and receipt handling. The joint Marketplace test and production acceptance remain separate.
