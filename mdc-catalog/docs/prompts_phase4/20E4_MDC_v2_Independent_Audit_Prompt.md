# Task 20E.4 — Independent Technical Audit and Acceptance Verification of Task 20E.3

**Task type: independent audit only. No remediation, implementation or release activity is authorized.**

The operator authorizes an independent audit of the completed Task 20E.3 implementation. Codex must inspect the exact Git history and source, independently validate the Task 20E.3 report, reproduce critical acceptance behavior from the unchanged implementation, and publish an evidence-based audit report.

Codex is **not authorized to change application code, tests, schemas, API contracts, vocabularies, configuration, migrations, deployment settings, shared data or infrastructure**. The only repository addition permitted after this prompt is the final audit report on this dedicated audit branch.

**Repository:** samola4real/mdc_v1  
**Audit branch:** phase4/task20e4-independent-audit  
**Exact audit baseline:** 29e9894ef6c3ba44ec92d1f4679bed834c638cbf  
**Task 20E.3 implementation branch:** phase4/task20e3-semantic-projection-remediation  
**Task 20E.3 implementation commit:** f0fb73c7bfcb629c2b422a5078d526403084edb6  
**Task 20E.3 final/report commit:** 29e9894ef6c3ba44ec92d1f4679bed834c638cbf  
**Task 20E.3 prompt commit:** 4f6b78605ae9ebf6986b3842e504f40526e76682  
**Task 20E.2 independent audit commit:** 51209606422d5b2a8c25a8f5dcdfa075adccd88f  
**Task 20E.3 report:** mdc-catalog/docs/reports_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Report.md  
**Task 20E.3 implementation prompt:** mdc-catalog/docs/prompts_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Prompt.md  
**Task 20E.2 audit report:** mdc-catalog/docs/reports_phase4/20E2_MDC_v2_Independent_Audit_Report.md  
**This audit prompt:** mdc-catalog/docs/prompts_phase4/20E4_MDC_v2_Independent_Audit_Prompt.md  
**Required audit report:** mdc-catalog/docs/reports_phase4/20E4_MDC_v2_Independent_Audit_Report.md

The Task 20E.3 implementation report is a claim set to be audited, not proof of itself. Distinguish source inspection, checked-in test design, tests independently rerun during this audit, real isolated integration evidence, historical evidence and unverified claims.

---

## 1. Audit objective

Determine independently whether Task 20E.3 actually satisfies all 14 acceptance criteria (20E3-A1 through 20E3-A14), whether the implementation is correct and compatible with the accepted MDC API v2.0 architecture, and whether the published evidence supports the completion claims.

The Task 20E.3 report states:
- implementation commit f0fb73c7bfcb629c2b422a5078d526403084edb6;
- final report commit 29e9894ef6c3ba44ec92d1f4679bed834c638cbf;
- all 14 acceptance gates passed;
- Windows backend suite: 667 collected, 616 passed, 51 skipped;
- focused real PostgreSQL/Fuseki suite: 380 passed, zero skipped;
- separate live v1 parity: nine passed;
- six lifecycle write/recovery paths passed;
- all 16 Option B fixtures matched;
- no Production/shared write, deployment, alias change, shared v2 activation or frontend change.

Independently establish which of these statements are true. Do not infer that a test passed because its test function exists, because it is listed in a command, because a report table says PASS, or because a skipped test was run elsewhere without raw evidence.

The audit must answer:

1. Is the exact Git history and changed-file set consistent with the authorized Task 20E.3 scope?
2. Does the canonical DB reader expose the complete approved Option B business projection to the internal graph builder independently of public API v2 availability, while preserving default reader behavior?
3. Does graph completeness validation faithfully compare all approved, representable business values against the generated RDF graph and reject missing, extra, malformed or mismatched values before marker certification and Graph Store PUT?
4. Is the projection marker generated exactly once, only after validation, and independently of MDC_API_V2_ENABLED?
5. Does the SPARQL query require exactly one current revision and exactly one exact projection RDF term "2.0", rejecting all distinct conflicting, malformed or ambiguous values on real Fuseki?
6. Does v1 discovery remain revision-authoritative without requiring the v2 projection marker?
7. Does every persisted v2 publication require authoritative revision and projection verification before SYNCED, including when verify_visibility=False?
8. Does the settled v2 no-op path verify the current projection and fail closed without replaying lifecycle mutations or creating new outbox events?
9. Are all six lifecycle failure/recovery paths independently reproducible with original publication UUIDs, no replay, and idempotent second recovery?
10. Are all 16 Option B fixture responses genuinely verified against authoritative real Fuseki and exact expected bodies?
11. Are all 12 v2 operations disabled with the existing 400 unsupported_contract_version response when MDC_API_V2_ENABLED=False?
12. Are the Task 20E.3 test counts, skipped-test reconciliation, environment versions, checksums and hygiene claims accurate?
13. Was the PostgreSQL/Fuseki integration infrastructure genuinely fresh, isolated and task-owned, rather than reused from Task 20E.1/20E.2 or another task?
14. Does the implementation preserve the approved API contracts, strict matching rules, v1 behavior, RDF vocabulary, outbox/revision algorithm, lifecycle semantics and deployment boundaries?
15. What material technical limitations remain, particularly around DB snapshot consistency, import paths that may bypass publication/outbox lineage, and the known Stage B rollback boundary?
16. Can Task 20E.3 be accepted as an implementation milestone while Production release remains separately blocked?

This is not authorization to fix defects, alter the accepted architecture, enable API v2, or proceed to Task 20E.5 or Task 20F.

---

## 2. Exact Git provenance and baseline verification

Use exactly 29e9894ef6c3ba44ec92d1f4679bed834c638cbf as the immutable audit source baseline. Fetch and verify all refs before starting.

The expected Task 20E.3 history, to be verified rather than assumed, is:

- Task 20E.2 accepted audit baseline: 51209606422d5b2a8c25a8f5dcdfa075adccd88f.
- Task 20E.3 prompt commit: 4f6b78605ae9ebf6986b3842e504f40526e76682.
- Task 20E.3 implementation and regression commit: f0fb73c7bfcb629c2b422a5078d526403084edb6.
- Task 20E.3 final report commit and branch head: 29e9894ef6c3ba44ec92d1f4679bed834c638cbf.
- The prompt commit should be the only path added between 512096... and 4f6b....
- The implementation commit should change exactly five paths:
  1. mdc-catalog/backend/apps/providers/catalogue_sync_service.py
  2. mdc-catalog/backend/apps/providers/service_discovery_db_repository.py
  3. mdc-catalog/backend/tests/test_catalogue_sync_service.py
  4. mdc-catalog/backend/tests/test_task20e1_release_blockers.py
  5. mdc-catalog/backend/tests/test_task20e3_semantic_projection.py
- The final report commit should add only:
  mdc-catalog/docs/reports_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Report.md
- GitHub main was reported at 79a432aac1585111c0bc8f344014914b480621fa.

Verify actual commit parents, branch heads, ancestry, tree hashes, blob IDs and changed-file lists. Confirm that no other code, contract, vocabulary, migration, configuration, frontend or deployment artifact changed. If the actual history differs, enumerate every discrepancy and assess its significance.

The Task 20E.3 report states the final branch was published by an ordinary branch-only fast-forward and that the permanent checkout and other refs were preserved. Treat those as claims requiring retained evidence, not as independently verified facts merely because the final branch exists.

Do not consolidate Task 20E.3 into main. Do not merge this audit branch. Do not cherry-pick, rebase, amend, force-push, reset, clean, delete branches or change the permanent local checkout. Preserve all unrelated local changes, untracked and ignored files, local configuration, dependencies, worktrees and stashes. Use a separate linked worktree or isolated clone if a local checkout is required.

---

## 3. Strict audit-only authorization boundary

### Permitted

- Read Git history, source, tests, contracts, reports, lockfiles and retained sanitized evidence.
- Run read-only static analysis, Git comparisons, checksum validation and source inspection.
- Run existing tests without changing their source.
- Run existing unit and full backend suites.
- Run the existing Task 20E.3 real-target integration tests only after positively proving fresh task-owned PostgreSQL and Fuseki isolation.
- Run the nine curated v1 parity tests against a fresh task-owned graph.
- Create fresh disposable Task 20E.4 PostgreSQL/Fuseki containers and temporary credentials only after the isolation gate is proven.
- Use temporary scripts outside tracked repository paths for evidence extraction or independent calculations, then remove only those task-owned scratch files.
- Capture sanitized logs and evidence.
- Add only the final Task 20E.4 audit report to this audit branch.

### Prohibited

- No application code, tests, schemas, API contract, OpenAPI, examples, vocabulary, migration, prompt, Task 20E.3 report or historical audit edits.
- No new tracked test helper, fixture, seed, migration or configuration file.
- No Production or shared PostgreSQL writes, migrations, imports, updates, deletes, snapshots or restores.
- No Production or shared Fuseki Graph Store PUT/DELETE, graph replacement, marker mutation, dataset reset, synchronization or rebuild.
- No Production, staging or shared configuration changes.
- No deployment, redeployment, alias promotion, rollback, Vercel project linking, environment-variable change or release tag.
- No enabling MDC_API_V2_ENABLED in any shared or hosted environment.
- No Marketplace UI, frontend, Keycloak, CORS, authentication, tenant, provider ownership or actor-policy implementation.
- No changes to API v1/v2 matching semantics, evidence precedence, eligibility, response shape, ordering, ranking or status codes.
- No new vocabulary terms, capability fields, DIN/ISO crosswalk, inferred values, AI enrichment or deferred extensions.
- No change to Task 20E.3 implementation, test code, branch, report or evidence.
- No merge into main or any accepted branch.
- Do not initiate Task 20E.5, Task 20F, M6.4/M6.5/M6.7 or any other roadmap task.

The public API v2 flag is not an authorization or tenant-security mechanism. Do not infer Marketplace approval from this audit.

If a test requires a code or fixture change to run, do not make that change. Record the test as NOT VERIFIED and explain the limitation.

---

## 4. Mandatory source and evidence review

Read the exact source at 29e9894ef6c3ba44ec92d1f4679bed834c638cbf. Record blob hashes and line ranges for material findings.

### Task 20E.3 implementation and tests

1. mdc-catalog/backend/apps/providers/catalogue_sync_service.py
2. mdc-catalog/backend/apps/providers/service_discovery_db_repository.py
3. mdc-catalog/backend/tests/test_catalogue_sync_service.py
4. mdc-catalog/backend/tests/test_task20e1_release_blockers.py
5. mdc-catalog/backend/tests/test_task20e3_semantic_projection.py
6. mdc-catalog/backend/tests/test_catalogue_sync_recovery.py
7. mdc-catalog/backend/apps/providers/service_discovery_publication.py
8. mdc-catalog/backend/apps/ontology/service_discovery_rdf_generator.py
9. mdc-catalog/backend/apps/ontology/service_discovery_rdf_mappings.py
10. mdc-catalog/backend/apps/providers/models.py
11. mdc-catalog/backend/apps/api/lifecycle_v2_response.py
12. mdc-catalog/backend/apps/api/contract_negotiation.py
13. mdc-catalog/backend/apps/providers/provider_lifecycle_write_service.py
14. mdc-catalog/backend/apps/providers/management/commands/sync_service_discovery_catalogue.py
15. mdc-catalog/backend/apps/providers/management/commands/check_stage_b_rollback_boundary.py
16. mdc-catalog/backend/apps/search/service_discovery_runtime_search.py
17. mdc-catalog/backend/apps/search/service_discovery_sparql_query_builder.py
18. mdc-catalog/backend/apps/search/service_discovery_sparql_service.py
19. mdc-catalog/backend/apps/search/service_discovery_fuseki_service.py

### Earlier accepted implementation and tests

20. Relevant Task 20A foundation tests.
21. Relevant Task 20B provider lifecycle tests.
22. Relevant Task 20C discovery and matching tests.
23. Relevant Task 20D integrated acceptance tests.
24. Relevant Task 20D.1 OpenAPI contract tests.
25. Relevant v1 discovery, serializer, normalization, matching, lifecycle and Fuseki parity tests.

### Contracts, design and previous independent audit

26. mdc-catalog/docs/contracts_v2/01_Implementation_Plan.md
27. mdc-catalog/docs/contracts_v2/02_Acceptance_Traceability.md
28. mdc-catalog/docs/contracts_v2/Internal/01_Implementation_Design.md
29. mdc-catalog/docs/contracts_v2/Internal/12_Internal_Matching_Specification.md
30. mdc-catalog/docs/contracts_v2/Internal/13_Acceptance_Test_Plan.md
31. mdc-catalog/docs/contracts_v2/Marketplace/02_API_Specification_v2.0.md
32. mdc-catalog/docs/contracts_v2/Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml
33. The 20D.1 revision manifest, checksum files, examples and successor ZIP.
34. mdc-catalog/docs/reports_phase4/20E1_MDC_v2_Release_Blocker_Remediation_Report.md
35. mdc-catalog/docs/reports_phase4/20E1_Release_Decision_Register.md
36. mdc-catalog/docs/reports_phase4/20E1_Recovery_and_Rollback_Runbook.md
37. mdc-catalog/docs/reports_phase4/20E2_MDC_v2_Independent_Audit_Report.md
38. mdc-catalog/docs/prompts_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Prompt.md
39. mdc-catalog/docs/reports_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Report.md

Inspect every call site of:
- _canonical_record()
- load_service_discovery_providers_from_db()
- _build_current_db_graph()
- _validate_business_projection()
- _add_catalogue_revision()
- _query_visible_revision()
- verify_current_catalogue_visibility()
- _publish_current_graph()
- _claim_publication()
- _finalize_success()
- process_publication_sync()
- write_receipt()

Do not use the report's source blob table in place of independently fetching the files and comparing their hashes.

---

## 5. Audit A — Git scope and implementation diff

Compare:
- 51209606422d5b2a8c25a8f5dcdfa075adccd88f to 4f6b78605ae9ebf6986b3842e504f40526e76682;
- 4f6b78605ae9ebf6986b3842e504f40526e76682 to f0fb73c7bfcb629c2b422a5078d526403084edb6;
- f0fb73c7bfcb629c2b422a5078d526403084edb6 to 29e9894ef6c3ba44ec92d1f4679bed834c638cbf;
- 51209606422d5b2a8c25a8f5dcdfa075adccd88f to 29e9894ef6c3ba44ec92d1f4679bed834c638cbf.

Confirm that the five implementation paths and one report path listed above are the complete Task 20E.3 implementation/report change set, plus the already-authorized Task 20E.3 prompt. Inspect the complete code diff, not only file summaries.

Verify:
- no API contract, OpenAPI, schema, example, vocabulary or migration changed;
- no frontend or deployment configuration changed;
- no dependency lockfile or requirements changed;
- no Task 20E.1/20E.2 historical report was rewritten;
- no accepted branch or main was moved;
- the report's claim about preserving the permanent local checkout is backed by evidence, if available.

If local before/after fingerprints or stash evidence are unavailable to this independent audit, label those claims REPORT-DERIVED rather than independently verified.

---

## 6. Audit B — canonical DB reader and projection completeness

### 6.1 Reader behavior

Inspect _canonical_record() and all callers.

Verify independently:
- the default include_v2_projection=None behavior remains tied to MDC_API_V2_ENABLED;
- unrelated single-provider and collection readers retain their accepted shape;
- the internal authoritative graph builder explicitly requests include_v2_projection=True;
- the argument is internal Python control only and cannot be supplied from provider JSON, an HTTP request or Marketplace payload;
- the reader uses only the existing search_business_fields() allowlist and current normalized PostgreSQL values;
- no arbitrary custom field or deferred vocabulary is promoted.

Test both flag states and explicit true/false where possible. Verify default behavior when the setting is absent, false and true. Preserve all existing serializer behavior.

### 6.2 Exact graph completeness validation

Inspect _validate_business_projection() and compare it with:
- search_business_fields();
- the RDF generator's Option B serialization;
- offering_resource() identity mapping;
- the accepted v2 Option B contract and fixtures.

The current implementation builds expected subject/literal sets for:
- production_mode -> mdc:productionMode;
- industries_served -> mdc:industriesServedJson.

Independently establish that this check:
1. includes every active provider and active offering returned by the canonical DB reader;
2. uses the correct offering RDF subject for each record;
3. uses exactly the accepted normalization and JSON serialization;
4. detects a missing expected triple;
5. detects an extra unexpected triple;
6. detects a wrong subject, wrong literal, language-tagged literal, typed literal or conflicting value;
7. correctly handles multiple offerings and providers without cross-assignment;
8. leaves undeclared, empty or unrepresentable optional values absent;
9. does not invent a value;
10. runs before marker certification and before Graph Store PUT;
11. fails through the existing safe retryable publication path without replaying the committed lifecycle mutation.

Do not assume the two global set comparisons are complete merely because the unit test passes. Check the actual RDF generator and every accepted input shape.

### 6.3 Projection marker writer and graph metadata

Inspect _add_catalogue_revision() and its call order.

Verify:
- graph completeness validation occurs before the marker writer;
- the exact marker version is the single internal constant "2.0";
- the marker is emitted independently of MDC_API_V2_ENABLED;
- graph.set removes any prior distinct projection terms and leaves one exact term;
- revision metadata is exactly one current revision term;
- a graph-generation error cannot trigger a Graph Store PUT or marker certification;
- a failed PUT or failed post-PUT visibility check cannot mark a publication SYNCED.

The current writer uses graph.add() for the revision and graph.set() for the projection marker. Determine whether the graph builder can ever return pre-existing CatalogueState revision triples. If it cannot, establish that from the complete generator and call graph. If it can, determine whether multiple revision terms can survive the writer and cause an invalid graph. Do not fix it; report any defect.

### 6.4 Database snapshot and watermark consistency

This is a specific audit challenge.

The Task 20E.3 report describes the canonical business and technical evidence as coming from the same DB snapshot. Inspect the actual execution path:

- _catalogue_write_watermark() before graph build;
- _build_current_db_graph();
- _active_providers() and its Prefetch queries;
- all provider, offering and certification reads;
- _catalogue_write_watermark() after graph build;
- watermark checks before and after Graph Store PUT and after visibility query.

Determine whether the source records are actually read under one consistent PostgreSQL snapshot or under separate autocommit queries. Check transaction boundaries and database isolation level.

The Task 20E.2 audit also identified a privileged import path that can write canonical provider records without creating v2 publication audit rows. Inspect import_service_discovery_provider_records() and every management command/call site. Determine whether it creates any CatalogueSyncEvent rows, whether it advances the watermark, and whether an import can change canonical data without being detected by the current watermark checks.

Do not expand scope to repair the legacy import or rollback lineage. Report whether the Task 20E.3 statement about same-snapshot source data is accurate, and whether any bypass is a pre-existing release limitation or a new defect affecting the claimed projection guarantee.

Where safe, use a task-owned disposable PostgreSQL concurrency rehearsal to test a write interleaving between provider/offering prefetch queries and graph construction. No shared or Production DB may be used.

---

## 7. Audit C — SPARQL marker exactness and authoritative discovery

Inspect the exact _query_visible_revision() query and compare it to the report's published SPARQL.

Verify real Fuseki 5.1.0 behavior for:
1. one current xsd:string revision and one exact simple/xsd:string "2.0" projection term;
2. missing projection marker;
3. only wrong "1.0" marker;
4. both "1.0" and "2.0";
5. "2.0" plus a distinct IRI;
6. "2.0"^^xsd:decimal or another non-string datatype;
7. language-tagged "2.0";
8. valid "2.0" plus any other distinct marker term;
9. multiple revision terms;
10. missing revision;
11. stale revision;
12. language-tagged or wrong-datatype revision;
13. identical triple repeated in Turtle, which RDF graph set semantics must collapse to one term.

Verify the query:
- uses exact RDF term semantics (sameTerm) rather than string coercion;
- detects every distinct marker value on the same state subject;
- does not accidentally filter away conflicting terms;
- limits/returns enough rows to distinguish zero, exactly one and multiple revision terms;
- validates revision datatype as xsd:string;
- compares the returned revision to the current PostgreSQL-derived watermark;
- checks the watermark again after the query;
- fails closed when Fuseki query is unavailable, malformed or ambiguous.

Check that v2 discovery still:
- queries authoritative Fuseki only;
- performs the required before/after revision checks;
- returns the existing HTTP 503 on invalid projection;
- does not return an empty successful result;
- does not fall back to RDFLib, YAML or PostgreSQL.

Check v1 discovery separately:
- continues to require a current revision;
- does not require the v2 projection marker;
- continues to return the same approved v1 response when the projection marker is missing, wrong or conflicting;
- does not expose a new warning or altered response shape.

The Task 20E.3 report states that the real marker matrix was exercised against Fuseki and that the previous expected-failure regression now passes normally. Re-run it without modifying or decorating the test.

---

## 8. Audit D — v2 publication confirmation and settled no-op integrity

This is a critical audit area. Inspect the full lifecycle from persisted publication through claim, graph replacement, visibility query, success/failure finalization and public receipt.

### 8.1 Contract version and locked claim

Verify _claim_publication():
- reads contract_version and publication_status from the locked ProviderPublication row;
- claims all eligible events under the same lock;
- carries the exact contract version into SyncAttempt;
- cannot be confused by a caller-supplied contract version;
- refuses a v2 sync when invoked inside an existing transaction before claiming events or performing Graph Store PUT;
- preserves v1 behavior and claim semantics.

Inspect transaction/autocommit behavior on PostgreSQL, not only SQLite or mocked connection state.

### 8.2 V2 publication success

Verify that a persisted v2 publication:
- always requires the configured authoritative query and Graph Store endpoints;
- cannot bypass projection verification when verify_visibility=False;
- cannot redirect to a different Graph Store endpoint through the optional endpoint argument;
- verifies exact current revision and v2 projection after the actual Graph Store PUT;
- checks the PostgreSQL watermark before and after the authoritative query;
- cannot be marked SYNCED when projection is missing, wrong, conflicting, stale or ambiguous;
- uses the existing failure/retry path and existing 503 publication_pending response;
- preserves original publication UUID and outbox event IDs;
- does not replay the provider/offering POST, PATCH or DELETE mutation.

Verify that v1 publications retain their prior revision-only verification policy and response behavior.

### 8.3 Settled v2 no-op path

Verify that a v2 publication already marked SYNCED with no eligible events:
- checks authoritative revision and projection even when verify_visibility=False;
- refuses a no-op success when marker/revision is missing, stale, wrong, conflicting or ambiguous;
- does not change canonical provider/offering rows;
- does not create new outbox events or replay lifecycle mutations;
- does not change publication status or completed_at merely because read-only visibility failed;
- surfaces the existing incomplete/503 response through write_receipt().

Distinguish the normal acquisition/release of the synchronization lease from provider, publication and outbox mutation. Verify the lease is released after both success and failure.

### 8.4 Concurrency and finalization boundary

Inspect the time interval between:
- the last watermark check in _publish_current_graph();
- _finalize_success();
- the publication receipt status check.

Determine whether a concurrent canonical write can occur after the final watermark check but before the publication is marked SYNCED. Compare this with the pre-existing accepted synchronization design and tests. Do not fix it. Classify it as a new regression, pre-existing limitation or non-issue, with reproducible evidence where possible.

Inspect whether partial event states or an inconsistent publication with zero eligible events and status other than SYNCED can incorrectly return a successful no-op. Confirm that write_receipt() still checks the persisted publication status before returning a completed receipt.

---

## 9. Audit E — all six lifecycle recovery operations

Independently verify the six operations:
1. provider registration;
2. provider PATCH;
3. offering creation;
4. offering PATCH;
5. offering DELETE;
6. provider DELETE.

For each operation, verify:
- original publication UUID;
- exactly one committed canonical mutation;
- persisted contract version 2.0 and persisted_at;
- actual controlled Fuseki failure after PostgreSQL commit;
- HTTP 503 publication_pending and expected resource IDs;
- old graph is not returned as authoritative;
- recovery uses the original publication UUID;
- no original lifecycle mutation is replayed;
- same outbox event IDs settle exactly once;
- second recovery is a no-op with zero new events;
- PostgreSQL watermark and Fuseki revision match;
- exactly one valid projection marker is query-visible;
- complete expected Option B response is returned after recovery;
- unrelated provider records and RDF evidence remain unchanged;
- provider deletion preserves required redacted audit evidence.

Use the six UUIDs and revision chain in the Task 20E.3 report as cross-checks, but generate new independent test records and new UUIDs for the audit. Do not reuse the report's historical test records or datasets.

If any operation cannot be independently run against real isolated PostgreSQL and Fuseki, label that operation REPORT-DERIVED or UNKNOWN, not PASS.

---

## 10. Audit F — all 16 Option B fixtures and 12 disabled operations

### 10.1 Sixteen Option B fixtures

Inspect the actual Task 20C fixtures and tests. Confirm that the 16 named profiles are the complete approved fixture set.

Independently run the existing fixture tests and establish whether the claimed 16 publication/discovery pairs actually query real Fuseki rather than only:
- the canonical DB;
- RDFLib;
- mocks;
- static expected JSON;
- a local fallback.

For each fixture record:
- provider/offering fixture ID;
- publication response and status;
- distinct authoritative Fuseki revision;
- discovery response status;
- exact full response equality to the approved fixture;
- evidence that the next provider was not registered before the prior response was checked, if immediate-discovery ordering is part of the accepted test.

Do not change fixtures or matching semantics.

### 10.2 Twelve explicit v2 operations disabled

Verify all 12 approved v2 operations, including relevant body/header negotiation combinations, return the existing HTTP 400 unsupported_contract_version while MDC_API_V2_ENABLED=False.

Confirm that:
- v2 remains disabled by default;
- no provider, offering, publication or outbox rows are mutated by rejected requests;
- the internal graph builder can still generate a complete projection and marker;
- no shared or hosted feature flag was enabled.

### 10.3 V1 parity

Re-run all nine curated v1 parity tests on a fresh isolated real graph. Independently compare:
- v1 response bodies before and after an off-state graph rebuild;
- v1 responses with missing/wrong/conflicting v2 projection markers but a valid revision;
- v1 ordering, filtering, certifications, capability fields and error behavior;
- exact approved v1 fixture results.

Do not count the same test as independently run twice. Provide a clear non-overlapping suite ledger.

---

## 11. Audit G — fresh PostgreSQL/Fuseki isolation and test evidence

### 11.1 Fresh Task 20E.4 infrastructure

The Task 20E.3 test source contains legacy-looking hard-coded identities:
- PostgreSQL host alias mdc20b-postgres;
- PostgreSQL test database test_mdc20b;
- PostgreSQL user task20e3;
- Fuseki alias mdc20e3-fuseki;
- dataset mdc_task20e3.

These names do not prove reuse, but they require careful isolation verification.

If reusing the checked-in tests unchanged, create new containers and a private Task 20E.4 network, with the expected aliases resolving exclusively to the newly created Task 20E.4 containers. Do not attach an old Task 20E.1, 20E.2 or 20E.3 container. The new resource labels must identify Task 20E.4, for example mdc.task=20e4.

Before the first write, prove and record:
- exact PostgreSQL and Fuseki container IDs and image digests;
- task-specific labels;
- private network ID and all network members;
- alias-to-container mapping, including legacy test aliases;
- no host port bindings;
- no shared or persistent volumes; use disposable tmpfs;
- exact database, test database, user and Fuseki dataset identities;
- task-only credentials generated for this audit;
- empty initial DB and datasets;
- no DNS alias or endpoint resolves to any earlier task resource, local development service, staging or Production.

If isolation cannot be proven, stop before the first write and report the real-target gate as NOT VERIFIED. Do not use the prior Task 20E.3 test containers or datasets even if they are still running.

### 11.2 Test-count reconciliation

Independently reproduce and reconcile the Task 20E.3 reported results:

| Suite | Reported collected | Reported passed | Failed | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Full Windows backend suite | 667 | 616 | 0 | 0 | 51 |
| Focused real PostgreSQL/Fuseki suite | 380 | 380 | 0 | 0 | 0 |
| Separate curated v1 parity | 9 | 9 | 0 | 0 | 0 |

The Task 20E.3 report says the 51 full-suite skips consist of:
- 27 Task 20B–20D real-target tests;
- six Task 20E.1 real-target tests;
- five Task 20E.3 real-target tests;
- nine curated v1 parity tests;
- four historical live probes.

It says the focused and curated suites separately exercised 47 of those cases and left the four historical probes disabled. Confirm test identities and avoid adding overlapping totals.

Re-run:
- the full backend suite in the accepted Windows environment if available;
- the focused Task 20A–20E.3 suite against fresh isolated PostgreSQL and Fuseki;
- all nine curated v1 parity tests against a fresh isolated graph;
- Django system checks;
- Ruff on changed Python files (without changing them);
- OpenAPI 3.1 validation and package integrity checks;
- git diff --check.

Do not repair unrelated baseline failures. If the Windows environment is unavailable, report the full Windows suite as NOT VERIFIED and run only supported checks. If Linux reproduces the previously observed Windows-specific path assertion, report it separately; do not hide it or change tests.

Report collected, passed, failed, errors, skipped and expected failures separately. Do not count skips as passes or sum overlapping suites.

### 11.3 Runtime versions and checksums

Verify and report actual:
- Python;
- Django;
- DRF;
- RDFLib;
- PostgreSQL;
- Fuseki;
- OpenAPI validator;
- operating system;
- lockfile and requirements SHA-256 values.

The Task 20E.3 report recorded Windows Python 3.12.10, Linux Python 3.12.14, Django 5.2.13, DRF 3.17.1, RDFLib 7.6.0, PostgreSQL 16.16, Fuseki 5.1.0, and OpenAPI validator 0.7.2. Treat these as expected reference values, not assumed current versions. Do not upgrade dependencies.

Re-verify the reported hashes of pyproject.toml, requirements/locked.txt, requirements.txt, requirements/base.txt, the accepted OpenAPI artifact and the 20D.1 ZIP. Confirm that no contract artifact changed between the accepted Task 20E.2 baseline and Task 20E.3 final commit.

---

## 12. Audit H — release boundary and remaining owner decisions

Task 20E.3 did not resolve these known Production release gates. Verify that they remain separate and accurately described:

1. Marketplace authentication, trusted service identity, actor mapping, provider ownership, tenant isolation, read visibility and CORS policy.
2. Qualified DIN/ISO applicability, exact editions/classes, gear applicability and any cross-standard mapping.
3. Effective deployment-scoped configuration, including inherited/overridden values, without revealing secrets.
4. Historical rollback audit lineage, including privileged import paths that may bypass v2 publication audit.
5. Exact immutable build, deployment provenance, dependency lock, target compatibility and v2-compatible recovery artifact.
6. Exact target-specific semantic graph preparation and read-back.
7. Separate approvals for staging, Production promotion/alias change, v2 activation, Production data preparation/write, operational recovery and rollback.

Do not resolve or invent any of these decisions. Do not read or print Production secrets. Do not query or write Production or shared databases/Fuseki. Use only previously approved public/read-only information when discussing Production.

Confirm the Stage B rollback boundary remains in force. A zero rollback-guard count is not proof of complete historical lineage or Stage B compatibility.

Task 20E.4 may accept the Task 20E.3 implementation as a technical milestone while still explicitly stating **Production release BLOCKED**.

---

## 13. Evidence classification and audit verdict

Every material claim in the report must use one of:

- **INDEPENDENTLY VERIFIED** — reproduced from source/runtime or raw evidence during this audit;
- **SOURCE-CONFIRMED** — directly confirmed by source inspection but not runtime reproduced;
- **REPORT-DERIVED** — present in Task 20E.3 report but not independently reproduced;
- **UNKNOWN** — insufficient evidence;
- **CONTRADICTED** — independent evidence disagrees.

For each 20E3-A1 through 20E3-A14 criterion, provide:
- PASS, FAIL, UNKNOWN or NOT APPLICABLE;
- evidence classification;
- exact source/test/log references;
- whether the criterion was independently reproduced;
- any limitation or residual risk.

Use exactly one final verdict:

1. **AUDIT_ACCEPTS_TASK20E3** — all material technical acceptance gates are independently verified, no material discrepancy exists, and the implementation is accepted as a technical milestone. Production release remains blocked by separate owner/release gates.
2. **AUDIT_PARTIAL_EVIDENCE_INCOMPLETE** — the implementation appears sound but one or more material claims could not be independently reproduced or supported.
3. **AUDIT_FINDS_MATERIAL_DISCREPANCY** — a material acceptance claim is contradicted or an implementation defect/regression is found.
4. **AUDIT_CANNOT_COMPLETE** — source access, test environment or safe isolation prevents a meaningful independent audit.

Do not mark Production release ready or authorize deployment under any verdict.

---

## 14. Required audit report

Publish exactly one report:

mdc-catalog/docs/reports_phase4/20E4_MDC_v2_Independent_Audit_Report.md

The report must contain:

1. Executive conclusion and one allowed audit verdict.
2. Exact baseline, branch ancestry, commit parents, blob hashes and changed-file comparison.
3. Full list of source, tests and contracts reviewed.
4. Task 20E3-A1 through A14 acceptance matrix.
5. Canonical DB reader and graph completeness analysis.
6. Projection marker writer and exact SPARQL query analysis.
7. Real Fuseki marker matrix and v1 revision-only behavior.
8. V2 publication claim, sync, finalize, retry and settled no-op analysis.
9. Concurrency/watermark/DB snapshot analysis and legacy import-path limitation.
10. Six lifecycle operation recovery evidence matrix.
11. Sixteen Option B fixture evidence matrix and proof of authoritative real Fuseki retrieval.
12. Twelve disabled-v2 operation results.
13. Nine curated v1 parity results.
14. PostgreSQL/Fuseki task-owned container/network/alias/volume/database/dataset evidence.
15. Full test-count reconciliation, skip ledger, raw runner summaries, versions and hashes.
16. Contract, OpenAPI, vocabulary, migration, frontend and matching non-regression evidence.
17. Remaining Marketplace, DIN/ISO, hosted configuration, rollback lineage and immutable artifact gates.
18. Exact list of actions not performed.
19. Recommended next action only if a material issue is found; do not implement it.

The report must distinguish report-derived claims from independent evidence. Do not paste secrets, credentials, private tokens, environment values or unnecessary provider personal data.

---

## 15. Git delivery and stop condition

- Work only on phase4/task20e4-independent-audit.
- Base it exactly on 29e9894ef6c3ba44ec92d1f4679bed834c638cbf plus this prompt-only commit.
- Add only the final audit report after the audit is complete.
- Do not modify Task 20E.3 source, tests, report, prompt or branch.
- Do not merge into main or any accepted branch.
- Do not update the permanent local checkout, pre-existing local changes, ignored configuration, dependencies or stashes.
- Do not deploy, promote aliases, enable v2 in any shared environment or write shared/Production data.
- Do not initiate Task 20E.5, Task 20F, M6.4/M6.5/M6.7 or any other roadmap task.

If any independent test exposes a defect:
- preserve the failing output;
- do not change code or tests;
- do not create a fix commit;
- record the exact reproduction and severity;
- stop any additional work that could expand the failure's impact;
- complete the audit report if safe.

At completion, return:
1. exact branch and final commit;
2. audit verdict;
3. A1–A14 matrix;
4. independently verified findings;
5. report-derived and unknown evidence;
6. any material discrepancy;
7. exact changed-file list (must be this prompt plus the audit report);
8. explicit confirmation that no code/test fix, deployment, alias change, shared/Production write, v2 activation or frontend change occurred;
9. confirmation that main, accepted branches, Task 20E.3 branch and permanent local checkout were preserved.

**Stop after Task 20E.4.** Do not implement remediation and do not proceed to Task 20E.5 or Task 20F.
