# Task 20E.1 — Release decision register

The operator approved work in a dedicated local test environment and publication of this branch. Production staging, promotion, v2 activation, configuration changes and data writes still require separate approval. This register records the decisions required to proceed. Role names identify the accountable function and need a named assignee before release. [Task 20E preflight](20E_MDC_v2_Controlled_Backend_Release_Report.md) · [Task 20E.1 scope](../prompts_phase4/20E1_MDC_v2_Release_Blocker_Remediation_Prompt.md)

## Release gates

| Decision | Owner | Evidence or approval reference | Status | Implementation consequence |
| --- | --- | --- | --- | --- |
| Allow local engineering and branch publication | Task operator | Task 20E.1 authorization | APPROVED | Private PostgreSQL/Fuseki and task branch only |
| Approve complete projection generation while public v2 is off | MDC backend owner and operator | Task 20E.1 report, workstream A | PENDING | Approve a narrowly scoped internal projection correction and its acceptance plan. Resume projection implementation only after this decision |
| Approve an authoritative projection preparation procedure on an exact target | Catalogue and Fuseki owners | Task 20E D3 and Task 20E.1 stop gate | PENDING | Require complete business and capability projection, singleton marker and current revision, v1 continuity and isolated evidence first |
| Approve Stage B restoration conditions and v2-compatible recovery artifact | Release, database and Fuseki owners | Task 20E D7 and [recovery runbook](20E1_Recovery_and_Rollback_Runbook.md) | PENDING | Assign the incident owner, freeze process and tested retained artifact. Prohibit restoration after any committed v2 write |
| Approve DIN/ISO applicability or explicitly scoped release | Manufacturing domain authority and release owner | Approved Internal Matching Specification and template below | UNKNOWN | Preserve current semantics. Hold release pending qualified scope |
| Attest effective candidate and Production configuration | Vercel, data and security owners | Task 20E metadata inventory and template below | UNKNOWN | Hold release until deployment-specific settings and targets are confirmed without revealing credentials |
| Approve exact source, immutable build checksum, target and staging | Release owner and operator | Task 20D.1 source, Task 20E and Task 20E.1 reports | PENDING | Candidate build, manifest and staging need separate authorization |
| Approve promotion and activation separately | Operator and release owner | Task 20E approval checklist | PENDING | Keep Stage B and v2 availability unchanged pending both approvals |
| Approve any Production migration, SQL/RDF write or write smoke | Operator and relevant data owner | Task 20E.1 authorization boundary | PENDING | Default is no write. A future approval must name the exact target and scope |

## Marketplace lifecycle authorization

The current MDC trusted service token validates a caller against one configured credential. The actor header attributes writes to a caller-supplied identity when required. ETags protect updates from intervening writes. The implementation supplies no provider-ownership or cross-tenant authorization mechanism. The owners need to approve who enforces ownership before v2 writes can be released. Direct browser use of an MDC service credential is excluded. No new identity or tenant model was implemented. [Current lifecycle security](../../backend/apps/api/lifecycle_security.py)

| Decision | Proposed owner for confirmation | Evidence or approval reference | Status | Implementation consequence |
| --- | --- | --- | --- | --- |
| Browser-to-MDC or Marketplace server-side caller | Marketplace architecture owner | No topology attestation supplied | UNKNOWN | Identify the trust boundary and whether browser origins are relevant |
| Marketplace user authentication system | Marketplace identity owner | No approved caller flow supplied | UNKNOWN | Confirm verified user identity before accepting actor attribution |
| MDC credential custody | Marketplace and MDC security owners | Service-token setting exists. Custody unverified | UNKNOWN | Keep it in approved server-side secret storage and out of JavaScript, frontend environment variables, responses and logs |
| Allowed server-side identity | MDC and Marketplace security owners | Existing token boundary is service-wide | UNKNOWN | Name the approved lifecycle client and intended access scope |
| Mapping to `X-MDC-Actor-ID` | Marketplace identity and audit owners | MDC validates header syntax and required presence | UNKNOWN | Define trusted derivation and logging of the authenticated actor |
| Who may register providers | Marketplace product and security owners | No approved registration rules supplied | UNKNOWN | State registration roles and verification process |
| Own-provider update/delete enforcement | Marketplace and MDC authorization owners | No current MDC ownership check for the service credential | UNKNOWN | Assign enforcement and verification. Scope a separate implementation if the approved model requires one |
| Cross-provider administrator operations | Marketplace product and security owners | No approved cross-provider roles supplied | UNKNOWN | Name approved roles and audit trail |
| Provider detail and offering reads | Product and data owners | Historical Stage B public reads observed | UNKNOWN | Specify public, authenticated or role-restricted reads for v2 deployment |
| Token rotation, revocation and audits | Security and operations owners | No approved process supplied | UNKNOWN | Name rotation owner, revocation method and audit responsibility |
| Exact CORS origin list or server-only topology | Marketplace platform and MDC owners | Production attestation and origin list unavailable | UNKNOWN | Approve exact origins only where browser calls are required. Verify denied unrelated origins |
| Exact methods, request headers and exposed ETag | Integration contract owner | Approved contract defines supported routes and version/ETag headers | UNKNOWN | Confirm deployed client uses applicable methods and `X-MDC-Contract-Version`, `Authorization`, `X-MDC-Actor-ID`, `If-Match` or `X-MDC-If-Match`. Confirm preflight and ETag exposure in isolation with approved origins |

## DIN/ISO expert decision template

**Status — UNKNOWN.** The current contract uses provisional positive integers, only compares supported same-system evidence under the approved rules and has no DIN-to-ISO crosswalk. Keep noncomparable evidence fail-closed. No qualified approval was supplied for this task. [Approved internal matching specification](../contracts_v2/Internal/12_Internal_Matching_Specification.md)

| Required entry | Expert response |
| --- | --- |
| Exact identifier and edition for each supported DIN or ISO classification | Pending |
| Applicable gear types and geometry, module or product-scope restrictions | Pending |
| Valid class or grade domain for each edition | Pending |
| Whether lower numeric values indicate better quality and the authoritative basis | Pending |
| Comparability within one edition, across editions, or across systems | Pending |
| Approved conversion or crosswalk, authoritative references and limits | Pending. No crosswalk is currently approved |
| Required provider evidence/provenance and treatment of unknown, legacy, candidate and unverified declarations | Pending |
| Qualified expert or organization, decision date, citations and approval | Pending |
| Release owner decision on the approved fail-closed release scope | Pending |

## Effective configuration attestation

Complete one entry per exact deployment and target, identifying the project, deployment ID, target, time, attestor, and whether each setting is inherited or deployment-scoped. Record approved nonsecret behavior or presence, target identities and evidence references. Keep credentials, connection strings and encrypted values out of the report. Task 20E verified project-level metadata with decryption disabled. Effective candidate and existing overrides remain **UNKNOWN**. No shared configuration was inspected for values or changed during Task 20E.1.

| Setting or identity | Evidence required for each deployment | Status |
| --- | --- | --- |
| `MDC_API_V2_ENABLED` | Confirm off for staging. Link separate activation authorization if later requested | UNKNOWN |
| `MDC_DEMO_API_ENABLED`, `MDC_PROVIDER_PUBLICATION_ENABLED`, `MDC_PROVIDER_VALIDATION_ENABLED` | Effective on/off behavior and approved route exposure | UNKNOWN |
| `MDC_CATALOG_SYNC_ENABLED`, `MDC_CATALOG_AUTO_SYNC_ENABLED` | Effective on/off, authoritative publication mode, ownership of retry and incident response | UNKNOWN |
| `MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED`, `MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED`, `MDC_PROVIDER_CONCURRENCY_REQUIRED` | Effective enforcement and evidence of the approved policy | UNKNOWN |
| `MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN` | Presence, server-side custody, scope and rotation owner only | UNKNOWN |
| `SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT`, `SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT` | Same origin and approved dataset, default graph, verified query visibility, credential presence and scope only | UNKNOWN |
| `DATABASE_URL`, `DJANGO_SETTINGS_MODULE` | Database project/branch/name only, effective settings profile and migration inventory | UNKNOWN |
| `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, code-defined allowed/exposed headers | Exact approved hosts and origins, topology, preflight and ETag evidence | UNKNOWN |
| Deployment inheritance and deployment-scoped overrides | Redacted attestation for active Stage B and future exact candidate | UNKNOWN |
