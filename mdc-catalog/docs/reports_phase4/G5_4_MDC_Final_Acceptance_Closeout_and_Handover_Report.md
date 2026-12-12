# G5.4 MDC final acceptance, closeout and technical handover

**Status on 12 December 2026** · G5 technical acceptance complete. Documentation publication awaits owner approval.

## G5 acceptance chain

| Gate | Accepted evidence |
| --- | --- |
| G5.1 isolated consolidation | Integration 027bc94e97ff32990f7b69b0aedab693321bd300 preserved both parent histories, G4.2 closeout 80c1bcbda3bf00b6faababd576a304bfc3c36a3e and release dossier cad0d2f771946dd081c29d4a030c0ce8c9a61a52. The backend and frontend trees were unchanged. All 32 dossier-only documentation files, 13 ancestry checks and 20 package checksum checks passed, along with Git object validation. [G5 plan and G5.1 record](G5_MDC_Repository_Consolidation_Plan.md) |
| G5.2 GitHub main | Fast-forwarded from b5bf42a1588bd307ca3378a5d2e4f0f78899a68f to the exact integration commit. At that cutover GitHub had no workflows or webhooks and all four inspected Vercel projects were unlinked. Both aliases and read-only continuity checks passed. [G5.2 published verification](https://github.com/samola4real/mdc_v1/blob/60920d4274c306d0711649bf9f8011148c6ca656/mdc-catalog/docs/reports_phase4/G5_2_MDC_Main_Consolidation_and_Verification_Report.md) |
| G5.3A local preservation | The workspace snapshot and Git restoration rehearsal covered 39,312 files, including ignored settings and dependencies, 1,788 reachable objects in the stash recovery check and 12 active file comparisons. A trial identified the demo-page conflict and a local placeholder left by an automatic normalized merge. The owner accepted the upstream demo page and .gitignore with the pre-sync local versions kept in the backup. The local G5.3A Workspace Preservation and Synchronization Plan and backup manifest remain in operator custody. |
| G5.3B permanent synchronization | Local main fast-forwarded to the approved integration. Accepted GitHub demo and .gitignore versions were retained, along with the local Contact edit and logo, five untracked files, configurations and both stashes. The saved focused results were 114 frontend tests passed across eight files, and 39 Django tests passed with one skip using an isolated test database. Operational read-only continuity passed. The local G5.3B Permanent Local Synchronization and G5 Closeout Readiness Report remains in operator custody. |

## Baselines independently checked for G5.4

| Surface | Authoritative identity and observed result |
| --- | --- |
| GitHub repository | samola4real/mdc_v1 main was 027bc94e97ff32990f7b69b0aedab693321bd300. Verified accepted backend tree cfc60760c40d81d33d49ee35b5dd1847493f04c1 and frontend tree 05c9555afaff7ac4166b3ea69ea4952f1e15b26a. |
| Primary operational backend | maasai-mdc-v1.vercel.app resolved in Vercel to READY deployment dpl_AR9C9vNv2NQe23DR77F6XmRhC3Sj. Accepted R7B records identify build bld_q79dyclio and source 2bf88cfa0e251ba893dd49e5bfaed489f13e2d4a. The anonymous API probes covered health, v1/v2 catalogue filters and six published catalogue GETs. All nine returned 200. V1 had eight certifications, v2 advertised the restricted capability scope and exact provider/offering details had strong ETags. |
| Protected secondary | maasai-mdc-v1-mdc19.vercel.app resolved in Vercel to dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn, the accepted G4.1 read-only deployment. Anonymous health returned 401, consistent with the accepted access boundary. |
| Emergency control | Configuration read-back found the firewall enabled, the global emergency publication stop on standby, the R7A/R7B generated-host mutation holds active and no configured IP rules. No test toggled a rule. |
| Standalone frontend | Permanent source HEAD matched GitHub. The running localhost:3000 instance returned HTTP 200 and a Sign in interface on existing build CeZ2rQnzt7sYGldE2N5Ag. The running build was preserved. No new build, browser sign-in, role switch or hosted rollout was performed. The legacy hosted project had READY deployment dpl_3ZRjFCKRRtgn9q4e76gd3XXbhja6, separate from the consolidated frontend source. Tasks 20G.3A, 20G.3B and 20G.4 remain gated by IAM. |
| Accepted Marketplace package | Marketplace Developer Package 2.0.6-G4.2-R7B ZIP SHA-256 9f7e60f9893569f279807584f1f03a141ec2569c62e61edd98a3e0f4addc441d. ZIP integrity and all 20 delivered checksums matched (3 external and 17 internal). The independent collection and environment target the existing stable URL. [Accepted ZIP](../contracts_v2/Marketplace/revisions/G42-R7B-2.0.6/MDC_Marketplace_Developer_Package_2.0.6-G4.2-R7B.zip) · [Checksum manifest](../contracts_v2/Marketplace/revisions/G42-R7B-2.0.6/SHA256SUMS.txt). |

## Operational acceptance carried forward

The owner independently accepted all 13 operations in Postman using Package 2.0.6. R7B automated acceptance previously passed 68 live HTTP checks, including dynamic disposable provider/offer lifecycle, retained-record denial, immediate semantic discovery and cleanup. G4.2 closeout confirmed removal of test_provider05 and its offerings. At that reconciliation the paired PostgreSQL and Fuseki revision was a22d41cf8ae540025eebd62bf4d36b51af0e51bc1c94e6dbb3eac701b7f93693, with one 2.0 projection marker, 1,744 triples, zero unsettled outbox events and no active lease. These data-state observations belong to the G4.2 closeout. G5.4 used live HTTP and hosting metadata without opening a fresh database or graph audit. [G4.2 final acceptance](G4_2_MDC_Final_Operational_Acceptance_and_Closeout_Report.md) · [R7B evidence](G4_2_R7B_MDC_Published_Catalogue_Read_Correction.md).

The pilot remains open at the primary URL, under the approved anonymous write restrictions and owner-directed closeout. Future authenticated operation depends on actual partner authority and protected writer access, independent of the standalone Keycloak frontend. The backup, Marketplace authorization, artifact credential and manufacturing limitations are recorded in the handover. No catalogue records, runtime settings, aliases, protection controls or existing source/evidence were changed.

## Handover and publication gate

The documentation draft contains three updated entry points and five new Markdown documents, including this report. Historical acceptance records remain unchanged. The draft link check found no unresolved local destinations. Review [the central index](../handover/README.md), [documentation audit](../handover/documentation-audit.md), [technical handover and maintenance guide](../handover/technical-handover.md) and [reproduction and backup guide](../handover/reproduce-and-recover.md).

Proposed publication after approval:

1. Reconfirm current GitHub main and check GitHub workflows, webhooks and branch rules plus Vercel Git connections for unintended deployment triggers. Stop on an unexpected change or unclear trigger.
2. Create phase4/g5-4-technical-handover in a disposable checkout based on the verified main. Commit only the eight Markdown files, recheck links and secret exposure, and verify backend, frontend application source, contracts, package and infrastructure are unchanged. The frontend README intentionally changes the full frontend directory tree in the documentation commit; compare the application paths separately.
3. Push that documentation-only branch for review and verify the resulting GitHub SHA and file set. Updating main, synchronizing the permanent workspace and any runtime actions remain outside this publication approval.
