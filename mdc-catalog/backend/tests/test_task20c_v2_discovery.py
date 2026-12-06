"""Task 20C strict discovery acceptance and local/RDFLib/Fuseki parity."""

import json
import os
from copy import deepcopy
from io import StringIO
from unittest import skipUnless
from unittest.mock import patch

import requests
from django.conf import settings
from django.core.management import call_command
from django.db import connection
from django.test import SimpleTestCase, TransactionTestCase, override_settings
from rest_framework.test import APIClient

from apps.api.public_contract import build_public_service_discovery_v2
from apps.api.service_discovery_search_v2 import validate_search_v2
from apps.ontology.service_discovery_rdf_generator import build_service_discovery_graph
from apps.providers.catalogue_sync_service import (
    CATALOGUE_PROJECTION_PREDICATE,
    CATALOGUE_STATE_SUBJECT,
    rebuild_service_discovery_catalogue,
    verify_current_catalogue_visibility,
)
from apps.providers.models import ProviderPublication
from apps.providers.service_discovery_db_repository import (
    import_service_discovery_provider_records,
    load_service_discovery_providers_from_db,
)
from apps.providers.service_discovery_loaders import load_service_discovery_providers
from apps.search import service_discovery_fuseki_service as transport
from apps.search.service_discovery_local_matcher import (
    _material_supports_family,
    search_service_discovery_catalog,
)
from apps.search.service_discovery_matching_alignment import (
    search_service_discovery_catalog_via_fuseki,
    search_service_discovery_catalog_via_local_rdf,
)
from apps.search.service_discovery_matching_v2 import (
    criterion_status,
    project_candidate,
    range_status,
)
from apps.search.service_discovery_normalizer import (
    normalize_service_discovery_search_request,
)
from tests.test_task20b_v2_lifecycle import (
    _EXAMPLES,
    _HEADERS,
    _PUBLICATION,
    _example,
    _schema,
)

_SEARCH = "/api/service-discovery/search"
_QUERY = "http://mdc20c-fuseki:3030/mdc_task20c/sparql"
_GRAPH = "http://mdc20c-fuseki:3030/mdc_task20c/data?default"
_V2 = {"HTTP_X_MDC_CONTRACT_VERSION": "2.0"}


def _fixture(filename):
    return json.loads((_EXAMPLES / "examples" / filename).read_text(encoding="utf-8"))


def _search_example(part_type):
    return _fixture(f"consumer/{part_type}_request.json")


def _classification(part_type):
    data = _search_example(part_type)
    data.pop("requirements", None)
    return data


def _canonical(data):
    payload = {key: value for key, value in data.items() if key != "contract_version"}
    return normalize_service_discovery_search_request(
        validate_search_v2(payload), contract_version="2.0"
    )


def _internal_comparisons(response):
    return [
        (
            result["match"],
            result["matched_attributes"],
            result["unmatched_attributes"],
            result["unknown_attributes"],
        )
        for result in response["results"]
    ]


@override_settings(MDC_API_V2_ENABLED=True)
class Task20CStrictTests(SimpleTestCase):
    def test_numeric_truth_table(self):
        for provided, requested, expected in (
            ({"min": 100, "max": 500}, {"exact": 100}, "matched"),
            ({"min": 100, "max": 500}, {"exact": 500}, "matched"),
            ({"min": 100, "max": 500}, {"min": 150, "max": 400}, "matched"),
            ({"min": 100, "max": 500}, {"min": 50, "max": 400}, "unmatched"),
            ({"max": 500}, {"exact": 300}, "unknown"),
            ({"max": 500}, {"exact": 600}, "unmatched"),
            ({"max": 500}, {"exact": 500}, "unknown"),
            ({"max": 500}, {"min": 400}, "matched"),
            ({"min": 100}, {"max": 200}, "matched"),
            ({"min": 100}, {"exact": 50}, "unmatched"),
            ({}, {"exact": 20}, "unknown"),
        ):
            with self.subTest(provided=provided, requested=requested):
                self.assertEqual(range_status(requested, provided), expected)

    def test_precision_delivery_scalars_and_same_system_quality(self):
        for field in ("tolerance_mm", "surface_finish_ra_um"):
            for bounds, expected in (
                ({"min": 0.01, "max": 0.05}, "matched"),
                ({"max": 0.05}, "unknown"),
                ({"min": 0.03, "max": 0.05}, "unmatched"),
            ):
                self.assertEqual(
                    criterion_status(field, {"max": 0.02}, bounds), expected
                )
        for field in ("batch_size", "weight_kg"):
            for requested, expected in (
                (4, "unmatched"),
                (5, "matched"),
                (8, "matched"),
                (9, "unmatched"),
            ):
                self.assertEqual(
                    criterion_status(field, requested, {"min": 5, "max": 8}), expected
                )
            self.assertEqual(criterion_status(field, 7, {"max": 8}), "unknown")
        self.assertEqual(
            criterion_status("delivery", {"max_weeks": 6}, {"max": 6}), "matched"
        )
        self.assertEqual(
            criterion_status("delivery", {"max_weeks": 6}, {"max": 7}), "unmatched"
        )
        self.assertEqual(
            criterion_status("delivery", {"max_weeks": 6}, {"min": 2}), "unknown"
        )
        for standard in ("DIN", "ISO"):
            self.assertEqual(
                criterion_status(
                    "gear_quality",
                    {"standard": standard, "max_class": 5},
                    {"standard": standard, "best_class": 5},
                ),
                "matched",
            )
        self.assertEqual(
            criterion_status(
                "gear_quality",
                {"standard": "DIN", "max_class": 5},
                {"standard": "ISO", "best_class": 1},
            ),
            "unknown",
        )
        self.assertEqual(
            criterion_status(
                "gear_quality",
                {"standard": "DIN", "max_class": 5},
                {"standard": "DIN", "best_class": 6},
            ),
            "unmatched",
        )

    def test_directional_material_alternatives_and_required_sets(self):
        self.assertEqual(
            criterion_status(
                "materials",
                ["steel", "aluminum"],
                [{"material": "stainless_steel"}],
                material_supports=_material_supports_family,
            ),
            "matched",
        )
        self.assertEqual(
            criterion_status(
                "materials",
                ["stainless_steel"],
                [{"material": "steel"}],
                material_supports=_material_supports_family,
            ),
            "unmatched",
        )
        self.assertEqual(
            criterion_status(
                "processes",
                ["turning", "milling"],
                [{"process": "turning"}],
            ),
            "unmatched",
        )
        self.assertEqual(
            criterion_status(
                "certifications",
                ["ISO9001_2015", "full_traceability"],
                [{"code": "ISO9001_2015"}, {"code": "full_traceability"}],
            ),
            "matched",
        )

    def test_faithful_exact_evidence_conflicting_scope_and_agma_are_distinct(self):
        declared = {"source_type": "curated", "confidence": "curated"}
        provider = {"provider_id": "scope_fixture", "display_name": "Scope fixture"}
        offer = {
            "offering_id": "scope_fixture_gears",
            "name": "Legacy gear scope",
            "service_category": "precision_gears",
            "part_family": "gear",
            "support_status": "confirmed",
            "supported_part_types": [
                {"part_type": "spur_gear", "support_status": "confirmed", **declared}
            ],
            "family_capabilities": {
                "module": {"exact": 4, "unit": "mm", **declared},
                "gear_quality": {"standard": "AGMA", "best_class": 7, **declared},
            },
        }
        projection = project_candidate(provider, offer, "spur_gear")
        self.assertEqual(
            projection["family_capabilities"], {"module": {"min": 4, "max": 4}}
        )
        offer["part_type_capabilities"] = {
            "spur_gear": {"module": {"exact": 5, **declared}}
        }
        self.assertNotIn(
            "family_capabilities", project_candidate(provider, offer, "spur_gear")
        )
        offer["supported_part_types"][0]["confidence"] = "inferred"
        self.assertIsNone(project_candidate(provider, offer, "spur_gear"))

    def test_schema_invalid_fields_and_version_rejection(self):
        client = APIClient()
        data = _search_example("spur_gear")
        data["requirements"]["part_family_specifications"]["module"] = {"exact": -1}
        response = client.post(_SEARCH, data, format="json", **_V2)
        self.assertEqual(response.status_code, 400, response.json())
        self.assertEqual(response.json(), _fixture("responses/search_400.json"))
        for part, group, field, value in (
            ("bracket", "part_type_specifications", "number_of_holes", {"exact": -1}),
            ("bracket", "part_type_specifications", "number_of_holes", {"exact": 0.5}),
            ("bracket", "part_type_specifications", "number_of_holes", {"exact": True}),
            ("bracket", "part_type_specifications", "number_of_holes", {"exact": "0"}),
            (
                "spur_gear",
                "part_family_specifications",
                "module",
                {"exact": 4, "max": 4},
            ),
            (
                "spur_gear",
                "part_family_specifications",
                "gear_quality",
                {"max_class": 4, "standard": "AGMA"},
            ),
            ("spur_gear", "generic_requirements", "tolerance_mm", {"max": 0.05}),
            (
                "spur_gear",
                "generic_requirements",
                "quality",
                {"max_class": 4, "standard": "DIN"},
            ),
            ("spur_gear", "generic_requirements", "materials", ["bronze"]),
            ("spur_gear", "generic_requirements", "processes", ["drilling"]),
            (
                "plain_shaft",
                "part_type_specifications",
                "principal_diameter_mm",
                {"exact": 5},
            ),
        ):
            with self.subTest(part=part, field=field, value=value):
                data = _classification(part)
                data["requirements"] = {group: {field: value}}
                response = client.post(_SEARCH, data, format="json", **_V2)
                self.assertEqual(response.status_code, 400, response.json())
                _schema("SearchFailure").validate(response.json())
        for version in ("1.0", "3.0"):
            response = client.post(
                _SEARCH,
                {**_classification("spur_gear"), "contract_version": version},
                format="json",
                **_V2,
            )
            self.assertEqual(response.status_code, 400, response.json())
            self.assertEqual(
                response.json()["error"]["code"], "unsupported_contract_version"
            )
        response = client.post(
            _SEARCH, '{"request_id": NaN}', content_type="application/json", **_V2
        )
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("request_id", response.json())
        response = client.post(
            _SEARCH,
            {**_classification("spur_gear"), "match_policy": {}},
            format="json",
            **_V2,
        )
        self.assertEqual(response.status_code, 400)
        with override_settings(MDC_API_V2_ENABLED=False):
            self.assertEqual(
                client.post(
                    _SEARCH, _classification("spur_gear"), format="json", **_V2
                ).status_code,
                400,
            )

    @override_settings(MDC_CATALOG_AUTO_SYNC_ENABLED=False)
    def test_disabled_authoritative_mode_has_no_public_fallback(self):
        with patch(
            "apps.search.service_discovery_runtime_search.search_service_discovery_catalog"
        ) as yaml, patch(
            "apps.search.service_discovery_runtime_search.search_service_discovery_catalog_via_local_rdf"
        ) as rdflib:
            result = APIClient().post(
                _SEARCH, _search_example("spur_gear"), format="json", **_V2
            )
        self.assertEqual(result.status_code, 503)
        self.assertEqual(result.json(), _fixture("responses/search_503.json"))
        yaml.assert_not_called()
        rdflib.assert_not_called()


@skipUnless(
    os.getenv("MDC_TEST20C_REAL") == "1",
    "Requires Task 20C's dedicated PostgreSQL and Fuseki",
)
@override_settings(
    MDC_API_V2_ENABLED=True,
    MDC_PROVIDER_PUBLICATION_ENABLED=True,
    MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN="isolated-task20b-test",
    MDC_CATALOG_AUTO_SYNC_ENABLED=True,
    MDC_CATALOG_SYNC_ENABLED=True,
    SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=_QUERY,
    SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=_GRAPH,
)
class Task20CRealDiscoveryTests(TransactionTestCase):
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
        self.client = APIClient()
        self._empty_graph()
        self.addCleanup(self._empty_graph)

    def _empty_graph(self):
        requests.put(
            _GRAPH,
            auth=self.auth,
            data=b"",
            headers={"Content-Type": "text/turtle"},
            timeout=10,
        ).raise_for_status()

    def _revision(self):
        return verify_current_catalogue_visibility(require_v2_projection=True)

    def _register(self, part_type, data=None):
        data = _example(part_type) if data is None else data
        result = self.client.post(_PUBLICATION, data, format="json", **_HEADERS)
        self.assertEqual(result.status_code, 201, result.json())
        self.assertEqual(result.json()["provider_id"], data["provider_id"])
        self.assertTrue(self._revision())
        return result.json()

    def _search(self, data, *, status=200, headers=None):
        runtime = "apps.search.service_discovery_runtime_search"
        with (
            patch(
                f"{runtime}.search_service_discovery_catalog",
                side_effect=AssertionError("YAML fallback"),
            ),
            patch(
                f"{runtime}.search_service_discovery_catalog_via_local_rdf",
                side_effect=AssertionError("RDFLib fallback"),
            ),
        ):
            result = self.client.post(
                _SEARCH, data, format="json", **(_V2 if headers is None else headers)
            )
        self.assertEqual(result.status_code, status, result.json())
        _schema("SearchResponse" if status == 200 else "SearchFailure").validate(
            result.json()
        )
        return result.json()

    def _patch(self, path, body, *, status=200):
        read = self.client.get(path, **_HEADERS)
        self.assertEqual(read.status_code, 200, read.json())
        write = self.client.patch(
            path, body, HTTP_X_MDC_IF_MATCH=read["ETag"], format="json", **_HEADERS
        )
        self.assertEqual(write.status_code, status, write.json())
        return write.json()

    def _ids(self, data):
        return [result["offering_id"] for result in self._search(data)["results"]]

    def _assert_parity(self, data, records, graph, expected):
        canonical = _canonical(data)
        direct = search_service_discovery_catalog(canonical, provider_records=records)
        rdflib = search_service_discovery_catalog_via_local_rdf(canonical, graph=graph)
        fuseki = search_service_discovery_catalog_via_fuseki(canonical, endpoint=_QUERY)
        for result in (direct, rdflib, fuseki):
            self.assertEqual(
                build_public_service_discovery_v2(result, canonical), expected
            )
        self.assertEqual(_internal_comparisons(direct), _internal_comparisons(rdflib))
        self.assertEqual(_internal_comparisons(direct), _internal_comparisons(fuseki))
        self.assertEqual(self._search(data), expected)

    def _assert_empty_parity(self, data, records, graph):
        request = _canonical(data)
        expected = build_public_service_discovery_v2({"results": []}, request)
        self._assert_parity(data, records, graph, expected)

    def test_p02_immediate_authoritative_discovery_after_each_registration(self):
        parts = sorted((_EXAMPLES / "examples/provider").glob("*.json"))
        self.assertEqual(len(parts), 16)
        revisions = set()
        for fixture in parts:
            part_type = fixture.stem
            with self.subTest(part_type=part_type):
                receipt = self._register(part_type)
                revision = self._revision()
                self.assertNotIn(revision, revisions)
                expected = _fixture(f"consumer/{part_type}_response.json")
                self.assertEqual(self._search(_search_example(part_type)), expected)
                self.assertEqual(self._revision(), revision)
                revisions.add(revision)
                print(f"P02 201 -> 200 {receipt['provider_id']} {revision}", flush=True)

    def _audit_legacy(self, label, part_type, *, family=None, scoped=None, generic=None, other=()):
        request = _classification(part_type)
        identity = f"audit_{label}"
        return {
            "provider": {
                "provider_id": identity,
                "display_name": label,
                "country": "Finland",
                "certifications": [],
            },
            "offerings": [{
                "offering_id": identity,
                "provider_id": identity,
                "name": label,
                "service_category": request["service_category"],
                "part_family": request["part_family"],
                "support_status": "confirmed",
                "supported_part_types": [
                    {
                        "part_type": key, "support_status": "confirmed",
                        "source_type": "curated", "confidence": "curated",
                    }
                    for key in (part_type, *other)
                ],
                "family_capabilities": family or {},
                "part_type_capabilities": {part_type: scoped} if scoped else {},
                "generic_capabilities": generic or {},
            }],
        }

    def _audit_response(self, request, *expected):
        records = load_service_discovery_providers_from_db()
        expected_results = [
            {
                "provider_id": f"audit_{label}",
                "provider_name": label,
                "country": "Finland",
                "certifications": [],
                "offering_id": f"audit_{label}",
                "offering_name": label,
                "service_category": request["service_category"],
                "part_family": request["part_family"],
                **projection,
            }
            for label, projection in expected
        ]
        self._assert_parity(
            request, records, build_service_discovery_graph(records),
            {
                "contract_version": "2.0",
                "request_id": request["request_id"],
                **{key: request[key] for key in ("service_category", "part_family", "part_type")},
                "result_count": len(expected_results),
                "results": expected_results,
            },
        )

    def test_legacy_geometry_tolerance_conflicts_and_plain_shaft_parity(self):
        evidence = {"source_type": "curated", "confidence": "curated", "unit": "mm"}
        box = {"length_mm": {**evidence, "min": 10, "max": 80}}
        tolerance = {**evidence, "min": 0.02, "max": 0.05}
        diameter = {**evidence, "exact": 32}
        import_service_discovery_provider_records([
            self._audit_legacy("prismatic", "bracket", family={"bounding_box_mm": box},
                               generic={"tolerance_mm": tolerance}),
            self._audit_legacy("rotational", "bushing",
                               family={"outer_diameter_mm": diameter, "tolerance_mm": tolerance},
                               scoped={"outer_diameter_mm": {**evidence, "min": 32, "max": 32}}),
            self._audit_legacy("ambiguous", "block", family={"bounding_box_mm": box},
                               generic={"tolerance_mm": tolerance}, other=("plate",)),
            self._audit_legacy("conflict", "roller",
                               family={"outer_diameter_mm": diameter},
                               scoped={"outer_diameter_mm": {**evidence, "exact": 40}}),
            self._audit_legacy("unknown", "collar",
                               family={"outer_diameter_mm": {**diameter, "confidence": "inferred"}},
                               generic={"tolerance_mm": {**tolerance, "qualifier": "conditional"}}),
            self._audit_legacy("gear", "spur_gear", family={"module": {**evidence, "exact": 4}},
                               scoped={"module": {**evidence, "exact": 5}},
                               generic={"tolerance_mm": tolerance}),
            self._audit_legacy("shaft", "plain_shaft",
                               family={"outer_diameter_mm": diameter},
                               scoped={"principal_diameter_mm": {**evidence, "exact": 29}}),
            self._audit_legacy("shaft_principal_only", "plain_shaft",
                               scoped={"principal_diameter_mm": {**evidence, "exact": 32}}),
        ])
        rebuild_service_discovery_catalogue()
        revision = self._revision()
        for part_type, label, group, projection, requirements in (
            ("bracket", "prismatic", "part_type_specifications",
             {"bounding_box_mm": {"length_mm": {"min": 10, "max": 80}},
              "tolerance_mm": {"min": 0.02, "max": 0.05}},
             {"bounding_box_mm": {"length_mm": {"exact": 40}}, "tolerance_mm": {"max": 0.03}}),
            ("bushing", "rotational", "part_type_specifications",
             {"outer_diameter_mm": {"min": 32, "max": 32},
              "tolerance_mm": {"min": 0.02, "max": 0.05}},
             {"outer_diameter_mm": {"exact": 32}, "tolerance_mm": {"max": 0.03}}),
            ("spur_gear", "gear", "part_family_specifications",
             {"tolerance_mm": {"min": 0.02, "max": 0.05}}, {"tolerance_mm": {"max": 0.03}}),
            ("plain_shaft", "shaft", "part_family_specifications",
             {"outer_diameter_mm": {"min": 32, "max": 32}}, {"outer_diameter_mm": {"exact": 32}}),
        ):
            with self.subTest(part_type=part_type):
                scoped = {"part_type_capabilities": {part_type: projection}} if group.startswith(
                    "part_type"
                ) else {"family_capabilities": projection}
                request = {**_classification(part_type), "requirements": {group: requirements}}
                self._audit_response(request, (label, scoped))
        for part_type, label, group, field, value in (
            ("block", "ambiguous", "part_type_specifications", "bounding_box_mm", {"length_mm": {"exact": 40}}),
            ("plate", "ambiguous", "part_type_specifications", "tolerance_mm", {"max": 0.03}),
            ("roller", "conflict", "part_type_specifications", "outer_diameter_mm", {"exact": 40}),
            ("collar", "unknown", "part_type_specifications", "tolerance_mm", {"max": 0.03}),
            ("spur_gear", None, "part_family_specifications", "module", {"exact": 4}),
            ("plain_shaft", None, "part_family_specifications", "outer_diameter_mm", {"exact": 29}),
        ):
            with self.subTest(part_type=part_type, field=field):
                request = _classification(part_type)
                if label:
                    self._audit_response(request, (label, {}))
                request["requirements"] = {group: {field: value}}
                self._audit_response(request)

        shaft = _classification("plain_shaft")
        self._audit_response(
            shaft,
            ("shaft", {"family_capabilities": {"outer_diameter_mm": {"min": 32, "max": 32}}}),
            ("shaft_principal_only", {}),
        )
        # V1 still reads the declared principal diameters independently of outer diameter.
        shaft.pop("contract_version", None)
        for exact, expected_id in ((29, "audit_shaft"), (32, "audit_shaft_principal_only")):
            shaft["requirements"] = {
                "part_type_specifications": {"principal_diameter_mm": {"exact": exact}}
            }
            result = self.client.post(_SEARCH, shaft, format="json")
            self.assertEqual(result.status_code, 200, result.json())
            self.assertEqual(result.json()["contract_version"], "1.0")
            self.assertEqual([row["offering_id"] for row in result.json()["results"]], [expected_id])
        self.assertEqual(self._revision(), revision)
        print(f"20C audit scope parity revision {revision}", flush=True)

    def test_legacy_projection_removal_does_not_restore_historical_evidence(self):
        evidence = {"source_type": "curated", "confidence": "curated", "unit": "mm"}
        tolerance = {**evidence, "min": 0.02}
        box = {
            "length_mm": {**evidence, "max": 80},
            "width_mm": {**evidence, "max": 20},
        }
        import_service_discovery_provider_records([
            self._audit_legacy("removed", "bracket", family={"bounding_box_mm": box},
                               generic={"tolerance_mm": tolerance}),
            self._audit_legacy("removed_shaft", "plain_shaft", generic={"tolerance_mm": tolerance}),
            self._audit_legacy("removed_type", "spur_gear", generic={"tolerance_mm": tolerance},
                               other=("helical_gear",)),
        ])
        rebuild_service_discovery_catalogue()
        before = self._revision()
        bracket = _classification("bracket")
        self._audit_response(bracket, ("removed", {
            "part_type_capabilities": {
                "bracket": {
                    "bounding_box_mm": {"length_mm": {"max": 80}, "width_mm": {"max": 20}},
                    "tolerance_mm": {"min": 0.02},
                }
            },
        }))
        self._patch("/api/offerings/audit_removed", {
            "part_type_capabilities": {"bracket": {"bounding_box_mm": {"length_mm": None}}},
        })
        component_removed = self._revision()
        self.assertNotEqual(before, component_removed)
        self._audit_response(bracket, ("removed", {
            "part_type_capabilities": {
                "bracket": {"bounding_box_mm": {"width_mm": {"max": 20}}, "tolerance_mm": {"min": 0.02}}
            },
        }))
        self._audit_response({**bracket, "requirements": {
            "part_type_specifications": {"bounding_box_mm": {"length_mm": {"min": 40}}},
        }})
        self._patch("/api/offerings/audit_removed", {
            "part_type_capabilities": {"bracket": {"bounding_box_mm": None, "tolerance_mm": None}},
        })
        removed = self._revision()
        self.assertNotEqual(before, removed)
        self._audit_response(bracket, ("removed", {}))
        for field, value in (
            ("bounding_box_mm", {"length_mm": {"min": 40}}), ("tolerance_mm", {"max": 0.03}),
        ):
            self._audit_response({**bracket, "requirements": {"part_type_specifications": {field: value}}})

        shaft = _classification("plain_shaft")
        self._audit_response(shaft, ("removed_shaft", {
            "family_capabilities": {"tolerance_mm": {"min": 0.02}},
        }))
        self._patch("/api/offerings/audit_removed_shaft", {"family_capabilities": {"tolerance_mm": None}})
        self._audit_response(shaft, ("removed_shaft", {}))
        self._audit_response({**shaft, "requirements": {"part_family_specifications": {
            "tolerance_mm": {"max": 0.03},
        }}})

        gear = _classification("spur_gear")
        self._audit_response(gear, ("removed_type", {}))
        self._patch("/api/offerings/audit_removed_type", {
            "supported_part_types": [{"part_type": "spur_gear"}],
        })
        self._audit_response(gear, ("removed_type", {}))

        self._patch("/api/offerings/audit_removed", {"supported_part_types": [{"part_type": "plate"}]})
        self._audit_response(bracket)
        self._patch("/api/offerings/audit_removed", {"supported_part_types": [{"part_type": "bracket"}]})
        self._audit_response(bracket, ("removed", {}))
        records = {
            row["offerings"][0]["offering_id"]: row["offerings"][0]
            for row in load_service_discovery_providers_from_db()
        }
        self.assertEqual(records["audit_removed"]["family_capabilities"]["bounding_box_mm"], box)
        self.assertEqual(records["audit_removed"]["generic_capabilities"]["tolerance_mm"], tolerance)
        self.assertEqual(records["audit_removed_shaft"]["generic_capabilities"]["tolerance_mm"], tolerance)
        legacy = self.client.get("/api/offerings/audit_removed", **{
            key: value for key, value in _HEADERS.items() if key not in _V2
        })
        self.assertEqual(legacy.status_code, 200, legacy.json())
        self.assertEqual(legacy.json()["part_type_capabilities"], {})
        self.assertEqual(legacy.json()["family_capabilities"]["bounding_box_mm"], box)
        print(f"20C audit removal revisions {before} -> {component_removed} -> {removed} -> {self._revision()}", flush=True)

    def test_all_16_registered_profiles_and_full_option_b_parity(self):
        examples = sorted((_EXAMPLES / "examples/provider").glob("*.json"))
        self.assertEqual(len(examples), 16)
        revisions = set()
        for example in examples:
            self._register(example.stem)
            revisions.add(self._revision())
        self.assertEqual(len(revisions), 16)
        records = load_service_discovery_providers_from_db()
        graph = build_service_discovery_graph(records)
        for example in examples:
            part_type = example.stem
            expected = _fixture(f"consumer/{part_type}_response.json")
            self._assert_parity(_search_example(part_type), records, graph, expected)
            self.assertEqual(
                self._search(_classification(part_type)), expected, part_type
            )
        legacy = self.client.post(
            _SEARCH,
            {
                "request_id": "v1_on_v2",
                "consumer_id": "fixture",
                "service_category": "precision_gears",
                "part_family": "gear",
                "part_type": "spur_gear",
                "requirements": {
                    "part_family_specifications": {"module": {"exact": 4}}
                },
            },
            format="json",
        )
        self.assertEqual(legacy.status_code, 200, legacy.json())
        self.assertEqual(legacy.json()["contract_version"], "1.0")
        self.assertEqual(
            [x["offering_id"] for x in legacy.json()["results"]],
            ["example_spur_gear_manufacturing"],
        )
        print(
            f"20C P02/S01/R01/R04: 16 registrations and exact three-path projections; final revision {self._revision()}",
            flush=True,
        )

    def test_version_selection_empty_and_zero(self):
        for headers in (_V2, {}):
            self.assertEqual(
                self._search(_classification("spur_gear"), headers=headers, status=503),
                _fixture("responses/search_503.json"),
            )
        self._register("bracket")
        self.assertEqual(
            self._search(_classification("spur_gear")),
            _fixture("responses/search_200_empty.json"),
        )
        request = _search_example("bracket")
        body = {
            key: value for key, value in request.items() if key != "contract_version"
        }
        expected = _fixture("consumer/bracket_response.json")
        self.assertEqual(self._search(body), expected)
        self.assertEqual(self._search(request, headers={}), expected)
        self.assertEqual(self._search(request), expected)
        # Changing a box axis requirement cannot use an attainable value from another axis.
        request["requirements"]["part_type_specifications"]["bounding_box_mm"][
            "length_mm"
        ] = {"exact": 15}
        records = load_service_discovery_providers_from_db()
        self._assert_empty_parity(
            request, records, build_service_discovery_graph(records)
        )

    def test_isolated_legacy_evidence_and_selected_scope(self):
        data = [
            record
            for record in load_service_discovery_providers()
            if record["provider"]["provider_id"]
            in {"tasowheel", "precipart", "demo_machining_provider"}
        ]
        self.assertEqual(len(data), 3)
        import_service_discovery_provider_records(data)
        rebuild_service_discovery_catalogue()
        self.assertTrue(self._revision())
        self.assertEqual(self._search(_classification("crown_gear"))["result_count"], 0)
        shaft = _classification("splined_shaft")
        observed = self._search(shaft)
        offerings = observed["results"]
        self.assertEqual([x["provider_id"] for x in offerings], ["tasowheel"])
        self.assertEqual(offerings[0]["family_capabilities"]["length_mm"], {"max": 500})
        for field in ("weight_kg", "lead_time_weeks", "surface_finish_ra_um"):
            self.assertNotIn(field, offerings[0].get("generic_capabilities", {}))
        records = load_service_discovery_providers_from_db()
        graph = build_service_discovery_graph(records)
        for group, field, value in (
            ("part_family_specifications", "length_mm", {"exact": 500}),
            ("generic_requirements", "weight_kg", 200),
            ("generic_requirements", "delivery", {"max_weeks": 100}),
            ("generic_requirements", "surface_finish_ra_um", {"max": 10}),
        ):
            request = {**shaft, "requirements": {group: {field: value}}}
            self._assert_empty_parity(request, records, graph)
        request = {
            **shaft,
            "requirements": {"part_family_specifications": {"length_mm": {"min": 400}}},
        }
        self.assertEqual(self._search(request), observed)
        self._assert_parity(request, records, graph, observed)

    def test_no_pooling_and_lifecycle_status_and_deletion(self):
        data = _example("spur_gear")
        offering = data["offerings"][0]
        offering["generic_capabilities"]["materials"] = [
            {"material": "stainless_steel"}
        ]
        offering["supported_part_types"].append({"part_type": "helical_gear"})
        offering["part_type_capabilities"]["helical_gear"] = {
            "helix_angle_deg": {"min": 15, "max": 20}
        }
        self._register("spur_gear", data)
        provider = data["provider_id"]
        original = offering["offering_id"]
        provider_path = f"/api/providers/{provider}"
        path = f"/api/offerings/{original}"
        request = _classification("spur_gear")
        other = deepcopy(offering)
        other["offering_id"] = f"{provider}_z_second"
        other["generic_capabilities"]["materials"] = [{"material": "titanium"}]
        other["family_capabilities"]["module"] = {"min": 1, "max": 2}
        added = self.client.post(
            f"{provider_path}/offerings", other, format="json", **_HEADERS
        )
        self.assertEqual(added.status_code, 201, added.json())
        self.assertEqual(self._ids(request), [original, other["offering_id"]])
        tested = {
            **request,
            "requirements": {
                "part_family_specifications": {"module": {"exact": 4}},
                "generic_requirements": {"materials": ["titanium"]},
            },
        }
        records = load_service_discovery_providers_from_db()
        self._assert_empty_parity(
            tested, records, build_service_discovery_graph(records)
        )
        result = self._search(
            {
                **tested,
                "requirements": {
                    **tested["requirements"],
                    "generic_requirements": {
                        "materials": ["aluminum", "steel", "steel"],
                        "certifications": ["ISO9001_2015", "full_traceability"],
                    },
                },
            }
        )
        self.assertEqual([x["offering_id"] for x in result["results"]], [original])
        self.assertNotIn("helical_gear", result["results"][0]["part_type_capabilities"])
        before = self._revision()
        self._patch(
            path,
            {"custom_offering_fields": {"industries_served": ["Aerospace", "Energy"]}},
        )
        self.assertNotEqual(before, self._revision())
        visible = self._search(request)["results"][0]
        self.assertEqual(
            visible["custom_offering_fields"]["industries_served"],
            ["Aerospace", "Energy"],
        )
        self.assertEqual(visible["family_capabilities"]["module"], {"min": 1, "max": 8})
        self._patch(path, {"is_active": False})
        self.assertEqual(self._ids(request), [other["offering_id"]])
        self._patch(path, {"is_active": True})
        self.assertEqual(self._ids(request), [original, other["offering_id"]])
        self._patch(provider_path, {"status": "suspended"})
        self.assertEqual(self._ids(request), [])
        self._patch(provider_path, {"status": "active"})
        self.assertEqual(self._ids(request), [original, other["offering_id"]])
        for route, expected in ((path, [other["offering_id"]]), (provider_path, [])):
            etag = self.client.get(route, **_HEADERS)["ETag"]
            response = self.client.delete(route, HTTP_X_MDC_IF_MATCH=etag, **_HEADERS)
            self.assertEqual(response.status_code, 200, response.json())
            self.assertEqual(self._ids(request), expected)

    def test_current_graph_marker_and_pending_write_recovery(self):
        self._register("spur_gear")
        prior = self._revision()
        graph = requests.get(
            _GRAPH, auth=self.auth, headers={"Accept": "text/turtle"}, timeout=10
        )
        graph.raise_for_status()
        from rdflib import Graph

        legacy = Graph().parse(data=graph.text, format="turtle")
        legacy.remove((CATALOGUE_STATE_SUBJECT, CATALOGUE_PROJECTION_PREDICATE, None))
        response = requests.put(
            _GRAPH,
            auth=self.auth,
            data=legacy.serialize(format="turtle"),
            headers={"Content-Type": "text/turtle"},
            timeout=10,
        )
        response.raise_for_status()
        self.assertEqual(verify_current_catalogue_visibility(), prior)
        self.assertEqual(
            self._search(_search_example("spur_gear"), status=503),
            _fixture("responses/search_503.json"),
        )
        rebuild_service_discovery_catalogue()
        self.assertEqual(self._revision(), prior)
        with override_settings(
            SERVICE_DISCOVERY_FUSEKI_PASSWORD="invalid-task20c-credential"
        ):
            pending = self._patch(
                "/api/providers/example_spur_gear", {"country": "Sweden"}, status=503
            )
        self.assertEqual(pending["status"], "publication_pending")
        self.assertEqual(
            self._search(_search_example("spur_gear"), status=503),
            _fixture("responses/search_503.json"),
        )
        publication = ProviderPublication.objects.get(
            status=ProviderPublication.Status.SYNC_FAILED
        )
        count = ProviderPublication.objects.count()
        call_command(
            "sync_service_discovery_catalogue",
            publication_id=publication.pk,
            stdout=StringIO(),
        )
        self.assertEqual(ProviderPublication.objects.count(), count)
        revision = self._revision()
        self.assertNotEqual(prior, revision)
        self.assertEqual(
            self._search(_search_example("spur_gear"))["results"][0]["country"],
            "Sweden",
        )
        print(f"20C pending and recovery: {prior} -> {revision}", flush=True)

    def test_real_mutation_between_candidate_and_evidence_and_empty_guard(self):
        self._register("spur_gear")
        offer_path = "/api/offerings/example_spur_gear_manufacturing"
        original = transport.execute_fuseki_sparql_query
        for part, marker in (
            ("spur_gear", "Validated update"),
            ("crown_gear", "Empty guard update"),
        ):
            before = self._revision()
            mutations = []

            def mutate_after_candidate(query, **options):
                rows = original(query, **options)
                if not mutations and "?offeringSupportStatus" in query:
                    self._patch(
                        offer_path,
                        {
                            "family_capabilities": {"module": {"min": 1, "max": 12}},
                            "custom_offering_fields": {
                                "production_mode": marker,
                                "other_service_information": "Internal",
                            },
                        },
                    )
                    mutations.append(True)
                return rows

            with patch.object(
                transport,
                "execute_fuseki_sparql_query",
                side_effect=mutate_after_candidate,
            ):
                self._search(_classification(part), status=503)
            self.assertEqual(mutations, [True])
            after = self._revision()
            self.assertNotEqual(before, after)
            visible = self._search(_classification("spur_gear"))["results"][0]
            self.assertEqual(visible["family_capabilities"]["module"]["max"], 12)
            self.assertEqual(
                visible["custom_offering_fields"]["production_mode"], marker
            )
            self.assertNotIn(
                "other_service_information", visible["custom_offering_fields"]
            )
            print(f"20C revision race ({part}): {before} -> {after}", flush=True)

    def test_unavailable_transport_never_returns_later_backend(self):
        self._register("spur_gear")
        route = "http://mdc20c-fuseki:1/mdc_task20c"
        with override_settings(
            SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=route + "/sparql",
            SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=route + "/data?default",
        ), patch(
            "apps.search.service_discovery_runtime_search.search_service_discovery_catalog"
        ) as yaml, patch(
            "apps.search.service_discovery_runtime_search.search_service_discovery_catalog_via_local_rdf"
        ) as rdflib:
            self.assertEqual(
                self._search(_search_example("spur_gear"), status=503),
                _fixture("responses/search_503.json"),
            )
        yaml.assert_not_called()
        rdflib.assert_not_called()
