# Standalone MDC frontend

This Next.js 15.5.29 application provides Consumer, Provider and Admin interfaces through MaaSAI Keycloak. The Marketplace integrates through the [published MDC APIs](../docs/handover/README.md#documentation-index). For a clean workstation, use Node 22.x and the committed npm lockfile.

## Start the standard local interface

Use a clean shell without inherited MDC or Vercel variables. Confirm the port is free on the new workstation. From this directory, run:

~~~text
npm ci
npm run dev -- --hostname 127.0.0.1 --port 3000
~~~

Open [localhost:3000](http://localhost:3000), use **Sign in**, then open the MDC dashboard. Use an account with the appropriate signed roles and a callback and origin explicitly approved by the IAM administrator. The standard same-origin relay targets the stable MDC API. No database or Graph Store credentials belong in the frontend.

Consumer discovery, offering details and PDF export are the standard verification path. Provider and Admin interface roles do not independently convey tenant ownership or live writer permissions. The trusted read and dry-run validation connection requires an approved server-side credential and verified provider assignment. Keep those settings unset on ordinary review workstations. Hosted review and its Keycloak callbacks remain gated by IAM approval. [Accepted standard frontend runbook](../docs/reports_phase4/20G1_MDC_v2_Standard_Frontend_Runbook.md) · [Hosted IAM checkpoint](../docs/reports_phase4/20G3A-R1_MDC_Protected_Frontend_Project_Preparation_Checkpoint.md)

The isolated Task 20F enrollment-code demonstration is a separate synthetic environment. Follow its [runbook](../docs/reports_phase4/20F_MDC_v2_Local_Demonstration_Runbook.md) on a dedicated checkout and network. Keep the two frontend modes and their runtime settings separate.

## Verify the checkout

From PowerShell in this directory:

~~~powershell
$tests = @(Get-ChildItem -LiteralPath 'tests' -Filter '*.test.mjs' -File | ForEach-Object { $_.FullName })
node --test @tests
~~~

Use the [reproduction and recovery guide](../docs/handover/reproduce-and-recover.md) for isolated build and service checks, or the [technical handover](../docs/handover/technical-handover.md) for the live pilot and authorization boundary.
