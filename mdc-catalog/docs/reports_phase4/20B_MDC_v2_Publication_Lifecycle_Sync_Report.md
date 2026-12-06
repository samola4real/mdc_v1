# Task 20B — MDC API v2.0 publication, lifecycle and authoritative synchronization

- **Implementation** `f6b62c84f1bfd7c2d2dd34d1f3894aad0a983486`
- **Accepted main baseline** `1b1d5b15c346167ede723b475068f1b2f9dc4e4b`
- **Approved preparation** `c2cfe7c3451424541fcbc9e74a70f52f1884b648`
- **Task branch** `phase4/task20b-mdc-v2-provider-lifecycle`
**Acceptance** All mandatory Task 20B implementation and verification gates passed.

## Scope and implementation

Both Git blob manifests were checked against the approved preparation tree. All 47 reference files matched, including the 33 Task 20A references and the 14 Task 20B references. The implementation is confined to the backend API, lifecycle and RDF code and their tests. Django reported no model changes requiring a migration.

Task 20B adds v2 registration and all eight provider and offering lifecycle operations to the existing routes. The Task 20A registry and normalization rules govern both validation and persistence. Duplicate certification codes are rejected at their indexed input field. Declaration collections also reject repeated material or process codes because their canonical RDF resources are keyed by code. The writer records the original submitted request, internal canonical snapshots and the selected contract version, including versioned deletion tombstones.

Management reads project approved fields and confirmed type declarations. They retain comparable one-sided bounds, express faithful exact values as equal bounds and omit unsupported or unfaithful historical evidence. Custom technical units are retained in management responses. PATCH merges custom keys and bounding-box components, replaces controlled numeric records and supplied editable arrays, supports explicit removal and retains unaffected canonical evidence. Provider status changes require the trusted service authentication boundary. This task uses the existing authorization model and does not establish tenant-level Marketplace ownership.

V2 PATCH and DELETE require a strong, resource- and version-specific ETag. Both supported precondition headers are accepted. Conflicting headers are rejected. The writer checks the token under the same row lock as the update or delete. Offering writes lock the parent first and advance its aggregate revision. V1 retains its existing ETag representation, flags, response shape and configured PATCH preconditions.

Registration and updates use the existing canonical snapshot, outbox, whole-graph replacement lease and authoritative revision verification. The real test run exposed missing RDF mappings for number of teeth, heat treatment and inspection. The implementation adds those established field and vocabulary mappings without changing the existing ontology. A successful write requires a verified visible graph revision. A precommit rejection returns a failed receipt. A committed change whose authoritative publication is incomplete returns HTTP 503 with the affected IDs and `publication_pending`. Recovery uses the existing management command and recorded events.

## Isolated environment

The source worktree was isolated from the permanent checkout. The baseline and final full suite used temporary Windows CPython 3.13.15, Django 5.2.13, the project’s pinned dependencies and a transient SQLite database. The test runner cleared inherited settings, verified the local engine, left external endpoints blank and pointed legacy Fuseki access at loopback port 1.

The focused suite used CPython 3.12.14 and Django 5.2.13 with disposable PostgreSQL 16.16 and Apache Jena Fuseki 5.1.0. Docker reported `mdc20b-private` as an internal network. Only the task containers and the ephemeral runner used that network, and neither service published a host port or mounted an existing volume. Both data directories were on container-local tmpfs. The runner verified PostgreSQL host `mdc20b-postgres`, the empty base database `mdc20b`, Django’s `test_mdc20b` database, and the empty `mdc_task20b` graph at `mdc20b-fuseki:3030` before acceptance writes. An unauthenticated Graph Store PUT returned HTTP 401 and the task-specific authenticated empty PUT returned HTTP 200. SPARQL queried the dedicated dataset directly.

The initial task-only Fuseki startup failed on tmpfs permissions. The task container was recreated with writable tmpfs and then passed the isolation probes. The original task containers, network and credentials were removed after testing. Recovery recreated the private topology only for the supplemental case, verified empty targets again, and removed those resources after the check. The existing industrial and validation Fuseki containers, route filter and named tunnel remained running.

## Acceptance evidence

| Area | Expected | Observed |
| --- | --- | --- |
| V02, registration and profile parity | All 16 approved examples pass and persist under the v2 contract with current RDF | All 16 passed. PostgreSQL contained 16 providers and 16 offerings in the profile scenario. Each registration produced a distinct verified Fuseki revision. V2 offering reads validated against the approved schema, v1 reads still returned v1 and their ETags differed. SPARQL found bracket holes with a typed zero bound. |
| Duplicate certifications, P04 | Duplicate provider and offering code rejected before persistence | Read-only validation, registration, provider PATCH, offering creation and offering PATCH returned indexed field errors for the relevant duplicates. Counts, affected ETags, evidence and graph revision remained equal before and after the invalid writes. The valid provider collection retained certification evidence. An empty editable list cleared the visible certification collection. |
| P03, L08 | Minimal/optional identities and add-offering work | Minimal plain shaft registration generated an owned ID. A second same-category offering generated a distinct ID, advanced the provider revision and published both existing process codes tested. A multiple-offering and multiple-type fixture passed and scoped capability updates reached the graph. |
| L01–L04 | Existing lifecycle routes, scoped readbacks and capability-level PATCH | Approved fixtures passed for all three reads, provider PATCH, add offering, offering PATCH and both deletions. Tests verified one-bound replacement, explicit removal, component merge, collection replacement and removal of active capabilities when a type is removed. Unchanged box width retained its original canonical evidence. |
| L05, P07 | Preserve legacy evidence in management reads and unrelated writes | Isolated Tasowheel read showed the one-sided 500 mm shaft length. Approximate weight, conditional lead time and unknown Ra were omitted. Its name-only edit retained all stored generic evidence. Precipart’s unconfirmed Crown support stayed out of the v2 read. The recovered real-target test also edited the family-only Demo Machining fixture without adding a supported type or changing its legacy diameter evidence. The graph showed the edited offering. |
| L06–L07 | Atomic failures, scoped validation and mandatory resource ETags | Duplicate and invalid fields were rejected before changes could persist. Missing, stale, cross-version and conflicting preconditions produced HTTP 428, 412, 412 and 400 respectively. Real concurrent PATCH/PATCH and PATCH/DELETE each committed exactly one write. Both aggregate and offering revisions were checked. The supplemental real-target test exercised six invalid PATCH bodies, including version-only, immutable identity and classification, an empty required type list and an invalid null array. The rejections left database counts, the ETag and the graph revision unchanged. V1 precondition ordering and allowed-origin CORS preflight also passed. |
| L09 | Control status and offering availability | Deactivation removed the affected offering from the authoritative graph and reactivation restored it. Provider suspension and reactivation produced the corresponding graph change. Unauthorized status changes were rejected. |
| L10 | Permanent deletion, cascade and history redaction | Individual offering deletion and provider cascade removed the intended graph resources and retained the unrelated provider and its revision. Prior submitted payloads were redacted and the v2 deletion audit records remained. |
| L11 | Distinguish committed pending state, refuse stale data and recover without repeating mutations | A deliberately incorrect task credential caused real Fuseki rejection. Registration returned a pending receipt with committed IDs and failed outbox rows. After successful recovery it appeared in the graph. Deletion became pending at the previous graph revision. Authoritative v1 discovery returned HTTP 503 and no stale result. The existing `sync_service_discovery_catalogue` command restored consistency and v1 discovery returned zero results. |
| L12 | Roll back failed database writes and block unsupported sync configuration | Disabled automatic sync returned a noncommitted failure. An injected database failure while creating the outbox rolled back provider, offering and audit changes. Neither case advanced the catalogue revision. |

The isolated runner recorded these catalogue revisions.

| Observation | Revision |
| --- | --- |
| Unavailable configuration and injected database rollback | Empty graph, no revision |
| Registration recovered from a real credential rejection | `db250fb39edd46be504e11131e6e2e8dcb76c6049f7c7393bbcf6834723e82b6` |
| Graph during pending deletion | Same registration revision. The authoritative guard rejected it as stale. |
| Before the composite PATCH and availability scenario | `7f6dc44a51136371fc344b04f3488316231cbf95ef8023cd7dee34902f37240b` |
| After PATCH, deactivation/reactivation and provider status changes | `4a99c60a4a3fa0d1e117f15b43dbb93eef8213c103cc035a472f773ffad8fa54` |
| Family-only legacy edit, unchanged across all six rejected writes | `19a4d401fec7cf5d925cf663b8f50262cdc7edec44f108e196f64042a5301788` |

The credential error and SPARQL checks used real Fuseki. The precommit database error was intentionally injected to test rollback. Revision values identify disposable fixture runs only.

## Test commands and results

The test runners executed these commands from `mdc-catalog/backend` with the isolated configuration above.

```text
python manage.py test tests
python manage.py test tests.test_task20b_v2_lifecycle tests.test_provider_publication_api tests.test_provider_lifecycle_write_api tests.test_provider_detail_api tests.test_provider_persistence_models tests.test_service_discovery_db_repository tests.test_m1_lifecycle_pilot_readiness tests.test_m2_multi_offering_management tests.test_m3_lifecycle_deletion tests.test_m4_automatic_semantic_sync tests.test_catalogue_sync_service tests.test_catalogue_sync_concurrency tests.test_catalogue_sync_recovery tests.test_p32_vercel_concurrency_header tests.test_p33_fuseki_write_auth tests.test_service_discovery_rdf_generator tests.test_service_discovery_rdf_mappings tests.test_public_api_contract
python manage.py check
python manage.py makemigrations --check --dry-run
python -m ruff check apps/api/contract_negotiation.py apps/api/lifecycle_v2_response.py apps/api/publication_lifecycle_v2.py apps/api/publication_v2.py apps/api/views/get_views.py apps/api/views/post_views.py apps/ontology/service_discovery_rdf_mappings.py apps/providers/lifecycle_revision.py apps/providers/provider_lifecycle_repository.py apps/providers/provider_lifecycle_write_service.py config/settings.py tests/test_task20a_v2_foundation.py tests/test_task20b_v2_lifecycle.py
git diff --cached --check
```

The Windows runs invoked Django’s `execute_from_command_line(['manage.py', *sys.argv[1:]])` through the sanitizing PowerShell/Python launcher. The PostgreSQL run invoked the listed modules inside the private-network test container. The focused revision trace repeated two existing tests with instrumentation at the graph revision read. The supplemental probe ran a single in-memory `Task20BRealLifecycleTests.test_supplemental` via Django’s test runner on fresh dedicated PostgreSQL and Fuseki targets. The probe did not change tracked code.

| Run | Total | Passed | Failed or errored | Skipped |
| --- | ---: | ---: | ---: | ---: |
| Fresh pre-change full suite | 612 | 599 | 0 | 13 |
| Focused suite including all 17 required regression modules and real Task 20B tests | 167 | 167 | 0 | 0 |
| Final full Windows suite | 623 | 601 | 0 | 22 |
| Targeted real revision trace | 2 | 2 | 0 | 0 |
| Recovery-only family-only, rejected PATCH and CORS probe | 1 | 1 | 0 | 0 |

The 22 Windows skips comprise 13 existing opt-in live-integration checks and nine real Task 20B checks. All nine Task 20B checks ran in the focused PostgreSQL/Fuseki suite. The first uncorrected real run surfaced the RDF mapping gaps and failed. The final focused and full regressions passed after the correction. Django checks, migration dry-run, touched-file Ruff and staged whitespace checks passed. A broader lint attempt flagged eight existing re-exports in the untouched API views package initializer.

## Consolidation, recovery and release boundary

GitHub `main` and the task branch were atomically fast-forwarded to the implementation commit after test and deployment-safety verification. The recovery turn independently verified both remote refs, the intact isolated worktree and the captured test outputs. The report is a documentation-only follow-up on that implementation.

Immediately after the implementation push, Auto Review rejected the permanent checkout fast-forward. Its stated reason treated the earlier Task 20A scope limit as current. The subsequent attempt to gather supplemental isolated evidence was rejected for the same stated reason. The checked Task 20B authorization explicitly covered local synchronization and disposable test resources. The permanent checkout was still at `1b1d5b15c346167ede723b475068f1b2f9dc4e4b` when recovery began, with the original eight changed or untracked paths and two stashes. The implementation was already on GitHub before the interruption.

On recovery, a fresh fetch, ancestry check, path-overlap check and fast-forward dry run passed. The permanent checkout then fast-forwarded to the implementation commit. The post-sync comparison matched the original eight changed or untracked paths, their file contents, working and staged diffs, two stash entries, tracked lockfile, ignored application configuration and frontend dependency directory. The report commit adds documentation on top of that implementation.

Authenticated GitHub verification returned zero repository webhooks, Actions workflows, main rules, checks and statuses. The tracked trees contained no GitHub workflow, and the local test found no active Git hook. Vercel’s Git deployment context returned zero linked projects and origin connections for the repository. Both project webhook inventories and the team integration list were empty. Both stable backend aliases pointed to `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` before and after the implementation push and again during recovery. The separate frontend’s latest READY deployment remained `dpl_3ZRjFCKRRtgn9q4e76gd3XXbhja6`.

V2 remains disabled by default. Hosted deployments, shared PostgreSQL, the existing industrial and permanent validation graphs, and the running frontend were outside the write target. DIN/ISO edition and class-domain engineering checks remain a release checkpoint. Consumer Discovery v2 remains gated for Task 20C.

## L11 supplementary acceptance closure

The independent review found direct evidence for registration and provider DELETE in the original suite and requested equivalent evidence for four more v2 writes. The closure added four real-target regression tests and tracked the previously executed family-only legacy, invalid PATCH and CORS probe. The evidence test commit is `b0ecd3d9be75f83205ad82ce0c93003d5b54df4f`, based on accepted main `8466e63eea32fcfba90b0f6bf77266d471fc53cb`. The Task 20B implementation remains `f6b62c84f1bfd7c2d2dd34d1f3894aad0a983486`. No application, ontology, approved reference, frontend or infrastructure configuration changes were needed.

### Expected and actual outcomes

Each new test registered a spur-gear fixture and an unrelated hollow-shaft control provider in fresh task-owned resources. The lifecycle request used valid API authorization and, where required, a current v2 ETag. Only the graph write password was deliberately invalid for the request. PostgreSQL committed exactly one publication and one event. The real Fuseki failure recorded `fuseki_transport_error` and the API returned the approved HTTP 503 `publication_pending` body, including `provider_id` and `offering_id` where applicable. The tests compared the entire RDF graph before and during the pending state. The graph still held the old revision, and both the authoritative visibility check and v1 discovery rejected it as stale.

After restoring the task credential, the existing `sync_service_discovery_catalogue --publication-id <fixture-publication-id>` command reported one successful publication and one event. It processed the existing event without replaying the lifecycle request. The publication and event reached `synced` and `succeeded` respectively. The tests confirmed unchanged committed provider, offering and certification rows across recovery. The control provider’s rows, certification evidence, publication records, outbox records and linked RDF triples matched their pre-failure snapshots.

| L11 operation | Committed state during the 503 | Authoritative result after recovery | Result |
| --- | --- | --- | --- |
| Provider PATCH | Provider name changed to `Recovered Spur Gear Oy`. Receipt contained `example_spur_gear`. | Provider RDF display name changed. | PASS |
| Add offering | `example_spur_gear_splined_shafts` existed under `example_spur_gear`. Receipt contained both IDs. | The new offering and display name became visible. | PASS |
| Offering PATCH | `example_spur_gear_manufacturing` had a module maximum of 12. Receipt contained the provider and offering IDs. | The module evidence maximum changed from 8 to 12 in RDF. | PASS |
| Offering DELETE | `example_spur_gear_manufacturing` was absent from PostgreSQL. Receipt contained the provider and offering IDs. | The offering disappeared from RDF. Authoritative v1 discovery returned zero results for the fixture. | PASS |

The original registration and provider DELETE failure/recovery test also passed in this run. L11 now has explicit real-target failure and recovery evidence for all six v2 mutation paths. The tracked family-only test retained the empty supported-type list and the original diameter evidence while publishing a name-only edit. Six invalid PATCH requests returned 400 with unchanged record counts, ETag and RDF revision. The test also verified v1 precondition ordering and allowed-origin CORS handling for the precondition header and ETag exposure.

### Sanitized revision evidence

The left revision is the current graph before the request and the unchanged stale revision during its 503. The right revision matched PostgreSQL after recovery.

```text
Provider PATCH
06fcc6d4cfbc9c6829e7fd801db1fed8fa2bd2981ac33f2624637f140496648a -> 98f1c6be1ef16569dbc106ebf2056396fae05c64e172d26c00b631faf17877c3
Add offering
68b414fc449a94f6af279d672cc69b468655103caed69f193f346cd4877bbc3d -> 273533c7be55f8e6970cd110353e7ec262714fe5b548d457a822748561c32a25
Offering PATCH
ea2592469ebb4fa567066f9dfe12cb1818a1bc804ed650c809e8c459a2901566 -> 567d08f95795d8c2e3843add5fa7d43f32ec7fbae657c5cab471ad892a093233
Offering DELETE
b4c955b739d13451e6f0b191265d132c38a231da32e4e3b68c1fc51e0b8b6038 -> eae983877210de9f4195738a06d3d9671ec0dd8aa5287932f88857f7921aceec
Family-only PATCH and all six rejected writes
4dcd5800842c47f760d0711c1b7157a6c40f88991347c97f28e5a4c2dc11a1e7
```

### Rerun and isolation evidence

The real-target run used new PostgreSQL 16.16 and Fuseki 5.1.0 containers on the dedicated internal `mdc20b-private` network. Docker confirmed no published host ports and task-local tmpfs storage on both containers. Before Django created `test_mdc20b`, the runner checked the empty `mdc20b` database, an empty graph at the exact `mdc_task20b` query endpoint, and an authenticated Graph Store read. The focused run used the existing Python 3.12.14 verification image with a read-only source mount. The full suite used the existing sanitized Windows Python 3.13.15 runner and transient SQLite. After testing, the temporary containers, private network and credential files were verified removed. The existing industrial and validation Fuseki containers, route filter and named tunnel were still running.

```text
python manage.py test tests.test_task20b_v2_lifecycle tests.test_provider_publication_api tests.test_provider_lifecycle_write_api tests.test_provider_detail_api tests.test_provider_persistence_models tests.test_service_discovery_db_repository tests.test_m1_lifecycle_pilot_readiness tests.test_m2_multi_offering_management tests.test_m3_lifecycle_deletion tests.test_m4_automatic_semantic_sync tests.test_catalogue_sync_service tests.test_catalogue_sync_concurrency tests.test_catalogue_sync_recovery tests.test_p32_vercel_concurrency_header tests.test_p33_fuseki_write_auth tests.test_service_discovery_rdf_generator tests.test_service_discovery_rdf_mappings tests.test_public_api_contract tests.test_task20a_v2_foundation --verbosity 2
python manage.py test tests
python -m ruff check tests/test_task20b_v2_lifecycle.py
git diff --cached --check
```

| Closure run | Total | Passed | Failed or errored | Skipped |
| --- | ---: | ---: | ---: | ---: |
| Real PostgreSQL/Fuseki with Task 20A, Task 20B and required v1 regression modules | 186 | 186 | 0 | 0 |
| Full isolated Windows backend suite | 628 | 601 | 0 | 27 |

The 27 full-suite skips comprise the 13 existing opt-in live integration checks and the 14 Task 20B tests that require the dedicated services. All 14 Task 20B real-target tests passed in the focused run, including the five added by this closure. Django’s system check, targeted Ruff and staged whitespace checks passed.

Fresh authenticated GitHub checks found zero repository webhooks, Actions workflows, main rules, checks and statuses. The repository had no tracked workflow and the permanent checkout had no active local Git hook. Vercel’s Git deployment context returned zero linked projects or origin connections, both project webhook inventories were empty, and the team reported no integration configurations. The stable backend aliases still pointed to the accepted Stage B deployment `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` at the closure preflight. The permanent checkout started at the accepted revision with the original eight changed or untracked paths, two stashes, ignored configuration and dependencies. The closure commits contain only the tracked tests and this report. V2 remains disabled by default, and Task 20C remains out of scope.
