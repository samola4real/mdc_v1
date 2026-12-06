"""Validate strict v2 search using the approved, shared capability registry."""

from collections.abc import Mapping

from apps.api import publication_v2 as declarations

_PROFILE = declarations._PROFILE
_FIELDS = declarations._FIELDS
_SELECTION_KEYS = ("service_category", "part_family", "part_type")
_REQUIRED = ("request_id", "consumer_id", *_SELECTION_KEYS)
_GROUPS = (
    "part_family_specifications",
    "part_type_specifications",
    "generic_requirements",
)


def valid_request_id(data):
    value = data.get("request_id") if isinstance(data, Mapping) else None
    return (
        value
        if isinstance(value, str) and value.strip() and "\0" not in value
        else None
    )


def _number(value, field, path):
    definition = _FIELDS[field]
    try:
        return declarations._number(
            value,
            path,
            integer=definition["data_type"] == "integer",
            allow_zero="minimum_value" in definition,
        )
    except declarations.PublicationValidationError as exc:
        if exc.args[0] == "Must be positive.":
            declarations._fail(
                path, f"{definition['label']} must be a positive number."
            )
        raise


def _requirement(field, value, path):
    definition = _FIELDS[field]["consumer"]
    shape = definition["input_shape"]
    keys = definition["allowed_keys"]
    if shape in {"acceptable_codes", "required_codes"}:
        codes = {}
        for index, code in declarations._array(value, path):
            declarations._choice(code, declarations._OPTIONS[field], f"{path}[{index}]")
            codes[code] = None
        return list(codes)
    if shape == "scalar":
        return _number(value, field, path)
    declarations._object(value, path, allowed=keys)
    if not value:
        declarations._fail(path, "At least one value is required.")
    if shape == "composite_dimensions":
        return {
            key: _requirement(key, item, f"{path}.{key}") for key, item in value.items()
        }
    if shape == "standard_and_class":
        declarations._object(value, path, required=keys)
        declarations._choice(
            value["standard"],
            declarations._OPTIONS["gear_quality_standards"],
            f"{path}.standard",
        )
        return {
            "standard": value["standard"],
            "max_class": declarations._number(
                value["max_class"], f"{path}.max_class", integer=True
            ),
        }
    if field == "delivery":
        return {
            "max_weeks": _number(
                value["max_weeks"], "lead_time_weeks", f"{path}.max_weeks"
            )
        }
    if "exact" in value and len(value) != 1:
        declarations._fail(f"{path}.exact", "Exact cannot be combined with a bound.")
    result = {key: _number(item, field, f"{path}.{key}") for key, item in value.items()}
    if "min" in result and "max" in result and result["min"] > result["max"]:
        declarations._fail(
            f"{path}.min", "Minimum must be less than or equal to maximum."
        )
    return result


def validate_search_v2(payload):
    declarations._safe_json(payload)
    declarations._object(
        payload, "", allowed=(*_REQUIRED, "requirements"), required=_REQUIRED
    )
    for key in ("request_id", "consumer_id"):
        declarations._text(payload[key], key)
    category, family, part_type = (payload[key] for key in _SELECTION_KEYS)
    declarations._choice(category, declarations._CATEGORIES, "service_category")
    declarations._choice(family, (declarations._CATEGORIES[category],), "part_family")
    profiles = _PROFILE["part_type_profiles"]
    declarations._choice(
        part_type,
        [key for key, profile in profiles.items() if profile["part_family"] == family],
        "part_type",
    )
    fields = {
        "part_family_specifications": _PROFILE["family_profiles"][family]["fields"],
        "part_type_specifications": profiles[part_type]["fields"],
        "generic_requirements": _PROFILE["generic_profiles"]["consumer"],
    }
    groups = payload.get("requirements", {})
    declarations._object(
        groups, "requirements", allowed=[key for key in _GROUPS if fields[key]]
    )
    requirements = {}
    for group, value in groups.items():
        path = f"requirements.{group}"
        declarations._object(value, path, allowed=fields[group])
        requirements[group] = {
            key: checked
            for key, item in value.items()
            if (checked := _requirement(key, item, f"{path}.{key}")) != []
        }
    return {
        **{key: payload[key] for key in _REQUIRED},
        "requirements": requirements,
        "match_policy": {},
    }
