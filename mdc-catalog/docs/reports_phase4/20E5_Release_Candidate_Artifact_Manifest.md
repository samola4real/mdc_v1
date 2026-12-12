# Task 20E.5 — Release candidate and recovery artifact manifest

The exact candidate is commit `d288f70330d25473f9648b61f62d2cbe182eb81b`, tree `90515e7d8beee8617a06a7286aff4c30e8a1ae9f`, last runtime commit `30360798e7338a38fc56b2181c78485386f2c3ce`. The prompt and dossier add documentation only. Retained artifacts are local and content-addressed. No Vercel build, hosted artifact, hosted activation or artifact upload occurred. [Readiness report](20E5_MDC_v2_Final_Release_Readiness_Report.md)

## Retained files

Location `C:\Users\Elahi\AppData\Local\MaaSAI\mdc-task20e5-retained-d288f703\`. The operator can retrieve the files from the Windows account that authorized this task. A named release/recovery custodian and durable backup location still require approval. Retain the set together, record verification after any copy, and verify checksums before use. Local custody can be lost with the workstation.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `mdc-v2-d288f703-source.tar` | 16005120 | `7eecad2bda844575abf0d583e8acd0c89ac4af71d22f09612d860f640c255f2d` |
| `mdc-v2-d288f703-runtime.tar.gz` | 37831551 | `38c2cabd3631b28e7d3204fe40c034db57b6af8065e7e3d846be7c25389bbae4` |
| `python-3.12.14-linux-amd64-image.tar` | 43269632 | `7d803cc51a229a0defecd402c5121999836252bfd9592919ac5082b67e9c83f3` |
| `dependencies.txt` | 895 | `0627d54fd7919844e0cc09a527ab58baff721172c693db266b35d55409c6356b` |
| `wheel-install.json` | 567893 | `1b708cb8a669623bfcfb00c9a32e5f86d254157e4723f4d7b5ee0cee2b78396d` |
| `adapter-inputs.sha256` | 12475 | `7f078bd0ef7668782204d6c416468df2dd131a44a4878a16e967c0b1b8678131` |

| `rehearsal.py` | 9118 | `3c4b2c64190e4bdc1f0cf5477e0b03d9a5d0cae015644a4f444075b75b2a4144` |
| `run-rehearsal.sh` | 2379 | `d68febfd5537c38240e61d066021a14e2f63dfee93b114ded393c30569384b21` |

The scripts contain synthetic examples, task-only host names and no credentials. All retained files were marked read-only and rehashed after rehearsal.

### Source, packaging and dependency provenance

- Source archive command `git -C <clean-detached-candidate-worktree> archive --format=tar --output=<retained-source.tar> HEAD`. Archive contains 961 unique file/directory entries. Inspection rejected local environment files, private Vercel directories, keys, dependency directories and database files. It retains tracked source/examples and the checked-in nonsecret environment template.
- In a network-disabled Linux amd64 container, extracted the tracked tar and ran `python -m pip --disable-pip-version-check install --no-index --no-deps --no-compile --report wheel-install.json --find-links=/wheels --target dependencies -r mdc-catalog/requirements/locked.txt` against the approved cached wheels. The retained pip report records each selected wheel hash. The assembly input was prior runner ID `sha256:1e2a34bc193807533e3f0dd655e779a34bbbfb9f9c3b2b80016bf6eebfcfdbfd`.
- The accepted lock omits `psycopg`, `psycopg-binary` and `dj-database-url`. The bundle uses the exact accepted installed input versions `3.3.6`, `3.3.6` and `3.1.2` from that verified image. All 132 copied files were fingerprinted, with installed RECORD hashes checked where present. Original wheel hashes for these three distributions were unavailable. The verified runnable package bundles the installed bytes and does not resolve them at use time. `dependencies.txt` lists the full resolved runtime, including Django 5.2.13, DRF 3.17.1 and RDFLib 7.6.0.
- Assembly packed `source/`, `dependencies/`, the pip report and the manifests in `mdc-v2-d288f703-runtime.tar.gz`. Python runtime was exported using `docker save --output python-3.12.14-linux-amd64-image.tar python:3.12-slim`. Its checked image identity is `sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f`. Rehearsal used that bare Linux amd64 Python 3.12.14 image and extracted the retained runtime bundle. No test databases, runtime secrets, linked project files or deployment config were bundled.

| Reviewed build input | SHA-256 |
| --- | --- |
| `mdc-catalog/pyproject.toml` | `0eb514732eadfd615d605e8e3e0aeb3162e7feafbdef0aaa880c15fcc9daef3d` |
| `mdc-catalog/requirements.txt` | `f0c5cc1dc20e0e5a9c93dae91eebcebec2e7da5936f51d380a7888c61820cf44` |
| `mdc-catalog/requirements/base.txt` | `8536ec0823538c4836fe95300ffb85844c4562c2dccd49262868755ad4619843` |
| `mdc-catalog/requirements/locked.txt` | `8195f47345a0a3aebb1c38ec8c4abaa563fce581eb11439cd82e818a1a010cbb` |

### Hosted artifact gate

The source sets `[tool.vercel]` entrypoint `backend.config.wsgi:application` and Python requirement `>=3.12,<3.15`. Its `pyproject.toml` pins common direct dependencies and leaves PostgreSQL adapter/URL packages unconstrained. `requirements.txt` includes unpinned `requirements/base.txt`. Nothing in these inputs establishes that the hosted builder uses `requirements/locked.txt` or the local adapter hashes. The Vercel project exposes framework metadata, while effective per-build root, Python runtime and resolver precedence remain unverified. A future authorized exact build must demonstrate the selected input path, Python/build image and resolved full manifest, verify or explicitly control dependency resolution, permit review of deployment-scoped settings without disclosing values, and retain the output identity. Any required lock or build change needs separate approval. This local runtime is not a Vercel Build Output API artifact. [Python build inputs](https://vercel.com/docs/functions/runtimes/python)

### Retrieve and run the compatible recovery artifact

1. Verify the source, runtime and Python image SHA-256 with `Get-FileHash -Algorithm SHA256`. Use a new directory and extract the runtime archive there. Use the retained Python image by the exact ID above. On a replacement machine, `docker load -i python-3.12.14-linux-amd64-image.tar` restores the verified image after checking its archive hash.
2. Run with `PYTHONPATH=<extracted>/dependencies:<extracted>/source/mdc-catalog` and working directory `<extracted>/source/mdc-catalog`. Supply approved target-specific environment separately. For the local rehearsal the environment was synthetic, with `DJANGO_SETTINGS_MODULE=config.settings_production`, v2 off initially and offline bootstrap off. Import the WSGI entrypoint for startup or call `python backend/manage.py` for operations. Verify host, target pairing, version, role and authorization before any command that can write.
3. The same runtime is the v2-compatible recovery artifact. Its checked-out management command uses version-aware publication and exact projection verification and ran against dedicated Fuseki from these extracted bytes. The separately approved operational command is `python backend/manage.py sync_service_discovery_catalogue --publication-id <original-existing-id>`. Keep the original UUID, repeat to verify no-op and verify authoritative discovery and marker. No production recovery operation is authorized here. [Operational procedure](20E5_Controlled_Release_and_Recovery_Runbook.md)

Rehearsal confirmed 12 v2-off denials, 16 exact immediate Option B examples, original-UUID recovery from a real Graph Store failure with a no-op repeat, representative settled-marker corruption rejection and nine curated v1 cases. The report records the commands, counts and revisions. [Rehearsal evidence](20E5_MDC_v2_Final_Release_Readiness_Report.md#rehearsal-from-extracted-runtime-bundle)
