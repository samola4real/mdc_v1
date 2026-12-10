import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { randomUUID } from 'node:crypto';
import { createMdcRelay } from '../../../../demo-frontend/src/pages/api/mdc/[...path].js';
import { createTrustedCatalogue } from '../../../../demo-frontend/src/services/mdc/trustedCatalogue.js';
import { verifyMdcIdentity } from '../../../../demo-frontend/src/services/mdc/verifiedMdcIdentity.js';

const requireFromApp = createRequire(new URL('../../../../demo-frontend/package.json', import.meta.url));
const { generateKeyPair, SignJWT } = await import(pathToFileURL(requireFromApp.resolve('jose')));
assert.equal(process.env.MDC20G2_BOUNDARY, 'task20g2-local');

const target = 'http://mdc20g2-backend:8000';
const issuer = 'https://mdc20g2-fixtures.invalid';
const clientId = 'mdc20g2-isolated';
const audience = 'mdc20g2-read-validation';
const providerA = 'g2alpha';
const providerB = 'g2alpha_partner';
const offeringA = providerA + '_bracket';
const offeringB = providerB + '_spur';
const version = '2.0';
const checks = [];
const outbound = [];
const { privateKey, publicKey } = await generateKeyPair('RS256');
const token = (subject, role) => new SignJWT({
    azp: clientId, typ: 'Bearer', resource_access: {
        [clientId]: { roles: [role] }, unrelated: { roles: ['admin'] }
    }
}).setProtectedHeader({ alg: 'RS256' }).setIssuer(issuer).setAudience(audience)
    .setSubject(subject).setExpirationTime('10m').sign(privateKey);

const actors = Object.fromEntries(await Promise.all(
    [['a', 'provider'], ['b', 'provider'], ['administrator', 'admin'], ['unassigned', 'provider'],
        ['revoked', 'provider'], ['consumer', 'consumer'], ['unlisted-admin', 'admin']].map(async ([subject, role]) => [subject, await token(subject, role)])
));
const assignments = new Map([
    ['a', { providerId: providerA }], ['b', { providerId: providerB }],
    ['administrator', { technicalAdmin: true }], ['revoked', { providerId: providerA, revoked: true }]
]);
const bearer = (await readFile('/run/mdc20g2-bearer', 'utf8')).trim();
const trustedCatalogue = createTrustedCatalogue({
    origin: target, bearer, resolveAssignment: (identity) => assignments.get(identity.subject),
    fetcher: (url, options) => {
        assert.equal(new URL(url).origin, target);
        const headers = new Headers(options.headers);
        assert.equal(headers.get('authorization') === 'Bearer ' + bearer, true);
        assert.equal(headers.has('x-mdc-tenant'), false);
        assert.equal(headers.has('x-mdc-role'), false);
        assert.match(headers.get('x-mdc-actor-id'), /^maasai-[a-f0-9]{64}$/);
        assert.equal(options.redirect, 'error');
        outbound.push({ method: options.method, path: new URL(url).pathname });
        return fetch(url, options);
    }
});
const relay = createMdcRelay({
    publicOrigin: target, trustedCatalogue,
    verifyIdentity: (credential) => verifyMdcIdentity(credential, {
        issuer, clientId, audience, roleSource: 'client', keys: publicKey
    })
});

const server = createServer(async (req, res) => {
    res.status = (code) => { res.statusCode = code; return res; };
    res.json = (value) => {
        res.setHeader('Content-Type', 'application/json');
        res.end(JSON.stringify(value));
    };
    try {
        const pathname = new URL(req.url, 'http://127.0.0.1').pathname;
        if (!pathname.startsWith('/api/mdc/')) return res.status(404).end();
        req.query = { path: pathname.slice('/api/mdc/'.length).split('/') };
        const chunks = [];
        for await (const chunk of req) chunks.push(chunk);
        if (chunks.length) req.body = JSON.parse(Buffer.concat(chunks).toString('utf8'));
        await relay(req, res);
    } catch { res.status(502).end(); }
});
await new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', resolve);
});
const base = 'http://127.0.0.1:' + server.address().port + '/api/mdc/';

async function call(check, method, path, actor, status, { body, contract = version, extra = {} } = {}) {
    const headers = { 'X-MDC-Contract-Version': contract, ...extra };
    if (actor) headers.Authorization = 'Bearer ' + actors[actor];
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    const result = await fetch(base + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body), redirect: 'error' });
    assert.equal(result.status, status, check);
    const data = await result.json();
    assert.equal(JSON.stringify(data).includes(bearer), false, 'Trusted bearer appeared downstream.');
    checks.push({ check, status, contract: data.contract_version, ...(data.error?.code && { code: data.error.code }) });
    return { data, etag: result.headers.get('etag'), cache: result.headers.get('cache-control') };
}

async function verifyDetail(identity, provider, offering) {
    const record = await call('Provider reads exact assigned record ' + provider, 'GET', 'providers/' + provider, identity, 200);
    assert.equal(record.data.provider_id, provider);
    const list = await call('Provider reads own offering list ' + provider, 'GET', 'providers/' + provider + '/offerings', identity, 200);
    assert.deepEqual(list.data.offerings.map((item) => item.offering_id), [offering]);
    const detail = await call('Provider reads exact offering ' + offering, 'GET', 'offerings/' + offering, identity, 200);
    assert.equal(detail.data.provider_id, provider);
    assert.equal(detail.data.offering_id, offering);
    assert(!Object.hasOwn(detail.data.family_capabilities ?? {}, 'gear_quality'));
    for (const [resource, relayResult] of [['providers/' + provider, record], ['offerings/' + offering, detail]]) {
        const raw = await fetch(target + '/api/' + resource, { headers: {
            Authorization: 'Bearer ' + bearer, 'X-MDC-Contract-Version': version, 'Accept-Encoding': 'identity'
        } });
        assert.equal(raw.status, 200);
        assert.match(relayResult.etag, /^"[^"]+"$/);
        assert.equal(relayResult.etag, raw.headers.get('etag'));
        assert.equal(relayResult.cache, 'private, no-store');
        await raw.arrayBuffer();
        checks.push({ check: 'Relay preserves exact upstream strong ETag for ' + resource });
    }
}

try {
    const metadata = await call('Bound Provider capability summary', 'GET', 'trusted-access', 'a', 200);
    assert.deepEqual(metadata.data, { contract_version: version, enabled: true, provider_id: providerA, technical_admin: false, can_validate: true });
    await verifyDetail('a', providerA, offeringA);
    await verifyDetail('b', providerB, offeringB);
    await call('Foreign provider lookup denied', 'GET', 'providers/' + providerB, 'a', 403);
    await call('Foreign offering list denied', 'GET', 'providers/' + providerB + '/offerings', 'a', 403);
    const foreign = await call('Prefix-overlap offering denial despite spoofed actor, role and tenant', 'GET', 'offerings/' + offeringB, 'a', 403,
        { extra: { 'X-MDC-Actor-Id': 'administrator', 'X-MDC-Role': 'admin', 'X-MDC-Tenant': providerB } });
    assert.equal(foreign.data.provider_id, undefined);
    assert.equal(foreign.etag, null);
    await call('Technical administrator exact provider lookup', 'GET', 'providers/' + providerB, 'administrator', 200);
    await call('Technical administrator exact offering list', 'GET', 'providers/' + providerB + '/offerings', 'administrator', 200);
    await call('Technical administrator exact offering lookup', 'GET', 'offerings/' + offeringB, 'administrator', 200);
    await call('An admin role without explicit access is denied', 'GET', 'providers/' + providerB, 'unlisted-admin', 403);
    for (const actor of ['unassigned', 'revoked', 'consumer', null]) {
        await call('Trusted read denied for ' + (actor ?? 'unauthenticated'), 'GET', 'providers/' + providerA, actor, actor ? 403 : 401);
    }

    const fixture = JSON.parse(await readFile('/run/mdc20g2-validation.json', 'utf8'));
    const validated = await call('Valid assigned dry-run declaration', 'POST', 'provider-publication/validation', 'a', 200, { body: fixture });
    assert.equal(validated.data.valid, true);
    assert(!Object.hasOwn(validated.data, 'publication_id'));
    await call('Foreign aggregate dry-run denied', 'POST', 'provider-publication/validation', 'a', 403,
        { body: { ...fixture, provider_id: providerB } });
    await call('Known foreign offering dry-run denied despite matching prefix', 'POST', 'provider-publication/validation', 'a', 403,
        { body: { ...fixture, offerings: [{ ...fixture.offerings[0], offering_id: offeringB }] } });
    const invalid = await call('Restricted gear-quality declaration fails validation', 'POST', 'provider-publication/validation', 'a', 400,
        { body: { ...fixture, offerings: [{ ...fixture.offerings[0], family_capabilities: { gear_quality: {} } }] } });
    assert.equal(invalid.data.valid, false);
    assert(invalid.data.errors.some(({ field }) => field.includes('gear_quality')));
    await call('Technical administrator without provider assignment cannot submit a provider declaration',
        'POST', 'provider-publication/validation', 'administrator', 403, { body: fixture });

    for (const contract of ['1.0', '2.0']) {
        for (const [method, operation] of [
            ['POST', 'provider-publication'], ['PATCH', 'providers/' + providerA], ['DELETE', 'providers/' + providerA],
            ['POST', 'providers/' + providerA + '/offerings'], ['PATCH', 'offerings/' + offeringA], ['DELETE', 'offerings/' + offeringA]
        ]) {
            const denied = await call('Lifecycle mutation denied in ' + contract + ' ' + method + ' ' + operation, method,
                operation, 'administrator', 403, { body: {}, contract });
            assert.equal(denied.data.error.code, 'mdc_publication_disabled');
            const upstream = await fetch(target + '/api/' + operation, {
                method, headers: {
                    Authorization: 'Bearer ' + bearer, 'X-MDC-Actor-Id': 'mdc20g2-mutation-check',
                    'X-MDC-Contract-Version': contract, 'Content-Type': 'application/json'
                }, body: '{}'
            });
            assert.equal(upstream.status, 403, 'Backend must deny ' + contract + ' ' + method + ' ' + operation);
            assert.equal((await upstream.json()).error.code, 'provider_publication_disabled');
            checks.push({ check: 'Backend independently denies ' + method + ' ' + operation, status: 403, contract,
                code: 'provider_publication_disabled' });
        }
    }

    const registry = await call('Consumer reads restricted v2 registry', 'GET', 'catalog/filters', 'consumer', 200);
    assert.equal(registry.data.registry_version, '2.0-gear-quality-restricted');
    assert.deepEqual(registry.data.gear_quality_standards, []);
    assert(!Object.hasOwn(registry.data.field_definitions, 'gear_quality'));
    assert(!Object.values(registry.data.family_profiles).some(({ fields }) => fields.includes('gear_quality')));
    await call('Consumer gear-quality requirement explicitly rejected', 'POST', 'service-discovery/search', 'consumer', 400, {
        body: {
            contract_version: version, request_id: 'req-' + randomUUID(), part_family: 'gear', part_type: 'spur_gear',
            service_category: 'precision_gears', requirements: { part_family_specifications: { gear_quality: {} } }
        }
    });
    const legacy = await call('Consumer v1 filter continuity', 'GET', 'catalog/filters', 'consumer', 200, { contract: '1.0' });
    assert.equal(legacy.data.contract_version, '1.0');
    for (const contract of ['1.0', '2.0']) {
        const result = await call('Consumer strict Module 4 discovery, ' + contract, 'POST', 'service-discovery/search', 'consumer', 200, {
            contract, body: {
                contract_version: contract, request_id: 'req-' + randomUUID(), part_family: 'gear', part_type: 'spur_gear',
                service_category: 'precision_gears', requirements: { part_family_specifications: { module: { exact: 4 } } }
            }
        });
        assert.deepEqual(result.data.results.map((entry) => entry.offering_id), [offeringB]);
    }
    assert(outbound.every(({ method, path }) => method === 'GET'
        ? /^\/api\/(?:providers|offerings)\//.test(path) : method === 'POST' && path === '/api/provider-publication/validation'));

    const graphGateway = 'http://mdc20g2-query:3032/mdc20g2_validation';
    const refusedUpdate = await fetch(graphGateway + '/sparql', {
        method: 'POST', body: new URLSearchParams({ update: 'INSERT DATA {}' })
    });
    assert.equal(refusedUpdate.status, 400);
    checks.push({ check: 'Runtime gateway refuses SPARQL update form', status: refusedUpdate.status });
    const refusedGraphStore = await fetch(graphGateway + '/data?default', { method: 'PUT' });
    assert.equal(refusedGraphStore.status, 404);
    checks.push({ check: 'Runtime gateway refuses default Graph Store PUT', status: refusedGraphStore.status });

    console.log(JSON.stringify({ result: 'passed', checks }));
} finally {
    await new Promise((resolve) => server.close(resolve));
}
