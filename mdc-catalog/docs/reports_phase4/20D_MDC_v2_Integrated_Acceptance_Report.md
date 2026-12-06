# Task 20D integrated acceptance and release readiness

Baseline `79a432aac1585111c0bc8f344014914b480621fa`. All testing and edits use the isolated `phase4/task20d-integrated-acceptance` worktree. The accepted architecture uses Django/DRF contract selection, PostgreSQL canonical lifecycle records and outbox, RDFLib serialization, revision-checked Fuseki retrieval and the shared matcher.

## Initial traceability matrix

| Approved IDs and handoff area | Accepted implementation and proposed verification | Expected evidence |
| --- | --- | --- |
| V01–V02, F01–F03, D, G | Contract negotiation, versioned registry, Task 20A and 20B checks, new OpenAPI route/component audit | Omitted/explicit versions, invalid negotiation, isolated default-off and enabled behavior, filters, schemas, scoped ETag and CORS |
| P01–P07, A, F | Publication validator, normalized repository, 20A and 20B fixtures, 20C P02, new multiple-offering API journey | Validation has no canonical side effect, 16 complete immediate results, valid multi-offering persist/publish, identity and vocabulary rejection, preserved legacy evidence |
| L01–L10, B, C | ETag-protected lifecycle repository, 20B tests plus new continuous multi-offering lifecycle | Exact PostgreSQL/graph/revision/search checkpoints, business and evidence read-back, rejected writes, absence after permanent deletion |
| L11–L12, E | Sync lease/outbox, full 20B real recovery, new populated and empty public fail-closed/recovery case | 503 pending after commit, stale search refusal, recovery without replay, noncommitted rollback |
| S01–S12, D | Task 20C cases plus v2 Option B body checks throughout the new integrated workflow | Same-offering AND, actual bounds and classifications, no unsupported or private evidence, deterministic IDs, strict eligibility |
| R01–R04, D, E | Canonical/RDFLib/Fuseki parity, v1 curated graph, Task 20C race guards and continuous 20D snapshots | Cross-engine equivalence, authoritative before/after, legacy and cross-version parity |
| A01–A02, F | Trusted service/actor boundary, identity ownership constraints and CORS middleware | Correct auth and status restrictions, non-mutating denied requests, custom headers and ETag exposed |
| A03, G | Immutable Marketplace package, OpenAPI/JSON schemas and approved collection replay in the dedicated HTTP environment | Fixture/schema agreement, actual expected statuses and candidate identities, collection discrepancies recorded |

## Executive decision

**PARTIALLY ACCEPTED.** The integrated backend, data parity, failure recovery, v1 compatibility and approved Postman replay passed. The API documentation consistency gate remains open. The immutable OpenAPI document lists HTTP 409 for read-only validation, while the written API specification and accepted runtime reserve identity conflicts for writes. The task branch is suitable for technical review. A release decision requires disposition of that documentation discrepancy.

- Documentation reconciliation `8a77314c90439bc82a638a6a00ff5d542c114940` updates Task 20C totals and counts the committed P02 test once.
- Implementation `c384c70f2c44f6e606e3e43c6e40e10c2ec96dcc` contains four tests in `backend/tests/test_task20d_integrated_acceptance.py`, three of them real-target integration tests, the isolated Postman replay driver and a scoped v2 Option B correction.

The review used the accepted 20A/20B/20C reports, architecture, v1 contract and pilot assumptions, v2 acceptance traceability, internal matching specification, API prose specification, JSON Schema and OpenAPI. All 83 approved Git blob hashes still match. The Marketplace archive had 78 entries, passed ZIP CRC verification and matched SHA-256 `a398386cbbb01677e93055c5a1725661d033d6ea91d9372a675a932c9384f4e4`. Its 67 repository-pinned examples matched the committed bytes. Existing v1 Postman collections were statically inspected (27 M5, 35 M5A, and 30 M6 requests, including variable-templated request bodies and intentional unavailable-route probes). The approved v2 package was replayed over HTTP. The historical v1 Postman collections were not replayed; v1 runtime verification used the Windows regression suite, nine live curated tests, and exact comparison of omitted versus explicit v1 from the integrated trusted-boundary test.

## Final acceptance traceability

| Approved IDs | Tests and actual result | Gate |
| --- | --- | --- |
| V01?V02 | Task 20A version/cache tests and 20B cross-version ETags passed. The integrated trusted-boundary case compared full omitted/explicit v1 bodies, verified the disabled v2 gate and checked public v2 with no lifecycle token. | Pass |
| F01?F03 | Task 20A registry, exact filters and schema regression passed. Postman filters returned 200 using the approved vocabulary. | Pass |
| P01?P07 | Task 20A validation and non-mutation, 20B publication/legacy persistence, 20C immediate P02 and 20D two-offering publication all passed. In the new security test, validation returned 200 again after registration, duplicate registration returned 409, and both left publication and outbox counts unchanged. | Runtime pass |
| L01?L06 | Task 20B native lifecycle, patch merge, compatibility and validation tests passed; Postman exercised provider, list and offering GET. The 20D continuous scenario verified name, certification, business, field update/add/remove and immutable evidence at each canonical graph checkpoint. | Pass |
| L07?L10 | Task 20B concurrency permitted one writer in competing PATCH/PATCH and PATCH/DELETE cases. New tests verified 428 and 412, addition, deactivation/reactivation, suspension/restoration and permanent deletion, including graph removal and history redaction. | Pass |
| L11?L12 | All 20B real pending and recovery scenarios and precommit rollback passed. The 20D transport interruption produced a committed 503 receipt and blocked both populated and empty searches until command-based recovery. A second command did not retry or create records. | Pass |
| S01?S06 | Task 20C exact/range/precision/quality/zero-hole cases passed. The new bracket journey round-tripped exact zero and actual geometry bounds, and a required deleted axis excluded the offering. | Pass |
| S07?S12 | Task 20C directional material alternatives, process/certification AND, eligibility, stale detection, Option B and legacy evidence passed. The 20D test rejected cross-offering pooling, checked ordered schema-valid full responses, and compared actual business fields and omissions. | Pass |
| R01?R04 | Direct canonical evaluation, RDFLib, remote Fuseki and the public API agreed. Both Task 20C revision races passed, nine live curated v1 cases passed, and v1 matched accepted data published using v2. | Pass |
| A01?A02 | Task 20D trusted lifecycle 401, missing actor 400, unauthenticated status change 403, foreign offering prefix 400, and CORS allowed header/ETag exposure checks passed. The accepted service token authenticates a trusted integration, with the supplied actor used for attribution. No per-tenant authorization mechanism was introduced or claimed. | Pass for existing boundary |
| A03 | The original immutable collection ran 64 HTTP requests; all 144 assertions passed. The replay driver also compared 16 full consumer responses independently of Postman assertions. | Pass |
| API contract documentation | OpenAPI 3.1 structure passed the external validator, 145 schema components matched the JSON bundle, and 21 embedded examples validated. The advertised validation 409 does not match the endpoint's accepted semantics. | Open |

## Integrated scenario results

The application correction was reproduced by the first real multi-offering run. The same canonical material row omitted optional `available_grades`, while RDF reconstruction created an empty list. This made full v2 Option B bodies differ even though eligibility agreed. The shared v2 projection now omits empty optional grade lists consistently, covering both omitted and explicitly empty input with the new integrated test. Actual nonempty grade declarations still appear. Lifecycle management reads, stored evidence, v1 projection, ontology and migrations were untouched. An earlier graph assertion also exposed an encoding assumption in the test harness: parsing the raw Turtle bytes preserved the UTF-8 unit correctly. No application change was needed for Turtle encoding.

The continuous journey `test_multi_offering_publication_edit_and_permanent_lifecycle` used synthetic bracket offerings `task20d_geometry_a`, `_b` and `_c`. Every checkpoint compared PostgreSQL's entire current RDF projection with the Fuseki graph, excluding only catalogue state metadata, then compared the exact Option B body over the three evaluation paths and public API.

| Operation | Expected and observed |
| --- | --- |
| Validate and register two offerings | Validation 200 without mutation, registration 201 with both IDs persisted. Classification returned both in deterministic order. The exact zero-hole request was empty before the declaration existed. |
| Ask for titanium and fine surface finish | Zero results. Each criterion could be found in the provider's portfolio, but no one offering satisfied both. |
| Update provider and both offerings | Provider certification and name changed in discovery. Adding holes and changing length and business data made only `_a` match the full technical request. A sibling update kept both classification results. Unchanged flange provenance was byte-for-byte equal in canonical JSON. Only approved business fields appeared in discovery. |
| Add `_c` and remove an axis from `_a` | Add returned 201; classification returned all three. Clearing width left the other geometry and changed the technical request to zero results. |
| Deactivate, reactivate, suspend and restore | Deactivation excluded `_a`; reactivation restored classification only, with the removed width still absent. Suspension removed every offering from eligibility; restoration returned the remaining active capabilities. |
| Delete one offering, then the provider | Both deletes returned 200 with no remaining public entity or stale graph evidence. Siblings remained until provider deletion. The provider delete removed canonical rows and redacted the private note from retained publication history. |

`test_committed_transport_failure_refuses_populated_and_empty_search_until_recovery` used an unavailable port on the private Fuseki host. The canonical edit committed, the prior graph remained unchanged and the approved pending body returned HTTP 503 with the provider ID. Valid restored endpoint settings still returned 503 for both a formerly populated and a genuinely empty query until the existing outbox command ran. Recovery advanced the revision and the event attempt count from one to two, with no additional publication record. A subsequent command did not retry it. Task 20B independently exercised wrong Graph Store credentials, registration, provider and offering PATCH, adding an offering, both deletions, concurrent updates and precommit rollback against its separate owned graph.

`test_trusted_boundary_cors_contract_switch_and_rejected_writes_are_non_mutating` verified actor and service token checks, protected provider status, CORS preflight and ETag visibility, duplicate and foreign identities, stale and missing validators, and malformed PATCH. Canonical mutation counts, authoritative revision and the RDF graph stayed unchanged on rejection. The omitted-version and explicit v1 result bodies were equal with v2 enabled and with the v2 gate explicitly disabled. Every full Windows run asserted that v2 is off in fresh configuration.

### Authoritative revision evidence

```text
20D before-outage: aaa267816054d3cd77d972d2a537a7b6b075b091b4879a15c50e6ec6ad0eaf15; ['example_spur_gear_manufacturing']
20D after-recovery: 5c3dad86f24a50d7ac27b14594610d11f5d8a56c124ce349061f86b7ae3ad9af; ['example_spur_gear_manufacturing']
20D register-two: e564780c05ab917d0cd9d9ce8e9481cc0c520ce0be56982f7b48658d2d843b9f; ['task20d_geometry_a', 'task20d_geometry_b']
20D provider-edit: 9962182c8b66e73ab073ccc814567e79b4e292207180313e34fee61b9c304d8d; ['task20d_geometry_a', 'task20d_geometry_b']
20D first-offering-edit: 55102dac5483315889d1d6090f5f05c6aaca942ec8e79fdc4962de1e7d08ff1e; ['task20d_geometry_a']
20D second-offering-edit: 84656ba986eb90b1b395777b4cfe0b6d525ae21f934ad4be5a9460191a029282; ['task20d_geometry_a', 'task20d_geometry_b']
20D add-offering: 17d808be355e95a1fbe782e143baf17c040b10bf76f7aa1b728a6b915f67f8e8; ['task20d_geometry_a', 'task20d_geometry_b', 'task20d_geometry_c']
20D remove-width: 5467f9f7957dfd7decb0485d08ecafb2f408043f1247ccfa7c3603ac4b8e0e5a; ['task20d_geometry_a', 'task20d_geometry_b', 'task20d_geometry_c']
20D deactivate: aa93429434ffd31e3b88565d50c6aa5b4584f722c2106d734d848450af1500c9; ['task20d_geometry_b', 'task20d_geometry_c']
20D reactivate: f52de36ab87c921d244fade234571c18cefd2c286936b6e98161cd2f159c0ed8; ['task20d_geometry_a', 'task20d_geometry_b', 'task20d_geometry_c']
20D suspend: a0ec08d1a0353d17427dbb07089693662abca80a0bf0b262bbe508802cb365c5; []
20D restore: 5de53ff81a85a71a8363cfe651f3ae4c6e84e92ace41b0a1ec43d0363dad97a6; ['task20d_geometry_a', 'task20d_geometry_b', 'task20d_geometry_c']
20D delete-offering: 55e0df7070c281e3e0402ed53425f4d8f13ff9457d9d752c871ffe5e1b8be4a8; ['task20d_geometry_a', 'task20d_geometry_c']
20D delete-provider: 7963350b53f9a04efe2d9d5b20ffeaeca7a5185a2b07994b75aaf83d35aaafc8; []
P02 201 -> 200 example_bevel_gear a2933d454a43b08c57fc4a06babce4a5826c2af58e0abb62bac2bd6f39532d4b
P02 201 -> 200 example_block bacd909161a299fdda79ae66c27f2fe792cdbd14413284c7d5dc3b28adec1bf7
P02 201 -> 200 example_bracket 58b9af72fc75da6b33b9a54fde0ba7d678bd0619be206d1ea852eae8b8d3df75
P02 201 -> 200 example_bushing fbb96cbf2c2db2ef995f42e8e1a8f6190bbb00be1405330ad72868e1bd19a7d3
P02 201 -> 200 example_collar 417a28133b6a0da2f666b404cf24a1492c2779c14a6aebc8c4fc0ce260c0bbf9
P02 201 -> 200 example_crown_gear ad38e4ff02a128ec9f5994f3e0cc90cdbae1ad00a0572335654bce24f31ac691
P02 201 -> 200 example_helical_gear c23a34c7de66c4fcb8f09e3d7349d32b439a458584731c22bd05d28d8c2dc022
P02 201 -> 200 example_hollow_shaft 007edd63a4d26999674125666a24949349e0e33a9a978f9367f9d897e90541c8
P02 201 -> 200 example_plain_shaft 13b539bf87c0630eacd7cc2abc2218a17c529b910520cab26ea2ad3d442da8a4
P02 201 -> 200 example_plate cec562e87c27245ddeed299012b77ee31c4a029dfb0977f3be989aba37d0cd16
P02 201 -> 200 example_roller 825a302f972b5460c4dd35da683eed402a473274ba4e164697ff0ce63079ad3f
P02 201 -> 200 example_splined_shaft 22017cdcb6184b49c65e302838479ac704fcc2f9af2e707ef261f3c473ea5363
P02 201 -> 200 example_spur_gear 9c3330bc0f311d917a06246667426b9dfa2932ba0e4de98023f5d3f02d5efd9d
P02 201 -> 200 example_stepped_shaft ad39a7366a7be3472081f4109a0dedf0cd8b8b37a53851da27d5b7079f1738ee
P02 201 -> 200 example_worm_gear 6f2ebfb65f8dbbe099a0231660ff0a7449580d96f5f38d776871ffc30ff01051
P02 201 -> 200 example_worm_shaft da26df029bd700d1e8ee7638ad607f76fada882a35df68c7de5db4fd24ad9925
```

## Postman and documentation

The replay used Newman 6.2.1 and the unchanged collection/environment from the checksum-verified Marketplace archive. The driver changed only runtime variables to route to the private Django development server. It ran the lifecycle folder before the bulk registrations because both own the approved spur-gear identity. The driver enabled writes only in the two mutation folders. The original bundle's invalid default host and disabled mutation setting were verified. The runner, PostgreSQL and Fuseki were reachable only inside the private Docker network.

| Collection folder | Requests | Passing collection assertions | Actual outcome |
| --- | ---: | ---: | --- |
| Lifecycle sequence | 15 | 30 | All documented success statuses, resource reads, ETag refresh, availability and deletion completed. |
| Filters and validations | 17 | 34 | Filters and all 16 validation requests returned 200. |
| Registrations | 16 | 32 | All returned 201. |
| Consumer searches | 16 | 48 | All returned 200 and each returned exactly the corresponding `example_<part_type>_manufacturing` offering. The driver also deep-compared all 16 complete approved response bodies. |

The Postman PostgreSQL database ended with 16 providers, 16 offerings and 42 successful outbox events with no non-successful events. The final authoritative revision was `4faa145be6425591afd2a422ddc1931bed324ad15c6ebcc7863d2e2f84856878`.

The approved OpenAPI path `POST /api/provider-publication/validation` advertises 409 `Identifier conflict`. The prose specification says the validator does not guarantee identity availability and the accepted implementation intentionally does not query the catalogue to do so. The real-target test submitted the already-registered publication to validation and got 200 `valid:true`, then resubmitted it to registration and got 409 `provider_already_exists`. The OpenAPI artifact and accepted server behavior stay intact. The approved document also does not enumerate every environment-specific trusted auth failure; the actual 401 and 403 cases are verified separately. Full API-documentation consistency requires an approved clarification of the validation status.

## Commands, environment and quality gates

The worktree and bind mounts were isolated. PostgreSQL 16.16 and Fuseki 5.1.0 owned only temporary storage on the internal `mdc20d-private` network. All containers used no published host ports or shared volumes. PostgreSQL initially had no public tables. Before fixture writes, query counts were zero and a new anonymous Graph Store PUT got HTTP 401 on all five task-owned datasets. Authenticated Graph Store reads succeeded and only the curated v1 dataset was seeded with the pinned 681-triple Turtle. Task 20B, 20C, 20D and the private Postman replay each had separate graphs. Django's real-target test database was separate from the Postman base database.

```text
python manage.py test tests.test_task20d_integrated_acceptance tests.test_task20c_v2_discovery tests.test_task20a_v2_foundation tests.test_service_discovery_search_serializer tests.test_service_discovery_search_normalizer tests.test_service_discovery_search_endpoint tests.test_service_discovery_search_response_contract tests.test_service_discovery_local_matcher tests.test_service_discovery_lenient tests.test_service_discovery_matching_alignment tests.test_service_discovery_runtime_search tests.test_service_discovery_sparql_query_builder tests.test_service_discovery_sparql_service tests.test_service_discovery_fuseki_service tests.test_service_discovery_local_search_response tests.test_public_api_contract tests.test_task16e_certifications tests.test_task16f_spline_correction tests.test_task20b_v2_lifecycle tests.test_provider_publication_api tests.test_provider_lifecycle_write_api tests.test_provider_detail_api tests.test_provider_persistence_models tests.test_service_discovery_db_repository tests.test_m1_lifecycle_pilot_readiness tests.test_m2_multi_offering_management tests.test_m3_lifecycle_deletion tests.test_m4_automatic_semantic_sync tests.test_catalogue_sync_service tests.test_catalogue_sync_concurrency tests.test_catalogue_sync_recovery tests.test_p32_vercel_concurrency_header tests.test_p33_fuseki_write_auth tests.test_service_discovery_rdf_generator tests.test_service_discovery_rdf_mappings
MDC_TEST20B_REAL=1 MDC_TEST20C_REAL=1 MDC_TEST20D_REAL=1 were set for that command.
RUN_SERVICE_DISCOVERY_FUSEKI_TESTS=1 python manage.py test tests.test_service_discovery_fuseki_matching_alignment tests.test_service_discovery_fuseki_integration --verbosity 2
Windows baseline and final: execute_from_command_line(["manage.py", "test", "tests"])
python manage.py check
python manage.py makemigrations --check --dry-run
python -m ruff check apps/search/service_discovery_matching_v2.py tests/test_task20d_integrated_acceptance.py
node --check scripts/task20d_postman_evidence.cjs
python -m openapi_spec_validator ../docs/contracts_v2/Marketplace/03_OpenAPI_v2.0.yaml
node scripts/task20d_postman_evidence.cjs <verified archive artifacts dir> <Marketplace dir> <temporary Newman module>
git diff --cached --check
```

| Django run | Total | Passed | Failed | Errored | Skipped |
| --- | ---: | ---: | ---: | ---: | ---: |
| Accepted baseline, Windows CPython 3.11.9 | 644 | 607 | 0 | 0 | 37 |
| Final PostgreSQL/Fuseki focused suite with new integration and Task 20A?20C plus v1 regressions | 361 | 361 | 0 | 0 | 0 |
| Separate live v1 parity | 9 | 9 | 0 | 0 | 0 |
| Final full Windows suite | 648 | 608 | 0 | 0 | 40 |

Of the final full-suite skips, 36 passed separately on the real targets (14 Task 20B, 10 Task 20C, three Task 20D and nine curated v1). The four older live legacy probes remained skipped with legacy endpoints explicitly disabled. Django reported no issues and no migration changes. Ruff, Node syntax, Git whitespace and external OpenAPI validation passed. The Windows suite used the prior verified temporary virtual environment and transient SQLite. It explicitly blanked all external endpoints and asserted that automatic synchronization, synchronization and v2 were off before startup.

## Preservation and release boundary

The permanent checkout started on the accepted main with eight modified or untracked paths, two existing stashes, its ignored application configuration and frontend dependencies. All pre-existing worktrees were inventoried. Task 20D did not switch or synchronize the permanent checkout. Only the new task branch was prepared for publication. The task-owned resources were removed after verification. Existing industrial and validation Fuseki, the route filter and named tunnel remained running.

Authenticated GitHub verified administrator and push permissions, no repository hook, Actions workflow or rules on the new branch, and no active local hook or tracked CI workflow. Vercel returned no Git-linked project, origin connection, project webhook or installation for this repository. Pre-push both stable backend aliases and the latest backend deployment pointed to `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh`; the latest frontend deployment was `dpl_3ZRjFCKRRtgn9q4e76gd3XXbhja6`. No shared data, deployment, ontology, settings, dependency lockfiles or frontend changes were made. DIN/ISO engineering verification and hosted release remain outside this acceptance. No Task 20E or 20F work was started.
