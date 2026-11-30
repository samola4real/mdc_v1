# Task 19 — Frontend provider lifecycle restriction removal

**30 November 2026 · TASK 19 COMPLETE — MAIN AND LOCAL FRONTEND CONSOLIDATED — BACKEND UNCHANGED.**

## Precision Works findings

On the previous signed-in frontend, Precision Works loaded with the read-only banner and two literal `false` Actions cells. The prefix gate treated a valid provider ID as ineligible for edits, and the PrimeReact cell template returned boolean false for both offerings. The old frontend’s exact provider, offering list, gears and shafts requests all returned 200. Both exact offering details and the provider detail had strong ETags.

The reported “Record could not be loaded” toast did not recur when opening either offering in the unchanged frontend or during the verified Task 19 walkthrough. That toast remains the genuine read-error path. No backend, request mapping or error-suppression change was needed for the reproduced defects. [Before evidence](assets/task19-provider-lifecycle/before-ui.json)

## Frontend changes

Provider IDs now use canonical lower snake case up to 255 characters. Offering IDs use the same syntax up to 512 characters. An explicitly supplied new offering ID starts with its owning provider ID. Lookup, editing and Admin deletion are available for all valid registered identities, including existing IDs that use the former prefix. The offering list and exact detail still verify ownership. An ineligible Actions cell returns an empty value.

The local demonstration grants role-wide management to signed-in Provider and Admin users. It has no per-user tenancy policy. Only Admin can delete providers, while Consumer access remains read-only. The relay pins stable Stage B, verifies Keycloak roles and forwards no identity credentials upstream. It retains strong ETags, 412 and 428 recovery, permanent-deletion confirmations and exact receipt read-back.

## Pre-cutover verification

- **68 focused lifecycle tests and 100 frontend tests passed.** Targeted lint passed. The isolated production build compiled all demo pages with the existing layout lint and Browserslist notices.
- Signed-in Provider and Admin verified Precision Works, Tasowheel and Precipart. Both Precision Works offerings opened with strong ETags and editable drafts. Add offering and permitted delete actions were available. The two deletion confirmation dialogs were cancelled, with zero catalogue write requests.
- A fresh provider ID without the former prefix passed canonical signed-in validation with HTTP 200. No provider was registered.
- Consumer strict Module 4 and lenient Steel + Titanium passed against the current shared catalogue. The Consumer Admin page guard and anonymous, invalid-token and foreign-origin relay denials passed. Use of any current offering count depends on the shared catalogue.

[Isolated browser evidence](assets/task19-provider-lifecycle/isolated-ui.json) · [Provider Actions](assets/task19-provider-lifecycle/provider-actions.png) · [Admin Actions](assets/task19-provider-lifecycle/admin-actions.png)

The GitHub and Vercel safety gate was verified before consolidation. The Production project had no Git link, deploy hook or connected CI trigger. GitHub reported no repository webhooks, Actions workflows or blocking rules on main. Both stable aliases resolved to Stage B deployment `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh`.

## Permanent cutover and consolidation

GitHub main and the permanent checkout fast-forwarded to the verified implementation commit `65a74b9ea228d836332ee9568b37eacb30166c9d`. The permanent checkout built successfully using its existing dependencies and configuration. The final report is a documentation-only fast-forward from that implementation.

The previous port 3000 listener belonged to the isolated Task 16F frontend. The cutover replaced only that listener with the updated frontend from the permanent checkout, bound to `127.0.0.1:3000`. Port 3003 remained available throughout and was retained as fallback. The temporary port 3001 harness was stopped after acceptance.

The signed-in port 3000 check verified Provider management for Precision Works, Tasowheel and Precipart, both Precision Works offering editors, a nonmutating registration validation, strict and lenient Consumer discovery, and Admin availability and delete controls. Both deletion confirmations were cancelled and zero catalogue write requests were sent. Anonymous and invalid-token relay requests returned 401. Foreign-origin and invalid-ID requests returned 403 and 404. [Permanent browser evidence](assets/task19-provider-lifecycle/permanent-ui.json)

The permanent checkout retained all five local changes, including the logo and incident report, plus the environment file, dependency directory and both stashes. Byte comparisons matched the pre-task snapshot. Both Production aliases continued serving `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` with the original build timestamps. R3 stayed Ready, and Vercel listed zero new deployments. Stage B health, eight certification filters and read-only discovery passed after consolidation. [Cutover and preservation evidence](assets/task19-provider-lifecycle/cutover.json)

Open [http://localhost:3000/demo](http://localhost:3000/demo). To restart the permanent frontend when port 3000 is free, use:

```powershell
Set-Location "$env:USERPROFILE\Desktop\mdc_v1\mdc-catalog\demo-frontend"
npm.cmd run dev -- --hostname 127.0.0.1 --port 3000
```
