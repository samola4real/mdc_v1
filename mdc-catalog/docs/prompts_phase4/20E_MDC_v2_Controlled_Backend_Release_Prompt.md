# Task 20E — MDC API v2.0 Controlled Backend Release

**Task mode authorised by the operator at this stage: read-only release preflight and preparation of a controlled release dossier.** This prompt does not authorise a production deployment, production environment-variable change, API v2 activation, database migration, provider write, Fuseki graph write, alias promotion or rollback. Those actions require a separate, exact release approval from the operator after reviewing the preflight report.

**Repository:** samola4real/mdc_v1  
**Task branch:** phase4/task20e-controlled-backend-release  
**Prompt:** mdc-catalog/docs/prompts_phase4/20E_MDC_v2_Controlled_Backend_Release_Prompt.md  
**Report:** mdc-catalog/docs/reports_phase4/20E_MDC_v2_Controlled_Backend_Release_Report.md

## 1. Objective

Prepare the accepted MDC API v2.0 implementation for a controlled backend release. Establish the exact release candidate, deployment target, configuration requirements, authoritative PostgreSQL/Fuseki readiness, security boundary, backward compatibility, rollback conditions and read-only v1/v2 smoke evidence.

This is a release-readiness and gated-release task, not a new API implementation. Do not redesign the contract, matching engine, provider lifecycle or Marketplace integration. Do not confuse API v2.0 with API v1.0. API v1.0 remains the default when no version is explicitly selected; API v2.0 is selected through the existing contract-version mechanism on the existing endpoint paths. Do not create /api/v2 or restore /api/v1 routes.

The approved Phase 3 implementation plan defines the 20E exit gate as: verified target/artifact, authorization, authoritative visibility, rollback criteria and stable v1/v2 smoke. It explicitly requires exact release approval and prohibits implicit promotion.

## 2. Authoritative baseline and current repository state

Use the accepted Task 20D/20D.1 state, not the current main branch by assumption.

The read-only repository inspection on 6 December 2026 found:

- GitHub main: 79a432aac1585111c0bc8f344014914b480621fa (Task 20C head).
- Task 20D branch: phase4/task20d-integrated-acceptance, head 7c1222c7cbcedb323db3312c03007277fdebc710.
- Task 20D.1 branch: phase4/task20d1-openapi-reconciliation, head 0035f4f142230477f8c0bff72354e846de5c92d9.
- Task 20D is three commits ahead of main and not behind it.
- Task 20D.1 is six commits ahead of main and not behind it. It is a descendant of the Task 20D branch and contains the Task 20D integrated-acceptance work plus the Task 20D.1 OpenAPI reconciliation.
- The Task 20D report initially recorded PARTIALLY ACCEPTED because the original OpenAPI advertised HTTP 409 for read-only provider-publication validation. Task 20D.1 corrected this documentation discrepancy and explicitly states that Task 20D is accepted cumulatively.
- Neither Task 20D nor Task 20D.1 has yet been consolidated into main at the time of this inspection.

Recheck all branch heads and ancestry at execution time. Do not assume these SHAs remain current. The Task 20E branch was prepared from the accepted Task 20D.1 head above so it retains the accepted implementation and documentation revision.

### 2.1 Required contract and package

The API contract remains **2.0**. Task 20D.1 is an OpenAPI documentation revision, not an API contract-version change:

- Use mdc-catalog/docs/contracts_v2/Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml for the corrected successor OpenAPI document.
- Use the versioned Marketplace package at mdc-catalog/docs/contracts_v2/Marketplace/revisions/20D1/MDC_v2_Marketplace_Developer_Package_20D1.zip.
- The OpenAPI document remains OpenAPI 3.1.0 and its info.version remains 2.0.0-design. Do not describe the API contract as version 2.0.1.
- Successor OpenAPI SHA-256 recorded in the manifest: 0f109c8824d9827d88627787b587419b19a7486a72b329ab6afd95663326c9e3.
- Successor 78-entry Marketplace ZIP SHA-256: 411dee9367b313055fdfd0638e2eccd6317b19f772f7116de43d16635830562f.
- Original 78-entry Marketplace ZIP SHA-256: a398386cbbb01677e93055c5a1725661d033d6ea91d9372a675a932c9384f4e4.
- The successor package preserves all 78 entry names and changes only the OpenAPI payload; the other 77 entry payloads were verified byte-identical.

Verify the actual files and checksums from the branch. Do not edit the original approved contract, original OpenAPI, JSON Schema bundle, examples, vocabularies or successor package during this task. If a mismatch is found, stop and report it.

### 2.2 Existing acceptance evidence

Task 20D reported:
- 361/361 focused real PostgreSQL/Fuseki tests passed.
- Nine live curated v1 parity tests passed.
- Final full Windows backend suite: 648 total, 608 passed, zero failed/errored, 40 skipped.
- Of those 40 skips, 36 passed separately against real targets (14 Task 20B, 10 Task 20C, three Task 20D and nine curated v1 checks); four older legacy live probes remained skipped with legacy endpoints explicitly disabled.
- Django system checks, migration dry-run, Ruff, Node syntax, OpenAPI validation and Git whitespace checks passed.

Task 20D.1 reported:
- Six new OpenAPI contract tests passed.
- One existing Task 20D contract test passed.
- One existing real-target Task 20D trusted-boundary test passed.
- All 145 component schemas matched the JSON Schema bundle; local references and 21 embedded examples validated; the external OpenAPI 3.1 validator returned OK.
- The full 648-test suite was not repeated for the documentation/test-only amendment.

These are historical accepted results, not proof that the currently checked-out candidate or production deployment has just been tested. Re-run the release-relevant checks against the exact candidate and report actual output. Never fabricate or combine test counts.

## 3. Current authorization and strict no-go boundary

The operator has authorized Task 20E preparation and release-readiness work. The operator has **not** supplied the exact production release authorization required by the implementation plan.

Therefore, the work permitted now is:

1. Read-only source, branch, Vercel, configuration and deployment inspection.
2. Isolated local tests and non-production verification using exclusively task-owned disposable resources.
3. Read-only production health and API smoke requests, where safe and already authorized.
4. Preparation of a release dossier, decision matrix, rollback procedure and a precise request for any missing approval.

The following actions are prohibited unless a later user message explicitly authorizes the exact action and target:

- No Vercel deployment, redeployment, production promotion, alias change, rollback, project-link change or project creation.
- No production Vercel environment-variable creation, update, deletion or decryption.
- Do not set MDC_API_V2_ENABLED to true or change any other production feature, authentication, publication, validation, synchronization or CORS setting.
- No production database migration, schema change, seed, registration, PATCH, DELETE, test fixture, data conversion or destructive query.
- No production Fuseki Graph Store PUT/DELETE, graph replacement, dataset reset, endpoint rebinding or synchronization command that writes to the production graph.
- No write or mutation Postman collection execution against production.
- No provider-specific production writes for Tasowheel, Precipart, Precision Works or any other real provider.
- No change to Neon shared branches, existing Docker containers/volumes, industrial Fuseki, validation Fuseki, Cloudflare tunnel, Keycloak or existing infrastructure.
- No frontend changes, frontend restart, localhost port change, new browser process, hosted frontend work or Task 20F.
- No dynamic vocabulary, dynamic capability, AI enrichment, AWS migration, pricing, capacity, routing or unrelated work.

Do not treat the feature flag as authorization. Do not treat frontend role checks or CORS as API authentication. Do not weaken an existing security boundary to make a smoke test pass.

## 4. Step A — verify the accepted Git baseline and consolidate safely

1. Fetch fresh origin/main and inspect the Task 20D, Task 20D.1 and Task 20E branch heads, commit ancestry, changed files and status.
2. Confirm that Task 20D.1 contains the Task 20D integrated-acceptance code/tests and the Task 20D.1 successor contract, with no unreviewed changes after the accepted report.
3. Inspect the Task 20D and Task 20D.1 reports and the accepted 20A–20C reports. Read the Phase 3 implementation plan, acceptance traceability, implementation design, internal matching specification, acceptance test plan and the Task 20D.1 revision README/manifest.
4. The original plan expects each accepted implementation task to consolidate into main when safe. If main is still the stated 79a432a baseline and Task 20D.1 remains a clean fast-forward descendant, assess ordinary fast-forward consolidation of main to the exact accepted Task 20D.1 head.
5. Before any push or merge, recheck GitHub workflows, repository webhooks, rulesets/branch protection, local hooks, Vercel Git deployment context and deploy triggers. The latest read-only snapshot found no .github workflow files, no workflow runs/statuses for the Task 20D.1 head, no GitHub rulesets, no Vercel Git-linked projects/origin connections and no Vercel project linked to this repository. The Task 20D.1 report also records zero repository webhooks. Some GitHub hook/branch-protection endpoints were not accessible through the current read-only connector; verify with authenticated local GitHub CLI/API access. If the hook/deployment-trigger state cannot be verified, do not push or merge.
6. If safe consolidation is proven, use an ordinary fast-forward only; no force push, hard reset, clean, branch deletion or history rewrite. Preserve all unrelated local changes, untracked and ignored configuration, dependencies, lockfiles, stashes and existing worktrees. Re-inventory the permanent checkout at C:\Users\Elahi\Desktop\mdc_v1 before any local synchronization.
7. If consolidation is unsafe or cannot be verified, retain the accepted Task 20D.1 branch and continue only with read-only preflight on the Task 20E branch. Record the exact blocker. Do not claim main is up to date.

Do not merge the Task 20E prompt/working branch into main merely because the prompt has been prepared. Task 20E implementation/release acceptance is separate.

## 5. Step B — verify the exact production target and current deployment (read-only)

The read-only Vercel inspection on 6 December 2026 found:

- Vercel team: MDC, slug mdc19.
- Backend project: maasai-mdc-v1, project ID prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j.
- Stable backend hostname: https://maasai-mdc-v1.vercel.app.
- Latest observed production deployment: dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh, state READY.
- The deployment was created from the Vercel CLI and had no Git commit metadata.
- Vercel reported no Git-linked project or origin connection for samola4real/mdc_v1; the Vercel project search filtered by this repository returned no linked project.
- A separate project named maasai-mdc-frontend exists. It is outside Task 20E and must not be changed.

Treat these as a dated snapshot only. Re-query the exact project, stable alias, latest production deployment, deployment target/state, source commit/build provenance, rollback candidates and domain mapping. Record the current values in the report. Do not assume the previous deployment ID is still the active alias target. Do not create a Git integration or a new Vercel project.

The current production deployment is CLI-sourced rather than Git-linked. If a future deployment is separately approved, the exact source commit, build artifact, project, team, target environment and alias promotion must be explicitly pinned. Never deploy from an unverified dirty checkout or an ambiguous branch.

## 6. Step C — inspect production configuration without exposing secrets

Inspect the names, target environments and effective presence/absence of relevant environment variables. Do not decrypt, print, copy, log or include secret values, tokens, database URLs, passwords or encoded encrypted payloads in the report.

Relevant settings include:

- MDC_API_V2_ENABLED
- MDC_DEMO_API_ENABLED
- MDC_PROVIDER_PUBLICATION_ENABLED
- MDC_PROVIDER_VALIDATION_ENABLED
- MDC_CATALOG_SYNC_ENABLED
- MDC_CATALOG_AUTO_SYNC_ENABLED
- MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED
- MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED
- MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN
- MDC_PROVIDER_CONCURRENCY_REQUIRED
- SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT
- SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT
- DATABASE_URL
- DJANGO_SETTINGS_MODULE
- DJANGO_ALLOWED_HOSTS
- CORS_ALLOWED_ORIGINS
- CORS_ALLOW_HEADERS and CORS_EXPOSE_HEADERS

The 6 December non-decrypt production environment-variable inventory did not list MDC_API_V2_ENABLED or MDC_CATALOG_AUTO_SYNC_ENABLED. The checked source config/settings.py defaults both to false; MDC_CATALOG_SYNC_ENABLED also defaults to false. The inventory did include production entries for the lifecycle authentication/actor/service-token/concurrency settings and the Fuseki query endpoint. The actual values were not inspected and must not be inferred from variable names or encrypted metadata. Recheck the live target and the effective deployed settings without disclosing secrets.

Important distinctions:
- MDC_API_V2_ENABLED controls availability of all 12 approved v2 operations, not just read-only discovery. Those operations include provider registration, provider/offering PATCH and DELETE, offering creation and consumer search.
- MDC_PROVIDER_PUBLICATION_ENABLED, MDC_PROVIDER_VALIDATION_ENABLED, MDC_CATALOG_SYNC_ENABLED and MDC_CATALOG_AUTO_SYNC_ENABLED are separate controls. Do not conflate them.
- The accepted v2 write path requires authoritative synchronization and visibility. A successful write must not be reported as published if the authoritative graph is stale or unavailable.
- The presence of a service-token variable does not prove that the correct caller authentication, actor attribution, ownership or production policy is effective.

If effective configuration cannot be established safely, record it as unknown and block release readiness. Do not alter production variables to discover their effect.

## 7. Step D — release-readiness gates

Assess each gate with evidence, not assumptions.

### D1. Candidate artifact and runtime

- Identify the exact Task 20D.1 code commit and the exact candidate commit intended for release.
- Verify repository status, diff scope, dependency lockfiles and Python/Django/RDFLib versions.
- The Phase 3 plan records Python >=3.12,<3.15, Django 5.2.13, DRF 3.17.1 and RDFLib 7.6.0. Earlier task reports contain different historical runner versions. Resolve this by checking the current pyproject/lockfile and run the candidate on the currently supported runtime; do not assume an older historical interpreter is supported and do not upgrade unrelated dependencies.
- Run isolated Django system checks, full backend regression tests, relevant Task 20A–20D modules, OpenAPI validation, JSON Schema/example checks, Ruff and Git whitespace checks.
- Run makemigrations --check --dry-run under isolated settings. No production migration is authorized. If a migration is required, stop and request separate approval.
- Do not modify application code to make the release report pass. Any discovered defect must be documented and returned for a separately scoped correction task.

### D2. API version selection and v1 compatibility

Verify on an isolated candidate environment:

- Omitted version selects v1.0.
- Explicit v1.0 behaves identically to the accepted v1 contract.
- Header X-MDC-Contract-Version and body contract_version agree when both are supplied; conflicting versions return the approved 400 response.
- Explicit v2.0 is available only when the v2 gate is deliberately enabled in the isolated candidate environment.
- When v2 is disabled, explicit v2.0 fails closed with the accepted unsupported-version response and never falls through to a v1 mutation.
- All 12 versioned operations are gated as implemented; do not claim a read-only-only rollout if the shared feature flag also makes write operations negotiable.
- v1 response bodies, headers, ETags, CORS behavior, caching and existing matching outcomes remain unchanged.
- The corrected Task 20D.1 OpenAPI successor is the documentation source for the release dossier.

### D3. Authoritative PostgreSQL/Fuseki visibility

- Confirm the exact production PostgreSQL and Fuseki targets by read-only inspection. Do not expose endpoint credentials.
- Verify that the authoritative Fuseki query endpoint is reachable and corresponds to the intended catalogue.
- Establish how PostgreSQL canonical state, committed outbox watermark/revision and the Fuseki graph revision are compared.
- Confirm that the production graph is current and that the v2 projection requirements are met. Do not infer this from a health endpoint alone.
- Verify that the effective write configuration would require authoritative visibility before returning a successful v2 publication receipt.
- Verify that pending committed writes, stale graph reads, disabled synchronization, unavailable Fuseki and recovery are handled according to the accepted Task 20B/20C behavior.
- Do not write, seed, replace or delete production graph data. Use a dedicated task-owned PostgreSQL database and Fuseki graph for real write/recovery verification.
- No RDFLib/YAML or stale-graph fallback may be treated as authoritative production discovery.

If production authoritative visibility or the effective synchronization configuration cannot be proven, hold v2 write activation.

### D4. Authentication, actor attribution and public exposure

The Task 20D acceptance report passed the existing trusted integration boundary but explicitly did not introduce or claim per-tenant authorization. A trusted service token plus actor attribution is not equivalent to provider ownership or tenant isolation.

- Verify actual production authentication requirements for lifecycle reads and writes, actor requirements, token handling, concurrency/ETag enforcement and allowed CORS origins.
- Verify that the intended Marketplace caller is authorized and that the service token is not exposed to browser/client code or logs.
- Verify that a provider cannot mutate another provider's records unless an explicitly approved policy allows it.
- Do not assume that frontend role guards, CORS, a hidden URL or the actor header independently secure the API.
- Do not introduce a new identity system or tenant-authorization redesign in this task.
- If the intended production policy for provider registration and lifecycle writes is not explicitly approved or the current trusted boundary would expose writes too broadly, hold the v2 write release and report the exact policy decision required.

### D5. DIN/ISO applicability and evidence limits

The Phase 3 plan records DIN/ISO class domains and editions as an outstanding release checkpoint. The approved provisional positive-integer rule is not evidence that the actual manufacturing class domain and edition are confirmed.

- Check whether authoritative manufacturing-domain evidence or an explicit domain-expert decision has since been recorded.
- Do not guess class domains, editions, equivalence or crosswalks.
- Preserve the accepted fail-closed behavior for noncomparable evidence.
- If the outstanding applicability decision affects the intended production scope, mark it as a release blocker or obtain an explicit documented scope decision. Do not silently declare the issue resolved.

### D6. CORS, ETags, caching and operational behavior

- Verify the production allowed origins and required headers, including X-MDC-Contract-Version, If-Match, X-MDC-If-Match and X-MDC-Actor-ID where applicable.
- Verify ETag exposure, v2 resource-specific preconditions, stale-write rejection and provider aggregate revision behavior.
- Verify version-aware Vary/cache behavior and no-store/private response requirements.
- Verify timeouts, health behavior, error responses and safe handling of unavailable database/Fuseki services.
- Do not widen CORS to wildcard origins or credentials, disable ETags, bypass auth or weaken concurrency protections.

### D7. Rollback and data safety

Prepare a precise, executable rollback plan, but do not execute it.

The plan must identify:
- The exact currently active production deployment and the last known-good deployment.
- Whether the previous deployment is a valid Vercel rollback candidate and how alias restoration would be performed.
- Which feature/configuration changes would need to be reverted.
- How to stop new v2 writes before reverting application code.
- Whether the old backend can safely coexist with any v2-written canonical records and evidence.
- How the authoritative Fuseki graph would remain consistent with PostgreSQL after rollback.
- What checks would prove v1 service restoration and absence of stale or partially published data.

Do not assume rollback means restoring a database snapshot or replacing the Fuseki graph. Do not delete v2 data, replay provider mutations or overwrite a graph. If the old backend cannot safely handle data created by v2, then production v2 writes must remain disabled until a safe compatibility/forward-recovery strategy is approved.

### D8. Stable read-only v1/v2 smoke plan

Prepare and, where currently safe and already enabled, execute read-only smoke tests only.

Candidate checks include:
- GET /api/health.
- GET /api/catalog/filters with omitted version, explicit 1.0 and explicit 2.0.
- POST /api/provider-publication/validation using an approved harmless validation example; this endpoint is read-only.
- POST /api/service-discovery/search using approved harmless request examples and read-only catalogue data.
- Existing v1 legacy search behavior where relevant.

For each check, record URL/host, method, version selector, HTTP status, response contract version, relevant response fields, request ID and sanitized evidence. Do not log secrets or personal data.

If v2 is currently disabled in production, verify the expected fail-closed behavior only if the request is safe and the endpoint can be queried without mutation. Do not enable v2 to make the smoke test pass. Do not send production provider registration, PATCH, DELETE, offering-create or offering-delete requests. Do not enable Postman mutation folders against production.

Real v2 lifecycle/write smoke must use the dedicated isolated PostgreSQL/Fuseki environment with task-owned fixture identities. Production write smoke requires separate exact authorization.

## 8. Step E — release decision and explicit approval request

Produce a gate matrix with one of PASS, FAIL, UNKNOWN, NOT APPLICABLE for every requirement. Distinguish:
- evidence from the accepted Task 20D/20D.1 reports;
- fresh local/isolated verification;
- fresh read-only production observations;
- unresolved assumptions or missing approvals.

The report must end with one of these outcomes:

- READY_FOR_EXPLICIT_RELEASE_APPROVAL — every technical gate is evidenced, but no deployment or activation has occurred.
- PARTIAL — some gates passed but one or more items remain unknown or incomplete.
- BLOCKED — a mandatory security, data-integrity, authorization, target, artifact or release-approval gate cannot be satisfied.

Do not report Task 20E COMPLETE or RELEASED under the current authorization because production deployment and activation are not authorized.

If the technical preflight is ready, request the operator's separate approval with the exact information still needed:
1. Target environment and Vercel project.
2. Exact source commit and build artifact/checksum.
3. Whether deployment only, production alias promotion, or API v2 activation is authorized.
4. Whether MDC_API_V2_ENABLED may be enabled, understanding that it makes all 12 approved v2 operations negotiable, including writes.
5. Approved lifecycle authentication, actor, provider-ownership and write policy.
6. Approved synchronization and authoritative Fuseki target/configuration.
7. Whether any production database migration or production data write is permitted (default: no).
8. Confirmed DIN/ISO applicability decision or approved fail-closed release scope.
9. Exact rollback target and who authorizes rollback.

Do not infer any of these approvals from the phrase “proceed with Task 20E”.

## 9. Reporting and delivery

Publish the sanitized report at:

mdc-catalog/docs/reports_phase4/20E_MDC_v2_Controlled_Backend_Release_Report.md

Include:
- exact origin/main, Task 20D, Task 20D.1 and Task 20E branch SHAs;
- branch ancestry and whether Task 20D/20D.1 were safely consolidated;
- exact release candidate commit and package/OpenAPI checksums;
- current Vercel project, deployment, stable alias and target evidence;
- environment-variable names/targets only, with no values;
- effective configuration conclusions and unknowns;
- test commands and actual pass/fail/error/skip counts;
- v1/v2 read-only smoke request/response evidence;
- PostgreSQL/Fuseki authoritative visibility evidence and isolation details;
- authorization, DIN/ISO, CORS/ETag, rollback and data-integrity gate results;
- changed files, migration decision, blockers and exact approval required.

Never include credentials, tokens, database URLs, passwords, private environment values, encrypted payloads, or sensitive provider data. Do not create screenshots or fixtures from production data.

Commit the prompt/report only on the scoped Task 20E branch after checking the diff. Do not merge the Task 20E branch into main or deploy it as a side effect of this preflight. Preserve all existing local work and stashes. No force push, destructive cleanup, automatic promotion or branch deletion.

## 10. Explicit stop condition and next task

Stop after Task 20E release-readiness evidence and the approval request. Wait for the operator's explicit release decision before any deployment or activation. Do not begin Task 20F.

Task 20F remains a separate task for aligning the existing localhost:3000 MDC demonstration frontend with the verified stable v2 backend. It is not a Marketplace frontend project, not a Vercel hosted-frontend deployment and not a Keycloak acceptance task. Hosted frontend/Keycloak acceptance remains deferred.

Dynamic vocabulary and AI extensions also remain deferred. AWS migration is outside this task.
