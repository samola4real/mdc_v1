export const restrictedRegistry = '2.0-gear-quality-restricted';
export const restrictedNotice = 'Gear-quality requirements and declarations are temporarily unavailable in this demonstration. Published quality evidence is retained.';
export const isStrongTag = (tag) => typeof tag === 'string' && /^"[\x21\x23-\x7e\x80-\xff]+"$/.test(tag);

export function checkRegistry(data) {
    if (data?.contract_version !== '2.0' || data.registry_version !== restrictedRegistry
        || !Array.isArray(data.gear_quality_standards) || data.gear_quality_standards.length
        || !Array.isArray(data.part_types) || !Array.isArray(data.part_families)
        || data.field_definitions?.gear_quality) throw new Error('The restricted catalogue registry is unavailable.');
    for (const profile of [...Object.values(data.family_profiles), ...Object.values(data.part_type_profiles)]) {
        if (profile.fields.some((key) => key === 'gear_quality' || !data.field_definitions[key])) {
            throw new Error('The catalogue registry contains an invalid profile.');
        }
    }
    return data;
}

export const hasValue = (value) => value !== '' && value !== undefined && value !== null
    && (Array.isArray(value) ? value.length > 0 : typeof value === 'object' ? Object.values(value).some(hasValue) : true);

export function present(value) {
    if (Array.isArray(value)) return value.filter(hasValue).map(present);
    if (value && typeof value === 'object') {
        return Object.fromEntries(Object.entries(value).filter(([, item]) => hasValue(item)).map(([key, item]) => [key, present(item)]));
    }
    return typeof value === 'string' ? value.trim() : value;
}

export function shownFields(registry, keys = [], side) {
    return keys.filter((key) => key !== 'gear_quality' && registry.field_definitions[key]?.[side]);
}

export function pickFields(registry, keys, values, side) {
    return present(Object.fromEntries(shownFields(registry, keys, side).map((key) => [key, values?.[key]])));
}

export function searchBody(registry, form, subject, requestId) {
    return present({
        contract_version: '2.0', request_id: requestId, consumer_id: subject,
        service_category: registry.service_categories.find((category) => category.part_family === form.family)?.value,
        part_family: form.family, part_type: form.type,
        requirements: {
            part_family_specifications: pickFields(registry, registry.family_profiles[form.family]?.fields, form.familyFields, 'consumer'),
            part_type_specifications: pickFields(registry, registry.part_type_profiles[form.type]?.fields, form.typeFields, 'consumer'),
            generic_requirements: pickFields(registry, registry.generic_profiles.consumer, form.genericFields, 'consumer')
        }
    });
}

export function offeringBody(registry, model) {
    const generic = pickFields(registry, registry.generic_profiles.provider, model.generic_capabilities, 'provider');
    if (generic.materials) {
        generic.materials = generic.materials.map((item) => typeof item.available_grades === 'string'
            ? { ...item, available_grades: item.available_grades.split(',').map((part) => part.trim()).filter(Boolean) }
            : item);
    }
    return {
        ...present({
            offering_id: model.offering_id, offering_name: model.offering_name,
            service_category: registry.service_categories.find((category) => category.part_family === model.part_family)?.value,
            part_family: model.part_family,
            family_capabilities: pickFields(registry, registry.family_profiles[model.part_family]?.fields, model.family_capabilities, 'provider'),
            part_type_capabilities: Object.fromEntries(model.types.map((type) => [type, pickFields(registry,
                registry.part_type_profiles[type]?.fields, model.part_type_capabilities?.[type], 'provider')])),
            generic_capabilities: generic,
            custom_offering_fields: model.custom_offering_fields
        }),
        supported_part_types: model.types.map((part_type) => ({ part_type }))
    };
}

const equivalent = (first, second) => JSON.stringify(first) === JSON.stringify(second);

function scopePatch(before = {}, after = {}, definitions) {
    const changed = {};
    for (const [field, next] of Object.entries(after)) {
        const previous = before[field];
        if (!equivalent(previous, next)) {
            if (definitions[field]?.provider?.input_shape === 'composite_dimensions') {
                const axes = scopePatch(previous, next, definitions);
                if (Object.keys(axes).length) changed[field] = axes;
            } else changed[field] = next;
        }
    }
    // A deliberate clear in a visible edit field is serialized as null. Hidden fields
    // are excluded from both edit snapshots and cannot be removed by this adapter.
    for (const field of Object.keys(before)) if (!Object.hasOwn(after, field)) changed[field] = ['materials', 'processes', 'certifications'].includes(field) ? [] : null;
    return changed;
}

export function offeringPatch(registry, initial, draft) {
    const before = offeringBody(registry, initial);
    const after = offeringBody(registry, draft);
    const patch = {};
    for (const key of ['offering_name', 'supported_part_types', 'is_active', 'custom_offering_fields']) {
        const prior = key === 'is_active' ? initial[key] : before[key];
        const next = key === 'is_active' ? draft[key] : after[key];
        if (!equivalent(prior, next) && next !== undefined) patch[key] = next;
    }
    for (const key of ['family_capabilities', 'generic_capabilities']) {
        const section = scopePatch(before[key], after[key], registry.field_definitions);
        if (Object.keys(section).length) patch[key] = section;
    }
    const scoped = {};
    for (const type of draft.types) {
        const section = scopePatch(before.part_type_capabilities?.[type], after.part_type_capabilities?.[type], registry.field_definitions);
        if (Object.keys(section).length) scoped[type] = section;
    }
    if (Object.keys(scoped).length) patch.part_type_capabilities = scoped;
    return patch;
}

export function checkDiscovery(data, request) {
    if (data?.contract_version !== '2.0' || !Array.isArray(data.results) || data.results.length !== data.result_count
        || !['request_id', 'part_family', 'part_type', 'service_category'].every((key) => data[key] === request[key])) {
        throw new Error('The catalogue returned an invalid discovery response.');
    }
    const seen = new Set();
    for (const result of data.results) {
        if (!['provider_id', 'offering_id', 'provider_name', 'offering_name'].every(key => typeof result[key] === 'string' && result[key])
            || seen.has(result.offering_id) || result.part_family !== request.part_family
            || result.service_category !== request.service_category || result.family_capabilities?.gear_quality) {
            throw new Error('The catalogue returned an invalid offering projection.');
        }
        seen.add(result.offering_id);
    }
    return data.results;
}

export function checkReceipt(response, { status, providerId, offeringId, registration, deletion }) {
    const data = response?.data;
    if (response?.status !== status || data?.contract_version !== '2.0' || data.status !== 'completed'
        || data.provider_id !== providerId
        || (offeringId && (registration ? !data.offering_ids?.includes(offeringId) : data.offering_id !== offeringId))
        || (!deletion && !isStrongTag(response.etag))) {
        throw { message: 'The result could not be confirmed. Check the records before trying again.', uncertain: true };
    }
    return data;
}

export function receiptFeedback(error) {
    if (error?.status === 503 && error.receipt?.status === 'publication_pending'
        && error.code === 'catalogue_publication_incomplete') {
        const identifiers = [error.receipt.provider_id, error.receipt.offering_id, ...(error.receipt.offering_ids ?? [])].filter(Boolean);
        return { locked: true, severity: 'warn', message: 'Saved. Semantic publication is pending. Do not resubmit. Ask the demo operator to recover this change. ' + identifiers.join(', ') };
    }
    if (error?.status === 412 || error?.status === 428) return { locked: true, severity: 'warn',
        message: 'The catalogue revision changed or is missing. Your draft is still here. Review the current record before editing again.' };
    if (error?.uncertain || !error?.status || error.status >= 500) {
        return { locked: error?.code !== 'catalogue_publication_unavailable', severity: 'error',
            message: error?.code === 'catalogue_publication_unavailable'
                ? 'Publication could not start. Check catalogue access before retrying.'
                : 'The outcome could not be confirmed. Check with the demo operator before retrying.' };
    }
    const details = Array.isArray(error.details) ? error.details.map(({field, message}) => field + ': ' + message).join(' ') : '';
    return { locked: false, severity: 'error', message: details || error.message || 'The catalogue rejected this operation.' };
}

const readableLabels = {
    surface_finish_ra_um: 'Surface finish Ra',
    weight_kg: 'Weight',
    lead_time_weeks: 'Lead time'
};

export const fieldLabel = (registry, key) => readableLabels[key] ?? registry.field_definitions[key]?.label
    ?? key.replaceAll('_', ' ');

export function fieldTitle(registry, key) {
    const unit = registry.field_definitions[key]?.unit;
    return fieldLabel(registry, key) + (unit ? ' (' + unit + ')' : '');
}

export function requirementErrors(registry, fields) {
    return Object.entries(fields ?? {}).flatMap(([key, value]) => {
        const definition = registry.field_definitions[key];
        if (!definition || !hasValue(value)) return [];
        const label = fieldLabel(registry, key);
        if (definition.consumer?.input_shape === 'composite_dimensions') {
            return requirementErrors(registry, value).map((message) => label + ' ' + message);
        }
        if (hasValue(value.exact) && (hasValue(value.min) || hasValue(value.max))) {
            return [label + ': enter either an exact value or a range.'];
        }
        if (hasValue(value.min) && hasValue(value.max) && value.min > value.max) {
            return [label + ': minimum must be less than or equal to maximum.'];
        }
        if (definition.minimum_value_exclusive != null && [value, value.exact, value.min, value.max, value.max_weeks]
            .some((number) => typeof number === 'number' && number <= definition.minimum_value_exclusive)) {
            return [label + ': enter a value greater than ' + definition.minimum_value_exclusive + '.'];
        }
        return [];
    });
}
