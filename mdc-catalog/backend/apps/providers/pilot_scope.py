"""Scope provider access during the temporary token-free integration pilot."""

from dataclasses import dataclass

from django.db.models import Q


class PilotProviderOutsideScope(Exception):
    """The provider is outside the configured pilot scope."""


@dataclass(frozen=True)
class PilotProviderScope:
    provider_ids: frozenset[str]
    dynamic_registration: bool

    def includes(self, provider):
        return provider.provider_id in self.provider_ids or (
            self.dynamic_registration and provider.is_dynamic_pilot_record
        )

    def narrow(self, providers_or_offerings, *, through_provider=False):
        prefix = "provider__" if through_provider else ""
        allowed = Q(**{f"{prefix}provider_id__in": self.provider_ids})
        if self.dynamic_registration:
            allowed |= Q(**{f"{prefix}is_dynamic_pilot_record": True})
        return providers_or_offerings.filter(allowed)
