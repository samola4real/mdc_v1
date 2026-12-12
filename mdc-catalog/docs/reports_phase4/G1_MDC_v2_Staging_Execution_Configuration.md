# G1 — Protected synthetic staging execution configuration

**Approved for execution once institutional Hobby eligibility is established.** This configuration applies the owner-approved Production-classified exception recorded in the [G1 report](G1_MDC_v2_Protected_Backend_Staging_Report.md#approved-staging-exception-and-offline-execution-preparation). The $0 additional spend cap and 14-day window apply. Keep the existing operational project, deployments, aliases, data and settings outside this work.

## Target and protection before upload

Create one empty, unlinked `mdc19/maasai-mdc-g1-staging` project in team `team_I4nYKNWyc91uzbkoYpRIWk08`. Require `ssoProtection.deploymentType=all` and `oidcTokenConfig.enabled=false` on the new project ID. Read back the effective settings before uploading any source or environment inputs. Verify no existing deployments, Git link, inherited or integration-supplied operational bindings, automation bypass secret, custom domain, authenticated-share link, trusted-source grant or access exception. Confirm the new project's Production environment scope as the first build uses that scope. Stop on any discrepancy.

Submit one protected first deployment of `d288f70330d25473f9648b61f62d2cbe182eb81b` (tree `90515e7d8beee8617a06a7286aff4c30e8a1ae9f`). Use a clean archive rooted at `mdc-catalog` and verify it excludes local dotenv, build and link state. The accepted source selects Python 3.12 and WSGI entry point `backend.config.wsgi:application`; compare the hosted patch version and dependency resolution with the accepted manifest. Leave `VERCEL_ENV=production` platform-assigned. Only automatically generated, protected Vercel hostnames are in scope. [Deployment protection](https://vercel.com/docs/deployment-protection#all-deployments) · [First-deployment settings](https://vercel.com/docs/deployments/environments#first-deployment)

## Exact environment inputs

Pass common inputs to both stages and append the stage-only list. An explicit `KEY=` represents an empty value. A bare key represents an input read by the CLI from the controlled launch process environment. Pass the CLI argument records as individual strings.

**Common to build and runtime**

```dotenv
DJANGO_SETTINGS_MODULE=config.settings_production
DJANGO_ALLOWED_HOSTS=.vercel.app
DJANGO_DEBUG=false
DJANGO_SESSION_COOKIE_SECURE=true
DJANGO_CSRF_COOKIE_SECURE=true
DJANGO_SECURE_SSL_REDIRECT=true
DJANGO_SECURE_HSTS_SECONDS=31536000
DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS=true
DJANGO_SECURE_HSTS_PRELOAD=true
CORS_ALLOWED_ORIGINS=
CSRF_TRUSTED_ORIGINS=
MDC_API_V2_ENABLED=false
MDC_PROVIDER_PUBLICATION_ENABLED=false
MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED=false
MDC_DEMO_API_ENABLED=false
MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=true
MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=true
MDC_PROVIDER_CONCURRENCY_REQUIRED=true
MDC_CATALOG_SYNC_PROCESSING_LEASE_SECONDS=900
FUSEKI_BASE_URL=http://127.0.0.1:1
FUSEKI_DATASET=mdc_g1
FUSEKI_QUERY_ENDPOINT=http://127.0.0.1:1/mdc_g1/sparql
FUSEKI_UPDATE_ENDPOINT=http://127.0.0.1:1/mdc_g1/update
SERVICE_DISCOVERY_FUSEKI_USERNAME=
SERVICE_DISCOVERY_FUSEKI_PASSWORD=
```

**Build only**

```dotenv
DATABASE_URL=postgresql://g1_build_no_access@127.0.0.1:1/mdc_g1_staging?connect_timeout=2
DJANGO_SECRET_KEY=g1-build-placeholder-public
MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN=
MDC_PROVIDER_VALIDATION_ENABLED=false
MDC_CATALOG_SYNC_ENABLED=false
MDC_CATALOG_AUTO_SYNC_ENABLED=false
MDC_AUTHORITATIVE_PREVIEW_PROOF=false
SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=http://127.0.0.1:1/mdc_g1/sparql
SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=http://127.0.0.1:1/mdc_g1/data?default
FUSEKI_TIMEOUT_SECONDS=2
FUSEKI_SYNC_TIMEOUT_SECONDS=2
```

The build-time PostgreSQL and Fuseki inputs point to a local sink. The Django value is a public build-only placeholder. Validation and synchronization are off at build time.

**Runtime only**

```text
DATABASE_URL
DJANGO_SECRET_KEY
MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN
MDC_PROVIDER_VALIDATION_ENABLED=true
MDC_CATALOG_SYNC_ENABLED=true
MDC_CATALOG_AUTO_SYNC_ENABLED=true
MDC_AUTHORITATIVE_PREVIEW_PROOF=false
SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=https://fuseki-g1.maasai-mdc.com/mdc_g1/sparql
SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=https://fuseki-g1.maasai-mdc.com/mdc_g1/data?default
FUSEKI_TIMEOUT_SECONDS=10
FUSEKI_SYNC_TIMEOUT_SECONDS=10
```

Supply the three bare keys through the operator's approved secret entry flow in the launching process. `DATABASE_URL` is the generated TLS DSN to the new Neon Free project `mdc-g1-staging`, branch `main`, database `mdc_g1_staging` and SELECT-only `mdc_g1_runtime` role. `DJANGO_SECRET_KEY` and `MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN` must be fresh staging-only values. Keep setup credentials, Graph Store writer credentials, tunnel credentials and operational secrets out of the deployment. The Graph Store URL satisfies the application's same-dataset check. The gateway rejects access to the Graph Store. The two sync flags select the canonical v1 read path. Publication is disabled and independent PostgreSQL and Fuseki barriers prohibit runtime writes.

Pin `VERCEL_ORG_ID` and `VERCEL_PROJECT_ID` in the launching process to the team and newly verified project ID. The approved command shape is `vercel.cmd deploy --scope mdc19 --target=production`, with `--build-env` before each common/build argument and `--env` before each common/runtime argument. Use the clean candidate upload directory. Supply secrets by bare key, keep debug and secret-bearing shell transcripts off, and clear the launch environment afterward. Use no environment pull, implicit project linking, manual alias operation or trial upload.

## Isolated setup and acceptance evidence

1. After hosting eligibility is established, verify the identities of the approved resources before setup writes. Use the dedicated Neon project and the [approved Docker and Cloudflare resource names](G1_MDC_v2_Low_Cost_Staging_Preflight_Addendum.md). Confirm an empty task database and dataset. Apply the accepted migrations and exclusive offline bootstrap using only [these two fixture files](G1_staging_inputs/providers), then close bootstrap. Rebuild the isolated default graph using the accepted management command and setup writer, verify the projection and revision, retire setup access and prove the SELECT-only runtime role.
2. Serve `mdc_g1` through the dedicated public synthetic query endpoint only. Use [the exact allowlist](G1_staging_inputs/query_allowlist.json), fixed query-only upstream, and the approved 64 KiB request cap, 1 MiB response cap, two concurrent upstream requests, four-second deadline and 30 requests per minute with a bounded burst. Prove rejected paths, methods, non-allowlisted queries, Graph Store, administration, other datasets and overload. Verify the isolated graph marker and independently observed revision through the authorized setup-side read path. Gateway evidence records only timestamps, allowlist IDs, status and sanitized revision evidence.
3. Before upload, record the effective protection, names-only environment inventory and data barriers. After the one authorized upload, inventory every Vercel-generated hostname and any automatic alias. Verify anonymous denial and signed-in access on each, actual artifact and flags, isolated target pairing and the report's focused v1, v2-off and lifecycle-denial matrix. Match the database and graph revisions before and after the [synthetic strict Module 4 search](G1_staging_inputs/module_4_request.json), correlate the gateway revision/candidate/evidence/revision sequence and verify the sole eligible offering `example_spur_gear_manufacturing`. This replaces the Preview-only proof log. Record any unmet gate as pending or blocked.
