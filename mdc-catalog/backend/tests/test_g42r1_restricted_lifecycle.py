"""G4.2-R1 tests against dedicated PostgreSQL and real Fuseki only."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from copy import deepcopy
from io import StringIO
import os
from pathlib import Path
import secrets
import subprocess
from threading import Barrier
from unittest import skipUnless
from urllib.parse import urlsplit

import psycopg
from psycopg import sql
import requests
from django.conf import settings
from django.core.management import call_command
from django.db import connection, connections
from django.test import TransactionTestCase, override_settings
from rdflib import BNode, Graph
from rdflib.compare import isomorphic
from rest_framework.test import APIClient

from apps.ontology.rdf_generator import offering_uri, provider_uri
from apps.providers import models
from apps.providers.catalogue_sync_service import verify_current_catalogue_visibility
from tests.test_task20b_v2_lifecycle import _example, _schema

_ORIGIN = os.getenv("MDC_G42R1_TEST_ORIGIN", "")
_PUBLICATION = "/api/provider-publication"
_SEARCH = "/api/service-discovery/search"
_BASE_HEADERS = {
    "HTTP_AUTHORIZATION": "Bearer isolated-g42r1-marketplace-test",
    "HTTP_X_MDC_ACTOR_ID": "isolated-g42r1-actor",
}
_V2 = {**_BASE_HEADERS, "HTTP_X_MDC_CONTRACT_VERSION": "2.0"}
_ADMIN = {**_V2, "HTTP_X_MDC_ACTOR_ID": "isolated-g42r1-admin"}
_TABLES = (
    models.Provider, models.Offering, models.ProviderCertification,
    models.ProviderPublication, models.CatalogueSyncEvent, models.CatalogueSyncLease,
)
_GRANTS = {
    "providers_provider": (
        "INSERT, DELETE", ("provider_name", "country", "status", "custom_provider_fields", "updated_at"),
    ),
    "providers_offering": (
        "INSERT, DELETE", ("offering_name", "is_active", "supported_part_types",
                           "family_capabilities", "part_type_capabilities", "generic_capabilities",
                           "custom_offering_fields", "custom_capability_fields", "updated_at"),
    ),
    "providers_providercertification": (
        "INSERT, DELETE", ("sequence_index", "source_type", "confidence", "source_note", "source_note_present"),
    ),
    "providers_providerpublication": (
        "INSERT", ("status", "completed_at", "provider_id", "submitted_payload",
                   "normalized_payload", "validation_errors", "submitted_by_external_id"),
    ),
    "providers_cataloguesyncevent": ("INSERT", ("status", "attempt_count", "last_error", "processed_at")),
    "providers_cataloguesynclease": ("INSERT", ("owner_token", "expires_at", "updated_at")),
}


def _register_payload(provider_id, *, quality=False):
    data = _example("spur_gear")
    data["provider_id"] = provider_id
    data["offerings"][0]["offering_id"] = f"{provider_id}_gear"
    if not quality:
        data["offerings"][0]["family_capabilities"].pop("gear_quality")
    return data


@skipUnless(_ORIGIN, "Requires exact fresh loopback G4.2-R1 PostgreSQL and Fuseki")
@override_settings(
    MDC_API_V2_ENABLED=True,
    MDC_API_V2_RESTRICT_GEAR_QUALITY=True,
    MDC_PROVIDER_PUBLICATION_ENABLED=True,
    MDC_PROVIDER_VALIDATION_ENABLED=True,
    MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=True,
    MDC_PROVIDER_CONCURRENCY_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN="isolated-g42r1-marketplace-test",
    MDC_RESTRICTED_LIFECYCLE_ADMIN_ACTORS=["isolated-g42r1-admin"],
    MDC_CATALOG_AUTO_SYNC_ENABLED=True,
    MDC_CATALOG_SYNC_ENABLED=True,
)
class RestrictedV2LifecycleTests(TransactionTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        db = connection.settings_dict
        origin = urlsplit(_ORIGIN)
        if (
            connection.vendor != "postgresql"
            or db["HOST"] != "127.0.0.1"
            or db["NAME"] != "test_mdc_g42r1"
            or origin.scheme != "http"
            or origin.hostname != "127.0.0.1"
            or origin.port is None
            or origin.path != "/mdc_g42r1"
            or origin.username or origin.query or origin.fragment
            or settings.SERVICE_DISCOVERY_FUSEKI_USERNAME != "g42r1_writer"
            or not settings.SERVICE_DISCOVERY_FUSEKI_PASSWORD
        ):
            raise RuntimeError("The exact isolated G4.2-R1 identities are required.")
        cls._configure_gateway(origin.port)
        cls.writer = "g42r1_test_writer_" + secrets.token_hex(4)
        cls.password = secrets.token_urlsafe(24)
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            if cursor.fetchone() != ("test_mdc_g42r1",):
                raise RuntimeError("Test database mismatch.")
            role = sql.Identifier(cls.writer)
            db_name = sql.Identifier("test_mdc_g42r1")
            cursor.execute(sql.SQL("CREATE ROLE {} LOGIN PASSWORD {} NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION").format(role, sql.Literal(cls.password)))
            cursor.execute(sql.SQL("REVOKE TEMP ON DATABASE {} FROM PUBLIC").format(db_name))
            cursor.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(db_name, role))
            cursor.execute(sql.SQL("GRANT USAGE ON SCHEMA public TO {}").format(role))
            for table, (other, updates) in _GRANTS.items():
                target = sql.Identifier("public", table)
                names = sql.SQL(", ").join(map(sql.Identifier, updates))
                cursor.execute(sql.SQL("GRANT SELECT, {}, UPDATE ({}) ON {} TO {}").format(sql.SQL(other), names, target, role))

    @classmethod
    def _configure_gateway(cls, port):
        report_root = Path(__file__).resolve().parents[2] / "docs" / "reports_phase4"
        route_file = report_root / "assets/16f-r3-permanent-cloudflare-docker/docker/validation-routes.cjs"
        code = route_file.read_text(encoding="utf-8").replace("/mdc_validation/", "/mdc_g42r1/")
        code = code.replace("hostname: 'mdc-fuseki-validation'", "hostname: '127.0.0.1'")
        code = code.replace("port: 3030,", f"port: {port},")
        code = code.replace("server.listen(3032, '0.0.0.0'", "server.listen(0, '127.0.0.1'")
        code = code.replace("process.stdout.write('Validation route filter listening on 0.0.0.0:3032\\n');", "console.log(server.address().port);")
        process = subprocess.Popen(
            ["node", "-e", code],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True,
        )
        cls.addClassCleanup(cls._stop_gateway, process)
        bound_port = process.stdout.readline().strip()
        if not bound_port.isdecimal():
            raise RuntimeError("The isolated route filter did not report a port.")
        cls.fuseki = f"http://127.0.0.1:{bound_port}/mdc_g42r1"
        cls.graph_url = cls.fuseki + "/data?default"

    @staticmethod
    def _stop_gateway(process):
        process.terminate()
        process.communicate(timeout=10)

    def setUp(self):
        self.api = APIClient()
        self.auth = (
            settings.SERVICE_DISCOVERY_FUSEKI_USERNAME,
            settings.SERVICE_DISCOVERY_FUSEKI_PASSWORD,
        )
        self.enterContext(override_settings(
            SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=self.fuseki + "/sparql",
            SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=self.graph_url,
        ))
        requests.put(
            self.graph_url, auth=self.auth, data="",
            headers={"Content-Type": "text/turtle"}, timeout=12,
        ).raise_for_status()

    @contextmanager
    def _writer(self):
        with connection.cursor() as cursor:
            cursor.execute(sql.SQL("SET ROLE {}").format(sql.Identifier(self.writer)))
        try:
            yield
        finally:
            with connection.cursor() as cursor:
                cursor.execute("RESET ROLE")

    def _call(self, method, path, body=None, *, status=200, headers=None, etag=None):
        headers = dict(_V2 if headers is None else headers)
        if etag:
            headers["HTTP_X_MDC_IF_MATCH"] = etag
        kwargs = {"data": body, "format": "json"} if body is not None else {}
        with self._writer():
            response = getattr(APIClient(), method)(path, **kwargs, **headers)
        self.assertEqual(response.status_code, status, response.json())
        return response

    def _snapshot(self):
        return [list(model.objects.order_by("pk").values()) for model in _TABLES]

    def _graph(self):
        r = requests.get(self.graph_url, auth=self.auth, headers={"Accept": "text/turtle"}, timeout=12)
        r.raise_for_status()
        return Graph().parse(data=r.text, format="turtle")

    def _provider_graph(self, provider_id, offering_id):
        graph = self._graph()
        result = Graph()
        remaining = [provider_uri(provider_id), offering_uri(offering_id)]
        seen = set()
        while remaining:
            subject = remaining.pop()
            if subject in seen:
                continue
            seen.add(subject)
            for triple in graph.triples((subject, None, None)):
                result.add(triple)
                if isinstance(triple[2], BNode):
                    remaining.append(triple[2])
        self.assertTrue(result)
        return result

    def _assert_authoritative(self):
        with self._writer():
            return verify_current_catalogue_visibility(require_v2_projection=True)

    def _protected_seed(self, provider_id):
        with override_settings(MDC_API_V2_RESTRICT_GEAR_QUALITY=False):
            receipt = self._call("post", _PUBLICATION, _register_payload(provider_id, quality=True), status=201)
        return f"/api/providers/{provider_id}", f"/api/offerings/{receipt.json()['offering_ids'][0]}"

    def _paths(self, provider_id):
        return f"/api/providers/{provider_id}", f"/api/offerings/{provider_id}_gear"

    def _write(self, method, route, payload=None, *, status=200, admin=False):
        headers = _ADMIN if admin else _V2
        tag = self._call("get", route, headers=headers)["ETag"]
        return self._call(method, route, payload, etag=tag, status=status, headers=headers)

    def _offering_data(self, provider_id, suffix):
        payload = _register_payload(provider_id)["offerings"][0]
        payload["offering_id"] = f"{provider_id}_{suffix}"
        return payload

    def test_scoped_lifecycle_and_fail_closed_version_and_admin(self):
        provider_id = "g42r1_scope"
        provider, offering = self._paths(provider_id)
        registration = _register_payload(provider_id)
        for headers in (_BASE_HEADERS, {**_BASE_HEADERS, "HTTP_X_MDC_CONTRACT_VERSION": "1.0"}):
            with self.subTest(headers=list(headers)):
                for method, route, body in (
                    ("post", _PUBLICATION, {k: v for k, v in registration.items() if k != "contract_version"}),
                    ("patch", provider, {}), ("delete", provider, None),
                    ("post", provider + "/offerings", {}), ("patch", offering, {}), ("delete", offering, None),
                ):
                    self.assertEqual(self._call(method, route, body, status=403, headers=headers).json()["error"]["code"], "provider_publication_disabled")
        with override_settings(MDC_PROVIDER_PUBLICATION_ENABLED=False):
            self._call("post", _PUBLICATION, registration, status=403)
        with override_settings(MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=False):
            self._call("post", _PUBLICATION, registration, status=403)
        with override_settings(SERVICE_DISCOVERY_FUSEKI_USERNAME="", SERVICE_DISCOVERY_FUSEKI_PASSWORD=""):
            self.assertEqual(self._call("post", _PUBLICATION, registration, status=503).json()["error"]["code"], "catalogue_publication_unavailable")
        self.assertFalse(models.Provider.objects.exists())

        # Omitted header is allowed on a POST when its body explicitly negotiates v2.
        registered = self._call("post", _PUBLICATION, registration, status=201, headers=_BASE_HEADERS)
        _schema("RegistrationReceipt").validate(registered.json())
        provider_tag = registered["ETag"]
        self.assertEqual(provider_tag, self._call("get", provider)["ETag"])
        self.assertNotEqual(provider_tag, self._call("get", provider, headers=_BASE_HEADERS)["ETag"])
        with override_settings(MDC_API_V2_RESTRICT_GEAR_QUALITY=False):
            unrestricted_tag = self._call("get", provider)["ETag"]
        initial = self._snapshot()
        self._call("patch", provider, {"provider_name": "Missing"}, status=428)
        self._call("patch", provider, {"provider_name": "Wrong scope"}, etag=unrestricted_tag, status=412)
        self._call("post", _PUBLICATION, registration, status=409)
        self.assertEqual(initial, self._snapshot())
        changed = self._call("patch", provider, {"provider_name": "Scope revised"}, etag=provider_tag)
        self.assertEqual(changed["ETag"], self._call("get", provider)["ETag"])
        self._call("patch", provider, {"provider_name": "Stale"}, etag=provider_tag, status=412)

        added = self._call("post", provider+"/offerings", self._offering_data(provider_id, "extra"), status=201)
        extra = "/api/offerings/" + added.json()["offering_id"]
        self.assertEqual(added["ETag"], self._call("get", extra)["ETag"])
        updated = self._call("patch", extra, {"offering_name": "Revised extra"}, etag=added["ETag"])
        self.assertEqual(updated["ETag"], self._call("get", extra)["ETag"])
        self.assertEqual(self._write("delete", extra, status=403).json()["error"]["code"], "restricted_lifecycle_admin_required")
        self.assertEqual(self._write("patch", provider, {"status": "suspended"}, status=403).json()["error"]["code"], "restricted_lifecycle_admin_required")
        self._write("delete", extra, admin=True)
        self._write("delete", provider, admin=True)
        self._call("get", offering, status=404)
        self.assertFalse(models.Provider.objects.exists())
        self.assertEqual(models.ProviderPublication.objects.count(), 6)
        self.assertTrue(all(x.status == "succeeded" for x in models.CatalogueSyncEvent.objects.all()))
        self.assertTrue(self._assert_authoritative())

    def test_quality_requests_scope_and_retained_evidence(self):
        provider_id = "g42r1_protected"
        provider, offering = self._protected_seed(provider_id)
        clean_before = self._snapshot()
        graph_before = self._graph()
        evidence = models.Offering.objects.get(offering_id=f"{provider_id}_gear").family_capabilities
        for request_method, route, payload, etag in (
            ("post", _PUBLICATION, _register_payload("g42r1_disallowed", quality=True), None),
            ("post", provider+"/offerings", _register_payload(provider_id, quality=True)["offerings"][0], None),
            ("patch", offering, {"family_capabilities": {"gear_quality": {"standard": "DIN", "best_class": 3}}}, self._call("get", offering)["ETag"]),
            ("patch", offering, {"family_capabilities": {"gear_quality": None}}, self._call("get", offering)["ETag"]),
            ("patch", offering, {"generic_capabilities": {"quality": None}}, self._call("get", offering)["ETag"]),
        ):
            with self.subTest(method=request_method, route=route, payload=payload):
                response = self._call(request_method, route, payload, status=400, etag=etag)
                self.assertEqual(response.json()["error"]["code"], "invalid_provider_publication")
        for mutation in (
            {"supported_part_types": [{"part_type": "helical_gear"}]},
            {"family_capabilities": {"module": {"min": 2, "max": 8}}},
            {"generic_capabilities": {"materials": []}},
        ):
            response = self._write("patch", offering, mutation, status=403)
            self.assertEqual(response.json()["error"]["code"], "restricted_gear_quality_evidence")
        for path in (offering, provider):
            self.assertEqual(self._write("delete", path, admin=True, status=403).json()["error"]["code"], "restricted_gear_quality_evidence")
        self.assertEqual(clean_before, self._snapshot())
        self.assertTrue(isomorphic(graph_before, self._graph()))

        self._write("patch", offering, {"offering_name": "Preserved quality and changed name"})
        self.assertEqual(models.Offering.objects.get(offering_id=f"{provider_id}_gear").family_capabilities, evidence)
        quality_predicates = {p for p in graph_before.predicates() if "quality" in str(p).lower()}
        self.assertTrue(quality_predicates)
        # Compare actual quality triples rather than the whole graph after an approved name change.
        for predicate in quality_predicates:
            self.assertEqual(set(graph_before.subject_objects(predicate)), set(self._graph().subject_objects(predicate)))

        self._write("patch", offering, {"is_active": False})
        self.assertFalse(models.Offering.objects.get(offering_id=f"{provider_id}_gear").is_active)
        before_reactivation = self._snapshot()
        self.assertEqual(self._write("patch", offering, {"is_active": True}, status=403).json()["error"]["code"], "restricted_gear_quality_evidence")
        self.assertEqual(before_reactivation, self._snapshot())
        self._write("patch", provider, {"status": "suspended"}, admin=True)
        self.assertEqual(self._write("patch", provider, {"status": "active"}, status=403, admin=True).json()["error"]["code"], "restricted_gear_quality_evidence")

    def test_deletion_protects_historical_and_sibling_evidence(self):
        provider_id = "g42r1_history"
        provider, offering = self._paths(provider_id)
        registration = _register_payload(provider_id, quality=True)
        registration["offerings"].append(self._offering_data(provider_id, "sibling"))
        sibling = f"/api/offerings/{provider_id}_sibling"
        with override_settings(MDC_API_V2_RESTRICT_GEAR_QUALITY=False):
            self._call("post", _PUBLICATION, registration, status=201)
            # Authenticated old-profile setup leaves history with quality but no live quality record.
            self._write("patch", offering, {"family_capabilities": {"gear_quality": None}})
        self.assertNotIn("gear_quality", models.Offering.objects.get(offering_id=f"{provider_id}_gear").family_capabilities)
        before = self._snapshot()
        graph = self._graph()
        for path in (sibling, offering, provider):
            with self.subTest(path=path):
                result = self._write("delete", path, status=403, admin=True)
                self.assertEqual(result.json()["error"]["code"], "restricted_gear_quality_evidence")
        self.assertEqual(before, self._snapshot())
        self.assertTrue(isomorphic(graph, self._graph()))

    def test_concurrent_restricted_patches_share_one_revision(self):
        provider_id = "g42r1_race"
        provider, _ = self._paths(provider_id)
        self._call("post", _PUBLICATION, _register_payload(provider_id), status=201)
        etag = self._call("get", provider)["ETag"]
        latch = Barrier(2)

        def modify(name):
            try:
                latch.wait(timeout=10)
                with self._writer():
                    response = APIClient().patch(
                        provider, {"provider_name": name}, format="json",
                        HTTP_X_MDC_IF_MATCH=etag, **_V2,
                    )
                return response.status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = sorted(pool.map(modify, ("Concurrent A", "Concurrent B")))
        self.assertEqual(outcomes, [200, 412])
        self.assertEqual(models.ProviderPublication.objects.count(), 2)
        self.assertTrue(self._assert_authoritative())

    def _search_offerings(self, status=200):
        body = {
            "request_id": "g42r1-authority", "consumer_id": "isolated-g42r1-consumer",
            "service_category": "precision_gears", "part_family": "gear", "part_type": "spur_gear",
            "requirements": {"part_family_specifications": {"module": {"exact": 4}}},
        }
        result = self._call("post", _SEARCH, body, status=status)
        if status != 200:
            self.assertEqual(result.json()["error"]["code"], "service_discovery_search_unavailable")
            return set()
        _schema("SearchResponse").validate(result.json())
        return {r["offering_id"] for r in result.json()["results"]}

    def test_all_six_operations_recover_the_original_publication_after_real_fuseki_rejection(self):
        sentinel = "g42r1_unrelated"
        self._call("post", _PUBLICATION, _register_payload(sentinel), status=201)
        sentinel_provider = models.Provider.objects.get(provider_id=sentinel)
        sentinel_graph = self._provider_graph(sentinel, f"{sentinel}_gear")
        sentinel_snapshot = [
            list(models.Provider.objects.filter(pk=sentinel_provider.pk).values()),
            list(models.Offering.objects.filter(provider=sentinel_provider).values()),
            list(models.ProviderCertification.objects.filter(provider=sentinel_provider).values()),
            list(models.ProviderPublication.objects.filter(provider=sentinel_provider).values()),
            list(models.CatalogueSyncEvent.objects.filter(publication__provider=sentinel_provider).values()),
        ]
        provider_id = "g42r1_recovery"
        provider, offering = self._paths(provider_id)
        extra = f"/api/offerings/{provider_id}_secondary"
        gear_id = f"{provider_id}_gear"
        extra_id = f"{provider_id}_secondary"
        pending_operations = (
            ("register", "post", _PUBLICATION, _register_payload(provider_id), {gear_id}),
            ("provider PATCH", "patch", provider, {"provider_name": "Recovered provider"}, {gear_id}),
            ("add offering", "post", provider+"/offerings", self._offering_data(provider_id, "secondary"), {gear_id, extra_id}),
            ("offering PATCH", "patch", extra, {"is_active": False}, {gear_id}),
            ("offering DELETE", "delete", extra, None, {gear_id}),
            ("provider DELETE", "delete", provider, None, set()),
        )
        for operation, method, route, payload, expected in pending_operations:
            with self.subTest(operation=operation):
                old_ids = set(models.ProviderPublication.objects.values_list("id", flat=True))
                old_graph = self._graph()
                etag = self._call("get", route)["ETag"] if method != "post" else None
                with override_settings(SERVICE_DISCOVERY_FUSEKI_PASSWORD="invalid-g42r1-writer-password"):
                    response = self._call(method, route, payload, etag=etag, status=503, headers=_ADMIN)
                receipt = response.json()
                self.assertEqual(receipt["provider_id"], provider_id)
                self.assertEqual(receipt["status"], "publication_pending")
                self.assertEqual(receipt["error"]["code"], "catalogue_publication_incomplete")
                self.assertNotIn("publication_id", receipt)
                if operation == "register":
                    self.assertEqual(receipt["offering_ids"], [gear_id])
                if operation in ("add offering", "offering PATCH", "offering DELETE"):
                    self.assertEqual(receipt["offering_id"], extra_id)
                ids = set(models.ProviderPublication.objects.values_list("id", flat=True)) - old_ids
                self.assertEqual(len(ids), 1)
                publication = models.ProviderPublication.objects.get(pk=ids.pop())
                self.assertIsNotNone(publication.persisted_at)
                self.assertEqual(publication.status, "sync_failed")
                self.assertTrue(publication.sync_events.exists())
                self.assertEqual(set(publication.sync_events.values_list("last_error", flat=True)), {"fuseki_transport_error"})
                self.assertEqual(
                    set(models.Offering.objects.filter(provider__provider_id=provider_id, is_active=True).values_list("offering_id", flat=True)),
                    expected,
                )
                self.assertTrue(isomorphic(old_graph, self._graph()))
                self._search_offerings(status=503)
                with self._writer():
                    call_command("sync_service_discovery_catalogue", publication_id=str(publication.id), stdout=StringIO())
                publication.refresh_from_db()
                self.assertEqual(publication.status, "synced")
                self.assertEqual(self._search_offerings(), expected | {f"{sentinel}_gear"})
                revision = self._assert_authoritative()
                print(f"G4.2-R1 {operation}: authoritative revision {revision}")
                after = self._snapshot()
                settled_graph = self._graph()
                with self._writer():
                    call_command("sync_service_discovery_catalogue", publication_id=str(publication.id), stdout=StringIO())
                self.assertEqual(self._assert_authoritative(), revision)
                retried = self._snapshot()
                self.assertEqual(after[:-1], retried[:-1])
                # The existing command refreshes lease housekeeping even when graph publication is a no-op.
                self.assertIsNone(models.CatalogueSyncLease.objects.get().owner_token)
                self.assertIsNone(models.CatalogueSyncLease.objects.get().expires_at)
                self.assertTrue(isomorphic(settled_graph, self._graph()))
                self.assertEqual(sentinel_snapshot, [
                    list(models.Provider.objects.filter(pk=sentinel_provider.pk).values()),
                    list(models.Offering.objects.filter(provider=sentinel_provider).values()),
                    list(models.ProviderCertification.objects.filter(provider=sentinel_provider).values()),
                    list(models.ProviderPublication.objects.filter(provider=sentinel_provider).values()),
                    list(models.CatalogueSyncEvent.objects.filter(publication__provider=sentinel_provider).values()),
                ])
                self.assertTrue(isomorphic(sentinel_graph, self._provider_graph(sentinel, f"{sentinel}_gear")))
                self.assertFalse(isomorphic(old_graph, settled_graph))

    def test_exact_writer_login_and_graph_route_denies_excess_permissions(self):
        with psycopg.connect(
            host="127.0.0.1", port=connection.settings_dict["PORT"],
            dbname="test_mdc_g42r1", user=self.writer, password=self.password, autocommit=True,
        ) as writer:
            self.assertEqual(writer.execute("SELECT current_user").fetchone(), (self.writer,))
            self.assertEqual(writer.execute("SELECT count(*) FROM providers_provider").fetchone(), (0,))
            for statement in (
                "CREATE TABLE public.not_allowed(id int)",
                "CREATE TEMP TABLE not_allowed(id int)",
                "SELECT count(*) FROM django_migrations",
                "DELETE FROM providers_providerpublication",
                "DELETE FROM providers_cataloguesyncevent",
                "DELETE FROM providers_cataloguesynclease",
                "UPDATE providers_providerpublication SET contract_version='1.0'",
                "UPDATE providers_provider SET provider_id='not_allowed'",
                "UPDATE providers_offering SET service_category='not_allowed'",
                "UPDATE providers_cataloguesyncevent SET entity_id='not_allowed'",
            ):
                with self.subTest(statement=statement), self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    writer.execute(statement)

        before = self._graph()
        for path in ("/$/datasets", "/mdc_g42r1/update", "/other/data?default", "/mdc_g42r1/data?graph=urn:other"):
            response = requests.put(
                self.fuseki.removesuffix("/mdc_g42r1") + path,
                auth=self.auth, data="",
                headers={"Content-Type": "text/turtle"}, timeout=10,
            )
            self.assertEqual(response.status_code, 404)
        direct_admin = requests.get(_ORIGIN.removesuffix("/mdc_g42r1") + "/$/datasets", auth=self.auth, timeout=10)
        self.assertIn(direct_admin.status_code, (401, 403))
        for auth in (None, ("g42r1_writer", "invalid")):
            response = requests.put(self.graph_url, auth=auth, data="", headers={"Content-Type": "text/turtle"}, timeout=10)
            self.assertIn(response.status_code, (401, 403))
        update = requests.post(self.fuseki+"/sparql", data={"update": "INSERT DATA { <urn:g42r1:s> <urn:g42r1:p> <urn:g42r1:o> }"}, timeout=10)
        self.assertIn(update.status_code, (400, 403, 405))
        self.assertTrue(isomorphic(before, self._graph()))
