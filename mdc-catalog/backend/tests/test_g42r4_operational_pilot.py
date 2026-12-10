"""Scoped token-free test mode checks with local persistence and a stub publication transport."""

from datetime import timedelta
from unittest.mock import patch

from django.test import TransactionTestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.api.lifecycle_security import PILOT_ACTOR
from apps.providers.models import Offering, Provider, ProviderPublication
from tests.test_g42r1_restricted_lifecycle import _register_payload


PILOT = "mdc_g42r4_" + "1" * 24
SECOND = "mdc_g42r4_" + "2" * 24
OTHER = "g42r4_retained_fixture"
V2 = {"HTTP_X_MDC_CONTRACT_VERSION": "2.0"}
TOKEN = "fixture-only-trusted-service"


@override_settings(
    MDC_API_V2_ENABLED=True,
    MDC_API_V2_RESTRICT_GEAR_QUALITY=True,
    MDC_PROVIDER_PUBLICATION_ENABLED=True,
    MDC_PROVIDER_VALIDATION_ENABLED=True,
    MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=True,
    MDC_PROVIDER_CONCURRENCY_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN=TOKEN,
    MDC_RESTRICTED_LIFECYCLE_ADMIN_ACTORS=[PILOT_ACTOR],
)
class OperationalPilotTests(TransactionTestCase):
    def setUp(self):
        super().setUp()
        self.api = APIClient()
        self.deadline = (timezone.now() + timedelta(minutes=25)).isoformat()

    def pilot(self, deadline=None):
        return override_settings(
            MDC_TOKEN_FREE_PILOT_PROVIDER_ID=PILOT,
            MDC_TOKEN_FREE_PILOT_EXPIRES_AT=self.deadline if deadline is None else deadline,
        )

    def assert_status(self, response, expected):
        self.assertEqual(response.status_code, expected, response.content)

    @staticmethod
    def settle(publication_id, *, verify_visibility):
        assert verify_visibility
        ProviderPublication.objects.filter(pk=publication_id).update(status=ProviderPublication.Status.SYNCED)
        return {"status": "succeeded"}

    def publish(self, provider_id, **headers):
        return self.api.post("/api/provider-publication", _register_payload(provider_id),
                             format="json", **V2, **headers)

    def test_missing_expired_and_malformed_settings_fail_closed(self):
        self.assert_status(self.publish(PILOT), 401)
        for expiry in ("", "invalid", "2026-03-01T10:00:00", (timezone.now() - timedelta(seconds=1)).isoformat()):
            with self.subTest(expiry=expiry), self.pilot(expiry):
                self.assert_status(self.publish(PILOT), 403)
        with override_settings(MDC_TOKEN_FREE_PILOT_PROVIDER_ID="unapproved",
                               MDC_TOKEN_FREE_PILOT_EXPIRES_AT=self.deadline):
            self.assert_status(self.publish(PILOT), 403)
        self.assertFalse(Provider.objects.exists())

    def test_owner_closeout_allows_repeatable_cycles_only_for_designated_ids(self):
        with override_settings(
            MDC_TOKEN_FREE_PILOT_PROVIDER_IDS=[PILOT, SECOND],
            MDC_TOKEN_FREE_PILOT_UNTIL_OWNER_CLOSEOUT=True,
        ), patch("apps.api.views.post_views.sync_configuration_error", return_value=None), patch(
            "apps.api.lifecycle_v2_response.process_publication_sync", side_effect=self.settle
        ):
            self.assert_status(self.publish(OTHER), 403)
            with override_settings(MDC_TOKEN_FREE_PILOT_EXPIRES_AT=self.deadline):
                self.assert_status(self.publish(PILOT), 403)
            with override_settings(MDC_TOKEN_FREE_PILOT_PROVIDER_IDS=[PILOT, OTHER]):
                self.assert_status(self.publish(PILOT), 403)
            second = self.publish(SECOND)
            self.assert_status(second, 201)
            path = f"/api/providers/{PILOT}"
            for _ in range(2):
                registration = self.publish(PILOT)
                self.assert_status(registration, 201)
                self.assert_status(self.publish(PILOT), 409)
                self.assert_status(self.api.delete(path, **V2, HTTP_X_MDC_IF_MATCH=registration["ETag"]), 200)
                self.assert_status(self.api.get(path, **V2), 404)
            self.assert_status(self.api.get(f"/api/providers/{SECOND}", **V2), 200)
            with override_settings(MDC_PROVIDER_PUBLICATION_ENABLED=False):
                self.assert_status(self.publish(PILOT), 403)
        self.assert_status(self.api.get(f"/api/providers/{SECOND}", **V2), 401)

    def test_separately_agreed_end_date_can_be_beyond_cutover(self):
        end = (timezone.now() + timedelta(days=7)).isoformat()
        with self.pilot(end):
            response = self.api.post("/api/provider-publication/validation", _register_payload(PILOT),
                                     format="json", **V2)
            self.assert_status(response, 200)
            self.assertFalse(Provider.objects.exists())

    def test_six_lifecycle_operations_are_bounded_by_the_existing_controls(self):
        with patch("apps.api.views.post_views.sync_configuration_error", return_value=None), patch(
            "apps.api.lifecycle_v2_response.process_publication_sync", side_effect=self.settle
        ):
            self.assert_status(self.publish(OTHER, HTTP_AUTHORIZATION="Bearer " + TOKEN,
                                           HTTP_X_MDC_ACTOR_ID="fixture-admin"), 201)
            other = Provider.objects.get(provider_id=OTHER)
            other_offer = Offering.objects.get(provider=other)
            other_offer.offering_id = PILOT + "_historical"
            other_offer.save(update_fields=["offering_id"])
            retained = (other.provider_name, other_offer.offering_name)
            with self.pilot():
                self.assert_status(self.publish(OTHER), 403)
                with override_settings(MDC_PROVIDER_PUBLICATION_ENABLED=False):
                    self.assert_status(self.publish(PILOT), 403)
                with override_settings(MDC_PROVIDER_CONCURRENCY_REQUIRED=False):
                    self.assert_status(self.publish(PILOT), 403)
                self.assert_status(self.api.post("/api/provider-publication", {}, format="json"), 403)
                self.assert_status(self.api.post("/api/provider-publication", {}, format="json",
                                                 HTTP_X_MDC_CONTRACT_VERSION="1.0"), 403)
                self.assert_status(self.api.post("/api/provider-publication/validation", _register_payload(PILOT),
                                                 format="json", **V2), 200)
                bad_quality = _register_payload(PILOT, quality=True)
                self.assert_status(self.api.post("/api/provider-publication/validation", bad_quality,
                                                 format="json", **V2), 400)
                reg = self.publish(PILOT, HTTP_X_MDC_ACTOR_ID="forged-admin")
                self.assert_status(reg, 201)
                self.assertEqual(ProviderPublication.objects.get(provider__provider_id=PILOT).submitted_by_external_id,
                                 PILOT_ACTOR)
                provider = f"/api/providers/{PILOT}"
                original = f"/api/offerings/{PILOT}_gear"
                protected_provider = f"/api/providers/{OTHER}"
                protected_offering = f"/api/offerings/{other_offer.offering_id}"
                for path in (protected_provider, protected_provider + "/offerings", protected_offering):
                    self.assert_status(self.api.get(path, **V2), 404)
                for path in (protected_provider, protected_offering):
                    for verb in (self.api.patch, self.api.delete):
                        response = verb(path, {"offering_name": "Rejected"}, format="json", **V2,
                                        HTTP_X_MDC_IF_MATCH=reg["ETag"])
                        self.assert_status(response, 403 if path == protected_provider else 404)
                self.assert_status(self.api.get(provider, **V2), 200)
                self.assert_status(self.api.get(provider + "/offerings", **V2), 200)
                self.assert_status(self.api.get(original, **V2), 200)
                self.assert_status(self.api.patch(provider, {"provider_name": "Revised pilot"}, format="json", **V2), 428)
                updated = self.api.patch(provider, {"provider_name": "Revised pilot"}, format="json", **V2,
                                         HTTP_X_MDC_IF_MATCH=reg["ETag"])
                self.assert_status(updated, 200)
                self.assert_status(self.api.patch(provider, {"provider_name": "Stale"}, format="json", **V2,
                                                 HTTP_X_MDC_IF_MATCH=reg["ETag"]), 412)
                payload = _register_payload(PILOT)["offerings"][0]
                payload["offering_id"] = PILOT + "_second"
                added = self.api.post(provider + "/offerings", payload, format="json", **V2)
                self.assert_status(added, 201)
                added_path = f"/api/offerings/{payload['offering_id']}"
                changed = self.api.patch(added_path, {"offering_name": "Revised offering"}, format="json", **V2,
                                         HTTP_X_MDC_IF_MATCH=added["ETag"])
                self.assert_status(changed, 200)
                with override_settings(MDC_RESTRICTED_LIFECYCLE_ADMIN_ACTORS=[]):
                    self.assert_status(self.api.delete(added_path, **V2, HTTP_X_MDC_IF_MATCH=changed["ETag"],
                                                      HTTP_X_MDC_ACTOR_ID="fixture-admin"), 403)
                self.assert_status(self.api.delete(added_path, **V2, HTTP_X_MDC_IF_MATCH=changed["ETag"]), 200)
                self.assert_status(self.api.get(added_path, **V2), 404)
                current = self.api.get(provider, **V2)
                self.assert_status(self.api.delete(provider, **V2, HTTP_X_MDC_IF_MATCH=current["ETag"]), 200)
                self.assert_status(self.api.get(original, **V2), 404)
            other.refresh_from_db()
            other_offer.refresh_from_db()
            self.assertEqual((other.provider_name, other_offer.offering_name), retained)
            self.assertFalse(Provider.objects.filter(provider_id=PILOT).exists())
