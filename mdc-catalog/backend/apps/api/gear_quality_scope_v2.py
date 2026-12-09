"""Temporary exposure policy for gear quality in the public v2 contract."""

from collections.abc import Mapping
from hashlib import sha256

from django.conf import settings

_GEAR_QUALITY = "gear_quality"
_REGISTRY_VERSION = "2.0-gear-quality-restricted"
_UNAVAILABLE = "Gear quality is unavailable in this deployment."


def gear_quality_restricted():
    return settings.MDC_API_V2_RESTRICT_GEAR_QUALITY


def restrict_filters(data):
    data["registry_version"] = _REGISTRY_VERSION
    data["gear_quality_standards"] = []
    data["field_definitions"].pop(_GEAR_QUALITY, None)
    for profiles in (data["family_profiles"], data["part_type_profiles"]):
        for profile in profiles.values():
            profile["fields"] = [
                field for field in profile["fields"] if field != _GEAR_QUALITY
            ]


def _quality_error(payload, scope, path):
    if isinstance(payload, Mapping):
        fields = payload.get(scope)
        if isinstance(fields, Mapping) and _GEAR_QUALITY in fields:
            return {"field": f"{path}.{scope}.{_GEAR_QUALITY}", "message": _UNAVAILABLE}
    return None


def search_quality_error(payload):
    if not isinstance(payload, Mapping):
        return None
    return _quality_error(
        payload.get("requirements"), "part_family_specifications", "requirements"
    )


def offering_quality_error(payload, path=""):
    """Detect attempted use or removal of quality in any technical scope."""
    if not isinstance(payload, Mapping):
        return None
    prefix = f"{path}." if path else ""
    for scope in ("family_capabilities", "generic_capabilities"):
        fields = payload.get(scope)
        if isinstance(fields, Mapping):
            for key in (_GEAR_QUALITY, "quality"):
                if key in fields:
                    return {"field": f"{prefix}{scope}.{key}", "message": _UNAVAILABLE}
    parts = payload.get("part_type_capabilities")
    if isinstance(parts, Mapping):
        for part_type, fields in parts.items():
            if isinstance(fields, Mapping):
                for key in (_GEAR_QUALITY, "quality"):
                    if key in fields:
                        return {
                            "field": f"{prefix}part_type_capabilities.{part_type}.{key}",
                            "message": _UNAVAILABLE,
                        }
    return None


def publication_quality_error(payload):
    if not isinstance(payload, Mapping):
        return None
    offerings = payload.get("offerings")
    if isinstance(offerings, list):
        for index, offering in enumerate(offerings):
            error = offering_quality_error(offering, f"offerings[{index}]")
            if error is not None:
                return error
    return None


def restrict_offering(data):
    family = data.get("family_capabilities")
    if family is not None and _GEAR_QUALITY in family:
        fields = {key: value for key, value in family.items() if key != _GEAR_QUALITY}
        if fields:
            data["family_capabilities"] = fields
        else:
            del data["family_capabilities"]


def restricted_etag(etag):
    if etag is None:
        return None
    digest = sha256(f"{_REGISTRY_VERSION}:{etag}".encode("utf-8")).hexdigest()
    return f'"{digest}"'
