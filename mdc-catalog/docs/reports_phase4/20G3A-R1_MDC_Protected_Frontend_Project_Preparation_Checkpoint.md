# Task 20G.3A-R1 — Protected frontend project preparation checkpoint

**10 December 2026 · Usage headroom evidenced. Provisioning awaits review eligibility confirmation.**

The owner accepted the preflight at `a53b7bc429dba030ac4f9c1c61239f21f2dc18dc` and authorized one protected review of candidate `fd8e28b451fa7ec050ab43311c0c7ff364eb85a2`, subject to current Hobby usage headroom and eligibility. The seven-day window begins when the isolated artifact reaches READY. [Accepted preflight](20G3A_MDC_Protected_Hosted_Frontend_Preflight_Report.md)

| Gate | Actual result |
| --- | --- |
| Plan and account | Authenticated Vercel team metadata confirms active Hobby on `mdc19` and a confirmed owner session. Vercel includes All Deployments protection on Hobby. [Hobby plan](https://vercel.com/docs/plans/hobby) · [All Deployments protection](https://vercel.com/docs/deployment-protection#all-deployments) |
| Current runtime and transfer headroom | The owner's Vercel Usage screenshots through 10 December show **3,022 / 1,000,000** invocations, **22m 34s / 4h** active CPU, **9.2 / 360 GB-hours** memory, approximately **3,300 / 1,000,000** CDN requests, **8.6 MB / 100 GB** Fast Data Transfer and **4.33 MB / 10 GB** Fast Origin Transfer. The included limits leave ample headroom for the owner-only review. These are owner-provided dashboard observations. [Hobby included usage](https://vercel.com/docs/plans/hobby) |
| Build capacity and cost | The authenticated 30-day deployment inventory returned **20 visible records** with no next page, including 18 READY and 2 ERROR, and no active build. At the documented 45-minute build cap, those listed records account for at most 15 hours of build time if each used one full build. This estimate covers the visible records. The billing API supplied no metered build total. Hobby includes the Basic build machine and the review authorizes one build. Actual expenditure for this checkpoint was **$0**. [Vercel build limits](https://vercel.com/docs/limits#build-time-per-deployment) · [Basic build pricing](https://vercel.com/docs/builds#pricing) |
| Review eligibility | Vercel's Hobby terms limit use to personal or non-commercial use. This specific owner-only review awaits an owner attestation or Vercel confirmation. The earlier G1 eligibility decision covered a separate staging activity. [Vercel Terms of Service, Hobby Plan](https://vercel.com/legal/terms#4-hobby-plan) |
| Project and hostname | The exact authenticated project lookup for `mdc19/maasai-mdc-v2-frontend-review` returned HTTP 404 `not_found`. No project was created. `maasai-mdc-v2-frontend-review.vercel.app` remains the proposed hostname. Assignment, protection, OIDC, system metadata and environment binding checks are pending creation. |

## Next authorized step

Once both Hobby gates are evidenced, create the exact empty project through the authenticated Vercel API with the Next.js preset, All Deployments authentication and OIDC disabled. Only on that project, select Node 22.x, verify automatic system metadata is enabled for the relay's `VERCEL=1` check, and read back protection and the assigned hostname. Verify zero deployments, no Git connection, zero bypass grants and exceptions, and zero project or shared operational credential bindings. The sole reviewer remains Afolaranmi Samuel Olaiya using the existing Vercel owner account. [Create Project API](https://vercel.com/docs/rest-api/projects/create-a-new-project) · [Project settings API](https://vercel.com/docs/rest-api/projects/update-an-existing-project)

## Draft IAM request pending hostname assignment

For realm `MAASAI`, issuer `https://login.maasai-srv.cigip.upv.es/realms/MAASAI` and existing public client `myClient`, confirm the following once Vercel has assigned the hostname. The examples below use the proposed origin. Substitute the confirmed exact origin if Vercel assigns a different name.

- Valid Redirect URIs
  - `https://maasai-mdc-v2-frontend-review.vercel.app/`
  - `https://maasai-mdc-v2-frontend-review.vercel.app/demo`
  - `https://maasai-mdc-v2-frontend-review.vercel.app/demo/consumer-search`
  - `https://maasai-mdc-v2-frontend-review.vercel.app/demo/provider`
  - `https://maasai-mdc-v2-frontend-review.vercel.app/demo/admin-audit`
- Web Origin and post-logout redirect `https://maasai-mdc-v2-frontend-review.vercel.app`. Confirm the exact root serialization expected by the provider for logout.
- Confirm authorization-code flow with PKCE S256, the exact approved audience in access-token `aud`, and one role source for Consumer, Provider and Admin. Use `client` for `resource_access.myClient.roles` or `realm` for `realm_access.roles`. Confirm the named reviewer holds the necessary grants.
- Preserve existing IAM entries and use exact URLs. Obtain the IAM administrator's confirmation of all settings before uploading the candidate. [Keycloak JavaScript adapter](https://www.keycloak.org/securing-apps/javascript-adapter)

The preceding preflight showed HTTP 400 for all five proposed callbacks. This checkpoint performed no upload or IAM change and repeated no implementation tests. Production, the existing hosted frontend, Task 20F, localhost:3000 and the operational data were untouched. Provider publication remains disabled and the restricted gear-quality profile stays in force.
