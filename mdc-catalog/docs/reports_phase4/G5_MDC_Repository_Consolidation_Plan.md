# G5 repository consolidation approval packet

**Prepared on 12 December 2026. Awaiting approval.** This is a Git-only proposal. The public G4.2 R7B pilot, protected secondary, standalone Keycloak frontend, isolated demonstration and all operational bindings remain in place.

## Verified inputs

| Purpose | Verified input and disposition |
| --- | --- |
| Current GitHub main | b5bf42a1588bd307ca3378a5d2e4f0f78899a68f. Ancestor of every proposed consolidated result. |
| Accepted R7B source and package | R7 task branch baseline f6ac46b4ddd0c5d05401af5cffc6afe42dd09b5c, plus the closure records accompanying this packet. Baseline incorporates G4.1 production evidence, G4.2 readiness and security work, R6/R7/R7B and Developer Package 2.0.6. |
| Hosted backend identity | R7B source 2bf88cfa0e251ba893dd49e5bfaed489f13e2d4a. Its backend tree cfc60760c40d81d33d49ee35b5dd1847493f04c1 is identical at the R7B package tip. |
| Standalone frontend and demonstration | Task 20G tip 704ba5cf74046a7d1027fcb1ce8e995e15e61a8a and Task 20F closure 3f783d75048935af4ebe2e6f38d05c68d5c2efc9 are already ancestors. The frontend tree 05c9555afaff7ac4166b3ea69ea4952f1e15b26a matches accepted Task 20G.2 source fd8e28b451fa7ec050ab43311c0c7ff364eb85a2. Task 20G.3/20G.4 hosting still awaits IAM confirmation. |
| Permanent infrastructure history | R3 permanent Cloudflare/Docker tip 0f584e5446ba0f1c91a82e10cc464997ce6227b2 is already in main. The R7B history also includes G4.2 writer-security evidence, migration and recovery records. Operational runtime configuration and credentials remain outside Git. |
| Separate accepted release dossier | Merge once from phase4/g4-controlled-activation-preflight at cad0d2f771946dd081c29d4a030c0ce8c9a61a52. It already contains Task 20E.5/20E.6, G1 closure, G2 execution and G3.3 closure. It adds 32 documentation paths absent from the R7B history. |

The R7B package tip differs from main on 168 paths, comprising 17 backend, 32 frontend and 119 documentation paths. The backend delta includes restricted lifecycle, scoped pilot, the existing deployed marker migration and published GET changes. No extra source merge from the historical Task 20F, Task 20G, G4.1 or G4.2 branches is needed. The standalone release dossier and R7B have zero overlapping changed paths since their common ancestor d288f70330d25473f9648b61f62d2cbe182eb81b. A scratch-object Git merge rehearsal returned exit 0 and added only the expected 32 documentation paths. No integration branch or merge commit was created.

The permanent local checkout has three tracked changes, five untracked files and two stashes. The only tracked path changed both locally and by the proposed update is mdc-catalog/demo-frontend/src/pages/demo/index.js. A three-way preview in temporary copies reported a conflict, superseding the earlier G5-P clean preview. There were no untracked path collisions. Updating GitHub main does not require updating or restarting this checkout. Local synchronization, if requested later, needs a separate resolution of that conflict and preservation of the local versions and stashes.

## Deployment-trigger review

| Check | Current observation |
| --- | --- |
| GitHub Actions | Authenticated API returned zero workflows. No .github workflow files are present in the R7B candidate tree. |
| GitHub webhooks and rules | Authenticated API returned zero repository webhooks and zero effective rules for main. Main was reported as unprotected. |
| Vercel Git linkage | The mdc19 inventory returned four projects. Backend, standalone frontend, frontend review and G1 staging all report no Git link. |
| Live acceptance boundary | Primary and secondary still serve their accepted deployment IDs. Emergency write stop is on standby. The observed trigger inventory identifies no automatic Vercel deployment path through GitHub. |

Recheck these controls immediately before any push to main. Scope is the authenticated repository and visible mdc19 projects. External polling integrations are outside that inventory.

## Proposed approved execution sequence

1. Recheck that main still equals b5bf42a and that the R7B closure tip and dossier tip match the exact approved revisions. In an isolated task checkout, make a single merge of the dossier into the R7B closeout history. Preserve both parent histories.
2. Assert that the merged backend and frontend tree hashes match the table, that R3 assets and all accepted reports are present, that the package checksums still pass and that the dossier adds documentation only. Publish the exact proposed Git commit for review. Existing functional acceptance carries forward when these source trees match.
3. After explicit approval to update main to that exact integrated commit, reconfirm GitHub and Vercel trigger safety, then fast-forward GitHub main without force. Verify the resulting GitHub SHA, both alias bindings and the public API read boundary. Stop if refs diverge, a tree differs, an automatic deployment path appears or a gate cannot be verified.
4. Leave the permanent checkout, local services, PostgreSQL, Fuseki, Vercel configuration, aliases, runtime flags and public pilot intact. The proposal requires no deployment, migration, rebuild or provider mutation.

**Approval requested** is to prepare the isolated G5 integration commit from the published G4.2 closeout and the exact release dossier above. Updating main requires explicit authorization of the exact resulting commit. The permanent local checkout is excluded from this proposal.
