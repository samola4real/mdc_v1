"""Version 2 form profiles projected from the existing classifications and vocabulary."""

from copy import deepcopy

from apps.ontology.service_discovery_registry import (
    FIELD_DEFINITIONS,
    GEAR_FAMILY_COMMON_FIELDS,
    PART_TYPE_PROFILES,
    SERVICE_CATEGORIES,
    SERVICE_DISCOVERY_PART_FAMILIES,
    SHAFT_FAMILY_COMMON_FIELDS,
)
from apps.ontology.vocabularies import CERTIFICATIONS, MATERIAL_GRADES, MATERIALS, PROCESSES


PROCESS_DELIVERY_MODES = [
    {"value": "in_house", "label": "In-house"},
    {"value": "subcontracted", "label": "Subcontracted"},
    {"value": "unspecified", "label": "Not specified"},
]
GEAR_QUALITY_STANDARDS = [{"value": code, "label": code} for code in ("DIN", "ISO")]

_FAMILY_FIELDS = {
    "gear": GEAR_FAMILY_COMMON_FIELDS,
    "shaft": SHAFT_FAMILY_COMMON_FIELDS,
    "metal_part": [],
}
_PROVIDER_GENERIC = [
    "materials", "processes", "batch_size", "lead_time_weeks",
    "certifications", "surface_finish_ra_um", "weight_kg",
]
_CONSUMER_GENERIC = ["delivery" if key == "lead_time_weeks" else key for key in _PROVIDER_GENERIC]
_BOX_COMPONENTS = ["length_mm", "width_mm", "height_mm"]
_COUNT_FIELDS = {"number_of_teeth", "number_of_steps", "number_of_starts", "number_of_holes"}
_UNIT_OVERRIDES = {
    "diametral_pitch": "teeth/inch",
    "spline_module": "mm",
    "worm_module": "mm",
}
_PROVIDER_SHAPES = {
    "materials": ("material_objects", ["material", "available_grades"]),
    "processes": ("process_objects", ["process", "delivery_mode"]),
    "certifications": ("certification_objects", ["code"]),
}
_CONSUMER_SHAPES = {
    "materials": "acceptable_codes",
    "processes": "required_codes",
    "certifications": "required_codes",
}


def _part_fields(part_type, profile):
    specific = profile["part_type_specific_fields"]
    if part_type == "plain_shaft":
        return []
    if profile["part_family"] != "metal_part":
        return list(specific)
    fields = [*profile["family_common_fields"], *specific]
    if part_type == "bracket":
        fields.append("number_of_holes")
    if part_type == "bushing":
        fields.remove("tolerance_mm")
    if "tolerance_mm" not in fields:
        fields.append("tolerance_mm")
    return fields


def _input(shape, keys):
    return {"input_shape": shape, "allowed_keys": keys, "required": False}


def _field(key):
    source = FIELD_DEFINITIONS[key]
    unit = "count" if key in _COUNT_FIELDS else _UNIT_OVERRIDES.get(key, source.get("unit"))
    result = {
        "label": source["label"],
        "unit": unit,
        "data_type": "integer" if key in _COUNT_FIELDS else "number",
        "provider": _input("range", ["min", "max"]),
        "consumer": _input("upper_limit", ["max"]) if key == "tolerance_mm"
        else _input("range_or_exact", ["min", "max", "exact"]),
    }
    if key == "gear_quality":
        result.update(
            unit="class", data_type="object",
            provider=_input("standard_and_class", ["standard", "best_class"]),
            consumer=_input("standard_and_class", ["standard", "max_class"]),
        )
    elif key == "bounding_box_mm":
        result.update(
            unit="mm", data_type="object", components=_BOX_COMPONENTS,
            provider=_input("composite_dimensions", _BOX_COMPONENTS),
            consumer=_input("composite_dimensions", _BOX_COMPONENTS),
        )
    elif key == "number_of_holes":
        result["minimum_value"] = 0
    else:
        result["minimum_value_exclusive"] = 0
    return result


def _generic_field(key):
    if key in _PROVIDER_SHAPES:
        return {
            "label": FIELD_DEFINITIONS[key]["label"], "unit": "", "data_type": "array",
            "provider": _input(*_PROVIDER_SHAPES[key]),
            "consumer": _input(_CONSUMER_SHAPES[key], []),
        }
    numeric = {
        "surface_finish_ra_um": ("Surface finish ra um", "µm", "number", _input("upper_limit", ["max"])),
        "weight_kg": ("Weight kg", "kg/component", "number", _input("scalar", [])),
        "lead_time_weeks": ("Lead time weeks", "weeks", "number", None),
        "batch_size": ("Batch size", "pieces", "integer", _input("scalar", [])),
    }
    label, unit, data_type, consumer = numeric[key]
    result = {"label": label, "unit": unit, "data_type": data_type, "provider": _input("range", ["min", "max"])}
    if consumer:
        result["consumer"] = consumer
    return result


def build_catalog_filters_v2():
    part_profiles = {
        key: {"part_family": profile["part_family"], "fields": _part_fields(key, profile)}
        for key, profile in PART_TYPE_PROFILES.items()
    }
    technical_fields = dict.fromkeys([
        *[key for fields in _FAMILY_FIELDS.values() for key in fields],
        *[key for profile in part_profiles.values() for key in profile["fields"]],
        *_BOX_COMPONENTS,
    ])
    definitions = {key: _field(key) for key in technical_fields}
    definitions.update({key: _generic_field(key) for key in _PROVIDER_GENERIC})
    definitions["delivery"] = {
        "label": "Delivery", "unit": "weeks", "data_type": "object",
        "consumer": _input("upper_limit", ["max_weeks"]),
    }
    return deepcopy({
        "contract_version": "2.0",
        "registry_version": "2.0",
        "service_categories": SERVICE_CATEGORIES,
        "part_families": [
            {
                "value": family["value"], "service_category": family["service_category"],
                "label": "Metal parts" if family["value"] == "metal_part" else family["label"],
            }
            for family in SERVICE_DISCOVERY_PART_FAMILIES
        ],
        "part_types": [
            {key: profile[key] for key in ("value", "label", "part_family")}
            for profile in PART_TYPE_PROFILES.values()
        ],
        "materials": MATERIALS,
        "processes": PROCESSES,
        "certifications": CERTIFICATIONS,
        "process_delivery_modes": PROCESS_DELIVERY_MODES,
        "gear_quality_standards": GEAR_QUALITY_STANDARDS,
        "material_grade_suggestions": MATERIAL_GRADES,
        "family_profiles": {family: {"fields": fields} for family, fields in _FAMILY_FIELDS.items()},
        "part_type_profiles": part_profiles,
        "field_definitions": definitions,
        "generic_profiles": {"provider": _PROVIDER_GENERIC, "consumer": _CONSUMER_GENERIC},
    })
