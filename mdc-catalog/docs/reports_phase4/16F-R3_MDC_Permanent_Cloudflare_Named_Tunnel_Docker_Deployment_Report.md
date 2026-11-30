# Task 16F-R3 · R2 Production promotion and permanent tunnel preparation

**PARTIALLY COMPLETE · 30 November 2026.** R2 is live on both stable Production aliases. Health, catalogue filters and authoritative Module 4 discovery passed after promotion. The private Docker route filter is healthy and recovered after an isolated restart. A verified Cloudflare-managed hostname and its named-tunnel token are required to start the Docker connector and stage the R3 Production candidate.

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
    H[Managed hostname pending] -.-> C[Docker cloudflared pending]
    C -.-> D[Private Docker route filter]
    D --> F
```

The Docker copy of the approved Task 12 filter changes only its network bindings and the corresponding startup log. It listens on port 3032 inside its container and reaches `mdc-fuseki-validation:3030` through Docker DNS. The allowlist, content-type checks, authentication forwarding and upstream timeout are unchanged. The existing Windows process and Cloudflare Quick Tunnel stayed running. [Docker files](./assets/16f-r3-permanent-cloudflare-docker/docker/) · [Task 12 route filter](12_MDC_Stage2_Fuseki_Integration_Readiness_Report.md) · [Docker bridge documentation](https://docs.docker.com/compose/how-tos/networking)

| Component | Actual state |
| --- | --- |
| Dedicated bridge | `mdc-stage2-validation-tunnel`, with the validation Fuseki and Docker route filter attached. |
| Validation Fuseki | Original container `0c0377423cb1`, original image, original start time and volume `mdc_stage2_fuseki_validation_data`. Existing host binding `127.0.0.1:3031:3030` preserved. The new bridge was added alongside its original network. |
| Docker filter | `mdc-fuseki-validation-route-filter`, healthy, `unless-stopped`, read-only filesystem and zero published host ports. Runs as a non-root Node user. |
| Docker connector | Compose definition validated. It pins the cached official `cloudflare/cloudflared` 2026.8.3 image, uses `--token-file`, waits for the healthy filter and checks edge readiness via loopback. Restart policy `unless-stopped`, zero published ports. Awaiting a named-tunnel token. |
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

## 4. Cloudflare prerequisite and resumption

The session had no Cloudflare account credential, authorized zone inventory or named-tunnel token. The Quick Tunnel identity does not establish ownership of a Cloudflare-managed DNS zone. The staged Docker connector is ready for that account handoff. The stable hostname, named DNS record and named edge connections are pending. [Cloudflare account and token preflight](./assets/16f-r3-permanent-cloudflare-docker/named-tunnel-gate.json)

**Operator action.** In the authorized Cloudflare Dashboard, create a remotely managed tunnel named `mdc-fuseki-validation` under **Networking → Tunnels**. In the tunnel's **Routes** tab, add a **Published application** route on an existing managed zone, with a hostname such as `mdc-fuseki-validation.<managed-zone>` and service URL `http://route-filter:3032`. Save only the connector token as a single line in `C:\Users\Elahi\AppData\Local\MaaSAI\mdc-stage2-fuseki\named-tunnel\tunnel-token.txt`, then share the hostname. The local folder was created with inheritance disabled and access restricted to the Windows owner and SYSTEM. [Cloudflare tunnel setup](https://developers.cloudflare.com/tunnel/get-started/) · [Published route setup](https://developers.cloudflare.com/cloudflare-one/networks/routes/add-routes/) · [Token retrieval](https://developers.cloudflare.com/tunnel/reference/tunnel-tokens/)

The connector Compose overlay mounts that file under `/run/secrets`. Graph Store credentials stay with the existing validation Fuseki and the already secured runtime configuration. The working Windows Quick Tunnel remains the R2 rollback path for the eventual named-tunnel candidate.

From the Docker assets directory, the connector start command after the prerequisite is available is:

```powershell
docker compose -f compose.yaml -f compose.named-tunnel.yaml up -d --wait cloudflared
```

Enable **Start Docker Desktop when you sign in to your computer** under **Settings → General** for the intended workstation recovery behavior. The existing Fuseki container's restart policy is `no` and was preserved. Start that container with `docker start mdc-fuseki-validation` after an engine restart if needed. The new filter and connector definitions use `unless-stopped`. Full Docker Desktop restart verification remains pending. [Docker Desktop settings](https://docs.docker.com/desktop/settings-and-maintenance/settings/)

## 5. Production handoff and open verification

R2 is operational on both stable aliases and remains the Production target. It uses the accepted Task 15 source `c6980293c5de9fd1e9d7449d664be8fa847d3a2e` and ZIP SHA-256 `354f6af20dcbdd89a26a2e582e9e75343f6154aac26ddd58e76d3bd78572f210`.

Named tunnel DNS resolution, edge registration, public route security, authenticated HEAD through the managed hostname, and separate named connector and filter restart checks are pending. The replacement R3 Production deployment has no ID because staging requires the verified named hostname. Once that path passes, stage the exact same Task 15 package with only the two Fuseki endpoint values rebound and automatic alias assignment disabled. R3 remains subject to its full candidate acceptance and independent approval.

No Preview was accessed. No project-wide Vercel profile, application code, frontend, `main`, database row or RDF graph was changed. The only Vercel mutation was the approved R2 promotion. The new Docker assets and sanitized evidence are scoped to this task branch.
