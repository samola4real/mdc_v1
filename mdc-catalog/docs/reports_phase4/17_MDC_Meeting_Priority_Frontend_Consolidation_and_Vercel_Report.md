# Task 17 — Meeting-priority frontend consolidation and hosted demo

**30 November 2026 · LOCAL DEMO READY · HOSTED BLOCKED (local fallback).**

Open [http://localhost:3003/demo](http://localhost:3003/demo) and sign in with an approved MaaSAI account. The Task 17 loopback server is running. The existing port 3000 application remains available.

To restart the Task 17 demo using the prepared worktree and dependencies, run:

```powershell
Set-Location "$env:TEMP\mdc-task17\mdc-catalog\demo-frontend"
npm run dev -- --hostname 127.0.0.1 --port 3003
```

## Consolidation and API connection

Frontend implementation `f177882ad0d12abbc11bbde8ed6e40a26d6f426a` is on `phase4/task17-frontend-production-demo`. The branch includes the accepted Stage 1B (`30a0b10`), 16C (`e1fa192`), 16D (`aa99911`), 16E (`85cbe66`) and Stage A (`ff025fd`) ancestry, including the 16C/16D integration (`1272d2a`). It starts after Stage B promotion evidence `a2a9d20`. The isolated worktree preserved the permanent checkout, ignored environment, untracked logo and both stashes.

The server-side `/api/mdc` relay sends all allowlisted methods to `https://maasai-mdc-v1.vercel.app`. It retains Keycloak signature, issuer, expiry, subject, authorized-party and configured audience and role checks, with UserInfo confirmation under the existing loopback session policy. The relay forwards only the upstream content and conditional headers. The disposable ID and Admin-only provider deletion checks are unchanged. Both stable backend aliases resolved to accepted Stage B deployment `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh`.

The accepted Consumer form sends strict mode for technical and certification searches. Selecting a material or process preference explicitly sends lenient mode and retains mandatory technical and certification criteria. The form, evidence and PDF use the existing UI and contract 1.0.

## Signed-in demo checks

| Area | Meeting walkthrough and observed result |
| --- | --- |
| Provider | Select **Update Existing Provider** and load `mdc_stage1b_accept_20261126_a`. The provider and both current offerings appeared, and exact provider and offering reads returned strong ETags. The Provider screen offered no Delete provider action. In **Register New Provider**, a fresh draft returned HTTP 200 from **Validate publication** and enabled the registration action. Verification ended at validation. |
| Consumer | Enter **Gear → Spur gear → Module 4** with preferences blank. Strict search returned Tasowheel only. Clear Module, select **Steel** and **Titanium**, then search again. Explicit lenient search returned Tasowheel and Precipart. Tasowheel showed Steel confirmed and Titanium unconfirmed. All eight published certification options appeared. Expanding Tasowheel loaded its exact provider and offering data, and **Download Offering** produced a valid 61,283-byte PDF. [Consumer screenshot](assets/task17-frontend-production-demo/consumer-offering.png) |
| Admin | Both availability cards reported Available. The four tiles showed three part families, six materials, 15 processes and eight certifications. Loading Tasowheel and using **View provider** listed its gear and shaft offers. The protected provider had no Delete provider action. [Admin screenshot](assets/task17-frontend-production-demo/admin-dashboard.png) |
| Access and transport | Consumer selection could not open Admin. Live loopback probes returned 401 for anonymous and invalid-token requests, 403 for a foreign origin, 404 for an unlisted route and 405 for an unsupported method. Mocked relay tests covered signed cross-role denial, exact ETags and stripping incoming credentials. Browser traffic used only the same-origin relay for MDC, with zero catalogue mutation requests. |

All **98 frontend regression tests** passed. Targeted relay and Consumer-criteria lint passed with no warnings. `next build` compiled and generated all 20 static pages with the existing layout lint and Browserslist notices. [Sanitized verification evidence](assets/task17-frontend-production-demo/verification.json)

## Hosted prerequisite

The Vercel `mdc19` team had only the backend project. Keycloak realm `MAASAI`, client `myClient`, returned HTTP 400 with an invalid redirect for the proposed `https://maasai-mdc-frontend.vercel.app/demo`. The localhost callback was accepted by Keycloak, and the signed-in browser completed the local flows. Hosted staging stopped before project creation.

A hosted release requires an approved exact HTTPS test hostname in a separate frontend project, valid Keycloak callback URLs for the entry pages used at that hostname, its exact web origin and logout redirect, and a confirmed hosted token audience and role claim source. The relay will then need the prompt's explicit HTTPS host policy and hosted authorization tests before it can serve remote traffic. The current localhost policy uses signed roles and UserInfo. The accepted Keycloak refresh handling remains in use locally.
