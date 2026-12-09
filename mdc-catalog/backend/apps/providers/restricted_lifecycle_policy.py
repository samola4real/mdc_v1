"""Protect retained gear-quality evidence at the transactional write boundary."""

from collections.abc import Mapping

_QUALITY_FIELDS = {"gear_quality", "quality"}


class RestrictedEvidenceConflict(Exception):
    """The operation would remove or reinterpret retained evidence."""


def has_quality_evidence(value):
    if isinstance(value, Mapping):
        return any(
            (key in _QUALITY_FIELDS and item not in (None, {}, [], ""))
            or has_quality_evidence(item)
            for key, item in value.items()
        )
    if isinstance(value, (list, tuple)):
        return any(has_quality_evidence(item) for item in value)
    return False


def offering_has_quality(offering):
    return has_quality_evidence((
        offering.family_capabilities,
        offering.part_type_capabilities,
        offering.generic_capabilities,
    ))


def preserve_offering_scope(offering, changes):
    if not offering_has_quality(offering):
        return
    if changes.get("is_active") is True and not offering.is_active:
        raise RestrictedEvidenceConflict
    for field in ("family_capabilities", "part_type_capabilities"):
        if field in changes and changes[field] != getattr(offering, field):
            raise RestrictedEvidenceConflict

    # Compare identity and scope rather than the incidental order of the declaration list.
    if "supported_part_types" in changes:
        updated = sorted(changes["supported_part_types"], key=lambda row: row["part_type"])
        current = sorted(offering.supported_part_types, key=lambda row: row["part_type"])
        if updated != current:
            raise RestrictedEvidenceConflict

    if "generic_capabilities" in changes:
        current = offering.generic_capabilities
        updated = changes["generic_capabilities"]
        for field in ("quality", "gear_quality", "materials", "processes"):
            if current.get(field) != updated.get(field):
                raise RestrictedEvidenceConflict
