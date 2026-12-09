# MDC Marketplace Developer Package 2.0.2-G4.2-R2

The wire contract remains **2.0**. Start with this guide and the [Marketplace checklist](MARKETPLACE_ACCEPTANCE.md). In the downloadable ZIP, `03_OpenAPI_G42-R2.json` describes the active read profile and the accepted candidate's gated lifecycle. [Download the integration ZIP](MDC_Marketplace_Developer_Package_2.0.2-G4.2-R2.zip) The unmodified 20D.1, G4.1-R1 and G4.2-R1 inputs are under `reference/`. When reading the historical full-scope guide and examples, apply the temporary restrictions described here.

## What is live

| API | Access on current G4.1 | G4.2-R1 candidate when separately enabled |
| --- | --- | --- |
| `GET /api/health`, `GET /api/catalog/filters`, `POST /api/service-discovery/search` | Health and public discovery reads. Filters and discovery support v1 and restricted v2. | Same public scope. In the proposed integration environment, Vercel protection applies before MDC. |
| `POST /api/provider-publication/validation`, provider detail, offering list/detail | Trusted v1 and v2 operations. Validation is read-only. V2 detail responses suppress gear-quality declarations. | Same, with restricted strong ETags for v2 details. |
| Registration, provider PATCH, add offering, offering PATCH, offering DELETE and provider DELETE | Publication disabled. | Explicit v2 with trusted service authentication, required actor attribution and the restricted policy. V1 and omitted/default mutation requests remain denied. |

Live public base is `https://maasai-mdc-v1.vercel.app`. Use the separate approved synthetic base for any write example. The Postman collection deliberately defaults to a reserved `.invalid` host. Its original 20D.1 Postman files are included under `reference/` for provenance only.

## Consumer and provider workflow

1. Request `X-MDC-Contract-Version: 2.0` on reads. On requests with an approved contract body, `contract_version: "2.0"` is also supported. If both are present they must agree. DELETE has no body. A client with no version indication gets v1 behavior.
2. Build technical forms from current filters. In restricted mode `registry_version` is `2.0-gear-quality-restricted`. The `gear_quality_standards` array is empty and the gear-quality definition and profile references are absent. A mandatory gear-quality requirement returns HTTP 400. Ask the user to revise their requirements explicitly. Never drop a requirement to obtain results. For other requirements expect strict Option B eligibility, including valid HTTP 200 empty results and no inferred or cross-system/cross-edition quality equivalence. Examples under `examples/read/` cover filters, positive and zero-result discovery and quality errors.
3. Providers validate a full proposal before registration. The validation POST performs no publication. Use a provider identifier bound server-side to the verified tenant and offering identifiers with the required provider prefix. Do not copy synthetic fixture IDs into the live catalogue. A 201 registration returns provider and offering identifiers and a strong provider ETag. Add offering returns the new offering identifier and its ETag. The offering list is a read operation. Get the target provider or offering detail to obtain the exact resource ETag for a mutation.
4. Compose sparse PATCH payloads. Omitting a field preserves it. An explicit gear-quality field, including a null removal attempt, returns HTTP 400. An edit that remaps protected underlying evidence or changes its applicability returns HTTP 403. Deactivation is reversible where scope and evidence remain intact. Reactivating a protected offering or its inactive provider is denied pending a separate approved policy. An eligible administrator DELETE uses existing tombstone and redaction behavior. Protected current, child or historical evidence that would be erased, including retained aggregate sibling evidence, makes deletion ineligible.
5. For PATCH and DELETE send the exact quoted strong token from a current scoped GET or applicable completed receipt using `If-Match`. Use `X-MDC-If-Match` on Vercel when the intermediary requires the supported equivalent transport header. Never mix v1, unrestricted v2, restricted v2, provider and offering tokens. Avoid overwriting a concurrent change after 412. Re-read and let the authorized user reconcile before retrying. Missing token returns 428. Weak, wildcard, list or conflicting headers return 400. Follow server cache controls and key local state by tenant, resource and representation. Provider aggregate changes can invalidate a previously read provider ETag.
6. Treat a completed receipt as persisted and authoritatively visible. A committed HTTP 503 `publication_pending` has the applicable entity identifiers, no new ETag and no public publication ID. Record the operation and sanitized correlation reference and check with MDC. Do not replay. If an HTTP 503 has `catalogue_publication_unavailable`, the precommit configuration guard blocked the change. Ambiguous transport errors still require reconciliation. The operator uses the durable original internal publication ID with `python backend/manage.py sync_service_discovery_catalogue --publication-id <original-existing-id>` and verifies the current revision, projection marker and discovery before closing. A prior semantic revision must never be treated as current.

## Lifecycle examples

Every file in `examples/lifecycle/` contains method, route, headers, request and representative status/body/response headers. Use synthetic data on an approved protected target only.

| Operation | Fixture | Successful receipt |
| --- | --- | --- |
| Register | `01_register.json` | 201, provider ETag |
| Provider PATCH | `02_patch_provider.json` | 200, provider ETag |
| Add offering | `03_add_offering.json` | 201, new offering ETag |
| Offering PATCH | `04_patch_offering.json` | 200, offering ETag |
| Offering DELETE | `05_delete_offering.json` | 200, no new ETag |
| Provider DELETE | `06_delete_provider.json` | 200, no new ETag |

Mutation error examples include prohibited declaration/removal, blocked administrator, protected evidence, publication disabled and pending recovery. The original 20D.1 schema remains the wire baseline. The new OpenAPI descriptions and example bodies apply the configuration-dependent restrictions and cross-field policies that general schemas cannot express against current data.

## Authentication and ownership

The Marketplace browser uses its own authenticated Marketplace session. The Marketplace server verifies identity and current tenant and permissions and derives the MDC actor ID from a stable, issuer-bound mapping. It strips incoming actor, tenant, role and MDC bearer headers before constructing an authorized server-side request. The MDC service bearer identifies the trusted caller. It neither proves the end user's identity nor checks provider or offering ownership. The Marketplace server enforces ownership of the provider, verifies the offering's actual parent and requires an authorized administrator for provider status and DELETE. MDC independently checks the restricted administrator allowlist. Service bearer custody must be exclusive to the approved intermediary and MDC. A protected Vercel test target may also require separately approved caller authentication at the hosting layer.

The Postman files use placeholders or empty runtime variables. Keep staging credentials in an approved local secret store and never export an environment with tokens. The write requests require matching `baseUrl` and `approvedWriteBaseUrl` values for the exact authorized immutable G1 staging hostname. Run mutating requests individually, refresh the target ETag after changes, and use only synthetic owner/admin identities issued for that window. Direct Postman calls serve contract verification only. The authorization matrix requires actual calls through the Marketplace server.

## Package verification

`SHA256SUMS.txt` inside the ZIP covers every file except itself. The adjacent published manifest covers the ZIP. The original 20D.1 archive and OpenAPI and their existing checksum file are included unchanged. The expanded 20D.1 package is a byte-for-byte extraction for offline use. The original read and lifecycle supplements retain their repository bytes. Historical introductions and relative links in immutable reference documents may describe their original context. This guide and the included restricted OpenAPI and examples provide the current integration entry point.
