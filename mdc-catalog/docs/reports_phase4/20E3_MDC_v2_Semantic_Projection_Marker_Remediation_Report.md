# Task 20E.3 — MDC v2.0 semantic projection and publication integrity remediation

**COMPLETE for Task 20E.3. Production release remains blocked.** The authoritative sync builder now produces the approved v2 projection while public API v2 is disabled. Generation checks the actual graph before certifying it. Authoritative v2 discovery, publication confirmation and settled retries require a current revision and a single exact projection marker. These behaviors were verified against fresh, isolated PostgreSQL and real Fuseki.

Verification date 6 December 2026, Europe/Helsinki.

## Baseline and scope

| Reference | Commit |
| --- | --- |
| Exact authorized implementation baseline and Task 20E.2 audit | `51209606422d5b2a8c25a8f5dcdfa075adccd88f` |
| Approved prompt-only branch head | `4f6b78605ae9ebf6986b3842e504f40526e76682` |
| Implementation and regression tests | `f0fb73c7bfcb629c2b422a5078d526403084edb6` |
| GitHub and permanent local main | `79a432aac1585111c0bc8f344014914b480621fa` |

The parent of the prompt commit is the exact authorized baseline. The prompt was the sole changed path between those commits. Implementation used a separate linked worktree on `phase4/task20e3-semantic-projection-remediation`. The before/after permanent-checkout fingerprints matched for the original eight modified or untracked paths, the working and index diffs, sampled ignored configuration, lockfile, dependency directory and two stash heads. The accepted branches and main were preserved. GitHub inspection showed zero deployment webhooks, workflows, applicable branch rules and active local hooks. Vercel reported no repository-linked projects under `mdc19`. The task was published by an ordinary branch-only fast-forward.

[Approved prompt](../prompts_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Prompt.md) · [Independent audit](20E2_MDC_v2_Independent_Audit_Report.md) · [Previous remediation report](20E1_MDC_v2_Release_Blocker_Remediation_Report.md)

## Code changes and rationale

| File | Change |
| --- | --- |
| [service_discovery_db_repository.py](../../backend/apps/providers/service_discovery_db_repository.py) | Added keyword-only `include_v2_projection`. The authoritative sync caller requests it explicitly. Default collection and single-provider readers retain their accepted shape in both flag states. |
| [catalogue_sync_service.py](../../backend/apps/providers/catalogue_sync_service.py) | Added faithful projection validation before certification and PUT. Emits a single marker for the validated graph, checks exact authoritative marker semantics, and carries the locked contract version and status through claim, completion and settled retry. |
| [test_catalogue_sync_service.py](../../backend/tests/test_catalogue_sync_service.py) | Two existing graph assertions now check the additional state marker and continue to compare unchanged business triples. The empty business-graph test still requires zero business triples. |
| [test_task20e1_release_blockers.py](../../backend/tests/test_task20e1_release_blockers.py) | Converted the previous off-state defect reproducer into a positive readiness regression. Removed the conflicting-marker test's expected-failure decorator and kept its HTTP 503 assertion. The historical Task 20E.1 and 20E.2 evidence is unchanged. |
| [test_task20e3_semantic_projection.py](../../backend/tests/test_task20e3_semantic_projection.py) | Added exact-term and completeness unit tests plus real-target discovery, failure-after-PUT, retry and settled-no-op regressions. |
| This report | Records test, isolation, Git and release-gate evidence. |

### Projection completeness and authoritative query

Before this change an off-state rebuild omitted both approved Option B fields and the projection marker, even when the PostgreSQL-derived revision was current. Now the sync builder requests both allowlisted values from the same DB snapshot used for technical evidence. It compares all `mdc:productionMode` and `mdc:industriesServedJson` subject/object pairs with the exact RDF literals expected from the offering identity and existing normalization. This rejects missing, extra, mistyped or mismatched graph data. Undeclared or unrepresentable values remain absent. The existing JSON serialization, predicates, source allowlist and matching remain unchanged.

A mismatch raises the existing safe RDF generation error before marker certification or Graph Store PUT. The audited canonical write stays persisted and recoverable through its original UUID and events. Once the graph passes validation, the writer adds the existing revision triple and sets exactly one `catalogueDiscoveryProjectionVersion` to the internal version constant `2.0`. Public negotiation stays on the existing `MDC_API_V2_ENABLED` flag. No new setting was introduced.

The verifier uses the following SPARQL pattern, shown with a prefix for the absolute IRIs emitted by the implementation.

```sparql
PREFIX mdc: <https://maasai-project.eu/ontology/mdc#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?revision ?revisionIsString WHERE {
  mdc:CatalogueState mdc:catalogueRevision ?revision .
  mdc:CatalogueState mdc:catalogueDiscoveryProjectionVersion ?projection .
  FILTER(sameTerm(?projection, "2.0"))
  FILTER NOT EXISTS {
    mdc:CatalogueState mdc:catalogueDiscoveryProjectionVersion ?otherProjection .
    FILTER(!sameTerm(?otherProjection, ?projection))
  }
  BIND(IF(isLiteral(?revision), sameTerm(DATATYPE(?revision), xsd:string), false)
       AS ?revisionIsString)
}
LIMIT 2
```

The query preserves revision multiplicity and rejects any other distinct projection term. It returns the revision datatype check alongside the term, so a malformed revision cannot be hidden by filtering while counting rows. An identical RDF triple repeated in Turtle is still one RDF term. The caller requires exactly one row and compares the visible revision to the existing PostgreSQL watermark before and after the query. Authoritative v2 discovery still guards both sides of retrieval and never falls back to another source. Authoritative v1 continues to use the revision-only query and ignores projection marker defects when the revision is valid.

### Publication confirmation and settled retries

The claim obtains the publication's contract version from the locked audit row and carries it with the event IDs and settlement status. A persisted v2 publication must verify the configured authoritative Graph Store/query pair, revision and complete projection before finalization. This applies when the caller omits or explicitly sets `verify_visibility=False`. A conflicting explicit Graph Store override is rejected for v2. The v2 claim also refuses a call inside a transaction before it can claim events or issue a PUT. All six lifecycle mutations still use the same transaction, outbox, lease and original publication identifiers.

A settled v2 retry verifies current revision and projection before returning a no-op. A read failure leaves the existing settled publication and outbox history unchanged and the receipt uses the existing 503 `publication_pending` response. The lease behavior is unchanged. There are no changes to API status codes, contracts, recovery identifiers or the existing v1 publication verification policy.

## Real-target evidence

### Identity and isolation gate

Created fresh PostgreSQL 16.16 and Fuseki 5.1.0 containers labelled `mdc.task=20e3`. Both ran only on internal network `mdc20e3-private` (`0ee40af64e8bd2e718c103474abf2ac982e581a7a85c51d40548d522757ee5bf`). Inspection before application/test writes confirmed exactly the two expected members, no published host ports, no persistent or shared volumes and private tmpfs. The launcher repeated the member check immediately before the suite.

| Service | Verified identity |
| --- | --- |
| PostgreSQL `mdc20e3-postgres` | `8d7bf06ea9cc02dc6b7e4e9c74b6a1c0c30ecaa47244661bf7f6dfa55007ae60`, image `sha256:f2f98726820d0342055351c6e9d36e705f5bfffb3dd53ff556325114b08afb6d`, `172.19.0.2`, tmpfs `/var/lib/postgresql/data`. `mdc20b-postgres` resolved to this new container only. |
| Fuseki `mdc20e3-fuseki` | `e4077814662bf146f46b4cae50dd6f08a1f61affb4d4bc047b82fe381fbef0ef`, image `sha256:b1d0c96f19adddef417520184471ac816cf36c6e72936a88ea02b29f4305929a`, `172.19.0.3`, tmpfs `/fuseki`. `mdc20e1-fuseki`, `mdc20b-fuseki`, `mdc20c-fuseki` and `mdc20d-fuseki` all resolved only to this container. |
| Pinned test runner | Cached image `sha256:1e2a34bc193807533e3f0dd655e779a34bbbfb9f9c3b2b80016bf6eebfcfdbfd`, pinned wheel overlay, read-only source mount and no published ports. |

A read-only PostgreSQL transaction verified `current_database()=mdc20b`, a unique task role, the exact private server IP, and zero public tables. Django subsequently created and removed `test_mdc20b` using the existing migrations on this task-owned service. Authenticated Fuseki list and anonymous SPARQL ASK verified six empty named datasets. `mdc_task20e3`, `mdc_task20e1`, `mdc_task20b`, `mdc_task20c`, `mdc_task20d` and `mdc_task20c_v1` all resolved on the same inspected container. Separate temporary credentials were generated for this run. Anonymous Graph Store HEAD returned 401 before any test write. After the isolation gate, each dataset returned 401 for unauthenticated PUT and 200 for authorized test PUT. Only the dedicated v1 parity dataset was seeded with the checked-in 681-triple graph. The test containers, private network and temporary credentials and scripts were removed after verification. Both original Fuseki containers, the route filter and named tunnel retained their container identities and remained running.

### Disabled-v2 rebuild and marker matrix

The independent PostgreSQL watermark calculation and exact Fuseki query matched revision `d9ccc1670088634e9b784221d5f5b144e8ea59730b37e20f4f1c2bcb053f4614` before and after an API-v2-disabled rebuild. Graph Store read-back contained both declared business literals, the approved `number_of_teeth` capability and exactly one `2.0` marker. The complete v1 discovery JSON matched before and after. Enabling v2 only inside the isolated test process returned the complete approved Option B body without another rebuild. Omitted values and deliberately unrepresentable legacy input produced no invented literals. All 12 explicit v2 operations returned 400 `unsupported_contract_version` while the flag was off. The selector matrix included applicable body-only and conflicting header/body combinations and checked provider, offering, audit and outbox non-mutation.

| Actual graph state in Fuseki | Expected v2 search | Observed |
| --- | ---: | --- |
| One current revision and exact `"2.0"` marker | 200 | 200, complete approved Option B |
| Missing projection marker | 503 | 503 `service_discovery_search_unavailable` |
| Only wrong `"1.0"` marker | 503 | 503 |
| `"1.0"` and `"2.0"` together | 503 | 503, including normal Task 20E.1 regression |
| `"2.0"` plus a distinct IRI | 503 | 503 |
| Coercible numeric typed literal or language-tagged `"2.0"` | 503 | 503 in both cases |
| Valid `"2.0"` plus a language-tagged term | 503 | 503 |
| Multiple revision terms with one exact marker | 503 | 503 |
| Missing or stale revision | 503 | 503 in both cases |
| Correct hash text on a language-tagged or wrong-datatype revision | 503 | 503 in both cases |
| Identical projection triple repeated in Turtle | 200 | 200, exactly one RDF term |

The valid/duplicate-Turtle graph had revision `d5caecdb1c03cfbb8614e44d390bc4cb1ba14bf268e4d4d478e0987a7a91f6af`. The complete v1 result also stayed identical with the current revision and missing or conflicting projection markers.

### Publication and no-op failures on real targets

- **Pre-certification omission.** Test-only fault injection removed the approved production mode from the real generated graph. Publication `772637d1-9df7-42d5-a1f6-831f40212088` persisted successfully once, but returned 503. The test recorded no marker-writer or Graph Store PUT call and two failed outbox events with `rdf_generation_error`. An attempted sync from inside an open transaction preserved that state. Removing the fault and running the existing command with the original ID settled those events and restored the complete Option B result.
- **Fault after real PUT.** Publication `1b021d7b-fb43-47b1-ad00-40ae8aff0ddb` had current revision `1fdaa0738e67359ad1c0a7a85b5bd050e7578bfc0459fa48fdc979637bb5abec`. The isolated injection removed the marker after an actual PUT. The first public response was 503. Direct retries with `verify_visibility=False` failed when the marker was missing and when it contained both values. Revision-only verification passed while the v2 gate rejected both graph states. The same two event IDs remained failed with `query_visibility_error`. A fourth attempt using the unmodified graph, with public v2 and auto-sync off inside the isolated process, settled those original events. The next direct call was a no-op with zero events. The canonical rows and publication count remained unchanged and v2 discovery returned the approved body when enabled in the test process.
- **Settled publication.** With original settled UUID `8d997d71-82a2-4ed8-81fd-463628f6d5b1` and revision `04de10b241798a5de8134197181322827e8c3ef2308ba261f33a7424c5adc9a6`, missing, wrong and conflicting projection markers and a stale revision all refused the no-op and returned the existing pending receipt at the response boundary. Snapshot equality proved the canonical rows, publication and outbox history stayed unchanged. No replacement was called. Restoring the valid task graph returned `noop` with zero new events.

For each of the existing six lifecycle operations below, a test-only Graph Store authentication failure occurred after one committed canonical write. The approved HTTP 503 `publication_pending` receipt carried the applicable identifiers. The old graph failed authoritative discovery. Recovery selected the original UUID, settled the same applicable outbox events, preserved the unrelated provider and RDF, and verified the PostgreSQL/Fuseki revision and one projection marker. A second command was a zero-event no-op. Provider deletion retained the redacted versioned audit history.

| Operation | Original publication UUID | Previous revision | Recovered visible revision |
| --- | --- | --- | --- |
| `POST /api/provider-publication` | `0795691d-8556-444a-9333-4716aca25ae3` | `a606405870e5b87462342925f52a4b739befbe56e84cf17bd7fcc906a7de74d1` | `4c7dd252860e97f3b3490f6b8ef0dfc74910ea0d8b13d1e0db56ce12e0b9f44e` |
| `PATCH /api/providers/task20e1_spur_gear` | `57ff963a-3cd1-42a8-b3ea-faba3ba162b2` | `4c7dd252860e97f3b3490f6b8ef0dfc74910ea0d8b13d1e0db56ce12e0b9f44e` | `e920b94e51aaadb6584cab5e2136ae0bd7f924a9fff4a46da9b815365f6b5d1f` |
| `POST /api/providers/task20e1_spur_gear/offerings` | `7bb96957-18b6-42dc-9331-3a29778d40b2` | `e920b94e51aaadb6584cab5e2136ae0bd7f924a9fff4a46da9b815365f6b5d1f` | `573283f037a9c7b9a01491fb64a5d792f9cf9885961dd7e1ae5c9cc2621afdc1` |
| `PATCH /api/offerings/task20e1_spur_gear_manufacturing` | `0dd742d9-16f0-404f-8ae6-66ce5260269b` | `573283f037a9c7b9a01491fb64a5d792f9cf9885961dd7e1ae5c9cc2621afdc1` | `2942f93426ac4ce242ca4ab4d8f417995c15b02adb0f066c2360e795ac926893` |
| `DELETE /api/offerings/task20e1_spur_gear_added` | `fcb110f3-a476-48b0-84b3-f6d4a43d28ea` | `2942f93426ac4ce242ca4ab4d8f417995c15b02adb0f066c2360e795ac926893` | `cc7516d15fd41f049c0766fd08e4d88ead4a01f5b8dcdb20dac674e76b6a8343` |
| `DELETE /api/providers/task20e1_spur_gear` | `95b2cdc8-4945-4930-9f55-b251f72671d9` | `cc7516d15fd41f049c0766fd08e4d88ead4a01f5b8dcdb20dac674e76b6a8343` | `bc984a79b31e5e83f27ce16071661753e4b8896729f47403d3731e9183f7e219` |

### Sixteen exact Option B fixtures

The Task 20C immediate-discovery test re-registered each approved fictional profile in the dedicated test dataset and compared its complete paired response before the next registration. All returned 201 registration followed by HTTP 200 with the exact approved body. The separate canonical/RDFLib/real-Fuseki parity test also passed for all 16. Fresh publication revisions follow.

| Fictional profile | Publication to discovery | Authoritative revision |
| --- | --- | --- |
| `bevel_gear` | 201 → 200, full match | `e265b8cf8df44e8dae0dc96afb3d764477e8c6186785ccc28d5d1d027518c4ae` |
| `block` | 201 → 200, full match | `8acbac3be5bc1f8bcd9c9708be183feda29024be41da332a86fe9cefa4dc36e5` |
| `bracket` | 201 → 200, full match | `ba26b538a33e3ff2d330de9f9f128fcd10f131d4d9deea6e59b0ced54e97c5cc` |
| `bushing` | 201 → 200, full match | `8b093722347c57e684bc8a5fecd381edac134d8a6c8f3da351f0ab074300f89c` |
| `collar` | 201 → 200, full match | `8a566bf4953b02cbe9fad3cd8e631f0c99700c6b08f5af290a9885822e633d8e` |
| `crown_gear` | 201 → 200, full match | `345338590b0a982773611736a1b3a0354cc7a1c9b654db50582ea9710ec450cc` |
| `helical_gear` | 201 → 200, full match | `93678007b5818d1d0ee57476db09a37a1554023a6ca50dbc7b12e6dd500fa463` |
| `hollow_shaft` | 201 → 200, full match | `493e009ab8498af6e2c506c94a63ae9371c2ac5d810407235a2c7e8369f339b6` |
| `plain_shaft` | 201 → 200, full match | `f3e16704356afbad6034826c22d7ac2b43f9d2d3a3281d59501ea1cd5c324964` |
| `plate` | 201 → 200, full match | `525d682fa1ff63df2882e10aec73c008f9fedc673f81a4b5d66a16634265f4ad` |
| `roller` | 201 → 200, full match | `e34b77e4b3e65d9a23f4132bd8b3318aeb2b5d963d83cdfd9a63f36216aa48c0` |
| `splined_shaft` | 201 → 200, full match | `c05be7650d559dafb4f200a5f5051eac2203763b2d9138cc768e904a841528b4` |
| `spur_gear` | 201 → 200, full match | `9a59c24bc86ad523492fb1c93c713768c36c68a70b5db4c9b94247061d8b656c` |
| `stepped_shaft` | 201 → 200, full match | `de1160fce7ff1ecf9d6b0e6120359a207ebf1093e3a246322f14fad0e282109d` |
| `worm_gear` | 201 → 200, full match | `af243497c3079c22855a1af2c3ed66685bb97d8a1d408a928a9ec94b09627387` |
| `worm_shaft` | 201 → 200, full match | `056c83b1344d9bda7e27cd34feee8011d512064704296b4fd31eb475fdeb7f01` |

## Regression and hygiene results

| Suite | Collected | Passed | Failed | Errors | Skipped | Expected failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `python manage.py test`, Windows, isolated SQLite and all Fuseki URLs explicitly empty inside Python | 667 | 616 | 0 | 0 | 51 | 0 |
| Focused Task 20A–20E.3, isolated real PostgreSQL and Fuseki | 380 | 380 | 0 | 0 | 0 | 0 |
| Nine curated v1 parity tests, separate real graph | 9 | 9 | 0 | 0 | 0 | 0 |

The full suite skipped 27 existing Task 20B–20D real tests, six Task 20E.1 real tests, five Task 20E.3 real tests, nine curated v1 tests and four historical live probes. The dedicated suites exercised 47 of those cases. The four historical probes were kept disabled. The suite counts overlap. A separate quick run of the synchronization and query unit tests passed 20 of 20, also included in the applicable full/focused runs.

An initial Windows and focused run each reported two existing graph assertions that expected revision metadata alone. They were updated to assert the newly required projection marker and retain their original business-graph comparisons. Both final suites passed. Task 20E.2's pre-existing Windows-only path assertion remains untouched. The full regression used the accepted Windows runner.

```text
Windows backend: Ran 667 tests in 60.595s. OK (skipped=51)
Private PostgreSQL/Fuseki focused suite: Ran 380 tests in 132.518s. OK
Private curated v1: Ran 9 tests in 3.529s. OK
```

The focused runner enabled the existing task real-target opt-ins and `MDC_TEST20E3_REAL=1` only within the internal network. The curated v1 command was `python manage.py test tests.test_service_discovery_fuseki_matching_alignment tests.test_service_discovery_fuseki_integration --verbosity 2` with `RUN_SERVICE_DISCOVERY_FUSEKI_TESTS=1` for the one private curated dataset. The focused command was:

<details>
<summary>Exact focused command</summary>

```text
python manage.py test tests.test_task20e3_semantic_projection tests.test_task20e1_release_blockers tests.test_task20d1_openapi_contract tests.test_task20d_integrated_acceptance tests.test_task20c_v2_discovery tests.test_task20a_v2_foundation tests.test_service_discovery_search_serializer tests.test_service_discovery_search_normalizer tests.test_service_discovery_search_endpoint tests.test_service_discovery_search_response_contract tests.test_service_discovery_local_matcher tests.test_service_discovery_lenient tests.test_service_discovery_matching_alignment tests.test_service_discovery_runtime_search tests.test_service_discovery_sparql_query_builder tests.test_service_discovery_sparql_service tests.test_service_discovery_fuseki_service tests.test_service_discovery_local_search_response tests.test_public_api_contract tests.test_task16e_certifications tests.test_task16f_spline_correction tests.test_task20b_v2_lifecycle tests.test_provider_publication_api tests.test_provider_lifecycle_write_api tests.test_provider_detail_api tests.test_provider_persistence_models tests.test_service_discovery_db_repository tests.test_m1_lifecycle_pilot_readiness tests.test_m2_multi_offering_management tests.test_m3_lifecycle_deletion tests.test_m4_automatic_semantic_sync tests.test_catalogue_sync_service tests.test_catalogue_sync_concurrency tests.test_catalogue_sync_recovery tests.test_p32_vercel_concurrency_header tests.test_p33_fuseki_write_auth tests.test_service_discovery_rdf_generator tests.test_service_discovery_rdf_mappings
```

</details>

The authoritative runner used Linux Python 3.12.14 and PostgreSQL 16.16 with Fuseki 5.1.0. The full suite used Windows Python 3.12.10. Both verified Django 5.2.13, DRF 3.17.1 and RDFLib 7.6.0. The Linux runner verified dj-database-url 3.1.2 and psycopg 3.3.6. The OpenAPI 3.1 validator version 0.7.2 returned OK. The focused acceptance tests verify the 145 schemas, 21 embedded examples, 83 approved source blobs and unchanged 78-entry successor ZIP. `python manage.py check`, `python manage.py makemigrations --check --dry-run` against isolated SQLite, Ruff on every changed Python file and `git diff --check` passed. No new migration was required.

| Input | SHA-256 |
| --- | --- |
| `mdc-catalog/pyproject.toml` | `0eb514732eadfd615d605e8e3e0aeb3162e7feafbdef0aaa880c15fcc9daef3d` |
| `mdc-catalog/requirements/locked.txt` | `8195f47345a0a3aebb1c38ec8c4abaa563fce581eb11439cd82e818a1a010cbb` |
| `mdc-catalog/requirements.txt` | `f0c5cc1dc20e0e5a9c93dae91eebcebec2e7da5936f51d380a7888c61820cf44` |
| `mdc-catalog/requirements/base.txt` | `8536ec0823538c4836fe95300ffb85844c4562c2dccd49262868755ad4619843` |
| Accepted successor OpenAPI | `0f109c8824d9827d88627787b587419b19a7486a72b329ab6afd95663326c9e3` |
| Accepted 20D.1 Marketplace ZIP | `411dee9367b313055fdfd0638e2eccd6317b19f772f7116de43d16635830562f` |

## Acceptance matrix

| Gate | Result | Verified evidence |
| --- | --- | --- |
| 20E3-A1 | PASS | Real disabled-v2 rebuild includes both approved declared business fields and teeth. Default DB reader compatibility checked. |
| 20E3-A2 | PASS | Exact literal/predicate comparison rejects genuine omission and unit-level extra/wrong values. Injection observed zero marker-writer calls and zero PUTs. |
| 20E3-A3 | PASS | Same graph had one exact `2.0` marker while public v2 was off. |
| 20E3-A4 | PASS | Real Fuseki matrix rejects all missing, wrong, stale, conflicting, malformed and ambiguous states. Identical repeated Turtle triples retain one term. |
| 20E3-A5 | PASS | Former expected-failure test returned 503 and passed normally. |
| 20E3-A6 | PASS | Valid current revision with missing or conflicting marker blocked settlement, including `verify_visibility=False`. The original UUID recovered with defaults and the public flag off. |
| 20E3-A7 | PASS | Settled retry and receipt reject corrupt markers, retain identical canonical and audit/outbox rows and issue no PUT. |
| 20E3-A8 | PASS | All six real lifecycle failure/recovery paths reused original UUIDs and returned zero-event no-ops on repeat. |
| 20E3-A9 | PASS | All 12 disabled operations returned 400; omitted v1 remains the default. |
| 20E3-A10 | PASS | Full Windows backend suite and nine curated v1 parity tests. V1 exact JSON also confirmed across the off-state rebuild and marker faults. |
| 20E3-A11 | PASS | All 16 paired publication/discovery fixtures matched complete Option B bodies. |
| 20E3-A12 | PASS | Dedicated real PostgreSQL/Fuseki integration succeeded with verified resource ownership and isolation. |
| 20E3-A13 | PASS | No change to migrations, API/OpenAPI, vocabulary, strict matching, frontend or shared configuration. |
| 20E3-A14 | PASS | Implementation and evidence committed on the task branch. Main and permanent checkout preserved. |

## Outstanding release gates and operational limits

Marketplace authorization and ownership, DIN/ISO applicability, trusted effective hosted configuration, rollback audit lineage and exact immutable release/recovery artifacts still require named owner decisions. The previous Stage B rollback boundary remains in force. A future release needs separately authorized preparation of an authoritative graph on the exact shared target and read-back of a valid current projection. These tests establish isolated source behavior. There was no deployment, alias change, shared or Production PostgreSQL/Fuseki write, import, migration, snapshot/restore, shared API v2 activation, environment change or frontend change. No accepted evidence or branch was rewritten. Task 20E.4, Task 20E.5 and Task 20F were left untouched. [Independent release blockers](20E2_MDC_v2_Independent_Audit_Report.md#L165) · [Release decisions](20E1_Release_Decision_Register.md) · [Recovery runbook](20E1_Recovery_and_Rollback_Runbook.md)

<details>
<summary>Reviewed baseline Git blobs</summary>

| Reviewed file at the exact baseline | Git blob |
| --- | --- |
| `mdc-catalog/backend/apps/providers/service_discovery_db_repository.py` | `c82a77ce7ff13ee861ef001f3bc6189a98647676` |
| `mdc-catalog/backend/apps/providers/service_discovery_publication.py` | `5c109c03956ab5686ee98bd916191bd8983ad420` |
| `mdc-catalog/backend/apps/ontology/service_discovery_rdf_generator.py` | `fb078ca54aa3ee564feaf369c3b0cd5e48c27e17` |
| `mdc-catalog/backend/apps/ontology/service_discovery_rdf_mappings.py` | `7f95111bbd4dcadad06885f186efdaa332e5deb0` |
| `mdc-catalog/backend/apps/providers/catalogue_sync_service.py` | `7f6148310eb666f71ea86c82a255fd57c7bba375` |
| `mdc-catalog/backend/apps/providers/models.py` | `51ea3fa99298965c16c0e8f1effd747c4c4266e6` |
| `mdc-catalog/backend/apps/api/lifecycle_v2_response.py` | `07087759d69e753885431966ba350d853ccac72b` |
| `mdc-catalog/backend/apps/api/contract_negotiation.py` | `5b3d3dd1b4865f9688798cece9be8fcf3f9141fe` |
| `mdc-catalog/backend/apps/search/service_discovery_runtime_search.py` | `d580f63d8d1f7fed501aad909e2ea413e46a1396` |
| `mdc-catalog/backend/apps/search/service_discovery_sparql_query_builder.py` | `d7dc47e0cb756bfd8fcc481bdb846ef190a61a2e` |
| `mdc-catalog/backend/apps/search/service_discovery_sparql_service.py` | `2f35632993f979e0216c34f2424167649fab57b1` |
| `mdc-catalog/backend/apps/providers/management/commands/sync_service_discovery_catalogue.py` | `95b5bdd63560ef6145cf0bbe0af1ed49b7646e94` |
| `mdc-catalog/backend/tests/test_task20e1_release_blockers.py` | `95fd74ca38844d7e8d1c16ce450982783bf29974` |
| `mdc-catalog/backend/tests/test_catalogue_sync_service.py` | `038bc638f8b99fce8deed5ab8079f51eb74accfa` |
| `mdc-catalog/backend/tests/test_catalogue_sync_recovery.py` | `509a1bea42c8eec36a2411162cb2a529d0ba3325` |
| `mdc-catalog/backend/tests/test_task20a_v2_foundation.py` | `e236646d4e7fdd758a99a607445ddfc8e8491f7a` |
| `mdc-catalog/backend/tests/test_task20b_v2_lifecycle.py` | `45dc4421bf147b0dc88105d67cdef6dc27c02a6b` |
| `mdc-catalog/backend/tests/test_task20c_v2_discovery.py` | `4e627868353c038e454d31c3f2bd76a028fdcc43` |
| `mdc-catalog/backend/tests/test_task20d_integrated_acceptance.py` | `7dce48993b0722b96f18eba35747bd847f4f6ead` |
| `mdc-catalog/backend/tests/test_task20d1_openapi_contract.py` | `a1975d096033affd64062d33ac5955de37216b35` |
| `mdc-catalog/docs/contracts_v2/01_Implementation_Plan.md` | `45c731fb8d45377f7c492fc09115d19f0e450a69` |
| `mdc-catalog/docs/contracts_v2/02_Acceptance_Traceability.md` | `89472ca04af411621c54bf7ff0b25007279d507b` |
| `mdc-catalog/docs/contracts_v2/Internal/01_Implementation_Design.md` | `475132e6186c0f7d5f6f5210052af31f2b23598a` |
| `mdc-catalog/docs/contracts_v2/Internal/12_Internal_Matching_Specification.md` | `7a067f4140f8f0906648643d1d45cb2b8af2f143` |
| `mdc-catalog/docs/contracts_v2/Internal/13_Acceptance_Test_Plan.md` | `e0f9e290b3045c2c4d72a465f838d08ba4290896` |
| `mdc-catalog/docs/contracts_v2/Marketplace/02_API_Specification_v2.0.md` | `86b14bf9894c441a09f61ea6aaae84dc390436a9` |
| `mdc-catalog/docs/contracts_v2/Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml` | `a0a06a60a98996a510c2d676c0bb59c7de2b4885` |
| `mdc-catalog/docs/reports_phase4/20E2_MDC_v2_Independent_Audit_Report.md` | `15ad99a7fa863be856832718453884522418bbc5` |

</details>
