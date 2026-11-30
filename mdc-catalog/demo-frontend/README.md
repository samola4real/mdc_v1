# MDC Demo Frontend

The Next.js application uses MaaSAI Keycloak for the Provider, Consumer and Admin areas. The same-origin relay connects all MDC operations to the accepted Stage B Production API.

## Local demonstration

Use Node.js 20.18 or later with the existing npm lockfile. If dependencies are already installed, start with the second command.

```bash
npm ci
npm run dev -- --hostname 127.0.0.1 --port 3000
```

Open [the demo](http://localhost:3000/demo) with an approved test account. The MAASAI realm's `myClient` must allow that localhost redirect and web origin.

The loopback session policy verifies the Keycloak signature, issuer, expiry, subject, token type and authorized client. It confirms the subject through Keycloak UserInfo and recognizes the signed demo roles. An approved `MDC_KEYCLOAK_AUDIENCE` enables audience validation and requires `MDC_KEYCLOAK_ROLE_SOURCE` set to `client` or `realm`. A role source alone limits the loopback policy to that claim.

The browser sends its Keycloak access token to the same-origin `/api/mdc` route. The relay verifies the method, route and Keycloak role, then forwards to `https://maasai-mdc-v1.vercel.app`. Only the required content and conditional headers go upstream. Provider IDs use lowercase letters and digits separated by single underscores, up to 255 characters. Explicit offering IDs use the same format, up to 512 characters, and start with the owning provider ID followed by an underscore. Conditional changes carry the current strong ETag.

This temporary demonstration grants role-wide catalogue access. Authorized Provider and Admin users can manage any registered provider and its offerings. Only Admin can delete providers. Consumer access stays read-only. The frontend applies no per-user tenant ownership policy.

Consumer discovery sends strict searches for technical and certification criteria. Selecting material or process preferences explicitly opts into lenient searches while keeping technical and certification criteria mandatory. [Discovery contract](../docs/Partner_API/MaaSAI_MDC_API_Documentation.md#6-service-discovery-search)

## Verification

```bash
node --experimental-default-type=module --test tests/*.test.mjs
npm run lint
npm run build
```

For a read-only demonstration, use Provider validation and management, Consumer searches and PDF export, and Admin availability and provider lookups.

## Repository and release boundary

GitHub is the controlled development source after the sanitized snapshot import.
GitLab remains the historical and official release repository.

- [Sanitized snapshot provenance](../docs/Demo_Frontend/00_frontend_sanitized_snapshot_import_provenance.md)
- [GitHub-to-GitLab release mapping](../docs/Demo_Frontend/01_frontend_github_to_gitlab_release_mapping.md)
- [Comprehensive MDC implementation report and user manual](../docs/MDC_Comprehensive_Implementation_Report_and_User_Manual.md)
