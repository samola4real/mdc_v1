# G1 — Prepared low-cost staging execution configuration

**Prepared for later execution.** The existing backend project injects a project-scoped automation bypass credential. The prerequisite is documented in the [G1 execution report](G1_MDC_v2_Protected_Backend_Staging_Report.md#credential-isolation-follow-up--7-december-2026). Hobby eligibility remains administratively unresolved. Use the approved [low-cost resource packet](G1_MDC_v2_Low_Cost_Staging_Preflight_Addendum.md), with the existing $0 spend cap and 14-day window.

## Target and artifact

Use existing team `mdc19` (`team_I4nYKNWyc91uzbkoYpRIWk08`) and project `maasai-mdc-v1` (`prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j`). Submit one protected Preview with the generated hostname and Standard Vercel Authentication. The approved source is `d288f70330d25473f9648b61f62d2cbe182eb81b`, tree `90515e7d8beee8617a06a7286aff4c30e8a1ae9f`. Upload from the clean `mdc-catalog` archive root. The source selects Python 3.12 and `backend.config.wsgi:application`; verify the hosted patch version and dependency resolution against the existing candidate manifest. Verify the archive excludes local dotenv, build and link state. Use platform-provided `VERCEL_ENV=preview`; do not override it.

## Exact environment inputs

Pass the common list to both stages. Append the corresponding stage-only list. An explicit `KEY=` represents an empty value. A bare key represents an input read by the CLI from the controlled launch process environment. These are CLI argument records and should be passed as individual strings.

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

The build-time PostgreSQL and Fuseki inputs point to a local sink, and the Django value is a public placeholder used only to satisfy initialization. Build validation and data synchronization are off.

**Runtime only**

```text
DATABASE_URL
DJANGO_SECRET_KEY
MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN
MDC_PROVIDER_VALIDATION_ENABLED=true
MDC_CATALOG_SYNC_ENABLED=true
MDC_CATALOG_AUTO_SYNC_ENABLED=true
MDC_AUTHORITATIVE_PREVIEW_PROOF=true
SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=https://fuseki-g1.maasai-mdc.com/mdc_g1/sparql
SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=https://fuseki-g1.maasai-mdc.com/mdc_g1/data?default
FUSEKI_TIMEOUT_SECONDS=10
FUSEKI_SYNC_TIMEOUT_SECONDS=10
```

Supply the three bare keys through the operator's approved secret entry flow in the launching process. `DATABASE_URL` is the generated TLS DSN to the new Neon Free project `mdc-g1-staging`, branch `main`, database `mdc_g1_staging` and SELECT-only `mdc_g1_runtime` role. `DJANGO_SECRET_KEY` and `MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN` must be fresh, staging-only values. Leave setup credentials, Graph Store write credentials, tunnel credentials and operational secrets outside the deployment. The Graph Store URL is present for the application's same-dataset check; the new gateway must reject the route. Both sync flags and `MDC_AUTHORITATIVE_PREVIEW_PROOF` select the authoritative v1 read path. Publication is disabled and independent PostgreSQL and Fuseki barriers prohibit writes.

Set `VERCEL_ORG_ID` and `VERCEL_PROJECT_ID` in the same process to the exact IDs above. The future command shape is `vercel.cmd deploy --scope mdc19 --target=preview` with `--build-env` before each common/build argument and `--env` before each common/runtime argument. Use a candidate-specific working directory and submit only when the isolation and administrative gates are satisfied. Supply secrets by bare key, keep debug and secret-bearing shell transcripts off and clear the launch environment afterward. No project environment editing, local environment pull, implicit project linking, alias operation or trial upload is part of this procedure.

## Verification boundary

1. Before provisioning or upload, verify the project and inherited binding inventory, exact target identities and write-barrier design. Confirm platform precedence for per-deployment overrides including explicit empty values, and secure evidence that this Preview alone cannot receive the project automation bypass secret in either stage. Confirm that its platform OIDC subject has no operational trust grants. If the project cannot meet these conditions without a shared change, stop. The local argument check establishes coverage and serialization only. [CLI deployment options](https://vercel.com/docs/cli/deploy) · [System variables](https://vercel.com/docs/environment-variables/system-environment-variables)
2. Under the existing execution approval and after administrative clearance, verify the newly assigned task-only Neon and Fuseki identities before isolated setup. Retire setup privileges before runtime use. Prove SELECT-only PostgreSQL and query-only Fuseki, including denial of Graph Store, administrative and arbitrary SPARQL requests, with the approved request and resource limits.
3. For the one authorized upload, retain sanitized build and runtime evidence of effective scoped bindings. Verify the generated Preview is protected, uses the accepted source/build and receives no operational credentials. Check the isolated database role and revision, synthetic graph revision and the focused acceptance matrix in the G1 report. If effective credential isolation cannot be attested, leave G1 blocked.
