# Task 20E.1 — MDC v2.0 release blocker remediation

**Decision for 6 December 2026, Europe/Helsinki — PARTIAL. Task 20E Production release remains BLOCKED.** The Stage B incompatibility was reproduced offline. All six lifecycle mutations crossed the read-only rollback guard, recovered through the original outbox and publication IDs, and returned a no-op on a second recovery. The approved projection correction stopped at its prerequisite because the builder currently omits two approved Option B fields when public API v2 is off. Adding a v2 marker to that graph would certify incomplete evidence. The authorization, DIN/ISO, effective configuration and release-artifact decisions remain open.

## Baseline and scope

| Reference | Commit |
| --- | --- |
| Authorized starting point, Task 20E preflight report | `0bbe24ebd3feb495c7c09565a6092b162963975e` |
| Fetched Task 20E.1 branch, a prompt-only descendant of the starting point | `93328b38d02e72ab12f04be9c4b5d248614bbdc7` |
| Accepted Task 20D.1 implementation and contract | `0035f4f142230477f8c0bff72354e846de5c92d9` |
| Task 20D | `7c1222c7cbcedb323db3312c03007277fdebc710` |
| GitHub and permanent local main | `79a432aac1585111c0bc8f344014914b480621fa` |
| Historical Stage B source, offline rehearsal only | `ff025fd7b0b9d411cabd7a08f78362767562f6ee` |

Work was performed on `phase4/task20e1-release-blocker-remediation` in a separate linked worktree. This task left API v2.0 contracts, negotiation, matching, Option B, vocabulary, graph replacement and revision algorithms, lifecycle and the frontend as accepted. No staging, deployment, promotion, rollback, v2 activation in a shared environment, data conversion, production or shared writes, settings changes, migrations, tag or main consolidation were performed. The permanent checkout fingerprint covered all eight locally modified or untracked paths, the diff and index, selected ignored configuration, lockfile and dependency directory. Both stash heads were preserved (`9f0e35c84925c118052f0fed4d87896b1febad3d`, `e20b85626a005e9ba6877e44fad56d6651e3eda0`).

[Accepted Task 20E preflight](20E_MDC_v2_Controlled_Backend_Release_Report.md) · [Task 20D acceptance](20D_MDC_v2_Integrated_Acceptance_Report.md) · [Task 20D.1 contract reconciliation](20D1_OpenAPI_Contract_Reconciliation_Report.md) · [Approved Task 20E.1 prompt](../prompts_phase4/20E1_MDC_v2_Release_Blocker_Remediation_Prompt.md)

## A. Projection readiness stop gate

The approved marker-only correction was conditional on the authoritative graph builder already emitting the complete v2 projection when public v2 is disabled. Code and real Fuseki evidence disproved that prerequisite.

1. `_build_current_db_graph()` loads active canonical records through `load_service_discovery_providers_from_db()`. `_canonical_record()` gates the allowlisted `custom_offering_fields` on `MDC_API_V2_ENABLED`. With it off, `production_mode` and `industries_served` are already absent before the RDF generator runs.
2. The RDF generator emits `mdc:productionMode` and `mdc:industriesServedJson` only from those projected values. Capability dictionaries still carry `number_of_teeth`. The latter field alone does not establish a complete approved Option B projection.
3. `_add_catalogue_revision()` writes the revision for both flag states and adds `catalogueDiscoveryProjectionVersion "2.0"` only when public v2 is enabled. No projection marker or projection code was changed after the stop gate. Authentication, API version selection and the sync controls remain independent release decisions.

[Canonical DB reader](../../backend/apps/providers/service_discovery_db_repository.py) · [RDF generator](../../backend/apps/ontology/service_discovery_rdf_generator.py) · [Catalogue synchronization](../../backend/apps/providers/catalogue_sync_service.py) · [Approved Option B](../contracts_v2/Marketplace/02_API_Specification_v2.0.md)

| Isolated observation | Expected release behavior | Actual accepted baseline |
| --- | --- | --- |
| Rebuild with v2 off, same PostgreSQL revision | One current revision and one projection `2.0` | One revision `59d37e0f13cc18f46a78bbae69451bcd9382588aa0358fb168a1f7e4630e3e8e` matched the independently calculated PostgreSQL watermark. Zero projection markers. |
| Business fields and teeth capability with v2 off | Two allowlisted business values and approved teeth capability remain visible | Teeth capability present. Both business values absent. V1 search returned the same JSON before and after the rebuild. |
| v2 public negotiation while off | Approved 400, no v1 write fallback | HTTP 400 `unsupported_contract_version` on all 12 routes. Provider, offering, audit and outbox snapshots and revision stayed equal. |
| v2 discovery after enabling local flag against the graph built with v2 off | Complete approved Option B from the same authoritative graph | HTTP 503 `service_discovery_search_unavailable`. Option B succeeded with the complete graph built using the existing v2-enabled path. |
| Missing marker, wrong marker alone or stale revision | 503, no fallback | All three returned HTTP 503 `service_discovery_search_unavailable`. |
| Conflicting current projection markers `1.0` and `2.0` | 503, no fallback | HTTP 200 despite both values being query-visible. One explicit expected failure in the test suite. |

The ambiguity case is separate from the generation gap. The current SPARQL guard matches only the constant `"2.0"`, so it can overlook another projection value on the same state resource. RDF graphs deduplicate identical triples. Two different RDF values are necessary to test ambiguous cardinality. The checked-in test documents the expected rejection and records the existing failure explicitly.

**Approval needed.** Authorize a narrowly scoped engineering follow-up to make complete allowlisted authoritative projection independent of the public negotiation flag and validate exactly one semantically valid projection value. The projection should use the existing capability/business allowlist and revision algorithm. A private implementation parameter for the authoritative sync reader could preserve the behavior of other callers. No new environment flag, public contract change or data conversion is proposed. Require a real off-state rebuild with both business fields and the teeth field, the independent watermark and singleton revision/projection, unchanged v1 results, then the approved complete v2 Option B body without rebuilding. Require missing, stale, wrong and conflicting marker rejection before any approval to prepare an authoritative projection on an exact shared target.

## B. Stage B rollback boundary and v2-compatible recovery

An archive of the exact Stage B backend was extracted inside a Docker runner with `--network none`. The runner normalized the approved fictional spur-gear fixture with the candidate, using the same synthetic IDs as the integration test. The candidate generated **185 triples**, including the teeth capability and business field. The identical disposable record produced `Unsupported capability field identifier: number_of_teeth` in the Stage B graph builder. The observed incompatibility is in Stage B's rebuild of that approved record. It is sufficient to block Stage B rollback after v2 data has been committed. Stage B archive SHA-256 `57174120740e7f2c028c2f94b7a4879d1b8121cfcbc764c8f805b8d44fa44038`.

All six accepted lifecycle writes create a versioned, timestamped publication and outbox work in the canonical mutation transaction. Transport failure changes synchronization status after the commit and preserves the audit version and persisted timestamp. Provider deletion clears historical payloads and nulls provider links, and offering deletion redacts stored snapshots without erasing publication metadata. The retained deletion history remains evidence of the write boundary. [Lifecycle write service](../../backend/apps/providers/provider_lifecycle_write_service.py) · [Audit models](../../backend/apps/providers/models.py)

`python manage.py check_stage_b_rollback_boundary` reads aggregate counts in a PostgreSQL repeatable-read, read-only transaction. Persisted v2 rows count independently of pending, failed, settled or redacted status. An observed persisted v2 row produces a blocking exit. Unavailable PostgreSQL, a query error, or evidence inconsistent with an unpersisted v2 publication also produces a blocking exit. A zero count yields only `compatibility_review_required`. Known audit lineage and separate canonical-data and graph compatibility checks still govern a pre-v2 rollback decision. A missing or externally purged audit cannot be detected from row counts alone.

Each row below was verified against real PostgreSQL and Fuseki. The test switched the task client's Graph Store credential to a deliberately invalid value after configuring the isolated write path. Each operation committed once and returned an approved HTTP 503 `publication_pending` receipt. The previous graph could no longer be served as authoritative. After restoring credential configuration, the existing management command recovered the same UUID, settled its outbox events on the second attempt, and a second invocation reported one no-op and zero events. The independent PostgreSQL watermark matched a single visible revision and a single projection marker after each recovery.

| Operation | Original internal publication UUID | Previous revision | Recovered revision |
| --- | --- | --- | --- |
| `POST /api/provider-publication` | `c7889872-afa7-4a62-a76b-ac8e4d8d9174` | `a606405870e5b87462342925f52a4b739befbe56e84cf17bd7fcc906a7de74d1` | `86461e4197a3839c13a109a0f8a37468bb5fbe5cc180a0e7f629ffa3703f0581` |
| `PATCH /api/providers/task20e1_spur_gear` | `a04a00e7-a89c-447e-b9ad-4e0e7e00a998` | `86461e4197a3839c13a109a0f8a37468bb5fbe5cc180a0e7f629ffa3703f0581` | `e9e93672b9a1cbc8f25ef6711db9f2422e51fbc05d3f5e747624c6af7fef501c` |
| `POST /api/providers/task20e1_spur_gear/offerings` | `b30c2ea3-fe42-4eac-a508-c89ac350fab7` | `e9e93672b9a1cbc8f25ef6711db9f2422e51fbc05d3f5e747624c6af7fef501c` | `87703664be86d432b85ba4a0fa6c7bb326203b4862047042f7badc359150a99f` |
| `PATCH /api/offerings/task20e1_spur_gear_manufacturing` | `29849f9e-a3f3-40bf-bb57-c5bdaa8660ea` | `87703664be86d432b85ba4a0fa6c7bb326203b4862047042f7badc359150a99f` | `340f5c5cdefb29470bd21a465b8f0ac68d07f72ae2f1f547e3ad1b22908acef5` |
| `DELETE /api/offerings/task20e1_spur_gear_added` | `4b1e7df5-6ef0-4e8a-aacb-305d88b9514b` | `340f5c5cdefb29470bd21a465b8f0ac68d07f72ae2f1f547e3ad1b22908acef5` | `00fcacdeeb3a88f683ad49dd04fe37e0493309591d61c01a081e6228a13c17cc` |
| `DELETE /api/providers/task20e1_spur_gear` | `f3a79352-f95a-4fe5-bc63-f87440ec05bb` | `00fcacdeeb3a88f683ad49dd04fe37e0493309591d61c01a081e6228a13c17cc` | `616668b772fd67e8f402b7a5a7c75e9e79213e34d76cd8cc656d212771ad13a8` |

Complete approved Option B results were compared after every recovery. The successive eligible offering counts were 1, 1, 2, 2, 1 and 0, including updated provider and offering names. The guard counted each persisted write while it was failed or pending and after recovery. After provider deletion, all six publications remained detectable with null provider links and redacted registration payload. The unrelated synthetic provider row and its RDF evidence were unchanged. Another test observed PostgreSQL `transaction_read_only=on`, verified that a rejected precommit audit did not count, and verified blocking exits for an inconsistent audit and a simulated database read error.

The public pending receipt carries applicable resource identifiers. The recovery command uses the original internal publication UUID reconciled from restricted audit records. No client mutation is replayed. A separately built protected or production recovery artifact was outside this task. The rehearsal proves the tested v2-compatible source path. [Recovery and rollback runbook](20E1_Recovery_and_Rollback_Runbook.md)

## C, D and E. Unresolved policy, configuration and negotiation

- **Marketplace writes — UNKNOWN.** The trusted token controls service access, the actor identifies the principal asserted by that trusted caller, and ETags enforce resource concurrency. This supplies no tenant ownership decision. The decision register requests named owners for the caller topology, authentication, server credential custody, trusted identity, actor mapping, registration, ownership, cross-provider administration, read visibility, rotation/audit, CORS and required headers. No candidate security setting was changed.
- **DIN/ISO — UNKNOWN.** Approved comparable same-system matching and noncomparable evidence handling were preserved. No qualified class domain, edition, comparability or crosswalk decision was supplied. The decision register includes the expert template and scope decision.
- **Configuration and CORS — UNKNOWN.** Task 20E established only project-level names and targets. This task provides the per-deployment attestation template, with no secret values. The Marketplace browser/server topology and exact permitted origins remain unapproved. Existing isolated trusted-boundary/CORS tests verify the code with approved fixture values.
- **Version selection.** The accepted API specification makes GET and DELETE header-only. Body-only and conflicting header/body cases apply to the six POST/PATCH routes with request bodies. The isolated matrix tests all 12 approved routes and applies these selectors without expanding the contract.

| Approved route and method | Isolated v2 off | Isolated v2 on |
| --- | --- | --- |
| GET `/api/catalog/filters` | 400 | 200 |
| POST `/api/provider-publication/validation` | 400 | 200 |
| POST `/api/provider-publication` | 400 | 201 |
| GET `/api/providers/{provider_id}` | 400 | 200 |
| PATCH `/api/providers/{provider_id}` | 400 | 200 |
| DELETE `/api/providers/{provider_id}` | 400 | 200 |
| GET `/api/providers/{provider_id}/offerings` | 400 | 200 |
| POST `/api/providers/{provider_id}/offerings` | 400 | 201 |
| GET `/api/offerings/{offering_id}` | 400 | 200 |
| PATCH `/api/offerings/{offering_id}` | 400 | 200 |
| DELETE `/api/offerings/{offering_id}` | 400 | 200 |
| POST `/api/service-discovery/search` | 400 | 200 |

Each disabled header-selected 2.0 request and each applicable body-only and conflicting request yielded `unsupported_contract_version`. Conflicts were rejected with v2 enabled as well. Enabled requests exercised approved header, matching combined, and body-only selection where applicable. The enabled lifecycle receipts and discovery results were checked against the approved schemas. Omitted and explicit v1 GET bodies and ETags matched. The related v1 tests cover search, legacy shapes, version cache variation, and resource preconditions.

[Release decision register](20E1_Release_Decision_Register.md) · [Approved version selection](../contracts_v2/Marketplace/02_API_Specification_v2.0.md)

## Verification and isolation

Two temporary, task-owned containers ran PostgreSQL 16.16 and Fuseki 5.1.0 on internal Docker network `mdc20e1-private`. No ports or shared volumes were attached. Both database stores used tmpfs. The base PostgreSQL database had no public tables before Django created `test_mdc20b`. Five dedicated Fuseki datasets showed empty query results, anonymous Graph Store PUT 401 and authenticated task-owned success. Only the curated v1 dataset was seeded with the checked-in 681-triple fixture. Task suites used private aliases resolving exclusively to those two task containers. The test containers, private network and temporary credential files were removed. The two existing Fuseki containers, validation route filter and named tunnel retained their container identities and remained running.

| Command | Collected | Passed | Failed | Errors | Skipped | Expected failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `python manage.py test` with isolated SQLite and both legacy and authoritative endpoints explicitly empty | 660 | 614 | 0 | 0 | 46 | 0 |
| Focused suite below with real PostgreSQL and Fuseki | 373 | 372 | 0 | 0 | 0 | 1 |
| `python manage.py test tests.test_service_discovery_fuseki_matching_alignment tests.test_service_discovery_fuseki_integration --verbosity 2` with dedicated curated v1 graph | 9 | 9 | 0 | 0 | 0 | 0 |

The corrected SQLite suite skipped 27 accepted real Task 20B–20D cases, nine curated v1 cases, six new Task 20E.1 cases and four historical live probes. The dedicated suites exercised 42 of those skips, including the one projection ambiguity failure, and the four historical probes remained disabled. The test totals overlap.

An initial Windows launch treated empty PowerShell environment assignments as unset. Four historical tests then issued SELECT probes to the original local port 3030, and three compared against incompatible legacy fixture expectations (615 passed, 3 failed, 42 skipped in that preliminary run). The probes were read-only and made no graph changes. The final Windows run set and asserted actual empty endpoint values inside Python before Django initialization. For PostgreSQL/Fuseki, the integration runner used a separate private network and verified database and dataset identities.

<details>
<summary>Exact focused test command</summary>

```text
python manage.py test tests.test_task20e1_release_blockers tests.test_task20d1_openapi_contract tests.test_task20d_integrated_acceptance tests.test_task20c_v2_discovery tests.test_task20a_v2_foundation tests.test_service_discovery_search_serializer tests.test_service_discovery_search_normalizer tests.test_service_discovery_search_endpoint tests.test_service_discovery_search_response_contract tests.test_service_discovery_local_matcher tests.test_service_discovery_lenient tests.test_service_discovery_matching_alignment tests.test_service_discovery_runtime_search tests.test_service_discovery_sparql_query_builder tests.test_service_discovery_sparql_service tests.test_service_discovery_fuseki_service tests.test_service_discovery_local_search_response tests.test_public_api_contract tests.test_task16e_certifications tests.test_task16f_spline_correction tests.test_task20b_v2_lifecycle tests.test_provider_publication_api tests.test_provider_lifecycle_write_api tests.test_provider_detail_api tests.test_provider_persistence_models tests.test_service_discovery_db_repository tests.test_m1_lifecycle_pilot_readiness tests.test_m2_multi_offering_management tests.test_m3_lifecycle_deletion tests.test_m4_automatic_semantic_sync tests.test_catalogue_sync_service tests.test_catalogue_sync_concurrency tests.test_catalogue_sync_recovery tests.test_p32_vercel_concurrency_header tests.test_p33_fuseki_write_auth tests.test_service_discovery_rdf_generator tests.test_service_discovery_rdf_mappings
```

</details>

The backend runtime used Python 3.12.10 on Windows and 3.12.14 on Linux. Django 5.2.13, DRF 3.17.1 and RDFLib 7.6.0 were verified. The Linux runner used `dj-database-url` 3.1.2 and psycopg 3.3.6. Pinned dependencies were installed from cached wheels into runner-local storage. The standalone OpenAPI validator was version 0.7.2.

| Pinned input | SHA-256 |
| --- | --- |
| `mdc-catalog/pyproject.toml` | `0eb514732eadfd615d605e8e3e0aeb3162e7feafbdef0aaa880c15fcc9daef3d` |
| `mdc-catalog/requirements/locked.txt` | `8195f47345a0a3aebb1c38ec8c4abaa563fce581eb11439cd82e818a1a010cbb` |
| `mdc-catalog/requirements.txt` | `f0c5cc1dc20e0e5a9c93dae91eebcebec2e7da5936f51d380a7888c61820cf44` |
| `mdc-catalog/requirements/base.txt` | `8536ec0823538c4836fe95300ffb85844c4562c2dccd49262868755ad4619843` |

The isolated `python manage.py check` passed. `python manage.py makemigrations --check --dry-run` reported no changes using in-memory SQLite. `python -m openapi_spec_validator ../docs/contracts_v2/Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml` returned OK. `python -m ruff check` passed on the new guard and tests and the affected Task 20D and 20D.1 modules. `node --check scripts/task20d_postman_evidence.cjs` and Git whitespace checks passed.

The successor OpenAPI SHA-256 is `0f109c8824d9827d88627787b587419b19a7486a72b329ab6afd95663326c9e3`. The successor ZIP SHA-256 is `411dee9367b313055fdfd0638e2eccd6317b19f772f7116de43d16635830562f`. The committed reconciliation tests cover 83 approved original blobs, 145 schemas, 21 embedded examples and the 78-entry successor ZIP. The API remains 2.0, with OpenAPI 3.1.0 and document version `2.0.0-design`. [Accepted revision manifest](../contracts_v2/Marketplace/revisions/20D1/CONTRACT_REVISION_MANIFEST.md)

## Changes and approvals required

| File | Change |
| --- | --- |
| [check_stage_b_rollback_boundary.py](../../backend/apps/providers/management/commands/check_stage_b_rollback_boundary.py) | Read-only PostgreSQL audit guard for the Stage B rollback decision |
| [test_task20e1_release_blockers.py](../../backend/tests/test_task20e1_release_blockers.py) | Dedicated real-target regression coverage and explicit projection blocker reproduction |
| [20E1_Release_Decision_Register.md](20E1_Release_Decision_Register.md) | Authorization, DIN/ISO, production attestation, and release decisions |
| [20E1_Recovery_and_Rollback_Runbook.md](20E1_Recovery_and_Rollback_Runbook.md) | Write barrier, boundary check and targeted forward recovery |
| This report | Evidence, limits and remaining approvals |

GitHub deployment-trigger checks verified zero workflows, webhooks, applicable branch rules and local active hooks. Vercel reported no repository-linked project under `mdc19`. Publication is a normal branch-only fast-forward.

Separately approve the projection correction and isolated acceptance, Marketplace authorization and ownership, qualified DIN/ISO scope, effective production configuration and exact immutable release and retained recovery artifacts. Then approve any staging, data/graph preparation, promotion, activation or operational recovery as explicit independent actions on named targets. No deployment, v2 activation or production write authorization was inferred.

**PARTIAL — TASK 20E PRODUCTION RELEASE REMAINS BLOCKED.**
