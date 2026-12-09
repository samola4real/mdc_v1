import React, { useState } from 'react';
import { InputText } from 'primereact/inputtext';
import { Message } from 'primereact/message';
import Button from './MaaSAIButton';

export default function LocalDemoLogin({ login }) {
    const [code, setCode] = useState('');
    const [message, setMessage] = useState('');
    const [busy, setBusy] = useState(false);

    const submit = async (event) => {
        event.preventDefault();
        if (busy) return;
        setBusy(true);
        setMessage('');
        try {
            if (!await login(code)) setMessage('This demonstration code is invalid or has already been used.');
        } catch {
            setMessage('Local sign-in is unavailable.');
        } finally {
            setCode('');
            setBusy(false);
        }
    };
    return (
        <form className="flex flex-column align-items-start gap-3" onSubmit={submit}>
            <p className="m-0">Use a one-time code issued by the local demonstration operator.</p>
            <label htmlFor="local-demo-code">Demonstration code</label>
            <InputText id="local-demo-code" type="password" autoComplete="off" maxLength={100}
                value={code} onChange={(event) => setCode(event.target.value)} required />
            {message && <Message severity="error" text={message} />}
            <Button type="submit" label="Sign in" icon="pi pi-sign-in" loading={busy} />
        </form>
    );
}
