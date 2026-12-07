# Task 20E.6 — MDC API v2.0 Repository Consolidation and Read-Only Catalogue Reconciliation

## 1. Authorization, exact commits and objective

The operator authorizes G0 repository consolidation (conditional on fresh safety checks), non-destructive permanent checkout synchronization, a narrowly scoped read-only investigation of the Stage B Module 4 discrepancy, and verification of retained release/recovery artifacts.

Repository: samola4real/mdc_v1
Task branch: phase4/task20e6-consolidation-catalogue-reconciliation
Exact task documentation baseline: d9863661b324dbe790591fa5ba3a2c36b54986ed
Exact accepted runtime candidate AND only authorized new main target: d288f70330d25473f9648b61f62d2cbe182eb81b
Last runtime implementation: 30360798e7338a38fc56b2181c78485386f2c3ce
Expected starting main: 79a432aac1585111c0bc8f344014914b480621fa
Candidate tree: 90515e7d8beee8617a06a7286aff4c30e8a1ae9f
Permanent checkout: C:\Users\Elahi\Desktop\mdc_v1
Prompt: mdc-catalog/docs/prompts_phase4/20E6_MDC_v2_Repository_Consolidation_and_Catalogue_Reconciliation_Prompt.md
Report: mdc-catalog/docs/reports_phase4/20E6_MDC_v2_Repository_Consolidation_and_Catalogue_Reconciliation_Report.md

The task branch descends from the Task 20E.5 dossier so its documentation remains available. Main must advance only to d288f703..., NOT the dossier head, this prompt commit or eventual Task 20E.6 report commit. Do not merge the task branch into main. The exact accepted runtime source/archive remains unchanged.

G0 and the read-only investigation are independent: an unresolved live catalogue discrepancy does not invalidate the accepted isolated implementation or automatically prevent a proven non-deploying repository fast-forward. Conversely, successful G0 does not approve any release or live data change. If one workstream is blocked, finish the other within its authorization.

## 2. Boundaries

Permitted:
- Verify remote refs, source/tree and contract integrity, trigger/permission metadata and worktree safety.
- Ordinary fast-forward main from the exact expected old SHA to the exact accepted candidate SHA, only after all G0 safety gates pass. Synchronize permanent local main non-destructively only if independently safe.
- Read-only public health, filters and discovery on the exact Stage B public origin; POST search is a read operation, not a lifecycle mutation.
- Subject to verified identity, existing authorized access and applicable data-owner permission, read-only aggregate and narrowly targeted evidence for the historical operational pair identified below. No broader provider/audit export.
- Verify artifact files already retained locally, make a backup proposal, and copy only to a specifically approved secure backup destination if one is actually supplied and authorized.
- Add a sanitized Task 20E.6 report to the dedicated branch after trigger checks.

Not authorized:
- No code, tests, contracts, vocabularies, matching rules, migration, lockfile, dependency or frontend edits. No new engineering task.
- No deployment, Preview, staged Production, alias promotion/restore, rollback, Vercel settings/protection/project/Git integration change, Cloudflare/tunnel changes, or API v2 activation.
- No shared/Production DB write, migration, import, provider PATCH/POST/DELETE, graph PUT/DELETE/rebuild, sync/retry/lease recovery, seed, restore, purge, role/grant changes, worker stop/restart or write freeze implementation. No real mutation smoke tests.
- No private data outside the minimum necessary evidence; no raw payloads, actor identifiers, credentials, secret values, connection strings, encrypted env dumps or production record exports in report/logs. Do not pull env files, decrypt secrets, bypass authentication, create read-only roles, provision branches/datasets or reuse the industrial graph.
- No force push, hard reset, clean, stash/pop/drop, overwriting local changes, changing Git protection/integrations to force success, tags, or moving any other accepted branch.
- No joint M6 prerequisite, Marketplace UI work, Task 20F, Keycloak, hosted frontend, AWS migration or dynamic vocabulary/AI extensions.
- No new owner approvals inferred from this task. Operator authorization of these specified actions is not evidence that a different data/security owner has approved access, manufacturing scope or production changes.

## 3. Required source and historical evidence

Reopen these files at the exact dossier baseline and record references:
- mdc-catalog/docs/reports_phase4/20E5_MDC_v2_Final_Release_Readiness_Report.md
- mdc-catalog/docs/reports_phase4/20E5_Release_Decision_Register.md
- mdc-catalog/docs/reports_phase4/20E5_Release_Candidate_Artifact_Manifest.md
- mdc-catalog/docs/reports_phase4/20E5_Controlled_Release_and_Recovery_Runbook.md (G0 and D/G2)
- mdc-catalog/docs/reports_phase4/20E_MDC_v2_Controlled_Backend_Release_Report.md
- mdc-catalog/docs/reports_phase4/16F_MDC_Final_Production_Release_Report.md
- mdc-catalog/docs/reports_phase4/assets/task16f-final-production-release/stage-b/production-promotion.json
- The corresponding deployment-and-integrity.json and focused-api-matrix.json, plus R2/R3 pairing evidence.
- Task 20E.4.1 accepted report, 20D.1 contract revision and approved v1 contract/evidence.
- mdc-catalog/docs/contracts_v2/01_Implementation_Plan.md.
- Exact Stage B source ff025fd7b0b9d411cabd7a08f78362767562f6ee for request normalization, strict matching, RDF reconstruction, runtime search/fallback and revision checks. Do not evaluate the live Stage B response against only the newer v2 matcher. Compare candidate v1 behavior separately if needed, in isolated read-only/offline evaluation, not by running candidate against shared targets.
- Candidate backend/apps/providers/models.py, catalogue_sync_service.py (_catalogue_write_watermark, _revision_for_watermark), RDF mappings/generator and runtime search. Verify actual model fields and RDF terms before writing SQL/SPARQL queries.

Prior reports establish:
- 30 Nov 2026 12:32 UTC Stage B cutover returned one eligible offering, tasowheel_precision_gears, both aliases, default strict v1 Module 4, no fallback.
- 6 Dec 2026 Task 20E preflight returned three matches. Its read-only historical DB inspection found 99 outbox events, zero unsettled, latest event 2026-11-30T14:55:37.692374Z, revision 3eb9c24a2d036652f73b76a6696551b4ed765b67b72447298376a00187aa79b1, equal to queried Fuseki revision; projection marker absent.
- 7 Dec 2026 Task 20E.5 independently recorded three results twice on the public alias, unchanged deployment ID.
The latest historical event was after the cutover search. This is a lead to investigate, not proof of cause or of a valid current result. The historical expected count is not an immutable fixture for a dynamic operational catalogue.

## 4. Workstream A — G0 exact remote main consolidation

A1. Before any ref update, fetch and verify:
- remote main equals expected 79a432aac1585111c0bc8f344014914b480621fa; if already exactly d288f703... record no-op; otherwise if changed/diverged, stop the ref update and report exact state.
- task20e41 head equals d288f703..., dossier head equals d9863661..., task branch based on dossier plus prompt only.
- expected main is ancestor of d288f703..., candidate tree is the exact stated tree, accepted runtime implementation remains 30360798....
- Full main-to-candidate diff is within accepted scope (45 paths reported at Task 20E.5; verify, not assume); compare accepted 83 contract/source artifact blobs and original/successor checksums. No unexpected tracked configuration, secret or dependency changes. Successor 20D.1 ZIP SHA256 411dee9367b313055fdfd0638e2eccd6317b19f772f7116de43d16635830562f; YAML SHA256 0f109c8824d9827d88627787b587419b19a7486a72b329ab6afd95663326c9e3. Preserve original package. Do not repackage or alter the accepted source.
- Fresh authenticated repository workflow files AND registered workflows, repository/org rules and protections applicable to main, webhooks, local Git hooks/config, external CI/deployment integrations and push permission. Vercel all relevant team projects, Git links/origin connections, deploy hooks and integrations; verify both stable aliases and current deployment IDs, frontend project identity. Use authenticated read-only CLI if connector does not expose collections. Do not dump hook URLs/secrets or credential data.
- Prompt preparation verified branch identities, no workflow files/rulesets and no linked Vercel projects/origin connections; connector could not enumerate repository hooks or Actions workflows. Task 20E.5 documented successful authenticated checks. Refresh the full check before main push; previous evidence is not sufficient if safety remains unknown. If cannot establish non-deploying update, do not push main.

A2. Preflight permanent workspace independently (section 5) before remote update so no unexpected overlap is hidden. Report any local-only blocker. Do not use the permanent checkout for report authoring. Use separate linked worktree or clean clone for branch work.

A3. If all main prerequisites pass, run an ordinary authorized fast-forward, not force:
git fetch origin main phase4/task20e41-catalogue-consistency-remediation
git merge-base --is-ancestor origin/main d288f70330d25473f9648b61f62d2cbe182eb81b
git diff --name-status origin/main d288f70330d25473f9648b61f62d2cbe182eb81b
git push --dry-run origin d288f70330d25473f9648b61f62d2cbe182eb81b:refs/heads/main

Immediately recheck expected remote main and trigger safety; then only if satisfied:
git push origin d288f70330d25473f9648b61f62d2cbe182eb81b:refs/heads/main

Use ordinary non-force push; no force-with-lease. If another ref update or new deployment trigger is detected, stop. Do not automatically reverse an already completed ref update. Record exact pre/post remote SHA and compare. Verify other accepted branches and both aliases unchanged, no unintended deployment created or queued, and hosted frontend untouched. Do not claim production changed merely because Git main advanced.

## 5. Workstream B — permanent checkout synchronization

In C:\Users\Elahi\Desktop\mdc_v1:
- Verify actual branch, HEAD, worktree registration, remote, git status (including staged/unstaged/untracked), local-only commits, active merge/rebase/cherry-pick state. Record nonsecret fingerprints, not file contents. Inventory ignored config and lockfiles, dependency directory identity, and both stash IDs. The previously reported eight changed paths (three modified, five untracked) and two stashes are reference evidence, not assumptions.
- Compare incoming diff against all changed, staged, untracked and relevant ignored paths, including Windows case-insensitivity, file/directory prefixes, symlinks/reparse points and potential ignored-file overwrites. Do not rely solely on git merge --ff-only to protect ignored files. Inspect index and worktree state; do not copy private config into repo.
- If local branch is not main, local history is not the expected ancestor, overlaps exist or safe preservation is uncertain, do not switch branches or overwrite/stash changes. Record precise blocker and leave local checkout unchanged; safe remote G0 may still be reported independently.
- If all local safety checks pass and remote main is verified at exactly d288f703..., fetch main and use git merge --ff-only --no-overwrite-ignore origin/main (verify supported Git options locally). Confirm exact local HEAD and branch. No installs, dependency refresh, app startup, frontend restart, test against inherited .env, local config change or new ports. Preserve original staged/unstaged diffs, file hashes, untracked and relevant ignored files, lock/dependency directory identity, and stash IDs.
- Compare pre/post fingerprints and status. If unexpected change occurs, stop and report; no automated reset or corrective overwrite.

## 6. Workstream C — focused read-only Module 4 reconciliation

### C1. Exact target and safe access

Historical target:
Vercel team mdc19, team_I4nYKNWyc91uzbkoYpRIWk08; backend project prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j, maasai-mdc-v1.
Stable aliases maasai-mdc-v1.vercel.app and maasai-mdc-v1-mdc19.vercel.app.
Stage B dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh, historical source ff025fd7b0b9d411cabd7a08f78362767562f6ee.
Neon project mute-cell-38148661, branch br-wild-haze-aej09lb1, database mdc_validation.
Fuseki query endpoint https://fuseki.maasai-mdc.com/mdc_validation/sparql; corresponding historical default graph, not the industrial /mdc dataset.

The operator authorizes read-only reconciliation of this exact historical pair, not arbitrary alternate production/private resources. Before accessing nonpublic metadata/records, establish existing authorized read-only access and confirm exact identity and owner permission for the specific scope; do not assume project-level env metadata proves current deployment pairing. If owner/target/access evidence missing, public discovery and historical comparison can still proceed; mark private corroboration UNKNOWN. No new credential, role, secret retrieval, protected-alias bypass or target change. Use existing read-only role/session and secure authentication without printing it. If protected alias cannot be accessed lawfully through existing credentials, record limitation rather than disable protection.

C2. Historical comparison and public requests
Retrieve exact cutover request body from production-promotion.json. Compare with any retained Task 20E and 20E.5 request evidence; if only summary available say so. Replay only the read-only strict discovery request with a fresh correlation ID:
{
  "contract_version": "1.0",
  "request_id": "<unique task20e6 identifier>",
  "consumer_id": "mdc-stage-b-cutover-verification",
  "service_category": "precision_gears",
  "part_family": "gear",
  "part_type": "spur_gear",
  "requirements": {"part_family_specifications": {"module": {"exact": 4}}}
}
Omitted match_policy is default strict; verify Stage B actual normalizer. Preserve consumer_id for equivalent replay (historical verification label, not a real user's identity). Do not use other requirement names, add certifications or change match mode. Run one repeat and optional omitted-version equivalence check. Keep requests bounded. Record public origin, deployment mapping, UTC timestamp, request ID, status, version, result count, offering IDs, match status/field evidence/unknowns and any fallback/warnings. Do not dump complete provider payloads. Validate exact identity of each eligible offering, not only count. Compare all relevant technical fields; distinguish earlier 200 three from actual present response if changed. If live alias is no longer Stage B, stop Stage B equivalence claims and request new target approval.

C3. Aggregate PostgreSQL snapshot
Only against the verified exact database/branch, with existing authorized read-only role/session, open one short REPEATABLE READ READ ONLY transaction before first data query; confirm transaction_read_only=on and actual isolation/database identity, bounded timeout, rollback/close. Use SELECT only, no commands that acquire write leases or change records. Verify table/model names from accepted source. Return aggregate totals and status/version counts for providers, offerings, certifications, publication and outbox, provider migration inventory, and count/max(created_at) of all outbox events. Independently calculate exact revision using current accepted _revision_for_watermark: SHA256 of UTF-8 count:latest_isoformat (Django UTC timestamp isoformat or none), not a guessed SQL timestamp representation. Compare with historical 99-event watermark and known revision. Verify persisted v2 aggregate counts and audit/outbox consistency only if permitted; zero count does not establish historical completeness. Do not execute a management command with unverified Django settings against live services. A SELECT-only equivalent is preferred.

To reconcile the three PUBLIC offering IDs, if specifically permitted by the catalogue/data owner and needed, retrieve minimum targeted canonical evidence and lineage from the same authorized snapshot: corresponding provider/offer IDs, active state, service category, family/type, relevant module range/exact evidence, created/updated timestamps and aggregate/targeted operation, status, contract version, publication/outbox timing and entity linkage. Do not retrieve submitted_payload, normalized_payload, private custom fields, contact details, actor IDs or unrelated rows. Review actual schema and deletion/audit redaction behavior; do not infer legitimacy from identifier naming or timestamps. Compare event times after 30 Nov 12:32 UTC and historical 14:55:37.692374Z latest timestamp; correlate only with proven matching record IDs. If target-specific private reads not approved, limit to aggregate data and request owner verification. No full record dump/export, backups, branch creation, direct DML or test fixture creation.

C4. Fuseki corroboration
Only verified historical query endpoint and default graph; use SELECT or ASK (query protocol only, never update). Obtain graph triple count, distinct catalogueRevision and catalogueDiscoveryProjectionVersion RDF terms on https://maasai-project.eu/ontology/mdc#CatalogueState, and minimal relevant offering scope/module evidence for public matching IDs if authorized. Use actual Stage B RDF identity mapping and predicates, not invented SPARQL. No broad graph export, Graph Store write, rebuild, marker mutation or queries to industrial dataset. Verify correct datatype/cardinality of revision; absence of 2.0 marker on Stage B is historical expected state, not permission to repair it.

Capture PostgreSQL watermark and query-visible Fuseki revision before/after the public/targeted comparison where possible using fresh read-only observations. If changed during window, label observations non-comparable or repeat once; no write freeze under this task. Matching watermark is necessary but does not prove complete data equivalence, historical lineage or effective live deployment pairing. Distinguish:
- independently confirmed pair/marker state;
- historical pairing and current public response;
- effective deployment-scoped target and actual authoritative mode/fallback (require actual evidence).
Do not conflate source default, project env names, historical config and current effective values. Do not claim a live snapshot spanning two systems.

C5. Reconcile results
Produce a compact per-offering matrix: public ID, historical/current membership, active/scope/module evidence, Stage B rule outcome, minimal lineage/timing evidence, owner confirmation status. Exact expected current eligible set can be approved only when evidence and catalogue owner confirm legitimacy and completeness; matching technical eligibility is distinct from authorized provenance. Consider legitimate tracked changes, remaining historical fixtures, untracked import, alternative backend/fallback, request differences and actual matching defect, but report only supported causes. If additional offering is a test record, do not delete, deactivate or alter it. If graph mismatch or defect found, document precise reproduction, affected scope and proposed later action for owner approval. Do not change v1/v2 matching or demand historical count one. If root cause remains unknown, keep live parity gate blocked and specify exact evidence needed. Avoid a new full test cycle: accepted 401 focused, 618 Windows, nine parity and local artifact evidence remain historical accepted evidence. Optional offline evaluation of approved synthetic fixtures or minimal permitted sanitized evidence may support analysis, but no new shared execution or tests against inherited configuration.

## 7. Workstream D — retained artifact checks and backup readiness

Reopen exact 20E.5 artifact manifest. Verify existence, file size and SHA256 for all eight named retained files under:
C:\Users\Elahi\AppData\Local\MaaSAI\mdc-task20e5-retained-d288f703\

Compare every checksum to the published manifest (source tar, runtime tar.gz, Python image tar, dependencies.txt, wheel-install.json, adapter-inputs.sha256, rehearsal.py, run-rehearsal.sh). Verify read-only retention and candidate source/tree provenance without modifying contents. Report actual paths and checksums, missing/different files as blocker. Do not rebuild/replace accepted artifacts or silently create new hashes. Do not copy to an unapproved cloud service, GitHub or external destination. If named custodian and exact approved durable backup destination have not been supplied, propose them and mark backup/custody pending. Only if explicitly approved destination already provided and authorized, verify secure destination, copy non-destructively without overwrite, rehash and document retention/retrieval owner. A local duplicate is not an independent durable backup. Hosted artifact/build resolver remains unverified; no build/deploy and no dependency changes here.

## 8. Acceptance and deliverables

Publish only one new sanitized report at the specified 20E6 path on the dedicated task branch. No edits to previous dossiers or main beyond the exact accepted source fast-forward. Include:

| ID | Gate |
|---|---|
| G0-A | Exact source/tree/contract integrity, ancestry and fresh no-deploy trigger/permission evidence. |
| G0-B | Remote main safely fast-forwarded to d288f703... or verified already there; all other historical refs preserved. |
| G0-C | Permanent checkout exact candidate HEAD and original working changes/index/ignored config/dependency/stashes preserved, or precise safe-stop blocker. |
| R1 | Historical request/result timeline and current exact public offering IDs/technical match outcomes verified. |
| R2 | Authorized exact DB aggregate and graph revision/marker evidence, target pairing, read-only transaction and before/after consistency limitations recorded. |
| R3 | Additional offering technical eligibility and provenance explained, or explicit UNKNOWN and precise owner evidence needed. Current expected eligible set requires actual owner confirmation. |
| F1 | All retained artifacts verified against exact manifest; custody/backup status explicit. |
| S1 | No deployment/alias/config/data/mutation/activation/frontend changes; safe publication and preserved evidence. |

Use PASS/FAIL/UNKNOWN/NOT APPLICABLE with exact source/command/output references and evidence grades (source-confirmed, independently verified, historical/report-derived, owner-attested). Separate G0 result from reconciliation result and artifact custody; a blocked independent workstream does not erase completed work. Suggested final status:
CONSOLIDATION_COMPLETE — CATALOGUE_RECONCILIATION_COMPLETE — PRODUCTION_RELEASE_BLOCKED, only if G0 and reconciliation actually complete with required owner attestation;
CONSOLIDATION_COMPLETE — CATALOGUE_RECONCILIATION_PENDING — PRODUCTION_RELEASE_BLOCKED if G0 succeeds but evidence remains incomplete;
or PARTIAL/BLOCKED with exact subgate status. Do not report G0 complete if only remote changed and local synchronization blocked. Distinguish backup verification from approved durable backup.

Report exact branch/report commit, main before/after, local HEAD and preservation fingerprints, verified alias/deployment IDs before/after, source checksums, historical and current request/outcome matrix, query/transaction evidence (sanitized), revision comparisons, lineage and expected set decision, artifact results, unresolved owner decisions. If no permission for private reads, report public-only result and exact requested narrow read-only permission. Include all remaining 20E.5 gates (Marketplace ownership policy, qualified DIN/ISO, operational lineage/writer controls, hosted settings/resolved dependencies/rollback eligibility, exact staging/graph/promotion/activation approvals). Do not claim these resolved by consolidation.

Before pushing report, repeat authenticated trigger checks; if unsafe/unknown retain local report and disclose exact blocker. No force or merge. Verify task branch adds only prompt and report; main exact accepted candidate only. Do not initiate G1, G2, G3, G4, Task 20F or other tasks. Stop after Task 20E.6. Return concise exact outcomes and next actionable owner decisions, not another broad audit.
