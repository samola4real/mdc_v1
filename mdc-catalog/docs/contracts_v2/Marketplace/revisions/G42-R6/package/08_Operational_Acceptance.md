# Operational acceptance summary

## Owner-confirmed independent Postman evidence

On 10 December 2026 the owner reported that all 13 operations passed against the stable operational URL without API authentication or Vercel bypass tokens. HTTP 201 was returned for provider registration and adding an offering. Each other successful core operation returned HTTP 200.

The owner confirmed gear and shaft offerings under a single provider, multiple manufacturing offerings, retrieval of standard and custom capabilities, HTTP 412 rejection of invalid or outdated ETags, fresh-ETag updates and deletions using `X-MDC-If-Match`, and a completed provider deletion with its associated offerings removed. These are owner observations.

## Automated evidence

The earlier live R5 run verified 13 core operations across 34 HTTP checks. It exercised both disposable IDs, immediate discovery throughout the lifecycle, stale preconditions and denial outside the designated scope. R6A subsequently used read-only access. Disposable Provider 1 and both named offerings returned 404 and were absent from the database. The retained 5 providers, 8 offerings and 9 certification rows matched their accepted fingerprints. Historical publication and outbox fingerprints matched. The disposable scope held 16 synced publications and 24 succeeded synchronization events, with zero unsettled publications or events and zero active sync leases. PostgreSQL and the 1,216-triple Fuseki graph agreed on semantic revision `e8c2fc04efc0983b392206be8f86a872471bc0e6856b8089380faa6b35d3800a` with the singleton `2.0` projection marker. The authoritative graph matched the accepted manufacturing baseline after the revision triple was excluded.

Restricted v2 Module 4 returned exactly `demo_provider_gears` and `tasowheel_precision_gears`. The primary remained on deployment `dpl_CnQWaPMUK7XFnMsMKJ3656Hx2YV4`, build `bld_r55zsw3hl`, source `db21f4cb1c978e1ad8b096f18864761a3dfedc65`. The protected secondary remained on G4.1 `dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn`. The emergency denial rule was verified present and on standby in read-only inspection. The earlier activation run proved its six mutation denials.

The current pilot remains open until owner-directed closeout. The package does not establish a permanent security model, verified Marketplace user authorization or approved DIN/ISO gear-quality exposure.
