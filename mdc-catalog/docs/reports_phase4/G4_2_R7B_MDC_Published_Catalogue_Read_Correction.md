# G4.2-R7B published catalogue read correction

**Protected candidate READY. Operational cutover awaits artifact-specific security acceptance and recovery and staging sign-off.**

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

A local Container package was prepared from the exact source above using Python 3.12.14 and the same 49 approved distributions. Its manifest SHA-256 is `081d59bd4c6da01cd654fe0dfebd30b0f9f078116fc967f394631759e9dbc31d`. The owner subsequently authorized one protected, unaliased upload using the existing writer bindings. See the staging checkpoint below. The previous risk acceptance applies only to the R7A deployment and build. After hosted verification, promote only the primary alias and repeat the three token-free published reads and disposable lifecycle checks there. The GitHub task branch is independent of main. G5 consolidation has not started.

## Protected staging checkpoint

The owner authorized one protected upload of the exact R7B commit. Vercel deployment `dpl_AR9C9vNv2NQe23DR77F6XmRhC3Sj` and build `bld_q79dyclio` are READY on `mdc19/maasai-mdc-v1`. The unaliased endpoint is [R7B health](https://maasai-mdc-v1-2vo3c6r6d-mdc19.vercel.app/api/health). The project preset was restored to Python. The hosted artifact used Container, and both build and runtime attestations independently confirmed Python 3.12.14, the 49 distributions, executable SHA-256 `0e6475dfda68a9b2d93501449fc47593ca169010e8f4881577b97463fd0c1263` and dependency tree SHA-256 `d6bbe67f83cd123c660218c9c8ea40f57fbf8dd9c0a5d56859ecae81de60e81e`.

| Hosted boundary | Actual result |
| --- | --- |
| New candidate anonymous health | 401 from Vercel Authentication |
| Primary health from an anonymous request | 200 on existing R7A |
| Protected secondary anonymous health | 401 under unchanged access policy |
| Candidate-specific write hold | Active and verified from firewall configuration |

A fresh read-only comparison confirmed revision `0a96db5aa4ee31f8050a844c50279e1d1f8edd831d1c82197cc640fa51dcfe8e` in PostgreSQL and Fuseki, a singleton 2.0 projection marker, 1,392 triples, zero unsettled events and zero active synchronization leases. The five retained providers and their offerings and certifications matched the prior backup. One existing dynamic pilot provider accounted for the new active catalogue data and was preserved. The fresh encrypted archive `MDC-G42R7B-recovery-20261211T150147Z.tar.gz.age` matched an isolated database restore and authenticated OneDrive read-back. Its SHA-256 is `2f1bdb105c5aaab36b4ce38747ea87ac1ec4c387bae637f202cca694d630d18e`. Independent recovery of this exact archive remains to be confirmed by the owner.

### Credential assessment

Project OIDC and automatic system-environment exposure are disabled. The project has zero automation bypass grants. The approved operational writer settings were deployment-scoped, with non-operational build overrides. The verified Dockerfile has no secret mounts or build arguments. Supported authenticated metadata enumerates `VERCEL_OIDC_TOKEN`, `VERCEL_ENCRYPTED_ENV_CONTENT`, `VERCEL_ENCRYPTED_ENV_FILENAME`, `VERCEL_ENV_ENC_KEY` and `VERCEL_UNIVERSAL_ENCRYPTED_ENV_FILE_SUPPORT` in deployment build metadata. These names are absent from returned runtime environment inventory. The exact build record provides no effective credential inventory. Only metadata names were inspected. [Vercel system environment variables](https://vercel.com/docs/environment-variables/system-environment-variables) ? [Vercel OIDC documentation](https://vercel.com/docs/oidc)

The available evidence cannot establish whether a usable token was issued, whether managed build processes or Docker could access it or encrypted runtime secret material, whether a platform token header could reach the runtime, or whether external trust would accept a token. The matching package fingerprints establish dependency fidelity. No technical credential-exclusion claim follows from them. The previous R7A risk acceptance is artifact-specific.

Before promotion, obtain named protected-host results, confirmation of independent recovery of the new archive, and either deployment-specific Vercel attestation or explicit owner acceptance for `dpl_AR9C9vNv2NQe23DR77F6XmRhC3Sj` and `bld_q79dyclio`. No aliases moved and no operational mutations were attempted in this staging phase. The operational token-free checks await cutover. G5 remains pending R7B operational acceptance.
