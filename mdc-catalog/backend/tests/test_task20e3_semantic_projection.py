"""Projection and publication-integrity checks on task-owned PostgreSQL and Fuseki."""

import os
from copy import deepcopy
from io import StringIO
from unittest import skipUnless
from unittest.mock import patch

import requests
from django.conf import settings
from django.core.management import call_command
from django.db import connection, transaction
from django.test import SimpleTestCase, TransactionTestCase, override_settings
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import XSD
from rest_framework.test import APIClient

from apps.api.lifecycle_v2_response import write_receipt
from apps.ontology.service_discovery_rdf_mappings import MDC, offering_resource
from apps.providers import catalogue_sync_service as sync
from apps.providers.models import CatalogueSyncEvent, Offering, Provider, ProviderPublication
from tests.test_task20b_v2_lifecycle import _example, _schema
from tests.test_task20c_v2_discovery import _fixture, _search_example


_STATE = sync.CATALOGUE_STATE_SUBJECT
_REVISION = sync.CATALOGUE_REVISION_PREDICATE
_PROJECTION = sync.CATALOGUE_PROJECTION_PREDICATE
_CURRENT = Literal(sync.CATALOGUE_PROJECTION_VERSION)
_BASE = "http://mdc20e3-fuseki:3030/mdc_task20e3"
_QUERY = _BASE + "/sparql"
_GRAPH = _BASE + "/data?default"
_PROVIDER = "task20e3_gear"
_OFFERING = "task20e3_gear_manufacturing"
_SEARCH = "/api/service-discovery/search"
_PUBLICATION = "/api/provider-publication"
_TOKEN = "isolated-task20e3-service"
_AUTH = {
    "HTTP_AUTHORIZATION": f"Bearer {_TOKEN}",
    "HTTP_X_MDC_ACTOR_ID": "task20e3_fixture_actor",
}
_V2 = {**_AUTH, "HTTP_X_MDC_CONTRACT_VERSION": "2.0"}


class ProjectionMarkerQueryTests(SimpleTestCase):
    def test_revision_and_projection_cardinality_in_one_query(self):
        graph = Graph()
        graph.add((_STATE, _REVISION, Literal("revision")))

        def evaluate(query, **_kwargs):
            return [row.asdict() for row in graph.query(query)]

        with patch.object(sync, "execute_fuseki_sparql_query", side_effect=evaluate):
            self.assertEqual(sync._query_visible_revision(query_endpoint=_QUERY), "revision")
            with self.assertRaises(sync.CatalogueSyncVisibilityError):
                sync._query_visible_revision(query_endpoint=_QUERY, require_v2_projection=True)
            graph.add((_STATE, _PROJECTION, _CURRENT))
            self.assertEqual(
                sync._query_visible_revision(query_endpoint=_QUERY, require_v2_projection=True),
                "revision",
            )
            graph.add((_STATE, _PROJECTION, Literal("2.0", lang="en")))
            self.assertEqual(sync._query_visible_revision(query_endpoint=_QUERY), "revision")
            with self.assertRaises(sync.CatalogueSyncVisibilityError):
                sync._query_visible_revision(query_endpoint=_QUERY, require_v2_projection=True)
            graph.remove((_STATE, _PROJECTION, Literal("2.0", lang="en")))
            graph.add((_STATE, _REVISION, Literal("another-revision")))
            with self.assertRaises(sync.CatalogueSyncVisibilityError):
                sync._query_visible_revision(query_endpoint=_QUERY, require_v2_projection=True)

    def test_completeness_validation_rejects_mismatched_and_extra_terms(self):
        provider = _fixture("provider/spur_gear.json")
        offering = provider["offerings"][0]
        subject = offering_resource(offering["offering_id"])
        graph = Graph()
        graph.add((subject, MDC.productionMode, Literal("Batch manufacturing")))
        graph.add((subject, MDC.industriesServedJson, Literal('["Industrial machinery"]')))
        sync._validate_business_projection(graph, [provider])

        graph.add((subject, MDC.productionMode, Literal("Batch manufacturing", lang="en")))
        with self.assertRaises(sync.ServiceDiscoveryRdfGenerationError):
            sync._validate_business_projection(graph, [provider])

        graph.remove((subject, MDC.productionMode, None))
        del offering["custom_offering_fields"]["production_mode"]
        sync._validate_business_projection(graph, [provider])

        graph.set((subject, MDC.industriesServedJson, Literal('["Different industry"]')))
        with self.assertRaises(sync.ServiceDiscoveryRdfGenerationError):
            sync._validate_business_projection(graph, [provider])


@skipUnless(os.getenv("MDC_TEST20E3_REAL") == "1", "Requires Task 20E.3 PostgreSQL and Fuseki")
@override_settings(
    MDC_API_V2_ENABLED=True,
    MDC_PROVIDER_PUBLICATION_ENABLED=True,
    MDC_PROVIDER_CONCURRENCY_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN=_TOKEN,
    MDC_CATALOG_AUTO_SYNC_ENABLED=True,
    MDC_CATALOG_SYNC_ENABLED=True,
    SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=_QUERY,
    SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=_GRAPH,
)
class ProjectionPublicationRealTests(TransactionTestCase):
    def setUp(self):
        self.assertEqual(connection.vendor, "postgresql")
        self.assertEqual(connection.settings_dict["HOST"], "mdc20b-postgres")
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database(), current_user")
            self.assertEqual(cursor.fetchone(), ("test_mdc20b", "task20e3"))
        self.auth = (
            settings.SERVICE_DISCOVERY_FUSEKI_USERNAME,
            settings.SERVICE_DISCOVERY_FUSEKI_PASSWORD,
        )
        self.assertTrue(all(self.auth))
        self.session = requests.Session()
        self.session.trust_env = False
        self.addCleanup(self.session.close)
        self._put(Graph())
        self.addCleanup(self._put, Graph())
        self.client = APIClient()
        self.payload = _example("spur_gear")
        self.payload["provider_id"] = _PROVIDER
        self.payload["offerings"][0]["offering_id"] = _OFFERING
        self.search = _search_example("spur_gear")
        self.expected = _fixture("consumer/spur_gear_response.json")
        self.expected["results"][0].update(provider_id=_PROVIDER, offering_id=_OFFERING)

    def _put(self, graph):
        turtle = graph.serialize(format="turtle") if isinstance(graph, Graph) else graph
        self.session.put(
            _GRAPH, data=turtle, auth=self.auth,
            headers={"Content-Type": "text/turtle"}, timeout=10,
        ).raise_for_status()

    def _graph(self):
        response = self.session.get(
            _GRAPH, auth=self.auth, headers={"Accept": "text/turtle"}, timeout=10,
        )
        response.raise_for_status()
        return Graph().parse(data=response.content, format="turtle")

    def _register(self, *, status=201):
        response = self.client.post(_PUBLICATION, self.payload, format="json", **_V2)
        self.assertEqual(response.status_code, status, response.json())
        if status == 201:
            _schema("RegistrationReceipt").validate(response.json())
            self.assertEqual(response.json()["status"], "completed")
        else:
            self._assert_pending(response.json())
        return ProviderPublication.objects.get()

    def _assert_pending(self, receipt):
        _schema("RegistrationReceiptPending").validate(receipt)
        self.assertEqual(receipt["contract_version"], "2.0")
        self.assertEqual(receipt["status"], "publication_pending")
        self.assertEqual(receipt["provider_id"], _PROVIDER)
        self.assertEqual(receipt["offering_ids"], [_OFFERING])
        self.assertEqual(receipt["error"]["code"], "catalogue_publication_incomplete")

    def _assert_discovery(self, expected, *, status=200):
        response = self.client.post(_SEARCH, self.search, format="json", **_V2)
        self.assertEqual(response.status_code, status, response.json())
        if status == 200:
            self.assertEqual(response.json(), expected)
        else:
            self.assertEqual(response.json()["error"]["code"], "service_discovery_search_unavailable")

    def _v1(self):
        body = {key: self.search[key] for key in ("request_id", "service_category", "part_family", "part_type")}
        body["consumer_id"] = "task20e3_fixture_consumer"
        response = self.client.post(_SEARCH, body, format="json", **_AUTH)
        self.assertEqual(response.status_code, 200, response.json())
        return response.json()

    def _canonical_rows(self):
        return (
            Provider.objects.filter(provider_id=_PROVIDER).values().get(),
            Offering.objects.filter(offering_id=_OFFERING).values().get(),
        )

    def _audit_rows(self):
        return (
            list(ProviderPublication.objects.order_by("pk").values()),
            list(CatalogueSyncEvent.objects.order_by("pk").values()),
        )

    def _assert_failed(self, publication, *, attempts, code):
        publication.refresh_from_db()
        self.assertEqual(publication.contract_version, "2.0")
        self.assertIsNotNone(publication.persisted_at)
        self.assertEqual(publication.status, ProviderPublication.Status.SYNC_FAILED)
        events = publication.sync_events.all()
        self.assertEqual(events.count(), 2)
        self.assertEqual(
            events.filter(status="failed", attempt_count=attempts, last_error=code).count(), 2,
        )
        return set(events.values_list("pk", flat=True))

    def test_exact_marker_matrix_and_v1_revision_only_parity(self):
        self._register()
        self._assert_discovery(self.expected)
        current_revision = sync.verify_current_catalogue_visibility(require_v2_projection=True)
        self.assertEqual(set(self._graph().objects(_STATE, _PROJECTION)), {_CURRENT})
        v1 = self._v1()
        self.assertEqual(v1["result_count"], 1)
        valid = self._graph()
        cases = (
            ("missing", [], [Literal(current_revision)]),
            ("wrong", [Literal("1.0")], [Literal(current_revision)]),
            ("conflicting", [_CURRENT, Literal("1.0")], [Literal(current_revision)]),
            ("distinct IRI", [_CURRENT, URIRef("urn:task20e3:projection")], [Literal(current_revision)]),
            ("typed number", [Literal("2.0", datatype=XSD.decimal)], [Literal(current_revision)]),
            ("language tag", [Literal("2.0", lang="en")], [Literal(current_revision)]),
            ("valid plus language tag", [_CURRENT, Literal("2.0", lang="en")], [Literal(current_revision)]),
            ("invalid revision cardinality", [_CURRENT], [Literal(current_revision), Literal("other")]),
            ("missing revision", [_CURRENT], []),
            ("language-tagged revision", [_CURRENT], [Literal(current_revision, lang="en")]),
            ("wrong revision datatype", [_CURRENT], [Literal(current_revision, datatype=URIRef("urn:task20e3:type"))]),
            ("stale revision", [_CURRENT], [Literal("obsolete")]),
        )
        for name, markers, revisions in cases:
            with self.subTest(case=name):
                graph = Graph() + valid
                graph.remove((_STATE, _PROJECTION, None))
                graph.remove((_STATE, _REVISION, None))
                for marker in markers:
                    graph.add((_STATE, _PROJECTION, marker))
                for revision in revisions:
                    graph.add((_STATE, _REVISION, revision))
                self._put(graph)
                remote = self._graph()
                self.assertEqual(set(remote.objects(_STATE, _PROJECTION)), set(markers))
                self.assertEqual(set(remote.objects(_STATE, _REVISION)), set(revisions))
                self._assert_discovery(None, status=503)
                if name in {"missing", "conflicting"}:
                    self.assertEqual(self._v1(), v1)
                print(f"20E.3 marker {name}: v2 search 503", flush=True)

        triple = f"\n{_STATE.n3()} {_PROJECTION.n3()} {_CURRENT.n3()} .\n"
        self._put(valid.serialize(format="turtle") + triple + triple)
        self.assertEqual(set(self._graph().objects(_STATE, _PROJECTION)), {_CURRENT})
        self.assertEqual(sync.verify_current_catalogue_visibility(require_v2_projection=True), current_revision)
        self._assert_discovery(self.expected)
        print(f"20E.3 marker valid and duplicate Turtle triples: one RDF term, v2 search 200, revision {current_revision}", flush=True)

    def test_omitted_and_unrepresentable_business_values_remain_absent(self):
        self.payload["offerings"][0]["custom_offering_fields"] = {"other_service_information": "Lifecycle only"}
        self._register()
        expected = deepcopy(self.expected)
        expected["results"][0].pop("custom_offering_fields")
        self._assert_discovery(expected)
        # Reproduce historical stored input that is unrepresentable under the existing allowlist.
        Offering.objects.filter(offering_id=_OFFERING).update(
            custom_offering_fields={"production_mode": " ", "industries_served": [""]},
        )
        with override_settings(MDC_API_V2_ENABLED=False):
            sync.rebuild_service_discovery_catalogue()
        graph = self._graph()
        self.assertFalse(set(graph.objects(None, MDC.productionMode)))
        self.assertFalse(set(graph.objects(None, MDC.industriesServedJson)))
        self.assertEqual(set(graph.objects(_STATE, _PROJECTION)), {_CURRENT})
        self._assert_discovery(expected)

    def test_omitted_graph_value_is_rejected_before_marker_or_put(self):
        build_graph = sync.build_service_discovery_graph

        def omit_value(*args, **kwargs):
            graph = build_graph(*args, **kwargs)
            graph.remove((None, MDC.productionMode, None))
            return graph

        with (
            patch.object(sync, "build_service_discovery_graph", side_effect=omit_value),
            patch.object(sync, "_add_catalogue_revision", wraps=sync._add_catalogue_revision) as mark,
            patch.object(
                sync, "replace_service_discovery_graph_in_fuseki",
                wraps=sync.replace_service_discovery_graph_in_fuseki,
            ) as put,
        ):
            publication = self._register(status=503)
        mark.assert_not_called()
        put.assert_not_called()
        self.assertFalse(len(self._graph()))
        event_ids = self._assert_failed(publication, attempts=1, code="rdf_generation_error")
        canonical = self._canonical_rows()

        with transaction.atomic():
            with self.assertRaises(sync.CatalogueSyncTransactionError):
                sync.process_publication_sync(publication.pk, verify_visibility=False)
        self.assertEqual(self._assert_failed(publication, attempts=1, code="rdf_generation_error"), event_ids)

        log = StringIO()
        call_command("sync_service_discovery_catalogue", publication_id=publication.pk, stdout=log)
        self.assertIn("selected=1; succeeded=1; failed=0; noop=0", log.getvalue())
        self.assertEqual(self._canonical_rows(), canonical)
        self.assertEqual(ProviderPublication.objects.count(), 1)
        self.assertEqual(set(publication.sync_events.values_list("pk", flat=True)), event_ids)
        self._assert_discovery(self.expected)
        print(f"20E.3 completeness failure: {publication.pk}; 503, no marker writer or PUT; original UUID recovered", flush=True)

    def test_missing_and_conflicting_publication_confirmation_are_retryable(self):
        real_replace = sync.replace_service_discovery_graph_in_fuseki

        def replace_then_remove_marker(*args, **kwargs):
            real_replace(*args, **kwargs)
            corrupt = self._graph()
            corrupt.remove((_STATE, _PROJECTION, None))
            self._put(corrupt)

        def replace_then_conflict(*args, **kwargs):
            real_replace(*args, **kwargs)
            corrupt = self._graph()
            corrupt.add((_STATE, _PROJECTION, Literal("1.0")))
            self._put(corrupt)

        # Fault injection acts after each genuine Graph Store PUT to the isolated dataset.
        with patch.object(sync, "replace_service_discovery_graph_in_fuseki", side_effect=replace_then_remove_marker):
            publication = self._register(status=503)
        revision = sync.verify_current_catalogue_visibility()
        self.assertFalse(set(self._graph().objects(_STATE, _PROJECTION)))
        ids = self._assert_failed(publication, attempts=1, code="query_visibility_error")
        canonical = self._canonical_rows()
        self._assert_discovery(None, status=503)

        for attempts, injector, markers in (
            (2, replace_then_remove_marker, set()),
            (3, replace_then_conflict, {_CURRENT, Literal("1.0")}),
        ):
            with patch.object(sync, "replace_service_discovery_graph_in_fuseki", side_effect=injector):
                result = sync.process_publication_sync(publication.pk, verify_visibility=False)
            self.assertEqual(result, {
                "status": "failed", "event_count": 2, "triple_count": 0, "failure_code": "query_visibility_error",
            })
            self.assertEqual(sync.verify_current_catalogue_visibility(), revision)
            self.assertEqual(set(self._graph().objects(_STATE, _PROJECTION)), markers)
            self.assertEqual(self._assert_failed(publication, attempts=attempts, code="query_visibility_error"), ids)

        # No optional visibility flag or public v2 feature flag is needed on recovery.
        with override_settings(MDC_API_V2_ENABLED=False, MDC_CATALOG_AUTO_SYNC_ENABLED=False):
            recovered = sync.process_publication_sync(publication.pk)
            self.assertEqual(recovered["status"], "succeeded")
            self.assertEqual(recovered["revision"], revision)
            second = sync.process_publication_sync(publication.pk)
            self.assertEqual(second, {"status": "noop", "event_count": 0, "triple_count": 0})
        publication.refresh_from_db()
        self.assertEqual(publication.status, ProviderPublication.Status.SYNCED)
        self.assertEqual(set(publication.sync_events.values_list("pk", flat=True)), ids)
        self.assertEqual(publication.sync_events.filter(status="succeeded", attempt_count=4).count(), 2)
        self.assertEqual(sync.verify_current_catalogue_visibility(require_v2_projection=True), revision)
        self.assertEqual(set(self._graph().objects(_STATE, _PROJECTION)), {_CURRENT})
        self.assertEqual(self._canonical_rows(), canonical)
        self.assertEqual(ProviderPublication.objects.count(), 1)
        self._assert_discovery(self.expected)
        print(f"20E.3 publication {publication.pk}: missing -> 503, missing/conflicting with optional flag false -> failed, off-state retry -> synced, repeat -> noop; revision {revision}", flush=True)

    def test_settled_v2_noop_refuses_corruption_without_mutation(self):
        publication = self._register()
        valid = self._graph()
        settled = self._audit_rows()
        canonical = self._canonical_rows()
        receipt_input = {"publication_id": publication.pk, "provider_id": _PROVIDER, "offering_ids": [_OFFERING]}
        revision = sync.verify_current_catalogue_visibility(require_v2_projection=True)

        for name, markers in (
            ("missing", []),
            ("wrong", [Literal("1.0")]),
            ("conflicting", [_CURRENT, Literal("1.0")]),
            ("stale revision", [_CURRENT]),
        ):
            with self.subTest(case=name):
                corrupt = Graph() + valid
                corrupt.remove((_STATE, _PROJECTION, None))
                for marker in markers:
                    corrupt.add((_STATE, _PROJECTION, marker))
                if name == "stale revision":
                    corrupt.set((_STATE, _REVISION, Literal("obsolete")))
                self._put(corrupt)
                with patch.object(sync, "replace_service_discovery_graph_in_fuseki") as replace:
                    with self.assertRaises(sync.CatalogueSyncVisibilityError):
                        sync.process_publication_sync(publication.pk, verify_visibility=False)
                    response = write_receipt(receipt_input, "register", 201)
                replace.assert_not_called()
                self.assertEqual(response.status_code, 503)
                self._assert_pending(response.data)
                self.assertEqual(self._audit_rows(), settled)
                self.assertEqual(self._canonical_rows(), canonical)

        self._put(valid)
        second = sync.process_publication_sync(publication.pk, verify_visibility=False)
        self.assertEqual(second, {"status": "noop", "event_count": 0, "triple_count": 0})
        self.assertEqual(self._audit_rows(), settled)
        self.assertEqual(self._canonical_rows(), canonical)
        self.assertEqual(sync.verify_current_catalogue_visibility(require_v2_projection=True), revision)
        print(f"20E.3 settled publication {publication.pk}: missing/wrong/conflicting/stale -> 503, unchanged audit/rows; valid marker -> noop; revision {revision}", flush=True)
