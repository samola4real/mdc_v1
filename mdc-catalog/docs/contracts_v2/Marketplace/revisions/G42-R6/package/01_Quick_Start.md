# Quick start

## Connect

1. Import [04_Postman_Collection_G42-R6.json](04_Postman_Collection_G42-R6.json) and [05_Postman_Marketplace_Provider_2.json](05_Postman_Marketplace_Provider_2.json). Select the **MDC Marketplace Pilot - designated provider 2** environment. The base URL is `https://maasai-mdc-v1.vercel.app`.
2. Run **Health**, **Restricted filters**, **Search restricted v2**, and **Validate proposed publication**. Health responds with wire version `1.0`. Use `X-MDC-Contract-Version: 2.0` for the remaining calls in this guide. A compatible POST or PATCH body can also select v2 by including `"contract_version": "2.0"`. Both selectors must agree when sent together.
3. Use only `mdc_g42r4_6e13098f2c2c7db9f6c07507` for Marketplace lifecycle testing. The collection requires the supplied environment and sends **No Auth**. The pilot has universal network reachability, no coordination requirement, and owner-directed closeout.

## Exercise both offering families

Run lifecycle requests individually. Register the example with the spur gear offering. Retrieve the provider, offering list, and individual spur offering. Patch the provider. Add the splined shaft offering using the add-offering request. Search after both publications using [the gear and shaft request examples](examples/03_Discovery.json). Read the current spur offering, patch the spur offering, and confirm discovery changes immediately. Read the updated spur offering, delete it, and confirm that the shaft remains available. Fetch the **provider** again and delete it to remove the remaining shaft. Verify affected detail reads return 404 and the disposable offerings disappear from discovery.

The [lifecycle examples](examples/01_Lifecycle.json) include an alternative initial registration containing both offerings. If you choose it, skip the separate add request for that same shaft ID. Re-register after cleanup for repeat testing.

## Update safely

The collection caches `providerEtag` and `spurOfferingEtag` separately. It fills `X-MDC-If-Match` on PATCH and DELETE only when the relevant strong ETag is present. Adding, patching or deleting an offering clears the cached provider ETag. Fetch the provider again before its next mutation. For a manually addressed shaft, GET that exact offering and use its ETag in your HTTP client. Keep the quotes around the full token. With HTTP 412, fetch the same resource and reconcile the change before trying again. An ETag is a concurrency precondition.

Only fictional declarations belong in the disposable provider record. The current public pilot restricts management to the two owner-designated IDs. The supplied Marketplace environment uses provider 2 to keep owner testing separate.
