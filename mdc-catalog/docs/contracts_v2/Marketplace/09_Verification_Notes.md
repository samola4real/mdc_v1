# Offline package verification — 5 December 2026

- 145 component schemas checked for Draft 2020-12 syntax.
- 90 positive example/schema checks passed, including embedded OpenAPI examples.
- 11 representative negative schema cases passed: public evidence field, deferred material, deferred process, provider exact, deferred quality standard, public match policy, generic quality, mixed exact and range, public match object, negative holes, fractional holes.
- All 16 publication/search/response triples checked for identifier, classification and illustrated numeric/generic matching consistency. This is a document-level check, not an execution of the MDC matcher.
- All JSON parsed and both XLSX ZIP structures verified; workbook preview and PDF rendered for review.
- OpenAPI YAML parsed and schema examples checked; a dedicated full OpenAPI specification validator was unavailable. Postman collection/environment generated and JSON parsed; not imported into or executed with Postman.
- Contextual rules (cross-field order, ownership, selected part-type scope, authorization, recursive prohibited custom keys, resulting PATCH state and evidence) require server enforcement beyond JSON Schema.
- The 12 proposed harmonized operations are in OpenAPI. Health and legacy catalogue search remain unchanged outside the v2 schema.
- No backend code, live API, database or Fuseki tests were run. All outputs are proposed contracts, not actual responses. DIN/ISO class domains, conditional legacy evidence, ETag/CORS, authorization, runtime compatibility and parity are release checkpoints.
- Deferred vocabulary expansion/dynamic extension/AI enrichment is excluded.
- Safety: Postman defaults to an invalid target with mutations disabled; writes require explicit opt-in and an isolated v2 environment.
