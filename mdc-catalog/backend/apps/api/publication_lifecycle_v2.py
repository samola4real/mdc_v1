"""Task 20B adapters for canonical writes and evidence-aware management reads."""

from copy import deepcopy

from apps.api import publication_v2 as declarations
from apps.ontology.service_discovery_registry import PART_TYPE_PROFILES
from apps.providers.models import Offering, Provider

_ERROR = declarations.PublicationValidationError
_PROFILE = declarations._PROFILE
_FIELDS = declarations._FIELDS
_PROVIDER_FIELDS = {
    "provider_name",
    "country",
    "custom_provider_fields",
    "certifications",
    "status",
}
_OFFERING_FIELDS = (
    declarations._OFFERING_FIELDS - {"offering_id", "service_category", "part_family"}
) | {"is_active"}
_GENERIC_SECTIONS = _PROFILE["generic_profiles"]["provider"]
_COLLECTIONS = {"materials", "processes", "certifications"}
_CONFIRMATION = ("provider_confirmed", "public_web", "curated")
_CONFIDENCE = ("declared", "publicly_confirmed", "curated")
_UNIT_ALIASES = {"kg/component": "kg", "µm": "um", "pieces": "pcs", "deg": "degree"}


def _writer_offering(record):
    data = dict(record)
    data["offering_name"] = data.pop("name")
    return data


def registration_data(payload):
    normalized = declarations.normalize_publication_v2(payload)
    provider = dict(normalized["provider"])
    provider["provider_name"] = provider.pop("display_name")
    return {
        **provider,
        "offerings": [_writer_offering(row) for row in normalized["offerings"]],
    }


def offering_create_data(payload, provider_id):
    declarations._safe_json(payload)
    data = _writer_offering(declarations._normalize_offering(payload, provider_id, ""))
    if "offering_id" in payload:
        data["offering_id"] = payload["offering_id"]
    return data


def _patch(payload, allowed, controls=()):
    declarations._object(payload, "", allowed=allowed)
    if not payload:
        declarations._fail("", "At least one mutable field is required.")
    declarations._safe_json(
        {key: value for key, value in payload.items() if key not in controls},
        allow_null=True,
    )


def _merge_custom(current, supplied, path, validator):
    declarations._object(supplied, path)
    declared = {key: value for key, value in supplied.items() if value is not None}
    if validator is declarations._custom_offering:
        declarations._object(
            supplied, path, allowed=declarations._CUSTOM_OFFERING_FIELDS
        )
    declarations._safe_json(declared, path)
    validator(declared, path)
    revised = deepcopy(current)
    for key, value in supplied.items():
        if value is None:
            revised.pop(key, None)
        else:
            revised[key] = deepcopy(value)
    return revised


def provider_patch_data(payload, provider):
    _patch(payload, _PROVIDER_FIELDS, ("status",))
    result = {}
    for key, size in (("provider_name", 255), ("country", 100)):
        if key in payload:
            declarations._text(payload[key], key, size)
            result[key] = payload[key]
    if "status" in payload:
        declarations._choice(payload["status"], Provider.Status.values, "status")
        result["status"] = payload["status"]
    if "custom_provider_fields" in payload:
        result["custom_provider_fields"] = _merge_custom(
            provider.custom_provider_fields,
            payload["custom_provider_fields"],
            "custom_provider_fields",
            declarations._custom_provider,
        )
    if "certifications" in payload:
        field = "certifications"
        result[field] = declarations._declaration_list(field, payload[field], field)
    return result


def _confirmed(row):
    return (
        isinstance(row, dict)
        and row.get("support_status") == "confirmed"
        and row.get("source_type") != "not_confirmed"
        and row.get("confidence") not in ("unknown", "inferred")
    )


def _merge_range(field, value, existing, path):
    checked = declarations._capability(field, value, path)
    # An unchanged public value keeps its original source, raw text and qualifiers.
    if _capability_read(field, existing) == value:
        return deepcopy(existing)
    return checked


def _merge_capabilities(current, supplied, path, fields, *, legacy_fields=()):
    declarations._object(supplied, path, allowed=fields)
    revised = deepcopy(current)
    for key, value in supplied.items():
        location = f"{path}.{key}"
        if value is None:
            revised.pop(key, None)
            if key in legacy_fields:
                revised[key] = {"v2_removed": None}
        elif key == "bounding_box_mm":
            # Composite components are individually replaced or removed.
            declarations._object(value, location, allowed=_FIELDS[key]["components"])
            if not value:
                declarations._fail(
                    location, "At least one bounding-box component is required."
                )
            components = _FIELDS[key]["components"]
            parts = _merge_capabilities(
                revised.get(key, {}), value, location, components,
                legacy_fields=components if key in legacy_fields else (),
            )
            if any(part in parts for part in components):
                revised[key] = parts
            else:
                revised.pop(key, None)
                if key in legacy_fields:
                    revised[key] = {"v2_removed": None}
        else:
            revised[key] = _merge_range(key, value, revised.get(key), location)
    return revised


def _replace_declarations(key, current, supplied, path):
    identity = {
        "materials": "material",
        "processes": "process",
        "certifications": "code",
    }[key]
    declared = declarations._declaration_list(key, supplied, path)
    visible = {
        record[identity]: record
        for record in current
        if _declaration_read(key, record) is not None
    }
    selected = {row[identity] for row in declared}
    result = []
    for record in declared:
        old = visible.get(record[identity])
        if _declaration_read(key, old) == _declaration_read(key, record):
            result.append(deepcopy(old))
        else:
            result.append(record)
    result += [
        deepcopy(old)
        for old in current
        if _declaration_read(key, old) is None and old.get(identity) not in selected
    ]
    return result


def _merge_generic(current, supplied):
    path = "generic_capabilities"
    declarations._object(supplied, path, allowed=_GENERIC_SECTIONS)
    changes = {key: value for key, value in supplied.items() if key not in _COLLECTIONS}
    merged = _merge_capabilities(current, changes, path, _GENERIC_SECTIONS)
    for key in _COLLECTIONS & supplied.keys():
        merged[key] = _replace_declarations(
            key, current.get(key, []), supplied[key], f"{path}.{key}"
        )
    return merged


def _selected_types(value, offering):
    field = "supported_part_types"
    types = _PROFILE["part_type_profiles"]
    allowed = {
        key
        for key, profile in types.items()
        if profile["part_family"] == offering.part_family
    }
    old_visible = {
        row["part_type"]: row
        for row in offering.supported_part_types
        if _confirmed(row)
    }
    confirmed = {}
    for index, row in declarations._array(value, field, nonempty=True):
        location = f"{field}[{index}]"
        declarations._object(
            row, location, allowed={"part_type"}, required=("part_type",)
        )
        key = row["part_type"]
        declarations._choice(key, allowed, f"{location}.part_type")
        if key in confirmed:
            declarations._fail(f"{location}.part_type", "Duplicate part type.")
        confirmed[key] = old_visible.get(key) or {
            "part_type": key,
            "support_status": Offering.SupportStatus.CONFIRMED,
            **declarations._DECLARATION,
        }
    identities = set(confirmed)
    rows = list(confirmed.values()) + [
        old
        for old in offering.supported_part_types
        if not _confirmed(old) and old.get("part_type") not in identities
    ]
    return deepcopy(rows), identities, old_visible.keys() - identities


def offering_patch_data(payload, offering):
    _patch(payload, _OFFERING_FIELDS, ("is_active",))
    revised = {}
    if "offering_name" in payload:
        declarations._text(payload["offering_name"], "offering_name", 255)
        revised["offering_name"] = payload["offering_name"]
    if "is_active" in payload:
        if type(payload["is_active"]) is not bool:
            declarations._fail("is_active", "Must be a boolean.")
        revised["is_active"] = payload["is_active"]
    selected = {
        row["part_type"] for row in offering.supported_part_types if _confirmed(row)
    }
    removed = set()
    if "supported_part_types" in payload:
        revised["supported_part_types"], selected, removed = _selected_types(
            payload["supported_part_types"], offering
        )
    if "family_capabilities" in payload:
        revised["family_capabilities"] = _merge_capabilities(
            offering.family_capabilities,
            payload["family_capabilities"],
            "family_capabilities",
            _PROFILE["family_profiles"][offering.part_family]["fields"],
            legacy_fields=offering.generic_capabilities.keys() & {"tolerance_mm"},
        )
    if "part_type_capabilities" in payload or removed:
        path = "part_type_capabilities"
        supplied = declarations._object(payload.get(path, {}), path, allowed=selected)
        scopes = deepcopy(offering.part_type_capabilities)
        for part_type in removed:
            scopes.pop(part_type, None)
            fields = (
                _metal_legacy_fields(part_type, offering.family_capabilities, offering.generic_capabilities)
                if offering.part_family == "metal_part"
                else offering.generic_capabilities.keys() & {"tolerance_mm"}
            )
            if fields:
                scopes[part_type] = {field: {"v2_removed": None} for field in fields}
        for part_type, changes in supplied.items():
            scopes[part_type] = _merge_capabilities(
                scopes.get(part_type, {}),
                changes,
                f"{path}.{part_type}",
                _PROFILE["part_type_profiles"][part_type]["fields"],
                legacy_fields=_metal_legacy_fields(
                    part_type, offering.family_capabilities, offering.generic_capabilities
                ) if offering.part_family == "metal_part" else (),
            )
        revised[path] = scopes
    if "generic_capabilities" in payload:
        revised["generic_capabilities"] = _merge_generic(
            offering.generic_capabilities, payload["generic_capabilities"]
        )
    for key, validator in (
        ("custom_offering_fields", declarations._custom_offering),
        ("custom_capability_fields", declarations._custom_capability),
    ):
        if key in payload:
            revised[key] = _merge_custom(
                getattr(offering, key), payload[key], key, validator
            )
    return revised


def _known(record):
    return isinstance(record, dict) and (
        record.get("source_type") in _CONFIRMATION
        and record.get("confidence") in _CONFIDENCE
        and record.get("approximate") in (False, None)
        and not record.get("qualifier")
    )


def _capability_read(field, record):
    if not isinstance(record, dict):
        return None
    if field == "bounding_box_mm":
        if (
            record.get("approximate")
            or record.get("qualifier")
            or record.get("source_type") == "not_confirmed"
            or record.get("confidence") in ("unknown", "inferred")
            or record.get("unit") not in (None, "mm")
        ):
            return None
        return _capabilities_read(record, _FIELDS[field]["components"]) or None
    if not _known(record):
        return None
    unit = _FIELDS[field]["unit"]
    if record.get("unit") not in (None, unit, _UNIT_ALIASES.get(unit)):
        return None
    if field == "gear_quality":
        if record.get("comparison_rule") not in (None, "lower_or_equal_is_better"):
            return None
        data = {key: record[key] for key in ("standard", "best_class") if key in record}
    else:
        data = {
            key: record[key] for key in ("min", "max") if record.get(key) is not None
        }
        exact = record.get("exact")
        if exact is not None:
            if data and (
                set(data) != {"min", "max"}
                or any(value != exact for value in data.values())
            ):
                return None
            data = {"min": exact, "max": exact}
    try:
        declarations._capability(field, data, field)
    except _ERROR:
        return None
    return data


def _capabilities_read(records, fields):
    if not isinstance(records, dict):
        return {}
    comparable = {}
    for field in fields:
        value = _capability_read(field, records.get(field))
        if value is not None:
            comparable[field] = value
    return comparable


def _declaration_read(field, record):
    if not _known(record):
        return None
    keys = _FIELDS[field]["provider"]["allowed_keys"]
    data = {key: record[key] for key in keys if key in record}
    try:
        declarations._declaration_list(field, [data], field)
    except _ERROR:
        return None
    return data


def _custom_read(obj, path):
    safe = {}
    for key, value in obj.items():
        try:
            declarations._safe_json({key: value}, path)
        except _ERROR:
            continue
        safe[key] = deepcopy(value)
    return safe


# Legacy imports may contain arbitrary custom metadata. Public pilot reads use
# only the published business and manufacturing fields documented for v2.
_PUBLISHED_CUSTOM_FIELDS = {
    "custom_provider_fields": (
        {"description", "additional_certifications"}, declarations._custom_provider,
    ),
    "custom_offering_fields": (
        declarations._CUSTOM_OFFERING_FIELDS, declarations._custom_offering,
    ),
    "custom_capability_fields": (
        {"notes", "tolerance", "surface_finish", "additional_processes", "additional_materials", "hardness"},
        declarations._custom_capability,
    ),
}


def _published_custom_read(obj, path):
    fields, validate = _PUBLISHED_CUSTOM_FIELDS[path]
    result = {}
    for key, value in _custom_read(obj, path).items():
        if key in fields:
            try:
                validate({key: value}, path)
            except _ERROR:
                continue
            result[key] = value
    return result


def provider_read(record, *, published_only=False):
    result = {
        key: record[key]
        for key in ("provider_id", "provider_name", "country", "status")
    }
    result["offerings"] = [offering_summary(row) for row in record["offerings"]]
    result["certifications"] = [
        value
        for row in record["certifications"]
        if (value := _declaration_read("certifications", row)) is not None
    ]
    custom_read = _published_custom_read if published_only else _custom_read
    result["custom_provider_fields"] = custom_read(
        record["custom_provider_fields"], "custom_provider_fields"
    )
    return result


def offering_summary(record):
    return {
        key: record[key]
        for key in (
            "offering_id",
            "offering_name",
            "part_family",
            "service_category",
            "is_active",
        )
    }


def _metal_legacy_fields(part_type, family, generic):
    common = set(PART_TYPE_PROFILES[part_type]["family_common_fields"])
    return (family.keys() & common) | (generic.keys() & {"tolerance_mm"})


def _legacy_metal_values(part_type, declared, family, generic):
    for field in _metal_legacy_fields(part_type, family, generic):
        # The old Metal family scope groups geometry classes. It identifies a
        # type only when exactly one declared type can own that field.
        applicable = {
            name for name in declared
            if field in PART_TYPE_PROFILES.get(name, {}).get("family_common_fields", ())
        }
        records = []
        if field in family and applicable == {part_type}:
            records.append(family[field])
        if field == "tolerance_mm" and field in generic and declared == {part_type}:
            records.append(generic[field])
        if records:
            yield field, [_capability_read(field, item) for item in records]


def _reconcile_metal(stored, scoped, legacy_values):
    for field, historical in legacy_values:
        if field not in stored:
            if historical[0] is not None and all(value == historical[0] for value in historical):
                scoped[field] = historical[0]
            continue
        if field == "bounding_box_mm" and isinstance(stored[field], dict) and historical[0]:
            box = stored[field]
            current = scoped.get(field, {})
            can_fill = "v2_removed" not in box and (
                bool(current) or any(
                    isinstance(item, dict) and "v2_removed" in item for item in box.values()
                )
            )
            for axis, bounds in historical[0].items():
                if axis in current and current[axis] != bounds:
                    del current[axis]
                elif axis not in box and can_fill:
                    current[axis] = bounds
            if current:
                scoped[field] = current
            else:
                scoped.pop(field, None)
        elif any(value is not None and value != scoped.get(field) for value in historical):
            scoped.pop(field, None)


def offering_read(record, *, requested_type=None, published_only=False):
    result = offering_summary(record)
    profiles = _PROFILE["part_type_profiles"]
    family = record["part_family"]
    selected = list(
        dict.fromkeys(
            row["part_type"]
            for row in record["supported_part_types"]
            if _confirmed(row)
            and profiles.get(row.get("part_type"), {}).get("part_family") == family
        )
    )
    declared = set(record.get("declared_part_types", ())) | {
        row["part_type"] for row in record["supported_part_types"]
    }
    if requested_type is not None:
        selected = [key for key in selected if key == requested_type]
    result["supported_part_types"] = [{"part_type": key} for key in selected]
    stored_family = record["family_capabilities"]
    stored_types = record["part_type_capabilities"]
    # Retired type scopes still disambiguate their original historical evidence.
    declared.update(
        part_type for part_type, fields in stored_types.items()
        if any(isinstance(item, dict) and "v2_removed" in item for item in fields.values())
    )
    family_fields = _PROFILE["family_profiles"].get(family, {}).get("fields", [])
    family_values = _capabilities_read(stored_family, family_fields)
    generic = record["generic_capabilities"]
    if family in {"gear", "shaft"} and len(declared) == 1 and selected:
        tolerance = _capability_read("tolerance_mm", generic.get("tolerance_mm"))
        if tolerance is not None:
            if "tolerance_mm" not in stored_family:
                family_values["tolerance_mm"] = tolerance
            elif family_values.get("tolerance_mm") != tolerance:
                family_values.pop("tolerance_mm", None)
    scopes = {}
    for part_type in selected:
        stored = stored_types.get(part_type, {})
        fields = profiles[part_type]["fields"]
        scoped = _capabilities_read(stored, fields)
        if family == "metal_part":
            _reconcile_metal(
                stored, scoped, _legacy_metal_values(part_type, declared, stored_family, generic)
            )
        for field in family_values.keys() & stored.keys():
            if _capability_read(field, stored[field]) != family_values[field]:
                del family_values[field]
        if scoped:
            scopes[part_type] = scoped
    if family_values:
        result["family_capabilities"] = family_values
    if scopes:
        result["part_type_capabilities"] = scopes
    fields = [key for key in _GENERIC_SECTIONS if key not in _COLLECTIONS]
    public_generic = _capabilities_read(generic, fields)
    for key in _COLLECTIONS & generic.keys():
        public_generic[key] = [
            value
            for row in generic[key]
            if (value := _declaration_read(key, row)) is not None
        ]
    if public_generic:
        result["generic_capabilities"] = public_generic
    custom_read = _published_custom_read if published_only else _custom_read
    for key in ("custom_offering_fields", "custom_capability_fields"):
        custom = custom_read(record[key], key)
        if custom:
            result[key] = custom
    return result
