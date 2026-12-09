# Task 20F ? Local demonstration runbook

## Open the retained demo

In Brave, open the exact [localhost:3000/demo](http://localhost:3000/demo) address. If an earlier tab returned to the homepage, re-enter the demo address and press Ctrl+Shift+R on that page. Enter an unused code in **Demonstration code** and click **Sign in** within the form. Choose **Consumer**, **Provider** or **Admin** according to the code, then open the corresponding workflow. Use **Sign out** and a fresh code to switch sessions. The frontend restart issued new codes to the private file below.

Task 20F-V corrected the shared route guard so the enrollment page can render before sign-in in local demo mode. A clean Brave profile verified enrollment and the protected workflow for each role, including Consumer Module 4 discovery and direct workflow denial after sign-out. The focused frontend suite passed all 24 tests. The corrected frontend source is `396ff9ffcdfbc10fd984e1d1dcc54ef4075b7cac` and the local build ID is `kBA65YvLM_2M1WX1aXQfk`.

Use the existing Brave browser at [localhost:3000/demo](http://localhost:3000/demo). The owner obtains a one-time Consumer, Provider or Admin code from `%LOCALAPPDATA%\MaaSAI\mdc20f-local\enrollment-codes.json`. Treat that file and the task runtime files as private. Never transfer codes by chat or keep them in screenshots. The signed local session lasts 30 minutes. Use separate codes and sign out between roles. The normal MaaSAI Keycloak flow is outside the local demo profile.

- **Consumer:** open Service Discovery, choose Gear / Spur gear, and search with Module (mm) exact 4. The retained synthetic offering is discoverable. Its restricted projection omits gear quality. Open its details to download the existing offering PDF or display the contact information notice. An exact module of 99 gives an empty result.
- **Provider:** validate and register `demo20f_brackets` with `demo20f_brackets_primary`, as specified in the [synthetic fixture plan](20F_P_MDC_v2_Local_Demo_Launch_Proposal.md). Load the provider, add the flexible offering, edit its dimensions and save. Use the same exact requirements to see changes through the Consumer role.
- **Admin:** load the provider in Admin Dashboard, then perform permitted status changes or delete an eligible selected offering or provider. The protected spur offering is ineligible for hard deletion. Every change uses a current scoped ETag.
- **Pending:** when the UI reports that the operation was saved but semantic publication is pending, leave the mutation alone. The operator identifies the durable original internal publication ID on the synthetic database, clears the isolated Graph Store fault and runs the recovery command below. Recheck reads and discovery before editing again.

## Exact commands and targets

Run the runtime commands from the **dedicated Task 20F worktree root**, using Python with Docker CLI access.

```powershell
$task = 'mdc-catalog/docs/reports_phase4/assets/20f-local/local_demo.py'
python $task verify
```

The first run uses `python $task prepare` on empty isolated targets. It verifies ownership and internal Docker networks, applies the accepted backend migrations, imports the two renamed fixtures and creates the authoritative projection. Follow with `python $task backend`. This checks the paired catalogue revision before starting the private threaded WSGI listener. The listener uses the accepted backend entry point without giving its writer permission to read the Django migrations table. `python $task ui` requires the completed isolated standalone build and an approved handoff of the existing localhost port. It creates fresh session keys and enrollment codes, binds only `127.0.0.1:3000` and verifies that the stateful services have no published ports.

### Rebuild the frontend

Build from the clean Task 20F frontend tree. Only locked dependencies are installed. The temporary dependency container uses a clean project directory without runtime credential files. The build container has no network access.

```powershell
$src = (Resolve-Path -LiteralPath 'mdc-catalog/demo-frontend').Path
docker volume create --label mdc.scope=task20f-local mdc20f_node_modules
docker run --rm --pull never --name mdc20f-deps --label mdc.scope=task20f-local --mount "type=bind,source=$src,target=/locks,readonly" --mount "type=volume,source=mdc20f_node_modules,target=/app/node_modules" --workdir /app node:22-alpine sh -ec 'cp /locks/package.json /locks/package-lock.json /app/; npm ci --no-audit --no-fund --ignore-scripts'
docker run --rm --pull never --network none --name mdc20f-build --label mdc.scope=task20f-local --mount "type=bind,source=$src,target=/app" --mount "type=volume,source=mdc20f_node_modules,target=/app/node_modules,readonly" --workdir /app -e NEXT_PUBLIC_MDC_LOCAL_DEMO=true -e NEXT_TELEMETRY_DISABLED=1 node:22-alpine sh -ec 'npm run build && mkdir -p .next/standalone/public .next/standalone/.next/static && cp -R public/. .next/standalone/public/ && cp -R .next/static/. .next/standalone/.next/static/'
```

### Recover an isolated pending publication

Use only the original publication ID from the identified task database. Check the task container scope first. The runner uses the separate private recovery configuration and the existing backend command.

```powershell
python $task verify
python $task recover --publication-id '<original-internal-publication-uuid>'
```

The controlled rehearsal uses a temporary `controls\deny-put` file inside the Task 20F state directory to deny writes only through the synthetic graph gateway. Remove that marker before recovery. Never replay a known committed mutation or run an operational graph rebuild to clear a pending status.

### Stop, restart and restore

```powershell
# Stops only the labelled Task 20F containers, invalidates the demo session
# and preserves the synthetic volumes and reusable settings.
python $task stop

# Restore the retained isolated demo after confirming port 3000 is available.
python $task data
python $task backend
python $task ui
```

To restore the original frontend, stop the demo first. Confirm no listener remains on port 3000 before using the recorded original working directory and command.

```powershell
$original = 'C:\Users\Elahi\Desktop\mdc_v1\mdc-catalog\demo-frontend'
Start-Process -FilePath (Get-Command npm.cmd -ErrorAction Stop).Source `
    -ArgumentList @('run','dev','--','--hostname','127.0.0.1','--port','3000') `
    -WorkingDirectory $original -WindowStyle Hidden
```

Verify the new listener belongs to Next under that exact frontend directory and open `http://localhost:3000/demo` in the same Brave browser. The permanent checkout uses its existing dependencies and configuration.

### Explicit synthetic reset

Keep the retained volumes for owner review. Reset only after recording what evidence can be discarded. Stop the task, verify that `docker volume inspect --format '{{json .Labels}}'` for **each** of `mdc20f_postgres_data` and `mdc20f_fuseki_data` shows `mdc.scope=task20f-local`, and verify no container uses either volume. Only then remove those two exact volumes with `docker volume rm mdc20f_postgres_data mdc20f_fuseki_data`. Rename the task-owned state folder under its verified parent `%LOCALAPPDATA%\MaaSAI` to an approved private archive name or remove the retired task state under the approved retention policy. The dependency volume is reusable. Re-run `prepare`, `backend` and `ui` for fresh fixtures and credentials.
