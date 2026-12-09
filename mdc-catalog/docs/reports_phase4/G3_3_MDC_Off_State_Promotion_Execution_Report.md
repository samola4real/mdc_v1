# G3.3 — Off-state production promotion execution and acceptance

**Promoted and verified · 9 December 2026 (Helsinki).** Both stable production aliases point to `dpl_4JNfAfgup71yFoVjZKqsYgYLCnUw` in `mdc19/maasai-mdc-v1`. Reopening sign-off and removal of the temporary barriers are pending. [Sanitized execution evidence](G3_3_execution_evidence.json)

The existing build `bld_80t447bf8` was promoted once at 10:48:08 EET. Its READY and build timestamps were identical before and after the promotion. The source remains `d288f70330d25473f9648b61f62d2cbe182eb81b`. The promotion and one-hour window were authorized under the [approval packet](G3_3_MDC_Off_State_Promotion_Approval_Packet.md) at `902cfd6edf1c8f64603ef73f36c95383004feb98`. Afolaranmi Samuel Olaiya was the incident lead and credential custodian. Codex was the technical operator. Additional expenditure was $0.

## Write freeze and data integrity

- The window began at 10:43:23 EET. The recovery reserve began at 11:28:23 EET and the hard deadline was 11:43:23 EET. The owner confirmed the manual writer pause and exclusive loopback Graph Store custody.
- The three reidentified legacy Quick Tunnel processes were suspended by PID with their configuration intact. All 55 recorded threads were verified suspended, with zero established TCP sessions and zero UDP endpoints. The permanent named tunnel and Docker route filter remained running. The temporary receipt reader initially misinterpreted a Windows PowerShell JSON array. Read-only inspection confirmed the exact process identities and suspended threads. The corrected receipt parser confirmed isolation before any edge or alias change.
- The project-wide Vercel rule preserved discovery POST and denied other unsafe methods. A public malformed write probe returned HTTP 403 with `X-Vercel-Mitigated: deny` before and after promotion. The temporary Cloudflare rule logged a block on the operational Graph Store path from the harmless PUT probe. An unauthenticated Graph Store read still returned HTTP 401.
- The direct operational PostgreSQL guard held all five SHARE locks. Both snapshots showed zero queued write locks, active direct writers, unsettled outbox events, active competing leases and persisted v2 publications. The counts and row hashes matched G2 and each other for 5 providers, 8 offerings, 9 certifications, 70 publication records and 99 synchronization events.
- The accepted builder reconstructed the same revision from the frozen PostgreSQL snapshot. Canonical and operational Fuseki graphs were isomorphic. Both public and loopback Fuseki returned 1,216 triples and one valid projection marker `2.0` on `mdc:CatalogueState`. The PostgreSQL and Fuseki revision was `3eb9c24a2d036652f73b76a6696551b4ed765b67b72447298376a00187aa79b1`. The RDF digest stayed `272297b1d7b3053cfbb2b2cc3bfae042a8df9f8ff349b517f01f1f9577be7709948`.

## Focused acceptance

| Check | Observed result |
| --- | --- |
| Alias mappings | Authenticated read-back showed the exact promoted deployment ID on both `maasai-mdc-v1.vercel.app` and `maasai-mdc-v1-mdc19.vercel.app`. |
| Access protection | Public primary health returned HTTP 200. Anonymous secondary and candidate-generated health returned HTTP 302 to authentication. The named reviewer reached the protected secondary and received HTTP 200. |
| API v1 continuity | Both stable aliases returned HTTP 200 for health and all eight certification filters. Strict Module 4 returned exactly `demo_provider_gears`, `precision_works_gears` and `tasowheel_precision_gears` as full matches with no fallback. |
| Read headers | The trusted v1 offering read returned HTTP 200 with a quoted strong ETag and version-aware `Vary`. The unapproved-origin wire probe exposed neither an allow-origin nor an allow-credentials header. Observed cache behavior was `public, max-age=0, must-revalidate` on the checked read paths. |
| API v2 and publication | Both aliases explicitly rejected v2 with HTTP 400 `unsupported_contract_version`. The anchored artifact previously returned HTTP 403 `provider_publication_disabled` to an authenticated empty request. The public alias returned HTTP 403 from the temporary Vercel rule during cutover. |
| Stage B rollback | The authenticated eligible-deployment list placed `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` immediately behind G3. Stage B previously owned both aliases, and its frozen public v1 smoke and current graph compatibility passed. Rollback was unnecessary. [Vercel Hobby rollback behavior](https://vercel.com/docs/instant-rollback) |

The G3.2 acceptance of Python 3.12.14, 49 dependency distributions, 39 API checks and independent database and Graph Store write barriers carries forward for the exact artifact. The owner accepted residual OIDC uncertainty for this build only. Legacy frontend provider-detail and validation calls without the required trusted service credential remain restricted. [G3.2 evidence](G3_2_protected_candidate_evidence.json)

## Reopening and restoration

Owner reopening sign-off is pending. The temporary guards and legacy tunnel suspension remain active. The recovery procedure resumes only the recorded threads on the same three process identities, using the local receipt stored in the window directory and the `g33-tunnels.ps1` helper in `%TEMP%/mdc-g2-age-recovery`. Inspect the current process identity and start time before any manual recovery. The [Windows suspend](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-suspendthread) and [resume](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-resumethread) calls increment and decrement one recorded suspension count per thread.

No migrations, catalogue data changes, graph rebuild or restore, new deployment, frontend change, API v2 activation or G4 activity occurred. Provider publication remains disabled.

Earlier blockers are preserved in [the initial checkpoint](https://github.com/samola4real/mdc_v1/commit/e52333831dfe9f1fccabad8f9a99e9933535ab47) and the [legacy tunnel finding](https://github.com/samola4real/mdc_v1/commit/bfef7e78c59187951474fe8782ad63ceb57ca19f). The restored Vercel session, exact legacy process isolation and frozen checks cleared those prerequisites.
