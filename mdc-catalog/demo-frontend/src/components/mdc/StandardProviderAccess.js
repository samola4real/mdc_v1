import React, { useState } from 'react';
import { Card } from 'primereact/card';
import { Message } from 'primereact/message';
import Button from './MaaSAIButton';
import { TextField } from './LocalDemoFields';
import { DemoNotice, DemoRegistryStatus, useDemoRegistry } from './LocalDemoConsumer';
import { OfferingFields, ProviderFields } from './LocalDemoProvider';

function PublicationDraft() {
    const { registry, error, retry } = useDemoRegistry();
    const [provider, setProvider] = useState({ certifications: [] });
    const [offering, setOffering] = useState({ types: [] });
    return <Card title="Publication draft" className="mdc-local-card">
        <div className="mdc-local-stack">
            <p className="mdc-local-note">Explore the supported declarations. This draft stays on this page.</p>
            {registry ? <>
                <ProviderFields {...{ registry }} creating draft={provider} onChange={setProvider}
                    assignmentHint="Your MaaSAI account needs an approved provider assignment before registration." />
                <h3>First manufacturing offering</h3>
                <OfferingFields {...{ registry }} creating assignmentPending prefix="standard-offer" draft={offering} onChange={setOffering} />
            </> : <DemoRegistryStatus {...{ error, retry }} />}
            <div className="mdc-local-actions" aria-describedby="mdc-publication-unavailable">
                <Button type="button" label="Validate provider" outlined disabled />
                <Button type="button" label="Register provider" disabled />
            </div>
            <p id="mdc-publication-unavailable" className="mdc-local-note">Validation requires an approved trusted-service connection. Publication is disabled.</p>
        </div>
    </Card>;
}

export default function StandardProviderAccess({ admin = false }) {
    return <div className="mdc-local">
        {!admin && <DemoNotice isolated={false} />}
        <Card title="Provider management" className="mdc-local-card">
            <div className="mdc-local-stack">
                <Message severity="info" text={admin
                    ? 'Provider lookup and offering records require an approved server-side trusted-service connection.'
                    : 'Provider records require a verified account-to-provider assignment and a trusted-service connection.'} />
                {admin && <div className="mdc-local-lookup">
                    <TextField id="v2-provider-lookup" label="Provider ID" disabled
                        hint="An exact provider ID is required when trusted lookup is available." />
                    <Button type="button" label="Load provider" icon="pi pi-search" disabled />
                </div>}
                <p className="mdc-local-note">The operational catalogue is read-only. Status changes, offering edits and deletions are disabled.</p>
            </div>
        </Card>
        {!admin && <PublicationDraft />}
    </div>;
}
