"""Read the persisted v2 lifecycle boundary from the PostgreSQL audit."""

import json

from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError, connection, transaction
from django.db.models import Count, Exists, OuterRef, Q

from apps.api.contract_negotiation import V2
from apps.providers.models import CatalogueSyncEvent, ProviderPublication


class Command(BaseCommand):
    help = "Check retained lifecycle audit for persisted v2 writes in a read-only PostgreSQL transaction."

    def handle(self, *args, **options):
        unknown = "Stage B rollback blocked: persisted-v2 audit could not be established."
        if connection.vendor != "postgresql":
            raise CommandError(unknown)
        try:
            if not connection.get_autocommit():
                raise CommandError(unknown)
            with transaction.atomic(using=connection.alias, durable=True):
                with connection.cursor() as cursor:
                    cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")

                audit = ProviderPublication.objects.using(connection.alias).filter(contract_version=V2)
                persisted = audit.filter(persisted_at__isnull=False).aggregate(
                    total=Count("pk"),
                    unsettled=Count(
                        "pk",
                        filter=Q(status__in=[
                            ProviderPublication.Status.SYNC_PENDING,
                            ProviderPublication.Status.SYNC_FAILED,
                        ]),
                    ),
                )
                if not persisted["total"]:
                    events = CatalogueSyncEvent.objects.using(connection.alias).filter(
                        publication_id=OuterRef("pk")
                    )
                    precommit_statuses = [
                        ProviderPublication.Status.RECEIVED,
                        ProviderPublication.Status.VALIDATED,
                        ProviderPublication.Status.VALIDATION_FAILED,
                        ProviderPublication.Status.REJECTED,
                    ]
                    if audit.exclude(status__in=precommit_statuses).exists() or audit.filter(
                        Exists(events)
                    ).exists():
                        raise CommandError(unknown)
        except DatabaseError:
            raise CommandError(unknown) from None

        blocked = persisted["total"] > 0
        self.stdout.write(json.dumps({
            "persisted_v2_publications": persisted["total"],
            "pending_or_failed_v2_publications": persisted["unsettled"],
            "stage_b_rollback": "blocked" if blocked else "compatibility_review_required",
        }))
        if blocked:
            raise CommandError("Stage B rollback blocked: persisted v2 lifecycle publications exist.")
