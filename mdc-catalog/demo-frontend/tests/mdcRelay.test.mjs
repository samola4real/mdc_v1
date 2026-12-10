import { createHash } from 'node:crypto';
import { getDemoRolesFromKeycloak } from '../src/components/mdc/demoAuth.js';
import session from '../src/pages/api/mdc-local-session.js';
import assert from 'node:assert/strict';
import test from 'node:test';
import { exportJWK, generateKeyPair, SignJWT } from 'jose';
import route, { hasValidWriteIdentity, resolveEndpoint, verifyAccessRoles } from '../src/pages/api/mdc/[...path].js';
import { exactOffering, loadManagementSnapshot, strongEtag } from '../src/components/mdc/providerManagementFlow.js';
import { readBackRegistration } from '../src/components/mdc/providerRegistrationFlow.js';
import { formatSuitability } from '../src/components/mdc/searchResultFormatters.js';
import {
    buildProviderPatches, buildProviderPreviewPayload, emptyProviderForm, hydrateProviderForm
} from '../src/components/mdc/providerPayloadBuilder.js';

const providerId = 'precision_works';
const offeringId = providerId + '_primary';
const issuer = 'https://login.maasai-srv.cigip.upv.es/realms/MAASAI';
const audience = 'offline-mdc-relay-test';
const provider = {
    provider_id: providerId, provider_name: 'Test provider', country: 'Finland',
    custom_provider_fields: { description: 'Original note', external_reference: 'retained' },
    certifications: []
};
const offering = {
    offering_id: offeringId, offering_name: 'Test gears', provider_id: providerId,
    part_family: 'gear', service_category: 'precision_gears', support_status: 'confirmed',
    supported_part_types: [{ part_type: 'spur_gear', support_status: 'confirmed', source_type: 'provider_confirmed', confidence: 'declared' }],
    family_capabilities: {
        module: { min: 1, max: 4, source_type: 'provider_confirmed', confidence: 'declared', source_note: 'keep' },
        number_of_teeth: { max: 70 }
    },
    part_type_capabilities: { spur_gear: { face_width_mm: { max: 15 } } },
    generic_capabilities: { weight_kg: { max: 200 }, batch_size: { min: 2, max: 40 } },
    custom_offering_fields: { comment: 'remove', opaque: { facts: [1] }, other: 'keep' },
    custom_capability_fields: {}
};

test('discovery labels distinguish eligibility from unmet or unconfirmed requirements', () => {
    assert.equal(formatSuitability('full_match'), 'Eligible');
    assert.equal(formatSuitability('partial_match'), 'Requirements unmet');
    assert.equal(formatSuitability('unmatched'), 'Requirements unmet');
    assert.equal(formatSuitability('unknown_match'), 'Evidence incomplete');
});

test('registration uses the canonical envelope and typed evidence', () => {
    const body = buildProviderPreviewPayload({
        ...emptyProviderForm(), providerId, providerName: provider.provider_name, country: provider.country,
        description: 'Provider note', offeringId, offeringName: offering.offering_name,
        partFamily: 'gear', serviceCategory: 'precision_gears', partTypes: ['spur_gear'],
        materials: ['steel'], availableGrades: '42CrMo4', processes: ['hobbing'], weightMaxKg: 20,
        customOfferingFields: [{ name: 'custom_note', value: 'value' }]
    });
    const [created] = body.offerings;
    assert.equal(body.contract_version, '1.0');
    assert.equal(body.action, undefined);
    assert.equal(body.custom_provider_fields.description, 'Provider note');
    assert.equal(created.offering_id, offeringId);
    assert.deepEqual(created.supported_part_types, offering.supported_part_types);
    assert.deepEqual(created.generic_capabilities.materials[0].available_grades, ['42CrMo4']);
    assert.equal(created.generic_capabilities.processes[0].process, 'hobbing');
    assert.equal(created.custom_offering_fields.custom_note, 'value');
    assert.equal(created.generic_capabilities.weight_kg.max, 20);
});

test('unchanged state creates no PATCH and provider fields are independent', () => {
    const form = hydrateProviderForm(provider, offering);
    assert.deepEqual(buildProviderPatches(form, provider, offering), { provider: {}, offering: {} });
    const changes = buildProviderPatches({ ...form, providerName: 'Updated', description: '' }, provider, offering);
    assert.deepEqual(changes, { provider: { provider_name: 'Updated', custom_provider_fields: { external_reference: 'retained' } }, offering: {} });
});

test('a selected map replacement keeps untouched leaves, excludes identity, and removes a cleared leaf', () => {
    const form = hydrateProviderForm(provider, offering);
    const { offering: changed } = buildProviderPatches({ ...form, moduleMin: null, offeringName: 'Edited' }, provider, offering);
    assert.deepEqual(Object.keys(changed), ['offering_name', 'family_capabilities']);
    assert.deepEqual(changed.family_capabilities.module, {
        max: 4, source_type: 'provider_confirmed', confidence: 'declared', source_note: 'keep'
    });
    assert.deepEqual(changed.family_capabilities.number_of_teeth, offering.family_capabilities.number_of_teeth);
});

test('removing a custom field preserves opaque and sibling values', () => {
    const initial = hydrateProviderForm(provider, offering);
    const { offering: changed } = buildProviderPatches({
        ...initial, customOfferingFields: initial.customOfferingFields.filter((field) => field.name !== 'comment')
    }, provider, offering);
    assert.deepEqual(changed.custom_offering_fields, { opaque: { facts: [1] }, other: 'keep' });
});

test('relay verifies valid identities and rejects malformed routes and mismatched ownership', () => {
    assert.equal(resolveEndpoint(['demo', 'provider-publication', 'state'], 'POST'), null);
    assert.equal(resolveEndpoint(['providers', '../real'], 'PATCH'), null);
    assert.equal(resolveEndpoint(['providers', providerId, 'offerings', 'bad'], 'POST'), null);
    assert.equal(hasValidWriteIdentity(resolveEndpoint(['providers', 'tasowheel'], 'PATCH'), {}), true);
    assert.equal(hasValidWriteIdentity(resolveEndpoint(['offerings', 'precipart_precision_gears'], 'DELETE'), {}), true);
    assert.equal(hasValidWriteIdentity(resolveEndpoint(['providers', providerId, 'offerings'], 'POST'), { offering_id: 'other_company_thing' }), false);
    assert.equal(hasValidWriteIdentity(resolveEndpoint(['provider-publication'], 'POST'), {
        provider_id: providerId, offerings: [{ offering_id: offeringId }]
    }), true);
});

const { privateKey, publicKey } = await generateKeyPair('RS256');
const kid = 'mdc-relay-offline-test';
const fixture = (claims = {}, options = {}) => {
    const token = new SignJWT({
        azp: 'myClient', typ: 'Bearer',
        resource_access: { myClient: { roles: ['mdc_provider'] }, unrelated: { roles: ['admin'] } },
        ...claims
    }).setProtectedHeader({ alg: 'RS256', kid })
        .setIssuer(options.issuer || issuer).setSubject('offline-user').setExpirationTime(options.exp || '10m');
    if (options.audience !== null) token.setAudience(options.audience || audience);
    return token.sign(options.signer || privateKey);
};

test('offline signed fixtures enforce issuer, audience, expiry, signature, and authorized party', async () => {
    assert.deepEqual(await verifyAccessRoles(await fixture(), audience, 'client', publicKey), ['provider']);
    assert.deepEqual(await verifyAccessRoles(await fixture({ azp: 'unrelated' }), audience, 'client', publicKey), []);
    await assert.rejects(verifyAccessRoles(await fixture({}, { issuer: issuer + '/other' }), audience, 'client', publicKey));
    await assert.rejects(verifyAccessRoles(await fixture({}, { audience: 'unrelated' }), audience, 'client', publicKey));
    await assert.rejects(verifyAccessRoles(await fixture({}, { exp: 1 }), audience, 'client', publicKey));
    const other = await generateKeyPair('RS256');
    await assert.rejects(verifyAccessRoles(await fixture({}, { signer: other.privateKey }), audience, 'client', publicKey));
});

test('offline loopback session requires matching issuer UserInfo and uses only signed demo roles', async (t) => {
    const token = await fixture({ realm_access: { roles: ['consumer', 'ordinary-realm-role'] } }, { audience: null });
    const userInfo = t.mock.method(globalThis, 'fetch', async (url, options) => {
        assert.equal(String(url), issuer + '/protocol/openid-connect/userinfo');
        assert.equal(options.headers.Authorization === 'Bearer ' + token, true);
        assert.equal(options.cache, 'no-store');
        assert.equal(options.redirect, 'error');
        return Response.json({ sub: 'offline-user', realm_access: { roles: ['admin'] } });
    });
    assert.deepEqual(await verifyAccessRoles(token, undefined, undefined, publicKey), ['consumer', 'provider']);
    assert.deepEqual(await verifyAccessRoles(token, undefined, 'client', publicKey), ['provider']);
    assert.deepEqual(await verifyAccessRoles(token, undefined, 'realm', publicKey), ['consumer']);
    await assert.rejects(verifyAccessRoles(token, audience, 'client', publicKey));
    assert.deepEqual(await verifyAccessRoles(await fixture({ azp: 'unrelated' }), undefined, undefined, publicKey), []);
    assert.deepEqual(await verifyAccessRoles(await fixture({ typ: 'ID' }), undefined, undefined, publicKey), []);
    await assert.rejects(verifyAccessRoles(await fixture({}, { exp: 1 }), undefined, undefined, publicKey));
    assert.equal(userInfo.mock.callCount(), 3);
});

const invoke = async ({ method, path, authorization, body, extraHeaders, remoteAddress = '127.0.0.1' }) => {
    const reply = { statusCode: 200, headers: {}, data: null };
    const res = {
        setHeader(key, value) { reply.headers[key] = value; },
        status(status) { reply.statusCode = status; return this; },
        json(data) { reply.data = data; },
        end(data) { reply.data = JSON.parse(data); },
        set statusCode(status) { reply.statusCode = status; }
    };
    await route({
        method, body, query: { path }, socket: { remoteAddress },
        headers: { host: 'localhost:3000', authorization, ...extraHeaders }
    }, res);
    return reply;
};

test('the API rejects anonymous writes, non-loopback access, and unsupported methods', async () => {
    const path = ['providers', providerId];
    assert.equal((await invoke({ method: 'PATCH', path })).statusCode, 401);
    assert.equal((await invoke({ method: 'PATCH', path, remoteAddress: '192.0.2.5' })).statusCode, 403);
    assert.equal((await invoke({ method: 'GET', path, extraHeaders: { origin: 'https://other.example' } })).statusCode, 403);
    assert.equal((await invoke({ method: 'PUT', path })).statusCode, 405);
});

function useClientPolicy(t) {
    const config = { MDC_KEYCLOAK_AUDIENCE: audience, MDC_KEYCLOAK_ROLE_SOURCE: 'client' };
    const previous = Object.keys(config).map((key) => [key, process.env[key]]);
    t.after(() => previous.forEach(([key, value]) => {
        if (value === undefined) delete process.env[key];
        else process.env[key] = value;
    }));
    Object.assign(process.env, config);
}

test('standard relay denies every mutation for a signed Admin in both versions and gates trusted operations', async (t) => {
    useClientPolicy(t);
    const jwk = { ...await exportJWK(publicKey), kid, alg: 'RS256' };
    t.mock.method(globalThis, 'fetch', async (url) => {
        assert.equal(String(url), issuer + '/protocol/openid-connect/certs', 'Denied operations must stay local');
        return Response.json({ keys: [jwk] });
    });
    const authorization = 'Bearer ' + await fixture({ resource_access: { myClient: { roles: ['mdc_admin'] } } });
    const detailPaths = [['providers', providerId], ['providers', providerId, 'offerings'], ['offerings', offeringId]];
    const writes = [
        ['POST', ['provider-publication']],
        ['PATCH', detailPaths[0]], ['DELETE', detailPaths[0]], ['POST', detailPaths[1]],
        ['PATCH', detailPaths[2]], ['DELETE', detailPaths[2]]
    ];
    for (const version of ['1.0', '2.0']) {
        const extraHeaders = { 'x-mdc-contract-version': version, 'x-mdc-actor-id': 'untrusted', 'if-match': '"fixture"' };
        for (const [method, path] of writes) {
            const reply = await invoke({ method, path, authorization, body: {}, extraHeaders });
            assert.equal(reply.statusCode, 403);
            assert.equal(reply.data.error.code, 'mdc_publication_disabled');
            assert.equal(reply.data.contract_version, version);
        }
        for (const [method, path] of [['POST', ['provider-publication', 'validation']], ...detailPaths.map((path) => ['GET', path])]) {
            const reply = await invoke({ method, path, authorization, body: {}, extraHeaders });
            assert.equal(reply.statusCode, 503);
            assert.equal(reply.data.error.code, 'mdc_trusted_service_unavailable');
        }
    }
    const provider = 'Bearer ' + await fixture();
    const providerLookup = await invoke({ method: 'GET', path: detailPaths[0], authorization: provider,
        extraHeaders: { 'x-mdc-actor-id': 'pretend-provider-owner', 'x-mdc-actor-role': 'admin' } });
    assert.equal(providerLookup.statusCode, 403);
    assert.equal(providerLookup.data.error.code, 'mdc_provider_binding_required');
    const consumer = 'Bearer ' + await fixture({ resource_access: { myClient: { roles: ['consumer'] }, unrelated: { roles: ['admin'] } } });
    const consumerLookup = await invoke({ method: 'GET', path: detailPaths[2], authorization: consumer });
    assert.equal(consumerLookup.statusCode, 503);
    const consumerValidation = await invoke({ method: 'POST', path: ['provider-publication', 'validation'], authorization: consumer, body: {} });
    assert.equal(consumerValidation.statusCode, 403);
    assert.equal(consumerValidation.data.error.code, 'mdc_role_forbidden');
});

test('standard relay negotiates v1 and v2 on the pinned public reads and sends only the verified consumer identity', async (t) => {
    useClientPolicy(t);
    const jwk = { ...await exportJWK(publicKey), kid, alg: 'RS256' };
    const requests = [];
    let overrideVersion;
    t.mock.method(globalThis, 'fetch', async (url, options) => {
        if (String(url) === issuer + '/protocol/openid-connect/certs') return Response.json({ keys: [jwk] });
        requests.push({ url: String(url), options });
        return Response.json({ contract_version: overrideVersion ?? options.headers['X-MDC-Contract-Version'] ?? '1.0' },
            { headers: { ETag: '"upstream-tag"' } });
    });
    const authorization = 'Bearer ' + await fixture({ resource_access: { myClient: { roles: ['consumer'] } } });
    const path = ['service-discovery', 'search'];
    const incompatible = await invoke({ method: 'POST', path, body: { contract_version: '1.0' }, authorization,
        extraHeaders: { 'x-mdc-contract-version': '2.0' } });
    assert.equal(incompatible.statusCode, 400);
    assert.equal(requests.length, 0);
    for (const [declared, header] of [[undefined, undefined], ['1.0', '1.0'], ['2.0', undefined], [undefined, '2.0'], ['2.0', '2.0']]) {
        const body = { ...(declared && { contract_version: declared }), consumer_id: 'untrusted-browser-id' };
        const reply = await invoke({ method: 'POST', path, body, authorization,
            extraHeaders: { 'x-mdc-contract-version': header, 'x-mdc-actor-id': 'spoofed', cookie: 'fixture' } });
        assert.equal(reply.statusCode, 200);
        assert.equal(reply.headers.ETag, '"upstream-tag"');
        assert.equal(reply.headers['Cache-Control'], 'no-store');
        assert.match(reply.headers.Vary, /X-MDC-Contract-Version/);
        assert.equal(reply.data.contract_version, header ?? declared ?? '1.0');
    }
    const expected = 'maasai-' + createHash('sha256').update(issuer).update('\0').update('offline-user').digest('hex');
    assert.equal(requests.length, 5);
    for (const { url, options } of requests) {
        assert.equal(url, 'https://maasai-mdc-v1.vercel.app/api/service-discovery/search');
        assert.equal(JSON.parse(options.body).consumer_id, expected);
        assert.equal(options.cache, 'no-store');
        assert.equal(options.redirect, 'error');
        const outgoing = new Headers(options.headers);
        assert.equal(outgoing.has('authorization'), false);
        assert.equal(outgoing.has('x-mdc-actor-id'), false);
        assert.equal(outgoing.has('cookie'), false);
    }
    overrideVersion = '1.0';
    const mismatch = await invoke({ method: 'GET', path: ['catalog', 'filters'], authorization,
        extraHeaders: { 'x-mdc-contract-version': '2.0' } });
    assert.equal(mismatch.statusCode, 502);
    assert.equal(mismatch.data.error.code, 'mdc_response_unavailable');
});

test('standard-build enrollment endpoint stays disabled even with the synthetic runtime switch set', async (t) => {
    const name = 'MDC_LOCAL_DEMO_ENABLED';
    const previous = process.env[name];
    t.after(() => {
        if (previous === undefined) delete process.env[name];
        else process.env[name] = previous;
    });
    process.env[name] = 'True';
    let status;
    const res = {
        setHeader() {},
        status(code) { status = code; return this; },
        end() {}
    };
    for (const method of ['GET', 'POST', 'DELETE']) {
        await session({ method, headers: {}, socket: {} }, res);
        assert.equal(status, 404);
    }
    assert.equal((await invoke({ method: 'GET', path: ['catalog', 'filters'] })).statusCode, 401);
});

test('MDC role display only recognizes the designated Keycloak client and realm role claims', () => {
    const auth = { clientId: 'myClient', tokenParsed: {
        realm_access: { roles: ['maas_consumer', 'constructor'] },
        resource_access: { myClient: { roles: ['mdc_provider'] }, unrelated: { roles: ['admin'] } }
    } };
    assert.deepEqual(getDemoRolesFromKeycloak(auth, ['admin']), ['consumer', 'provider']);
    assert.deepEqual(getDemoRolesFromKeycloak(null, ['admin']), []);
    assert.deepEqual(getDemoRolesFromKeycloak({ clientId: 'myClient' }, ['admin']), []);
});

test('management helpers keep strong resource ETags and reject weak and missing preconditions', async () => {
    const providerTag = '"provider-revision"';
    let offeringTag = '"offering-revision"';
    const services = {
        getProvider: async () => ({ data: provider, etag: providerTag }),
        listProviderOfferings: async () => ({ provider_id: providerId, offerings: [offering] }),
        getOffering: async () => ({ data: offering, etag: offeringTag })
    };
    const readBack = await readBackRegistration({ providerId, offeringId }, services);
    assert.equal(readBack.kind, 'matching');
    const reloaded = await loadManagementSnapshot(providerId, offeringId, services);
    for (const { provider: p, offering: o } of [readBack.snapshot, reloaded]) {
        assert.equal(p.etag, providerTag);
        assert.equal(o.etag, offeringTag);
        assert.equal(o.data.offering_id, offeringId);
    }
    assert.equal((await exactOffering(providerId, offeringId, services)).etag, offeringTag);
    for (const tag of ['W/"weak"', null]) {
        offeringTag = tag;
        const resource = await exactOffering(providerId, offeringId, services);
        assert.equal(resource.etag, tag);
        assert.equal(strongEtag(resource.etag), false);
    }
});

test('offline default relay verifies session before forwarding and fails closed on issuer errors', async (t) => {
    const jwk = { ...await exportJWK(publicKey), kid, alg: 'RS256' };
    const keys = ['MDC_KEYCLOAK_AUDIENCE', 'MDC_KEYCLOAK_ROLE_SOURCE', 'MDC_VERCEL_PROTECTION_BYPASS'];
    const previous = keys.map((name) => process.env[name]);
    t.after(() => keys.forEach((name, i) => {
        if (previous[i] === undefined) delete process.env[name];
        else process.env[name] = previous[i];
    }));
    delete process.env.MDC_KEYCLOAK_AUDIENCE;
    delete process.env.MDC_KEYCLOAK_ROLE_SOURCE;
    process.env.MDC_VERCEL_PROTECTION_BYPASS = 'offline-fixture-only';
    let userInfoStatus = 200;
    let userInfoSubject = 'offline-user';
    const forwarded = [];
    t.mock.method(globalThis, 'fetch', async (url, options) => {
        if (String(url) === issuer + '/protocol/openid-connect/certs') return Response.json({ keys: [jwk] });
        if (String(url) === issuer + '/protocol/openid-connect/userinfo') {
            return Response.json({ sub: userInfoSubject }, { status: userInfoStatus });
        }
        forwarded.push({ url, options });
        return Response.json({ contract_version: '1.0', status: 'ok' });
    });
    const provider = 'Bearer ' + await fixture({}, { audience: null });
    const health = { method: 'GET', path: ['health'], authorization: provider, extraHeaders: { 'x-mdc-actor-id': 'offline-actor' } };
    assert.equal((await invoke(health)).statusCode, 200);
    assert.equal(forwarded.length, 1);
    assert.equal(forwarded[0].url, 'https://maasai-mdc-v1.vercel.app/api/health');
    assert.equal(forwarded[0].options.headers.Authorization, undefined);
    assert.equal(forwarded[0].options.headers['x-mdc-actor-id'], undefined);

    const consumer = 'Bearer ' + await fixture({
        realm_access: { roles: ['consumer'] },
        resource_access: { unrelated: { roles: ['admin'] } }
    }, { audience: null });
    const denial = await invoke({
        method: 'POST', path: ['provider-publication'], authorization: consumer, body: {},
        extraHeaders: { 'x-mdc-role': 'admin' }
    });
    assert.equal(denial.statusCode, 403);
    assert.equal(denial.data.error.code, 'mdc_role_forbidden');
    assert.equal(forwarded.length, 1);

    userInfoSubject = 'different-user';
    assert.equal((await invoke(health)).statusCode, 401);
    userInfoStatus = 401;
    assert.equal((await invoke(health)).statusCode, 401);
    userInfoStatus = 503;
    assert.equal((await invoke(health)).statusCode, 503);
    assert.equal(forwarded.length, 1);
});

test('catalogue identity lengths and format are neutral across current and historical records', async () => {
    const { isProviderId, isOfferingId } = await import('../src/services/mdc/identity.js');
    for (const id of ['precision_works', 'tasowheel', 'precipart', 'mdc_stage1b_previous_provider', 'a', 'a'.repeat(255)]) {
        assert.equal(isProviderId(id), true);
        assert.equal(isOfferingId(id + '_gears', id), true);
    }
    for (const id of [null, '', 'Uppercase', 'with-dash', 'two__underscores', '_start', 'end_', 'a\n', 'a'.repeat(256)]) {
        assert.equal(isProviderId(id), false);
        assert.equal(isOfferingId('precision_works_gears', id ?? ''), false);
    }
    assert.equal(isOfferingId('a_' + 'b'.repeat(510), 'a'), true);
    assert.equal(isOfferingId('a_' + 'b'.repeat(511), 'a'), false);
    assert.equal(isOfferingId('tasowheel_precision_gears', 'precision_works'), false);
});

test('hosted relay pins HTTPS origin and requires an explicit signed Keycloak policy', async (t) => {
    const env = {
        VERCEL: '1', VERCEL_URL: 'mdc-frontend-build.vercel.app', MDC_HOSTED_ORIGIN: undefined,
        MDC_KEYCLOAK_AUDIENCE: undefined, MDC_KEYCLOAK_ROLE_SOURCE: undefined
    };
    for (const [name, value] of Object.entries(env)) {
        const previous = process.env[name];
        t.after(() => {
            if (previous === undefined) delete process.env[name];
            else process.env[name] = previous;
        });
        if (value === undefined) delete process.env[name];
        else process.env[name] = value;
    }
    const host = env.VERCEL_URL;
    const origin = 'https://' + host;
    const headers = { host, origin, 'x-forwarded-proto': 'https' };
    const call = (options = {}) => invoke({
        method: 'GET', path: ['health'], remoteAddress: '192.0.2.5', ...options,
        extraHeaders: { ...headers, ...options.extraHeaders }
    });
    const check = async (options, status, code) => {
        const result = await call(options);
        assert.equal(result.statusCode, status);
        if (code) assert.equal(result.data.error.code, code);
    };
    const jwk = { ...await exportJWK(publicKey), kid, alg: 'RS256' };
    let reads = 0;
    t.mock.method(globalThis, 'fetch', async (url, options) => {
        if (String(url) === issuer + '/protocol/openid-connect/certs') return Response.json({ keys: [jwk] });
        assert.equal(String(url), 'https://maasai-mdc-v1.vercel.app/api/health');
        assert.equal(new Headers(options.headers).has('authorization'), false);
        reads += 1;
        return Response.json({ contract_version: '1.0' });
    });
    const authorization = 'Bearer ' + await fixture();
    await check({}, 401, 'keycloak_token_required');
    await check({ extraHeaders: { origin: 'https://other.example' } }, 403, 'mdc_origin_forbidden');
    await check({ extraHeaders: { host: 'another.vercel.app' } }, 403, 'mdc_origin_forbidden');
    await check({ extraHeaders: { 'x-forwarded-proto': 'http' } }, 403, 'mdc_origin_forbidden');
    await check({ path: ['unlisted'] }, 404, 'mdc_route_not_found');
    await check({ authorization }, 503, 'identity_configuration_required');
    process.env.MDC_KEYCLOAK_AUDIENCE = audience;
    await check({ authorization }, 503, 'identity_configuration_required');
    process.env.MDC_KEYCLOAK_ROLE_SOURCE = 'client';
    await check({ authorization: 'Bearer a.b.c' }, 401, 'invalid_keycloak_token');
    await check({ authorization: 'Bearer ' + await fixture({}, { audience: 'other' }) }, 401, 'invalid_keycloak_token');
    await check({ authorization, method: 'DELETE', path: ['providers', providerId] }, 403, 'mdc_role_forbidden');
    assert.equal(reads, 0);
    await check({ authorization }, 200);
    assert.equal(reads, 1);
});
