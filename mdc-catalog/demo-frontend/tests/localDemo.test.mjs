import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { jsPDF } from 'jspdf';
import { buildOfferingPdf } from '../src/components/mdc/offeringPdf.js';
import { canAccessRoute } from '../src/config/routes.js';
import { demoOperationAllowed, demoRequestAllowed } from '../src/services/mdc/localDemoServer.js';
import { checkReceipt, checkRegistry, fieldTitle, offeringPatch, receiptFeedback, requirementErrors, searchBody } from '../src/components/mdc/localDemoModels.js';
import { capabilitySections, comparisonRows } from '../src/components/mdc/localDemoPresentation.js';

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

test('local labels retain the registry unit and dimensional validation rejects conflicting or inverted values', () => {
    const catalogue = { field_definitions: {
        surface_finish_ra_um: { label: 'Surface finish ra um', unit: 'µm' },
        weight_kg: { label: 'Weight kg', unit: 'kg/component' },
        bounding_box_mm: { label: 'Bounding box', consumer: { input_shape: 'composite_dimensions' } },
        length_mm: { label: 'Length', unit: 'mm', minimum_value_exclusive: 0 },
        holes: { label: 'Number of holes', minimum_value: 0 }
    } };
    assert.equal(fieldTitle(catalogue, 'surface_finish_ra_um'), 'Surface finish Ra (µm)');
    assert.equal(fieldTitle(catalogue, 'weight_kg'), 'Weight (kg/component)');
    assert.match(requirementErrors(catalogue, { bounding_box_mm: { length_mm: { min: 60, max: 40 } } })[0],
        /Bounding box Length: minimum must be less than or equal to maximum/);
    assert.match(requirementErrors(catalogue, { length_mm: { exact: 45, max: 50 } })[0], /either an exact value or a range/);
    assert.match(requirementErrors(catalogue, { length_mm: { exact: 0 } })[0], /greater than 0/);
    assert.deepEqual(requirementErrors(catalogue, { holes: { exact: 0 }, length_mm: { min: 2 } }), []);
});

test('Option B comparison keeps provider and offering evidence scoped and shows missing projections plainly', () => {
    const catalogue = {
        field_definitions: {
            module: { label: 'Module', unit: 'mm' },
            delivery: { label: 'Delivery', unit: 'weeks' },
            certifications: { label: 'Certifications' },
            weight_kg: { label: 'Weight kg', unit: 'kg/component' }
        },
        certifications: [{ value: 'ISO9001_2015', label: 'ISO 9001:2015' }, { value: 'AS9100_D', label: 'AS9100D' }]
    };
    const request = { part_type: 'spur_gear', requirements: {
        part_family_specifications: { module: { exact: 4 } },
        generic_requirements: { delivery: { max_weeks: 6 }, certifications: ['AS9100_D', 'ISO9001_2015'], weight_kg: 15 }
    } };
    const result = {
        family_capabilities: { module: { min: 1, max: 8 }, gear_quality: { standard: 'DIN' } },
        generic_capabilities: { lead_time_weeks: { min: 2, max: 6 }, certifications: [{ code: 'AS9100_D' }] },
        certifications: [{ code: 'ISO9001_2015' }]
    };
    const rows = comparisonRows(catalogue, request, result);
    assert.deepEqual(rows.map(({ label, requested, provided, unit, status }) => [label, requested, provided, unit, status]), [
        ['Module', '4', '1–8', 'mm', 'Eligible'],
        ['Delivery', '≤ 6', '2–6', 'weeks', 'Eligible'],
        ['Certifications', 'AS9100D, ISO 9001:2015', 'ISO 9001:2015, AS9100D', undefined, 'Eligible'],
        ['Weight', '15', 'Not shown in the result', 'kg/component', 'Evidence not shown']
    ]);
    assert(!JSON.stringify(capabilitySections(catalogue, result, ['spur_gear'])).includes('DIN'));
});

const processRegistry = {
    field_definitions: { processes: { label: 'Manufacturing processes' } },
    processes: ['Machining', 'Hobbing', 'Turning', 'Milling'].map((label) => ({ value: label.toLowerCase(), label })),
    process_delivery_modes: [
        { value: 'unspecified', label: 'Not specified' },
        { value: 'in_house', label: 'In-house' },
        { value: 'subcontracted', label: 'Subcontracted' }
    ]
};
const processProjection = {
    generic_capabilities: { processes: [
        { process: 'machining', delivery_mode: 'unspecified' },
        { process: 'hobbing', delivery_mode: 'in_house' },
        { process: 'turning', delivery_mode: 'subcontracted' },
        { process: 'milling' }
    ] }
};

test('offering capability and comparison labels omit unspecified process modes without changing evidence', () => {
    const before = structuredClone(processProjection);
    const expected = 'Machining, Hobbing (In-house), Turning (Subcontracted), Milling';
    const sections = capabilitySections(processRegistry, processProjection, []);
    const request = { requirements: { generic_requirements: { processes: ['machining'] } } };

    assert.equal(sections[0].rows[0].value, expected);
    assert.equal(comparisonRows(processRegistry, request, processProjection)[0].provided, expected);
    assert.deepEqual(processProjection, before);
});

test('the v2 PDF renders the shared process labels and retains explicit delivery modes', () => {
    const font = readFileSync(new URL('../public/layout/fonts/offering-pdf/DejaVuSans.ttf', import.meta.url)).toString('base64');
    const sections = capabilitySections(processRegistry, processProjection, []);
    const written = [];
    const event = ['preProcessText', ({ text }) => written.push(...[text].flat())];
    jsPDF.API.events.push(event);
    try {
        const pdf = buildOfferingPdf({ providerName: 'Example Provider', offeringName: 'Example Offering', sections }, [], font);
        assert.match(Buffer.from(pdf.output('arraybuffer')).toString('ascii', 0, 5), /^%PDF-/);
    } finally {
        jsPDF.API.events.splice(jsPDF.API.events.indexOf(event), 1);
    }
    const rendered = written.join(' ');
    assert.match(rendered, /Machining, Hobbing \(In-house\), Turning \(Subcontracted\), Milling/);
    assert.doesNotMatch(rendered, /Not specified/);
});
