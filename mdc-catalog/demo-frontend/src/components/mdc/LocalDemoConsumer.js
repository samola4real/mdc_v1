import React, { useEffect, useRef, useState } from 'react';
import { Card } from 'primereact/card';
import { Dropdown } from 'primereact/dropdown';
import { Message } from 'primereact/message';
import { Toast } from 'primereact/toast';
import Button from './MaaSAIButton';
import StatusTag from './StatusTag';
import { CapabilitySection, FieldGroup } from './LocalDemoFields';
import { checkDiscovery, checkRegistry, hasValue, requirementErrors, restrictedNotice, searchBody } from './localDemoModels';
import { capabilitySections, comparisonRows, registryLabel } from './localDemoPresentation';
import { createOfferingPdf, offeringPdfFilename } from './offeringPdf';
import { getCatalogFilters, getOffering, getProvider, searchServiceDiscovery } from '@/services/mdc';
import { useAuth } from '@/layout/context/AuthContext';

export function useDemoRegistry() {
    const [registry, setRegistry] = useState(null);
    const [error, setError] = useState('');
    const [attempt, setAttempt] = useState(0);
    useEffect(() => {
        let alive = true;
        getCatalogFilters({ headers: { 'X-MDC-Contract-Version': '2.0' } }).then(checkRegistry).then((data) => { if (alive) setRegistry(data); })
            .catch((failure) => { if (alive) setError(failure.message || 'The catalogue filters are unavailable.'); });
        return () => { alive = false; };
    }, [attempt]);
    return { registry, error, retry: () => { setError(''); setAttempt((value) => value + 1); } };
}

export function DemoRegistryStatus({ error, retry }) {
    return error
        ? <div className="flex flex-column align-items-start gap-2"><Message severity="error" text={error} />
            <Button label="Retry catalogue filters" onClick={retry} /></div>
        : <p role="status">Loading catalogue options…</p>;
}

export function DemoNotice({ isolated = true }) {
    return <aside className="mdc-local-notice">
        <StatusTag value={isolated ? 'Isolated local demonstration' : 'Restricted API v2'} status="info" />
        <p>{isolated ? restrictedNotice : 'Gear-quality requirements and declarations are temporarily unavailable. Published quality evidence is retained.'}</p>
    </aside>;
}

function Result({ result, request, registry, isolated }) {
    const [details, setDetails] = useState(null);
    const [error, setError] = useState('');
    const [busy, setBusy] = useState(false);
    const toast = useRef(null);
    const compare = comparisonRows(registry, request, result);
    const partTypeLabel = registryLabel(registry, 'part_types', request.part_type);
    const familyLabel = registryLabel(registry, 'part_families', result.part_family);
    const published = {
        providerName: result.provider_name, offeringName: result.offering_name, offeringId: result.offering_id,
        partTypeLabel, sections: [
            ...(result.country ? [{ title: 'Provider and service', rows: [{ label: 'Country', value: result.country }] }] : []),
            ...capabilitySections(registry, result, [request.part_type])
        ]
    };
    const displayed = isolated ? details : published;
    const load = async () => {
        if (!isolated || details || busy) return;
        setBusy(true);
        setError('');
        try {
            const [provider, offering] = await Promise.all([getProvider(result.provider_id), getOffering(result.offering_id)]);
            const p = provider.data;
            const o = offering.data;
            if (p?.contract_version !== '2.0' || o?.contract_version !== '2.0' || p.provider_id !== result.provider_id
                || o.provider_id !== result.provider_id || o.offering_id !== result.offering_id || p.status !== 'active'
                || o.is_active !== true || o.family_capabilities?.gear_quality) throw new Error('The offering changed. Search again to check availability.');
            const profile = [
                { label: 'Country', value: p.country },
                { label: 'Provider description', value: p.custom_provider_fields?.description },
                { label: 'Production mode', value: o.custom_offering_fields?.production_mode }
            ].filter(({ value }) => value);
            setDetails({ providerName: p.provider_name, offeringName: o.offering_name, offeringId: o.offering_id,
                partTypeLabel, sections: [
                    ...(profile.length ? [{ title: 'Provider and service', rows: profile }] : []),
                    ...capabilitySections(registry, result, [request.part_type])
                ] });
        } catch (failure) {
            setError(failure.message || 'Published offering details could not be loaded.');
        } finally { setBusy(false); }
    };
    const download = async () => {
        try {
            const rows = compare.map(({ label, requested, provided, unit, status }) => ({
                label: unit ? label + ' (' + unit + ')' : label, requested, provided, status
            }));
            const pdf = await createOfferingPdf(displayed, rows);
            pdf.save(offeringPdfFilename(result.offering_id));
        } catch {
            toast.current?.show({ severity: 'error', summary: 'The offering PDF could not be created.' });
        }
    };
    return <Card className="mdc-local-card mdc-search-result">
        <Toast ref={toast} position="top-right" />
        <div className="mdc-local-header">
            <div>
                <h3>{result.offering_name}</h3>
                <p>{[result.provider_name, result.country].filter(Boolean).join(' · ')}</p>
                <p>{[familyLabel, partTypeLabel].filter(Boolean).join(' / ')}</p>
            </div>
            <StatusTag value="Eligible" status="success" />
        </div>
        <details className="mdc-local-section" onToggle={(event) => { if (event.currentTarget.open) load(); }}>
            <summary>View offering</summary>
            <div className="mdc-local-section-content">
                {busy && <p role="status">Loading published offering information…</p>}
                {error && <div className="flex flex-column align-items-start gap-2">
                    <Message severity="error" text={error} />
                    <Button type="button" label="Retry details" outlined onClick={load} />
                </div>}
                {displayed && <>
                    {!isolated && <p className="mdc-local-note">Details below come from the published discovery result. Additional provider and offering records require trusted-service access.</p>}
                    <h4>Requirement Comparison</h4>
                    {compare.length ? <div className="mdc-local-table-wrap" tabIndex={0} role="region" aria-label="Requirement comparison">
                        <table className="mdc-local-table">
                            <thead><tr>{['Specification', 'Requested', 'Offered', 'Unit', 'Matching status'].map(
                                (label) => <th key={label} scope="col">{label}</th>)}</tr></thead>
                            <tbody>{compare.map((item) => <tr key={item.key}>
                                <th scope="row">{item.label}</th><td>{item.requested}</td><td>{item.provided}</td>
                                <td>{item.unit ?? '—'}</td><td>{item.status}</td>
                            </tr>)}</tbody>
                        </table>
                    </div> : <p>No additional requirements were specified.</p>}
                    <h4>Manufacturing Capability Overview</h4>
                    <CapabilityOverview sections={displayed.sections} />
                    <div className="mdc-local-actions">
                        <Button type="button" label="Download Offering" icon="pi pi-download" onClick={download} />
                        <Button type="button" label="Contact Provider" outlined onClick={() =>
                            toast.current?.show({ severity: 'info', summary: 'Contacting providers is a future implementation.' })} />
                    </div>
                </>}
            </div>
        </details>
    </Card>;
}

export function CapabilityOverview({ sections }) {
    return <div className="mdc-local-grid mdc-local-overview">
        {sections.map(({ title, rows }) => <section key={title}>
            <h5>{title}</h5>
            <dl>{rows.map(({ label, value }) => <React.Fragment key={label}>
                <dt>{label}</dt><dd>{value}</dd>
            </React.Fragment>)}</dl>
        </section>)}
    </div>;
}

const empty = { family: 'gear', type: 'spur_gear' };

export default function MdcV2Consumer({ isolated = false }) {
    const { registry, error, retry } = useDemoRegistry();
    const [form, setForm] = useState(empty);
    const [state, setState] = useState(null);
    const [busy, setBusy] = useState(false);
    const { demoActor } = useAuth();
    if (!registry) return <DemoRegistryStatus {...{ error, retry }} />;
    const types = registry.part_types.filter(({ part_family }) => part_family === form.family);
    const search = async (event) => {
        event.preventDefault();
        if (busy) return;
        const request = searchBody(registry, form, isolated ? demoActor : undefined, 'req-' + globalThis.crypto.randomUUID());
        const errors = Object.values(request.requirements ?? {}).flatMap((fields) => requirementErrors(registry, fields));
        if (errors.length) {
            setState({ error: errors.join(' ') });
            return;
        }
        setBusy(true);
        setState(null);
        try {
            const data = await searchServiceDiscovery(request);
            setState({ request, results: checkDiscovery(data, request) });
        } catch (failure) {
            setState({ error: Array.isArray(failure.details) ? failure.details.map((item) => item.message).join(' ')
                : failure.message || 'Service discovery is unavailable.' });
        } finally { setBusy(false); }
    };
    const group = (name, keys, title, initiallyOpen) => keys?.length > 0 && <CapabilitySection
        title={title + (hasValue(form[name]) ? ' · Requirements set' : '')} initiallyOpen={initiallyOpen}>
        <FieldGroup {...{ registry, fields: keys, side: 'consumer' }} prefix={'search-' + name} values={form[name]}
            onChange={(value) => setForm((draft) => ({ ...draft, [name]: value }))} />
    </CapabilitySection>;
    return <div className="mdc-local">
        <DemoNotice isolated={isolated} />
        <Card title="Manufacturing requirements" className="mdc-local-card">
            <form className="mdc-local-stack" onSubmit={search}>
                <div className="mdc-local-grid">
                    <div className="mdc-local-field">
                        <label htmlFor="v2-family">Part family</label>
                        <Dropdown inputId="v2-family" value={form.family} options={registry.part_families} optionLabel="label" optionValue="value"
                            onChange={(event) => setForm({ family: event.value, genericFields: form.genericFields,
                                type: registry.part_types.find(({ part_family }) => part_family === event.value)?.value })} />
                    </div>
                    <div className="mdc-local-field">
                        <label htmlFor="v2-type">Part type</label>
                        <Dropdown inputId="v2-type" value={form.type} options={types} optionLabel="label" optionValue="value"
                            onChange={(event) => setForm({ ...form, type: event.value, typeFields: undefined })} />
                    </div>
                </div>
                <p className="mdc-local-note">Technical requirements are optional. Every requirement you enter must be met.</p>
                {group('familyFields', registry.family_profiles[form.family]?.fields, 'Family specifications', true)}
                {group('typeFields', registry.part_type_profiles[form.type]?.fields, 'Part specifications')}
                {group('genericFields', registry.generic_profiles.consumer, 'Materials, processes and other requirements')}
                <div className="mdc-local-actions">
                    <Button type="submit" label="Search" icon="pi pi-search" loading={busy} />
                    <Button type="button" label="Reset" outlined disabled={busy} onClick={() => { setForm(empty); setState(null); }} />
                </div>
                {state?.error && <Message severity="error" text={state.error} />}
            </form>
        </Card>
        {busy && <p role="status">Searching eligible manufacturing offerings…</p>}
        {state?.results && <section aria-label="Eligible offerings" className="mdc-local-stack">
            <h2 role="status">{state.results.length > 0 ? state.results.length + ' eligible manufacturing '
                + (state.results.length === 1 ? 'offering' : 'offerings') : 'No eligible offerings'}</h2>
            {!state.results.length && <p className="mdc-local-note">No published offering meets all the submitted requirements. Edit them and search again.</p>}
            {state.results.map((result) => <Result key={state.request.request_id + result.offering_id}
                {...{ result, request: state.request, registry, isolated }} />)}
        </section>}
    </div>;
}
