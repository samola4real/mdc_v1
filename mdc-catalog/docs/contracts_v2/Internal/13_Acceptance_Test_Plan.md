# MDC v2.0 | Acceptance and regression test plan
Status: planned, not executed. No production mutations. Test with isolated DB and Fuseki graph, fictional uniquely owned fixtures, no secrets in reports. Capture commands, actual results, commit, test counts, fixture IDs, request/response status and redacted evidence, catalogue revisions; clean up only test fixtures. Baseline deployed source ff025fd7b0b9d411cabd7a08f78362767562f6ee; audited main 1d9db3a6ee31b8948315de2175cfe16f01597cdd. Backend shared blobs identical; main adds regression test.

| ID | Test | Expected evidence |
|---|---|---|
| V01 | Version omitted, explicit 1.0, explicit 2.0 body/header, equal header/body, conflict, unsupported | v1 unchanged; v2 only explicit; invalid 400, no write |
| V02 | GET/DELETE header, version cache variation, ETag cross-version | distinct representations; correct strong token, no cache bleed |
| F01 | GET filters v1 vs baseline | exact existing shape and values |
| F02 | GET filters v2 | 3 families, 16 profiles, 6 materials, 15 processes, 8 certs, 3 modes, DIN/ISO, full field definitions |
| F03 | Registry vs validators/schema/examples | every advertised field accepted at correct scope, omitted fields rejected, no deferred codes |
| P01 | All 16 complete validation requests | 200 valid, no DB/RDF mutation |
| P02 | All 16 initial registrations (isolated) | 201, correct IDs, persisted and immediately discoverable |
| P03 | Minimal body, generated offering ID, multiple offerings and types | valid; owner prefix and shared profile scope enforced |
| P04 | Invalid ID, wrong family/category/type, duplicate IDs, wrong scope, metadata, forbidden nested keys | field-level 400; duplicate conflict 409; no mutation |
| P05 | Numeric min/max/exact, integer counts, bool/string/NaN, reversed/empty/null | reject invalid; equal bounds valid, zero holes for block/plate/bracket |
| P06 | Controlled vocab invalid bronze/drilling, custom additions | controlled rejects; custom stores; not searchable |
| P07 | Missing/conditional legacy values | preserve canonical evidence; no invented defaults |
| L01 | GET provider/list/detail | concise correct fields, accurate summaries, no evidence leakage |
| L02 | Name-only PATCH, update module, lead time | unrelated fields/evidence unchanged; updated ETag |
| L03 | Replace one bound, null clear, bounding box dimension patch | record replacement, component merge, correct explicit removal |
| L04 | Arrays replaced/empty, hidden legacy candidates, remove selected type | editable values replaced; hidden evidence preserved; no orphan active capability |
| L05 | Family-only legacy unrelated edit | succeeds without fake support |
| L06 | Immutable fields, wrong scope, empty patch, type list invalid | 400, atomic no mutation |
| L07 | Provider and offering ETag missing/stale/current/concurrent | 428/412/200; only one competing update succeeds |
| L08 | Add offering no ETag, duplicates | 201, 409; provider aggregate revision refresh |
| L09 | Deactivate/reactivate, provider status transitions | discovery excluded/restored; authorization enforced |
| L10 | Delete offering/provider, history redaction, no stale search | permanent deletion, unrelated data intact |
| L11 | Simulate sync failure after register/update/add/delete | 503 pending committed IDs; recovery no repeat write |
| L12 | Simulate precommit DB failure | failed, no committed state; distinct from pending |
| S01 | 16 consumer queries, classification-only | eligible candidates and selected type only |
| S02 | Exact, full coverage, overlap insufficient, one-sided thresholds, incomplete bounds | expected internal truth table incl unknown |
| S03 | Tolerance/Ra finer achievable, max-only insufficient | correct threshold result across 3 families |
| S04 | Weight min/max, batch min/max, lead maximum vs deadline | correct scalar and deadline comparison |
| S05 | Gear quality DIN/ISO same standard, different/unsupported/AGMA | no unsupported equivalence; v1 preserved |
| S06 | Hole count zero, negative, fractional and bracket RDF | exact zero survives round trip; invalid rejected |
| S07 | Materials OR, child->parent, not reverse, process/cert AND | expected strict eligibility; no grade inference |
| S08 | Multi-type/multi-offering constraints, no pooling | correct per-offering match, selected type projection |
| S09 | Unconfirmed part type, inactive provider, unknown required evidence | excluded; no automatic lenient fallback |
| S10 | Empty results vs unavailable/stale graph | 200 [] vs 503 |
| S11 | Option B actual capabilities, business data, ordering, count | no match arrays or metadata; stable order; count correct |
| S12 | Legacy approximate weight, conditional lead time, missing shaft lower, unknown Ra | no false strict match or misleading projection |
| R01 | Same fixtures canonical, RDFLib and remote Fuseki | equivalent internal eligibility and public results |
| R02 | Mutation during query, revision guard, failure | no mixed revision, no stale fallback |
| R03 | All existing v1 and legacy catalogue tests | unchanged known behavior; document discrepancies, no global flip |
| R04 | v1 requests against newly registered v2 records | faithful mappings only; no fabricated evidence; no invalid historical records |
| A01 | Authorized vs unauthorized reads/writes, ownership and status | actual permission checks; deny unsafe operations |
| A02 | CORS custom header allowed, ETag exposed | Marketplace integration works without secret exposure |
| A03 | Postman example execution after release in isolated target | expected HTTP; recorded actual candidate identities; no production tests |

## Exit criteria
All focused and existing regression suites green or explicit documented exception approved; local and remote parity; schema examples independently validated; negative tests prove no changes; no stale discovery or evidence loss; production authorization, version header/CORS, ETag and standard applicability verified; recovery behavior demonstrated. Do not treat generated document checks as these runtime tests. Implementation report must give exact commit, commands, results, unresolved blockers, changed files, migration decision, DB/RDF evidence and safe main/local consolidation when authorized. Separate release approval before Production; hosted frontend/Keycloak acceptance remains deferred.
