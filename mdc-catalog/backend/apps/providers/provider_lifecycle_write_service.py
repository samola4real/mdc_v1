"""Transactional provider lifecycle writes with publication and outbox evidence."""

from copy import deepcopy

from django.db import DatabaseError, IntegrityError, transaction
from django.db.models import Max
from django.utils import timezone

from apps.api.gear_quality_scope_v2 import gear_quality_restricted
from apps.api.publication_lifecycle_v2 import offering_patch_data, provider_patch_data, _declaration_read
from apps.api.service_discovery_publication_serializers import (
    validate_lifecycle_offering,
)
from apps.providers.lifecycle_revision import build_entity_etag
from apps.providers.pilot_scope import PilotProviderOutsideScope
from apps.providers.models import (
    CatalogueSyncEvent,
    Offering,
    Provider,
    ProviderCertification,
    ProviderPublication,
)
from apps.providers.restricted_lifecycle_policy import (
    RestrictedEvidenceConflict,
    has_quality_evidence,
    offering_has_quality,
    preserve_offering_scope,
)
from apps.providers.service_discovery_publication import (
    OfferingIdentityError,
    generate_offering_id,
    generate_named_offering_id,
    normalize_service_discovery_publication,
    validate_offering_id,
)


class LifecycleConflict(Exception):
    def __init__(self, code):
        self.code = code


class LifecycleNotFound(Exception):
    def __init__(self, entity):
        self.entity = entity


class LifecyclePreconditionFailed(Exception):
    def __init__(self, entity):
        self.entity = entity


class LifecycleWriteError(Exception):
    """Safe boundary for unexpected persistence failures."""


class LifecycleInvalidOfferingIdentity(Exception):
    """A creation request cannot produce an owned, stable offering identity."""


OFFERING_JSON_FIELDS = (
    "supported_part_types",
    "family_capabilities",
    "part_type_capabilities",
    "generic_capabilities",
    "custom_offering_fields",
    "custom_capability_fields",
)

OFFERING_MUTABLE_FIELDS = (
    "offering_name",
    "support_status",
    *OFFERING_JSON_FIELDS,
    "is_active",
)


def _certification_payload(row):
    payload = {
        "code": row.code,
        "source_type": row.source_type,
        "confidence": row.confidence,
    }
    if row.source_note_present or row.source_note is not None:
        payload["source_note"] = row.source_note
    return payload


def _offering_snapshot(row, provider_id):
    return {
        "offering_id": row.offering_id,
        "provider_id": provider_id,
        "service_category": row.service_category,
        "name": row.offering_name,
        "part_family": row.part_family,
        "support_status": row.support_status,
        "supported_part_types": deepcopy(row.supported_part_types),
        "family_capabilities": deepcopy(row.family_capabilities),
        "part_type_capabilities": deepcopy(row.part_type_capabilities),
        "generic_capabilities": deepcopy(row.generic_capabilities),
        "custom_offering_fields": deepcopy(row.custom_offering_fields),
        "custom_capability_fields": deepcopy(row.custom_capability_fields),
        "is_active": row.is_active,
    }


def _provider_snapshot(provider):
    certifications = provider.certifications.order_by("sequence_index", "code")
    offerings = provider.offerings.order_by("sequence_index", "offering_id")
    return {
        "provider": {
            "provider_id": provider.provider_id,
            "display_name": provider.provider_name,
            "country": provider.country,
            "status": provider.status,
            "certifications": [_certification_payload(row) for row in certifications],
            "custom_provider_fields": deepcopy(provider.custom_provider_fields),
        },
        "offerings": [
            _offering_snapshot(row, provider.provider_id) for row in offerings
        ],
        "publication_metadata": deepcopy(provider.publication_metadata),
    }


def _create_publication(
    provider,
    operation,
    submitted_payload,
    *,
    actor_id=None,
    contract_version="1.0",
):
    now = timezone.now()
    return ProviderPublication.objects.create(
        provider=provider,
        provider_id_snapshot=provider.provider_id,
        operation=operation,
        status=ProviderPublication.Status.SYNC_PENDING,
        contract_version=contract_version,
        submitted_payload=deepcopy(submitted_payload),
        normalized_payload=_provider_snapshot(provider),
        submitted_by_external_id=actor_id,
        validated_at=now,
        persisted_at=now,
    )


def _create_sync_event(
    publication,
    entity_type,
    entity_id,
    *,
    operation=CatalogueSyncEvent.Operation.UPSERT,
):
    return CatalogueSyncEvent.objects.create(
        publication=publication,
        entity_type=entity_type,
        entity_id=entity_id,
        operation=operation,
        status=CatalogueSyncEvent.Status.PENDING,
    )


def _create_deletion_publication(
    provider,
    *,
    entity_type,
    entity_id,
    actor_id=None,
    offering_ids=None,
    contract_version="1.0",
):
    """Persist a durable, deliberately minimal tombstone before row deletion."""
    now = timezone.now()
    tombstone = {
        "entity_type": entity_type,
        "entity_id": entity_id,
        "provider_id": provider.provider_id,
    }
    if offering_ids is not None:
        tombstone["offering_ids"] = list(offering_ids)
    return ProviderPublication.objects.create(
        provider=provider,
        provider_id_snapshot=provider.provider_id,
        operation=ProviderPublication.Operation.DELETE,
        status=ProviderPublication.Status.SYNC_PENDING,
        contract_version=contract_version,
        submitted_payload={},
        normalized_payload={"tombstone": tombstone},
        submitted_by_external_id=actor_id,
        validated_at=now,
        persisted_at=now,
    )


def _redact_provider_history(provider, *, protect_quality=False):
    """Remove full deleted-provider data while retaining lifecycle evidence."""
    publications = list(
        ProviderPublication.objects.select_for_update().filter(provider=provider)
    )
    for publication in publications:
        if protect_quality and has_quality_evidence((
            publication.submitted_payload, publication.normalized_payload, publication.validation_errors,
        )):
            raise RestrictedEvidenceConflict
        publication.submitted_payload = {}
        publication.normalized_payload = {}
        publication.validation_errors = {}
        publication.submitted_by_external_id = None
    if publications:
        ProviderPublication.objects.bulk_update(
            publications,
            [
                "submitted_payload",
                "normalized_payload",
                "validation_errors",
                "submitted_by_external_id",
            ],
        )


def _redact_offering_history(provider, offering_id, *, protect_quality=False):
    """Remove a target offering from retained aggregate snapshots."""
    publications = list(
        ProviderPublication.objects.select_for_update().filter(provider=provider)
    )
    changed = []
    for publication in publications:
        normalized = deepcopy(publication.normalized_payload)
        offerings = normalized.get("offerings")
        if not isinstance(offerings, list):
            continue
        filtered = [
            item
            for item in offerings
            if not isinstance(item, dict) or item.get("offering_id") != offering_id
        ]
        if len(filtered) == len(offerings):
            continue
        if protect_quality and has_quality_evidence((
            publication.submitted_payload,
            publication.validation_errors,
            [item for item in offerings
             if isinstance(item, dict) and item.get("offering_id") == offering_id],
        )):
            raise RestrictedEvidenceConflict
        normalized["offerings"] = filtered
        publication.submitted_payload = {}
        publication.normalized_payload = normalized
        publication.validation_errors = {}
        changed.append(publication)
    if changed:
        ProviderPublication.objects.bulk_update(
            changed,
            ["submitted_payload", "normalized_payload", "validation_errors"],
        )


def _create_certifications(provider, certifications):
    ProviderCertification.objects.bulk_create([
        ProviderCertification(
            provider=provider,
            code=item["code"],
            source_type=item.get("source_type", "provider_confirmed"),
            confidence=item.get("confidence", "declared"),
            source_note=item.get("source_note"),
            source_note_present="source_note" in item,
            sequence_index=index,
        )
        for index, item in enumerate(certifications)
    ])


def _replace_provider_certifications(provider, declarations):
    existing = {row.code: row for row in provider.certifications.all()}
    for index, declaration in enumerate(declarations):
        code = declaration["code"]
        old = existing.pop(code, None)
        if old is None:
            ProviderCertification.objects.create(provider=provider, sequence_index=index, **declaration)
        elif _declaration_read("certifications", _certification_payload(old)) is None:
            old.source_type = declaration["source_type"]
            old.confidence = declaration["confidence"]
            old.source_note = None
            old.source_note_present = False
            old.sequence_index = index
            old.save(update_fields=["source_type", "confidence", "source_note", "source_note_present", "sequence_index"])
        elif old.sequence_index != index:
            old.sequence_index = index
            old.save(update_fields=["sequence_index"])
    remove = [
        row.pk for row in existing.values()
        if _declaration_read("certifications", _certification_payload(row)) is not None
    ]
    if remove:
        provider.certifications.filter(pk__in=remove).delete()


def _lock_offering_parent_first(offering_id, pilot_scope=None):
    """Match provider deletion's lock order before checking the offering ETag."""
    try:
        owner_id = Offering.objects.values_list("provider_id", flat=True).get(offering_id=offering_id)
        provider = Provider.objects.select_for_update().get(pk=owner_id)
        if pilot_scope is not None and not pilot_scope.includes(provider):
            raise LifecycleNotFound("offering")
        offering = Offering.objects.select_for_update().get(
            provider_id=owner_id, offering_id=offering_id,
        )
    except (Offering.DoesNotExist, Provider.DoesNotExist) as exc:
        raise LifecycleNotFound("offering") from exc
    return provider, offering


def _create_offering(provider, item, sequence_index, *, offering_id=None):
    return Offering.objects.create(
        provider=provider,
        offering_id=offering_id or generate_offering_id(
            provider.provider_id, item["service_category"]
        ),
        offering_name=item["offering_name"],
        service_category=item["service_category"],
        part_family=item["part_family"],
        support_status=item["support_status"],
        sequence_index=sequence_index,
        is_active=item.get("is_active", True),
        **{field: deepcopy(item.get(field, [] if field == "supported_part_types" else {}))
           for field in OFFERING_JSON_FIELDS},
    )


def _resolve_new_offering_id(provider_id, offering_data):
    explicit_id = offering_data.get("offering_id")
    if explicit_id is not None:
        try:
            offering_id = validate_offering_id(
                explicit_id, provider_id=provider_id
            )
        except OfferingIdentityError as exc:
            raise LifecycleInvalidOfferingIdentity from exc
        if Offering.objects.filter(offering_id=offering_id).exists():
            raise LifecycleConflict("offering_already_exists")
        return offering_id

    legacy_id = generate_offering_id(
        provider_id, offering_data["service_category"]
    )
    if not Offering.objects.filter(offering_id=legacy_id).exists():
        return legacy_id

    try:
        named_id = generate_named_offering_id(
            provider_id,
            offering_data["service_category"],
            offering_data["offering_name"],
        )
    except OfferingIdentityError as exc:
        raise LifecycleInvalidOfferingIdentity from exc
    if Offering.objects.filter(offering_id=named_id).exists():
        raise LifecycleConflict("offering_already_exists")
    return named_id


def _entity_etag(entity_type, row, contract_version):
    external_id = row.provider_id if entity_type == "provider" else row.offering_id
    return build_entity_etag(entity_type, external_id, row.updated_at, contract_version=contract_version)


def _assert_expected_etag(entity_type, row, expected_etag, contract_version):
    if expected_etag is None:
        return
    if not compare_etags(_entity_etag(entity_type, row, contract_version), expected_etag):
        raise LifecyclePreconditionFailed(entity_type)


def compare_etags(current_etag, expected_etag):
    # ETags are opaque SHA-256 values generated server-side. Exact comparison is
    # intentional; weak/list/wildcard preconditions are not accepted in M7.6.
    return current_etag == expected_etag


def _touch_provider(provider):
    provider.updated_at = timezone.now()
    provider.save(update_fields=["updated_at"])


def _result(publication, provider, offering_ids, *, offering_id=None, etag=None):
    result = {
        "contract_version": publication.contract_version,
        "status": "accepted",
        "operation": publication.operation,
        "provider_id": provider.provider_id,
        "publication_id": str(publication.id),
        "publication_status": publication.status,
        "sync_status": "pending",
        "offering_ids": offering_ids,
    }
    if offering_id is not None:
        result["offering_id"] = offering_id
    if etag is not None:
        result["_etag"] = etag
    return result


def _deletion_result(
    publication,
    entity_type,
    entity_id,
    provider_id,
    offering_ids=None,
):
    result = {
        "contract_version": publication.contract_version,
        "status": "accepted",
        "operation": ProviderPublication.Operation.DELETE,
        "target": {
            "entity_type": entity_type,
            "entity_id": entity_id,
        },
        "provider_id": provider_id,
        "publication_id": str(publication.id),
        "publication_status": publication.status,
        "sync_status": "pending",
    }
    if offering_ids is not None:
        result["offering_ids"] = list(offering_ids)
    return result


def register_provider(
    validated_data, submitted_payload, *, actor_id=None, contract_version="1.0", dynamic_pilot_record=False,
):
    provider_id = validated_data["provider_id"]
    if Provider.objects.filter(provider_id=provider_id).exists():
        raise LifecycleConflict("provider_already_exists")
    offerings = (
        normalize_service_discovery_publication(validated_data)["offerings"]
        if contract_version == "1.0" else validated_data["offerings"]
    )
    offering_ids = [offering["offering_id"] for offering in offerings]
    if Offering.objects.filter(offering_id__in=offering_ids).exists():
        raise LifecycleConflict("offering_already_exists")
    try:
        with transaction.atomic():
            provider = Provider.objects.create(
                provider_id=provider_id,
                is_dynamic_pilot_record=dynamic_pilot_record,
                provider_name=validated_data["provider_name"],
                country=validated_data["country"],
                status=Provider.Status.ACTIVE,
                publication_metadata=deepcopy(validated_data.get("publication_metadata", {})),
                custom_provider_fields=deepcopy(validated_data.get("custom_provider_fields", {})),
            )
            _create_certifications(provider, validated_data.get("certifications", []))
            offerings = [
                _create_offering(
                    provider,
                    item,
                    index,
                    offering_id=offering_ids[index],
                )
                for index, item in enumerate(validated_data["offerings"])
            ]
            # Provider revision represents the aggregate exposed by provider GET.
            _touch_provider(provider)
            publication = _create_publication(
                provider,
                ProviderPublication.Operation.CREATE,
                submitted_payload,
                actor_id=actor_id,
                contract_version=contract_version,
            )
            _create_sync_event(publication, CatalogueSyncEvent.EntityType.PROVIDER, provider_id)
            for offering in offerings:
                _create_sync_event(
                    publication, CatalogueSyncEvent.EntityType.OFFERING, offering.offering_id
                )
        return _result(
            publication,
            provider,
            [offering.offering_id for offering in offerings],
            etag=_entity_etag("provider", provider, contract_version),
        )
    except IntegrityError as exc:
        try:
            if Provider.objects.filter(provider_id=provider_id).exists():
                raise LifecycleConflict("provider_already_exists") from exc
            if Offering.objects.filter(offering_id__in=offering_ids).exists():
                raise LifecycleConflict("offering_already_exists") from exc
        except DatabaseError:
            pass
        raise LifecycleWriteError from exc
    except DatabaseError as exc:
        raise LifecycleWriteError from exc


def update_provider(
    provider_id,
    changes,
    submitted_payload,
    *,
    actor_id=None,
    expected_etag=None,
    contract_version="1.0",
    pilot_scope=None,
):
    try:
        with transaction.atomic():
            try:
                provider = Provider.objects.select_for_update().get(provider_id=provider_id)
            except Provider.DoesNotExist as exc:
                raise LifecycleNotFound("provider") from exc

            if pilot_scope is not None and not pilot_scope.includes(provider):
                raise PilotProviderOutsideScope
            _assert_expected_etag("provider", provider, expected_etag, contract_version)
            if contract_version == "2.0":
                changes = provider_patch_data(changes, provider)
                if (
                    gear_quality_restricted()
                    and changes.get("status") == Provider.Status.ACTIVE
                    and provider.status != Provider.Status.ACTIVE
                    and any(offering_has_quality(offering) for offering in provider.offerings.select_for_update())
                ):
                    raise RestrictedEvidenceConflict

            update_fields = []
            for field in (
                "provider_name", "country", "status", "publication_metadata",
                "custom_provider_fields",
            ):
                if field in changes:
                    setattr(provider, field, deepcopy(changes[field]))
                    update_fields.append(field)
            if "certifications" in changes:
                if contract_version == "2.0":
                    _replace_provider_certifications(provider, changes["certifications"])
                else:
                    provider.certifications.all().delete()
                    _create_certifications(provider, changes["certifications"])

            provider.updated_at = timezone.now()
            provider.save(update_fields=[*update_fields, "updated_at"])

            publication = _create_publication(
                provider,
                ProviderPublication.Operation.UPDATE,
                submitted_payload,
                actor_id=actor_id,
                contract_version=contract_version,
            )
            _create_sync_event(
                publication, CatalogueSyncEvent.EntityType.PROVIDER, provider.provider_id
            )
            offering_ids = list(
                provider.offerings.order_by("sequence_index", "offering_id")
                .values_list("offering_id", flat=True)
            )
        return _result(
            publication,
            provider,
            offering_ids,
            etag=_entity_etag("provider", provider, contract_version),
        )
    except DatabaseError as exc:
        raise LifecycleWriteError from exc


def add_provider_offering(
    provider_id,
    offering_data,
    submitted_payload,
    *,
    actor_id=None,
    contract_version="1.0",
    pilot_scope=None,
):
    offering_id = offering_data.get("offering_id")
    try:
        with transaction.atomic():
            try:
                provider = Provider.objects.select_for_update().get(provider_id=provider_id)
            except Provider.DoesNotExist as exc:
                raise LifecycleNotFound("provider") from exc
            if pilot_scope is not None and not pilot_scope.includes(provider):
                raise PilotProviderOutsideScope
            offering_id = _resolve_new_offering_id(provider_id, offering_data)
            maximum = provider.offerings.aggregate(value=Max("sequence_index"))["value"]
            offering = _create_offering(
                provider,
                offering_data,
                0 if maximum is None else maximum + 1,
                offering_id=offering_id,
            )
            _touch_provider(provider)
            publication = _create_publication(
                provider,
                ProviderPublication.Operation.UPDATE,
                submitted_payload,
                actor_id=actor_id,
                contract_version=contract_version,
            )
            _create_sync_event(
                publication, CatalogueSyncEvent.EntityType.OFFERING, offering.offering_id
            )
        return _result(
            publication,
            provider,
            [offering.offering_id],
            offering_id=offering.offering_id,
            etag=_entity_etag("offering", offering, contract_version),
        )
    except (LifecycleConflict, LifecycleInvalidOfferingIdentity):
        raise
    except IntegrityError as exc:
        try:
            if Offering.objects.filter(offering_id=offering_id).exists():
                raise LifecycleConflict("offering_already_exists") from exc
        except DatabaseError:
            pass
        raise LifecycleWriteError from exc
    except DatabaseError as exc:
        raise LifecycleWriteError from exc


def update_offering(
    offering_id,
    changes,
    submitted_payload,
    *,
    actor_id=None,
    expected_etag=None,
    contract_version="1.0",
    pilot_scope=None,
):
    try:
        with transaction.atomic():
            provider, offering = _lock_offering_parent_first(offering_id, pilot_scope)
            _assert_expected_etag("offering", offering, expected_etag, contract_version)

            if contract_version == "2.0":
                changes = offering_patch_data(changes, offering)
                if gear_quality_restricted():
                    preserve_offering_scope(offering, changes)
            else:
                complete = {
                    "service_category": offering.service_category,
                    "offering_name": changes.get("offering_name", offering.offering_name),
                    "part_family": offering.part_family,
                    "support_status": changes.get("support_status", offering.support_status),
                    **{
                        field: deepcopy(changes.get(field, getattr(offering, field)))
                        for field in OFFERING_JSON_FIELDS
                    },
                }
                validate_lifecycle_offering(complete)
            update_fields = []
            for field in OFFERING_MUTABLE_FIELDS:
                if field in changes:
                    setattr(offering, field, deepcopy(changes[field]))
                    update_fields.append(field)
            offering.updated_at = timezone.now()
            offering.save(update_fields=[*update_fields, "updated_at"])
            _touch_provider(provider)
            publication = _create_publication(
                provider,
                ProviderPublication.Operation.UPDATE,
                submitted_payload,
                actor_id=actor_id,
                contract_version=contract_version,
            )
            _create_sync_event(
                publication, CatalogueSyncEvent.EntityType.OFFERING, offering.offering_id
            )
        return _result(
            publication,
            provider,
            [offering.offering_id],
            offering_id=offering.offering_id,
            etag=_entity_etag("offering", offering, contract_version),
        )
    except DatabaseError as exc:
        raise LifecycleWriteError from exc


def delete_provider(
    provider_id, *, actor_id=None, expected_etag=None, contract_version="1.0", pilot_scope=None,
):
    """Delete a provider aggregate after durable tombstones are committed."""
    try:
        with transaction.atomic():
            try:
                provider = Provider.objects.select_for_update().get(
                    provider_id=provider_id
                )
            except Provider.DoesNotExist as exc:
                raise LifecycleNotFound("provider") from exc

            if pilot_scope is not None and not pilot_scope.includes(provider):
                raise PilotProviderOutsideScope
            _assert_expected_etag("provider", provider, expected_etag, contract_version)
            offering_ids = list(
                provider.offerings.select_for_update()
                .order_by("sequence_index", "offering_id")
                .values_list("offering_id", flat=True)
            )
            list(
                provider.certifications.select_for_update().values_list(
                    "pk", flat=True
                )
            )
            protect_quality = contract_version == "2.0" and gear_quality_restricted()
            if protect_quality and any(offering_has_quality(child) for child in provider.offerings.all()):
                raise RestrictedEvidenceConflict
            _redact_provider_history(provider, protect_quality=protect_quality)
            publication = _create_deletion_publication(
                provider,
                entity_type=CatalogueSyncEvent.EntityType.PROVIDER,
                entity_id=provider_id,
                actor_id=actor_id,
                contract_version=contract_version,
                offering_ids=offering_ids,
            )
            _create_sync_event(
                publication,
                CatalogueSyncEvent.EntityType.PROVIDER,
                provider_id,
                operation=CatalogueSyncEvent.Operation.DELETE,
            )
            for offering_id in offering_ids:
                _create_sync_event(
                    publication,
                    CatalogueSyncEvent.EntityType.OFFERING,
                    offering_id,
                    operation=CatalogueSyncEvent.Operation.DELETE,
                )
            result = _deletion_result(
                publication,
                CatalogueSyncEvent.EntityType.PROVIDER,
                provider_id,
                provider_id,
                offering_ids,
            )
            provider.delete()
        return result
    except DatabaseError as exc:
        raise LifecycleWriteError from exc


def delete_offering(
    offering_id, *, actor_id=None, expected_etag=None, contract_version="1.0", pilot_scope=None,
):
    """Delete one offering and advance its parent aggregate revision."""
    try:
        with transaction.atomic():
            provider, offering = _lock_offering_parent_first(offering_id, pilot_scope)
            _assert_expected_etag("offering", offering, expected_etag, contract_version)
            provider_id = provider.provider_id

            protect_quality = contract_version == "2.0" and gear_quality_restricted()
            if protect_quality and offering_has_quality(offering):
                raise RestrictedEvidenceConflict
            _redact_offering_history(provider, offering_id, protect_quality=protect_quality)
            publication = _create_deletion_publication(
                provider,
                entity_type=CatalogueSyncEvent.EntityType.OFFERING,
                entity_id=offering_id,
                actor_id=actor_id,
                contract_version=contract_version,
            )
            _create_sync_event(
                publication,
                CatalogueSyncEvent.EntityType.OFFERING,
                offering_id,
                operation=CatalogueSyncEvent.Operation.DELETE,
            )
            result = _deletion_result(
                publication,
                CatalogueSyncEvent.EntityType.OFFERING,
                offering_id,
                provider_id,
            )
            offering.delete()
            _touch_provider(provider)
        return result
    except DatabaseError as exc:
        raise LifecycleWriteError from exc
