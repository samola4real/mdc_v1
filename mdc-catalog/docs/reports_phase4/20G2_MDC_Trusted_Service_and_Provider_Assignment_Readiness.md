# Task 20G.2 — Trusted-service and provider assignment readiness

**Status — Ready for an isolated design and verification decision. Operational trusted access remains gated.**

The standard MaaSAI frontend has a verified Keycloak session and a read-only same-origin relay. G4.1 serves public filters and discovery. Provider detail, offering detail, provider offering lists and dry-run validation use the backend's trusted lifecycle authentication. Keycloak login by itself establishes neither trusted workload access nor provider ownership. Task 20G.2 would supply those two independent pieces while retaining restricted API v2 and publication denial.

## Recommended scope

| Boundary | Proposed behavior |
| --- | --- |
| Standard frontend | Continue using the existing Keycloak client. Keep Consumer discovery and the public Option B presentation on the public-read route. The browser sends the existing Keycloak access token only to the same-origin app. |
| Identity and assignment | On each protected operation, verify the pinned issuer, approved client and audience policy, token validity, and server-derived roles. Use the verified issuer and subject as the assignment key. Resolve that key through an owner-approved server-side assignment source to an active tenant and exact canonical provider ID. Record grant, expiry and revocation without publishing subjects or account details. |
| Trusted workload | Prefer an existing owner-approved server-side intermediary that can confine its managed bearer to the exact read/validation operations below. If there is no suitable intermediary, approve a scoped read/validation credential capability or a narrow intermediary before any credential handoff. A generic existing lifecycle bearer is broader than an independently scoped read credential. G4.1's disabled publication, SELECT-only database identity and independent Graph Store write barrier remain required even with an allowlisted server path. |
| Provider access | Require the assigned provider for provider detail and its exact offering list. For individual offering detail, establish the exact owning provider server-side and confirm response identity before returning data. An offering ID prefix is insufficient proof of ownership. For dry-run validation, verify the bound provider and its offering scope in the submission. Treat validation as non-mutating and keep operational registration disabled. |
| Admin access | Use an explicitly approved administrator identity or role source. Preserve exact-ID provider lookup, verify the offering's parent and return only the agreed restricted v2 representation. A browser-selected role and caller-supplied actor or tenant fields confer no privileges. Admin mutations stay unavailable. |
| Transport and evidence | Permit only GET provider detail, GET provider offerings, GET offering detail and POST provider publication validation. Pin the approved HTTPS origin, follow no redirects, use a short timeout and no-store, and preserve the original scoped strong ETag where returned. Derive the actor from the verified principal, use a stable pseudonym, and keep bearer material out of browser assets, logs and evidence. Maintain separate API versions and fail closed on ambiguous identities or responses. |

The accepted backend checks the service bearer in **Authorization** and accepts **X-MDC-Actor-Id** for actor attribution. The latter is not ownership evidence. The relay or approved intermediary must establish ownership before the response reaches the browser. Confirm custody and revocation for the exact target and runtime, including build/runtime separation. The earlier G4.1 artifact-specific credential exception applies only to its accepted artifact. Preserve the existing Vercel protection and the public aliases.

## Information needed for an isolated proof

1. **MDC and IAM owners** approve the assignment source, canonical tenant/provider identifiers, expected Keycloak issuer/client/audience and role source, and the accountable approver and backup for assignment changes. Use two authorized test accounts with separate synthetic assignments and one named administrator. An unassigned account and a revoked assignment must also be exercised.
2. **Credential custodian** identifies the approved intermediary or narrowly scoped service credential, its exact endpoint, permitted operations, expiry, rotation and emergency revocation. Verify that no deployment bypass, writer credential or recovery credential is inherited. Where the accepted platform lacks route-level credential scope, record the supported intermediary or minimum separately approved backend requirement instead of sharing the current lifecycle bearer.
3. **Infrastructure owner** approves the isolated test destination and synthetic data before provisioning. Verify the destination has no operational write route. Preserve the reusable Task 20F environment and its data.

## Focused acceptance after authorization

| Test family | Expected outcome |
| --- | --- |
| Assigned Provider A | Reads Provider A, its list and an exact owned offering. Submits a valid dry-run declaration with no provider, offering, audit, outbox, lease or graph writes. |
| Cross-provider or cross-tenant access | Provider A cannot read or validate Provider B, including an offering whose ID shares A's prefix. Unassigned, revoked, ambiguous and mismatched accounts fail closed. No unrelated protected response reaches the browser. |
| Admin and Consumer | Named Admin can perform exact-ID trusted lookup. An ordinary Provider or Consumer cannot assume Admin access by changing the UI role or request headers. Consumer public discovery continues independently. |
| Trusted ingress and failures | Unauthenticated and missing-scope callers fail. Wrong issuer, audience, session, actor, target, verb and ownership fail. A service timeout has a clear unavailable state. Secrets and actor credentials never enter the browser payload or persisted frontend logs. |
| Representation and non-mutation | Restricted v2 registry and gear-quality rules remain active. Exact trusted record identity, cache policy and strong ETags pass. Existing strict Module 4 discovery and v1 public reads continue. All six lifecycle mutations are denied in both versions, and isolated PostgreSQL and Fuseki fingerprints match before and after the proof. |

Ask for the three scoped approvals together after the responsible owners identify the actual credential mechanism, assignment authority and isolated targets. This preparation grants no operational access and establishes no Marketplace authorization. Operational publication and the protected writer plan remain governed by the separate G4.2 gates.

[Accepted Marketplace developer package](../contracts_v2/Marketplace/revisions/G42-R2/README.md) · [G4.2-R2A security decision](https://github.com/samola4real/mdc_v1/blob/ff67e1a469bde6870971b42c3966a8648eff0a05/mdc-catalog/docs/reports_phase4/G4_2_R2A_MDC_Independent_Writer_Security_Report.md)
