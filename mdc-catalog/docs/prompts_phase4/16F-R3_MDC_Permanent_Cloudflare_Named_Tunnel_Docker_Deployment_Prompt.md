# Task 16F-R3 — Promote verified R2 and establish permanent Docker-based Cloudflare Tunnel

Repository: **samola4real/mdc_v1**  
Branch: **phase4/task16f-r3-permanent-cloudflare-docker**  
Base: R2 branch head **ad5cfdad483e05749e03f0cebaafcf9a6092e502**

The operator has approved the four-step plan below, including promotion of the already-verified R2 candidate to the two stable Production aliases. Execute in order. **Production only: do not access, test, configure or deploy Preview.**

## 1. Promote the verified R2 candidate now

Candidate: **dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k**  
Candidate URL: **https://maasai-mdc-v1-89834mjzl-mdc19.vercel.app**  
Current/retained deployment: **dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF**  
Aliases:
- **maasai-mdc-v1.vercel.app**
- **maasai-mdc-v1-mdc19.vercel.app**

Before changing aliases, verify that the candidate is still Ready, its R2 report/evidence remains intact, both aliases still point to the retained deployment, and the current Quick Tunnel is alive. Run a small fresh candidate smoke test (health, filters, and the accepted Module 4 discovery case). Do not repeat the full 19-case R2 matrix unless a result or deployment identity has changed.

Use the established authenticated Vercel CLI/API procedure to assign **both** aliases to the existing R2 candidate; do not rebuild it. Verify both alias mappings and test health, filters and Module 4 discovery through each stable alias. Record exact deployment IDs, HTTP results and request IDs. If preconditions fail, do not move aliases. If promotion partially succeeds, restore a consistent mapping and report exactly what happened. Do not silently claim success.

The operator has approved this R2 alias promotion. This approval does **not** authorize changes to project-wide Vercel variables, protection, domains other than the two named aliases, application code, or main.

## 2. Establish the permanent Cloudflare Tunnel in Docker Desktop

Keep the current Windows Quick Tunnel, Windows route-filter process, and R2 service working until the new named tunnel and replacement candidate have passed acceptance. Do not interrupt the working path during migration.

Read the Task 12 and R2 reports and inspect the actual existing local implementation before changing anything:
- **mdc-catalog/docs/reports_phase4/12_MDC_Stage2_Fuseki_Integration_Readiness_Report.md**
- **mdc-catalog/docs/reports_phase4/16F-R2_MDC_Production_Fuseki_Endpoint_Rebinding_and_Service_Discovery_Recovery_Report.md**
- Existing filter: **%LOCALAPPDATA%\\MaaSAI\\mdc-stage2-fuseki\\validation-routes.cjs**
- Existing validation Fuseki container: **mdc-fuseki-validation**
- Existing persistent volume: **mdc_stage2_fuseki_validation_data**

Create a remotely managed **named Cloudflare Tunnel** using an already Cloudflare-managed DNS zone and a stable hostname such as **mdc-fuseki-validation.<existing-zone>**. First check whether an appropriate zone and authorized Cloudflare account access already exist. Do not buy a domain, change nameservers, guess a domain, or expose tokens. If a managed zone or tunnel token is unavailable, finish safe local preparation and stop with one precise operator action required; do not block the already-authorized R2 promotion.

### Docker design and safety requirements

- Run **cloudflared** as a Docker Desktop container using the official Cloudflare image and the named-tunnel token.
- Containerize the **existing** Node.js restricted route-filter logic, preserving its allowlist and security semantics. Do not redesign or broaden it. The current filter is a Windows process, not currently a container.
- Use a dedicated Docker bridge network. Attach the existing **mdc-fuseki-validation** container to that network without recreating it, changing its image, changing its persistent volume, or changing its existing loopback-only host port binding. The filter should reach Fuseki through Docker DNS (for example, **http://mdc-fuseki-validation:3030**).
- Configure the filter to listen on the container interface and let **cloudflared** reach it by Docker service name. Do not publish the filter or cloudflared origin ports to the host or internet.
- Preserve the current route behavior: allow only the validation dataset's form-encoded read-only SPARQL POST and default-graph Graph Store GET/HEAD plus the existing authenticated Turtle PUT required by catalogue synchronization. Preserve Basic-auth challenge/credential forwarding. Keep root/UI/admin, dataset administration, SPARQL update, named-graph, industrial dataset and other unapproved routes blocked.
- Keep Graph Store credentials and the Cloudflare tunnel token outside Git and outside the image. Use Docker secrets or secured local secret files with restrictive Windows ACLs. Never print secrets or put them in command logs, Compose files, reports or commits.
- Use **restart: unless-stopped** for the new route-filter and cloudflared services. Add useful health/readiness checks and document the Docker Desktop start-on-login requirement.
- Do not recreate or replace the existing Fuseki container/volume. Do not stop the existing Windows filter or Quick Tunnel until the new path is proven and the R3 candidate has passed.
- Keep the old Quick Tunnel available as a rollback path for R2 during the migration.

If the current filter cannot safely be containerized without changing its security semantics, stop and explain the exact issue instead of replacing it with a weaker proxy.

## 3. Deploy a replacement Production candidate using the stable hostname

Use the **same exact Task 15 backend artifact** already verified by R2:
- Source commit: **c6980293c5de9fd1e9d7449d664be8fa847d3a2e**
- ZIP SHA-256: **354f6af20dcbdd89a26a2e582e9e75343f6154aac26ddd58e76d3bd78572f210**

Do not use a newer feature branch or modify backend/frontend code. Preserve the effective Task 15 runtime profile, database, lifecycle/authentication settings, synchronization flags, timeouts, Vercel protection and all secrets.

Change only the two deployment-scoped endpoint values to the stable named-tunnel hostname:
- **SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=https://<stable-hostname>/mdc_validation/sparql**
- **SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=https://<stable-hostname>/mdc_validation/data?default**

Do not modify project-wide or Preview variables. Stage a new Production-target candidate without automatic alias assignment (use the verified Task 15/R2 --prod --skip-domain procedure). Verify package identity and effective runtime configuration. Do not move the stable aliases to this R3 candidate yet; R2 remains the live deployment and rollback point pending independent R3 review.

## 4. Final R3 acceptance

Verify the new Docker path and R3 candidate:

1. Docker Desktop shows the named-tunnel and route-filter containers healthy, with **unless-stopped** restart policies. The original Fuseki container and volume are unchanged.
2. The stable hostname resolves and the named tunnel has active edge connections.
3. Direct Fuseki, the Docker route filter and the public named hostname return the same validation graph count (currently 837) and identical catalogue revision.
4. Graph Store anonymous HEAD returns 401; authenticated HEAD returns 200. Do not overwrite the live catalogue merely to test PUT. Verify the existing PUT path and authentication configuration without a business-data/RDF mutation.
5. The restricted-route security matrix remains intact: root/admin/UI, dataset administration, update, named graph and both industrial datasets are denied.
6. Deploy and test the R3 candidate: health, filters, exact provider/offering reads, and all six accepted strict discovery cases from the R2 matrix:
   - Spur gear Module 1: Precipart + Tasowheel
   - Spur gear Module 4: Tasowheel
   - Spur gear Module 12: no offerings
   - Roller: Demo Metal Works
   - Plain shaft: Demo Metal Works + Tasowheel
   - Generic Steel: zero offerings under the accepted Task 15 strict behavior
7. Prove authoritative PostgreSQL/Fuseki revision agreement and inspect candidate runtime logs for connection, authentication or timeout errors.
8. Compare before/after provider, offering, certification, outbox, validation RDF and industrial RDF fingerprints. No business data or graph mutations are allowed.
9. Restart the cloudflared and route-filter containers one at a time and verify the same named hostname reconnects and discovery works. Do not restart the entire Docker Desktop engine without the operator's explicit confirmation; if not performed, clearly mark full Desktop-restart verification as pending. Never stop the R2 Quick Tunnel during these tests.

If no Cloudflare-managed domain or token is available, do not invent one or ask for secrets in chat. Report the exact Cloudflare Dashboard action the operator must perform and the secure local file path where the token should be placed, then resume when it is available.

## 5. Git, report and stop conditions

Do not modify **main**, merge branches, touch frontend code, change project-wide Vercel settings, access Preview, or alter the industrial dataset. Preserve all existing local edits, ignored files, Docker volumes and deployments.

Write a clear human-readable report to:

**mdc-catalog/docs/reports_phase4/16F-R3_MDC_Permanent_Cloudflare_Named_Tunnel_Docker_Deployment_Report.md**

Store sanitized evidence under:

**mdc-catalog/docs/reports_phase4/assets/16f-r3-permanent-cloudflare-docker/**

The report must document the R2 alias promotion, before/after alias targets, Docker architecture, tunnel hostname, secret handling (redacted), route-filter security tests, restart behavior, R3 deployment identity, all acceptance results, data fingerprints, failures and remaining operator actions. Include screenshots where useful. Never commit tokens, credentials, private environment files or unredacted logs.

Commit and push the report and evidence to this task branch. Keep this prompt at:

**mdc-catalog/docs/prompts_phase4/16F-R3_MDC_Permanent_Cloudflare_Named_Tunnel_Docker_Deployment_Prompt.md**

**Final handoff:** R2 should be promoted to both stable aliases as authorized. The R3 candidate must stop at **READY FOR ALIAS-PROMOTION REVIEW** after passing acceptance; do not move aliases to R3 without the operator's separate approval. If a prerequisite is missing, report the exact blocker and preserve the working R2/Quick Tunnel path.