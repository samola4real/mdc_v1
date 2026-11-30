# Task 16F-R2 — Production-only Fuseki endpoint rebinding and service-discovery recovery

## 0. Operator authorization, task boundary and branch

The operator explicitly approved Task 16F-R2. Execute this focused Production recovery task. The objective is to restore the existing MDC Production service-discovery path by deploying the already accepted Task 15 backend artifact with the currently verified replacement Cloudflare validation endpoints.

Repository: **samola4real/mdc_v1**

Task branch: **phase4/task16f-r2-production-endpoint-rebinding**

Branch base: **phase4/task16f-cloudflare-vercel-recovery**, starting at **99462ffb92ec90848cf1e807ac95720af7c4c813**. Verify and record the actual branch and main heads before work.

### Hard boundaries

1. **Production only. Do not inspect, call, test, configure, modify, deploy, or otherwise work on any Preview deployment, Preview URL, or Preview environment.** Prior reports may be read as historical source material, but Preview is not a target or fallback for this task.
2. This task is an infrastructure/configuration recovery, not a feature-development task. Do not change matcher behavior, API contracts, ontology, RDF generation, frontend, Keycloak, lifecycle logic, or dependencies.
3. Do not modify **main**, merge branches, or rewrite existing task branches.
4. Do not modify PostgreSQL business records, provider/offering data, certification data, RDF triples, or the separate industrial dataset. Do not perform publication, PATCH, DELETE, migration, seed, rebuild, or synchronization writes.
5. Do not change project-wide Vercel environment variables, project protection, domain settings, or unrelated settings. Use deployment-scoped configuration for the candidate, following the verified Task 15 release procedure.
6. Do not move, promote, assign, or roll back either stable Production alias in this task. The operator has authorized candidate preparation and verification, **not the final alias cutover**. Stop for independent review and explicit alias-promotion approval after the candidate passes.
7. Never print, commit, copy into reports, or expose database URLs/passwords, Graph Store credentials, Vercel tokens, tunnel credentials, or other secrets. Do not ask the operator to paste secrets into chat. Use the existing secured local configuration and authorized CLI session.
8. Preserve the permanent checkout, local edits, stashes, ignored configuration, existing dependencies, running local services, Docker volumes, and all existing deployments. Do not terminate or restart a working service without a demonstrated need.

Do not pause for routine implementation choices. Complete safe work and report only concrete blockers.

## 1. Read and verify the authoritative release/recovery sources

Read these exact sources before acting:

- **mdc-catalog/docs/reports_phase4/15_MDC_Vercel_Production_Release_and_Marketplace_API_Access_Report.md**
- **mdc-catalog/docs/prompts_phase4/15_MDC_Vercel_Production_Release_and_Marketplace_API_Access_Prompt.md**
- **mdc-catalog/docs/reports_phase4/12_MDC_Stage2_Fuseki_Integration_Readiness_Report.md**
- **mdc-catalog/docs/reports_phase4/13_MDC_Stage2_Automatic_Semantic_Synchronization_Report.md**
- **mdc-catalog/docs/reports_phase4/16F_MDC_Cloudflare_Tunnel_and_Vercel_Recovery_Report.md**
- **mdc-catalog/docs/reports_phase4/16F-R1B_MDC_Protected_Preview_Lifecycle_Auth_Correction_Report.md** (historical evidence only; do not access or test the Preview it describes)
- **mdc-catalog/docs/reports_phase4/16F_MDC_Final_Production_Release_Report.md** (historical Stage A decision and source comparison only)

Also inspect the exact Task 15 deployment procedure and source configuration. Do not infer effective deployment settings from project-level variables or from Vercel deployment metadata alone.

### Accepted Production baseline

The recovery report records:

- Vercel project: **mdc19/maasai-mdc-v1**
- Project ID: **prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j**
- Team: **mdc19**
- Team ID: **team_I4nYKNWyc91uzbkoYpRIWk08**
- Stable Production URL: **https://maasai-mdc-v1.vercel.app**
- Second stable alias: **https://maasai-mdc-v1-mdc19.vercel.app**
- Retained Task 15 Production deployment: **dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF**
- Accepted Task 15 source commit: **c6980293c5de9fd1e9d7449d664be8fa847d3a2e**
- Accepted Task 15 archive SHA-256: **354f6af20dcbdd89a26a2e582e9e75343f6154aac26ddd58e76d3bd78572f210**
- Previous expired Quick Tunnel hostname: **bite-rico-scanned-refine.trycloudflare.com**

At preflight, independently verify that both stable aliases still resolve to the retained Task 15 deployment and record the exact result. If either alias or deployment differs, stop before staging and report the discrepancy. Do not repair aliases in this task.

### Exact backend artifact

Use the accepted Task 15 backend artifact only:

- Source commit: **c6980293c5de9fd1e9d7449d664be8fa847d3a2e**
- Archive SHA-256: **354f6af20dcbdd89a26a2e582e9e75343f6154aac26ddd58e76d3bd78572f210**

Locate and verify the previously accepted archive and its contents. If the archive is unavailable, reconstruct only from the exact accepted source commit using the documented Task 15 packaging procedure, then prove the package identity against the accepted SHA-256. Do not silently substitute a newer source tree, Stage A package, local uncommitted code, or the full Task 16F implementation. In particular, do not use source commit **ff025fd7b0b9d411cabd7a08f78362767562f6ee** for this infrastructure-only recovery; the newer feature release is a separate decision.

The candidate must preserve Task 15 behavior: contract 1.0, existing unversioned API routes, strict matching as the default, no lenient-mode feature added by this task, and the accepted public Marketplace demo profile.

## 2. Current local infrastructure evidence and tunnel identity

The operator has just executed the correct form-encoded SPARQL POST test and provided the following current results:

| Target | Request | Result |
|---|---|---|
| Direct Fuseki **http://127.0.0.1:3031/mdc_validation/sparql** | POST, **application/x-www-form-urlencoded** | HTTP 200, 837 triples |
| Restricted route filter **http://127.0.0.1:3032/mdc_validation/sparql** | Same POST | HTTP 200, 837 triples |
| Replacement Quick Tunnel **https://hypothetical-devoted-letters-even.trycloudflare.com/mdc_validation/sparql** | Same POST | HTTP 200, 837 triples |

The earlier GET requests to the restricted SPARQL route returned 404 because the approved route filter requires form-encoded POST for SPARQL. Do not repeat the incorrect GET test or interpret that expected 404 as a tunnel failure.

**Current operator-supplied Quick Tunnel origin (reverify once at task execution):**

**https://hypothetical-devoted-letters-even.trycloudflare.com**

The active connector command forwards to **http://127.0.0.1:3032**. The current host is temporary. Do not generate another Quick Tunnel or restart **cloudflared** if the current one passes the fresh preflight. If it is unavailable, stop and report the exact failed layer; do not guess another hostname or start a replacement without operator coordination.

Required deployment-scoped endpoint values for the candidate:

- **SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT** = **https://hypothetical-devoted-letters-even.trycloudflare.com/mdc_validation/sparql**
- **SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT** = **https://hypothetical-devoted-letters-even.trycloudflare.com/mdc_validation/data?default**

Both must point to the same **mdc_validation** validation dataset. Do not use the old **bite-rico-scanned-refine.trycloudflare.com** hostname, the industrial dataset, port 3030, or any other graph.

### Fresh preflight: one controlled verification, not trial and error

Before staging, make one fresh preflight against the operator-supplied hostname and local origins:

1. Confirm the existing Fuseki validation container is running with its original persistent volume.
2. Confirm the existing restricted route filter is listening on 127.0.0.1:3032.
3. Confirm the current **cloudflared** process is running and the supplied hostname is still the one emitted by that process / recorded in the current incident URL file. Do not start a second connector.
4. Use the exact accepted POST method and form encoding to query a triple count and the catalogue revision on 3031, 3032 and the HTTPS hostname. Expect 837 default-graph triples and identical revision on all three.
5. Confirm the restricted filter still returns 404 for disallowed root/admin/update/named-graph/industrial routes. This is a security boundary; do not broaden it.
6. Verify the default Graph Store route at **/mdc_validation/data?default**: anonymous HEAD should receive the existing HTTP 401 Basic challenge, and an authenticated HEAD using the already stored validation-only Graph Store credential should receive HTTP 200. Keep credentials inside the secured local process and redact all output.
7. Recheck the read-only Neon validation catalogue and revision using the existing approved configuration. The recovery baseline was 3 active providers, 5 active offerings, zero unsettled events, 94 total events, and revision **7c79b16dba232163baa27d0c6553c298572f9475aa4c508ad6d4ded80e4348d4**. Confirm current row fingerprints and the current revision; do not assume these values remain current without checking.
8. Confirm the separate industrial **mdc** dataset remains 731 triples with its accepted fingerprint. Do not route it through the temporary tunnel or change it.

If the current Quick Tunnel hostname or any local origin fails the preflight, do not stage. Report which exact hop failed and stop. Do not restart healthy services, alter routes, or create another tunnel as an experiment.

## 3. Reconstruct the exact Task 15 Production runtime profile

Use the Task 15 report and prompt to derive the effective profile. Confirm supported setting names in the exact Task 15 source before deploying. Preserve the previously accepted profile, including:

- Production Django settings and **DEBUG=False**
- Existing server secret and correct **DATABASE_URL** for the approved Neon **mdc_validation** database
- **MDC_PROVIDER_PUBLICATION_ENABLED=True**
- **MDC_PROVIDER_VALIDATION_ENABLED=True**
- **MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=False**
- **MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=False**
- **MDC_PROVIDER_CONCURRENCY_REQUIRED=True**
- **MDC_DEMO_API_ENABLED=False**
- **MDC_CATALOG_SYNC_ENABLED=True**
- **MDC_CATALOG_AUTO_SYNC_ENABLED=True**
- The two corrected deployment-scoped HTTPS endpoints specified in Section 2
- Existing validation-only Graph Store username/password, internal server-side only
- Existing 10-second client timeouts and other accepted Task 15 runtime settings
- Existing Vercel deployment protection behavior; no global protection changes

Do not add **MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True**, a lifecycle bearer override, or any setting copied from an unrelated deployment. The accepted Task 15 profile used Vercel protection for protected deployment URLs and did not require the MDC lifecycle bearer or actor headers for its public stable Marketplace API.

The Task 16F recovery report notes that Vercel deployment metadata does not expose the effective stored endpoint override values. Therefore:

- Inspect the accepted Task 15 prompt/report, secured local deployment configuration and release artifacts.
- Identify the exact deployment-scoped configuration mechanism used in Task 15.
- Verify the candidate's effective settings using safe runtime evidence, not merely the existence of project-level variables.
- Preserve all secret values without logging or writing them to Git.
- Do not update project-wide environment variables or Preview variables.

If the approved deployment-scoped configuration cannot be reproduced securely, stop and report the exact missing permission/configuration. Do not improvise with project-wide variables.

## 4. Stage a corrected Production candidate without changing stable aliases

After all preflight gates pass:

1. Stage a new deployment using the exact Task 15 archive and the documented Task 15 Vercel CLI procedure. Use the Production target and skip automatic domain assignment (the accepted procedure used the equivalent of **--prod --skip-domain**; verify the installed CLI's supported syntax).
2. Supply the corrected query and Graph Store endpoint values as deployment-scoped overrides using the exact Task 15 mechanism. Preserve the remaining Task 15 Production profile and all existing secrets.
3. Do not attach either stable Production alias. Do not promote or assign domains.
4. Do not alter project-wide or Preview environment variables, Vercel project settings, access protection, or DNS.
5. Record the new deployment ID, generated URL, target, region, source/package identity, deployment configuration fingerprint with secrets redacted, and build status.
6. Verify the candidate is running the exact accepted Task 15 package, not an accidental local or newer source tree.
7. Use the existing authorized Vercel staging access only if needed to test the generated deployment URL. Do not expose Vercel bypass credentials or cookies, and do not alter protection to make testing easier.

Do not exercise provider registration, PATCH, DELETE, publication, or any other write route. This is a read-only recovery and discovery acceptance task. The runtime may retain the Task 15 publication settings, but no write operation may be invoked.

## 5. Production-candidate acceptance tests

Run the tests against the **new unaliased Production-target candidate only**. Do not run them against Preview. Do not use the stable Production alias for write tests.

### A. Runtime and catalogue reads

- Health returns HTTP 200 and contract version 1.0.
- Catalogue filters return HTTP 200 and the exact Task 15 certification vocabulary.
- Exact provider reads return HTTP 200 with correct identity and strong ETags for the three accepted providers.
- Exact offering reads return HTTP 200 with correct identity, ownership and strong ETags for all five accepted offerings.
- Confirm the accepted identities from the current read-only catalogue; do not hardcode a different catalogue if the current baseline has changed.
- Confirm deprecated demo health remains HTTP 404.

### B. Discovery behavior

Use the canonical request schema and accepted Task 15 fixtures. Verify the exact expected offering IDs from the current frozen read-only catalogue, not from matcher output alone.

Required cases:

1. Precision gears → Gear → Spur gear, exact module 1: Precipart and Tasowheel baseline gear offerings.
2. Same request, exact module 4: Tasowheel gear offering only.
3. Same request, exact module 12: zero eligible offerings.
4. Accepted Roller request: the Demo Metal Works roller/metal offering.
5. Accepted shaft request from the Task 15 fixtures, if represented in the five-offering baseline. Verify the exact expected shaft offering identities and use the canonical request shape found in the accepted source/tests. Do not invent a new capability payload.
6. A generic Steel request must retain the Task 15 strict semantics and expected baseline result.
7. Invalid request shape must return the documented validation error, not a 503.

Every valid discovery request must return HTTP 200 with the expected results. A **503 service_discovery_search_unavailable**, stale revision, fallback warning, or graph mismatch is a failed gate. Do not call a 503 a successful negative search.

### C. Authoritative runtime proof

For every successful discovery request:

- Confirm both semantic synchronization flags are effectively enabled.
- Confirm the runtime's PostgreSQL watermark and Fuseki catalogue revision are checked before and after the authoritative search.
- Confirm the exact current revision is identical across Neon, direct Fuseki, restricted route filter and the HTTPS tunnel.
- Confirm no bundled or stale fallback was used.
- Inspect private Vercel runtime logs for the actual candidate deployment and verify no connection/authentication/timeout errors.
- Keep all credentials and internal request metadata private; commit only sanitized evidence.

### D. No-mutation integrity

Capture before/after read-only fingerprints:

- Provider and offering row fingerprints.
- Certification row fingerprint.
- Outbox/event counts and unsettled event count.
- Validation default graph triple count and sorted-binding fingerprint.
- Separate industrial graph triple count and sorted-binding fingerprint.

Expected: no provider/offering/certification changes, no new publication events, no pending/failed/processing events, validation graph unchanged, industrial graph unchanged. If any unexpected mutation occurs, stop further activity and report it immediately.

## 6. Failure handling and stop conditions

- If the local Fuseki, route filter, Quick Tunnel, Graph Store authentication, database, or revision preflight fails, stop before staging and identify the exact failing hop.
- If Vercel deployment-scoped overrides cannot be applied without changing project-wide settings, stop and report the precise limitation.
- If the candidate is not the exact Task 15 artifact, stop and do not test or promote it.
- If any required API read or discovery request fails, do not move aliases. Capture the request ID, HTTP status, sanitized error code, Vercel request ID and relevant private log correlation.
- Do not repair a failure by changing application code, loosening matching, disabling revision checks, disabling authentication, changing Graph Store access, changing sync flags, or enabling fallback.
- Do not retry a failed request repeatedly without understanding its cause.
- Do not promote, alias, roll back, or alter the stable Production deployment under any circumstance in this task.

## 7. Required report, evidence and Git delivery

Create a comprehensive, human-readable report at:

**mdc-catalog/docs/reports_phase4/16F-R2_MDC_Production_Fuseki_Endpoint_Rebinding_and_Service_Discovery_Recovery_Report.md**

Put sanitized machine-readable evidence and any focused read-only scripts under:

**mdc-catalog/docs/reports_phase4/assets/16f-r2-production-endpoint-rebinding/**

The report must include:

1. A plain-language executive summary stating whether Production recovery candidate is READY FOR ALIAS-PROMOTION REVIEW, PARTIALLY VERIFIED, or BLOCKED.
2. Exact Git branch, starting commit, Task 15 source commit and verified archive SHA-256.
3. Existing stable Production deployment and both alias targets before and after (they must remain unchanged).
4. Local infrastructure preflight: direct Fuseki, route filter, active Quick Tunnel, 837-triple count, revision, Graph Store authentication and restricted-route security checks.
5. The actual current tunnel hostname and a clear warning that it is a temporary Quick Tunnel whose URL stops working when its **cloudflared** process stops and changes on each new Quick Tunnel process. Do not claim a fixed expiry time.
6. Redacted effective candidate configuration, explicitly showing that only the two endpoint URL values differ from the accepted Task 15 profile.
7. Candidate deployment ID, URL, target, region, source/package identity, build and protection status.
8. All health, filter, exact provider/offering read, strict discovery and invalid-request results with expected versus actual identities, HTTP status, response time and Vercel request ID.
9. The authoritative revision proof and private runtime-log correlation.
10. Before/after no-mutation fingerprints for PostgreSQL, outbox, validation graph and industrial graph.
11. Any failure, skipped test, unresolved uncertainty or required operator action.
12. A clear statement that no Preview was accessed, no project-wide settings were changed, no business data or RDF graph was written, no frontend was changed, no **main** merge occurred, and no stable alias was moved.

Commit and push the prompt-linked report and sanitized evidence to this task branch. Keep the prompt at:

**mdc-catalog/docs/prompts_phase4/16F-R2_MDC_Production_Fuseki_Endpoint_Rebinding_and_Service_Discovery_Recovery_Prompt.md**

Do not commit secrets, private environment files, credentials, unredacted logs, or business-data backups. Do not alter existing reports or overwrite prior evidence.

## 8. Final stop and operator handoff

If all candidate gates pass, report **READY FOR ALIAS-PROMOTION REVIEW** and STOP. Provide the exact candidate URL, deployment ID, all acceptance evidence, and the exact two stable aliases that remain unchanged. Wait for the operator's separate explicit approval before any alias promotion.

If a gate fails, report **PARTIALLY VERIFIED** or **BLOCKED**, identify the exact failing layer, and provide the smallest evidence-based next action. Do not ask the operator to repeat already passed local tests.

The task is complete only when the prompt, report and sanitized evidence are pushed to this branch and the operator receives a concise handoff.