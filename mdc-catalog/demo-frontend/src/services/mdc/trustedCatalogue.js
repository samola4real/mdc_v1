import { isOfferingId, isProviderId } from './identity.js';
import { isStrongTag } from '../../components/mdc/localDemoModels.js';

const version = '2.0';
const validationPath = 'provider-publication/validation';

const failure = (status, code, message) => ({ status, data: { contract_version: version, error: { code, message } } });
const forbidden = () => failure(403, 'mdc_assignment_forbidden', 'Your verified assignment does not allow access to this record or operation.');
const unavailable = () => failure(503, 'mdc_trusted_service_unavailable', 'The trusted catalogue service is unavailable. Try again later.');
const badResponse = () => failure(502, 'mdc_trusted_response_invalid', 'The trusted catalogue could not verify the current record.');
const safeNotFound = () => failure(404, 'mdc_trusted_record_not_found', 'The requested catalogue record was not found.');

function readPath({ resource, id }) {
    if (resource === 'offering' && isOfferingId(id)) return 'offerings/' + id;
    if (!isProviderId(id)) return null;
    if (resource === 'provider') return 'providers/' + id;
    if (resource === 'offerings') return 'providers/' + id + '/offerings';
    return null;
}

function principalAccess(identity, assignment) {
    if (!assignment || assignment.revoked) return { providerId: null, technicalAdmin: false };
    return {
        providerId: identity.roles.includes('provider') && isProviderId(assignment.providerId) ? assignment.providerId : null,
        technicalAdmin: identity.roles.includes('admin') && assignment.technicalAdmin === true
    };
}

export function trustedAccessSummary({ providerId, technicalAdmin }) {
    return {
        enabled: Boolean(providerId || technicalAdmin),
        provider_id: providerId,
        technical_admin: technicalAdmin,
        can_validate: Boolean(providerId)
    };
}

function isRestrictedOffering(offering) {
    return isOfferingId(offering?.offering_id) && !Object.hasOwn(offering.family_capabilities ?? {}, 'gear_quality');
}

/**
 * The caller supplies verified identity and a server-side assignment resolver.
 * The application does not store accounts, organizational membership or onboarding.
 */
export function createTrustedCatalogue({ origin, bearer, resolveAssignment, fetcher = fetch }) {
    const target = new URL(origin);
    if (!['http:', 'https:'].includes(target.protocol) || target.origin !== origin
        || !/^[a-zA-Z0-9._~-]{32,512}$/.test(bearer) || typeof resolveAssignment !== 'function') {
        throw new Error('Invalid trusted catalogue server configuration.');
    }

    return async function trustedCatalogue({ method, endpoint, body, identity, actor }) {
        const lookupPath = method === 'GET' ? readPath(endpoint) : null;
        const validation = method === 'POST' && endpoint.path === validationPath;
        const access = method === 'GET' && endpoint.path === 'trusted-access';
        if (endpoint.write || (!lookupPath && !validation && !access)) return forbidden();

        try {
            const principal = principalAccess(identity, await resolveAssignment(identity));
            const { providerId, technicalAdmin } = principal;
            if (access) return { status: 200, data: { contract_version: version, ...trustedAccessSummary(principal) } };
            if ((!providerId && !technicalAdmin) || (validation && !providerId)) return forbidden();
            if (lookupPath && endpoint.resource !== 'offering' && !technicalAdmin && endpoint.id !== providerId) return forbidden();

            const signal = AbortSignal.timeout(12000);
            const request = async (path, payload) => {
                const headers = {
                    Accept: 'application/json',
                    'Accept-Encoding': 'identity',
                    Authorization: 'Bearer ' + bearer,
                    'X-MDC-Actor-Id': actor,
                    'X-MDC-Contract-Version': version
                };
                if (payload !== undefined) headers['Content-Type'] = 'application/json';
                const response = await fetcher(origin + '/api/' + path, {
                    method: payload === undefined ? 'GET' : 'POST',
                    headers, redirect: 'error', cache: 'no-store', signal,
                    body: payload === undefined ? undefined : JSON.stringify(payload)
                });
                if ([401, 403, 429].includes(response.status) || response.status >= 500) return unavailable();
                const data = await response.json().catch(() => null);
                const expected = payload === undefined ? [200, 404] : [200, 400];
                if (!expected.includes(response.status) || data?.contract_version !== version) return badResponse();
                return { status: response.status, etag: response.headers.get('etag'), data };
            };

            const readOffering = async (offeringId, asAdmin = technicalAdmin) => {
                const result = await request('offerings/' + offeringId);
                if (result.status === 404) return safeNotFound();
                if (result.status !== 200) return result;
                if (!isRestrictedOffering(result.data) || result.data.offering_id !== offeringId
                    || !isProviderId(result.data.provider_id) || !isStrongTag(result.etag)) return badResponse();
                if (!asAdmin && result.data.provider_id !== providerId) return forbidden();
                return result;
            };

            if (validation) {
                if (!body || typeof body !== 'object' || Array.isArray(body) || body.provider_id !== providerId) return forbidden();
                const offerings = Array.isArray(body.offerings) ? body.offerings : [];
                const ids = new Set(offerings.map((item) => item?.offering_id).filter((id) => isOfferingId(id)));
                for (const id of ids) {
                    if (!isOfferingId(id, providerId)) return forbidden();
                    const found = await readOffering(id, false);
                    if (found.status !== 200 && found.status !== 404) return found;
                }
                const result = await request(validationPath, body);
                if (result.status === 200 && result.data.valid !== true) return badResponse();
                if (result.status === 400 && result.data.valid !== false) return badResponse();
                return result;
            }

            if (endpoint.resource === 'offering') return await readOffering(endpoint.id);
            const result = await request(lookupPath);
            if (result.status === 404) return safeNotFound();
            if (result.status !== 200) return result;
            if (result.data.provider_id !== endpoint.id) return badResponse();
            if (endpoint.resource === 'provider' && !isStrongTag(result.etag)) return badResponse();
            if (endpoint.resource === 'offerings' && (!Array.isArray(result.data.offerings)
                || result.data.offerings.some((offering) => !isRestrictedOffering(offering)))) return badResponse();
            return result;
        } catch {
            return unavailable();
        }
    };
}
