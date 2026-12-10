import { jwtVerify } from 'jose';
import { normalizeDemoRoles } from '../../components/mdc/demoAuth.js';

const mdcRoles = ['provider', 'consumer', 'admin'];

export async function verifyMdcIdentity(token, { issuer, clientId, audience, roleSource, keys, confirmSession }) {
    const { payload } = await jwtVerify(token, keys, {
        algorithms: ['RS256'],
        issuer,
        audience: audience || undefined,
        requiredClaims: ['exp', 'sub', 'azp', 'typ']
    });
    if (payload.azp !== clientId || payload.typ !== 'Bearer' || typeof payload.sub !== 'string' || !payload.sub) return null;
    if (!audience && !(await confirmSession?.(token, payload.sub))) {
        throw new Error('The Keycloak session could not be verified.');
    }
    const claims = {
        realm: payload.realm_access?.roles,
        client: payload.resource_access?.[clientId]?.roles
    };
    const sources = roleSource ? [claims[roleSource]] : [claims.realm, claims.client];
    const signedRoles = sources.flatMap((roles) => Array.isArray(roles) ? roles : []);
    return { issuer, subject: payload.sub, roles: normalizeDemoRoles(signedRoles).filter((role) => mdcRoles.includes(role)) };
}
