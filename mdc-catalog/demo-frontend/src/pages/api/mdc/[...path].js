import { createHash } from 'node:crypto';
import { createRemoteJWKSet } from 'jose';
import { getDefaultRuntimeConfig } from '../../../config/runtimeConfig.js';
import { verifyMdcIdentity } from '../../../services/mdc/verifiedMdcIdentity.js';
import { isProviderId, isOfferingId } from '../../../services/mdc/identity.js';

import { localDemoEnabled, relayLocalDemo } from '../../../services/mdc/localDemoServer.js';
import { localDemoUi } from '../../../services/mdc/localDemoMode.js';
import { operationalDenial, requestVersion } from '../../../services/mdc/standardMdcPolicy.js';

const mdcOrigin = 'https://maasai-mdc-v1.vercel.app';
const { realmUrl: issuer, clientId } = getDefaultRuntimeConfig().keycloak;
const issuerKeys = createRemoteJWKSet(new URL(issuer + '/protocol/openid-connect/certs'), { timeoutDuration: 5000 });
const userInfoEndpoint = new URL(issuer + '/protocol/openid-connect/userinfo');
const providerRoles = ['provider', 'admin'];
const demoRoles = ['provider', 'consumer', 'admin'];
const idSegment = /^[a-zA-Z0-9][a-zA-Z0-9_-]{0,511}$/;

const canonicalRoutes = {
    health: { methods: ['GET'], roles: demoRoles },
    'trusted-access': { methods: ['GET'], roles: providerRoles },
    'catalog/filters': { methods: ['GET'], roles: demoRoles },
    'service-discovery/search': { methods: ['POST'], roles: ['consumer', 'admin'] },
    'provider-publication/validation': { methods: ['POST'], roles: providerRoles },
    'provider-publication': { methods: ['POST'], roles: providerRoles, write: true }
};
const lifecycleMethods = {
    provider: ['GET', 'PATCH', 'DELETE'],
    offering: ['GET', 'PATCH', 'DELETE'],
    offerings: ['GET', 'POST']
};

export const resolveEndpoint = (segments, method) => {
    if (!Array.isArray(segments) || !segments.every((part) => typeof part === 'string' && idSegment.test(part))) return null;
    const path = segments.join('/');
    if (Object.hasOwn(canonicalRoutes, path)) return { ...canonicalRoutes[path], path };
    const [collection, id, nested] = segments;
    if (!id || segments.length > 3) return null;

    let resource;
    if (collection === 'providers' && nested === 'offerings') resource = 'offerings';
    else if (collection === 'providers' && !nested) resource = 'provider';
    else if (collection === 'offerings' && !nested) resource = 'offering';
    else return null;

    let roles = providerRoles;
    if (method === 'GET' && (resource === 'provider' || resource === 'offering')) roles = demoRoles;
    if (method === 'DELETE' && resource === 'provider') roles = ['admin'];
    const validId = resource === 'offering' ? isOfferingId(id) : isProviderId(id);
    return validId ? { path, id, resource, methods: lifecycleMethods[resource], roles, write: method !== 'GET' } : null;
};

export const hasValidWriteIdentity = (route, body) => {
    if (route.path === 'provider-publication') {
        return isProviderId(body?.provider_id) && Array.isArray(body.offerings)
            && body.offerings.length > 0
            && body.offerings.every((offering) => isOfferingId(offering?.offering_id, body.provider_id));
    }
    if (route.resource === 'offerings') {
        return isProviderId(route.id) && (body?.offering_id === undefined || isOfferingId(body.offering_id, route.id));
    }
    return route.resource === 'offering' ? isOfferingId(route.id) : isProviderId(route.id);
};

const confirmKeycloakSession = async (token, subject) => {
    try {
        const response = await fetch(userInfoEndpoint, {
            headers: { Accept: 'application/json', Authorization: 'Bearer ' + token },
            cache: 'no-store',
            redirect: 'error',
            signal: AbortSignal.timeout(5000)
        });
        if (response.status === 401 || response.status === 403) return false;
        if (!response.ok) throw new Error('UserInfo request failed.');
        const identity = await response.json();
        return identity?.sub === subject;
    } catch {
        throw Object.assign(new Error('The Keycloak session check is unavailable.'), { code: 'ERR_KEYCLOAK_USERINFO' });
    }
};

export const verifyAccessIdentity = (token, audience, roleSource, keys = issuerKeys) => verifyMdcIdentity(token, {
    issuer, clientId, audience, roleSource, keys, confirmSession: confirmKeycloakSession
});

export const verifyAccessRoles = async (...args) => (await verifyAccessIdentity(...args))?.roles ?? [];

const consumerIdentity = ({ issuer: verifiedIssuer, subject }) => 'maasai-' + createHash('sha256')
    .update(verifiedIssuer).update('\0').update(subject).digest('hex');

const fail = (res, status, code, message, version = '1.0') => res.status(status).json({
    contract_version: version,
    error: { code, message }
});

const localRequest = (req) => {
    const host = req.headers.host || '';
    return ['127.0.0.1', '::1', '::ffff:127.0.0.1'].includes(req.socket.remoteAddress)
        && /^(localhost|127\.0\.0\.1|\[::1\])(?::[0-9]{1,5})?$/i.test(host)
        && (!req.headers.origin || req.headers.origin === 'http://' + host);
};

const hostedRequest = (req) => {
    const origin = process.env.MDC_HOSTED_ORIGIN ?? 'https://' + (process.env.VERCEL_URL ?? '');
    if (!/^https:\/\/[a-z0-9-]+\.vercel\.app$/.test(origin)) return false;
    return req.headers.host === new URL(origin).host
        && req.headers['x-forwarded-proto'] === 'https'
        && (req.headers.origin === undefined || req.headers.origin === origin);
};

function send(res, status, data, etag) {
    if (etag) res.setHeader('ETag', etag);
    res.statusCode = status;
    res.setHeader('Content-Type', 'application/json');
    return res.end(JSON.stringify(data));
}

export function createMdcRelay({ verifyIdentity = verifyAccessIdentity, publicOrigin = mdcOrigin, trustedCatalogue } = {}) {
    return async function mdcRelay(req, res) {
        res.setHeader('Cache-Control', 'no-store');
        if (localDemoUi && localDemoEnabled()) {
            const endpoint = resolveEndpoint(req.query.path, req.method);
            if (!endpoint || !endpoint.methods.includes(req.method)) {
                return res.status(404).json({ contract_version: '2.0', error: { code: 'mdc_route_not_found', message: 'This MDC route is unavailable.' } });
            }
            return relayLocalDemo(req, res, endpoint, hasValidWriteIdentity);
        }
        const hosted = process.env.VERCEL === '1';
        if (hosted && !hostedRequest(req)) return fail(res, 403, 'mdc_origin_forbidden', 'Use the approved HTTPS MDC frontend.');
        if (!hosted && !localRequest(req)) return fail(res, 403, 'local_mdc_only', 'This demo API is available on loopback only.');

        const endpoint = resolveEndpoint(req.query.path, req.method);
        if (!endpoint) return fail(res, 404, 'mdc_route_not_found', 'This MDC route is unavailable.');
        if (!endpoint.methods.includes(req.method)) {
            res.setHeader('Allow', endpoint.methods.join(', '));
            return fail(res, 405, 'method_not_allowed', 'This method is unavailable for this MDC route.');
        }

        res.setHeader('Vary', 'Authorization, X-MDC-Contract-Version');
        const version = requestVersion(req.headers['x-mdc-contract-version'], req.method === 'POST' ? req.body : undefined);
        if (!version || (endpoint.path === 'health' && version !== '1.0')) {
            return fail(res, 400, 'unsupported_contract_version', 'Specify a supported API version and keep the header and body versions consistent.');
        }

        const auth = req.headers.authorization;
        const match = typeof auth === 'string' && auth.length <= 16384
            && /^Bearer ([A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)$/.exec(auth);
        if (!match) return fail(res, 401, 'keycloak_token_required', 'Sign in with MaaSAI Keycloak to continue.', version);

        const audience = process.env.MDC_KEYCLOAK_AUDIENCE?.trim();
        const roleSource = process.env.MDC_KEYCLOAK_ROLE_SOURCE?.trim();
        if ((hosted && !audience) || ((hosted || audience || roleSource) && !['client', 'realm'].includes(roleSource))) {
            return fail(res, 503, 'identity_configuration_required', 'MDC identity policy requires an approved audience and signed role source for hosted access.', version);
        }
        let identity;
        try {
            identity = await verifyIdentity(match[1], audience, roleSource);
        } catch (error) {
            if (['ERR_JWKS_TIMEOUT', 'ERR_JWKS_INVALID', 'ERR_KEYCLOAK_USERINFO'].includes(error?.code) || error instanceof TypeError) {
                return fail(res, 503, 'keycloak_unavailable', 'The MDC server could not verify the Keycloak session.', version);
            }
            return fail(res, 401, 'invalid_keycloak_token', 'Sign in again with MaaSAI Keycloak.', version);
        }
        if (!identity || !endpoint.roles.some((role) => identity.roles.includes(role))) {
            return fail(res, 403, 'mdc_role_forbidden', 'Your verified Keycloak role cannot use this MDC operation.', version);
        }

        if (version === '2.0' && !endpoint.write) {
            const protectedOperation = endpoint.resource || endpoint.path === 'provider-publication/validation'
                || endpoint.path === 'trusted-access';
            if (protectedOperation && trustedCatalogue) {
                const result = await trustedCatalogue({
                    method: req.method, endpoint, body: req.body, identity, actor: consumerIdentity(identity)
                });
                res.setHeader('Cache-Control', 'private, no-store');
                return send(res, result.status, result.data, result.etag);
            }
            if (endpoint.path === 'trusted-access') {
                return send(res, 200, { contract_version: '2.0', enabled: false, provider_id: null, technical_admin: false, can_validate: false });
            }
        }
        if (endpoint.path === 'trusted-access') {
            return fail(res, 400, 'unsupported_contract_version', 'Trusted access uses API version 2.0.', version);
        }
        const denial = operationalDenial(endpoint, identity.roles);
        if (denial) return fail(res, denial.status, denial.code, denial.message, version);

        const sendsBody = req.method === 'POST';
        if (sendsBody && (!req.body || typeof req.body !== 'object' || Array.isArray(req.body))) {
            return fail(res, 400, 'invalid_request_body', 'Send a JSON object.', version);
        }
        const headers = { Accept: 'application/json' };
        if (version === '2.0' || req.headers['x-mdc-contract-version'] !== undefined) {
            headers['X-MDC-Contract-Version'] = version;
        }
        if (sendsBody) headers['Content-Type'] = 'application/json';
        // An MDC read never delegates a browser credential or a caller's actor claim.
        const body = sendsBody ? { ...req.body, consumer_id: consumerIdentity(identity) } : undefined;
        try {
            const upstream = await fetch(publicOrigin + '/api/' + endpoint.path, {
                method: req.method, headers, redirect: 'error', cache: 'no-store', signal: AbortSignal.timeout(12000),
                body: sendsBody ? JSON.stringify(body) : undefined
            });
            const data = await upstream.json().catch(() => null);
            const neutralVersionError = upstream.status === 400 && data?.contract_version === undefined
                && data?.error?.code === 'unsupported_contract_version';
            if (data?.contract_version !== version && !neutralVersionError) {
                return fail(res, upstream.ok ? 502 : upstream.status, 'mdc_response_unavailable',
                    'The catalogue did not return the requested version.', version);
            }
            return send(res, upstream.status, data, upstream.headers.get('etag'));
        } catch {
            return fail(res, 502, 'mdc_connection_failed', 'The catalogue API did not respond.', version);
        }
    };
}

export default createMdcRelay();
