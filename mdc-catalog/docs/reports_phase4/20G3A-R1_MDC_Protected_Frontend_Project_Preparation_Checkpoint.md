# Task 20G.3A-R1 — Protected frontend project preparation checkpoint

**10 December 2026 · Empty protected project verified.**

**Hosted execution paused by the owner pending IAM confirmation.** The empty protected project is retained for Task 20G.3A. [Owner decision and roadmap](20G_MDC_Standalone_Frontend_and_Backend_Readiness_Record.md)

The owner accepted the usage evidence at `d705ed8c98cd9731543794c176fac171453c0134` and confirmed that this seven-day, owner-only review is for non-commercial research, technical verification and demonstration. This is the owner's confirmation under the existing Hobby plan. [Accepted preflight](20G3A_MDC_Protected_Hosted_Frontend_Preflight_Report.md) · [Vercel Hobby terms](https://vercel.com/legal/terms#4-hobby-plan)

| Gate | Actual result |
| --- | --- |
| Project and hostname | Created the empty `mdc19/maasai-mdc-v2-frontend-review` project, ID `prj_2ECqLqvPD34d5jzqRvII8EFY2Q0V`. Vercel's domain API verified `maasai-mdc-v2-frontend-review.vercel.app` and confirmed its assignment to that exact project. It is the only assigned domain. Public HTTPS returned 404 while the project had zero deployments. |
| Protection and reviewer | Vercel Authentication is enabled with All Deployments. Project metadata shows zero automation bypass grants and no protection exceptions, password protection, trusted IPs, trusted sources or OPTIONS allowances. The team inventory returned one confirmed member, owner `samola4real-6623`. Afolaranmi Samuel Olaiya is the sole named reviewer. Signed-in access to the application will be checked after upload. |
| Build and runtime configuration | Next.js preset, Node 22.x, `npm ci`, and `node --version && npm --version && npm run build`. Vercel system metadata is enabled for the relay's `VERCEL=1` check. Project OIDC is disabled. Hosted build/runtime behavior can be verified only on the deployed artifact. |
| Credential and project isolation | Project has no Git link, no connector bindings, no team integration configurations, zero project environment variables, and zero linked shared environment variables. Both undecrypted environment inventories completed with no next page. No protected service credential, provider identity assignment or operational configuration was added. |
| Cost and review window | Expenditure for preparation was **$0**. Accepted owner dashboard evidence showed 3,022 of 1,000,000 invocations, 22m 34s of 4h active CPU, 9.2 of 360 GB-hours memory, about 3,300 CDN requests, 8.6 MB Fast Data Transfer and 4.33 MB Fast Origin Transfer. The preflight separately recorded the build inventory. The seven-day window begins when the exact accepted artifact reaches READY. |
| Operational continuity | Both stable backend aliases still point to `dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn`. Localhost:3000 returned HTTP 200 on the accepted 20G.1-R1 build `CeZ2rQnzt7sYGldE2N5Ag`. Existing deployments, Task 20F, Keycloak, Marketplace, PostgreSQL, Fuseki and main were preserved. |

## Request for the MaaSAI Keycloak administrator

Please confirm the following settings for the dedicated, protected MDC frontend review. The verified application origin is **https://maasai-mdc-v2-frontend-review.vercel.app**. Use the existing public client `myClient` in the `MAASAI` realm with issuer `https://login.maasai-srv.cigip.upv.es/realms/MAASAI`. The app uses authorization code flow with PKCE S256. Preserve existing client settings and allowed origins outside this scope.

**Valid Redirect URIs**

- `https://maasai-mdc-v2-frontend-review.vercel.app/`
- `https://maasai-mdc-v2-frontend-review.vercel.app/demo`
- `https://maasai-mdc-v2-frontend-review.vercel.app/demo/consumer-search`
- `https://maasai-mdc-v2-frontend-review.vercel.app/demo/provider`
- `https://maasai-mdc-v2-frontend-review.vercel.app/demo/admin-audit`

**Web Origins** and **Valid Post Logout Redirect URIs**

- Web Origin `https://maasai-mdc-v2-frontend-review.vercel.app`
- Post-logout redirect `https://maasai-mdc-v2-frontend-review.vercel.app`. The app passes `window.location.origin` without a trailing slash. Please confirm that Keycloak accepts this exact value.

Please confirm the exact MDC audience issued in the access token's `aud` claim, `azp=myClient`, and one signed role source for the three approved role grants. Reply with `client` for `resource_access.myClient.roles` or `realm` for `realm_access.roles`, and confirm that the named reviewer holds the authorized Consumer, Provider and Admin grants. Use exact URLs and omit wildcards. Do not send tokens, secrets or user claims. [Keycloak JavaScript adapter requirements](https://www.keycloak.org/securing-apps/javascript-adapter)

## Upload gate

After the IAM administrator confirms the five callbacks, web origin, logout redirect, exact audience and single role source, verify the confirmed settings before uploading the exact source `fd8e28b451fa7ec050ab43311c0c7ff364eb85a2` once. The existing preflight defines the deployment inputs, including the verified hostname for `MDC_HOSTED_ORIGIN`, and the focused hosted acceptance matrix. This checkpoint performed no upload or IAM change. Operational provider publication remains disabled in both API versions and restricted gear quality remains in force. [Deployment configuration and acceptance](20G3A_MDC_Protected_Hosted_Frontend_Preflight_Report.md)
