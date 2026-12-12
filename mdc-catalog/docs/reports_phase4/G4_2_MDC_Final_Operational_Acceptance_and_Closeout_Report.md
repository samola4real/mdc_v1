# G4.2 final operational acceptance and closeout

**Accepted and closed on 12 December 2026.** The owner accepted all 13 MDC core APIs after independent Postman testing. Closeout covers the API pilot release gates. The public pilot remains open until owner-directed closeout.

## Accepted release and developer package

- Primary public base URL [maasai-mdc-v1.vercel.app](https://maasai-mdc-v1.vercel.app), serving deployment dpl_AR9C9vNv2NQe23DR77F6XmRhC3Sj, build bld_q79dyclio, source 2bf88cfa0e251ba893dd49e5bfaed489f13e2d4a. The protected secondary still points to dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn.
- [Marketplace Developer Package 2.0.6-G4.2-R7B](../contracts_v2/Marketplace/revisions/G42-R7B-2.0.6/MDC_Marketplace_Developer_Package_2.0.6-G4.2-R7B.zip) is the accepted package. Its verified ZIP SHA-256 is 9f7e60f9893569f279807584f1f03a141ec2569c62e61edd98a3e0f4addc441d. The archived collection supports payload-defined IDs and independent requests. The automated workflow retains scoped ETags and mutation guards. Contract v2.0 remains in force. [Package checksums](../contracts_v2/Marketplace/revisions/G42-R7B-2.0.6/SHA256SUMS.txt)
- The prior artifact-specific credential exception remains limited to this deployment and build. The emergency write block is on standby and both generated deployment host write holds are active. Vercel reports zero configured IP rules. The standalone frontend and Keycloak remained in place, and localhost:3000 returned HTTP 200.

## Independent owner evidence

| Owner-observed operation | Result |
| --- | --- |
| Publish test_provider05 independently | 201 |
| Publish test_provider05_splined_shaft independently | 201 |
| Get published Tasowheel provider | 200 |
| List published Tasowheel offerings | 200 |
| Delete test_provider05 and its associated offerings | 200 |

The owner accepted the remaining operations using the previously submitted Postman evidence. These are owner results. Automated operational acceptance independently recorded 68 passed HTTP checks over all 13 operations, including immediate discovery and retained-record protections. [R7B operational report](G4_2_R7B_MDC_Published_Catalogue_Read_Correction.md)

## Read-only closeout verification

| Gate | Actual evidence |
| --- | --- |
| Test record cleanup | Zero provider rows and zero associated or prefixed offering rows for test_provider05. No matching identity in the authoritative graph. Provider GET, offering list and the exact shaft GET returned 404. |
| Retained catalogue integrity | Repeatable Read, Read Only PostgreSQL checks matched baseline hashes for all five non-dynamic providers, eight offerings and nine certifications. Tasowheel provider detail and offering list returned 200. |
| Other pilot records | Operational totals were eight providers, eleven offerings and fifteen certifications, including three dynamic providers. Their presence accounts for the higher entity counts than the R7B backup, which contained one dynamic provider. The full canonical snapshot and graph differ from that backup. The separately compared retained fingerprints match. The existing dynamic records were preserved. |
| Authoritative synchronization | PostgreSQL and Fuseki agreed on a22d41cf8ae540025eebd62bf4d36b51af0e51bc1c94e6dbb3eac701b7f93693, stable across the check. Fuseki had 1,744 triples and a singleton 2.0 marker. PostgreSQL had 183 outbox events with none unsettled and zero active synchronization leases. |
| Audit and recovery | The test provider's create, update and delete history remains, with one synced publication each. The previously independently recovered R7B archive still matches its ciphertext checksum. Its earlier revision remains historical recovery evidence, separate from a current-state backup. |

[Sanitized operational evidence](assets/g42-r7b-final/operational-readonly.json)

No operational data, graph, alias, deployment or configuration changes were made. Closing G4.2 does not close the temporary pilot or establish actual Marketplace authorization. Repository consolidation is pending separate approval. [G5 approval packet](G5_MDC_Repository_Consolidation_Plan.md)
