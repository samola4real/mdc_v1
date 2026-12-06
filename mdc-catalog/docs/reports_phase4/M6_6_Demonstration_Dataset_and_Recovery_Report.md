# M6.6 demonstration dataset and recovery verification

**M6.6 COMPLETE.** The fictional v1 demonstration dataset, nine discovery checkpoints and operator recovery procedure were validated offline. M6.4 and M6.5 remain blocked on the joint session. This completes preparation for M6.6.

The isolated branch `phase4/m6-demo-dataset-recovery` starts at the M6.4/M6.5 report commit `f59c2869bc75291d547c944ae706400e27ced3be`. The branch retains accepted Task 20D.1 `0035f4f142230477f8c0bff72354e846de5c92d9` and Task 20D `7c1222c7cbcedb323db3312c03007277fdebc710` as ancestors.

## Gap audit and materials reused

| Material | Role and remaining gap |
| --- | --- |
| M6-A v1 handoff | Already supplied the contract-valid registration, second-offering, PATCH, removal and search examples plus the operator runbook. The report describes an earlier 29-request collection. The current checked-in collection has 30 requests. It generates payloads at runtime and did not provide a checked-in, directly reusable two-offering fixture and stage-by-stage expected results. |
| Curated YAML | Source data for canonical import and RDF, including industrial and demonstration seed records. It uses a different representation from a v1 registration body and was not loaded or repurposed. |
| Frontend demo data | UI presets, mock data and form inputs in the demo frontend. The package uses the actual v1 API payload preparation from the M6 handoff. |
| Existing live providers | Outside the rehearsal and disposable scope. The previous joint-test report captured read-only preflight evidence and left M6.4/M6.5 blocked. This task did not use live rows or run a hosted catalogue probe. |

The approved materials are the [M6-A report](../codex/Reports/M6A_marketplace_integration_release_readiness_report.md), [integration guide](../Partner_API/MaaSAI_MDC_M6_Marketplace_Integration_Guide.md), [joint checklist](../Partner_API/MaaSAI_MDC_M6_Marketplace_Joint_Test_Checklist.md), [plenary runbook](../Partner_API/MaaSAI_MDC_M6_Plenary_Runbook.md), [readiness checklist](../Partner_API/MaaSAI_MDC_M6_Production_Readiness_Checklist.md), [Postman collection](../Partner_API/MaaSAI_MDC_M6_Marketplace_Integration.postman_collection.json) and [environment](../Partner_API/MaaSAI_MDC_M6_Marketplace_Integration.postman_environment.json).

## New package and validation

The [dataset package](../Partner_API/M6_Demo_Dataset/README.md) contains `registration.json`, `second-offering.json`, `patches.json`, `discovery.json`, its README and `verify_local.py`. The package uses one fictional provider template, `marketplace_m6_demo_template`, and two distinct provider-prefixed offerings. They share the confirmed `bracket` type in `precision_metal_parts` / `metal_part`. The initial horizontal/vertical maxima are 140/75 mm for primary and 160/75 mm for flexible. The fixtures use the current executable Postman values. The guide's illustrative 80 mm flexible maximum remains documented separately. The guide and collection were preserved.

All four JSON files parsed. An offline comparison evaluated the unchanged collection's pre-request payload builder with a local variable stub. The split registration, second offering, three PATCH objects and nine search bodies matched existing collection payloads after normalizing request IDs and the optional v1 version field. The Postman requests themselves were not sent. Django serializers accepted the full two-offering and split one-offering registration, the second-offering creation, all PATCH bodies, the resulting offering states, and all nine discovery requests. Identity prefix, distinctness, controlled classification, support status and capability evidence were checked. The public validation response returned 200 and `valid:true` for both registration forms; it created no provider or publication rows in the test database.

### Observed local discovery

The verifier used the actual v1 endpoints and matcher. It exercised the split registration path and the existing post-commit synchronization logic against the M4 in-memory RDF test double. Each successful simulated publication returned `completed / synced / succeeded`, with succeeded outbox events and a changed query-visible revision.

| Search checkpoint | Expected and observed offering IDs from this provider |
| --- | --- |
| Initial | None |
| After first registration | Primary |
| After second offering | Primary, flexible |
| After provider PATCH | Primary, flexible, both with the revised provider name |
| After offering PATCH and combined requirement | Flexible, with updated name and 180 mm horizontal / 90 mm vertical published maxima |
| After capability removal, combined requirement | None |
| After capability removal, retained horizontal requirement | Flexible |
| After deleting flexible | Primary |
| After deleting provider | None |

The removal PATCH replaced the whole selected maps. The flexible offering's GET omitted vertical flange length and the removed custom marker, and retained horizontal flange length and the sibling marker. Conditional PATCH and DELETE used the current strong ETag. Final provider and both offering GETs returned 404, the test database had zero operational providers and offerings, and the seven publication records remained as audit/recovery history.

## Recovery verified

The existing runbook remains accurate. The rehearsal injected a Graph Store transport failure into the in-memory test double after the lifecycle DB transaction committed. Registration returned a v1 HTTP 503 receipt with `accepted / sync_failed / failed`, the `catalogue_publication_incomplete` error, and its original publication ID. A safe GET found the committed provider. Canonical discovery returned 503 while the visible revision was stale.

Using that receipt ID, the operator procedure checks `ProviderPublication` and the associated `CatalogueSyncEvent` records. The verifier observed the failed events at attempt 1 and invoked the existing command after restoring the test double:

```text
python manage.py sync_service_discovery_catalogue --publication-id <uuid>
```

The same publication became `synced`, the events reached `succeeded` at attempt 2, and the query-visible marker matched the current DB watermark. Safe GET/discovery recovered the original offering with one provider, one offering and one publication. A second command invocation reported `noop=1`; attempts and revision did not change. No lifecycle write was replayed. A live operator must still check the actual endpoint pairing and outbox state. The offline result is evidence of the procedure and application behavior using a transport test double.

## Test results and boundaries

| Verification | Passed | Failed or errored | Skipped |
| --- | ---: | ---: | ---: |
| `python ../docs/Partner_API/M6_Demo_Dataset/verify_local.py` | 3 | 0 | 0 |
| Existing focused v1, multi-offering, deletion, synchronization and recovery suite | 119 | 0 | 0 |

Ruff on the local verifier and Git whitespace checks passed. The final package rehearsal used a network-disabled, read-only container, transient SQLite and in-memory RDF. The 119 existing tests ran in Windows CPython 3.11.9 with transient SQLite and all real Fuseki endpoints disabled. The equivalent focused command was:

```text
python manage.py test tests.test_m6a_marketplace_handoff tests.test_service_discovery_publication_serializer tests.test_service_discovery_search_serializer tests.test_m2_multi_offering_management tests.test_m3_lifecycle_deletion tests.test_m4_automatic_semantic_sync tests.test_catalogue_sync_service tests.test_catalogue_sync_recovery tests.test_catalogue_sync_concurrency tests.test_service_discovery_runtime_search
```

The first rehearsal exposed that the base M4 test harness did not enable the validation route. The verifier now enables it only within the local test class. No application setting or implementation was changed.

## Remaining gates and preservation

M6.4 needs a named Marketplace participant and actual client, plus authorization for the exact target and disposable writes. M6.5 needs the joint update/removal sequence with retained before/after discovery and revision evidence. The MDC operator and Marketplace evidence recorder also need to be assigned. M6.7 and the Production release are outside this task. The [Production readiness checklist](../Partner_API/MaaSAI_MDC_M6_Production_Readiness_Checklist.md) still governs hosting and Graph Store protection, database backup and migration verification, environment approval, outbox recovery ownership, cleanup and release authorization.

The only Git changes are the six package files, this report and a seven-line M6 status addition to the roadmap. Task 20D/20D.1 application, original contracts, Postman artifacts, M6-A runbook, and the M6.4/M6.5 report were preserved. No backend, frontend, migration, infrastructure or live database/Fuseki state was changed. GitHub and Vercel trigger checks confirmed the new branch could be published without a deployment. The permanent checkout started on main at `79a432aac1585111c0bc8f344014914b480621fa`. Existing worktrees, eight modified or untracked paths, ignored configuration, dependencies and both stashes were preserved.
