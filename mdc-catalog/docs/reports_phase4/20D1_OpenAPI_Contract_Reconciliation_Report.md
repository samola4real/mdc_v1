# Task 20D.1 OpenAPI contract reconciliation

**Task 20D.1 ACCEPTED — the outstanding Task 20D OpenAPI documentation discrepancy is resolved. Task 20D can now be considered ACCEPTED cumulatively.**

Task 20D recorded the integrated runtime as passing and held overall acceptance at PARTIALLY ACCEPTED because the OpenAPI document advertised HTTP 409 for read-only provider publication validation. This report closes that single issue and supplements the [original Task 20D report](20D_MDC_v2_Integrated_Acceptance_Report.md).

## Source of truth and correction

| Source | Finding |
| --- | --- |
| Approved API specification and JSON Schema bundle | Validation checks submitted data, reserves no identity and does not guarantee identity availability. The approved validation examples are 200 and 400. The duplicate identity example belongs to registration and uses `provider_already_exists`. |
| Original approved OpenAPI | Its validation response map included a 409 Identifier conflict response in addition to the 200 and 400 entries. This was the cause of the documentation discrepancy. |
| Accepted runtime | The unchanged Task 20D test reran against real isolated services. A valid payload for an already registered provider returned 200 from validation. Registration of the same provider returned 409 with `provider_already_exists`. The assertions confirmed that publication counts, outbox records, authoritative revision and graph were unchanged after the rejected writes and repeated validation. |
| Successor OpenAPI | Validation now documents 200 and 400 only. Its description explains read-only payload checks, no identity reservation, no guarantee of identity availability and conflict detection during registration. Registration retains 201, 400, 409 and 503, with the original 409 Failure schema. |

The semantic comparison against the original permitted only the validation description, its two response descriptions, and removal of its 409. It proved that all other paths, methods, operation IDs, statuses, schemas, examples and document information match. The Marketplace contract remains 2.0, the OpenAPI version remains 3.1.0, and `info.version` remains `2.0.0-design`. The evidence establishes documentation reconciliation. A production release remains outside this authorization.

## Artifacts and provenance

- [Corrected OpenAPI document](../contracts_v2/Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml)
- [Revision README](../contracts_v2/Marketplace/revisions/20D1/README.md)
- [Revision manifest](../contracts_v2/Marketplace/revisions/20D1/CONTRACT_REVISION_MANIFEST.md)
- [SHA-256 checksums](../contracts_v2/Marketplace/revisions/20D1/SHA256SUMS.txt)
- [Complete versioned successor package](../contracts_v2/Marketplace/revisions/20D1/MDC_v2_Marketplace_Developer_Package_20D1.zip)

The original OpenAPI still matches Git blob `f2f77f64a58bd099dc35985b0a5a7a477c511c53`. Independent comparison of the baseline Git tree and checkout found all 83 pinned artifacts and all three original manifests unchanged, split 33, 14 and 36. The original Marketplace archive was rehashed to `a398386cbbb01677e93055c5a1725661d033d6ea91d9372a675a932c9384f4e4`. Both archives passed CRC checks and had the same 78 unique entry names. All 77 other entry payloads matched byte-for-byte. The existing `03_OpenAPI_v2.0.yaml` entry in the successor ZIP contains the exact bytes of the versioned YAML. Both published artifact SHA-256 values matched the revision manifest and checksum file.

## Verification

| Run | Passed | Failed or errored | Skipped |
| --- | ---: | ---: | ---: |
| `tests.test_task20d1_openapi_contract` | 6 | 0 | 0 |
| Existing `Task20DContractTests.test_openapi_routes_components_and_embedded_examples` | 1 | 0 | 0 |
| Existing real `Task20DIntegratedAcceptanceTests.test_trusted_boundary_cors_contract_switch_and_rejected_writes_are_non_mutating` | 1 | 0 | 0 |

All 145 component schemas passed Draft 2020-12 checks and matched the original JSON Schema bundle. Local references resolved, all 21 embedded examples validated, and the original standalone validation 200, validation 400 and registration 409 examples validated against the successor. The external OpenAPI 3.1 validator returned OK. Targeted Ruff and Git whitespace checks passed.

Commands ran from `mdc-catalog/backend`:

```text
python manage.py test tests.test_task20d1_openapi_contract tests.test_task20d_integrated_acceptance.Task20DContractTests.test_openapi_routes_components_and_embedded_examples --verbosity 2
MDC_TEST20D_REAL=1 python manage.py test tests.test_task20d_integrated_acceptance.Task20DIntegratedAcceptanceTests.test_trusted_boundary_cors_contract_switch_and_rejected_writes_are_non_mutating --verbosity 2
python -m openapi_spec_validator ../docs/contracts_v2/Marketplace/revisions/20D1/03_OpenAPI_v2.0.1.yaml
python -m ruff check tests/test_task20d1_openapi_contract.py
git diff --cached --check
git diff --check
```

The OpenAPI validator used version 0.7.2 from the existing temporary verification environment. The seven contract tests ran in a network-disabled, read-only runner. The runtime case used fresh PostgreSQL 16.16 and Fuseki 5.1.0 on an internal Docker network with no shared mounts or published ports. Before running it, PostgreSQL's base database had no public tables, SPARQL reported zero triples, anonymous Graph Store PUT returned 401, and authenticated GET returned 200. Django used its temporary `test_mdc20b` database and the dedicated `mdc_task20d` graph. The task containers, network and temporary credentials were removed afterward. The existing Fuseki services and tunnel remained running.

The 648-test backend suite was not repeated for this document and test-only amendment. The branch diff contains no application Python, migrations, dependency files, frontend, vocabularies, previously approved sources or changes to the Task 20D report.

## Git and production preservation

- Accepted Task 20D baseline `7c1222c7cbcedb323db3312c03007277fdebc710`
- Dedicated branch `phase4/task20d1-openapi-reconciliation`
- Successor artifacts commit `9339d5258584b2fad3ff12f6dd4585e0a356190b`
- Regression tests commit `51453f1f24fda442628919939ed118c22ac75040`

The permanent checkout started on `main` at `79a432aac1585111c0bc8f344014914b480621fa`. Its preservation snapshot covered eight modified or untracked paths, two stashes, ignored configuration and frontend dependencies. Existing worktrees were inventoried. Task work took place only in the new isolated worktree. Only the new branch was prepared for publication.

Authenticated GitHub verified push permission and found no repository webhooks, Actions workflows, or rules on the new branch. No active local Git hook or tracked CI workflow was found. Vercel reported no repository-linked projects or origin connections, no project webhooks and no team integrations. Pre-push, both stable backend aliases and the latest backend deployment pointed to `dpl_DrMNRVnnKYEAvvSmuZ4mTHFe1kJh`. The latest frontend deployment was `dpl_3ZRjFCKRRtgn9q4e76gd3XXbhja6`.

No Task 20D.1 acceptance gates remain open. No deployment, API activation, shared data changes, or Task 20E/20F work was performed.
