# Task 16F-R1B · Protected Preview lifecycle-auth correction

**PASS · 30 November 2026.** The fresh protected Preview passed all 22 live checks, including eight exact provider and offering reads and ten discovery searches. The runtime revision matched PostgreSQL and Fuseki for every search. The Preview is ready for independent review. Both production aliases remain on the existing Task 15 deployment.

[Protected Preview health](https://maasai-mdc-v1-2m49ki7mu-mdc19.vercel.app/api/health) · [Vercel deployment](https://vercel.com/mdc19/maasai-mdc-v1/dpl_ByxVHkPH5Ayd2nXkpcBzNrSkBmPG) · [Task 16F-R1B prompt](../prompts_phase4/16F-R1B_MDC_Protected_Preview_Lifecycle_Auth_Correction_Prompt.md)

## 1. Root cause

The previous recovery candidate `dpl_4SggQHVtmxyw4FfHis8bb2hE7bBu` passed discovery but returned `503 trusted_lifecycle_auth_unavailable` on all eight detail reads. It set `MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True` at deployment scope. This triggered the lifecycle service-token check in the accepted source, which returns 503 when that binding is absent. The authenticated Vercel CLI confirmed the project Preview value is `False`. [Prior recovery report](16F_MDC_Cloudflare_Tunnel_and_Vercel_Recovery_Report.md#failed-gate-and-production-hold) · [Lifecycle security code](../../backend/apps/api/lifecycle_security.py)

## 2. Configuration correction

The fresh deployment omits the erroneous bearer-auth override and inherits the confirmed Preview value. It preserves Vercel protection, the actor and concurrency safeguards, and the accepted write-disabled profile. Both Fuseki URLs use the pre-existing restricted Quick Tunnel and the existing Graph Store authentication. The HTTPS origin fingerprint starts with `5a8579116d3f268c`. [Deployment profile and preflight](./assets/16f-cloudflare-vercel-recovery/preview-auth-correction/deployment-profile.json)

| Runtime setting | Effective value or binding |
| --- | --- |
| `MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED` | `False`, inherited from the project Preview environment |
| `MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN` | No deployment override or new token |
| `MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED`, `MDC_PROVIDER_CONCURRENCY_REQUIRED` | `True`, retained Stage A values |
| `MDC_CATALOG_SYNC_ENABLED`, `MDC_CATALOG_AUTO_SYNC_ENABLED` | `True`, confirmed by runtime proof |
| `MDC_PROVIDER_PUBLICATION_ENABLED`, `MDC_PROVIDER_VALIDATION_ENABLED`, `MDC_DEMO_API_ENABLED` | `False`, confirmed by runtime proof |
| `MDC_AUTHORITATIVE_PREVIEW_PROOF` | `True`, existing private logging of successful revision checks |
| `SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT` | Deployment-scoped HTTPS URL ending in `/mdc_validation/sparql` |
| `SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT` | Same HTTPS origin and dataset, path `/mdc_validation/data?default` |

## 3. Deployment and source identity

| Check | Verified result |
| --- | --- |
| CLI identity | `vercel whoami` succeeded. Project inspection resolved `mdc19/maasai-mdc-v1` to `prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j`. |
| Replacement | `dpl_ByxVHkPH5Ayd2nXkpcBzNrSkBmPG`, Ready in `iad1`, protected Preview with zero aliases |
| Accepted Stage A source | Commit `ff025fd7b0b9d411cabd7a08f78362767562f6ee` |
| Accepted ZIP SHA-256 | `8c39e0c9cbf3eda14fc047e32101174944de3fade685864a31b851e256a76308` |
| Source parity | All 204 source paths and content digests matched the original Stage A Preview `dpl_AnNpcrAY9RdN2hmDjfWAq11ricNy`. |
| Protection | Anonymous health returned 401. Authorized requests used a short-lived same-project Vercel Trusted Sources OIDC credential. |

The test client sent Vercel's Trusted Sources OIDC header as its only authorization. It sent no MDC lifecycle bearer, actor, cookie or Vercel bypass headers. The evidence records header names and omits credential values. [Accepted Stage A source evidence](16F_MDC_Final_Production_Release_Report.md#3-protected-authoritative-preview) · [Vercel Trusted Sources](https://vercel.com/docs/deployment-protection/methods-to-bypass-deployment-protection/trusted-sources)

## 4. Protection, health and exact reads

| Check | Expected | Actual |
| --- | --- | --- |
| Anonymous health | Vercel 401 or protection redirect | 401 |
| Authorized health | 200, contract 1.0 | 200, contract 1.0 |
| Authorized catalogue filters | 200, eight certification choices | 200, expected eight choices |
| Deprecated demo health | 404 | 404 |

Each of the following reads expected HTTP 200, the exact requested identity and a strong ETag. All eight response fingerprints also matched the accepted Stage A Preview baseline. [Protection and exact-read request evidence](./assets/16f-cloudflare-vercel-recovery/preview-auth-correction/exact-reads.json)

| Record type | Requested identity | Actual identity | HTTP | ETag |
| --- | --- | --- | ---: | --- |
| Provider | `tasowheel` | `tasowheel` | 200 | Strong |
| Provider | `mdc_stage1b_accept_20261126_a` | `mdc_stage1b_accept_20261126_a` | 200 | Strong |
| Provider | `precipart` | `precipart` | 200 | Strong |
| Offering | `tasowheel_precision_gears` | `tasowheel_precision_gears` | 200 | Strong |
| Offering | `tasowheel_precision_shafts` | `tasowheel_precision_shafts` | 200 | Strong |
| Offering | `precipart_precision_gears` | `precipart_precision_gears` | 200 | Strong |
| Offering | `mdc_stage1b_accept_20261126_a_metal` | `mdc_stage1b_accept_20261126_a_metal` | 200 | Strong |
| Offering | `mdc_stage1b_accept_20261126_a_shaft` | `mdc_stage1b_accept_20261126_a_shaft` | 200 | Strong |

## 5. Strict and lenient discovery

All ten responses returned contract 1.0 and HTTP 200 with the request ID echoed. None reported a fallback warning. [Concrete requests and matched capability evidence](./assets/16f-cloudflare-vercel-recovery/preview-auth-correction/discovery-matrix.json)

| Mode | Search requirements | Expected offerings | Actual offerings | HTTP |
| --- | --- | --- | --- | ---: |
| Strict | Spur gear, exact module 1 | Precipart gear, Tasowheel gear | Precipart gear, Tasowheel gear | 200 |
| Strict | Spur gear, exact module 4 | Tasowheel gear | T-G | 200 |
| Strict | Spur gear, exact module 12 | Zero | Zero | 200 |
| Strict | Roller | Demo Metal Works metal offering | D-M | 200 |
| Lenient | Spur gear, exact module 1 | Precipart gear, Tasowheel gear | Precipart gear, Tasowheel gear | 200 |
| Lenient | Spur gear, exact module 4 | Tasowheel gear | T-G | 200 |
| Lenient | Spur gear, exact module 12 | Zero | Zero | 200 |
| Lenient | Roller | Demo Metal Works metal offering | D-M | 200 |
| Strict | Spur gear, generic Steel | Zero | Zero | 200 |
| Lenient | Spur gear, Steel and Titanium alternatives | Precipart partial, Tasowheel full | Precipart partial, Tasowheel full | 200 |

Module evidence confirmed Precipart's range 0.125–1.5 and Tasowheel's range 0.3–10. In the final case, Tasowheel confirmed Steel through its published alloyed carburizing steel and left Titanium unconfirmed. Precipart remained eligible under the hard criteria with both material preferences unresolved.

## 6. Catalogue and runtime consistency

The read-only Neon transactions confirmed three active providers, five active offerings, 94 synchronization events and zero unsettled events before and after testing. The watermark's latest event timestamp was `2026-11-27T08:33:27.824480Z`. Provider, offering, certification and outbox fingerprints were identical across the two reads.

The revision derived independently from Neon was `7c79b16dba232163baa27d0c6553c298572f9475aa4c508ad6d4ded80e4348d4`. Fuseki returned the same single revision through port 3031, the restricted filter on port 3032, and HTTPS. The validation dataset retained 837 default triples and zero named graphs. The original industrial `mdc` dataset retained 731 triples and the accepted sorted-binding hash. Both RDF graph fingerprints matched before and after testing.

Ten private runtime proof entries between 10:27:04 and 10:27:14 EET recorded that revision after the before-and-after search guards passed. Each entry confirmed both sync flags true and publication, validation and demo false. Runtime logs independently recorded HTTP 200 for all ten searches. Graph Store HEAD still returned a Basic challenge with HTTP 401 anonymously and 200 with the existing validation credential. The excluded administrative, industrial, named-graph, update and root routes returned 404. [Sanitized runtime proof](./assets/16f-cloudflare-vercel-recovery/preview-auth-correction/runtime-proof.json) · [Before-and-after catalogue evidence](./assets/16f-cloudflare-vercel-recovery/preview-auth-correction/catalogue-integrity.json)

## 7. Regressions and preserved scope

All seven existing isolated runtime-search tests passed. They cover unavailable authoritative Fuseki, stale and changing revisions, absence of authoritative fallback, and the existing non-authoritative modes. The suite skipped database setup. Live acceptance used exact GETs and discovery POSTs only, with no publication or validation operations. [Regression results](./assets/16f-cloudflare-vercel-recovery/preview-auth-correction/regressions.json)

The permanent checkout, stash, application code, project-wide variables, protection settings, existing credentials, frontend, shared data and `main` were preserved. Both `maasai-mdc-v1.vercel.app` and `maasai-mdc-v1-mdc19.vercel.app` resolved to Ready deployment `dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF`. The existing production deployment and rollback point remain in place. [Alias evidence](./assets/16f-cloudflare-vercel-recovery/preview-auth-correction/deployment-profile.json)

## 8. Production release-artifact decision

The earlier recovery report identifies the Task 15 archive for a later service restoration. Task 16F Stage A used a different package. Independent review should explicitly select the intended release artifact before authorizing any future production action. A release whose approved scope includes the accepted Task 16F changes needs an artifact that contains those changes. [Task 15 release report](15_MDC_Vercel_Production_Release_and_Marketplace_API_Access_Report.md) · [Task 16F Stage A report](16F_MDC_Final_Production_Release_Report.md)

| Artifact | Source commit | Archive SHA-256 |
| --- | --- | --- |
| Existing Task 15 Production | `c6980293c5de9fd1e9d7449d664be8fa847d3a2e` | `354f6af20dcbdd89a26a2e582e9e75343f6154aac26ddd58e76d3bd78572f210` |
| Accepted Task 16F Stage A Preview | `ff025fd7b0b9d411cabd7a08f78362767562f6ee` | `8c39e0c9cbf3eda14fc047e32101174944de3fade685864a31b851e256a76308` |

**R1B verification passed.** The Preview awaits independent review. Production staging and cutover require separate explicit authorization.
