"""Opaque HTTP revision helpers for persisted provider lifecycle entities."""

from hashlib import sha256

from apps.api.gear_quality_scope_v2 import gear_quality_restricted, restricted_etag


def build_entity_etag(entity_type: str, external_id: str, updated_at, *, contract_version="1.0") -> str:
    """Build a strong opaque ETag without exposing internal timestamps."""
    timestamp = updated_at.isoformat() if updated_at is not None else ""
    revision = f"{entity_type}:{external_id}:{timestamp}"
    if contract_version != "1.0":
        revision = f"{contract_version}:{revision}"
    digest = sha256(revision.encode("utf-8")).hexdigest()
    etag = f'"{digest}"'
    if contract_version == "2.0" and gear_quality_restricted():
        return restricted_etag(etag)
    return etag
