# Task 20E.3 — MDC API v2.0 Semantic Projection and Publication Integrity Remediation

**Task type: narrowly scoped backend implementation and verification.**

The operator authorizes Task 20E.3 to remediate the two independently reproduced projection defects and the related v2 publication-confirmation gap documented in Task 20E.2.

This task must make the smallest safe change to the accepted MDC API v2.0 implementation. It must not redesign the architecture, change approved matching semantics, expand vocabulary, change contracts, activate v2 in a shared environment, or prepare a Production release.

**Repository:** samola4real/mdc_v1  
**Implementation branch:** phase4/task20e3-semantic-projection-remediation  
**Exact implementation baseline:** 51209606422d5b2a8c25a8f5dcdfa075adccd88f  
**Task 20E.1 implementation baseline:** 0fb9d4dcd3acb9b837cdec74da33c7511607ce1f  
**Task 20E.2 independent audit:** mdc-catalog/docs/reports_phase4/20E2_MDC_v2_Independent_Audit_Report.md  
**Task 20E.1 report:** mdc-catalog/docs/reports_phase4/20E1_MDC_v2_Release_Blocker_Remediation_Report.md  
**Task 20E.1 decision register:** mdc-catalog/docs/reports_phase4/20E1_Release_Decision_Register.md  
**Task 20E.1 recovery runbook:** mdc-catalog/docs/reports_phase4/20E1_Recovery_and_Rollback_Runbook.md  
**This approved prompt:** mdc-catalog/docs/prompts_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Prompt.md  
**Required implementation report:** mdc-catalog/docs/reports_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Report.md

The Task 20E.2 report is the independent audit authority for the defects and evidence. Re-read the actual source at the exact baseline before implementation; do not rely solely on this prompt or on previous summaries.

---

## 1. Objective and independently confirmed defects

Task 20E.2 returned **AUDIT_CONFIRMS_BLOCKERS**. It independently reproduced these defects against real, isolated Fuseki.

### Defect A — public API availability is incorrectly coupled to graph projection completeness

The active DB-backed graph rebuild currently loses valid, approved Option B business fields when MDC_API_V2_ENABLED is false.

The audit traced the cause to:
- apps/providers/service_discovery_db_repository.py::_canonical_record(), which reads MDC_API_V2_ENABLED before including the already approved custom_offering_fields;
- load_service_discovery_providers_from_db(), which supplies records to the authoritative graph builder;
- apps/providers/catalogue_sync_service.py::_add_catalogue_revision(), which also emits the projection marker only when MDC_API_V2_ENABLED is true.

The RDF generator already knows how to project the approved fields:
- production_mode to mdc:productionMode;
- industries_served to mdc:industriesServedJson.

The audit showed that a rebuild with public v2 disabled retained the PostgreSQL-derived revision and number_of_teeth, but lost both business predicates and the v2 projection marker. V1 discovery remained unchanged; v2 negotiation correctly returned 400 while disabled.

### Defect B — conflicting projection markers are accepted

_query_visible_revision(..., require_v2_projection=True) currently requires a "2.0" triple but does not reject another distinct projection value on the same catalogue-state subject.

With both "1.0" and "2.0" present, authoritative v2 discovery returned HTTP 200 instead of HTTP 503.

The existing test test_conflicting_projection_versions_should_be_refused is decorated with @expectedFailure. That is a known failed acceptance gate, not a pass.

### Defect C — v2 publication confirmation can verify revision without verifying projection

The audit found that:
- _publish_current_graph() verifies only the revision after Graph Store replacement;
- process_publication_sync() does not retain the publication's contract version in SyncAttempt;
- the settled-publication no-op path calls verify_current_catalogue_visibility() without requiring v2 projection;
- lifecycle_v2_response.write_receipt() relies on process_publication_sync() and the resulting SYNCED status.

Consequently, a v2 publication can be considered synchronized based on revision visibility without proving the v2 projection marker is valid. Correct this boundary so v2 publication success and settled no-op verification require authoritative projection readiness.

### Task 20E.3 objective

Implement and verify only these corrections:

1. Generate the complete, already approved v2 semantic projection independently of the public API v2 feature flag.
2. Emit the v2 projection marker only after the generated graph has passed a faithful projection-completeness check.
3. Require exactly one current revision and exactly one admissible projection marker with the exact RDF term "2.0" wherever v2 projection readiness is required.
4. Require v2 publication confirmation and settled-publication no-op verification to validate both revision and projection before treating publication as successful.
5. Preserve API v1.0 behavior, the existing v2 contract and matching semantics, all accepted lifecycle and outbox semantics, and the disabled-by-default public v2 boundary.

Do not attempt to resolve the separate Marketplace authorization, DIN/ISO, historical rollback-lineage, effective hosted configuration, or immutable deployment artifact decisions. They remain release gates for later work.

---

## 2. Exact baseline, branch and preservation

Before editing:

1. Fetch and verify the exact baseline commit 51209606422d5b2a8c25a8f5dcdfa075adccd88f.
2. Verify that phase4/task20e3-semantic-projection-remediation is based on that commit plus this prompt-only commit. Do not use main as the implementation baseline.
3. Record the branch head, parent, working-tree status, all tracked/untracked/ignored changes, local configuration, dependencies, worktrees and stashes.
4. Use a separate linked worktree or isolated clone for implementation. Do not repurpose the permanent local checkout.
5. Do not reset, clean, stash, pop, delete, overwrite or silently relocate pre-existing work.
6. Do not rewrite history or force-push.

The baseline source includes the Task 20E.1 implementation and the Task 20E.2 prompt/report. Preserve those artifacts and all accepted Task 20A–20D.1 work. The Task 20E.2 audit report and Task 20E.1 report, decision register and runbook are immutable historical evidence for this task; do not rewrite them.

Publish implementation commits and the Task 20E.3 report only on the dedicated Task 20E.3 branch. Do not merge or cherry-pick into main, Task 20C, Task 20D, Task 20D.1, Task 20E, Task 20E.1 or Task 20E.2 branches. Do not consolidate the permanent local checkout.

---

## 3. Strict authorization boundary

### Permitted

- Inspect the exact source, contracts, audit report and tests.
- Make the smallest necessary backend source changes described in this prompt.
- Add or update narrowly scoped regression tests.
- Remove the @expectedFailure decorator from the known conflicting-marker test once the defect is fixed, converting it into a normal required passing regression.
- Run unit, full backend, v1 parity and real isolated PostgreSQL/Fuseki tests.
- Create task-owned disposable PostgreSQL and Fuseki resources after proving their identity and isolation.
- Add the Task 20E.3 implementation report and sanitized test evidence to this branch.
- Add a concise recovery-readiness addendum inside the Task 20E.3 report if useful; do not overwrite the Task 20E.1 runbook.

### Prohibited

- No Production or shared PostgreSQL writes, migrations, imports, updates, deletes, snapshots or restores.
- No Production or shared Fuseki Graph Store PUT/DELETE, graph replacement, marker mutation, dataset reset or synchronization.
- No Production, staging or shared environment configuration changes.
- No deployment, redeployment, alias promotion, rollback, Vercel project linking, environment-variable changes or release tag.
- No enabling MDC_API_V2_ENABLED in any shared or hosted environment.
- No frontend, Marketplace UI, Keycloak, CORS, authentication, tenant, provider-ownership or actor-policy implementation.
- No change to API paths, request/response schemas, status codes, OpenAPI, examples or contract revision artifacts.
- No new vocabulary terms, capability fields, classification, DIN/ISO crosswalk, inferred value, AI enrichment or deferred vocabulary extension.
- No change to v2 matching rules, evidence precedence, eligibility, Option B response shape, sorting or ranking.
- No change to the catalogue revision algorithm, outbox model, sync lease, atomic graph replacement, lifecycle mutation semantics or recovery identifiers.
- No new database migration. If a migration appears necessary, stop and request separate authorization.
- No changes to Task 20E.1 or Task 20E.2 historical reports, decision register, runbook or audit test evidence other than the narrowly required removal of the now-resolved expected-failure decorator.
- Do not initiate Task 20E.4, Task 20E.5, Task 20F, M6.4/M6.5/M6.7 or any other roadmap task.

The public v2 feature flag is not an authorization or tenant-security mechanism. Do not infer Marketplace approval from this task.

---

## 4. Mandatory source review before implementation

Re-read these exact files at the baseline and record their blob hashes in the report.

### Projection and RDF generation
1. mdc-catalog/backend/apps/providers/service_discovery_db_repository.py
2. mdc-catalog/backend/apps/providers/service_discovery_publication.py
3. mdc-catalog/backend/apps/ontology/service_discovery_rdf_generator.py
4. mdc-catalog/backend/apps/ontology/service_discovery_rdf_mappings.py
5. mdc-catalog/backend/apps/providers/catalogue_sync_service.py

### Publication and discovery verification
6. mdc-catalog/backend/apps/providers/models.py
7. mdc-catalog/backend/apps/api/lifecycle_v2_response.py
8. mdc-catalog/backend/apps/api/contract_negotiation.py
9. mdc-catalog/backend/apps/search/service_discovery_runtime_search.py
10. mdc-catalog/backend/apps/search/service_discovery_sparql_query_builder.py
11. mdc-catalog/backend/apps/search/service_discovery_sparql_service.py
12. mdc-catalog/backend/apps/providers/management/commands/sync_service_discovery_catalogue.py

### Regression and accepted contract
13. mdc-catalog/backend/tests/test_task20e1_release_blockers.py
14. mdc-catalog/backend/tests/test_catalogue_sync_service.py
15. mdc-catalog/backend/tests/test_catalogue_sync_recovery.py
16. Relevant Task 20A, 20B, 20C, 20D and 20D.1 regression tests.
17. mdc-catalog/docs/contracts_v2/01_Implementation_Plan.md
18. mdc-catalog/docs/contracts_v2/02_Acceptance_Traceability.md
19. mdc-catalog/docs/contracts_v2/Internal/01_Implementation_Design.md
20. mdc-catalog/docs/contracts_v2/Internal/12_Internal_Matching_Specification.md
21. mdc-catalog/docs/contracts_v2/Internal/13_Acceptance_Test_Plan.md
22. mdc-catalog/docs/contracts_v2/Marketplace/02_API_Specification_v2.0.md
23. mdc-catalog/docs/contracts_v2/Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml
24. mdc-catalog/docs/reports_phase4/20E2_MDC_v2_Independent_Audit_Report.md

Inspect every call site of _canonical_record(), load_service_discovery_providers_from_db(), _add_catalogue_revision(), _query_visible_revision(), _publish_current_graph(), verify_current_catalogue_visibility() and process_publication_sync(). Do not assume that the currently audited call graph is unchanged.

---

## 5. Workstream A — separate complete semantic projection from public API availability

### 5.1 Canonical DB reader

The public API flag must continue to control contract negotiation and public v2 operation availability. It must not control whether the internal authoritative graph builder reads the already approved Option B business fields.

The current _canonical_record() uses MDC_API_V2_ENABLED to decide whether to include the approved business fields. Introduce the smallest explicit internal projection control needed by the authoritative DB graph builder.

Preferred approach, subject to call-site verification:

- Add a keyword-only projection argument to the canonical record/DB collection reader, such as include_v2_projection.
- Preserve the existing default behavior for callers that do not explicitly request the full internal projection. Do not silently change the shape returned by get_service_discovery_provider_from_db() or unrelated consumers.
- Make _build_current_db_graph() explicitly request the complete approved v2 projection, irrespective of MDC_API_V2_ENABLED.
- Ensure the argument cannot be supplied by an HTTP request, provider payload or Marketplace caller.
- Avoid introducing a second environment flag or public setting.

Use only the existing search_business_fields() allowlist and current normalized PostgreSQL values. The only approved offering business fields in the Option B projection are:

- production_mode — nonempty, representable string;
- industries_served — the already accepted list of nonempty, representable strings.

Preserve the current exact filtering and serialization behavior. Do not promote other_service_information, arbitrary custom fields, capability notes, machine data, capacity, pricing, unsupported vocabulary or free text into searchable/controlled fields.

Do not change the controlled RDF vocabulary or the existing RDF predicates:
- mdc:productionMode;
- mdc:industriesServedJson.

### 5.2 Graph completeness validation before marker emission

A v2 marker is a certification of the actual graph content, not merely of the source-code version or the fact that a rebuild command ran.

Before adding a v2 projection marker, validate that the generated graph faithfully represents every approved Option B business value that the existing allowlist can represent in the canonical records used to build that graph.

For every active provider/offering record:

1. Apply the existing approved search_business_fields() normalization.
2. Resolve the corresponding offering RDF subject using the existing offering identity mapping.
3. If production_mode is representable and declared, verify the graph contains exactly the expected literal on mdc:productionMode.
4. If industries_served is representable and declared, verify the graph contains exactly the expected JSON literal on mdc:industriesServedJson.
5. If a field is undeclared or is not representable under the existing allowlist, preserve the current omission behavior. Do not invent a value.
6. Ensure no declared, representable approved value was silently lost.
7. Fail graph generation safely if the graph does not match the normalized source projection.

The validator may be a small private helper at the appropriate layer. Avoid a general ontology-validation framework or a broad rewrite of build_service_discovery_graph().

Do not emit a v2 projection marker, issue a Graph Store PUT, or mark a publication successful if the completeness validation fails. The failure must remain safe and retryable under the existing outbox behavior, without replaying the lifecycle mutation.

Do not change the RDF generator's existing Option B serialization unless a narrowly demonstrated defect requires it. The audit found the existing RDF mappings already support these fields.

### 5.3 Projection marker writer

Introduce one internal constant for the accepted projection version ("2.0") and use it consistently in marker generation and verification.

The graph builder is the accepted v2-capable projection builder. After graph completeness validation succeeds, add exactly one projection marker for the catalogue state. This marker must no longer be conditional on MDC_API_V2_ENABLED.

Keep these concepts separate:

- MDC_API_V2_ENABLED: whether public v2 operations can be negotiated;
- complete internal graph generation: whether the authoritative graph contains the approved v2 projection;
- the projection marker: whether the generated graph passed projection completeness validation;
- catalogue revision: whether the graph represents the current committed PostgreSQL watermark.

Do not add another environment flag. Do not alter the revision hash or derive readiness from a version string alone.

### 5.4 Required projection tests

At minimum, test:

- With MDC_API_V2_ENABLED=False, the authoritative DB graph builder still includes declared, valid production_mode and industries_served.
- The same graph includes the existing approved technical capability evidence, including number_of_teeth.
- The complete graph receives exactly one "2.0" marker after successful validation.
- An omitted or unrepresentable optional business field remains omitted; no fabricated value is added.
- An injected graph-generation omission/mismatch is rejected before Graph Store replacement and before marker certification.
- The default canonical-reader behavior for unrelated callers remains compatible.
- MDC_API_V2_ENABLED=False still rejects all 12 explicit v2 operations with the existing 400 unsupported_contract_version behavior.
- V1 response JSON is byte-for-value/equality identical before and after the disabled-v2 rebuild.
- After the graph is built with v2 disabled, enabling v2 only inside the isolated test process allows the complete expected Option B search response without rebuilding the graph.

The last test is essential: it proves projection readiness is independent of public API exposure.

---

## 6. Workstream B — exact, fail-closed projection marker validation

### 6.1 Required semantics

For authoritative v2 discovery and every v2 publication confirmation, the query must establish all of the following from the same authoritative Fuseki catalogue-state subject:

1. Exactly one current revision term is query-visible.
2. Exactly one admissible projection marker term is query-visible.
3. The projection marker is the exact RDF term "2.0" (not merely a value that compares equal after coercion).
4. No other distinct projection term exists on that subject.
5. The visible revision equals the current PostgreSQL-derived revision.
6. The PostgreSQL watermark is unchanged across the verification window.

Missing, wrong-version, stale, conflicting, multiple-revision, malformed-type or language-tagged projection markers must fail closed. Authoritative v2 discovery must return the existing HTTP 503 failure, never an empty successful result and never an RDFLib/YAML/DB fallback.

RDF graph set semantics matter: writing the identical subject/predicate/object triple twice results in one RDF triple. Do not incorrectly treat an identical triple as two distinct markers. The failure case is two or more distinct RDF terms, such as "1.0" and "2.0".

### 6.2 Query implementation

Replace the current query pattern that only asks for the "2.0" triple and therefore filters away conflicting values.

Use a SPARQL query or equivalent server-side validation that:
- requires the exact "2.0" marker;
- detects any other distinct marker term on the same state subject;
- still detects multiple revision values;
- returns enough rows to distinguish exactly one valid revision from zero or multiple results;
- does not rely on a client-side query that has already filtered away the conflicting term.

A FILTER NOT EXISTS check with sameTerm() is one possible approach. Verify the syntax and exact RDF-term behavior against the actual Fuseki version. Do not assume string coercion is sufficient.

Keep require_v2_projection=False behavior compatible for v1 revision-only checks. Do not make v1 search require the v2 marker.

### 6.3 Required marker regression matrix

Use both unit/query tests and real Fuseki tests. Verify the exact outcome:

| Graph state | Required v2 outcome |
|---|---|
| One current revision + one exact "2.0" marker | Accept |
| Current revision, marker missing | Reject |
| Current revision, only "1.0" marker | Reject |
| Current revision, both "1.0" and "2.0" | Reject |
| Current revision, "2.0" plus another distinct term | Reject |
| Current revision, marker with a different datatype or language tag | Reject |
| Multiple revision terms, one "2.0" marker | Reject |
| Stale revision with "2.0" marker | Reject |
| Identical RDF triple repeated in source serialization | Treat as one RDF term under graph set semantics |

The existing test test_conflicting_projection_versions_should_be_refused must become a normal passing test. Remove only its now-obsolete @expectedFailure decorator. Do not delete the regression or weaken its expected HTTP 503 result.

Add a v1 regression proving that the existing v1 revision-only discovery behavior remains unchanged when the projection marker is missing or conflicting, provided the revision itself is current.

---

## 7. Workstream C — v2 publication confirmation and no-op integrity

This workstream is mandatory. Fixing the discovery query alone is insufficient.

### 7.1 Preserve publication contract version through synchronization

The current SyncAttempt retains only publication ID and event IDs. The sync path must know whether the claimed publication is contract version "2.0" so it can enforce the correct visibility gate.

Inspect the claim, retry, pending-batch, direct-publication and no-op call paths. Use the smallest safe design to retain/read the publication contract version, preferably from the locked publication record in _claim_publication() and the returned SyncAttempt.

Avoid a time-of-check/time-of-use gap. If the contract version is read before the claim to decide whether visibility is mandatory, verify it still agrees with the locked publication record before any external Graph Store write.

### 7.2 Require projection verification before a v2 publication becomes SYNCED

For a persisted v2 publication:

- A graph replacement is not sufficient proof of success.
- Revision visibility alone is not sufficient proof of success.
- The v2 marker and exact projection readiness must be verified before _finalize_success() can mark its outbox events and publication SYNCED.
- A missing, wrong, stale, conflicting or ambiguous marker must cause the existing failure/retry path.
- The public v2 lifecycle response must remain HTTP 503 publication_pending with the existing response shape when authoritative projection verification fails.
- Do not replay the original provider/offering POST, PATCH or DELETE mutation.
- Preserve the original publication UUID, event IDs, idempotency, lease and failure semantics.

The v2 projection check must not be bypassed merely because an internal caller invokes process_publication_sync() with verify_visibility=False. A persisted v2 publication must not be marked SYNCED without authoritative revision and projection verification. If the authoritative endpoint is unavailable or cannot be verified, fail closed and retain the retryable state.

For v1 publications, preserve the existing verification behavior and response contract. Do not add a v2 marker requirement to v1 discovery or change v1 response bodies.

### 7.3 Verify the settled-publication no-op path

When _claim_publication() returns no eligible events:

- Preserve the current no-op behavior for ordinary v1 publications.
- If the publication is v2 and already SYNCED, verify the current revision and exact v2 projection marker before returning a successful no-op.
- If the marker is missing, stale, wrong or conflicting, do not return a successful no-op.
- Do not create a new event, replay the lifecycle mutation, or change the already settled publication merely because the read-only verification failed.
- The v2 receipt boundary must surface the existing 503 publication_pending/incomplete response when the authoritative check fails.

This is a read-only check on the settled no-op path. It must not mutate canonical provider/offering data or outbox history.

### 7.4 Required publication tests

Add tests that prove:

1. A v2 publication cannot transition to SYNCED when the revision is visible but the projection marker is missing or conflicting.
2. The same remains true if the caller passes verify_visibility=False.
3. A v2 publication with a valid marker and current revision succeeds normally.
4. A settled v2 publication no-op checks projection readiness and refuses a corrupted marker.
5. The no-op failure creates no new outbox events and does not replay the original mutation.
6. Restoring the correct graph and retrying the original publication UUID succeeds without replaying the lifecycle write.
7. A second recovery is a no-op with zero new events.
8. The six existing v2 lifecycle operations continue to pass their real failure-after-commit/recovery tests.
9. V1 publication and v1 discovery tests retain their existing behavior.

Use controlled failure injection against real isolated Fuseki where feasible. For example, a test wrapper may perform the actual Graph Store replacement and then inject a conflicting marker into the same disposable dataset before the authoritative query. Clearly label such injection as test-only. Do not substitute mocks for the mandatory real Fuseki marker behavior.

---

## 8. Required integration and regression verification

### 8.1 Task-owned infrastructure isolation gate

Use fresh, task-owned PostgreSQL and real Fuseki resources for the Task 20E.3 integration suite.

Before the first write, prove and record:

- exact PostgreSQL and Fuseki container IDs and image digests;
- task-specific labels identifying mdc.task=20e3;
- private task-owned network and its ID;
- all network members and aliases;
- no host port bindings;
- no shared or persistent volumes; use disposable tmpfs where appropriate;
- exact base and test database names;
- exact Fuseki dataset names;
- task-only credentials generated for this run;
- no DNS alias or endpoint resolves to a prior Task 20A/20B/20C/20D/20E resource, local development service, staging or Production;
- empty initial test database and Fuseki datasets before the test fixtures are loaded.

Existing Task 20E.1 tests use legacy-looking aliases such as mdc20b-postgres, test_mdc20b and mdc20e1-fuseki. If those tests are reused, prove that these aliases resolve only to the newly created Task 20E.3 containers on the private network. They must not point to any earlier task's resources. Record the alias-to-container mapping explicitly.

If isolation cannot be proven, stop before the first write. Do not run mutation/recovery tests against a shared or ambiguous endpoint. Report the integration gate as NOT VERIFIED.

### 8.2 Mandatory real-target tests

Against the verified task-owned PostgreSQL and Fuseki, run:

- disabled-v2 complete graph rebuild and Option B business-field visibility;
- exact projection marker cardinality and conflicting-marker rejection;
- missing/wrong/stale/multiple revision marker cases;
- v2 discovery with the complete expected Option B response;
- v1 parity before and after the disabled-v2 rebuild;
- v2 publication confirmation failure on missing/conflicting marker;
- v2 settled no-op verification failure on missing/conflicting marker;
- recovery by original publication ID, without mutation replay;
- second recovery idempotency;
- all six lifecycle operation recovery regressions from Task 20E.1.

Use actual Graph Store PUT/GET and actual Fuseki SPARQL query execution. RDFLib-only tests are supplemental, not a substitute.

### 8.3 Existing regression suites

Run and report:
- the complete backend test suite;
- the focused Task 20E.1/20E.2 regression set;
- all nine curated live v1 parity tests;
- Task 20A–20D.1 relevant regression suites;
- Django system checks;
- Ruff on all changed Python files;
- OpenAPI 3.1 validation and the existing contract/package integrity tests, without modifying their artifacts;
- git diff --check.

Keep full-suite skipped tests separate from tests actually executed in focused real-target suites. Do not add overlapping test totals. Report collected, passed, failed, errors, skipped and expected failures separately.

The Task 20E.2 audit observed:
- Windows full suite: 614 passed, 46 skipped;
- focused PostgreSQL/Fuseki suite: 372 passed, one expected failure;
- nine curated v1 parity tests passed;
- Linux full suite: one pre-existing Windows-specific path assertion failure.

Use the pinned environment from the repository. The audit recorded Python 3.12.10 on Windows and 3.12.14 in Linux, Django 5.2.13, DRF 3.17.1, RDFLib 7.6.0, PostgreSQL 16.16 and Fuseki 5.1.0. Record actual versions and lockfile hashes; do not upgrade dependencies.

Do not repair unrelated Linux path assertions or unrelated skips. If a baseline failure changes, identify and explain it rather than hiding it.

---

## 9. Explicit compatibility and non-regression gates

All of these must remain true:

1. MDC_API_V2_ENABLED=False keeps all 12 approved v2 operations unavailable with their existing 400 unsupported_contract_version response.
2. The complete internal v2-capable graph can nevertheless be rebuilt with the approved projection fields and "2.0" marker.
3. V1 request and response shapes, ordering, filters, discovery results and parity remain unchanged.
4. V1 discovery remains revision-authoritative but does not require the v2 projection marker.
5. V2 discovery continues to use authoritative Fuseki only; no RDFLib, YAML or PostgreSQL fallback.
6. The v2 Option B response remains exactly as approved in all 16 request/response fixtures.
7. Existing hard/soft evidence rules, strict semantic matching, fail-closed unknown handling, offering eligibility and deterministic ordering remain unchanged.
8. No new fields, vocabulary, crosswalk, ranking, score, status, explanation or evidence are introduced.
9. The PostgreSQL revision/watermark algorithm, lease, retry, outbox and atomic Graph Store replacement remain unchanged.
10. No database migration or API contract/OpenAPI revision is introduced.
11. V2 remains disabled by default and is not enabled in any shared or hosted environment.

---

## 10. Required deliverables

Publish on the Task 20E.3 branch:

1. Minimal source changes resolving the three authorized integrity gaps.
2. Focused unit and real-target regression tests.
3. The now-passing conflicting-marker regression (no @expectedFailure).
4. mdc-catalog/docs/reports_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Report.md.

The report must include:

- exact source baseline and implementation commits;
- changed-file list and rationale for every changed source/test file;
- before/after canonical reader and graph-builder behavior with v2 disabled;
- projection completeness validation design and its failure behavior;
- exact RDF marker query and cardinality semantics;
- real Fuseki evidence for missing, wrong, stale, conflicting, multiple and valid markers;
- publication contract-version propagation and v2 success/no-op gates;
- all six lifecycle operation regression results;
- original publication IDs, outbox states and no-replay/idempotency evidence where applicable;
- PostgreSQL/Fuseki isolation identities and alias mapping;
- test commands, raw runner summaries, versions and dependency hashes;
- v1 parity and all 16 Option B fixture results;
- confirmation that no matching, API contract, vocabulary, migration or frontend changes occurred;
- outstanding release blockers that Task 20E.3 did not address;
- explicit list of prohibited actions not performed.

Do not rewrite the Task 20E.1 report, decision register, recovery runbook or Task 20E.2 audit report. Do not claim Production release readiness.

---

## 11. Acceptance criteria

Task 20E.3 may be reported COMPLETE only if every mandatory criterion passes:

| ID | Acceptance criterion |
|---|---|
| 20E3-A1 | With public API v2 disabled, the DB-backed graph includes all valid, representable approved Option B business fields from PostgreSQL. |
| 20E3-A2 | Graph completeness is validated before the v2 projection marker is emitted or the graph is written. |
| 20E3-A3 | The graph receives exactly one valid "2.0" projection marker independently of the public API feature flag. |
| 20E3-A4 | Authoritative v2 visibility rejects missing, wrong, stale, conflicting, malformed and ambiguous projection/revision markers with the existing fail-closed behavior. |
| 20E3-A5 | The previous expected-failure conflicting-marker test is now an ordinary passing regression. |
| 20E3-A6 | V2 publication cannot be marked SYNCED without authoritative revision and projection verification, even when an internal caller omits the optional visibility flag. |
| 20E3-A7 | Settled v2 publication no-op verification checks projection readiness and fails closed without mutation replay or new outbox events. |
| 20E3-A8 | All six lifecycle failure/recovery paths still recover by original publication ID, without replay, and repeated recovery is idempotent. |
| 20E3-A9 | All 12 v2 operations remain disabled when the feature flag is false. |
| 20E3-A10 | V1 regression and all nine curated live v1 parity tests pass unchanged. |
| 20E3-A11 | All 16 approved Option B response fixtures pass and match exactly. |
| 20E3-A12 | Real isolated PostgreSQL and Fuseki integration tests pass with proven task-owned infrastructure. |
| 20E3-A13 | No migration, API contract, OpenAPI, vocabulary, matching, frontend or shared configuration change is made. |
| 20E3-A14 | The report and evidence are committed on the dedicated branch, and main plus the permanent local checkout remain untouched. |

If any criterion is not met, report PARTIAL or BLOCKED. Never convert an expected failure, skip, mock-only test or unverified infrastructure claim into a pass.

---

## 12. Git delivery, stop conditions and final response

- Work only on phase4/task20e3-semantic-projection-remediation.
- Keep the exact implementation baseline 51209606422d5b2a8c25a8f5dcdfa075adccd88f visible in the report.
- Commit the implementation, tests and report on this branch.
- Do not merge into or update main.
- Do not update accepted historical branches.
- Do not alter the permanent local checkout, pre-existing local changes, ignored configuration, dependencies or stashes.
- Do not deploy, promote aliases, enable v2 in a shared environment or write shared/Production data.
- Do not initiate Task 20E.4, Task 20E.5 or Task 20F.

Stop and request operator review before expanding scope if:
- a database migration appears necessary;
- an API contract/OpenAPI change appears necessary;
- the existing RDF vocabulary cannot faithfully represent the already approved fields;
- the projection validator would require new business semantics;
- the marker design cannot be corrected without changing the approved contract;
- the implementation would alter matching behavior or v1 semantics;
- real isolated PostgreSQL/Fuseki cannot be proven;
- a safe v2 publication confirmation path cannot be established.

At completion, return:
1. COMPLETE, PARTIAL or BLOCKED;
2. exact branch and final commit;
3. implementation commit(s);
4. complete changed-file list;
5. acceptance matrix for 20E3-A1 through A14;
6. full test-count reconciliation and real-target evidence;
7. any unresolved technical or owner decision;
8. exact statement that no deployment, alias change, shared/Production write, v2 activation or frontend change occurred;
9. confirmation that main, accepted branches and the permanent local checkout were preserved.

**Stop after Task 20E.3.** Independent verification and release decisions belong to later separately authorized tasks. Do not proceed to Task 20E.4 or Task 20F.
