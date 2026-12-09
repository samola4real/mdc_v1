'use strict';
const http = require('node:http');
const origin = 'http://localhost:3000';
const remove = new Set(['connection', 'upgrade', 'x-forwarded-for', 'x-forwarded-host', 'x-forwarded-proto', 'forwarded']);
http.createServer((request, response) => {
    if (request.headers.host !== 'localhost:3000' || !request.url.startsWith('/')
        || request.url.startsWith('//') || (request.headers.origin && request.headers.origin !== origin)) {
        response.writeHead(403).end();
        return;
    }
    const headers = Object.fromEntries(Object.entries(request.headers).filter(([key]) => !remove.has(key)));
    const proxied = http.request({ hostname: 'mdc20f-ui', port: 3000, path: request.url,
        method: request.method, headers, timeout: 50000 }, (result) => {
        response.writeHead(result.statusCode, {
            ...Object.fromEntries(Object.entries(result.headers).filter(([key]) => !remove.has(key))),
            'Content-Security-Policy': "connect-src 'self'; form-action 'self'; frame-ancestors 'self'"
        });
        result.on('error', () => response.destroy());
        result.pipe(response);
    });
    proxied.on('error', () => {
        if (response.headersSent) response.destroy();
        else response.writeHead(502).end();
    });
    proxied.on('timeout', () => proxied.destroy());
    request.on('aborted', () => proxied.destroy());
    request.pipe(proxied);
}).listen(3000, '0.0.0.0');
