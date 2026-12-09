import { timingSafeEqual } from 'node:crypto';
import { SignJWT, jwtVerify } from 'jose';
import { isOfferingId, isProviderId } from './identity.js';

const origin = 'http://localhost:3000';
const upstream = 'http://mdc20f-backend:8000';
const cookieName = 'mdc20f_demo_session';
const sessionSeconds = 1800;
const issuer = 'mdc20f-local';
const ownerId = 'demo20f_brackets';
const actorIds = {
    consumer: 'demo20f_actor_consumer',
    provider: 'demo20f_actor_provider',
    admin: 'demo20f_actor_admin'
};
const usedCodes = new Set();

export function localDemoEnabled(env = process.env) {
    return env.MDC_LOCAL_DEMO_ENABLED === 'True';
}

export function demoRequestAllowed(req, env = process.env) {
    const peer = req.socket?.remoteAddress?.replace(/^::ffff:/, '');
    const expected = env.MDC_LOCAL_DEMO_INGRESS_IPV4;
    return Boolean(localDemoEnabled(env) && !env.VERCEL
        && env.MDC_LOCAL_DEMO_ORIGIN === origin && env.MDC_LOCAL_DEMO_BACKEND_URL === upstream
        && /^(?:\d{1,3}\.){3}\d{1,3}$/.test(expected ?? '') && peer === expected
        && req.headers.host === 'localhost:3000'
        && (req.method === 'GET' ? !req.headers.origin || req.headers.origin === origin : req.headers.origin === origin));
}

function signingKey() {
    const raw = process.env.MDC_LOCAL_DEMO_SESSION_KEY ?? '';
    return /^[a-f0-9]{64}$/.test(raw) ? Buffer.from(raw, 'hex') : null;
}

function readCookie(req) {
    return (req.headers.cookie ?? '').split(';').map(part => part.trim())
        .find(part => part.startsWith(cookieName + '='))?.slice(cookieName.length + 1);
}

export async function demoIdentity(req) {
    const key = signingKey();
    const token = readCookie(req);
    if (!key || !token || token.length > 1024) return null;
    try {
        const { payload } = await jwtVerify(token, key, {
            issuer, audience: origin, algorithms: ['HS256'], requiredClaims: ['sub', 'exp']
        });
        if (typeof payload.role !== 'string' || !Object.hasOwn(actorIds, payload.role)
            || payload.sub !== actorIds[payload.role]) return null;
        return { role: payload.role, actor: payload.sub, name: 'Demo ' + payload.role };
    } catch {
        return null;
    }
}

export function noSession(res) {
    res.setHeader('Set-Cookie', cookieName + '=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0');
}

export async function enrollDemo(code, res) {
    const key = signingKey();
    if (!key || typeof code !== 'string' || !/^[a-zA-Z0-9_-]{32,100}$/.test(code) || usedCodes.has(code)) return null;
    let codes;
    try {
        codes = JSON.parse(process.env.MDC_LOCAL_DEMO_CODES ?? '{}');
    } catch {
        return null;
    }
    const role = Object.keys(actorIds).find((candidate) => Array.isArray(codes[candidate]) && codes[candidate].some((item) =>
        typeof item === 'string' && Buffer.byteLength(item) === Buffer.byteLength(code)
        && timingSafeEqual(Buffer.from(item), Buffer.from(code))));
    if (!role) return null;
    usedCodes.add(code);
    const token = await new SignJWT({ role }).setProtectedHeader({ alg: 'HS256' }).setIssuer(issuer)
        .setAudience(origin).setSubject(actorIds[role]).setIssuedAt().setExpirationTime('30m').sign(key);
    res.setHeader('Set-Cookie', cookieName + '=' + token + '; Path=/; HttpOnly; SameSite=Strict; Max-Age=' + sessionSeconds);
    return { role, actor: actorIds[role], name: 'Demo ' + role };
}

export function demoOperationAllowed(role, endpoint, method, body, parent) {
    if (!Object.hasOwn(actorIds, role)) return false;
    if (method === 'GET') {
        return role !== 'provider' || !endpoint.resource
            || (endpoint.resource === 'offering' ? parent : endpoint.id) === ownerId;
    }
    if (endpoint.path === 'service-discovery/search') return role !== 'provider';
    if (role === 'consumer') return false;
    const providerField = endpoint.path.startsWith('provider-publication');
    if (providerField) {
        return isProviderId(body?.provider_id) && Array.isArray(body.offerings)
            && body.offerings.length > 0 && body.offerings.every(item => isOfferingId(item?.offering_id, body.provider_id))
            && (role === 'admin' || body.provider_id === ownerId);
    }
    if (endpoint.resource === 'offering' && (!isProviderId(parent) || !isOfferingId(endpoint.id, parent))) return false;
    if (method === 'DELETE' || (endpoint.resource === 'provider' && Object.hasOwn(body ?? {}, 'status'))) return role === 'admin';
    return role === 'admin' || (endpoint.resource === 'offering' ? parent : endpoint.id) === ownerId;
}

async function requestDemoBackend(endpoint, method, body, bearer, actor, etag) {
    const headers = { Accept: 'application/json', 'Accept-Encoding': 'identity', 'X-MDC-Contract-Version': '2.0',
        Authorization: 'Bearer ' + bearer, 'X-MDC-Actor-Id': actor };
    if (etag) headers['X-MDC-If-Match'] = etag;
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    return fetch(upstream + '/api/' + endpoint.path, {
        method, headers, redirect: 'error', cache: 'no-store', signal: AbortSignal.timeout(32000),
        body: body === undefined ? undefined : JSON.stringify(body)
    });
}

const deny = (res, status, code, message) => res.status(status).json({
    contract_version: '2.0', error: { code, message }
});

export async function relayLocalDemo(req, res, endpoint, hasValidWriteIdentity) {
    if (!demoRequestAllowed(req)) return deny(res, 403, 'demo_origin_forbidden', 'Use the authorized localhost demonstration.');
    const identity = await demoIdentity(req);
    if (!identity) return deny(res, 401, 'demo_session_required', 'Sign in to the local demonstration.');
    const bearer = process.env.MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN;
    if (!/^[a-zA-Z0-9_-]{32,128}$/.test(bearer ?? '')) {
        return deny(res, 503, 'demo_configuration_required', 'The local catalogue connection is unavailable.');
    }
    const { method } = req;
    const hasBody = method === 'POST' || method === 'PATCH';
    const body = hasBody ? req.body : undefined;
    if (hasBody && (!body || typeof body !== 'object' || Array.isArray(body)
        || (body.contract_version !== undefined && body.contract_version !== '2.0'))) {
        return deny(res, 400, 'invalid_demo_request', 'Send a version 2 catalogue request.');
    }
    const headerVersion = req.headers['x-mdc-contract-version'];
    if (headerVersion !== undefined && headerVersion !== '2.0') {
        return deny(res, 400, 'invalid_demo_version', 'The local demonstration uses version 2.');
    }
    if (endpoint.write && !hasValidWriteIdentity(endpoint, body)) {
        return deny(res, 400, 'invalid_lifecycle_identity', 'Use a provider ID and offering ID for the same provider.');
    }
    const standard = req.headers['if-match'];
    const alternate = req.headers['x-mdc-if-match'];
    if ([standard, alternate].some((item) => item !== undefined && typeof item !== 'string')
        || (standard && alternate && standard !== alternate)) {
        return deny(res, 400, 'invalid_concurrency_precondition', 'Provide one current strong ETag.');
    }
    try {
        let parent;
        if (endpoint.resource === 'offering' && ((method !== 'GET' && identity.role !== 'consumer') || identity.role === 'provider')) {
            const response = await requestDemoBackend(endpoint, 'GET', undefined, bearer, identity.actor);
            const resource = await response.json().catch(() => null);
            if (!response.ok || resource?.contract_version !== '2.0' || resource.offering_id !== endpoint.id
                || !isOfferingId(resource.offering_id, resource.provider_id)) {
                return deny(res, response.status === 404 ? 404 : 503, 'demo_offering_unavailable', 'The offering parent could not be verified.');
            }
            parent = resource.provider_id;
        }
        if (!demoOperationAllowed(identity.role, endpoint, method, body, parent)) {
            return deny(res, 403, 'demo_role_forbidden', 'Your demonstration role cannot use this operation.');
        }
        const response = await requestDemoBackend(endpoint, method, body, bearer, identity.actor,
            method === 'PATCH' || method === 'DELETE' ? standard || alternate : undefined);
        const data = await response.json().catch(() => null);
        const expected = endpoint.path === 'health' ? '1.0' : '2.0';
        if (data?.contract_version !== expected) {
            return deny(res, 502, 'demo_response_unavailable', 'The catalogue returned an unexpected response. Check the outcome before retrying.');
        }
        const tag = response.headers.get('etag');
        if (tag) res.setHeader('ETag', tag);
        // Next's JSON helper would generate a body ETag instead of the scoped resource token.
        res.statusCode = response.status;
        res.setHeader('Content-Type', 'application/json');
        return res.end(JSON.stringify(data));
    } catch {
        return deny(res, 502, 'demo_connection_failed', 'The catalogue did not respond. Check the outcome before retrying.');
    }
}
