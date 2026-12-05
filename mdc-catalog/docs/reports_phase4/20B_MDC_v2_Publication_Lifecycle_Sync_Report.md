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