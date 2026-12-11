# MaaSAI MDC Marketplace Developer Package 2.0.3-G4.2-R6

Start with [Quick start](01_Quick_Start.md). The operational pilot exposes the 13 core APIs at **https://maasai-mdc-v1.vercel.app**. The API wire version remains `2.0` for the restricted interface. Package version `2.0.3-G4.2-R6` identifies this handover.

Use [the Postman collection](04_Postman_Collection_G42-R6.json) and [the Marketplace Provider 2 environment](05_Postman_Marketplace_Provider_2.json). See [the API reference](02_API_Reference.md) for all operations, data fields and concurrency. The [OpenAPI document](03_OpenAPI_G42-R6.json) describes the deployed restricted pilot surface. [Errors and recovery](06_Errors_and_Recovery.md) covers failures and committed pending receipts. [Integration checklist](07_Integration_Checklist.md) and [operational acceptance](08_Operational_Acceptance.md) distinguish test evidence and external responsibilities.

This package supersedes the earlier G4.2-R2 integration package for the live pilot. The accepted 20D.1 wire contract remains the baseline. The [historical reference](reference/PROVENANCE.md) explains the overlays and immutable inputs. [Contents](CONTENTS.md) lists the files and `SHA256SUMS.txt` verifies them.

The token-free pilot is limited to disposable test records. It stays open until owner-directed closeout. The Marketplace owns user identity and business authorization. An authenticated operational Marketplace integration is a separate release decision.
