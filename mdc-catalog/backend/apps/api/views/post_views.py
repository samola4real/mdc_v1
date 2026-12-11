from copy import deepcopy

from django.conf import settings
from django.db import DatabaseError
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.exceptions import ParseError, ValidationError
from rest_framework.response import Response

from apps.api.contract_negotiation import V2, negotiate_contract
from apps.api.gear_quality_scope_v2 import (
    gear_quality_restricted,
    offering_quality_error,
    publication_quality_error,
    restrict_offering,
    search_quality_error,
)
from apps.api.lifecycle_v2_response import guarded_error, public_failure, sync_configuration_error, write_receipt
from apps.api.publication_lifecycle_v2 import offering_create_data, registration_data
from apps.api.lifecycle_security import (
    attach_etag,
    authenticate_lifecycle_request,
    get_if_match_or_error,
)
from apps.api.publication_v2 import PublicationValidationError, normalize_publication_v2
from apps.api.public_contract import (
    PUBLIC_CONTRACT_VERSION,
    build_public_error,
    build_public_service_discovery_response,
    build_service_discovery_failure_v2,
)
from apps.api.service_discovery_search_v2 import valid_request_id, validate_search_v2
from apps.api.service_discovery_publication_serializers import (
    ServiceDiscoveryPublicationSerializer,
    validate_lifecycle_offering,
)
from apps.api.provider_lifecycle_serializers import (
    OfferingCreateSerializer,
    OfferingPatchSerializer,
    ProviderPatchSerializer,
)
from apps.providers.provider_lifecycle_write_service import (
    LifecycleConflict,
    LifecycleInvalidOfferingIdentity,
    LifecycleNotFound,
    LifecyclePreconditionFailed,
    LifecycleWriteError,
    add_provider_offering,
    delete_offering,
    delete_provider,
    register_provider,
    update_offering,
    update_provider,
)
from apps.providers.catalogue_sync_service import (
    CatalogueSyncError,
    process_publication_sync,
)
from apps.providers.models import ProviderPublication
from apps.providers.pilot_scope import PilotProviderOutsideScope
from apps.providers.restricted_lifecycle_policy import RestrictedEvidenceConflict
from apps.providers.service_discovery_publication import (
    normalize_service_discovery_publication,
)
from apps.api.service_discovery_search_serializers import (
    ServiceDiscoverySearchRequestSerializer,
)
from apps.search.service_discovery_normalizer import (
    normalize_service_discovery_search_request,
)
from apps.search.service_discovery_runtime_search import (
    ServiceDiscoveryRuntimeSearchError,
    search_service_discovery_with_runtime_backends,
)


def make_json_safe(value):
    if isinstance(value, dict):
        return {str(key): make_json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [make_json_safe(item) for item in value]
    if isinstance(value, (str, int, float, bool, type(None))):
        return value
    return str(value)


def _write_disabled():
    return Response(
        build_public_error(
            code="provider_publication_disabled",
            message="Provider lifecycle writes are disabled for this environment.",
        ),
        status=status.HTTP_403_FORBIDDEN,
    )


def _invalid(code, message, details):
    return Response(
        build_public_error(
            code=code,
            message=message,
            details=make_json_safe(details),
        ),
        status=status.HTTP_400_BAD_REQUEST,
    )


def _write_exception_response(exc):
    if isinstance(exc, LifecycleInvalidOfferingIdentity):
        return Response(
            build_public_error(
                code="invalid_offering_id",
                message=(
                    "A stable offering identity could not be generated; "
                    "supply a distinct valid offering_id."
                ),
            ),
            status=status.HTTP_400_BAD_REQUEST,
        )
    if isinstance(exc, LifecycleNotFound):
        return Response(
            build_public_error(
                code=f"{exc.entity}_not_found",
                message=f"The requested {exc.entity} was not found.",
            ),
            status=status.HTTP_404_NOT_FOUND,
        )
    if isinstance(exc, LifecyclePreconditionFailed):
        return Response(
            build_public_error(
                code=f"{exc.entity}_precondition_failed",
                message=(
                    f"The requested {exc.entity} changed after it was retrieved; "
                    "fetch the current representation and retry."
                ),
            ),
            status=status.HTTP_412_PRECONDITION_FAILED,
        )
    if isinstance(exc, LifecycleConflict):
        messages = {
            "provider_already_exists": "The provider is already registered.",
            "offering_already_exists": "The offering is already registered.",
        }
        return Response(
            build_public_error(code=exc.code, message=messages[exc.code]),
            status=status.HTTP_409_CONFLICT,
        )
    return Response(
        build_public_error(
            code="provider_lifecycle_write_unavailable",
            message="The provider lifecycle write could not be completed.",
        ),
        status=status.HTTP_503_SERVICE_UNAVAILABLE,
    )


def _select_payload(request):
    data = request.data
    version, error = negotiate_contract(request, data)
    if error is not None:
        return None, None, error
    payload = deepcopy(data)
    if isinstance(payload, dict):
        payload.pop("contract_version", None)
    return payload, version, None


def _trusted_context_or_response(request, *, write=False):
    return authenticate_lifecycle_request(request, write=write)


def _write_response(result, http_status):
    result = dict(result)
    etag = result.pop("_etag", None)
    if getattr(settings, "MDC_CATALOG_AUTO_SYNC_ENABLED", False):
        publication_id = result["publication_id"]
        try:
            sync_result = process_publication_sync(
                publication_id,
                verify_visibility=True,
            )
        except (CatalogueSyncError, DatabaseError):
            sync_result = {"status": "pending"}

        publication = ProviderPublication.objects.get(pk=publication_id)
        if (
            sync_result["status"] in {"succeeded", "noop"}
            and publication.status == ProviderPublication.Status.SYNCED
        ):
            result["status"] = "completed"
            result["publication_status"] = publication.status
            result["sync_status"] = "succeeded"
            return attach_etag(Response(result, status=http_status), etag)

        sync_status = (
            "failed"
            if publication.status == ProviderPublication.Status.SYNC_FAILED
            else "pending"
        )
        result["publication_status"] = publication.status
        result["sync_status"] = sync_status
        result["error"] = build_public_error(
            code="catalogue_publication_incomplete",
            message=(
                "The lifecycle change is committed, but authoritative catalogue "
                "publication is not complete. Automated recovery can retry the "
                "recorded publication without repeating the lifecycle mutation."
            ),
        )["error"]
        return attach_etag(
            Response(result, status=status.HTTP_503_SERVICE_UNAVAILABLE),
            etag,
        )
    return attach_etag(Response(result, status=http_status), etag)


def _pilot_scope_forbidden():
    return public_failure(403, "mdc_pilot_scope_forbidden", "Only designated test providers can be modified.")


def _v2_lifecycle_write(request, operation, handler, *args, status_code, security, **kwargs):
    scope = security.pilot_scope
    if scope is not None:
        if operation == "register":
            if not scope.dynamic_registration and args[0]["provider_id"] not in scope.provider_ids:
                return _pilot_scope_forbidden()
            kwargs["dynamic_pilot_record"] = scope.dynamic_registration
        else:
            if (
                operation not in ("offering_update", "offering_delete")
                and not scope.dynamic_registration
                and args[0] not in scope.provider_ids
            ):
                return _pilot_scope_forbidden()
            kwargs["pilot_scope"] = scope
    config_error = sync_configuration_error()
    if config_error is not None:
        return config_error
    try:
        result = handler(*args, contract_version=V2, **kwargs)
    except PublicationValidationError as exc:
        return _v2_lifecycle_invalid(exc)
    except PilotProviderOutsideScope:
        return _pilot_scope_forbidden()
    except RestrictedEvidenceConflict:
        return public_failure(
            403, "restricted_gear_quality_evidence",
            "This operation would affect protected gear-quality evidence.",
        )
    except (LifecycleConflict, LifecycleInvalidOfferingIdentity, LifecycleNotFound, LifecyclePreconditionFailed, LifecycleWriteError) as exc:
        if isinstance(exc, LifecycleConflict):
            message = (
                "A provider with this ID already exists."
                if exc.code == "provider_already_exists"
                else "An offering with this ID already exists."
            )
            return public_failure(409, exc.code, message)
        if isinstance(exc, LifecyclePreconditionFailed):
            entity = exc.entity
            return public_failure(
                412, f"{entity}_precondition_failed",
                f"This {entity} has changed since it was retrieved. Reload before updating.",
            )
        return guarded_error(request, _write_exception_response(exc), V2)
    return write_receipt(result, operation, status_code)


def _publication_enabled():
    return settings.MDC_PROVIDER_PUBLICATION_ENABLED and (
        not gear_quality_restricted()
        or (
            settings.MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED
            and settings.MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED
        )
    )


def _restricted_write_version(request, version):
    if gear_quality_restricted() and version != V2:
        return guarded_error(request, _write_disabled(), version)
    return None


def _restricted_admin_error(actor_id):
    if gear_quality_restricted() and actor_id not in settings.MDC_RESTRICTED_LIFECYCLE_ADMIN_ACTORS:
        return public_failure(
            403, "restricted_lifecycle_admin_required",
            "This operation requires an authorized lifecycle administrator.",
        )
    return None


def _restricted_quality_error(check, payload):
    if gear_quality_restricted() and (error := check(payload)) is not None:
        return _v2_lifecycle_invalid(PublicationValidationError(error["field"], error["message"]))
    return None


def _v2_lifecycle_invalid(exc):
    return public_failure(
        400, "invalid_provider_publication", "The provider lifecycle payload is invalid.",
        errors=[exc.as_field_error()],
    )


@api_view(["POST"])
def provider_publication(request):
    security, security_error = _trusted_context_or_response(request, write=True)
    if security_error is not None:
        return guarded_error(request, security_error)
    if not _publication_enabled():
        return guarded_error(request, _write_disabled())
    payload, version, error_response = _select_payload(request)
    if error_response is not None:
        return error_response
    if (restricted_error := _restricted_write_version(request, version)) is not None:
        return restricted_error
    if version == V2:
        if (scope_error := _restricted_quality_error(publication_quality_error, payload)) is not None:
            return scope_error
        try:
            canonical = registration_data(payload)
        except PublicationValidationError as exc:
            return _v2_lifecycle_invalid(exc)
        return _v2_lifecycle_write(
            request, "register", register_provider, canonical, request.data,
            status_code=201, security=security, actor_id=security.actor_id,
        )
    serializer = ServiceDiscoveryPublicationSerializer(data=payload)
    try:
        is_valid = serializer.is_valid()
        validation_errors = getattr(serializer, "_errors", None)
    except ValidationError as exc:
        is_valid = False
        validation_errors = exc.detail
    if not is_valid:
        return _invalid(
            "invalid_provider_publication",
            "The provider publication payload is invalid.",
            validation_errors,
        )
    try:
        result = register_provider(
            serializer.validated_data,
            payload,
            actor_id=security.actor_id,
        )
    except (LifecycleConflict, LifecycleInvalidOfferingIdentity, LifecycleNotFound, LifecyclePreconditionFailed, LifecycleWriteError) as exc:
        return _write_exception_response(exc)
    return _write_response(result, status.HTTP_201_CREATED)


def provider_update(request, provider_id):
    security, security_error = _trusted_context_or_response(request, write=True)
    if security_error is not None:
        return guarded_error(request, security_error)
    if not _publication_enabled():
        return guarded_error(request, _write_disabled())
    payload, version, error_response = _select_payload(request)
    if error_response is not None:
        return error_response
    if (restricted_error := _restricted_write_version(request, version)) is not None:
        return restricted_error
    expected_etag, precondition_error = get_if_match_or_error(request, required=version == V2)
    if precondition_error is not None:
        return guarded_error(request, precondition_error, version)
    if version == V2:
        if isinstance(payload, dict) and "status" in payload:
            if (admin_error := _restricted_admin_error(security.actor_id)) is not None:
                return admin_error
        if (
            isinstance(payload, dict) and "status" in payload
            and not getattr(settings, "MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED", False)
        ):
            return public_failure(403, "provider_status_forbidden", "Provider status changes require trusted authorization.")
        return _v2_lifecycle_write(
            request, "provider_update", update_provider, provider_id, payload, request.data,
            status_code=200, security=security, actor_id=security.actor_id, expected_etag=expected_etag,
        )
    serializer = ProviderPatchSerializer(data=payload)
    try:
        serializer.is_valid(raise_exception=True)
    except ValidationError as exc:
        return _invalid("invalid_provider_update", "The provider update is invalid.", exc.detail)
    try:
        result = update_provider(
            provider_id,
            serializer.validated_data,
            payload,
            actor_id=security.actor_id,
            expected_etag=expected_etag,
        )
    except (LifecycleConflict, LifecycleInvalidOfferingIdentity, LifecycleNotFound, LifecyclePreconditionFailed, LifecycleWriteError) as exc:
        return _write_exception_response(exc)
    return _write_response(result, status.HTTP_200_OK)


def provider_delete(request, provider_id):
    security, security_error = _trusted_context_or_response(request, write=True)
    if security_error is not None:
        return guarded_error(request, security_error)
    if not _publication_enabled():
        return guarded_error(request, _write_disabled())
    version, error_response = negotiate_contract(request)
    if error_response is not None:
        return error_response
    if (restricted_error := _restricted_write_version(request, version)) is not None:
        return restricted_error
    if version == V2 and (admin_error := _restricted_admin_error(security.actor_id)) is not None:
        return admin_error
    expected_etag, precondition_error = get_if_match_or_error(
        request, required=True
    )
    if precondition_error is not None:
        return guarded_error(request, precondition_error, version)
    if version == V2:
        return _v2_lifecycle_write(
            request, "provider_delete", delete_provider, provider_id,
            status_code=200, security=security, actor_id=security.actor_id, expected_etag=expected_etag,
        )
    try:
        result = delete_provider(
            provider_id,
            actor_id=security.actor_id,
            expected_etag=expected_etag,
        )
    except (
        LifecycleConflict,
        LifecycleInvalidOfferingIdentity,
        LifecycleNotFound,
        LifecyclePreconditionFailed,
        LifecycleWriteError,
    ) as exc:
        return _write_exception_response(exc)
    return _write_response(result, status.HTTP_200_OK)


def provider_offering_create(request, provider_id):
    security, security_error = _trusted_context_or_response(request, write=True)
    if security_error is not None:
        return guarded_error(request, security_error)
    if not _publication_enabled():
        return guarded_error(request, _write_disabled())
    payload, version, error_response = _select_payload(request)
    if error_response is not None:
        return error_response
    if (restricted_error := _restricted_write_version(request, version)) is not None:
        return restricted_error
    if version == V2:
        if (scope_error := _restricted_quality_error(offering_quality_error, payload)) is not None:
            return scope_error
        try:
            canonical = offering_create_data(payload, provider_id)
        except PublicationValidationError as exc:
            return _v2_lifecycle_invalid(exc)
        return _v2_lifecycle_write(
            request, "offering_create", add_provider_offering, provider_id, canonical, request.data,
            status_code=201, security=security, actor_id=security.actor_id,
        )
    serializer = OfferingCreateSerializer(
        data=payload,
        context={"provider_id": provider_id},
    )
    try:
        serializer.is_valid(raise_exception=True)
        offering = validate_lifecycle_offering(serializer.validated_data)
    except ValidationError as exc:
        return _invalid("invalid_offering", "The offering payload is invalid.", exc.detail)
    try:
        result = add_provider_offering(
            provider_id,
            offering,
            payload,
            actor_id=security.actor_id,
        )
    except (LifecycleConflict, LifecycleInvalidOfferingIdentity, LifecycleNotFound, LifecyclePreconditionFailed, LifecycleWriteError) as exc:
        return _write_exception_response(exc)
    return _write_response(result, status.HTTP_201_CREATED)


def offering_update(request, offering_id):
    security, security_error = _trusted_context_or_response(request, write=True)
    if security_error is not None:
        return guarded_error(request, security_error)
    if not _publication_enabled():
        return guarded_error(request, _write_disabled())
    payload, version, error_response = _select_payload(request)
    if error_response is not None:
        return error_response
    if (restricted_error := _restricted_write_version(request, version)) is not None:
        return restricted_error
    expected_etag, precondition_error = get_if_match_or_error(request, required=version == V2)
    if precondition_error is not None:
        return guarded_error(request, precondition_error, version)
    if version == V2:
        if (scope_error := _restricted_quality_error(offering_quality_error, payload)) is not None:
            return scope_error
        return _v2_lifecycle_write(
            request, "offering_update", update_offering, offering_id, payload, request.data,
            status_code=200, security=security, actor_id=security.actor_id, expected_etag=expected_etag,
        )
    serializer = OfferingPatchSerializer(data=payload)
    try:
        serializer.is_valid(raise_exception=True)
        result = update_offering(
            offering_id,
            serializer.validated_data,
            payload,
            actor_id=security.actor_id,
            expected_etag=expected_etag,
        )
    except ValidationError as exc:
        return _invalid("invalid_offering_update", "The offering update is invalid.", exc.detail)
    except (LifecycleConflict, LifecycleInvalidOfferingIdentity, LifecycleNotFound, LifecyclePreconditionFailed, LifecycleWriteError) as exc:
        return _write_exception_response(exc)
    return _write_response(result, status.HTTP_200_OK)


def offering_delete(request, offering_id):
    security, security_error = _trusted_context_or_response(request, write=True)
    if security_error is not None:
        return guarded_error(request, security_error)
    if not _publication_enabled():
        return guarded_error(request, _write_disabled())
    version, error_response = negotiate_contract(request)
    if error_response is not None:
        return error_response
    if (restricted_error := _restricted_write_version(request, version)) is not None:
        return restricted_error
    if version == V2 and (admin_error := _restricted_admin_error(security.actor_id)) is not None:
        return admin_error
    expected_etag, precondition_error = get_if_match_or_error(
        request, required=True
    )
    if precondition_error is not None:
        return guarded_error(request, precondition_error, version)
    if version == V2:
        return _v2_lifecycle_write(
            request, "offering_delete", delete_offering, offering_id,
            status_code=200, security=security, actor_id=security.actor_id, expected_etag=expected_etag,
        )
    try:
        result = delete_offering(
            offering_id,
            actor_id=security.actor_id,
            expected_etag=expected_etag,
        )
    except (
        LifecycleConflict,
        LifecycleInvalidOfferingIdentity,
        LifecycleNotFound,
        LifecyclePreconditionFailed,
        LifecycleWriteError,
    ) as exc:
        return _write_exception_response(exc)
    return _write_response(result, status.HTTP_200_OK)


@api_view(["POST"])
def provider_publication_validation(request):
    """Validate and normalize a provider payload without mutating any state."""
    _security, security_error = _trusted_context_or_response(request, write=False)
    if security_error is not None:
        return security_error
    if not getattr(settings, "MDC_PROVIDER_VALIDATION_ENABLED", False):
        return Response(
            build_public_error(
                code="provider_validation_disabled",
                message="Provider validation is disabled for this environment.",
            ),
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        payload, version, error_response = _select_payload(request)
    except ParseError:
        version, error_response = negotiate_contract(request)
        if error_response is not None:
            return error_response
        if version == V2:
            return _invalid_publication_v2({"field": "$", "message": "Must contain valid JSON."})
        raise
    if error_response is not None:
        return error_response
    if version == V2:
        return _publication_validation_v2(payload)

    serializer = ServiceDiscoveryPublicationSerializer(data=payload)
    try:
        is_valid = serializer.is_valid()
        validation_errors = getattr(serializer, "_errors", None)
    except ValidationError as exc:
        is_valid = False
        validation_errors = exc.detail

    if not is_valid:
        return Response(
            {
                "contract_version": PUBLIC_CONTRACT_VERSION,
                "valid": False,
                "message": "The provider publication payload is invalid.",
                "warnings": [],
                "error": {
                    "code": "invalid_provider_publication",
                    "details": make_json_safe(validation_errors),
                },
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        {
            "contract_version": PUBLIC_CONTRACT_VERSION,
            "valid": True,
            "message": "The provider publication payload is valid.",
            "warnings": [],
            "normalized_payload": normalize_service_discovery_publication(
                serializer.validated_data
            ),
        }
    )


def _invalid_publication_v2(error):
    return Response(
        {
            "contract_version": V2,
            "valid": False,
            "message": "Provider publication payload is invalid.",
            "errors": [error],
        },
        status=status.HTTP_400_BAD_REQUEST,
        headers={"Cache-Control": "no-store"},
    )


def _publication_validation_v2(payload):
    if gear_quality_restricted():
        error = publication_quality_error(payload)
        if error is not None:
            return _invalid_publication_v2(error)
    try:
        normalize_publication_v2(payload)
    except PublicationValidationError as exc:
        return _invalid_publication_v2(exc.as_field_error())
    return Response(
        {"contract_version": V2, "valid": True, "message": "Provider publication payload is valid."},
        headers={"Cache-Control": "no-store"},
    )


@api_view(["POST"])
def service_discovery_search(request):
    try:
        payload, version, error_response = _select_payload(request)
    except ParseError:
        version, error_response = negotiate_contract(request)
        if error_response is not None:
            return error_response
        if version == V2:
            return _invalid_search_v2(None, {"field": "$", "message": "Must contain valid JSON."})
        raise
    if error_response is not None:
        return error_response
    if version == V2:
        return _search_v2(payload)

    serializer = ServiceDiscoverySearchRequestSerializer(data=payload)

    try:
        is_valid = serializer.is_valid()
        validation_errors = getattr(serializer, "_errors", None)
    except ValidationError as exc:
        is_valid = False
        validation_errors = exc.detail

    if not is_valid:
        return Response(
            build_public_error(
                code="invalid_service_discovery_request",
                message="Invalid service-discovery search request.",
                details=make_json_safe(validation_errors),
            ),
            status=status.HTTP_400_BAD_REQUEST,
        )

    canonical_request = normalize_service_discovery_search_request(
        serializer.validated_data
    )

    try:
        internal_response = search_service_discovery_with_runtime_backends(
            canonical_request
        )
    except ServiceDiscoveryRuntimeSearchError:
        return Response(
            build_public_error(
                code="service_discovery_search_unavailable",
                message="Service-discovery search is temporarily unavailable.",
            ),
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    return Response(
        build_public_service_discovery_response(
            internal_response,
            canonical_request=canonical_request,
        ),
        status=status.HTTP_200_OK,
    )



def _invalid_search_v2(request_id, error):
    return Response(
        build_service_discovery_failure_v2(
            request_id=request_id, code="invalid_service_discovery_request",
            message="Invalid service discovery request.", errors=[error],
        ),
        status=400,
        headers={"Cache-Control": "no-store"},
    )


def _search_v2(payload):
    request_id = valid_request_id(payload)
    restricted = gear_quality_restricted()
    if restricted:
        error = search_quality_error(payload)
        if error is not None:
            return _invalid_search_v2(request_id, error)
    try:
        data = validate_search_v2(payload)
    except PublicationValidationError as exc:
        return _invalid_search_v2(request_id, exc.as_field_error())
    canonical = normalize_service_discovery_search_request(data, contract_version=V2)
    try:
        result = search_service_discovery_with_runtime_backends(canonical)
    except (ServiceDiscoveryRuntimeSearchError, DatabaseError):
        return Response(
            build_service_discovery_failure_v2(
                request_id=request_id, code="service_discovery_search_unavailable",
                message="Service discovery is temporarily unavailable.",
            ),
            status=503,
            headers={"Cache-Control": "no-store"},
        )
    if restricted:
        for offering in result["results"]:
            restrict_offering(offering)
    return Response(result, headers={"Cache-Control": "no-store"})
