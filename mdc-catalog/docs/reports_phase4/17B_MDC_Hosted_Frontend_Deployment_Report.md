# Task 17B — MDC hosted frontend deployment

**1 December 2026 · FRONTEND DEPLOYED — KEYCLOAK ACCEPTANCE PENDING — BACKEND UNCHANGED**

| Item | Observed result |
| --- | --- |
| Frontend project | `mdc19/maasai-mdc-frontend`, `prj_5RlBrEdmKkRdsCcvAt1SRfX0jWjh`, Next.js, frontend subtree uploaded as project root, no Git link |
| Protected deployment | `dpl_3ZRjFCKRRtgn9q4e76gd3XXbhja6`, READY, Production target staged with zero assigned aliases. [Open in Brave](https://maasai-mdc-frontend-oxbjnk60f-mdc19.vercel.app/demo) |
| Stable frontend domain | `https://maasai-mdc-frontend.vercel.app` belongs to the project and returned 404 while the deployment remains staged. The team alias also returned 404. |
| Source | `df25b2e5a5175764064b9d2a06a246e3919b0fb7` from the consolidated frontend. Source archive SHA-256 `3a8d354eda078ebae288e7842dd30871b02d8ef78c5e14f3dbf9c494137d0df3`. |
| Checks | 18 focused relay tests, targeted lint and the local and Vercel production builds passed. Next.js 15.5.29 replaces unsupported 14.0.3. The build retained existing layout and lint dependency warnings. |

[Next.js support policy](https://nextjs.org/support-policy) · [Next.js 15.5.29 release](https://github.com/vercel/next.js/releases/tag/v15.5.29) · [Vercel Standard Protection](https://vercel.com/docs/deployment-protection)

The generated `/demo`, `/config.js` and `/api/mdc/health` returned Vercel Authentication redirects to anonymous callers. Vercel confirmed the compiled demo pages and relay. The local Vercel CLI session had no team access, so authenticated page and asset delivery and hosted application-level HTTP responses remain pending. The signed-token fixture suite verified the exact hosted HTTPS origin, invalid-token and role denials, fail-closed missing identity policy, unlisted routes and pinned Production forwarding. Localhost `/demo` returned 200 and anonymous relay health returned 401. The running local server and its installed dependencies were preserved. A future local dependency refresh can use the updated lockfile.

## Keycloak administrator request

The unauthenticated authorization request for `/demo` returned HTTP 400 with `invalid redirect_uri` on both the generated and stable names. On realm `MAASAI`, client `myClient`, approve these exact callback URLs for the protected demo:

- `https://maasai-mdc-frontend-oxbjnk60f-mdc19.vercel.app/`
- `https://maasai-mdc-frontend-oxbjnk60f-mdc19.vercel.app/demo`
- `https://maasai-mdc-frontend-oxbjnk60f-mdc19.vercel.app/demo/provider`
- `https://maasai-mdc-frontend-oxbjnk60f-mdc19.vercel.app/demo/consumer-search`
- `https://maasai-mdc-frontend-oxbjnk60f-mdc19.vercel.app/demo/admin-audit`

Set the web origin and post-logout redirect to `https://maasai-mdc-frontend-oxbjnk60f-mdc19.vercel.app`. The app uses the current page URL for login and the origin for logout. Confirm or issue the dedicated MDC frontend audience in the access token `aud` and confirm where Provider, Consumer and Admin roles are signed. The frontend Production environment then needs `MDC_KEYCLOAK_AUDIENCE` set to that confirmed audience and `MDC_KEYCLOAK_ROLE_SOURCE` set to `client` for `resource_access.myClient.roles` or `realm` for `realm_access.roles`. Stage a protected deployment carrying those confirmed settings and register its exact hostname if it changes. The accepted frontend pins the exact generated Vercel hostname, with a server-only `MDC_HOSTED_ORIGIN` override available for an explicitly approved Vercel origin. If access to system metadata is unavailable, the relay rejects hosted requests. The CLI inspection and requested broad system-variable setting were unavailable, so no change to system-variable exposure was applied.

Use a Vercel account with access to the project to open the protected URL in Brave. After the administrator and environment settings are in place, use the existing MaaSAI GitLab sign-in and verify Consumer discovery, Provider lookup and Admin health with the roles assigned to your account.

## Preservation and consolidation

Both backend Production aliases remained on `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` at their original timestamps. R3 remained Ready. Stable Production health and catalogue filters returned HTTP 200 with contract 1.0 and eight certifications. No catalogue mutation was sent. Before the ordinary main push, GitHub reported zero webhooks, Actions workflows or blocking branch rules, and Vercel reported zero linked projects or repository connections. The permanent checkout uses the same main history and keeps its pre-existing local changes, stashes, configuration and installed dependencies.
