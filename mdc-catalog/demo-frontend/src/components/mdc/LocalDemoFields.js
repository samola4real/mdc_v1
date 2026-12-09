import React from 'react';
import { Dropdown } from 'primereact/dropdown';
import { InputText } from 'primereact/inputtext';
import { MultiSelect } from 'primereact/multiselect';
import { shownFields } from './localDemoModels';

const codes = { materials: 'material', processes: 'process', certifications: 'code' };
const shapeNames = { min: 'Minimum', max: 'Maximum', exact: 'Exact', max_weeks: 'Maximum weeks' };
const optionLabel = (label, unit) => unit ? label + ' (' + unit + ')' : label;

export function TextField({ id, label, value, onChange, required = false, disabled = false }) {
    return <div className="flex flex-column gap-2">
        <label htmlFor={id}>{label}</label>
        <InputText id={id} value={value ?? ''} required={required} disabled={disabled}
            onChange={(event) => onChange(event.target.value)} />
    </div>;
}

function Numeric({ id, label, value, onChange, definition }) {
    const integer = definition.data_type === 'integer';
    const min = definition.minimum_value ?? (integer ? 1 : 0);
    return <div className="flex flex-column gap-2">
        <label htmlFor={id}>{label}</label>
        <InputText id={id} type="number" step={integer ? '1' : 'any'} min={min} value={value ?? ''}
            onChange={(event) => onChange(event.target.value === '' ? undefined : event.target.valueAsNumber)} />
    </div>;
}

function Collection({ id, field, value = [], onChange, registry, side }) {
    const code = codes[field];
    const provider = side === 'provider';
    const names = provider ? value.map((item) => item[code]) : value;
    const update = (index, extra) => onChange(value.map((item, row) => row === index ? { ...item, ...extra } : item));
    return <div className="flex flex-column gap-2">
        <label htmlFor={id}>{registry.field_definitions[field].label}</label>
        <MultiSelect inputId={id} value={names} options={registry[field]} optionLabel="label" optionValue="value"
            display="chip" onChange={(event) => onChange(provider
                ? event.value.map((name) => value.find((item) => item[code] === name) ?? { [code]: name })
                : event.value)} />
        {provider && field === 'materials' && value.map((item, index) => <TextField key={item.material} id={id + '-' + index}
            label={item.material + ' grades (comma separated)'} value={typeof item.available_grades === 'string' ? item.available_grades : item.available_grades?.join(', ')}
            onChange={(input) => update(index, { available_grades: input })} />)}
        {provider && field === 'processes' && value.map((item, index) => <div key={item.process} className="flex flex-column gap-2">
            <label htmlFor={id + '-' + index}>{item.process} delivery mode</label>
            <Dropdown inputId={id + '-' + index} value={item.delivery_mode ?? 'unspecified'} options={registry.process_delivery_modes}
                optionLabel="label" optionValue="value" onChange={(event) => update(index, { delivery_mode: event.value })} />
        </div>)}
    </div>;
}

function Field({ id, field, value, onChange, registry, side }) {
    const definition = registry.field_definitions[field];
    const descriptor = definition[side];
    const label = optionLabel(definition.label, definition.unit);
    if (Object.hasOwn(codes, field)) return <Collection {...{ id, field, value, onChange, registry, side }} />;
    if (descriptor.input_shape === 'scalar') return <Numeric {...{ id, label, value, onChange, definition }} />;
    if (descriptor.input_shape === 'composite_dimensions') {
        return <fieldset className="border-1 border-round surface-border p-3">
            <legend>{label}</legend>
            <FieldGroup {...{ registry, side }} prefix={id} fields={definition.components} values={value}
                onChange={onChange} />
        </fieldset>;
    }
    return <fieldset className="border-1 border-round surface-border p-3">
        <legend>{label}</legend>
        <div className="formgrid grid">
            {descriptor.allowed_keys.map((key) => <div className="col-12 md:col" key={key}>
                <Numeric id={id + '-' + key} label={label + ' ' + shapeNames[key]} value={value?.[key]} definition={definition}
                    onChange={(next) => {
                        const updated = { ...value, [key]: next };
                        if (next !== undefined && key === 'exact') { delete updated.min; delete updated.max; }
                        if (next !== undefined && (key === 'min' || key === 'max')) delete updated.exact;
                        onChange(updated);
                    }} />
            </div>)}
        </div>
    </fieldset>;
}

export function FieldGroup({ registry, fields, side, prefix, values, onChange }) {
    return <div className="flex flex-column gap-3">
        {shownFields(registry, fields, side).map((field) => <Field key={field}
            id={prefix + '-' + field} value={values?.[field]} onChange={(next) => onChange({ ...values, [field]: next })}
            {...{ field, registry, side }} />)}
    </div>;
}
