# Marketplace OpenAPI documentation revision 20D1

Use [03_OpenAPI_v2.0.1.yaml](03_OpenAPI_v2.0.1.yaml) for future documentation of the existing Marketplace API. It supersedes [03_OpenAPI_v2.0.yaml](../../03_OpenAPI_v2.0.yaml) for that purpose. The original remains in place as the immutable approved source. The Marketplace API contract remains **2.0**, and the OpenAPI `info.version` is unchanged.

| Operation | Recorded responses |
| --- | --- |
| `POST /api/provider-publication/validation` | `200` for a valid payload and `400` for invalid input or applicable request validation failure. Validation is read-only, reserves no identity and does not guarantee identity availability. |
| `POST /api/provider-publication` | Existing `201`, `400`, `409` and `503`. Duplicate provider identity returns `409` with `provider_already_exists`. |

No backend implementation changes were required. This documentation revision authorizes no deployment or activation of API v2 in production.

The [successor Marketplace package](MDC_v2_Marketplace_Developer_Package_20D1.zip) keeps all 78 approved entry names. Its `03_OpenAPI_v2.0.yaml` entry contains the exact bytes of the versioned successor above. The other 77 entry payloads are unchanged. See the [revision manifest](CONTRACT_REVISION_MANIFEST.md) and [checksums](SHA256SUMS.txt).
