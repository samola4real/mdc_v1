# G3.3 — Off-state production promotion execution checkpoint

**Status: BLOCKED BEFORE THE MAINTENANCE WINDOW · 9 December 2026 (Helsinki).** Both stable production aliases still serve Stage B. The owner approved the cutover under [the G3.3 approval packet](G3_3_MDC_Off_State_Promotion_Approval_Packet.md) at `902cfd6edf1c8f64603ef73f36c95383004feb98`. The maintenance window, temporary write freeze, promotion and conditional rollback have yet to run.

## Observed evidence

| Check | Result |
| --- | --- |
| Operational alias mappings | Authenticated lookup independently returned `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` for `maasai-mdc-v1.vercel.app` and `maasai-mdc-v1-mdc19.vercel.app` in `mdc19/maasai-mdc-v1`. |
| Exact candidate | `dpl_4JNfAfgup71yFoVjZKqsYgYLCnUw` remains READY, Production-classified and unaliased in the approved project. Build `bld_80t447bf8` and source `d288f70330d25473f9648b61f62d2cbe182eb81b` are carried forward from [G3.2 acceptance](G3_2_protected_candidate_evidence.json), including the artifact-specific owner OIDC risk acceptance. |
| Named reviewer on the protected candidate | Health and v1 catalogue filters returned HTTP 200. All eight certification codes were present. The strict v1 Module 4 request returned HTTP 200 and exactly `demo_provider_gears`, `precision_works_gears` and `tasowheel_precision_gears`, all full matches with no fallback. Vercel request ID `arn1::iad1::crh6v-1796798883085-33f9073e2919`. |
| Off-state policy on the protected candidate | Explicit v2 filters returned HTTP 400 `unsupported_contract_version`. An authenticated empty publication probe returned HTTP 403 `provider_publication_disabled`. A trusted v1 offering read returned HTTP 200 with a quoted strong ETag and `Vary: Accept, X-MDC-Contract-Version, Cookie, origin`. |
| Rollback control-plane verification | Stage B is READY and owns both current aliases. The Vercel connector returned HTTP 403 for the rollback-candidate list. Vercel CLI 48.9.2 reported an invalid login token and the authenticated REST fallback returned `invalidToken`. The signed-in dashboard displayed the current Stage B deployment, and its rollback review control opened an authenticator setup prompt. Actual Stage B eligibility for both aliases remains a gate for the cutover. [Vercel rollback behavior](https://vercel.com/docs/instant-rollback) |
| Write freeze, catalogue and graph | Coordinated writer pause and exclusive loopback Graph Store custody were requested and remain unconfirmed. The fresh PostgreSQL lock, watermark, persisted-v2 check and Fuseki parity checks are pending the frozen window. The accepted G2 evidence remains the comparison baseline. [G2 execution](G2_MDC_v2_Authoritative_Graph_Execution_Report.md) |

## Resume conditions

Restore the owner-authorized Vercel CLI session or provide a supported authenticated view of the rollback control plane. Confirm that Provider, Marketplace, Admin, local and background/manual catalogue writers are paused and that the loopback Graph Store is reserved for the cutover. Then execute the approved 60-minute procedure with 15 minutes reserved for recovery or closeout. Obtain a separate owner reopening sign-off after verification and before removing the temporary barriers.

No alias, deployment, settings, database, graph or frontend change was made. No additional expenditure or G4 activity occurred.
