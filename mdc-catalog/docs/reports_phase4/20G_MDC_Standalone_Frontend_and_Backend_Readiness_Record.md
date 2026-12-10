# MDC standalone frontend decision and backend readiness

**Owner decision · 10 December 2026**

Retain the standalone MDC frontend, MaaSAI Keycloak sign-in, and Consumer, Provider and Admin interfaces for independent testing, technical administration and demonstration. The Marketplace is the primary operational interface and uses the published MDC APIs exclusively. Keycloak administration, organizational onboarding, tenant membership and Marketplace user-to-provider association remain externally managed.

## Hosted frontend roadmap

| Task | Current status and resume condition |
| --- | --- |
| 20G.3A protected frontend review | Hosted execution paused pending IAM confirmation of the five exact callbacks, web origin, logout redirect, audience and single signed role source. Preserve the existing empty protected project `mdc19/maasai-mdc-v2-frontend-review` and its verified hostname. The seven-day window begins when the approved artifact reaches READY. [Project checkpoint and IAM request](20G3A-R1_MDC_Protected_Frontend_Project_Preparation_Checkpoint.md) |
| 20G.3B hosted trusted-read verification | Retained and paused. Reuse 20G.2 and the synthetic provider and Admin acceptance matrix. Hosted execution requires the IAM gate and separate approval of the exact isolated target, trusted intermediary, assignment authority and disposable read/validation credential. [Hosted proposal](20G3_MDC_Protected_Hosted_Frontend_Readiness_Proposal.md) |
| 20G.4 | Retained in the roadmap. Hosted execution remains paused pending IAM confirmation and its applicable task-specific approvals. |

## Independent backend release readiness

| Gate | Accepted evidence and remaining decision |
| --- | --- |
| Live read service | Keep G4.1 `dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn` on both operational aliases. Retain the restricted v2 gear-quality profile, independent read-only PostgreSQL and Graph Store controls, and disabled publication in both API versions. |
| Lifecycle and recovery candidate | Carry forward exact source `72d0a83610fefb9429eac2f508b048b4f6b932c2` and the accepted six isolated lifecycle and recovery paths. Keep recovery tied to the original publication ID. After a persisted v2 mutation, use v2-compatible forward repair. [G4.2-R1 implementation and evidence](https://github.com/samola4real/mdc_v1/blob/86db6e29f291acc2f89fb7b67522de802d018f2d/mdc-catalog/docs/reports_phase4/G4_2_R1_Restricted_V2_Lifecycle_Implementation_Report.md) |
| Writer isolation | Carry forward the 28 isolated Fuseki ACL checks and the separate protected writer design. Operational changes require approval of the dedicated PostgreSQL and default-graph identities, mandatory route filter, alternate-ingress controls and recovery path. Verify the actual hosted artifact, credential isolation and current catalogue revision before any activation decision. [G4.2-R2A writer security and rollback proposal](https://github.com/samola4real/mdc_v1/blob/ff67e1a469bde6870971b42c3966a8648eff0a05/mdc-catalog/docs/reports_phase4/G4_2_R2A_MDC_Independent_Writer_Security_Report.md) |
| Joint Marketplace acceptance | Use Marketplace Developer Package 2.0.2-G4.2-R2. Await an actual staging workload identity, named reviewer, and partner evidence for actor attribution, tenant/provider and offering ownership, administrator permissions and direct-access denial. Require separate approval of the synthetic environment and run the joint matrix through the actual intermediary. Revalidate availability and expiry of any proposed reused staging resource. [Developer package and acceptance matrix](https://github.com/samola4real/mdc_v1/blob/a64a3508bed310826b578e5949d39a2f69077660/mdc-catalog/docs/contracts_v2/Marketplace/revisions/G42-R2/README.md) |

The backend evidence review is independent of the standalone frontend IAM request. The accepted isolated evidence remains the baseline. Operational writer provisioning, deployment and publication activation remain separately gated. This checkpoint is documentation-only. It preserves the standalone and local demo environments, deployed artifacts, data, credentials and security controls.
