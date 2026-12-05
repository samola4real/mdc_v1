# MDC v2.0 | Internal technical development package
**5 December 2026 · Phase 1 approved / Phase 2 documentation only**

## Decision record and scope
All 16 publication profiles, validation and registration responses, 17 lifecycle decisions, 24 consumer decisions plus nine observations, Option B and all three Phase 1 decisions approved. Deferred: vocabulary expansion (including bronze, brass, copper, drilling and polishing), dynamic vocabulary proposals/registry, new searchable technical parameters, AI enrichment, hosted frontend and Keycloak acceptance. No implementation or deployment authorized. Public contracts in Marketplace package are companion source of truth; this package is not a Codex execution authorization.

## Baseline and source review
Main 1d9db3a6ee31b8948315de2175cfe16f01597cdd, accepted Stage B ff025fd7b0b9d411cabd7a08f78362767562f6ee. Earlier read-only comparison: 182 backend files in accepted source, 183 on main; shared blobs identical; added test_task16f_spline_correction.py. No new runtime verification. Sources below pinned to main:
- [apps/api/public_contract.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/api/public_contract.py)
- [apps/api/service_discovery_publication_serializers.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/api/service_discovery_publication_serializers.py)
- [apps/api/service_discovery_search_serializers.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/api/service_discovery_search_serializers.py)
- [apps/api/provider_lifecycle_serializers.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/api/provider_lifecycle_serializers.py)
- [apps/api/lifecycle_security.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/api/lifecycle_security.py)
- [apps/providers/provider_lifecycle_write_service.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/providers/provider_lifecycle_write_service.py)
- [apps/providers/service_discovery_db_repository.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/providers/service_discovery_db_repository.py)
- [apps/providers/catalogue_sync_service.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/providers/catalogue_sync_service.py)
- [apps/ontology/vocabularies.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/ontology/vocabularies.py)
- [apps/ontology/mappings.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/ontology/mappings.py)
- [apps/ontology/service_discovery_registry.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/ontology/service_discovery_registry.py)
- [apps/ontology/service_discovery_rdf_generator.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/ontology/service_discovery_rdf_generator.py)
- [apps/search/service_discovery_local_matcher.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/search/service_discovery_local_matcher.py)
- [apps/search/service_discovery_matching_alignment.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/search/service_discovery_matching_alignment.py)
- [apps/search/service_discovery_sparql_query_builder.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/search/service_discovery_sparql_query_builder.py)
- [apps/search/service_discovery_runtime_search.py](https://github.com/samola4real/mdc_v1/blob/1d9db3a6ee31b8948315de2175cfe16f01597cdd/mdc-catalog/backend/apps/search/service_discovery_runtime_search.py)

## Architecture and implementation work packages (proposed, not initiated)
| Task | Scope | Deliverable / gate |
|---|---|---|
| A | Explicit version negotiation, no global flip, propagate version to canonical search and publication auditing | v1 baseline and version tests |
| B | Registry projections and filter API; fixed verified codes; no dynamic registry DB | One field authority, 16 profiles, form metadata |
| C | Publication v2 shape validator, internal enrichment, version-aware normalization, errors | 16 valid/invalid tests, original request persists, no validation mutation |
| D | Lifecycle version-aware reads, capability merge under transaction, ETags, evidence and explicit removal | PATCH/DELETE concurrency and sync tests |
| E | Consumer validator, classification scopes, Option B response | Strict-only v2 and no internal leaks |
| F | Version-aware comparison functions, material directional OR, numeric semantics | Truth-table and v1 regression tests |
| G | RDF/DB reconstruction, country/business projection, revision guard | Canonical/RDFLib/Fuseki parity |
| H | Integration acceptance, docs/schema sync and safety | Test evidence + independent review |
| I | Existing demo frontend alignment if later authorized | Reuse existing Brave session and localhost:3000/demo; no extra instances |
| J | Release planning and deployment only after explicit approval | Verified target, authorization, rollback plan |

## Canonical mapping and version control
Retain current provider/Offering JSON fields and PostgreSQL/Fuseki infrastructure. No dynamic vocabulary tables in scope; no schema migration expected but verify. v1 untouched validators/projection/default semantics. v2 uses explicit adapter with same canonical model. Current write service hardcodes publication.contract_version=1.0; propagate selected version for all mutations. Keep original submitted payload, normalized canonical snapshot, internal publication/sync events. GET logic belongs in views/get_views.py and POST in views/post_views.py per project convention. Reuse shared services rather than duplicated engines. API error format and compatibility tests must remain endpoint-specific. No new URL version, no provider-specific hardcoding. Canonical controlled records internally contain unit, source_type, confidence, applicable quality comparison rule. New confirmed offering/type support uses provider_confirmed / declared only for new declarations; preserve existing source notes, raw, unknown, qualifiers, approximate markers. Do not blanket-rewrite historical records.

## Registry and field alignment
Use approved public profile definitions from companion filter fixture. Gear common module, diametral_pitch, teeth, outside diameter, gear_quality, tolerance; shaft common length, outer diameter, tolerance. Plain shaft principal diameter hidden in v2; preserve historical values. Metal profiles all at selected type level, prismatic bounding box + holes + tolerance; bracket adds both flanges; rotational diameter/length/tolerance; bushing optional flange. Registry currently classifies certain Metal fields as family common although publication rejects Metal family capabilities; resolve in v2 adapter not by copying all scopes. Gear quality DIN/ISO only for supported lower-is-better accuracy systems; AGMA not deleted. All six materials, 15 processes, eight cert codes and three modes verified from source. No dynamic vocabulary extension. Generic tolerance/quality removed from v2 public fields but retained internally. Custom information descriptive only; no inferred searchable concepts.

## Lifecycle transactions and ETags
On mutation: negotiate version; validate shape and authorization; load target and lock under existing transaction; compare opaque ETag; merge v2 editable fields at leaf capability level; validate resultant canonical state and identity/type scope; preserve untouched/unchanged evidence and hidden legacy declarations; persist atomic resource + publication + sync event; commit; synchronize authoritative catalogue; return completed only if verified. If committed but sync incomplete return 503 publication_pending with IDs; if no commit return distinct failed. No blind retries including deletion. Null removes current leaf capability, numeric record replaces entire record, bounding-box components merge, arrays replace visible editable set and [] clears optional collections. Preserve hidden inactive/unknown evidence; explicit removal must not reactivate it; type removal removes active scoped capabilities. Legacy family-only read may list no confirmed types, unrelated updates valid. Prevent identifiers/family/category mutation. Provider status restricted; offering active toggle not deletion. Existing permanent deletion/redaction and sync recovery kept.

Strong ETags: preserve legacy token scheme for v1; define version-specific representation token with resource identity, revision and representation version for v2; check under lock; ensure stable exact representation and invalidation on all relevant changes. Do not use v1 token for v2. Current Vercel-compatible X-MDC-If-Match or If-Match, reject conflicting values; 428 missing, 412 stale. Add offering does not require token but refresh provider aggregate. Verify CORS allows version/precondition headers and exposes ETag. Vary cache by version or disable caching. Actual serialization/ETag choice is an implementation design point, not yet tested.

## Synchronization and response fidelity
Reuse canonical active-record DB projection and existing revision-aware Fuseki runtime. Country exists in RDF but not candidate SELECT. production_mode and industries_served not carried through current reconstruction. Add explicit allowlisted fields across DB/YAML/RDF retrieval and projection, or revision-consistent DB enrichment, never unguarded lookup mixing revisions. Candidate response reflects same evidence used for strict comparison. Omit unsupported or ambiguous values, no internal metadata. Validate local, RDFLib, remote Fuseki parity including zero integer values and units. Do not expose detailed internal matcher through public v2. Protect existing permanent Cloudflare tunnel, Neon and Vercel settings; do not alter infrastructure during code implementation without separate authorization.

## Outstanding implementation/release checkpoints
1. Verify actual DIN/ISO accuracy-system editions and valid class ranges with domain expertise; current positive integer class syntax is provisional. No guessed ranges or crosswalk.
2. Define exact eligibility/projection of conditional and approximate historical values, particularly TSW; apply approved conservative policy. If data not faithfully comparable, mark unknown and omit; no invented lower limits.
3. Test whether v1 Metal scope repair changes legacy outcomes; preserve existing v1 behaviour by default, isolate any intended repair for explicit review.
4. Check schema/migration and canonical validator reuse; v2 new bracket holes and prismatic tolerance must not fail legacy validator internally.
5. Implement permission boundaries before unrestricted production access; existing demo authorization is not production-grade. Hosted frontend/Keycloak stays on hold.
6. Confirm status/error codes and version-neutral negotiation errors with actual implementation; exact error code names beyond approved examples are design conventions.
7. Complete version/ETag/cache/CORS tests, production recovery and release/rollback plan. No live v2 endpoint exists yet.

## Delivery workflow after explicit authorization
Create task prompts in mdc-catalog/docs/prompts_phase4/ and reports in mdc-catalog/docs/reports_phase4/. Codex implementation plus verification plus safe main consolidation and permanent local sync within same task when checks pass, no unrelated changes or secret disclosure. Independent ChatGPT review of reports and actual evidence. Keep permanent local checkout/stashes safe. Production release approval separate. This package is a planning artifact only.
