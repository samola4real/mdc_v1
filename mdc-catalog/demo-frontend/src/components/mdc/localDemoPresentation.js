import { fieldLabel, fieldTitle, hasValue } from './localDemoModels.js';
import { formatCapabilityRange } from './searchResultFormatters.js';

const evidenceKeys = { materials: 'material', processes: 'process', certifications: 'code' };

export const registryLabel = (registry, collection, value) =>
    registry[collection]?.find((option) => option.value === value)?.label ?? String(value ?? '').replaceAll('_', ' ');

function valueText(registry, key, value) {
    if (Array.isArray(value)) {
        const labels = value.map((item) => {
            const code = item?.[evidenceKeys[key]] ?? item;
            const label = registryLabel(registry, key, code);
            if (item?.available_grades?.length) return label + ' (' + item.available_grades.join(', ') + ')';
            const mode = item?.delivery_mode;
            if (key === 'processes' && mode && mode !== 'unspecified') {
                return label + ' (' + registryLabel(registry, 'process_delivery_modes', mode) + ')';
            }
            return label;
        });
        return [...new Set(labels)].join(', ');
    }
    if (value?.max_weeks != null) return '≤ ' + value.max_weeks;
    return formatCapabilityRange(value);
}

function entries(registry, values, evidence, prefix = '', parentLabel = '') {
    return Object.entries(values ?? {}).filter(([key, value]) => key !== 'gear_quality' && key !== 'quality' && hasValue(value))
        .flatMap(([key, value]) => {
            const name = parentLabel + fieldLabel(registry, key);
            const id = prefix + key;
            if (registry.field_definitions[key]?.consumer?.input_shape === 'composite_dimensions') {
                return entries(registry, value, evidence?.[key], id + '.', name + ' · ');
            }
            return [{
                key: id, label: name, field: key, unit: registry.field_definitions[key]?.unit,
                value, offered: evidence?.[key]
            }];
        });
}

export function comparisonRows(registry, request, offering) {
    const generic = offering.generic_capabilities ?? {};
    const projection = {
        part_family_specifications: offering.family_capabilities,
        part_type_specifications: offering.part_type_capabilities?.[request.part_type],
        generic_requirements: {
            ...generic,
            delivery: generic.lead_time_weeks,
            certifications: [...(offering.certifications ?? []), ...(generic.certifications ?? [])]
        }
    };
    return Object.entries(request.requirements ?? {}).flatMap(([group, values]) =>
        entries(registry, values, projection[group], group + '.').map(({ key, field, label, unit, value, offered }) => ({
            key, label, unit, requested: valueText(registry, field, value),
            provided: hasValue(offered) ? valueText(registry, field, offered) : 'Not shown in the result',
            // Option B guarantees eligibility for the submitted request as a whole.
            // These cells show projected evidence, without deriving individual match scores.
            status: hasValue(offered) ? 'Eligible' : 'Evidence not shown'
        })));
}

export function capabilitySections(registry, offering, types) {
    const rows = (values) => entries(registry, values).map(({ label, field, unit, value }) => ({
        label: unit ? label + ' (' + unit + ')' : label,
        value: valueText(registry, field, value)
    }));
    return [
        { title: 'Family specifications', rows: rows(offering.family_capabilities) },
        ...types.map((type) => ({
            title: registryLabel(registry, 'part_types', type) + ' specifications',
            rows: rows(offering.part_type_capabilities?.[type])
        })),
        { title: 'General capabilities', rows: rows(offering.generic_capabilities) },
        { title: 'Provider certifications', rows: rows({ certifications: offering.certifications }) }
    ].filter((section) => section.rows.length);
}

export const publicationErrorLabel = (registry, field) => field.split('.').map((part) => {
    const key = part.replace(/\[\d+\]/g, '');
    return registry.field_definitions[key] ? fieldTitle(registry, key) : part.replaceAll('_', ' ');
}).join(' › ');
