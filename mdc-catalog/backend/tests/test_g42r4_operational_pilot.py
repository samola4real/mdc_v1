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
                    self.assert_status(self.api.get(path, **V2), 200)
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

    def test_dynamic_registration_uses_server_owned_disposable_scope(self):
        retained_id = "supplier_retained"
        first, second = "marketplace_gear_team", "marketplace_shaft_team"
        with patch("apps.api.views.post_views.sync_configuration_error", return_value=None), patch(
            "apps.api.lifecycle_v2_response.process_publication_sync", side_effect=self.settle
        ):
            retained = self.publish(retained_id, HTTP_AUTHORIZATION="Bearer " + TOKEN,
                                    HTTP_X_MDC_ACTOR_ID=PILOT_ACTOR)
            self.assert_status(retained, 201)
            retained_provider = Provider.objects.get(provider_id=retained_id)
            self.assertFalse(retained_provider.is_dynamic_pilot_record)
            retained_offering = retained_provider.offerings.get()
            retained_offering.offering_id = first + "_wrong_parent"
            retained_offering.save(update_fields=["offering_id"])
            snapshot = Provider.objects.filter(pk=retained_provider.pk).values().get()
            history = list(retained_provider.publications.values())
            with override_settings(MDC_TOKEN_FREE_PILOT_DYNAMIC_REGISTRATION=True,
                                   MDC_TOKEN_FREE_PILOT_UNTIL_OWNER_CLOSEOUT=True):
                self.assert_status(self.publish(retained_id), 409)
                self.assert_status(self.publish("Invalid Provider"), 400)
                spoofed = {**_register_payload("marker_probe"), "is_dynamic_pilot_record": True}
                self.assert_status(self.api.post("/api/provider-publication", spoofed, format="json", **V2), 400)
                self.assertFalse(Provider.objects.filter(provider_id="marker_probe").exists())
                first_result = self.publish(first, HTTP_X_MDC_ACTOR_ID="forged-actor")
                self.assert_status(first_result, 201)
                self.assert_status(self.publish(second), 201)
                self.assertTrue(Provider.objects.get(provider_id=first).is_dynamic_pilot_record)
                self.assertTrue(Provider.objects.get(provider_id=second).is_dynamic_pilot_record)
                self.assert_status(self.publish(first), 409)
                retained_details = self.api.get(f"/api/providers/{retained_id}", **V2)
                retained_offer = self.api.get(f"/api/offerings/{retained_offering.offering_id}", **V2)
                self.assert_status(retained_details, 200)
                self.assert_status(self.api.get(f"/api/providers/{retained_id}/offerings", **V2), 200)
                self.assert_status(retained_offer, 200)
                self.assertEqual(retained_offer.json()["provider_id"], retained_id)
                for verb in (self.api.patch, self.api.delete):
                    self.assert_status(verb(f"/api/providers/{retained_id}", {"provider_name": "Denied"},
                                            format="json", **V2, HTTP_X_MDC_IF_MATCH=retained_details["ETag"]), 403)
                    self.assert_status(verb(f"/api/offerings/{retained_offering.offering_id}",
                                            {"offering_name": "Denied"}, format="json", **V2,
                                            HTTP_X_MDC_IF_MATCH=retained_offer["ETag"]), 404)
                new_offering = _register_payload(first)["offerings"][0]
                retained_post = {**new_offering, "offering_id": retained_id + "_new"}
                self.assert_status(self.api.post(f"/api/providers/{retained_id}/offerings", retained_post,
                                                 format="json", **V2), 403)
                self.assert_status(self.api.post(f"/api/providers/{first}/offerings", new_offering,
                                                 format="json", **V2), 409)
                wrong_prefix = {**new_offering, "offering_id": second + "_different"}
                self.assert_status(self.api.post(f"/api/providers/{first}/offerings", wrong_prefix,
                                                 format="json", **V2), 400)
                path = f"/api/providers/{first}"
                changed = self.api.patch(path, {"provider_name": "Dynamic vendor"}, format="json", **V2,
                                         HTTP_X_MDC_IF_MATCH=first_result["ETag"])
                self.assert_status(changed, 200)
                self.assert_status(self.api.patch(path, {"provider_name": "Stale"}, format="json", **V2,
                                                  HTTP_X_MDC_IF_MATCH=first_result["ETag"]), 412)
                self.assert_status(self.api.delete(path, **V2, HTTP_X_MDC_IF_MATCH=changed["ETag"]), 200)
                self.assert_status(self.api.get(path, **V2), 404)
                self.assert_status(self.publish(first), 201)
                self.assertEqual(Provider.objects.filter(pk=retained_provider.pk).values().get(), snapshot)
                self.assertEqual(list(retained_provider.publications.values()), history)
            with self.pilot():
                self.assert_status(self.api.get(f"/api/providers/{second}", **V2), 200)
                self.assert_status(self.api.get(f"/api/providers/{second}"), 404)

    def test_published_v2_reads_hide_non_public_states_and_imported_private_fields(self):
        def read_offering(provider, suffix, *, active=True, **fields):
            return Offering.objects.create(
                provider=provider, offering_id=f"{provider.provider_id}_{suffix}",
                offering_name=suffix, service_category="precision_gears",
                part_family="gear", is_active=active, **fields,
            )

        provider = Provider.objects.create(
            provider_id="published_supplier", provider_name="Published supplier", country="Finland",
            status=Provider.Status.ACTIVE,
            custom_provider_fields={
                "description": "Manufacturing services",
                "private_contact": "private fixture",
                "additional_certifications": [{"internal_note": "private fixture"}],
            },
            publication_metadata={"trace": "private fixture"},
        )
        offering = read_offering(
            provider, "gear",
            custom_offering_fields={"production_mode": "Batch", "account_notes": "private fixture"},
            custom_capability_fields={
                "notes": "Public manufacturing note",
                "employee_directory": {"name": "private fixture"},
                "hardness": {"value": "58 HRC", "credential": "private fixture"},
            },
        )
        inactive = read_offering(provider, "inactive", active=False)
        empty = Provider.objects.create(
            provider_id="published_empty", provider_name="Published empty", country="Finland",
            status=Provider.Status.ACTIVE,
        )
        read_offering(empty, "inactive", active=False)
        with override_settings(
            MDC_TOKEN_FREE_PILOT_DYNAMIC_REGISTRATION=True, MDC_TOKEN_FREE_PILOT_UNTIL_OWNER_CLOSEOUT=True,
        ):
            detail = self.api.get(f"/api/providers/{provider.provider_id}", **V2)
            listing = self.api.get(f"/api/providers/{provider.provider_id}/offerings", **V2)
            offer = self.api.get(f"/api/offerings/{offering.offering_id}", **V2)
            for response in (detail, listing, offer):
                self.assert_status(response, 200)
                self.assertEqual(response["Cache-Control"], "private, no-store")
                self.assertIn("X-MDC-Contract-Version", response["Vary"])
                self.assertNotContains(response, "private fixture")
                self.assertNotContains(response, "is_dynamic_pilot_record")
            for response in (detail, offer):
                self.assertRegex(response["ETag"], r'^"[^"]+"$')
            for response in (detail, listing):
                self.assertEqual([row["offering_id"] for row in response.json()["offerings"]], [offering.offering_id])
            self.assertEqual(detail.json()["custom_provider_fields"], {"description": "Manufacturing services"})
            self.assertNotIn("publication_metadata", detail.json())
            self.assertEqual(offer.json()["custom_offering_fields"], {"production_mode": "Batch"})
            self.assertEqual(offer.json()["custom_capability_fields"], {"notes": "Public manufacturing note"})
            self.assertEqual(listing.json()["offerings"][0]["custom_capability_fields"], offer.json()["custom_capability_fields"])
            self.assert_status(self.api.get(f"/api/offerings/{inactive.offering_id}", **V2), 404)
            empty_list = self.api.get(f"/api/providers/{empty.provider_id}/offerings", **V2)
            self.assert_status(empty_list, 200)
            self.assertEqual(empty_list.json()["offerings"], [])
            for state in (Provider.Status.DRAFT, Provider.Status.SUSPENDED, Provider.Status.ARCHIVED):
                hidden = Provider.objects.create(
                    provider_id=f"hidden_{state}", provider_name="Private fixture", country="Finland",
                    status=state, is_dynamic_pilot_record=True,
                )
                hidden_offer = read_offering(hidden, "gear")
                for path in (
                    f"/api/providers/{hidden.provider_id}",
                    f"/api/providers/{hidden.provider_id}/offerings",
                    f"/api/offerings/{hidden_offer.offering_id}",
                ):
                    self.assert_status(self.api.get(path, **V2), 404)
        self.assert_status(self.api.get(f"/api/providers/{provider.provider_id}", **V2), 401)
        trusted = self.api.get(
            f"/api/providers/{provider.provider_id}", **V2, HTTP_AUTHORIZATION="Bearer " + TOKEN,
        )
        self.assert_status(trusted, 200)
        self.assertEqual(len(trusted.json()["offerings"]), 2)

    def test_dynamic_mode_requires_all_existing_pilot_controls(self):
        with override_settings(MDC_TOKEN_FREE_PILOT_DYNAMIC_REGISTRATION=True):
            self.assert_status(self.publish("dynamic_test_vendor"), 403)
            with override_settings(MDC_TOKEN_FREE_PILOT_UNTIL_OWNER_CLOSEOUT=True,
                                   MDC_PROVIDER_CONCURRENCY_REQUIRED=False):
                self.assert_status(self.publish("dynamic_test_vendor"), 403)
            self.assertFalse(Provider.objects.exists())
