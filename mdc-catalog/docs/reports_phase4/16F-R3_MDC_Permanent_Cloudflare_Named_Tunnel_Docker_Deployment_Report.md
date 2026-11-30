# Task 16F-R3 · R2 Production promotion and permanent tunnel verification

**R3 PRODUCTION PROMOTED AND VERIFIED · 30 November 2026.** Both stable Production aliases serve the already verified R3 Task 15 deployment through the permanent Cloudflare tunnel. All nine focused post-promotion checks passed. The catalogue and industrial graph fingerprints stayed unchanged, and R2 remains available as the fallback.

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

The Windows filter and R2 Quick Tunnel PIDs remained running through both restarts. The original Fuseki container, port binding and persistent volume stayed in place. The isolated restart tests established public SPARQL recovery after each container restart. Final candidate discovery later passed through the same running containers after the Cloudflare edge rule was applied. The previously verified restarts were reused. Full Docker Desktop restart verification remains pending. Fuseki used restart policy `no` during initial preparation. The follow-up recovery below changes it to `unless-stopped`. [Named tunnel and restart evidence](./assets/16f-r3-permanent-cloudflare-docker/named-tunnel-verification.json) · [Docker Desktop startup settings](https://docs.docker.com/desktop/settings-and-maintenance/settings/)

## 5. R3 Production candidate and initial acceptance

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

The initial run stopped on the first discovery failure. The basic API checks and all eight exact reads had already passed on this candidate. The post-rule run below exercised the discovery cases on the same unmodified deployment.

## 6. Cloudflare edge correction

Before the change, the candidate returned 503 and routed zero requests through the named connector for that search. A direct Task 15 Python `urllib` probe received HTTP 403, **Error 1010**, with Ray `a6295b58ca04dfd7-HEL`. That reproduced the Cloudflare browser-signature denial before the Docker origin. [Cloudflare Error 1010](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-1xxx-errors/error-1010/)

The operator created and independently verified an enabled Cloudflare Configuration Rule in the plugin. Rule `04e6e59814f44978986054c0fd54bfa6` in ruleset `6f5c30cd43a544d2adf84b7b1910bbaa` turns Browser Integrity Check off only for `fuseki.maasai-mdc.com` on SPARQL POST and Graph Store GET, HEAD and PUT with the exact query string `default`. The expression matches the hostname, methods and paths, and the Docker filter retains the form-encoding and Turtle media checks. The operator confirmed that zone-wide Browser Integrity Check remains ON and the other security controls were preserved. [Sanitized edge rule and before/after checks](./assets/16f-r3-permanent-cloudflare-docker/named-tunnel-gate.json) · [Cloudflare Browser Integrity Check](https://developers.cloudflare.com/waf/tools/browser-integrity-check/)

After the rule was active, the unchanged Python client returned HTTP 200, 837 triples and revision `7c79b16dba232163baa27d0c6553c298572f9475aa4c508ad6d4ded80e4348d4`. The Ray ID was `a62967951fc9e849-HEL`. Python HEAD on the default Graph Store path returned 401 with a Basic challenge anonymously and 200 with the existing validation credential. These checks used read-only methods. [Sanitized HTTPS checks](./assets/16f-r3-permanent-cloudflare-docker/named-tunnel-gate.json)

## 7. Final discovery and runtime verification

The existing R3 deployment `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it` remained Ready and unaliased. Its accepted Task 15 source and exact permanent endpoint overrides were verified in Section 5. The resumed run kept that deployment and completed only the discovery matrix. It retained the existing protection, health, filters, exact-read and source-parity evidence. [Complete candidate acceptance](./assets/16f-r3-permanent-cloudflare-docker/r3-candidate-acceptance.json)

| Discovery case | Expected | Actual | HTTP | Time, ms | Vercel request ID |
| --- | --- | --- | ---: | ---: | --- |
| Spur gear, exact module 1 | `precipart_precision_gears`, `tasowheel_precision_gears` | `precipart_precision_gears`, `tasowheel_precision_gears` | 200 | 4372 | `arn1::iad1::s9kgk-1796037107509-2bc9c940b35f` |
| Spur gear, exact module 4 | `tasowheel_precision_gears` | `tasowheel_precision_gears` | 200 | 1554 | `arn1::iad1::x9n7q-1796037111763-35471a43d447` |
| Spur gear, exact module 12 | Zero offerings | Zero offerings | 200 | 1741 | `arn1::iad1::h65l8-1796037113270-46eb558e1351` |
| Roller | `mdc_stage1b_accept_20261126_a_metal` | `mdc_stage1b_accept_20261126_a_metal` | 200 | 1647 | `arn1::iad1::gcpjl-1796037115013-2a46df01c7a5` |
| Plain shaft, Task 15 fixture | `mdc_stage1b_accept_20261126_a_shaft`, `tasowheel_precision_shafts` | `mdc_stage1b_accept_20261126_a_shaft`, `tasowheel_precision_shafts` | 200 | 1459 | `arn1::iad1::w6dbz-1796037116658-db54c87a0333` |
| Spur gear, generic Steel | Zero offerings | Zero offerings | 200 | 1110 | `arn1::iad1::h65l8-1796037118120-86e77c4c1327` |
| Invalid request with unsupported lenient policy | `invalid_service_discovery_request` | `invalid_service_discovery_request` | 400 | 168 | `arn1::iad1::frwqv-1796037119229-d8bf1224fd1b` |

The six valid searches returned contract 1.0, the expected strict results and no fallback warnings. The invalid request returned a canonical validation error. All seven requests ran on the candidate after the two previously verified isolated restarts. The valid searches traversed the same named hostname and healthy containers.

The named connector's routed requests increased from 4 to 28 across that matrix, with four active edge connections before and after. Retained Vercel runtime logs confirmed six HTTP 200 search responses and the expected HTTP 400 in the resumed window, with no connection, authentication, timeout or server errors. The exact Task 15 source uses the fail-closed PostgreSQL and Fuseki comparison before and after authoritative discovery. The independently verified revision remained identical across the database and Fuseki. [Runtime and connector evidence](./assets/16f-r3-permanent-cloudflare-docker/r3-final-runtime.json)

## 8. Integrity, preserved Production and handoff

The final read-only comparison matched the earlier R3 snapshot of three active providers, five active offerings, 94 outbox events and zero unsettled events. Provider, offering, certification and event fingerprints remained identical. The validation graph still held 837 triples and the industrial graph 731, with both SHA-256 fingerprints unchanged. The Windows Quick Tunnel and route-filter processes remained running. The named Docker connector and filter preserved the same instance IDs and start times from the earlier isolated restart checks and were both healthy. [Final integrity and alias evidence](./assets/16f-r3-permanent-cloudflare-docker/named-resume-integrity.json)

Both `maasai-mdc-v1.vercel.app` and `maasai-mdc-v1-mdc19.vercel.app` remain on `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k`. The Quick Tunnel path remains available for R2. The resumed work preserved Preview, project-wide Vercel settings, application and frontend source, `main`, database rows and RDF.

**Candidate acceptance checkpoint.** R3 was unaliased at this stage. Section 11 records the later approved promotion.

## 9. Follow-up Docker recovery

Docker recorded a coordinated stop at 13:25 EET, followed by Docker workload starts at 13:27. The validation Fuseki received SIGTERM and exited 143 with no OOM indication. The named connector received SIGTERM and exited cleanly. The event sequence is consistent with a Docker engine shutdown and startup. It does not identify what initiated the shutdown or why the connector, already on `unless-stopped`, stayed exited. Fuseki's previous restart policy was `no`, so Docker did not bring it back automatically. The route filter had restarted and was unhealthy while Fuseki was down.

The existing Fuseki container was updated in place to `unless-stopped`, then Fuseki and the named connector were started. The filter recovered without a restart. All three validation containers are running with `unless-stopped`. The connector and filter are healthy, and Fuseki serves the original persistent volume on `127.0.0.1:3031`. The existing Windows R2 processes remained running.

Permanent HTTPS SPARQL returned 200 with 837 triples and revision `7c79b16dba232163baa27d0c6553c298572f9475aa4c508ad6d4ded80e4348d4`. Read-only Neon counts, watermark and fingerprints matched the accepted baseline. Graph Store HEAD returned 401 Basic anonymously and 200 with the retained credential. Both the live R2 alias and the protected R3 candidate returned HTTP 200 and only `tasowheel_precision_gears` for exact Module 4.

Removed `pedantic_banzai` and `unruffled_kapitsa`, both exited Cloudflare CLI probes with no mounts. The active connector shares their image. Image cleanup was deferred to preserve active dependencies and potentially useful verification images. All volumes were preserved. [Recovery timeline, checks and cleanup inventory](./assets/16f-r3-permanent-cloudflare-docker/container-recovery.json)

**Recovery checkpoint.** Both stable aliases still pointed to R2 at this stage, and R3 was unaliased. This recovery did not restart Docker Desktop or rebuild or redeploy either backend.

## 10. Final promotion preflight

**PREFLIGHT PASSED.** The approved production candidate `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it` was Ready and unaliased. The existing acceptance matched the Task 15 artifact and permanent Fuseki endpoint pair. At the focused preflight, both `maasai-mdc-v1.vercel.app` and `maasai-mdc-v1-mdc19.vercel.app` still resolved to Ready R2 deployment `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k`.

All three validation containers were running with `unless-stopped`. The connector and route filter were healthy. The original validation volume and industrial container were present, and both Windows R2 fallback processes were running. Permanent HTTPS SPARQL returned 200 with 837 triples and the expected catalogue revision. The read-only Neon watermark and validation and industrial fingerprints matched the accepted baseline. Graph Store HEAD returned 401 Basic anonymously and 200 with the retained credential.

| Preflight request | Expected | Actual | Time, ms | Vercel request ID |
| --- | --- | --- | ---: | --- |
| Live R2 primary exact Module 4 | Tasowheel only | 200, `tasowheel_precision_gears` | 3584 | `arn1::iad1::8fh28-1796039974669-cda808e94e12` |
| Protected R3 candidate exact Module 4 | Tasowheel only | 200, `tasowheel_precision_gears` | 3573 | `arn1::iad1::99b67-1796039974660-639c93fb2f66` |

The remaining cutover gate is the operator's catalogue write pause. The session performed only read-only checks and requested the pause before any alias mutation. The operator subsequently confirmed the write pause. Section 11 records the promotion and post-cutover checks. Full Docker Desktop restart recovery remains unverified. The trigger for the earlier stop and the reason the connector stayed stopped remain unknown. Image cleanup remains deferred. [Sanitized focused preflight](./assets/16f-r3-permanent-cloudflare-docker/final-promotion-preflight.json)

## 11. Final Production promotion and verification

**R3 PRODUCTION PROMOTED AND VERIFIED · 30 November 2026.** The operator confirmed the catalogue write pause before the cutover. Vercel CLI 48.9.2 promoted the existing `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it` deployment between 14:09:38 and 14:09:45 EET. The Task 15 package, permanent Fuseki binding and access settings remained the same. The operation used the accepted deployment ID without rebuilding it.

| Stable alias | Before cutover | After cutover |
| --- | --- | --- |
| `maasai-mdc-v1.vercel.app` | `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k` | `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it`, Ready |
| `maasai-mdc-v1-mdc19.vercel.app` | `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k` | `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it`, Ready |

The primary alias served the accepted Task 15 contract anonymously. The secondary alias retained its Vercel protection and passed authorized checks. Neither client supplied an MDC bearer or actor credential. [Cutover and request evidence](./assets/16f-r3-permanent-cloudflare-docker/final-production-promotion.json)

| Target | Check | Expected | Actual | Time, ms | Vercel request ID |
| --- | --- | --- | --- | ---: | --- |
| Primary, anonymous | Health | 200, contract 1.0 | 200, contract 1.0 | 1977 | `arn1::iad1::l5245-1796040634570-5b5fc3b6ed95` |
| Primary, anonymous | Catalogue filters | 200, exact six Task 15 choices | 200, six expected choices | 241 | `arn1::iad1::hc4w4-1796040636458-f4efc0041b71` |
| Primary, anonymous | Exact Module 4 | 200, Tasowheel only | 200, `tasowheel_precision_gears` | 2791 | `arn1::iad1::s4v5s-1796040636645-6d8945a10f51` |
| Primary, anonymous | Exact Module 1 | 200, Precipart and Tasowheel | 200, `precipart_precision_gears`, `tasowheel_precision_gears` | 1475 | `arn1::iad1::x98td-1796040639433-c2458dced930` |
| Primary, anonymous | Exact Module 12 | 200, zero offerings | 200, zero offerings | 1517 | `arn1::iad1::pkxsx-1796040640918-42f95317c265` |
| Secondary, anonymous | Anonymous protection | Vercel protection response | 401, Vercel protection | 152 | `arn1::4klwg-1796040634595-21aa740f275e` |
| Secondary, Vercel-authorized | Health | 200, contract 1.0 | 200, contract 1.0 | 1913 | `arn1::iad1::vmh8j-1796040634691-02b95a052854` |
| Secondary, Vercel-authorized | Catalogue filters | 200, exact six Task 15 choices | 200, six expected choices | 170 | `arn1::iad1::4klwg-1796040636559-8cbdc728ddae` |
| Secondary, Vercel-authorized | Exact Module 4 | 200, Tasowheel only | 200, `tasowheel_precision_gears` | 2637 | `arn1::iad1::4klwg-1796040636730-21dae968fe3e` |

All four discovery searches used the permanent tunnel. The named connector counter advanced from 14 to 30 during the focused window, with four active edge connections before and after. Vercel runtime logs recorded HTTP 200 for all four searches and no unexpected connection, authentication, timeout or server errors. The successful searches carried no fallback warning. Task 15's existing authoritative revision guard remained active.

Pre- and post-cutover PostgreSQL provider, offering, certification and outbox fingerprints matched. The validation graph retained 837 triples and the industrial graph retained 731, with their fingerprints unchanged. The authoritative revision was `7c79b16dba232163baa27d0c6553c298572f9475aa4c508ad6d4ded80e4348d4`. The operator was advised that the catalogue write pause could end after verification.

R2 `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k` remains Ready as the fallback. Its Quick Tunnel and Windows route filter processes remained running. The R2 Module 4 preflight passed, and rollback was not needed. Full Docker Desktop restart or reboot recovery remains unverified. The trigger for the earlier coordinated shutdown and the reason the connector stayed stopped remain unknown. Image cleanup remains deferred.

The cutover changed only the two approved Production alias mappings. The application source, project-wide configuration, Preview, catalogue data and `main` were preserved. The live backend retains the accepted Task 15 strict matching behavior.
