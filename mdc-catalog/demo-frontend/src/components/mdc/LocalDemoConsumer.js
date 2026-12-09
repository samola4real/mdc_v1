import React, { useEffect, useRef, useState } from 'react';
import { Card } from 'primereact/card';
import { Dropdown } from 'primereact/dropdown';
import { Message } from 'primereact/message';
import { Toast } from 'primereact/toast';
import Button from './MaaSAIButton';
import { FieldGroup } from './LocalDemoFields';
import { checkDiscovery, checkRegistry, restrictedNotice, searchBody } from './localDemoModels';
import { formatCapabilityRange } from './searchResultFormatters';
import { createOfferingPdf, offeringPdfFilename } from './offeringPdf';
import { getCatalogFilters, getOffering, getProvider, searchServiceDiscovery } from '@/services/mdc';
import { useAuth } from '@/layout/context/AuthContext';

export function useDemoRegistry() {
    const [registry, setRegistry] = useState(null);
    const [error, setError] = useState('');
    const [attempt, setAttempt] = useState(0);
    useEffect(() => {
        let alive = true;
        getCatalogFilters().then(checkRegistry).then((data) => { if (alive) setRegistry(data); })
            .catch((failure) => { if (alive) setError(failure.message || 'The catalogue filters are unavailable.'); });
        return () => { alive = false; };
    }, [attempt]);
    return { registry, error, retry: () => { setError(''); setAttempt((value) => value + 1); } };
}

export function DemoRegistryStatus({ error, retry }) {
    return error
        ? <div className="flex flex-column align-items-start gap-2"><Message severity="error" text={error} />
            <Button label="Retry catalogue filters" onClick={retry} /></div>
        : <p role="status">Loading catalogue options?</p>;
}

const labelFor = (registry, key) => registry.field_definitions[key]?.label
    || key.replace(/_/g, ' ');

function valueText(value) {
    if (Array.isArray(value)) return value.map(valueText).join(', ');
    if (value && typeof value === 'object') {
        if (value.material) return value.material + (value.available_grades?.length ? ' (' + value.available_grades.join(', ') + ')' : '');
        if (value.process) return value.process + (value.delivery_mode ? ' (' + value.delivery_mode.replace(/_/g, ' ') + ')' : '');
        if (value.code) return value.code;
        if (value.max_weeks != null) return value.max_weeks + ' weeks maximum';
        return formatCapabilityRange(value);
    }
    return String(value);
}

function rows(registry, values) {
    return Object.entries(values ?? {}).filter(([key]) => key !== 'gear_quality' && key !== 'quality')
        .map(([key, value]) => ({ label: labelFor(registry, key), value: valueText(value) }));
}

function Result({ result, request, registry }) {
    const [details, setDetails] = useState(null);
    const [error, setError] = useState('');
    const [busy, setBusy] = useState(false);
    const toast = useRef(null);
    const compare = Object.entries(request.requirements ?? {}).flatMap(([group, fields]) => rows(registry, fields).map(({ label, value }) => ({
        label, requested: value, provided: valueText(({
            part_family_specifications: result.family_capabilities,
            part_type_specifications: result.part_type_capabilities?.[request.part_type],
            generic_requirements: {
                ...result.generic_capabilities, certifications: [...(result.certifications ?? []), ...(result.generic_capabilities?.certifications ?? [])]
            }
        })[group]?.[Object.keys(fields).find((key) => labelFor(registry, key) === label)] ?? 'See published capabilities'),
        status: 'Eligible'
    })));
    const partTypeLabel = registry.part_types.find((option) => option.value === request.part_type)?.label ?? request.part_type;
    const sections = [
        { title: 'Family specifications', rows: rows(registry, result.family_capabilities) },
        { title: partTypeLabel + ' specifications', rows: rows(registry, result.part_type_capabilities?.[request.part_type]) },
        { title: 'General capabilities', rows: rows(registry, result.generic_capabilities) },
        { title: 'Provider certifications', rows: rows(registry, { certifications: result.certifications ?? [] }).filter(({ value }) => value) }
    ].filter(({ rows: groupRows }) => groupRows.length);
    const load = async () => {
        if (details || busy) return;
        setBusy(true);
        setError('');
        try {
            const [provider, offering] = await Promise.all([getProvider(result.provider_id), getOffering(result.offering_id)]);
            const p = provider.data;
            const o = offering.data;
            if (p?.contract_version !== '2.0' || o?.contract_version !== '2.0' || p.provider_id !== result.provider_id
                || o.provider_id !== result.provider_id || o.offering_id !== result.offering_id || p.status !== 'active'
                || o.is_active !== true || o.family_capabilities?.gear_quality) throw new Error('The offering changed. Search again to check availability.');
            setDetails({ providerName: p.provider_name, offeringName: o.offering_name, offeringId: o.offering_id,
                partTypeLabel, sections: [
                    { title: 'Provider and service', rows: [
                        { label: 'Country', value: p.country },
                        { label: 'Provider description', value: p.custom_provider_fields?.description },
                        { label: 'Production mode', value: o.custom_offering_fields?.production_mode }
                    ].filter(({ value }) => value) },
                    ...sections
                ].filter(({ rows: groupRows }) => groupRows.length) });
        } catch (failure) {
            setError(failure.message || 'Published offering details could not be loaded.');
        } finally { setBusy(false); }
    };
    const download = async () => {
        try {
            const pdf = await createOfferingPdf(details, compare);
            pdf.save(offeringPdfFilename(result.offering_id));
        } catch {
            toast.current?.show({ severity: 'error', summary: 'The offering PDF could not be created.' });
        }
    };
    return <Card className="mdc-search-result">
        <Toast ref={toast} position="top-right" />
        <h3 className="mt-0">{result.offering_name}</h3>
        <p>{result.provider_name} ? {partTypeLabel}</p>
        <span className="font-semibold">Eligible</span>
        <details className="mt-3" onToggle={(event) => { if (event.currentTarget.open) load(); }}>
            <summary>View offering</summary>
            {busy && <p role="status">Loading published offering information?</p>}
            {error && <Message severity="error" text={error} />}
            {details && <>
                <h4>Requirement Comparison</h4>
                {compare.length ? <dl>{compare.map((item, index) => <React.Fragment key={item.label + index}>
                    <dt className="font-semibold">{item.label}</dt><dd>{item.requested}</dd>
                </React.Fragment>)}</dl> : <p>No additional requirements were specified.</p>}
                <h4>Manufacturing Capability Overview</h4>
                {details.sections.map(({ title, rows: groupRows }) => <section key={title}>
                    <h5>{title}</h5>
                    <dl>{groupRows.map(({ label, value }) => <React.Fragment key={label}>
                        <dt className="font-semibold">{label}</dt><dd>{value}</dd>
                    </React.Fragment>)}</dl>
                </section>)}
                <div className="flex flex-wrap gap-2">
                    <Button type="button" label="Download Offering" icon="pi pi-download" onClick={download} />
                    <Button type="button" label="Contact Provider" outlined onClick={() =>
                        toast.current?.show({ severity: 'info', summary: 'Contacting providers is a future implementation.' })} />
                </div>
            </>}
        </details>
    </Card>;
}

const empty = { family: 'gear', type: 'spur_gear' };

export default function LocalDemoConsumer() {
    const { registry, error, retry } = useDemoRegistry();
    const [form, setForm] = useState(empty);
    const [state, setState] = useState(null);
    const [busy, setBusy] = useState(false);
    const { demoActor } = useAuth();
    if (!registry) return <DemoRegistryStatus {...{ error, retry }} />;
    const types = registry.part_types.filter(({ part_family }) => part_family === form.family);
    const search = async (event) => {
        event.preventDefault();
        setBusy(true);
        setState(null);
        try {
            const request = searchBody(registry, form, demoActor, 'req-' + globalThis.crypto.randomUUID());
            const data = await searchServiceDiscovery(request);
            setState({ request, results: checkDiscovery(data, request) });
        } catch (failure) {
            setState({ error: Array.isArray(failure.details) ? failure.details.map((item) => item.message).join(' ')
                : failure.message || 'Service discovery is unavailable.' });
        } finally { setBusy(false); }
    };
    const group = (name, keys) => <FieldGroup {...{ registry, fields: keys, side: 'consumer' }}
        prefix={'search-' + name} values={form[name]} onChange={(value) => setForm({ ...form, [name]: value })} />;
    return <div className="flex flex-column gap-4">
        <Message severity="info" text={restrictedNotice} />
        <Card title="Manufacturing requirements">
            <form className="flex flex-column gap-3" onSubmit={search}>
                <label htmlFor="v2-family">Part family</label>
                <Dropdown inputId="v2-family" value={form.family} options={registry.part_families} optionLabel="label" optionValue="value"
                    onChange={(event) => setForm({ family: event.value, type: registry.part_types.find(({ part_family }) => part_family === event.value)?.value })} />
                <label htmlFor="v2-type">Part type</label>
                <Dropdown inputId="v2-type" value={form.type} options={types} optionLabel="label" optionValue="value"
                    onChange={(event) => setForm({ ...form, type: event.value, typeFields: undefined })} />
                {group('familyFields', registry.family_profiles[form.family]?.fields)}
                {group('typeFields', registry.part_type_profiles[form.type]?.fields)}
                {group('genericFields', registry.generic_profiles.consumer)}
                <div className="flex gap-2">
                    <Button type="submit" label="Search" icon="pi pi-search" loading={busy} />
                    <Button type="button" label="Reset" outlined disabled={busy} onClick={() => { setForm(empty); setState(null); }} />
                </div>
            </form>
        </Card>
        {state?.error && <Message severity="error" text={state.error} />}
        {state?.results && <section aria-label="Eligible offerings" className="flex flex-column gap-3">
            <h2>{state.results.length ? 'Eligible manufacturing offerings' : 'No eligible offerings'}</h2>
            {state.results.map((result) => <Result key={state.request.request_id + result.offering_id}
                {...{ result, request: state.request, registry }} />)}
        </section>}
    </div>;
}
