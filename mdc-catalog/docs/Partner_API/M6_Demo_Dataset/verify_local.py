"""Verify the M6 demonstration package in SQLite with the existing M4 RDF test double."""

import json
import os
import sys
from copy import deepcopy
from io import StringIO
from pathlib import Path
from uuid import UUID

DATASET = Path(__file__).resolve().parent
BACKEND = DATASET.parents[2] / "backend"


def fixture(name):
    return json.loads((DATASET / f"{name}.json").read_bytes())


def make_test_case():
    from django.core.management import call_command
    from django.test import override_settings

    from apps.api.provider_lifecycle_serializers import (
        OfferingCreateSerializer,
        OfferingPatchSerializer,
        ProviderPatchSerializer,
    )
    from apps.api.service_discovery_publication_serializers import (
        ServiceDiscoveryPublicationSerializer,
        validate_lifecycle_offering,
    )
    from apps.api.service_discovery_search_serializers import ServiceDiscoverySearchRequestSerializer
    from apps.providers.catalogue_sync_service import (
        CatalogueSyncTransportError,
        rebuild_service_discovery_catalogue,
        verify_current_catalogue_visibility,
    )
    from apps.providers.models import CatalogueSyncEvent, Offering, Provider, ProviderPublication
    from tests.test_m4_automatic_semantic_sync import M4AutomaticSemanticSyncTests

    @override_settings(MDC_PROVIDER_VALIDATION_ENABLED=True)
    class DemoDatasetTests(M4AutomaticSemanticSyncTests):
        def setUp(self):
            super().setUp()
            self.registration = fixture("registration")
            self.first, self.second = self.registration["offerings"]
            self.patches = fixture("patches")
            self.searches = {step["id"]: step for step in fixture("discovery")}
            self.provider_id = self.registration["provider_id"]
            self.provider_path = f"/api/providers/{self.provider_id}"
            self.second_path = f"/api/offerings/{self.second['offering_id']}"
            self.split_registration = {**self.registration, "offerings": [self.first]}

        def assert_valid(self, serializer):
            self.assertTrue(serializer.is_valid(), serializer.errors)

        def test_payloads_and_identifiers(self):
            self.assertEqual(self.registration["contract_version"], "1.0")
            for body in (self.registration, self.split_registration):
                data = deepcopy(body)
                del data["contract_version"]
                self.assert_valid(ServiceDiscoveryPublicationSerializer(data=data))
            self.assertEqual(self.second, fixture("second-offering"))
            self.assertEqual(self.first["service_category"], self.second["service_category"])
            self.assertNotEqual(self.first["part_type_capabilities"], self.second["part_type_capabilities"])
            self.assertNotEqual(self.first["offering_id"], self.second["offering_id"])
            for item in (self.first, self.second):
                self.assertTrue(item["offering_id"].startswith(f"{self.provider_id}_"))
            self.assert_valid(OfferingCreateSerializer(
                data=self.second, context={"provider_id": self.provider_id},
            ))
            self.assert_valid(ProviderPatchSerializer(data=self.patches["provider"]))
            offering = deepcopy(self.second)
            for key in ("offering", "remove_capability"):
                update = self.patches[key]
                self.assert_valid(OfferingPatchSerializer(data=update))
                offering.update(update)
                validate_lifecycle_offering(offering)
            self.assertEqual(len(self.searches), 9)
            for step in self.searches.values():
                request = deepcopy(step["request"])
                self.assertEqual(request.pop("contract_version"), "1.0")
                self.assert_valid(ServiceDiscoverySearchRequestSerializer(data=request))

        def check_search(self, step_id):
            step = self.searches[step_id]
            reply = self.client.post(
                "/api/service-discovery/search", step["request"], format="json",
            )
            self.assertEqual(reply.status_code, 200, reply.json())
            self.assertEqual(reply.json()["contract_version"], "1.0")
            by_id = {
                row["offering_id"]: row for row in reply.json()["results"]
                if row["provider_id"] == self.provider_id
            }
            self.assertCountEqual(by_id, step["expected_offering_ids"])
            self.assertEqual(len(reply.json()["results"]), len(by_id))
            print(f"M6.6 {step_id}: {list(by_id)}", flush=True)
            return by_id

        def write(self, action, path, body=None, *, expected=200):
            headers = {}
            if action != "post":
                detail = self.client.get(path)
                self.assertEqual(detail.status_code, 200)
                etag = detail["ETag"]
                self.assertTrue(etag.startswith('"') and etag.endswith('"'))
                headers["HTTP_IF_MATCH"] = etag
            before = verify_current_catalogue_visibility()
            response = getattr(self.client, action)(path, body, format="json", **headers)
            self.assert_completed(response, expected)
            publication = ProviderPublication.objects.get(pk=response.json()["publication_id"])
            self.assertEqual(publication.status, ProviderPublication.Status.SYNCED)
            self.assertTrue(publication.sync_events.exists())
            self.assertFalse(publication.sync_events.exclude(status=CatalogueSyncEvent.Status.SUCCEEDED).exists())
            after = verify_current_catalogue_visibility()
            self.assertNotEqual(before, after)
            if action != "delete":
                self.assertTrue(response["ETag"].startswith('"'))

        def test_split_lifecycle_and_search_expectations(self):
            rebuild_service_discovery_catalogue()
            self.assertEqual(self.client.get(self.provider_path).status_code, 404)
            self.check_search("initial")
            for body in (self.registration, self.split_registration):
                result = self.client.post("/api/provider-publication/validation", body, format="json")
                self.assertEqual(result.status_code, 200)
                self.assertTrue(result.json()["valid"])
            self.assertFalse(ProviderPublication.objects.exists())
            self.assertFalse(Provider.objects.exists())

            self.write("post", "/api/provider-publication", self.split_registration, expected=201)
            self.check_search("after_registration")
            self.write("post", self.provider_path + "/offerings", self.second, expected=201)
            self.check_search("after_second_offering")
            self.write("patch", self.provider_path, self.patches["provider"])
            for item in self.check_search("after_provider_update").values():
                self.assertEqual(item["provider_name"], self.patches["provider"]["provider_name"])
            self.write("patch", self.second_path, self.patches["offering"])
            flexible_id = self.second["offering_id"]
            match = self.check_search("after_offering_update")[flexible_id]
            self.assertEqual(match["offering_name"], self.patches["offering"]["offering_name"])
            self.assertEqual({
                item["field"]: item["provided"] for item in match["matched_capabilities"]
                if item["field"] in ("horizontal_flange_length_mm", "vertical_flange_length_mm")
            }, {"horizontal_flange_length_mm": {"max": 180}, "vertical_flange_length_mm": {"max": 90}})

            self.write("patch", self.second_path, self.patches["remove_capability"])
            detail = self.client.get(self.second_path).json()
            for field in ("part_type_capabilities", "custom_capability_fields"):
                self.assertEqual(detail[field], self.patches["remove_capability"][field])
            self.check_search("after_removal_combined")
            retained = self.check_search("after_removal_retained")[flexible_id]
            self.assertIn("horizontal_flange_length_mm", {item["field"] for item in retained["matched_capabilities"]})
            self.write("delete", self.second_path)
            self.assertEqual(self.client.get(self.second_path).status_code, 404)
            self.check_search("after_offering_delete")
            self.write("delete", self.provider_path)
            self.check_search("after_provider_delete")
            self.assertEqual(self.client.get(self.provider_path).status_code, 404)
            self.assertEqual(self.client.get(self.second_path).status_code, 404)
            self.assertEqual(self.client.get(f"/api/offerings/{self.first['offering_id']}").status_code, 404)
            self.assertFalse(Provider.objects.exists())
            self.assertFalse(Offering.objects.exists())
            self.assertEqual(ProviderPublication.objects.count(), 7)

        def test_recovery_reuses_the_recorded_publication(self):
            rebuild_service_discovery_catalogue()
            before = verify_current_catalogue_visibility()
            self.replace_mock.side_effect = CatalogueSyncTransportError("simulated outage")
            failed = self.client.post("/api/provider-publication", self.split_registration, format="json")
            self.assertEqual(failed.status_code, 503)
            receipt = failed.json()
            self.assertEqual(
                (receipt["status"], receipt["publication_status"], receipt["sync_status"]),
                ("accepted", "sync_failed", "failed"),
            )
            self.assertEqual(receipt["error"]["code"], "catalogue_publication_incomplete")
            pub_id = UUID(receipt["publication_id"])
            pub = ProviderPublication.objects.get(pk=pub_id)
            events = pub.sync_events
            self.assertEqual(pub.status, ProviderPublication.Status.SYNC_FAILED)
            self.assertTrue(events.exists())
            self.assertFalse(events.exclude(status=CatalogueSyncEvent.Status.FAILED, attempt_count=1).exists())
            self.assertEqual(self.client.get(self.provider_path).status_code, 200)
            stale = self.client.post(
                "/api/service-discovery/search", self.searches["after_registration"]["request"], format="json",
            )
            self.assertEqual(stale.status_code, 503)
            self.replace_mock.side_effect = self.replace_graph
            output = StringIO()
            call_command("sync_service_discovery_catalogue", publication_id=pub_id, stdout=output)
            self.assertIn("succeeded=1", output.getvalue())
            pub.refresh_from_db()
            self.assertEqual(pub.status, ProviderPublication.Status.SYNCED)
            self.assertFalse(events.exclude(status=CatalogueSyncEvent.Status.SUCCEEDED, attempt_count=2).exists())
            after = verify_current_catalogue_visibility()
            self.assertNotEqual(before, after)
            self.assertEqual(self.client.get(self.provider_path).status_code, 200)
            self.check_search("after_registration")

            output = StringIO()
            call_command("sync_service_discovery_catalogue", publication_id=pub_id, stdout=output)
            self.assertIn("noop=1", output.getvalue())
            self.assertFalse(events.exclude(attempt_count=2).exists())
            self.assertEqual(verify_current_catalogue_visibility(), after)
            self.assertEqual(Provider.objects.count(), 1)
            self.assertEqual(Offering.objects.count(), 1)
            self.assertEqual(ProviderPublication.objects.count(), 1)
            print("M6.6 recovery: one recorded publication, one recovery, repeat was a no-op", flush=True)

    return DemoDatasetTests


def main():
    os.chdir(BACKEND)
    sys.path.insert(0, str(BACKEND))
    for key in list(os.environ):
        if key.startswith(("MDC_", "DJANGO_", "FUSEKI_", "SERVICE_DISCOVERY_", "POSTGRES_", "RUN_")) or key == "DATABASE_URL":
            del os.environ[key]
    os.environ.update(
        DJANGO_SETTINGS_MODULE="config.settings",
        PYTHON_DOTENV_DISABLED="1",
        FUSEKI_QUERY_ENDPOINT="",
        FUSEKI_UPDATE_ENDPOINT="",
        SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT="",
        SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT="",
    )

    import django
    from django.conf import settings
    from django.test.runner import DiscoverRunner

    database = settings.DATABASES["default"]
    if database["ENGINE"] != "django.db.backends.sqlite3" or any(
        getattr(settings, key) for key in (
            "FUSEKI_QUERY_ENDPOINT", "FUSEKI_UPDATE_ENDPOINT",
            "SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT", "SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT",
            "MDC_API_V2_ENABLED", "MDC_CATALOG_AUTO_SYNC_ENABLED", "MDC_CATALOG_SYNC_ENABLED",
        )
    ):
        raise RuntimeError("The rehearsal requires isolated SQLite, disabled endpoints and default-off flags.")
    database["NAME"] = ":memory:"
    django.setup()
    globals()["DemoDatasetTests"] = make_test_case()
    tests = [
        f"__main__.DemoDatasetTests.{name}" for name in (
            "test_payloads_and_identifiers",
            "test_split_lifecycle_and_search_expectations",
            "test_recovery_reuses_the_recorded_publication",
        )
    ]
    return bool(DiscoverRunner(verbosity=2).run_tests(tests))


if __name__ == "__main__":
    sys.exit(main())
