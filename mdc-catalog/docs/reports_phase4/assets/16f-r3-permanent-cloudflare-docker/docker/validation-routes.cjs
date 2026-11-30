'use strict';

const { createServer, request } = require('node:http');

const queryPath = '/mdc_validation/sparql';
const graphPath = '/mdc_validation/data?default';
const graphMethods = new Set(['GET', 'HEAD', 'PUT']);
const responseHeaders = ['content-type', 'content-length', 'www-authenticate'];

function reject(incoming, outgoing, status) {
    incoming.resume();
    outgoing.writeHead(status, { 'cache-control': 'no-store' });
    outgoing.end();
}

function proxy(incoming, outgoing) {
    const contentType = (incoming.headers['content-type'] ?? '').split(';')[0].trim().toLowerCase();
    const query = incoming.method === 'POST' && incoming.url === queryPath
        && contentType === 'application/x-www-form-urlencoded';
    const graph = incoming.url === graphPath && graphMethods.has(incoming.method)
        && (incoming.method !== 'PUT' || contentType === 'text/turtle');
    if (!query && !graph) {
        reject(incoming, outgoing, 404);
        return;
    }

    const headers = {};
    for (const name of ['accept', 'content-type', 'content-length']) {
        if (incoming.headers[name]) headers[name] = incoming.headers[name];
    }
    if (graph && incoming.headers.authorization) {
        headers.authorization = incoming.headers.authorization;
    }

    const upstream = request({
        hostname: 'mdc-fuseki-validation',
        port: 3030,
        method: incoming.method,
        path: query ? queryPath : graphPath,
        headers,
        timeout: 15000
    }, result => {
        const forwarded = { 'cache-control': 'no-store' };
        for (const name of responseHeaders) {
            if (result.headers[name]) forwarded[name] = result.headers[name];
        }
        outgoing.writeHead(result.statusCode, forwarded);
        result.on('error', () => outgoing.destroy());
        result.pipe(outgoing);
    });
    upstream.on('timeout', () => upstream.destroy(new Error('Origin timed out')));
    upstream.on('error', () => {
        if (outgoing.headersSent) outgoing.destroy();
        else reject(incoming, outgoing, 502);
    });
    incoming.on('error', () => upstream.destroy());
    outgoing.on('close', () => {
        if (!outgoing.writableEnded) upstream.destroy();
    });
    incoming.pipe(upstream);
}

const server = createServer(proxy);
server.on('error', error => {
    process.stderr.write('Validation route filter failed to start: ' + error.code + '\n');
    process.exitCode = 1;
});
server.listen(3032, '0.0.0.0', () => {
    process.stdout.write('Validation route filter listening on 0.0.0.0:3032\n');
});