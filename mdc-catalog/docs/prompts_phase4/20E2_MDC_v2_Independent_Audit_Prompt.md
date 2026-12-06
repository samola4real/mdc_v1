# Task 20E.2 — Independent Technical and Architectural Audit of MDC API v2.0 Release Blockers

**Task type: independent audit only. No remediation or implementation is authorized.**

The operator authorizes an independent audit of the Task 20E.1 implementation and evidence. Codex must inspect the exact source, independently validate material claims, reproduce safe findings in task-owned isolated infrastructure where feasible, and publish an evidence-based audit report.

Codex is **not authorized to change application code, tests, schemas, API contracts, vocabularies, configuration, migrations, deployment settings, shared data or infrastructure**. The only repository additions permitted are this audit prompt (already committed) and the final audit report. Do not edit the Task 20E.1 report, decision register, recovery runbook, tests or implementation.

**Repository:** `samola4real/mdc_v1`  
**Audit branch:** `phase4/task20e2-independent-audit`  
**Exact audit baseline:** `0fb9d4dcd3acb9b837cdec74da33c7511607ce1f`  
**Task 20E.1 branch:** `phase4/task20e1-release-blocker-remediation`  
**Task 20E.1 report:** `mdc-catalog/docs/reports_phase4/20E1_MDC_v2_Release_Blocker_Remediation_Report.md`  
**Decision register:** `mdc-catalog/docs/reports_phase4/20E1_Release_Decision_Register.md`  
**Recovery runbook:** `mdc-catalog/docs/reports_phase4/20E1_Recovery_and_Rollback_Runbook.md`  
**This prompt:** `mdc-catalog/docs/prompts_phase4/20E2_MDC_v2_Independent_Audit_Prompt.md`  
**Required report:** `mdc-catalog/docs/reports_phase4/20E2_MDC_v2_Independent_Audit_Report.md`

---

## 1. Audit objective

Determine independently whether Task 20E.1 accurately identified and evidenced the remaining MDC API v2.0 Production release blockers, whether its recovery and rollback conclusions are technically sound, and what exact work and owner decisions remain necessary before Task 20E can become release-ready.

This is an audit of the already implemented API v2.0. It is not a return to API v1.0 development and it is not permission to redesign the approved API.

The audit must answer, with source references and reproducible evidence:

1. Is the authoritative v2 semantic projection incomplete when public API v2 is disabled, specifically for `production_mode` and `industries_served`?
2. Does the current authoritative Fuseki visibility guard reject missing, stale and wrong projection markers but incorrectly accept a graph containing conflicting current projection markers?
3. Is the proposed separation of projection readiness from public API negotiation technically valid under the accepted contract and architecture?
4. Is the Stage B rollback guard truly read-only, fail-closed, complete for all six lifecycle write operations, and appropriately conservative when audit history is incomplete?
5. Does the Task 20E.1 recovery rehearsal prove all six lifecycle mutations are recovered once, without replay, with idempotent retry and authoritative PostgreSQL/Fuseki consistency?
6. Does the rehearsal prove a deployable, immutable v2-compatible recovery artifact exists, or only that a source checkout can recover in isolated tests?
7. Are the Task 20E.1 test counts, expected failure, skips, preliminary Windows probe and isolation claims reported accurately?
8. Which Marketplace security, DIN/ISO, effective configuration, release-artifact and operational decisions remain unresolved?
9. What is the smallest technically sound follow-up scope, and which questions must be answered by named human owners rather than Codex?

Do not accept a report statement as proof of itself. Distinguish source inspection, checked-in test design, independently rerun tests, live isolated integration evidence, historical evidence and unverified claims.

## 2. Exact baseline and Git integrity

Use exactly `0fb9d4dcd3acb9b837cdec74da33c7511607ce1f` as the audit source baseline. Recheck all remote refs before work.

Expected branch facts from the previous inspection, to be verified rather than assumed:

- Task 20E.1 branch head: `0fb9d4dcd3acb9b837cdec74da33c7511607ce1f`.
- Task 20E preflight branch: `phase4/task20e-controlled-backend-release`, head `0bbe24ebd3feb495c7c09565a6092b162963975e`.
- Task 20E.1 is two commits ahead of its Task 20E starting point.
- GitHub `main` remains at `79a432aac1585111c0bc8f344014914b480621fa`, the Task 20C head, and does not include Task 20D/20D.1/20E/20E.1.
- Accepted Task 20D.1 implementation/contract branch head: `0035f4f142230477f8c0bff72354e846de5c92d9`.

Verify ancestry, branch heads and the exact changed-file list. The Task 20E.1 diff from its Task 20E baseline was reported as six added files only:
- read-only `check_stage_b_rollback_boundary.py`;
- `test_task20e1_release_blockers.py`;
- Task 20E.1 prompt;
- remediation report;
- decision register;
- recovery runbook.

Confirm that no application source, API contract, vocabulary, migration, configuration or frontend code was changed by Task 20E.1. If the actual Git diff differs, enumerate every discrepancy.

Do not consolidate Task 20D/20D.1/20E/20E.1 into main. Do not merge this audit branch. Do not rewrite history, force-push, reset, clean, delete branches or change the permanent local checkout. Preserve all unrelated local changes, untracked and ignored files, configuration, dependencies, worktrees and stashes. Use a separate linked worktree if a local checkout is required.

## 3. No-change authorization boundary

The only permitted repository mutation is to publish this prompt (already done) and add the final audit report to the audit branch.

Permitted:
- read source, tests, contracts, reports and Git history;
- run read-only static analysis and Git inspection;
- run existing tests without changing their source;
- run task-owned disposable PostgreSQL/Fuseki integration tests if and only if isolation is positively proven before any write;
- use temporary scripts or scratch files outside tracked repository paths for independent reproduction, then remove only those task-owned scratch files;
- capture sanitized logs and evidence.

Prohibited:
- no application code, test, schema, API contract, vocabulary, prompt, Task 20E.1 report, decision register or runbook edits;
- no new migrations, seeds, fixtures or tracked test helpers;
- no production or shared provider data reads beyond already approved public/read-only observations; no production writes of any kind;
- no Production, staging or shared PostgreSQL writes/migrations;
- no Production, staging or shared Fuseki Graph Store PUT/DELETE, rebuild, marker mutation, dataset reset or synchronization;
- no deployment, redeployment, alias promotion, rollback, Vercel project or environment change;
- no enabling v2 in any shared or hosted environment;
- no CORS, authentication, actor, service-token, database or Fuseki configuration change;
- no mutation Postman collection against a shared environment;
- no Marketplace UI, frontend, Keycloak or Task 20F work;
- no dynamic vocabulary, AI enrichment, new capability, classification, field or cross-standard mapping;
- no changes to accepted Task 20A–20D.1 implementation or evidence.

The feature flag is not an authorization mechanism. A browser role guard or CORS is not provider ownership authorization. Do not infer approval from this task.

If real isolated infrastructure cannot be proven safe, stop before its first write and report that the relevant runtime evidence could not be independently reproduced. Do not substitute mocks or RDFLib for real Fuseki evidence.

## 4. Required source and evidence review

Read and cite the exact line ranges or commit paths for:

### Task 20E/20E.1 evidence
1. `mdc-catalog/docs/reports_phase4/20E_MDC_v2_Controlled_Backend_Release_Report.md`
2. `mdc-catalog/docs/prompts_phase4/20E_MDC_v2_Controlled_Backend_Release_Prompt.md`
3. `mdc-catalog/docs/prompts_phase4/20E1_MDC_v2_Release_Blocker_Remediation_Prompt.md`
4. `mdc-catalog/docs/reports_phase4/20E1_MDC_v2_Release_Blocker_Remediation_Report.md`
5. `mdc-catalog/docs/reports_phase4/20E1_Release_Decision_Register.md`
6. `mdc-catalog/docs/reports_phase4/20E1_Recovery_and_Rollback_Runbook.md`

### Approved architecture and contracts
7. `mdc-catalog/docs/contracts_v2/01_Implementation_Plan.md`
8. `mdc-catalog/docs/contracts_v2/02_Acceptance_Traceability.md`
9. `mdc-catalog/docs/contracts_v2/Internal/01_Implementation_Design.md`
10. `mdc-catalog/docs/contracts_v2/Internal/12_Internal_Matching_Specification.md`
11. `mdc-catalog/docs/contracts_v2/Internal/13_Acceptance_Test_Plan.md`
12. `mdc-catalog/docs/contracts_v2/Marketplace/02_API_Specification_v2.0.md`
13. `mdc-catalog/docs/contracts_v2/Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml`
14. The Task 20D.1 revision manifest, checksum file, schemas, examples and package integrity evidence.

### Implementation and tests
15. `mdc-catalog/backend/apps/providers/management/commands/check_stage_b_rollback_boundary.py`
16. `mdc-catalog/backend/tests/test_task20e1_release_blockers.py`
17. `mdc-catalog/backend/apps/providers/catalogue_sync_service.py`
18. `mdc-catalog/backend/apps/providers/service_discovery_db_repository.py`
19. `mdc-catalog/backend/apps/ontology/service_discovery_rdf_generator.py`
20. `mdc-catalog/backend/apps/ontology/service_discovery_rdf_mappings.py`
21. `mdc-catalog/backend/apps/providers/models.py`
22. `mdc-catalog/backend/apps/providers/provider_lifecycle_write_service.py`
23. `mdc-catalog/backend/apps/providers/service_discovery_loaders.py`
24. `mdc-catalog/backend/apps/providers/management/commands/sync_service_discovery_catalogue.py`
25. `mdc-catalog/backend/apps/search/service_discovery_sparql_service.py`
26. `mdc-catalog/backend/apps/search/service_discovery_sparql_query_builder.py`
27. `mdc-catalog/backend/apps/api/contract_negotiation.py`
28. `mdc-catalog/backend/apps/api/lifecycle_security.py`
29. Relevant v2 discovery, lifecycle, sync, outbox, concurrency, trusted-boundary and v1 parity tests.
30. The exact Stage B artifact/archive and source reference recorded by Task 20E.1, if the bytes and provenance are available.

Do not use a historical summary in place of source review. Record inaccessible artifacts or missing source as evidence gaps.

## 5. Audit A — authoritative projection completeness

### 5.1 Trace the entire data path

Independently trace the exact call chain:

- authoritative DB graph rebuild entry point, including `_build_current_db_graph()`;
- `load_service_discovery_providers_from_db()`;
- `_canonical_record()`;
- the allowlist and extraction of `custom_offering_fields`;
- RDF generation for `production_mode` / `mdc:productionMode`;
- RDF generation for `industries_served` / `mdc:industriesServedJson`;
- capability field projection including `number_of_teeth`;
- catalogue revision and projection marker generation;
- graph replacement/visibility verification;
- authoritative v2 SPARQL retrieval and Option B response assembly.

Confirm whether the Task 20E.1 report's root cause is accurate: the canonical reader currently gates approved business fields on `MDC_API_V2_ENABLED`, so a v2-capable graph rebuild with public v2 disabled omits `production_mode` and `industries_served` before RDF generation.

Confirm the distinction between:
- public API negotiation/availability;
- generation of the complete authoritative semantic projection;
- a graph's projection-version marker;
- authoritative revision consistency.

A graph must not be certified as v2-ready merely because it was generated by a v2-capable code version. The actual approved v2 projection fields must be present and semantically valid.

### 5.2 Verify contract and evidence requirements

Compare the allegedly omitted business fields against the exact approved Option B contract, JSON Schemas, examples and controlled-field/business-field rules. Confirm:
- the fields are already approved and in scope;
- their exact canonical source and RDF representation;
- whether absence is allowed, required or conditional for each fixture;
- the evidence and allowlist required to project them;
- whether a v2 projection can be prepared while public API v2 is disabled without exposing v2 endpoints or changing v1 output.

Do not propose new fields, vocabulary entries, free-text promotion, inferred industry values or broader provider data exposure.

### 5.3 Independently verify the marker ambiguity defect

Inspect the complete implementation of `verify_current_catalogue_visibility()` and its SPARQL query.

The Task 20E.1 report says:
- missing marker returns 503;
- wrong marker returns 503;
- stale revision returns 503;
- a graph containing both projection values `"1.0"` and `"2.0"` returns HTTP 200 instead of 503;
- the test `test_conflicting_projection_versions_should_be_refused` is decorated with `@expectedFailure`.

Verify whether the query only asks for the required literal `"2.0"` and therefore overlooks another conflicting value on the same state subject. Assess whether the accepted release semantics require exactly one distinct projection marker value and exactly one current revision. Account for RDF graph set semantics: identical triples collapse, but distinct values such as 1.0 and 2.0 can coexist.

Independently run or reproduce the exact conflicting-marker case against a task-owned real Fuseki dataset, if isolation is proven. Record:
- the graph contents and marker values;
- the SPARQL query and raw sanitized result count;
- actual HTTP response and error code;
- expected response;
- whether the existing test's expected-failure status is accurate.

Do not fix the query or change the test. Do not treat an expected failure as a passing acceptance gate.

### 5.4 Audit the proposed correction without implementing it

Assess the smallest valid technical correction, without changing code:
- make the existing approved allowlisted semantic projection independent of the public v2 negotiation flag;
- keep v2 API operations disabled unless their existing flag is enabled;
- ensure the projection marker is emitted only after the complete v2 projection has actually been generated and validated;
- reject zero, stale, wrong-version and multiple distinct projection values;
- preserve the existing revision/outbox/atomic graph replacement semantics;
- preserve all v1 responses and existing approved matching semantics.

Evaluate whether a private/internal parameter on the authoritative synchronization reader is safe and sufficient, or whether the flag separation should be handled elsewhere. Compare alternatives against all call sites and tests. Do not assume the Task 20E.1 suggestion is correct. The audit report should state the recommended design and risks, but no implementation.

## 6. Audit B — Stage B rollback guard correctness

Inspect `check_stage_b_rollback_boundary.py` line by line.

Verify:
1. It refuses to run on a non-PostgreSQL database.
2. It establishes a repeatable-read, read-only transaction before reading.
3. It fails closed if a transaction is already active, the connection is unavailable, the schema/query fails, or the evidence is inconsistent.
4. It counts every persisted v2 lifecycle publication regardless of pending, failed, settled, deleted, redacted, null-provider or provider-row state.
5. It does not treat validation-only/precommit requests as persisted v2 writes.
6. It detects inconsistent evidence such as a sync event attached to an unpersisted publication.
7. It reports only aggregate counts and no provider payload, secret, actor token or unnecessary personal/provider data.
8. A nonzero persisted v2 publication count blocks Stage B rollback.
9. A zero count is reported only as `compatibility_review_required`, never as proof that Stage B is safe.
10. Missing or externally purged audit lineage remains an explicit limitation.

Independently inspect model deletion behavior and all six v2 lifecycle operations:
- provider registration;
- provider PATCH;
- offering creation;
- offering PATCH;
- offering DELETE;
- provider DELETE.

Determine whether publication history and `persisted_at` survive all operations and deletion/redaction. Check whether any other persistence route can create v2 data without a matching publication audit row. Do not infer completeness from the six tested paths alone if another write path exists.

Re-run the read-only guard tests only against task-owned isolated PostgreSQL if available. Inspect SQL logs or transaction state to confirm no write statements are issued by the command. Do not point the command at a shared or Production database.

Conclude separately:
- guard correctness for retained audit records;
- completeness of the retained audit lineage;
- whether a zero result can ever authorize Stage B rollback without a separate canonical data and graph compatibility review.

## 7. Audit C — recovery rehearsal validity and artifact readiness

Independently inspect the real PostgreSQL/Fuseki test and evidence for all six operations.

For each operation, verify:
- original internal publication UUID;
- exactly one committed canonical mutation;
- persisted v2 contract version and timestamp;
- controlled Fuseki failure after PostgreSQL commit;
- HTTP 503 `publication_pending` and expected resource IDs;
- old graph is not returned as authoritative;
- original publication ID is used for recovery;
- no original POST/PATCH/DELETE is replayed;
- outbox events settle exactly once;
- a second recovery is a no-op with zero new events;
- PostgreSQL watermark and Fuseki revision match;
- exactly one valid projection marker is query-visible;
- complete Option B search response is correct after recovery;
- unrelated provider records and RDF evidence remain unchanged;
- the rollback guard blocks while publication is pending/failed and after it is settled.

Inspect whether the recovery test's fixture, database, Fuseki dataset and credentials are actually isolated and task-owned.

### 7.1 Mandatory isolation identity check

The checked-in test uses the Fuseki URL `http://mdc20e1-fuseki:3030/mdc_task20e1`, but its PostgreSQL assertions refer to host `mdc20b-postgres` and database `test_mdc20b`. This naming difference may be an intentional internal alias or may indicate reuse of earlier Task 20B resources. Do not guess.

Inspect the actual test-runner configuration, Docker compose/run commands, container IDs, image IDs, network membership, aliases, labels, mounts/volumes, tmpfs settings, database identity and Fuseki dataset identity from retained sanitized logs or a fresh isolated rehearsal. Confirm both stores are freshly task-owned and not shared with Task 20B, another project task, local development or Production.

Before any test writes:
- confirm exact container IDs and labels;
- confirm a private task-owned network;
- confirm no host port bindings;
- confirm no shared/persistent volumes;
- confirm disposable database and Fuseki dataset identities;
- confirm task-specific temporary credentials;
- confirm no endpoint resolves to a shared service.

If any of these cannot be proven, do not run the write/recovery suite. Mark its independent reproduction NOT VERIFIED and explain why.

### 7.2 Source recovery vs deployable recovery artifact

Task 20E.1 explicitly states that a separately built protected or Production recovery artifact was outside its task. Assess this distinction carefully.

Determine whether the evidence proves:
- only that the checked-out Task 20E.1 source can perform forward recovery in a test environment; or
- that an immutable, retained, reproducible, deployment-compatible v2 recovery artifact exists, with exact source commit, dependency lock, build process, artifact checksum, runtime configuration and target compatibility.

Do not call source-level rehearsal a verified Production rollback/recovery artifact. If the latter is absent, mark artifact readiness UNKNOWN/BLOCKED and state exactly what evidence is missing.

### 7.3 Stage B incompatibility reproduction

Review the Stage B failure for `number_of_teeth`. Verify exact Stage B source/artifact provenance, archive SHA-256, extraction method and synthetic record identity. If the archived bytes are unavailable, distinguish the Task 20E.1 reported reproduction from an independently reproduced result.

Confirm the consequence: after any persisted v2 write, including committed-pending, Stage B graph rebuild is unsafe unless a separately implemented and accepted backwards-compatible path exists. Do not run Stage B against any shared or Production data.

## 8. Audit D — Task 20E.1 test counts, expected failure and preliminary probe

Reconcile raw test-runner output and report tables.

The Task 20E.1 report states:
- full backend suite: 660 collected, 614 passed, zero failed, zero errors, 46 skipped;
- focused real PostgreSQL/Fuseki suite: 373 collected, 372 passed, zero failed, zero errors, one expected failure;
- nine curated v1 parity tests passed;
- one projection ambiguity test is marked `@expectedFailure`;
- an initial Windows run had 615 passed, three failed and 42 skipped, after four historical tests issued read-only SELECTs to the local legacy Fuseki endpoint;
- a corrected run explicitly disabled both legacy and authoritative endpoints before Django initialization.

Verify:
1. Exact commands, runner summaries, output files and actual counts.
2. Whether the expected failure is counted separately and not represented as a pass.
3. Whether the full-suite 46 skips are correctly explained and not silently counted as verified.
4. Which skipped tests were exercised separately and whether the suites overlap.
5. The nine v1 parity test identities and whether they genuinely cover the approved v1 contract.
6. That the three preliminary Windows failures were test-fixture/endpoint mismatches and not implementation failures.
7. That the four preliminary local Fuseki probes were read-only SELECTs only, with no Graph Store PUT/DELETE or synchronization.
8. That the corrected test environment really had empty/disabled endpoints (not empty PowerShell assignments interpreted as unset).
9. That no production/shared data, graph, alias, configuration or deployment was changed.

Do not add overlapping test totals. Provide a reconciliation table with collected, passed, failed, errors, skipped, expected failures and separately run suites. If raw logs are unavailable, label counts as report-derived rather than independently verified.

## 9. Audit E — policy, scope and release decisions

These are owner decisions, not matters Codex may settle by inference.

### E1. Marketplace lifecycle security
Review the decision register and implementation. Confirm whether the current trusted service token, actor header and ETag concurrency checks provide service authentication, actor attribution and concurrency only, not provider ownership or tenant isolation.

Keep UNKNOWN until a named Marketplace/MDC security owner approves:
- browser-to-MDC vs server-side Marketplace caller topology;
- Marketplace user authentication;
- server-side service credential custody;
- trusted service identity;
- trusted actor mapping;
- provider registration permissions;
- own-provider update/delete authorization;
- cross-provider administrator permissions;
- read visibility policy;
- token rotation/revocation/audit ownership;
- exact CORS origins if browser-to-MDC calls exist;
- exact methods, request headers and ETag exposure.

Do not invent or implement an identity/tenant model.

### E2. DIN/ISO applicability
Compare the decision register template against the approved Internal Matching Specification. Verify no qualified evidence has been added for exact editions, class domains, ordering, gear applicability or cross-standard equivalence.

Keep the current strict fail-closed behavior and no-crosswalk assumption. Do not propose guessed class ranges, editions or DIN-to-ISO mappings. Identify the qualified expert decision needed.

### E3. Effective deployment configuration
Verify what Task 20E and 20E.1 actually established. Distinguish project-level variable metadata from effective deployment-scoped values and inherited overrides.

No secret decryption, secret-value printing, environment export, credential copying or configuration changes are allowed. Keep effective configuration UNKNOWN unless evidence proves the exact deployment target and effective nonsecret behavior.

### E4. Exact release and recovery artifacts
Determine whether the exact candidate source commit, immutable build checksum, runtime/dependency lock, deployment provenance, staging target, rollback target and v2-compatible recovery artifact are pinned and retained. Do not create or deploy an artifact.

Keep separate approvals for:
- staging deployment;
- production promotion/alias change;
- v2 activation (which makes all 12 approved v2 operations negotiable, including writes);
- production database/Fuseki preparation or writes;
- operational recovery;
- rollback.

No approval is implied by Task 20E.2.

## 10. Required independent verification

Use the exact Task 20E.1 source tree and pinned dependency versions. Record Python, Django, DRF, RDFLib, PostgreSQL and Fuseki versions, lockfile hashes and operating system.

Permitted checks:
- Git diff and source inspection;
- Django system checks;
- existing relevant unit tests;
- existing v1 parity tests;
- existing Task 20E.1 test suite;
- existing real-target PostgreSQL/Fuseki suite, only after isolation identity is proven;
- OpenAPI 3.1 and package checksum validation;
- Ruff and Git whitespace checks.

Do not alter source or test code to get a pass. Do not remove the expected-failure decorator. Do not skip the known failure or change the expected result. If the known ambiguity case passes unexpectedly because the source has changed from the baseline, report the exact diff and stop; do not make further changes.

For any independent temporary reproduction, use only a disposable scratch location and synthetic data. Do not add a tracked test file or commit a fix.

## 11. Required report and audit verdict

Publish one report:

`mdc-catalog/docs/reports_phase4/20E2_MDC_v2_Independent_Audit_Report.md`

The report must include:

1. Executive conclusion and audit verdict.
2. Exact baseline commit, branch ancestry and changed-file comparison.
3. Source files and contract artifacts reviewed.
4. Projection data-path trace with exact code references.
5. Evidence for the missing `production_mode` and `industries_served` fields with v2 disabled.
6. Projection marker query/cardinality analysis and the conflicting-marker HTTP result.
7. Independent test-runner outcome for the expected-failure test.
8. Read-only rollback guard analysis and test evidence.
9. Six-operation recovery evidence matrix.
10. PostgreSQL/Fuseki isolation identity and resource ownership evidence.
11. Stage B archive/source provenance and `number_of_teeth` incompatibility evidence.
12. Distinction between source-level recovery and retained immutable recovery artifact.
13. Full test-count reconciliation, skipped-test explanations and preliminary Windows probe assessment.
14. Marketplace security, DIN/ISO, configuration and release artifact decision status.
15. Smallest recommended remediation scope, with rationale and risks; no implementation.
16. Exact human decisions/approvals and evidence still needed.
17. Explicit statement of all actions not performed: no code changes, no migrations, no production/shared writes, no deployment, no v2 activation, no alias changes, no frontend changes.

For every material claim use one of:
- **INDEPENDENTLY VERIFIED** — reproduced from source/runtime or raw evidence during this audit;
- **SOURCE-CONFIRMED** — directly confirmed by source inspection but not runtime reproduced;
- **REPORT-DERIVED** — present in Task 20E.1 evidence but not independently reproduced;
- **UNKNOWN** — insufficient evidence;
- **CONTRADICTED** — independent evidence disagrees.

Use a gate matrix with PASS, FAIL, UNKNOWN or NOT APPLICABLE, plus severity and evidence reference.

### 11.1 Allowed final verdicts

Choose exactly one:
- **AUDIT_CONFIRMS_BLOCKERS** — Task 20E.1 material blockers are independently confirmed; release remains blocked.
- **AUDIT_PARTIAL_EVIDENCE_INCOMPLETE** — some findings are confirmed, but important claims cannot be independently established.
- **AUDIT_FINDS_MATERIAL_DISCREPANCY** — material Task 20E.1 claims are contradicted or an additional critical defect is found.
- **AUDIT_CANNOT_COMPLETE** — access, isolation or source evidence prevents a meaningful independent audit.

Do not mark Task 20E.1 accepted or Task 20E release-ready merely because the audit is complete. Do not declare Production release approved.

## 12. Git delivery and stop condition

- Work only on `phase4/task20e2-independent-audit`.
- Add only the audit report after the audit is complete.
- Do not change any existing implementation, test, contract, report, decision register or runbook.
- Do not merge into main or any accepted task branch.
- Do not change the permanent local checkout, stashes, configuration or dependencies.
- Do not deploy, promote aliases, enable v2, alter shared configuration or write shared/Production data.
- Do not begin Task 20E.3, Task 20F, M6.4/M6.5/M6.7, hosted frontend, Keycloak, dynamic vocabulary or AI extensions.

After publishing the audit report, stop and return:
- exact branch and commit;
- audit verdict;
- changed files (must be report only, apart from this already-committed prompt);
- independently verified findings;
- unresolved evidence gaps;
- exact recommended next remediation scope;
- explicit confirmation that no code fix, deployment, v2 activation or Production/shared write occurred.

The operator will review the independent audit before authorizing any remediation task.
