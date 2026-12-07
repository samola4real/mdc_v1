# Task 20E.4.1 — Authoritative Catalogue Consistency and Import Boundary Remediation

**Decision:** `TECHNICAL_REMEDIATION_COMPLETE — PRODUCTION_RELEASE_BLOCKED`

- **Repository** `samola4real/mdc_v1`
- **Branch** `phase4/task20e41-catalogue-consistency-remediation`
- **Date** 7 December 2026
- **Implementation baseline** `b5e3caea5ceb554134907a3cec4278b18553ac65`
- **Approved prompt** `35ea66c30d44b6bdee0c4b7b7f3e350f66c5ef29`
- **Implementation commit** `30360798e7338a38fc56b2181c78485386f2c3ce`
- **Report commit** The commit that adds this report. Use `git log -1 --format=%H -- mdc-catalog/docs/reports_phase4/20E41_MDC_v2_Authoritative_Catalogue_Consistency_Remediation_Report.md` on the task branch.

The baseline reproduced the audit's mixed-generation HTTP 200 on real PostgreSQL and Fuseki. The candidate denied the formerly successful importer interleaving and returned the complete original response. A separate tracked-write race proved that one PostgreSQL snapshot feeds each graph and its existing revision hash. Production release remains blocked pending the decisions and approvals below. [Approved prompt](../prompts_phase4/20E41_MDC_v2_Authoritative_Catalogue_Consistency_Remediation_Prompt.md) · [Task 20E.4 audit](20E4_MDC_v2_Independent_Audit_Report.md#snapshot-and-finalization-boundaries)

## Git provenance and implementation scope

The initial task branch contained exactly the audit baseline and its child prompt commit, whose only change was the 20E.4.1 prompt. The previously audited Task 20E.3 head was `29e9894ef6c3ba44ec92d1f4679bed834c638cbf`. The accepted API contract baseline was `0035f4f142230477f8c0bff72354e846de5c92d9`. Main remained at `79a432aac1585111c0bc8f344014914b480621fa`. Work took place in a temporary linked worktree. The accepted reports and contract manifests retain their original content. [Task 20E.3 report](20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Report.md) · [Task 20E.2 audit](20E2_MDC_v2_Independent_Audit_Report.md) · [Task 20E.1 decision register](20E1_Release_Decision_Register.md) · [Recovery runbook](20E1_Recovery_and_Rollback_Runbook.md)

| Changed paths relative to `mdc-catalog/backend` | Rationale |
| --- | --- |
| `config/settings.py`, `apps/providers/service_discovery_db_repository.py`, `apps/providers/management/commands/import_service_discovery_providers.py` | Explicit opt-in defaults off. The repository enforces offline settings and durable history checks. The command advertises the same restriction and retains sanitized errors. |
| `apps/providers/catalogue_sync_service.py`, `apps/providers/management/commands/sync_service_discovery_catalogue.py` | Bound canonical hydration and watermark to one PostgreSQL snapshot. Refuse incompatible transactions and surface a sanitized CLI error. |
| `tests/offline_catalogue_fixture.py`, `tests/test_import_service_discovery_providers_command.py`, `tests/test_service_discovery_db_repository.py` | Scope the opt-in to offline fixture loading. The private-field test still reimports and checks data before lineage exists, then checks that import is rejected and private fields, canonical reads, publication and outbox survive after lineage exists. |
| `tests/test_catalogue_sync_service.py`, `tests/test_catalogue_sync_concurrency.py`, `tests/test_catalogue_sync_recovery.py` | Use transaction test cases so snapshots start at the outermost boundary. The explicit-transaction negative test now opens its own transaction. Curated fixtures load offline before sync. No expected synchronization outcomes changed. |
| `tests/test_task16f_spline_correction.py`, `tests/test_task20b_v2_lifecycle.py`, `tests/test_task20c_v2_discovery.py` | Curated legacy fixtures load within offline settings that end before lifecycle or authoritative checks. Original parity, evidence and response assertions continue to run. |
| `tests/test_task20e41_catalogue_consistency.py` | Track the exact import and finalization probes, deterministic two-session hydration and network races, bootstrap/rebuild, retry exhaustion, snapshot failures, reader modes and marker compatibility. |

## Canonical write inventory and offline import policy

| Supported path | Revision and audit coverage |
| --- | --- |
| Register provider with initial offerings, v1/v2 | Canonical provider, certifications and offerings plus the publication and provider/offering outbox events commit in the same transaction. |
| Provider PATCH, v1/v2 | The locked provider and certification reconciliation commit with the publication and the provider outbox event. |
| Add offering or offering PATCH, v1/v2 | The locked parent and offering changes, associated version/ETag effects, publication and offering outbox event commit together. |
| Delete provider or offering, v1/v2 | The canonical delete, applicable audit redaction, deletion publication and outbox events commit together. Redaction updates payload details and preserves the history rows. |
| Legacy curated YAML import service and management command | Canonical changes remain atomic and untracked. The service requires explicit offline opt-in and denies use on any database with a publication or outbox row. There is no HTTP or force-switch bypass. |
| Explicit graph rebuild, retry, lease recovery and Stage B rollback guard | Rebuild writes the graph from the committed canonical state. Retry and lease recovery update settlement metadata and preserve existing outbox IDs and creation timestamps. The rollback guard is read-only. |
| Validation, filters, discovery, legacy YAML/RDF retrieval and demo file-backed operations | No PostgreSQL canonical mutator. The provider app registers no canonical models in Django admin. |
| Test-only fixture writes, Django shell, generic `loaddata`, privileged DML/restore, arbitrary direct SQL, or publication/outbox purging | Outside supported runtime lifecycle coverage. A sufficiently privileged operator can bypass both the import guard and revision tracking. There is no supported operational purge or tracked bulk import. |

Searches covered direct canonical model references, reverse-relation deletes, bulk ORM operations, the active API call paths, management commands, admin registration, and publication/outbox changes. The accepted lifecycle remains the sole supported path for operational record changes. Operational bulk import would require separately approved tracked design. [Lifecycle write service](../../backend/apps/providers/provider_lifecycle_write_service.py#L409) · [Canonical models](../../backend/apps/providers/models.py) · [Provider admin](../../backend/apps/providers/admin.py) · [Rollback guard](../../backend/apps/providers/management/commands/check_stage_b_rollback_boundary.py)

`MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED` defaults to false. An import also requires both public v2 and runtime provider publication disabled, both synchronization modes off, authoritative Preview proof disabled and both authoritative Fuseki endpoint settings empty. Pending, failed, settled, deleted/redacted and v1 publication history all disqualify the database. The checks apply before canonical ORM writes. Existing validation, ID ownership checks, batch rollback, private fields and canonical reimport identities remain covered. Reimport can update row timestamps. [Import guard](../../backend/apps/providers/service_discovery_db_repository.py#L123) · [Command](../../backend/apps/providers/management/commands/import_service_discovery_providers.py)

### Exclusive bootstrap and transition procedure

1. The release owner and catalogue/data owner must identify and approve the exact offline database and separate graph, disclose existing import/audit lineage and verify worker and writer exclusion. Bootstrap and runtime credentials need separate custody and appropriate privileges. Stop or exclude every runtime worker, sync worker, import and other writer to the target, including processes on other hosts. Confirm the graph target is not shared. This task exercised fresh local targets only.
2. With the approved target isolated and the listed runtime controls disabled, run `python manage.py import_service_discovery_providers --directory <approved-directory>` with `MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED=True`. Compare the expected provider, offering and certification inventory and evidence to the committed data. Keep traffic excluded if validation fails.
3. Disable the opt-in, retire or revoke bootstrap access and retain exclusive control while configuring the intended authoritative target. Use the existing explicit catalogue rebuild against that exact database and graph. Read back the committed revision, unique projection marker, exact business projection and representative complete discovery bodies before opening traffic. An old graph with the empty-outbox revision can coincidentally have the same hash even though its seed data differs. Rebuild and read-back are required even if that revision already appears in the destination.
4. Record owner names, approval and UTC timestamp, nonsecret database/graph identities, credential-custody controls, worker/external-writer exclusion, history checks, import source and fingerprints, opt-in disablement, read-back evidence, and separate traffic-release approval. Leave unknown items open.

Existing durable publication/outbox history checks block known lineage. The sync lease coordinates graph publishers and conveys no exclusive ownership over all database clients. A concurrent runtime process that sees different settings can still race an incorrectly authorized bootstrap before tracked history exists. A zero history count cannot attest prior authoritative use or arbitrary privileged SQL edits. Those cases require operational exclusion and owner attestation, and stronger cross-process database enforcement would require separately approved design.

## Snapshot and consistency behavior

The authoritative publisher enters the snapshot with the default PostgreSQL connection in autocommit. It sets `REPEATABLE READ, READ ONLY` before the first SELECT. In order, it reads the existing outbox count/max creation watermark, then the active provider rows, active offering prefetch and provider certification prefetch. ORM field values and business projections are materialized and copied inside that block. The block closes before RDF construction, projection validation, marker insertion, HTTP PUT and SPARQL. The old revision hash uses the captured watermark. PostgreSQL publication, explicit rebuild and current-visibility verification refuse an outer transaction that prevents independent current-commit reads. SQLite uses an ordinary transaction in local tests. [Snapshot and marker code](../../backend/apps/providers/catalogue_sync_service.py#L309)

The publisher checks the latest committed watermark in autocommit before PUT, after PUT, and after the visibility query when required. An observed mismatch rebuilds up to the existing three-attempt limit. The v2 publication and settled-retry paths still require the exact projection marker and current revision even if the caller passes `verify_visibility=False`. Authoritative discovery verifies before and after retrieval, and v1 remains revision-only. A read or projection-validation failure cannot proceed to PUT. Lease, revision algorithm, projection predicate, data models and public errors are unchanged. [Visibility, publish and retry](../../backend/apps/providers/catalogue_sync_service.py#L433) · [Discovery guard](../../backend/apps/search/service_discovery_runtime_search.py#L53)

### Observation point and concurrent HTTP receipts

The approved API describes a completed receipt and a durable-commit `publication_pending` 503. It requires fail-closed current authoritative discovery and instructs callers against replaying committed writes. No response-time global serialization guarantee appears in that contract. The successful receipt's certification point is the successful graph visibility check and final committed-watermark observation immediately after it. Another tracked transaction can commit before the already-verified receipt reaches the caller. If discovery validates after that newer commit, it must refuse the older graph until recovery. The test pauses immediately before settlement, commits the later PATCH in another PostgreSQL session, checks both receipts, then recovers the original affected publication UUID and verifies a no-op on the next retry. The earlier settlement and publication history are preserved. [Contract receipts and discovery](../contracts_v2/Marketplace/02_API_Specification_v2.0.md#7-responses-and-failure-handling) · [Receipt implementation](../../backend/apps/api/lifecycle_v2_response.py#L75) · [Audit observation](20E4_MDC_v2_Independent_Audit_Report.md#existing-gap-between-final-watermark-check-and-receipt)


## Deterministic real-target findings

| Scenario and observation | Actual result |
| --- | --- |
| Exact audit baseline at `b5e3cae`. Second session commits supported import after provider SELECT and before offering SELECT. | PostgreSQL executed provider, offering and certification reads under autocommit. The audit/outbox counts stayed 1/2. With revision `cec412f6f9d5b2aa9fc97fa2d207e121165c07a418aa0a27d9e1b2038c3272c9`, HTTP 200 returned the old provider name, imported offering name and imported 175-tooth limit while PostgreSQL held the new provider name. |
| Candidate repeats the import at the same prefetch boundary. | Reader PID 139 and importer PID 140. With opt-in plus operational settings, the import failed the configuration gate. With bootstrap-like settings, it failed the durable history gate. Rows including evidence, publication/outbox, graph, revision `9d394bea26d24955bd59d669913850e1e4aa2f075d0ce832775a5362915adfb5` and the complete original HTTP 200 body were identical before and after. |
| Normal tracked provider PATCH, certification removal, offering PATCH and deactivation while hydration is paused. | Writer PID 152 used ordinary authenticated, ETag-protected lifecycle PATCH requests. All three committed and returned 503 pending under the active sync lease. Snapshot 1 on PID 151 had SQL snapshot `2278:2278:` for all four SELECTs. Snapshot 2 had `2284:2284:` for all four. Each SELECT observed `repeatable read` and read-only `on`. The first materialized exactly the old records and watermark. The second materialized the new records and watermark. One real PUT from the second attempt was sent in autocommit. The unrelated provider and its publication evidence were identical. The full response showed the updated name and offering, and excluded the removed certification and inactive offering. |
| Commit during Graph Store call. | The writer (PID 147) committed after the real PUT and before the wrapper returned. Discovery returned 503 while the older graph was available. Retry produced the exact new response at `bda59bb5999ca3d09995af546f6d62a45123b1c71b1ac9c4b9c71be29e31bb69`. |
| Commit during query visibility verification. | Writer PID 150 committed after the real SPARQL response and before the caller's final watermark check. Discovery returned 503. Retry produced the exact new response at `02eb510dd2f966962ee21e1e147c3538c424be0e24465a729a69111a16d753de`. The Graph Store and query wrappers observed autocommit and no active atomic block. |
| Commit on every PUT, exhausting retries. | Three attempts ended in `catalogue_changed_during_sync` with stale discovery 503. Original publication `7cb73071-27f6-4a29-8b58-c0e5c04bc91b` and its event IDs were retained. Recovery of that same UUID synchronized the newest state at `fa4b8a3f19b57e64a1c45f5ca96263a48722f6f3cc144147ebb60657959b083e`. Second retry was a no-op. Creation was recorded once. |
| Outer transaction, failed snapshot acquisition and projection validation failure. | Existing transaction error or internal `database_read_error` and `rdf_generation_error`. All three stopped before PUT. The existing remote graph was unchanged, stale discovery returned 503, and the original publication recovered. Separate Task 20E.3 tests verified no marker certification or PUT for a deliberately omitted graph value. |
| Fresh offline bootstrap and transition. | Imported 3 providers, 4 offerings and 5 certifications. A deliberate failure on the second provider rolled back the first. Reimport preserved canonical values and IDs. Publication and outbox stayed empty. Search refused the unprepared graph. Rebuild with v2 off certified the exact marker at empty-watermark revision `a606405870e5b87462342925f52a4b739befbe56e84cf17bd7fcc906a7de74d1`. A separate v2-off rebuild returned the full approved spur gear Option B response from the same graph as soon as the isolated v2 flag was restored, at `66d2d030ba568e104519d2f72e441e413c465cebd0d6252fd615988fbea58d17`. |
| Commit after final post-query check and before settlement. | Earlier registration `9513a6da-af57-405b-a4da-c8f6f35ce80f` completed with 201. Later PATCH `cb9ec02e-e748-4389-bd3f-92c19253445d` returned 503 pending. Discovery refused the stale graph, then returned the new provider name after recovery of that same later UUID at `eefd494646a076e109dc9a00bd0d01186d05180d876428fc951a0f52c9bfaeb8`. A second recovery was a no-op with the same event IDs and no extra publication. |

The hydration writer was dispatched at the offering SELECT and the reader waited for it to finish on a different PostgreSQL connection. All synthetic probes used deterministic callbacks at real SQL or HTTP boundaries without timing sleeps. The tracked hydration retry moved from `cb752b9678636dfc4ee8a4357dd6cec8f9cb02952593e972ee0243e49a89d0f9` to `88a3cb32d8c10e58df793c5ecaa2ad1e07d78cb7b3d8656965a3686a0f145a2f`. A valid Task 20E.3 marker had certified the assembled records on the audited baseline. The candidate binds those records to one database snapshot, while the import restriction prevents introducing a new untracked operational generation through that service. The historical review remains unchanged. [Repeatable tests](../../backend/tests/test_task20e41_catalogue_consistency.py)

### Retained publication and matching behavior

- Missing, stale, wrong, conflicting and malformed marker/revision cases failed closed. Valid RDF terms returned 200. A wrong v2 marker left the exact v1 response unchanged. A valid `xsd:string` marker restored the exact v2 response.
- Conflicting or missing markers stopped v2 confirmation with `verify_visibility=False`. A settled retry failed under corrupted visibility without mutating records, then returned no-op at the restored valid marker. A different Graph Store endpoint was rejected before PUT. An unsettled publication with zero events still produced a pending public receipt.
- Reader defaults, explicit projection true/false, separate providers and offerings, wrong subject, wrong value, language tag and wrong datatype were exercised. Strict matching and Option B shaping were untouched.
- The Stage B rollback guard remained active. Persisted v2 lineage prohibits Stage B rollback. A zero guard count still requires historical and v1 builder compatibility checks. The old Stage B builder's inability to handle `number_of_teeth` remains a separate release boundary. [Task 20E.3 tests](../../backend/tests/test_task20e3_semantic_projection.py) · [Task 20E.1 tests](../../backend/tests/test_task20e1_release_blockers.py) · [Compatibility runbook](20E1_Recovery_and_Rollback_Runbook.md)

| Lifecycle operation | Durable publication UUID | Actual result | Recovered revision |
| --- | --- | --- | --- |
| Register | `bfce7ed7-1b85-46ec-870e-087cc2a7e8f9` | 503 pending, stale refusal, settled, no-op | `1ede30d87270955d5d9eeee078392c47fc65eeb8026bdf059f576c858c97dac8` |
| Provider PATCH | `ca99c77f-7d72-41dc-a5aa-5e406ef74194` | 503 pending, stale refusal, settled, no-op | `189d3dd7ae785535030b865bd225bda44f472a8f12a307d62aa8991a649bdca3` |
| Add offering | `d1d87e57-dc4e-483e-9a62-df7c7c563816` | 503 pending, stale refusal, settled, no-op | `a61118df6bb7bad06c72496ff8df2f9b87042331f5753e09bc5f7702b7eadce0` |
| Offering PATCH | `a2841ca7-8d3c-42f5-810d-d01621cc7e3b` | 503 pending, stale refusal, settled, no-op | `13eeeaea81bc8227d1b592a1f5d5b00f43a54372b33adebfacd87f69121ffc34` |
| Offering DELETE | `c274af99-966c-47c4-840d-cbab5b24c621` | 503 pending, stale refusal, settled, no-op | `aae617ac1dac20f4f886131a007a492b7dfe2759f57a6aee42597b55d09b3d1a` |
| Provider DELETE | `48eb5731-dfdc-459f-ac98-2ad44ad034af` | 503 pending, stale refusal, settled, no-op | `71c3e325826bed92ecbbbe6199616bf07c873ba0519483bc23ffaa0e57ed42f9` |

### Immediate discovery for all 16 approved fixtures

Each row used a single registration, a real authoritative revision check, its paired request with a complete HTTP 200 response compared to the approved fixture, and a final check of the same revision before the next registration. Twelve explicit v2 operations returned 400 with v2 disabled. The negotiation matrix verified that canonical records, audit, outbox and the live revision remained unchanged. [Immediate discovery sequence](../../backend/tests/test_task20c_v2_discovery.py#L434) · [Disabled operations](../../backend/tests/test_task20e1_release_blockers.py#L382)

| Provider fixture | Registration → search | Verified revision |
| --- | --- | --- |
| `example_bevel_gear` | 201 → 200, exact body | `64d6ee3f5ebac483a72d86e4a723e33002d59bc2be6373ae7ddf167988e2fab9` |
| `example_block` | 201 → 200, exact body | `466a577538756932d6d56317df83e8f498fec16b842ed8fe4df9cc43ebfd87f5` |
| `example_bracket` | 201 → 200, exact body | `5649a04f8ea00b71f1079b4bd76e5174cbad4b3164a9b859e37504612667e8ec` |
| `example_bushing` | 201 → 200, exact body | `2b2b6ab051ef3baa0146a6821c3acf62369676108f3d2c455d5c7485300d2f69` |
| `example_collar` | 201 → 200, exact body | `6c1344856c3a2818535568de70c8c281d390869f71466b439ffcd5ec0d329e90` |
| `example_crown_gear` | 201 → 200, exact body | `2604df7545b9c2212388d0f453363668ebb31e441dbb901da31df133eb3daeed` |
| `example_helical_gear` | 201 → 200, exact body | `dc1b50eb83ee89b543214b86cf59f13d4b48fd1c6e3e73698f90db5e42b0097e` |
| `example_hollow_shaft` | 201 → 200, exact body | `1cf3b6a9e696cf06a610a09cb3f4d360524b6bb899a99d0d5610616e2b7a8f54` |
| `example_plain_shaft` | 201 → 200, exact body | `c2fb66001fc0125e8c8f795880314a3707c99a4988d2d4896ae8db257c38d21f` |
| `example_plate` | 201 → 200, exact body | `af86c97e7a47967a5bca15f2d5244c261bbaae32e139dc4017dd314a8ef5b710` |
| `example_roller` | 201 → 200, exact body | `30991dff50c509c9c58e27ece23140908cc6e3e155d97793e4d335a8c27bcedd` |
| `example_splined_shaft` | 201 → 200, exact body | `05009243b43d3bab23daaa51dc73739ac3952dc05156b6767c165442bcef86aa` |
| `example_spur_gear` | 201 → 200, exact body | `62024be238a36b78999099dacfe12d7640cf4e30a73c1d599615605d60227ce2` |
| `example_stepped_shaft` | 201 → 200, exact body | `ba0b0bab78c973a10ddec5ad35f589be56ceeb6c74034898cfdfc3fade87b49c` |
| `example_worm_gear` | 201 → 200, exact body | `98dcd10189eb33a7e2dd37ba28c86c4a6c24bb51ed34ec1902b2cfb048ecf3f9` |
| `example_worm_shaft` | 201 → 200, exact body | `858531c7eb1ede7f76559362f43d5be8cbc9f4878aeb49a2e51f8f32e9a6d12d` |


## Tests, dependency and contract checks

| Run | Collected | Passed | Failed | Errors | Skipped | Expected failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Historical baseline on fresh task targets, import interleaving reproducer | 1 | 1 | 0 | 0 | 0 | 0 |
| Candidate Windows full backend suite, SQLite | 681 | 618 | 0 | 0 | 63 | 0 |
| Candidate focused suite, fresh real PostgreSQL and Fuseki | 401 | 401 | 0 | 0 | 0 | 0 |
| Candidate curated v1 parity, separate fresh Fuseki dataset | 9 | 9 | 0 | 0 | 0 | 0 |

The baseline reproducer passed by demonstrating the audited failure. The focused run executed all 14 new cases, including 12 private-target integration cases. The focused and Windows suites overlap. The Windows skips are 14 Task 20B, 10 Task 20C, 3 Task 20D, 6 Task 20E.1, 5 Task 20E.3, 12 new Task 20E.4.1, 9 curated v1 cases and 4 historical live probes. The dedicated real runs separately exercised 59 of those 63 skips. The four original optional legacy live probes remained disabled. The initial local Windows attempt encountered a host sandbox temporary-directory permission error and exposed one fixture still attempting reimport after creating lineage. The fixture was rephased and the successful, complete Windows run used an approved task-owned temporary directory.

<details>
<summary>Exact executed Django commands and summaries</summary>

```text
# Exact baseline with task-only scratch reproducer and separate real graph
python manage.py test baseline_probe.IndependentAudit.test_import_between_prefetch_queries_has_no_watermark --verbosity 2
Ran 1 test in 0.740s. OK

# Candidate Windows. The launcher explicitly sets SQLite and clears endpoints inside Python before Django initialization.
python manage.py test
Ran 681 tests in 72.008s. OK (skipped=63)

# Candidate fresh isolated PostgreSQL and Fuseki. Test-only opts MDC_TEST20{B,C,D,E1,E3,E41}_REAL=1.
python manage.py test --verbosity 2 \
  tests.test_import_service_discovery_providers_command \
  tests.test_task20e41_catalogue_consistency \
  tests.test_task20e3_semantic_projection \
  tests.test_task20e1_release_blockers \
  tests.test_task20d1_openapi_contract \
  tests.test_task20d_integrated_acceptance \
  tests.test_task20c_v2_discovery \
  tests.test_task20a_v2_foundation \
  tests.test_service_discovery_search_serializer \
  tests.test_service_discovery_search_normalizer \
  tests.test_service_discovery_search_endpoint \
  tests.test_service_discovery_search_response_contract \
  tests.test_service_discovery_local_matcher \
  tests.test_service_discovery_lenient \
  tests.test_service_discovery_matching_alignment \
  tests.test_service_discovery_runtime_search \
  tests.test_service_discovery_sparql_query_builder \
  tests.test_service_discovery_sparql_service \
  tests.test_service_discovery_fuseki_service \
  tests.test_service_discovery_local_search_response \
  tests.test_public_api_contract \
  tests.test_task16e_certifications \
  tests.test_task16f_spline_correction \
  tests.test_task20b_v2_lifecycle \
  tests.test_provider_publication_api \
  tests.test_provider_lifecycle_write_api \
  tests.test_provider_detail_api \
  tests.test_provider_persistence_models \
  tests.test_service_discovery_db_repository \
  tests.test_m1_lifecycle_pilot_readiness \
  tests.test_m2_multi_offering_management \
  tests.test_m3_lifecycle_deletion \
  tests.test_m4_automatic_semantic_sync \
  tests.test_catalogue_sync_service \
  tests.test_catalogue_sync_concurrency \
  tests.test_catalogue_sync_recovery \
  tests.test_p32_vercel_concurrency_header \
  tests.test_p33_fuseki_write_auth \
  tests.test_service_discovery_rdf_generator \
  tests.test_service_discovery_rdf_mappings
Ran 401 tests in 150.460s. OK

# Separate private v1 dataset seeded with the checked-in 681-triple fixture.
# RUN_SERVICE_DISCOVERY_FUSEKI_TESTS=1 applies here only.
python manage.py test tests.test_service_discovery_fuseki_matching_alignment tests.test_service_discovery_fuseki_integration --verbosity 2
Ran 9 tests in 3.152s. OK

# Static checks and boundary guards.
python manage.py check
python manage.py makemigrations --check --dry-run
python -m ruff check <all 15 changed backend Python files>
git diff --check
git diff --cached --check
```

</details>

Django reported no issues and no migration changes. Ruff and whitespace checks passed. The focused suite verified 83 approved Git source artifacts, 145 JSON schemas, 21 embedded examples and the 78-entry successor ZIP. The pinned OpenAPI validator 0.7.2 accepted the successor OpenAPI 3.1 document. The v1 parity suite exercised five alignment and four integration cases against the checked-in 681-triple private graph. The existing OS-specific test stayed in the Windows suite with its original assertion. [OpenAPI integrity tests](../../backend/tests/test_task20d1_openapi_contract.py) · [Successor manifest](../contracts_v2/Marketplace/revisions/20D1/CONTRACT_REVISION_MANIFEST.md)

| Input | SHA-256 |
| --- | --- |
| `mdc-catalog/pyproject.toml` | `0eb514732eadfd615d605e8e3e0aeb3162e7feafbdef0aaa880c15fcc9daef3d` |
| `mdc-catalog/requirements/locked.txt` | `8195f47345a0a3aebb1c38ec8c4abaa563fce581eb11439cd82e818a1a010cbb` |
| `mdc-catalog/requirements.txt` | `f0c5cc1dc20e0e5a9c93dae91eebcebec2e7da5936f51d380a7888c61820cf44` |
| `mdc-catalog/requirements/base.txt` | `8536ec0823538c4836fe95300ffb85844c4562c2dccd49262868755ad4619843` |
| Accepted successor OpenAPI YAML | `0f109c8824d9827d88627787b587419b19a7486a72b329ab6afd95663326c9e3` |
| Accepted successor ZIP | `411dee9367b313055fdfd0638e2eccd6317b19f772f7116de43d16635830562f` |

## Isolation and cleanup

Before test writes, Docker inspection verified the internal-only `mdc20e41-private` network, task label `mdc.task=20e41`, two exact members, empty port bindings, no persistent volume mounts and separate temporary credentials. Private DNS resolved the PostgreSQL task name and historical test alias to `172.19.0.2`, and the Fuseki task name and five historical test aliases to `172.19.0.3`. PostgreSQL authenticated a dedicated login on the exact local server, with zero base public tables. Django created and dropped `test_mdc20b` on that server. Read-only SPARQL ASK returned false for all eight fresh datasets before test setup. Anonymous Graph Store HEAD and PUT returned 401. Authenticated default-graph PUT returned 200 and real SPARQL queries verified committed data. The baseline reproducer used only `mdc_task20e41_baseline`. The candidate used `mdc_task20e41` plus fresh dedicated datasets named for compatible inherited suites. The v1 graph used `mdc_task20c_v1`.

| Component | Docker identity | Image ID |
| --- | --- | --- |
| Private network | `160463ab4034be5913d49682ea57d7a6b336e8900e72d66f10487dfe585941cf` | — |
| PostgreSQL 16.16, tmpfs `/var/lib/postgresql/data` | `b5ab212b499e57ec9ddc29561558f525a1fe8ce0293ad87f09fc523b4d724146` | `sha256:f2f98726820d0342055351c6e9d36e705f5bfffb3dd53ff556325114b08afb6d` |
| Fuseki 5.1.0, tmpfs `/fuseki` | `c75fc03d0b5f49b66b08c3bf00a57d20d38f8a5925536727c5d79b40d032a25b` | `sha256:b1d0c96f19adddef417520184471ac816cf36c6e72936a88ea02b29f4305929a` |
| Ephemeral Python runner, auto-removed | Read-only sources and pinned wheels | `sha256:1e2a34bc193807533e3f0dd655e779a34bbbfb9f9c3b2b80016bf6eebfcfdbfd` |

The runner used Python 3.12.14 on Linux. Windows used Python 3.12.10. Both verified Django 5.2.13, DRF 3.17.1 and RDFLib 7.6.0. The private runner also verified dj-database-url 3.1.2 and psycopg 3.3.6. No dependencies were upgraded. After verification the task-owned PostgreSQL and Fuseki containers, private network, and runtime scratch files and credentials were removed by exact ID and path. The original industrial Fuseki and existing validation Fuseki, route filter and named tunnel connector were still running under their existing container IDs.

## Acceptance matrix

| ID | Result | Evidence |
| --- | --- | --- |
| C1 | PASS | Canonical mutation inventory identifies all six tracked lifecycle operations, offline bootstrap, read-only or graph-only commands and privileged bypasses. |
| C2 | PASS | Real and Windows service/command tests deny default and operational configurations, including v2 off. Each rejection preserves the records. |
| C3 | PASS | Persisted, pending, failed, settled, deleted/redacted and v1 lineage reject bootstrap. Fresh isolated import, rollback, idempotent canonical data, rebuild and exclusive transition verified. |
| C4 | PASS | Actual baseline mixed HTTP 200 reproduced. Identical candidate prefetch interleaving rejects import and preserves the complete canonical HTTP 200 and remote graph. |
| C5 | PASS | PostgreSQL instrumentation shows one read-only repeatable-read snapshot and one connection for watermark, provider, offering and certification reads. Values materialize before exit. |
| C6 | PASS | The fresh outside check discards the old coherent graph before PUT. Only the new revision is published, with expected response and intact unrelated evidence. |
| C7 | PASS | Two-session hydration, real PUT, real visibility and retry-exhaustion tests passed. Stale discovery refused under every tested advanced watermark. |
| C8 | PASS | Deterministic late commit gives earlier 201, later 503 pending, stale discovery 503 and original-UUID recovery/no-op. |
| C9 | PASS | Projection completeness and exact marker gates, settled confirmation, six recovery scenarios and Stage B rollback guard passed again. |
| C10 | PASS | Twelve disabled operations, all 16 immediate real Option B examples, nine live v1 parity cases and final Windows full run passed. |
| C11 | PASS | Real task-owned targets and cleanup verified. Contract hashes, schema/example/package validation and diff show matching, vocabulary, migration and frontend boundaries preserved. |
| C12 | PASS | Report clarifies the prior catalogue-wide claim and preserves historical evidence. It records privileged bypasses and the owner-controlled offline transition. |
| C13 | PASS | Task branch only. Permanent checkout fingerprints matched, including eight modified/untracked paths, staged/working diffs, sampled ignored configuration and lockfile, dependency directory identity and two stash heads. No deploy, alias change, hosted change, shared write, v2 activation or main update. |

## Publication safety and remaining release decisions

Authenticated read-only checks immediately before publication reported GitHub push permission and zero repository webhooks, Actions workflows, repository rulesets, applicable branch rules and active local hooks. The task branch and main were unprotected in metadata. The Vercel `mdc19` repository-filtered project listing returned zero Git-linked projects. Those checks govern the task-branch push only. No release action occurred.

Release remains blocked for separate owner decisions and exact-target proof:

- Approve Marketplace server-side caller authentication and service trust, actor identity mapping, tenant/resource ownership and authorization, and applicable CORS or public read policy.
- Obtain qualified engineering acceptance of DIN/ISO standards, editions, class ranges and applicability.
- Verify effective hosted settings, dependencies and migration state against an immutable compatible candidate and named recovery artifact. Keep public API v2 disabled pending explicit activation approval.
- Attest historical canonical and import lineage, operational role and exclusive-bootstrap controls, and Stage B rollback compatibility. An empty v2 guard count alone does not establish historical completeness or safe rollback.
- Approve, prepare and read back the exact authoritative database/graph pair, with the full projection and current revision proof before exposing it.
- Obtain separate staging, promotion, v2 activation, Production write, recovery and rollback authorizations. Preserve the existing fallback boundary after the first persisted v2 mutation.

No Production or shared PostgreSQL/Fuseki writes, role changes, deployments, alias operations, Vercel/Cloudflare configuration changes, frontend work, main changes, or shared v2 activation occurred. [Decision register](20E1_Release_Decision_Register.md) · [Recovery and rollback runbook](20E1_Recovery_and_Rollback_Runbook.md)

<details>
<summary>Baseline source and test Git blobs</summary>

| Path relative to `mdc-catalog/backend` | Git blob at `b5e3cae` |
| --- | --- |
| `apps/providers/service_discovery_db_repository.py` | `b83236b3cd6687a7b427582bc175fb73adca4daf` |
| `apps/providers/catalogue_sync_service.py` | `79bee3946efc893b4cf1f2d9c8e4fdc559d57fe3` |
| `apps/providers/management/commands/import_service_discovery_providers.py` | `bfd32cea24e5d65a347b56e8a5be132acc55eeb6` |
| `apps/providers/provider_lifecycle_write_service.py` | `9ffe7b4195a2f6330b6925c10cb9661d97233dd2` |
| `apps/providers/provider_lifecycle_repository.py` | `4bb43be63ac596617edda23d645389e4073fbb8c` |
| `apps/providers/models.py` | `51ea3fa99298965c16c0e8f1effd747c4c4266e6` |
| `apps/providers/admin.py` | `8c38f3f3dad51e4585f3984282c2a4bec5349c1e` |
| `apps/providers/management/commands/check_stage_b_rollback_boundary.py` | `02df3047d68e9b69d1f443f3331c75301f2fc916` |
| `apps/providers/management/commands/sync_service_discovery_catalogue.py` | `95b5bdd63560ef6145cf0bbe0af1ed49b7646e94` |
| `apps/api/lifecycle_v2_response.py` | `07087759d69e753885431966ba350d853ccac72b` |
| `apps/api/contract_negotiation.py` | `5b3d3dd1b4865f9688798cece9be8fcf3f9141fe` |
| `config/settings.py` | `dd5d89819ff70a13f4c9b679fe351198d494df27` |
| `apps/search/service_discovery_runtime_search.py` | `d580f63d8d1f7fed501aad909e2ea413e46a1396` |
| `apps/search/service_discovery_fuseki_service.py` | `d8911a040cfe3046b17157cb4066eee8a22edee8` |
| `apps/search/service_discovery_sparql_service.py` | `2f35632993f979e0216c34f2424167649fab57b1` |
| `apps/ontology/service_discovery_rdf_generator.py` | `fb078ca54aa3ee564feaf369c3b0cd5e48c27e17` |
| `apps/ontology/service_discovery_rdf_mappings.py` | `7f95111bbd4dcadad06885f186efdaa332e5deb0` |
| `tests/test_service_discovery_db_repository.py` | `8cd4786f4ff07fe2a14f199ab45a0ca7dcfe1c3b` |
| `tests/test_catalogue_sync_service.py` | `64daa358413d6435abf4cf2bac0cabc3edb010bd` |
| `tests/test_catalogue_sync_concurrency.py` | `6d61b2db3bd303ef0a027431aed35f38bd50b9b9` |
| `tests/test_catalogue_sync_recovery.py` | `509a1bea42c8eec36a2411162cb2a529d0ba3325` |
| `tests/test_task20e1_release_blockers.py` | `96cf8c9bb07e6a4b7c205869ef658be94b8da39c` |
| `tests/test_task20e3_semantic_projection.py` | `c45eca9a6243c668b79b19a4e5261479d6de37c5` |
| `tests/test_task20c_v2_discovery.py` | `4e627868353c038e454d31c3f2bd76a028fdcc43` |
| `tests/test_service_discovery_fuseki_matching_alignment.py` | `ee26eb5a7ec0e2e01d5780e773bc2c6e748bb1b4` |
| `tests/test_service_discovery_fuseki_integration.py` | `e5c75f4882c29e6e08e081220f9a8ae1f8cab268` |

Accepted contract and runtime evidence was traced through the implementation plan, acceptance traceability, internal design, matching specification and test plan, approved Marketplace API specification and successor OpenAPI package. Their baseline blob inventory is retained in the Task 20E.4 audit. [Baseline inventory](20E4_MDC_v2_Independent_Audit_Report.md#release-boundary) · [Implementation plan](../contracts_v2/01_Implementation_Plan.md) · [Traceability](../contracts_v2/02_Acceptance_Traceability.md) · [Internal design](../contracts_v2/Internal/01_Implementation_Design.md) · [Matching specification](../contracts_v2/Internal/12_Internal_Matching_Specification.md) · [Test plan](../contracts_v2/Internal/13_Acceptance_Test_Plan.md)

</details>
