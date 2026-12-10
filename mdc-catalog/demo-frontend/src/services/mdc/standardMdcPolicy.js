export function requestVersion(header, body) {
    if (header !== undefined && typeof header !== 'string') return null;
    const requested = header?.trim();
    const declared = body?.contract_version;
    if (requested !== undefined && Object.hasOwn(body ?? {}, 'contract_version') && requested !== declared) return null;
    const version = requested ?? declared;
    if (requested === undefined && (version == null || version === '')) return '1.0';
    return version === '1.0' || version === '2.0' ? version : null;
}

export function operationalDenial(endpoint, roles) {
    if (endpoint.write) return {
        status: 403, code: 'mdc_publication_disabled',
        message: 'Provider publication and lifecycle changes are disabled for the operational catalogue.'
    };
    if (endpoint.resource || endpoint.path === 'provider-publication/validation') {
        if (roles.includes('provider') && !roles.includes('admin')) return {
            status: 403, code: 'mdc_provider_binding_required',
            message: 'Provider access requires an approved server-side account-to-provider assignment and a trusted service connection.'
        };
        return {
            status: 503, code: 'mdc_trusted_service_unavailable',
            message: 'This operation requires an approved server-side trusted service connection.'
        };
    }
    return null;
}
