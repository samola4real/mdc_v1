# Task 16F-R3 · R2 Production promotion and permanent tunnel verification

**CANDIDATE BLOCKED · 30 November 2026.** R2 remains live on both stable Production aliases. The permanent Cloudflare connector and Docker route filter are healthy, and both recovered independently at the same hostname. The unaliased R3 candidate passed its basic API and exact-read checks. Its authoritative discovery gate is blocked by Cloudflare Error 1010 for the unchanged Task 15 Python client.

[Public Production health](https://maasai-mdc-v1.vercel.app/api/health) · [R3 prompt](../prompts_phase4/16F-R3_MDC_Permanent_Cloudflare_Named_Tunnel_Docker_Deployment_Prompt.md) · [Accepted R2 report](16F-R2_MDC_Production_Fuseki_Endpoint_Rebinding_and_Service_Discovery_Recovery_Report.md)

## 1. R2 promotion and live checks

The R3 branch began at `3d8a03e4006b650f546ccc1e86c072b19f722924`, based on R2 commit `ad5cfdad483e05749e03f0cebaafcf9a6092e502`. The R2 report and all R2 evidence files matched that commit. Vercel CLI 48.9.2 confirmed the authorized `mdc19/maasai-mdc-v1` Production project. The staged R2 candidate `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k` and previous deployment `dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF` were Ready.

The existing Quick Tunnel at `hypothetical-devoted-letters-even.trycloudflare.com` returned 837 triples and the expected revision on a fresh SPARQL POST. Health, filters and Module 4 then passed on the candidate. The Vercel CLI promoted that existing ID without a rebuild. Both aliases resolved to R2 afterward. The previous deployment remains Ready. [Promotion and request evidence](./assets/16f-r3-permanent-cloudflare-docker/production-promotion.json)

| Stable alias | Before | After |
| --- | --- | --- |
| `maasai-mdc-v1.vercel.app` | `dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF` | `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k` |
| `maasai-mdc-v1-mdc19.vercel.app` | `dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF` | `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k` |

The primary alias passed with an anonymous client. The secondary alias presented Vercel's protection challenge to the anonymous client and passed the same application checks with existing Vercel authorization. The promotion preserved those protection settings.

| Target | Request | Expected | Actual | Time, ms | Vercel request ID |
| --- | --- | --- | --- | ---: | --- |
| R2 candidate | Health | 200, contract 1.0 | 200, contract 1.0 | 1946 | `arn1::iad1::kldtg-1796031920076-4c879174ceb8` |
| R2 candidate | Catalogue filters | 200, six Task 15 choices | 200, six expected choices | 220 | `arn1::iad1::ks9c6-1796031921934-571a050a3049` |
| R2 candidate | Spur gear, exact module 4 | 200, Tasowheel gear only | 200, `tasowheel_precision_gears` | 2652 | `arn1::iad1::lfcr6-1796031922112-b321cdeb6f5c` |
| Primary anonymous | Health | 200, contract 1.0 | 200, contract 1.0 | 342 | `arn1::iad1::r84vd-1796032071996-5e1f212152a1` |
| Primary anonymous | Catalogue filters | 200, six Task 15 choices | 200, six expected choices | 264 | `arn1::iad1::42sf4-1796032072232-ca55d791612a` |
| Primary anonymous | Spur gear, exact module 4 | 200, Tasowheel gear only | 200, `tasowheel_precision_gears` | 1630 | `arn1::iad1::ggfsj-1796032072433-ab3ba03080a7` |
| Secondary anonymous | Health | Vercel protection response | 401 from Vercel | 166 | `arn1::42sf4-1796032072002-4a55ccc64f48` |
| Secondary authorized | Health | 200, contract 1.0 | 200, contract 1.0 | 319 | `arn1::iad1::ltgp2-1796032119990-2db8415222d1` |
| Secondary authorized | Catalogue filters | 200, six Task 15 choices | 200, six expected choices | 239 | `arn1::iad1::vc542-1796032120240-224e8065dff3` |
| Secondary authorized | Spur gear, exact module 4 | 200, Tasowheel gear only | 200, `tasowheel_precision_gears` | 1474 | `arn1::iad1::dz8c6-1796032120421-4cbdea2a2629` |
| Primary after Docker restart | Spur gear, exact module 4 | 200, Tasowheel gear only | 200, `tasowheel_precision_gears` | 3487 | `arn1::iad1::kldtg-1796032704585-fa41f0e7b20d` |

## 2. Docker implementation and local verification

```mermaid
flowchart LR
    V[Live R2 Production] --> Q[Windows Quick Tunnel]
    Q --> W[Windows route filter]
    W --> F[Existing validation Fuseki and volume]
    H[Permanent Fuseki hostname] --> C[Docker cloudflared]
    C --> D[Private Docker route filter]
    D --> F
```

The Docker copy of the approved Task 12 filter changes only its network bindings and the corresponding startup log. It listens on port 3032 inside its container and reaches `mdc-fuseki-validation:3030` through Docker DNS. The allowlist, content-type checks, authentication forwarding and upstream timeout are unchanged. The existing Windows process and Cloudflare Quick Tunnel stayed running. [Docker files](./assets/16f-r3-permanent-cloudflare-docker/docker/) · [Task 12 route filter](12_MDC_Stage2_Fuseki_Integration_Readiness_Report.md) · [Docker bridge documentation](https://docs.docker.com/compose/how-tos/networking)

| Component | Actual state |
| --- | --- |
| Dedicated bridge | `mdc-stage2-validation-tunnel`, with the validation Fuseki and Docker route filter attached. |
| Validation Fuseki | Original container `0c0377423cb1`, original image, original start time and volume `mdc_stage2_fuseki_validation_data`. Existing host binding `127.0.0.1:3031:3030` preserved. The new bridge was added alongside its original network. |
| Docker filter | `mdc-fuseki-validation-route-filter`, healthy, `unless-stopped`, read-only filesystem and zero published host ports. Runs as a non-root Node user. |
| Docker connector | Running and healthy. Compose pins official `cloudflare/cloudflared` 2026.8.3, uses `--token-file` and checks edge readiness via loopback. Restart policy `unless-stopped`, zero published ports. |
| Existing R2 fallback | Windows filter PID `20468` and working Quick Tunnel PID `36628` remained active. Anonymous Module 4 passed after the Docker work. |

The running filter's source SHA-256 matched the prepared file, `5b6e5dee48a7c5d41abe95641e526f6299dff931ab888ab2f06099036920d570`. The container remained the same instance through one isolated restart and returned to healthy. SPARQL after restart again returned 837 triples and the expected revision. Neither the Docker Desktop engine nor the original Fuseki container was restarted. [Docker state and restart evidence](./assets/16f-r3-permanent-cloudflare-docker/docker-verification.json)

## 3. Route security and data integrity

| Private Docker route test | Expected | Actual |
| --- | --- | --- |
| Form-encoded SPARQL POST | HTTP 200 on the validation query path | 200, 837 triples, current revision and zero named graphs |
| Anonymous default Graph Store HEAD | HTTP 401 with Basic challenge | 401, Basic |
| Authenticated default Graph Store HEAD | HTTP 200 using the existing validation credential | 200 |
| Root, UI, admin, dataset administration, update, named graph and both industrial datasets | HTTP 404 | All tested paths returned 404 |
| GET or wrongly encoded POST on the SPARQL path | HTTP 404 | Both returned 404 |
| Turtle PUT policy | Existing validation default-graph route and forwarded Basic authorization | Preserved by the binding-only source change. The test exercised HEAD and source parity, with no PUT. |

The proxy permits the existing Turtle PUT to the exact default-graph path and relies on the unchanged Fuseki authentication. Credentials stayed outside the image. Tests used read-only SPARQL, HEAD and denied-route probes. The Docker filter received the Graph Store test credential in memory and forwarded it to the same Fuseki instance used by R2. [Sanitized route matrix](./assets/16f-r3-permanent-cloudflare-docker/docker-verification.json)

The Neon watermark and the validation RDF revision agreed at `7c79b16dba232163baa27d0c6553c298572f9475aa4c508ad6d4ded80e4348d4`. All before-and-after fingerprints matched. [Read-only integrity evidence](./assets/16f-r3-permanent-cloudflare-docker/data-integrity.json)

| Snapshot | Before | After |
| --- | --- | --- |
| Neon active providers / offerings | 3 / 5 | 3 / 5 |
| Provider rows | `27b07262ea1a823d43da74e4deba8bb1` | Same |
| Offering rows | `fbe3a039edadd812de8c5e68316302e9` | Same |
| Certification rows | `80358acf0bd562bfe1e3356b9cea38b7` | Same |
| Outbox | `7b8e872ab493658edb7dd25ea169ca13`, 94 total and zero unsettled events | Same |
| Validation RDF | 837 triples, `a39c86566c1eedc4791406bca36f8958fb1b4a844ced0a406a8cf66f8ec15682` | Same |
| Industrial RDF | 731 triples, `513a1f00d138dec9edaa7de0d740397fdce0d8f1c1b939d2752007601c65e2d5` | Same |

## 4. Permanent hostname and connector

The operator configured the proxied Cloudflare route on the existing managed domain. During this resumption, the saved file used a doubled extension and included surrounding text. I extracted only the token whose decoded tunnel ID matched the approved named tunnel. The canonical file was created inside the existing owner-and-SYSTEM-only ACL, and the operator's original file was retained. No credential values appear in Docker command lines, Git or this report.

| Check | Actual result |
| --- | --- |
| Named tunnel | `maasai-mdc-fuseki`, ID `01ecb9fa-8f5d-4ef1-953d-73f691af476c` |
| Public hostname and DNS | `fuseki.maasai-mdc.com`, two IPv4 answers from the public DNS check |
| Connector configuration | `http://route-filter:3032` for the named hostname, observed in the connector's configuration update |
| Docker readiness | Connector and filter healthy, four initially registered edge connections, zero published ports, both `unless-stopped` |
| SPARQL consistency | Direct Fuseki, Docker filter and HTTPS returned 837 triples and revision `7c79b16dba232163baa27d0c6553c298572f9475aa4c508ad6d4ded80e4348d4`, independently derived from the current Neon watermark |
| HTTPS Graph Store | Anonymous HEAD 401 with Basic challenge, existing validation credential HEAD 200 |
| Restricted routes | Root, validation UI, admin, dataset administration, update, named-graph and both industrial routes returned 404. GET and wrongly encoded POST on the SPARQL path returned 404. |
| Named graphs | Zero |
| Isolated restart of connector | Same container ID became healthy. Filter start time stayed unchanged. Same hostname returned 200 and the same graph and revision. |
| Isolated restart of filter | Same container ID became healthy. Connector start time stayed unchanged. Same hostname returned 200 and the same graph and revision. |

The Windows filter and R2 Quick Tunnel PIDs remained running through both restarts. The original Fuseki container, port binding and persistent volume stayed in place. The isolated restart test covered public SPARQL recovery. R3 candidate discovery remains pending after the Cloudflare edge correction. Full Docker Desktop restart verification remains pending. The existing Fuseki restart policy is `no`, as recorded in the initial preparation. [Named tunnel and restart evidence](./assets/16f-r3-permanent-cloudflare-docker/named-tunnel-verification.json) · [Docker Desktop startup settings](https://docs.docker.com/desktop/settings-and-maintenance/settings/)

## 5. R3 Production candidate and acceptance

The protected candidate `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it` is Ready in `iad1`. It was staged with `--prod --skip-domain` and has zero aliases. Its Python 3.12 build contains all 201 files from the accepted Task 15 artifact, source `c6980293c5de9fd1e9d7449d664be8fa847d3a2e`, ZIP SHA-256 `354f6af20dcbdd89a26a2e582e9e75343f6154aac26ddd58e76d3bd78572f210`. Every uploaded source path and digest matched.

The deployment preserved the R2 runtime profile, database, Graph Store credential, Vercel protection, lifecycle flags, sync flags and timeouts. It changed only the configured query and default Graph Store endpoint values to `https://fuseki.maasai-mdc.com/mdc_validation/sparql` and `https://fuseki.maasai-mdc.com/mdc_validation/data?default`.

[Protected R3 candidate](https://maasai-mdc-v1-3983zl26a-mdc19.vercel.app/api/health) · [Candidate identity and request evidence](./assets/16f-r3-permanent-cloudflare-docker/r3-candidate-acceptance.json)

| Check | Expected | Actual | Time, ms | Vercel request ID |
| --- | --- | --- | ---: | --- |
| Anonymous candidate health | Vercel protection | 401, Vercel protection | 345 | `arn1::8kf2b-1796036345505-de27e2092734` |
| Health | 200 | 200, contract 1.0 | 419 | `arn1::iad1::7gs8f-1796036345750-55e4427db394` |
| Catalogue filters | 200 | 200, six expected choices | 544 | `arn1::iad1::k4qpb-1796036346113-f423a92a3c66` |
| Demo Metal Works provider | 200, `mdc_stage1b_accept_20261126_a`, strong ETag | 200, `mdc_stage1b_accept_20261126_a`, strong ETag | 367 | `arn1::iad1::7gs8f-1796036346656-a8f03655504f` |
| Precipart provider | 200, `precipart`, strong ETag | 200, `precipart`, strong ETag | 306 | `arn1::iad1::k4qpb-1796036347024-8a56afba2661` |
| Tasowheel provider | 200, `tasowheel`, strong ETag | 200, `tasowheel`, strong ETag | 292 | `arn1::iad1::nq77s-1796036347331-e6372d158f7c` |
| Demo metal offering | 200, `mdc_stage1b_accept_20261126_a_metal`, strong ETag | 200, `mdc_stage1b_accept_20261126_a_metal`, strong ETag | 283 | `arn1::iad1::txxwc-1796036347624-4b632a7b0888` |
| Demo shaft offering | 200, `mdc_stage1b_accept_20261126_a_shaft`, strong ETag | 200, `mdc_stage1b_accept_20261126_a_shaft`, strong ETag | 455 | `arn1::iad1::lqx6n-1796036347910-87ba0d7c1542` |
| Precipart gear offering | 200, `precipart_precision_gears`, strong ETag | 200, `precipart_precision_gears`, strong ETag | 314 | `arn1::iad1::46j4w-1796036348366-d165162a043a` |
| Tasowheel gear offering | 200, `tasowheel_precision_gears`, strong ETag | 200, `tasowheel_precision_gears`, strong ETag | 314 | `arn1::iad1::zg96d-1796036348680-bfa5c2cb0bba` |
| Tasowheel shaft offering | 200, `tasowheel_precision_shafts`, strong ETag | 200, `tasowheel_precision_shafts`, strong ETag | 292 | `arn1::iad1::txxwc-1796036348995-8485847e8d1d` |
| Deprecated demo health | 404 | 404 | 164 | `arn1::iad1::zqw5k-1796036349287-9971e646b567` |
| Spur gear, exact module 1 | 200, Precipart and Tasowheel | 503 `service_discovery_search_unavailable` | 335 | `arn1::iad1::9mfvg-1796036349455-87baff004157` |

The acceptance runner stopped at the first discovery failure. Module 4, Module 12, Roller, Plain shaft, generic Steel and the invalid-request control are pending on R3. The accepted public R2 deployment was not used as a substitute for any R3 check.

## 6. Cloudflare runtime blocker

The candidate access log records HTTP 503 for the Module 1 request. The named connector's routed request count stayed at 15 across that attempt, with 4 active edge connections. The unchanged Task 15 client uses Python `urllib` for form-encoded SPARQL. A direct probe with that transport received Cloudflare HTTP 403, **Error 1010**, and Ray ID `a6295b58ca04dfd7-HEL`. The Cloudflare response identified a browser-signature denial. The separate HTTPS probe using a client accepted by the edge reached the same valid catalogue. This isolates the observed block to the Cloudflare edge for the Python transport. Vercel's log contains the resulting generic 503. [Sanitized blocking evidence](./assets/16f-r3-permanent-cloudflare-docker/named-tunnel-gate.json) · [Cloudflare Error 1010](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-1xxx-errors/error-1010/) · [Browser Integrity Check documentation](https://developers.cloudflare.com/waf/tools/browser-integrity-check/)

**Operator action.** In the Cloudflare zone `maasai-mdc.com`, add a Configuration Rule that sets **Browser Integrity Check** to **Off** only for the expression below. Preserve zone-wide protection and existing Graph Store Basic authentication. Zone-management access was unavailable to this session. The named connector token grants tunnel connectivity. [Cloudflare Configuration Rules](https://developers.cloudflare.com/rules/configuration-rules/)

```text
(http.host eq "fuseki.maasai-mdc.com" and (
  (http.request.method eq "POST" and
   http.request.uri.path eq "/mdc_validation/sparql") or
  (http.request.method in {"GET" "HEAD" "PUT"} and
   http.request.uri.path eq "/mdc_validation/data" and
   http.request.uri.query eq "default")
))
```

After the rule is active, confirm the unchanged Python request reaches Fuseki and complete the candidate acceptance matrix and discovery verification. The current candidate already has the permanent binding and exact source package. R2 remains the live Production target. R3 has not reached **READY FOR ALIAS-PROMOTION REVIEW**.

## 7. Resumed integrity and alias verification

The new before-and-after Neon reads matched, including three active providers, five active offerings, 94 outbox events, zero unsettled events and all provider, offering, certification and outbox fingerprints. The preflight and post-restart validation graph contained 837 triples with the same SHA-256. The separate industrial graph retained 731 triples and its accepted SHA-256. [Resumed integrity evidence](./assets/16f-r3-permanent-cloudflare-docker/named-resume-integrity.json)

Both `maasai-mdc-v1.vercel.app` and `maasai-mdc-v1-mdc19.vercel.app` still resolve to Ready deployment `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k`. This resumption made no alias, project-wide setting, Preview, application, frontend, database, RDF or `main` changes. It started and tested the existing named connector alongside the working R2 path.
