# G4.2-R7B published catalogue read correction

**Verified in isolation. Operational release awaits approval for a new protected artifact.**

Source commit `2bf88cfa0e251ba893dd49e5bfaed489f13e2d4a` on `phase4/g42-r7-dynamic-pilot`.

## Live reproduction and correction

On 11 December 2026 the public R7A health route returned HTTP 200 without tokens. Provider detail, offering list and individual offering detail all returned 404 for both `tasowheel` and `demo_provider`, including `tasowheel_precision_gears` and `demo_provider_gears`. The requests selected v2 via `X-MDC-Contract-Version: 2.0`.

Each GET applied the disposable-provider scope used by mutation authorization. The v2 pilot now selects active providers and active offerings, checks the offering's actual parent for individual reads and returns an empty list for an active provider with no active offerings. It reuses the v2 projection and gear-quality suppression. Custom fields are limited to documented public business and manufacturing fields for anonymous v2 access. Draft, suspended and archived providers, inactive offerings, private metadata and unsupported legacy custom fields are excluded. The response schema, strong ETags, version negotiation and cache controls are retained. The change is confined to the v2 pilot. Trusted reads outside the pilot and v1 authorization and representations retain their existing behavior.

The dynamic marker and in-transaction mutation authorization were unchanged. Retained provider PATCH, DELETE and offering creation returned 403. Retained individual offering PATCH and DELETE returned 404, including when the caller supplied its current strong ETag. Identifier validation, uniqueness, publication and recovery use the existing paths.

## Verification

| Check | Result |
| --- | --- |
| Tasowheel synthetic fixture | Provider detail, list and exact offering returned 200 |
| Demo Provider synthetic fixture | Provider detail, list and exact offering returned 200 |
| Two dynamically registered fictional providers | All three GETs returned 200 for each with no configured provider IDs |
| Real isolated HTTP regression | 73 checks across all 13 operations against dedicated PostgreSQL and Fuseki on a Docker internal network |
| Lifecycle, synchronization and cleanup | 12 settled publications, 16 successful synchronization events, 12 verified revisions, zero remaining disposable providers and unchanged retained fingerprints |
| Full Django suite | 699 tests, 629 passed and 70 skipped |

The full suite ran with `python manage.py test tests --settings=config.settings_local --noinput` using Django's isolated test database, with both Fuseki query environment variables pointing to unavailable loopback. The first run omitted the legacy `FUSEKI_QUERY_ENDPOINT` override and three historical integration assertions compared against the local catalogue's newer offering IDs. The corrected test environment skipped those historical probes. The dedicated real-target run separately verified authoritative synchronization and discovery. Its final PostgreSQL and Fuseki revision was `d6b03f6998b48548d1e072d830207db2a367a4c5e90932d0a501b7ee756d15f9`. The task-owned containers, network and volumes were removed.

## Hosted release gate

The primary remains on R7A `dpl_4RT1djz9hwGb8FuXC2xNVKkbyQzw` and the protected secondary remains on `dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn`. The global emergency write block is on standby and the R7A protected-host write hold remains active. Live requests in this task were read-only.

A local Container package was prepared from the exact source above using Python 3.12.14 and the same 49 approved distributions. Its manifest SHA-256 is `081d59bd4c6da01cd654fe0dfebd30b0f9f078116fc967f394631759e9dbc31d`. The package has not been uploaded. A new protected, unaliased staging upload needs authorization to use the operational writer bindings, followed by new artifact-specific credential verification or explicit risk acceptance if a residual remains. The previous risk acceptance applies only to the R7A deployment and build. After hosted verification, promote only the primary alias and repeat the three token-free published reads and disposable lifecycle checks there. The GitHub task branch is independent of main. G5 consolidation has not started.
