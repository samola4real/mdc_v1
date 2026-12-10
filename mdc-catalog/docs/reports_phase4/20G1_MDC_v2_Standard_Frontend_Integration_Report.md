# Task 20G.1 — Standard MaaSAI frontend integration

**Status — Signed-in acceptance closed. The Task 20G.1-R1 correction is running locally.**

| Item | Verified value |
| --- | --- |
| Original integration source | 9bae20144e64cd935aa9f08f94cd9f79b0f086ba |
| R1 source | 7b3926d19591e83ace53edd3492f8599d0a66a14 |
| Integration branch | phase4/task20g-standard-frontend |
| Local build | CeZ2rQnzt7sYGldE2N5Ag, Windows Node 22.15.0, Next.js 15.5.29 |
| Application | http://localhost:3000 |
| Operational read backend | Both stable aliases resolve to dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn |
| Accepted isolated baseline | Task 20F source 476e5a3, report f0d1ba1, closure 3f783d7 and lifecycle backend 72d0a83 |

## Authentication and authorization

The standard application uses the existing MaaSAI Keycloak client and PKCE callback. Its relay verifies the signed token, fixed issuer, authorized client, expiry and token type. The loopback configuration also verifies the active subject at the issuer's UserInfo endpoint. MDC roles come from the designated client and realm claims. Unrelated OAuth client roles, browser-supplied actor headers, cookies and provider IDs do not authorize additional operations. The catalogue search uses an issuer-scoped pseudonym derived server-side from the verified subject. The operational public API receives no Keycloak token.

The accepted frontend's Keycloak and route entry points are reused. The synthetic enrollment API requires the isolated build and runtime configuration, and the isolated mutation handler cannot activate in the standard build. The standard relay blocks every lifecycle mutation in both versions before contacting the backend. The task-local build uses no copied environment files or operational credentials. An old protection-bypass configuration name was present in the permanent checkout's settings. Its value was not read or reused.

| Operation | Standard behavior |
| --- | --- |
| Backend health | Signed-in Consumer, Provider and Admin can use the existing v1 health contract. |
| Catalogue filters | Signed-in MDC roles can read v1 and restricted v2. The integrated screens use v2. |
| Discovery | Signed-in Consumer and Admin can use the fixed public read endpoint. The integrated Consumer page uses strict v2 Option B, dynamic fields and certification filters. The relay accepts v1 requests and rejects version conflicts. |
| Expanded results, PDF and contact notice | The public Option B projection supplies the evidence. The view and PDF use that projection. The contact action displays the existing informational notice. |
| Provider and offering records, provider offering list | The backend requires a trusted-service credential, and Provider access also requires a verified account-to-provider assignment. The standard frontend leaves these functions unavailable. |
| Provider validation | The restricted registry drives a temporary in-page draft. Backend validation requires an approved server-side trusted connection, and the button remains disabled. |
| Registration and all lifecycle mutations | The standard UI and relay deny them for every role. The accepted backend remains on read-only G4.1. |

An approved server-side mechanism must establish the workload identity and route-specific custody of a trusted-service credential before trusted reads or validation can be enabled. Provider access also needs a verified account-to-provider binding for the actual aggregate. Admin lookup must continue to use an exact ID and an authorized role. Keycloak realm authentication alone does not provide either binding. The deferred provider directory is outside this integration.

## Test and runtime evidence

The permanent dependency directory contained Next.js 14.0.3. The independent worktree installed directly from the unchanged lockfile and verified Next.js 15.5.29. The full relevant frontend suite passed **108 tests, 0 failures, 0 skipped**. The production frontend build generated 20 static pages and two API route handlers. Existing layout hook and stylesheet warnings remain.

The relay suite used signed offline fixtures to verify the issuer, audience, session check, realm and client role mapping, dual-version negotiation, denied trusted operations and all six v1/v2 lifecycle mutations, actor-header stripping and no outgoing request on denial. The accepted Task 20F strong ETag and scoped mutation tests were retained in their isolated context. Task 20F's separately accepted 109-test run and 17-scenario matrix are carried forward.

| Read-only runtime check | Actual |
| --- | --- |
| Local homepage, Contact and Help | HTTP 200 on the built standard application |
| Standard synthetic enrollment | HTTP 404 for GET, POST and DELETE |
| Unauthenticated local catalogue request | HTTP 401 before reaching the upstream |
| G4.1 health | HTTP 200, v1.0 |
| G4.1 catalogue filters | HTTP 200 for v1 and v2, eight certifications in each; v2 registry is 2.0-gear-quality-restricted |
| V1 strict Module 4 | HTTP 200 with demo_provider_gears, precision_works_gears and tasowheel_precision_gears |
| V2 strict Module 4 | HTTP 200 with demo_provider_gears and tasowheel_precision_gears in both header/body forms |
| V2 strict Module 4 plus ISO 9001:2015 | HTTP 200 with the same two offerings |
| Uncredentialed trusted details | HTTP 401 trusted_lifecycle_auth_required for provider detail, provider offerings and offering detail |

Only the labelled Task 20F ingress on port 3000 was stopped. Its accepted UI bundle and Docker ingress configuration were retained. All five other isolated containers kept their original identities and running state. The Task 20G Node process took over localhost port 3000. No production deployment, aliases, data, tunnels, Keycloak settings or Marketplace changes were made. The permanent checkout retained its local changes and both stashes.

[Local launch and Task 20F restoration runbook](20G1_MDC_v2_Standard_Frontend_Runbook.md)

## Signed-in acceptance and Task 20G.1-R1

| Evidence source | Verified result |
| --- | --- |
| Owner's existing signed-in Brave session | Consumer, Provider and Admin were available on the actual MaaSAI Keycloak account. Role switching worked. Provider management was restricted. Module 4 returned Demo Provider and Tasowheel. Expanded capability details loaded. Admin showed 3 part families, 6 materials, 15 processes and 8 certifications. |
| Independent checks in the same Brave tab | The Dashboard displayed all three role choices. Provider draft options loaded with validation and registration disabled. Admin metrics and disabled lookup were visible. Before the fix, the Tasowheel expanded card repeated “Not specified”. After loading build CeZ2rQnzt7sYGldE2N5Ag, the live Module 4 search again returned two eligible offerings. Tasowheel’s comparison showed requested 4 mm and offered 0.3–10 mm, and all 12 processes rendered without the suffix. |
| Read-only G4.1 response and registry checks | The restricted registry maps unspecified to “Not specified”, in_house to “In-house” and subcontracted to “Subcontracted”. The live Module 4 response explicitly assigns unspecified to all 12 Tasowheel processes and all three Demo Provider processes. This is the delivery-mode state expressed by their Option B projection. |
| Focused automated tests | **39 passed, 0 failed, 0 skipped** with **node --test tests/localDemo.test.mjs tests/consumerOfferingDetails.test.mjs tests/mdcRelay.test.mjs**. The regressions verify that the details and comparison share the same presentation, omitted values remain unadorned, explicitly declared modes survive, source evidence stays unchanged, and the actual PDF renderer writes those same formatted labels. |
| R1 build and local handoff | The production build succeeded with the unchanged cached dependency lockfile and 20 static pages. Only the standard Task 20G listener was replaced. Port 3000 serves the verified R1 build, and the prior standard bundle is retained for rollback. |

The old presentation appended the registry label to any nonempty delivery code. The shared formatter now omits only the unspecified suffix and retains labels for declared modes. Expanded details, comparison rows and the PDF use that shared presentation. No process record, contract, registry, matching rule or backend configuration changed.

The browser checks used the existing signed-in desktop session. R1 left that session signed in. PDF output was verified by the automated renderer test, and no new sign-out or mobile-mode journey was performed during this presentation check.

[Corrected Consumer offering](assets/20g1-r1/consumer.png) · [Provider safe unavailable state](assets/20g1-r1/provider.png) · [Admin filters and restricted management](assets/20g1-r1/admin.png)

Both production aliases still point to **dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn**. The isolated Task 20F environment, permanent checkout and both stashes were preserved. Provider publication remains disabled.

[Task 20G.2 trusted-service and provider assignment readiness](20G2_MDC_Trusted_Service_and_Provider_Assignment_Readiness.md)
