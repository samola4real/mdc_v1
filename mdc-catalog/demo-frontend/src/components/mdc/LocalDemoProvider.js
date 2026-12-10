import React, { useCallback, useEffect, useRef, useState } from 'react';
import { Card } from 'primereact/card';
import { Dialog } from 'primereact/dialog';
import { Dropdown } from 'primereact/dropdown';
import { Message } from 'primereact/message';
import { MultiSelect } from 'primereact/multiselect';
import Button from './MaaSAIButton';
import StatusTag from './StatusTag';
import { CapabilitySection, FieldGroup, TextField } from './LocalDemoFields';
import { CapabilityOverview, DemoNotice, DemoRegistryStatus, useDemoRegistry } from './LocalDemoConsumer';
import { checkReceipt, isStrongTag, offeringBody, offeringPatch, present, receiptFeedback } from './localDemoModels';
import { capabilitySections, publicationErrorLabel, registryLabel } from './localDemoPresentation';
import {
    createOffering, deleteOffering, deleteProvider, getOffering, getProvider, listProviderOfferings, registerProvider,
    updateOffering, updateProvider, validateProviderPublication
} from '@/services/mdc';
import { isOfferingId, isProviderId } from '@/services/mdc/identity';

const demoProvider = 'demo20f_brackets';
const blankOffer = () => ({ part_family: 'metal_part', types: ['bracket'], is_active: true });
const blankProvider = { provider_id: demoProvider, provider_name: '', country: '', certifications: [] };
const states = ['draft', 'active', 'suspended', 'archived'].map((value) => ({
    value, label: value[0].toUpperCase() + value.slice(1)
}));

const completed = (message, receipt) => ({ severity: 'success', message, receipt });
const pendingMessage = 'A saved change is awaiting semantic publication. Ask the demo operator to recover it. Once recovery is confirmed, reopen the demo in a fresh tab.';

function Feedback({ value, registry }) {
    if (!value) return null;
    const items = value.details?.filter((item) => typeof item.field === 'string' && typeof item.message === 'string') ?? [];
    const receipt = value.receipt;
    const identifiers = receipt && [receipt.provider_id, receipt.offering_id, ...(receipt.offering_ids ?? [])].filter(Boolean);
    return <div className="mdc-local-feedback" role={value.severity === 'error' ? 'alert' : 'status'}>
        <Message severity={value.severity} text={items.length ? 'Review these fields and try again.' : value.message} />
        {items.length > 0 && <ul>
            {items.map(({ field, message }, index) => <li key={field + index}>
                <strong>{publicationErrorLabel(registry, field)}</strong> {message}
            </li>)}
        </ul>}
        {receipt && <p className="mdc-local-note">
            {receipt.status === 'completed' ? 'Semantic publication confirmed' : 'Semantic publication pending'}
            {identifiers.length ? ' · ' + identifiers.join(', ') : ''}
        </p>}
    </div>;
}

const failureFeedback = (failure) => ({
    ...receiptFeedback(failure),
    details: Array.isArray(failure?.details) ? failure.details : undefined,
    receipt: failure?.receipt?.status === 'publication_pending' ? failure.receipt : undefined
});

export function ProviderFields({ draft, onChange, registry, creating, admin = false, assignmentHint }) {
    const prefix = creating ? 'register-' : 'edit-';
    const certificationId = prefix + 'provider-certs';
    const field = (key, label) => <TextField id={prefix + key} {...{ label }}
        value={draft[key]} required onChange={(next) => onChange({ ...draft, [key]: next })} />;
    return <div className="mdc-local-grid">
        {creating && <TextField id="register-provider-id" label="Assigned provider ID" value={draft.provider_id} readOnly
            hint={assignmentHint ?? 'This fixed identifier links your local account to the provider and its offerings.'} />}
        {field('provider_name', 'Provider name')}
        {field('country', 'Country')}
        <div className="mdc-local-field">
            <label htmlFor={certificationId}>Provider certifications</label>
            <MultiSelect inputId={certificationId} value={draft.certifications?.map(({ code }) => code) ?? []}
                options={registry.certifications} optionLabel="label" optionValue="value" display="chip"
                onChange={(event) => onChange({ ...draft, certifications: event.value.map((code) =>
                    draft.certifications?.find((item) => item.code === code) ?? { code }) })} />
        </div>
        {admin && <div className="mdc-local-field">
            <label htmlFor="v2-provider-status">Provider status</label>
            <Dropdown inputId="v2-provider-status" value={draft.status} options={states}
                onChange={(event) => onChange({ ...draft, status: event.value })} />
        </div>}
    </div>;
}

export function OfferingFields({ draft, onChange, registry, creating, prefix, assignmentPending = false }) {
    const group = (key, fields, title) => fields?.length > 0 && <CapabilitySection title={title}>
        <FieldGroup {...{ registry, fields }} side="provider" prefix={prefix + '-' + key} values={draft[key]}
            onChange={(next) => onChange({ ...draft, [key]: next })} />
    </CapabilitySection>;
    return <div className="mdc-local-stack">
        <div className="mdc-local-grid">
            {creating && <TextField id={prefix + '-id'} label="Offering ID" value={draft.offering_id} required readOnly={assignmentPending}
                onChange={(next) => onChange({ ...draft, offering_id: next })} />}
            <TextField id={prefix + '-name'} label="Offering name" value={draft.offering_name} required
                onChange={(next) => onChange({ ...draft, offering_name: next })} />
            <div className="mdc-local-field">
                <label htmlFor={prefix + '-family'}>Part family</label>
                <Dropdown inputId={prefix + '-family'} disabled={!creating} value={draft.part_family}
                    options={registry.part_families} optionLabel="label" optionValue="value"
                    onChange={(event) => onChange({ ...draft, part_family: event.value, types: [], family_capabilities: {}, part_type_capabilities: {} })} />
            </div>
            <div className="mdc-local-field">
                <label htmlFor={prefix + '-types'}>Supported part types</label>
                <MultiSelect inputId={prefix + '-types'} value={draft.types}
                    options={registry.part_types.filter(({ part_family }) => part_family === draft.part_family)}
                    optionLabel="label" optionValue="value" onChange={(event) => onChange({ ...draft, types: event.value })} />
            </div>
            <TextField id={prefix + '-production-mode'} label="Production mode" value={draft.custom_offering_fields?.production_mode}
                onChange={(next) => onChange({ ...draft, custom_offering_fields: { ...draft.custom_offering_fields, production_mode: next } })} />
            {!creating && <label className="flex align-items-center gap-2">
                <input type="checkbox" checked={Boolean(draft.is_active)} onChange={(event) => onChange({ ...draft, is_active: event.target.checked })} />
                Offering active
            </label>}
        </div>
        {group('family_capabilities', registry.family_profiles[draft.part_family]?.fields, 'Family specifications')}
        {draft.types.map((type) => {
            const fields = registry.part_type_profiles[type]?.fields;
            return fields?.length > 0 && <CapabilitySection key={type} title={registryLabel(registry, 'part_types', type) + ' specifications'}>
                <FieldGroup {...{ registry, fields }} side="provider" prefix={prefix + '-' + type} values={draft.part_type_capabilities?.[type]}
                    onChange={(next) => onChange({ ...draft, part_type_capabilities: { ...draft.part_type_capabilities, [type]: next } })} />
            </CapabilitySection>;
        })}
        {group('generic_capabilities', registry.generic_profiles.provider, 'General capabilities')}
    </div>;
}

function Registration({ registry, onRegistration, onPending }) {
    const [provider, setProvider] = useState(blankProvider);
    const [offer, setOffer] = useState(() => ({ ...blankOffer(), offering_id: demoProvider + '_primary' }));
    const [validated, setValidated] = useState(null);
    const [feedback, setFeedback] = useState(null);
    const busy = useRef(false);
    const [submitting, setSubmitting] = useState(false);
    const payload = { contract_version: '2.0', ...present(provider), offerings: [offeringBody(registry, offer)] };
    const snapshot = JSON.stringify(payload);
    const apply = async (register) => {
        if (busy.current || feedback?.locked || (register && validated !== snapshot)) return;
        if (!isOfferingId(offer.offering_id, provider.provider_id)) {
            setFeedback({ severity: 'error', message: 'Use an offering ID beginning with ' + provider.provider_id + '_.' });
            return;
        }
        busy.current = true;
        setSubmitting(true);
        setFeedback(null);
        try {
            if (register) {
                const response = await registerProvider(payload);
                const result = checkReceipt(response, { status: 201, registration: true,
                    providerId: provider.provider_id, offeringId: offer.offering_id });
                await onRegistration(result);
            } else {
                setValidated(null);
                const result = await validateProviderPublication(payload);
                if (result?.contract_version !== '2.0' || result.valid !== true) throw new Error('Validation could not be confirmed.');
                setValidated(snapshot);
                setFeedback(completed('Validation passed. You can now register this exact proposal.'));
            }
        } catch (failure) {
            const result = failureFeedback(failure);
            if (register && result.receipt) onPending(result);
            else setFeedback(register ? result : { ...result, locked: false });
        } finally {
            busy.current = false;
            setSubmitting(false);
        }
    };
    return <Card title="Register provider" className="mdc-local-card">
        <form className="mdc-local-stack" onSubmit={(event) => { event.preventDefault(); apply(false); }}>
            <p className="mdc-local-note">Validate the provider and first offering before publishing them to the demonstration catalogue.</p>
            <fieldset className="mdc-local-stack mdc-local-editable" disabled={submitting || feedback?.locked}>
                <ProviderFields {...{ registry }} draft={provider} onChange={(next) => { setProvider(next); setValidated(null); }} creating />
                <h3>First manufacturing offering</h3>
                <OfferingFields {...{ registry }} prefix="registration-offer" draft={offer} onChange={(next) => { setOffer(next); setValidated(null); }} creating />
            </fieldset>
            <Feedback value={feedback} registry={registry} />
            <div className="mdc-local-actions">
                <Button type="submit" label="Validate provider" outlined disabled={submitting || feedback?.locked} />
                <Button type="button" label="Register provider" onClick={() => apply(true)}
                    loading={submitting} disabled={snapshot !== validated || feedback?.locked} />
            </div>
        </form>
    </Card>;
}

const rawProvider = (data) => Object.fromEntries(['provider_id', 'provider_name', 'country', 'status', 'certifications'].map((key) => [key, data[key]]));
const rawOffer = (data) => ({
    ...data, types: data.supported_part_types.map(({ part_type }) => part_type),
    custom_offering_fields: { ...data.custom_offering_fields }
});

async function readProvider(target) {
    const detail = await getProvider(target);
    if (detail.data?.contract_version !== '2.0' || detail.data.provider_id !== target || !isStrongTag(detail.etag)) {
        throw new Error('The current provider revision could not be verified.');
    }
    const list = await listProviderOfferings(target).catch(() => {
        throw new Error('The provider was found, but its offering list could not be loaded.');
    });
    if (list?.contract_version !== '2.0' || list.provider_id !== target || !Array.isArray(list.offerings)
        || list.offerings.some((item) => !isOfferingId(item.offering_id, target))) {
        throw new Error('The current offering list could not be verified.');
    }
    return { detail, list: list.offerings };
}

async function readOffering(target, parent) {
    const detail = await getOffering(target);
    if (detail.data?.contract_version !== '2.0' || detail.data.provider_id !== parent
        || detail.data.offering_id !== target || !isStrongTag(detail.etag)) {
        throw new Error('The current offering revision could not be verified.');
    }
    return detail;
}

const providerStatusLabel = (status) => states.find(({ value }) => value === status)?.label ?? 'Unknown';
const statusTag = (isActive) => isActive ? 'success' : 'warning';

export function OfferingList({ list, registry, admin, disabled, onSelect, onDelete, readOnly = false }) {
    if (!list.length) return <p className="mdc-local-note">This provider has no published offerings.</p>;
    return <div className="mdc-local-table-wrap" tabIndex={0} role="region" aria-label="Manufacturing offerings">
        <table className="mdc-local-table">
            <thead><tr>{['Offering', 'Part family / type', 'Status', 'Actions'].map(
                (label) => <th scope="col" key={label}>{label}</th>)}</tr></thead>
            <tbody>{list.map((item) => <tr key={item.offering_id}>
                <th scope="row">{item.offering_name}<small className="mdc-local-note">{item.offering_id}</small></th>
                <td>{registryLabel(registry, 'part_families', item.part_family)}
                    <small className="mdc-local-note">{item.supported_part_types?.map(({ part_type }) =>
                        registryLabel(registry, 'part_types', part_type)).join(', ')}</small></td>
                <td><StatusTag value={item.is_active === true ? 'Active' : item.is_active === false ? 'Inactive' : 'Unknown'}
                    status={statusTag(item.is_active === true)} /></td>
                <td><div className="mdc-local-actions">
                    <Button type="button" outlined label={readOnly ? 'View offering' : 'View & edit'} aria-label={(readOnly ? 'View ' : 'View and edit ') + item.offering_name}
                        disabled={disabled} onClick={() => onSelect(item.offering_id)} />
                    {admin && !readOnly && <Button type="button" outlined icon="pi pi-trash" severity="danger"
                        aria-label={'Delete ' + item.offering_name} disabled={disabled} onClick={() => onDelete(item.offering_id)} />}
                </div></td>
            </tr>)}</tbody>
        </table>
    </div>;
}

function useOperation() {
    const active = useRef(false);
    const [busy, setBusy] = useState(false);
    const run = async (operation) => {
        if (active.current) return;
        active.current = true;
        setBusy(true);
        try { await operation(); }
        finally { active.current = false; setBusy(false); }
    };
    return { busy, run };
}

function Management({ registry, admin }) {
    const [id, setId] = useState(admin ? '' : demoProvider);
    const [provider, setProvider] = useState(null);
    const [providerDraft, setProviderDraft] = useState(null);
    const [list, setList] = useState([]);
    const [offer, setOffer] = useState(null);
    const [offerDraft, setOfferDraft] = useState(null);
    const [mode, setMode] = useState('view');
    const [missing, setMissing] = useState(false);
    const [initialLoading, setInitialLoading] = useState(!admin);
    const [feedback, setFeedback] = useState(null);
    const [deletion, setDeletion] = useState(null);
    const [pending, setPending] = useState(false);
    const { busy, run } = useOperation();
    const storageKey = 'mdc20f-pending-' + (admin ? 'admin' : demoProvider);
    const applyProvider = useCallback(({ detail, list: offerings }) => {
        setProvider(detail);
        setProviderDraft(rawProvider(detail.data));
        setList(offerings);
        setMissing(false);
    }, []);
    const clearOffering = () => { setOffer(null); setOfferDraft(null); setMode('view'); };
    const notePending = (result) => {
        setPending(true);
        setFeedback(result);
        try { sessionStorage.setItem(storageKey, 'true'); } catch { /* The current page still blocks replay. */ }
    };

    useEffect(() => {
        let alive = true;
        try {
            if (sessionStorage.getItem(storageKey) === 'true') {
                setPending(true);
                setFeedback({ severity: 'warn', message: pendingMessage });
            }
        } catch { /* The current page still blocks replay. */ }
        if (!admin) {
            readProvider(demoProvider).then((record) => { if (alive) applyProvider(record); }).catch((failure) => {
                if (!alive) return;
                if (failure.status === 404) setMissing(true);
                else setFeedback({ severity: 'error', message: failure.message || 'Provider lookup failed.' });
            }).finally(() => { if (alive) setInitialLoading(false); });
        }
        return () => { alive = false; };
    }, [admin, applyProvider, storageKey]);

    const load = (event) => {
        event.preventDefault();
        if (pending || initialLoading || !isProviderId(id)) return;
        run(async () => {
            setFeedback(null);
            setProvider(null);
            setMissing(false);
            clearOffering();
            try { applyProvider(await readProvider(id)); }
            catch (failure) {
                if (failure.status === 404 && !admin) setMissing(true);
                else setFeedback({ severity: 'error', message: failure.status === 404
                    ? 'No provider was found for this ID.' : failure.message || 'Provider lookup failed.' });
            }
        });
    };
    const selectOffer = (target, deleting = false) => run(async () => {
        setFeedback(null);
        try {
            const detail = await readOffering(target, provider.data.provider_id);
            if (deleting) setDeletion({ type: 'offering', detail });
            else {
                setOffer(detail);
                setOfferDraft(rawOffer(detail.data));
                setMode('view');
            }
        } catch (failure) {
            setFeedback({ severity: 'error', message: failure.message || 'Offering lookup failed.' });
        }
    });

    const write = (op, target) => {
        if (!provider || pending || feedback?.locked || (target && !admin)) return;
        run(async () => {
            const providerId = provider.data.provider_id;
            const offeringId = offerDraft?.offering_id;
            let action;
            let rule = { status: 200, providerId };
            if (op === 'provider') {
                const initial = rawProvider(provider.data);
                const patch = Object.fromEntries(['provider_name', 'country', 'certifications', ...(admin ? ['status'] : [])]
                    .filter(key => JSON.stringify(initial[key]) !== JSON.stringify(providerDraft[key]))
                    .map(key => [key, providerDraft[key]]));
                if (!Object.keys(patch).length) { setFeedback(completed('There are no provider changes to save.')); return; }
                action = () => updateProvider(providerId, patch, provider.etag);
            } else if (op === 'add' || op === 'offering') {
                if (!isOfferingId(offeringId, providerId)) {
                    setFeedback({ severity: 'error', message: 'Use an offering ID beginning with ' + providerId + '_.' });
                    return;
                }
                rule = { ...rule, offeringId, status: op === 'add' ? 201 : 200 };
                if (op === 'add') action = () => createOffering(providerId, offeringBody(registry, offerDraft));
                else {
                    const patch = offeringPatch(registry, rawOffer(offer.data), offerDraft);
                    if (!Object.keys(patch).length) { setFeedback(completed('There are no offering changes to save.')); return; }
                    action = () => updateOffering(offeringId, patch, offer.etag);
                }
            } else if (target?.type === 'provider') {
                rule.deletion = true;
                action = () => deleteProvider(providerId, target.detail.etag);
            } else if (target?.type === 'offering') {
                rule = { ...rule, deletion: true, offeringId: target.detail.data.offering_id };
                action = () => deleteOffering(rule.offeringId, target.detail.etag);
            }
            if (!action) return;
            setFeedback(null);
            try {
                const receipt = checkReceipt(await action(), rule);
                setFeedback(completed(receipt.message, receipt));
                if (target?.type === 'provider') {
                    setProvider(null);
                    setList([]);
                    clearOffering();
                    return;
                }
                try {
                    applyProvider(await readProvider(providerId));
                    if (op === 'add' || op === 'offering') {
                        const detail = await readOffering(offeringId, providerId);
                        setOffer(detail);
                        setOfferDraft(rawOffer(detail.data));
                        setMode('view');
                    }
                    if (target?.type === 'offering' && offeringId === rule.offeringId) clearOffering();
                } catch {
                    setFeedback({ locked: true, severity: 'warn', receipt,
                        message: 'Publication completed, but the latest record could not be loaded. Reload the provider before editing.' });
                }
            } catch (failure) {
                const result = failureFeedback(failure);
                if (result.receipt) notePending(result);
                else setFeedback(result);
            }
        });
    };
    const onRegistration = async (receipt) => {
        setMissing(false);
        try {
            applyProvider(await readProvider(demoProvider));
            setFeedback(completed(receipt.message, receipt));
        } catch {
            setFeedback({ severity: 'warn', receipt, message: 'Registration completed. Reload the provider to see the current record.' });
        }
    };
    if (!admin && missing && !pending) return <Registration {...{ registry, onRegistration }} onPending={notePending} />;
    const locked = Boolean(pending || busy || feedback?.locked);
    const confirmDeletion = () => {
        const target = deletion;
        setDeletion(null);
        write('delete', target);
    };
    return <Card title="Provider management" className="mdc-local-card">
        <div className="mdc-local-stack">
            <form className="mdc-local-lookup" onSubmit={load}>
                <TextField id="v2-provider-lookup" label={admin ? 'Provider ID' : 'Assigned provider ID'} value={id}
                    hint={admin ? 'Enter the exact provider ID to manage its record and offerings.' : 'This identifier links your demo account to its provider record.'}
                    onChange={(next) => { setId(next.trim()); setProvider(null); clearOffering(); setFeedback(null); }}
                    required readOnly={!admin} disabled={pending || busy} />
                <Button type="submit" label={provider && !admin ? 'Reload provider' : 'Load provider'} icon="pi pi-search"
                    outlined={Boolean(provider)} disabled={pending || busy || initialLoading || !isProviderId(id)} />
            </form>
            {initialLoading && <p role="status">Loading your provider record…</p>}
            {feedback && <Feedback value={feedback} registry={registry} />}
            {provider && <>
                <div className="mdc-local-header">
                    <h3>{provider.data.provider_name}</h3>
                    <StatusTag value={providerStatusLabel(provider.data.status)} status={statusTag(provider.data.status === 'active')} />
                </div>
                <form className="mdc-local-stack" onSubmit={(event) => { event.preventDefault(); write('provider'); }}>
                    <fieldset className="mdc-local-editable" disabled={locked}>
                        <ProviderFields {...{ registry, admin }} draft={providerDraft} onChange={setProviderDraft} />
                    </fieldset>
                    <div className="mdc-local-actions"><Button type="submit" label="Save provider" disabled={locked} /></div>
                </form>
                <div className="mdc-local-header">
                    <h3>Manufacturing offerings <span className="mdc-local-note">({list.length})</span></h3>
                    {!admin && <Button type="button" label="Add offering" icon="pi pi-plus" disabled={locked} onClick={() => {
                        setFeedback(null); setMode('add'); setOffer(null);
                        setOfferDraft({ ...blankOffer(), offering_id: provider.data.provider_id + '_flexible' });
                    }} />}
                </div>
                <OfferingList {...{ list, registry, admin }} disabled={locked} onSelect={selectOffer} onDelete={(target) => selectOffer(target, true)} />
                {offerDraft && <section className="mdc-local-offering-editor" aria-label="Selected offering">
                    <div className="mdc-local-header">
                        <div>
                            <h4>{mode === 'add' ? 'New offering' : offer.data.offering_name}</h4>
                            {mode !== 'add' && <p className="mdc-local-note">{offer.data.offering_id}</p>}
                        </div>
                        <Button type="button" label="Close offering" outlined disabled={busy} onClick={clearOffering} />
                    </div>
                    {mode === 'view' ? <>
                        <CapabilityOverview sections={capabilitySections(registry, offer.data, offerDraft.types)} />
                        <div className="mdc-local-actions">
                            <Button type="button" label="Edit offering" icon="pi pi-pencil" disabled={locked} onClick={() => setMode('edit')} />
                        </div>
                    </> : <form className="mdc-local-stack" onSubmit={(event) => {
                        event.preventDefault(); write(mode === 'add' ? 'add' : 'offering');
                    }}>
                        <fieldset className="mdc-local-editable" disabled={locked}>
                            <OfferingFields {...{ registry }} prefix="management-offer" draft={offerDraft} onChange={setOfferDraft} creating={mode === 'add'} />
                        </fieldset>
                        <p className="mdc-local-note">Saving publishes the changes. The catalogue validates the submitted values before committing them.</p>
                        {feedback && <Feedback value={feedback} registry={registry} />}
                        <div className="mdc-local-actions">
                            <Button type="submit" label={mode === 'add' ? 'Publish offering' : 'Save offering'} disabled={locked} />
                            <Button type="button" label="Cancel edit" outlined disabled={locked} onClick={() => {
                                if (mode === 'add') clearOffering();
                                else { setOfferDraft(rawOffer(offer.data)); setMode('view'); }
                            }} />
                        </div>
                    </form>}
                </section>}
                {admin && <div className="mdc-local-danger">
                    <Button type="button" label="Delete provider" icon="pi pi-trash" severity="danger" outlined
                        disabled={locked} onClick={() => setDeletion({ type: 'provider', detail: provider })} />
                    <p className="mdc-local-note">Permanently remove this provider and its offerings from the catalogue.</p>
                </div>}
            </>}
        </div>
        {deletion && <Dialog visible modal header={'Delete ' + deletion.type} onHide={() => setDeletion(null)}
            style={{ width: 'min(32rem, calc(100vw - 2rem))' }} footer={<div className="mdc-local-actions">
                <Button type="button" label="Cancel" outlined autoFocus onClick={() => setDeletion(null)} />
                <Button type="button" label={'Permanently delete ' + deletion.type} severity="danger" onClick={confirmDeletion} />
            </div>}>
            <p><strong>{deletion.detail.data[deletion.type + '_name']}</strong> ({deletion.detail.data[deletion.type + '_id']})</p>
            <p>{deletion.type === 'provider'
                ? 'This removes the provider and its offerings from discovery. It does not remove other providers.'
                : 'This removes only the selected offering from discovery. Its provider and sibling offerings remain.'}</p>
            <p>Records with protected manufacturing evidence cannot be deleted.</p>
        </Dialog>}
    </Card>;
}

export default function LocalDemoProvider({ admin = false }) {
    const { registry, error, retry } = useDemoRegistry();
    if (!registry) return <DemoRegistryStatus {...{ error, retry }} />;
    return <div className="mdc-local">
        {!admin && <DemoNotice />}
        <Management {...{ registry, admin }} />
    </div>;
}
