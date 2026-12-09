# Task 20F-P ? Proposed local launch and synthetic catalogue

This is a proposal for a separately approved implementation and demonstration window. No services, datasets, credentials or launch configurations were created during preparation.

## Exact proposed targets

| Target | Proposed configuration |
| --- | --- |
| Source and packaging | Exact backend `72d0a83610fefb9429eac2f508b048b4f6b932c2` and existing frontend tree at `b5bf42a1588bd307ca3378a5d2e4f0f78899a68f`. Use a clean exported backend and a separate demo-only frontend checkout. Reuse the accepted Linux Python 3.12.14 and 49-distribution package where available, including the verified dependency-manifest fingerprint `0627d54fd7919844e0cc09a527ab58baff721172c693db266b35d55409c6356b`. Use Next's existing standalone build and existing locked Node dependencies in a task-only Linux build context. The permanent Windows `node_modules`, lockfile and configuration remain in place. Availability of the compatible Linux build cache is an execution gate. If cache inputs are missing, build from the existing dependency locks in a separate credential-free build step using only approved package sources. [Next.js standalone output](https://nextjs.org/docs/pages/api-reference/config/next-config-js/output) |
| Project and ingress | Compose project `mdc20f-local`. Bind exactly one browser-facing port `127.0.0.1:3000` on `mdc20f-ingress`, serving `http://localhost:3000/demo`. Preserve the existing URL and Brave browser. The ingress connects only to `mdc20f-browser` and the private `mdc20f-app` network. Forward HTTP to `mdc20f-ui:3000` with a fixed target, no forward-proxy or CONNECT mode, exact Host and Origin checks and no client forwarding/identity headers. |
| Frontend and backend | `mdc20f-ui` listens on 3000 solely in `mdc20f-app`. `mdc20f-backend` listens on 8000 in the app/data networks without a published port. The frontend server accepts the exact task ingress private socket address, `Host: localhost:3000` and a matching Origin on state-changing browser requests. Keep the existing loopback/hosted policy outside the demo profile. Never use `X-Forwarded-For` to decide identity or authorization. |
| PostgreSQL | `mdc20f-db:5432/mdc20f_demo`, PostgreSQL 16 from the accepted cached image, new volume `mdc20f_postgres_data`. Use a setup identity `mdc20f_setup` and distinct application login `mdc20f_runtime` with task-only grants based on the R1 tested matrix. Keep owner/setup credentials out of the running services. No host port or shared database bindings. |
| Fuseki | `mdc20f-fuseki`, Fuseki 5.1.0, TDB2 dataset `mdc20f_demo`, volume `mdc20f_fuseki_data`. Put only Fuseki and `mdc20f-graph-gateway` on the private origin network. Reuse the R2A exact query/default-graph pattern with new dataset and credentials. Use the same gate for `http://mdc20f-graph-gateway:3032/mdc20f_demo/sparql` and `http://mdc20f-graph-gateway:3032/mdc20f_demo/data?default`. The app uses a task-only non-admin `mdc20f_graph_writer`. Keep any task recovery credential separate. No Cloudflare, public graph or host dataset ports. |
| Network and secrets | The app, data and Fuseki-origin networks are internal. Only ingress is dual-homed. Verify runtime network membership, no route/fallback to operational hosts, a fixed ingress upstream, and denied outside connectivity using a disposable canary. Mount only the task configuration/volumes and freshly generated runtime secrets. No permanent `.env` or `.env.local`, Neon, operational service tokens, Fuseki/Cloudflare secrets, Docker socket or Vercel credentials in build or runtime. Use build and run logs with URLs and headers redacted as needed. [Docker internal networks](https://docs.docker.com/reference/compose-file/networks/#internal) |

```mermaid
flowchart LR
  Browser["Brave at localhost:3000"] --> Ingress["Loopback ingress"]
  Ingress --> UI["Existing Next.js demo and same-origin relay"]
  UI --> API["Accepted v2 Django API"]
  API --> PG["Synthetic PostgreSQL"]
  API --> Filter["Default-graph gateway"]
  Filter --> RDF["Synthetic Fuseki TDB2"]
```

Preparation observed an existing Node listener on `127.0.0.1:3000`. Before any later use of that port, verify the current owning process and obtain approval for the planned handoff and restoration. Record the original launch command and environment identity without inspecting or printing secrets. Keep it running until that decision. Do not start a parallel UI on a different port or open a new browser.

## Proposed runtime settings

Backend from `mdc-catalog/backend`: `python manage.py runserver 0.0.0.0:8000 --noreload` on the isolated networks only. Require a preflight check for the exact nonempty PostgreSQL URL and paired graph URLs; missing values must stop launch before Django can default to SQLite. Package the application from the clean Git tree so Django's local dotenv loader sees no inherited file. Example non-secret settings:

```dotenv
DJANGO_SETTINGS_MODULE=config.settings_local
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=mdc20f-backend
CORS_ALLOWED_ORIGINS=
CSRF_TRUSTED_ORIGINS=
MDC_API_V2_ENABLED=True
MDC_API_V2_RESTRICT_GEAR_QUALITY=True
MDC_PROVIDER_VALIDATION_ENABLED=True
MDC_PROVIDER_PUBLICATION_ENABLED=True
MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True
MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=True
MDC_PROVIDER_CONCURRENCY_REQUIRED=True
MDC_RESTRICTED_LIFECYCLE_ADMIN_ACTORS=demo20f_actor_admin
MDC_CATALOG_SYNC_ENABLED=True
MDC_CATALOG_AUTO_SYNC_ENABLED=True
MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED=False
MDC_DEMO_API_ENABLED=False
FUSEKI_QUERY_ENDPOINT=
FUSEKI_UPDATE_ENDPOINT=
SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=http://mdc20f-graph-gateway:3032/mdc20f_demo/sparql
SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=http://mdc20f-graph-gateway:3032/mdc20f_demo/data?default
SERVICE_DISCOVERY_FUSEKI_USERNAME=mdc20f_graph_writer
```

Inject unique task-only `DJANGO_SECRET_KEY`, `DATABASE_URL` using `mdc20f_runtime@mdc20f-db:5432/mdc20f_demo`, `SERVICE_DISCOVERY_FUSEKI_PASSWORD`, and `MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN` from the local run vault or owner-only secret files. Disable all legacy/demo Fuseki paths and leave authoritative Preview proof off. Allow reads and writes through the protected relay only. The publication flag is on solely in the later isolated sandbox, after database, role, projection and network checks.

Frontend uses the existing standalone output via `HOSTNAME=0.0.0.0 PORT=3000 node server.js` in the task-only UI container. Proposed new **server-only** configuration is `MDC_LOCAL_DEMO_ENABLED=True`, `MDC_LOCAL_DEMO_ORIGIN=http://localhost:3000`, `MDC_LOCAL_DEMO_BACKEND_URL=http://mdc20f-backend:8000`, and the one verified ingress socket IP under `MDC_LOCAL_DEMO_INGRESS_IPV4`. Supply a separate temporary session signing key, one-time role enrollment codes managed by the operator and the task service bearer for the relay. The browser continues to call relative `/api/mdc` URLs. In the demo profile, limit browser connections to the same origin and exclude remote auth/config bootstrapping from these pages. The demo mode requires the exact local origin and backend, excludes Vercel/hosted mode, and errors without a remote fallback on invalid premises. The ingress and relay should allow enough time for bounded local synchronous publication. A timeout is an ambiguous outcome and must not trigger mutation replay.

### Local identity model

Use the existing signing library for a short-lived first-party HttpOnly same-site demo session with a fixed issuer, audience and subject. Reuse the existing authentication context and screen guards with a local-only branch that obtains role state from the server-verified session. Enter a high-entropy single-use enrollment code per identity at a same-origin POST. Derive role and actor from the server's fixed mapping, clear the session on logout and expire it at the end of the demo window. Keep cookies and enrollment scoped to the localhost profile. Use CSRF/Origin enforcement on the sign-in endpoint and every mutation. Do not let a browser role selector, header, form field or local storage grant a role.

| Authenticated synthetic identity | Authorized use |
| --- | --- |
| `demo20f_actor_consumer` | Read discovery, filters and relevant offering/provider details. No lifecycle mutations. |
| `demo20f_actor_provider` | Validate, register and edit the assigned `demo20f_brackets` provider, add/edit its verified child offerings and use permitted reversible offering deactivation. Reject known foreign providers and offerings. No status administration or hard DELETE. |
| `demo20f_actor_admin` | Existing Admin screen and selected synthetic provider administration. Server-enforced status and both DELETE routes with fresh scoped ETags. The backend still decides whether protected evidence makes the operation ineligible. |

Verify explicit identities and ownership in the relay before sending the server-only bearer and trusted actor. Strip or ignore inbound actor, bearer, role and tenant hints in this local profile. Keep the existing real Keycloak/hosted path unchanged, and do not send demo credentials to Keycloak or accept them at any hosted endpoint. This model simulates Marketplace authorization locally.

## Synthetic dataset and sequence

Seed only the two accepted G1 synthetic canonical files after copying them to the task-only fixture directory and renaming every entity reference consistently. Use the restricted flag throughout API runtime. These are engineering test fixtures, including an artificial retained quality declaration; they are not manufacturer records. [Approved G1 fixtures](https://github.com/samola4real/mdc_v1/tree/15210377210ecaea24bb25f8ec0a93ca08cf5161/mdc-catalog/docs/reports_phase4/G1_staging_inputs/providers)

| State | Synthetic entities and evidence |
| --- | --- |
| Seed A | `demo20f_protected_spur` / `demo20f_protected_spur_manufacturing`, the G1 spur fixture with module 1?8 and historical DIN class 5 evidence. V2 Module exact 4 must find this offering, but v2 reads and PDF must omit the historical quality field. A protected delete must fail. |
| Seed B | `demo20f_control_bracket` / `demo20f_control_bracket_manufacturing`, the G1 bracket fixture, deliberately lacking AS9100_D. With both AS9100_D and ISO9001_2015 required, it stays out of the demonstration's target results. |
| Registered by the demo | `demo20f_brackets` with provider certifications `AS9100_D` and `ISO9001_2015`, offering `demo20f_brackets_primary` for `precision_metal_parts` / `metal_part` / `bracket`. Base form from the approved v2 bracket fixture. Put flange lengths under its `part_type_capabilities.bracket`. Primary supports horizontal 10?140 and vertical 10?75 mm. Validate and register it once. |
| Added and updated by the demo | Add `demo20f_brackets_flexible` with horizontal 10?160 and vertical 10?75 mm. Then PATCH its supported bracket scope to horizontal 10?180 and vertical 10?90 mm. Keep whatever else was actually declared and valid. This follows the earlier M6 scenario at v2 field scope. [M6.6 synthetic scenario](https://github.com/samola4real/mdc_v1/tree/b479f1a/mdc-catalog/docs/Partner_API/M6_Demo_Dataset) ? [Approved v2 bracket fixture](../contracts_v2/Marketplace/examples/provider/bracket.json) |

| Consumer requirement after verifying the current authoritative revision | Exact expected eligible demo IDs |
| --- | --- |
| Spur Module exact 4, before and after the bracket lifecycle | `demo20f_protected_spur_manufacturing` only |
| Bracket horizontal exact 130 mm and both certifications | Empty before registration, primary after registration, both after add. After flexible DELETE, primary only. After provider DELETE, empty. |
| Bracket horizontal exact 170 mm and vertical exact 80 mm, also with both certifications | Empty before flexible PATCH, flexible only after PATCH, empty after flexible DELETE. |
| Contradictory Module 99, or a required certification absent from the fixture | HTTP 200 and empty results. Prohibited gear quality in a manually injected v2 request instead returns 400. |

Setup sequence after approval:

1. Verify empty, labelled and separated task targets. From the clean backend export, run `python manage.py migrate --noinput` using the dedicated setup identity. Seed only the two renamed fixtures with `python manage.py import_service_discovery_providers --directory /demo-fixtures`. For that single import enable `MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED=True` with API v2, publication and both synchronization flags off, no configured service-discovery Fuseki endpoints and no prior publication/outbox lineage. The restricted profile remains configured for API runtime. Verify expected seed IDs and counts before retiring setup access.
2. Disable offline import, keep public API v2 and publication off for setup, enable synchronization for the isolated rebuild and pair only the approved task endpoints. Issue the isolated initial `python manage.py sync_service_discovery_catalogue --rebuild` under the task-only setup authority. Verify the exact original seed state, PostgreSQL watermark, Fuseki revision and singleton 2.0 projection. Retire setup login and enable only the least-privilege demo runtime settings. This initial preparation is not part of the browser workflow.
3. After the approved localhost handoff, launch the restricted profile. Exercise real completed receipts and immediate authoritative discovery without a manual sync command on happy paths. For a single separate local failure scenario, temporarily deny only the disposable writer's exact Graph Store PUT, submit one valid mutation, confirm committed 503 `publication_pending` and fail-closed discovery, restore the isolated write path, and use the operator-only command `python manage.py sync_service_discovery_catalogue --publication-id <original-internal-uuid>`. Resolve the original UUID in the isolated audit/outbox using the operation, applicable entity IDs and run time. Verify the revised semantic state and unchanged control. No mutation replay or browser-triggered command.
4. Sign out, stop and remove only the approved labelled demo runtime, retire its temporary credentials, and retain only agreed sanitized evidence. Keep or remove synthetic volumes strictly under the later approved retention plan. Restore the original localhost frontend if it was paused, without editing its permanent configuration or dependencies.
