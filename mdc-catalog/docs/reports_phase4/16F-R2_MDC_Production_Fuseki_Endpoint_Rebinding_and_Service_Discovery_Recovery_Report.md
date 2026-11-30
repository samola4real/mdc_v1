# Task 16F-R2 · Production Fuseki endpoint rebinding and service discovery recovery

**READY FOR ALIAS-PROMOTION REVIEW · 30 November 2026.** The unaliased Production candidate passed all 19 read-only checks. It runs the exact Task 15 backend and reaches the existing validation catalogue through the current Cloudflare Quick Tunnel. Both stable aliases still point to the retained Task 15 deployment. The candidate awaits independent review and explicit promotion approval.

[Protected candidate health](https://maasai-mdc-v1-89834mjzl-mdc19.vercel.app/api/health) · [Vercel deployment](https://vercel.com/mdc19/maasai-mdc-v1/dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k) · [Task 16F-R2 prompt](../prompts_phase4/16F-R2_MDC_Production_Fuseki_Endpoint_Rebinding_and_Service_Discovery_Recovery_Prompt.md)

## 1. Release artifact and deployment

| Check | Verified result |
| --- | --- |
| Repository and branch | `samola4real/mdc_v1`, `phase4/task16f-r2-production-endpoint-rebinding` |
| Starting references | R2 head `415e9a74230c60a397d32624ab5f788ccbc09f50`, recovery base `99462ffb92ec90848cf1e807ac95720af7c4c813`, GitHub main `931a9c7d619edbfabee3ebfc5157af203fdb945e` |
| Accepted source commit | `c6980293c5de9fd1e9d7449d664be8fa847d3a2e` |
| Accepted ZIP SHA-256 | `354f6af20dcbdd89a26a2e582e9e75343f6154aac26ddd58e76d3bd78572f210` |
| Uploaded source parity | All 201 source paths and file digests matched the accepted ZIP, with zero missing, changed or extra source files. |
| Project | `mdc19/maasai-mdc-v1`, `prj_DekMQdOYuuH0A5yNsCkFmOC4uD9j`. CLI 48.9.2 resolved the authenticated team and linked project. |
| Candidate | `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k`, Production target, Ready in `iad1`, Python 3.12 build completed |
| Domain and protection | Staged once with `--prod --skip-domain`. Candidate aliases were empty both before and after testing. Anonymous health returned Vercel 401. |

The deployment used the established Task 15 CLI runtime override mechanism. The CLI submitted the byte-verified package files so the uploaded path and digest inventory could be compared directly. The Stage A feature release remains outside this infrastructure recovery. [Task 15 release](15_MDC_Vercel_Production_Release_and_Marketplace_API_Access_Report.md) · [Sanitized deployment and source evidence](./assets/16f-r2-production-endpoint-rebinding/deployment.json)

## 2. Verified tunnel and local preflight

The active hostname is **hypothetical-devoted-letters-even.trycloudflare.com**. The older incident file describes a different connector. The newer running connector, PID 36628, exposed the supplied hostname in its own loopback metrics and forwarded to `127.0.0.1:3032`. An anonymous Graph Store HEAD increased its request counter by one and left the previous connector's counter unchanged. The binding was confirmed before an authenticated HEAD. Both connectors and all other existing services continued running.

This is a **temporary Cloudflare Quick Tunnel**. Its URL stops serving when the corresponding `cloudflared` process stops. A new Quick Tunnel process receives a different hostname.

| Check | Expected | Actual |
| --- | --- | --- |
| Validation Fuseki | Running original container, port 3031 and original persistent volume | `mdc-fuseki-validation`, container `0c0377423cb1`, volume `mdc_stage2_fuseki_validation_data` |
| Direct Fuseki 3031 | Form-encoded SPARQL POST returns 200, 837 triples and the current revision | 200, 837, revision matched |
| Restricted filter 3032 | Same graph and revision on loopback | 200, 837, revision matched |
| Supplied HTTPS endpoint | DNS resolves and form-encoded SPARQL POST returns the same graph and revision | Two IPv4 answers, 200, 837, revision matched |
| Graph Store, loopback and HTTPS | Anonymous HEAD 401 Basic, authenticated HEAD 200 | Both checks passed on the filter and live tunnel. Direct validation Fuseki also passed. |
| Restricted routes, loopback and HTTPS | Root, admin, both industrial datasets, update and named-graph requests denied | All six returned 404 on each path. |
| Validation PostgreSQL | Read-only access, three providers, five offerings, 94 events and zero unsettled | Matched, with current row fingerprints |
| Separate industrial dataset | 731 triples and the accepted checksum on port 3030 | Matched, with the industrial routes still blocked through the validation tunnel. |

[Preflight and connector evidence](./assets/16f-r2-production-endpoint-rebinding/preflight.json) · [Task 12 restricted access configuration](12_MDC_Stage2_Fuseki_Integration_Readiness_Report.md)

## 3. Redacted Task 15 runtime profile

The two Fuseki endpoint values are the only changes to the documented Task 15 effective profile. Both overrides target the same validation dataset and current HTTPS origin. The Production Django secret and allowed-hosts settings were inherited. The approved validation Neon binding and existing Graph Store credential were supplied privately to the CLI process. The configuration fingerprint below covers the submitted effective profile with credentials redacted. [Redacted profile comparison](./assets/16f-r2-production-endpoint-rebinding/deployment.json)

| Setting | Effective candidate value |
| --- | --- |
| Django | `config.settings_production`, `DEBUG=False`, existing Production server secret and host policy |
| PostgreSQL | Neon `mdc_validation`, approved existing binding |
| Publication and validation | Enabled |
| Lifecycle bearer and actor requirements | Disabled, preserving the accepted Task 15 Marketplace profile |
| Concurrency | Enabled |
| Demo endpoints | Disabled |
| Catalogue sync and automatic sync | Enabled, authoritative before-and-after catalogue checks |
| Query and sync timeouts | 10 seconds each |
| Query override | `https://hypothetical-devoted-letters-even.trycloudflare.com/mdc_validation/sparql` |
| Graph Store override | `https://hypothetical-devoted-letters-even.trycloudflare.com/mdc_validation/data?default` |
| Graph Store authentication | Existing validation-only credential, internal |
| Redacted configuration SHA-256 | `ce73da7bc78de0ad807f423bab634fd3061671048b546d27b2596d237e442ccf` |

## 4. Candidate API results

All requests in these tables targeted the unaliased candidate. The authenticated harness supplied existing Vercel staging access only. It sent no MDC bearer or actor headers. The times are client-observed response times. The evidence includes canonical request bodies, response summaries, application request IDs and Vercel response IDs. [Complete candidate matrix](./assets/16f-r2-production-endpoint-rebinding/candidate-matrix.json)

| Basic check | Expected | Actual | Time, ms | Vercel request ID |
| --- | --- | --- | ---: | --- |
| Anonymous health | Vercel 401 or protection redirect | 401, Vercel protection | 559 | `arn1::2fws2-1796029915383-90b113fecece` |
| Authorized health | 200, contract 1.0 | 200, contract 1.0 | 369 | `arn1::iad1::shgtr-1796029915853-ec40a0401168` |
| Catalogue filters | 200, exact six Task 15 options | 200, all six options | 555 | `arn1::iad1::br69f-1796029916177-2ad433768ea5` |
| Deprecated demo health | 404 | 404 | 159 | `arn1::iad1::5fdtv-1796029920817-b4f0c7fbcc14` |

The six certification choices were `ISO9001_2015`, `ISO14001_2015`, `ISO_TS_16949_partial`, `APQP`, `aerospace_traceability` and `full_traceability`.

### Exact reads

Each read expected HTTP 200, the requested identity and a strong ETag. The five offering reads also checked exact ownership against the frozen read-only PostgreSQL catalogue and confirmed that the offering was active.

| Requested identity | Actual identity | HTTP | ETag | Time, ms | Vercel request ID |
| --- | --- | ---: | --- | ---: | --- |
| `mdc_stage1b_accept_20261126_a` | `mdc_stage1b_accept_20261126_a` | 200 | Strong | 1471 | `arn1::iad1::bjxm7-1796029916734-51a3678bc1e0` |
| `precipart` | `precipart` | 200 | Strong | 462 | `arn1::iad1::7pzk4-1796029918209-762612fe307f` |
| `tasowheel` | `tasowheel` | 200 | Strong | 443 | `arn1::iad1::7zzpw-1796029918671-d686bae25a1d` |
| `mdc_stage1b_accept_20261126_a_metal` | `mdc_stage1b_accept_20261126_a_metal` | 200 | Strong | 441 | `arn1::iad1::642zh-1796029919115-4aac04161706` |
| `mdc_stage1b_accept_20261126_a_shaft` | `mdc_stage1b_accept_20261126_a_shaft` | 200 | Strong | 277 | `arn1::iad1::shgtr-1796029919557-850865221721` |
| `precipart_precision_gears` | `precipart_precision_gears` | 200 | Strong | 285 | `arn1::iad1::7pzk4-1796029919834-0f64a7f9025a` |
| `tasowheel_precision_gears` | `tasowheel_precision_gears` | 200 | Strong | 419 | `arn1::iad1::2fws2-1796029920120-c12701928602` |
| `tasowheel_precision_shafts` | `tasowheel_precision_shafts` | 200 | Strong | 275 | `arn1::iad1::ggfsj-1796029920540-c55fe3884690` |

### Strict discovery and validation

The expected identities come from the current frozen catalogue and the accepted Task 15 fixtures. The Module 1 and Module 4 evidence matched Precipart's range of 0.125–1.5 and Tasowheel's range of 0.3–10. The Plain shaft request used the accepted Task 15 `plain_shaft` fixture with an empty requirements map. All valid response summaries recorded contract 1.0, strict full matches where applicable, and no fallback warnings.

| Case | Expected | Actual | HTTP | Time, ms | Vercel request ID |
| --- | --- | --- | ---: | ---: | --- |
| Spur gear, exact module 1 | `precipart_precision_gears`, `tasowheel_precision_gears` | `precipart_precision_gears`, `tasowheel_precision_gears` | 200 | 2027 | `arn1::iad1::wq625-1796029921005-630a36e3184d` |
| Spur gear, exact module 4 | `tasowheel_precision_gears` | `tasowheel_precision_gears` | 200 | 1220 | `arn1::iad1::ks9c6-1796029923027-82dfa63eaa8b` |
| Spur gear, exact module 12 | Zero offerings | Zero offerings | 200 | 1468 | `arn1::iad1::vbx7c-1796029924264-3ef4c120d0a4` |
| Roller | `mdc_stage1b_accept_20261126_a_metal` | `mdc_stage1b_accept_20261126_a_metal` | 200 | 1226 | `arn1::iad1::qnjnc-1796029925731-15b67d23d84b` |
| Plain shaft, Task 15 fixture | `mdc_stage1b_accept_20261126_a_shaft`, `tasowheel_precision_shafts` | `mdc_stage1b_accept_20261126_a_shaft`, `tasowheel_precision_shafts` | 200 | 1415 | `arn1::iad1::br69f-1796029926970-574440df2a10` |
| Spur gear, generic Steel | Zero offerings | Zero offerings | 200 | 1263 | `arn1::iad1::shrpf-1796029928389-c1a6543bfeb2` |
| Invalid request with unsupported lenient policy | `invalid_service_discovery_request` | `invalid_service_discovery_request` | 400 | 158 | `arn1::iad1::l4blc-1796029929668-d827442b4e65` |

## 5. Authoritative runtime proof and data integrity

The independent PostgreSQL watermark contained 94 events and latest event timestamp `2026-11-27T08:33:27.824480Z`. The derived revision `7c79b16dba232163baa27d0c6553c298572f9475aa4c508ad6d4ded80e4348d4` matched the single revision on direct Fuseki, the loopback filter and the public tunnel.

The byte-verified Task 15 source enters the authoritative branch when automatic sync is enabled. It requires catalogue sync to be enabled, validates the query and default Graph Store pairing, and compares the PostgreSQL watermark with the Fuseki revision before and after the search. The guard fails closed on catalogue mismatch. Each of the six successful searches made **four requests** through the verified connector during the corresponding candidate request. The invalid request made zero. The searches returned the exact live catalogue results, including the synchronized Roller. This evidence and the immutable runtime code establish use of the authoritative path.

The private Vercel access logs for this deployment independently recorded six search responses with HTTP 200 and the expected validation HTTP 400 between 11:12:02 and 11:12:09 EET. The candidate logs had no connection, authentication, timeout or server errors. The logs record HTTP outcomes. The exact revision is supported by the source guard, correlated tunnel traffic and the independent database and graph readings. [Task 15 runtime source](https://github.com/samola4real/mdc_v1/blob/c6980293c5de9fd1e9d7449d664be8fa847d3a2e/mdc-catalog/backend/apps/search/service_discovery_runtime_search.py) · [Sanitized Vercel correlation](./assets/16f-r2-production-endpoint-rebinding/runtime-evidence.json)

| Fingerprint or count | Before | After |
| --- | --- | --- |
| Active providers / offerings | 3 / 5 | 3 / 5 |
| Provider rows | `27b07262ea1a823d43da74e4deba8bb1` | Same |
| Offering rows | `fbe3a039edadd812de8c5e68316302e9` | Same |
| Certification rows | `80358acf0bd562bfe1e3356b9cea38b7` | Same |
| Outbox rows and event counts | `7b8e872ab493658edb7dd25ea169ca13`, 94 total, 0 unsettled | Same |
| Validation default graph | 837 triples, `a39c86566c1eedc4791406bca36f8958fb1b4a844ced0a406a8cf66f8ec15682` | Same |
| Separate industrial graph | 731 triples, `513a1f00d138dec9edaa7de0d740397fdce0d8f1c1b939d2752007601c65e2d5` | Same |

[Before-and-after integrity evidence](./assets/16f-r2-production-endpoint-rebinding/integrity.json)

## 6. Stable aliases and independent review

| Stable alias | Before staging | After candidate checks |
| --- | --- | --- |
| `maasai-mdc-v1.vercel.app` | `dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF`, Ready | Same deployment, Ready |
| `maasai-mdc-v1-mdc19.vercel.app` | `dpl_AdG2ZD9Lhic25LQ4E6rf7YJLgsPF`, Ready | Same deployment, Ready |

All required candidate gates passed. The retained deployment is the rollback point. No Preview was accessed, no stable alias was moved, no project-wide variable or protection setting changed, and no business record or RDF graph was written. The application, frontend, permanent checkout, stash and `main` were preserved.

The operator can review candidate `dpl_FwFwNV7kGCSmoUsHjx9AyM37q94k` at its protected generated URL. Promotion requires separate explicit approval.
