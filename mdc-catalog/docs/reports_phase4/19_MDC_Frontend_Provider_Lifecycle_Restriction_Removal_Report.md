# Task 19 — Frontend provider lifecycle restriction removal

**30 November 2026 · Isolated release verification passed.**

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
