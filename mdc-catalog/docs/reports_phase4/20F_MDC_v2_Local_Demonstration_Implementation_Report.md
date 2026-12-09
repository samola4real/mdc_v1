# Task 20F ? MDC v2 local demonstration implementation and verification

**Outcome:** Implementation and automated acceptance passed. Brave visual acceptance remains pending.

| Item | Verified identity |
| --- | --- |
| Task 20F application and runner source | `507781b76d37e451dedd84f3386848a0873d2905` on `phase4/task20f-local-demonstration` |
| Unmodified accepted Django source | `72d0a83610fefb9429eac2f508b048b4f6b932c2` exported directly with `git archive` |
| Original frontend baseline | `b5bf42a1588bd307ca3378a5d2e4f0f78899a68f` |
| Contract | Marketplace Developer Package 2.0.2-G4.2-R2 |
| Demo address | `http://localhost:3000/demo`, published only by the isolated loopback ingress |
| Runtime | Python 3.12.14 and 49 cached distributions, PostgreSQL 16, Fuseki 5.1.0, Next.js 15.5.29 with the existing npm lockfile |

## Implementation

- Reused the existing Demo Dashboard and Consumer, Provider and Admin page entry points, shared visual components and navigation. The opt-in profile uses a local synthetic sign-in, same-origin cookies and the existing shared catalogue client. The hosted/default profile continues through the existing real Keycloak relay and stable API origin.
- The local relay verifies the fixed ingress peer, local Host and browser origin, session signature and expiry, Consumer/Provider/Admin privileges, assigned provider ID and the actual offering parent. The backend connection is fixed and receives only the task bearer and server-derived actor. Ordinary users cannot exercise admin operations through caller-supplied headers.
- Restricted registry definitions drive family, part type and generic controls. V2 search uses strict Option B projection and keeps offering identity. The offering details reuse the existing PDF generator and contact notice. V2 validation binds the exact proposal, and the write UI produces sparse PATCH, respects protected scope and uses scoped strong ETags.
- A completed publication receipt means the backend verified current semantic visibility. The client preserves drafts on stale preconditions, treats committed `publication_pending` independently from precommit faults, and blocks automatic replay. Operator recovery uses the original internal publication ID. No browser role or command is allowed to perform recovery.

## Isolation and handoff

The labelled `mdc20f-local` resources use new PostgreSQL and Fuseki targets named `mdc20f_demo`. A separate prepared-role environment was used for migrations, the two approved synthetic seed fixtures and one initial graph rebuild. The setup password was retired. The runtime has the scoped R1 PostgreSQL grants, separate graph writer and recovery credentials, private Docker networks and no default route from the backend. Only ingress publishes `127.0.0.1:3000`. Secret storage has local owner, Administrator and SYSTEM access. Demo codes are single use and sessions expire after 30 minutes. Checks used no operational credentials or operational catalogue connection.

The permanent Next process was identified by its loopback listener, child/parent process command and permanent working directory. Before the approved handoff, the restoration command, environment identity and configuration fingerprints were recorded locally. The verified original command is `npm run dev -- --hostname 127.0.0.1 --port 3000`, from the permanent frontend directory with existing configuration/dependencies. Only that Next listener and its Next parent were stopped. The same browser profile and both Git stashes remain intact. The restoration command was checked against the original executable and configuration and was not executed because the demo occupies the port for review.

The initial task Fuseki volume needed ownership assigned to its cached non-root UID. The cached G1 dependencies were loaded explicitly from `/g1/dependencies`. Django's development launcher attempted to read the migrations table, which the verified writer cannot read. The private threaded WSGI listener uses the unmodified accepted application and keeps the writer's privileges intact. An early lifecycle test also found that the Next JSON helper regenerated HTTP ETags. The relay now sends the body directly while preserving the original scoped ETag. The interrupted synthetic registration was identified by its exact test name, active status and single offering before the authorized rerun cleanup.

## Verification

| Check | Result |
| --- | --- |
| Existing frontend and focused local model/relay tests | `node --test tests/*.test.mjs`, **106 passed, 0 failed, 0 skipped** in the isolated Node container with demo mode off. |
| Optimized demo build | `npm run build` on locked dependencies with network disabled and local mode enabled. Completed with 20 static pages and both relay endpoints. Existing layout hook/style warnings remain. |
| Authoritative initial catalogue | 2 providers, 2 offerings and zero publication rows. Before starting the writer, the accepted verifier confirmed the paired authoritative revision `a606405870e5b87462342925f52a4b739befbe56e84cf17bd7fcc906a7de74d1` and v2 projection. |
| Focused real-target matrix | `python verify_demo.py --clean-checkpoint` on the retained stack. **56 passed**, including 55 HTTP observations and one operator recovery. Backend writes and queries remained synthetic. |
| Brave desktop | The existing Brave process was present, but Windows reported no foreground desktop window and refused focus. The three requested viewport screenshots could not be collected. The four demo routes returned HTTP 200 through the running Next server. |

The 56 checks include all six lifecycle operations using three signed synthetic roles. Valid publication returned 201 or 200 and immediately appeared in strict discovery. The 170 mm by 80 mm bracket request admitted only the flexible offering after its technical PATCH. Both hard deletes and the administrator suspension/reactivation produced the expected discovery changes. The two seed offering fingerprints matched before and after.

The controlled Graph Store denial returned 503 `publication_pending` after the database commit, with no public publication ID or new ETag. Discovery returned 503 instead of the previous revision. The operator recovered the existing synthetic publication `c9c3f664-ad28-40e9-8a55-017407ac0b50` without replay. The accepted verifier confirmed final PostgreSQL/Fuseki revision `b3f6e0f4e5cebc5913b687d2898543238343d725bdf72508c49195f5b3eee2d9` with the v2 projection. [Sanitized acceptance matrix](assets/20f-local/acceptance-evidence.json)

Pending and stale feedback behavior was covered by the focused frontend tests. The browser-specific visual checks for form interaction, pending feedback, draft preservation, PDF and contact are still open. To finish the desktop evidence, capture the signed-in Consumer search result, Provider validation or management screen, and Admin provider-management screen in the existing Brave window without displaying enrollment codes.

## Retention and remaining acceptance

The task-owned volumes and isolated launch configuration are retained. The demo remains available on the authorized localhost port. The runbook gives private one-time code custody, role walkthrough, guarded recovery and safe stop, restart, exact synthetic reset and restoration. [Runbook](20F_MDC_v2_Local_Demonstration_Runbook.md)

The local synthetic authorization verifies MDC behavior. The external Marketplace workload identity, reviewer and real authorization evidence remain independent prerequisites for the protected integration and operational activation. Both production aliases were verified on `dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn`. GitHub main remains at `b5bf42a1588bd307ca3378a5d2e4f0f78899a68f`. The four permanent frontend configuration/package fingerprints matched after handoff. Production settings, data, services, G1 and the permanent checkout were preserved.
