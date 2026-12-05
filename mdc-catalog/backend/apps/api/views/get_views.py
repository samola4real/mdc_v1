from django.views.decorators.vary import vary_on_headers
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.api.contract_negotiation import CONTRACT_HEADER, V2, negotiate_contract
from apps.api.lifecycle_security import (
    attach_etag,
    authenticate_lifecycle_request,
)
from apps.api.public_contract import (
    PUBLIC_CONTRACT_VERSION,
    build_public_error,
    build_public_catalog_filters,
    build_public_health_response,
)
from apps.ontology.service_discovery_registry_v2 import build_catalog_filters_v2
from apps.providers.provider_lifecycle_repository import (
    get_offering_lifecycle,
    get_provider_lifecycle,
    list_provider_lifecycle_offerings,
)


@api_view(["GET"])
def health(request):
    return Response(build_public_health_response())


@vary_on_headers(CONTRACT_HEADER)
@api_view(["GET"])
def catalog_filters(request):
    version, error = negotiate_contract(request)
    if error is not None:
        return error
    builder = build_catalog_filters_v2 if version == V2 else build_public_catalog_filters
    return Response(builder())


def _not_found(entity):
    return Response(
        build_public_error(
            code=f"{entity}_not_found",
            message=f"The requested {entity} was not found.",
        ),
        status=status.HTTP_404_NOT_FOUND,
    )


def _trusted_read_or_response(request):
    _context, error_response = authenticate_lifecycle_request(request, write=False)
    return error_response


@vary_on_headers(CONTRACT_HEADER)
@api_view(["GET", "PATCH", "DELETE"])
def provider_detail(request, provider_id):
    if request.method == "PATCH":
        from apps.api.views.post_views import provider_update
        return provider_update(request, provider_id)
    if request.method == "DELETE":
        from apps.api.views.post_views import provider_delete
        return provider_delete(request, provider_id)

    error_response = _trusted_read_or_response(request)
    if error_response is not None:
        return error_response
    _, error_response = negotiate_contract(request)
    if error_response is not None:
        return error_response

    provider = get_provider_lifecycle(provider_id)
    if provider is None:
        return _not_found("provider")
    etag = provider.pop("_etag", None)
    return attach_etag(
        Response({"contract_version": PUBLIC_CONTRACT_VERSION, **provider}),
        etag,
    )


@vary_on_headers(CONTRACT_HEADER)
@api_view(["GET", "POST"])
def provider_offerings(request, provider_id):
    if request.method == "POST":
        from apps.api.views.post_views import provider_offering_create
        return provider_offering_create(request, provider_id)

    error_response = _trusted_read_or_response(request)
    if error_response is not None:
        return error_response
    _, error_response = negotiate_contract(request)
    if error_response is not None:
        return error_response

    offerings = list_provider_lifecycle_offerings(provider_id)
    if offerings is None:
        return _not_found("provider")
    return Response(
        {
            "contract_version": PUBLIC_CONTRACT_VERSION,
            "provider_id": provider_id,
            "offerings": offerings,
        }
    )


@vary_on_headers(CONTRACT_HEADER)
@api_view(["GET", "PATCH", "DELETE"])
def offering_detail(request, offering_id):
    if request.method == "PATCH":
        from apps.api.views.post_views import offering_update
        return offering_update(request, offering_id)
    if request.method == "DELETE":
        from apps.api.views.post_views import offering_delete
        return offering_delete(request, offering_id)

    error_response = _trusted_read_or_response(request)
    if error_response is not None:
        return error_response
    _, error_response = negotiate_contract(request)
    if error_response is not None:
        return error_response

    offering = get_offering_lifecycle(offering_id)
    if offering is None:
        return _not_found("offering")
    etag = offering.pop("_etag", None)
    return attach_etag(
        Response({"contract_version": PUBLIC_CONTRACT_VERSION, **offering}),
        etag,
    )
