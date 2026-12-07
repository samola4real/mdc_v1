"""Explicit offline configuration for task-owned catalogue test fixtures."""

from django.test import override_settings

from apps.providers.service_discovery_db_repository import import_service_discovery_provider_records


def offline_bootstrap_settings():
    return override_settings(
        MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED=True,
        MDC_API_V2_ENABLED=False,
        MDC_PROVIDER_PUBLICATION_ENABLED=False,
        MDC_CATALOG_SYNC_ENABLED=False,
        MDC_CATALOG_AUTO_SYNC_ENABLED=False,
        MDC_AUTHORITATIVE_PREVIEW_PROOF=False,
        SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT="",
        SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT="",
    )


def bootstrap_provider_records(records):
    with offline_bootstrap_settings():
        return import_service_discovery_provider_records(records)
