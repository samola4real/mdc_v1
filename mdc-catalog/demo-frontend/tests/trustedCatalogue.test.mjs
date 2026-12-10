import assert from 'node:assert/strict';
import test from 'node:test';
import { createHash } from 'node:crypto';
import { generateKeyPair, SignJWT } from 'jose';
import { createMdcRelay } from '../src/pages/api/mdc/[...path].js';
import { createTrustedCatalogue } from '../src/services/mdc/trustedCatalogue.js';
import { verifyMdcIdentity } from '../src/services/mdc/verifiedMdcIdentity.js';

const issuer = 'https://identity.synthetic.invalid';
const clientId = 'mdc-readiness';
const audience = 'mdc-readiness-fixtures';
const origin = 'http://isolated-catalogue.invalid';
const bearer = 'fixture-only-123456789012345678901234567890';
const tag = '"exact-restricted-revision"';
const providerA = 'g2alpha';
const providerB = 'g2alpha_partner';
const offeringA = providerA + '_bracket';
const offeringB = providerB + '_spur';
const version = '2.0';
const path = (value) => value.split('/');
const { privateKey, publicKey } = await generateKeyPair('RS256');
const assignments = new Map([
    ['a', { providerId: providerA }], ['b', { providerId: providerB }],
    ['administrator', { technicalAdmin: true }],
    ['revoked', { providerId: providerA, revoked: true }],
    ['consumer', { providerId: providerA, technicalAdmin: true }]
]);
const tokenFor = (subject, role, claims = {}) => new SignJWT({
    azp: clientId, typ: 'Bearer', resource_access: {
        [clientId]: { roles: [role] }, unrelated: { roles: ['admin'] }
    }, ...claims
}).setProtectedHeader({ alg: 'RS256' }).setIssuer(issuer).setAudience(audience)
    .setSubject(subject).setExpirationTime('5m').sign(privateKey);

function fixtureTransport({ origin: clientOrigin, outbound, weak = false, failing = false }) {
    return async (url, options) => {
        assert.equal(new URL(url).origin, clientOrigin);
        const relative = new URL(url).pathname.replace('/api/', '');
        outbound.push({ path: relative, method: options.method, headers: new Headers(options.headers) });
        assert.equal(options.redirect, 'error');
        assert.equal(options.cache, 'no-store');
        if (failing) throw new Error('test-only isolated outage');
        const v = options.headers['X-MDC-Contract-Version'] ?? '1.0';
        const json = (body, status = 200, etag) => Response.json({ contract_version: v, ...body },
            { status, headers: etag ? { ETag: etag } : {} });
        const offering = (id, providerId) => ({ offering_id: id, provider_id: providerId, family_capabilities: {} });
        if (relative === 'offerings/' + offeringA) return json(offering(offeringA, providerA), 200, weak ? 'W/' + tag : tag);
        if (relative === 'offerings/' + offeringB) return json(offering(offeringB, providerB), 200, tag);
        if (relative.startsWith('offerings/')) return json({ error: { code: 'not_found' } }, 404);
        if (relative === 'providers/' + providerA) return json({ provider_id: providerA }, 200, tag);
        if (relative === 'providers/' + providerB) return json({ provider_id: providerB }, 200, tag);
        if (relative === 'providers/' + providerA + '/offerings') return json({ provider_id: providerA, offerings: [offering(offeringA, providerA)] });
        if (relative === 'provider-publication/validation') {
            const payload = JSON.parse(options.body);
            if (payload.offerings[0].family_capabilities?.gear_quality) return json({ valid: false, errors: [{ field: 'gear_quality' }] }, 400);
            return json({ valid: true });
        }
        throw new Error('Unexpected upstream route');
    };
}

function fixtureRelay({ weak, failing } = {}) {
    const outbound = [];
    const trustedCatalogue = createTrustedCatalogue({
        origin, bearer, resolveAssignment: (identity) => assignments.get(identity.subject),
        fetcher: fixtureTransport({ origin, outbound, weak, failing })
    });
    const handler = createMdcRelay({
        trustedCatalogue, verifyIdentity: (token) => verifyMdcIdentity(token, {
            issuer, clientId, audience, roleSource: 'client', keys: publicKey
        })
    });
    const call = async (method, relative, token, body, selectedVersion = version) => {
        const captured = { status: 200, headers: {} };
        const res = {
            setHeader(key, value) { captured.headers[key] = value; },
            status(status) { captured.status = status; return this; },
            json(data) { captured.data = data; },
            end(data) { captured.data = JSON.parse(data); },
            set statusCode(status) { captured.status = status; }
        };
        await handler({
            method, body, query: { path: path(relative) }, socket: { remoteAddress: '127.0.0.1' },
            headers: {
                host: 'localhost:3000', authorization: token && 'Bearer ' + token, 'x-mdc-contract-version': selectedVersion,
                'x-mdc-actor-id': 'untrusted', 'x-mdc-role': 'admin', 'x-mdc-tenant': providerB
            }
        }, res);
        return captured;
    };
    return { call, outbound };
}

test('trusted record access uses signed roles, the provider assignment and the authoritative offering parent', async () => {
    const { call, outbound } = fixtureRelay();
    const a = await tokenFor('a', 'provider');
    const b = await tokenFor('b', 'provider');
    const admin = await tokenFor('administrator', 'admin');

    assert.deepEqual((await call('GET', 'trusted-access', a)).data, {
        contract_version: version, enabled: true, provider_id: providerA, technical_admin: false, can_validate: true
    });
    const provider = await call('GET', 'providers/' + providerA, a);
    assert.equal(provider.data.provider_id, providerA);
    assert.equal(provider.headers.ETag, tag);
    assert.equal(provider.headers['Cache-Control'], 'private, no-store');
    assert.equal((await call('GET', 'providers/' + providerA + '/offerings', a)).data.offerings[0].offering_id, offeringA);
    assert.equal((await call('GET', 'offerings/' + offeringA, a)).headers.ETag, tag);
    const before = outbound.length;
    assert.equal((await call('GET', 'providers/' + providerB, a)).status, 403);
    assert.equal((await call('GET', 'providers/' + providerB + '/offerings', a)).status, 403);
    assert.equal(outbound.length, before);
    const foreign = await call('GET', 'offerings/' + offeringB, a);
    assert.equal(foreign.status, 403);
    assert.equal(foreign.data.provider_id, undefined);
    assert.equal(foreign.headers.ETag, undefined);
    assert.equal((await call('GET', 'offerings/' + offeringB, b)).data.provider_id, providerB);
    assert.equal((await call('GET', 'providers/' + providerB, admin)).data.provider_id, providerB);
    const declaredAdmin = await tokenFor('unassigned-admin', 'admin');
    assert.equal((await call('GET', 'providers/' + providerB, declaredAdmin)).status, 403);
    const actor = 'maasai-' + createHash('sha256')
        .update(issuer).update('\0').update('a').digest('hex');
    assert.equal(outbound[0].headers.get('x-mdc-actor-id'), actor);
    assert.equal(outbound[0].headers.has('x-mdc-role'), false);
    assert.equal(outbound[0].headers.has('x-mdc-tenant'), false);
    assert.equal(outbound[0].headers.get('authorization') === 'Bearer ' + bearer, true);
});

test('dry-run validation is confined to the assigned provider and retains restricted field errors', async () => {
    const { call, outbound } = fixtureRelay();
    const identity = await tokenFor('a', 'provider');
    const draft = { contract_version: version, provider_id: providerA, offerings: [{ offering_id: providerA + '_new_draft' }] };
    assert.deepEqual((await call('POST', 'provider-publication/validation', identity, draft)).data,
        { contract_version: version, valid: true });
    assert.equal((await call('POST', 'provider-publication/validation', identity, {
        ...draft, offerings: [{ offering_id: offeringB }]
    })).status, 403);
    const invalid = await call('POST', 'provider-publication/validation', identity, {
        ...draft, offerings: [{ ...draft.offerings[0], family_capabilities: { gear_quality: {} } }]
    });
    assert.equal(invalid.status, 400);
    assert.deepEqual(invalid.data.errors, [{ field: 'gear_quality' }]);
    assert(outbound.every((entry) => entry.method === 'GET' || entry.path === 'provider-publication/validation'));
});

test('revoked, missing, insufficient and anonymous identities fail before trusted transport', async () => {
    const { call, outbound } = fixtureRelay();
    const resource = 'providers/' + providerA;
    assert.equal((await call('GET', resource)).status, 401);
    for (const [subject, role] of [['revoked', 'provider'], ['unassigned', 'provider'], ['consumer', 'consumer'], ['administrator', 'provider']]) {
        assert.equal((await call('GET', resource, await tokenFor(subject, role))).status, 403);
    }
    const admin = await tokenFor('administrator', 'admin');
    for (const v of ['1.0', '2.0']) {
        for (const [method, operation] of [
            ['POST', 'provider-publication'], ['PATCH', resource], ['DELETE', resource],
            ['POST', resource + '/offerings'], ['PATCH', 'offerings/' + offeringA], ['DELETE', 'offerings/' + offeringA]
        ]) {
            const denied = await call(method, operation, admin, {}, v);
            assert.equal(denied.status, 403);
            assert.equal(denied.data.error.code, 'mdc_publication_disabled');
        }
    }
    assert.equal(outbound.length, 0);
});

test('weak offering revisions and a trusted-service outage fail closed', async () => {
    const identity = await tokenFor('a', 'provider');
    const operation = 'offerings/' + offeringA;
    assert.equal((await fixtureRelay({ weak: true }).call('GET', operation, identity)).status, 502);
    const failed = await fixtureRelay({ failing: true }).call('GET', operation, identity);
    assert.equal(failed.status, 503);
    assert.equal(failed.data.error.code, 'mdc_trusted_service_unavailable');
});
