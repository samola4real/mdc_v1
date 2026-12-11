# MDC operational pilot API reference

Base URL `https://maasai-mdc-v1.vercel.app`. All paths below are relative to that origin. The [deployed OpenAPI](03_OpenAPI_G42-R6.json) gives body and response schemas. The [read and validation examples](examples/02_Reads_and_Validation.json), [lifecycle request and response examples](examples/01_Lifecycle.json), and [discovery examples](examples/03_Discovery.json) provide representative JSON. The examples describe disposable data and may differ from live results.

## Headers and version selection

| Header | Usage |
| --- | --- |
| `Accept: application/json` | Recommended. |
| `Content-Type: application/json` | Send on requests with a JSON body. |
| `X-MDC-Contract-Version: 2.0` | Use on v2 GET and DELETE. On JSON POST and PATCH where the body negotiates the version, either this header or the body field `contract_version` selects v2. Both must agree if supplied. Health uses its existing v1 payload. |
| `X-MDC-If-Match` | Send the target's current, quoted strong ETag on the two PATCH and two DELETE operations. Standard `If-Match` is supported. If both are sent, values must agree. |
| `Accept-Encoding: identity` | Useful when capturing a strong ETag through an intermediary. Keep the complete quoted header value. |

The pilot uses No Auth. Existing API v1 reads remain available with their established representation. Omitting both version selectors normally selects v1. The six restricted lifecycle operations require explicit v2. Never substitute a v1 ETag for a restricted v2 ETag.

## 13 core operations

| # | Operation | Method and path | Request and successful response |
| --- | --- | --- | --- |
| 1 | API health | `GET /api/health` | No body. 200 returns `contract_version: "1.0"`, `status: "ok"`, and `service: "maasai-mdc"`. |
| 2 | Catalogue filters | `GET /api/catalog/filters` | Select v2 in the header. 200 returns the current restricted registry, controlled options, capability field definitions and profiles. |
| 3 | Service discovery | `POST /api/service-discovery/search` | Send `request_id`, `consumer_id`, a consistent `service_category`, `part_family` and `part_type`, and optional `requirements`. 200 returns strict Option B eligibility, including valid zero results. |
| 4 | Validate provider publication | `POST /api/provider-publication/validation` | Send the full proposed provider and offering declaration. 200 returns `valid: true`, `contract_version` and `message`. This dry run performs no publication. |
| 5 | Register provider | `POST /api/provider-publication` | Send `provider_id`, `provider_name`, `country`, at least one offering and optional certifications/custom information. 201 returns a completed receipt with `provider_id`, `offering_ids`, and a provider ETag. |
| 6 | Get provider | `GET /api/providers/{provider_id}` | Path ID identifies a designated provider. 200 returns provider details, offering summaries and a provider ETag in v2. |
| 7 | List offerings | `GET /api/providers/{provider_id}/offerings` | Path ID identifies the owning provider. 200 returns simplified offerings for that provider. Fetch each individual offering for its ETag. |
| 8 | Get individual offering | `GET /api/offerings/{offering_id}` | The path uses the exact offering ID. 200 returns simplified capabilities, provider ID and the offering's ETag in v2. |
| 9 | PATCH provider | `PATCH /api/providers/{provider_id}` | Send current provider ETag and a sparse body containing editable fields such as `provider_name`, `country`, `certifications` or `custom_provider_fields`. Status changes are administrator-gated. 200 returns a completed receipt and fresh provider ETag. |
| 10 | Add offering | `POST /api/providers/{provider_id}/offerings` | Send one offering object with classification, supported types, and applicable capabilities. 201 returns the completed receipt, new offering ID and its ETag. |
| 11 | PATCH offering | `PATCH /api/offerings/{offering_id}` | Send current offering ETag and sparse approved changes to name, active status, supported types, capabilities or custom fields. 200 returns a completed receipt and fresh offering ETag. |
| 12 | Delete offering | `DELETE /api/offerings/{offering_id}` | No body. Use current offering ETag and explicit v2. 200 returns a completed receipt and applicable IDs. |
| 13 | Delete provider | `DELETE /api/providers/{provider_id}` | No body. Use current provider ETag and explicit v2. 200 returns a completed receipt and removes associated offerings. |

## Manufacturing declarations and discovery

Fetch filters on form load. Use `service_categories`, `part_families`, `part_types`, `family_profiles`, `part_type_profiles`, `generic_profiles` and `field_definitions`. The current registry ID is `2.0-gear-quality-restricted`. A [recorded filter response](examples/05_Catalogue_Filters.json) provides a snapshot. Refresh live filters before constructing requests.

Use consistent category, family and type. Each offering has a name and a nonempty `supported_part_types` array of objects such as `{"part_type":"spur_gear"}` for a new v2 type-specific declaration. Supply only applicable family or type capabilities. When supplying an offering ID, use the provider ID followed by an underscore and a lowercase identifier. An offering ID can also be generated by MDC when omitted. Capability declarations use positive values and ordered bounds according to the profile. Unknown manufacturing evidence stays absent. A provider can publish multiple offerings across families.

Generic groups cover controlled materials and optional grades, processes and optional delivery mode, batch size, lead time, certifications, surface finish and weight. Certification codes are objects such as `{"code":"ISO9001_2015"}` and can be declared at provider or offering level. Use controlled codes from filters. `custom_provider_fields` supports descriptive fields and additional certifications. `custom_offering_fields` supports production mode, industries served and other service information. `custom_capability_fields` supports descriptive technical records, additional materials and additional processes. Custom declarations supply context and are outside strict eligibility criteria. Full provider/offer details and Option B responses have different projections.

For discovery, place common gear and shaft specifications under `requirements.part_family_specifications`, and fields for the selected type under `requirements.part_type_specifications`. Metal technical fields use the part-type scope. Use `requirements.generic_requirements` for approved generic criteria. Numeric exact or range operators follow the field definitions. Materials are alternatives where the approved matching rule permits them. Required processes and certifications are AND conditions. One offering must satisfy all applicable mandatory requirements. Missing evidence cannot satisfy them. Option B returns actual evidenced capabilities, results at offering level, and no score or ranking.

Under the restricted registry, `gear_quality_standards` stays empty and gear quality is absent from field definitions and profiles. Explicit gear-quality requirements, declarations and removal attempts are rejected. Restricted v2 responses suppress gear-quality data. Unrelated sparse updates preserve hidden evidence. Destructive changes that affect protected evidence are rejected. Unvalidated cross-system and cross-edition conversions remain excluded. Ask the consumer to revise any blocked requirement explicitly.

## Concurrency and semantic completion

Use sparse PATCH. Omitted fields are preserved. Supplied editable arrays replace that collection. A supplied numeric range replaces its value. Scope validation uses the resulting record. Keep offering and provider IDs, service category and family fixed during PATCH. Reclassify by creating an appropriate offering.

A completed publication receipt means the database mutation and its authoritative semantic projection are visible. Search can immediately verify the updated state. A committed pending receipt means the operation may already have changed PostgreSQL. Follow [errors and recovery](06_Errors_and_Recovery.md) before considering any retry.
