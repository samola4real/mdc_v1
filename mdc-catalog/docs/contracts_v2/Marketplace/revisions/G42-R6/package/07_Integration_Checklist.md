# Marketplace integration checklist

## Current token-free pilot

- Use the stable operational URL and the Marketplace Provider 2 environment. Keep example company and capability data fictional. Exercise the 13 routes through the supplied collection and record statuses and any sanitized request correlation IDs.
- Refresh restricted filters, build forms from matching profiles, and verify restricted gear-quality requirements and declarations return HTTP 400. Confirm an impossible strict request returns 200 with no results and that API v1 reads remain compatible.
- Register one disposable provider. Add a second manufacturing family, retrieve full capability details, and check immediate discovery after registration, add, update and deletion.
- Refresh the exact ETag after changes. Reproduce a stale strong token response with HTTP 412 using only the disposable record. Verify completed DELETE receipts and removal from discovery. Confirm cleanup before reusing the ID.
- Keep provider IDs and offering ownership scope fixed. For scope-denial evidence use the documented operational verification. Avoid any new writes against retained providers. Record a pending success separately and escalate it for original-publication recovery.

## Eventual authorized integration

The Marketplace owns the MaaSAI user session, identity verification, authorization, onboarding, company association, tenant membership and business workflow. Its trusted server remains the sole Marketplace intermediary to MDC APIs. It derives the actor from a verified identity, checks the tenant/provider binding, verifies the offering's actual parent, and checks administrator permissions for status changes and deletion. It overwrites any caller-supplied actor or role indication before constructing server requests. Keep any future MDC trusted-service credential in approved server custody and out of browsers and exported collections.

Before a future authenticated release, prove positive owner and administrator cases and negative anonymous, revoked, cross-tenant, cross-provider, mismatched parent, caller-supplied actor and insufficient-administrator cases through the real Marketplace workload. Verify permitted server direct access and denial of unauthorized direct or legacy ingress. Verify version-specific ETags and pending-publication recovery in the designated isolated environment.

MDC owns the catalogue, validation, publication, synchronization, semantic matching and API permissions. The independent standalone frontend retains MaaSAI Keycloak and Consumer, Provider and Admin interfaces. The public pilot does not require Marketplace identity integration. That temporary scope provides no evidence of real Marketplace authorization.
