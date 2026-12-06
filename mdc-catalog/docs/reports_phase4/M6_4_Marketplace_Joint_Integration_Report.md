# M6.4 and M6.5 Marketplace joint integration report

**BLOCKED — read-only preflight completed; joint test prepared only.** No authorized Marketplace participant or client environment was confirmed for this execution. The documented stable demo endpoint passed the v1 read checks. The exact target and disposable records have not been approved for this joint write sequence. There were **zero Marketplace-originated requests, zero Marketplace-run assertions and zero lifecycle writes**.

## Baseline and approved handoff

The isolated branch `phase4/m6-marketplace-joint-test` starts at accepted Task 20D.1 commit `0035f4f142230477f8c0bff72354e846de5c92d9`. Its ancestors include accepted Task 20D `7c1222c7cbcedb323db3312c03007277fdebc710` and Task 20C `79a432aac1585111c0bc8f344014914b480621fa`. Remote `main` and the Task 20C branch both remained at the latter SHA.

The [M6 roadmap](../codex/current_refractor%20_plan.md), [M6-A prompt](../codex/prompts_task/M6A_marketplace_integration_release_readiness.md) and [M6-A report](../codex/Reports/M6A_marketplace_integration_release_readiness_report.md) establish the prepared-only joint status. The [integration guide](../Partner_API/MaaSAI_MDC_M6_Marketplace_Integration_Guide.md), [20-step joint checklist](../Partner_API/MaaSAI_MDC_M6_Marketplace_Joint_Test_Checklist.md), [plenary runbook](../Partner_API/MaaSAI_MDC_M6_Plenary_Runbook.md), [readiness checklist](../Partner_API/MaaSAI_MDC_M6_Production_Readiness_Checklist.md), [Postman collection](../Partner_API/MaaSAI_MDC_M6_Marketplace_Integration.postman_collection.json) and its [environment](../Partner_API/MaaSAI_MDC_M6_Marketplace_Integration.postman_environment.json) were inspected. The checklist and Postman assets are unchanged. The M6 Postman environment contains a placeholder URL, and the integration guide separately identifies the public Stage B demo URL. The 30 requests in the current collection include intermediate evidence and ETag reads around the 20 checklist steps. The collection was not replayed.

## Mandatory preflight

| Gate | Actual evidence |
| --- | --- |
| Authorized Marketplace contact and originating client | The repository and available connected sources supplied no confirmed participant or access to an actual Marketplace test client for this run. No external message was sent. |
| Approved API base and data scope | The guide documents `https://maasai-mdc-v1.vercel.app` for the public demo profile. It was checked read-only. No approved joint write target or exact disposable provider and offering IDs were established. |
| Contract and access profile | Health, filters and discovery returned v1.0. The expected absent-provider GET returned the v1 404. These requests used no bearer, actor, bypass or session cookie. The guide and accepted Stage B report record the temporary no-auth/no-actor demo profile; its write behavior was not reverified here. |
| Ability to retain redacted evidence | MDC-side UTC timestamps, request/response summaries and body hashes were captured below. A Marketplace-side evidence exporter was not available. |
| MDC operator and authoritative evidence | An operator-side read captured the published query-visible revision marker. A named operator with agreed access to inspect PostgreSQL and outbox records during the joint session, and to apply the approved recovery procedure if needed, was not confirmed. |

### MDC-side HTTP observations

| UTC on 2026-12-06 | Method and path | Expected and observed |
| --- | --- | --- |
| 13:00:04 | `GET /api/health` | HTTP 200; `contract_version=1.0`, `status=ok`. |
| 13:00:06 | `GET /api/catalog/filters` | HTTP 200; v1.0. Confirmed `precision_metal_parts`, `metal_part`, and `bracket`; 8 certification options. |
| 13:00:07 | `POST /api/service-discovery/search` | HTTP 200; v1.0 bracket baseline with `result_count=0`. The disposable preflight probe ID was absent. |
| 13:00:11 | `GET /api/providers/marketplace_m6_preflight_cc667174d40b` | HTTP 404; expected `provider_not_found`. This was a read-only probe ID and is not assigned to a future joint run. |

There were four expected public MDC responses. No ETags or publication receipts were issued. This search POST was a canonical read operation.

The Stage B binding for the unchanged backend deployment identifies `https://fuseki.maasai-mdc.com/mdc_validation/sparql` as its query endpoint. The initial operator GET at 13:01:00 UTC returned HTTP 403; GET is outside the documented SPARQL method allowlist. The documented form-encoded SELECT via POST at 13:01:35 UTC returned HTTP 200 and one marker, `3eb9c24a2d036652f73b76a6696551b4ed765b67b72447298376a00187aa79b1`. No Graph Store or RDF update was attempted. This is query-visible preflight evidence only. No PostgreSQL watermark was read independently, and there is no before/after revision pair associated with a joint mutation. [Stage B binding and promotion evidence](16F_MDC_Final_Production_Release_Report.md)

### Sanitized MDC-side HTTP evidence

```json
{
  "api": [
    {
      "timestamp_utc": "2026-12-06T13:00:04+00:00",
      "method": "GET",
      "path": "/api/health",
      "request_json": null,
      "status": 200,
      "response_sha256": "1e965f747eefc8aacaee7227a8c111fdd86582414f74b836373ec1523fb7b7d1",
      "etag_present": false,
      "version": "1.0",
      "response": {
        "contract_version": "1.0",
        "status": "ok",
        "service": "maasai-mdc"
      }
    },
    {
      "timestamp_utc": "2026-12-06T13:00:06+00:00",
      "method": "GET",
      "path": "/api/catalog/filters",
      "request_json": null,
      "status": 200,
      "response_sha256": "8135f72d3eb8d55fd58aa182afd5f427b5e524f8b495b970dcf4cad193f322c6",
      "etag_present": false,
      "version": "1.0",
      "response": {
        "category_present": true,
        "family_present": true,
        "part_type_present": true,
        "certification_count": 8
      }
    },
    {
      "timestamp_utc": "2026-12-06T13:00:07+00:00",
      "method": "POST",
      "path": "/api/service-discovery/search",
      "request_json": {
        "contract_version": "1.0",
        "request_id": "80e7eb84-63b2-49af-8da8-243893063501",
        "consumer_id": "mdc_operator_m6_preflight",
        "service_category": "precision_metal_parts",
        "part_family": "metal_part",
        "part_type": "bracket",
        "requirements": {}
      },
      "status": 200,
      "response_sha256": "484cbee9a068223651e5bcb8ac6c45341a41d750836d0458d008233dcf66c53f",
      "etag_present": false,
      "version": "1.0",
      "response": {
        "request_id": "80e7eb84-63b2-49af-8da8-243893063501",
        "result_count": 0,
        "matches": [],
        "probe_provider_absent": true,
        "revision_in_response": false
      }
    },
    {
      "timestamp_utc": "2026-12-06T13:00:11+00:00",
      "method": "GET",
      "path": "/api/providers/marketplace_m6_preflight_cc667174d40b",
      "request_json": null,
      "status": 404,
      "response_sha256": "40e47589f984e6e86d3081e191e01111f8dcf7e468692aadef94e7b98d4afff4",
      "etag_present": false,
      "version": "1.0",
      "response": {
        "contract_version": "1.0",
        "error": {
          "code": "provider_not_found",
          "message": "The requested provider was not found."
        }
      }
    }
  ],
  "sparql": [
    {
      "timestamp_utc": "2026-12-06T13:01:00+00:00",
      "source": "MDC operator-side preflight",
      "method": "GET",
      "endpoint": "https://fuseki.maasai-mdc.com/mdc_validation/sparql",
      "query": "SELECT ?revision WHERE { <https://maasai-project.eu/ontology/mdc#CatalogueState> <https://maasai-project.eu/ontology/mdc#catalogueRevision> ?revision . }",
      "status": 403
    },
    {
      "timestamp_utc": "2026-12-06T13:01:35+00:00",
      "source": "MDC operator-side preflight",
      "method": "POST",
      "endpoint": "https://fuseki.maasai-mdc.com/mdc_validation/sparql",
      "query": "SELECT ?revision WHERE { <https://maasai-project.eu/ontology/mdc#CatalogueState> <https://maasai-project.eu/ontology/mdc#catalogueRevision> ?revision . }",
      "status": 200,
      "bindings": 1,
      "query_visible_revision": "3eb9c24a2d036652f73b76a6696551b4ed765b67b72447298376a00187aa79b1",
      "response_sha256": "7ddb1a180cfa1e19570eb43d58fa1e719860e2bcf7c9121cf6d1ba429fec3c9a"
    }
  ]
}
```

## Joint sequence and cleanup status

Marketplace-originated calls were unavailable. Steps 1–3 of the checklist have corresponding MDC-side read-only observations above. The next joint run must start from step 1 with evidence captured by the actual Marketplace client, including a fresh 404 for the operator-approved disposable ID before registration.

| Checklist steps | Prepared acceptance checks | Status in this execution |
| --- | --- | --- |
| 1–4 | Marketplace liveness, filters, baseline search, absence read and read-only validation. | Awaiting Marketplace client. |
| 5–9 | Register, retain IDs/publication receipt/strong ETag, search immediately, add a second same-category offering and verify separate identities. | No registration, receipt, ETag or publication evidence. |
| 10–14 | PATCH provider and offering with current ETags. Remove one optional map attribute by replacing the whole selected map, retain siblings, and verify changed names and capability matching on immediate searches. | No edits or post-edit semantic evidence. |
| 15–16 | Stale ETag must return 412 and missing required ETag must return 428, with committed state and semantic evidence preserved. | Local regressions only. Live rejection tests await a disposable record. |
| 17–20 | Delete second offering and verify sibling visibility. Delete provider and verify final search absence plus 404 for the provider and both offering IDs. | No records were created in preflight, so cleanup had no targets. Joint deletion and final absence remain unverified. |

At each successful write, retain its HTTP status, IDs, publication ID, current/used ETag linkage and `completed / synced / succeeded` receipt. The MDC operator should confirm committed PostgreSQL and outbox state, and match the query-visible marker to the catalogue watermark before accepting immediate discovery. A post-commit 503 must preserve the publication ID and hand recovery to the MDC operator. Under the established runbook, the Marketplace client resumes from safe GET/search checks after recorded recovery. It does not replay the original write.

## Regression and historical evidence

**123 existing focused Django tests passed**, with zero failures, errors or skips. Windows CPython 3.11.9 used transient SQLite; both synchronization flags, v2 and all Fuseki endpoints were disabled at startup. Existing tests exercised v1 contract behavior, provider validation and publication, lifecycle and multi-offering semantics, strong concurrency headers, synchronization orchestration, response shapes and authoritative failure behavior. This evidence is local regression testing. It does not establish a Marketplace-originated flow or a fresh hosted mutation.

The isolated Windows launcher invoked the equivalent of:

```text
python manage.py test tests.test_m6a_marketplace_handoff tests.test_public_api_contract tests.test_provider_publication_api tests.test_provider_publication_validation_api tests.test_provider_detail_api tests.test_provider_lifecycle_write_api tests.test_m2_multi_offering_management tests.test_m3_lifecycle_deletion tests.test_m4_automatic_semantic_sync tests.test_service_discovery_search_endpoint tests.test_service_discovery_search_response_contract tests.test_service_discovery_runtime_search tests.test_p32_vercel_concurrency_header
```

M6-A cites the accepted historical M5-A run with 35 requests / 81 assertions and M5-B run with 39 requests / 88 assertions, both without failures. Those are historical Postman runs and remain separate from this report's totals.

## Outstanding gates and disposition

To resume, confirm a named Marketplace participant and actual client, the exact approved target URL and auth/actor profile, and explicit create/update/delete authorization for one named disposable provider and two named offerings. Confirm the recorder on the Marketplace side and the MDC operator responsible for PostgreSQL, outbox, semantic revision and any recovery. Then run the unchanged checklist and retain final canonical and semantic absence evidence.

The remaining plenary/Production gates from M6-A require owner confirmation for protected durable hosting and Graph Store pairing, database backup/rollback and migration status, target configuration approval, owned monitored outbox retry and stale-lease recovery, incident ownership, and an approved disposable smoke test and cleanup. The later Stage B report records an accepted permanent named tunnel and historical verification. This preflight did not recertify its durability, configuration, migration state, or operational ownership. No promotion or release tag is authorized here.

GitHub permission and trigger checks found zero webhooks, workflows or rules on the new branch and no active local hook or tracked CI workflow. Vercel reported no repository connections, project webhooks or integrations. Both stable backend aliases pointed to `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` at preflight. The latest frontend deployment was `dpl_3ZRjFCKRRtgn9q4e76gd3XXbhja6`. The branch contains this report only. The permanent checkout, prior worktrees, eight pre-existing modified/untracked paths, ignored configuration, dependencies and both stashes were preserved.

**Final decision: M6.4 blocked at partner and write authorization preflight. M6.5 is prepared and unverified jointly.** No Production release, infrastructure changes or M6.7 work were performed.
