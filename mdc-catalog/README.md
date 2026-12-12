# MaaSAI Manufacturing Dynamic Catalogue

MDC publishes manufacturing provider and offering information and serves technical catalogue discovery. The Marketplace uses the MDC APIs. The standalone Next.js interface uses MaaSAI Keycloak for independent discovery, administration and demonstrations.

Start at the [MDC documentation index](docs/handover/README.md) for the accepted source and deployment IDs, setup instructions, and operating and recovery procedures.

- **Integration** uses [Marketplace Developer Package 2.0.6-G4.2-R7B](docs/contracts_v2/Marketplace/revisions/G42-R7B-2.0.6/MDC_Marketplace_Developer_Package_2.0.6-G4.2-R7B.zip). The 13 operations use API contract v2.0 where supported. The temporary token-free pilot is at [the stable API URL](https://maasai-mdc-v1.vercel.app).
- **Local development** follows the [isolated reproduction guide](docs/handover/reproduce-and-recover.md) and [standalone frontend guide](demo-frontend/README.md). Use synthetic data for lifecycle or recovery testing.
- **Operations** uses the [technical handover and maintenance guide](docs/handover/technical-handover.md) for verification, pilot boundaries and incident response.
- **Release records** live in [Phase 4 reports](docs/reports_phase4/README.md). Historical manuals document the versions and environments they were written for.

~~~text
backend/         Django API, canonical PostgreSQL models, outbox, RDF and matching
demo-frontend/   Next.js standalone frontend and same-origin MDC relay
ontologies/      Turtle ontology, mappings and SHACL
data/            Curated inputs and generated examples
docs/            Contracts, current handover and historical evidence
~~~
