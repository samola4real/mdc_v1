# Phase 3 acceptance traceability matrix
All 43 approved Phase 2 test IDs reproduced from the original acceptance plan. Assignment is a planning recommendation. Every ID is rechecked in 20D, with appropriate prior evidence and reruns. Status for all rows: **NOT RUN**.

| ID | Test | Expected evidence | Primary task | Integrated gate |
|---|---|---|---|---|
| V01 | Version omitted, explicit 1.0, explicit 2.0 body/header, equal header/body, conflict, unsupported | v1 unchanged; v2 only explicit; invalid 400, no write | 20A | 20D |
| V02 | GET/DELETE header, version cache variation, ETag cross-version | distinct representations; correct strong token, no cache bleed | 20B | 20D |
| F01 | GET filters v1 vs baseline | exact existing shape and values | 20A | 20D |
| F02 | GET filters v2 | 3 families, 16 profiles, 6 materials, 15 processes, 8 certs, 3 modes, DIN/ISO, full field definitions | 20A | 20D |
| F03 | Registry vs validators/schema/examples | every advertised field accepted at correct scope, omitted fields rejected, no deferred codes | 20A | 20D |
| P01 | All 16 complete validation requests | 200 valid, no DB/RDF mutation | 20A/20B (validation/write) | 20D |
| P02 | All 16 initial registrations (isolated) | 201, correct IDs, persisted and immediately discoverable | 20B/20C (persist/search) | 20D |
| P03 | Minimal body, generated offering ID, multiple offerings and types | valid; owner prefix and shared profile scope enforced | 20A/20B (validation/write) | 20D |
| P04 | Invalid ID, wrong family/category/type, duplicate IDs, wrong scope, metadata, forbidden nested keys | field-level 400; duplicate conflict 409; no mutation | 20A/20B (validation/write) | 20D |
| P05 | Numeric min/max/exact, integer counts, bool/string/NaN, reversed/empty/null | reject invalid; equal bounds valid, zero holes for block/plate/bracket | 20A/20B (validation/write) | 20D |
| P06 | Controlled vocab invalid bronze/drilling, custom additions | controlled rejects; custom stores; not searchable | 20A/20B (validation/write) | 20D |
| P07 | Missing/conditional legacy values | preserve canonical evidence; no invented defaults | 20B | 20D |
| L01 | GET provider/list/detail | concise correct fields, accurate summaries, no evidence leakage | 20B | 20D |
| L02 | Name-only PATCH, update module, lead time | unrelated fields/evidence unchanged; updated ETag | 20B | 20D |
| L03 | Replace one bound, null clear, bounding box dimension patch | record replacement, component merge, correct explicit removal | 20B | 20D |
| L04 | Arrays replaced/empty, hidden legacy candidates, remove selected type | editable values replaced; hidden evidence preserved; no orphan active capability | 20B | 20D |
| L05 | Family-only legacy unrelated edit | succeeds without fake support | 20B | 20D |
| L06 | Immutable fields, wrong scope, empty patch, type list invalid | 400, atomic no mutation | 20B | 20D |
| L07 | Provider and offering ETag missing/stale/current/concurrent | 428/412/200; only one competing update succeeds | 20B | 20D |
| L08 | Add offering no ETag, duplicates | 201, 409; provider aggregate revision refresh | 20B | 20D |
| L09 | Deactivate/reactivate, provider status transitions | discovery excluded/restored; authorization enforced | 20B | 20D |
| L10 | Delete offering/provider, history redaction, no stale search | permanent deletion, unrelated data intact | 20B | 20D |
| L11 | Simulate sync failure after register/update/add/delete | 503 pending committed IDs; recovery no repeat write | 20B | 20D |
| L12 | Simulate precommit DB failure | failed, no committed state; distinct from pending | 20B | 20D |
| S01 | 16 consumer queries, classification-only | eligible candidates and selected type only | 20C | 20D |
| S02 | Exact, full coverage, overlap insufficient, one-sided thresholds, incomplete bounds | expected internal truth table incl unknown | 20C | 20D |
| S03 | Tolerance/Ra finer achievable, max-only insufficient | correct threshold result across 3 families | 20C | 20D |
| S04 | Weight min/max, batch min/max, lead maximum vs deadline | correct scalar and deadline comparison | 20C | 20D |
| S05 | Gear quality DIN/ISO same standard, different/unsupported/AGMA | no unsupported equivalence; v1 preserved | 20C | 20D |
| S06 | Hole count zero, negative, fractional and bracket RDF | exact zero survives round trip; invalid rejected | 20C | 20D |
| S07 | Materials OR, child->parent, not reverse, process/cert AND | expected strict eligibility; no grade inference | 20C | 20D |
| S08 | Multi-type/multi-offering constraints, no pooling | correct per-offering match, selected type projection | 20C | 20D |
| S09 | Unconfirmed part type, inactive provider, unknown required evidence | excluded; no automatic lenient fallback | 20C | 20D |
| S10 | Empty results vs unavailable/stale graph | 200 [] vs 503 | 20C | 20D |
| S11 | Option B actual capabilities, business data, ordering, count | no match arrays or metadata; stable order; count correct | 20C | 20D |
| S12 | Legacy approximate weight, conditional lead time, missing shaft lower, unknown Ra | no false strict match or misleading projection | 20C | 20D |
| R01 | Same fixtures canonical, RDFLib and remote Fuseki | equivalent internal eligibility and public results | 20C | 20D |
| R02 | Mutation during query, revision guard, failure | no mixed revision, no stale fallback | 20C | 20D |
| R03 | All existing v1 and legacy catalogue tests | unchanged known behavior; document discrepancies, no global flip | 20C | 20D |
| R04 | v1 requests against newly registered v2 records | faithful mappings only; no fabricated evidence; no invalid historical records | 20C | 20D |
| A01 | Authorized vs unauthorized reads/writes, ownership and status | actual permission checks; deny unsafe operations | 20D | 20D |
| A02 | CORS custom header allowed, ETag exposed | Marketplace integration works without secret exposure | 20D | 20D |
| A03 | Postman example execution after release in isolated target | expected HTTP; recorded actual candidate identities; no production tests | 20D | 20D |

## Evidence template per acceptance ID
For each row, record actual test module/class/name, exact command, code SHA, isolated environment, fixture IDs, expected and actual output, pass/fail/skip/block status, sanitized evidence path, and any regression or deviation. A skipped remote integration test is not a pass. Report mock vs real backend. Do not copy test counts from earlier milestones.

## Regression groups
- Contract/routes: public_api_contract, api_foundation, production_route_safety, demo_api_foundation, provider_publication_validation_api, registry.
- Persistence and writes: provider_publication_api, provider_lifecycle_write_api, provider_detail_api, provider_persistence_models, m1/m2/m3/m4 lifecycle, p32 ETag, p33 Fuseki auth, sync concurrency/recovery.
- Discovery: service_discovery_search_serializer/normalizer/endpoint/response_contract, local_matcher, lenient, local_search_response, matching_alignment, fuseki_matching_alignment, fuseki_integration, runtime_search, SPARQL builder/service, task16e certifications, task16f spline correction.
- Run all existing `tests` modules before work and at the integrated gate. Specific module names and isolated execution requirements in prompts. No test expectations changed to conceal v1 regressions.
- Release-specific read-only smoke is separate 20E; no production writes or deployment authorized here.
