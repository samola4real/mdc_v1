"""Version 2 lifecycle receipts, with durable commit and visibility kept distinct."""

from urllib.parse import parse_qsl, urlparse

from django.conf import settings
from django.db import DatabaseError, connection
from rest_framework.response import Response

from apps.api.contract_negotiation import V2, negotiate_contract
from apps.api.gear_quality_scope_v2 import gear_quality_restricted
from apps.api.lifecycle_security import attach_etag
from apps.providers.catalogue_sync_service import (
    CatalogueSyncError,
    _graph_store_authorization_header,
    process_publication_sync,
    validate_authoritative_fuseki_configuration,
)
from apps.providers.models import ProviderPublication

_MESSAGES = {
    "register": "Provider and offerings successfully published.",
    "provider_update": "Provider information successfully updated.",
    "offering_create": "Offering successfully published.",
    "offering_update": "Offering successfully updated.",
    "provider_delete": "Provider and associated offerings successfully deleted.",
    "offering_delete": "Offering successfully deleted.",
}


def public_failure(status, code, message, *, errors=None, headers=None):
    data = {
        "contract_version": V2,
        "status": "failed",
        "error": {"code": code, "message": message},
    }
    if errors is not None:
        data["errors"] = errors
    return Response(
        data, status=status, headers={"Cache-Control": "no-store", **(headers or {})}
    )


def guarded_error(request, response, version=None):
    if (version or negotiate_contract(request)[0]) != V2:
        return response
    return public_failure(
        response.status_code,
        **response.data["error"],
        headers=dict(response.headers),
    )


def sync_configuration_error():
    try:
        if (
            not getattr(settings, "MDC_CATALOG_SYNC_ENABLED", False)
            or not getattr(settings, "MDC_CATALOG_AUTO_SYNC_ENABLED", False)
            or not connection.get_autocommit()
            or connection.in_atomic_block
        ):
            raise CatalogueSyncError
        _, graph_url = validate_authoritative_fuseki_configuration()
        if parse_qsl(urlparse(graph_url).query, keep_blank_values=True) != [
            ("default", "")
        ]:
            raise CatalogueSyncError
        if _graph_store_authorization_header() is None and gear_quality_restricted():
            raise CatalogueSyncError
    except (CatalogueSyncError, DatabaseError):
        return public_failure(
            503,
            "catalogue_publication_unavailable",
            "Authoritative catalogue publication is unavailable for this request.",
        )
    return None


def write_receipt(result, operation, status):
    payload = {"contract_version": V2, "provider_id": result["provider_id"]}
    if operation == "register":
        payload["offering_ids"] = result["offering_ids"]
    elif operation.startswith("offering_"):
        payload["offering_id"] = (
            result["target"]["entity_id"]
            if operation == "offering_delete"
            else result["offering_id"]
        )

    completed = False
    try:
        publication_id = result["publication_id"]
        sync = process_publication_sync(publication_id, verify_visibility=True)
        completed = (
            sync["status"] in {"succeeded", "noop"}
            and ProviderPublication.objects.filter(
                pk=publication_id,
                status=ProviderPublication.Status.SYNCED,
            ).exists()
        )
    except (CatalogueSyncError, DatabaseError):
        # The lifecycle transaction committed. Recovery owns the durable outbox.
        pass
    if not completed:
        return Response(
            {
                **payload,
                "status": "publication_pending",
                "error": {
                    "code": "catalogue_publication_incomplete",
                    "message": (
                        "Provider information has been saved, but catalogue publication is not yet complete."
                        if operation == "register"
                        else "The lifecycle change was saved, but catalogue publication is not yet complete."
                    ),
                },
            },
            status=503,
            headers={"Cache-Control": "no-store"},
        )
    return attach_etag(
        Response(
            {**payload, "status": "completed", "message": _MESSAGES[operation]},
            status=status,
            headers={"Cache-Control": "no-store"},
        ),
        result.get("_etag"),
    )
