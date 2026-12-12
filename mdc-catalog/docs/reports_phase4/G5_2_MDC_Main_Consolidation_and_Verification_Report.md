# G5.2 GitHub main consolidation and verification

**Complete. Stopped at the G5.3 approval gate.** The owner approved the exact G5.1 commit. The Git update left operational deployments and runtime configuration in place.

## Git verification and execution

| Gate | Result |
| --- | --- |
| GitHub main before | b5bf42a1588bd307ca3378a5d2e4f0f78899a68f |
| Approved integration and GitHub main after | 027bc94e97ff32990f7b69b0aedab693321bd300 |
| Integration parents | 80c1bcbda3bf00b6faababd576a304bfc3c36a3e (G4.2 closeout) and cad0d2f771946dd081c29d4a030c0ce8c9a61a52 (release dossier) |
| Backend tree | cfc60760c40d81d33d49ee35b5dd1847493f04c1, equal to the accepted source tree |
| Frontend tree | 05c9555afaff7ac4166b3ea69ea4952f1e15b26a, equal to the accepted source tree |
| GitHub trigger check | Authenticated API returned zero workflows and zero webhooks. No workflows were present in the integration tree. The effective rules list for main was empty. |
| Vercel trigger check | All four projects in the mdc19 inventory reported no Git link. |
| Update method | Standard fast-forward push from the isolated clone, with no force option. GitHub ref read-back matched the exact approved integration commit. |

The report is published on the G5.1 review branch to keep main pinned to the approved integration commit. G5.1 package and repository integrity evidence carries forward because the published main is the exact verified object. [G5 plan](G5_MDC_Repository_Consolidation_Plan.md) · [G4.2 closeout](G4_2_MDC_Final_Operational_Acceptance_and_Closeout_Report.md)

## Operational continuity before and after the push

| Check | Result on both sides of the push |
| --- | --- |
| Primary operational alias | maasai-mdc-v1.vercel.app remained on R7B dpl_AR9C9vNv2NQe23DR77F6XmRhC3Sj. Anonymous health returned HTTP 200. |
| Protected secondary alias | maasai-mdc-v1-mdc19.vercel.app remained on dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn. Anonymous health returned HTTP 401 with Vercel protection. |
| Public catalogue | v1 filters returned HTTP 200 with eight certifications. Restricted v2 filters returned HTTP 200 with an empty gear-quality standards array. |
| Published catalogue GETs | Provider, offering-list and individual-offering GETs for Tasowheel and Demo Provider all returned HTTP 200 without tokens or bypass headers. The provider and individual-offering reads returned strong ETags. |
| Public pilot and emergency block | The primary deployment and full firewall-rule readback matched. The emergency write block remained on standby, with both generated deployment hostname write holds active and zero IP rules. No lifecycle mutation was attempted. |
| Standalone frontend and Keycloak | Hosted frontend deployment remained dpl_3ZRjFCKRRtgn9q4e76gd3XXbhja6 and READY. Localhost:3000 returned HTTP 200 and showed the Sign in control. The local build ID and the Keycloak service and auth-context file hashes matched. A fresh interactive login was outside this Git verification. |
| Permanent local checkout | The local main worktree, three tracked modifications, five untracked files and both stashes were preserved. The known demo-page conflict was left for a separately authorized task. |

No deployment, rebuild, production data change, runtime configuration change or pilot shutdown occurred. The G5.3 approval gate remains pending.
