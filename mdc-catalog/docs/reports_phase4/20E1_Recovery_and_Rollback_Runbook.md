# Task 20E.1 — Recovery and rollback runbook

Use this runbook to make a release decision. Production execution requires separate authorization for the exact artifact, environment, writes and recovery actions. Task 20E.1 used disposable PostgreSQL and real Fuseki only. Stage B remains the current accepted deployment. [Preflight target and alias evidence](20E_MDC_v2_Controlled_Backend_Release_Report.md) · [Pending approvals](20E1_Release_Decision_Register.md)

## Determine which path is permitted

1. Have the incident owner activate the approved write barrier at all authorized ingress points. Stop accepting provider, offering and Marketplace writes and coordinate any outstanding workers. Keep the barrier until the selected recovery path has passed the authoritative read checks.
2. Confirm the exact operational PostgreSQL target and retained audit lineage, including migrations and known backups or imports. Capture a read-only watermark and the current Fuseki revision and projection marker set. Use the reviewed v2-compatible source to run the read-only guard against the confirmed target when specifically authorized.

   ```text
   python manage.py check_stage_b_rollback_boundary
   ```

3. Interpret the exit status and output.

   | Evidence | Stage B decision |
   | --- | --- |
   | Exit 0, zero persisted v2 publications, `compatibility_review_required` | Review is still required. Prove the retained audit is complete and the current canonical data and RDF are Stage B compatible. |
   | Nonzero exit, `blocked` | A retained persisted v2 publication exists. Use v2-compatible forward recovery. |
   | Nonzero exit, audit unavailable or inconsistent | Treat history as unknown and hold Stage B rollback. |
   | Zero results but unknown history, audit import or unverified lineage | Hold Stage B rollback. A missing row is insufficient evidence. |

The guard uses a read-only repeatable-read PostgreSQL transaction and reports aggregate counts only. Persisted v2 rows count regardless of status or current provider linkage. A committed HTTP 503 `publication_pending` has crossed the write boundary. A matching outbox and graph revision and absence of an active v2 provider cannot establish compatibility.

## Before the first persisted v2 lifecycle mutation

A separately approved Stage B restoration may be considered after proving the history, canonical data, and candidate graph are compatible. Freeze writers and test read and rebuild compatibility offline on a disposable snapshot or representative isolated copy. Verify the retained artifact and both intended stable aliases. Stage B is `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` on `mdc19`, with documented source `ff025fd7b0b9d411cabd7a08f78362767562f6ee`. Its production alias restoration remains separately authorized. Verify approved deployment-scoped settings, alias mapping, health, v1 filters and strict discovery, outbox settlement and PostgreSQL/Fuseki revision equality before reopening writes.

## After any persisted v2 lifecycle mutation

Stage B rollback or Stage B graph rebuild is prohibited. This includes deleted or redacted publications and committed mutations still pending semantic publication. The accepted Stage B source could not rebuild an approved v2 canonical record containing `number_of_teeth`. A separate backwards-compatible path would need implementation and independent acceptance.

1. Keep the write barrier. Use the pinned, reviewed **v2-compatible** backend artifact and the verified original PostgreSQL and Fuseki target pairing. A production artifact and authorization are still required. The branch verifies the source behavior in isolation.
2. Preserve canonical records, audit rows, the outbox and graph. Read the internal publication UUID and status from restricted operational records. Reconcile ambiguous client outcomes through the audit rather than resubmitting the originating mutation. Verify the approved sync configuration and restore transport or service health.
3. With authorization for that target and those outbox/RDF writes, recover the original publication via the existing command and its internal UUID.

   ```text
   python manage.py sync_service_discovery_catalogue --publication-id <existing-publication-uuid>
   ```

4. Expect one selected publication and one success. A repeat with the same UUID must report one no-op and zero events. If an expired processing lease prevents retry, the established `--recover-stale` command requires its own approved operation and the standard lease procedure. Check unresolved work before proceeding.
5. Confirm the original canonical mutation remains represented exactly once, with its original publication UUID. Confirm settled outbox status, exactly one objective revision matching the independently calculated PostgreSQL watermark, exactly one approved projection marker and complete query-visible evidence. Run the approved read-only v1 and v2 discovery checks in the correctly gated environment. Confirm unaffected records and evidence remain intact. Keep the barrier in place if any check fails.

The established retry publishes the current canonical projection through its guarded Graph Store protocol. Recovery excludes database snapshot restoration, deleting or converting records, replaying the original mutation, or manually overwriting the graph with Stage B or other stale data. Preparing a complete v2 projection while public v2 is disabled remains blocked by the documented workstream A issue.
