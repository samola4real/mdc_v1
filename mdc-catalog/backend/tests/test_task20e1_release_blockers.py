"""Task 20E.1 release-blocker checks with task-owned PostgreSQL and Fuseki."""

import hashlib
import json
import os
from copy import deepcopy
from io import StringIO
from unittest import skipUnless

import requests
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import DatabaseError, connection
from django.db.models import Count, Max
from django.test import TransactionTestCase, override_settings
from django.urls import resolve
from rdflib import Graph, Literal
from rest_framework.test import APIClient

from apps.api.contract_negotiation import _AVAILABLE_V2_OPERATIONS
from apps.ontology.service_discovery_rdf_mappings import MDC, provider_resource
from apps.providers.catalogue_sync_service import (
    CATALOGUE_PROJECTION_PREDICATE,
    CATALOGUE_REVISION_PREDICATE,
    CATALOGUE_STATE_SUBJECT,
    verify_current_catalogue_visibility,
)
from apps.providers.models import CatalogueSyncEvent, Offering, Provider, ProviderPublication
from apps.providers.service_discovery_db_repository import (
    get_service_discovery_provider_from_db,
    load_service_discovery_providers_from_db,
)
from apps.search.service_discovery_fuseki_service import execute_fuseki_sparql_query
from tests.test_task20b_v2_lifecycle import _PUBLICATION, _example, _rdf_record, _schema
from tests.test_task20c_v2_discovery import _SEARCH, _fixture, _search_example

_BASE = "http://mdc20e1-fuseki:3030/mdc_task20e1"
_QUERY = _BASE + "/sparql"
_GRAPH = _BASE + "/data?default"
_PROVIDER = "task20e1_spur_gear"
_OFFERING = "task20e1_spur_gear_manufacturing"
_ADDED = "task20e1_spur_gear_added"
_CONTROL = "task20e1_control"
_PROVIDER_PATH = f"/api/providers/{_PROVIDER}"
_OFFERINGS_PATH = f"{_PROVIDER_PATH}/offerings"
_OFFERING_PATH = f"/api/offerings/{_OFFERING}"
_VALIDATION = f"{_PUBLICATION}/validation"
_SERVICE_TOKEN = "isolated-task20e1-test"
_AUTH = {
    "HTTP_AUTHORIZATION": f"Bearer {_SERVICE_TOKEN}",
    "HTTP_X_MDC_ACTOR_ID": "task20e1_fixture_actor",
}
_V2 = {**_AUTH, "HTTP_X_MDC_CONTRACT_VERSION": "2.0"}
_OPERATIONS = (
    ("GET", "/api/catalog/filters"),
    ("POST", _VALIDATION),
    ("POST", _PUBLICATION),
    ("GET", _PROVIDER_PATH),
    ("PATCH", _PROVIDER_PATH),
    ("DELETE", _PROVIDER_PATH),
    ("GET", _OFFERINGS_PATH),
    ("POST", _OFFERINGS_PATH),
    ("GET", _OFFERING_PATH),
    ("PATCH", _OFFERING_PATH),
    ("DELETE", _OFFERING_PATH),
    ("POST", _SEARCH),
)


@skipUnless(os.getenv("MDC_TEST20E1_REAL") == "1", "Requires Task 20E.1 PostgreSQL and Fuseki")
@override_settings(
    MDC_API_V2_ENABLED=True,
    MDC_PROVIDER_PUBLICATION_ENABLED=True,
    MDC_PROVIDER_VALIDATION_ENABLED=True,
    MDC_PROVIDER_CONCURRENCY_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN=_SERVICE_TOKEN,
    MDC_CATALOG_AUTO_SYNC_ENABLED=True,
    MDC_CATALOG_SYNC_ENABLED=True,
    SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=_QUERY,
    SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=_GRAPH,
)
class Task20E1RealTests(TransactionTestCase):
    def setUp(self):
        self.assertEqual(connection.vendor, "postgresql")
        self.assertEqual(connection.settings_dict["HOST"], "mdc20b-postgres")
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            self.assertEqual(cursor.fetchone(), ("test_mdc20b",))
        self.assertEqual(settings.SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT, _QUERY)
        self.assertEqual(settings.SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT, _GRAPH)
        self.session = requests.Session()
        self.session.trust_env = False
        self.auth = (
            settings.SERVICE_DISCOVERY_FUSEKI_USERNAME,
            settings.SERVICE_DISCOVERY_FUSEKI_PASSWORD,
        )
        self.assertTrue(all(self.auth))
        self.addCleanup(self.session.close)
        self._put_graph(Graph())
        self.addCleanup(self._put_graph, Graph())
        self.client = APIClient()
        self.payload = _example("spur_gear")
        self.payload.pop("contract_version")
        self.payload["provider_id"] = _PROVIDER
        self.payload["offerings"][0]["offering_id"] = _OFFERING
        self.search = _search_example("spur_gear")
        self.expected = _fixture("consumer/spur_gear_response.json")
        self.expected["results"][0].update(provider_id=_PROVIDER, offering_id=_OFFERING)

    def _put_graph(self, graph):
        self.session.put(
            _GRAPH, data=graph.serialize(format="turtle"), auth=self.auth,
            headers={"Content-Type": "text/turtle"}, timeout=10,
        ).raise_for_status()

    def _graph(self):
        response = self.session.get(
            _GRAPH, auth=self.auth, headers={"Accept": "text/turtle"}, timeout=10,
        )
        response.raise_for_status()
        return Graph().parse(data=response.content, format="turtle")

    def _revision(self):
        watermark = CatalogueSyncEvent.objects.aggregate(total=Count("pk"), latest=Max("created_at"))
        latest = watermark["latest"].isoformat() if watermark["latest"] is not None else "none"
        return hashlib.sha256(f"{watermark['total']}:{latest}".encode()).hexdigest()

    def _markers(self):
        return execute_fuseki_sparql_query(
            f"""SELECT ?revision ?projection WHERE {{
                <{CATALOGUE_STATE_SUBJECT}> <{CATALOGUE_REVISION_PREDICATE}> ?revision .
                OPTIONAL {{ <{CATALOGUE_STATE_SUBJECT}> <{CATALOGUE_PROJECTION_PREDICATE}> ?projection }}
            }}""",
            endpoint=_QUERY,
        )

    def _assert_current(self):
        revision = self._revision()
        markers = self._markers()
        self.assertEqual(len(markers), 1)
        self.assertEqual({key: str(value) for key, value in markers[0].items()}, {
            "revision": revision, "projection": "2.0",
        })
        self.assertEqual(verify_current_catalogue_visibility(require_v2_projection=True), revision)
        return revision

    def _register(self):
        response = self.client.post(_PUBLICATION, self.payload, format="json", **_V2)
        self.assertEqual(response.status_code, 201, response.json())
        self.assertEqual(response.json()["status"], "completed")
        return response

    def _search(self, expected, status=200):
        response = self.client.post(_SEARCH, self.search, format="json", **_V2)
        self.assertEqual(response.status_code, status, response.json())
        if status == 200:
            _schema("SearchResponse").validate(response.json())
            self.assertEqual(response.json(), expected)
        else:
            self.assertEqual(response.json()["error"]["code"], "service_discovery_search_unavailable")
        return response

    def _guard(self, persisted, unfinished):
        log = StringIO()
        if persisted:
            with self.assertRaisesMessage(CommandError, "persisted v2 lifecycle publications exist"):
                call_command("check_stage_b_rollback_boundary", stdout=log)
        else:
            call_command("check_stage_b_rollback_boundary", stdout=log)
        self.assertEqual(json.loads(log.getvalue()), {
            "persisted_v2_publications": persisted,
            "pending_or_failed_v2_publications": unfinished,
            "stage_b_rollback": "blocked" if persisted else "compatibility_review_required",
        })

    def test_guard_uses_read_only_postgres_and_fails_closed(self):
        checked = []

        def observe(execute, sql, params, many, context):
            if sql.startswith("SELECT") and "providers_providerpublication" in sql:
                execute("SHOW transaction_read_only", None, False, context)
                checked.append(context["cursor"].fetchone())
            return execute(sql, params, many, context)

        with connection.execute_wrapper(observe):
            self._guard(0, 0)
        self.assertTrue(checked)
        self.assertEqual(set(checked), {("on",)})

        audit = ProviderPublication.objects.create(
            provider_id_snapshot=_PROVIDER, operation=ProviderPublication.Operation.CREATE,
            contract_version="2.0", status=ProviderPublication.Status.REJECTED,
        )
        self._guard(0, 0)
        CatalogueSyncEvent.objects.create(
            publication=audit, entity_type=CatalogueSyncEvent.EntityType.PROVIDER,
            entity_id=_PROVIDER, operation=CatalogueSyncEvent.Operation.UPSERT,
        )
        with self.assertRaisesMessage(CommandError, "audit could not be established"):
            call_command("check_stage_b_rollback_boundary")

        def unavailable(execute, sql, params, many, context):
            if "providers_providerpublication" in sql:
                raise DatabaseError("test-only connection error")
            return execute(sql, params, many, context)

        with connection.execute_wrapper(unavailable):
            with self.assertRaisesMessage(CommandError, "audit could not be established"):
                call_command("check_stage_b_rollback_boundary")

    def test_six_lifecycle_writes_cross_boundary_and_recover_without_replay(self):
        control = Provider.objects.create(
            provider_id=_CONTROL, provider_name="Task 20E.1 control", country="Finland",
            status=Provider.Status.ACTIVE,
        )
        call_command("sync_service_discovery_catalogue", rebuild=True, stdout=StringIO())
        control_rows = Provider.objects.filter(pk=control.pk).values().get()
        control_graph = _rdf_record(self._graph(), provider_resource(_CONTROL))
        self.assertTrue(control_graph)
        self._guard(0, 0)
        expected = deepcopy(self.expected)
        added = {**self.payload["offerings"][0], "offering_id": _ADDED}
        operations = (
            ("post", _PUBLICATION, self.payload, None, "create", (_OFFERING,)),
            ("patch", _PROVIDER_PATH, {"provider_name": "Task 20E.1 updated"}, None, "update", (_OFFERING,)),
            ("post", _OFFERINGS_PATH, added, _ADDED, "update", (_ADDED, _OFFERING)),
            ("patch", _OFFERING_PATH, {"offering_name": "Updated spur gear"}, _OFFERING, "update", (_ADDED, _OFFERING)),
            ("delete", f"/api/offerings/{_ADDED}", None, _ADDED, "delete", (_OFFERING,)),
            ("delete", _PROVIDER_PATH, None, None, "delete", ()),
        )
        registration_id = None
        for index, (method, path, payload, offering_id, operation, offered) in enumerate(operations, 1):
            with self.subTest(method=method, path=path):
                before = self._assert_current()
                prior_ids = set(ProviderPublication.objects.values_list("pk", flat=True))
                headers = dict(_V2)
                if method in {"patch", "delete"}:
                    headers["HTTP_X_MDC_IF_MATCH"] = self.client.get(path, **_V2)["ETag"]
                with override_settings(SERVICE_DISCOVERY_FUSEKI_PASSWORD="incorrect-task20e1-password"):
                    response = getattr(self.client, method)(path, payload, format="json", **headers)
                receipt = response.json()
                self.assertEqual(response.status_code, 503, receipt)
                schema = {
                    "create": "RegistrationReceiptPending",
                }.get(operation, "OfferingReceiptPending" if offering_id else "ProviderReceiptPending")
                _schema(schema).validate(receipt)
                if operation == "create":
                    self.assertEqual(receipt["offering_ids"], [_OFFERING])
                self.assertEqual(receipt["status"], "publication_pending")
                self.assertEqual(receipt["provider_id"], _PROVIDER)
                self.assertEqual(receipt.get("offering_id"), offering_id)
                self.assertEqual(receipt["error"]["code"], "catalogue_publication_incomplete")
                publication = ProviderPublication.objects.exclude(pk__in=prior_ids).get()
                self.assertEqual(publication.provider_id_snapshot, _PROVIDER)
                self.assertEqual((publication.contract_version, publication.operation), ("2.0", operation))
                self.assertIsNotNone(publication.persisted_at)
                self.assertEqual(publication.status, ProviderPublication.Status.SYNC_FAILED)
                failed_events = list(publication.sync_events.order_by("pk").values_list("pk", "status", "attempt_count"))
                self.assertTrue(failed_events)
                self.assertTrue(all(status == "failed" and attempts == 1 for _, status, attempts in failed_events))
                self.assertEqual(tuple(Offering.objects.order_by("offering_id").values_list("offering_id", flat=True)), offered)
                if index == 2:
                    self.assertEqual(Provider.objects.get(provider_id=_PROVIDER).provider_name, "Task 20E.1 updated")
                if index == 4:
                    self.assertEqual(Offering.objects.get(offering_id=_OFFERING).offering_name, "Updated spur gear")
                if index == 6:
                    self.assertFalse(Provider.objects.filter(provider_id=_PROVIDER).exists())
                    self.assertFalse(ProviderPublication.objects.exclude(provider__isnull=True).exists())
                    self.assertEqual(ProviderPublication.objects.get(pk=registration_id).normalized_payload, {})
                if index == 1:
                    registration_id = publication.pk
                self.assertEqual(str(self._markers()[0]["revision"]), before)
                self.assertNotEqual(self._revision(), before)
                self._search(None, status=503)
                self._guard(index, 1)

                command = "sync_service_discovery_catalogue"
                log = StringIO()
                call_command(command, publication_id=publication.pk, stdout=log)
                self.assertIn("selected=1; succeeded=1; failed=0; noop=0", log.getvalue())
                after = self._assert_current()
                self.assertNotEqual(before, after)
                publication.refresh_from_db()
                self.assertEqual(publication.status, ProviderPublication.Status.SYNCED)
                settled_events = [(pk, "succeeded", 2) for pk, _, _ in failed_events]
                self.assertEqual(
                    list(publication.sync_events.order_by("pk").values_list("pk", "status", "attempt_count")),
                    settled_events,
                )
                canonical_after_recovery = tuple(Offering.objects.order_by("pk").values_list("pk", "updated_at"))
                log = StringIO()
                call_command(command, publication_id=publication.pk, stdout=log)
                self.assertIn("selected=1; succeeded=0; failed=0; noop=1; events=0", log.getvalue())
                self.assertEqual(tuple(Offering.objects.order_by("pk").values_list("pk", "updated_at")), canonical_after_recovery)
                self.assertEqual(ProviderPublication.objects.count(), index)
                self.assertEqual(self._assert_current(), after)
                self.assertFalse(CatalogueSyncEvent.objects.exclude(status="succeeded").exists())
                self._guard(index, 0)

                if index == 2:
                    expected["results"][0]["provider_name"] = "Task 20E.1 updated"
                if index == 3:
                    expected["results"].insert(0, {**expected["results"][0], "offering_id": _ADDED})
                if index == 4:
                    expected["results"][1]["offering_name"] = "Updated spur gear"
                if index == 5:
                    expected["results"].pop(0)
                if index == 6:
                    expected["results"].clear()
                expected["result_count"] = len(expected["results"])
                self._search(expected)
                self.assertEqual(Provider.objects.filter(pk=control.pk).values().get(), control_rows)
                self.assertEqual(_rdf_record(self._graph(), provider_resource(_CONTROL)), control_graph)
                print(f"20E.1 recovery {method.upper()} {path}: {publication.pk}; 503 -> settled -> noop; {before} -> {after}", flush=True)

    def test_disabled_v2_rebuild_prepares_complete_authoritative_graph(self):
        self._register()
        revision = self._assert_current()
        self._search(self.expected)
        v1_body = {key: self.search[key] for key in ("request_id", "service_category", "part_family", "part_type")}
        v1_body["consumer_id"] = "task20e1_read_only"
        v1_before = self.client.post(_SEARCH, v1_body, format="json", **_AUTH)
        self.assertEqual(v1_before.status_code, 200, v1_before.json())
        self.assertEqual(v1_before.json()["result_count"], 1)
        graph = self._graph()
        self.assertEqual(len(set(graph.objects(None, MDC.productionMode))), 1)
        self.assertEqual(len(set(graph.objects(None, MDC.industriesServedJson))), 1)

        with override_settings(MDC_API_V2_ENABLED=False):
            call_command("sync_service_discovery_catalogue", rebuild=True, stdout=StringIO())
            self.assertEqual(self._assert_current(), revision)
            default_record = load_service_discovery_providers_from_db()[0]
            self.assertEqual(default_record, get_service_discovery_provider_from_db(_PROVIDER))
            self.assertNotIn("custom_offering_fields", default_record["offerings"][0])
            complete_record = load_service_discovery_providers_from_db(include_v2_projection=True)[0]
            self.assertEqual(
                complete_record["offerings"][0]["custom_offering_fields"],
                self.expected["results"][0]["custom_offering_fields"],
            )
            self.assertEqual(self.client.get("/api/catalog/filters", **_V2).status_code, 400)
            v1_after = self.client.post(_SEARCH, v1_body, format="json", **_AUTH)
            self.assertEqual(v1_after.json(), v1_before.json())
        graph = self._graph()
        self.assertIn(MDC.NumberOfTeeth, set(graph.objects()))
        self.assertEqual(set(graph.objects(None, MDC.productionMode)), {Literal("Batch manufacturing")})
        self.assertEqual(
            set(graph.objects(None, MDC.industriesServedJson)),
            {Literal(json.dumps(["Industrial machinery"]))},
        )
        self._search(self.expected)
        print(f"20E.3 API v2 off rebuild: {revision}; one revision, one v2 marker, both Option B business values and teeth; unchanged v1; v2 Option B 200 without rebuild", flush=True)

    def test_missing_wrong_and_stale_projection_graph_refused(self):
        self._register()
        original = self._graph()
        context = (CATALOGUE_STATE_SUBJECT, CATALOGUE_PROJECTION_PREDICATE)
        for marker in (None, Literal("1.0"), Literal("2.0")):
            with self.subTest(marker=marker):
                graph = Graph()
                graph += original
                graph.remove((*context, None))
                if marker is not None:
                    graph.add((*context, marker))
                if marker == Literal("2.0"):
                    graph.set((CATALOGUE_STATE_SUBJECT, CATALOGUE_REVISION_PREDICATE, Literal("stale")))
                self._put_graph(graph)
                self._search(None, status=503)

    def test_conflicting_projection_versions_should_be_refused(self):
        self._register()
        graph = self._graph()
        graph.add((CATALOGUE_STATE_SUBJECT, CATALOGUE_PROJECTION_PREDICATE, Literal("1.0")))
        self._put_graph(graph)
        self.assertEqual(len(self._markers()), 2)
        response = self.client.post(_SEARCH, self.search, format="json", **_V2)
        print(f"20E.1 conflicting projection values 1.0 and 2.0: actual HTTP {response.status_code}, expected 503", flush=True)
        self.assertEqual(response.status_code, 503)

    def test_contract_selection_matrix(self):
        self.assertEqual(
            {(resolve(path).url_name, method) for method, path in _OPERATIONS},
            _AVAILABLE_V2_OPERATIONS,
        )
        self._register()
        before = self._assert_current()
        snapshots = [list(model.objects.order_by("pk").values()) for model in (
            Provider, Offering, ProviderPublication, CatalogueSyncEvent,
        )]
        with override_settings(MDC_API_V2_ENABLED=False):
            for method, path in _OPERATIONS:
                with self.subTest(gate="off", method=method, path=path):
                    response = self.client.generic(method, path, **_V2)
                    self.assertEqual(response.status_code, 400, response.json())
                    self.assertEqual(response.json()["error"]["code"], "unsupported_contract_version")
                    if method in {"POST", "PATCH"}:
                        for headers in (_AUTH, {**_AUTH, "HTTP_X_MDC_CONTRACT_VERSION": "1.0"}):
                            response = self.client.generic(
                                method, path, json.dumps({"contract_version": "2.0"}),
                                "application/json", **headers,
                            )
                            self.assertEqual(response.status_code, 400, response.json())
                            self.assertEqual(response.json()["error"]["code"], "unsupported_contract_version")
            for method, path in _OPERATIONS:
                if method != "GET":
                    continue
                default = self.client.get(path, **_AUTH)
                explicit = self.client.get(path, **_AUTH, HTTP_X_MDC_CONTRACT_VERSION="1.0")
                self.assertEqual(default.status_code, 200)
                self.assertEqual(default.json(), explicit.json())
                self.assertEqual(default.get("ETag"), explicit.get("ETag"))
        self.assertEqual(snapshots, [list(model.objects.order_by("pk").values()) for model in (
            Provider, Offering, ProviderPublication, CatalogueSyncEvent,
        )])
        self.assertEqual(self._assert_current(), before)
        for method, path in _OPERATIONS:
            if method == "GET":
                response = self.client.get(path, **_V2)
                self.assertEqual(response.status_code, 200, response.json())
                self.assertEqual(response.json()["contract_version"], "2.0")
        for headers in (_AUTH, _V2):
            valid = self.client.post(
                _VALIDATION, {**self.payload, "contract_version": "2.0"}, format="json", **headers,
            )
            self.assertEqual(valid.status_code, 200, valid.json())
            _schema("ValidationSuccess").validate(valid.json())
        self._search(self.expected)
        for method, path in _OPERATIONS:
            if method not in {"POST", "PATCH"}:
                continue
            response = self.client.generic(
                method, path, json.dumps({"contract_version": "1.0"}), "application/json", **_V2,
            )
            self.assertEqual(response.status_code, 400, response.json())
            self.assertEqual(response.json()["error"]["code"], "unsupported_contract_version")
        self.assertEqual(snapshots, [list(model.objects.order_by("pk").values()) for model in (
            Provider, Offering, ProviderPublication, CatalogueSyncEvent,
        )])
        self.assertEqual(self._assert_current(), before)

        extra = {**self.payload["offerings"][0], "offering_id": _ADDED}
        writes = (
            ("PATCH", _PROVIDER_PATH, {"provider_name": "Task 20E.1 revised"}, 200, "ProviderReceipt"),
            ("POST", _OFFERINGS_PATH, extra, 201, "OfferingReceipt"),
            ("PATCH", _OFFERING_PATH, {"offering_name": "Revised spur gear"}, 200, "OfferingReceipt"),
            ("DELETE", _OFFERING_PATH, None, 200, "OfferingReceipt"),
            ("DELETE", _PROVIDER_PATH, None, 200, "ProviderReceipt"),
        )
        for method, path, payload, status, schema in writes:
            with self.subTest(gate="on", method=method, path=path):
                headers = dict(_V2)
                if method != "POST":
                    headers["HTTP_X_MDC_IF_MATCH"] = self.client.get(path, **_V2)["ETag"]
                if payload is not None:
                    payload = {**payload, "contract_version": "2.0"}
                    del headers["HTTP_X_MDC_CONTRACT_VERSION"]
                response = getattr(self.client, method.lower())(path, payload, format="json", **headers)
                self.assertEqual(response.status_code, status, response.json())
                _schema(schema).validate(response.json())
                self.assertEqual(response.json()["status"], "completed")
        self.assertFalse(Provider.objects.exists())
        self._assert_current()
