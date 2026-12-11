# G4.2-R7B published catalogue read correction

**R7B is active and operational verification passed. Independent Postman acceptance is pending.**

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

## Operational activation and acceptance

The owner confirmed successful protected browser verification, independent download and decryption of the fresh OneDrive backup, and accepted the unresolved credential risk for this exact deployment and build. The separate browser JSON was referenced by the owner and was absent from the local evidence available for this report. The cutover independently exercised the six key published GETs on the operational alias with writes blocked. The risk decision applies only to `dpl_AR9C9vNv2NQe23DR77F6XmRhC3Sj` and `bld_q79dyclio`. The available credential metadata still does not establish effective credential exclusion.

At 15:22:44 UTC on 11 December 2026 the primary alias moved to the existing READY R7B artifact without a rebuild. The first frozen read check failed immediately after the switch. The emergency write block remained active, and no lifecycle mutation had started. A read-only retry returned HTTP 200 for all six Tasowheel and Demo Provider catalogue reads. The supervisor verified the unchanged backup fingerprints and repeated the six reads under the block before opening writes in the same cutover window. The cause of the initial transient response was not established.

| Acceptance check | Actual result |
| --- | --- |
| Stable public API and protected secondary | Primary served R7B and the secondary still served protected G4.1 `dpl_DGxnreXZ4oahBABmw7sDdMXTbPdn`. |
| Anonymous core APIs | 68 HTTP checks passed across all 13 operations without API credentials or Vercel bypass headers. |
| Published catalogue GETs | Provider detail and offering list returned 200 for all six active providers. Individual detail returned 200 for all nine active offerings. These include Tasowheel, Demo Provider and the pre-existing dynamic pilot provider. |
| Retained data protection | A provider PATCH and DELETE were denied with 403, and an individual retained offering PATCH and DELETE were denied with 404. Operational probes supplied an unrelated strong ETag to guard against accidental changes. Current retained ETags were covered by the accepted isolated tests. |
| Dynamic lifecycle and cleanup | Two generated fictional providers completed registration, reads, changes, offering addition and deletion, and provider deletion. One generated ID was registered and deleted again. No generated provider or offering remained. |
| Discovery and synchronization | Discovery reflected each successful publication and deletion immediately. PostgreSQL and Fuseki converged on revision `e94e0db9b7073341b37c92e2cd65239b7103a131271a90770de6549fd3000265` with a singleton 2.0 projection marker, 1,392 triples, zero unsettled events and zero active leases. |
| Protected records and evidence | Counts remained six providers, nine offerings and eleven certifications. Data and unrelated publication fingerprints matched, including the existing dynamic pilot provider. The graph matched apart from the revision marker. Fourteen acceptance publications and twenty settled outbox events were retained as audit evidence. |

Closeout finished at 15:26:42 UTC. The emergency write block is on standby and both generated deployment hostnames retain their separate write holds. The public pilot stays available until owner-directed closeout, with no expiry, IP restrictions or geography rules. The standalone frontend and Keycloak integration were preserved, and localhost:3000 returned HTTP 200. The existing No Auth Postman collection and stable-URL environment remain compatible. For published catalogue reads, select `X-MDC-Contract-Version: 2.0` and send only the relevant GETs against retained IDs. Run the lifecycle workflow against a unique fictional ID. G5 consolidation awaits independent Postman acceptance.
