# Task 16F-R1 · Cloudflare and Vercel recovery

**PARTIALLY RECOVERED · 30 November 2026.** The replacement tunnel and authoritative discovery work on the new protected Preview. That Preview failed the exact provider and offering read gate. Production staging stopped before deployment. The stable Task 15 alias remains on its original deployment and still returns HTTP 503 for discovery.

## Incident and local recovery

The original connector remained running with zero active Cloudflare edge connections. Its recorded hostname matched the startup log and returned NXDOMAIN. The connector log recorded `Unauthorized: Tunnel not found`. The incident investigation had also found the validation route filter stopped and restarted it. On the R1 check, Docker Desktop was active but the existing validation container had exited with status 143. I started that container with its original volume. The filter and replacement Quick Tunnel were already active and were reused. [Incident procedures](12_MDC_Stage2_Fuseki_Integration_Readiness_Report.md#restart-and-rollback) · [Stage 2 pairing](13_MDC_Stage2_Automatic_Semantic_Synchronization_Report.md)

| Check | Verified result |
| --- | --- |
| Validation container | `mdc-fuseki-validation`, container `0c0377423cb1`, loopback `127.0.0.1:3031`, persistent volume `mdc_stage2_fuseki_validation_data`. The accepted graph was present after restart. |
| Restricted route filter | Existing Task 12 filter on `127.0.0.1:3032`, forwarding only validation SPARQL and default Graph Store paths to port 3031. The root, admin, both industrial datasets, update and named-graph paths returned 404 on loopback and HTTPS. |
| Replacement Quick Tunnel | Saved in `%LOCALAPPDATA%\MaaSAI\mdc-stage2-fuseki\incident-20261130-tunnel-url.txt`. Public DNS returned two IPv4 addresses and the connector showed one active edge connection. SHA-256 of its HTTPS origin starts with `5a8579116d3f268c`. |
| Query and Graph Store | SPARQL returned 200 with 837 default triples and zero named graphs on 3031, 3032 and HTTPS. Default Graph Store HEAD returned 401 with a Basic challenge anonymously and 200 with the existing validation credential on all three paths. |
| Neon | Read-only transaction on `mdc_validation`, project `mute-cell-38148661`, branch `br-wild-haze-aej09lb1`. It found 3 active providers, 5 active offerings, 0 unsettled events and 94 total synchronization events. |
| Catalogue revision | The PostgreSQL watermark derived from 94 events and latest timestamp `2026-11-27T08:33:27.824480Z` produced `7c79b16dba232163baa27d0c6553c298572f9475aa4c508ad6d4ded80e4348d4`. The single revision on both loopback paths and HTTPS matched it. |
| Industrial baseline | The separate `mdc` dataset on port 3030 returned 731 triples, the accepted baseline count. This check recorded a sorted-binding SHA-256 for subsequent comparison. Both industrial dataset paths returned 404 through the validation tunnel. |

[Sanitized infrastructure and catalogue evidence](assets/16f-cloudflare-vercel-recovery/infrastructure.json)

## Vercel baselines and package identity

Project `mdc19/maasai-mdc-v1` is `prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j`. Both accepted deployments are Ready in `iad1`. The stable aliases `maasai-mdc-v1.vercel.app` and `maasai-mdc-v1-mdc19.vercel.app` still map to the accepted Task 15 deployment. The original protected Preview still uses its generated deployment URL. Both packages were checked against the published SHA-256 values and extracted into clean temporary staging directories. A comparison with the named Git sources accounted for Windows line endings. [Task 15 release](15_MDC_Vercel_Production_Release_and_Marketplace_API_Access_Report.md) · [Task 16F Stage A](16F_MDC_Final_Production_Release_Report.md) · [Package and alias evidence](assets/16f-cloudflare-vercel-recovery/baselines.json)

| Target | Retained deployment | Accepted source and ZIP SHA-256 |
| --- | --- | --- |
| Protected Preview | `dpl_AnNpcrAY9RdN2hmDjfWAq11ricNy` | `ff025fd7b0b9d411cabd7a08f78362767562f6ee` · `8c39e0c9cbf3eda14fc047e32101174944de3fade685864a31b851e256a76308` |
| Stable Task 15 Production | `dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF` | `c6980293c5de9fd1e9d7449d664be8fa847d3a2e` · `354f6af20dcbdd89a26a2e582e9e75343f6154aac26ddd58e76d3bd78572f210` |

The release records identify the expired Quick Tunnel as the origin of both deployment-scoped endpoints. Vercel deployment metadata omits the stored override values. The replacement needs the following deployment-scoped URLs on its verified HTTPS origin. [Task 15 effective profile](15_MDC_Vercel_Production_Release_and_Marketplace_API_Access_Report.md#effective-profile) · [Task 16F effective profile](16F_MDC_Final_Production_Release_Report.md#3-protected-authoritative-preview)

| Setting | Path |
| --- | --- |
| `SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT` | `/mdc_validation/sparql` |
| `SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT` | `/mdc_validation/data?default` |

## Original deployment checks

The read-only tests ran at 09:59 EET. Preview calls used existing Vercel protection access. Stable calls used a clean client without authentication, actor, bypass or cookie headers. Production kept six certifications and Preview kept eight. Exact reads checked all three active providers, all five offerings and strong ETags. The prior deployments failed closed on every valid discovery request while the tunnel binding remained stale. Sanitized Vercel runtime records cover the same calls. [Stable request matrix](assets/16f-cloudflare-vercel-recovery/stable-before.json) · [Preview request matrix](assets/16f-cloudflare-vercel-recovery/preview-before.json) · [Sanitized runtime evidence](assets/16f-cloudflare-vercel-recovery/runtime-before.json)

| Case | Recovery expectation | Stable existing deployment | Protected existing Preview |
| --- | --- | --- | --- |
| Health | HTTP 200, contract 1.0 | 200 | 200 authorized, 401 anonymous |
| Catalogue filters | HTTP 200, six production and eight Preview certifications | 200, six | 200, eight |
| Exact provider and offering reads | HTTP 200, current identities and strong ETags | 8/8 passed | 8/8 passed |
| Spur gear exact module 1 | HTTP 200, Precipart and Tasowheel | 503 | 503 in strict and lenient |
| Spur gear exact module 4 | HTTP 200, Tasowheel only | 503 | 503 in strict and lenient |
| Spur gear exact module 12 | HTTP 200, zero | 503 | 503 in strict and lenient |
| Roller | HTTP 200, Demo Metal Works metal offering | 503 | 503 in strict and lenient |
| Generic Steel strict | HTTP 200, zero eligible | 503 | 503 |
| Lenient mode | Strict Task 15 rejects the option. Stage A Steel/Titanium retains both hard-eligible gears. | 400 as expected | 503 |
| Deprecated demo health | HTTP 404 | 404 | 404 |

## Resumed Preview verification

`vercel whoami` succeeded, and CLI 48.9.2 resolved `mdc19/maasai-mdc-v1` to the expected project ID. At 10:09 EET, the existing replacement tunnel returned 200 with the same revision. The independent Neon row fingerprints and both RDF graph fingerprints matched the preflight, including the 731-triple industrial graph. Graph Store authentication and the restricted HTTPS routes passed again. [Resumed infrastructure evidence](assets/16f-cloudflare-vercel-recovery/infrastructure-resumed.json)

The replacement Preview `dpl_4SggQHVtmxyw4FfHis8bb2hE7bBu` reached Ready in `iad1` with zero aliases. All 204 uploaded source paths and content digests matched the accepted Stage A deployment. Anonymous health was rejected with 401. Health and filters worked with the existing Vercel protection authorization. The projected 837-triple graph and the PostgreSQL watermark still produced the same revision. [Protected Preview](https://maasai-mdc-v1-7w6nh7bfj-mdc19.vercel.app/api/health) · [Source and request evidence](assets/16f-cloudflare-vercel-recovery/preview-recovery-attempt.json)

| Gate | Expected | Actual |
| --- | --- | --- |
| Health and filters | Contract 1.0 and eight certifications | HTTP 200 for both |
| Three providers and five offerings | HTTP 200 with strong ETags | All eight returned 503 `trusted_lifecycle_auth_unavailable` |
| Exact Spur module 1 in strict and lenient mode | Tasowheel and Precipart | HTTP 200 in both modes, both offerings returned |
| Exact Spur module 4 in both modes | Tasowheel | HTTP 200 in both modes, Tasowheel only |
| Exact Spur module 12 in both modes | Zero | HTTP 200 in both modes, zero |
| Roller in both modes | `mdc_stage1b_accept_20261126_a_metal` | HTTP 200 in both modes, expected offering returned |
| Strict generic Steel | Zero eligible | HTTP 200, zero |
| Lenient Steel and Titanium | Both hard-eligible gears, with Titanium unconfirmed for Tasowheel | HTTP 200, both gears returned with expected evidence |
| Deprecated demo health | 404 | 404 |

Ten private runtime proof entries matched the independently observed revision `7c79b16dba232163baa27d0c6553c298572f9475aa4c508ad6d4ded80e4348d4`. The entries confirmed both sync flags true, publication, validation and demo false, and successful authoritative revision checks before and after search. None of the successful search responses reported fallback. The original detached endpoint binding still gives the observed fail-closed 503. [Sanitized resumed runtime evidence](assets/16f-cloudflare-vercel-recovery/preview-runtime-verified.json)

## Failed gate and production hold

I set `MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True` in the new Preview when replaying the prior profile. That extra deployment-scoped setting was incorrect. The project Preview value was `False`, and the prior protected deployment returned all eight detail reads with only Vercel protection authorization. The accepted source returns `trusted_lifecycle_auth_unavailable` when lifecycle authentication is required and its service-token binding is absent. This accounts for the replacement Preview's 503s. [Lifecycle security code](../../backend/apps/api/lifecycle_security.py)

The rollout stopped at the Preview gate. No second replacement Preview or Production candidate was created, and both stable aliases still point to the Ready rollback deployment `dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF`. The Task 15 archive was verified locally and remains available. The replacement Preview has only its protected generated URL. Project-wide environment variables, deployment protection settings, the original deployment profiles, application source, catalogue records, RDF data, the frontend and `main` were preserved. The incorrect auth override exists only on the unpromoted Preview candidate.

After the operator resumes the recovery, a fresh protected candidate should inherit the confirmed Stage A bearer-auth behavior and retain Vercel protection, the prior write-disabled profile, concurrency and both sync flags. Rerun exact reads and the discovery matrix before starting Production staging. Use the exact Task 15 archive with `--prod --skip-domain`, verify it before any alias move, and smoke test the stable URL anonymously after promotion. If a future promotion needs rollback, `vercel rollback dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF --scope mdc19` restores the previous deployment's aliases. That deployment still points to the expired tunnel. [Vercel deploy](https://vercel.com/docs/cli/deploy) · [Vercel rollback](https://vercel.com/docs/cli/rollback)
