"""Validate simplified v2 declarations and normalize them without I/O."""

from copy import deepcopy
from math import isfinite

from apps.api.service_discovery_publication_serializers import (
    PROVIDER_ID_PATTERN,
    SENSITIVE_PAYLOAD_KEYS,
)
from apps.ontology.service_discovery_registry_v2 import build_catalog_filters_v2
from apps.ontology.vocabularies import get_vocabulary_values
from apps.providers.service_discovery_publication import (
    OfferingIdentityConflict,
    OfferingIdentityError,
    resolve_offering_ids,
    validate_offering_id,
)
from apps.providers.validators import FORBIDDEN_ROUTE_KEYS


_PROFILE = build_catalog_filters_v2()
_FIELDS = _PROFILE["field_definitions"]
_CATEGORIES = {
    item["value"]: item["part_family"] for item in _PROFILE["service_categories"]
}
_OPTIONS = {
    key: get_vocabulary_values(_PROFILE[key])
    for key in ("materials", "processes", "certifications", "process_delivery_modes", "gear_quality_standards")
}
_DECLARATION = {"source_type": "provider_confirmed", "confidence": "declared"}
_PRIVATE_KEYS = FORBIDDEN_ROUTE_KEYS | SENSITIVE_PAYLOAD_KEYS | {
    "authorization", "client_secret", "bearer_token", "access_key",
    "operational_routes", "operational_steps", "operational_sequence",
    "route", "sequence", "cycle_time_seconds", "setup_time_minutes",
    "publication_metadata", "publication_id", "publication_status", "sync_status",
    "support_status", "source_type", "confidence", "source_note", "comparison_rule",
    "normalized_order", "raw", "qualifier", "approximate", "is_active", "status",
}
_PROVIDER_FIELDS = {
    "provider_id", "provider_name", "country", "certifications", "custom_provider_fields", "offerings",
}
_OFFERING_FIELDS = {
    "offering_id", "offering_name", "service_category", "part_family", "supported_part_types",
    "family_capabilities", "part_type_capabilities", "generic_capabilities",
    "custom_offering_fields", "custom_capability_fields",
}
_CUSTOM_OFFERING_FIELDS = {"production_mode", "industries_served", "other_service_information"}


class PublicationValidationError(ValueError):
    def __init__(self, field, message):
        super().__init__(message)
        self.field = field

    def as_field_error(self):
        return {"field": self.field, "message": str(self)}


def _fail(path, message):
    raise PublicationValidationError(path or "$", message)


def _child(path, key):
    return f"{path}.{key}" if path else key


def _safe_json(value, path="", *, allow_null=False):
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str) or "\0" in key:
                _fail(path, "Object keys must be strings without NUL characters.")
            field = _child(path, key)
            if key.casefold().replace("-", "_") in _PRIVATE_KEYS:
                _fail(field, "This field is prohibited in provider publication.")
            _safe_json(item, field, allow_null=allow_null)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _safe_json(item, f"{path}[{index}]", allow_null=allow_null)
    elif isinstance(value, str):
        if "\0" in value:
            _fail(path, "Strings must not contain NUL characters.")
    elif isinstance(value, float):
        if not isfinite(value):
            _fail(path, "Must be a finite JSON number.")
    elif type(value) not in (int, bool) and not (allow_null and value is None):
        _fail(path, "Must be a non-null JSON value.")


def _object(value, path, *, allowed=None, required=()):
    if not isinstance(value, dict):
        _fail(path, "Must be an object.")
    for key in value:
        if allowed is not None and key not in allowed:
            _fail(_child(path, key), "This field is not allowed in this scope.")
    for key in required:
        if key not in value:
            _fail(_child(path, key), "This field is required.")
    return value


def _array(value, path, *, nonempty=False):
    if not isinstance(value, list) or (nonempty and not value):
        _fail(path, "Must be a nonempty array." if nonempty else "Must be an array.")
    return enumerate(value)


def _text(value, path, max_length=None):
    if not isinstance(value, str) or not value.strip():
        _fail(path, "Must be a nonempty string.")
    if max_length is not None and len(value) > max_length:
        _fail(path, f"Must contain at most {max_length} characters.")


def _texts(value, path, *, unique=False):
    seen = set()
    for index, item in _array(value, path):
        field = f"{path}[{index}]"
        _text(item, field)
        if unique and item in seen:
            _fail(field, "Duplicate entry.")
        seen.add(item)


def _choice(value, choices, path):
    if not isinstance(value, str) or value not in choices:
        _fail(path, "Must be an approved value for this field.")


def _number(value, path, *, integer=False, allow_zero=False):
    if type(value) not in (int, float) or (type(value) is float and not isfinite(value)):
        _fail(path, "Must be a finite JSON number.")
    if integer and type(value) is float and not value.is_integer():
        _fail(path, "Must be an integer.")
    if value < 0 or (value == 0 and not allow_zero):
        _fail(path, "Must be nonnegative." if allow_zero else "Must be positive.")
    return int(value) if integer else value


def _capability(key, value, path):
    field = _FIELDS[key]
    allowed = field["provider"]["allowed_keys"]
    _object(value, path, allowed=allowed)
    if not value:
        _fail(path, "At least one value is required.")
    if key == "bounding_box_mm":
        return {name: _capability(name, item, _child(path, name)) for name, item in value.items()}
    if key == "gear_quality":
        _object(value, path, required=allowed)
        _choice(value["standard"], _OPTIONS["gear_quality_standards"], _child(path, "standard"))
        return {
            "standard": value["standard"],
            "best_class": _number(value["best_class"], _child(path, "best_class"), integer=True),
            "comparison_rule": "lower_or_equal_is_better",
            **_DECLARATION,
        }
    bounds = {
        name: _number(
            item, _child(path, name), integer=field["data_type"] == "integer",
            allow_zero="minimum_value" in field,
        )
        for name, item in value.items()
    }
    if "min" in bounds and "max" in bounds and bounds["min"] > bounds["max"]:
        _fail(_child(path, "min"), "Minimum must be less than or equal to maximum.")
    return {**bounds, "unit": field["unit"], **_DECLARATION}


def _capabilities(value, path, allowed):
    _object(value, path, allowed=allowed)
    return {key: _capability(key, item, _child(path, key)) for key, item in value.items()}


def _declaration_list(key, value, path):
    identity = {"materials": "material", "processes": "process", "certifications": "code"}[key]
    allowed = _FIELDS[key]["provider"]["allowed_keys"]
    records = []
    seen = set()
    for index, item in _array(value, path):
        field = f"{path}[{index}]"
        _object(item, field, allowed=allowed, required=(identity,))
        _choice(item[identity], _OPTIONS[key], _child(field, identity))
        code = item[identity]
        if code in seen:
            _fail(_child(field, identity), "Duplicate declaration code.")
        seen.add(code)
        if "available_grades" in item:
            _texts(item["available_grades"], _child(field, "available_grades"), unique=True)
        record = {**deepcopy(item), **_DECLARATION}
        if key == "processes":
            mode = item.get("delivery_mode", "unspecified")
            _choice(mode, _OPTIONS["process_delivery_modes"], _child(field, "delivery_mode"))
            record["delivery_mode"] = mode
        records.append(record)
    return records


def _generic_capabilities(value, path):
    _object(value, path, allowed=_PROFILE["generic_profiles"]["provider"])
    result = {}
    for key, item in value.items():
        field = _child(path, key)
        if _FIELDS[key]["data_type"] == "array":
            result[key] = _declaration_list(key, item, field)
        else:
            result[key] = _capability(key, item, field)
    return result


def _custom_provider(value, path):
    for key, item in _object(value, path).items():
        if key == "description":
            _text(item, _child(path, key))
        elif key == "additional_certifications":
            _texts(item, _child(path, key))


def _custom_offering(value, path):
    for key, item in _object(value, path, allowed=_CUSTOM_OFFERING_FIELDS).items():
        field = _child(path, key)
        if key == "industries_served":
            _texts(item, field)
        else:
            _text(item, field)


def _custom_capability(value, path):
    for key, item in _object(value, path).items():
        field = _child(path, key)
        if key in {"notes", "tolerance", "surface_finish"}:
            _text(item, field)
        elif key == "additional_processes":
            _texts(item, field)
        elif key == "additional_materials":
            for index, material in _array(item, field):
                location = f"{field}[{index}]"
                _object(material, location, allowed={"name", "available_grades"}, required=("name",))
                _text(material["name"], _child(location, "name"))
                if "available_grades" in material:
                    _texts(material["available_grades"], _child(location, "available_grades"))
        else:
            _object(item, field, allowed={"value", "unit", "notes"}, required=("value",))
            if type(item["value"]) not in (str, bool, int, float):
                _fail(_child(field, "value"), "Must be a string, number or boolean.")
            for optional in ("unit", "notes"):
                if optional in item:
                    _text(item[optional], _child(field, optional))


def _normalize_offering(value, provider_id, path):
    required = ("offering_name", "service_category", "part_family", "supported_part_types")
    _object(value, path, allowed=_OFFERING_FIELDS, required=required)
    _text(value["offering_name"], _child(path, "offering_name"), 255)
    category = value["service_category"]
    _choice(category, _CATEGORIES, _child(path, "service_category"))
    family = _CATEGORIES[category]
    _choice(value["part_family"], (family,), _child(path, "part_family"))
    profiles = _PROFILE["part_type_profiles"]
    types = {key for key, profile in profiles.items() if profile["part_family"] == family}
    selected = {}
    for index, item in _array(value["supported_part_types"], _child(path, "supported_part_types"), nonempty=True):
        field = f"{path}.supported_part_types[{index}]"
        _object(item, field, allowed={"part_type"}, required=("part_type",))
        key = item["part_type"]
        _choice(key, types, _child(field, "part_type"))
        if key in selected:
            _fail(_child(field, "part_type"), "Duplicate part type.")
        selected[key] = {**item, "support_status": "confirmed", **_DECLARATION}

    result = {
        "provider_id": provider_id, "name": value["offering_name"],
        "service_category": category, "part_family": family,
        "support_status": "confirmed", "is_active": True,
        "supported_part_types": list(selected.values()),
        "publication_metadata": dict(_DECLARATION),
    }
    if "offering_id" in value:
        try:
            validate_offering_id(value["offering_id"], provider_id=provider_id)
        except OfferingIdentityError as exc:
            _fail(_child(path, "offering_id"), str(exc))
    if "family_capabilities" in value:
        result["family_capabilities"] = _capabilities(
            value["family_capabilities"], _child(path, "family_capabilities"),
            _PROFILE["family_profiles"][family]["fields"],
        )
    if "part_type_capabilities" in value:
        scope = _child(path, "part_type_capabilities")
        section = _object(value["part_type_capabilities"], scope, allowed=selected)
        result["part_type_capabilities"] = {
            key: _capabilities(item, _child(scope, key), profiles[key]["fields"])
            for key, item in section.items()
        }
    if "generic_capabilities" in value:
        result["generic_capabilities"] = _generic_capabilities(
            value["generic_capabilities"], _child(path, "generic_capabilities"),
        )
    for key, validator in (
        ("custom_offering_fields", _custom_offering), ("custom_capability_fields", _custom_capability),
    ):
        if key in value:
            validator(value[key], _child(path, key))
            result[key] = deepcopy(value[key])
    return result


def normalize_publication_v2(payload):
    """Return canonical data for the caller, without reserving any identity.

    The caller has already selected the contract and removed the version selector.
    The input is preserved for subsequent registration, which owns persistence
    and must recheck identity availability in its write transaction.
    """
    _safe_json(payload)
    _object(
        payload, "", allowed=_PROVIDER_FIELDS,
        required=("provider_id", "provider_name", "country", "offerings"),
    )
    provider_id = payload["provider_id"]
    _text(provider_id, "provider_id", 255)
    if not PROVIDER_ID_PATTERN.fullmatch(provider_id):
        _fail("provider_id", "Must be lower snake_case.")
    _text(payload["provider_name"], "provider_name", 255)
    _text(payload["country"], "country", 100)
    provider = {
        "provider_id": provider_id, "display_name": payload["provider_name"],
        "country": payload["country"], "status": "active",
        "publication_metadata": dict(_DECLARATION),
    }
    if "certifications" in payload:
        provider["certifications"] = _declaration_list("certifications", payload["certifications"], "certifications")
    if "custom_provider_fields" in payload:
        _custom_provider(payload["custom_provider_fields"], "custom_provider_fields")
        provider["custom_provider_fields"] = deepcopy(payload["custom_provider_fields"])
    offerings = []
    explicit_ids = set()
    for index, item in _array(payload["offerings"], "offerings", nonempty=True):
        location = f"offerings[{index}]"
        offerings.append(_normalize_offering(item, provider_id, location))
        if "offering_id" in item:
            if item["offering_id"] in explicit_ids:
                _fail(f"{location}.offering_id", "Duplicate offering identifier in this request.")
            explicit_ids.add(item["offering_id"])
    try:
        offering_ids = resolve_offering_ids(provider_id, payload["offerings"])
    except (OfferingIdentityConflict, OfferingIdentityError) as exc:
        _fail("offerings", str(exc))
    for offering, offering_id in zip(offerings, offering_ids, strict=True):
        offering["offering_id"] = offering_id
    return {"provider": provider, "offerings": offerings}
