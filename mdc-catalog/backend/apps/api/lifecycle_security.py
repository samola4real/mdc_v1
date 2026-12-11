"""Trusted service boundary and HTTP concurrency helpers for provider lifecycle APIs."""

from __future__ import annotations

from dataclasses import dataclass
from hmac import compare_digest
import re

from django.conf import settings
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import status
from rest_framework.response import Response

from apps.api.public_contract import build_public_error
from apps.providers.pilot_scope import PilotProviderScope


ACTOR_HEADER = "X-MDC-Actor-Id"
AUTHORIZATION_HEADER = "Authorization"
PILOT_CONCURRENCY_HEADER = "X-MDC-If-Match"
MAX_ACTOR_LENGTH = 255
MAX_IF_MATCH_LENGTH = 160
PILOT_ACTOR = "mdc_g42r4_operational_test"
_PILOT_PROVIDER_PATTERN = re.compile(r"mdc_g42r4_[a-f0-9]{24}")


@dataclass(frozen=True)
class LifecycleSecurityContext:
    actor_id: str | None
    pilot_scope: PilotProviderScope | None = None


def _error(code: str, message: str, http_status: int, *, authenticate: bool = False):
    response = Response(
        build_public_error(code=code, message=message),
        status=http_status,
    )
    if authenticate:
        response["WWW-Authenticate"] = "Bearer"
    return response


def _validated_actor_id(request) -> tuple[str | None, Response | None]:
    raw = request.headers.get(ACTOR_HEADER, "")
    actor_id = raw.strip()
    if not actor_id:
        return None, None
    if len(actor_id) > MAX_ACTOR_LENGTH or any(
        ord(character) < 32 or ord(character) == 127 for character in actor_id
    ):
        return None, _error(
            "invalid_actor_attribution",
            "The lifecycle actor identifier is invalid.",
            status.HTTP_400_BAD_REQUEST,
        )
    return actor_id, None


def authenticate_lifecycle_request(request, *, write: bool = False):
    """Return a trusted context or a safe response.

    This intentionally implements only a small replaceable pilot service-token
    boundary. A future Marketplace OAuth/JWT/API-gateway identity can replace
    this helper without changing provider persistence or publication semantics.
    """
    pilot_provider_ids = frozenset(settings.MDC_TOKEN_FREE_PILOT_PROVIDER_IDS)
    if settings.MDC_TOKEN_FREE_PILOT_PROVIDER_ID:
        pilot_provider_ids |= {settings.MDC_TOKEN_FREE_PILOT_PROVIDER_ID}
    pilot_expiry = settings.MDC_TOKEN_FREE_PILOT_EXPIRES_AT
    owner_closeout = settings.MDC_TOKEN_FREE_PILOT_UNTIL_OWNER_CLOSEOUT
    dynamic_registration = settings.MDC_TOKEN_FREE_PILOT_DYNAMIC_REGISTRATION
    if pilot_provider_ids or pilot_expiry or owner_closeout or dynamic_registration:
        return _pilot_context(pilot_provider_ids, pilot_expiry, owner_closeout, dynamic_registration)

    actor_id, actor_error = _validated_actor_id(request)
    if actor_error is not None:
        return None, actor_error

    auth_required = bool(
        getattr(settings, "MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED", False)
    )
    if auth_required:
        configured_token = (
            getattr(settings, "MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN", "") or ""
        ).strip()
        if not configured_token:
            return None, _error(
                "trusted_lifecycle_auth_unavailable",
                "Trusted provider lifecycle authentication is unavailable.",
                status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        authorization = request.headers.get(AUTHORIZATION_HEADER, "")
        scheme, separator, supplied_token = authorization.partition(" ")
        valid = (
            bool(separator)
            and scheme.lower() == "bearer"
            and bool(supplied_token)
            and compare_digest(supplied_token, configured_token)
        )
        if not valid:
            return None, _error(
                "trusted_lifecycle_auth_required",
                "Trusted provider lifecycle authentication is required.",
                status.HTTP_401_UNAUTHORIZED,
                authenticate=True,
            )

    if write and getattr(settings, "MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED", False):
        if not actor_id:
            return None, _error(
                "actor_attribution_required",
                "A lifecycle actor identifier is required for this write.",
                status.HTTP_400_BAD_REQUEST,
            )

    return LifecycleSecurityContext(actor_id=actor_id), None


def _pilot_context(provider_ids, expiry, owner_closeout, dynamic_registration):
    """Bound token-free access to configured or dynamically registered test records."""
    try:
        deadline = parse_datetime(expiry) if expiry else None
    except ValueError:
        deadline = None
    active = (
        not expiry if owner_closeout
        else deadline is not None and timezone.is_aware(deadline) and timezone.now() < deadline
    )
    if (
        settings.MDC_API_V2_ENABLED
        and settings.MDC_API_V2_RESTRICT_GEAR_QUALITY
        and settings.MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED
        and settings.MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED
        and settings.MDC_PROVIDER_CONCURRENCY_REQUIRED
        and (provider_ids or dynamic_registration)
        and all(_PILOT_PROVIDER_PATTERN.fullmatch(provider_id) for provider_id in provider_ids)
        and active
    ):
        return LifecycleSecurityContext(
            actor_id=PILOT_ACTOR,
            pilot_scope=PilotProviderScope(provider_ids, dynamic_registration),
        ), None
    return None, _error(
        "mdc_pilot_unavailable", "The operational test window is unavailable.",
        status.HTTP_403_FORBIDDEN,
    )


def _validate_if_match_value(value: str):
    value = value.strip()
    invalid = (
        len(value) > MAX_IF_MATCH_LENGTH
        or value.startswith("W/")
        or "," in value
        or value == "*"
        or not (value.startswith('"') and value.endswith('"'))
    )
    if invalid:
        return None, _error(
            "invalid_concurrency_precondition",
            "If-Match must contain one valid strong lifecycle ETag.",
            status.HTTP_400_BAD_REQUEST,
        )
    return value, None


def get_if_match_or_error(request, *, required: bool = False):
    """Resolve the optimistic-concurrency token.

    ``If-Match`` remains the canonical HTTP header. DELETE callers pass
    ``required=True`` so destructive writes always require the current revision,
    independently of the environment's PATCH concurrency setting. The temporary
    Vercel pilot also accepts ``X-MDC-If-Match`` because an intermediary can
    apply standard conditional-request semantics after the Django function has
    already committed a PATCH, producing a false 412 at the client boundary.
    The custom header is intentionally transport-only compatibility; the ETag
    value and persistence semantics are unchanged.
    """
    standard = request.headers.get("If-Match")
    pilot = request.headers.get(PILOT_CONCURRENCY_HEADER)

    standard = standard.strip() if standard and standard.strip() else None
    pilot = pilot.strip() if pilot and pilot.strip() else None

    if standard and pilot and standard != pilot:
        return None, _error(
            "invalid_concurrency_precondition",
            "Conflicting lifecycle concurrency preconditions were supplied.",
            status.HTTP_400_BAD_REQUEST,
        )

    value = standard or pilot
    if value is None:
        if required or getattr(settings, "MDC_PROVIDER_CONCURRENCY_REQUIRED", False):
            return None, _error(
                "concurrency_precondition_required",
                "If-Match is required for this lifecycle write.",
                428,
            )
        return None, None

    return _validate_if_match_value(value)


def attach_etag(response: Response, etag: str | None) -> Response:
    if etag:
        response["ETag"] = etag
    return response
