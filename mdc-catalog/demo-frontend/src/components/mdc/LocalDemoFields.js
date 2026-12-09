import React from 'react';
import { Dropdown } from 'primereact/dropdown';
import { InputText } from 'primereact/inputtext';
import { MultiSelect } from 'primereact/multiselect';
import { fieldLabel, fieldTitle, hasValue, shownFields } from './localDemoModels';

const codes = { materials: 'material', processes: 'process', certifications: 'code' };
const shapeNames = { min: 'Minimum', max: 'Maximum', exact: 'Exact', max_weeks: 'Maximum' };

export function TextField({ id, label, value, onChange, required = false, disabled = false, readOnly = false, hint }) {
    return <div className="mdc-local-field">
        <label htmlFor={id}>{label}</label>
        <InputText id={id} value={value ?? ''} required={required} disabled={disabled} readOnly={readOnly}
            aria-describedby={hint ? id + '-hint' : undefined} onChange={(event) => onChange?.(event.target.value)} />
        {hint && <small id={id + '-hint'}>{hint}</small>}
    </div>;
}

export function CapabilitySection({ title, children, initiallyOpen = false }) {
    return <details className="mdc-local-section" open={initiallyOpen || undefined}>
        <summary>{title}</summary>
        <div className="mdc-local-section-content">{children}</div>
    </details>;
}

function Numeric({ id, label, value, onChange, definition, disabled, detail, name, invalid }) {
    const integer = definition.data_type === 'integer';
    const min = definition.minimum_value ?? definition.minimum_value_exclusive;
    return <div className="mdc-local-field">
        <label htmlFor={id}>{label}</label>
        <InputText id={id} type="number" step={integer ? '1' : 'any'} min={min} value={value ?? ''}
            disabled={disabled} aria-label={name} aria-describedby={detail} aria-invalid={invalid || undefined}
            onChange={(event) => onChange(event.target.value === '' ? undefined : event.target.valueAsNumber)} />
    </div>;
}

function Collection({ id, field, value = [], onChange, registry, side }) {
    const code = codes[field];
    const provider = side === 'provider';
    const names = provider ? value.map((item) => item[code]) : value;
    const update = (index, extra) => onChange(value.map((item, row) => row === index ? { ...item, ...extra } : item));
    return <div className="mdc-local-field">
        <label htmlFor={id}>{fieldLabel(registry, field)}</label>
        <MultiSelect inputId={id} value={names} options={registry[field]} optionLabel="label" optionValue="value"
            display="chip" onChange={(event) => onChange(provider
                ? event.value.map((name) => value.find((item) => item[code] === name) ?? { [code]: name })
                : event.value)} />
        {provider && field === 'materials' && value.map((item, index) => <TextField key={item.material} id={id + '-' + index}
            label={(registry.materials.find(({ value }) => value === item.material)?.label ?? item.material) + ' grades'}
            hint="Separate grades with commas."
            value={typeof item.available_grades === 'string' ? item.available_grades : item.available_grades?.join(', ')}
            onChange={(input) => update(index, { available_grades: input })} />)}
        {provider && field === 'processes' && value.map((item, index) => <div key={item.process} className="mdc-local-field">
            <label htmlFor={id + '-' + index}>{registry.processes.find(({ value }) => value === item.process)?.label ?? item.process} delivery mode</label>
            <Dropdown inputId={id + '-' + index} value={item.delivery_mode ?? 'unspecified'} options={registry.process_delivery_modes}
                optionLabel="label" optionValue="value" onChange={(event) => update(index, { delivery_mode: event.value })} />
        </div>)}
    </div>;
}

function Field({ id, field, value, onChange, registry, side, groupedUnit }) {
    const definition = registry.field_definitions[field];
    const descriptor = definition[side];
    const label = groupedUnit && definition.unit === groupedUnit ? fieldLabel(registry, field) : fieldTitle(registry, field);
    if (Object.hasOwn(codes, field)) return <Collection {...{ id, field, value, onChange, registry, side }} />;
    if (descriptor.input_shape === 'scalar') return <Numeric {...{ id, label, value, onChange, definition }} />;
    if (descriptor.input_shape === 'composite_dimensions') {
        return <fieldset className="mdc-local-spec mdc-local-dimensions">
            <legend>{label}</legend>
            <FieldGroup {...{ registry, side }} prefix={id} fields={definition.components} values={value}
                groupedUnit={definition.unit} onChange={onChange} />
        </fieldset>;
    }
    const keys = descriptor.allowed_keys;
    const exclusive = keys.includes('exact') && keys.includes('min');
    const exact = hasValue(value?.exact);
    const range = hasValue(value?.min) || hasValue(value?.max);
    const invalid = hasValue(value?.min) && hasValue(value?.max) && value.min > value.max;
    const hint = id + '-hint';
    const error = id + '-error';
    return <fieldset className="mdc-local-spec">
        <legend>{label}</legend>
        <div className="mdc-local-numeric">
            {keys.map((key) => <Numeric key={key} id={id + '-' + key} label={shapeNames[key]} value={value?.[key]}
                name={fieldLabel(registry, field) + ' ' + shapeNames[key].toLowerCase()} definition={definition}
                disabled={exclusive && (key === 'exact' ? range && !exact : exact && !range)}
                invalid={invalid && key !== 'exact'} detail={[exclusive && hint, invalid && error].filter(Boolean).join(' ') || undefined}
                onChange={(next) => onChange({ ...value, [key]: next })} />)}
        </div>
        {exclusive && <small id={hint}>Use an exact value or a range. Clear it to switch.</small>}
        {invalid && <small className="mdc-local-error" id={error} role="alert">Minimum must be less than or equal to maximum.</small>}
    </fieldset>;
}

export function FieldGroup({ registry, fields, side, prefix, values, onChange, groupedUnit }) {
    return <div className="mdc-local-grid">
        {shownFields(registry, fields, side).map((field) => <Field key={field}
            id={prefix + '-' + field} value={values?.[field]} onChange={(next) => onChange({ ...values, [field]: next })}
            {...{ field, registry, side, groupedUnit }} />)}
    </div>;
}
