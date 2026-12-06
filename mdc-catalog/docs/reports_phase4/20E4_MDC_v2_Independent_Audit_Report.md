# Task 20E.4 — Independent acceptance audit of Task 20E.3

**Verdict — AUDIT_FINDS_MATERIAL_DISCREPANCY. Production release remains BLOCKED.** The 14 numbered implementation gates were reproduced in their specified scope. The audit also reproduced a materially broader failure in the reported database-snapshot guarantee. Provider, offering and certification reads use separate PostgreSQL snapshots. A privileged import committed between those reads without changing the outbox watermark. Real Fuseki then served a mixed catalogue as current. This behavior predates Task 20E.3 and limits what the new graph certificate establishes.

Audit date 7 December 2026, Europe/Helsinki. Evidence labels distinguish **INDEPENDENTLY VERIFIED**, **SOURCE-CONFIRMED**, **REPORT-DERIVED**, **UNKNOWN**, and **CONTRADICTED**.

## Git provenance and scope

**INDEPENDENTLY VERIFIED.** The remote Task 20E.3 branch was at `29e9894ef6c3ba44ec92d1f4679bed834c638cbf` and the audit prompt was its direct child. Main was `79a432aac1585111c0bc8f344014914b480621fa`. The accepted Task 20D, 20D.1, 20E, 20E.1, and 20E.2 refs matched the original published heads. The audit runtime tree differs from the exact Task 20E.3 baseline only by the approved audit prompt.

| Verified commit | Exact parent | Tree |
| --- | --- | --- |
| 20E.2 audit `51209606422d5b2a8c25a8f5dcdfa075adccd88f` | `9a2af772c167d19d64cb65a0847c3a63ff690908` | `7d229044004692bb8f2b30c4e57b5f1e789c5572` |
| 20E.3 prompt `4f6b78605ae9ebf6986b3842e504f40526e76682` | `51209606422d5b2a8c25a8f5dcdfa075adccd88f` | `ea87913b138f09a0765428cc97f4a388c29f480b` |
| 20E.3 implementation `f0fb73c7bfcb629c2b422a5078d526403084edb6` | `4f6b78605ae9ebf6986b3842e504f40526e76682` | `e9aabad844e9f6a5b2a71ade6a34b1821e5d5a80` |
| Audit baseline and 20E.3 report `29e9894ef6c3ba44ec92d1f4679bed834c638cbf` | `f0fb73c7bfcb629c2b422a5078d526403084edb6` | `a9bbe08cd3f48380f5c388766bda580c8f3d3216` |
| 20E.4 audit prompt `dc69d9258a5bad7eb397fc041751f2154a29f6db` | `29e9894ef6c3ba44ec92d1f4679bed834c638cbf` | `f41829b29cf06ba037115f0e5bed5344276a82fc` |

The previous prompt commit added only its prompt. The implementation changed exactly `catalogue_sync_service.py`, `service_discovery_db_repository.py`, `test_catalogue_sync_service.py`, `test_task20e1_release_blockers.py`, and `test_task20e3_semantic_projection.py`. The next commit added only the Task 20E.3 report. The aggregate Task 20E.3 change contains those seven paths. The implementation diff contains the expected narrow test updates for the graph metadata and former defect reproducers. The checked-in contracts, examples, schemas, vocabulary, migration histories, matching code, deployment configuration, dependencies, frontend, and prior reports were unchanged. The only paths added by the audit branch are the approved Task 20E.4 prompt and this audit report. [Task 20E.3 prompt](../prompts_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Prompt.md) · [Task 20E.3 report](20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Report.md) · [Approved audit prompt](../prompts_phase4/20E4_MDC_v2_Independent_Audit_Prompt.md)

The Task 20E.3 terminal push record shows an ordinary branch-only fast-forward and a read-only before/after fingerprint comparison. Current remote reads independently confirm the resulting refs and this audit preserved the permanent checkout's original eight modified/untracked paths, sampled ignored configuration, lockfile, dependency directory and two stashes. The audit used a separate linked worktree. Read-only Vercel alias metadata showed both stable backend aliases still bound to accepted Stage B deployment `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh`. Authenticated GitHub inspection showed zero deployment webhooks, workflows, applicable branch rules and active local hooks. Vercel inventory showed no repository-linked projects under `mdc19`. Historic claims about the absence of production or shared writes are **REPORT-DERIVED**. No production or shared database, graph or runtime secret was inspected to re-prove those claims.

## Projection and authoritative discovery

### Canonical records and graph contents

**INDEPENDENTLY VERIFIED.** `_canonical_record()` keeps the public feature flag as its default when `include_v2_projection` is omitted. The collection reader forwards the explicit argument, and the single-provider reader still uses the default. The sync builder is the sole application caller requesting the internal full projection, with no route or payload exposure. The independent probe tested defaults with the setting absent, false, and true and the explicit true/false control for two providers and three offerings. Two declared modes and industry lists appeared only on their own subjects. The third offering retained omission. [DB reader](../../backend/apps/providers/service_discovery_db_repository.py#L189-L244) · [Sync caller](../../backend/apps/providers/catalogue_sync_service.py#L309-L330) · [Contract projection](../contracts_v2/Marketplace/02_API_Specification_v2.0.md#L51-L57)

**SOURCE-CONFIRMED and runtime verified for the exercised shapes.** The accepted allowlist accepts nonblank representable production mode text and industries lists of nonblank representable text. Only these two keys go to Option B. Omitted values, blank strings, invalid entries and other custom metadata cannot introduce RDF propositions. The pre-existing allowlist and schema permit a declared empty industries list, which represents an explicit empty list rather than an undeclared field. It is serialized as `[]` and is eligible for the existing read projection. An audit instruction to omit empty optional values must be read with this accepted distinction. The remediation preserved that contract behavior. [Allowlist](../../backend/apps/providers/service_discovery_publication.py#L157-L167) · [Schema](../contracts_v2/Marketplace/schemas/contract.schema.json) · [RDF business predicates](../../backend/apps/ontology/service_discovery_rdf_generator.py#L303-L330)

The sync validator compares exact subject/term sets for both predicates with the expected values derived from the loaded records, using the same offering URI mapping and JSON serialization. This catches missing, wrong or extra values, including cross-assignment, language tags and unexpected datatypes. A real fault-injection case suppressed a declared RDF triple and proved that it failed before the marker writer or Graph Store PUT, with a retained retryable outbox. The builder starts a fresh RDF graph and its provider, offering and evidence functions do not emit catalogue state triples. The state writer adds one revision and sets one projection term after validation. For the canonical call graph this yields one revision and one projection marker. A future graph producer injecting a revision triple would leave both revision terms under `graph.add`. The v2 verifier checks multiplicity and would refuse it. [Offering identity](../../backend/apps/ontology/service_discovery_rdf_mappings.py#L163-L181) · [Graph generator](../../backend/apps/ontology/service_discovery_rdf_generator.py#L332-L361) · [Completeness and marker writer](../../backend/apps/providers/catalogue_sync_service.py#L309-L364) · [Fault injection](../../backend/tests/test_task20e3_semantic_projection.py#L272-L303)

**INDEPENDENTLY VERIFIED.** The disabled-v2 rebuild kept both approved business values, the teeth capability and one exact `2.0` marker at revision `60ca21a191ee7b39021b90f71fa3f16a6f809eb04b09f9e668018e844e5c09ff`. By comparing the whole v1 body before and after the rebuild and performing complete Option B discovery after locally enabling v2 on that same graph, the test showed that API availability and graph contents are separate. [Off-state rebuild test](../../backend/tests/test_task20e1_release_blockers.py#L319-L355)

### Real marker validation

**INDEPENDENTLY VERIFIED.** The source and published query agree after expanding their prefixes. The v2 query matches one exact projection term using `sameTerm`. A `FILTER NOT EXISTS` block checks for every distinct projection term on the same state subject. A bound boolean checks the revision term's datatype without filtering out a malformed row that contributes to cardinality. The result is limited to two rows and the client requires exactly one row with a string revision. The PostgreSQL watermark-derived hash must match and remain unchanged across the lookup. The authoritative discovery path checks the revision before and after Fuseki retrieval and sends HTTP 503 with `service_discovery_search_unavailable` on failure. V1 uses the existing revision-only path. [Exact query and comparison](../../backend/apps/providers/catalogue_sync_service.py#L366-L434) · [Discovery guard](../../backend/apps/search/service_discovery_runtime_search.py#L60-L115) · [Real SPARQL transport](../../backend/apps/search/service_discovery_fuseki_service.py#L94-L167)

| Graph state or private runtime condition | Required v2 | Observed |
| --- | ---: | --- |
| One current xsd:string revision, one exact simple or xsd:string `2.0` | 200 | 200, approved complete body |
| Current revision, missing projection | 503 | 503 |
| Current revision, only `1.0` | 503 | 503 |
| Current revision, `1.0` and `2.0` | 503 | 503, former expected-failure test passed normally |
| Current revision, `2.0` and a distinct IRI | 503 | 503 |
| Current revision, numeric `2.0` or language-tagged `2.0` | 503 | 503 in both cases |
| A valid projection plus a language-tagged term | 503 | 503 |
| Multiple or missing revision terms | 503 | 503 in both cases |
| Wrong revision datatype or language-tagged revision carrying the right hash text | 503 | 503 in both cases |
| Stale revision with valid marker | 503 | 503 |
| Identical triple repeated in Turtle | 200 | 200, one RDF term |
| Unavailable private query endpoint | 503 | 503, no fallback |

The accepted/duplicate case used revision `b26e5cfeadfea99cdff78d095977d53d6abddb38ef93676e51813a8e6479f547`. Checked-in tests compared the unchanged v1 body for missing and conflicting projections, and an independent scratch probe confirmed exact v1 response equality for a wrong projection with a current revision. On these three graphs v1 remained available. The unavailable query probe contacted only a deliberately unbound port on the audit Fuseki container. [Marker matrix](../../backend/tests/test_task20e3_semantic_projection.py#L192-L241) · [Normal conflict regression](../../backend/tests/test_task20e1_release_blockers.py#L372-L380)

## Snapshot and finalization boundaries

### Material discrepancy — a mixed catalogue can pass authoritative checks

**CONTRADICTED**, when read as a database-wide guarantee. Task 20E.3 describes business and technical evidence coming from “the same DB snapshot.” Both groups belong to the same fetched offering row, and exact-set validation compares RDF with the same in-memory records given to the generator. The complete catalogue is hydrated with separate provider, offering and certification SELECTs under autocommit. The connection is at PostgreSQL `read committed`. There is no enclosing repeatable-read transaction for those statements. An outbox watermark checked before and after loading, PUT and visibility detects tracked lifecycle changes during those windows. The privileged importer overwrites canonical providers, offerings and certifications in a transaction without any publication or outbox events, so the revision algorithm has no change to detect. [Implementation report claim](20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Report.md#L32) · [Canonical import and prefetch](../../backend/apps/providers/service_discovery_db_repository.py#L117-L198) · [Import command](../../backend/apps/providers/management/commands/import_service_discovery_providers.py#L15-L36) · [Watermark windows](../../backend/apps/providers/catalogue_sync_service.py#L437-L488)

**INDEPENDENTLY VERIFIED** on fresh PostgreSQL and real Fuseki. The probe paused the offering SELECT after the provider SELECT and committed an import on a second PostgreSQL session. Instrumentation recorded `autocommit=True` and `in_atomic_block=False` for the provider, offering and certification reads. The import changed one provider name, one offering name and the offering's maximum teeth to 175. The one publication and two outbox events stayed unchanged. Fuseki exposed one valid marker and the same revision `88af804a898a93a2f5068c8993e910749b953adf08b0e74e57658a9f8014dc15`. Authoritative v2 discovery returned HTTP 200 with the old provider name, new offering name, and newly imported teeth range, while a fresh PostgreSQL read returned the new provider name.

The affected capability and returned offering were synthetic. The outcome shows a valid marker and a matching outbox hash can certify content from different committed database states, including old provider attributes alongside new offering evidence. Comparison against the assembled records still works as designed. The underlying autocommit and privileged import paths predate Task 20E.3. The audit retains PASS for A1/A2's explicit projection-of-loaded-records checks and rejects a stronger coherent-source or current-catalogue guarantee on that evidence. Severity is **high for release** if privileged catalogue edits can run while authoritative discovery is enabled.

### Existing gap between final watermark check and receipt

**INDEPENDENTLY VERIFIED.** The probe inserted an ordinary canonical PATCH after the first real publication's final post-query watermark check and before settling it. The original publication `9d982d79-3cac-423b-9c3f-b9b6c5555c62` completed with HTTP 201. The later publication `1bf44dce-ce6e-4c17-8e52-243959c1c608` committed and returned HTTP 503 pending because the earlier sync still held the lease. Authoritative discovery returned 503 until the later UUID was recovered at revision `ef36e2bec2b6cdf3830d535a2cb58ff90a9a27029c54669e4c0e36dcddc985e9`.

The final watermark check is an observation during publication. It shares no lock or transaction with subsequent canonical lifecycle writes. The global lease serializes graph replacements. It does not serialize canonical mutations. A later write after the last check makes the old revision unavailable through discovery, even if the earlier publication has just completed. This is a pre-existing window between validated publication and receipt, rather than a Task 20E.3 regression in marker enforcement. Existing concurrency tests cover changes during PUT, active sync lease and before/after discovery validation. The new isolated probe targeted the later interval specifically. [Publish and last check](../../backend/apps/providers/catalogue_sync_service.py#L455-L488) · [Settlement transaction](../../backend/apps/providers/catalogue_sync_service.py#L619-L649) · [Receipt check](../../backend/apps/api/lifecycle_v2_response.py#L76-L112) · [Existing sync concurrency tests](../../backend/tests/test_catalogue_sync_concurrency.py#L61-L166)

## Publication integrity and six recovery paths

**INDEPENDENTLY VERIFIED.** The transaction takes the persisted publication version and status from the locked audit row and captures the eligible event IDs from locked rows. V2 inside an outer transaction fails before events are claimed or a PUT occurs. A v2 retry with `verify_visibility=False` still validates the configured pair and queries marker and revision after the actual PUT. The supplemental override probe passed an alternative Graph Store URL and observed `sync_configuration_error` before a PUT. The original event IDs subsequently recovered with the configured target. V1 retained the established revision-only policy. [Authoritative pair and PUT](../../backend/apps/providers/catalogue_sync_service.py#L198-L304) · [Locked claim](../../backend/apps/providers/catalogue_sync_service.py#L512-L558) · [V2 sync and no-op](../../backend/apps/providers/catalogue_sync_service.py#L693-L750) · [Publication test](../../backend/tests/test_task20e3_semantic_projection.py#L304-L357)

The real omission fault retained original UUID `c66c8ece-fa54-4b20-b1f7-347bca796dd3`, returned 503 and performed no marker certification or PUT. The post-PUT marker-fault test used UUID `5c7bf593-9f68-4847-afd3-13f9fdf39488` and revision `6ad736961d864bfcd6884302753d201794a1e27499d2fad63dd9323804d5ed80`. Missing and conflicting markers with a current revision failed even with the optional flag false. Later recovery with public v2 off succeeded, and the repeated call was a no-op. The settled-publication test used UUID `b98eefcf-3b4b-4e82-8f23-b1a134388297` and revision `f39f581c042476987cd4dd8065254596eb017a59716b8336c35eb4e62bcd8f59` to verify the existing 503 receipt and unchanged canonical/audit state.

Settled v2 no-op verification refused corrupted state, kept canonical rows and already settled publication and outbox history identical, and issued no PUT. The verified historical status and `completed_at` survived visibility failure. The lease was released after the tested success and failure paths. A synthetic inconsistent publication with zero eligible events and status `persisted` returned an internal no-op, while `write_receipt()` correctly returned 503 and left that status unchanged. [Settled retry test](../../backend/tests/test_task20e3_semantic_projection.py#L359-L397) · [Existing recovery command](../../backend/apps/providers/management/commands/sync_service_discovery_catalogue.py) · [Lease acquisition/release](../../backend/apps/providers/catalogue_sync_service.py#L227-L261)

For each of the following six operations, exactly one canonical mutation committed, retained `contract_version=2.0` and `persisted_at`, and returned approved HTTP 503 `publication_pending` after real Graph Store authentication failure. Authoritative discovery refused the old graph. The original UUID selected the same outbox events, which reached `succeeded` after one failed attempt. Repeating recovery returned zero events and did not replay the canonical mutation. Test assertions compared the complete Option B body after each operation, the independent PostgreSQL/Fuseki revision pair, one valid marker, the unchanged control provider and RDF, and deletion redaction and audit retention. [Unchanged six-operation test](../../backend/tests/test_task20e1_release_blockers.py#L214-L317) · [Canonical write and delete audit](../../backend/apps/providers/provider_lifecycle_write_service.py#L118-L242)

| Operation | Original audit-run publication UUID | Prior revision | Recovered visible revision | Option B results |
| --- | --- | --- | --- | ---: |
| `POST /api/provider-publication` | `6dab81cc-1662-4136-b247-9b571340267b` | `a606405870e5b87462342925f52a4b739befbe56e84cf17bd7fcc906a7de74d1` | `c6452cf3553aa98fa0bb349001a732056951696a37ff7197846120983308e7f0` | 1 |
| `PATCH /api/providers/task20e1_spur_gear` | `7b6d0c6f-dbb2-43a2-b81c-272f8fd29705` | `c6452cf3553aa98fa0bb349001a732056951696a37ff7197846120983308e7f0` | `bd7a3ef9eca2d4c9f919c3e1d164fcc722019bf98783cb16d9aef35ecbeb65dd` | 1 |
| `POST /api/providers/task20e1_spur_gear/offerings` | `6b30cd8b-c1ed-4a69-904b-b1c2085727a7` | `bd7a3ef9eca2d4c9f919c3e1d164fcc722019bf98783cb16d9aef35ecbeb65dd` | `9ceb777e54e046e2c65bc36910a374ae5d20e074af43e4e372138f958d488872` | 2 |
| `PATCH /api/offerings/task20e1_spur_gear_manufacturing` | `0161ea2a-57da-4dfd-a528-e3f07cea0346` | `9ceb777e54e046e2c65bc36910a374ae5d20e074af43e4e372138f958d488872` | `26c32836f52fd59b807a9f304f7cde6e88f6813f0d3b071199ab9a4af197e001` | 2 |
| `DELETE /api/offerings/task20e1_spur_gear_added` | `af570ecf-631b-4b62-ad36-12e731acb020` | `26c32836f52fd59b807a9f304f7cde6e88f6813f0d3b071199ab9a4af197e001` | `7e6c08aedcbd1cb8280a89235b28ed88d0e2478c956c3d5c33cc4742465df52c` | 1 |
| `DELETE /api/providers/task20e1_spur_gear` | `2bc67ed0-e255-45ed-b436-d8ef7d4ffa91` | `7e6c08aedcbd1cb8280a89235b28ed88d0e2478c956c3d5c33cc4742465df52c` | `308e170811c82e547cc0182bd9da47b5a88d5d65d3ce5a57e34070a6388db1f1` | 0 |

## Approved fixtures and v1 compatibility

**INDEPENDENTLY VERIFIED.** The Task 20C immediate test enumerated 16 approved provider fixtures, registered each with 201 and checked its unique live Fuseki revision. It immediately submitted that provider's approved request and compared the whole HTTP 200 response against the fixture, then rechecked the same revision before the next registration. On the separate parity path, canonical and RDFLib coverage supplements the live authoritative path. The endpoint guards before and after retrieval use real Fuseki over the verified private network. [P02 sequence](../../backend/tests/test_task20c_v2_discovery.py#L434-L448) · [16-profile parity](../../backend/tests/test_task20c_v2_discovery.py#L676-L716) · [Contract and examples](../contracts_v2/Marketplace/02_API_Specification_v2.0.md#L51-L57)

| Provider / offering fictional IDs | POST to search; complete body | Authoritative revision |
| --- | --- | --- |
| `example_bevel_gear` / `example_bevel_gear_manufacturing` | 201 → 200, exact | `9aee583ecd66099c99a053063b2e78bf1a713d3aca2aab6c94f43dac610fc61e` |
| `example_block` / `example_block_manufacturing` | 201 → 200, exact | `022f75df7a1183dd7c4dc71ba1d6862a0a4ddfbb628a9cbccd6a8e1e88dd4a20` |
| `example_bracket` / `example_bracket_manufacturing` | 201 → 200, exact | `2e85a64842384b089970646307b3c9e44bffbca124d31669e03f61e70168f302` |
| `example_bushing` / `example_bushing_manufacturing` | 201 → 200, exact | `614128f04559019b78394c5b6baa52f03bec539126918b54b04d8dc23141eef9` |
| `example_collar` / `example_collar_manufacturing` | 201 → 200, exact | `303e79e0e64a1c85e44777814893ef67378b55459347c8c935e46e31b951b668` |
| `example_crown_gear` / `example_crown_gear_manufacturing` | 201 → 200, exact | `b76d431254637eda23b168cab3a0b237173ffe2fe0d7b1246ce3f2c6a5baf661` |
| `example_helical_gear` / `example_helical_gear_manufacturing` | 201 → 200, exact | `b8fe369b9b05e254f6ecd9192150dd1159b3a677770372a86a88019bd43f690f` |
| `example_hollow_shaft` / `example_hollow_shaft_manufacturing` | 201 → 200, exact | `0d1fcde22af92724e3e8c980c59c62dbad37d4f489e5b21d0d60a278879c7241` |
| `example_plain_shaft` / `example_plain_shaft_manufacturing` | 201 → 200, exact | `2133cb05552952d69bfd9618fe70c7830e7e51ead4a9b23e4df0b49764719836` |
| `example_plate` / `example_plate_manufacturing` | 201 → 200, exact | `4868cb1ab4d875118ec4da90449039fcb73238cafa661991403eab1a9e512800` |
| `example_roller` / `example_roller_manufacturing` | 201 → 200, exact | `1a6be51d5a34098355c572172e189d5f585a48b73388f042d9a6e699effcd50f` |
| `example_splined_shaft` / `example_splined_shaft_manufacturing` | 201 → 200, exact | `283fa00e6eae82a6ca48f20503e883d15f3790caa03fd30d71d3b9bfa09849bb` |
| `example_spur_gear` / `example_spur_gear_manufacturing` | 201 → 200, exact | `f0783ef72724a489f1641d297d074c84bd5e203fe6b5b4f3420e381439a986bd` |
| `example_stepped_shaft` / `example_stepped_shaft_manufacturing` | 201 → 200, exact | `8d42fa6b8afdfccee6ac606de03b5dd334c74a5945f64727308082fe2b9a804f` |
| `example_worm_gear` / `example_worm_gear_manufacturing` | 201 → 200, exact | `a4f3be00ba169cacdd24a3da12aab3438b9241abbfd3c86d6f4e8f6a28e3bdd6` |
| `example_worm_shaft` / `example_worm_shaft_manufacturing` | 201 → 200, exact | `fe637f3cb45117ef3a14e2ed07fb1efe4e3e8b0914c3f85306e4ee95bff0c32e` |

**INDEPENDENTLY VERIFIED.** The unchanged negotiation matrix exercised all twelve routes below with the API v2 flag disabled. Header-selected v2 was tested for each. Body-only v2 and conflicting header/body were tested where the contract permits a request body. GET and DELETE use header selection. Every explicit supported-route v2 choice was rejected with HTTP 400 `unsupported_contract_version`, with provider, offering, audit and outbox snapshots unchanged and the same valid graph revision. The flag defaults to false. Omitted and explicit v1 selection and ETags matched in the matrix. [Negotiation matrix](../../backend/tests/test_task20e1_release_blockers.py#L382-L464) · [Default](../../backend/config/settings.py) · [Header/body contract](../contracts_v2/Marketplace/02_API_Specification_v2.0.md#L5-L25)

| Disabled route | HTTP |
| --- | ---: |
| GET `/api/catalog/filters` | 400 |
| POST `/api/provider-publication/validation` | 400 |
| POST `/api/provider-publication` | 400 |
| GET `/api/providers/{provider_id}` | 400 |
| PATCH `/api/providers/{provider_id}` | 400 |
| DELETE `/api/providers/{provider_id}` | 400 |
| GET `/api/providers/{provider_id}/offerings` | 400 |
| POST `/api/providers/{provider_id}/offerings` | 400 |
| GET `/api/offerings/{offering_id}` | 400 |
| PATCH `/api/offerings/{offering_id}` | 400 |
| DELETE `/api/offerings/{offering_id}` | 400 |
| POST `/api/service-discovery/search` | 400 |

**INDEPENDENTLY VERIFIED.** Nine curated v1 tests passed on one fresh 681-triple graph. The five alignment cases check spur gear, crown unconfirmed evidence, splined-shaft scope, materials/process/certification filters, and exclusion of fabricated legacy evidence. The four integration cases check local/remote response equality, candidate identity, provider part statuses, and evidence/deferred-field retention. Together with the full and focused tests, the evidence covers v1 shape, ordering, filtering, certifications, capabilities, and error behavior. [Five alignment cases](../../backend/tests/test_service_discovery_fuseki_matching_alignment.py#L101-L246) · [Four integration cases](../../backend/tests/test_service_discovery_fuseki_integration.py#L81-L173)

## Fresh isolation and runtime evidence

**INDEPENDENTLY VERIFIED.** Docker inspection before the first test write established the two exact containers and image digests, label `mdc.task=20e4`, the sole internal network and lack of published ports or persistent/shared volume mounts. DNS was checked from inside an audit-only runner, and the resolved addresses matched inspected container identities. A read-only PostgreSQL session showed `mdc20b`, a dedicated credential with the username expected by the immutable test, the inspected server address and zero public tables. The Django test database `test_mdc20b` was subsequently created exclusively on this server. Two different temporary password values were generated. No credential values are in this report.

| Resource | Independently verified identity |
| --- | --- |
| Internal network `mdc20e4-private` | `fd7038c058d8287013a5d39120261117851aa014690e1e3acb659742ca7c0c81` |
| PostgreSQL `mdc20e4-postgres` | `76d766195ce29d4a1678680faa3e0e4c294847bcabe14af468e2999b73e2a6e6`, image `sha256:f2f98726820d0342055351c6e9d36e705f5bfffb3dd53ff556325114b08afb6d`, `172.19.0.2`, tmpfs `/var/lib/postgresql/data`, alias `mdc20b-postgres`; base DB `mdc20b`, Django DB `test_mdc20b`, user `task20e3` created inside this new container |
| Fuseki `mdc20e4-fuseki` | `37f3ea6b2a0d55bdf1de7f618013ec0b1d8f5775d4515abd5de1b482f66cd7b5`, image `sha256:b1d0c96f19adddef417520184471ac816cf36c6e72936a88ea02b29f4305929a`, `172.19.0.3`, tmpfs `/fuseki`; aliases `mdc20b-fuseki`, `mdc20c-fuseki`, `mdc20d-fuseki`, `mdc20e1-fuseki`, `mdc20e3-fuseki` |
| Dedicated graph set | Authenticated dataset list and anonymous SPARQL ASK verified empty `mdc_task20b`, `mdc_task20c`, `mdc_task20d`, `mdc_task20e1`, `mdc_task20e3`, `mdc_task20c_v1`, and `mdc_task20e4_audit`. Anonymous Graph Store HEAD returned 401. On each verified private target the first write check found unauthenticated PUT 401 and authorized PUT 200. Only `mdc_task20c_v1` received the committed curated fixture for the parity suite. |
| Runner | Cached image `sha256:1e2a34bc193807533e3f0dd655e779a34bbbfb9f9c3b2b80016bf6eebfcfdbfd`, pinned wheel overlay, read-only worktree mount, no host ports and no shared service connections. |

The reuse of literal usernames, database names or aliases is required by unchanged test source. The isolated DNS, distinct container IDs and fresh credentials confirm independent infrastructure. Task 20E.3's historical resource IDs were cross-checked against its retained provisioning and teardown evidence, and differ from both current container IDs. The test containers, private network, scratch probes and temporary credentials were removed. The original Fuseki, validation Fuseki, route filter and named tunnel retained their container identities and remained running.

## Reconciled test counts and package checks

| Suite | Collected | Passed | Failed | Errors | Skipped | Expected failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Task 20E.3 historical Windows, retained runner output | 667 | 616 | 0 | 0 | 51 | 0 |
| Task 20E.3 historical focused, retained runner output | 380 | 380 | 0 | 0 | 0 | 0 |
| Task 20E.3 historical v1 parity, retained runner output | 9 | 9 | 0 | 0 | 0 | 0 |
| Task 20E.4 fresh Windows `python manage.py test` | 667 | 616 | 0 | 0 | 51 | 0 |
| Task 20E.4 unchanged focused suite against real targets | 380 | 380 | 0 | 0 | 0 | 0 |
| Task 20E.4 fresh curated v1 parity on a separate private graph | 9 | 9 | 0 | 0 | 0 | 0 |
| Task 20E.4 independent scratch experiments on real targets | 5 | 5 | 0 | 0 | 0 | 0 |

The 51 baseline skips consist of 14 Task 20B, ten 20C, three 20D, six 20E.1, five 20E.3, nine curated v1 and four historical live probes. The focused run executed all 38 task-marked real cases. The separate v1 run executed nine further cases, giving 47 of the default skips independently exercised, with the historical four still disabled. The other focused cases overlap the Windows suite. Scratch counts are separate and do not replace checked-in acceptance tests. The known Windows-specific path assertion was left as-is. [Historical report and counts](20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Report.md#L137)

The full Windows launcher set empty endpoint environment values inside Python and asserted SQLite and disabled v2/synchronization before running the suite. The real focused launcher used the documented module command and enabled only the existing test-only real-target opt-ins within the isolated network. The v1 parity command was `python manage.py test tests.test_service_discovery_fuseki_matching_alignment tests.test_service_discovery_fuseki_integration --verbosity 2` with `RUN_SERVICE_DISCOVERY_FUSEKI_TESTS=1` on the one private curated dataset. The independent runtime probes ran via `python manage.py test independent_runtime_probe --verbosity 2` from temporary scratch storage.

<details>
<summary>Exact focused test command and runner summaries</summary>

```text
python manage.py test tests.test_task20e3_semantic_projection tests.test_task20e1_release_blockers tests.test_task20d1_openapi_contract tests.test_task20d_integrated_acceptance tests.test_task20c_v2_discovery tests.test_task20a_v2_foundation tests.test_service_discovery_search_serializer tests.test_service_discovery_search_normalizer tests.test_service_discovery_search_endpoint tests.test_service_discovery_search_response_contract tests.test_service_discovery_local_matcher tests.test_service_discovery_lenient tests.test_service_discovery_matching_alignment tests.test_service_discovery_runtime_search tests.test_service_discovery_sparql_query_builder tests.test_service_discovery_sparql_service tests.test_service_discovery_fuseki_service tests.test_service_discovery_local_search_response tests.test_public_api_contract tests.test_task16e_certifications tests.test_task16f_spline_correction tests.test_task20b_v2_lifecycle tests.test_provider_publication_api tests.test_provider_lifecycle_write_api tests.test_provider_detail_api tests.test_provider_persistence_models tests.test_service_discovery_db_repository tests.test_m1_lifecycle_pilot_readiness tests.test_m2_multi_offering_management tests.test_m3_lifecycle_deletion tests.test_m4_automatic_semantic_sync tests.test_catalogue_sync_service tests.test_catalogue_sync_concurrency tests.test_catalogue_sync_recovery tests.test_p32_vercel_concurrency_header tests.test_p33_fuseki_write_auth tests.test_service_discovery_rdf_generator tests.test_service_discovery_rdf_mappings

Windows: Ran 667 tests in 53.891s. OK (skipped=51)
Private PostgreSQL/Fuseki focused suite: Ran 380 tests in 143.642s. OK
Private independent scratch probes: Ran 5 tests in 1.748s. OK
Private curated v1 parity: Ran 9 tests in 3.363s. OK
```

</details>

**INDEPENDENTLY VERIFIED.** Windows 10.0.26300 used Python 3.12.10 and the Linux test runner used 3.12.14. Both verified Django 5.2.13, DRF 3.17.1 and RDFLib 7.6.0. The private services used PostgreSQL 16.16 and Fuseki 5.1.0. The private Linux runner also verified dj-database-url 3.1.2 and psycopg 3.3.6. The existing pinned OpenAPI validator 0.7.2 accepted the successor OpenAPI 3.1 document. Django `check`, a migration dry-run on in-memory SQLite, Ruff on all five changed Python files and Git whitespace checks on the Task 20E.3 implementation/report range passed. The focused tests validated 83 approved Git source artifacts, 145 schemas, 21 embedded examples and the 78-entry successor ZIP. The release API contract remains 2.0 with OpenAPI document `info.version` `2.0.0-design`. [Revision manifest](../contracts_v2/Marketplace/revisions/20D1/CONTRACT_REVISION_MANIFEST.md) · [Integrity tests](../../backend/tests/test_task20d1_openapi_contract.py)

| Input | SHA-256 |
| --- | --- |
| `mdc-catalog/pyproject.toml` | `0eb514732eadfd615d605e8e3e0aeb3162e7feafbdef0aaa880c15fcc9daef3d` |
| `mdc-catalog/requirements/locked.txt` | `8195f47345a0a3aebb1c38ec8c4abaa563fce581eb11439cd82e818a1a010cbb` |
| `mdc-catalog/requirements.txt` | `f0c5cc1dc20e0e5a9c93dae91eebcebec2e7da5936f51d380a7888c61820cf44` |
| `mdc-catalog/requirements/base.txt` | `8536ec0823538c4836fe95300ffb85844c4562c2dccd49262868755ad4619843` |
| Accepted successor OpenAPI | `0f109c8824d9827d88627787b587419b19a7486a72b329ab6afd95663326c9e3` |
| Accepted successor ZIP | `411dee9367b313055fdfd0638e2eccd6317b19f772f7116de43d16635830562f` |

## Acceptance matrix

All rows below use **INDEPENDENTLY VERIFIED** evidence from the source, fresh tests or Git observations. The matrix applies to the actual numbered acceptance criteria rather than extending them to a catalogue-wide database snapshot guarantee.

| Gate | Result | Reproduction / evidence and scope |
| --- | --- | --- |
| A1 | PASS | Real off-state complete DB projection and early-read compatibility. `test_disabled_v2_rebuild_prepares_complete_authoritative_graph`, independent reader matrix. |
| A2 | PASS | Exact RDF term and subject comparison for the loaded offerings. Real omission fault before certification/PUT and supplemental malformed/wrong-subject tests. The report's broader snapshot claim is contradicted above. |
| A3 | PASS | Off-state real rebuild returned one current revision and one exact marker. |
| A4 | PASS | Base and independent real marker matrix rejected malformed, missing, stale and distinct ambiguous terms. Correct xsd:string and duplicate-identical Turtle cases passed. |
| A5 | PASS | Former expected-failure returned 503 and ran as a normal pass. |
| A6 | PASS | Persisted version forces revision and projection verification even with `verify_visibility=False`. Post-PUT corruptions and alternate endpoint failed. Verification establishes currency at the check. The inherited later receipt window is documented above. |
| A7 | PASS | Settled missing, wrong, conflict and stale cases refused success without rewriting canonical, audit or outbox state. Inconsistent non-SYNCED internal no-op yielded a pending receipt. |
| A8 | PASS | Six independent real UUIDs, fail-after-commit receipts, recovery to same IDs, unchanged control and idempotent no-op. |
| A9 | PASS | All 12 explicit v2 operations disabled, applicable body/header modes rejected, no canonical or outbox mutation. |
| A10 | PASS | Windows full regression, nine curated real v1 cases, and exact v1 bodies across off-state rebuild and all three projection faults. |
| A11 | PASS | Sixteen complete paired Option B responses checked immediately against real Fuseki. |
| A12 | PASS | Fresh labelled private resources, tested DNS, task credentials, tmpfs, no published ports and no reused previous databases or datasets. |
| A13 | PASS | Source/Git diff and hygiene checks preserve contracts, migration files, vocabulary, matching, frontend, and shared configuration. |
| A14 | PASS | Task 20E.3 implementation/evidence isolated to its branch and task audit adds this report only. Main, accepted refs, and permanent local files preserved. |

## Release boundary

**UNKNOWN** until assigned owners approve Marketplace caller authentication, exact identity and actor mapping, ownership, tenant access, CORS or public read policy, qualified DIN/ISO editions and applicability, effective hosted configuration, and immutable compatible build and recovery artifacts. The existing shared service token and actor header provide service trust and attribution. They supply no provider ownership policy. Effective settings remain **REPORT-DERIVED** from the previous project's variable-presence inventory where known, with deployment-scoped behavior still unverified. The operational owner must establish complete audit and import lineage. Stage B is prohibited after a persisted v2 write. A zero guard count still requires separate Stage B canonical and RDF compatibility review. The previous network-disabled proof established that the old builder rejects `number_of_teeth`. This audit verified that the guard, importer and known compatibility boundary were unchanged. [Decision register](20E1_Release_Decision_Register.md) · [Rollback runbook](20E1_Recovery_and_Rollback_Runbook.md) · [Historical Stage B proof](20E2_MDC_v2_Independent_Audit_Report.md#L112)

**Recommended next action for the material discrepancy.** Require the release and data owners to close or explicitly exclude the untracked import path while an authoritative graph is used, and define how to pair a consistent canonical read with the committed revision. Reproduce the import-interleaving and late-commit probes before accepting a broader guarantee. Separately approve exact target-specific projection preparation, staging, promotion, v2 activation, Production data writes, recovery and rollback if ever requested. This audit gives no such approval.

No application code, tests, contracts, vocabularies, migrations or historical evidence were edited. Existing migrations ran only inside temporary Django test databases. There were no Production or shared PostgreSQL/Fuseki writes or imports, deployments, alias changes, hosted v2 activation, shared configuration changes, frontend changes, main updates, accepted branch updates, or permanent checkout changes. The audit added one report. Task 20E.5 and Task 20F were left untouched.

<details>
<summary>Source, test and contract Git blobs independently read at the exact audit baseline</summary>

| Reviewed file at exact audit baseline | Git blob |
| --- | --- |
| `mdc-catalog/backend/apps/providers/service_discovery_db_repository.py` | `b83236b3cd6687a7b427582bc175fb73adca4daf` |
| `mdc-catalog/backend/apps/providers/service_discovery_publication.py` | `5c109c03956ab5686ee98bd916191bd8983ad420` |
| `mdc-catalog/backend/apps/ontology/service_discovery_rdf_generator.py` | `fb078ca54aa3ee564feaf369c3b0cd5e48c27e17` |
| `mdc-catalog/backend/apps/ontology/service_discovery_rdf_mappings.py` | `7f95111bbd4dcadad06885f186efdaa332e5deb0` |
| `mdc-catalog/backend/apps/providers/catalogue_sync_service.py` | `79bee3946efc893b4cf1f2d9c8e4fdc559d57fe3` |
| `mdc-catalog/backend/apps/providers/models.py` | `51ea3fa99298965c16c0e8f1effd747c4c4266e6` |
| `mdc-catalog/backend/apps/api/lifecycle_v2_response.py` | `07087759d69e753885431966ba350d853ccac72b` |
| `mdc-catalog/backend/apps/api/contract_negotiation.py` | `5b3d3dd1b4865f9688798cece9be8fcf3f9141fe` |
| `mdc-catalog/backend/apps/search/service_discovery_runtime_search.py` | `d580f63d8d1f7fed501aad909e2ea413e46a1396` |
| `mdc-catalog/backend/apps/search/service_discovery_sparql_query_builder.py` | `d7dc47e0cb756bfd8fcc481bdb846ef190a61a2e` |
| `mdc-catalog/backend/apps/search/service_discovery_sparql_service.py` | `2f35632993f979e0216c34f2424167649fab57b1` |
| `mdc-catalog/backend/apps/providers/management/commands/sync_service_discovery_catalogue.py` | `95b5bdd63560ef6145cf0bbe0af1ed49b7646e94` |
| `mdc-catalog/backend/tests/test_task20e1_release_blockers.py` | `96cf8c9bb07e6a4b7c205869ef658be94b8da39c` |
| `mdc-catalog/backend/tests/test_catalogue_sync_service.py` | `64daa358413d6435abf4cf2bac0cabc3edb010bd` |
| `mdc-catalog/backend/tests/test_catalogue_sync_recovery.py` | `509a1bea42c8eec36a2411162cb2a529d0ba3325` |
| `mdc-catalog/backend/tests/test_task20a_v2_foundation.py` | `e236646d4e7fdd758a99a607445ddfc8e8491f7a` |
| `mdc-catalog/backend/tests/test_task20b_v2_lifecycle.py` | `45dc4421bf147b0dc88105d67cdef6dc27c02a6b` |
| `mdc-catalog/backend/tests/test_task20c_v2_discovery.py` | `4e627868353c038e454d31c3f2bd76a028fdcc43` |
| `mdc-catalog/backend/tests/test_task20d_integrated_acceptance.py` | `7dce48993b0722b96f18eba35747bd847f4f6ead` |
| `mdc-catalog/backend/tests/test_task20d1_openapi_contract.py` | `a1975d096033affd64062d33ac5955de37216b35` |
| `mdc-catalog/docs/contracts_v2/01_Implementation_Plan.md` | `45c731fb8d45377f7c492fc09115d19f0e450a69` |
| `mdc-catalog/docs/contracts_v2/02_Acceptance_Traceability.md` | `89472ca04af411621c54bf7ff0b25007279d507b` |
| `mdc-catalog/docs/contracts_v2/Internal/01_Implementation_Design.md` | `475132e6186c0f7d5f6f5210052af31f2b23598a` |
| `mdc-catalog/docs/contracts_v2/Internal/12_Internal_Matching_Specification.md` | `7a067f4140f8f0906648643d1d45cb2b8af2f143` |
| `mdc-catalog/docs/contracts_v2/Internal/13_Acceptance_Test_Plan.md` | `e0f9e290b3045c2c4d72a465f838d08ba4290896` |
| `mdc-catalog/docs/contracts_v2/Marketplace/02_API_Specification_v2.0.md` | `86b14bf9894c441a09f61ea6aaae84dc390436a9` |
| `mdc-catalog/docs/contracts_v2/Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml` | `a0a06a60a98996a510c2d676c0bb59c7de2b4885` |
| `mdc-catalog/docs/reports_phase4/20E2_MDC_v2_Independent_Audit_Report.md` | `15ad99a7fa863be856832718453884522418bbc5` |
| `mdc-catalog/backend/apps/providers/provider_lifecycle_write_service.py` | `9ffe7b4195a2f6330b6925c10cb9661d97233dd2` |
| `mdc-catalog/backend/apps/providers/management/commands/check_stage_b_rollback_boundary.py` | `02df3047d68e9b69d1f443f3331c75301f2fc916` |
| `mdc-catalog/backend/apps/search/service_discovery_fuseki_service.py` | `d8911a040cfe3046b17157cb4066eee8a22edee8` |
| `mdc-catalog/backend/tests/test_task20e3_semantic_projection.py` | `c45eca9a6243c668b79b19a4e5261479d6de37c5` |
| `mdc-catalog/backend/tests/test_catalogue_sync_concurrency.py` | `6d61b2db3bd303ef0a027431aed35f38bd50b9b9` |
| `mdc-catalog/backend/tests/test_service_discovery_fuseki_integration.py` | `e5c75f4882c29e6e08e081220f9a8ae1f8cab268` |
| `mdc-catalog/backend/tests/test_service_discovery_fuseki_matching_alignment.py` | `ee26eb5a7ec0e2e01d5780e773bc2c6e748bb1b4` |
| `mdc-catalog/backend/tests/test_service_discovery_search_serializer.py` | `f3e182f6d29b77f9936b49b0f36f01502bb75754` |
| `mdc-catalog/backend/tests/test_service_discovery_search_normalizer.py` | `783ce6b037848f92af67a6995456f3f3af1329f5` |
| `mdc-catalog/backend/tests/test_service_discovery_search_endpoint.py` | `873cb968ebb7996aad0a38dde0fe563d38b9ba3a` |
| `mdc-catalog/backend/tests/test_provider_lifecycle_write_api.py` | `43cbab1c187b319501beece73fdcc8d318155b51` |
| `mdc-catalog/docs/contracts_v2/Marketplace/revisions/20D1/CONTRACT_REVISION_MANIFEST.md` | `75a6a7c19861ee91560b9dfe59a2203b05bb19a5` |
| `mdc-catalog/docs/contracts_v2/Marketplace/revisions/20D1/SHA256SUMS.txt` | `9cf968d10daa27eb6cbeb70000f146bdd0d1d745` |
| `mdc-catalog/docs/contracts_v2/Marketplace/schemas/contract.schema.json` | `1cef38125d231f08f547ccaab0116e90820aa168` |
| `mdc-catalog/docs/contracts_v2/Marketplace/revisions/20D1/MDC_v2_Marketplace_Developer_Package_20D1.zip` | `bb774d571b0c57330e34978afeafdec94838dc9f` |
| `mdc-catalog/docs/reports_phase4/20E1_MDC_v2_Release_Blocker_Remediation_Report.md` | `8b8e0d8550aa053014ec630733858e7a0e4ab605` |
| `mdc-catalog/docs/reports_phase4/20E1_Release_Decision_Register.md` | `6681e010a1cb545b31ddbed0efd833bd2214db2d` |
| `mdc-catalog/docs/reports_phase4/20E1_Recovery_and_Rollback_Runbook.md` | `1167f63686e7f8d8367864918230eb7b350be6dd` |
| `mdc-catalog/docs/prompts_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Prompt.md` | `e155123f94411a52667ee34bbd01fde1233a3a51` |
| `mdc-catalog/docs/reports_phase4/20E3_MDC_v2_Semantic_Projection_Marker_Remediation_Report.md` | `48c9b3c4196fe20e08439e4865b8a165828bca27` |

</details>

**AUDIT_FINDS_MATERIAL_DISCREPANCY**
