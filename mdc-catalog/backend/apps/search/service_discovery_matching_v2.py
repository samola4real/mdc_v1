"""Strict v2 criteria over the same faithful declarations returned to clients."""

from apps.api.publication_lifecycle_v2 import (
    _declaration_read,
    offering_read,
)
from apps.providers.service_discovery_publication import search_business_fields


def project_candidate(provider, offering, part_type):
    """Reuse the management projection, restricted to the requested type."""
    if (
        provider.get("status", "active") != "active"
        or not offering.get("is_active", True)
        or offering.get("support_status") != "confirmed"
    ):
        return None
    full = offering_read(
        {
            **offering,
            "offering_name": offering["name"],
            "is_active": True,
            "family_capabilities": offering.get("family_capabilities", {}),
            "part_type_capabilities": offering.get("part_type_capabilities", {}),
            "generic_capabilities": offering.get("generic_capabilities", {}),
            "custom_offering_fields": offering.get("custom_offering_fields", {}),
            "custom_capability_fields": {},
        },
        requested_type=part_type,
    )
    if not full["supported_part_types"]:
        return None
    projection = {
        "provider_id": provider["provider_id"],
        "provider_name": provider["display_name"],
        "certifications": [
            item
            for record in provider.get("certifications", [])
            if (item := _declaration_read("certifications", record)) is not None
        ],
    }
    if provider.get("country"):
        projection["country"] = provider["country"]
    for key in (
        "offering_id",
        "offering_name",
        "service_category",
        "part_family",
        "family_capabilities",
        "part_type_capabilities",
        "generic_capabilities",
    ):
        if key in full:
            projection[key] = full[key]
    business = search_business_fields(full.get("custom_offering_fields", {}))
    if business:
        projection["custom_offering_fields"] = business
    # Hidden or unconfirmed lists cannot be represented as capability evidence.
    generic = projection.get("generic_capabilities", {})
    for key in ("materials", "processes", "certifications"):
        if key in generic and not generic[key]:
            del generic[key]
    # No grade evidence exists for either an omitted or an empty optional list.
    # RDF cannot distinguish those two declarations after reconstruction.
    for material in generic.get("materials", []):
        if not material.get("available_grades"):
            material.pop("available_grades", None)
    if not generic:
        projection.pop("generic_capabilities", None)
    return projection


def range_status(requested, provided):
    """Inclusive containment, with an explicit distinction between missing and false."""
    lower, upper = provided.get("min"), provided.get("max")
    exact = requested.get("exact")
    minimum = requested.get("min", exact)
    maximum = requested.get("max", exact)
    if minimum is not None and maximum is not None:
        if (lower is not None and minimum < lower) or (
            upper is not None and upper < maximum
        ):
            return "unmatched"
        return "matched" if lower is not None and upper is not None else "unknown"
    if minimum is not None:
        if upper is not None:
            return "matched" if minimum <= upper else "unmatched"
        return "matched" if lower is not None and minimum <= lower else "unknown"
    if lower is not None:
        return "matched" if lower <= maximum else "unmatched"
    return "matched" if upper is not None and upper <= maximum else "unknown"


def precision_status(maximum, provided):
    if "min" in provided:
        return "matched" if provided["min"] <= maximum else "unmatched"
    return "matched" if "max" in provided and provided["max"] <= maximum else "unknown"


def criterion_status(field, requested, provided, *, material_supports=None):
    if not provided:
        return "unknown"
    if field == "materials":
        match = any(
            material_supports(item["material"], code)
            for item in provided
            for code in requested
        )
        return "matched" if match else "unmatched"
    if field in {"processes", "certifications"}:
        key = "process" if field == "processes" else "code"
        codes = {item[key] for item in provided}
        return "matched" if codes.issuperset(requested) else "unmatched"
    if field == "gear_quality":
        if provided["standard"] != requested["standard"]:
            return "unknown"
        return (
            "matched"
            if provided["best_class"] <= requested["max_class"]
            else "unmatched"
        )
    if field in {"tolerance_mm", "surface_finish_ra_um"}:
        return precision_status(requested["max"], provided)
    if field == "delivery":
        if "max" not in provided:
            return "unknown"
        return "matched" if provided["max"] <= requested["max_weeks"] else "unmatched"
    if field in {"weight_kg", "batch_size"}:
        return range_status({"exact": requested}, provided)
    return range_status(requested, provided)


def evaluate_requirements(requirements, candidate, part_type, *, material_supports):
    family = candidate.get("family_capabilities", {})
    scoped = candidate.get("part_type_capabilities", {}).get(part_type, {})
    generic = candidate.get("generic_capabilities", {})
    certificates = candidate.get("certifications", []) + generic.get(
        "certifications", []
    )
    for group, values, category in (
        ("part_family_specifications", family, "part_family_specification"),
        ("part_type_specifications", scoped, "part_type_specification"),
        ("generic_requirements", generic, "generic_requirement"),
    ):
        for field, requested in requirements.get(group, {}).items():
            if field == "bounding_box_mm":
                box = values.get(field, {})
                for component, bounds in requested.items():
                    provided = box.get(component)
                    yield f"{field}.{component}", category, bounds, provided, criterion_status(
                        component, bounds, provided
                    )
                continue
            if field == "certifications":
                provided = certificates
            elif field == "delivery":
                provided = generic.get("lead_time_weeks")
            else:
                provided = values.get(field)
            yield field, category, requested, provided, criterion_status(
                field,
                requested,
                provided,
                material_supports=material_supports,
            )
