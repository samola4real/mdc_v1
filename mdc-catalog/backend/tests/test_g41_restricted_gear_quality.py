"""G4.1-R1 public v2 scope and isolated authoritative read parity."""

import json
import os
from copy import deepcopy
from unittest import skipUnless
from urllib.parse import urlsplit

import requests
from django.conf import settings
from django.db import connection
from django.test import SimpleTestCase, TransactionTestCase, override_settings
from django.utils.http import parse_etags
from rdflib import Graph
from rdflib.compare import isomorphic
from rest_framework.test import APIClient

from apps.providers import models
from apps.providers.catalogue_sync_service import verify_current_catalogue_visibility
from tests.test_task20b_v2_lifecycle import (
    _CREDENTIALS,
    _EXAMPLES,
    _HEADERS,
    _PUBLICATION,
    _VALIDATION,
    _V2,
    _example,
    _schema,
)
from tests.test_task20c_v2_discovery import _fixture, _search_example

_SEARCH = "/api/service-discovery/search"
_FILTERS = "/api/catalog/filters"
_ISOLATED_FUSEKI = os.getenv("MDC_G41_TEST_FUSEKI", "")


def _restricted_example(name):
    path = _EXAMPLES / "revisions" / "G41-R1" / "examples" / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))


@override_settings(
    MDC_API_V2_ENABLED=True,
    MDC_API_V2_RESTRICT_GEAR_QUALITY=True,
    MDC_PROVIDER_VALIDATION_ENABLED=True,
    MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN="isolated-task20b-test",
    MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=True,
)
class RestrictedScopeTests(SimpleTestCase):
    def setUp(self):
        self.api = APIClient()

    def test_filters_preserve_shape_and_references(self):
        with override_settings(MDC_API_V2_RESTRICT_GEAR_QUALITY=False):
            full = self.api.get(_FILTERS, **_V2).json()
            legacy = self.api.get(_FILTERS).json()
        response = self.api.get(_FILTERS, **_V2)
        self.assertEqual(response.status_code, 200)
        self.assertIn("X-MDC-Contract-Version", response["Vary"])
        restricted = response.json()
        _schema("Filters").validate(restricted)
        fixture = _restricted_example("filters_scope_fragment")
        self.assertEqual(
            {key: restricted[key] for key in fixture if key != "family_profiles"},
            {key: value for key, value in fixture.items() if key != "family_profiles"},
        )
        self.assertEqual(restricted["family_profiles"]["gear"], fixture["family_profiles"]["gear"])
        self.assertNotIn("gear_quality", restricted["field_definitions"])
        self.assertEqual(full, _fixture("filters/response.json"))
        for key in ("family_profiles", "part_type_profiles"):
            for profile in full[key].values():
                profile["fields"] = [field for field in profile["fields"] if field != "gear_quality"]
        full["field_definitions"].pop("gear_quality")
        full.update(registry_version=fixture["registry_version"], gear_quality_standards=[])
        self.assertEqual(full, restricted)
        self.assertEqual(self.api.get(_FILTERS).json(), legacy)
        with override_settings(MDC_API_V2_ENABLED=False):
            self.assertEqual(self.api.get(_FILTERS, **_V2).status_code, 400)

    def test_quality_requests_fail_before_discovery_or_validation(self):
        for path, factory, error_name, auth in (
            (_SEARCH, lambda: _search_example("spur_gear"), "search_400", {}),
            (_VALIDATION, lambda: _example("spur_gear"), "validation_400", _CREDENTIALS),
        ):
            for header in (False, True):
                with self.subTest(path=path, header=header):
                    data = factory()
                    kwargs = dict(auth)
                    if header:
                        data.pop("contract_version")
                        kwargs.update(_V2)
                    result = self.api.post(path, data, format="json", **kwargs)
                    self.assertEqual(result.status_code, 400)
                    self.assertEqual(result.json(), _restricted_example(error_name))
                    schema = "SearchFailure" if path == _SEARCH else "ValidationFailure"
                    _schema(schema).validate(result.json())

    def test_malformed_requests_and_trusted_boundary(self):
        for path in (_SEARCH, _VALIDATION):
            result = self.api.post(path, [], format="json", **_HEADERS)
            self.assertEqual(result.status_code, 400)
        provider = _example("spur_gear")
        provider["offerings"][0]["family_capabilities"].pop("gear_quality")
        denied = self.api.post(_VALIDATION, provider, format="json", **_V2)
        self.assertEqual(denied.status_code, 401)
        valid = self.api.post(_VALIDATION, provider, format="json", **_HEADERS)
        self.assertEqual(valid.status_code, 200)
        self.assertTrue(valid.json()["valid"])
        with override_settings(MDC_API_V2_RESTRICT_GEAR_QUALITY=False):
            result = self.api.post(_VALIDATION, _example("spur_gear"), format="json", **_HEADERS)
            self.assertEqual(result.status_code, 200)

    def test_disabled_publication_and_restricted_v1_routes_stay_disabled(self):
        paths = {
            _PUBLICATION: ("post",),
            "/api/providers/example_spur_gear": ("patch", "delete"),
            "/api/providers/example_spur_gear/offerings": ("post",),
            "/api/offerings/example_spur_gear_manufacturing": ("patch", "delete"),
        }
        for flag in (False, True):
            with override_settings(MDC_PROVIDER_PUBLICATION_ENABLED=flag):
                for version in (("1.0",) if flag else ("1.0", "2.0")):
                    for path, methods in paths.items():
                        for method in methods:
                            with self.subTest(version=version, method=method, path=path, flag=flag):
                                result = getattr(self.api, method)(
                                    path, {}, format="json", **_CREDENTIALS,
                                    HTTP_X_MDC_CONTRACT_VERSION=version,
                                )
                                self.assertEqual(result.status_code, 403)
                                self.assertEqual(result.json()["error"]["code"], "provider_publication_disabled")


@skipUnless(_ISOLATED_FUSEKI, "Requires fresh loopback-only G4.1-R1 PostgreSQL and Fuseki")
@override_settings(
    MDC_API_V2_ENABLED=True,
    MDC_PROVIDER_PUBLICATION_ENABLED=False,
    MDC_PROVIDER_VALIDATION_ENABLED=True,
    MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN="isolated-task20b-test",
    MDC_CATALOG_AUTO_SYNC_ENABLED=True,
    MDC_CATALOG_SYNC_ENABLED=True,
    SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=f"{_ISOLATED_FUSEKI}/sparql",
    SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=f"{_ISOLATED_FUSEKI}/data?default",
)
class RestrictedAuthoritativeReadTests(TransactionTestCase):
    def _snapshot(self):
        tables = (
            models.Provider, models.Offering, models.ProviderCertification,
            models.ProviderPublication, models.CatalogueSyncEvent, models.CatalogueSyncLease,
        )
        return [list(model.objects.order_by("pk").values()) for model in tables]

    def _graph(self, auth):
        response = requests.get(
            settings.SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT,
            auth=auth, headers={"Accept": "text/turtle"}, timeout=10,
        )
        response.raise_for_status()
        return Graph().parse(data=response.text, format="turtle")

    def test_matching_reads_and_write_barriers_preserve_catalogue_and_graph(self):
        self.assertEqual(connection.vendor, "postgresql")
        self.assertEqual(connection.settings_dict["HOST"], "127.0.0.1")
        self.assertEqual(connection.settings_dict["NAME"], "test_mdc_g41_r1")
        endpoint = urlsplit(_ISOLATED_FUSEKI)
        self.assertEqual(endpoint.scheme, "http")
        self.assertEqual(endpoint.hostname, "127.0.0.1")
        self.assertEqual(endpoint.path, "/mdc_g41_r1")
        self.assertIsNotNone(endpoint.port)
        self.assertFalse(endpoint.username or endpoint.query or endpoint.fragment)
        auth = (settings.SERVICE_DISCOVERY_FUSEKI_USERNAME, settings.SERVICE_DISCOVERY_FUSEKI_PASSWORD)
        self.assertTrue(all(auth))
        api = APIClient()
        with override_settings(MDC_PROVIDER_PUBLICATION_ENABLED=True, MDC_API_V2_RESTRICT_GEAR_QUALITY=False):
            registration = api.post(_PUBLICATION, _example("spur_gear"), format="json", **_HEADERS)
        self.assertEqual(registration.status_code, 201, registration.json())
        provider = f"/api/providers/{registration.json()['provider_id']}"
        offering = f"/api/offerings/{registration.json()['offering_ids'][0]}"
        paths = (provider, f"{provider}/offerings", offering)
        revision = verify_current_catalogue_visibility(require_v2_projection=True)
        before_db = self._snapshot()
        before_graph = self._graph(auth)
        ordinary = _search_example("spur_gear")
        ordinary["requirements"]["part_family_specifications"].pop("gear_quality")
        legacy_query = {
            "contract_version": "1.0", "request_id": "g41-r1-legacy", "consumer_id": "g41-test",
            "service_category": "precision_gears", "part_family": "gear", "part_type": "spur_gear",
            "requirements": {"part_family_specifications": {"module": {"exact": 4}}},
        }

        with override_settings(MDC_API_V2_RESTRICT_GEAR_QUALITY=False):
            full = api.post(_SEARCH, _search_example("spur_gear"), format="json", **_V2)
            self.assertEqual(full.status_code, 200)
            self.assertEqual(full.json(), _fixture("consumer/spur_gear_response.json"))
            full_ordinary = api.post(_SEARCH, ordinary, format="json", **_V2)
            self.assertEqual(full_ordinary.json(), full.json())
            full_details = [api.get(path, **_HEADERS) for path in paths]
            legacy = [api.get(path, **_CREDENTIALS) for path in paths]
            legacy_search = api.post(_SEARCH, legacy_query, format="json")
            self.assertEqual(legacy_search.status_code, 200)
            self.assertEqual(legacy_search.json()["result_count"], 1)

        with override_settings(
            MDC_API_V2_RESTRICT_GEAR_QUALITY=True, SERVICE_DISCOVERY_FUSEKI_USERNAME="",
            SERVICE_DISCOVERY_FUSEKI_PASSWORD="",
        ):
            filtered = api.post(_SEARCH, ordinary, format="json", **_V2)
            self.assertEqual(filtered.status_code, 200, filtered.json())
            self.assertEqual(filtered.json(), _restricted_example("spur_gear_response"))
            _schema("SearchResponse").validate(filtered.json())
            self.assertEqual(filtered["Cache-Control"], "no-store")
            self.assertEqual(
                api.post(_SEARCH, legacy_query, format="json").json(), legacy_search.json()
            )
            impossible = deepcopy(ordinary)
            impossible["requirements"]["part_family_specifications"]["module"] = {"exact": 100}
            zero = api.post(_SEARCH, impossible, format="json", **_V2)
            self.assertEqual((zero.status_code, zero.json()["results"]), (200, []))

            for index, path in enumerate(paths):
                with self.subTest(path=path):
                    response = api.get(path, **_HEADERS)
                    self.assertEqual(response.status_code, 200)
                    unrestricted = full_details[index].json()
                    if index == 1:
                        for item in unrestricted["offerings"]:
                            item["family_capabilities"].pop("gear_quality")
                    elif index == 2:
                        unrestricted["family_capabilities"].pop("gear_quality")
                    self.assertEqual(response.json(), unrestricted)
                    self.assertIn("X-MDC-Contract-Version", response["Vary"])
                    self.assertEqual(response["Cache-Control"], "private, no-store")
                    if "ETag" in response:
                        original = full_details[index]["ETag"]
                        self.assertRegex(response["ETag"], r'^"[0-9a-f]{64}"$')
                        self.assertEqual(parse_etags(response["ETag"]), [response["ETag"]])
                        self.assertNotEqual(response["ETag"], original)
                        self.assertNotEqual(response["ETag"], legacy[index]["ETag"])
                        self.assertEqual(api.get(path, **_HEADERS)["ETag"], response["ETag"])
                    v1 = api.get(path, **_CREDENTIALS)
                    self.assertEqual(v1.json(), legacy[index].json())
                    self.assertEqual(v1.get("ETag"), legacy[index].get("ETag"))
                    self.assertEqual(api.get(path, **_V2).status_code, 401)

            self.assertEqual(verify_current_catalogue_visibility(require_v2_projection=True), revision)

        self.assertEqual(self._snapshot(), before_db)
        self.assertTrue(isomorphic(self._graph(auth), before_graph))
