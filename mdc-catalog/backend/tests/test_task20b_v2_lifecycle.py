"""Task 20B acceptance against task-owned PostgreSQL and a real Fuseki graph."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from io import StringIO
from pathlib import Path
from threading import Barrier
from unittest import skipUnless
from unittest.mock import patch

import requests
from django.conf import settings
from django.core.management import call_command
from django.db import DatabaseError, close_old_connections, connection
from django.test import SimpleTestCase, TransactionTestCase, override_settings
from jsonschema import Draft202012Validator
from rest_framework.test import APIClient

from apps.ontology.service_discovery_rdf_mappings import MDC
from apps.providers.catalogue_sync_service import (
    CATALOGUE_REVISION_PREDICATE,
    CatalogueSyncVisibilityError,
    CATALOGUE_STATE_SUBJECT,
    verify_current_catalogue_visibility,
)
from apps.providers.models import (
    CatalogueSyncEvent,
    Offering,
    Provider,
    ProviderCertification,
    ProviderPublication,
)
from apps.providers.service_discovery_db_repository import (
    import_service_discovery_provider_records,
)
from apps.providers.service_discovery_loaders import load_service_discovery_providers

_EXAMPLES = (
    Path(__file__).resolve().parents[2] / "docs" / "contracts_v2" / "Marketplace"
)
_PUBLICATION = "/api/provider-publication"
_VALIDATION = f"{_PUBLICATION}/validation"
_V2 = {"HTTP_X_MDC_CONTRACT_VERSION": "2.0"}
_CREDENTIALS = {
    "HTTP_AUTHORIZATION": "Bearer isolated-task20b-test",
    "HTTP_X_MDC_ACTOR_ID": "task20b_fixture_actor",
}
_HEADERS = {**_V2, **_CREDENTIALS}
_QUERY = "http://mdc20b-fuseki:3030/mdc_task20b/sparql"
_GRAPH = "http://mdc20b-fuseki:3030/mdc_task20b/data?default"
_CONTRACT = json.loads(
    (_EXAMPLES / "schemas" / "contract.schema.json").read_text(encoding="utf-8")
)


def _example(type_code):
    return json.loads(
        (_EXAMPLES / "examples" / "provider" / f"{type_code}.json").read_text(
            encoding="utf-8"
        )
    )


def _schema(name):
    return Draft202012Validator(
        {
            "$ref": f"#/components/schemas/{name}",
            "components": _CONTRACT["components"],
        }
    )


@override_settings(MDC_API_V2_ENABLED=True, MDC_PROVIDER_VALIDATION_ENABLED=True)
class Task20BCertificationValidationTests(SimpleTestCase):
    def test_duplicates_match_registration_validation_before_storage(self):
        data = _example("spur_gear")
        data["certifications"] = [data["certifications"][0]] * 2
        response = APIClient().post(_VALIDATION, data, format="json", **_V2)
        self.assertEqual(response.status_code, 400, response.json())
        self.assertEqual(
            response.json()["errors"][0]["field"], "certifications[1].code"
        )

    def test_offering_duplicate_certifications_are_indexed(self):
        data = _example("spur_gear")
        certifications = data["offerings"][0]["generic_capabilities"]["certifications"]
        certifications.append(deepcopy(certifications[0]))
        response = APIClient().post(_VALIDATION, data, format="json", **_V2)
        self.assertEqual(response.status_code, 400, response.json())
        self.assertEqual(
            response.json()["errors"][0]["field"],
            "offerings[0].generic_capabilities.certifications[1].code",
        )


@skipUnless(
    os.getenv("MDC_TEST20B_REAL") == "1",
    "Requires Task 20B's dedicated PostgreSQL and Fuseki",
)
@override_settings(
    MDC_API_V2_ENABLED=True,
    MDC_PROVIDER_PUBLICATION_ENABLED=True,
    MDC_PROVIDER_VALIDATION_ENABLED=True,
    MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN="isolated-task20b-test",
    MDC_PROVIDER_CONCURRENCY_REQUIRED=False,
    MDC_CATALOG_AUTO_SYNC_ENABLED=True,
    MDC_CATALOG_SYNC_ENABLED=True,
)
class Task20BRealLifecycleTests(TransactionTestCase):
    def setUp(self):
        self.assertEqual(connection.vendor, "postgresql")
        self.assertEqual(connection.settings_dict["HOST"], "mdc20b-postgres")
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            self.assertEqual(cursor.fetchone(), ("test_mdc20b",))
        self.assertEqual(settings.SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT, _QUERY)
        self.assertEqual(settings.SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT, _GRAPH)
        self.graph_auth = (
            settings.SERVICE_DISCOVERY_FUSEKI_USERNAME,
            settings.SERVICE_DISCOVERY_FUSEKI_PASSWORD,
        )
        self.assertTrue(all(self.graph_auth))
        self.client = APIClient()
        self._empty_graph()
        self.addCleanup(self._empty_graph)

    def _empty_graph(self):
        response = requests.put(
            _GRAPH,
            data=b"",
            auth=self.graph_auth,
            headers={"Content-Type": "text/turtle"},
            timeout=10,
        )
        response.raise_for_status()

    def _query(self, query):
        response = requests.get(_QUERY, params={"query": query}, timeout=10)
        response.raise_for_status()
        return response.json()

    def _visible(self, entity, identity):
        literal = json.dumps(identity)
        predicate = {"offering": MDC.offeringId, "provider": MDC.providerId}[entity]
        return self._query(f"ASK {{ ?entity <{predicate}> {literal} }}")["boolean"]

    def _revision(self):
        data = self._query(
            f"SELECT ?revision WHERE {{ <{CATALOGUE_STATE_SUBJECT}> <{CATALOGUE_REVISION_PREDICATE}> ?revision }}"
        )
        result = data["results"]["bindings"]
        return result[0]["revision"]["value"] if result else None

    def _register(self, type_code="spur_gear", data=None):
        data = data if data is not None else _example(type_code)
        response = self.client.post(_PUBLICATION, data, format="json", **_HEADERS)
        diagnostics = (
            list(CatalogueSyncEvent.objects.values_list("failure_code", flat=True))
            if response.status_code != 201
            else []
        )
        self.assertEqual(response.status_code, 201, (response.json(), diagnostics))
        _schema("RegistrationReceipt").validate(response.json())
        self.assertEqual(
            response["ETag"], self._get(f"/api/providers/{data['provider_id']}")["ETag"]
        )
        self.assertEqual(verify_current_catalogue_visibility(), self._revision())
        return response

    def _get(self, path, *, headers=None, status=200):
        response = self.client.get(path, **(headers or _HEADERS))
        self.assertEqual(response.status_code, status, response.json())
        return response

    def _patch(self, path, payload, etag, *, status=200, alternate=False):
        headers = dict(_HEADERS)
        if etag is not None:
            headers["HTTP_IF_MATCH" if alternate else "HTTP_X_MDC_IF_MATCH"] = etag
        response = self.client.patch(path, payload, format="json", **headers)
        self.assertEqual(response.status_code, status, response.json())
        return response

    def _delete(self, path, etag, *, status=200):
        response = self.client.delete(path, HTTP_X_MDC_IF_MATCH=etag, **_HEADERS)
        self.assertEqual(response.status_code, status, response.json())
        return response

    def _counts(self):
        return tuple(
            model.objects.count()
            for model in (
                Provider,
                Offering,
                ProviderCertification,
                ProviderPublication,
                CatalogueSyncEvent,
            )
        )

    def test_all_16_approved_profiles_persist_with_real_graph_and_cross_version_reads(
        self,
    ):
        fixtures = sorted((_EXAMPLES / "examples" / "provider").glob("*.json"))
        self.assertEqual(len(fixtures), 16)
        revisions = set()
        for fixture in fixtures:
            with self.subTest(profile=fixture.stem):
                data = _example(fixture.stem)
                publication = self._register(data=data)
                identity = data["provider_id"]
                offering_id = publication.json()["offering_ids"][0]
                self.assertTrue(self._visible("offering", offering_id))
                revisions.add(self._revision())
                stored = ProviderPublication.objects.get(provider_id_snapshot=identity)
                self.assertEqual(stored.contract_version, "2.0")
                self.assertEqual(stored.submitted_payload, data)
                self.assertEqual(stored.status, ProviderPublication.Status.SYNCED)
                self.assertEqual(
                    stored.normalized_payload["provider"]["display_name"],
                    data["provider_name"],
                )
                route = f"/api/offerings/{offering_id}"
                new = self._get(route)
                old = self._get(route, headers=_CREDENTIALS)
                self.assertNotEqual(new["ETag"], old["ETag"])
                self.assertEqual(old.json()["contract_version"], "1.0")
                _schema("OfferingDetail").validate(new.json())
                for key in (
                    "family_capabilities",
                    "part_type_capabilities",
                    "generic_capabilities",
                    "custom_capability_fields",
                ):
                    if key in data["offerings"][0]:
                        self.assertEqual(new.json()[key], data["offerings"][0][key])
        self.assertEqual(
            (Provider.objects.count(), Offering.objects.count(), len(revisions)),
            (16, 16, 16),
        )
        zero = self._query(f"""
            ASK {{
                ?offering <{MDC.offeringId}> "example_bracket_manufacturing";
                          <{MDC.hasPartTypeCapability}> ?evidence .
                ?evidence <{MDC.fieldCode}> "number_of_holes"; <{MDC.minValue}> 0 .
            }}
        """)
        self.assertTrue(zero["boolean"])
        print(
            "20B evidence: 16 PostgreSQL providers/offerings and 16 distinct visible revisions; typed zero RDF bound verified."
        )

    def test_approved_lifecycle_fixtures_and_permanent_removal(self):
        data = _example("spur_gear")
        self._register(data=data)
        self._register("hollow_shaft")
        old_provider = Provider.objects.get(provider_id="example_hollow_shaft")
        files = sorted((_EXAMPLES / "examples" / "lifecycle").glob("*.json"))
        schemas = [
            "ProviderRead",
            "OfferingList",
            "OfferingDetail",
            "ProviderReceipt",
            "OfferingReceipt",
            "OfferingReceipt",
            "OfferingReceipt",
            "ProviderReceipt",
        ]
        for file, schema in zip(files[:8], schemas, strict=True):
            fixture = json.loads(file.read_text(encoding="utf-8"))
            path = fixture["path"]
            method = fixture["method"]
            expected = fixture["illustrative_response"]
            with self.subTest(operation=file.stem):
                if method == "GET":
                    response = self._get(path)
                    for key in ("contract_version", "provider_id"):
                        self.assertEqual(response.json()[key], expected[key])
                elif method == "POST":
                    response = self.client.post(
                        path, fixture["request_body"], format="json", **_HEADERS
                    )
                    self.assertEqual(
                        response.status_code,
                        fixture["expected_http_status"],
                        response.json(),
                    )
                    self.assertEqual(response.json(), expected)
                elif method == "PATCH":
                    response = self._patch(
                        path, fixture["request_body"], self._get(path)["ETag"]
                    )
                    self.assertEqual(response.json(), expected)
                    self.assertEqual(response["ETag"], self._get(path)["ETag"])
                else:
                    response = self._delete(path, self._get(path)["ETag"])
                    self.assertEqual(response.json(), expected)
                _schema(schema).validate(response.json())
                self.assertEqual(
                    verify_current_catalogue_visibility(), self._revision()
                )
        self.assertFalse(
            Provider.objects.filter(provider_id=data["provider_id"]).exists()
        )
        self.assertFalse(self._visible("offering", data["offerings"][0]["offering_id"]))
        self.assertFalse(self._visible("provider", data["provider_id"]))
        self.assertTrue(self._visible("provider", old_provider.provider_id))
        self.assertEqual(
            Provider.objects.get(pk=old_provider.pk).updated_at, old_provider.updated_at
        )
        publications = ProviderPublication.objects.filter(
            provider_id_snapshot=data["provider_id"]
        )
        self.assertTrue(all(not row.submitted_payload for row in publications))
        self.assertTrue(all(row.contract_version == "2.0" for row in publications))
        self.assertEqual(publications.filter(operation="delete").count(), 2)

    def test_duplicate_identity_and_certification_do_not_change_evidence_or_revision(
        self,
    ):
        data = _example("spur_gear")
        provider_id = data["provider_id"]
        provider_path = f"/api/providers/{provider_id}"
        offering_path = f"/api/offerings/{data['offerings'][0]['offering_id']}"
        self._register(data=data)
        before = (
            self._counts(),
            self._revision(),
            self._get(provider_path)["ETag"],
            self._get(offering_path)["ETag"],
        )
        row = ProviderCertification.objects.get(
            provider__provider_id=provider_id, code=data["certifications"][0]["code"]
        )
        snapshot = row.pk, row.source_type, row.confidence
        duplicate = [data["certifications"][0]] * 2
        invalid = deepcopy(data)
        invalid["certifications"] = duplicate
        response = self.client.post(_PUBLICATION, invalid, format="json", **_HEADERS)
        self.assertEqual(response.status_code, 400, response.json())
        self.assertEqual(
            response.json()["errors"][0]["field"], "certifications[1].code"
        )
        response = self._patch(
            provider_path, {"certifications": duplicate}, before[2], status=400
        )
        self.assertEqual(
            response.json()["errors"][0]["field"], "certifications[1].code"
        )
        extra = deepcopy(data["offerings"][0])
        extra.pop("offering_id")
        extra["generic_capabilities"]["certifications"] *= 2
        response = self.client.post(
            f"{provider_path}/offerings", extra, format="json", **_HEADERS
        )
        self.assertEqual(response.status_code, 400, response.json())
        self.assertEqual(
            response.json()["errors"][0]["field"],
            "generic_capabilities.certifications[1].code",
        )
        response = self._patch(
            offering_path,
            {"generic_capabilities": {"certifications": duplicate}},
            before[3],
            status=400,
        )
        self.assertEqual(
            response.json()["errors"][0]["field"],
            "generic_capabilities.certifications[1].code",
        )
        response = self.client.post(_PUBLICATION, data, format="json", **_HEADERS)
        self.assertEqual(response.status_code, 409, response.json())
        self.assertEqual(
            response.json(),
            json.loads(
                (_EXAMPLES / "examples/responses/registration_409.json").read_text()
            ),
        )
        self.assertEqual(
            before,
            (
                self._counts(),
                self._revision(),
                self._get(provider_path)["ETag"],
                self._get(offering_path)["ETag"],
            ),
        )
        row.refresh_from_db()
        self.assertEqual((row.pk, row.source_type, row.confidence), snapshot)
        self._patch(
            provider_path, {"certifications": data["certifications"]}, before[2]
        )
        row.refresh_from_db()
        self._patch(
            provider_path, {"certifications": []}, self._get(provider_path)["ETag"]
        )
        self.assertEqual(
            ProviderCertification.objects.filter(
                provider__provider_id=provider_id
            ).count(),
            0,
        )

    def test_patch_bounds_composite_array_and_availability_with_parent_revision(self):
        data = _example("bracket")
        extra = deepcopy(data["offerings"][0])
        extra.pop("offering_id")
        extra["offering_name"] = "Second manufacturing offering"
        extra["supported_part_types"].append({"part_type": "block"})
        extra["part_type_capabilities"]["block"] = {
            "number_of_holes": {"min": 0, "max": 8}
        }
        data["offerings"].append(extra)
        result = self._register(data=data)
        provider_path = f"/api/providers/{data['provider_id']}"
        offer_id = result.json()["offering_ids"][1]
        offer_path = f"/api/offerings/{offer_id}"
        provider_tag = self._get(provider_path)["ETag"]
        offer_tag = self._get(offer_path)["ETag"]
        original = Offering.objects.get(offering_id=offer_id)
        untouched_width = original.part_type_capabilities["bracket"]["bounding_box_mm"][
            "width_mm"
        ]
        edit = {
            "part_type_capabilities": {
                "bracket": {
                    "bounding_box_mm": {"length_mm": {"min": 21}, "height_mm": None},
                    "number_of_holes": {"max": 25},
                }
            },
            "supported_part_types": [{"part_type": "bracket"}],
            "generic_capabilities": {"processes": [], "weight_kg": None},
            "custom_capability_fields": {"hardness": None},
        }
        revised = self._patch(offer_path, edit, offer_tag, alternate=True)
        self.assertNotEqual(provider_tag, self._get(provider_path)["ETag"])
        new_data = self._get(offer_path).json()
        self.assertEqual(
            new_data["part_type_capabilities"]["bracket"]["bounding_box_mm"][
                "length_mm"
            ],
            {"min": 21},
        )
        self.assertNotIn(
            "height_mm",
            new_data["part_type_capabilities"]["bracket"]["bounding_box_mm"],
        )
        self.assertNotIn("block", new_data["part_type_capabilities"])
        self.assertEqual(new_data["generic_capabilities"]["processes"], [])
        self.assertNotIn("weight_kg", new_data["generic_capabilities"])
        self.assertNotIn("hardness", new_data["custom_capability_fields"])
        original.refresh_from_db()
        self.assertEqual(
            original.part_type_capabilities["bracket"]["bounding_box_mm"]["width_mm"],
            untouched_width,
        )
        self.assertNotIn("block", original.part_type_capabilities)
        self._patch(offer_path, {"is_active": False}, revised["ETag"])
        self.assertFalse(self._visible("offering", offer_id))
        self.assertTrue(self._visible("offering", result.json()["offering_ids"][0]))
        self._patch(offer_path, {"is_active": True}, self._get(offer_path)["ETag"])
        self.assertTrue(self._visible("offering", offer_id))
        self._patch(
            provider_path, {"status": "suspended"}, self._get(provider_path)["ETag"]
        )
        self.assertFalse(self._visible("provider", data["provider_id"]))
        self._patch(
            provider_path, {"status": "active"}, self._get(provider_path)["ETag"]
        )
        self.assertTrue(self._visible("provider", data["provider_id"]))
        self.assertEqual(verify_current_catalogue_visibility(), self._revision())

    def test_missing_stale_cross_version_and_conflicting_preconditions(self):
        data = _example("spur_gear")
        self._register(data=data)
        route = f"/api/offerings/{data['offerings'][0]['offering_id']}"
        before = self._counts(), self._revision()
        tag = self._get(route)["ETag"]
        v1_tag = self._get(route, headers=_CREDENTIALS)["ETag"]
        self._patch(route, {"offering_name": "new"}, None, status=428)
        response = self._patch(route, {"offering_name": "new"}, v1_tag, status=412)
        precondition = json.loads(
            (_EXAMPLES / "examples/responses/lifecycle_412.json").read_text()
        )
        self.assertEqual(response.json(), precondition)
        response = self.client.patch(
            route,
            {"offering_name": "new"},
            format="json",
            HTTP_IF_MATCH=tag,
            HTTP_X_MDC_IF_MATCH=v1_tag,
            **_HEADERS,
        )
        self.assertEqual(response.status_code, 400, response.json())
        self.assertEqual(before, (self._counts(), self._revision()))
        self._patch(route, {"offering_name": "new"}, tag)
        self._patch(route, {"offering_name": "lost update"}, tag, status=412)
        self._delete(route, tag, status=412)
        self.assertEqual(self._get(route).json()["offering_name"], "new")
        with override_settings(MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=False):
            provider = f"/api/providers/{data['provider_id']}"
            self._patch(
                provider,
                {"status": "archived"},
                self._get(provider)["ETag"],
                status=403,
            )
        self.assertEqual(self.client.get(route, **_V2).status_code, 401)

    def test_pending_real_fuseki_rejection_recovery_and_precommit_rollback(self):
        data = _example("spur_gear")
        disconnected = _example("worm_gear")
        with override_settings(MDC_CATALOG_AUTO_SYNC_ENABLED=False):
            blocked = self.client.post(
                _PUBLICATION, disconnected, format="json", **_HEADERS
            )
        self.assertEqual(blocked.status_code, 503)
        self.assertEqual(blocked.json()["status"], "failed")
        self.assertEqual(self._counts(), (0, 0, 0, 0, 0))
        self.assertIsNone(self._revision())

        with patch(
            "apps.providers.provider_lifecycle_write_service._create_sync_event",
            side_effect=DatabaseError,
        ):
            failed = self.client.post(
                _PUBLICATION, disconnected, format="json", **_HEADERS
            )
        self.assertEqual(failed.status_code, 503)
        self.assertEqual(failed.json()["status"], "failed")
        self.assertEqual(self._counts(), (0, 0, 0, 0, 0))
        self.assertIsNone(self._revision())

        with override_settings(
            SERVICE_DISCOVERY_FUSEKI_PASSWORD="incorrect-task20b-password"
        ):
            pending = self.client.post(_PUBLICATION, data, format="json", **_HEADERS)
        self.assertEqual(pending.status_code, 503, pending.json())
        self.assertEqual(
            pending.json(),
            json.loads(
                (
                    _EXAMPLES / "examples/responses/registration_503_committed.json"
                ).read_text()
            ),
        )
        self.assertTrue(
            Provider.objects.filter(provider_id=data["provider_id"]).exists()
        )
        self.assertFalse(self._visible("provider", data["provider_id"]))
        publication = ProviderPublication.objects.get()
        self.assertEqual(publication.status, ProviderPublication.Status.SYNC_FAILED)
        self.assertEqual(
            publication.sync_events.filter(
                status=CatalogueSyncEvent.Status.FAILED
            ).count(),
            2,
        )
        log = StringIO()
        call_command("sync_service_discovery_catalogue", stdout=log)
        publication.refresh_from_db()
        self.assertEqual(publication.status, ProviderPublication.Status.SYNCED)
        self.assertEqual(ProviderPublication.objects.count(), 1)
        self.assertTrue(self._visible("provider", data["provider_id"]))
        self.assertEqual(verify_current_catalogue_visibility(), self._revision())

        provider_path = f"/api/providers/{data['provider_id']}"
        self.assertEqual(self._v1_search()["result_count"], 1)
        prior = self._revision()
        with override_settings(
            SERVICE_DISCOVERY_FUSEKI_PASSWORD="incorrect-task20b-password"
        ):
            pending = self._delete(
                provider_path, self._get(provider_path)["ETag"], status=503
            )
        self.assertEqual(pending.json()["status"], "publication_pending")
        self.assertEqual(prior, self._revision())
        self.assertFalse(
            Provider.objects.filter(provider_id=data["provider_id"]).exists()
        )
        with self.assertRaises(CatalogueSyncVisibilityError):
            verify_current_catalogue_visibility()
        self.assertEqual(
            self._v1_search(status=503)["error"]["code"],
            "service_discovery_search_unavailable",
        )
        call_command("sync_service_discovery_catalogue", stdout=log)
        self.assertFalse(self._visible("provider", data["provider_id"]))
        self.assertNotEqual(prior, verify_current_catalogue_visibility())
        self.assertEqual(ProviderPublication.objects.count(), 2)
        self.assertEqual(self._v1_search()["result_count"], 0)
        print(
            "20B evidence: real Fuseki credential rejection, stale revision refusal and outbox recovery verified for registration and deletion."
        )

    def _v1_search(self, *, status=200):
        response = self.client.post(
            "/api/service-discovery/search",
            {
                "request_id": "task20b_fixture",
                "consumer_id": "task20b_fixture",
                "service_category": "precision_gears",
                "part_family": "gear",
                "part_type": "spur_gear",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status, response.json())
        return response.json()

    def test_minimal_identity_and_fixed_vocab_mapping(self):
        data = {
            "provider_id": "task20b_minimal",
            "provider_name": "Task 20B fixture",
            "country": "Finland",
            "offerings": [
                {
                    "offering_name": "Plain shaft",
                    "service_category": "precision_shafts",
                    "part_family": "shaft",
                    "supported_part_types": [{"part_type": "plain_shaft"}],
                }
            ],
        }
        receipt = self._register(data=data).json()
        self.assertEqual(receipt["offering_ids"], ["task20b_minimal_precision_shafts"])
        provider = f"/api/providers/{data['provider_id']}"
        tag = self._get(provider)["ETag"]
        extra = deepcopy(data["offerings"][0])
        extra["offering_name"] = "Second shaft"
        extra["generic_capabilities"] = {
            "processes": [{"process": "heat_treatment"}, {"process": "inspection"}]
        }
        result = self.client.post(
            f"{provider}/offerings", extra, format="json", **_HEADERS
        )
        self.assertEqual(result.status_code, 201, result.json())
        self.assertNotEqual(self._get(provider)["ETag"], tag)
        identity = result.json()["offering_id"]
        self.assertTrue(self._visible("offering", identity))
        for process in ("heat_treatment", "inspection"):
            evidence = self._query(f"""
                ASK {{
                    ?offer <{MDC.offeringId}> {json.dumps(identity)}; <{MDC.hasProcessEvidence}> ?record .
                    ?record <{MDC.processCode}> {json.dumps(process)} .
                }}
            """)
            self.assertTrue(evidence["boolean"])
        self.assertEqual(verify_current_catalogue_visibility(), self._revision())

    def test_real_postgresql_competing_writers_and_update_delete(self):
        data = _example("spur_gear")
        self._register(data=data)
        route = f"/api/offerings/{data['offerings'][0]['offering_id']}"
        self.assertTrue(connection.features.has_select_for_update)

        def compete(operations):
            token = self._get(route)["ETag"]
            barrier = Barrier(2)

            def worker(operation, name):
                close_old_connections()
                try:
                    api = APIClient()
                    barrier.wait(timeout=10)
                    headers = {**_HEADERS, "HTTP_X_MDC_IF_MATCH": token}
                    result = (
                        api.patch(
                            route, {"offering_name": name}, format="json", **headers
                        )
                        if operation == "patch"
                        else api.delete(route, **headers)
                    )
                    return result.status_code, result.json()
                finally:
                    connection.close()

            with ThreadPoolExecutor(max_workers=2) as pool:
                a = pool.submit(worker, operations[0], "Concurrent first")
                b = pool.submit(worker, operations[1], "Concurrent second")
                return [a.result(timeout=30), b.result(timeout=30)]

        results = compete(("patch", "patch"))
        self.assertEqual(sorted(status for status, _ in results), [200, 412], results)
        results = compete(("patch", "delete"))
        self.assertIn(
            sorted(status for status, _ in results), ([200, 404], [200, 412]), results
        )
        self.assertEqual(ProviderPublication.objects.count(), 3)
        self.assertEqual(verify_current_catalogue_visibility(), self._revision())
        print(
            "20B evidence: PostgreSQL competing PATCH/PATCH and PATCH/DELETE each committed exactly one write."
        )

    def test_legacy_read_omits_unknowns_and_patch_preserves_hidden_declarations(self):
        records = load_service_discovery_providers()
        curated = [
            record
            for record in records
            if record["provider"]["provider_id"]
            in {"tasowheel", "precipart", "demo_metal_works"}
        ]
        self.assertGreaterEqual(len(curated), 2)
        import_service_discovery_provider_records(curated)
        tasowheel = self._get("/api/providers/tasowheel").json()
        shaft_id = next(
            item["offering_id"]
            for item in tasowheel["offerings"]
            if item["part_family"] == "shaft"
        )
        path = f"/api/offerings/{shaft_id}"
        record = Offering.objects.get(offering_id=shaft_id)
        public = self._get(path).json()
        self.assertEqual(public["family_capabilities"]["length_mm"], {"max": 500})
        for key in ("weight_kg", "lead_time_weeks", "surface_finish_ra_um"):
            self.assertNotIn(key, public.get("generic_capabilities", {}))
        before = deepcopy(record.generic_capabilities)
        self._patch(
            path, {"offering_name": "Legacy shaft fixture"}, self._get(path)["ETag"]
        )
        record.refresh_from_db()
        self.assertEqual(before, record.generic_capabilities)
        precipart = self._get("/api/providers/precipart").json()
        for row in precipart["offerings"]:
            getter = self._get(f"/api/offerings/{row['offering_id']}").json()
            self.assertNotIn(
                {"part_type": "crown_gear"}, getter["supported_part_types"]
            )
