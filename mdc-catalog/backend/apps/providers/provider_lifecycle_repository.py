"""Read-only provider lifecycle projections backed by Django persistence."""

from copy import deepcopy

from django.db.models import Prefetch

from apps.providers.lifecycle_revision import build_entity_etag
from apps.providers.models import Offering, Provider, ProviderCertification
from apps.providers.service_discovery_publication import omit_v2_capability_removals


def _certification_payload(certification):
    payload = {
        "code": certification.code,
        "source_type": certification.source_type,
        "confidence": certification.confidence,
    }
    if certification.source_note_present or certification.source_note is not None:
        payload["source_note"] = certification.source_note
    return payload


def _offering_summary(offering):
    return {
        "offering_id": offering.offering_id,
        "offering_name": offering.offering_name,
        "service_category": offering.service_category,
        "part_family": offering.part_family,
        "support_status": offering.support_status,
        "is_active": offering.is_active,
    }


def _offering_payload(offering, *, include_etag=False, contract_version="1.0"):
    payload = {
        **_offering_summary(offering),
        "provider_id": offering.provider.provider_id,
        "supported_part_types": deepcopy(offering.supported_part_types),
        "family_capabilities": deepcopy(offering.family_capabilities),
        "part_type_capabilities": deepcopy(offering.part_type_capabilities),
        "generic_capabilities": deepcopy(offering.generic_capabilities),
        "custom_offering_fields": deepcopy(offering.custom_offering_fields),
        "custom_capability_fields": deepcopy(offering.custom_capability_fields),
    }
    if contract_version == "1.0":
        payload["family_capabilities"], payload["part_type_capabilities"] = (
            omit_v2_capability_removals(payload["family_capabilities"], payload["part_type_capabilities"])
        )
    if include_etag:
        payload["_etag"] = build_entity_etag(
            "offering", offering.offering_id, offering.updated_at, contract_version=contract_version
        )
    return payload


def _providers_for_read(provider_id, published_only, pilot_scope):
    queryset = Provider.objects.filter(provider_id=provider_id)
    if published_only:
        return queryset.filter(status=Provider.Status.ACTIVE)
    return pilot_scope.narrow(queryset) if pilot_scope is not None else queryset


def _offerings_for_read(published_only):
    queryset = Offering.objects.order_by("sequence_index", "offering_id")
    return queryset.filter(is_active=True) if published_only else queryset


def get_provider_lifecycle(provider_id, *, contract_version="1.0", pilot_scope=None, published_only=False):
    """Return provider details in the applicable lifecycle or published catalogue scope."""
    queryset = _providers_for_read(provider_id, published_only, pilot_scope)
    provider = (
        queryset.prefetch_related(
            Prefetch(
                "certifications",
                queryset=ProviderCertification.objects.order_by("sequence_index", "code"),
                to_attr="lifecycle_certifications",
            ),
            Prefetch(
                "offerings",
                queryset=_offerings_for_read(published_only),
                to_attr="lifecycle_offerings",
            ),
        )
        .first()
    )
    if provider is None:
        return None
    return {
        "provider_id": provider.provider_id,
        "provider_name": provider.provider_name,
        "country": provider.country,
        "status": provider.status,
        "custom_provider_fields": deepcopy(provider.custom_provider_fields),
        "publication_metadata": deepcopy(provider.publication_metadata),
        "certifications": [
            _certification_payload(certification)
            for certification in provider.lifecycle_certifications
        ],
        "offerings": [
            _offering_summary(offering) for offering in provider.lifecycle_offerings
        ],
        "_etag": build_entity_etag(
            "provider", provider.provider_id, provider.updated_at, contract_version=contract_version
        ),
    }


def list_provider_lifecycle_offerings(provider_id, *, contract_version="1.0", pilot_scope=None, published_only=False):
    """Return None for an inaccessible provider and an ordered list otherwise."""
    provider = _providers_for_read(provider_id, published_only, pilot_scope).only("id").first()
    if provider is None:
        return None
    offerings = _offerings_for_read(published_only).filter(provider=provider).select_related("provider")
    return [_offering_payload(offering, contract_version=contract_version) for offering in offerings]


def get_offering_lifecycle(offering_id, *, contract_version="1.0", pilot_scope=None, published_only=False):
    queryset = _offerings_for_read(published_only).filter(offering_id=offering_id)
    if published_only:
        queryset = queryset.filter(provider__status=Provider.Status.ACTIVE)
    elif pilot_scope is not None:
        queryset = pilot_scope.narrow(queryset, through_provider=True)
    offering = queryset.select_related("provider").first()
    return (
        _offering_payload(offering, include_etag=True, contract_version=contract_version)
        if offering is not None
        else None
    )
