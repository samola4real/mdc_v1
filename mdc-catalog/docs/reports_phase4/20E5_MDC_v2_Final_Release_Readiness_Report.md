# Task 20E.5 — MDC API v2.0 final release readiness

**Outcome** `PREPARATION_COMPLETE — OWNER_DECISIONS_AND_HOSTED_VERIFICATION_PENDING`

**Decision** Keep Stage B in place. Production release remains blocked. The local package can start the accepted candidate with production-profile settings and run the verified v2-compatible recovery command. The effective hosted configuration, live catalogue pairing, exact future Vercel artifact and owner policies still need evidence. [Decision register](20E5_Release_Decision_Register.md) · [Artifact manifest](20E5_Release_Candidate_Artifact_Manifest.md) · [Controlled release and recovery runbook](20E5_Controlled_Release_and_Recovery_Runbook.md)

## Provenance and contract package

- **Repository and branch** `samola4real/mdc_v1`, `phase4/task20e5-final-release-readiness`
- **Date** 7 December 2026, Europe/Helsinki
- **Exact runtime candidate source** `d288f70330d25473f9648b61f62d2cbe182eb81b`, tree `90515e7d8beee8617a06a7286aff4c30e8a1ae9f`, last runtime implementation `30360798e7338a38fc56b2181c78485386f2c3ce`
- **Approved prompt** `f1b9cba9ec924d138344801e0d72b420a151c513`, direct prompt-only child of the candidate. The report commit is the task branch commit adding these four documents.
- **Accepted OpenAPI baseline** `0035f4f142230477f8c0bff72354e846de5c92d9`
- **Main** `79a432aac1585111c0bc8f344014914b480621fa`. It is an ancestor of the candidate. The 45 changed paths cover cumulative backend implementation, tests, contract revision materials and reports. The current eight permanent-checkout change paths do not overlap this diff, including case-insensitive directory prefixes. A fresh overlap and permission check will be required if consolidation is authorized.

| Marketplace file | Verified SHA-256 |
| --- | --- |
| Original `MDC_v2_Marketplace_Developer_Package.zip` | `a398386cbbb01677e93055c5a1725661d033d6ea91d9372a675a932c9384f4e4` |
| Successor `MDC_v2_Marketplace_Developer_Package_20D1.zip` | `411dee9367b313055fdfd0638e2eccd6317b19f772f7116de43d16635830562f` |
| `03_OpenAPI_v2.0.1.yaml` | `0f109c8824d9827d88627787b587419b19a7486a72b329ab6afd95663326c9e3` |

Both ZIPs contained the same 78 unique member names and passed CRC checks. 77 payloads were byte-identical. The only difference was `03_OpenAPI_v2.0.yaml` in the archive, whose successor bytes match the versioned YAML. The document is OpenAPI 3.1 with `info.version` `2.0.0-design`. API negotiation remains `2.0`. Use the 20D.1 successor ZIP and its OpenAPI document for Marketplace development. Publication validation is read-only and has no conflict response, while registration retains duplicate identity 409. This is the contract handoff, with no live v2 base URL approved. [Successor package](../contracts_v2/Marketplace/revisions/20D1/MDC_v2_Marketplace_Developer_Package_20D1.zip) · [Revision notes](../contracts_v2/Marketplace/revisions/20D1/README.md) · [Baseline manifest](../contracts_v2/03_Baseline_Manifest.md)

### Evidence carried forward

| Source | Accepted scope used in this dossier |
| --- | --- |
| Implementation plan, traceability, template, internal design, matching and acceptance plan, Marketplace API specification and manifests | Dependencies between negotiation, canonical evidence, strict full technical matching, Option B, trusted boundary and verification. Same-system integer semantics are technical acceptance only. Exact DIN/ISO applicability remains a release gate. |
| 20D and 20D.1 | Integrated fixtures, trusted service checks, v1 coexistence and reconciled contract package. Ownership proof is outside the token boundary. |
| 20E, 20E.1 and 20E.2 | Read-only hosted baseline, owner decisions and limitations, Stage B incompatibility after persisted v2 and six operation-level recoveries. |
| 20E.3 and 20E.4 | Complete v2 projection while public v2 is off, exact marker and settled retries. Independent audit exposed a mixed-generation import during hydration and documented the late-receipt observation point. |
| 20E.4.1 | Import restricted to disconnected offline bootstrap with no retained history. Authoritative reads use one read-only repeatable-read snapshot and fresh outside checks. Previously verified 401 focused, 9 real v1 and 618 Windows passes with 63 skips remain accepted evidence, separate from this run. |

[Implementation plan](../contracts_v2/01_Implementation_Plan.md) · [Traceability](../contracts_v2/02_Acceptance_Traceability.md) · [Template](../contracts_v2/04_Codex_Report_Template.md) · [Design](../contracts_v2/Internal/01_Implementation_Design.md) · [Matching specification](../contracts_v2/Internal/12_Internal_Matching_Specification.md) · [Acceptance plan](../contracts_v2/Internal/13_Acceptance_Test_Plan.md) · [API specification](../contracts_v2/Marketplace/02_API_Specification_v2.0.md) · [20D](20D_MDC_v2_Integrated_Acceptance_Report.md) · [20D.1](20D1_OpenAPI_Contract_Reconciliation_Report.md) · [20E](20E_MDC_v2_Controlled_Backend_Release_Report.md) · [20E.1](20E1_MDC_v2_Release_Blocker_Remediation_Report.md) · [20E.2](20E2_MDC_v2_Independent_Audit_Report.md) · [20E.3](20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Report.md) · [20E.4](20E4_MDC_v2_Independent_Audit_Report.md) · [20E.4.1](20E41_MDC_v2_Authoritative_Catalogue_Consistency_Remediation_Report.md)

## Hosted target and public read-only observations

Authenticated Vercel metadata confirmed team `mdc19` (`team_I4nYKNWyc91uzbkoYpRIWk08`), Python framework project `maasai-mdc-v1` (`prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j`), no connected Git repository, and no explicitly configured project root/build/install/output command in the returned metadata. Project Node setting is `24.x`. It provides no evidence of the deployed Python runtime version. Project protection metadata shows SSO enabled with `all_except_custom_domains` and password protection configured. The active public/protected alias behavior was tested separately.

| Alias or deployment | Fresh result |
| --- | --- |
| `maasai-mdc-v1.vercel.app` | Maps to `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh`. Anonymous health HTTP 200. Catalogue filters HTTP 200, v1, eight certifications. Supplying the v2 header still returned v1 HTTP 200, consistent with the older API. Read-only Module 4 search HTTP 200, v1, three results with no warnings on confirmation. |
| `maasai-mdc-v1-mdc19.vercel.app` | Same deployment ID. Anonymous GET health and filters HTTP 302, search HTTP 401. Protected application response was not accessed. |
| Stage B `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` | Current, READY, production, CLI-sourced. Immutable deployment hostname `maasai-mdc-v1-4vu4und67-mdc19.vercel.app`. Historical accepted source `ff025fd7b0b9d411cabd7a08f78362767562f6ee`, Python 3.12 and 204 source files verified during Stage B. |
| R3 `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it` | Retained READY, production, CLI-sourced. Recorded immutable hostname `maasai-mdc-v1-3983zl26a-mdc19.vercel.app`. The connector's rollback-candidate listing was forbidden and the rollback-alias query returned no aliases. Eligibility for either artifact in a future window remains unknown. |

**Live comparison requires reconciliation.** The current public Module 4 result count is three, compared with one at the 30 November Stage B cutover for the same technical requirements. It repeated as three with an independent request ID on 7 December. The stable deployment ID matches the accepted record. The observations do not establish which catalogue revisions or records account for the difference and do not establish a matching defect. The catalogue owner must attest the current expected eligible set and authorize exact read-only aggregate and graph-revision checks before using this probe to approve parity. Local nine-case v1 parity concerns the isolated accepted fixture. [Stage B sanitized comparison](assets/task16f-final-production-release/stage-b/production-promotion.json) · [Stage B source and build](assets/task16f-final-production-release/stage-b/deployment-and-integrity.json) · [R2 pairing](16F-R2_MDC_Production_Fuseki_Endpoint_Rebinding_and_Service_Discovery_Recovery_Report.md) · [R3 pairing](16F-R3_MDC_Permanent_Cloudflare_Named_Tunnel_Docker_Deployment_Report.md)

The connector returned names and target metadata with decryption disabled. It did not establish effective values, deployment-scoped overrides, which integration credentials were actually in scope, current migration state, or effective build/root settings. Installed CLI 48.9.2 reported no existing authentication, so no additional authenticated CLI metadata or protected application check was obtained. No settings/protection change was made. For future authorized access, the Vercel owner must confirm read-only deployment access, rollback eligibility, credential custody and exact redacted target attestation. [Vercel protected access](https://vercel.com/docs/cli/curl)

### Effective setting attestation

“Stage B” entries use accepted historical evidence and fresh project-level name presence. Except for public route behavior, current deployment values remain unknown. Candidate off-state and future v2 columns are recommendations for named-owner approval. The isolated production-settings rehearsal deliberately enabled synthetic lifecycle publication and sync on the dedicated targets to verify all routes; an effective hosted write barrier is a separate gate.

| Setting/identity | Active Stage B evidence | Candidate off-state target | Future public v2 target |
| --- | --- | --- | --- |
| `MDC_API_V2_ENABLED` | Name absent at project level. Public header probe returned v1 on Stage B. | Explicit false, 12 routes fail closed once authenticated/gated as applicable. | True only by separate approved activation. |
| `MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED` | Name absent from project inventory. Guard exists in candidate. | False with operational-role and worker exclusion controls. | False, same controls. |
| `MDC_DEMO_API_ENABLED` | Named for Production/Preview, off historically. | False. | False. |
| `MDC_PROVIDER_PUBLICATION_ENABLED` | Named for Production/Preview, true historically. | False for protected staging by default plus independent ingress/data barrier. Any off-state live legacy write allowance requires separate access approval. | Enable only for approved lifecycle policy; otherwise keep verified barrier. |
| `MDC_PROVIDER_VALIDATION_ENABLED` | Named for Production/Preview, true historically. | Use approved trusted read policy. Default production profile false. | True only for approved read-only validation access. |
| `MDC_CATALOG_SYNC_ENABLED` | Named for Production/Preview, true historically. | Paired isolated target; enable only approved rehearsals or exact graph preparation. | True with approved target and recovery policy. |
| `MDC_CATALOG_AUTO_SYNC_ENABLED` | Preview project name only, true in historical Stage B deployment overrides. | Verify intended v1 authority and freeze other writers. Decide separately for each isolated/operational deployment. | True for authoritative v2, with no stale fallback. |
| `MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED` | Named for Production/Preview, historically false. | Recommend true; approve v1 access transition. | True, with approved trusted intermediary and protected credential path. |
| `MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED` | Named for Production/Preview, historically false. | Recommend true where permitted writes are exercised. | True with authenticated actor derivation upstream. |
| `MDC_PROVIDER_CONCURRENCY_REQUIRED` | Named for Production/Preview, historically true. | True. Verify ETags and both headers. | True. |
| `MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN` | Production name exists. Actual injection/rotation unknown. | Exact approved server-only custody, revocation and no browser exposure. | Same, with owner-approved authorization and direct access proof. |
| `MDC_CATALOG_SYNC_PROCESSING_LEASE_SECONDS`, `FUSEKI_TIMEOUT_SECONDS`, `FUSEKI_SYNC_TIMEOUT_SECONDS` | Read timeout name listed in both targets. Historical two 10-second timeouts. Lease value unknown. | Source defaults 900/10/10 seconds. Attest effective values and retry timeout budget. | Same reviewed values or explicitly approved overrides. |
| `DATABASE_URL`, migrations | Name in both targets. Historical Neon project `mute-cell-38148661`, branch `br-wild-haze-aej09lb1`, database `mdc_validation`. Exact current identity and migration state unknown. | Dedicated approved database and migration inventory. No shared staging writes. | Exact owner-attested database and deployment pairing, no unapproved migrations. |
| `DJANGO_SETTINGS_MODULE`, `DJANGO_SECRET_KEY` | Both names in Production/Preview. Production profile historically used. | Verify `config.settings_production`, debug off, secrets present in separate custody. | Same. |
| Hosts, CORS, CSRF, headers, cache | `DJANGO_ALLOWED_HOSTS` named in both. CORS/CSRF effective settings unknown. Stage B public and protected aliases differ as above. | Approve exact hosts/origins, API auth boundaries and SSL/proxy/cookie/HSTS settings. Verify `Vary`, private cache and `ETag` exposure. | Confirm same approved policy, version-separated ETags and no unauthorised Origin/actor handling. |
| Fuseki endpoints and credentials | Query endpoint name in Production. Graph Store and credentials absent from returned project names. Historically deployment-scoped `https://fuseki.maasai-mdc.com/mdc_validation/sparql`, `/data?default` and Basic auth. | Pair isolated endpoints and intended default graph; approve credential custody. Query URL alone cannot establish write binding. | Verify exact paired operational graph, access, revision, full projection/read-back and idempotent recovery. |
| Runtime platform, security profile and build | Stage B ready and CLI-sourced. Historical Python 3.12. Effective build/config manifests and rollback eligibility not attested. | Exact protected build and dependency evidence, synthetic or owner-approved scoped settings with barrier. | Same validated environment for the actual activation deployment. |

[Source defaults](../../backend/config/settings.py) · [Production profile](../../backend/config/settings_production.py) · [Historical Stage B overrides](assets/task16f-final-production-release/stage-b/deployment-and-integrity.json)

## Readiness gates and operator decisions

| Gate | Result and evidence grade | Exact owner action |
| --- | --- | --- |
| A source, 83 pinned artifacts, successor package and consolidation plan | PASS, independently verified hashes and ancestry. | Operator's separate G0 approval and fresh storage, workspace and trigger check before moving main or local checkout. |
| B Marketplace caller, ownership, access and auth | UNKNOWN, source-confirmed MDC boundary and local token evidence only. | Marketplace/MDC security owners approve custody, identity/actor, resource ownership, cross-tenant admin, direct ingress, v1 access and validation/detail reads. Supply real intermediary enforcement evidence. Scope changes separately if current enforcement is missing. |
| C DIN/ISO scope | UNKNOWN, contract-confirmed provisional semantics. | Qualified engineer supplies editions, in-scope domain/order/geometry and evidence, plus approved comparability. Unavailable experts or an unenforceable restriction keep v2 activation blocked. |
| D lineage and exact authoritative preparation | UNKNOWN, report-derived pairing and local snapshot guards. | Data/Fuseki owners attest exact migration/schema/graph, lineage, roles, history preservation and freeze. Reconcile live Module 4 count via separately authorized read-only evidence. Approve exact graph preparation later. |
| E deployed settings and rollback eligibility | UNKNOWN, alias IDs and READY verified, current values and eligibility unverified. | Vercel owner documents effective redacted settings, source/runtime resolution, access and eligible immutable rollback artifact. Blocks hosted G1/G3/G4 decisions. |
| F retained local artifact and recovery / hosted build | PASS for local artifact and recovery, independently verified locally. Hosted exact build UNKNOWN. | Assign named custodian and durable backup. Verify exact supported hosted builder and pins under separate staging authorization. |
| G runbook / exact staging, promotion and activation authority | PASS for documented phased procedure. Exact staging environment, write barrier and approval remain UNKNOWN. | Operator plus release/security/data owners name exact phase, deployment/artifact, target, settings, permitted writes and rollback conditions. No premise authorizes the next phase. |

The minimal operator packet is to assign Marketplace identity/authorization, qualified manufacturing, catalogue/Fuseki, Vercel and artifact owners. Ask each for the decision and evidence in the linked register. Approve individual execution phases only after their prerequisites pass. Preserve the service token on approved servers, withhold broad gear-quality release until qualified applicability is verified, and treat owner-approved exact read-back and v2-compatible forward recovery as required before live activation. [Decision fields](20E5_Release_Decision_Register.md#owner-response-fields) · [Approval sequence](20E5_Controlled_Release_and_Recovery_Runbook.md)

## Rehearsal and preservation

### Rehearsal from extracted runtime bundle

| Evidence | Actual outcome |
| --- | --- |
| Synthetic production-profile WSGI | Started with HTTPS enforcement, debug off, API v2 off, bootstrap off. `check` passed. `makemigrations --check --dry-run` detected no changes. Existing migrations applied only inside the private local rehearsal. |
| API v2 disabled | 12 explicit versioned operations returned 400 using valid trusted route prerequisites. No canonical record, publication or outbox changed from rejected requests. Legacy health, filters and authoritative discovery returned 200. Exact v2 projection marker validated at empty watermark `a606405870e5b87462342925f52a4b739befbe56e84cf17bd7fcc906a7de74d1`. |
| Auth and candidate v2 | Rejected missing/wrong service token (401), missing actor (400), absent/stale ETag (428/412), untrusted direct v1 PATCH (401), untrusted detail/validation (401). Trusted validation returned 200. Trusted registrations returned 201, with exact approved spur-gear Option B and a distinct unrelated control provider. |
| Real Graph Store rejection and recovery | An intentionally wrong task-only password caused genuine Graph Store transport failure after provider PATCH committed. Receipt was 503 `publication_pending`. Stale discovery returned 503. The canonical change was applied once. With the valid task credentials restored, the packaged management command recovered original ID `d8371f69-2d8e-40e2-8370-993255840e09`. A second call returned one no-op. Unrelated provider, offering and certification snapshots and relevant original event IDs stayed unchanged. |
| Recovered state | Revision moved from `bc9330f874fb8a276c257af968d1721c6645724b43c4344d6a8cc89f04b34d10` to `e2d6c20fd83c3fbc55751e2c7e9c8afae9a2017138c74f1c35737332cc4a86da`; authoritative body reflected the update and the graph had a singleton 2.0 marker. A fresh anonymous Graph Store session returned 401. The read-only rollback guard counted 3 persisted v2 publications including 1 unsettled before recovery and blocked Stage B. |
| Representative settled-marker failure | Under actual malformed/missing/conflicting/stale marker/revision challenges, settled v2 no-op failed closed without mutation. Restored valid graph allowed no-op at `571a959cf9a3c82d13a74c9da8b2daa13c94cb38b47ed1d1e0ef79272d694447`. |
| Nonempty v2-off projection | Existing approved test rebuilt the graph with both Option B business values and teeth intact while v2 was off. v1 stayed exact, then v2 served the full body without a second rebuild at `29eb4e6caf9c92ba611f2b6d5c3b5174b218b6bf5e002b4ae47482dbd2c330d2`. |

| Packaged runner | Collected | Passed | Failed | Errors | Skipped | Expected failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Synthetic WSGI and original-UUID recovery script (one assertion-based scenario) | 1 | 1 | 0 | 0 | 0 | 0 |
| Focused candidate suite, including 6 contract tests | 11 | 11 | 0 | 0 | 0 | 0 |
| Dedicated curated v1 parity | 9 | 9 | 0 | 0 | 0 | 0 |

The first setup exposed a task-only Fuseki tmpfs permission issue. The empty container was replaced with the correct tmpfs mode and the read-only identity check repeated. The first scripted rehearsal reused an authenticated HTTP session for an anonymous follow-up. The final clean run used an independent credential-free session and verified 401. No runtime source, archived package or accepted test changed during those corrections.

```text
# From retained bundle, production profile, synthetic private targets
python /tmp/audit/rehearsal.py
python backend/manage.py sync_service_discovery_catalogue --publication-id d8371f69-2d8e-40e2-8370-993255840e09
# The preceding management command ran twice inside the script, first settlement then no-op.
# From extracted mdc-catalog/backend, isolated test-only flags MDC_TEST20E1_REAL, MDC_TEST20E3_REAL, MDC_TEST20C_REAL on.
python manage.py test --verbosity 2 \
  tests.test_task20d1_openapi_contract \
  tests.test_task20e1_release_blockers.Task20E1RealTests.test_disabled_v2_rebuild_prepares_complete_authoritative_graph \
  tests.test_task20e1_release_blockers.Task20E1RealTests.test_contract_selection_matrix \
  tests.test_task20e1_release_blockers.Task20E1RealTests.test_guard_uses_read_only_postgres_and_fails_closed \
  tests.test_task20e3_semantic_projection.ProjectionPublicationRealTests.test_settled_v2_noop_refuses_corruption_without_mutation \
  tests.test_task20c_v2_discovery.Task20CRealDiscoveryTests.test_p02_immediate_authoritative_discovery_after_each_registration
# 11 in 9.375s, OK.
# Dedicated 681-triple v1 graph and RUN_SERVICE_DISCOVERY_FUSEKI_TESTS=1
python manage.py test tests.test_service_discovery_fuseki_matching_alignment tests.test_service_discovery_fuseki_integration --verbosity 2
# 9 in 3.932s, OK.
```

The packaged contract checks verified all 83 approved original reference blobs, the 145 schemas, 21 embedded examples and successor ZIP/hash. The immediate P02 test validated all 16 exact approved responses before the next registration. Suite counts above do not add P02 fixtures to the 11 test-method count. [Contract test](../../backend/tests/test_task20d1_openapi_contract.py) · [P02 sequence](../../backend/tests/test_task20c_v2_discovery.py#L434)

<details>
<summary>All 16 isolated publication and discovery revisions</summary>

| Fixture | Registration → immediate exact discovery | Current revision |
| --- | --- | --- |
| `example_bevel_gear` | 201 → 200, exact body | `6e4a94ed1fc403b12ee2ed5888c0549ef50c32b1f19720646aa7332075193d02` |
| `example_block` | 201 → 200, exact body | `374b6219ef7e90e3b0c1276f923c391c457299b5dcac90b070d22f5b453ab6fa` |
| `example_bracket` | 201 → 200, exact body | `d9f85d439db4f9ba6cc15b99c7baabc3051102faf31e4a7eee5f0beb75da0aa4` |
| `example_bushing` | 201 → 200, exact body | `b31c81d160ca06c44d98f546a381018864efd81920ca439492b83c42c7b64f76` |
| `example_collar` | 201 → 200, exact body | `3dc79ade57440c1ffd71146e93c0094277faf58e4e258609ed9c3a39f68408d3` |
| `example_crown_gear` | 201 → 200, exact body | `3faefd5414753dbe3d9448664b305a3dd5896abfe45409f09ddb16a61722b83d` |
| `example_helical_gear` | 201 → 200, exact body | `b4ddcc5eca64d7ef45f172dc1b581bac3a3ebf5137901883fd731e5399698b8b` |
| `example_hollow_shaft` | 201 → 200, exact body | `10a30ae620885c9067bfa54b2eadf1704b5caa15fc75a8b2001874cb8756f5b4` |
| `example_plain_shaft` | 201 → 200, exact body | `1c0e4fe9013ab59f797a97259b678de84b5a2a29f9b3cdc5e4fc24db1126644a` |
| `example_plate` | 201 → 200, exact body | `3352e02105631ba73a0a80e021930c5ef6c853b3aa1c1f5e82cbc146b616f06d` |
| `example_roller` | 201 → 200, exact body | `d3006de87d4a722c8a3b7f584926fecb28c824512843757dd55367c89c2e0a0a` |
| `example_splined_shaft` | 201 → 200, exact body | `266e1059512ebb9d784309e14b2dbf7f059aa48428f0b1dabe634beaeb50cc26` |
| `example_spur_gear` | 201 → 200, exact body | `1ed72523a0a493d8fa48d5c3cd53e3c3e32ee488d3f83794907c5b4a0f58286b` |
| `example_stepped_shaft` | 201 → 200, exact body | `4491c049134fd00facdbf8d7421b4f5b67db14f8f62f991792170af71a9ec672` |
| `example_worm_gear` | 201 → 200, exact body | `6a693fb30e4a58737ca498c4ba8c23d32f452a86266b5bd25bf76128afced235` |
| `example_worm_shaft` | 201 → 200, exact body | `e391aba261aa0c98277972984f4ba4bb0698f66bff61000cfe3af8c5862e14f6` |

</details>

The private Docker network ID was `286e5b4f3e1d86006c69d4f6871aba87d992ab9e373486afc425365060ee93cf` with `mdc.task=20e5`. It had only the two verified services and the ephemeral runner during tests, no published ports, and task-only tmpfs. PostgreSQL 16.16 was `5e1d36b8d0d52938dfc465239aa6b56193ffad428daaa74e32dac69a1732cd7d` (image `sha256:f2f98726820d0342055351c6e9d36e705f5bfffb3dd53ff556325114b08afb6d`). Fuseki 5.1.0 was `75d03ca7e8c91ed08251ac827d7a2abdb60d5789e006cf34071a4c21d3ecc7b5` (image `sha256:b1d0c96f19adddef417520184471ac816cf36c6e72936a88ea02b29f4305929a`). Task DNS and legacy test aliases resolved solely to `172.19.0.2` and `172.19.0.3`. PostgreSQL read-only check showed no public tables and no Django test database before writes. All five task-owned Fuseki datasets were empty with unauthenticated Graph Store HEAD 401. No shared URLs or credentials were used.

The task Git change consists only of this report, `20E5_Release_Decision_Register.md`, `20E5_Release_Candidate_Artifact_Manifest.md` and `20E5_Controlled_Release_and_Recovery_Runbook.md`. Main and the accepted branches were preserved. The permanent checkout fingerprint matched the previous verified state, including eight modified/untracked paths, diff hashes, sampled ignored config and lockfile, dependency-directory identity and both stash heads. Authenticated checks before publication showed zero GitHub repository hooks, Action workflows, rulesets and branch rules, zero active local push hooks, push permission on the dedicated branch and no Vercel Git-linked projects for the repository in `mdc19`.

The task did not deploy, promote aliases, change infrastructure or hosted settings, write shared PostgreSQL/Fuseki, change code/contracts/tests/locks or activate hosted v2. It did not consolidate main, touch the permanent checkout or initiate Task 20F. Both temporary services and their network and credential files were removed by exact ID and path. The original industrial Fuseki and existing validation Fuseki, route filter and named tunnel connector were still running under their existing IDs. The verified local artifacts and sanitized repeatable rehearsal scripts were retained.

[Approved prompt](../prompts_phase4/20E5_MDC_v2_Final_Release_Readiness_Prompt.md) · [Vercel build and promotion behavior](https://vercel.com/docs/deployments/promoting-a-deployment)
