# Task 16F-R1B — Correct Preview lifecycle-auth override and complete Preview acceptance

**Priority: urgent. Configuration-only recovery. Production cutover is explicitly out of scope.**

## 1. Context and authoritative evidence

Continue from recovery commit `f491568dcde637e55239f5096fcf76e2420527f4` on branch `phase4/task16f-cloudflare-vercel-recovery`.

Read these reports before acting:

- `mdc-catalog/docs/reports_phase4/16F_MDC_Cloudflare_Tunnel_and_Vercel_Recovery_Report.md`
- `mdc-catalog/docs/reports_phase4/16F_MDC_Final_Production_Release_Report.md`
- `mdc-catalog/docs/reports_phase4/15_MDC_Vercel_Production_Release_and_Marketplace_API_Access_Report.md`

The latest recovery report establishes:

- The replacement Cloudflare tunnel is healthy and the authoritative PostgreSQL/Fuseki catalogue revision matches.
- The new protected Preview deployment `dpl_4SggQHVtmxyw4FfHis8bb2hE7bBu` passed all ten discovery checks, with the expected strict/lenient results and no fallback.
- All eight exact provider/offering detail reads returned HTTP 503 `trusted_lifecycle_auth_unavailable`.
- The cause was an incorrect deployment-scoped override: `MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True`.
- The project Preview value is `False`. The accepted Task 16F Stage A Preview returned the same eight detail reads successfully using Vercel Preview protection alone.
- The lifecycle security implementation returns this 503 when lifecycle auth is enabled but `MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN` is not configured. This is a deployment configuration error, not a reason to add a token or change application code.
- The stable Production aliases have not moved. No Production candidate was staged.

The accepted Task 16F Stage A source identity is commit `ff025fd7b0b9d411cabd7a08f78362767562f6ee`, archive SHA-256 `8c39e0c9cbf3eda14fc047e32101174944de3fade685864a31b851e256a76308`. The prior recovery report states that the failed candidate's 204 uploaded source paths matched that accepted Stage A source.

## 2. Objective

Create a **fresh protected Preview deployment** from the exact accepted Task 16F Stage A source, without carrying forward the incorrect lifecycle-auth override. Then repeat the complete Preview acceptance gate.

This task is successful only when all eight provider/offering detail reads and all ten discovery checks pass on the new protected Preview, with authoritative PostgreSQL/Fuseki revision consistency proven.

## 3. Correct Preview security/configuration profile

First verify the effective Preview environment configuration using the authenticated Vercel CLI and the existing project `mdc19/maasai-mdc-v1`.

- Confirm the project-level Preview value of `MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED` is `False`. Do not print secret values.
- **Do not carry forward** the faulty deployment-scoped `MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True` override.
- Prefer omitting this override on the fresh deployment so it inherits the already-confirmed Preview value `False`. If an explicit deployment-scoped override is technically necessary, it must be `False`; never change the project-wide variable.
- Do not configure or introduce `MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN` for this read-only Preview recovery.
- Keep Vercel Preview Deployment Protection enabled. The exact detail reads must work with Vercel protection authorization alone, without MDC lifecycle bearer tokens, actor headers, or bypass headers.
- Preserve the accepted Stage A lifecycle actor and concurrency safeguards. Do not weaken or disable `MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED` or `MDC_PROVIDER_CONCURRENCY_REQUIRED`; retain their accepted Stage A values.
- Preserve the accepted Stage A read-only/write-disabled profile:
  - `MDC_CATALOG_SYNC_ENABLED=True`
  - `MDC_CATALOG_AUTO_SYNC_ENABLED=True`
  - `MDC_PROVIDER_PUBLICATION_ENABLED=False`
  - `MDC_PROVIDER_VALIDATION_ENABLED=False`
  - `MDC_DEMO_API_ENABLED=False`
- Keep the verified deployment-scoped Fuseki query and default Graph Store endpoints pointed at the restricted validation tunnel routes. Do not change the tunnel, filter, Fuseki data, Neon data, or Graph Store credentials unless a read-only check proves they are unavailable; if so, stop and report instead of improvising.
- Do not change application source or add diagnostic/public endpoints.

## 4. Fresh Preview deployment

1. Verify `vercel whoami` and the project identity.
2. Reconfirm the existing replacement tunnel is healthy and the PostgreSQL/Fuseki revision is unchanged. Do not restart healthy infrastructure.
3. Create a new protected Preview deployment from the exact accepted Task 16F Stage A source/package identified above.
4. Do not reuse the faulty deployment's environment overrides.
5. Confirm the new deployment has no aliases and remains protected.
6. Record deployment ID, generated URL, source commit, archive digest, and the effective non-secret boolean configuration profile.

Do not stage or deploy Production in this task.

## 5. Required acceptance tests

Run tests against the new protected Preview URL using the existing Vercel protection mechanism.

### A. Protection and basic API checks

- Anonymous health request: expected 401 or the established Vercel protection redirect; it must not expose the protected API.
- Authorized health: HTTP 200, contract 1.0.
- Authorized catalogue filters: HTTP 200 and the expected eight Preview certification options.
- Deprecated demo health: HTTP 404.

### B. Exact provider and offering reads — all eight must pass

Repeat the exact read matrix from the recovery evidence for all three active providers and all five active offerings:

- 3 provider detail GETs.
- 5 offering detail GETs.
- Every request must use Vercel Preview protection only; do not send MDC lifecycle bearer, actor, or bypass headers.
- Expect HTTP 200, correct provider/offering identity and a valid strong ETag for every record.
- No `trusted_lifecycle_auth_unavailable`, `trusted_lifecycle_auth_required`, or other 5xx response is acceptable.

### C. Ten discovery cases — all must pass

Repeat the ten cases from `assets/16f-cloudflare-vercel-recovery/preview-recovery-attempt.json` and preserve the established expected identities:

1. Strict Spur gear, exact module 1: Precipart and Tasowheel.
2. Strict Spur gear, exact module 4: Tasowheel only.
3. Strict Spur gear, exact module 12: zero offerings.
4. Strict Roller: the accepted Demo Metal Works metal offering.
5. Lenient Spur gear, exact module 1: Precipart and Tasowheel.
6. Lenient Spur gear, exact module 4: Tasowheel only.
7. Lenient Spur gear, exact module 12: zero offerings.
8. Lenient Roller: the accepted Demo Metal Works metal offering.
9. Strict generic Steel: zero eligible offerings.
10. Lenient Steel + Titanium material alternatives: both hard-eligible gear offerings, with the expected full/partial evidence (Tasowheel full with Titanium unconfirmed; Precipart retained as partial with unresolved material preferences).

For every successful search, verify HTTP 200, correct offering identities and evidence, and no fallback warning. Do not weaken matching rules to make a test pass.

### D. Authoritative runtime consistency

- Independently read the Neon catalogue watermark/revision and the validation Fuseki revision.
- Verify the new Preview's before-and-after search revision checks match both authoritative sources.
- Confirm both synchronization flags are true.
- Confirm publication, validation and demo are false.
- Confirm no write/publication operation was invoked and no shared catalogue record or RDF graph changed.
- Preserve sanitized runtime proof and request evidence. Never expose credentials, tokens, cookies, or protection secrets in the report.

## 6. Stop conditions

Stop immediately and report if:

- The project Preview lifecycle-auth value is not False.
- The tunnel or authoritative revision check is unhealthy or inconsistent.
- The exact source/package identity cannot be verified.
- Any of the eight exact detail reads fails.
- Any discovery case differs from its expected result.
- Any request unexpectedly uses a lifecycle bearer token, actor header, Vercel bypass, or fallback path.
- Any shared data, production setting, alias, or project-wide environment variable would need to change.

Do not solve a failed gate by disabling Vercel protection, disabling actor/concurrency safeguards, enabling publication/validation, adding an unapproved service token, changing matching logic, or editing shared data.

## 7. Explicitly prohibited in this task

- No Production deployment or Production candidate staging.
- No stable alias/domain movement or rollback operation.
- No changes to `main`.
- No frontend deployment or frontend source changes.
- No application-code changes.
- No Neon business-data writes, Fuseki graph writes, publication, or validation.
- No project-wide Vercel environment-variable changes.
- No changes to the existing stable deployment or its rollback point.

## 8. Release-artifact discrepancy to document, not act on

The recovery report's final paragraph currently says to stage the exact Task 15 archive for a later Production cutover. However, the Task 15 report identifies source commit `c6980293c5de9fd1e9d7449d664be8fa847d3a2e` and archive SHA-256 `354f6af20dcbdd89a26a2e582e9e75343f6154aac26ddd58e76d3bd78572f210`, while the accepted Task 16F Stage A Preview uses source commit `ff025fd7b0b9d411cabd7a08f78362767562f6ee` and archive SHA-256 `8c39e0c9cbf3eda14fc047e32101174944de3fade685864a31b851e256a76308`.

These are different source/package identities. **Do not stage either artifact to Production as part of this task.** Record this discrepancy clearly in the report and recommend a separate explicit release-artifact decision before any later Production cutover. The intended release must include the accepted Task 16F changes if those are part of the approved production scope.

## 9. Reporting and Git protocol

Follow the established MaaSAI MDC workflow:

- Keep this prompt in `mdc-catalog/docs/prompts_phase4/16F-R1B_MDC_Protected_Preview_Lifecycle_Auth_Correction_Prompt.md`.
- After completion, write a comprehensive, human-readable report to `mdc-catalog/docs/reports_phase4/16F-R1B_MDC_Protected_Preview_Lifecycle_Auth_Correction_Report.md`.
- Include a concise executive summary, root cause, exact configuration correction, deployment/source identity, expected-versus-actual tables, all eight detail-read results, all ten discovery results, authoritative revision proof, sanitized evidence links, regression status, and explicit pass/fail decision.
- Include the release-artifact discrepancy in Section 8.
- Store sanitized machine-readable evidence under `mdc-catalog/docs/reports_phase4/assets/16f-cloudflare-vercel-recovery/preview-auth-correction/`.
- Commit and push the prompt/report/evidence to `phase4/task16f-cloudflare-vercel-recovery`. Do not merge to `main`.
- Report the final commit SHA and direct GitHub report link.

**Completion criterion:** A fresh protected Preview passes every gate above. Production remains untouched. Stop after publishing the report and wait for independent review and explicit authorization before any Production action.
