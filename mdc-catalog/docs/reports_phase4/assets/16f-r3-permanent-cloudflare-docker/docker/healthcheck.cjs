'use strict';

async function verifyCatalogueRevision() {
    const namespace = 'https://maasai-project.eu/ontology/mdc#';
    const query = 'SELECT ?revision WHERE { <' + namespace
        + 'CatalogueState> <' + namespace + 'catalogueRevision> ?revision } LIMIT 2';
    const response = await fetch('http://127.0.0.1:3032/mdc_validation/sparql', {
        method: 'POST',
        headers: { accept: 'application/sparql-results+json' },
        body: new URLSearchParams({ query }),
        signal: AbortSignal.timeout(4000),
    });
    if (!response.ok) {
        throw new Error('SPARQL health check failed');
    }
    const { results } = await response.json();
    if (results.bindings.length !== 1 || !/^[a-f0-9]{64}$/.test(results.bindings[0].revision?.value)) {
        throw new Error('Catalogue revision unavailable');
    }
}

verifyCatalogueRevision().catch(() => {
    process.exitCode = 1;
});
