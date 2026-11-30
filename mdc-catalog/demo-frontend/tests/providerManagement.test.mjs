import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import {
    buildAddedOffering, buildOfferingEdit, buildProviderEdit, catalogueLabel, editorDirty, offeringEditor,
    providerEditor, retainedPartDraft
} from '../src/components/mdc/providerManagementDraft.js';
import {
    acceptParentRevision, afterVerifiedOfferingDeletion, canResumeDeletion, confirmDeletionText, deletionRequest,
    exactOffering, executeManagementWrite, isOfferingRowForProvider, loadManagementSnapshot, observeManagementTarget,
    observedWrite, strongEtag, writeRecovery
} from '../src/components/mdc/providerManagementFlow.js';
import { actionToastMessage, managementFeedback, registrationFeedback } from '../src/components/mdc/providerActionFeedback.js';
import { emptyRegistrationForm } from '../src/components/mdc/providerRegistrationPayload.js';

const providerId = 'precision_works';
const offeringId = providerId + '_roller';
const alternateId = providerId + '_alternate';
const family = 'metal_part';
const options = (...items) => items.map(([value, label]) => ({ value, label }));
const filters = {
    partFamilies: options(['metal_part', 'Metal part'], ['gear', 'Gear'], ['shaft', 'Shaft']),
    serviceCategories: options(['precision_metal_parts', 'Precision metal parts']),
    serviceCategoryByFamily: { metal_part: 'precision_metal_parts', gear: 'precision_gears', shaft: 'precision_shafts' },
    partTypes: { metal_part: options(['block', 'Block'], ['roller', 'Roller'], ['plate', 'Plate']), gear: [], shaft: [] },
    certifications: options(['ISO9001_2015', 'ISO 9001:2015'], ['ISO14001_2015', 'ISO 14001:2015']),
    materials: options(['steel', 'Steel'], ['aluminum', 'Aluminum']),
    processes: options(['milling', 'Milling'], ['turning', 'Turning'])
};
const evidence = { source_type: 'provider_confirmed', confidence: 'declared' };
const source = { ...evidence, source_note: 'Fixture source' };
const part = (part_type, support_status = 'confirmed') => ({ part_type, support_status, ...source });
const provider = () => ({
    provider_id: providerId, provider_name: 'Example provider', country: 'Finland', status: 'draft',
    certifications: [{ code: 'ISO9001_2015', ...source }],
    publication_metadata: { ...evidence, fixture: 'retain' },
    custom_provider_fields: { description: 'Example description', additional_certifications: ['Fixture certification'], opaque: { version: 3 } },
    offerings: [{ offering_id: offeringId }]
});
const offering = () => ({
    offering_id: offeringId, provider_id: providerId, offering_name: 'Example metal offering', service_category: 'precision_metal_parts',
    part_family: family, support_status: 'confirmed', is_active: true,
    supported_part_types: [part('block'), part('roller'), part('plate', 'candidate_requiring_confirmation')],
    family_capabilities: {},
    part_type_capabilities: {
        block: { bounding_box_mm: { length_mm: { min: 12, max: 80, ...source }, width_mm: { max: 40, ...evidence } } },
        roller: { outer_diameter_mm: { max: 65, ...source } }
    },
    generic_capabilities: {
        materials: [
            { material: 'steel', available_grades: ['42CrMo4, normalized', 'S355', 'S355'], ...source },
            { material: 'aluminum', available_grades: ['6061'], ...source }
        ],
        processes: [{ process: 'milling', delivery_mode: 'in_house', ...evidence }],
        lead_time_weeks: { min: 2, max: 6, ...source },
        surface_finish_ra_um: { max: 3.2, ...source }
    },
    custom_offering_fields: {
        production_mode: 'Repeat', industries_served: ['Engineering, design'], other_service_information: 'Contact first',
        Reference: 'X1', OpaqueService: { value: false, revision: 2 }
    },
    custom_capability_fields: {
        tolerance: '0.05 mm', surface_finish: 'Ra 1.6 µm', quality_tolerance_standard: 'ISO 286', tolerance_class_fit: 'H7',
        additional_materials: [{ name: 'Fixture alloy', available_grades: ['Variant A, heat treated'], retained: 'source' }],
        additional_processes: ['Fixture process'], notes: 'Fixture notes',
        Inspection: { value: 'First lot', unit: 'per lot', notes: 'Ask', internal: { fixture: 'preserve' } },
        OpaqueTechnical: [1, 2]
    }
});
const resource = (data, etag = '"old-revision"') => ({ data, etag });
const edit = (editor, changes) => ({ ...editor, draft: { ...editor.draft, ...changes } });

test('saved Task 08 shapes hydrate with no initial edits and catalogue labels are human-readable', () => {
    const company = providerEditor(resource(provider()));
    const offer = offeringEditor(resource(offering()));
    assert.equal(company.draft.description, 'Example description');
    assert.deepEqual(company.draft.otherCertifications.map(({ name }) => name), ['Fixture certification']);
    assert.equal(offer.draft.serviceCategory, 'precision_metal_parts');
    assert.equal(catalogueLabel(filters.serviceCategories, offer.draft.serviceCategory), 'Precision metal parts');
    assert.equal(catalogueLabel([], 'saved_code'), 'Saved code');
    assert.equal(offer.draft.partTypeStatuses.plate, 'candidate_requiring_confirmation');
    assert.equal(offer.draft.partMeasurements.block.maxLengthMm, 80);
    assert.equal(offer.draft.partMeasurements.roller.maxDiameterMm, 65);
    assert.equal(offer.draft.materialGrades.steel, '42CrMo4, normalized\nS355\nS355');
    assert.equal(offer.draft.materialGrades.aluminum, '6061');
    assert.equal(offer.draft.additionalMaterials[0].grades, 'Variant A, heat treated');
    assert.equal(offer.draft.industriesServed, 'Engineering, design');
    assert.deepEqual(offer.draft.familyDetails, {
        tolerance: '0.05 mm', surfaceFinish: 'Ra 1.6 µm', qualityToleranceStandard: 'ISO 286', toleranceClassFit: 'H7'
    });
    assert.deepEqual(offer.draft.savedSpecifications, [{ label: 'Saved numeric surface finish', value: 'max 3.2 µm Ra' }]);
    assert.equal(editorDirty(company), false);
    assert.equal(editorDirty(offer), false);
    assert.deepEqual(buildProviderEdit(company, filters), { patch: {}, errors: {} });
    assert.deepEqual(buildOfferingEdit(offer, filters), { patch: {}, errors: {} });
});

test('provider and offering patches exclude immutable fields and preserve untouched records and metadata', () => {
    const company = provider();
    const providerPatch = buildProviderEdit(edit(providerEditor(resource(company)), {
        providerName: 'Improved name', providerId: 'other', description: 'Updated description',
        certifications: ['ISO9001_2015', 'ISO14001_2015']
    }), filters);
    assert.deepEqual(providerPatch, { errors: {}, patch: {
        provider_name: 'Improved name', certifications: [...company.certifications, { code: 'ISO14001_2015', ...evidence }],
        custom_provider_fields: { ...company.custom_provider_fields, description: 'Updated description' }
    } });

    const saved = offering();
    const editor = offeringEditor(resource(saved));
    const draft = edit(editor, {
        offeringId: alternateId, partFamily: 'gear', serviceCategory: 'precision_gears', offeringName: 'Improved offering',
        supportStatus: 'unknown', partMeasurements: { ...editor.draft.partMeasurements, block: { ...editor.draft.partMeasurements.block, maxLengthMm: 105 } },
        materialGrades: { ...editor.draft.materialGrades, steel: editor.draft.materialGrades.steel + '\nA36' },
        processes: [...editor.draft.processes, 'turning']
    });
    const { patch, errors } = buildOfferingEdit(draft, filters);
    assert.deepEqual(errors, {});
    assert.deepEqual(Object.keys(patch).sort(), ['generic_capabilities', 'offering_name', 'part_type_capabilities', 'support_status']);
    assert.deepEqual(patch.part_type_capabilities.block.bounding_box_mm.length_mm, { min: 12, max: 105, ...source });
    assert.deepEqual(patch.part_type_capabilities.roller, saved.part_type_capabilities.roller);
    assert.deepEqual(patch.generic_capabilities.materials[0], {
        ...saved.generic_capabilities.materials[0], available_grades: ['42CrMo4, normalized', 'S355', 'S355', 'A36']
    });
    assert.deepEqual(patch.generic_capabilities.materials[1], saved.generic_capabilities.materials[1]);
    assert.deepEqual(patch.generic_capabilities.processes, [
        saved.generic_capabilities.processes[0], { process: 'turning', delivery_mode: 'unspecified', ...evidence }
    ]);
    assert.deepEqual(patch.generic_capabilities.surface_finish_ra_um, saved.generic_capabilities.surface_finish_ra_um);
});

test('editing a saved spline point emits exact while preserving untouched scoped data', () => {
    const saved = {
        ...offering(), part_family: 'shaft', service_category: 'precision_shafts',
        supported_part_types: [part('plain_shaft'), part('splined_shaft')],
        part_type_capabilities: {
            plain_shaft: { principal_diameter_mm: { exact: 12, ...source } },
            splined_shaft: { spline_module: { value: 2, ...source }, spline_length_mm: { max: 80, ...source } }
        }
    };
    const old = offeringEditor(resource(saved));
    assert.equal(old.draft.partMeasurements.splined_shaft.splineModule, 2);
    assert.deepEqual(buildOfferingEdit(old, filters).patch, {});
    assert.deepEqual(buildOfferingEdit(edit(old, { offeringName: 'Renamed' }), filters).patch, {
        offering_name: 'Renamed'
    });
    const withModule = (editor, splineModule) => edit(editor, {
        partMeasurements: { ...editor.draft.partMeasurements, splined_shaft: { splineModule } }
    });
    const { patch, errors } = buildOfferingEdit(withModule(old, 2.25), filters);
    assert.deepEqual(errors, {});
    assert.deepEqual(patch, { part_type_capabilities: {
        ...saved.part_type_capabilities, splined_shaft: {
            ...saved.part_type_capabilities.splined_shaft, spline_module: { exact: 2.25, ...source }
        }
    } });
    const canonical = offeringEditor(resource({ ...saved, ...patch }));
    assert.equal(canonical.draft.partMeasurements.splined_shaft.splineModule, 2.25);
    assert.equal(buildOfferingEdit(withModule(canonical, 3), filters).patch
        .part_type_capabilities.splined_shaft.spline_module.exact, 3);

    const ranged = offeringEditor(resource({
        ...saved,
        part_type_capabilities: { splined_shaft: { spline_module: { min: 0.3, max: 10, ...source } } }
    }));
    assert(Object.hasOwn(ranged.locked, 'partMeasurements.splined_shaft.splineModule'));
    const refused = buildOfferingEdit(withModule(ranged, 2), filters);
    assert.deepEqual(refused.patch, {});
    assert(Object.hasOwn(refused.errors, 'partMeasurements.splined_shaft.splineModule'));
});

test('type and material removal changes only selected records and reselection restores their own draft', () => {
    const saved = offering();
    const editor = offeringEditor(resource(saved));
    const form = retainedPartDraft(editor.draft, ['roller', 'plate']);
    const omitted = { ...form, materials: ['aluminum'] };
    const removed = buildOfferingEdit({ ...editor, draft: omitted }, filters).patch;
    assert.deepEqual(removed.supported_part_types, [part('roller'), part('plate', 'candidate_requiring_confirmation')]);
    assert.deepEqual(removed.part_type_capabilities, { roller: saved.part_type_capabilities.roller });
    assert.deepEqual(removed.generic_capabilities.materials, [saved.generic_capabilities.materials[1]]);
    const restored = retainedPartDraft({ ...omitted, materials: ['aluminum', 'steel'] }, ['roller', 'plate', 'block']);
    assert.deepEqual(restored.partTypes, editor.initial.partTypes);
    assert.deepEqual(buildOfferingEdit({ ...editor, draft: restored }, filters).patch, {});
    const newType = retainedPartDraft({ ...restored, partTypeStatuses: {}, supportStatus: 'unknown' }, ['roller']);
    assert.equal(newType.partTypeStatuses.roller, 'unknown');
    assert.equal(retainedPartDraft({ ...newType, supportStatus: 'confirmed' }, ['roller']).partTypeStatuses.roller, 'unknown');
});

test('changing one type status leaves other evidence and dimensions in place', () => {
    const saved = offering();
    const editor = offeringEditor(resource(saved));
    const draft = { ...editor.draft, partTypeStatuses: { ...editor.draft.partTypeStatuses, block: 'unknown' } };
    const { patch } = buildOfferingEdit({ ...editor, draft }, filters);
    assert.deepEqual(patch.supported_part_types, [part('block', 'unknown'), part('roller'), part('plate', 'candidate_requiring_confirmation')]);
    assert.deepEqual(patch.part_type_capabilities, { roller: saved.part_type_capabilities.roller });
    assert.equal(patch.support_status, undefined);
    assert.deepEqual(buildOfferingEdit(edit(editor, { partTypeStatuses: editor.initial.partTypeStatuses }), filters).patch, {});
});

test('duplicate saved material records remain separate when editing a different material', () => {
    const saved = offering();
    const secondSteel = { material: 'steel', available_grades: ['EN8'], ...evidence, source_note: 'A second source' };
    saved.generic_capabilities.materials.push(secondSteel);
    const editor = offeringEditor(resource(saved));
    assert.deepEqual(editor.draft.materials, ['steel', 'aluminum']);
    assert.match(editor.locked['materialGrades.steel'], /multiple saved records/);
    const { patch, errors } = buildOfferingEdit(edit(editor, {
        materialGrades: { ...editor.draft.materialGrades, aluminum: '6061\n7075' }
    }), filters);
    assert.deepEqual(errors, {});
    assert.deepEqual(patch.generic_capabilities.materials, [
        saved.generic_capabilities.materials[0],
        { ...saved.generic_capabilities.materials[1], available_grades: ['6061', '7075'] },
        secondSteel
    ]);
});

test('named extension edits preserve opaque keys and custom row metadata and detect collisions', () => {
    const saved = offering();
    const editor = offeringEditor(resource(saved));
    const { draft } = editor;
    const { patch, errors } = buildOfferingEdit(edit(editor, {
        customOfferingFields: [{ ...draft.customOfferingFields[0], value: 'X2' }],
        customCapabilityFields: [{ ...draft.customCapabilityFields[0], value: 'Every lot', notes: '' }],
        additionalMaterials: [{ ...draft.additionalMaterials[0], grades: 'Variant A, heat treated\nVariant B' }],
        familyDetails: { ...draft.familyDetails, toleranceClassFit: 'H8' }
    }), filters);
    assert.deepEqual(errors, {});
    assert.deepEqual(patch.custom_offering_fields, { ...saved.custom_offering_fields, Reference: 'X2' });
    assert.deepEqual(patch.custom_capability_fields, { ...saved.custom_capability_fields, tolerance_class_fit: 'H8',
        additional_materials: [{ ...saved.custom_capability_fields.additional_materials[0],
            available_grades: ['Variant A, heat treated', 'Variant B'] }],
        Inspection: { value: 'Every lot', unit: 'per lot', internal: { fixture: 'preserve' } }
    });
    const collisions = buildOfferingEdit(edit(editor, { customCapabilityFields: [
        ...draft.customCapabilityFields,
        { id: 1, name: 'opaqueTechnical', value: 'bad' },
        { id: 2, name: 'Quality / tolerance standard', value: 'bad' },
        { id: 3, name: ' inspection ', value: 'bad' }
    ] }), filters);
    for (const id of [1, 2, 3]) assert.ok(collisions.errors['customCapabilityFields.' + id + '.name']);
    assert.equal(collisions.patch.custom_capability_fields, undefined);
});

test('unsupported saved formats are locked and numeric updates check hidden minimums', () => {
    const saved = offering();
    saved.custom_capability_fields.tolerance = { original: true };
    const editor = offeringEditor(resource(saved));
    assert.match(editor.locked['familyDetails.tolerance'], /preserved/);
    assert.deepEqual(buildOfferingEdit(edit(editor, { offeringName: 'Other name' }), filters).patch, { offering_name: 'Other name' });
    const editLocked = buildOfferingEdit(edit(editor, { familyDetails: { ...editor.draft.familyDetails, tolerance: '0.1 mm' } }), filters);
    assert.ok(editLocked.errors['familyDetails.tolerance']);
    const belowSaved = buildOfferingEdit(edit(editor, { partMeasurements: { ...editor.draft.partMeasurements,
        block: { ...editor.draft.partMeasurements.block, maxLengthMm: 10 } } }), filters);
    assert.match(belowSaved.errors['partMeasurements.block.maxLengthMm'], /saved bounds/);
    assert.ok(buildProviderEdit(edit(providerEditor(resource(provider())), { country: ' ' }), filters).errors.country);
    assert.ok(buildOfferingEdit(edit(editor, { offeringName: ' ' }), filters).errors.offeringName);
});

test('gear quality uses the canonical record and shaft values use the existing text map', () => {
    const gear = {
        ...offering(), part_family: 'gear', service_category: 'precision_gears', supported_part_types: [], part_type_capabilities: {},
        family_capabilities: { gear_quality: { standard: 'ISO', best_class: 6, ...source }, diametral_pitch: { value: 7, ...source } }
    };
    const editor = offeringEditor(resource(gear));
    assert.equal(editor.draft.familyDetails.qualityClass, '6');
    const { patch } = buildOfferingEdit(edit(editor, { familyDetails: { ...editor.draft.familyDetails, qualityClass: '5' } }), filters);
    assert.deepEqual(patch.family_capabilities, { ...gear.family_capabilities, gear_quality: { standard: 'ISO', best_class: 5, ...source } });
    assert.equal(patch.custom_capability_fields, undefined);
    const shaft = offeringEditor(resource({ ...gear, part_family: 'shaft', service_category: 'precision_shafts', family_capabilities: {
        length_mm: { min: 10, max: 250, ...source }
    } }));
    assert.equal(shaft.draft.familyDetails.qualityToleranceStandard, 'ISO 286');
    const result = buildOfferingEdit(edit(shaft, { familyDetails: { ...shaft.draft.familyDetails, toleranceClassFit: '' } }), filters);
    assert.deepEqual(result.errors, {});
    assert.equal(result.patch.custom_capability_fields.tolerance_class_fit, undefined);
    assert.equal(result.patch.family_capabilities, undefined);
});

test('Add offering uses the locked provider identity and the registration offering builder', () => {
    const form = {
        ...emptyRegistrationForm(), providerId: 'other', offeringId: alternateId, offeringName: 'Additional parts',
        partFamily: family, supportStatus: 'unknown', partTypes: ['block', 'roller'],
        partMeasurements: { block: { maxLengthMm: 120 }, roller: { maxDiameterMm: 68 } },
        familyDetails: { tolerance: '0.08 mm', qualityToleranceStandard: 'ISO 286', toleranceClassFit: 'H8' }
    };
    const { payload, errors } = buildAddedOffering(form, provider(), filters);
    assert.deepEqual(errors, {});
    assert.equal(payload.provider_id, undefined);
    assert.equal(payload.offering_id, alternateId);
    assert.equal(payload.support_status, 'confirmed');
    assert.ok(payload.supported_part_types.every((item) => item.support_status === 'confirmed'));
    assert.equal(payload.part_type_capabilities.block.bounding_box_mm.length_mm.max, 120);
    assert.equal(payload.part_type_capabilities.roller.outer_diameter_mm.max, 68);
    assert.equal(payload.custom_capability_fields.tolerance_class_fit, 'H8');
    assert.ok(buildAddedOffering({ ...form, offeringId: 'other_provider_new' }, provider(), filters).errors.offeringId);
});

const save = (changes = { offering_name: 'Edited' }) => ({
    operation: 'save', entity: 'offering', providerId, offeringId, payload: changes, etag: '"old-revision"'
});
const reply = (data = {}, status = 200) => ({ status, data: {
    contract_version: '1.0', operation: 'update', status: 'accepted', provider_id: providerId,
    offering_id: offeringId, offering_ids: [offeringId], publication_id: 'test-publication',
    publication_status: 'sync_pending', sync_status: 'pending', ...data
} });
const missing = () => { throw { status: 404, code: 'offering_not_found' }; };

test('strong revisions and exact offering ownership are required for writes', async () => {
    assert.equal(strongEtag('"old-revision"'), true);
    for (const tag of [null, 'unquoted', 'W/"weak"', '"with spaces"', '"x"\r\n']) assert.equal(strongEtag(tag), false);
    for (const request of [
        { ...save(), providerId: 'tasowheel' }, { ...save(), offeringId: 'different' }, { ...save(), etag: 'W/"weak"' },
        { ...save(), etag: undefined }, { ...save(), operation: 'create', payload: { offering_id: alternateId } }
    ]) {
        assert.equal((await executeManagementWrite(request, { updateOffering: () => assert.fail('unsafe write') })).kind, 'blocked');
    }
    const outcome = await executeManagementWrite(save(), {
        updateOffering: (id, patch, tag) => {
            assert.equal(id, offeringId);
            assert.equal(tag, '"old-revision"');
            assert.deepEqual(patch, { offering_name: 'Edited' });
            return reply();
        },
        getOffering: (id) => {
            assert.equal(id, offeringId);
            return resource({ ...offering(), offering_name: 'Edited' }, '"new-revision"');
        }
    });
    assert.equal(outcome.kind, 'accepted');
    assert.equal(outcome.receipt.syncStatus, 'pending');
    assert.equal(observedWrite(outcome.request, outcome.observed), true);
    assert.equal(writeRecovery(outcome), null);
});

test('lookup restores only the requested offering and rejects a mismatched provider identity', async () => {
    const services = {
        getProvider: async () => resource(provider()),
        listProviderOfferings: async () => ({ provider_id: providerId, offerings: [{ ...offering(), offering_id: alternateId }] }),
        getOffering: () => assert.fail('fallback read of a different offering')
    };
    const result = await loadManagementSnapshot(providerId, offeringId, services);
    assert.equal(result.offering, null);
    await assert.rejects(loadManagementSnapshot('different', offeringId, services), /provider response/);
    await assert.rejects(loadManagementSnapshot(providerId, alternateId, {
        ...services, getOffering: async () => resource({ ...offering(), offering_id: alternateId, provider_id: 'other' })
    }), /requested provider and offering/);
});

test('412 and 428 retain the submitted patch for a separate exact-revision read', async () => {
    const request = save();
    for (const status of [412, 428]) {
        const outcome = await executeManagementWrite(request, {
            updateOffering: () => { throw { status }; },
            getOffering: () => assert.fail('Precondition failure requires deliberate review')
        });
        assert.equal(outcome.kind, 'conflict');
        assert.deepEqual(writeRecovery(outcome).request, request);
    }
    const latest = await observeManagementTarget(request, { getOffering: async () => resource(offering(), '"next"') });
    assert.equal(latest.resource.etag, '"next"');
    assert.equal(latest.matches, false);
});

test('an offering write can advance the parent ETag only when its saved provider fields match', () => {
    const saved = provider();
    const editor = edit(providerEditor(resource(saved)), { providerName: 'Local provider draft' });
    const bumped = acceptParentRevision(editor, resource({ ...saved, offerings: [{ offering_id: alternateId }] }, '"new-parent"'));
    assert.equal(bumped.resource.etag, '"new-parent"');
    assert.equal(bumped.draft.providerName, 'Local provider draft');
    assert.equal(acceptParentRevision(editor, resource({ ...saved, country: 'Other' }, '"unrelated-updated"')), editor);
    assert.equal(acceptParentRevision(editor, resource({ ...saved, provider_id: 'other' }, '"unrelated-id"')), editor);
});

test('503 read-back reconciles matching values without replay and treats mismatches as uncertain', async () => {
    let calls = 0;
    const write = () => { calls++; throw { status: 503, publicationId: 'partial-receipt', syncStatus: 'pending' }; };
    const request = save({ custom_capability_fields: { a: 1, b: 2 } });
    const outcome = await executeManagementWrite(request, {
        updateOffering: write, getOffering: async () => resource({ ...offering(), custom_capability_fields: { b: 2, a: 1 } })
    });
    assert.equal(outcome.kind, 'uncertain');
    assert.equal(outcome.receipt.publicationId, 'partial-receipt');
    assert.equal(writeRecovery(outcome), null);
    assert.equal(calls, 1);
    const bad = await executeManagementWrite(request, {
        updateOffering: write, getOffering: async () => resource({ ...offering(), offering_id: alternateId })
    });
    assert.equal(bad.observed.kind, 'unknown');
    assert.equal(writeRecovery(bad), bad);
    assert.equal(calls, 2);
    const wrongReceipt = await executeManagementWrite(request, {
        updateOffering: () => reply({ offering_ids: [alternateId] }), getOffering: async () => resource(offering())
    });
    assert.equal(wrongReceipt.kind, 'uncertain');
    assert.equal(wrongReceipt.receipt, undefined);
});

test('deletion and Add use exact identities and only canonical 404 establishes absence', async () => {
    const target = { ...save(), operation: 'delete', payload: undefined };
    const result = await executeManagementWrite(target, {
        deleteOffering: (id, etag) => {
            assert.deepEqual([id, etag], [offeringId, '"old-revision"']);
            return reply({ operation: 'delete', target: { entity_type: 'offering', entity_id: offeringId } });
        },
        getOffering: missing
    });
    assert.equal(result.kind, 'accepted');
    assert.equal(result.observed.kind, 'absent');
    assert.equal(writeRecovery(result), null);
    const unknown = await observeManagementTarget(target, { getOffering: () => { throw { status: 404, code: 'mdc_route_not_found' }; } });
    assert.equal(unknown.kind, 'unknown');
    const creation = { ...save(), operation: 'create', payload: { offering_id: offeringId } };
    const duplicate = await executeManagementWrite(creation, {
        createOffering: (id, payload) => {
            assert.equal(id, providerId);
            assert.deepEqual(payload, creation.payload);
            throw { status: 409, code: 'offering_already_exists' };
        },
        getOffering: () => assert.fail('definite rejection must not trigger an automatic read or write')
    });
    assert.equal(duplicate.kind, 'rejected');
    assert.equal(duplicate.code, 'offering_already_exists');
});

test('the clicked offering supplies its own current revision and exact deletion confirmation', async () => {
    const selected = offeringEditor(resource(offering(), '"selected-revision"'));
    const alternate = { ...offering(), offering_id: alternateId, offering_name: 'Alternate offering' };
    assert.equal(isOfferingRowForProvider(providerId, alternate), true);
    assert.equal(isOfferingRowForProvider(providerId, { ...alternate, provider_id: 'other' }), false);
    assert.equal(isOfferingRowForProvider('tasowheel', { offering_id: 'tasowheel_precision_gears' }), true);
    const detail = await exactOffering(providerId, alternateId, {
        getOffering: async (id) => {
            assert.equal(id, alternateId);
            return resource(alternate, '"fresh-alternate"');
        }
    });
    const request = deletionRequest('offering', detail);
    assert.equal(confirmDeletionText(request, detail.data),
        'Permanently delete offering Alternate offering (' + alternateId + ') from provider ' + providerId + '?');
    assert.notEqual(request.etag, selected.resource.etag);
    const result = await executeManagementWrite(request, {
        deleteOffering: (id, etag) => {
            assert.deepEqual([id, etag], [alternateId, detail.etag]);
            return reply({ operation: 'delete', target: { entity_type: 'offering', entity_id: alternateId } });
        },
        getOffering: (id) => {
            assert.equal(id, alternateId);
            return missing();
        }
    });
    assert.equal(result.kind, 'accepted');
    assert.equal(result.observed.kind, 'absent');
});

test('row deletion changes only the verified target and keeps unrelated editor drafts', () => {
    const first = offering();
    const alternate = { ...first, offering_id: alternateId };
    const request = deletionRequest('offering', resource(alternate));
    const workspace = {
        selection: offeringId, offering: edit(offeringEditor(resource(first)), { offeringName: 'Pending name' }),
        provider: edit(providerEditor(resource(provider())), { providerName: 'Pending provider name' }),
        add: { draft: { offeringName: 'Pending add' } }, offerings: [first, alternate], offeringDeletions: {
            [alternateId]: { kind: 'uncertain', request }, [offeringId]: { kind: 'conflict' }
        }
    };
    for (const observed of [undefined, { kind: 'unknown' }, { kind: 'present', resource: resource(alternate) }]) {
        assert.strictEqual(afterVerifiedOfferingDeletion(workspace, { request, observed }), workspace);
    }
    const result = afterVerifiedOfferingDeletion(workspace, { request, observed: { kind: 'absent' } });
    assert.equal(result.selection, offeringId);
    assert.strictEqual(result.offering, workspace.offering);
    assert.strictEqual(result.provider, workspace.provider);
    assert.strictEqual(result.add, workspace.add);
    assert.deepEqual(result.offerings, [first]);
    assert.deepEqual(result.offeringDeletions, { [offeringId]: { kind: 'conflict' } });
    const selected = afterVerifiedOfferingDeletion(workspace, {
        request: deletionRequest('offering', resource(first)), observed: { kind: 'absent' }
    });
    assert.equal(selected.selection, null);
    assert.equal(selected.offering, null);
    assert.deepEqual(selected.offerings, [alternate]);
});

test('stale deletion requires exact review and ambiguous deletion is reconciled without replay', async () => {
    const request = deletionRequest('offering', resource(offering()));
    const conflict = await executeManagementWrite(request, {
        deleteOffering: () => { throw { status: 412 }; },
        getOffering: () => assert.fail('a stale write requires deliberate review')
    });
    assert.equal(conflict.kind, 'conflict');
    const observed = await observeManagementTarget(request, { getOffering: async () => resource(offering(), '"new-revision"') });
    assert.equal(canResumeDeletion({ ...conflict, observed }), false);
    assert.equal(canResumeDeletion({ ...conflict, observed, checked: true }), true);
    assert.equal(canResumeDeletion({ ...conflict, observed: { kind: 'present', resource: resource(offering(), 'W/"weak"') }, checked: true }), false);
    let writes = 0;
    const ambiguous = await executeManagementWrite(request, {
        deleteOffering: () => { writes++; throw { status: 503 }; },
        getOffering: missing
    });
    assert.equal(writes, 1);
    assert.equal(ambiguous.kind, 'uncertain');
    assert.equal(ambiguous.observed.kind, 'absent');
    assert.equal(managementFeedback(ambiguous).severity, 'warn');
});

test('event notifications require verified success and keep pending sync, conflicts, and errors actionable', () => {
    const receipt = { publicationId: 'fixture-receipt', syncStatus: 'pending' };
    const registration = { kind: 'accepted', receipt, readBack: { kind: 'matching' } };
    const registered = actionToastMessage(registrationFeedback(registration));
    assert.deepEqual([registered.severity, registered.sticky, registered.life], ['success', false, 5000]);
    assert.match(registered.detail, /Synchronization is pending.*Search availability/);
    const unverified = registrationFeedback({ ...registration, readBack: { kind: 'providerOnly' } });
    assert.equal(actionToastMessage(unverified).sticky, true);
    assert.match(unverified.detail, /Use Load provider/);
    const rejected = registrationFeedback({ kind: 'rejected', code: 'provider_already_exists' });
    assert.equal(rejected.severity, 'error');
    assert.equal(actionToastMessage(rejected).sticky, true);

    const request = deletionRequest('provider', resource(provider()));
    assert.match(confirmDeletionText(request, provider()), /Example provider.*and all of its offerings/);
    const pending = managementFeedback({ kind: 'accepted', request, receipt, observed: { kind: 'unknown' } });
    assert.equal(pending.severity, 'warn');
    assert.equal(actionToastMessage(pending).sticky, true);
    const removed = managementFeedback({ kind: 'accepted', request, receipt, observed: { kind: 'absent' } });
    assert.equal(removed.severity, 'success');
    const stale = managementFeedback({ kind: 'conflict', request });
    assert.match(stale.detail, /Review the current record/);
    assert.equal(actionToastMessage(stale).sticky, true);
    const forbidden = managementFeedback({ kind: 'rejected', request, status: 403 });
    assert.equal(forbidden.severity, 'error');
    assert.match(forbidden.detail, /account has permission/);
});

test('the Provider offerings table retains its columns and wires actions to the clicked row', () => {
    const view = readFileSync(new URL('../src/components/mdc/ProviderManagement.js', import.meta.url), 'utf8');
    const columns = [...view.matchAll(/<Column\b[^>]*?header="([^"]+)"/g)].map(([, header]) => header);
    assert.deepEqual(columns, ['Provider', 'Offering', 'Service category', 'Part family', 'Supported part types', 'Materials', 'Processes', 'Actions']);
    assert.match(view, /row\.canDelete \?[\s\S]*?\) : null/);
    assert.match(view, /aria-label=\{[^}]*row\.id/);
    assert.match(view, /event\.stopPropagation\(\);\s+model\.removeOffering\(row\.id\);/);
    assert.doesNotMatch(view, /Delete provider|Delete records/);
});

test('Provider Area shares the registration fields and omits developer response panels', () => {
    const component = (name) => readFileSync(new URL('../src/components/mdc/' + name + '.js', import.meta.url), 'utf8');
    assert.match(component('ProviderRegistration'), /<ProviderRegistrationFields\b/);
    assert.match(component('ProviderManagement'), /<ProviderRegistrationFields\b/);
    for (const name of ['ProviderDemoPanel', 'ProviderManagement', 'ProviderActionResult', 'ProviderRegistration']) {
        assert.doesNotMatch(component(name), /<pre\b|ProviderPayloadPreview|MDC response details|Additional offering information/);
    }
});
