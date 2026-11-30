const identifierPattern = /^[a-z0-9]+(?:_[a-z0-9]+)*$/;

const validIdentifier = (id, limit) => (
    typeof id === 'string' && id.length <= limit && id.match(identifierPattern)?.[0] === id
);

export const isProviderId = (id) => validIdentifier(id, 255);

export const isOfferingId = (id, providerId) => (
    validIdentifier(id, 512) && (providerId === undefined
        || (isProviderId(providerId) && id.startsWith(providerId + '_')))
);
