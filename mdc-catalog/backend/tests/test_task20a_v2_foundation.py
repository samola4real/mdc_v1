import json
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from django.db import connection
from django.test import SimpleTestCase, TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from jsonschema import Draft202012Validator
from rest_framework.test import APIClient
import yaml

from apps.api.public_contract import build_public_catalog_filters
from apps.api.publication_v2 import PublicationValidationError, normalize_publication_v2
from apps.providers.models import (
    CatalogueSyncEvent,
    CatalogueSyncLease,
    Offering,
    Provider,
    ProviderCertification,
    ProviderPublication,
)


_DOCS = Path(__file__).resolve().parents[2] / "docs" / "contracts_v2"
_MARKETPLACE = _DOCS / "Marketplace"
_FILTERS = "/api/catalog/filters"
_VALIDATION = "/api/provider-publication/validation"
_HEADER = {"HTTP_X_MDC_CONTRACT_VERSION": "2.0"}
_OPERATIONS = [
    ("get", _FILTERS),
    ("post", _VALIDATION),
    ("post", "/api/provider-publication"),
    ("get", "/api/providers/example"),
    ("get", "/api/providers/example/offerings"),
    ("get", "/api/offerings/example_offer"),
    ("patch", "/api/providers/example"),
    ("post", "/api/providers/example/offerings"),
    ("patch", "/api/offerings/example_offer"),
    ("delete", "/api/offerings/example_offer"),
    ("delete", "/api/providers/example"),
    ("post", "/api/service-discovery/search"),
]


def _json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _example(name):
    return _json(_MARKETPLACE / "examples" / "provider" / f"{name}.json")


def _schema(name):
    bundle = _json(_MARKETPLACE / "schemas" / "contract.schema.json")
    return Draft202012Validator({
        "$ref": f"#/components/schemas/{name}", "components": bundle["components"],
    })


def _minimal():
    return {
        "provider_id": "example",
        "provider_name": "Example Oy",
        "country": "Finland",
        "offerings": [{
            "offering_name": "Shaft manufacturing",
            "service_category": "precision_shafts",
            "part_family": "shaft",
            "supported_part_types": [{"part_type": "plain_shaft"}],
        }],
    }


@override_settings(MDC_API_V2_ENABLED=True, MDC_PROVIDER_PUBLICATION_ENABLED=True, MDC_PROVIDER_VALIDATION_ENABLED=True)
class Task20AContractTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()

    def test_exact_filters_and_schema_alignment(self):
        actual = self.client.get(_FILTERS, **_HEADER).json()
        expected = _json(_MARKETPLACE / "examples" / "filters" / "response.json")
        self.assertEqual(actual, expected)
        self.assertEqual(actual, _json(_DOCS / "Internal" / "05_Approved_Registry_Snapshot.json"))
        _schema("Filters").validate(actual)
        schema = _json(_MARKETPLACE / "schemas" / "contract.schema.json")["components"]["schemas"]
        api = yaml.safe_load((_MARKETPLACE / "03_OpenAPI_v2.0.yaml").read_text(encoding="utf-8"))
        self.assertEqual(schema, api["components"]["schemas"])
        for part_type, profile in actual["part_type_profiles"].items():
            for kind in ("Capability", "Requirement"):
                with self.subTest(part_type=part_type, kind=kind):
                    self.assertEqual(set(profile["fields"]), set(schema[part_type + kind]["properties"]))

    def test_versions_headers_body_cache_and_cors(self):
        for headers in ({}, {"HTTP_X_MDC_CONTRACT_VERSION": "1.0"}):
            response = self.client.get(_FILTERS, **headers)
            self.assertEqual(response.json(), build_public_catalog_filters())
            self.assertIn("X-MDC-Contract-Version", response.headers["Vary"])
        response = self.client.get(_FILTERS, headers={"x-mdc-contract-version": "2.0"})
        self.assertEqual(response.json()["contract_version"], "2.0")
        self.assertIn("X-MDC-Contract-Version", response.headers["Vary"])
        for payload, headers in (
            (_minimal(), _HEADER),
            ({**_minimal(), "contract_version": "2.0"}, {}),
            ({**_minimal(), "contract_version": "2.0"}, _HEADER),
        ):
            response = self.client.post(_VALIDATION, payload, format="json", **headers)
            self.assertEqual(response.status_code, 200, response.json())
            self.assertEqual(response.headers["Cache-Control"], "no-store")
        preflight = self.client.options(
            _FILTERS, HTTP_ORIGIN="http://localhost:3000",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="GET",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="x-mdc-contract-version",
        )
        self.assertIn("x-mdc-contract-version", preflight.headers["Access-Control-Allow-Headers"])
        self.assertEqual(preflight.headers["Access-Control-Allow-Origin"], "http://localhost:3000")
        self.assertEqual(self.client.get("/api/health", **_HEADER).json()["contract_version"], "1.0")
        for route in ("/api/v1/catalog/filters", "/api/v2/catalog/filters"):
            self.assertEqual(self.client.get(route, **_HEADER).status_code, 404)

    def test_invalid_or_conflicting_versions_return_neutral_400(self):
        for header, body in (
            ("1.0", "2.0"), ("2.0", "1.0"), ("2.0", None),
            ("2.0", ""), ("2.0", []), ("3.0", "3.0"), ("", "2.0"), ("1.0,2.0", "2.0"),
        ):
            with self.subTest(header=header, body=body):
                response = self.client.post(
                    _VALIDATION, {**_minimal(), "contract_version": body}, format="json",
                    HTTP_X_MDC_CONTRACT_VERSION=header,
                )
                self.assertEqual(response.status_code, 400, response.json())
                self.assertEqual(set(response.json()), {"error"})
                self.assertEqual(response.json()["error"]["code"], "unsupported_contract_version")
        for body_version in ("3.0", 2, {"version": "2.0"}):
            response = self.client.post(
                _VALIDATION, {**_minimal(), "contract_version": body_version}, format="json",
            )
            self.assertEqual(response.status_code, 400, response.json())

    def test_incomplete_operations_fail_closed_for_both_version_transports(self):
        for method, route in _OPERATIONS[-1:]:
            sender = getattr(self.client, method)
            with self.subTest(method=method, route=route, source="header"):
                response = sender(route, **_HEADER)
                self.assertEqual(response.status_code, 400, response.json())
                self.assertEqual(response.json()["error"]["code"], "unsupported_contract_version")
            if method in {"patch", "post"}:
                with self.subTest(method=method, route=route, source="body"):
                    response = sender(route, {"contract_version": "2.0"}, format="json")
                    self.assertEqual(response.status_code, 400, response.json())
        # GET and DELETE ignore body selectors. The v1 guards still run.
        self.assertEqual(
            self.client.get(_FILTERS, {"contract_version": "2.0"}).json()["contract_version"], "1.0",
        )
        self.assertEqual(self.client.delete(
            "/api/providers/example", {"contract_version": "2.0"}, format="json",
        ).status_code, 428)

    @override_settings(MDC_API_V2_ENABLED=False)
    def test_gate_off_on_every_operation(self):
        for method, route in _OPERATIONS:
            with self.subTest(method=method, route=route):
                response = getattr(self.client, method)(route, **_HEADER)
                self.assertEqual(response.status_code, 400, response.json())
                self.assertEqual(response.json()["error"]["code"], "unsupported_contract_version")

    @override_settings(MDC_PROVIDER_VALIDATION_ENABLED=False, MDC_PROVIDER_PUBLICATION_ENABLED=False)
    def test_v2_respects_existing_operation_flags(self):
        response = self.client.post(_VALIDATION, _minimal(), format="json", **_HEADER)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["error"]["code"], "provider_validation_disabled")
        response = self.client.post("/api/provider-publication", _minimal(), format="json", **_HEADER)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["error"]["code"], "provider_publication_disabled")

    @override_settings(MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True, MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN="local-fixture")
    def test_v2_preserves_authentication(self):
        response = self.client.post(_VALIDATION, _minimal(), format="json", **_HEADER)
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.headers["WWW-Authenticate"], "Bearer")
        self.assertEqual(self.client.post(
            _VALIDATION, _minimal(), format="json", HTTP_AUTHORIZATION="Bearer local-fixture", **_HEADER,
        ).status_code, 200)

    def test_all_16_publication_examples_pass(self):
        examples = sorted((_MARKETPLACE / "examples" / "provider").glob("*.json"))
        self.assertEqual(len(examples), 16)
        publication_schema = _schema("Publication")
        expected = _json(_MARKETPLACE / "examples" / "responses" / "validation_200.json")
        _schema("ValidationSuccess").validate(expected)
        for example in examples:
            with self.subTest(example=example.stem):
                payload = _json(example)
                publication_schema.validate(payload)
                response = self.client.post(_VALIDATION, payload, format="json", **_HEADER)
                self.assertEqual(response.status_code, 200, response.json())
                self.assertEqual(response.json(), expected)

    def test_minimal_multi_offering_and_multi_type_normalization(self):
        gear = _example("spur_gear")["offerings"][0]
        gear.pop("offering_id")
        gear["supported_part_types"].append({"part_type": "helical_gear"})
        gear["part_type_capabilities"]["helical_gear"] = {"helix_angle_deg": {"min": 15, "max": 15}}
        gear["generic_capabilities"]["processes"] = [{"process": "turning"}]
        gear["custom_capability_fields"]["hardness"]["unit"] = "HRC"
        request = _minimal()
        request["offerings"].append(gear)
        _schema("Publication").validate(request)
        original = deepcopy(request)
        normalized = normalize_publication_v2(request)
        self.assertEqual(request, original)
        self.assertEqual(self.client.post(_VALIDATION, request, format="json", **_HEADER).status_code, 200)
        minimal, expanded = normalized["offerings"]
        self.assertEqual(minimal["offering_id"], "example_precision_shafts")
        self.assertEqual(expanded["offering_id"], "example_precision_gears")
        self.assertNotIn("family_capabilities", minimal)
        self.assertNotIn("generic_capabilities", minimal)
        self.assertNotIn("certifications", normalized["provider"])
        self.assertEqual(expanded["supported_part_types"][1]["support_status"], "confirmed")
        self.assertEqual(expanded["generic_capabilities"]["processes"][0]["delivery_mode"], "unspecified")
        self.assertEqual(expanded["custom_capability_fields"]["hardness"]["unit"], "HRC")
        self.assertEqual(expanded["part_type_capabilities"]["helical_gear"]["helix_angle_deg"], {
            "min": 15, "max": 15, "unit": "deg", "source_type": "provider_confirmed", "confidence": "declared",
        })

    def test_invalid_ranges_and_count_shapes(self):
        invalid = (
            ({}, "module"), ({"max": 0}, "module.max"), ({"min": False}, "module.min"),
            ({"min": "2"}, "module.min"), ({"min": None}, "module.min"),
            ({"exact": 2}, "module.exact"), ({"min": 8, "max": 2}, "module.min"),
            ({"min": 2, "unit": "mm"}, "module.unit"), ({"min": -1}, "module.min"),
        )
        for value, field in invalid:
            data = _example("spur_gear")
            data["offerings"][0]["family_capabilities"]["module"] = value
            with self.subTest(value=value):
                self.assert_invalid(data, f"offerings[0].family_capabilities.{field}")
        for value in (0, 3.2, True, "4"):
            data = _example("spur_gear")
            data["offerings"][0]["family_capabilities"]["number_of_teeth"] = {"max": value}
            with self.subTest(value=value):
                self.assert_invalid(data, "offerings[0].family_capabilities.number_of_teeth.max")
        for value in (float("nan"), float("inf"), float("-inf")):
            data = _minimal()
            data["offerings"][0]["family_capabilities"] = {"length_mm": {"min": value}}
            with self.assertRaises(PublicationValidationError) as error:
                normalize_publication_v2(data)
            self.assertEqual(error.exception.field, "offerings[0].family_capabilities.length_mm.min")
        response = self.client.post(_VALIDATION, '{"country": NaN}', content_type="application/json", **_HEADER)
        self.assertEqual(response.status_code, 400)
        _schema("ValidationFailure").validate(response.json())

    def test_scope_quality_and_bounding_box_boundaries(self):
        for part in ("block", "plate", "bracket"):
            request = _example(part)
            values = request["offerings"][0]["part_type_capabilities"][part]
            values["number_of_holes"] = {"min": 0, "max": 0}
            values["bounding_box_mm"] = {"width_mm": {"max": 24}}
            self.assertEqual(self.client.post(_VALIDATION, request, format="json").status_code, 200)
            values["number_of_holes"]["min"] = -1
            self.assert_invalid(request, f"offerings[0].part_type_capabilities.{part}.number_of_holes.min")
        request = _example("bracket")
        request["offerings"][0]["family_capabilities"] = {"tolerance_mm": {"max": 0.02}}
        self.assert_invalid(request, "offerings[0].family_capabilities.tolerance_mm")
        request = _example("plain_shaft")
        request["offerings"][0]["part_type_capabilities"] = {"plain_shaft": {"principal_diameter_mm": {"max": 25}}}
        self.assert_invalid(request, "offerings[0].part_type_capabilities.plain_shaft.principal_diameter_mm")
        request = _example("spur_gear")
        request["offerings"][0]["part_type_capabilities"]["helical_gear"] = {}
        self.assert_invalid(request, "offerings[0].part_type_capabilities.helical_gear")
        for quality, field in (
            ({"standard": "AGMA", "best_class": 4}, "standard"),
            ({"standard": "ISO", "best_class": 0}, "best_class"),
            ({"standard": "DIN"}, "best_class"),
        ):
            request = _example("spur_gear")
            request["offerings"][0]["family_capabilities"]["gear_quality"] = quality
            self.assert_invalid(request, f"offerings[0].family_capabilities.gear_quality.{field}")

    def test_identity_validation_and_required_classification(self):
        def replace(path, value):
            payload = _minimal()
            if path[0] == "offerings" and len(path) == 1:
                payload["offerings"] = value
            elif path[0] == "offerings":
                payload["offerings"][0][path[1]] = value
            else:
                payload[path[0]] = value
            return payload

        cases = (
            (("provider_id",), "Other-provider", "provider_id"),
            (("provider_id",), "x" * 256, "provider_id"),
            (("country",), "x" * 101, "country"),
            (("provider_name",), "", "provider_name"),
            (("offerings",), [], "offerings"),
            (("offerings", "offering_id"), "another_offer", "offerings[0].offering_id"),
            (("offerings", "offering_id"), "example_" + "x" * 505, "offerings[0].offering_id"),
            (("offerings", "part_family"), "gear", "offerings[0].part_family"),
            (("offerings", "service_category"), "unknown", "offerings[0].service_category"),
            (("offerings", "supported_part_types"), [], "offerings[0].supported_part_types"),
            (("offerings", "supported_part_types"), ["plain_shaft"], "offerings[0].supported_part_types[0]"),
            (("offerings", "supported_part_types"), [{"part_type": "spur_gear"}], "offerings[0].supported_part_types[0].part_type"),
            (("offerings", "supported_part_types"), [{"part_type": "plain_shaft"}] * 2, "offerings[0].supported_part_types[1].part_type"),
        )
        for path, value, field in cases:
            with self.subTest(field=field, value=value):
                self.assert_invalid(replace(path, value), field)
        duplicate = _minimal()
        duplicate["offerings"][0]["offering_id"] = "example_duplicate"
        duplicate["offerings"].append(deepcopy(duplicate["offerings"][0]))
        self.assert_invalid(duplicate, "offerings[1].offering_id")

    def test_vocab_and_recursive_restrictions(self):
        invalid = (
            ("materials", [{"material": "bronze"}], "materials[0].material"),
            ("materials", [{"material": "steel", "available_grades": ["C45", "C45"]}], "materials[0].available_grades[1]"),
            ("processes", [{"process": "drilling"}], "processes[0].process"),
            ("processes", [{"process": "turning", "delivery_mode": "external"}], "processes[0].delivery_mode"),
            ("certifications", [{"code": "unlisted"}], "certifications[0].code"),
            ("tolerance_mm", {"max": 2}, "tolerance_mm"),
            ("quality", {"standard": "ISO", "best_class": 2}, "quality"),
        )
        for key, value, field in invalid:
            payload = _minimal()
            payload["offerings"][0]["generic_capabilities"] = {key: value}
            with self.subTest(field=field):
                self.assert_invalid(payload, f"offerings[0].generic_capabilities.{field}")
        for key in ("Password", "source_note", "route_steps", "pricing", "capacity_calendar", "machine_availability", "sync_status"):
            payload = _minimal()
            payload["custom_provider_fields"] = {"nested": [{"info": {key: "fixture"}}]}
            with self.subTest(key=key):
                self.assert_invalid(payload, f"custom_provider_fields.nested[0].info.{key}")
        payload = _minimal()
        payload["offerings"][0]["custom_offering_fields"] = {"unknown": "test"}
        self.assert_invalid(payload, "offerings[0].custom_offering_fields.unknown")
        payload = _example("bracket")
        payload["custom_provider_fields"]["profile"] = {"note": "Descriptive", "values": [True, 1]}
        self.assertEqual(self.client.post(_VALIDATION, payload, format="json").status_code, 200)

    def assert_invalid(self, payload, field):
        response = self.client.post(_VALIDATION, payload, format="json", **_HEADER)
        self.assertEqual(response.status_code, 400, response.json())
        failure = response.json()
        self.assertEqual(failure["message"], "Provider publication payload is invalid.")
        self.assertEqual(failure["errors"][0]["field"], field)
        _schema("ValidationFailure").validate(failure)


@override_settings(MDC_API_V2_ENABLED=True, MDC_PROVIDER_VALIDATION_ENABLED=True)
class Task20ANonMutationTests(TestCase):
    def test_valid_and_invalid_requests_do_not_access_database_or_fuseki(self):
        provider = Provider.objects.create(provider_id="example", provider_name="Existing provider", country="Finland")
        Offering.objects.create(
            provider=provider, offering_id="example_precision_shafts", offering_name="Existing offering",
            service_category="precision_shafts", part_family="shaft",
        )
        models = (Provider, Offering, ProviderCertification, ProviderPublication, CatalogueSyncEvent, CatalogueSyncLease)
        before = [list(model.objects.all().values()) for model in models]
        invalid = _minimal()
        invalid["offerings"][0]["family_capabilities"] = {"length_mm": {"exact": 7}}
        client = APIClient()
        with (
            CaptureQueriesContext(connection) as queries,
            patch("apps.api.views.post_views.register_provider") as register,
            patch("apps.providers.catalogue_sync_service.replace_service_discovery_graph_in_fuseki") as graph_write,
            patch("apps.providers.catalogue_sync_service.process_publication_sync") as sync,
        ):
            self.assertEqual(client.post(_VALIDATION, _minimal(), format="json", **_HEADER).status_code, 200)
            self.assertEqual(client.post(_VALIDATION, invalid, format="json", **_HEADER).status_code, 400)
        self.assertEqual(len(queries), 0)
        self.assertEqual([list(model.objects.all().values()) for model in models], before)
        transitive_calls = (register, graph_write, sync)
        for operation in transitive_calls:
            operation.assert_not_called()
