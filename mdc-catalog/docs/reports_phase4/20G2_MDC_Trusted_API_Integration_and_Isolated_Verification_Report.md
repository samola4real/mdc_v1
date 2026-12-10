# Task 20G.2 — Trusted API integration and isolated verification

**Status — VERIFIED IN ISOLATION.** Hosted frontend review and operational trusted access require separate approval.

| Identity | Value |
| --- | --- |
| Task branch | `phase4/task20g-standard-frontend` |
| Accepted standard frontend baseline | `d163d92faf79926474f15af653ce3aeb4fa1dbcd` |
| Verified implementation and repeatable proof | `fd8e28b451fa7ec050ab43311c0c7ff364eb85a2` |
| Backend used for the proof | Accepted G4.1 source `b5bf42a1588bd307ca3378a5d2e4f0f78899a68f` |
| Running standard frontend | `http://localhost:3000`, HTTP 200, accepted 20G.1-R1 build `CeZ2rQnzt7sYGldE2N5Ag` |

## Implementation and authorization

- The isolated server composition permits provider detail, an assigned provider's offering list, individual offering detail and dry-run validation. The verified token issuer and subject determine the actor and server-side assignment. The normal standard relay starts without a trusted assignment resolver or service credential.
- Provider A and Provider B have overlapping ID prefixes. Individual offering access checks the actual owning provider from the backend. Dry-run validation checks the submitted aggregate and existing offering ownership. Admin lookup requires both the signed role and an explicit technical grant.
- The transport fixes the origin and route, rejects redirects, ignores caller actor, tenant and role headers, preserves the upstream strong ETag and returns protected responses with `private, no-store`. The user sees separate access, validation and service-unavailability messages.
- The Provider and Admin panels reuse the existing catalogue and capability components. Consumer discovery and the PDF retain the existing flow. The Task 20F demonstration remains independent.
- Marketplace is responsible for organization onboarding, tenant membership and verified company-to-provider assignment. The synthetic identities and grants in the proof fixtures are confined to the test harness.

## Verification

| Gate | Actual result |
| --- | --- |
| Focused frontend regressions retained from the checkpoint | **55 passed, 0 failed, 0 skipped.** The fixture-based suite covers signed identity and trust failures, exact strong ETags, the relay, Admin and Consumer behavior, including the PDF, v1 compatibility and the isolated demo. The acceptance run carried these results forward. |
| Real isolated HTTP matrix | **58 passed, 0 failed, 0 skipped.** Both providers read their own records and offerings. Cross-provider reads, spoofed actor/role/tenant headers, revoked and unassigned identities, unauthenticated callers and an Admin without an explicit grant failed closed. The technical administrator completed three exact-ID lookups. Four detail responses retained their exact strong upstream ETag and private no-store policy. Authorized validation returned HTTP 200 without a publication ID. |
| Restricted v2 | Gear-quality registry entries and declarations were suppressed. Explicit gear-quality discovery and validation requests returned HTTP 400. Strict Module 4 returned exactly `g2alpha_partner_spur` in v1 and v2. The v1 filter request returned HTTP 200. |
| Mutation denial | All six lifecycle operations in both versions returned HTTP 403 at the relay and independently at the backend, **24 checks**. The query gateway rejected a SPARQL update form and a default Graph Store PUT. |
| PostgreSQL and Fuseki | All six PostgreSQL row-count and content fingerprints matched before and after. The sorted default graph contained **372 triples** with an identical SHA-256. The authoritative revision and v2 projection verification passed at both boundaries. |
| Exact production frontend build | **Passed.** Next.js 15.5.29 on Node 22.15.0 compiled with the tracked configuration, collected page data, generated **20/20 static pages** and produced the standalone server. Build ID `rIO_56BTIrP0xVOE3xycN`. Existing layout lint warnings remained. The ordinary build completed with process-spawn permission. The earlier sandbox worker errors required no product code, configuration or dependency changes. |
| Preservation | The accepted frontend returned HTTP 200 from the original build on port 3000. The Docker proof verified the six Task 20F resource IDs and running states before and after the run. The permanent checkout changes and both stashes were preserved. Both stable backend aliases pointed to `dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn`. |
| Publication safety | Authenticated repository push permission verified. GitHub reported zero active workflows and hooks. The Vercel inventory reported zero projects linked to this repository. Only the Task 20G branch is in scope. |

The retained focused command from `mdc-catalog/demo-frontend` was `node --experimental-test-isolation=none --test tests/trustedCatalogue.test.mjs tests/mdcRelay.test.mjs tests/adminDashboard.test.mjs tests/consumerOfferingDetails.test.mjs tests/localDemo.test.mjs`. The exact production build command in the separate build directory was `node node_modules/next/dist/bin/next build`.

The repeatable proof command from the task worktree root was `python -u mdc-catalog/docs/reports_phase4/assets/20g2-local/verify_isolated_trusted_api.py`. It created fresh task-labelled Docker PostgreSQL and Fuseki volumes on two internal networks with no host ports. The synthetic setup command runs the import with synchronization and Fuseki endpoints disabled, as required by the accepted offline guard. A separate setup command rebuilds the isolated graph. The runner retires the setup database password, uses a SELECT-only PostgreSQL role and gives the runtime a query gateway without Graph Store access. It removes its own resources after collecting and comparing the fingerprints. No operational credential was copied.

The authoritative revision was `a606405870e5b87462342925f52a4b739befbe56e84cf17bd7fcc906a7de74d1`. The graph SHA-256 was `1a30ff97f6b6850096df9e15f83b599e620f039294ed831c3892b6ba0d4d6bdc`. The PostgreSQL fingerprint covers 2 providers, 2 offerings, 4 certifications, 0 publications, 0 outbox events and 1 lease row created during isolated preparation. Zero task-labelled containers, networks or volumes remained after cleanup.

[Real acceptance and build evidence](assets/20g2-local/real-acceptance-evidence.json) · [Prior checkpoint evidence](assets/20g2-local/checkpoint-evidence.json)

## Remaining approvals

- Before a protected hosted frontend review, approve the exact project, protected hostname, named reviewers, expiry and $0 plan capacity. MaaSAI IAM must confirm the approved callback, origin and token policy.
- Before a hosted trusted feature review, approve the workload identity, scoped intermediary, verified assignment authority, exact synthetic target, runtime-only custody and credential revocation. Verify protection and credential isolation for the exact artifact.
- Actual Marketplace authorization remains pending. The Marketplace developer must supply workload identity and authorization evidence for tenant, provider and offering ownership, administrator grants and direct-access prevention. Operational provider publication remains disabled.

[Task 20G.1/R1 closure](20G1_MDC_v2_Standard_Frontend_Closure_Record.md) · [Task 20G.3 protected hosted frontend proposal](20G3_MDC_Protected_Hosted_Frontend_Readiness_Proposal.md)
