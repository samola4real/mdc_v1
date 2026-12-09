# G4.2-R1 ? Restricted v2 provider lifecycle implementation and verification

**Outcome:** Repository alignment and isolated acceptance complete. Operational activation remains pending a separate decision and integrated Marketplace authorization evidence.

- Accepted G4.1 production source and current GitHub main `b5bf42a1588bd307ca3378a5d2e4f0f78899a68f`.
- Exact G4.2-R1 candidate `72d0a83610fefb9429eac2f508b048b4f6b932c2` on `phase4/g42-r1-restricted-lifecycle`.
- Both `maasai-mdc-v1.vercel.app` and `maasai-mdc-v1-mdc19.vercel.app` resolved to deployment `dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn` before and after alignment and during closeout.
- The [restricted lifecycle contract and Marketplace handoff](../contracts_v2/Marketplace/revisions/G42-R1/README.md) supplements the approved 20D.1 package and G4.1-R1 restricted read profile. Existing approved artifacts retain their bytes.

## Repository alignment

GitHub main advanced by one commit from `d288f70330d25473f9648b61f62d2cbe182eb81b` to the exact approved G4.1 source. Before the push, authenticated GitHub checks confirmed push permission, zero repository webhooks, workflows, applicable branch rules, rulesets and local active hooks. The `mdc19` Vercel project lookup found zero projects linked to this repository. A dry-run preceded the normal push. The checks were repeated before publishing the G4.2 branch.

The permanent checkout fast-forwarded with `git merge --ff-only --no-overwrite-ignore`. The comparison found zero overlaps with 10 incoming paths. Before/after preservation checks matched 3 tracked edits, 5 untracked paths, 41 ignored roots, two stash identities, 14 content fingerprints including critical configuration and package markers, and 3 dependency directory identities. No stash reset, cleanup, frontend switch or dependency reinstall was needed. G4.2 implementation and evidence were prepared in a separate worktree from the approved source.

## Change and contract implications

| Area | Behavior |
| --- | --- |
| Lifecycle API and settings | Registration, provider PATCH, add offering, offering PATCH, offering DELETE and provider DELETE require explicit v2 negotiation in restricted mode. Publication must be explicitly enabled and trusted service authentication and actor attribution must be required. The restricted profile and local/production settings default publication to off. V1 and default-version writes remain denied in restricted mode. |
| Evidence and lifecycle transactions | A declaration, change or removal attempt returns 400. Transactional guards deny protected scope remapping, reactivation and destructive evidence redaction with 403. Unrelated sparse updates and reversible deactivation preserve protected data. The existing original-publication, audit and outbox flow remains in use. |
| Administrator policy | Restricted status changes and both DELETE routes require a trusted actor listed in `MDC_RESTRICTED_LIFECYCLE_ADMIN_ACTORS`. The list defaults empty. The approved Marketplace intermediary still owns user authentication, tenant and ownership checks, and verification of administrator authority. |
| ETags and publication safety | Restricted v2 uses the same strong scoped ETag on reads, transactional preconditions and completed receipt headers. V1 and unrestricted v2 ETags keep their existing scope. Missing Graph Store credentials fail before persistence. Post-commit failures retain the approved 503 pending receipt and do not claim authoritative visibility. |
| Preservation | No changes to matching, ontology, RDF generation, database schema, vocabulary, frontend, operational configuration or approved cross-system/edition conversion exclusions. |

Changed application files cover gear-quality request validation, lifecycle preflight, read/write HTTP handlers, revision generation, transactional lifecycle policy and settings. The only other candidate files are the G4.1 regression adjustment, the real-target G4.2-R1 tests and the supplementary contract and integration notes.

## Isolated verification

Both test services were freshly created for this task with loopback-only ports and task-specific identities. PostgreSQL 16.16 used `mdc_g42r1` with Django's isolated `test_mdc_g42r1`. Apache Jena Fuseki 5.1.0 used `mdc_g42r1` and a restricted Shiro writer behind a task-local instance of the existing Docker route filter. Graph operations used real HTTP. The suite required exact loopback identities and a disposable writer, and did not connect to the permanent catalogue as a writer.

Run from `mdc-catalog/backend` with the workspace virtual environment:

| Command and environment | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| `python manage.py test tests.test_g42r1_restricted_lifecycle --verbosity 2` with `DJANGO_SETTINGS_MODULE=config.settings`, the isolated PostgreSQL `DATABASE_URL`, `MDC_G42R1_TEST_ORIGIN`, and the disposable Fuseki writer credentials | 6 | 0 | 0 |
| `python manage.py test --verbosity 1` with no operational database settings and `FUSEKI_QUERY_ENDPOINT=http://127.0.0.1:1/g42r1-disabled/sparql` | 622 | 0 | 70 |

The full suite covers applicable v1, unrestricted v2 and restricted G4.1 request, contract, matching and Option B regressions. The 70 full-suite skips include service-dependent variants and the six new tests run separately above. The first unisolated regression invocation auto-discovered localhost Fuseki for historical read-only fixtures and reported three fixture mismatches. The final regression invocation set a closed loopback endpoint explicitly. The first complete real-target invocation also showed that settled recovery refreshes the lease's housekeeping timestamp. The final test verifies a released lease, unchanged catalogue, audit and outbox rows, and unchanged RDF on retry. One diagnostic printed an initial disposable Fuseki password. That instance was replaced with fresh task-only credentials before the final tests. No operational credential was involved. After final acceptance, both task containers and the two temporary credential files were removed. The cached images and operational infrastructure were left intact.

| Acceptance area | Observed result |
| --- | --- |
| All six lifecycle operations | Registration and add returned 201, both PATCH and eligible administrator DELETE routes returned 200. Completed receipts, canonical records, audit and settled outbox checked. |
| Flags, version and authority | Off-state and restricted v1/default mutations returned 403. Explicit v2 body/header behavior, trusted service boundary and administrator denials verified. |
| Protected evidence | Explicit set/change/removal returned 400. Protected family and part-type remapping, reactivation, current and descendant deletion, and historical or sibling redaction returned 403. A name edit retained canonical quality evidence and quality RDF facts. Reversible deactivation passed. Denials preserved the original database and graph. |
| Concurrency | Strong scoped GET and write receipt ETags matched the resource revision. Missing and stale/wrong-scope preconditions were denied. Same-ETag concurrent PostgreSQL requests yielded one 200 and one 412. Duplicate registration was denied. |
| Recovery | Six real Graph Store failures returned the approved 503 pending state after PostgreSQL commit. The previous graph remained present and authoritative search returned 503. Each original publication ID recovered once the valid authentication was restored. A settled retry did not republish or repeat the mutation. Unrelated provider, offering, certification, audit and outbox records and the unrelated provider graph remained unchanged. |
| Writer privileges | Actual PostgreSQL DML, locking and recovery executed under the proposed writer role. A separate direct login confirmed the role identity and rejected excess rights. The route filter denied out-of-scope Graph Store, update and administrative requests against the isolated dataset. |

### Authoritative revisions observed on recovery

The accepted verifier required PostgreSQL/Fuseki revision agreement and the v2 projection marker for each operation. Strict Option B discovery returned the expected synthetic offerings after recovery.

| Operation | SHA-256 revision after recovery |
| --- | --- |
| Registration | `9f47220d9a5c274f029102d0a08e07aa0e4e1ab53865efaba30c93a1f67c96f8` |
| Provider PATCH | `ce9b8315811bd163712443eca1aaeda93b56fe06d97641fcf023bb33644262af` |
| Add offering | `4fa124d23d7bf0d4e749b64e4a9e0ac943145aa78afc7d3b3a0457fcc64a99f2` |
| Offering PATCH | `f774bb24fc1d4a1405d11e9ce4c7cbafeaa72970c933cffd59530e107dc69716` |
| Offering DELETE | `fce6b74ef233e7ba2b22f94ede540ac82c1d91f8a61504d17a536b345e040581` |
| Provider DELETE | `4088303addc886b4c0cd433be377e46ee8d2e0731852274cbea4754de5275387` |

## Least-privilege writer and recovery plan

The exact tested DML allowlist is `_GRANTS` in [the integration suite](../../backend/tests/test_g42r1_restricted_lifecycle.py). In addition to database CONNECT and schema USAGE, grant SELECT on the provider, offering, certification, publication, outbox and lease tables. Permit INSERT on those six tables, DELETE only on provider, offering and certification, and UPDATE only on the tested mutable columns. No sequence grant was necessary for these operations. The isolated setup denies temporary tables. The direct role probes also denied DDL, migration-table reads, audit/outbox/lease deletion, contract rewrites and selected identity or outbox subject rewrites. Verify the effective privileges, inherited grants, schema controls, TLS and application bindings afresh before any operational approval. The role and gateway rehearsal used local connections.

Use an authenticated, deployment-scoped write identity to the exact paired default Graph Store route. Gate the route to the intended dataset and default graph, preserve independent query access and deny the update service, administration, other datasets and named-graph writes. Local gateway and Shiro behavior were tested. Hosted isolation of the writer path and all alternate ingress remain separate staging gates.

For a pending request, the operator obtains its original internal publication ID from the controlled audit record, repairs access, and uses `python manage.py sync_service_discovery_catalogue --publication-id <original-id>`. Keep the request pending until the current watermark, graph marker and authoritative read are verified. Preserve the committed catalogue and audit/outbox state after a v2 mutation. A compatibility-proven pre-mutation rollback may be considered under the accepted release runbook. Once a v2 mutation commits, use v2-compatible forward recovery and do not reintroduce a writer or reader that cannot serve the current revision.

## Outstanding decisions before staging

1. **Marketplace integration owner:** Prove custody of the server-only bearer and enforce verified actor, tenant, provider/offering ownership and administrator policy. Run the positive and negative matrix through the actual intermediary. Synthetic tests establish MDC behavior only. [Accepted G4.2 integration checklist](https://github.com/samola4real/mdc_v1/blob/f01f3c0f964675df848aa02c80faf62a2a7f23b7/mdc-catalog/docs/reports_phase4/G4_2_Marketplace_Integration_Checklist_and_Authorization_Matrix.md)
2. **Infrastructure and release owner:** Approve an exact protected staging target and scope, separately approve least-privilege role and Graph Store access changes, and choose the named administrator actor identifiers. Establish supported protection, effective credential isolation and standby recovery. Any residual candidate credential exposure needs artifact-specific evidence and a fresh decision.
3. **Release owner:** Review the protected staging results before any production changes. Keep the temporary gear-quality restriction in effect pending qualified manufacturing approval. [Accepted G4.2 decision packet](https://github.com/samola4real/mdc_v1/blob/f01f3c0f964675df848aa02c80faf62a2a7f23b7/mdc-catalog/docs/reports_phase4/G4_2_Consolidated_Owner_Decision_Packet.md)

The new implementation remains on the G4.2 branch. No Vercel upload, alias changes, operational database or graph writes, production writer privileges, publication activation, frontend changes or additional spending occurred.
