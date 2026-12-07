# Task 20E.4.1 — MDC API v2.0 Authoritative Catalogue Consistency and Import Boundary Remediation

## 1. Authorization, baseline and objective

The operator authorizes this narrowly scoped implementation and acceptance task following the independently reproduced Task 20E.4 discrepancy. The approved direction is to restrict untracked imports to offline bootstrap and to bind the authoritative graph to a coherent PostgreSQL read and committed revision. This is not authorization for deployment, activation, shared data changes, migration or a broader architecture redesign.

Repository: samola4real/mdc_v1
Task branch: phase4/task20e41-catalogue-consistency-remediation
Exact starting commit: b5e3caea5ceb554134907a3cec4278b18553ac65
Task 20E.3 audited implementation/report head: 29e9894ef6c3ba44ec92d1f4679bed834c638cbf
Accepted API contract baseline: Task 20D.1, 0035f4f142230477f8c0bff72354e846de5c92d9
Audit report: mdc-catalog/docs/reports_phase4/20E4_MDC_v2_Independent_Audit_Report.md
Prompt: mdc-catalog/docs/prompts_phase4/20E41_MDC_v2_Authoritative_Catalogue_Consistency_Remediation_Prompt.md
Required report: mdc-catalog/docs/reports_phase4/20E41_MDC_v2_Authoritative_Catalogue_Consistency_Remediation_Report.md

Task 20E.4 reproduced all 14 numbered Task 20E.3 gates within their specified scope, but returned AUDIT_FINDS_MATERIAL_DISCREPANCY. Do not reopen the accepted API or matching semantics. Resolve the specific discrepancy and preserve historical evidence.

The material defect:
- load_service_discovery_providers_from_db() hydrates providers, offerings and provider certifications via separate SELECTs under autocommit/read committed.
- import_service_discovery_provider_records() replaces canonical data inside an atomic transaction without creating ProviderPublication or CatalogueSyncEvent rows.
- A privileged import committed between the provider and offering reads. The outbox-derived revision did not change.
- Real Fuseki accepted one valid 2.0 marker and the unchanged revision, and authoritative discovery returned HTTP 200 with the old provider name, new offering name and imported teeth capability. Fresh PostgreSQL showed the new provider name.
- Task 20E.3's exact-set projection validator correctly validates the assembled records; it does not establish a catalogue-wide database snapshot.

A separate, inherited late-commit window occurs between the last visibility/watermark check and settlement/receipt. The audit showed the older write completed with 201, the later tracked PATCH returned 503 pending under the active sync lease, and discovery refused the stale graph until recovery. This is not the same defect as untracked imports. Establish and document the point-in-time consistency guarantee; do not unnecessarily serialize all writers across an external HTTP call.

Success means:
1. Supported operational writes cannot silently bypass the authoritative revision through the legacy importer.
2. All data required for an authoritative graph and its watermark are obtained from one coherent committed PostgreSQL snapshot.
3. Independent current-commit checks outside that snapshot preserve fail-closed behavior on concurrent tracked writes.
4. Existing projection-marker, publication and retry guarantees remain intact.
5. The audit reproducers become repeatable real-target regressions; no misleading claim of unconditional database integrity.

Production release remains BLOCKED regardless of local technical success until remaining operational and owner gates are closed.

## 2. Provenance, preservation and restrictions

Verify the exact audit baseline, Task 20E.3 source and Task 20E.4 branch history. At prompt preparation the audit head was b5e3cae..., main was 79a432aac1585111c0bc8f344014914b480621fa, and the proposed task branch did not exist. Recheck at execution. Do not start from main. The task branch must contain the audit baseline plus this prompt commit only before implementation begins.

Use a separate linked worktree. Inventory and preserve the permanent checkout, all tracked/untracked/ignored changes, local configuration, dependencies, lockfiles, stashes and worktrees. No hard reset, clean, force push, branch deletion, history rewrite, stash manipulation or unrequested reconciliation.

Permitted: narrowly scoped code and test changes to implement the import boundary and coherent snapshot; isolated local integration; a candidate-only configuration setting if needed to provide explicit offline bootstrap opt-in; documentation/report on this task branch.

Prohibited:
- No staging/Production deployment, alias promotion or rollback, release tag, Vercel/Git linkage or hosted configuration change.
- No shared/Production data write, import, SQL change, migration, Graph Store write, rebuild, marker alteration or v2 activation.
- No shared provider changes, industrial or existing validation resource reuse, tunnel/Cloudflare changes, or frontend work.
- No API contract, OpenAPI successor, examples, schema, public error shape, matching logic, evidence rules, controlled vocabulary or scope changes.
- No new database migration, new revision algorithm, general-purpose distributed lock, replacement outbox architecture or new public endpoint. If a necessary correction requires any of these, stop before implementation and explain the design trade-off for separate approval.
- No Marketplace security redesign, tenant ownership implementation, DIN/ISO decision, historical audit backfill, or build/deployment artifact authorization.
- No editing historical Task 20E.1–20E.4 reports, accepted contract manifests or original evidence.
- No main or accepted branch merge; no Task 20E.5 or Task 20F. The latter is alignment of the existing MDC demonstration frontend, not development of the external Marketplace UI.

## 3. Source and acceptance review

Re-read actual source at the exact baseline. Record the relevant Git blob IDs and line ranges.

Required documents:
- Task 20E.4 independent audit report, particularly Snapshot and finalization boundaries, Acceptance matrix and Release boundary.
- Task 20E.3 implementation report and prompt, Task 20E.2 audit, Task 20E.1 decision register and recovery runbook.
- mdc-catalog/docs/contracts_v2/01_Implementation_Plan.md
- mdc-catalog/docs/contracts_v2/02_Acceptance_Traceability.md
- Internal/01_Implementation_Design.md, Internal/12_Internal_Matching_Specification.md, Internal/13_Acceptance_Test_Plan.md under contracts_v2.
- Marketplace/02_API_Specification_v2.0.md and Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml under contracts_v2, including manifest and package checks.

Required code (relative to mdc-catalog/backend):
- apps/providers/service_discovery_db_repository.py: import_service_discovery_provider_records(), _active_providers(), _canonical_record(), load_service_discovery_providers_from_db(), get_service_discovery_provider_from_db().
- apps/providers/management/commands/import_service_discovery_providers.py.
- apps/providers/catalogue_sync_service.py: _catalogue_write_watermark(), _revision_for_watermark(), _build_current_db_graph(), _validate_business_projection(), _add_catalogue_revision(), _query_visible_revision(), verify_current_catalogue_visibility(), _publish_current_graph(), rebuild_service_discovery_catalogue(), _claim_publication(), _finalize_success(), process_publication_sync(), process_pending_catalogue_sync().
- apps/providers/provider_lifecycle_write_service.py, provider publication/persistence services, models, admin registration, any seed/import/management command and all direct canonical write paths.
- apps/providers/management/commands/check_stage_b_rollback_boundary.py and sync_service_discovery_catalogue.py.
- apps/api/lifecycle_v2_response.py, apps/api/contract_negotiation.py, config/settings.py.
- apps/search/service_discovery_runtime_search.py, the authoritative SPARQL retrieval implementation, RDF generator/mappings.
- tests/test_service_discovery_db_repository.py, tests/test_catalogue_sync_concurrency.py, tests/test_catalogue_sync_service.py, tests/test_catalogue_sync_recovery.py, tests/test_task20e1_release_blockers.py, tests/test_task20e3_semantic_projection.py, existing Task 20A–20D.1 and nine curated v1 parity tests.

Search all call sites and inventory supported canonical mutators (including bulk ORM updates, delete/import/seed commands, admin actions, and publication/outbox deletion). Identify the exact invariant for each: tracked atomic write, offline-only bootstrap, fixture-only path, or unsupported/uncontrolled privileged operation. Do not assume every possible database administrator action is controlled by Django.

## 4. Workstream A — Restrict untracked imports to offline bootstrap

### A1. Chosen design boundary

The legacy curated YAML importer is not a Marketplace lifecycle API. Preserve its useful initialization behavior in explicitly authorized, disconnected bootstrap environments, but remove it as an untracked operational mutation path.

Preferred implementation:
- Introduce one clearly named internal offline-bootstrap import opt-in (e.g. MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED), disabled by default; keep the exact setting name documented if a different existing convention is selected.
- Enforce the policy in import_service_discovery_provider_records(), not merely the command. No caller-supplied boolean, HTTP body field, command-line force switch or debug flag may bypass the guard.
- Reject imports before any canonical mutation when the opt-in is absent/false or when authoritative operation, sync/auto-sync or API v2 availability is enabled. Require an offline configuration with runtime publication disabled as well. If the code cannot safely establish an offline configuration, fail closed. Do not use the fact that public v2 is disabled as proof that the catalogue is offline.
- Do not allow use of this bootstrap importer on a database with existing operational publication/outbox lineage, including committed-pending, failed, settled, deleted/redacted or v1 history. Check durable history before canonical updates, in the import transaction as appropriate. Do not remove history to satisfy the check. Preserve no-op/validation behavior only where it is safe; no nonempty import may bypass this boundary.
- Preserve the original YAML validation, evidence, ownership, reimport idempotency and atomic batch semantics for legitimate offline bootstrap targets. Use the existing sanitized error path for denied command invocations. Do not include credentials or raw payloads.
- If legitimate operational bulk import is required, do not implement it here or provide an exception toggle. Report the requirement for a separately approved tracked-import design.

A flag in one process is NOT proof that no other process is serving the same database. A zero publication count is NOT proof that a database has never been authoritative. A database role that can perform arbitrary DML can bypass application guards. Do not claim the importer guard solves these broader problems.

### A2. Database and operational boundary

Review cross-process configuration mismatches and time-of-check/time-of-use at bootstrap-to-operation transition. Define a deployment-neutral, fail-closed operating procedure:
- Bootstrap only a fresh, disposable or otherwise explicitly approved offline-only database not exposed to any authoritative caller or shared graph. For this task only fresh isolated targets are authorized.
- Stop/exclude all runtime workers, other writers and sync workers before bootstrap; no parallel import/runtime use of the same target. Separate bootstrap credential custody/role and runtime credential custody. The deployment owner must demonstrate target isolation and that privileged bulk/import/SQL paths cannot run as normal operational tasks; do not claim a role change has occurred.
- Inventory other untracked mutators. Restrict additional reachable application-level bypasses if the same narrowly scoped guard can cover them without changing approved lifecycle behavior; otherwise report a blocker with proposed separate scope. Do not silently leave an operationally exposed bypass.
- After bootstrap commits, close the import mode, use an approved exclusive transition and rebuild/verify the exact canonical graph with the authoritative graph builder before exposing discovery. A revision computed from an empty outbox is not evidence that a pre-existing graph contains the new seed data. No reuse of an old graph solely because its revision matches.
- Existing historical production lineage remains unverified. Future release must attest the canonical state, import history and a controlled preparation/read-back for its exact database/graph. Do not backfill fabricated history.

Assess whether an existing durable mechanism can safely enforce the transition across different processes. Do not introduce a migration or broad lock scheme merely to claim enforcement; if the full guarantee needs new database enforcement, record that as a release gate. State exactly what is technically enforced by code and what depends on owner-controlled operational isolation. The supported operational application path must reject imports even with v2 off, and a cross-process misconfigured privileged bootstrap must not be described as safe.

### A3. Tests

- Service and command both reject normal/default operation without mutating provider, offering, certification, publication or outbox rows.
- Explicit opt-in cannot override authoritative/sync/auto-sync/v2 or runtime publication controls.
- Deny on existing operational publication/outbox history even if the caller runs with bootstrap-like settings; include persisted pending, failed, settled and deleted/redacted histories.
- Reproduce the audit interleaving: pause the offering SELECT after provider SELECT, attempt the formerly successful import on a separate committed session using the supported application path. It must now be rejected; no change in canonical rows, evidence, revision or graph. Real authoritative discovery must return the original complete correct body, not the historical mixed body.
- Offline bootstrap on an empty isolated DB succeeds only under explicit configuration, preserves canonical values and atomic rollback/idempotence. Rebuild and verify before enabling authoritative operation. Confirm no fake publication/outbox entries are created.
- Document and test relevant configuration mismatch/transition limits; do not assert that a direct privileged SQL mutation is covered by the application guard.
- Existing test fixtures that legitimately used the importer must be initialized offline before switching test settings to authoritative operation. Where a test requires constructing historical canonical data after publication, use explicitly isolated test-only setup, not a production bypass. Preserve every substantive existing assertion and record any fixture changes. Do not broadly enable import in a global test settings module or weaken regression expectations.

## 5. Workstream B — Coherent canonical snapshot tied to the revision

### B1. Snapshot design

Use a short explicit PostgreSQL REPEATABLE READ, READ ONLY transaction for the authoritative graph source read (preferred). Evaluate the exact transaction boundary and current connection behavior before choosing the implementation. A plain Django transaction.atomic() under READ COMMITTED is insufficient.

Required invariants:
- Capture the existing outbox watermark and fully materialize all provider, offering, certification, capability and approved business-field records in the same PostgreSQL snapshot, same connection/database alias.
- Set transaction isolation/read-only before the first SELECT that establishes the snapshot. Do not silently nest into an existing READ COMMITTED transaction or alter isolation globally. Refuse authoritative synchronization inside an incompatible outer transaction before external PUT. Preserve existing non-authoritative v1/test-only behavior where genuinely required and documented; never use a weaker database isolation fallback for authoritative production PostgreSQL.
- Return fully materialized values; no deferred ORM reads or lazy querysets may escape and add later-state data.
- Build and validate the graph from those records. Compute the existing revision hash from the captured watermark, not from a subsequent unrelated observation.
- Close the snapshot before making remote Fuseki requests or waiting on network I/O. Prefer loading records within the snapshot and building RDF from the materialized values outside it; keep the existing projection validation and exact-marker certification order.
- Perform fresh current-commit watermark checks outside the snapshot before PUT, after PUT and after visibility query, retaining the existing bounded rebuild/retry policy. Do not mistakenly compare against a watermark cached in the same repeatable-read transaction. If a tracked mutation has committed, the attempt must retry or fail closed according to the existing mechanism.
- Preserve the existing count/max watermark and revision hash, publication IDs, outbox records, lease and graph replacement protocol. Do not invent a new revision schema or perform migrations.
- Do not change unrelated collection/detail reader shapes, matching semantics or the Task 20E.3 include_v2_projection control. Retain all approved Option B fields and explicit empty-list semantics.
- Inspect authoritative discovery calls for nested transaction/read isolation hazards as well. The before/after checks must detect newer commits, not accidentally share a stale snapshot. If a path is unsupported, fail closed, using the existing error contract.

Evaluate explicit rebuild and sync retry paths, v1 authoritative mode, disabled-v2 projection preparation, v2 confirmation and settled retries. The coherent source-read guarantee must apply wherever an authoritative graph is certified, not only one endpoint.

SQLite/local-only tests may preserve a suitable transaction boundary without unsupported PostgreSQL SQL. They are supplemental. Do not label SQLite tests as repeatable-read concurrency evidence.

### B2. Real PostgreSQL/Fuseki concurrency tests

Use deterministic barriers/events on two separate database sessions, not time.sleep-based guesses. Record isolation and read-only state, transaction identity where useful, exact query order and commit points.

1. With synthetic providers, offerings and certifications, pause between provider and offering hydration. Commit a normal tracked mutation on the second connection. Prove the snapshot reads one coherent committed state; a later commit must not mix row generations within that snapshot. Confirm the associated watermark came from the same snapshot.
2. Prove fresh watermark checks detect the newer committed outbox state before PUT. Depending on the existing retry policy, rebuild from a fresh coherent snapshot or fail without claiming publication success. Real Fuseki final state must correspond to the final committed revision and complete expected response.
3. Repeat with offering/certification changes (including removal/deactivation where applicable) to cover the actual prefetch paths. Verify no cross-provider mixing or unexpected evidence changes.
4. Force a tracked commit during Graph Store PUT and during query verification. The existing bounded retry/fail-closed behavior must remain. Check no stale graph is treated as authoritative by discovery.
5. Force repeated mutations to exhaust the bounded rebuild policy; preserve the original pending publication and recovery path. Do not replay lifecycle mutation.
6. Verify failure of snapshot acquisition, incompatible outer transaction or graph validation does not certify or publish an incomplete graph. Distinguish configuration/read errors from transport errors in internal evidence without altering public contracts.
7. With public v2 disabled, prepare a coherent full v2-capable graph and exact marker; enable v2 only inside the isolated test process and obtain the complete approved response from that same graph.
8. Prove the snapshot is closed before Graph Store network I/O. Confirm fresh watermark comparisons see a newer committed transaction after snapshot exit.
9. Verify v1 authoritative discovery remains revision-only, and existing v1 non-authoritative fallback behavior remains unchanged.

For the known privileged import race, reproduce the pre-fix failure on the exact audit baseline using task-owned fixtures and a scratch worktree if needed. The post-fix supported import path must be rejected. Separately test a tracked race to prove the snapshot independently of the import guard. Do not demonstrate safety by preventing the test interleaving with a mocked no-op.

## 6. Workstream C — Publication observation and late-commit boundary

Reproduce the exact inherited Task 20E.4 late-commit probe: pause after a publication's final post-query watermark check and before settlement, commit a second ordinary lifecycle PATCH, and observe both receipts and discovery. Keep the existing contract and do not claim an absolute no-concurrent-write guarantee.

The accepted consistency boundary to validate and document:
- A successful publication certifies the committed graph at its validated observation point. It does not guarantee no subsequent transaction can commit before the HTTP response is delivered.
- A later committed mutation advances the watermark and must invalidate stale authoritative discovery. Discovery that starts or performs its required final validation after that commit must not return the prior graph as current.
- The later committed publication must use its existing pending receipt when sync is unavailable/busy; recover its original publication UUID, verify complete current graph and repeat idempotent no-op.
- Preserve original publication history and already settled records. No mutation replay, synthetic new publication, global DB lock held across Fuseki network calls, or change in receipt schema.

Check the actual approved specification before relying on this interpretation. If the contract requires a stronger guarantee than the existing observation-point model can safely provide, report the discrepancy and stop for an explicit design decision rather than changing the public contract.

Do not add an extra immediate read check and claim that eliminates every possible subsequent commit. A race after any last check is inherent unless writes are serialized with a defined observation point. Document the verified guarantee precisely. If a tracked mutation escapes the existing authoritative before/after checks, treat that as a real blocker; do not dismiss it as the known late-receipt window.

Re-run the six original lifecycle recovery paths, marker faults, settled retry checks and the rollback guard. An import guard does not retroactively prove historical audit completeness; retain the Stage B rollback restrictions and do not weaken the guard.

## 7. Mandatory integration isolation and regression verification

Before the first write prove fresh task-owned PostgreSQL and real Fuseki identities:
- Private task-only network, exact container IDs, image digests, task labels (mdc.task=20e41), members and aliases.
- No host ports, no persistent/shared volumes, fresh empty base/test DB and all dedicated datasets, temporary task-specific credentials.
- Resolve every expected legacy test alias to these new containers only. Never reuse previous task containers or existing local industrial/validation Fuseki.
- Clear inherited endpoints before Django initialization, including both legacy and authoritative opt-ins. For full Windows suite use the previously verified explicit Python environment launcher rather than a shell assignment that may unset the variable.
- Prove real authenticated Graph Store and SPARQL targets with nonsecret evidence. Stop if target ownership cannot be proven. Clean up only task-owned resources after verification.
- Never record credential values, encrypted payloads, database URLs with credentials or personal/provider data from shared environments.

Required test groups:
- New repeatable import-boundary and coherent-snapshot/concurrency tests (prefer tests/test_task20e41_catalogue_consistency.py).
- Preserve all Task 20E.3 gates A1–A14 within their actual scope and resolve the broader catalogue-wide discrepancy explicitly.
- Promote the material import and late-commit audit probes into tracked regression tests. Retain applicable supplemental probes for canonical reader modes, v1 wrong-marker parity and alternate Graph Store endpoint rejection if not already covered; do not duplicate tests unnecessarily.
- All six Task 20E.1 lifecycle recovery scenarios; original UUIDs, once-only committed writes, idempotent second recovery.
- Real Fuseki marker matrix (missing, stale, wrong, conflicting, malformed and valid) and v2 publication/settled retry checks with verify_visibility=False.
- All 12 explicit v2 operations disabled with flag off; no mutation on rejected requests.
- All 16 complete approved Option B responses checked against real authoritative Fuseki, including immediate discovery sequence.
- All nine curated live v1 parity tests and established full Windows backend regression suite.
- Django check; makemigrations --check --dry-run (isolated only); Ruff on changed Python; git diff --check; approved contract OpenAPI 3.1, JSON Schema/example and package checksum tests.
- No unrelated dependency upgrades or fixes to existing Windows/Linux path assertion.

Historical Task 20E.4 evidence: Windows 667 total, 616 passed, 51 skipped; focused real 380 passed; separate live v1 nine passed; five independent scratch probes. 47 of the 51 skips were separately exercised; four legacy probes disabled. These are comparison points, not required final totals or fresh evidence. Report new actual collected/passed/failed/errored/skipped/expected-failure counts and commands. Do not add overlapping suites or count skips as passes. Identify every changed fixture/test and justify why its original assertions remain meaningful. Record actual Python/Django/DRF/RDFLib/PostgreSQL/Fuseki versions and dependency hashes.

## 8. Acceptance criteria

| ID | Mandatory result |
|---|---|
| C1 | Inventory all supported canonical write paths and their revision/audit coverage; identify remaining privileged bypasses explicitly. |
| C2 | Import service and command reject untracked imports in normal/authoritative operation, with or without public v2; default opt-in off and no public bypass. |
| C3 | Existing tracked lineage blocks bootstrap imports; fresh isolated bootstrap works under explicit offline conditions and an exclusive rebuild/transition procedure. |
| C4 | Original audit import interleaving cannot reproduce a mixed successful authoritative result through the supported importer. |
| C5 | Authoritative PostgreSQL records and watermark are read under one coherent read-only repeatable-read snapshot; materialization complete before exit. |
| C6 | Fresh checks outside the snapshot detect tracked concurrent commits at the specified boundaries; real graph corresponds to the committed snapshot revision. |
| C7 | Deterministic two-session tests cover hydration, PUT, visibility and retry exhaustion; no stale authoritative success for a newer tracked revision. |
| C8 | Late-commit receipt probe reproduces/documented observation-point guarantee; later write pending/recovered, stale discovery 503, no replay. |
| C9 | Complete Task 20E.3 projection/marker and publication confirmation behavior preserved, including all six recovery paths. |
| C10 | Twelve disabled v2 operations, all sixteen real Option B examples, nine v1 parity cases and full regression pass without unexpected failures. |
| C11 | Fresh isolated PostgreSQL/Fuseki identities and test evidence verified; all approved contract/vocabulary/matching/migration/frontend boundaries preserved. |
| C12 | Report corrects the overly broad historical snapshot claim without editing prior evidence and distinguishes application enforcement from owner-controlled operational isolation and historical lineage. |
| C13 | Task branch only, no main/permanent checkout changes, no deployment, shared writes, v2 activation or hosted configuration change. |

If any technical gate is incomplete, report PARTIAL or BLOCKED. If all technical gates pass, report TECHNICAL_REMEDIATION_COMPLETE — PRODUCTION_RELEASE_BLOCKED, with explicit limitations and remaining owner attestations. Never treat a configuration opt-in, a zero audit count or a repeatable-read snapshot by itself as proof that arbitrary external SQL edits cannot cause stale graphs.

## 9. Required report, Git and stop conditions

Publish mdc-catalog/docs/reports_phase4/20E41_MDC_v2_Authoritative_Catalogue_Consistency_Remediation_Report.md with:
- Exact baseline, implementation/report commits, changed-file list and rationale.
- Source path/line references, original audit race and before/after real evidence.
- Import boundary configuration, service/command behavior, durable history check, bypass inventory and operating procedure. Include bootstrap-to-authoritative transition and named owner attestation template; do not invent approval.
- Actual transaction/isolation design, snapshot scope, watermark capture and independent current-commit checks; SQL instrumentation and two-session test evidence.
- Publication observation-point contract assessment, late-commit probe and no-replay recovery.
- C1–C13 acceptance matrix with PASS/FAIL/UNKNOWN, actual tests and limitations.
- Full test commands/counts, skip ledger, isolation and teardown evidence, versions/hashes.
- Remaining release gates: Marketplace server-side caller/ownership policy, qualified DIN/ISO scope, effective hosted settings, historical import/rollback lineage, operational role and exclusive-bootstrap controls, immutable candidate/recovery artifacts, exact target graph preparation, separate staging/promotion/activation/write/recovery approvals.
- Explicit confirmation no shared or Production writes, deployment, alias changes, hosted configuration change or v2 activation occurred.

Before pushing, recheck current GitHub workflows/webhooks/rules, local hooks and Vercel Git linkage using authenticated read-only access. The latest audit reported zero deployment hooks/workflows and no linked Vercel projects; prompt preparation verified no workflow files or rulesets and no linked Vercel projects, but connector could not independently enumerate hooks/workflow collections. Verify using available authenticated local access; if trigger safety cannot be established, retain work locally and report the blocker instead of risking deployment.

Commit only authorized focused implementation, tests, and report on phase4/task20e41-catalogue-consistency-remediation. No merge into main, no historical branch updates, no permanent checkout consolidation or release tag. Preserve all prior evidence.

Stop for separate approval if safe enforcement requires a migration, revision algorithm change, tracked production bulk importer, broad synchronization redesign, contract change, or any shared/hosted operation. Do not initiate Task 20E.5 or Task 20F.

Final response: provide status, exact branch and SHAs, changed files, C1–C13 matrix, real test results, original discrepancy closure evidence, precise remaining guarantees/limitations, owner gates and report link. Stop after Task 20E.4.1. Independent review should focus on the new race and import-boundary evidence, not automatically reopen every previously accepted component.
