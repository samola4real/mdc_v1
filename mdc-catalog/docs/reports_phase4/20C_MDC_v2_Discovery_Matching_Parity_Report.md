# Task 20C — MDC API v2.0 discovery, strict matching and authoritative parity

**Acceptance** All mandatory Task 20C implementation and verification gates passed in isolation.

- **Accepted main baseline** `e064fa05abc49e3cd261f8aca94bd603aea55766`
- **Task branch** `phase4/task20c-mdc-v2-discovery`
- **Documentation preparation** `37e03423c8ee3e9a44445db1c492e2131b66c930`
- **Implementation** `e82a6f93ef88bfe50a7ddd984967fde0086cc60f`

## Preparation and isolation

`MDC_Task20C_Approved_Handoff.zip` matched SHA-256 `ccfdba1766aa8faedceebb92d4a7732ec9ae33e0534e85235ff964283f388291` and passed a ZIP CRC scan. Its 38 distinct paths matched the required documentation inventory. All were extracted into a clean isolated worktree with exclusive creation, after checking that no path existed in the accepted tree. The staged Git blob hashes matched all three manifests (33, 14 and 36 files), for 83 original artifacts. The documentation-only commit was first published to the Task 20C branch while main remained at the accepted Task 20B hash. All 35 approved search request and response examples passed Draft 2020-12 validation, and the OpenAPI and JSON Schema components agreed.

The baseline and full verification used temporary Windows CPython 3.13.15, Django 5.2.13 and the verified local dependencies. The runner scrubbed inherited application, catalogue, database and Fuseki settings and asserted SQLite and disabled external synchronization. Test data used Django’s transient database.

Real verification used CPython 3.12.14, PostgreSQL 16.16 and Fuseki 5.1.0 on the internal `mdc20c-private` Docker network. The database and graph containers exposed zero host ports, used tmpfs and mounted no shared volumes. The PostgreSQL base database was checked for zero public tables before Django created `test_mdc20b`. The backward-compatible DNS alias was private to this network for the unchanged Task 20B tests. The runner separately verified empty `mdc_task20c`, `mdc_task20c_v1` and `mdc_task20b` datasets and their SPARQL and authenticated Graph Store endpoints before any fixture writes. An anonymous Graph Store PUT received HTTP 401. Only the v1 parity dataset was seeded from the checked-in Turtle, SHA-256 `17a9e74c037baf49f197648071b52f91f9c5770852e911af36d1d18c52fdec9f`, and the remote triple count equalled the local 681. The v2 graph was built from fixture registrations through the accepted Task 20B API. The Task 20B regression dataset was separate. Temporary containers, network and credentials were removed after verification. The existing industrial and validation Fuseki containers, route filter and named tunnel were still running.

## Implementation and compatibility

The existing `POST /api/service-discovery/search` route now dispatches explicitly selected v2 requests under the existing default-off flag. The Task 20A registry supplies all allowed input shapes, type scopes, field definitions and controlled codes. Invalid v2 requests return field-path errors. Unversioned and explicitly selected v1 requests retain the existing request, matching, response and fallback behavior.

The shared evaluator applies version-specific strict comparators to the same faithful declarations used for the Option B projection. All requested criteria must be satisfied within one active offering with confirmed requested-type evidence. V2 uses inclusive containment, attainable numeric bounds, precision limits, comparable delivery maxima, same-system DIN/ISO, directional materials OR, process AND and provider-plus-offering certification AND. Unknown required evidence excludes the candidate. A v2 response contains actual approved declarations and sorted provider and offering identities without ranking data. No database migrations or ontology file changes were required.

The v2 read path requires authoritative synchronization and verifies the PostgreSQL/Fuseki revision before candidate retrieval and after evidence reconstruction and final projection, including empty results. The new RDF fields carry only country and approved business declarations. An opt-in projection-version marker distinguishes a complete v2 graph from an older graph with a current outbox watermark. Changes in revision, missing projection metadata, configuration failures and transport failures fail closed. V1 graph serialization keeps its accepted shape with the default-off setting. The first combined run exposed two v1 graph assertions affected by an unconditional marker. The marker and new canonical business projection were then gated by the existing v2 flag and the unchanged legacy assertions passed. An earlier v2 alignment trial exposed reuse of the v1 response serializer. Alignment now keeps that validation on the v1 path and checks v2 Option B against the separately approved response schemas.

## Mandatory acceptance traceability

| Gate | Expected and observed result |
| --- | --- |
| P02 | Each of the 16 approved providers returned HTTP 201 and immediately returned its exact approved result on the paired HTTP 200 search. Each publication produced a distinct verified PostgreSQL/Fuseki revision. |
| S01 | All 16 complete requests and their classification-only variants passed. API bodies matched the pinned examples and contained only the requested type’s projection. |
| S02 | Inclusive exact and full range, insufficient overlap, one-sided thresholds, unknown bounds and conflicting scope passed. The trusted legacy exact record projected to equal bounds. The known max-only 500 mm shaft failed exact 500 and passed minimum 400. |
| S03 | Attainable precision at or below threshold, max-only insufficient evidence and known lower bound above the threshold produced the expected distinct decisions. Published Gear, Shaft and Metal examples passed their tolerance and Ra criteria. |
| S04 | Both bounds constrained weight and batch scalar requests. Known comparable delivery maxima, a missed deadline and a max-unknown declaration produced the expected decisions. |
| S05 | Comparable DIN and ISO were evaluated on the same-system positive-class rule. Different systems returned unknown and AGMA stayed out of v2, with unchanged v1 regression outcomes. |
| S06 | The registered bracket matched exact zero holes through all three paths. Negative, fractional, boolean and string count inputs failed. The bounding-box test proved one axis cannot satisfy another. |
| S07 | Directional material alternatives, duplicate normalization, exact process codes and provider-plus-offering certification requirements passed. Controlled bronze and drilling were rejected. Unrequested grades remained actual declarations. |
| S08 | A multi-type, same-provider multi-offering fixture produced deterministic IDs and selected-type fields. Requirements satisfiable only by pooling two offerings returned an empty result in the API, canonical evaluator, RDFLib and real Fuseki. |
| S09 | Unconfirmed Crown, family-only legacy provider, inactive offering and suspended provider were excluded. Reactivation restored only the matching offerings. |
| S10 | The approved 200 empty, 400 validation and 503 unavailable examples were reproduced. Disabled sync, absent projection marker and real connection failure could not invoke the v2 RDFLib or YAML fallback. |
| S11 | Option B matched the 16 approved responses exactly, including actual bounds beyond those requested, IDs, count, provider and offering certification scopes and allowlisted business information. A business-only update advanced the graph revision and retained order for the published industries array. Hidden custom fields and diagnostics stayed private. |
| S12 | Curated Tasowheel retained its max-only length; approximate weight, conditional lead time and unknown Ra were neither projected nor used to match. The negative cases agreed across all three paths. |
| R01 | The same 16 PostgreSQL fixtures agreed in direct canonical, RDFLib and remote Fuseki evaluation. Tests compared exact public results, identities, order, counts, internal match status and eligible requirement comparisons. Selected negative cases agreed as well. |
| R02 | Real v2 PATCH synchronization was triggered after candidate retrieval for a populated result and an empty result. Both requests returned 503. Real wrong Graph Store authentication produced a committed pending provider update, stale rejection and successful recovery without replay. Deactivation, reactivation, suspension, individual deletion and provider deletion were verified with real graph reads. The injection in the race test controlled timing; the database writes, Fuseki queries and graph replacements were real. |
| R03 | All nine live v1 parity tests passed on the separate checked-in curated graph. A direct, RDFLib and real Fuseki probe also confirmed strict Module 4 plus Titanium returned zero, and lenient returned `tasowheel_precision_gears`. |
| R04 | An omitted-version v1 Module 4 search against the new v2 fixture catalogue returned the accepted v1 shape and the actual spur-gear offering. The Task 20B lifecycle, concurrency, L11 recovery and redaction suite passed in its own graph. |

## Semantic revisions and P02 runtime evidence

The final focused run recorded the following authoritative revisions. Revision changes are from isolated fixture transactions.

```text
20C P02/S01/R01/R04: 16 registrations and exact three-path projections; final revision 47221fe2e58f79878a6f4bde2a73e7c1bc1caf9afad43d866280b0be64c02966
20C pending and recovery: 7ee47501c89e9637eb2a1d347483c4ac32ec737e6773c8f562effe660dcfe07e -> 20ef388cad841bab4385faf72b7ee2b5732f4e09ad877fcfd626a48aca8f1746
20C revision race (spur_gear): f6fa107f0b2101442f22f49d8bdae89df832678062c2058e734dbce7f4b9b243 -> 31e1f556a92a6765d82108f04cc5ca427a6a52aa2aa3afc092bd2307960ea173
20C revision race (crown_gear): 31e1f556a92a6765d82108f04cc5ca427a6a52aa2aa3afc092bd2307960ea173 -> 6684ea00503269bf9165d48ec50a7366fb67cee0be82bbd04c9d945d6adbf25c
```

The supplemental P02 trace called each paired search immediately after registration and verified the complete approved response before proceeding to the next provider.

```text
P02 201 -> 200 example_bevel_gear_manufacturing df48cd5d49a2e60c25e39f88a08f039ad03bf7f3c12ed5f4d4abc5907f44861d
P02 201 -> 200 example_block_manufacturing 6b8204e4aa4498871acf532524b8744559685fcc8871d29335187699401afe6b
P02 201 -> 200 example_bracket_manufacturing 453df94bd5c2863aefb227a517ea7f636bfcb20a44904ee2a7fa0b9b2eb5440f
P02 201 -> 200 example_bushing_manufacturing 41d3b91c0a25f9485efe7e17df9b7b08641fc75b7259e3913794c5eed9385d47
P02 201 -> 200 example_collar_manufacturing ce56b32ec9ed1d0e194bf07f311f71c9c9542bbb85a8bed8e543ddc7d4428d7d
P02 201 -> 200 example_crown_gear_manufacturing 51e00ef87aeb9f81ef9d461ab67049a22d6971a96264a621011d7430fb195a25
P02 201 -> 200 example_helical_gear_manufacturing 63acedfdd50f0254ab1309fc3db3fe993856790f23b8cc01c9db4607daeeb1f4
P02 201 -> 200 example_hollow_shaft_manufacturing 5b25e38a38e338abe9a4619e0abe9919da1fba7858ca32d0d31b2b22188978cc
P02 201 -> 200 example_plain_shaft_manufacturing c8859a9aee69168bc30e26b81a219a59425281e0c3d20b03352d05930ba27efb
P02 201 -> 200 example_plate_manufacturing b435afa02cea2403cedb0c40f8d4cfef58a9fde4d63139dfc0c8d8b1c8c852da
P02 201 -> 200 example_roller_manufacturing b707d7b8b5951ced8ed00fb50e8a50883ddeac53bc566a6a472ad4233158098d
P02 201 -> 200 example_splined_shaft_manufacturing c7714e29d4125d58c6887e2c3c0589c236ed4ebee9c8546f13203a21fcb34190
P02 201 -> 200 example_spur_gear_manufacturing f35565967d6cb171ddb674e6254cfe0da8ecc66d2b61237acbbaccd37a84060d
P02 201 -> 200 example_stepped_shaft_manufacturing a81a93d4a12eee2305dea598d347b18c7020e56bf8427befbac72f839f42f595
P02 201 -> 200 example_worm_gear_manufacturing 9b93f385c2b010e01a6a1181a86f1340ad6c9c07b653d253c0a12b8c62999245
P02 201 -> 200 example_worm_shaft_manufacturing cee35321e02a6cbd7194f107f71e227297b9e09b93f0ea39e461fe8f577b928e
```

## Verification commands and test counts

Commands were run from `mdc-catalog/backend`. Full Windows runs used the sanitizing launcher to invoke `execute_from_command_line(['manage.py', *sys.argv[1:]])`. The container used the read-only worktree mount and task-only environment file. The v1 live modules explicitly used `RUN_SERVICE_DISCOVERY_FUSEKI_TESTS=1` with the separate curated endpoint. The representative strict/lenient and immediate P02 probes were executed with small in-memory Python harnesses over these same real test targets.

```text
python manage.py test tests
python manage.py test tests.test_task20c_v2_discovery tests.test_task20a_v2_foundation tests.test_service_discovery_search_serializer tests.test_service_discovery_search_normalizer tests.test_service_discovery_search_endpoint tests.test_service_discovery_search_response_contract tests.test_service_discovery_local_matcher tests.test_service_discovery_lenient tests.test_service_discovery_matching_alignment tests.test_service_discovery_runtime_search tests.test_service_discovery_sparql_query_builder tests.test_service_discovery_sparql_service tests.test_service_discovery_fuseki_service tests.test_service_discovery_local_search_response tests.test_public_api_contract tests.test_task16e_certifications tests.test_task16f_spline_correction tests.test_task20b_v2_lifecycle tests.test_provider_publication_api tests.test_provider_lifecycle_write_api tests.test_provider_detail_api tests.test_provider_persistence_models tests.test_service_discovery_db_repository tests.test_m1_lifecycle_pilot_readiness tests.test_m2_multi_offering_management tests.test_m3_lifecycle_deletion tests.test_m4_automatic_semantic_sync tests.test_catalogue_sync_service tests.test_catalogue_sync_concurrency tests.test_catalogue_sync_recovery tests.test_p32_vercel_concurrency_header tests.test_p33_fuseki_write_auth tests.test_service_discovery_rdf_generator tests.test_service_discovery_rdf_mappings
RUN_SERVICE_DISCOVERY_FUSEKI_TESTS=1 python manage.py test tests.test_service_discovery_fuseki_matching_alignment tests.test_service_discovery_fuseki_integration --verbosity 2
python manage.py check
python manage.py makemigrations --check --dry-run
python -m ruff check <touched Python paths>
git diff --cached --check
```

| Run | Total | Passed | Failed or errored | Skipped |
| --- | ---: | ---: | ---: | ---: |
| Fresh pre-change full Windows baseline | 628 | 601 | 0 | 27 |
| Final focused PostgreSQL/Fuseki with Task 20A, Task 20B and v1 regressions | 357 | 357 | 0 | 0 |
| Separate live v1 curated parity suite | 9 | 9 | 0 | 0 |
| Final full Windows backend | 644 | 607 | 0 | 37 |

These final counts include the independent-audit closure below. The earlier focused run had 354 passes, and its standalone supplemental P02 probe passed once. The committed P02 integration test ran within the final 357 and is counted once there. The final full Windows run skipped 37 real-service opt-ins. The focused run covered 14 Task 20B and ten Task 20C skips, and the separate curated v1 run covered another nine. Four legacy live Fuseki probes remained skipped. The v1 strict/lenient probe added two successful read-only cases. Django reported no check issues and no migration changes. Targeted Ruff and staged whitespace checks passed.

## Repository, deployment and release boundary

Authenticated GitHub verified repository access and returned zero webhooks, workflows, main rules, checks and statuses. The repository contained no tracked CI workflow and the permanent checkout had no active local Git hook. Vercel returned zero linked projects and origin connections for the repository, with empty backend/frontend webhook inventories and team integrations. Both stable Production backend aliases pointed to `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` at handoff and again after verification. The separate frontend’s latest READY deployment was `dpl_3ZRjFCKRRtgn9q4e76gd3XXbhja6`.

The permanent checkout started at the accepted Task 20B revision. Its preservation snapshot recorded eight modified or untracked paths, two stashes, ignored configuration, the lockfile and the frontend dependency directory. All implementation and testing ran in the isolated worktree. Only the approved handoff documentation, Task 20C backend implementation/tests and this report are included in consolidation. The report commit is the documentation follow-up at the consolidated tip.

Task 20C establishes a verified development baseline. V2 stays disabled by default. Hosted deployments, shared PostgreSQL, the industrial and permanent validation graphs, and the running frontend were outside the write target. DIN/ISO engineering verification and production release remain separate checkpoints. Task 20D was not started.

## Focused independent-audit closure

The closure started from the consolidated Task 20C commit `4af9528948b793c66e91260f4716fff03eae1cce`. All 83 approved Git blob hashes still matched the three manifests. The changes are limited to the v2 evidence projection, the handling of explicit removals, the retrieval of declared type scope, and three repeatable integration tests.

### Legacy scope reconciliation

The baseline projection dropped historical Metal family geometry because the v2 registry correctly has no Metal family output fields. Generic tolerance was likewise omitted even when a confirmed single-type offering gave it a clear scope. The v2 adapter now checks the historical registry and the complete declared type set before projecting compatible evidence. RDFLib and Fuseki retrieve the same declared type context, including types other than the requested one. Both matching and Option B consume the reconciled projection. Unsupported measurements, ambiguous applicability, conflicting comparable bounds and unconfirmed evidence cannot satisfy a technical requirement. Conflicts affect the relevant field or bounding-box axis. The adapter does not infer a plain shaft's outer diameter from its historical principal diameter. The approved v2 projection omits principal diameter. V1 continues to use each independently declared value.

An explicit v2 removal is carried as internal null evidence only when a legacy source might otherwise reintroduce the capability. The original source records remain intact. Removal of one bounding-box component preserves its independently supported siblings. Removing and re-adding a selected Metal type does not restore the retired evidence. Removing a competing type does not make previously ambiguous generic tolerance eligible. The v1 public read and matching paths omit the internal removal metadata. No schema migration was needed.

| Case | Expected and observed on canonical PostgreSQL records, RDFLib, real Fuseki and the public v2 search |
| --- | --- |
| Confirmed bracket and bushing | The bracket matched the declared bounding-box axis and scoped generic tolerance. The bushing matched historical rotational exact diameter and family tolerance. Equal family/type duplicates were consistent. Option B returned actual limits. |
| Ambiguous block and plate | Classification still matched, with no inferred geometry or tolerance. Required ambiguous criteria yielded zero results. |
| Conflicting roller and gear | Classification still matched. Conflicting rotational diameter or gear module was omitted and failed the respective required criterion. The separate known gear tolerance remained usable. |
| Inferred and conditional collar evidence | Classification matched. Unconfirmed size and qualified tolerance were omitted and the required tolerance search returned zero. |
| Two legacy plain shafts | V2 matched the known outer diameter, kept the principal-only offering classification-searchable, and did not project or infer a v2 value from the legacy principal diameter. V1 matched each actual historical principal diameter independently. |
| Explicit component, field and type removal | The removed axis, box and tolerance failed as required criteria. A nonremoved axis was still present after the partial removal. Re-selecting bracket did not recover its removed fields. Historical canonical source records and the v1 offering read preserved the original declarations. |

The tests are `test_legacy_geometry_tolerance_conflicts_and_plain_shaft_parity` and `test_legacy_projection_removal_does_not_restore_historical_evidence` in `backend/tests/test_task20c_v2_discovery.py`.

### Repeatable P02

`test_p02_immediate_authoritative_discovery_after_each_registration` iterates the sixteen pinned provider fixtures. It requires HTTP 201 and a distinct current PostgreSQL/Fuseki revision, then submits the paired consumer request before the next registration. It requires HTTP 200, validates the response schema, compares the complete approved response, and verifies that the authoritative revision stayed unchanged during that search.

The final real-target run recorded these 16 publication/search pairs and the scope and removal revisions.

```text
P02 201 -> 200 example_bevel_gear c7557265f295b726a134c18d5507936ffd24d5e88f43131a39200a9c68fde55a
P02 201 -> 200 example_block f41570fcf123f48c3322727d827cfd5ee8890b3a8d1e5bba64a0aad93f275396
P02 201 -> 200 example_bracket 4e47047427570edd553c49c0240563c8c107c289237eddd8100ba7a3e7323c10
P02 201 -> 200 example_bushing 6d2a0eefa5a33afed3c2830c2884aaf7540faf860c0b10d29cd91ed6c63a9a80
P02 201 -> 200 example_collar 982837ea8dd2d400643681b24cdea1f9f485213f7cd844a76600cc824ce7d7a8
P02 201 -> 200 example_crown_gear ca24f7fcb1c58b480a7be6d16a1c3dab72b2cd77b9a09a6a3e53794cdb35cc29
P02 201 -> 200 example_helical_gear d586dc223be98e2b3232eb31d3e66912509d3ea2d7e9185be60028c0c63af17c
P02 201 -> 200 example_hollow_shaft f9feed7dbdff34d9eab2a66b558ffb6a3552fb7282ecac703b4f69a93535a68c
P02 201 -> 200 example_plain_shaft 748e397ad522dd41aac5ce44b2334a4cf1750868deaad860ef2e6e3d865b32dc
P02 201 -> 200 example_plate c2b6db32e850dfdb1e10ebd3799f5cb95251707a2177e9ae6894960ede5bb683
P02 201 -> 200 example_roller 6b663c5c407762c268352a3a5eed27cf70ba1e8c13de7136705a07a094532ee1
P02 201 -> 200 example_splined_shaft b65119bf261d92ced1b0d1517b962a653c80c0c62900925a087000cdc5ba8ed3
P02 201 -> 200 example_spur_gear 302248eb58404002b56c76eae5371c01a532dfc45a0e93f9e59a31d635afe588
P02 201 -> 200 example_stepped_shaft 07c6f4edc196c9807f3ed2aea766834d69d8431be3722533c5741409f2844acb
P02 201 -> 200 example_worm_gear c3b650b295b18d720faeab7fe8c1236dd5362efd0118a789f1a0cb0d30cee20b
P02 201 -> 200 example_worm_shaft 320219851f1eaffa21d870fb79c9a9775be5c460305db64de55065e97b826761
20C audit scope parity revision a606405870e5b87462342925f52a4b739befbe56e84cf17bd7fcc906a7de74d1
20C audit removal revisions a606405870e5b87462342925f52a4b739befbe56e84cf17bd7fcc906a7de74d1 -> ce9b423c13008b21a3c485beb37fe7335eab606eb8f47da662507787bfc1e20b -> d4af5cf2a7794102dcbbff07953235620efa20673de3cf0807fa14aee69948c8 -> 17b4792643e3291a3b85287ab709d3d9ad027ab53737ba5137a72b1330a5b06a
```

### Verification and consolidation safeguards

The final real-target suite used the module list already recorded above with `MDC_TEST20B_REAL=1` and `MDC_TEST20C_REAL=1`. PostgreSQL 16.16 and Fuseki 5.1.0 were new, task-owned containers on an internal network, with temporary storage, no shared mounts and no host port mappings. PostgreSQL's base database had no public tables before Django created its test database. All three Fuseki datasets were empty before fixtures, required authentication at Graph Store, and rejected anonymous PUT with HTTP 401. Only the separate v1 dataset was seeded with the pinned 681-triple Turtle. The other datasets received synthetic records through the existing test architecture. The task containers, network and credential files were removed after the run. The four existing Docker services remained running.

| Command | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| `python manage.py test` with the above focused modules and both real opt-ins | 357 | 0 | 0 |
| `RUN_SERVICE_DISCOVERY_FUSEKI_TESTS=1 python manage.py test tests.test_service_discovery_fuseki_matching_alignment tests.test_service_discovery_fuseki_integration --verbosity 2` | 9 | 0 | 0 |
| Windows SQLite full suite, `python manage.py test tests` equivalent via the sanitizing launcher | 607 | 0 | 37 |

Of the 37 skips in the full isolated Windows suite, 33 passed in the separate live runs (14 Task 20B, 10 Task 20C and nine curated v1). The four original legacy live probes remained skipped in the final suite.

Django system checks, migration dry run, Ruff on all changed Python files and Git whitespace checks passed. The initial focused runner left the Task 20B endpoint variables empty. No Task 20B fixture writes ran during those setup failures. The final focused run explicitly pointed Task 20B at its dedicated dataset and all 14 real lifecycle tests passed. The full Linux run reached the existing Windows-specific path assertion. An initial Windows runner also omitted subprocess-local dependency configuration and four automatically selected legacy probes reached the default local Fuseki endpoint with SPARQL SELECTs. Those probes performed no writes and those results were excluded from acceptance evidence. The final Windows run used an isolated virtual environment with all four Fuseki endpoints explicitly empty.

GitHub confirmed administrator/push permission, zero webhooks, zero Actions workflows, and zero rules on both target branches. There was no active local hook or tracked CI workflow. Vercel returned zero linked Git projects or origin connections for the repository, and no project webhooks or team integrations. Both stable backend aliases still pointed to `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` at preflight. The latest frontend deployment was `dpl_3ZRjFCKRRtgn9q4e76gd3XXbhja6`. The permanent checkout preservation snapshot matched the accepted baseline, including eight modified or untracked paths, the ignored configuration and dependency directory, and both stashes.

Implementation commit `5481a863be0b75349375449f996cce8d6fef6209`. This remains a development-only baseline with the v2 feature flag disabled by default.
