# Task 20E — MDC v2.0 controlled backend release preflight

**Decision for 6 December 2026, Europe/Helsinki — BLOCKED.** The accepted Task 20D.1 source passed isolated verification. Production continues to serve Stage B v1. The live graph matches the PostgreSQL outbox revision and lacks the v2 projection marker. A rollback exercise also reproduced a data compatibility failure when Stage B tried to rebuild the graph from an approved v2 record. Effective release settings, the Marketplace write policy, and the DIN/ISO release scope still need confirmation. Deployment, promotion, v2 activation, and production database or Fuseki writes were outside the authorized preflight.

## Baseline and release artifact

| Ref at preflight | Exact commit |
| --- | --- |
| GitHub `main` and permanent local `main` | `79a432aac1585111c0bc8f344014914b480621fa` |
| `phase4/task20d-integrated-acceptance` | `7c1222c7cbcedb323db3312c03007277fdebc710` |
| `phase4/task20d1-openapi-reconciliation` and proposed release source | `0035f4f142230477f8c0bff72354e846de5c92d9` |
| `phase4/task20e-controlled-backend-release` before reporting | `159cdc21f1c7a3715a7594210f83d2cd4766fe6a` |

Task 20D is three commits ahead of main. Task 20D.1 contains Task 20D and is six commits ahead of main, with zero commits behind. The preflight branch adds only the prompt to the accepted Task 20D.1 tree. The runtime fix in the main-to-candidate diff is the previously accepted v2 matching change. The remaining files are accepted tests, contract revision artifacts, and evidence. The linked worktree started clean. The fast-forward ancestry and permanent-checkout dry run passed. GitHub main and the permanent checkout were held at the starting revision in accordance with the operator's read-only scope. This publication adds one Markdown report on the Task 20E branch.

Authenticated GitHub inspection showed push and administration access, zero repository webhooks, zero workflow files and registered workflows, zero rules or branch protection for main and the Task 20E branch, and zero checks/statuses on the accepted head. Local hook inspection found no active deployment hook. Vercel inventory found no project Git link or origin connection for this repository on `mdc19`, and no deployment webhook or integration. The report-only push uses an ordinary branch fast-forward. The permanent checkout's three modified and five untracked files, unstaged and staged diff fingerprints, sampled ignored configuration and dependency directory, lockfile, and two stash heads were checked for preservation.

| Artifact | Verified SHA-256 |
| --- | --- |
| Task 20D.1 Git source tar, generated with `git archive --format=tar --prefix=mdc-v2-20d1/ 0035f4f142230477f8c0bff72354e846de5c92d9` | `8523a0e52371ac3007a7813e2a88ee2e9b8c8ec54b612cd8e377c573b3a7253a` |
| `03_OpenAPI_v2.0.1.yaml` | `0f109c8824d9827d88627787b587419b19a7486a72b329ab6afd95663326c9e3` |
| `MDC_v2_Marketplace_Developer_Package_20D1.zip` | `411dee9367b313055fdfd0638e2eccd6317b19f772f7116de43d16635830562f` |
| Original Marketplace ZIP | `a398386cbbb01677e93055c5a1725661d033d6ea91d9372a675a932c9384f4e4` |

Both ZIPs passed CRC verification. They contain the same 78 entry names and 77 byte-identical payloads. The corrected OpenAPI payload is the sole difference. The API contract is **2.0**, OpenAPI is **3.1.0**, and `info.version` is **2.0.0-design**. The revision is documented in the [Task 20D.1 report](20D1_OpenAPI_Contract_Reconciliation_Report.md) and [successor manifest](../contracts_v2/Marketplace/revisions/20D1/CONTRACT_REVISION_MANIFEST.md). The source tar identifies source bytes. A Vercel build artifact, its checksum, and its resolved production dependencies still need verification under separate release authorization.

## D1 and D2 — Fresh candidate verification

The candidate declares Python `>=3.12,<3.15` and uses `.python-version` 3.12. Fresh runs used Python 3.12.10 on Windows and Python 3.12.14 in Linux, Django 5.2.13, DRF 3.17.1 and RDFLib 7.6.0. The test lock was installed with the accepted database helper `dj-database-url` 3.1.2. The real-target runner used psycopg 3.3.6. The test lock and production inputs were unchanged. The production requirements leave some direct/transitive versions unresolved until build time.

| Dependency evidence | Verified SHA-256 |
| --- | --- |
| `backend/pyproject.toml` | `0eb514732eadfd615d605e8e3e0aeb3162e7feafbdef0aaa880c15fcc9daef3d` |
| `requirements/locked.txt` | `8195f47345a0a3aeb1c38ec8c4abaa563fce581eb11439cd82e818a1a010cbb` |
| `backend/requirements.txt` | `f0c5cc1dc20e0e5a9c93dae91eebcebec2e7da5936f51d380a7888c61820cf44` |
| `requirements/base.txt` | `8536ec0823538c4836fe95300ffb85844c4562c2dccd49262868755ad4619843` |

| Fresh command or check | Total | Passed | Failed | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: | ---: |
| `python manage.py test` with isolated SQLite and all legacy Fuseki endpoints disabled | 654 | 614 | 0 | 0 | 40 |
| Focused candidate suite below with task-owned PostgreSQL and Fuseki and pinned dependencies | 367 | 367 | 0 | 0 | 0 |
| `python manage.py test tests.test_service_discovery_fuseki_matching_alignment tests.test_service_discovery_fuseki_integration --verbosity 2` against the dedicated v1 graph | 9 | 9 | 0 | 0 | 0 |

The real-target runs cover 36 integration tests skipped by default in SQLite (14 Task 20B, 10 Task 20C, three Task 20D and nine curated v1). The four older live probes remained skipped with legacy endpoints explicitly disabled. These runs overlap and their totals should be read separately.

<details>
<summary>Exact focused test command</summary>

```text
python manage.py test tests.test_task20d1_openapi_contract tests.test_task20d_integrated_acceptance tests.test_task20c_v2_discovery tests.test_task20a_v2_foundation tests.test_service_discovery_search_serializer tests.test_service_discovery_search_normalizer tests.test_service_discovery_search_endpoint tests.test_service_discovery_search_response_contract tests.test_service_discovery_local_matcher tests.test_service_discovery_lenient tests.test_service_discovery_matching_alignment tests.test_service_discovery_runtime_search tests.test_service_discovery_sparql_query_builder tests.test_service_discovery_sparql_service tests.test_service_discovery_fuseki_service tests.test_service_discovery_local_search_response tests.test_public_api_contract tests.test_task16e_certifications tests.test_task16f_spline_correction tests.test_task20b_v2_lifecycle tests.test_provider_publication_api tests.test_provider_lifecycle_write_api tests.test_provider_detail_api tests.test_provider_persistence_models tests.test_service_discovery_db_repository tests.test_m1_lifecycle_pilot_readiness tests.test_m2_multi_offering_management tests.test_m3_lifecycle_deletion tests.test_m4_automatic_semantic_sync tests.test_catalogue_sync_service tests.test_catalogue_sync_concurrency tests.test_catalogue_sync_recovery tests.test_p32_vercel_concurrency_header tests.test_p33_fuseki_write_auth tests.test_service_discovery_rdf_generator tests.test_service_discovery_rdf_mappings
```

</details>

Other checks passed with the candidate source. Django `python manage.py check` found no issues and `python manage.py makemigrations --check --dry-run` reported no changes using isolated settings. No migration is indicated by the checked source or read-only production migration inventory. `python -m openapi_spec_validator ../docs/contracts_v2/Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml` returned OK (validator 0.7.2). The committed tests compare 145 schemas, validate 21 embedded examples and local references, and verify 83 approved source blobs. `python -m ruff check apps/search/service_discovery_matching_v2.py tests/test_task20d_integrated_acceptance.py tests/test_task20d1_openapi_contract.py`, `node --check scripts/task20d_postman_evidence.cjs` and `git diff --check 79a432aac..0035f4f14` passed.

The isolated suites cover default and explicit v1 parity, conflicting selectors returning 400, disabled v2 rejection before mutation across all 12 approved operations, and deliberate isolated v2 enablement. They cover v1 headers, caching, ETags, CORS and discovery parity, and v2 version-aware `Vary`, private/no-store responses and resource-specific preconditions. Task 20D's accepted historical results were 361/361 real-target focused tests, nine curated v1 tests and 608 passes with 40 skips on Windows. Task 20D.1 accepted the six successor-contract tests, the existing endpoint/contract test and the real trusted-boundary test. The counts above are new Task 20E runs. [Task 20D evidence](20D_MDC_v2_Integrated_Acceptance_Report.md) · [Task 20D.1 evidence](20D1_OpenAPI_Contract_Reconciliation_Report.md)

## Target and configuration

| Item | Fresh read-only evidence |
| --- | --- |
| Vercel scope | MDC team `mdc19`, backend project `maasai-mdc-v1`, ID `prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j` |
| Stable aliases | `maasai-mdc-v1.vercel.app` and `maasai-mdc-v1-mdc19.vercel.app` resolve in Vercel to Stage B `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` |
| Active and latest observed Production | Stage B `READY`, CLI source, no Git commit metadata returned. Its accepted release evidence identifies source `ff025fd7b0b9d411cabd7a08f78362767562f6ee` |
| Retained previous Production | R3 `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it`, `READY`, CLI source. Formal Vercel rollback-list eligibility was unverified, with a 403 on the read-only list and no authenticated local Vercel CLI fallback |
| Separate frontend project | `maasai-mdc-frontend`, latest observed `dpl_3ZRjFCKRRtgn9q4e76gd3XXbhja6`, outside the release target |

The Vercel inventory below records **project-level target metadata only**, obtained with decryption disabled. It cannot certify deployment-scoped values inherited by Stage B or a future candidate. The historical Stage B release documented disabled MDC bearer and actor requirements and enabled automatic synchronization for that artifact. The current public reads are consistent with that access model. They establish neither write-policy enforcement nor a future candidate's effective settings.

| Variable names | Inventory targets |
| --- | --- |
| `MDC_DEMO_API_ENABLED`, `MDC_PROVIDER_PUBLICATION_ENABLED`, `MDC_PROVIDER_VALIDATION_ENABLED`, `MDC_CATALOG_SYNC_ENABLED` | Preview and Production |
| `MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED`, `MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED`, `MDC_PROVIDER_CONCURRENCY_REQUIRED` | Preview and Production |
| `MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN`, `SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT` | Production |
| `DATABASE_URL`, `DJANGO_SETTINGS_MODULE`, `DJANGO_ALLOWED_HOSTS` | Preview and Production |
| `MDC_CATALOG_AUTO_SYNC_ENABLED` | Preview only |
| `MDC_API_V2_ENABLED`, `SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT`, `CORS_ALLOWED_ORIGINS`, `CORS_ALLOW_HEADERS`, `CORS_EXPOSE_HEADERS` | Absent from inspected project inventory |

Source defaults keep API v2, synchronization and automatic synchronization off. The candidate's Production settings default to enforcing lifecycle bearer authentication, actor attribution and concurrency, and to an empty CORS allowlist. Code defines the allowed version, precondition and actor header names and exposes `ETag` to an approved origin. The operator must confirm the actual Marketplace server-side caller and credential controls, which actors it may represent, provider ownership and cross-provider write rules, and the exact origin list. Isolated tests verify the trusted token and actor boundary, CORS, rejected-write non-mutation and concurrency controls. The trusted actor header does not implement tenant or provider ownership enforcement. A public provider GET and a strong ETag do not establish authorized writes, token custody or tenant isolation.

## D3 — Authoritative catalogue

Read-only Neon inspection targeted project `mute-cell-38148661`, branch `br-wild-haze-aej09lb1`, database `mdc_validation`, matching the documented Stage B pairing. PostgreSQL 18.7 returned `transaction_read_only=on` under a repeatable-read inspection. The provider migration inventory contains 0001 through 0004 and includes the catalogue synchronization lease migration. The outbox showed 99 events, zero unsettled, and latest creation `2026-11-30T14:55:37.692374Z`. The candidate computes the revision from the committed outbox count and latest UTC timestamp. The independently calculated SHA-256 and live Fuseki `catalogueRevision` both equal `3eb9c24a2d036652f73b76a6696551b4ed765b67b72447298376a00187aa79b1`.

A SPARQL SELECT at `https://fuseki.maasai-mdc.com/mdc_validation/sparql` returned HTTP 200 and one revision marker on 6 December at 19:50:11 UTC. Its optional `catalogueDiscoveryProjectionVersion` binding was absent. The candidate requires projection `2.0` for current authoritative v2 discovery. A current Stage B revision alone cannot satisfy that gate. An anonymous HEAD to `https://fuseki.maasai-mdc.com/mdc_validation/data?default` returned 401. This establishes the anonymous access boundary for that request. Effective deployment-scoped Graph Store endpoint and authorized write identity remain unverified.

Real writes ran only on a fresh PostgreSQL 16.16 instance and Fuseki 5.1.0 instance on private Docker network `mdc20e-private`, with no host ports, no shared volumes, transient storage and task-only credentials. The isolated datasets `mdc_task20b`, `mdc_task20c`, `mdc_task20d` and `mdc_task20c_v1` started empty. Anonymous Graph Store writes were refused and authenticated task-owned probes succeeded. Only the dedicated v1 parity dataset was seeded with the checked-in 681-triple fixture. Task suites used their dedicated datasets for registration, lifecycle mutations, authentication/transport failure, outbox recovery, stale revision refusal and authoritative read-back. The curated RDF fixture, RDFLib, and legacy fallback played no role in the production evidence. The two test containers, test network and three temporary credential files were removed after verification. The original Fuseki, validation Fuseki, route filter and named tunnel containers were still running.

Verified examples from the real-target run:

| Isolated scenario | Fresh authoritative evidence |
| --- | --- |
| Task 20D continuous lifecycle | Registration with two offerings `ac24e9603321ddfd9a9e6d540b0c590242df9484e0d92ba27ec3d93fe5ea5183`. Offering deletion `1ed23864725b64e2a4beaa06a0ca55f801a89f3e2bfc16f9ec5ac2bb868b014d`. Provider deletion and empty eligible result `84d798cd850ee08e76f348fe4a6832126e690f34193500972123fb3ec84f909b`. |
| Task 20D transport outage | Revision `55abe19dfb1acc51f6dbcf6f309780769a4c8296ebec9810dfb807569bdb53ab` became unavailable as current until recovery to `c4d6228ce92f8e89952165122ebe11a4f67ed7e8b93017a35b236315d9e8bccb`. |
| Task 20C immediate discovery and parity | Each of 16 fixtures registered with 201 and immediately returned its approved discovery response with 200. The last paired request used revision `556c3f2019301114ddd44a2f483980e001ad73240d7122e36c616196752bb6e4`. The separate canonical/RDFLib/Fuseki parity scenario finished at `b3c24123dacdf0f9ff9d64aac805820d34b30e4ab4150411b993a3cff8b1bf72`. |
| Task 20B real write failure | Registration, provider PATCH, offering creation, offering PATCH, offering DELETE and provider deletion ran through controlled failure and recovery. The provider PATCH returned 503 pending and recovered once to `8f54a66774dedbb14233acc5e8844a7f578b2d6732995af133c68e8e8d185af9`. Competing PostgreSQL PATCH/PATCH and PATCH/DELETE each committed exactly one write. |

## D8 — Stable read-only smoke evidence

All API paths below use `https://maasai-mdc-v1.vercel.app`. Times are UTC on 6 December 2026. A dash means no requester-supplied ID or no negotiated API body. The two POST endpoints perform validation and discovery only.

| UTC | Request and selector | HTTP | Response and correlation |
| --- | --- | ---: | --- |
| 19:53:53 | GET `/api/health`, omitted | 200 | v1.0, status `ok`, ID — |
| 19:50:02 | GET `/api/catalog/filters`, omitted | 200 | v1.0, eight certifications, ID — |
| 19:50:04 | GET `/api/catalog/filters`, header `1.0` | 200 | v1.0, eight certifications, identical bytes to omitted, ID — |
| 19:50:04 | GET `/api/catalog/filters`, header `2.0` | 200 | v1.0, identical legacy body. Stage B does not fail closed here, ID — |
| 19:50:05 | POST `/api/provider-publication/validation`, body `1.0` | 200 | v1.0, approved safe example `valid=true`, ID — |
| 19:50:05 | POST `/api/provider-publication/validation`, header and body `2.0` | 400 | v1.0 error `unsupported_contract_version`, ID — |
| 19:50:05 | POST `/api/service-discovery/search`, omitted, strict Module 4 | 200 | v1.0, three results, `task20e_v1_dd5aefb178a2` |
| 19:50:07 | POST `/api/service-discovery/search`, header `1.0`, same strict request | 200 | v1.0, three results, identical bytes to omitted, `task20e_v1_dd5aefb178a2` |
| 19:50:09 | POST `/api/service-discovery/search`, header and body `2.0` | 400 | v1.0 error `unsupported_contract_version`, sent ID `task20e_v2_9b84d9c0a793` |
| 19:53:53 | GET `/api/providers/{provider_id}`, omitted, anonymous public detail | 200 | v1.0, active, strong ETag, ID — |
| 19:50:10–11 | OPTIONS on the same detail, localhost:3000, hosted frontend and an outside sentinel origin | 200 | No allow-origin or allow-headers returned in tested preflights, ID — |

Response SHA-256 for the three identical filters calls was `8135f72d3eb8d55fd58aa182afd5f427b5e524f8b495b970dcf4cad193f322c6`. The two v1 search results shared `35003b281d84e55d368ca320303c64f8260ec73d5870cce83c30d7e5ed7e238b`. Legacy responses had `Vary: Accept, Cookie, origin` and `Cache-Control: public, max-age=0, must-revalidate`. The tested origin received no ETag exposure header. Current Stage B healthy responses and coverage of failure paths in isolation cannot establish candidate production timeouts or the intended Marketplace CORS policy. The candidate defaults its individual Fuseki query requests to a 10-second timeout.

If a candidate is separately approved and staged with v2 still disabled, repeat these read-only smokes against that exact artifact, expecting the candidate to reject explicit v2 filters as well as validation and search. After separate alias promotion approval repeat on both aliases and compare v1 counts, strong ETag shape and cache behavior. If v2 activation is separately approved after the remaining technical gates pass, use the same read-only filter, validation and discovery paths with explicit 2.0 and verify the accepted response schemas, request correlation and authoritative revision. Repeat omitted and explicit v1 in the same window. Real write smokes stay isolated unless separately and exactly approved.

## D7 — Rollback and data safety

An offline rehearsal used the exact accepted Stage B source and a canonical record normalized by Task 20D.1 from the approved spur-gear fixture. Task 20D.1 generated 185 RDF triples. Stage B's rebuild failed with `Unsupported capability field identifier: number_of_teeth`. The rehearsal used no network. Coexistence with all v2-written canonical records is therefore disproven for the old rebuild path.

1. Before release, pin Stage B `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` as the immediate return target, retain R3 as historical fallback, and confirm eligibility and authority for instant rollback or explicit restoration of both aliases. Capture the effective release settings, outbox and graph revision and the change window owner.
2. On loss of availability, authorization, authoritative revision, or v1 parity, use the separately approved write barrier to stop new v2 writes before any alias or configuration change. Inventory committed or pending v2 records and confirm the authoritative revision. Any v2 records with potential incompatibilities, including pending records, require an approved compatible forward recovery path. Preserve the canonical records, publication evidence and live graph.
3. Once evidence proves compatibility and the rollback owner authorizes it, use the approved Vercel Production rollback operation for the exact Stage B deployment (or the approved alias-restore operation for both stable aliases if formal rollback is unavailable). The Vercel rollback request is scoped to team `mdc19`, project `prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j` and deployment `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh`. If the authorized plan uses explicit alias restoration, assign each of the two stable hostnames in the target table to that same deployment and confirm both assignments before reopening writes. Revert only future release-scoped configuration changes recorded in the change plan. In particular keep v2 unavailable, restore the approved lifecycle and synchronization configuration, and verify that the intended targets are unchanged.
4. Use read-only checks to confirm both alias mappings, health, eight filters, strict Module 4, accepted v1 ETags and anonymous boundary behavior, zero unexpected unsettled events and the PostgreSQL-derived revision matching the live graph. Maintain the write barrier until the authorized owner verifies recovery. The recovery plan requires neither snapshot restore nor deletion, replay or graph replacement.

## Release gate matrix

PASS identifies a verified requirement in its stated environment. FAIL identifies a demonstrated incompatibility or missing mandatory prerequisite. UNKNOWN indicates an unresolved evidence gap. NOT APPLICABLE identifies an operation outside this phase.

| Gate | Requirement | Result | Evidence |
| --- | --- | --- | --- |
| D1 | Exact accepted source, package, dependency inputs and supported runtime | PASS | Source ancestry and archive hash, package CRC and hashes, supported pinned test runs |
| D1 | Backend tests, OpenAPI/schema/examples, lint and whitespace | PASS | Fresh command results and test counts above |
| D1 | Migration dry run | PASS | No detectable model migration, production migration history checked read-only |
| D1 | Exact Vercel build artifact and resolved production dependency manifest | UNKNOWN | No authorized candidate build or artifact checksum |
| D2 | Default/explicit v1, conflict 400, approved compatibility | PASS | Isolated suites and stable v1 smokes |
| D2 | Explicit isolated v2 on/off, all 12 gated, no v1 write fallback | PASS | Task 20A/20D contract and lifecycle tests |
| D2 | Corrected documentation boundary and stable candidate version behavior | UNKNOWN | Successor verified. No stable candidate exists to smoke |
| D3 | Intended Production PostgreSQL/Fuseki pair and committed v1 revision | PASS | Read-only Neon/SPARQL results and revision match |
| D3 | Production projection 2.0 | FAIL | Live marker absent |
| D3 | Effective Production candidate sync flags, Graph Store binding and credential scope | UNKNOWN | Deployment-scoped settings unverified. Anonymous HEAD 401 only |
| D3 | Publication receipt, stale graph refusal, failure and outbox recovery | PASS | Real task-owned PostgreSQL and Fuseki tests |
| D4 | Trusted service/actor/ETag controls in candidate | PASS | Real isolated checks including rejected-write non-mutation |
| D4 | Effective Production write authentication, actor enforcement and token custody | UNKNOWN | Public reads verified. No written attestation or approved Production write probe |
| D4 | Marketplace caller, ownership and cross-provider write policy | FAIL | No exact approved policy or owner. Existing integration trust is service-wide |
| D5 | v2 noncomparable evidence fails closed | PASS | Accepted matching specifications and isolated tests |
| D5 | Qualified DIN/ISO applicability decision or approved restricted scope | FAIL | Provisional positive-integer rule only. No confirmed class domain, edition, equivalence or scope decision found |
| D6 | Candidate ETags, aggregate/revision behavior, version-aware caching, CORS and failure behavior | PASS | Isolated accepted suites and fresh repetition |
| D6 | Stable v1 health and public strong ETag | PASS | Live safe responses above |
| D6 | Candidate effective Production CORS, cache and under-failure timing | UNKNOWN | Stage B preflights lacked allow/ETag exposure and version-aware cache semantics. No approved intended origin or live candidate |
| D7 | Active and retained deployment IDs, documented recovery criteria | PASS | Verified Vercel alias bindings, retained Stage B/R3 and procedure above |
| D7 | Formal Vercel rollback eligibility | UNKNOWN | Rollback metadata 403. No authenticated CLI fallback |
| D7 | Safe application rollback after v2 canonical writes | FAIL | Offline Stage B RDF rebuild rejected an approved v2 field |
| D8 | Stable v1 read-only smoke | PASS | Health, default/explicit filters and search, validation and detail |
| D8 | Current stable fail-closed read-only v2 smoke | FAIL | Legacy validation/search rejected v2. Header-only v2 filters returned v1 |
| D8 | Stable successful v2 read-only smoke | UNKNOWN | Candidate and v2 activation await separate approval and preconditions |
| D8 | Production lifecycle/write smoke during this preflight | NOT APPLICABLE | All real writes used isolation |

## Required release decisions

The release owner should close the failed and unknown technical gates before authorizing alias promotion or activation. The eventual authorization must name these items explicitly.

1. **Target.** Confirm Production on `mdc19` project `prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j` and identify both stable aliases as the promotion targets.
2. **Artifact.** Confirm source `0035f4f142230477f8c0bff72354e846de5c92d9`, then confirm the future immutable build artifact, dependency manifest and build checksum before their use.
3. **Allowed action.** Distinguish candidate staging with v2 off, stable alias promotion, and v2 activation. Each requires explicit authority and evidence for the preceding step.
4. **Activation.** Confirm whether `MDC_API_V2_ENABLED` may be enabled after the technical gates close. The flag makes all 12 approved operations negotiable, including writes.
5. **Security.** Approve the exact authorized Marketplace service caller, credential custody, required lifecycle authentication and actor attribution, ownership and cross-provider write policy, ETag enforcement, and intended CORS origins.
6. **Authoritative pairing.** Confirm the exact approved PostgreSQL/Fuseki targets and effective sync, auto-sync and credential configuration. Agree on a separately scoped projection preparation and verification plan that preserves the Stage B service while v2 is disabled.
7. **Migration and writes.** Confirm the allowed scope explicitly. The default is no production migration, provider mutation, sync command or RDF write. Preparing a v2 projection would require separately authorized work on an exact target.
8. **Manufacturing scope.** Get qualified confirmation of DIN/ISO domains and editions or document the narrow approved fail-closed scope.
9. **Recovery.** Name the freeze and rollback owner, the authorized alias-restore/rollback target, and a tested compatibility or forward-recovery strategy before accepting v2 writes.

**BLOCKED**
