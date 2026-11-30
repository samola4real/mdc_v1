# Task 16F-R3 — Final Production alias promotion and closure

Operator approval has been granted for the existing R3 candidate. Work on the existing task branch, based on recovery report commit `bcadbdd6609e731888ce243ad777119cfe6f7883`. Preserve local changes and unrelated resources. Production only.

## 1. Focused preflight
Read the R3 report, including section 9 and container-recovery.json. The 19 acceptance checks and subsequent recovery have been independently accepted. Do not repeat the full matrix.

Confirm:
- Team/project: `mdc19/maasai-mdc-v1`; project ID `prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j`.
- Existing R3 candidate `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it` is READY, Production target, unaliased, and uses the accepted Task 15 artifact and permanent endpoint configuration documented in the report.
- Both stable aliases still target R2 `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k`.
- All three validation containers are running with `unless-stopped`; connector and filter are healthy. Preserve original industrial Fuseki, validation volume, Windows Quick Tunnel and filter.
- Permanent HTTPS form-encoded SPARQL POST returns the current expected count (837 at accepted baseline) and authoritative revision; Graph Store anonymous HEAD 401 Basic and authenticated HEAD 200.
- Fresh protected R3 candidate Module 4 smoke returns HTTP 200 and only `tasowheel_precision_gears`. Verify R2 fallback still works before cutover. If any gate fails, stop and report; do not promote.

## 2. Authorized promotion
Pause catalogue writes during the cutover. Promote the exact existing R3 deployment using the established Vercel CLI/API procedure (e.g. `vercel promote dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it --scope mdc19`). No rebuild, new deployment or environment changes. Verify both aliases now target R3:
- `maasai-mdc-v1.vercel.app`
- `maasai-mdc-v1-mdc19.vercel.app`

Preserve existing access protection and R2 as fallback. Do not change project-wide settings, credentials, Cloudflare DNS/rules, or any other domain.

## 3. Final smoke checks
On primary alias using a clean anonymous client, verify health, filters (six Task 15 certification choices), Module 4 (Tasowheel only), Module 1 (Precipart and Tasowheel), Module 12 (empty). Use approved canonical requests. On secondary alias verify its existing anonymous protection and authorized health, filters and Module 4. No new credentials or bypass/protection changes. Correlate runtime logs and named connector traffic; confirm no unexpected errors or fallback warnings. Compare pre/post database and RDF fingerprints and authoritative revision. No business-data writes or destructive tests.

If promotion or verification fails, restore both aliases consistently to R2 only after verifying that fallback is operational; otherwise stop and report the actual state. Keep R2 Quick Tunnel running for rollback. Resume normal catalogue operation only after successful verification or a verified rollback.

## 4. Close and report
Append final promotion and smoke-test results to the existing R3 report, add sanitized evidence under its existing assets directory, commit and push on `phase4/task16f-r3-permanent-cloudflare-docker`. Include exact alias targets, deployment IDs, HTTP outcomes, request IDs, timing, runtime and integrity evidence, rollback status, and any remaining limitations.

Explicitly record that full Docker Desktop restart/reboot recovery is not yet verified, coordinated shutdown trigger and connector non-restart cause remain unknown, and image cleanup is deferred. Do not restart Docker Desktop, repeat previous tests, delete more resources, modify main, merge feature branches, access Preview, change backend/frontend code, or expose secrets. Do not claim R3 releases newer matching features; this is Task 15 infrastructure recovery only.

Stop at R3 PRODUCTION PROMOTED AND VERIFIED, or report the exact blocker/failure and actual routing state.
