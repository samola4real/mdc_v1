# G4.1-R1 — Temporary Marketplace API v2 gear-quality scope

This note supplements the approved [Task 20D.1 Marketplace package](../20D1/README.md). API contract version remains `2.0`. The original developer package, schemas, OpenAPI and unrestricted examples are unchanged.

When `MDC_API_V2_RESTRICT_GEAR_QUALITY=True`, v2 filters use `registry_version: "2.0-gear-quality-restricted"`. Treat the registry version as an opaque catalogue-form revision. Refresh metadata from the backend when it changes. Build forms from the returned field definitions and family/type profiles. The required `gear_quality_standards` property is an empty array, and gear quality is absent from field definitions and profile references. The artifact stays read-only even if publication is accidentally configured on. Existing clients using the 20D.1 schema can read responses, while clients with cached full forms must reconcile them to the new registry.

- Requests with a gear-quality requirement receive HTTP 400 `invalid_service_discovery_request`. Give the user a chance to revise the request. Do not retry by dropping the criterion or mixing versions.
- Trusted provider validation receives HTTP 400 `valid:false` when an offering declares gear quality. Validation reserves no identity and writes no data. Keep credentials server-side.
- Results, offering listings and details omit gear-quality declarations. The field's absence reflects the deployment scope. It does not assert no manufacturing capability. Other supported capabilities and strict eligibility remain available. Treat ETags as opaque and distinct across versions and representations.
- Existing v1 traffic follows its existing contract. The global publication switch stays off for the restricted deployment in both versions.

| Example | Meaning |
| --- | --- |
| [Filters fragment](examples/filters_scope_fragment.json) | Restricted scope identifier and gear profile. Unrelated filters are omitted from this example only. |
| [Search error](examples/search_400.json) | The existing approved spur gear request includes a restricted criterion. |
| [Validation error](examples/validation_400.json) | The approved spur provider fixture includes a restricted declaration. |
| [Option B response](examples/spur_gear_response.json) | Result for a spur request without a quality criterion, with all other fixture criteria and declared capabilities preserved. |

After qualified engineering approval confirms applicable editions, class domains and evidence, separately approve changing the deployment-scoped restriction to `False` on a new protected artifact. Keep publication off for G4.1. Reverify full filters, exact Option B examples, validation, version-specific ETags and approved same-system comparisons before alias approval. The restricted profile adds no cross-system or cross-edition conversions.
