import { localDemoUi } from '../../services/mdc/localDemoMode.js';
import { demoIdentity, demoRequestAllowed, enrollDemo, noSession } from '../../services/mdc/localDemoServer.js';

export default async function session(req, res) {
    res.setHeader('Cache-Control', 'no-store');
    if (!localDemoUi || !demoRequestAllowed(req)) return res.status(404).end();
    if (req.method === 'GET') return res.status(200).json({ identity: await demoIdentity(req) });
    if (req.method === 'DELETE') {
        noSession(res);
        return res.status(200).json({ identity: null });
    }
    if (req.method === 'POST') {
        const identity = await enrollDemo(req.body?.code, res);
        return res.status(identity ? 200 : 401).json({ identity });
    }
    res.setHeader('Allow', 'GET, POST, DELETE');
    return res.status(405).end();
}
