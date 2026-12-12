# Task 20E.6 — Repository consolidation and read-only catalogue reconciliation

**Outcome** `CONSOLIDATION_COMPLETE — CATALOGUE_RECONCILIATION_PENDING — PRODUCTION_RELEASE_BLOCKED`

GitHub main and the permanent local main are consolidated at the exact accepted runtime candidate. The public Stage B response is reproducible and all three returned module ranges satisfy the requested exact value. Current private-target pairing, watermark equality, per-offering lineage and the owner-approved expected eligible set remain unresolved. All eight retained artifact checksums passed. [Approved prompt](../prompts_phase4/20E6_MDC_v2_Repository_Consolidation_and_Catalogue_Reconciliation_Prompt.md)

| Identity | Exact value |
| --- | --- |
| Repository | `samola4real/mdc_v1` |
| Task/report branch | `phase4/task20e6-consolidation-catalogue-reconciliation` |
| Approved dossier baseline | `d9863661b324dbe790591fa5ba3a2c36b54986ed` |
| Prompt-only child | `36550dd3ba036580fde03f26023299e80d273acd` |
| Main before | `79a432aac1585111c0bc8f344014914b480621fa` |
| Main and permanent checkout after | `d288f70330d25473f9648b61f62d2cbe182eb81b` |
| Accepted tree and last runtime implementation | `90515e7d8beee8617a06a7286aff4c30e8a1ae9f`, `30360798e7338a38fc56b2181c78485386f2c3ce` |
| Report commit | The commit adding this file on the dedicated task branch. Resolve with `git log -1 --format=%H -- mdc-catalog/docs/reports_phase4/20E6_MDC_v2_Repository_Consolidation_and_Catalogue_Reconciliation_Report.md`. |
| Date | 7 December 2026 (Europe/Helsinki). Observation times below use UTC. |

## G0 — Exact accepted source and safe repository update

Verified the accepted Task 20E.4.1 and Task 20E.5 remote branch heads and the task branch parent relationship. `git merge-base --is-ancestor` returned zero for old main and the exact candidate. The main-to-candidate diff comprised 45 accepted paths. It included the accepted backend/runtime changes, regression tests, the 20D.1 contract revision and engineering records. No frontend, dependency or migration paths changed. Between `30360798…` and the candidate there is only the 20E.4.1 report. The 20E.5 dossier, 20E.6 prompt and this report remain on their task branches.

The retained tar reproduced byte-for-byte from `git archive --format=tar` against the pinned commit. Its PAX commit matched, and all 846 file paths and payloads matched the candidate tree, accounting for 745 Git Windows CRLF archive conversions. The initial raw-blob comparison surfaced that expected transformation. The normalized Git-object comparison and whole-archive checksum both passed. The three pinned approval manifests and all 83 approved Git source artifacts matched.

| Contract artifact | Fresh verified SHA-256 |
| --- | --- |
| Original Marketplace ZIP | `a398386cbbb01677e93055c5a1725661d033d6ea91d9372a675a932c9384f4e4` |
| 20D.1 successor ZIP | `411dee9367b313055fdfd0638e2eccd6317b19f772f7116de43d16635830562f` |
| Successor OpenAPI YAML | `0f109c8824d9827d88627787b587419b19a7486a72b329ab6afd95663326c9e3` |

Both 78-member ZIPs passed CRC. The only payload change is the approved OpenAPI document. API v2.0 and the OpenAPI 3.1 successor remain as accepted. Retain the original archive. Use the 20D.1 package for developer integration. [20D.1 verification](20D1_OpenAPI_Contract_Reconciliation_Report.md) · [Approved implementation plan](../contracts_v2/01_Implementation_Plan.md) · [Accepted 20E.4.1 evidence](20E41_MDC_v2_Authoritative_Catalogue_Consistency_Remediation_Report.md)

### Deployment-trigger evidence before the push

- Authenticated GitHub metadata showed a personal repository, push permission, no applicable main or task branch protection/rulesets, zero registered workflows and repository webhooks, zero GitHub deployment records, zero checks/status contexts on starting main and an empty active hook inventory. Actions were enabled at repository level. Old main, accepted candidate and task trees contained no tracked `.github` workflows. Inspection found no conventional checked-in external CI or hosting trigger configuration. Both linked worktree and permanent checkout were checked for effective hook paths.
- The complete `mdc19` Vercel project listing had two projects and no next page. Both were Git-disconnected and had no deploy-hook definitions in project/link metadata. Filtering for this GitHub repository returned zero linked projects. The team webhook and installed-integration lists were empty. Current alias and recent deployment snapshots were captured for before/after comparison. Deploy hooks require a repository connection. [Vercel Deploy Hooks](https://vercel.com/docs/deploy-hooks)
- `vercel whoami` reported no existing local CLI authentication. The authenticated connector supplied project, aliases, hooks, integrations and deployment lists. No login, credential retrieval or hosted changes were required.

```text
git fetch origin main phase4/task20e41-catalogue-consistency-remediation
git merge-base --is-ancestor origin/main d288f70330d25473f9648b61f62d2cbe182eb81b
git diff --name-status origin/main d288f70330d25473f9648b61f62d2cbe182eb81b
git push --dry-run origin d288f70330d25473f9648b61f62d2cbe182eb81b:refs/heads/main
# After fresh GitHub/Vercel trigger and exact remote SHA checks:
git push origin d288f70330d25473f9648b61f62d2cbe182eb81b:refs/heads/main
```

The dry run and ordinary push both reported `79a432a..d288f70 -> main`. A fresh `ls-remote` verified the exact new main and preserved the accepted candidate and dossier refs.

### Permanent checkout

At `C:\Users\Elahi\Desktop\mdc_v1`, the registered worktree was on main at the authorized ancestor. There were no local-only commits, unmerged index entries or in-progress Git operations. Preflight compared all 45 incoming paths with eight local changed paths (three tracked, five untracked), 41 ignored entries, and filesystem ancestors for reparse points, filename casing and directory/file-prefix collisions. There were no overlaps or active hooks. Git 2.49.0 accepted the no-overwrite option in the task worktree. After the verified remote update, fetched main and ran `git merge --ff-only --no-overwrite-ignore origin/main` in the permanent checkout. It reported Fast-forward.

Both the final HEAD and local main equal `d288f70330d25473f9648b61f62d2cbe182eb81b`. The original status entries, content fingerprints, sampled ignored config and lockfile, dependency-directory identity and both stash IDs matched before and after.

| Preservation fingerprint | Verified value |
| --- | --- |
| Working diff SHA-256 | `f874ff0a64010f71a5605a315f98e62d5d8ccbf5224205df6f61b58276beef4a` |
| Index diff SHA-256 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| Stash heads | `9f0e35c84925c118052f0fed4d87896b1febad3d`, `e20b85626a005e9ba6877e44fad56d6651e3eda0` |

### Hosted state before and after main

| Item | Before and after |
| --- | --- |
| `maasai-mdc-v1.vercel.app` and `maasai-mdc-v1-mdc19.vercel.app` | Both mapped to Stage B `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh`, project `prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j`. |
| Backend deployment history | Same ten recent entries and states. Stage B is the latest READY Production entry. R3 `dpl_8NYvL5ZQaJMwrxRjeZHWHMse32it` is READY. Vercel listed both with its rollback candidate flag. That flag establishes platform metadata only. Catalogue compatibility and actual rollback authority remain open. No new or queued item appeared. |
| Hosted frontend | `maasai-mdc-frontend`, `prj_5RlBrEdmKkRdsCcvAt1SRfX0jWjh`, with verified project domain and the same sole listed deployment `dpl_3ZRjFCKRRtgn9q4e76gd3XXbhja6` READY, Production. The alias lookup did not expose a separate alias assignment for that project domain. No new or queued item appeared. |

## Public Stage B Module 4

Stage B is the older v1 deployment, source `ff025fd7b0b9d411cabd7a08f78362767562f6ee`. Reviewed its request serializer/default policy, inclusive numeric evaluator, confirmed part-type check, Fuseki evidence reconstruction, fallback and v1 response shaping. An omitted `match_policy` selects strict, requiring confirmed requested scope and comparable evidence. The exact module rule is `provider_min <= requested_exact <= provider_max` (an exact provider declaration becomes equal bounds). The public v1 serializer omits internal warning and runtime-selection fields. No inference about the current query backend or fallback follows from an absent warnings key. Stage B source checks the revision before/after search in authoritative automatic mode and has separate fallback behavior if that mode is off. This review used Stage B, independently of the newer v2 matching code. [Stage B request serializer](https://github.com/samola4real/mdc_v1/blob/ff025fd7b0b9d411cabd7a08f78362767562f6ee/mdc-catalog/backend/apps/api/service_discovery_search_serializers.py) · [Stage B matcher](https://github.com/samola4real/mdc_v1/blob/ff025fd7b0b9d411cabd7a08f78362767562f6ee/mdc-catalog/backend/apps/search/service_discovery_local_matcher.py) · [Stage B runtime](https://github.com/samola4real/mdc_v1/blob/ff025fd7b0b9d411cabd7a08f78362767562f6ee/mdc-catalog/backend/apps/search/service_discovery_runtime_search.py) · [Stage B v1 serializer](https://github.com/samola4real/mdc_v1/blob/ff025fd7b0b9d411cabd7a08f78362767562f6ee/mdc-catalog/backend/apps/api/public_contract.py)

Both current requests replayed the exact historical explicit v1 body on `https://maasai-mdc-v1.vercel.app`. Only the correlation ID changed. The historical synthetic consumer label `mdc-stage-b-cutover-verification` and `precision_gears / gear / spur_gear` with `requirements.part_family_specifications.module.exact = 4` were preserved. Health and filters both returned 200, with eight certifications. The protected secondary alias was verified through metadata. No authenticated API call or protection change was attempted there.

| UTC and evidence | HTTP / shape | Eligible offerings |
| --- | --- | --- |
| 30 Nov, Stage B cutover, approximately 12:32 | 200 v1, default strict, archived no fallback, both aliases | `tasowheel_precision_gears` |
| 30 Nov, Task 19 evidence, 13:53:44–13:53:49 and 14:05:47–14:05:49 | 200 v1, public response checks, default strict Module 4, archived no fallback | `precision_works_gears`, `tasowheel_precision_gears` |
| 6 Dec, Task 20E at 19:50:05 and 19:50:07 | 200 v1, omitted and header-selected v1, same body bytes | Three. Report summary did not retain identities or exact body. |
| 7 Dec, Task 20E.5 | 200 v1, Module 4 twice | Three. Report summary did not retain the result identities or the same synthetic consumer label. |
| 7 Dec, 09:37:35.011, `task20e6_module4_14cb8787b60e` | 200, v1, count 3, Vercel ID `arn1::iad1::dz828-1796636255081-f160c222cb2e` | All three below. |
| 7 Dec, 09:37:38.019, `task20e6_module4_976567f40364` | 200, v1, count 3, Vercel ID `arn1::iad1::tjtpn-1796636258081-02cdfdabf3cb` | Same three, same module evidence and order. |

[Original Stage B cutover](assets/task16f-final-production-release/stage-b/production-promotion.json) · [Focused Stage B validation](assets/task16f-final-production-release/stage-b/focused-api-matrix.json) · [Deployment and integrity](assets/task16f-final-production-release/stage-b/deployment-and-integrity.json) · [Task 19 intermediate evidence](assets/task19-provider-lifecycle/cutover.json) · [Task 20E](20E_MDC_v2_Controlled_Backend_Release_Report.md) · [Task 20E.5](20E5_MDC_v2_Final_Release_Readiness_Report.md)

| Public offering (provider) | Module evidence and rule | Membership and lineage evidence | Owner attestation |
| --- | --- | --- | --- |
| `demo_provider_gears` (`demo_provider`) | [2, 5] includes 4, `full_match` | Absent from cutover and Task 19 search result lists. Present in both current replies. No verified create/change event. The public ID does not determine fixture status or legitimacy. | UNKNOWN |
| `precision_works_gears` (`precision_works`) | [2, 14] includes 4, `full_match` | Absent at cutover. Already present in both Task 19 strict public checks on 30 Nov. This dates observed eligibility and does not establish how or why it entered. | UNKNOWN |
| `tasowheel_precision_gears` (`tasowheel`) | [0.3, 10] includes 4, `full_match` | Present at cutover, Task 19 and both current probes. Current underlying lineage not read. | UNKNOWN |

All three reported the expected service category/family for the requested spur-gear scope. Each had `module` as its only matched technical field, with no unmatched or unknown technical fields. Strict source behavior and reported module intervals support the public technical result for the returned declarations. They do not prove the independently persisted active/confirmed state, effective backend, completeness of the result set or legitimate data provenance. The two follow-up offerings need not be anomalies simply because the live catalogue moved beyond the earlier count. No matching defect was established.

## Database, graph and lineage — current verification pending

Historical approval identifies Neon project `mute-cell-38148661`, branch `br-wild-haze-aej09lb1`, database `mdc_validation`, and the default graph at `https://fuseki.maasai-mdc.com/mdc_validation/sparql`. R2/R3 and Stage B record that pairing. The 6 Dec read-only preflight recorded PostgreSQL 18.7, `transaction_read_only=on`, provider migrations 0001–0004, **99 outbox events**, no unsettled events and latest `2026-11-30T14:55:37.692374Z`. Its computed and query-visible Fuseki revisions both matched `3eb9c24a2d036652f73b76a6696551b4ed765b67b72447298376a00187aa79b1`. The v2 marker binding was absent. An offline calculation from the archived count and UTC ISO timestamp reproduced the same digest. The timestamp is after the cutover search and Task 19's two-offering observation. No stored evidence ties that event to either additional public ID. [Historical PostgreSQL/Fuseki observations](20E_MDC_v2_Controlled_Backend_Release_Report.md#d3--authoritative-catalogue) · [R2 pairing](16F-R2_MDC_Production_Fuseki_Endpoint_Rebinding_and_Service_Discovery_Recovery_Report.md) · [R3 pairing](16F-R3_MDC_Permanent_Cloudflare_Named_Tunnel_Docker_Deployment_Report.md)

The Task 20E.6 authorization conditions require current exact deployment-to-target attestation, existing authorized read-only access and specific data-owner permission before nonpublic inspection. The dossier marked those items unknown. The existing Stage B alias mapping and historical reads did not close them. No current private aggregate, publication history or direct graph marker query was run. Current counts, watermark, catalogue revision, marker/cardinality, active state from canonical storage and per-record authorization therefore remain UNKNOWN. No cross-system snapshot or before/after equality can be claimed.

**Exact authorization to close R2/R3.** Ask the catalogue/database and Fuseki owners to confirm the effective Stage B target pair and authorize read-only metadata and publication linkage for the three listed public IDs, or supply an equivalent sanitized owner-executed attestation. Identify the existing read-only role or session and bound the purpose, targets, time and returned fields. No new role, credential transfer, production environment pull or full payload export is necessary. For the evidence window:

1. In one short, bounded PostgreSQL `REPEATABLE READ READ ONLY` transaction, assert exact approved database identity, return isolation and read-only setting, and `SELECT` aggregate totals/statuses and provider migration names. Use `COUNT(id), MAX(created_at)` across `providers_cataloguesyncevent` and grouped `contract_version, status` counts on `providers_providerpublication`. Roll back and close. Source calculates SHA-256 of UTF-8 `count:latest.isoformat()` with Django UTC normalization, or `count:none`.
2. Within approved target-specific scope, select only IDs, provider/active state, category/family/type evidence, the one family `module` value and necessary timing. Join existing `providers_cataloguesyncevent.publication_id` to `providers_providerpublication.id` and restrict entity type/ID to those public providers or offerings. Retrieve operation, status, contract version, entity linkage and committed/event timestamps around and after 30 Nov 12:32 UTC. Existing redaction can limit retained evidence. Exclude all submitted and normalized payloads, actor identifiers, contacts and unrelated data.
3. On the exact approved query endpoint, run SELECT only against the default graph. Query count and the RDF terms for `mdc:catalogueRevision` and `mdc:catalogueDiscoveryProjectionVersion` on `mdc:CatalogueState`. Check RDF term datatype and cardinality. Use `mdc:offeringId`, `mdc:hasFamilyCapability` with `mdc:fieldCode "module"`, numeric `mdc:minValue`, `mdc:maxValue` or `mdc:exactValue`, and `mdc:hasPartTypeSupport` with `mdc:partTypeCode "spur_gear"` for only the approved offering IDs. Stage B RDF names come from its generator and mappings. No industrial graph or Graph Store access is needed.
4. Sample the committed watermark and query-visible revision before and after the same comparison where possible. Record any time drift without assuming a cross-system transaction. Compare the three proven records and known chronology, then have the owner attest the expected set and authorized lineage. A revision match alone cannot prove graph content or complete audit history.

[Candidate models](../../backend/apps/providers/models.py) · [Revision implementation](../../backend/apps/providers/catalogue_sync_service.py#L357) · [Stage B RDF generator](https://github.com/samola4real/mdc_v1/blob/ff025fd7b0b9d411cabd7a08f78362767562f6ee/mdc-catalog/backend/apps/ontology/service_discovery_rdf_generator.py) · [Stage B RDF reconstruction](https://github.com/samola4real/mdc_v1/blob/ff025fd7b0b9d411cabd7a08f78362767562f6ee/mdc-catalog/backend/apps/search/service_discovery_matching_alignment.py) · [Data procedure](20E5_Controlled_Release_and_Recovery_Runbook.md#dg2--data-attestation-and-exact-graph-preparation)

## Retained release and recovery artifacts

All files at `C:\Users\Elahi\AppData\Local\MaaSAI\mdc-task20e5-retained-d288f703\` matched both size and SHA-256 in the exact 20E.5 manifest. Each kept the Windows read-only attribute. Candidate provenance was checked against the exact Git tree and source PAX metadata as above.

| File | Bytes | Verified SHA-256 |
| --- | ---: | --- |
| `mdc-v2-d288f703-source.tar` | 16005120 | `7eecad2bda844575abf0d583e8acd0c89ac4af71d22f09612d860f640c255f2d` |
| `mdc-v2-d288f703-runtime.tar.gz` | 37831551 | `38c2cabd3631b28e7d3204fe40c034db57b6af8065e7e3d846be7c25389bbae4` |
| `python-3.12.14-linux-amd64-image.tar` | 43269632 | `7d803cc51a229a0defecd402c5121999836252bfd9592919ac5082b67e9c83f3` |
| `dependencies.txt` | 895 | `0627d54fd7919844e0cc09a527ab58baff721172c693db266b35d55409c6356b` |
| `wheel-install.json` | 567893 | `1b708cb8a669623bfcfb00c9a32e5f86d254157e4723f4d7b5ee0cee2b78396d` |
| `adapter-inputs.sha256` | 12475 | `7f078bd0ef7668782204d6c416468df2dd131a44a4878a16e967c0b1b8678131` |
| `rehearsal.py` | 9118 | `3c4b2c64190e4bdc1f0cf5477e0b03d9a5d0cae015644a4f444075b75b2a4144` |
| `run-rehearsal.sh` | 2379 | `d68febfd5537c38240e61d066021a14e2f63dfee93b114ded393c30569384b21` |

These are verified local retained files. No custodian or approved independent backup location was supplied. Recommend the release owner nominate a custodian and authorize one organization-controlled, access-logged, separately failure-isolated storage destination. Preserve all eight files, verify the digests after copy and test retrieval under the approved retention policy. Backup is **pending**. No bytes were copied or rebuilt. This task did not verify a hosted build or resolver. [Retained artifact manifest](20E5_Release_Candidate_Artifact_Manifest.md)

## Acceptance and remaining decisions

| ID | Result | Evidence grade and finding |
| --- | --- | --- |
| G0-A | PASS | Independently verified exact ancestry/tree, three manifests, 83 source artifacts, two archives, 45 paths and authenticated no-deploy trigger evidence. |
| G0-B | PASS | Ordinary exact main fast-forward and remote read-back. Dossier and other accepted heads preserved. |
| G0-C | PASS | Permanent checkout exact candidate HEAD. Existing work, sampled ignored state, dependency directory and two stashes matched. |
| R1 | PASS | Actual public IDs, technical evidence and historical timeline. Stage B source corroborates strict inclusive rule. |
| R2 | UNKNOWN | Historical matching revision only. Current pairing, access, read-only snapshot and marker are pending exact owner evidence. |
| R3 | UNKNOWN | Three ranges support technical eligibility as reported. Task 19 confirms intermediate Precision Works membership. Current committed lineage, legitimacy and complete expected set lack owner attestation. |
| F1 | PASS | Eight retained local artifacts reverified, with independent backup/custody pending. |
| S1 | PASS | No deployment or queue addition observed, alias and frontend deployment metadata preserved, no configuration/shared writes/activation, report confined to dedicated branch. |

The outstanding release decisions remain Marketplace caller, actor, ownership, authorization and v1 access policy, qualified DIN/ISO applicability, operational lineage/writer and offline-bootstrap controls, exact effective hosted settings and build dependency resolution, safe catalogue-compatible rollback, and separate exact staging, graph preparation, promotion and activation approvals. Current platform rollback flags do not close the data-compatibility gate. The source consolidation changes none of those decisions. The prior 401 focused, 618 Windows and nine live v1 parity tests and 20E.5 package rehearsal are historical accepted evidence. This task did not repeat the suites or initiate further release phases. [20E.5 report](20E5_MDC_v2_Final_Release_Readiness_Report.md) · [Decision register](20E5_Release_Decision_Register.md) · [Runbook](20E5_Controlled_Release_and_Recovery_Runbook.md)
