import { createServer } from 'node:http';

const path = '/mdc20g2_validation/sparql';
const origin = 'http://mdc20g2-fuseki:3030';

createServer(async (req, res) => {
    res.setHeader('Cache-Control', 'no-store');
    if (req.method !== 'POST' || req.url !== path) return res.writeHead(404).end();
    if (!req.headers['content-type']?.startsWith('application/x-www-form-urlencoded')) return res.writeHead(415).end();
    let bytes = 0;
    const chunks = [];
    try {
        for await (const chunk of req) {
            bytes += chunk.length;
            if (bytes > 131072) return res.writeHead(413).end();
            chunks.push(chunk);
        }
        const form = new URLSearchParams(Buffer.concat(chunks).toString('utf8'));
        if (form.getAll('query').length !== 1 || [...form.keys()].some((key) => key !== 'query')) {
            return res.writeHead(400).end();
        }
        const result = await fetch(origin + path, {
            method: 'POST', headers: { Accept: 'application/sparql-results+json' }, body: form,
            signal: AbortSignal.timeout(12000), redirect: 'error'
        });
        res.writeHead(result.status, { 'Content-Type': 'application/sparql-results+json' });
        res.end(await result.arrayBuffer().then((buffer) => Buffer.from(buffer)));
    } catch { res.writeHead(502).end(); }
}).listen(3032, '0.0.0.0');
