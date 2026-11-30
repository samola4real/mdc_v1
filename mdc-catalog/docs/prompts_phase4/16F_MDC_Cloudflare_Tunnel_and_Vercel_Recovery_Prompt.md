# Task 16F-R1 — Cloudflare Quick Tunnel and Vercel service-discovery recovery

**Purpose:** Restore today's existing MDC production demonstration after the 30 November 2026 outage. This is an infrastructure recovery only. It is not the Task 16F Stage B feature release, not Task 16G, and not frontend deployment.

Repository: `samola4real/mdc_v1`
Branch: `phase4/task16f-cloudflare-vercel-recovery`
Accepted starting point: Task 16F Stage A commit `5416b9f2f843f34a5753f81896ad29a5a9a72d42`.
Required report: `mdc-catalog/docs/reports_phase4/16F_MDC_Cloudflare_Tunnel_and_Vercel_Recovery_Report.md`.
Evidence directory: `mdc-catalog/docs/reports_phase4/assets/16f-cloudflare-vercel-recovery/`.

## 0. Operator authorization and scope

The operator has explicitly authorized a controlled recovery: verify/restore the local restricted Fuseki access path, update the two Vercel deployment-scoped Fuseki endpoint URL overrides for the existing Production and Task 16F Preview deployments, redeploy/recreate candidates from their already accepted source versions, verify both, and move the stable Production alias only after every production candidate gate passes.

This authorization does NOT authorize:
- releasing Task 16F Stage B functionality to production;
- changing application source or matching logic;
- publishing the shared spline correction or Precipart certification;
- changing PostgreSQL records, RDF triples, graph data, outbox, credentials or schema;
- disabling either synchronization flag, weakening authoritative revision checks, enabling stale fallback, or changing authentication/protection;
- project-wide or environment-wide Vercel variable edits;
- frontend Vercel deployment, Task 17, Task 16G, API response-contract changes, or merging application code into `main`;
- replacing the existing production backend source with the Task 16F source.

If deployment-scoped endpoint overrides cannot be applied using the established approved procedure, STOP before changing project-level variables and report the exact blocker for operator decision. Do not ask the operator to paste secrets into chat.

## 1. Source documents and deployment baselines — re-read before action

Read and follow:
1. `docs/reports_phase4/15_MDC_Vercel_Production_Release_and_Marketplace_API_Access_Report.md` and its Task 15 prompt.
2. `docs/reports_phase4/16F_MDC_Final_Production_Release_Report.md` at Stage A commit `5416b9f2f843f34a5753f81896ad29a5a9a72d42`.
3. The operator-provided `2026-11-30_MDC_Service_Discovery_Incident_Report.md` and its recorded evidence. The report states the old Quick Tunnel hostname failed with `Unauthorized: Tunnel not found` and DNS NXDOMAIN, local route filter port 3032 had stopped, and a replacement Quick Tunnel was staged. Re-verify all of this; do not assume the incident report's tunnel remains active.
4. Task 12 and Task 13 reports for restricted route-filter and paired Fuseki operation.

Known baselines to re-verify, not blindly assume:
- Vercel team slug: `mdc19`, project: `maasai-mdc-v1`, project ID: `prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j`.
- Stable production alias: `https://maasai-mdc-v1.vercel.app`.
- Task 15 production source commit: `c6980293c5de9fd1e9d7449d664be8fa847d3a2e`.
- Task 15 last accepted production deployment: `dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF`, Ready, source above. The stable alias must be checked to see whether it still points here.
- Task 16F Stage A Preview candidate: `dpl_AnNpcrAY9RdN2hmDjfWAq11ricNy`, URL `https://maasai-mdc-v1-7l62onih5-mdc19.vercel.app`, Ready at the last review. Re-read the Stage A report and verify the current Preview deployment, exact source archive/digests, and protection before redeploying.
- Validation Neon database: project `mute-cell-38148661`, branch `br-wild-haze-aej09lb1`, database `mdc_validation`.
- Local validation Fuseki: container `mdc-fuseki-validation`, loopback port 3031, persistent volume `mdc_stage2_fuseki_validation_data`.
- Restricted route filter: loopback port 3032.
- Original industrial Fuseki dataset: separate container/service on port 3030, graph `mdc`; never route or expose it through this validation tunnel.

The stable Production profile is the Task 15 No Auth Marketplace demo profile. The Task 16F Preview remains Vercel-protected and uses the Stage A source. Preserve both profiles exactly.

## 2. Restore and verify local infrastructure before touching Vercel

Work on the operator's existing Windows workstation and permanent checkout. Preserve unrelated worktree edits, stashes, ignored configuration, Docker volumes and existing tunnel evidence.

1. Check Docker Desktop availability and `docker ps -a --filter name=mdc-fuseki-validation`. Start the existing container only if stopped; never recreate it or replace its volume.
2. Verify Fuseki on `127.0.0.1:3031` and restricted route filter on `127.0.0.1:3032`.
3. Verify the filter source/config is the existing Task 12 validation-only implementation. It must allow only the documented SPARQL query and default Graph Store methods/paths for `mdc_validation`. Admin/UI, industrial dataset, SPARQL Update, named graphs and unrelated paths must remain blocked.
4. Inspect the existing `cloudflared` process, PID record and origin before stopping anything. If a valid Quick Tunnel is already running and its hostname works, reuse it. If it is stopped or demonstrably stale, start/restart it using the existing Task 12/incident procedure against `http://127.0.0.1:3032`; do not create another parallel tunnel.
5. Read the current hostname from `%LOCALAPPDATA%\MaaSAI\mdc-stage2-fuseki\incident-20261130-tunnel-url.txt` if present, otherwise the existing `tunnel-url.txt` or the verified active process output. Save the actual active hostname to the incident file. Never use the expired hostname.
6. Verify local and public HTTPS SPARQL return HTTP 200 and the same 837-triple default graph/revision. Verify anonymous Graph Store HEAD receives 401 Basic challenge, authenticated validation Graph Store HEAD returns 200, and forbidden admin, industrial, update and named-graph paths return 404. Do not log or commit credentials, Authorization headers, environment dumps or full sensitive process command lines.
7. Read-only verify Neon `mdc_validation`: 3 active providers, 5 active offerings, 0 unsettled events, the 94-event watermark/revision and exact revision hash equality with Fuseki. Expected incident revision at time of report: `7c79b16dba232163baa27d0c6553c298572f9475aa4c508ad6d4ded80e4348d4`. Recalculate current revision; do not insist on this old hash if approved data has legitimately changed, but investigate any unexplained difference.
8. Confirm the industrial `mdc` dataset remains separate and its baseline 731 triples/checksum is unchanged.

Do not proceed to Vercel until all local and public tunnel checks pass. If the tunnel cannot be kept alive reliably for the deployment/test window, stop and report.

## 3. Vercel endpoint configuration — deployment-scoped only

Both endpoint values must use the exact same currently verified HTTPS Quick Tunnel origin, with these exact paths:
- `SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=<current-origin>/mdc_validation/sparql`
- `SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=<current-origin>/mdc_validation/data?default`

Preserve any existing validation-only Graph Store credential binding and timeout settings. Never embed credentials in either URL. Never print credential values. Do not change:
- `MDC_CATALOG_SYNC_ENABLED`;
- `MDC_CATALOG_AUTO_SYNC_ENABLED`;
- database URL or database selection;
- Graph Store credentials;
- Vercel project-wide variables or shared Production/Preview environment settings;
- lifecycle auth/concurrency, publication, validation, demo or Preview protection flags.

Use the exact deployment-scoped override/redeploy procedure established in Task 15. Re-read the current values securely and compare only redacted hostname/path metadata. If the existing Vercel mechanism cannot override these two settings at deployment scope, stop before any project-level edit and request operator approval.

## 4. Recover Task 16F Preview first

1. Stage/redeploy the exact accepted Task 16F Stage A source and existing Preview profile, changing only the two deployment-scoped endpoint URL values.
2. Keep the deployment protected; do not add public aliases or disable Vercel protection.
3. Keep publication, validation and demo routes disabled exactly as Task 16F Stage A requires. Keep both catalogue sync flags enabled and the authoritative PostgreSQL/Fuseki revision guard active.
4. Test through the authorized Preview access mechanism without putting bypass tokens or cookies in the report.
5. Verify health, filters (eight certification choices), exact provider/offer reads, current revision proof and discovery. Required discovery:
   - Spur gear Module 1: Tasowheel + Precipart.
   - Spur gear Module 4: Tasowheel only.
   - Spur gear Module 12: zero.
   - synchronized Roller request: expected current Roller offering.
   - strict and explicit lenient modes both work and retain their Task 16F semantics.
   - no stale YAML/RDF fallback if authoritative access fails.
6. Confirm the private runtime proof logs both sync flags true, matching before/after catalogue revision and publication/validation/demo false. No public diagnostic endpoint.
7. Record Preview deployment ID, source digest, protection state, endpoint host (redacted appropriately), requests and responses.

If Preview fails, do not proceed to Production.

## 5. Stage a Task 15 Production recovery candidate — do not move stable alias yet

1. Use only the exact accepted Task 15 production source/package `c6980293c5de9fd1e9d7449d664be8fa847d3a2e`, not Task 16F source, current `main`, or an unreviewed worktree. Verify package/tree identity against Task 15 report.
2. Create a new Production-targeted deployment with stable domain assignment skipped, using the Task 15 effective No Auth profile and only the two deployment-scoped endpoint URL overrides.
3. Retain the existing public demo profile exactly: no bearer token, no actor credential, no Vercel bypass for stable public calls; publication/validation and concurrency behavior as documented in Task 15; both sync flags true; authoritative revision check active. Retain internal Graph Store credential.
4. Do not use or expose real industrial data. The approved public validation catalogue remains 3 providers, 5 offerings, 837 triples. Do not run lifecycle mutations or create test providers for this incident recovery.
5. Verify candidate Ready, exact source, settings/profile, correct Neon/Fuseki pair and authoritative revision guard. The generated candidate may be protected; use the already authorized Vercel staging access only for candidate checks.
6. Test candidate anonymously where the Task 15 staged profile allows it, and then run the exact strict read-only requests:
   - `GET /api/health` → 200;
   - `GET /api/catalog/filters` → 200 and six production certification choices;
   - Spur gear exact Module 1 → both baseline gear offerings;
   - Spur gear exact Module 4 → Tasowheel only;
   - Spur gear exact Module 12 → no offerings;
   - synchronized Roller request → expected current Roller offering;
   - exact reads for Tasowheel and the accepted demo provider/offerings;
   - strict default policy remains unchanged.
7. Inspect Vercel runtime logs for successful authoritative revision proof and absence of errors. Never log secrets.
8. Verify the original production deployment remains Ready and available for rollback. Stable alias must still point to the original deployment during candidate checks.

If any candidate gate fails, do not promote the alias.

## 6. Stable Production alias cutover — only after all candidate checks pass

The operator has authorized moving the alias only after the production candidate passes all checks above.

1. Promote/assign `https://maasai-mdc-v1.vercel.app` to the exact tested candidate deployment using the established Task 15 supported promotion procedure; do not rebuild during promotion.
2. Verify exact stable alias → deployment ID mapping.
3. Repeat clean-client anonymous health, filters and all four discovery searches on the stable URL, with no Authorization, actor, Vercel bypass or session cookie headers.
4. Verify current PostgreSQL/Fuseki revision consistency and authoritative proof on the stable deployment.
5. Verify the stable endpoint returns the canonical API contract 1.0. Production must remain the Task 15 strict backend: six certification choices, no Task 16F lenient feature or new certification options.
6. Confirm Preview remains protected and still runs Task 16F Stage A.
7. Inspect runtime errors and latency.
8. Keep the old deployment Ready and record exact rollback command/procedure. If stable smoke fails, restore the old alias immediately using the supported Vercel rollback/promote procedure. Remember alias rollback does not undo database writes; this task performs no writes.

## 7. Absolute prohibitions

- No shared catalogue writes, SQL updates, direct RDF writes, graph rebuilds, seed imports or migrations.
- No disabling synchronization or authoritative revision checks.
- No stale fallback.
- No industrial graph exposure.
- No change to project-wide Vercel environment variables without a separate explicit approval.
- No Task 16F Stage B feature deployment to Production.
- No Task 16G API response changes.
- No frontend deployment or frontend source merge.
- No application source changes, dependency changes or matching changes.
- No merge to `main`.
- No public disclosure of Quick Tunnel credentials, Graph Store credentials, Vercel bypass tokens, cookies, environment dumps or private logs.
- Do not claim success based on local SPARQL alone; the Vercel runtime and stable alias must be tested.

## 8. Report, evidence and Git protocol

Commit/push the report to:
`mdc-catalog/docs/reports_phase4/16F_MDC_Cloudflare_Tunnel_and_Vercel_Recovery_Report.md`

Put sanitized machine-readable evidence under:
`mdc-catalog/docs/reports_phase4/assets/16f-cloudflare-vercel-recovery/`

The report must be human-readable and state one of:
- `RECOVERY COMPLETE` — stable Production alias tested and restored;
- `PARTIALLY RECOVERED` — local/tunnel and/or Preview works, stable Production not yet recovered;
- `BLOCKED` — exact blocker and safe next action.

Include:
- Incident root cause confirmed: old Quick Tunnel expired/not found and route filter stopped.
- Exact local services and ports verified.
- Active hostname fingerprint or redacted host, tunnel DNS and route restrictions.
- Current PostgreSQL/Fuseki counts and revision hashes; separate industrial graph check.
- Production and Preview prior deployment IDs, new IDs, source commit/package digests, target, protection and alias mapping.
- Redacted names and paths of deployment-scoped settings; confirm no project-wide settings changed.
- Sync flags, Graph Store auth challenge behavior, authoritative revision proof.
- All expected-vs-actual test cases and HTTP status.
- Vercel runtime log proof and timestamps.
- Old deployment rollback details.
- Explicit statement that no shared data, application source, `main`, frontend deployment or Task 16F Stage B release was changed.

Preserve existing local edits/stashes/ignored config and use the established task worktree. Do not include secret-bearing raw logs or env dumps. Push only this task prompt/report and sanitized evidence to the recovery branch. Do not merge this documentation branch to `main`.

## 9. Execution priority

This recovery is urgent for the operator's MaaSAI demonstration on 30 November 2026. Minimize scope and avoid unrelated development. Restore the existing Task 15 Production service first, while keeping Task 16F Preview available for the subsequent approved backend release. If a required operator permission or Vercel control is unavailable, stop at that gate and give the operator one precise action to unblock it.
