# Task 20F-R1 — MDC v2 local frontend refinement

**Outcome** — Verified on the isolated localhost demo. Owner visual acceptance remains open.

| Item | Verified value |
| --- | --- |
| Starting frontend and runbook | 396ff9f and 1b17917 |
| Final frontend source | 476e5a3688868c12150790afbc892b33daef53b2 |
| Running Next.js build | YewYFCwhGuLMW2A05aMG6 at [localhost:3000/demo](http://localhost:3000/demo) |
| Unchanged isolated backend | 72d0a83610fefb9429eac2f508b048b4f6b932c2 |
| Runtime targets | PostgreSQL and Fuseki mdc20f_demo. Only the task ingress binds 127.0.0.1:3000. |

## Frontend changes

- **Consumer** uses compact part selectors, collapsible registry sections, grouped dimensional axes and mutually exclusive exact/range entry. Display labels retain registry units. Option B results identify each eligible offering, display evidence from its returned projection and distinguish absent evidence from the overall eligibility decision. Published capabilities, PDF download and the informational contact action remain available.
- **Provider** opens the assigned provider automatically and shows the registration form only after the assigned record is confirmed absent. Validation is separate from publication. Management uses an offering table, view and edit actions, field feedback, scoped strong ETags and publication receipts. Pending publication disables writes and retains the replay lock when the tab reloads.
- **Admin** puts availability and catalogue filter metrics above provider management. Those metrics count filter options. The availability checks do not attest to semantic synchronization. Provider status uses badges. Delete actions identify the affected provider or offering and require explicit confirmation. Backend protection of restricted evidence remains authoritative.

The implementation touches the local Consumer, Provider and Admin components, their presentation and registry helpers, scoped styles, and focused frontend tests. The non-demo component paths, backend, relay, database schema, contract, registries, ontology, matching and synchronization were preserved. The runtime swap replaced only the two task frontend containers and retained both previous frontend bundles. PostgreSQL, Fuseki, the graph gateway and backend container identities remained unchanged.

## Verification

On the exact final source, [the existing lockfile](../../demo-frontend/package-lock.json) and existing task dependency volume were used in a network-disabled Node 22 container. **109 passed, 0 failed, 0 skipped** with **node --test tests/*.test.mjs**. **NEXT_PUBLIC_MDC_LOCAL_DEMO=true npm run build** completed with 20 static pages and both relay endpoints. Existing layout hook and stylesheet warnings remain.

Browser checks used installed Brave in a disposable headless profile. The Consumer dark-mode review caught a low-contrast heading and notice. The first Admin pass also caught a missing local management mount after reordering. Both were corrected in the final build. Provider mutations, the positive combined-certification check and pending recovery ran before those presentation-only fixes, with the same Provider, relay and backend code. The final artifact was checked in Brave after the fixes.

| # | Acceptance check | Observed |
| --- | --- | --- |
| 1 | Consumer, Provider and Admin enrollment and navigation | All three opened their protected workflows using locally issued codes. |
| 2 | Spur gear Module 4 | One eligible synthetic spur offering. The comparison showed requested 4 and offered 1–8 mm. |
| 3 | No match | Module 99 displayed the no-eligible-offerings state. |
| 4 | Dynamic forms | Switching from Gear to Metal parts / Bracket replaced the gear controls with bracket controls and the dimensional group. |
| 5 | Exact and range validation | Opposing input controls disabled while a value was present. A minimum of 8 with a maximum of 4 displayed explicit feedback. |
| 6 | Provider validation and registration | Invalid flange limits showed field feedback. Validated input left the provider absent until registration, then opened management automatically. |
| 7 | Multiple offerings | The disposable provider held the primary and flexible bracket offerings. |
| 8 | Update and concurrency | A concurrent update changed the strong ETag. Saving with the previous ETag was rejected and preserved the 180 mm draft. Reloading and applying the draft succeeded with a fresh ETag. |
| 9 | Discovery after publication | At 170 mm only the updated flexible offering qualified. At 130 mm both offerings qualified with the same certification requirements. |
| 10 | Certification AND | Both requested certifications admitted the two certified offerings. The 130 mm control offering matched ISO 9001:2015 alone and was excluded when AS9100 was also required. |
| 11 | Suspension and reactivation | Suspending the disposable provider excluded both offerings. Reactivation restored both. |
| 12 | Individual offering deletion | Cancelling preserved the flexible offering. Confirmed deletion removed it while the primary offering remained discoverable. |
| 13 | Provider deletion | After explicit confirmation, the provider and its remaining offering returned 404 and the certified bracket search returned zero. |
| 14 | Retained records and evidence | Both retained provider and offering fingerprints matched. The protected spur offering remained discoverable, deletion returned 403, its restricted response omitted gear quality, and a private Fuseki ASK confirmed the retained gear-quality evidence. |
| 15 | Pending and recovery | One controlled Graph Store fault returned committed pending feedback. Writes stayed locked across reload. The operator recovered the original synthetic publication 1bf293a7-ded0-41e5-b07e-2ec9779d7839 to synced without replay. |
| 16 | Role and ownership denials | Consumer mutation, a Provider read of the other provider, Provider deletion and Provider administrator status changes returned 403. |
| 17 | Responsive layout and themes | Desktop light and 420 px dark checks passed. The final Consumer heading and notice use the application's dark theme colors. |

The retained catalogue finished with **2 providers and 2 offerings** and the disposable provider absent. Aggregate row fingerprints matched from before to after. Provider fingerprint **0cbc04b4d71e3e82be82b0a841cc62da** and offering fingerprint **dae92cb7b22a4bbac39c699e5517f2a5**. The pre-Admin authoritative revision after pending recovery was **ec170b791018fbf013085f978433839d7317344f91c2c54a0058571589baa54d**. After cleanup the accepted verifier confirmed the same PostgreSQL and Fuseki revision **93e2d7884c8216fecc4731969c10d12fe80e8fd1ba58367acbd2989425a74d7a**, including the v2 projection marker. The unsettled outbox count was **0**. The test publication and synchronization audit history is retained.

## Screenshots and owner walkthrough

At 1440 px, the expanded Consumer capture shortened from 3,402 px to 1,910 px. The equivalent Provider registration capture shortened from 3,492 px to 1,104 px. The equivalent Admin capture shortened from 1,554 px to 1,390 px.

| Screen | Before | Final |
| --- | --- | --- |
| Consumer Module 4 | [Desktop](assets/20f-r1/before-consumer.png) | [Desktop](assets/20f-r1/after-consumer.png) · [Dark mobile](assets/20f-r1/after-consumer-dark-mobile.png) |
| Provider registration | [Desktop](assets/20f-r1/before-provider.png) | [Desktop](assets/20f-r1/after-provider-registration.png) · [Management during the lifecycle run](assets/20f-r1/after-provider.png) |
| Admin protected fixture | [Desktop](assets/20f-r1/before-admin.png) | [Desktop](assets/20f-r1/after-admin-protected.png) · [Dark mobile](assets/20f-r1/after-admin-dark-mobile.png) |

[Owner walkthrough and restart/recovery runbook](20F_MDC_v2_Local_Demonstration_Runbook.md). The latest restart issued fresh codes in the existing private local file. No codes or credentials are included here.

The supported API reads one provider and lists that provider’s offerings. It has no authorized provider enumeration or catalogue-wide provider/offerings counts, so the Admin dashboard retains the exact-ID lookup. A future backend enhancement would be a separately approved Admin-authorized, paginated collection read with searchable provider identity and counts defined over the same visibility scope.

Production, Marketplace, Keycloak, main and the permanent checkout were untouched. Local authorization evidence covers the synthetic demo. Hosted deployment and actual Marketplace authorization remain separate.
