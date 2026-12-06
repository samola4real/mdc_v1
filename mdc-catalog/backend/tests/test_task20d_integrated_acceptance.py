"""Task 20D continuous lifecycle, failure recovery and contract acceptance."""

import json
import os
from copy import deepcopy
from io import StringIO
from unittest import skipUnless

import requests
import yaml
from django.conf import settings
from django.core.management import call_command
from django.db import connection
from django.test import SimpleTestCase, TransactionTestCase, override_settings
from django.urls import resolve
from jsonschema import Draft202012Validator
from rdflib import Graph
from rdflib.compare import graph_diff, isomorphic
from rest_framework.test import APIClient

from apps.api.contract_negotiation import _AVAILABLE_V2_OPERATIONS
from apps.api.public_contract import build_public_service_discovery_v2
from apps.ontology.service_discovery_rdf_generator import build_service_discovery_graph
from apps.providers.catalogue_sync_service import (
    CATALOGUE_STATE_SUBJECT,
    verify_current_catalogue_visibility,
)
from apps.providers.models import CatalogueSyncEvent, Offering, Provider, ProviderPublication
from apps.providers.service_discovery_db_repository import load_service_discovery_providers_from_db
from apps.search.service_discovery_local_matcher import search_service_discovery_catalog
from apps.search.service_discovery_matching_alignment import (
    search_service_discovery_catalog_via_fuseki,
    search_service_discovery_catalog_via_local_rdf,
)
from tests.test_task20b_v2_lifecycle import _CONTRACT, _EXAMPLES, _example, _schema
from tests.test_task20c_v2_discovery import _canonical, _classification, _fixture, _search_example

_BASE = "http://mdc20d-fuseki:3030/mdc_task20d"
_QUERY = _BASE + "/sparql"
_GRAPH = _BASE + "/data?default"
_SEARCH = "/api/service-discovery/search"
_PUBLICATION = "/api/provider-publication"
_VALIDATION = _PUBLICATION + "/validation"
_VERSION = {"HTTP_X_MDC_CONTRACT_VERSION": "2.0"}
_TRUSTED = {
    **_VERSION,
    "HTTP_AUTHORIZATION": "Bearer isolated-task20d-service",
    "HTTP_X_MDC_ACTOR_ID": "task20d_fixture_actor",
}


class Task20DContractTests(SimpleTestCase):
    def test_openapi_routes_components_and_embedded_examples(self):
        spec = yaml.safe_load((_EXAMPLES / "03_OpenAPI_v2.0.yaml").read_text(encoding="utf-8"))
        self.assertEqual(spec["components"]["schemas"], _CONTRACT["components"]["schemas"])
        for schema in spec["components"]["schemas"].values():
            Draft202012Validator.check_schema(schema)

        documented = set()
        example_count = 0
        for path, operations in spec["paths"].items():
            match = resolve(path.replace("{provider_id}", "fixture").replace("{offering_id}", "fixture"))
            for method, operation in operations.items():
                self.assertIn(method, match.func.cls.http_method_names)
                documented.add((match.url_name, method.upper()))
                with self.subTest(path=path, method=method):
                    scopes = [*operation["responses"].values()]
                    if "requestBody" in operation:
                        scopes.append(operation["requestBody"])
                    for scope in scopes:
                        media = scope.get("content", {}).get("application/json")
                        if not media:
                            continue
                        validator = Draft202012Validator({
                            **media["schema"], "components": spec["components"],
                        })
                        examples = [media["example"]] if "example" in media else []
                        examples.extend(item["value"] for item in media.get("examples", {}).values())
                        for example in examples:
                            validator.validate(example)
                            example_count += 1
        self.assertEqual(documented, _AVAILABLE_V2_OPERATIONS)
        self.assertGreaterEqual(example_count, 20)
        print(f"20D OpenAPI: {len(documented)} operations; {example_count} embedded examples", flush=True)


@skipUnless(os.getenv("MDC_TEST20D_REAL") == "1", "Requires Task 20D-owned PostgreSQL and Fuseki")
@override_settings(
    MDC_API_V2_ENABLED=True,
    MDC_PROVIDER_PUBLICATION_ENABLED=True,
    MDC_PROVIDER_VALIDATION_ENABLED=True,
    MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN="isolated-task20d-service",
    MDC_PROVIDER_CONCURRENCY_REQUIRED=True,
    MDC_CATALOG_AUTO_SYNC_ENABLED=True,
    MDC_CATALOG_SYNC_ENABLED=True,
    SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=_QUERY,
    SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=_GRAPH,
)
class Task20DIntegratedAcceptanceTests(TransactionTestCase):
    def setUp(self):
        self.assertEqual(connection.vendor, "postgresql")
        self.assertEqual(connection.settings_dict["HOST"], "mdc20b-postgres")
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            self.assertEqual(cursor.fetchone(), ("test_mdc20b",))
        self.assertEqual(settings.SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT, _QUERY)
        self.assertEqual(settings.SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT, _GRAPH)
        self.auth = (
            settings.SERVICE_DISCOVERY_FUSEKI_USERNAME,
            settings.SERVICE_DISCOVERY_FUSEKI_PASSWORD,
        )
        self.assertTrue(all(self.auth))
        self.session = requests.Session()
        self.session.trust_env = False
        self.addCleanup(self.session.close)
        self._empty_graph()
        self.addCleanup(self._empty_graph)
        self.client = APIClient()
        self.revisions = []

    def _empty_graph(self):
        self.session.put(
            _GRAPH, data=b"", auth=self.auth, headers={"Content-Type": "text/turtle"}, timeout=10,
        ).raise_for_status()

    def _remote_graph(self):
        response = self.session.get(
            _GRAPH, auth=self.auth, headers={"Accept": "text/turtle"}, timeout=10,
        )
        response.raise_for_status()
        return Graph().parse(data=response.content, format="turtle")

    def _post(self, path, body, status, schema, *, headers=None):
        response = self.client.post(
            path, body, format="json", **(_TRUSTED if headers is None else headers),
        )
        self.assertEqual(response.status_code, status, response.json())
        if schema:
            _schema(schema).validate(response.json())
        return response

    def _change(self, method, path, body=None, *, status=200, schema=None):
        read = self.client.get(path, **_TRUSTED)
        self.assertEqual(read.status_code, 200, read.json())
        headers = {**_TRUSTED, "HTTP_X_MDC_IF_MATCH": read["ETag"]}
        response = getattr(self.client, method)(path, body, format="json", **headers)
        self.assertEqual(response.status_code, status, response.json())
        if schema:
            _schema(schema).validate(response.json())
        if method == "patch" and status == 200:
            self.assertNotEqual(response["ETag"], read["ETag"])
        return response

    def _expected(self, request, *results):
        return {
            "contract_version": "2.0",
            "request_id": request["request_id"],
            **{field: request[field] for field in ("service_category", "part_family", "part_type")},
            "result_count": len(results),
            "results": list(results),
        }

    def _check(self, request, *results):
        expected = self._expected(request, *results)
        records = load_service_discovery_providers_from_db()
        graph = build_service_discovery_graph(records)
        canonical = _canonical(request)
        remote = self._remote_graph()
        remote.remove((CATALOGUE_STATE_SUBJECT, None, None))
        if not isomorphic(graph, remote):
            _, missing, extra = graph_diff(graph, remote)
            self.fail(f"Fuseki evidence differs: missing={sorted(missing)[:4]}, extra={sorted(extra)[:4]}")
        for actual in (
            search_service_discovery_catalog(canonical, provider_records=records),
            search_service_discovery_catalog_via_local_rdf(canonical, graph=graph),
            search_service_discovery_catalog_via_fuseki(canonical, endpoint=_QUERY),
        ):
            self.assertEqual(build_public_service_discovery_v2(actual, canonical), expected)
        response = self._post(_SEARCH, request, 200, "SearchResponse", headers=_VERSION)
        self.assertEqual(response.json(), expected)
        return response

    def _checkpoint(self, label, request, *results):
        revision = verify_current_catalogue_visibility(require_v2_projection=True)
        self.assertNotIn(revision, self.revisions)
        self.revisions.append(revision)
        self._check(request, *results)
        self.assertEqual(verify_current_catalogue_visibility(require_v2_projection=True), revision)
        print(f"20D {label}: {revision}; {[row['offering_id'] for row in results]}", flush=True)

    def test_multi_offering_publication_edit_and_permanent_lifecycle(self):
        owner = "task20d_geometry"
        primary, sibling, added = (f"{owner}_{suffix}" for suffix in ("a", "b", "c"))
        provider_path = f"/api/providers/{owner}"
        primary_path = f"/api/offerings/{primary}"
        sibling_path = f"/api/offerings/{sibling}"
        body = _example("bracket")
        body.update(provider_id=owner, provider_name="Task 20D geometry")
        first = body["offerings"][0]
        first["offering_id"] = primary
        first["part_type_capabilities"]["bracket"].pop("number_of_holes")
        second = deepcopy(first)
        second.update(offering_id=sibling, offering_name="Titanium bracket")
        second["generic_capabilities"]["materials"] = [{"material": "titanium"}]
        second["generic_capabilities"]["surface_finish_ra_um"] = {"min": 3.2, "max": 6.3}
        body["offerings"].append(second)
        counts = (Provider.objects.count(), Offering.objects.count(), CatalogueSyncEvent.objects.count())
        self._post(_VALIDATION, body, 200, "ValidationSuccess")
        self.assertEqual(counts, (Provider.objects.count(), Offering.objects.count(), CatalogueSyncEvent.objects.count()))
        registered = self._post(_PUBLICATION, body, 201, "RegistrationReceipt")
        self.assertEqual(registered.json()["offering_ids"], [primary, sibling])
        self.assertEqual(list(Offering.objects.order_by("offering_id").values_list("offering_id", flat=True)), [primary, sibling])

        classification = _classification("bracket")
        exact = _search_example("bracket")
        option = _fixture("consumer/bracket_response.json")["results"][0]
        option.update(provider_id=owner, provider_name=body["provider_name"], offering_id=primary)
        option["part_type_capabilities"]["bracket"].pop("number_of_holes")
        second_option = deepcopy(option)
        second_option.update(offering_id=sibling, offering_name=second["offering_name"])
        for field in ("materials", "surface_finish_ra_um"):
            second_option["generic_capabilities"][field] = second["generic_capabilities"][field]
        self._checkpoint("register-two", classification, option, second_option)
        self._check(exact)
        pooled = deepcopy(classification)
        pooled["requirements"] = {"generic_requirements": {
            "materials": ["titanium"], "surface_finish_ra_um": {"max": 0.8},
        }}
        self._check(pooled)
        unchanged = Offering.objects.get(offering_id=primary).part_type_capabilities["bracket"]["horizontal_flange_length_mm"]

        self._change("patch", provider_path, {
            "provider_name": "Task 20D revised geometry",
            "certifications": [{"code": "ISO9001_2015"}],
            "custom_provider_fields": {"internal_note": "Task-only provider note"},
        }, schema="ProviderReceipt")
        for item in (option, second_option):
            item.update(provider_name="Task 20D revised geometry", certifications=[{"code": "ISO9001_2015"}])
        canonical_owner = Provider.objects.get(provider_id=owner)
        self.assertEqual(canonical_owner.custom_provider_fields["internal_note"], "Task-only provider note")
        self.assertEqual(list(canonical_owner.certifications.values_list("code", flat=True)), ["ISO9001_2015"])
        self._checkpoint("provider-edit", classification, option, second_option)
        patched = {
            "offering_name": "Task 20D revised bracket",
            "part_type_capabilities": {"bracket": {
                "number_of_holes": {"min": 0, "max": 4},
                "bounding_box_mm": {"length_mm": {"min": 20, "max": 400}},
            }},
            "custom_offering_fields": {
                "production_mode": "Small series", "other_service_information": "Internal feasibility note",
            },
        }
        self._change("patch", primary_path, patched, schema="OfferingReceipt")
        option["offering_name"] = patched["offering_name"]
        expected_bracket = option["part_type_capabilities"]["bracket"]
        expected_bracket["number_of_holes"] = {"min": 0, "max": 4}
        expected_bracket["bounding_box_mm"]["length_mm"] = {"min": 20, "max": 400}
        option["custom_offering_fields"]["production_mode"] = "Small series"
        persisted = Offering.objects.get(offering_id=primary)
        self.assertEqual(persisted.custom_offering_fields["other_service_information"], "Internal feasibility note")
        self.assertEqual(persisted.part_type_capabilities["bracket"]["horizontal_flange_length_mm"], unchanged)
        self._checkpoint("first-offering-edit", exact, option)

        self._change("patch", sibling_path, {"generic_capabilities": {
            "materials": [{"material": "steel", "available_grades": []}],
            "surface_finish_ra_um": {"min": 0.4, "max": 1.6},
        }}, schema="OfferingReceipt")
        second_option["generic_capabilities"]["materials"] = [{"material": "steel"}]
        second_option["generic_capabilities"]["surface_finish_ra_um"] = {"min": 0.4, "max": 1.6}
        self._checkpoint("second-offering-edit", classification, option, second_option)
        third = deepcopy(first)
        third.update(offering_id=added, offering_name="Task 20D added bracket")
        self._post(provider_path + "/offerings", third, 201, "OfferingReceipt")
        third_option = deepcopy(_fixture("consumer/bracket_response.json")["results"][0])
        third_option.update(
            provider_id=owner, provider_name=option["provider_name"], certifications=option["certifications"],
            offering_id=added, offering_name=third["offering_name"],
        )
        third_option["part_type_capabilities"]["bracket"].pop("number_of_holes")
        self._checkpoint("add-offering", classification, option, second_option, third_option)

        self._change("patch", primary_path, {"part_type_capabilities": {"bracket": {
            "bounding_box_mm": {"width_mm": None},
        }}}, schema="OfferingReceipt")
        del expected_bracket["bounding_box_mm"]["width_mm"]
        self.assertNotIn("width_mm", Offering.objects.get(offering_id=primary).part_type_capabilities["bracket"]["bounding_box_mm"])
        self._checkpoint("remove-width", classification, option, second_option, third_option)
        self._check(exact)
        self._change("patch", primary_path, {"is_active": False}, schema="OfferingReceipt")
        self.assertFalse(Offering.objects.get(offering_id=primary).is_active)
        self._checkpoint("deactivate", classification, second_option, third_option)
        self._change("patch", primary_path, {"is_active": True}, schema="OfferingReceipt")
        self.assertTrue(Offering.objects.get(offering_id=primary).is_active)
        self._checkpoint("reactivate", classification, option, second_option, third_option)
        self._check(exact)

        self._change("patch", provider_path, {"status": "suspended"}, schema="ProviderReceipt")
        self.assertEqual(Provider.objects.get(provider_id=owner).status, Provider.Status.SUSPENDED)
        self._checkpoint("suspend", classification)
        self._change("patch", provider_path, {"status": "active"}, schema="ProviderReceipt")
        self.assertEqual(Provider.objects.get(provider_id=owner).status, Provider.Status.ACTIVE)
        self._checkpoint("restore", classification, option, second_option, third_option)

        self._change("delete", sibling_path, schema="OfferingReceipt")
        self.assertFalse(Offering.objects.filter(offering_id=sibling).exists())
        self.assertEqual(self.client.get(sibling_path, **_TRUSTED).status_code, 404)
        self._checkpoint("delete-offering", classification, option, third_option)
        self._change("delete", provider_path, schema="ProviderReceipt")
        self.assertFalse(Provider.objects.filter(provider_id=owner).exists())
        self.assertFalse(Offering.objects.filter(provider__provider_id=owner).exists())
        self.assertEqual(self.client.get(provider_path, **_TRUSTED).status_code, 404)
        self.assertNotIn("Internal feasibility note", json.dumps(list(
            ProviderPublication.objects.values_list("submitted_payload", flat=True)
        )))
        self._checkpoint("delete-provider", classification)

    def test_committed_transport_failure_refuses_populated_and_empty_search_until_recovery(self):
        data = _example("spur_gear")
        self._post(_PUBLICATION, data, 201, "RegistrationReceipt")
        request = _search_example("spur_gear")
        result = _fixture("consumer/spur_gear_response.json")["results"][0]
        self._checkpoint("before-outage", request, result)
        previous = self._remote_graph()
        empty = _classification("crown_gear")
        self._check(empty)
        original = settings.SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT
        with override_settings(
            SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=original.replace(":3030", ":1"),
            SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=_QUERY.replace(":3030", ":1"),
        ):
            response = self._change(
                "patch", "/api/providers/example_spur_gear",
                {"provider_name": "Committed during outage"}, status=503, schema="ProviderReceiptPending",
            )
        self.assertEqual(response.json()["provider_id"], "example_spur_gear")
        self.assertEqual(response.json()["status"], "publication_pending")
        self.assertEqual(response.json()["error"]["code"], "catalogue_publication_incomplete")
        self.assertTrue(isomorphic(previous, self._remote_graph()))
        self.assertEqual(Provider.objects.get(provider_id="example_spur_gear").provider_name, "Committed during outage")
        for payload in (request, empty):
            failure = self._post(_SEARCH, payload, 503, "SearchFailure", headers=_VERSION).json()
            self.assertEqual(failure, {**_fixture("responses/search_503.json"), "request_id": payload["request_id"]})
        publications = set(ProviderPublication.objects.values_list("pk", flat=True))
        event = CatalogueSyncEvent.objects.get(status=CatalogueSyncEvent.Status.FAILED)
        self.assertEqual(event.attempt_count, 1)
        call_command("sync_service_discovery_catalogue", stdout=StringIO())
        event.refresh_from_db()
        self.assertEqual(event.status, CatalogueSyncEvent.Status.SUCCEEDED)
        self.assertEqual(event.attempt_count, 2)
        result["provider_name"] = "Committed during outage"
        self._checkpoint("after-recovery", request, result)
        self._check(empty)
        call_command("sync_service_discovery_catalogue", stdout=StringIO())
        event.refresh_from_db()
        self.assertEqual(event.attempt_count, 2)
        self.assertEqual(set(ProviderPublication.objects.values_list("pk", flat=True)), publications)

    @override_settings(CORS_ALLOWED_ORIGINS=["https://marketplace.example.invalid"])
    def test_trusted_boundary_cors_contract_switch_and_rejected_writes_are_non_mutating(self):
        body = _example("spur_gear")
        self._post(_PUBLICATION, body, 201, "RegistrationReceipt")
        path = "/api/providers/example_spur_gear"
        read = self.client.get(path, HTTP_ORIGIN="https://marketplace.example.invalid", **_TRUSTED)
        self.assertEqual(read.status_code, 200, read.json())
        self.assertIn("etag", read["Access-Control-Expose-Headers"].lower())
        preflight = self.client.options(
            path, HTTP_ORIGIN="https://marketplace.example.invalid",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="PATCH",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="authorization,x-mdc-actor-id,x-mdc-contract-version,x-mdc-if-match",
        )
        self.assertEqual(preflight.status_code, 200)
        for header in ("x-mdc-actor-id", "x-mdc-contract-version", "x-mdc-if-match"):
            self.assertIn(header, preflight["Access-Control-Allow-Headers"].lower())
        self.assertEqual(self.client.get(path, **_VERSION).status_code, 401)
        revision = verify_current_catalogue_visibility(require_v2_projection=True)
        original_graph = self._remote_graph()
        counts = (ProviderPublication.objects.count(), CatalogueSyncEvent.objects.count())
        current = {**_TRUSTED, "HTTP_X_MDC_IF_MATCH": read["ETag"]}
        # Validation describes the payload only. Identity conflicts belong to writes.
        self._post(_VALIDATION, body, 200, "ValidationSuccess")
        duplicate = self._post(_PUBLICATION, body, 409, "Failure")
        self.assertEqual(duplicate.json()["error"]["code"], "provider_already_exists")
        for headers, status, code in (
            (_VERSION, 401, "trusted_lifecycle_auth_required"),
            ({key: value for key, value in current.items() if key != "HTTP_X_MDC_ACTOR_ID"}, 400,
             "actor_attribution_required"),
            (_TRUSTED, 428, "concurrency_precondition_required"),
            ({**current, "HTTP_X_MDC_IF_MATCH": '"stale"'}, 412, "provider_precondition_failed"),
        ):
            response = self.client.patch(path, {"provider_name": "Rejected"}, format="json", **headers)
            self.assertEqual(response.status_code, status, response.json())
            self.assertEqual(response.json()["error"]["code"], code)
        for invalid in (
            {"provider_id": "changed_owner"},
            {"provider_name": None},
            {"certifications": [{"code": "uncontrolled"}]},
        ):
            response = self.client.patch(path, invalid, format="json", **current)
            self.assertEqual(response.status_code, 400, response.json())
            _schema("Failure").validate(response.json())
        foreign = _example("spur_gear")["offerings"][0]
        foreign["offering_id"] = "different_owner_bracket"
        self._post(path + "/offerings", foreign, 400, "Failure")
        with override_settings(MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=False):
            response = self.client.patch(path, {"status": "suspended"}, format="json", **current)
        self.assertEqual(response.status_code, 403, response.json())

        request = _search_example("spur_gear")
        expected = _fixture("consumer/spur_gear_response.json")
        self.assertEqual(self._post(_SEARCH, request, 200, "SearchResponse", headers={}).json(), expected)
        v1 = {
            **_classification("spur_gear"),
            "requirements": {"part_family_specifications": {"module": {"exact": 4}}},
        }
        del v1["contract_version"]
        omitted = self._post(_SEARCH, v1, 200, None, headers={}).json()
        explicit = self._post(_SEARCH, v1, 200, None, headers={"HTTP_X_MDC_CONTRACT_VERSION": "1.0"})
        self.assertEqual(explicit.json(), omitted)
        self.assertEqual(omitted["contract_version"], "1.0")
        with override_settings(MDC_API_V2_ENABLED=False):
            self._post(_SEARCH, request, 400, None, headers=_VERSION)
            self.assertEqual(self._post(_SEARCH, v1, 200, None, headers={}).json(), omitted)
        self.assertEqual(verify_current_catalogue_visibility(require_v2_projection=True), revision)
        self.assertEqual((ProviderPublication.objects.count(), CatalogueSyncEvent.objects.count()), counts)
        self.assertTrue(isomorphic(original_graph, self._remote_graph()))
