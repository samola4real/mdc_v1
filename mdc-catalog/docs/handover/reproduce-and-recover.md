# Reproduce MDC and prepare recovery

Use a fresh checkout, environment and task-owned services. The following commands are for a new local or isolated synthetic installation. Operational data, DNS, IAM, alias assignment, recovery and deploying a new artifact each require the applicable owner approval. Do not copy the existing workstation's service secret files into a new installation.

## 1. Pin the source and build inputs

1. Obtain normal GitHub read access. Clone samola4real/mdc_v1 into a fresh directory, switch to detached commit 027bc94e97ff32990f7b69b0aedab693321bd300 and run git status --short and git fsck --full --strict. Verify the backend tree cfc60760c40d81d33d49ee35b5dd1847493f04c1 and frontend tree 05c9555afaff7ac4166b3ea69ea4952f1e15b26a using git rev-parse HEAD:mdc-catalog/backend and git rev-parse HEAD:mdc-catalog/demo-frontend. The accepted production deployment used R7B commit 2bf88cfa0e251ba893dd49e5bfaed489f13e2d4a. Use that exact deployment source plus its overlay for artifact reproduction.
2. Install Python 3.12.14 and Node 22.x with npm. From mdc-catalog in PowerShell, create a fresh virtual environment and derive exact distribution pins from the accepted G1 manifest. The same 49 names and versions were attested on R7B. A Windows install can have platform-specific wheels and resulting file hashes.

   ~~~powershell
   python -V
   node -v
   python -m venv .venv-repro
   $python = (Resolve-Path .venv-repro/Scripts/python.exe).Path
   $manifest = Get-Content docs/reports_phase4/G1_staging_inputs/packaging_verification_manifest.json -Raw | ConvertFrom-Json
   if ($manifest.inputs.distributions.Count -ne 49) { throw 'Unexpected distribution count' }
   $manifest.inputs.distributions | ForEach-Object { "$($_[0])==$($_[1])" } |
     Set-Content -Encoding ascii .venv-repro/accepted-requirements.txt
   & $python -m pip install -r .venv-repro/accepted-requirements.txt
   if ($LASTEXITCODE) { throw 'Dependency installation failed' }
   & $python -m pip check
   ~~~

   Use bin/python instead of Scripts/python.exe on POSIX. If the pins cannot be installed on a platform, use an approved Linux amd64 environment. Do not substitute versions to obtain a passing release test. Compare installed distributions with the manifest, recording virtual-environment tooling such as pip separately. The unpinned development requirements and partial lock are insufficient proof of hosted artifact identity.
3. For an exact Linux artifact, obtain the checksummed Container overlay, base image digest and immutable dependency archive from the release custodian. Check the bundle manifest, Python executable SHA-256 0e6475dfda68a9b2d93501449fc47593ca169010e8f4881577b97463fd0c1263 and dependency tree SHA-256 d6bbe67f83cd123c660218c9c8ea40f57fbf8dd9c0a5d56859ecae81de60e81e against R7B's build and runtime attestations. Source and package pins alone do not reproduce the original hosted artifact or localhost build byte for byte. [G1 packaging manifest](../reports_phase4/G1_staging_inputs/packaging_verification_manifest.json) · [R7B build evidence](../reports_phase4/G4_2_R7B_MDC_Published_Catalogue_Read_Correction.md#protected-staging-checkpoint).

## 2. Start a clean local backend

Start with no .env files, inherited deployment variables, workload credentials or operational network routes. Audit variable names before launching without showing their values. From mdc-catalog, the following starts a SQLite smoke profile. Confirm port 18000 is free and port 9 has no listener. Use a disposable session for these variables.

~~~powershell
$env:DATABASE_URL = ''
$env:FUSEKI_QUERY_ENDPOINT = 'http://127.0.0.1:9/no-fuseki'
$env:FUSEKI_UPDATE_ENDPOINT = 'http://127.0.0.1:9/no-fuseki'
$env:SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT = ''
$env:SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT = ''
$env:MDC_CATALOG_SYNC_ENABLED = 'False'
$env:MDC_CATALOG_AUTO_SYNC_ENABLED = 'False'
$env:MDC_DEMO_API_ENABLED = 'False'
$env:MDC_PROVIDER_PUBLICATION_ENABLED = 'False'
$env:MDC_PROVIDER_VALIDATION_ENABLED = 'False'
$env:MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED = 'False'
$env:MDC_API_V2_ENABLED = 'False'
& $python backend/manage.py migrate --settings=config.settings_local --noinput
if ($LASTEXITCODE) { throw 'Local migration failed' }
& $python backend/manage.py check --settings=config.settings_local
if ($LASTEXITCODE) { throw 'Local application check failed' }
& $python backend/manage.py runserver 127.0.0.1:18000 --settings=config.settings_local
~~~

In another shell GET /api/health and /api/catalog/filters on http://127.0.0.1:18000 and expect 200. This profile verifies startup and local contract behavior. PostgreSQL transactions, real Fuseki synchronization and authoritative discovery require the paired services below.

## 3. Establish authoritative synthetic data and exercise publication

1. Use PostgreSQL 16 and Fuseki 5.1.0 from approved immutable images. Inspect exact version and digest before use. Create a fresh private Docker network, a uniquely labelled PostgreSQL database and dedicated TDB2 dataset, for example mdc_repro, with two new persistent volumes. Set up a fresh migration/bootstrap identity and a limited runtime role. Keep raw database and Fuseki ports in the network, or bind to loopback only when using a host-side backend. Run the backend, migration and verification runner on the isolated network for full parity. For Fuseki use the TDB2 startup form /jena-fuseki/fuseki-server --tdb2 --loc=/fuseki/databases --update /mdc_repro with a private authentication file and the dedicated volume. Retain the graph writer only on the exact authenticated default Graph Store route through a scoped gateway. Do not expose the raw service. Verify rejected unauthenticated writes, admin, SPARQL update, named-graph and unrelated-dataset requests before generating test data. The [isolated 20G.2 harness](../reports_phase4/assets/20g2-local/verify_isolated_trusted_api.py) records the topology, database binding check, readiness and task-owned cleanup pattern. The [writer ACL rehearsal](../reports_phase4/assets/g42-r2a/README.md) supplies the non-admin writer tests and Shiro template. Their historical image references require validation before reuse.
2. In the clean setup process inject only the verified synthetic DATABASE_URL. Confirm current_database(), current_user and that the target has no tables. Run migrations from step 2 there. Before any publication or outbox history, enable MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED for the setup process only. Keep API v2, provider publication, Preview proof and both synchronization flags false, and keep both service-discovery Fuseki endpoint settings blank. From mdc-catalog, run:

   ~~~powershell
   $env:MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED = 'True'
   $env:MDC_AUTHORITATIVE_PREVIEW_PROOF = 'False'
   & $python backend/manage.py import_service_discovery_providers --directory docs/reports_phase4/G1_staging_inputs/providers --settings=config.settings_local
   if ($LASTEXITCODE) { throw 'Synthetic bootstrap failed' }
   $env:MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED = 'False'
   ~~~

3. Point SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT at the isolated /mdc_repro/sparql and SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT at /mdc_repro/data?default. Inject the disposable scoped Fuseki credential through SERVICE_DISCOVERY_FUSEKI_USERNAME and SERVICE_DISCOVERY_FUSEKI_PASSWORD in the authorized setup process only. Set MDC_CATALOG_SYNC_ENABLED=True, keep auto-sync and publication off initially, verify both target identities again, then run backend/manage.py sync_service_discovery_catalogue --rebuild --settings=config.settings_local with the pinned Python. The command replaces that dataset's default graph. Use a separate synthetic Graph Store setup grant for initialization and remove it after the graph has been verified. Check the singleton projection 2.0 marker, graph and SQL revision equality, sample eligible offerings and zero active leases/unsettled events. Stop on mismatch.
4. For semantic read and dry-run tests, start a separate local runtime with the SELECT-only database role, restricted SPARQL query gateway, and no Graph Store writer credential. Enable MDC_API_V2_ENABLED, MDC_API_V2_RESTRICT_GEAR_QUALITY, MDC_PROVIDER_VALIDATION_ENABLED and authoritative synchronization configuration. Keep provider publication, demo API and offline bootstrap off. If validating trusted behavior, set MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED, MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED and MDC_PROVIDER_CONCURRENCY_REQUIRED true and inject a disposable server credential via MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN. Keep the approved caller and actors separate from process credentials.
5. For a separate *isolated* lifecycle rehearsal, give only that synthetic runtime the scoped PostgreSQL and default-graph writer, enable provider publication and automatic synchronization, and set MDC_TOKEN_FREE_PILOT_DYNAMIC_REGISTRATION=True and MDC_TOKEN_FREE_PILOT_UNTIL_OWNER_CLOSEOUT=True for the isolated anonymous profile, with the other pilot ID and expiry settings empty. Leave lifecycle auth, actor and concurrency enforcement enabled so only the narrowly defined pilot override applies. Stop or close that local profile after the rehearsal. Keep restricted v2 and strong ETags active. Import the package into Postman with a test-only API base URL on the isolated listener and verify the target of every request before the automated folder runs. Verify all 13 operations, immediate discovery, explicit gear rejection, guard failures, read-only fingerprints and rollback or recovery using synthetic fixtures. Delete only the generated test records. Check settled outbox, surviving baseline fingerprints and absence of the generated IDs from SQL and RDF. Retain sanitized evidence and remove only the temporary credentials/resources you created. [R7B real service verification](../reports_phase4/G4_2_R7B_MDC_Published_Catalogue_Read_Correction.md#verification).

## 4. Start the frontend

From demo-frontend, install from package-lock.json with npm ci. Use the [standalone instructions](../../demo-frontend/README.md) for standard Keycloak and Consumer, Provider and Admin UI, with IAM-approved local callbacks and the existing stable relay. For the local presentation fixture with enrollment-code access and synthetic writes, follow the [Task 20F runbook](../reports_phase4/20F_MDC_v2_Local_Demonstration_Runbook.md). It sets up a distinct local relay, enrollment codes and isolated permissions. Never direct that demo at the live catalogue. A standard frontend started on another workstation may communicate with the live public backend, so use read-only verification against it. Avoid running two demos on the same host port.

## Verification

- SQLite/backend from mdc-catalog with the clean smoke environment above. Executable path and working directory matter. Verify the tests exit zero and record skips separately.

  ~~~powershell
  & $python backend/manage.py test tests.test_g42r4_operational_pilot tests.test_provider_detail_api tests.test_provider_publication_validation_api tests.test_g41_restricted_gear_quality --settings=config.settings_local --noinput
  ~~~

- On the fresh frontend checkout, run the focused test command in the [frontend README](../../demo-frontend/README.md#verify-the-checkout) and npm run build when verifying build parity on that fresh machine. Test approved Keycloak login/logout and each role, filter retrieval, strict discovery, expansion and PDF export. Confirm role-restricted provider/admin behavior.
- For real data parity compare the PostgreSQL committed watermark with the authoritative Fuseki revision before and after each synthetic mutation. Confirm protected records, current projection marker and complete Option B content independently. Repeat a read/dry-run-only fingerprint check against the isolated database and graph.
- For new hosted infrastructure, agree scope and budget first. Provision new isolated synthetic or approved recovery targets, prove key custody and write barriers and confirm effective Container framework, Python package fingerprints and access protection before upload. Use a protected, unaliased deployment with separate build/runtime configuration, current deployment-specific credential evidence and the acceptance/rollback checks in the [controlled release runbook](../reports_phase4/20E5_Controlled_Release_and_Recovery_Runbook.md). Use the current R7B-specific identities and access policy from the [handover](technical-handover.md). With this release's project presets, a configured Python default does not establish that the Container build was selected. Reconfirm exact gateway policy, alternate ingress, intended aliases and preservation of old artifacts before any cutover. [Vercel Container documentation](https://vercel.com/kb/guide/docker).

## Backup and recovery

**Workstation snapshot.** G5.3A verified restoration of the encrypted local repository snapshot and both stashes. The snapshot includes workspace file bytes, Git and local configuration/dependencies. It excludes external registered worktrees and hosted or Docker service state and makes no NTFS ACL or alternate data stream recovery claim. The age identity is protected by Windows DPAPI. The archive alone is insufficient on another workstation or after loss of the original Windows account and its DPAPI key material. Retain the existing archive and key material under owner custody. Its SHA-256 is 0f522943c11f17daf14d6d7935751bf969014d57a20242d5ab67166ff2dd5e95.

**Operational recovery set.** Keep a fresh, consistent set under the approved maintenance/freeze procedure. Include a verified PostgreSQL dump with explicit restore/grant instructions, paired default-graph export or offline consistent TDB2 backup, projection marker and PostgreSQL/Fuseki revisions, pending/lease state, image and dependency manifests, migrations and sanitized effective runtime/route configuration plus separate secret custody. Record the source identities, time, tool versions, fingerprints and retention. The independently recovered R7B archive (SHA-256 2f1bdb105c5aaab36b4ce38747ea87ac1ec4c387bae637f202cca694d630d18e) is a known historical checkpoint. A fresh approved synchronized backup is needed for a later operational change or restore target. [PostgreSQL pg_dump](https://www.postgresql.org/docs/16/app-pgdump.html) · [pg_restore](https://www.postgresql.org/docs/16/app-pgrestore.html) · [Jena TDB2 administration](https://jena.apache.org/documentation/tdb2/tdb2_fuseki.html).

**Portable alternative for approval.** Have the owner and recovery custodian generate dedicated age recipient keys, keep private key material in independent recovery custody, and encrypt to both approved recipients. Store only encrypted bundles, signed or independently authenticated checksums, and sanitized manifests in the approved independent storage. Restore from the independently downloaded ciphertext onto a second device into an isolated location. Verify the checksum, Git refs and stashes, representative configurations, database restore and grants, default-graph integrity and revision before attesting recoverability. Set retention and recovery objectives with the owner. This proposal has not been executed. [age encryption and identity documentation](https://github.com/FiloSottile/age/blob/main/doc/age.1.ronn).

**Recovery order.** Stop or block competing writes under incident authority, verify and retain the current evidence, and restore database and graph into isolated recovery targets first. Maintain original publication IDs. For a committed pending publication, retry the same ID with sync_service_discovery_catalogue --publication-id ORIGINAL_UUID only after target and lease checks. Use --recover-stale for expired processing leases under approved recovery, and --rebuild only when a separately approved whole default-graph replacement is required. Verify stable watermark, singleton marker, fingerprints, pending receipts and both API contracts. Operational switchover or restore requires explicit owner authorization and compatible artifacts. After v2 mutations settle, do not restore an incompatible Stage B writer/rebuild path or roll back only half of the authoritative pair. [Recovery runbook](../reports_phase4/20E5_Controlled_Release_and_Recovery_Runbook.md).
