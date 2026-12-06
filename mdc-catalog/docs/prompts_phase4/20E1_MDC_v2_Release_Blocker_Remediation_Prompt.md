# Task 20E.1 — MDC API v2.0 Release-Blocker Remediation and Recovery Readiness

**Task authorization:** The operator has authorized preparation and execution of this scoped remediation task. This task may make focused backend code and test changes on its dedicated branch, but it does **not** authorize staging deployment, Production deployment, alias promotion, API v2 activation, Production configuration changes, Production database writes/migrations, or Production Fuseki writes/rebuilds. Those actions require separate, exact approval after this task is independently reviewed.

**Repository:** `samola4real/mdc_v1`  
**Task branch:** `phase4/task20e1-release-blocker-remediation`  
**Starting commit:** `0bbe24ebd3feb495c7c09565a6092b162963975e`  
**Accepted implementation baseline:** Task 20D.1, `0035f4f142230477f8c0bff72354e846de5c92d9`  
**Task 20E preflight report:** `mdc-catalog/docs/reports_phase4/20E_MDC_v2_Controlled_Backend_Release_Report.md`  
**This prompt:** `mdc-catalog/docs/prompts_phase4/20E1_MDC_v2_Release_Blocker_Remediation_Prompt.md`  
**Required report:** `mdc-catalog/docs/reports_phase4/20E1_MDC_v2_Release_Blocker_Remediation_Report.md`

---

## 1. Objective and task boundary

Task 20E established that the accepted MDC API v2.0 implementation passes extensive isolated verification, but the controlled backend release is BLOCKED by specific projection, rollback, Marketplace authorization, DIN/ISO applicability, and effective Production configuration questions.

Task 20E.1 must resolve the engineering issues that can be resolved safely in code and isolated infrastructure, provide repeatable evidence, and turn the remaining external/policy decisions into explicit, actionable decision records.

This is **not** a new API design task. It is not a release or deployment task.

Preserve:
- API contract version **2.0** and the accepted Task 20D.1 OpenAPI successor.
- All approved provider publication, lifecycle, evidence, strict matching and Option B response semantics.
- Existing API v1.0 compatibility and default selection.
- Existing fixed vocabulary snapshot.
- The accepted PostgreSQL canonical model, outbox, synchronization lease, revision and recovery architecture unless a narrowly justified, tested correction is essential to resolve a Task 20E blocker.
- The current frontend and all deferred work boundaries.

Do not infer that API v1.0 is the target API for the next implementation. This task concerns the already implemented **MDC API v2.0**, while retaining v1.0 regression compatibility.

### 1.1 Explicitly out of scope

- Any staging or Production deployment, redeployment, Vercel promotion, alias change, rollback, project linking or release tag.
- Enabling `MDC_API_V2_ENABLED` in any shared or hosted environment.
- Any Production environment-variable or secret change, including sync, auto-sync, authentication, actor, CORS or Graph Store settings.
- Any Production PostgreSQL write, migration, seed, provider/offering mutation, data conversion or destructive query.
- Any Production Fuseki Graph Store PUT/DELETE, graph rebuild/replacement, marker write, dataset reset or synchronization command.
- Any mutation of Tasowheel, Precipart, Precision Works, Framo Morat or other shared provider records.
- Any modification of the accepted Task 20D or 20D.1 branches/reports/contracts.
- Any change to the API v2.0 contract, OpenAPI successor, schemas, examples, approved matching semantics, field scopes, Option B response, or controlled vocabularies.
- Dynamic vocabulary/capability extensions, AI enrichment, new searchable fields, new classifications or cross-standard equivalence.
- Frontend alignment (Task 20F), Marketplace UI development, hosted frontend, Keycloak, AWS migration or unrelated infrastructure.
- M6.4/M6.5 Marketplace joint testing. Those remain a separate blocked integration stream.

If a proposed fix requires any excluded action, do not perform it. Document the required separate authorization.

## 2. Exact baseline, branch and preservation

Create/use the dedicated branch `phase4/task20e1-release-blocker-remediation` from the exact Task 20E report commit `0bbe24ebd3feb495c7c09565a6092b162963975e`. Recheck remote refs and ancestry at execution time.

The accepted Task 20D.1 code/contract baseline is `0035f4f142230477f8c0bff72354e846de5c92d9`. The Task 20E branch contains the Task 20E prompt and its BLOCKED preflight report. Do not use the older main branch as the implementation baseline by assumption: the Task 20E report records main at Task 20C while Task 20D.1 is a descendant branch.

Use a separate linked worktree. Do not switch, reset, clean, stash, rebase or otherwise disturb the permanent local checkout. Preserve its modified/untracked/ignored files, dependencies, lockfiles, configuration, worktrees and both existing stashes. Record before/after fingerprints and stash heads.

Do not merge this task branch into main. Do not update accepted branches. Publish this task on its dedicated branch for independent review. Main consolidation is a later, separately reviewed operation.

## 3. Mandatory source review

Read the following at the Task 20E branch / accepted baseline and verify exact paths at execution time:

1. `mdc-catalog/docs/reports_phase4/20E_MDC_v2_Controlled_Backend_Release_Report.md`
2. `mdc-catalog/docs/prompts_phase4/20E_MDC_v2_Controlled_Backend_Release_Prompt.md`
3. Task 20D and 20D.1 acceptance reports.
4. `mdc-catalog/docs/contracts_v2/01_Implementation_Plan.md`
5. `mdc-catalog/docs/contracts_v2/02_Acceptance_Traceability.md`
6. `mdc-catalog/docs/contracts_v2/Internal/01_Implementation_Design.md`
7. `mdc-catalog/docs/contracts_v2/Internal/12_Internal_Matching_Specification.md`
8. `mdc-catalog/docs/contracts_v2/Internal/13_Acceptance_Test_Plan.md`
9. `mdc-catalog/docs/contracts_v2/Marketplace/02_API_Specification_v2.0.md`
10. `mdc-catalog/docs/contracts_v2/Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml`
11. The 20D.1 revision manifest and SHA256SUMS.
12. `mdc-catalog/backend/apps/providers/catalogue_sync_service.py`
13. `mdc-catalog/backend/apps/providers/models.py`
14. `mdc-catalog/backend/apps/providers/provider_lifecycle_write_service.py`
15. `mdc-catalog/backend/apps/providers/service_discovery_db_repository.py`
16. `mdc-catalog/backend/apps/providers/management/commands/sync_service_discovery_catalogue.py`
17. `mdc-catalog/backend/apps/ontology/service_discovery_rdf_generator.py`
18. `mdc-catalog/backend/apps/ontology/service_discovery_rdf_mappings.py`
19. `mdc-catalog/backend/apps/api/contract_negotiation.py`
20. `mdc-catalog/backend/apps/api/lifecycle_security.py`
21. `mdc-catalog/backend/apps/search/service_discovery_matching_v2.py`
22. The SPARQL query builder, Fuseki retrieval service, runtime search, and related serializers.
23. Existing sync, recovery, v1 parity, v2 matching, lifecycle, security, and OpenAPI tests.
24. `mdc-catalog/docs/Partner_API/MaaSAI_MDC_M6_Production_Readiness_Checklist.md` for context only; do not convert M6 gates into permission to deploy.

Inspect the exact accepted Stage B source commit recorded by Task 20E (`ff025fd7b0b9d411cabd7a08f78362767562f6ee`) in a separate read-only worktree if needed to reproduce the compatibility failure. Never modify that historical source or use it as the working branch.

## 4. Workstream A — decouple semantic projection readiness from API availability

### 4.1 Confirm the root cause

Task 20E found that Production's PostgreSQL-derived revision matches the live Fuseki `catalogueRevision`, but the live graph has no `catalogueDiscoveryProjectionVersion = "2.0"` marker.

Inspection of the accepted candidate shows that `_add_catalogue_revision()` currently adds the v2 projection marker only when `MDC_API_V2_ENABLED` is true. This couples two distinct concerns:

- `MDC_API_V2_ENABLED`: whether public v2 operations may be negotiated.
- The projection marker: whether the graph was generated by a v2-capable projection builder and is suitable for authoritative v2 discovery.

Verify this against the complete code path and graph generator. Confirm whether the accepted v2-capable DB/RDF builder emits the v2 projection fields regardless of the public API feature flag. Do not rely on this prompt if code inspection disproves it.

### 4.2 Required correction if the code review confirms the finding

If the accepted graph builder always builds the complete v2-capable projection, make the smallest focused correction so a graph rebuilt by that builder carries the projection marker even when public API v2 is disabled.

The projection marker must describe the graph projection implementation, not the public endpoint exposure flag. Keep public API negotiation controlled by `MDC_API_V2_ENABLED`.

Prefer a single version constant and unconditional marker for the v2-capable builder. Do not introduce an additional environment flag unless code inspection proves unconditional marking is semantically incorrect. If a separate flag is genuinely necessary, stop before implementing that alternative, document the reason and exact proposed semantics, and report it for operator review.

Do not change the RDF vocabulary, capability mapping, projection data, matching semantics, graph replacement protocol, or revision algorithm merely to add this marker.

### 4.3 Required isolated verification

Using a task-owned disposable PostgreSQL database and a real dedicated Fuseki dataset:

1. Start with `MDC_API_V2_ENABLED=False`.
2. Build/rebuild the graph using the accepted v2-capable backend.
3. Verify that exactly one current `catalogueRevision` is query-visible and exactly one `catalogueDiscoveryProjectionVersion "2.0"` marker is query-visible.
4. Verify the revision equals the independently calculated PostgreSQL outbox watermark revision.
5. Verify the graph contains the expected v2 projection fields for a task-owned fixture, including the field that triggered the Stage B incompatibility where appropriate.
6. Verify v2 public operations remain unavailable while `MDC_API_V2_ENABLED=False`; no v2 request may silently fall through to v1.
7. Verify v1 requests and v1 search results remain unchanged.
8. Enable `MDC_API_V2_ENABLED=True` only inside the isolated test process/environment. Verify v2 discovery succeeds from that same authoritative graph and returns the approved Option B response.
9. Verify missing, stale, duplicate or wrong-version projection markers cause v2 authoritative discovery to fail closed. No RDFLib, YAML, stale graph or database fallback may be used as authoritative search.
10. Verify the normal v1 sync/rebuild path does not lose the v2 projection marker when run by this v2-capable backend.

Do not contact or write to Production. Do not set any hosted environment variable. The test must prove that the graph can be prepared by the v2-capable backend while public v2 remains disabled.

If the graph builder does not in fact include a complete v2 projection independently of the flag, stop and document the gap rather than falsely adding a marker to an incomplete graph.

## 5. Workstream B — prove and enforce the Stage B rollback boundary

### 5.1 Preserve the demonstrated incompatibility

Task 20E's offline rehearsal found that the exact Stage B source `ff025fd7b0b9d411cabd7a08f78362767562f6ee` fails rebuilding the graph from a canonical v2 record containing `number_of_teeth`, with `Unsupported capability field identifier: number_of_teeth`.

Independently verify the relevant source path and reproduce this result using only a task-owned disposable database/graph or a fully offline fixture. Do not run the old rebuild against any shared or Production graph.

Do not modify Stage B to conceal the result. Do not change the v2 contract or remove the approved field.

### 5.2 Define the two rollback states precisely

The runbook and tests must distinguish:

**Before the first persisted v2 lifecycle mutation**
- Stage B rollback may be considered only if the operational database contains no persisted v2 publication and the canonical data/graph are verified compatible with Stage B.
- A mere absence of a currently active v2 provider is insufficient. Deleted records and committed-but-pending publications still count.
- A matching PostgreSQL/Fuseki revision alone is insufficient to establish Stage B compatibility.

**After the first persisted v2 lifecycle mutation**
- Stage B rollback/rebuild is prohibited unless a separately implemented and independently accepted backward-compatible Stage B path exists. Do not assume one exists.
- Use forward recovery with a pinned v2-compatible backend and the existing publication/outbox recovery mechanism.
- Preserve PostgreSQL canonical records, publication history, outbox events and the Fuseki graph. Do not snapshot-restore, delete records, replay the original mutation, or replace the graph using Stage B.
- Keep the write barrier in place until the v2-compatible backend has restored the authoritative revision and projection marker.

A committed v2 mutation returning `503 publication_pending` has crossed the v2-write boundary even though semantic publication is incomplete.

### 5.3 Read-only rollback-boundary evidence

Inspect whether `ProviderPublication.contract_version`, `persisted_at`, publication status and retained deletion history reliably identify committed v2 mutations. Prove this for registration, provider PATCH, offering creation, offering PATCH, offering DELETE and provider DELETE.

If the existing publication audit is reliable, implement a small read-only operator guard (prefer a Django management command) that reports whether any persisted v2 lifecycle publication exists and whether Stage B rollback is blocked. It must:

- Use a read-only database transaction.
- Count persisted v2 publications even when the provider row has been deleted/redacted.
- Include committed-but-pending/failed synchronization records.
- Fail closed if the audit cannot be queried or its completeness cannot be established.
- Avoid outputting provider payloads, actor tokens, secrets or unnecessary provider identifiers.
- Never perform a rollback, synchronization, graph write or mutation.
- Never claim Stage B is safe solely because no v2 publication row was found; report only the narrow fact that no persisted v2 publication was detected, and retain the separate canonical-data compatibility check.

If the existing audit cannot reliably establish this boundary, do not invent a new schema or claim safety. Document the limitation and keep Stage B rollback prohibited once any v2 write may have occurred.

No database migration is expected or authorized. If one appears necessary, stop and request separate approval.

### 5.4 Forward-recovery rehearsal with real PostgreSQL and Fuseki

Use fresh, task-owned, isolated PostgreSQL and Fuseki instances/datasets with private networking, no host ports, no shared volumes, temporary task credentials and explicit cleanup.

Rehearse the following end-to-end sequence:

1. Create a fictional task-owned v2 provider/offering with at least one approved v2-specific capability field.
2. Persist it through the accepted v2 lifecycle path with a known publication ID.
3. Force a controlled Fuseki transport/visibility failure after PostgreSQL commit.
4. Verify the response is `503 publication_pending`, the mutation is committed exactly once, and the original publication ID is retained.
5. Verify the read-only rollback-boundary guard reports that Stage B rollback is blocked.
6. Restore the isolated Fuseki service.
7. Recover the existing publication using the established management command and publication ID. Do not replay the POST/PATCH/DELETE.
8. Verify the recovery is idempotent on a second invocation.
9. Verify exactly one canonical mutation, settled outbox events, current PostgreSQL/Fuseki revision equality, exactly one v2 projection marker, and authoritative v2 discovery of the expected result.
10. Verify unrelated fixture records and RDF evidence remain intact.

Also demonstrate the negative Stage B rebuild incompatibility against a disposable copy of the same v2 record, with no shared data access. The accepted v2-compatible path must complete forward recovery.

The result must be a tested operational recovery path, not just a prose rollback plan. If the task cannot prove a safe forward recovery target/artifact, report that release activation remains blocked.

## 6. Workstream C — Marketplace write authorization and caller model

Task 20E found that the current trusted lifecycle boundary is service-wide and does not establish provider ownership or tenant isolation. An actor header, CORS, hidden UI controls or a shared service token is not provider authorization.

Do not invent an authorization policy. Do not introduce Keycloak, a new identity provider, a new tenant model or new ownership schema in this task.

Inspect the current lifecycle authentication and actor implementation and produce a decision record that requires the responsible project/Marketplace owners to decide:

1. Does the browser call MDC directly, or does a Marketplace server-side backend/proxy call MDC?
2. Which system authenticates the Marketplace user?
3. Where is the MDC service credential held? It must never be embedded in browser JavaScript, frontend environment variables or client-visible network responses.
4. Which trusted server-side identity is allowed to call provider lifecycle operations?
5. How is the authenticated Marketplace user mapped to `X-MDC-Actor-ID`?
6. Who may register a new provider?
7. May a provider user update/delete only their own provider and offerings? How is ownership verified?
8. Which administrator roles, if any, may manage providers across tenants?
9. Are provider GET/list endpoints public, authenticated or role-restricted?
10. What is the approved token rotation/revocation and audit responsibility?
11. What exact browser origin(s), if any, require CORS? If the Marketplace uses server-side calls, document that topology rather than inventing browser origins.
12. Which exact methods/headers are required, including contract-version and ETag preconditions?

Create a decision matrix with owner, decision, evidence/approval reference, status and implementation consequence. Unknown remains UNKNOWN.

Do not change production or candidate security settings and do not implement a policy until the authorized owners have supplied an explicit decision. If the approved decision later requires provider ownership enforcement, create a separately scoped implementation proposal rather than silently adding assumptions here.

Until the policy is approved and implemented, production v2 lifecycle writes remain blocked.

## 7. Workstream D — DIN/ISO applicability decision

The accepted internal matching specification explicitly says:
- Gear quality compares only the same supported standard/system where comparability is established.
- Lower `best_class` is treated as better only when the standard's ordering justifies it.
- Different or unverified standards remain unknown.
- There is no approved DIN-to-ISO crosswalk.
- Positive-integer syntax is provisional until the applicable standard editions and valid class domains are verified.
- No arbitrary class range or cross-standard equivalence may be invented.

Do not guess DIN/ISO editions, class ranges, grade order, gear-type scope, module-dependent scope or equivalence. Do not change the matcher, public contract, vocabulary, or strict unknown/no-match behavior to force release readiness.

Prepare a domain-expert decision template requiring:
1. Exact standard identifier and edition for each supported DIN/ISO classification.
2. Applicable gear types and any geometry/module or product-scope restrictions.
3. Valid class/grade domain for each edition.
4. Whether lower numeric class is better and the authoritative basis.
5. Whether classes are comparable within one edition, across editions, or across standards.
6. Any approved conversion/crosswalk, with authoritative source and limitations; default is no crosswalk.
7. Required provider evidence/provenance and treatment of unknown, legacy, candidate or unverified declarations.
8. Qualified expert/organization, decision date, evidence references and approval.

If no qualified decision is available, retain the existing fail-closed behavior and mark this release gate BLOCKED. Do not remove `gear_quality` from the contract or silently narrow the API scope.

## 8. Workstream E — version negotiation, effective configuration and CORS evidence

### 8.1 Version negotiation

Task 20E observed that the currently deployed Stage B GET filters endpoint returned a v1 response when explicitly sent the v2 version header. Do not patch or redeploy Stage B.

Verify the accepted Task 20D.1 candidate independently. In an isolated environment with `MDC_API_V2_ENABLED=False`, test all 12 approved v2 operations, explicitly including GET catalogue filters. Header-only v2, body-only v2 and conflicting header/body declarations must produce the approved fail-closed response and must never fall through to v1 behavior or mutate data.

When v2 is enabled in the isolated test only, verify the approved v2 contract and response for the same operation matrix. Preserve v1 omitted/default and explicit 1.0 behavior.

### 8.2 Production configuration evidence

The Task 20E report could inspect project-level Vercel environment-variable metadata with decryption disabled, but could not establish all effective deployment-scoped values. Do not decrypt, print, copy, log or report secret values.

Prepare a safe configuration attestation template for the release owner/operator to confirm, by variable name and effective target only:
- API v2 flag.
- Publication and validation controls.
- Sync and auto-sync controls.
- Lifecycle authentication, actor and concurrency controls.
- Service-token presence and custody (never its value).
- Fuseki query and Graph Store dataset/origin pairing and credential presence (never values).
- Database target identity (not URL or credentials).
- Allowed hosts and exact approved CORS origins.
- Deployment-scoped overrides/inheritance relevant to the active and candidate deployments.

If authenticated read-only CLI inspection can verify names/targets, use it without exposing secrets. Do not use commands or files that print secret values. If effective settings cannot be proven, retain UNKNOWN.

### 8.3 Marketplace browser/server topology and CORS

Do not add wildcard CORS or guess the Marketplace origin. Record whether the Marketplace developer's integration calls MDC from browser code or a server-side backend. Request the exact origin(s) only if browser-to-MDC calls are intended. Verify preflight headers and ETag exposure in an isolated candidate using those approved values once supplied. Until then, report the CORS decision as unresolved.

## 9. Required tests and verification

Run all tests against the exact task candidate. Use fresh isolated PostgreSQL and real dedicated Fuseki for integration tests; do not count mocks or RDFLib/local fixtures as real Fuseki evidence.

At minimum:
- Full backend regression suite.
- Focused Task 20A–20D.1 regression groups.
- All nine curated v1 parity tests.
- All 12-operation v2 negotiation matrix with v2 disabled and enabled in isolated settings.
- Projection marker creation with API v2 disabled.
- Projection marker missing/stale/ambiguous fail-closed tests.
- Real PostgreSQL/Fuseki authoritative revision and v2 discovery.
- All six lifecycle write operations in the forward-recovery boundary tests.
- Failure-after-commit, recovery without mutation replay, idempotent second recovery.
- Stage B incompatibility reproduction in a disposable isolated copy.
- Rollback-boundary read-only guard tests, including deleted provider publication history.
- Django system checks.
- `makemigrations --check --dry-run` under isolated settings; no migration is authorized.
- OpenAPI 3.1 validation, all existing schema/example checks and package checksum verification. Do not modify the accepted contract package.
- Ruff, relevant Node syntax checks, and `git diff --check`.

Use the same supported Python/Django/DRF/RDFLib versions established in Task 20E. Record exact runtime/dependency lock hashes. Do not upgrade unrelated dependencies.

Record each test command and separate totals for passed, failed, errored and skipped. Do not add overlapping test totals together. Every skip must be explained. A test skipped in the full SQLite suite but passed in a dedicated real-target suite must be reported in both places, not double-counted as a single suite.

### 9.1 Isolation and evidence preservation

- Create only task-owned temporary PostgreSQL/Fuseki containers, datasets, network and credentials.
- No host ports, shared volumes or existing named container reuse.
- Use unique task fixture identifiers and synthetic data.
- Preserve sanitized request/response, publication IDs, outbox statuses, revision values, projection marker counts and query-visible search evidence.
- Never include secrets, database URLs, tokens, private provider data or raw environment values.
- Remove only task-owned temporary resources after verification; verify the existing infrastructure is unchanged.
- Preserve the original evidence from Task 20E and link it; do not rewrite or replace the accepted preflight report.

## 10. Required deliverables

Create:

1. `mdc-catalog/docs/reports_phase4/20E1_MDC_v2_Release_Blocker_Remediation_Report.md`
2. `mdc-catalog/docs/reports_phase4/20E1_Release_Decision_Register.md`
3. `mdc-catalog/docs/reports_phase4/20E1_Recovery_and_Rollback_Runbook.md`

The report must include:
- Executive summary and exact starting commit.
- Root-cause analysis for each Task 20E blocker.
- Files changed and rationale for each runtime/test change.
- Projection marker semantics before/after and why API availability remains separately gated.
- Real PostgreSQL/Fuseki projection readiness evidence with API v2 disabled.
- v1 regression and all 12 v2 negotiation outcomes.
- Stage B incompatibility reproduction and exact scope.
- Persisted-v2-write rollback boundary evidence and guard behavior.
- Real forward-recovery rehearsal, including no replay and idempotent recovery.
- Marketplace write-policy decision matrix and unresolved owners.
- DIN/ISO expert decision template and unresolved status.
- Configuration/CORS attestation status without secret values.
- Full test commands and separate counts.
- Migration decision and confirmation no Production/shared writes occurred.
- Remaining blockers and exact separate approvals required.
- Explicit statement that Task 20E remains BLOCKED unless all release gates are later closed.

The decision register must not invent approvals. Use statuses such as APPROVED, REJECTED, PENDING, UNKNOWN and NOT APPLICABLE, with decision owner and evidence reference. Leave unknown items unapproved.

The recovery runbook must clearly state:
- Before any persisted v2 write: Stage B rollback is conditional on a successful compatibility check.
- After any persisted v2 write, including committed-pending: Stage B rollback is prohibited; use v2-compatible forward recovery.
- No database snapshot restore, destructive graph replacement or original mutation replay is part of recovery.
- The write barrier remains until authoritative revision and projection readiness are restored.

## 11. Acceptance criteria and final status

Task 20E.1 may be reported **TECHNICAL_REMEDIATION_COMPLETE — RELEASE_STILL_BLOCKED_BY_OWNER_DECISIONS** only if:
1. Projection marker semantics are corrected and real isolated Fuseki proves a v2-capable projection can be prepared while public API v2 remains disabled.
2. API v2 remains fail-closed when disabled, including filters, and v1 compatibility passes.
3. The Stage B rollback boundary is accurately detected or conservatively marked unknown.
4. A real PostgreSQL/Fuseki v2-compatible forward-recovery rehearsal passes without replaying a committed mutation.
5. The rollback/recovery runbook is evidence-based and distinguishes pre-v2-write from post-v2-write states.
6. Marketplace security and DIN/ISO decisions are explicitly recorded without invention.
7. No Production/shared data, configuration, deployment or alias was changed.
8. All required regression and hygiene checks pass.

If any mandatory technical criterion fails, report PARTIAL or BLOCKED with exact evidence. Do not relabel an unresolved external decision as a technical pass.

Even if Task 20E.1 is technically complete, **Task 20E Production release readiness remains BLOCKED** until the release owner approves the Marketplace write policy, qualified DIN/ISO applicability or approved scope, effective configuration, authoritative projection preparation, candidate artifact, and tested recovery/rollback arrangements.

Do not declare the backend released, deployed or activated.

## 12. Git delivery and stop condition

- Work only on `phase4/task20e1-release-blocker-remediation`.
- Commit focused code/tests/docs and the report after inspecting the full diff.
- Push only this task branch.
- Do not merge to main or modify accepted Task 20A–20D.1 branches.
- Do not update the permanent checkout or alter its stashes/configuration.
- Do not create a release tag.
- Do not deploy, promote aliases, change Production settings, run Production sync/rebuild, or write Production data.
- Do not begin Task 20F, M6.4/M6.5, M6.7, vocabulary/AI extensions, hosted frontend or Keycloak.

Stop after publishing the Task 20E.1 report, decision register and recovery runbook. Return the exact branch/commit, changed files, test evidence, unresolved decisions and a precise list of separate authorizations required for the next phase.
