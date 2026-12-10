# Task 20G.3 — Protected hosted frontend readiness proposal

**Status — Proposal for separate approval.** The current local standard frontend remains the verified Task 20G.1-R1 reference. Task 20G.2 supplies isolated verification. Hosted execution and actual Marketplace authorization require separate decisions.

## Smallest hosted review scope

| Decision | Proposal |
| --- | --- |
| Frontend target | Prefer a dedicated unlinked review project such as mdc19/maasai-mdc-v2-frontend-review. First verify named access, available included capacity and applicable plan eligibility. Reuse an existing review target only after proving that its repository linkage, environment, aliases and protection are independent of operational services. |
| Deployment protection | Establish Vercel Authentication for every generated hostname before upload. Give named reviewers least-privilege access. A Production-classified initial artifact on an empty dedicated project requires a separate explicit staging exception. Use no public alias, share token or project-wide protection bypass. |
| First hosted functionality | Standard Keycloak sign-in, public restricted v2 discovery and PDF, and availability indicators. Confirm the deployed relay permits only the approved read surface. Leave provider publication and all six lifecycle mutations disabled in both contracts. |
| Trusted feature review | Separately approve the named server intermediary, verified workload identity, active assignment authority and exact synthetic catalogue target. Use read and dry-run validation scope only. Keep the approved live discovery alias independent. |
| Keycloak callback and roles | The IAM owner verifies the exact protected frontend URL, login and logout redirect allowlists, web origin, client, audience and signed role source. Any required Keycloak configuration change is a separate approval. Keep the real issuer pinned and require the approved hosted audience. |
| Credentials and build | Use the existing locked frontend package baseline. Pin and record the Node and build artifact identity. Exclude operational variables, privileged credentials and synthetic issuer fixtures from build inputs and browser assets. Verify runtime isolation and artifact-specific OIDC evidence independently before considering a trusted runtime credential. |

The owner must approve the exact project, reviewer list, included capacity, expiry and callback host. Confirm current plan eligibility and zero additional cost for this review. A prior staging exception applies only to its approved project and artifact.

## Verification and closeout

1. Confirm anonymous and incorrectly authorized access is denied on the exact artifact and all its generated hostnames. Verify named reviewers can reach the protected frontend without a bypass grant.
2. Use real authorized Keycloak sign-in, callback and sign-out. Verify an invalid audience or unexpected role claims fail closed and that unrelated client role claims provide no additional access.
3. Exercise strict restricted v2 Module 4 discovery, registry fields, PDF and v1 continuity on the approved read target. Verify both production backend aliases and the local Task 20G.1 frontend.
4. In a separately approved synthetic trusted release, exercise two verified provider assignments, a denied cross-provider and prefix-overlap offering, explicit Admin access, revoked or unassigned accounts, and non-mutating validation. Check scoped strong ETags, response identity, no caching and the actual PostgreSQL and Fuseki fingerprints. Verify all six lifecycle mutations in both versions are denied.
5. On a failed gate, close access to the review artifact or restore the previous protected frontend artifact. On closeout, retire only the task-specific scope, named access and credentials according to the agreed expiry. The operational read backend, Task 20F environment and local standard application remain independent.

## Inputs for an approval packet

- Owner-approved review project and candidate source, reviewer identities, exact protected hostname and expiry.
- MaaSAI IAM confirmation of client, callback and origin handling, and an approved authority for provider bindings and technical administrator permissions.
- For trusted features, exact synthetic ingress and credential scope, custody, revocation and evidence from the [Task 20G.2 verification report](20G2_MDC_Trusted_API_Integration_and_Isolated_Verification_Report.md).
- Marketplace developer confirmation of authenticated workload identity, organization-to-provider binding, tenant and offering ownership, and authorization test evidence for any actual Marketplace use.

This proposal authorizes no hosted upload, protection change, identity configuration change, credential creation or operational activation.
