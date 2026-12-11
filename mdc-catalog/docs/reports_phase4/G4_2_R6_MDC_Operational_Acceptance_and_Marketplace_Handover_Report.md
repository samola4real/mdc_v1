# G4.2-R6 — MDC operational acceptance and Marketplace handover

**Accepted.** All 13 core APIs are available on [the stable operational URL](https://maasai-mdc-v1.vercel.app) in the owner-directed, token-free pilot. Task R6 performed read-only operational verification and published the integration handover.

| Release identity | Verified value |
| --- | --- |
| Runtime source | `db21f4cb1c978e1ad8b096f18864761a3dfedc65` |
| Primary | `dpl_CnQWaPMUK7XFnMsMKJ3656Hx2YV4` / `bld_r55zsw3hl` |
| Secondary | `dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn`, protected G4.1 |
| Integration branch | `phase4/g51-g42r4-integration` |
| Marketplace handover | `2.0.3-G4.2-R6`, restricted API wire version `2.0` |

## Independent owner evidence

On 10 December 2026 the owner independently used Postman without API authentication or Vercel bypass tokens and reported all of the following successful statuses.

| # | Operation | Reported HTTP |
| --- | --- | --- |
| 1 | GET API Health | 200 |
| 2 | GET Catalogue Filters | 200 |
| 3 | POST Service Discovery | 200 |
| 4 | POST Validate Provider Publication | 200 |
| 5 | POST Register Provider | 201 |
| 6 | GET Provider | 200 |
| 7 | GET Offering List | 200 |
| 8 | GET Individual Offering | 200 |
| 9 | PATCH Provider | 200 |
| 10 | POST Add Manufacturing Offering | 201 |
| 11 | PATCH Manufacturing Offering | 200 |
| 12 | DELETE Manufacturing Offering | 200 |
| 13 | DELETE Provider | 200 |

The owner observed multiple offerings under one provider, gear and shaft manufacturing under that provider, and retrieval of standard and custom capabilities. Invalid or outdated ETags returned HTTP 412. Updates and deletes using fresh quoted ETags via `X-MDC-If-Match` succeeded. The owner confirmed a completed deletion receipt for the disposable provider and its associated offerings. This evidence is an owner report. Archived R5 automated checks are separate.

## R6A read-only verification

| Check | Result |
| --- | --- |
| Disposable Provider 1 | Its provider GET, individual spur gear GET and splined shaft GET returned HTTP 404. PostgreSQL contained zero providers with either disposable ID and neither of Provider 1's offering IDs. |
| Catalogue integrity | PostgreSQL fingerprints for the retained 5 providers, 8 offerings and 9 certification rows matched the accepted pre-R5 backup. The 70 retained publication records and 99 retained outbox events also matched their accepted fingerprints. |
| Publication state | Both disposable providers' history comprised 16 synced publications and 24 succeeded outbox events. Zero unsettled publications, unsettled synchronization events or live sync leases remained. |
| Semantic consistency | Revision `e8c2fc04efc0983b392206be8f86a872471bc0e6856b8089380faa6b35d3800a` matched in PostgreSQL and Fuseki. The projection marker was a singleton `2.0`. The 1,216-triple graph matched the accepted baseline after removing the revision triple from both read-back copies. |
| Restricted v2 Module 4 | HTTP 200 returned exactly `demo_provider_gears` and `tasowheel_precision_gears`. |
| Deployment routing | Authenticated Vercel metadata confirmed the primary and secondary deployment bindings above. |
| Emergency mechanism | Vercel Firewall was enabled. The exact previously tested write-denial rule was present and inactive on standby. Its six mutation denials were verified in R5. R6 did not toggle it. |

The semantic revision advanced from the R5 post-test revision `056ad81cfcdc23821742f55b1b9b9362f9830825619367459dde99c94bf39d99` as disposable activity settled. The retained rows and manufacturing graph matched the accepted pre-R5 fingerprints. The read-only R6A snapshot stayed stable throughout the check. The independent OneDrive backup recovery gate remained accepted. No new lifecycle mutations were issued in R6.

The R5 automated run passed 34 checks across all 13 operations, including immediate discovery after successful registration, creation, updates and deletion. It removed its disposable providers and recorded successful scope denial and stale ETag results. See [R5 operational HTTP evidence](assets/g42-r6/r5-operational-http.json), [R6 read-only proof](assets/g42-r6/r6-read-only.json), and [alias and package verification](assets/g42-r6/r6-verification-summary.json).

## R6B–R6C documentation and package

Start with the [Marketplace README](../contracts_v2/Marketplace/revisions/G42-R6/package/README.md), [complete API reference](../contracts_v2/Marketplace/revisions/G42-R6/package/02_API_Reference.md), and [current OpenAPI](../contracts_v2/Marketplace/revisions/G42-R6/package/03_OpenAPI_G42-R6.json). The [downloadable ZIP](../contracts_v2/Marketplace/revisions/G42-R6/MDC_Marketplace_Developer_Package_2.0.3-G4.2-R6.zip), [ZIP SHA-256](../contracts_v2/Marketplace/revisions/G42-R6/SHA256SUMS.txt) and [full contents](../contracts_v2/Marketplace/revisions/G42-R6/package/CONTENTS.md) are published together.

The current spec starts from the approved 20D.1 wire contract and earlier restricted G4.2-R2 OpenAPI. Its 13 route/method pairs were matched to the deployed Django route table and Postman requests. Local checks resolved all OpenAPI references, checked 146 JSON Schema components and 28 request/response examples, and verified the historical OpenAPI copy. Fourteen Postman-script cases exercised exact environment scope and independent provider and offering ETag capture, invalidation and preconditions in a local sandbox. The new combined gear-and-shaft example returned HTTP 200 and `valid:true` through the public dry-run endpoint. This check registered no provider. See [combined validation evidence](assets/g42-r6/r6-combined-dry-run.json).

## Remaining boundaries and G5 recommendation

The current pilot is token-free and limited to designated disposable management. The Marketplace package intentionally assigns Provider 2. Permanent Marketplace end-user identity, tenant and ownership checks, administrator authorization and hosted credential custody remain external integration and release gates. The standalone frontend retains its MaaSAI Keycloak role interfaces. The manufacturing restriction on gear quality remains in force. Vercel credential uncertainty remains recorded under the owner's artifact-specific acceptance for this exact deployment and build.

Recommend separate G5 approval to reconcile the accepted backend source, standalone frontend and infrastructure documentation on a dedicated integration review, then verify trigger safety again before an authorized main update. Preserve the active immutable backend and protected fallback throughout that work. R6 left `main`, the permanent checkout, aliases, deployment settings, firewall, credentials and operational data unchanged. The review frontend project and local demonstration environments were preserved. No additional expenditure or deployment occurred.
