# Task 20E.5 — Controlled release and recovery runbook

**Planning only.** Each phase below needs a separate recorded approval. Keep the existing Stage B service in place until the owners approve the exact next action and its conditions pass. This runbook supersedes the obsolete Task 20E.1 procedure that blocked graph preparation with public v2 off. The earlier evidence remains historical. [Historical runbook](20E1_Recovery_and_Rollback_Runbook.md) · [Decision register](20E5_Release_Decision_Register.md) · [Checksummed artifacts](20E5_Release_Candidate_Artifact_Manifest.md)

Record the named authorizer, operation and time window, Vercel team/project and deployment or build ID, source and checksums, exact database and graph identities, effective flags, allowed write paths, responsible credential custodian, incident lead, expected checks and abort destination. Use the same record for any incident intervention. Keep secret values in approved custody.

| Phase | Approval and prerequisites | Required evidence before moving on |
| --- | --- | --- |
| G0 Repository consolidation | Operator approves an exact fast-forward SHA and separate local sync. Verify trigger safety and local overlaps immediately before each operation. | Main points to the authorized SHA. User checkout fingerprint and stashes preserved. Vercel alias mappings unchanged. |
| G1 Protected isolated staging, v2 off | Operator and release owner approve exact CLI target and separate task-owned hosted DB/graph, named in approval. Security owner verifies protection, approved access and an independent write barrier. Grant graph/data writes only to explicitly approved isolated rehearsal operations. | Hosted build ID, resolved Python/dependencies and settings evidence. Demonstrate protected origin, v1 continuity, explicit v2 rejection with authenticated route prerequisites, 403/401 on blocked writes, CORS/ETag, same source and data target. |
| G2 Prepare the exact operational authoritative graph | Operator and data/Fuseki owners approve exact graph PUT and exclusive window. Code is already capable of complete v2 projection while public v2 stays off. Owner verifies historical lineage, paired endpoints/credentials, approved migrations, freeze and no other writers. | PostgreSQL before/after fingerprint, full projection/read-back, current revision and singleton marker, unchanged data/audit/outbox, v1 continuity. If a separate migration is required, stop and get precise approval first. |
| G3 Off-state stable backend promotion | Separate operator approval identifies one protected Production build with no alias assignment yet, the exact operational DB/graph and signed auth/access transition, acceptable rollback and live smoke policy. Confirm G2 evidence and no bypass via v1. | Both stable aliases point to that same deployment. Verify intended protection, v1 health + filters + representative search, v2 fail-closed, CORS/ETag/cache and authoritative checks. No frontend switch. |
| G4 API v2 activation | Separate exact deployment/config approval. Approve Marketplace ownership and DIN/ISO, usable recovery, owner attestation and effective write policy. A second artifact may be required because settings are captured per deployment. Stage it without stable aliases and reverify before approved activation. | Verify all intended version routes, approved read-only v2 filters/validation/search and unchanged v1 policy. All negotiated v2 mutation routes can become available. Any real smoke write needs its own exact fixture and permission. |
| G5 Demo UI | Stable v2 and separate Task 20F authorization for existing MDC localhost demo only. | Outside this dossier. External Marketplace UI stays with its developer. Hosted frontend/Keycloak remains deferred. |

## G0 — Proposed fast-forward, subject to future authorization

At preparation, remote main is `79a432aac1585111c0bc8f344014914b480621fa`. It is an ancestor of `d288f70330d25473f9648b61f62d2cbe182eb81b`. The two trees differ at 45 paths with approved backend tests and code, a successor contract package and reports. The eight tracked/untracked local-change paths have no exact-name intersection with that diff. Compare file/directory prefixes, case on Windows, ignored files and pending new changes again immediately before moving anything. The current modified files, configuration, node_modules and two stashes must stay in place. If there is a new overlap or branch movement, stop for a scoped preservation plan. No stash, overwrite, reset, forced push or clean.

```powershell
# FUTURE G0 ONLY. Verify authenticated trigger metadata outside these commands.
git fetch origin main phase4/task20e41-catalogue-consistency-remediation
git merge-base --is-ancestor origin/main d288f70330d25473f9648b61f62d2cbe182eb81b
git diff --name-status origin/main d288f70330d25473f9648b61f62d2cbe182eb81b
git push --dry-run origin d288f70330d25473f9648b61f62d2cbe182eb81b:refs/heads/main
# Only with recorded main publication approval and expected refs:
git push origin d288f70330d25473f9648b61f62d2cbe182eb81b:refs/heads/main
# Only in the permanent checkout with explicit local update approval and zero overlaps:
git fetch origin main
git merge --ff-only origin/main
```

Record pre/post local branch, HEAD, status, file and diff hashes, ignored configuration fingerprints, dependency-directory identity and stash IDs. Check both aliases before and after the approval window. Dossier-only descendants may follow if separately approved and proven documentation-only. Repo checks cover workflows, repository deploy webhooks and rules, active local hooks and Vercel Git connections. [Readiness evidence](20E5_MDC_v2_Final_Release_Readiness_Report.md)

## G1, G3 and G4 — Proposed deployment and verification

The existing backend project is `mdc19/maasai-mdc-v1` (`prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j`). Both stable aliases are currently bound to Stage B `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh`. R3 `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it` is a historical fallback. A READY record alone does not establish rollback eligibility or catalogue compatibility. No exact staging project/root, database, graph or build ID has been approved. Fill those in before running any proposed command.

- Use the approved clean upload directory containing the pinned `mdc-catalog/pyproject.toml` and `backend.config.wsgi:application`. Verify project/root and exact runtime/lock resolution on the uploaded source. Keep credentials and unrelated builds out of the upload. A rehearsal on an isolated database stays isolated. A Production candidate configured for the real operational target is a separate verified build or deployment even when it uses the same source.
- For a specifically approved protected isolated Preview, the planned command is `vercel deploy <approved-clean-upload-directory> --scope mdc19` after exact project, isolated data, ingress barrier and securely supplied environment are verified. No Git integration changes. If later authorizing an off-state Production candidate, use `vercel deploy <approved-clean-upload-directory> --scope mdc19 --prod --skip-domain` with the exact approved project and deployment-scoped settings. Verify no stable alias assignment. Inspect `vercel inspect <resulting-deployment-id> --scope mdc19` through authorized access and compare build/source identifiers. Verify supported behavior against the approved CLI version.
- Preview promotion can rebuild with Production variables. Do not equate the verified Preview with a promoted build. Vercel documents no rebuild when promoting a staged Production deployment. Only after independent same-ID verification and G3 approval use `vercel promote <verified-staged-production-id> --scope mdc19`. Verify both expected aliases point to exactly that ID. Do not assume compatibility when flags, environment, dependencies or dataset change. [Vercel promotion](https://vercel.com/docs/deployments/promoting-a-deployment) · [Deploy and staged Production options](https://vercel.com/docs/cli/deploy) · [Python runtime](https://vercel.com/docs/functions/runtimes/python)
- Smoke GET `/api/health` and `/api/catalog/filters` plus POST `/api/service-discovery/search` with v1 omitted/default or explicit v1 and approved Module 4 read case. Compare version, eight certification codes, expected authorized results, latency and existing alias access policy. When off, explicit v2 must not become negotiable on the candidate. Verify all 12 against protected staging using trusted callers where required. During activation use approved read-only filters, validation and exact Option B search without silently executing lifecycle mutations. Check intended CORS origin, exposed ETags/cache in both versions, stale-guard behavior and no newly unsettled events. Stop at first mismatch.

## D/G2 — Data attestation and exact graph preparation

The historical operational pair is Neon project `mute-cell-38148661`, branch `br-wild-haze-aej09lb1`, database `mdc_validation`, and the default graph for `https://fuseki.maasai-mdc.com/mdc_validation`. The historical report records `/sparql` and `/data?default`. The current deployment-scoped values and identities need approval and verification. Never target the industrial graph. [Stage B historical evidence](16F_MDC_Final_Production_Release_Report.md#7-stage-b-meeting-priority-release-30-november-2026)

For a separately authorized aggregate attestation, use a read-only role against the owner-confirmed exact database, with a `REPEATABLE READ READ ONLY` transaction. Return aggregate counts only. Example collection, to be approved first:

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT current_database(), current_setting('server_version'), current_setting('transaction_read_only');
SELECT count(*) FROM providers_provider;
SELECT count(*) FROM providers_offering;
SELECT count(*) FROM providers_providercertification;
SELECT count(*), max(created_at) FROM providers_cataloguesyncevent;
SELECT status, count(*) FROM providers_cataloguesyncevent GROUP BY status;
SELECT contract_version, status, count(*) FROM providers_providerpublication GROUP BY contract_version, status;
SELECT name FROM django_migrations WHERE app = 'providers' ORDER BY name;
ROLLBACK;
```

Use the release package `python backend/manage.py check_stage_b_rollback_boundary` only with authorized read-only access. It refuses incompatible or missing PostgreSQL evidence. A zero persisted-v2 count does not prove Stage B builder/target compatibility or historical lineage. Read-only SPARQL on the paired query endpoint should collect only graph count, the singleton catalogue revision and the singleton version marker from the exact terms defined in the candidate. Use the following two queries on the paired query endpoint after read-only approval. In an authorized exclusive window, compare a sanitized full projection fingerprint from the canonical snapshot and the same graph read back. Cross-check actual v1 continuity and representative approved Option B projections without enabling public v2 on a shared target during off-state preparation. Project-level presence of a query variable proves neither Graph Store pairing nor effective deployment settings. Any nonpublic access requires exact read-only approval.

```sparql
SELECT (COUNT(*) AS ?triples) WHERE { ?s ?p ?o }

PREFIX mdc: <https://maasai-project.eu/ontology/mdc#>
SELECT ?predicate ?value WHERE {
  VALUES ?predicate { mdc:catalogueRevision mdc:catalogueDiscoveryProjectionVersion }
  mdc:CatalogueState ?predicate ?value .
}
```

Only with G2 write approval, after freezing v1/v2 and all operational writers and excluding workers, verify the approved inputs and execute from the verified release artifact:

```text
python backend/manage.py sync_service_discovery_catalogue --rebuild
```

That command replaces the authoritative graph and must only touch the approved default graph. It does not import provider data or fabricate outbox events. Verify row counts and before/after evidence, current revision, exact singleton projection marker, full graph projection/read-back and v1 continuity. A bare empty-outbox revision can recur across different bootstrap data. Continue to hold traffic if any check fails. Never use the legacy YAML importer on an operational target.

## Recovery, stop conditions and reopening

- Hold v1/v2 mutation ingress including registration and add, disable competing operational jobs under explicit authority, retain journals and graph evidence, and identify the first failing revision. Freeze must use approved effective controls at ingress and worker/data layers. A v2 flag alone leaves v1 writes reachable.
- Stop for any observed stale/revision/marker inconsistency, unexpected pending receipt, provider integrity drift, alias or auth/CORS mismatch, unexplained transport failures, or denied writes becoming reachable. Treat known pending 503 as a committed database change and keep the original ID. Operational latency or backlog tolerances require owner attestation. The first correctness failure blocks reopening regardless of tolerance.
- Before first persisted v2 mutation, consider Stage B restoration only after authorized read-only audit, attested history, actual catalogue and graph compatibility with its older builder and exact Vercel rollback eligibility. Stage B is currently `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh`. A 0 count by itself or a READY record alone is insufficient. Only with exact recovery approval, the platform command would be `vercel rollback <verified-eligible-stage-b-id> --scope mdc19`, followed by checks of both aliases and target parity.
- After any persisted v2 mutation, including pending, deleted or redacted, Stage B rollback/rebuild is prohibited. Use the pinned v2-compatible package, real management entrypoint and approved deploy-compatible forward repair. No original mutation replay, silent snapshot restore, data deletion, stale graph replacement or alternate endpoint.
- If separately authorized to write to the exact operational graph, recover the original publication using `python backend/manage.py sync_service_discovery_catalogue --publication-id <existing-uuid>`. Preserve the database and evidence. Repeat the same ID under approval and verify idempotent no-op, current revision and singleton marker, expected business state and unchanged unrelated records. A second transport/auth failure keeps the barrier in force. Escalate to release lead and credential/Fuseki owners to restore the tested route under separate permission.
- Record alias IDs, access and v1/approved v2 smoke, revision/projection, pending and failed event aggregate and full before/after integrity evidence. Reopen traffic only after named operations, data and security owners agree and the operator authorizes reopening. No phase grants permission for Task 20F.
