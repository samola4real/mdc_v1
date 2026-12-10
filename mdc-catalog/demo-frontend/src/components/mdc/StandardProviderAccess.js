import React, { useEffect, useState } from 'react';
import { Card } from 'primereact/card';
import { Message } from 'primereact/message';
import Button from './MaaSAIButton';
import StatusTag from './StatusTag';
import { TextField } from './LocalDemoFields';
import { CapabilityOverview, DemoNotice, DemoRegistryStatus, useDemoRegistry } from './LocalDemoConsumer';
import { OfferingFields, OfferingList, ProviderFields } from './LocalDemoProvider';
import { isStrongTag, offeringBody, present } from './localDemoModels';
import { capabilitySections, publicationErrorLabel, registryLabel } from './localDemoPresentation';
import { isProviderId } from '@/services/mdc/identity';
import { getOffering, getProvider, getTrustedProviderAccess, listProviderOfferings, validateProviderPublication } from '@/services/mdc';

const v2 = { headers: { 'X-MDC-Contract-Version': '2.0' } };
const assignmentMessage = 'Provider records require a verified account-to-provider assignment and a trusted-service connection.';
const adminMessage = 'Provider lookup and offering records require an approved server-side trusted-service connection.';
const stopped = 'The operational catalogue is read-only. Status changes, offering edits and deletions are disabled.';
const labelStatus = (value) => value ? value[0].toUpperCase() + value.slice(1) : 'Unknown';

function PublicationDraft({ registry, providerId, canValidate }) {
    const [provider, setProvider] = useState({ certifications: [] });
    const [offering, setOffering] = useState({ types: [], offering_id: providerId ? providerId + '_draft' : '' });
    const [result, setResult] = useState(null);
    const [busy, setBusy] = useState(false);
    const validate = async (event) => {
        event.preventDefault();
        if (!canValidate || busy || !registry) return;
        setBusy(true);
        setResult(null);
        try {
            const response = await validateProviderPublication({
                contract_version: '2.0', ...present(provider), provider_id: providerId, offerings: [offeringBody(registry, offering)]
            });
            if (response?.contract_version !== '2.0' || response.valid !== true) throw new Error('The validation result could not be confirmed.');
            setResult({ severity: 'success', message: 'Validation passed. The catalogue has not been changed.' });
        } catch (failure) {
            setResult({ severity: 'error', message: failure.message || 'The declaration could not be validated.', fields: failure.details });
        } finally { setBusy(false); }
    };

    return <Card title="Publication draft" className="mdc-local-card">
        <form className="mdc-local-stack" onSubmit={validate}>
            <p className="mdc-local-note">Explore the supported declarations. This draft stays on this page.</p>
            {registry && <fieldset className="mdc-local-stack mdc-local-editable" disabled={busy}>
                <ProviderFields {...{ registry }} creating draft={{ ...provider, provider_id: providerId }}
                    onChange={(next) => { setProvider(next); setResult(null); }}
                    assignmentHint={providerId ? 'This provider ID comes from your verified assignment.' : 'Your MaaSAI account needs an approved provider assignment before registration.'} />
                <h3>First manufacturing offering</h3>
                <OfferingFields {...{ registry }} creating assignmentPending={!providerId} prefix="standard-offer" draft={offering}
                    onChange={(next) => { setOffering(next); setResult(null); }} />
            </fieldset>}
            <div className="mdc-local-actions" aria-describedby="mdc-publication-unavailable">
                <Button type="submit" label="Validate provider" outlined disabled={!canValidate || !registry || busy} loading={busy} />
                <Button type="button" label="Register provider" disabled />
            </div>
            <p id="mdc-publication-unavailable" className="mdc-local-note">{canValidate
                ? 'Validation checks the declaration without saving it. Publication is disabled.'
                : 'Validation requires an approved trusted-service connection. Publication is disabled.'}</p>
            {result && <div role={result.severity === 'error' ? 'alert' : 'status'}>
                <Message severity={result.severity} text={result.message} />
                {Array.isArray(result.fields) && <ul>
                    {result.fields.map(({ field, message }, index) => <li key={index}>
                        {typeof field === 'string' && registry && <strong>{publicationErrorLabel(registry, field)} </strong>}{message}
                    </li>)}
                </ul>}
            </div>}
        </form>
    </Card>;
}

function RecordReader({ target, registry }) {
    const [record, setRecord] = useState(null);
    const [selected, setSelected] = useState(null);
    const [details, setDetails] = useState(null);
    const [error, setError] = useState('');

    useEffect(() => {
        let alive = true;
        Promise.all([getProvider(target, v2), listProviderOfferings(target, v2)]).then(([provider, listing]) => {
            if (provider.data?.contract_version !== '2.0' || provider.data.provider_id !== target || !isStrongTag(provider.etag)
                || listing?.contract_version !== '2.0' || listing.provider_id !== target || !Array.isArray(listing.offerings)) {
                throw new Error('The provider record could not be verified.');
            }
            if (alive) setRecord({ provider: provider.data, list: listing.offerings });
        }).catch((failure) => {
            if (alive) setError(failure.message || 'The provider could not be loaded.');
        });
        return () => { alive = false; };
    }, [target]);

    useEffect(() => {
        if (!selected) return undefined;
        let alive = true;
        getOffering(selected.id, v2).then(({ data, etag }) => {
            if (data?.contract_version !== '2.0' || data.provider_id !== target || data.offering_id !== selected.id || !isStrongTag(etag)) {
                throw new Error('The offering record could not be verified.');
            }
            if (alive) setDetails(data);
        }).catch((failure) => {
            if (alive) setError(failure.message || 'The offering could not be loaded.');
        });
        return () => { alive = false; };
    }, [selected, target]);

    const selectOffering = (id) => {
        setError('');
        setDetails(null);
        setSelected({ id });
    };
    return <div className="mdc-local-stack">
        {error && <Message severity="error" text={error} />}
        {!record && !error && <p role="status">Loading provider record…</p>}
        {record && <>
            <div className="mdc-local-header">
                <h3>{record.provider.provider_name}</h3>
                <StatusTag value={labelStatus(record.provider.status)} status={record.provider.status === 'active' ? 'success' : 'warning'} />
            </div>
            <div className="mdc-local-grid">
                <TextField id="trusted-provider-country" label="Country" value={record.provider.country} readOnly />
                <TextField id="trusted-provider-certifications" label="Provider certifications" readOnly
                    value={(record.provider.certifications ?? []).map(({ code }) => registryLabel(registry, 'certifications', code)).join(', ')} />
            </div>
            <h3>Manufacturing offerings</h3>
            <OfferingList list={record.list} registry={registry} readOnly onSelect={selectOffering} />
            {selected && !details && !error && <p role="status">Loading offering…</p>}
            {details && <section className="mdc-local-offering-editor" aria-label="Published offering">
                <h4>{details.offering_name}</h4>
                <CapabilityOverview sections={capabilitySections(registry, details,
                    (details.supported_part_types ?? []).map(({ part_type }) => part_type))} />
            </section>}
        </>}
    </div>;
}

export default function StandardProviderAccess({ admin = false }) {
    const { registry, error, retry } = useDemoRegistry();
    const [access, setAccess] = useState(null);
    const [accessError, setAccessError] = useState('');
    const [id, setId] = useState('');
    const [lookup, setLookup] = useState(null);

    useEffect(() => {
        let alive = true;
        getTrustedProviderAccess().then((result) => {
            if (alive) setAccess(result);
        }).catch((failure) => {
            if (alive) setAccessError(failure.message || 'Trusted service access could not be checked.');
        });
        return () => { alive = false; };
    }, []);

    const providerId = isProviderId(access?.provider_id) ? access.provider_id : null;
    const canLookup = access?.technical_admin === true;
    const active = admin ? canLookup : Boolean(providerId);
    const target = admin ? lookup?.id : providerId;

    return <div className="mdc-local">
        {!admin && <DemoNotice isolated={false} />}
        <Card title="Provider management" className="mdc-local-card">
            <div className="mdc-local-stack">
                {accessError && <Message severity="error" text={accessError} />}
                {!active && <Message severity="info" text={admin ? adminMessage : assignmentMessage} />}
                {admin && <form className="mdc-local-lookup" onSubmit={(event) => {
                    event.preventDefault();
                    if (canLookup && isProviderId(id)) setLookup({ id, count: (lookup?.count ?? 0) + 1 });
                }}>
                    <TextField id="v2-provider-lookup" label="Provider ID" disabled={!canLookup} value={id}
                        onChange={(value) => { setId(value.trim()); setLookup(null); }}
                        hint="Enter the exact provider ID for an authorized lookup." />
                    <Button type="submit" label="Load provider" icon="pi pi-search" disabled={!canLookup || !isProviderId(id)} />
                </form>}
                {active && target && registry && <RecordReader key={target + (lookup?.count ?? '')} {...{ target, registry }} />}
                {active && target && !registry && <DemoRegistryStatus {...{ error, retry }} />}
                <p className="mdc-local-note">{stopped}</p>
            </div>
        </Card>
        {!admin && <>
            {!registry && <DemoRegistryStatus {...{ error, retry }} />}
            <PublicationDraft key={providerId ?? 'unassigned'} {...{ registry, providerId }} canValidate={access?.can_validate === true} />
        </>}
    </div>;
}
