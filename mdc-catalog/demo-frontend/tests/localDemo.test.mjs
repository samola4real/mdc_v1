import assert from 'node:assert/strict';
import test from 'node:test';
import { canAccessRoute } from '../src/config/routes.js';
import { demoOperationAllowed, demoRequestAllowed } from '../src/services/mdc/localDemoServer.js';
import { checkReceipt, checkRegistry, offeringPatch, receiptFeedback, searchBody } from '../src/components/mdc/localDemoModels.js';

test('demo ingress requires the exact peer, host, non-hosted profile and browser origin', () => {
    const env = {
        MDC_LOCAL_DEMO_ENABLED: 'True', MDC_LOCAL_DEMO_ORIGIN: 'http://localhost:3000',
        MDC_LOCAL_DEMO_BACKEND_URL: 'http://mdc20f-backend:8000', MDC_LOCAL_DEMO_INGRESS_IPV4: '172.26.0.2'
    };
    const request = { method: 'POST', socket: { remoteAddress: '::ffff:172.26.0.2' },
        headers: { host: 'localhost:3000', origin: 'http://localhost:3000' } };
    assert.equal(demoRequestAllowed(request, env), true);
    assert.equal(demoRequestAllowed(request, { ...env, VERCEL: '1' }), false);
    assert.equal(demoRequestAllowed(request, { ...env, MDC_LOCAL_DEMO_BACKEND_URL: 'https://example.invalid' }), false);
    assert.equal(demoRequestAllowed({ ...request, headers: { host: 'localhost:3000' } }, env), false);
    assert.equal(demoRequestAllowed({ ...request, socket: { remoteAddress: '172.26.0.3' } }, env), false);
});

test('a provider can edit its child and cannot edit another owner or obtain administrative access', () => {
    const child = { path: 'offerings/demo20f_brackets_a', resource: 'offering', id: 'demo20f_brackets_a' };
    const own = { path: 'providers/demo20f_brackets', resource: 'provider', id: 'demo20f_brackets' };
    assert.equal(demoOperationAllowed('provider', child, 'PATCH', {}, 'demo20f_brackets'), true);
    assert.equal(demoOperationAllowed('provider', child, 'PATCH', {}, 'other'), false);
    assert.equal(demoOperationAllowed('admin', child, 'DELETE', {}, undefined), false);
    assert.equal(demoOperationAllowed('provider', child, 'DELETE', {}, 'demo20f_brackets'), false);
    assert.equal(demoOperationAllowed('consumer', own, 'PATCH', {}), false);
    assert.equal(demoOperationAllowed('provider', own, 'PATCH', { status: 'suspended' }), false);
    assert.equal(demoOperationAllowed('admin', own, 'PATCH', { status: 'suspended' }), true);
});

const registry = {
    contract_version: '2.0', registry_version: '2.0-gear-quality-restricted', gear_quality_standards: [],
    part_types: [{ value: 'bracket', part_family: 'metal_part' }],
    part_families: [{ value: 'metal_part' }],
    service_categories: [{ part_family: 'metal_part', value: 'precision_metal_parts' }],
    family_profiles: { metal_part: { fields: [] } },
    part_type_profiles: { bracket: { fields: ['number_of_holes', 'horizontal_flange_length_mm'] } },
    generic_profiles: { consumer: ['certifications'], provider: [] },
    field_definitions: Object.fromEntries(['number_of_holes', 'horizontal_flange_length_mm', 'certifications'].map(
        (key) => [key, { consumer: {}, provider: {} }]))
};

test('registry-driven strict request preserves an exact zero and omits unsupported sections and policy fields', () => {
    assert.equal(checkRegistry(registry), registry);
    assert.throws(() => checkRegistry({ ...registry, gear_quality_standards: ['DIN'] }));
    const body = searchBody(registry, {
        family: 'metal_part', type: 'bracket', typeFields: { number_of_holes: { exact: 0 }, gear_quality: {} },
        genericFields: { certifications: ['AS9100_D'] },
    }, 'consumer', 'test-request');
    assert.deepEqual(body.requirements, {
        part_type_specifications: { number_of_holes: { exact: 0 } }, generic_requirements: { certifications: ['AS9100_D'] }
    });
    assert.equal(Object.hasOwn(body, 'match_policy'), false);
});

test('offering edit sends sparse v2 scopes without deleting hidden evidence', () => {
    const model = {
        offering_id: 'p_o', offering_name: 'Bracket', part_family: 'metal_part', types: ['bracket'], is_active: true,
        family_capabilities: { gear_quality: { standard: 'DIN' } },
        part_type_capabilities: { bracket: { horizontal_flange_length_mm: { min: 10, max: 140 } } }
    };
    const updated = { ...model, part_type_capabilities: { bracket: { horizontal_flange_length_mm: { min: 10, max: 180 } } } };
    assert.deepEqual(offeringPatch(registry, model, updated), {
        part_type_capabilities: { bracket: { horizontal_flange_length_mm: { min: 10, max: 180 } } }
    });
});

test('completed receipts require correct identity and strong ETag; pending and stale errors block replay', () => {
    const response = { status: 201, etag: '"fresh"', data: { contract_version: '2.0', status: 'completed', provider_id: 'p', offering_ids: ['p_o'] } };
    const check = { status: 201, providerId: 'p', offeringId: 'p_o', registration: true };
    assert.equal(checkReceipt(response, check).status, 'completed');
    assert.throws(() => checkReceipt({ ...response, etag: 'W/"weak"' }, check));
    const feedback = receiptFeedback({ status: 503, code: 'catalogue_publication_incomplete',
        receipt: { status: 'publication_pending', provider_id: 'p', offering_id: 'p_o' } });
    assert.equal(feedback.locked, true);
    assert.match(feedback.message, /Saved\. Semantic publication is pending\./);
    assert.equal(receiptFeedback({ status: 412 }).locked, true);
    assert.equal(receiptFeedback({ status: 503, code: 'catalogue_publication_unavailable' }).locked, false);
});

test('signed-out local visitors can reach enrollment without opening workflow or default routes', () => {
    const guest = { authenticated: false, localDemo: true };
    assert.equal(canAccessRoute('/demo', guest), true);
    for (const route of ['/demo/provider', '/demo/consumer-search', '/demo/admin-audit', '/workspace/designer']) {
        assert.equal(canAccessRoute(route, guest), false);
    }
    assert.equal(canAccessRoute('/demo', { ...guest, localDemo: false }), false);
    assert.equal(canAccessRoute('/demo', { authenticated: false }), false);
});
