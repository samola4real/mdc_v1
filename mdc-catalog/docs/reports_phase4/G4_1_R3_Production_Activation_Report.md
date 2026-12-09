# G4.1-R3 — Restricted API v2 production activation

**Promoted and verified with the temporary controls active · 9 December 2026 (Helsinki).** Both stable aliases serve `dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn`. The opening checks and promotion completed within the approved window. Owner reopening sign-off and closeout are pending. [Sanitized execution evidence](G4_1_R3_Production_Activation_Evidence.json)

| Scope | Verified result |
| --- | --- |
| Exact artifact | Deployment `dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn`, build `bld_hkd220dyx`, source `b5bf42a1588bd307ca3378a5d2e4f0f78899a68f`. One promotion was requested at 14:32:03 EET. The build timestamp and build ID match preflight. Both stable aliases map to the same deployment. |
| Owner decision | Afolaranmi Samuel Olaiya accepted the possibility of usable OIDC issuance, managed builder or Docker build access, runtime header injection, external OIDC trust and accessibility of secrets associated with the encrypted environment metadata. The acceptance applies only to this deployment/build and is an explicit risk decision. Effective exclusion is still unverified and remains a Vercel clarification item. Project OIDC and automatic system-environment exposure remain disabled, with zero automation bypass grants. |
| Window and incident ownership | Window opened at 14:28:58 EET. Recovery reserve starts at 15:13:58 EET and the hard deadline is 15:28:58 EET. Afolaranmi Samuel Olaiya confirmed availability as incident lead, custodian and primary signer. Mahboob Elahi was explicitly authorized and available as backup. |
| Write freeze | The temporary Vercel rule preserved discovery POST and blocked unsafe methods. A harmless POST reached the Vercel deny action before and after the move. Cloudflare logged the deny for the exact Graph Store write path and preserved existing Graph Store read authentication. The three exact legacy Quick Tunnel processes were suspended with 56 recorded threads, zero established TCP sessions and zero UDP endpoints. The permanent named tunnel and Docker route filter remained active. |
| Catalogue integrity | Five PostgreSQL guard locks held with zero queued writers. Frozen checks found zero direct competing writers, active leases, unsettled outbox events or persisted v2 publications. All five PostgreSQL fingerprints matched the accepted G4.1-R2 baseline before and after moving the aliases. The authoritative revision was `3eb9c24a2d036652f73b76a6696551b4ed765b67b72447298376a00187aa79b1`; Fuseki retained one marker `2.0`, 1,216 triples and RDF digest `272297b1d7b3053cfbb2b2cc3bfae042a8df9f8ff349b517f01f1f9577be7709948`. The accepted canonical graph, loopback and permanent Fuseki read-back matched. |
| Rollback | The authenticated eligible-deployment list placed exact G3 `dpl_4JNfAfgup71yFoVjZKqsYgYLCnUw` next among promoted deployments. Before cutover, it served both aliases and passed its frozen v1 read checks with the same graph. No rollback was needed during the frozen checks. |

## Live acceptance under the freeze

- Public health and named-reviewer health returned HTTP 200. Anonymous access to the protected secondary and generated hostname returned HTTP 302. Both stable aliases retained their prior access boundaries.
- Default and explicit v1 filters retained all eight certification codes. The strict v1 Module 4 request returned `demo_provider_gears`, `precision_works_gears` and `tasowheel_precision_gears`, all full matches.
- V2 filters reported `2.0-gear-quality-restricted` with an empty standards list and no gear-quality field definition or profile references. Header-only and body-only v2 requests returned the fresh canonical Module 4 expectation of `demo_provider_gears` and `tasowheel_precision_gears` on both aliases. A contradictory module criterion returned HTTP 200 with no matches. Explicit quality criteria returned HTTP 400 and a version conflict was rejected.
- Trusted provider and offering reads succeeded. Restricted Option B and offering payloads omitted gear quality. The v2 ETag was stable, strong and distinct from v1. V2 detail responses retained `private, no-store` and version-aware `Vary`. The unapproved-origin wire test returned no allow-origin or allow-credentials header. A trusted-only read without a service credential returned HTTP 401.
- The approved freeze only allowed the discovery POST. It intentionally blocked the validation POST and all publication and mutation requests while frozen. Trusted validation and application-level denials are checked immediately after owner-approved removal of the temporary edge rules. The same artifact had already passed these checks on its protected generated hostname. [Protected staging evidence](G4_1_R2_Protected_Staging_Report.md)

## Reopening

Owner approval requested. Temporary PostgreSQL, Vercel and Cloudflare controls and legacy tunnel suspension are still in place.

No rebuild, operational catalogue or graph change, provider publication activation, frontend change, merge, additional expenditure, G4.2 or Task 20F occurred.
