# Task 20G.1 — Local launch and Task 20F restoration

## Open the standard application

Open http://localhost:3000 in Brave. Select **Sign in**, complete MaaSAI Keycloak sign-in in Brave, and return to the application. Open **MaaS Dynamic Catalogue → Dashboard** and choose a role granted to the signed-in account. Use **Sign out** from the app to end the Keycloak session.

- **Consumer**. Open **Service Discovery** and search **Gear / Spur gear** with **Module (mm) → Exact → 4**. Expand **View offering** for the authoritative published result, comparison, PDF and contact notice. Certification controls are under **Materials, processes and other requirements**.
- **Provider**. Open **Provider Area** to see account requirements and the restricted registry-driven publication draft. The draft stays in the page. A verified provider assignment and an approved trusted-service connection are required for real provider records and validation.
- **Admin**. Open **Admin Dashboard** to see the backend health and catalogue filter statistics. The exact-ID lookup requires a trusted-service connection. Operational status changes, editing and deletion are unavailable.

## Launch the standard candidate again

Use the dedicated Task 20G worktree. The accepted Task 20F Docker ingress and the standard Node process share one host port. To switch from Task 20F, confirm the ingress label is `mdc.scope=task20f-local` and its only host binding is `127.0.0.1:3000`. Then run `docker stop mdc20f-ingress` and leave the other containers running.

~~~powershell
$taskFrontend = Join-Path $env:TEMP 'mdc-task20g1\mdc-catalog\demo-frontend'
Set-Location -LiteralPath $taskFrontend
$env:NEXT_TELEMETRY_DISABLED = '1'
$bundle = Join-Path $env:TEMP 'mdc-task20g1-r1-7b3926d19591\mdc-catalog\demo-frontend\.next\standalone'
if (!(Test-Path -LiteralPath (Join-Path $bundle 'server.js'))) {
    npm.cmd ci --ignore-scripts --no-audit --no-fund
    npm.cmd run build
    $bundle = Join-Path $taskFrontend '.next\standalone'
    Copy-Item -LiteralPath (Join-Path $taskFrontend 'public') -Destination (Join-Path $bundle 'public') -Recurse
    Copy-Item -LiteralPath (Join-Path $taskFrontend '.next\static') -Destination (Join-Path $bundle '.next\static') -Recurse
}
$env:HOSTNAME = '127.0.0.1'
$env:PORT = '3000'
$server = Join-Path $bundle 'server.js'
$frontend = Start-Process -FilePath (Get-Command node.exe).Source -ArgumentList @($server) -WorkingDirectory $bundle -PassThru -WindowStyle Hidden
$frontend.Id
~~~

Use a clean shell without inherited MDC or Vercel variables. The standard runtime uses the existing public Keycloak realm and client and the existing loopback session check. It requires no copied environment files, enrollment codes, service tokens or Vercel bypass grants. Record the PID printed at start to identify this listener. The retained R1 build is CeZ2rQnzt7sYGldE2N5Ag. The prior Task 20G standard bundle remains under the original worktree as the local rollback point.

## Restore Task 20F

1. Confirm that the PID owning port 3000 is the Task 20G Node process and its command line names the recorded Task 20G standalone server. Stop only that PID.
2. Run **docker start mdc20f-ingress**. The preserved Task 20F ingress is the only container that had published 127.0.0.1:3000. The UI, backend, database, Fuseki and graph gateway were left running.
3. Check that the **mdc20f-app** address of **mdc20f-ingress** is still **172.21.0.3**, the address pinned by the retained Task 20F UI. Verify **http://localhost:3000/demo** and the enrollment form. Use an unused code from the existing private file.
4. If the ingress address changed, use the Task 20F runner from its verified dedicated worktree. Recreate only the two task-scoped UI and ingress containers with the retained standalone artifact, letting the runner regenerate the correct address binding and fresh codes. Preserve the PostgreSQL and Fuseki volumes and their running containers. [Task 20F demonstration runbook](20F_MDC_v2_Local_Demonstration_Runbook.md)

If step 4 is necessary, run the following from the retained Task 20F worktree after confirming Task 20G has released port 3000.

~~~powershell
$task20f = Join-Path $env:TEMP 'mdc-task20f'
Set-Location -LiteralPath $task20f
foreach ($container in @('mdc20f-ingress','mdc20f-ui')) {
    $labels = docker inspect --format '{{json .Config.Labels}}' $container | ConvertFrom-Json
    if ($LASTEXITCODE -ne 0 -or $labels.'mdc.scope' -ne 'task20f-local') { throw 'Unexpected Task 20F container identity' }
}
docker stop mdc20f-ingress mdc20f-ui
if ($LASTEXITCODE -ne 0) { throw 'Unable to stop the two isolated frontend containers' }
docker rm mdc20f-ingress mdc20f-ui
if ($LASTEXITCODE -ne 0) { throw 'Unable to remove the two isolated frontend containers' }
python mdc-catalog/docs/reports_phase4/assets/20f-local/local_demo.py ui
~~~

The Task 20F accepted frontend build is **YewYFCwhGuLMW2A05aMG6**. Its bundle is mounted read-only from **%TEMP%\mdc-task20f\mdc-catalog\demo-frontend\.next\standalone**. The Task 20G build uses a different directory.
