"""Contract selection for the harmonized routes only."""

from collections.abc import Mapping

from django.conf import settings
from rest_framework.response import Response

from apps.api.public_contract import (
    PUBLIC_CONTRACT_VERSION,
    build_public_error,
    validate_contract_version,
)


CONTRACT_HEADER = "X-MDC-Contract-Version"
V2 = "2.0"
_AVAILABLE_V2_OPERATIONS = {
    ("catalog-filters", "GET"),
    ("provider-publication-validation", "POST"),
    ("provider-publication", "POST"),
    ("provider-detail", "GET"),
    ("provider-detail", "PATCH"),
    ("provider-detail", "DELETE"),
    ("provider-offerings", "GET"),
    ("provider-offerings", "POST"),
    ("offering-detail", "GET"),
    ("offering-detail", "PATCH"),
    ("offering-detail", "DELETE"),
    ("service-discovery-search", "POST"),
}


def negotiate_contract(request, data=None):
    """Return a version or a neutral error before invoking a versioned handler."""
    header = request.headers.get(CONTRACT_HEADER)
    if header is not None:
        header = header.strip()
    body = data.get("contract_version") if isinstance(data, Mapping) else None

    # Empty/null body declarations have historically selected the v1 default.
    # An explicit header cannot be combined with a different declaration.
    supplied_in_body = isinstance(data, Mapping) and "contract_version" in data
    if header is not None and supplied_in_body and header != body:
        return None, _version_error("The header and body contract versions must agree.")
    version = header if header is not None else body
    if header is None and version in (None, ""):
        version = PUBLIC_CONTRACT_VERSION
    if version == PUBLIC_CONTRACT_VERSION:
        return version, None
    if (
        version == V2
        and getattr(settings, "MDC_API_V2_ENABLED", False)
        and (getattr(request.resolver_match, "url_name", None), request.method)
        in _AVAILABLE_V2_OPERATIONS
    ):
        return version, None
    if header is None and version == V2:
        # Keep the existing body-only error when the known v2 contract is gated.
        try:
            validate_contract_version(version)
        except ValueError as exc:
            return None, Response(
                build_public_error(code="unsupported_contract_version", message=str(exc)),
                status=400,
            )
    return None, _version_error("The requested contract version is unavailable for this operation.")


def _version_error(message):
    return Response(
        {"error": {"code": "unsupported_contract_version", "message": message}},
        status=400,
    )
