# Task 20E.6 — R2/R3 catalogue reconciliation supplement

**Result** R2 PASS. R3 technical and retained-lineage verification PASS. Catalogue-owner approval of the proposed three-offering baseline is pending. Production release remains blocked under the existing release gates.

This supplement preserves the [original Task 20E.6 report](20E6_MDC_v2_Repository_Consolidation_and_Catalogue_Reconciliation_Report.md) at `224afd28761c6c9a8f75060fe16db7c5b956bde1`. On 7 December 2026 the pilot infrastructure owner confirmed ownership and authorized read-only aggregate and targeted publication-linkage checks for the three public offerings below. Authorization to inspect them does not constitute approval of the proposed baseline.

## Target and revision verification

Both stable backend aliases still mapped to READY, CLI-sourced Stage B deployment `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh` in project `prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j`. The accepted record for that same deployment documents deployment-scoped automatic synchronization, `mdc_validation` and the permanent Fuseki query URL. Vercel confirms that existing deployments retain their built environment values. Neon verified project `mute-cell-38148661`, branch `br-wild-haze-aej09lb1`, compute `ep-damp-water-aeg29kmn` and database `mdc_validation`. The verified live deployment identity, archived deployment-scoped profile, matching revision and exact public/RDF/database evidence establish the pairing for this check. No deployment environment values or credentials were retrieved. [Stage B profile](assets/task16f-final-production-release/stage-b/deployment-and-integrity.json) · [Vercel environment variable behavior](https://vercel.com/docs/environment-variables/managing-environment-variables)

The existing Neon connector executed the queries in two separate `REPEATABLE READ READ ONLY` transactions using `SET TRANSACTION` before the first SELECT and a local eight-second statement timeout. Each returned `current_database() = mdc_validation`, `transaction_isolation = repeatable read` and `transaction_read_only = on`. PostgreSQL 18.7 returned **5 active providers, 8 active offerings, 9 provider certifications, 70 synced v1.0 publications, and 99 succeeded outbox events with none unsettled**. Scope-limited joins used public offering/provider IDs and retained publication/outbox metadata. Only aggregate counts were returned for records outside those IDs.

| 7 Dec 2026 UTC | Observation | Result |
| --- | --- | --- |
| 11:59:36.556 | PostgreSQL before | 99 events, latest `2026-11-30T14:55:37.692374Z`, 0 unsettled |
| 12:00:23.681 | Fuseki before | HTTP 200, 1,213 default-graph triples, one revision term, zero v2 projection marker terms |
| 12:00:58.303 | Public exact Stage B Module 4 replay | HTTP 200, v1.0, three full matches, request `task20e6_rr_5fddae4cd7ee` |
| 12:01:02.495 | Fuseki after | Identical count, revision term, absent projection marker and targeted offering bindings |
| 12:01:28.133 | PostgreSQL after | Identical watermark and unsettled count. Independent technical eligibility aggregate returned 3, with 0 outside the named set. |

An independent SHA-256 calculation over UTF-8 `99:2026-11-30T14:55:37.692374+00:00` gave `3eb9c24a2d036652f73b76a6696551b4ed765b67b72447298376a00187aa79b1`. That matched the single string-valued `catalogueRevision` at both Fuseki observations, and the historical Task 20E revision. The SPARQL SELECTs targeted only `https://fuseki.maasai-mdc.com/mdc_validation/sparql`, returning the default-graph count, the two marker predicates on `mdc:CatalogueState` and the three named offering projections. The missing v2 marker is consistent with Stage B. The matching observations bracket the public replay and do not constitute a cross-system transaction or a comprehensive audit of graph contents. [Watermark algorithm](../../backend/apps/providers/catalogue_sync_service.py#L357) · [Task 20E historical evidence](20E_MDC_v2_Controlled_Backend_Release_Report.md#d3--authoritative-catalogue)

## Expected strict Module 4 result for owner approval

All three providers and offerings were active in PostgreSQL. All three offerings are scoped to `precision_gears / gear / spur_gear` with confirmed spur-gear support in PostgreSQL and RDF. The independently counted expected set, the targeted RDF evidence and the Stage B replay agreed.

| Offering | Module evidence | Available lineage |
| --- | --- | --- |
| `tasowheel_precision_gears` | [0.3, 10], provider-confirmed declaration | Canonical offering dated 25 Nov 09:48:58.879 UTC and present in the Stage B cutover result. No retained publication or linked outbox row appeared for this provider/offering in the authorized lookup. The original ingest path is unverified. |
| `precision_works_gears` | [2, 14], explicit numeric range. Separate module source/confidence fields absent in both stores. Stage B accepts the range with confirmed spur-gear support and no explicit unknown marker. | v1.0 create persisted 30 Nov 13:18:37.175 UTC. Provider and offering upserts succeeded. The offering already appeared in Task 19 strict search at 13:53 UTC. |
| `demo_provider_gears` | [2, 5], provider-confirmed declaration | v1.0 create persisted 30 Nov 14:55:37.573 UTC. Provider and offering upserts succeeded. The offering event time matches the latest watermark timestamp at the connector's millisecond precision. It postdates the Task 19 two-offering observation. |

After the 30 Nov cutover search returned Tasowheel alone, the two successful v1.0 registrations account for the two additions. The chronology matches Task 19's two-offering result and Task 20E's later count of three. The targeted evidence supports tracked publication and technical eligibility for both additions. It does not disclose or establish who initiated the registrations, nor whether a demonstration record should be kept as a business decision. [Stage B cutover](assets/task16f-final-production-release/stage-b/production-promotion.json) · [Task 19 intermediate observation](assets/task19-provider-lifecycle/cutover.json)

**Owner decision requested** Approve these three IDs as the expected current eligible set for this exact Stage B strict Module 4 request, or identify any record whose business provenance needs further review. No catalogue alteration is proposed. All application data, deployments, aliases, hosted configuration, main and the permanent checkout were preserved.
