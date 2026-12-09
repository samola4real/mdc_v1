import React, { useState } from 'react';
import { Card } from 'primereact/card';
import { Dropdown } from 'primereact/dropdown';
import { Message } from 'primereact/message';
import { MultiSelect } from 'primereact/multiselect';
import Button from './MaaSAIButton';
import { FieldGroup, TextField } from './LocalDemoFields';
import { DemoRegistryStatus, useDemoRegistry } from './LocalDemoConsumer';
import { checkReceipt, isStrongTag, offeringBody, offeringPatch, present, receiptFeedback, restrictedNotice } from './localDemoModels';
import {
    createOffering, deleteOffering, deleteProvider, getOffering, getProvider, listProviderOfferings, registerProvider,
    updateOffering, updateProvider, validateProviderPublication
} from '@/services/mdc';
import { isOfferingId, isProviderId } from '@/services/mdc/identity';

const demoProvider = 'demo20f_brackets';
const blankOffer = () => ({ part_family: 'metal_part', types: ['bracket'], is_active: true });
const blankProvider = { provider_id: demoProvider, provider_name: '', country: '', certifications: [] };
const states = ['draft', 'active', 'suspended', 'archived'];

const completed = (message) => ({ severity: 'success', message, locked: false });
const Feedback = ({ value }) => value ? <Message severity={value.severity} text={value.message} /> : null;

function ProviderFields({ draft, onChange, registry, creating, admin = false }) {
    const certificationId = creating ? 'register-provider-certs' : 'edit-provider-certs';
    const field = (key, label) => <TextField id={(creating ? 'register-' : 'edit-') + key} {...{ label }}
        value={draft[key]} required onChange={(next) => onChange({ ...draft, [key]: next })} />;
    return <div className="flex flex-column gap-3">
        {creating && <TextField id="register-provider-id" label="Assigned provider ID" value={draft.provider_id} disabled />}
        {field('provider_name', 'Provider name')}
        {field('country', 'Country')}
        <label htmlFor={certificationId}>Provider certifications</label>
        <MultiSelect inputId={certificationId} value={draft.certifications?.map(({ code }) => code) ?? []}
            options={registry.certifications} optionLabel="label" optionValue="value" display="chip"
            onChange={(event) => onChange({ ...draft, certifications: event.value.map((code) => ({ code })) })} />
        {admin && <div className="flex flex-column gap-2"><label htmlFor="v2-provider-status">Provider status</label>
            <Dropdown inputId="v2-provider-status" value={draft.status} options={states}
                onChange={(event) => onChange({ ...draft, status: event.value })} /></div>}
    </div>;
}

function OfferingFields({ draft, onChange, registry, creating, prefix }) {
    const group = (key, fields, title) => fields?.length ? <section>
        <h4>{title}</h4>
        <FieldGroup {...{ registry, fields }} side="provider" prefix={prefix + '-' + key} values={draft[key]}
            onChange={(next) => onChange({ ...draft, [key]: next })} />
    </section> : null;
    return <div className="flex flex-column gap-3">
        {creating && <TextField id={prefix + '-id'} label="Offering ID" value={draft.offering_id} required
            onChange={(next) => onChange({ ...draft, offering_id: next })} />}
        <TextField id={prefix + '-name'} label="Offering name" value={draft.offering_name} required
            onChange={(next) => onChange({ ...draft, offering_name: next })} />
        <label htmlFor={prefix + '-family'}>Part family</label>
        <Dropdown inputId={prefix + '-family'} disabled={!creating} value={draft.part_family}
            options={registry.part_families} optionLabel="label" optionValue="value"
            onChange={(event) => onChange({ ...draft, part_family: event.value, types: [], family_capabilities: {}, part_type_capabilities: {} })} />
        <label htmlFor={prefix + '-types'}>Supported part types</label>
        <MultiSelect inputId={prefix + '-types'} value={draft.types}
            options={registry.part_types.filter(({ part_family }) => part_family === draft.part_family)}
            optionLabel="label" optionValue="value" onChange={(event) => onChange({ ...draft, types: event.value })} />
        {group('family_capabilities', registry.family_profiles[draft.part_family]?.fields, 'Family specifications')}
        {draft.types.map((type) => <section key={type}>
            <h4>{registry.part_types.find(({ value }) => value === type)?.label} specifications</h4>
            <FieldGroup {...{ registry }} fields={registry.part_type_profiles[type]?.fields} side="provider"
                prefix={prefix + '-' + type} values={draft.part_type_capabilities?.[type]}
                onChange={(next) => onChange({ ...draft, part_type_capabilities: { ...draft.part_type_capabilities, [type]: next } })} />
        </section>)}
        {group('generic_capabilities', registry.generic_profiles.provider, 'General capabilities')}
        <TextField id={prefix + '-production-mode'} label="Production mode" value={draft.custom_offering_fields?.production_mode}
            onChange={(next) => onChange({ ...draft, custom_offering_fields: { ...draft.custom_offering_fields, production_mode: next } })} />
        {!creating && <label className="flex align-items-center gap-2">
            <input type="checkbox" checked={Boolean(draft.is_active)} onChange={(event) => onChange({ ...draft, is_active: event.target.checked })} />
            Offering active
        </label>}
    </div>;
}

function Registration({ registry, onRegistration }) {
    const [provider, setProvider] = useState(blankProvider);
    const [offer, setOffer] = useState(() => ({ ...blankOffer(), offering_id: demoProvider + '_primary' }));
    const [validated, setValidated] = useState(null);
    const [feedback, setFeedback] = useState(null);
    const [busy, setBusy] = useState(false);
    const [submitted, setSubmitted] = useState(false);
    const payload = { contract_version: '2.0', ...present(provider), offerings: [offeringBody(registry, offer)] };
    const snapshot = JSON.stringify(payload);
    const apply = async (register) => {
        if (busy || feedback?.locked || submitted) return;
        if (!isOfferingId(offer.offering_id, provider.provider_id)) {
            setFeedback({ severity: 'error', message: 'Use an offering ID beginning with ' + provider.provider_id + '_.' });
            return;
        }
        setBusy(true);
        setFeedback(null);
        try {
            if (register) {
                if (validated !== snapshot) return;
                const response = await registerProvider(payload);
                const result = checkReceipt(response, { status: 201, registration: true,
                    providerId: provider.provider_id, offeringId: offer.offering_id });
                setFeedback(completed(result.message));
                setSubmitted(true);
                onRegistration();
            } else {
                setValidated(null);
                const result = await validateProviderPublication(payload);
                if (result?.contract_version !== '2.0' || result.valid !== true) throw new Error('Validation could not be confirmed.');
                setValidated(snapshot);
                setFeedback(completed('Validation passed. You can now register this exact proposal.'));
            }
        } catch (failure) {
            const result = receiptFeedback(failure);
            setFeedback(register ? result : { ...result, locked: false });
        } finally { setBusy(false); }
    };
    return <Card title="Register provider">
        <form className="flex flex-column gap-3" onSubmit={(event) => { event.preventDefault(); apply(false); }}>
            <ProviderFields {...{ registry }} draft={provider} onChange={(next) => { setProvider(next); setValidated(null); }} creating />
            <h3>Manufacturing offering</h3>
            <OfferingFields {...{ registry }} prefix="registration-offer" draft={offer} onChange={(next) => { setOffer(next); setValidated(null); }} creating />
            <Feedback value={feedback} />
            <div className="flex flex-wrap gap-2">
                <Button type="submit" label="Validate provider" outlined disabled={busy || submitted || feedback?.locked} />
                <Button type="button" label="Register provider" onClick={() => apply(true)}
                    loading={busy} disabled={snapshot !== validated || submitted || feedback?.locked} />
            </div>
        </form>
    </Card>;
}

const rawProvider = (data) => Object.fromEntries(['provider_id', 'provider_name', 'country', 'status', 'certifications'].map((key) => [key, data[key]]));
const rawOffer = (data) => ({
    ...data, types: data.supported_part_types.map(({ part_type }) => part_type),
    custom_offering_fields: { production_mode: data.custom_offering_fields?.production_mode }
});

function Management({ registry, admin, refreshed }) {
    const [id, setId] = useState(admin ? '' : demoProvider);
    const [provider, setProvider] = useState(null);
    const [providerDraft, setProviderDraft] = useState(null);
    const [list, setList] = useState([]);
    const [offer, setOffer] = useState(null);
    const [offerDraft, setOfferDraft] = useState(null);
    const [adding, setAdding] = useState(false);
    const [busy, setBusy] = useState(false);
    const [feedback, setFeedback] = useState(null);
    const [loadedGeneration, setLoadedGeneration] = useState(refreshed);
    const pending = feedback?.locked && feedback?.severity === 'warn' && feedback.message.startsWith('Saved.');
    const prepareProvider = async (target) => {
        const [detail, offerings] = await Promise.all([getProvider(target), listProviderOfferings(target)]);
        if (detail.data?.contract_version !== '2.0' || offerings?.contract_version !== '2.0'
            || detail.data.provider_id !== target || !isStrongTag(detail.etag)
            || offerings.provider_id !== target || !Array.isArray(offerings.offerings)
            || offerings.offerings.some((item) => !isOfferingId(item.offering_id, target))) {
            throw new Error('The current provider revision could not be verified.');
        }
        setProvider(detail);
        setProviderDraft(rawProvider(detail.data));
        setList(offerings.offerings);
        setLoadedGeneration(refreshed);
    };
    const prepareOffer = async (target, parent = provider.data.provider_id) => {
        const detail = await getOffering(target);
        if (detail.data?.contract_version !== '2.0' || detail.data.provider_id !== parent
            || detail.data.offering_id !== target || !isStrongTag(detail.etag)) {
            throw new Error('The current offering revision could not be verified.');
        }
        setOffer(detail);
        setOfferDraft(rawOffer(detail.data));
        setAdding(false);
    };
    const load = async (event) => {
        event.preventDefault();
        if (busy || pending) return;
        setBusy(true);
        setFeedback(null);
        setProvider(null);
        setOffer(null);
        setOfferDraft(null);
        setAdding(false);
        try { await prepareProvider(id); }
        catch (failure) { setFeedback({ severity: 'error', message: failure.message || 'Provider lookup failed.' }); }
        finally { setBusy(false); }
    };
    const selectOffer = async (target) => {
        if (pending || busy) return;
        setBusy(true);
        setFeedback(null);
        try { await prepareOffer(target); }
        catch (failure) { setFeedback({ severity: 'error', message: failure.message || 'Offering lookup failed.' }); }
        finally { setBusy(false); }
    };
    const write = async (op) => {
        if (busy || feedback?.locked || !provider || loadedGeneration !== refreshed) return;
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
                setFeedback({ severity: 'error', message: 'Use an offering ID that starts with ' + providerId + '_.' });
                return;
            }
            rule = { ...rule, offeringId, status: op === 'add' ? 201 : 200 };
            if (op === 'add') action = () => createOffering(providerId, offeringBody(registry, offerDraft));
            else {
                const patch = offeringPatch(registry, rawOffer(offer.data), offerDraft);
                if (!Object.keys(patch).length) { setFeedback(completed('There are no offering changes to save.')); return; }
                action = () => updateOffering(offeringId, patch, offer.etag);
            }
        } else if (op === 'delete-provider' || op === 'delete-offering') {
            if (!admin || !window.confirm('Permanently delete ' + (op === 'delete-provider' ? provider.data.provider_name : offer.data.offering_name) + '?')) return;
            rule.deletion = true;
            if (op === 'delete-provider') action = () => deleteProvider(providerId, provider.etag);
            else {
                rule.offeringId = offeringId;
                action = () => deleteOffering(offeringId, offer.etag);
            }
        }
        if (!action) return;
        setBusy(true);
        setFeedback(null);
        try {
            const receipt = checkReceipt(await action(), rule);
            setFeedback(completed(receipt.message));
            if (op === 'delete-provider') {
                setProvider(null);
                setOffer(null);
                setOfferDraft(null);
            } else {
                try {
                    await prepareProvider(providerId);
                    if (op === 'add' || op === 'offering') await prepareOffer(offeringId, providerId);
                    if (op === 'delete-offering') { setOffer(null); setOfferDraft(null); }
                } catch {
                    setFeedback({ locked: true, severity: 'warn', message: 'Publication completed, but the latest record could not be loaded. Reload the provider before editing.' });
                }
            }
        } catch (failure) {
            setFeedback(receiptFeedback(failure));
        } finally { setBusy(false); }
    };
    const locked = Boolean(feedback?.locked) || busy || (provider && loadedGeneration !== refreshed);
    return <Card title="Provider management">
        <form className="flex flex-column align-items-start gap-3" onSubmit={load}>
            <TextField id="v2-provider-lookup" label="Provider ID" value={id} onChange={(next) => {
                setId(next.trim()); setProvider(null); setOffer(null); setOfferDraft(null);
            }} required disabled={!admin || pending || busy} />
            <Button type="submit" label="Load provider" icon="pi pi-search" disabled={pending || busy || !isProviderId(id)} />
        </form>
        <div className="mt-3"><Feedback value={feedback} /></div>
        {provider && <>
            <h3>{provider.data.provider_name}</h3>
            <form className="flex flex-column gap-3" onSubmit={(event) => { event.preventDefault(); write('provider'); }}>
                <ProviderFields {...{ registry, admin }} draft={providerDraft} onChange={setProviderDraft} />
                <div className="flex gap-2">
                    <Button type="submit" label="Save provider" disabled={locked} />
                    {admin && <Button type="button" label="Delete provider" icon="pi pi-trash" severity="danger"
                        disabled={locked} onClick={() => write('delete-provider')} />}
                </div>
            </form>
            <h3>Manufacturing offerings</h3>
            <ul className="list-none p-0">{list.map((item) => <li className="mb-2" key={item.offering_id}>
                <Button type="button" outlined label={item.offering_name} onClick={() => selectOffer(item.offering_id)}
                    disabled={busy || pending} />
            </li>)}</ul>
            {!admin && <Button type="button" outlined label="Add offering" icon="pi pi-plus" disabled={locked} onClick={() => {
                setAdding(true); setOffer(null); setOfferDraft({ ...blankOffer(), offering_id: provider.data.provider_id + '_flexible' });
            }} />}
            {offerDraft && <form className="flex flex-column gap-3 mt-4" onSubmit={(event) => {
                event.preventDefault(); write(adding ? 'add' : 'offering');
            }}>
                <h4>{adding ? 'New offering' : offer.data.offering_name}</h4>
                <OfferingFields {...{ registry }} prefix="management-offer" draft={offerDraft} onChange={setOfferDraft} creating={adding} />
                <div className="flex gap-2">
                    <Button type="submit" label={adding ? 'Publish offering' : 'Save offering'} disabled={locked} />
                    {admin && <Button type="button" label="Delete offering" icon="pi pi-trash" severity="danger" disabled={locked}
                        onClick={() => write('delete-offering')} />}
                </div>
            </form>}
        </>}
    </Card>;
}

export default function LocalDemoProvider({ admin = false }) {
    const { registry, error, retry } = useDemoRegistry();
    const [refreshed, setRefreshed] = useState(0);
    if (!registry) return <DemoRegistryStatus {...{ error, retry }} />;
    return <div className="flex flex-column gap-3">
        <Message severity="info" text={restrictedNotice} />
        {!admin && <Registration {...{ registry }} onRegistration={() => setRefreshed(refreshed + 1)} />}
        <Management {...{ registry, admin, refreshed }} />
    </div>;
}
