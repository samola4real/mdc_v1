"""Real PostgreSQL and Fuseki regressions for the authoritative import and snapshot boundaries."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from unittest import skipUnless
from unittest.mock import patch

import requests
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import DatabaseError, IntegrityError, close_old_connections, connection, transaction
from django.test import TestCase, TransactionTestCase, override_settings
from rdflib import Graph, Literal
from rdflib.namespace import XSD
from rest_framework.test import APIClient

from apps.api.lifecycle_v2_response import write_receipt
from apps.ontology.service_discovery_rdf_mappings import MDC, offering_resource
from apps.providers import catalogue_sync_service as sync
from apps.providers.models import (
    CatalogueSyncEvent, CatalogueSyncLease, Offering, Provider, ProviderCertification, ProviderPublication,
)
from apps.providers.service_discovery_db_repository import (
    ServiceDiscoveryImportError,
    get_service_discovery_provider_from_db,
    import_service_discovery_provider_records,
    load_service_discovery_providers_from_db,
)
from apps.providers.service_discovery_loaders import load_service_discovery_providers
from tests.offline_catalogue_fixture import offline_bootstrap_settings
from tests.test_task20b_v2_lifecycle import _example, _schema
from tests.test_task20c_v2_discovery import _fixture, _search_example

_BASE = "http://mdc20e41-fuseki:3030/mdc_task20e41"
_QUERY = _BASE + "/sparql"
_GRAPH = _BASE + "/data?default"
_SEARCH = "/api/service-discovery/search"
_TOKEN = "private-task20e41-synthetic-caller"
_AUTH = {"HTTP_AUTHORIZATION": f"Bearer {_TOKEN}", "HTTP_X_MDC_ACTOR_ID": "task20e41_actor"}
_V2 = _AUTH | {"HTTP_X_MDC_CONTRACT_VERSION": "2.0"}
_STATE = sync.CATALOGUE_STATE_SUBJECT
_PROJ = sync.CATALOGUE_PROJECTION_PREDICATE


@skipUnless(os.environ.get("MDC_TEST20E41_REAL") == "1", "Requires task-owned PostgreSQL and real Fuseki.")
@override_settings(
    MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED=False,
    MDC_API_V2_ENABLED=True,
    MDC_PROVIDER_PUBLICATION_ENABLED=True,
    MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED=True,
    MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN=_TOKEN,
    MDC_PROVIDER_CONCURRENCY_REQUIRED=True,
    MDC_CATALOG_AUTO_SYNC_ENABLED=True,
    MDC_CATALOG_SYNC_ENABLED=True,
    SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT=_QUERY,
    SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT=_GRAPH,
)
class Task20E41RealConsistencyTests(TransactionTestCase):
    def setUp(self):
        self.assertEqual(connection.vendor, "postgresql")
        self.assertEqual(connection.settings_dict["HOST"], "mdc20b-postgres")
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database(), current_user")
            self.assertEqual(cursor.fetchone(), ("test_mdc20b", "task20e3"))
        self.auth = (settings.SERVICE_DISCOVERY_FUSEKI_USERNAME, settings.SERVICE_DISCOVERY_FUSEKI_PASSWORD)
        self.assertTrue(all(self.auth))
        self.session = requests.Session()
        self.session.trust_env = False
        self.addCleanup(self.session.close)
        self._put(Graph())
        self.addCleanup(self._put, Graph())
        self.client = APIClient()

    def _put(self, graph):
        self.session.put(_GRAPH, auth=self.auth, data=graph.serialize(format="turtle"),
                         headers={"Content-Type": "text/turtle"}, timeout=10).raise_for_status()

    def _get_graph(self):
        result = self.session.get(_GRAPH, auth=self.auth, headers={"Accept": "text/turtle"}, timeout=10)
        result.raise_for_status()
        return Graph().parse(data=result.content, format="turtle")

    def _register(self, identity, modes=("Mode alpha",), *, status=201):
        payload = _example("spur_gear")
        original = payload["offerings"][0]
        payload.update(provider_id=identity, provider_name=f"Provider {identity}", offerings=[])
        for index, mode in enumerate(modes):
            item = deepcopy(original)
            item.update(offering_id=f"{identity}_offer_{index}", offering_name=f"Offering {identity} {index}")
            item["custom_offering_fields"] = {"other_service_information": "Lifecycle-only fixture"}
            if mode is not None:
                item["custom_offering_fields"].update(production_mode=mode, industries_served=[f"Industry {mode}"])
            payload["offerings"].append(item)
        response = self.client.post("/api/provider-publication", payload, format="json", **_V2)
        self.assertEqual(response.status_code, status, response.json())
        if status == 503:
            _schema("RegistrationReceiptPending").validate(response.json())
            self.assertEqual(response.json()["status"], "publication_pending")
        return ProviderPublication.objects.get(provider_id_snapshot=identity, operation="create")

    def _search(self, *, code=200, v2=True):
        request = _search_example("spur_gear")
        if not v2:
            request = {key: request[key] for key in ("request_id", "service_category", "part_family", "part_type")}
            request["consumer_id"] = "task20e41_consumer"
        response = self.client.post(_SEARCH, request, format="json", **(_V2 if v2 else _AUTH))
        self.assertEqual(response.status_code, code, response.json())
        if code == 503:
            self.assertEqual(response.json()["error"]["code"], "service_discovery_search_unavailable")
        return response.json()

    def _lease_free(self):
        lease = CatalogueSyncLease.objects.get(key=sync.SYNC_LEASE_KEY)
        self.assertIsNone(lease.owner_token)
        self.assertIsNone(lease.expires_at)

    def test_reader_matrix_and_multi_offering_completeness(self):
        alpha, beta = "task20e41_alpha", "task20e41_beta"
        self._register(alpha, ("Mode alpha", None))
        self._register(beta, ("Mode beta",))
        rows = load_service_discovery_providers_from_db(include_v2_projection=True)
        a_subject = offering_resource(f"{alpha}_offer_0")
        omitted_subject = offering_resource(f"{alpha}_offer_1")
        b_subject = offering_resource(f"{beta}_offer_0")
        for enabled in (False, True, None):
            with self.subTest(api=enabled), override_settings(MDC_API_V2_ENABLED=bool(enabled)):
                if enabled is None:
                    del settings.MDC_API_V2_ENABLED
                default = load_service_discovery_providers_from_db()
                self.assertEqual(get_service_discovery_provider_from_db(alpha), default[0])
                self.assertIs("custom_offering_fields" in default[0]["offerings"][0], bool(enabled))
                self.assertNotIn("custom_offering_fields", default[0]["offerings"][1])
                self.assertEqual(load_service_discovery_providers_from_db(include_v2_projection=True), rows)
                self.assertNotIn("custom_offering_fields", load_service_discovery_providers_from_db(
                    include_v2_projection=False)[0]["offerings"][0])
        graph = self._get_graph()
        sync._validate_business_projection(graph, rows)
        self.assertEqual(set(graph.subject_objects(MDC.productionMode)), {
            (a_subject, Literal("Mode alpha")), (b_subject, Literal("Mode beta")),
        })
        self.assertNotIn((omitted_subject, MDC.productionMode, None), graph)
        self.assertEqual(set(graph.subject_objects(MDC.industriesServedJson)), {
            (a_subject, Literal(json.dumps(["Industry Mode alpha"]))),
            (b_subject, Literal(json.dumps(["Industry Mode beta"]))),
        })
        for label, subject, value in (
            ("wrong subject", omitted_subject, Literal("Mode alpha")),
            ("wrong value", a_subject, Literal("Mode beta")),
            ("language tag", a_subject, Literal("Mode alpha", lang="en")),
            ("wrong datatype", a_subject, Literal("Mode alpha", datatype=XSD.anyURI)),
        ):
            with self.subTest(label=label):
                broken = Graph() + graph
                broken.set((subject, MDC.productionMode, value))
                with self.assertRaises(sync.ServiceDiscoveryRdfGenerationError):
                    sync._validate_business_projection(broken, rows)
        print("20E.4.1 reader matrix: absent/off/on defaults; explicit true/false; 2 providers, 3 offerings; exact graph; wrong subject/value/language/datatype rejected", flush=True)

    def test_v1_wrong_marker_and_v2_exact_string(self):
        self._register("task20e41_string")
        v1 = self._search(v2=False)
        v2 = self._search()
        graph = self._get_graph()
        graph.set((_STATE, _PROJ, Literal("1.0")))
        self._put(graph)
        self.assertEqual(self._search(v2=False), v1)
        self._search(code=503)
        graph.set((_STATE, _PROJ, Literal("2.0", datatype=XSD.string)))
        self._put(graph)
        self.assertEqual(self._search(), v2)
        with override_settings(
            SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT="http://mdc20e41-fuseki:65534/mdc_task20e41/sparql",
            SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT="http://mdc20e41-fuseki:65534/mdc_task20e41/data?default",
        ):
            self._search(code=503)
        print("20E.4.1 marker cross-check: wrong marker v1 exact 200, v2 503; xsd:string v2 exact 200; inaccessible isolated query v2 503", flush=True)

    def test_endpoint_override_and_unsettled_zero_events(self):
        identity = "task20e41_lease"
        with override_settings(SERVICE_DISCOVERY_FUSEKI_PASSWORD="invalid-task20e41-graph-password"):
            publication = self._register(identity, status=503)
        self._lease_free()
        original_events = set(publication.sync_events.values_list("pk", flat=True))
        with patch.object(sync, "replace_service_discovery_graph_in_fuseki") as replace:
            outcome = sync.process_publication_sync(publication.pk, verify_visibility=False, endpoint=_GRAPH + "&audit=1")
        replace.assert_not_called()
        self.assertEqual(outcome["failure_code"], "sync_configuration_error")
        self._lease_free()
        self.assertEqual(set(publication.sync_events.values_list("pk", flat=True)), original_events)
        self.assertEqual(sync.process_publication_sync(publication.pk)["status"], "succeeded")
        self._lease_free()

        incomplete = ProviderPublication.objects.create(
            provider_id_snapshot=identity, operation="create", status="persisted",
            contract_version="2.0", persisted_at=publication.persisted_at,
        )
        self.assertEqual(sync.process_publication_sync(incomplete.pk, verify_visibility=False)["status"], "noop")
        receipt = write_receipt({
            "publication_id": incomplete.pk, "provider_id": identity,
            "offering_ids": [f"{identity}_offer_0"],
        }, "register", 201)
        self.assertEqual(receipt.status_code, 503)
        self.assertEqual(receipt.data["status"], "publication_pending")
        self.assertFalse(incomplete.sync_events.exists())
        incomplete.refresh_from_db()
        self.assertEqual(incomplete.status, "persisted")
        self._lease_free()
        print("20E.4.1 retry guards: different endpoint rejected before PUT; same IDs recovered; unsettled zero events internal noop but public 503; lease clear after every path", flush=True)


    def _separate_session(self, writer):
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_backend_pid()")
            reader_pid, = cursor.fetchone()

        def run():
            close_old_connections()
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT current_database(), pg_backend_pid()")
                    database, writer_pid = cursor.fetchone()
                self.assertEqual(database, "test_mdc20b")
                self.assertNotEqual(writer_pid, reader_pid)
                return writer_pid, writer()
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(run).result(timeout=15)

    def _pending_patch(self, path, payload):
        client = APIClient()
        detail = client.get(path, **_V2)
        self.assertEqual(detail.status_code, 200, detail.json())
        response = client.patch(
            path, payload, format="json", HTTP_X_MDC_IF_MATCH=detail["ETag"], **_V2
        )
        self.assertEqual(response.status_code, 503, response.json())
        self.assertEqual(response.json()["status"], "publication_pending")
        self.assertEqual(response.json()["error"]["code"], "catalogue_publication_incomplete")
        if path.startswith("/api/offerings/"):
            self.assertEqual(response.json()["offering_id"], path.rsplit("/", 1)[1])
        return response.json()

    def _revision(self):
        return sync.verify_current_catalogue_visibility(require_v2_projection=True)

    def _observe_hydration(self, writer):
        """Pause the first offering prefetch until the second session finishes."""
        traces, snapshots, writers = [], [], []
        read = sync._read_catalogue_snapshot

        def gate(execute, sql, params, many, ctx):
            if sql.startswith("SELECT") and connection.in_atomic_block:
                for table in ("cataloguesyncevent", "provider", "offering", "providercertification"):
                    if f'FROM "providers_{table}"' not in sql:
                        continue
                    execute(
                        "SELECT txid_current_snapshot()::text, "
                        "current_setting('transaction_isolation'), "
                        "current_setting('transaction_read_only'), pg_backend_pid()",
                        None, False, ctx,
                    )
                    traces.append((table, *ctx["cursor"].fetchone()))
                    if table == "offering" and not writers:
                        writers.append(self._separate_session(writer))
            return execute(sql, params, many, ctx)

        def capture():
            value = read()
            self.assertTrue(connection.get_autocommit())
            self.assertFalse(connection.in_atomic_block)
            snapshots.append(value)
            return value

        with connection.execute_wrapper(gate), patch.object(
            sync, "_read_catalogue_snapshot", side_effect=capture
        ):
            sync.rebuild_service_discovery_catalogue()

        self.assertEqual(len(writers), 1)
        self.assertEqual(len(traces), 4 * len(snapshots))
        for index in range(0, len(traces), 4):
            chunk = traces[index:index + 4]
            self.assertEqual(
                [row[0] for row in chunk],
                ["cataloguesyncevent", "provider", "offering", "providercertification"],
            )
            self.assertEqual(len({row[1:] for row in chunk}), 1)
            self.assertEqual(chunk[0][2:4], ("repeatable read", "on"))
            self.assertNotEqual(chunk[0][4], writers[0][0])
        print(f"20E.4.1 hydration SQL {traces!r}; writer PID={writers[0][0]}", flush=True)
        return snapshots, writers[0][1]

    def test_import_between_prefetch_queries_is_rejected(self):
        self._register("task20e41_import")
        revision = self._revision()
        before = self._search()
        graph = self._get_graph()
        fingerprint = _database_state()
        expected = load_service_discovery_providers_from_db(include_v2_projection=True)
        records = load_service_discovery_providers_from_db(include_v2_projection=False)
        records[0]["provider"]["display_name"] = "Imported provider name"
        records[0]["offerings"][0]["name"] = "Imported offering name"
        records[0]["offerings"][0]["family_capabilities"]["number_of_teeth"]["max"] = 175

        def rejected_writer():
            with override_settings(MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED=True):
                with self.assertRaisesMessage(ServiceDiscoveryImportError, "offline configuration"):
                    import_service_discovery_provider_records(records)
            with offline_bootstrap_settings():
                with self.assertRaisesMessage(ServiceDiscoveryImportError, "publication history"):
                    import_service_discovery_provider_records(records)

        snapshots, _ = self._observe_hydration(rejected_writer)
        self.assertEqual(snapshots, [(sync._catalogue_write_watermark(), expected)])
        self.assertEqual(_database_state(), fingerprint)
        self.assertEqual(self._revision(), revision)
        self.assertEqual(set(self._get_graph()), set(graph))
        self.assertEqual(self._search(), before)
        self._lease_free()
        print(f"20E.4.1 import denied under operational settings and misconfigured offline process; exact unchanged HTTP 200, graph, rows and revision {revision}", flush=True)

    def test_tracked_hydration_changes_use_one_snapshot_and_retry_before_put(self):
        identity, control = "task20e41_alpha", "task20e41_control"
        self._register(identity, ("Mode alpha", "Mode deactivated"))
        self._register(control, ("Mode control",))
        before_body = self._search()
        before_rows = load_service_discovery_providers_from_db(include_v2_projection=True)
        old_revision = self._revision()
        old_watermark = sync._catalogue_write_watermark()
        control_publications = list(ProviderPublication.objects.filter(
            provider_id_snapshot=control
        ).values())
        replace = sync.replace_service_discovery_graph_in_fuseki
        published = []

        def writer():
            self._pending_patch(
                f"/api/providers/{identity}",
                {"provider_name": "Updated provider", "certifications": [{"code": "ISO9001_2015"}]},
            )
            self._pending_patch(
                f"/api/offerings/{identity}_offer_0",
                {"offering_name": "Updated offering"},
            )
            self._pending_patch(
                f"/api/offerings/{identity}_offer_1",
                {"is_active": False},
            )

        def actual_put(graph, **kwargs):
            self.assertTrue(connection.get_autocommit())
            self.assertFalse(connection.in_atomic_block)
            published.append(str(graph.value(_STATE, sync.CATALOGUE_REVISION_PREDICATE)))
            return replace(graph, **kwargs)

        with patch.object(sync, "replace_service_discovery_graph_in_fuseki", side_effect=actual_put):
            snapshots, _ = self._observe_hydration(writer)

        self.assertEqual(snapshots[0], (old_watermark, before_rows))
        after_rows = load_service_discovery_providers_from_db(include_v2_projection=True)
        self.assertEqual(snapshots[1:], [(sync._catalogue_write_watermark(), after_rows)])
        self.assertNotEqual(snapshots[1][0], old_watermark)
        self.assertEqual(before_rows[1], after_rows[1])
        self.assertEqual(list(ProviderPublication.objects.filter(provider_id_snapshot=control).values()), control_publications)
        self.assertEqual(published, [self._revision()])
        self.assertNotEqual(published[0], old_revision)
        before_body["results"][0].update(
            provider_name="Updated provider",
            offering_name="Updated offering",
            certifications=[{"code": "ISO9001_2015"}],
        )
        before_body["results"].pop(1)
        before_body["result_count"] -= 1
        self.assertFalse(Offering.objects.get(offering_id=f"{identity}_offer_1").is_active)
        self.assertEqual(self._search(), before_body)
        print(f"20E.4.1 coherent hydration retry: {old_revision} -> {published[0]}; only fresh snapshot PUT; provider, offering update, offering deactivation and certification removal visible", flush=True)

    def _network_race(self, hook):
        identity = "task20e41_network"
        self._register(identity)
        expected = self._search()
        before = self._revision()
        real_call = getattr(sync, hook)
        pg_sessions = []

        def interleave(*args, **kwargs):
            self.assertTrue(connection.get_autocommit())
            self.assertFalse(connection.in_atomic_block)
            result = real_call(*args, **kwargs)
            if not pg_sessions:
                writer_pid, _ = self._separate_session(
                    lambda: self._pending_patch(
                        f"/api/providers/{identity}", {"provider_name": "Committed during network check"}
                    )
                )
                pg_sessions.append(writer_pid)
                self._search(code=503)
            return result

        with patch.object(sync, hook, side_effect=interleave) as network_call:
            sync.rebuild_service_discovery_catalogue()
        self.assertEqual(len(pg_sessions), 1)
        self.assertGreaterEqual(network_call.call_count, 2)
        expected["results"][0]["provider_name"] = "Committed during network check"
        self.assertEqual(self._search(), expected)
        after = self._revision()
        self.assertNotEqual(before, after)
        print(f"20E.4.1 {hook} commit PID={pg_sessions[0]}; stale discovery 503; {before} -> {after}", flush=True)

    def test_tracked_commit_during_put(self):
        self._network_race("replace_service_discovery_graph_in_fuseki")

    def test_tracked_commit_during_visibility_verification(self):
        self._network_race("_query_visible_revision")

    def test_bounded_retry_exhaustion_preserves_original_publication(self):
        identity = "task20e41_exhaustion"
        with override_settings(SERVICE_DISCOVERY_FUSEKI_PASSWORD="invalid-task20e41-graph-password"):
            original = self._register(identity, status=503)
        event_ids = list(original.sync_events.order_by("pk").values_list("pk", flat=True))
        replace = sync.replace_service_discovery_graph_in_fuseki
        names = []

        def interleave(*args, **kwargs):
            replace(*args, **kwargs)
            name = f"Concurrent write {len(names) + 1}"
            self._separate_session(lambda: self._pending_patch(
                f"/api/providers/{identity}", {"provider_name": name}
            ))
            names.append(name)
            self._search(code=503)

        with patch.object(sync, "replace_service_discovery_graph_in_fuseki", side_effect=interleave):
            outcome = sync.process_publication_sync(original.pk)
        self.assertEqual(len(names), sync.MAX_REBUILD_ATTEMPTS)
        self.assertEqual(outcome["status"], "failed")
        self.assertEqual(outcome["failure_code"], "catalogue_changed_during_sync")
        original.refresh_from_db()
        self.assertEqual(original.status, "sync_failed")
        self.assertEqual(ProviderPublication.objects.filter(operation="create").count(), 1)
        self.assertEqual(list(original.sync_events.order_by("pk").values_list("pk", flat=True)), event_ids)
        self._search(code=503)
        recovered = sync.process_publication_sync(original.pk)
        self.assertEqual(recovered["status"], "succeeded")
        self.assertEqual(sync.process_publication_sync(original.pk)["status"], "noop")
        self.assertEqual(self._search()["results"][0]["provider_name"], names[-1])
        self.assertEqual(list(original.sync_events.order_by("pk").values_list("pk", flat=True)), event_ids)
        self._lease_free()
        print(f"20E.4.1 {len(names)} attempts exhausted; original {original.pk} recovered, then noop; revision {recovered['revision']}", flush=True)

    def test_snapshot_and_projection_failures_cannot_publish(self):
        identity = "task20e41_transaction"
        with override_settings(SERVICE_DISCOVERY_FUSEKI_PASSWORD="invalid-task20e41-graph-password"):
            original = self._register(identity, status=503)
        graph = set(self._get_graph())

        def deny_snapshot(execute, sql, params, many, ctx):
            if sql.startswith("SET TRANSACTION"):
                raise DatabaseError("Task-only snapshot fault")
            return execute(sql, params, many, ctx)

        with patch.object(sync, "replace_service_discovery_graph_in_fuseki") as replace:
            with transaction.atomic():
                with self.assertRaises(sync.CatalogueSyncTransactionError):
                    sync.rebuild_service_discovery_catalogue()
                with self.assertRaises(sync.CatalogueSyncTransactionError):
                    sync.process_publication_sync(original.pk)
                self._search(code=503)
            with connection.execute_wrapper(deny_snapshot):
                self.assertEqual(sync.process_publication_sync(original.pk)["failure_code"], "database_read_error")
            with patch.object(sync, "_validate_business_projection", side_effect=sync.ServiceDiscoveryRdfGenerationError):
                self.assertEqual(sync.process_publication_sync(original.pk)["failure_code"], "rdf_generation_error")
            replace.assert_not_called()
        self.assertEqual(set(self._get_graph()), graph)
        self._search(code=503)
        self.assertEqual(sync.process_publication_sync(original.pk)["status"], "succeeded")
        self.assertTrue(self._search()["results"])

    def test_late_commit_after_final_observation_leaves_newer_write_pending(self):
        identity = "task20e41_finalize"
        with override_settings(SERVICE_DISCOVERY_FUSEKI_PASSWORD="invalid-task20e41-graph-password"):
            original = self._register(identity, status=503)
        finalize = sync._finalize_success
        competing = []

        def commit_after_verification(attempt):
            self.assertEqual(attempt.publication_id, original.pk)
            checked_revision = self._revision()
            self._separate_session(lambda: self._pending_patch(
                f"/api/providers/{identity}", {"provider_name": "Later canonical state"}
            ))
            competing.append(ProviderPublication.objects.get(provider_id_snapshot=identity, operation="update"))
            self.assertNotEqual(checked_revision, sync._revision_for_watermark(sync._catalogue_write_watermark()))
            finalize(attempt)

        with patch.object(sync, "_finalize_success", side_effect=commit_after_verification):
            receipt = write_receipt({
                "publication_id": original.pk, "provider_id": identity,
                "offering_ids": [f"{identity}_offer_0"],
            }, "register", 201)
        self.assertEqual(receipt.status_code, 201)
        self.assertEqual(receipt.data["status"], "completed")
        original.refresh_from_db()
        self.assertEqual(original.status, "synced")
        self.assertEqual(len(competing), 1)
        newer = competing.pop()
        self.assertEqual(newer.status, "sync_pending")
        self._search(code=503)
        before_count = ProviderPublication.objects.count()
        event_ids = list(newer.sync_events.values_list("pk", flat=True))
        after = sync.process_publication_sync(newer.pk)
        self.assertEqual(after["status"], "succeeded")
        self.assertEqual(sync.process_publication_sync(newer.pk)["status"], "noop")
        self.assertEqual(ProviderPublication.objects.count(), before_count)
        self.assertEqual(list(newer.sync_events.values_list("pk", flat=True)), event_ids)
        self.assertEqual(self._search()["results"][0]["provider_name"], "Later canonical state")
        self._lease_free()
        print(f"20E.4.1 late commit: {original.pk} receipt 201; later {newer.pk} receipt 503 pending; discovery 503 until same ID recovered and noop at {after['revision']}", flush=True)

    def test_offline_bootstrap_is_atomic_and_requires_fresh_rebuild_before_transition(self):
        records = load_service_discovery_providers()
        upsert = Offering.objects.update_or_create

        def abort_second(*args, **kwargs):
            if kwargs["offering_id"] == records[1]["offerings"][0]["offering_id"]:
                raise IntegrityError("Task-only rollback probe")
            return upsert(*args, **kwargs)

        with offline_bootstrap_settings():
            before = _database_state()
            with patch.object(Offering.objects, "update_or_create", side_effect=abort_second):
                with self.assertRaises(IntegrityError):
                    import_service_discovery_provider_records(records)
            self.assertEqual(_database_state(), before)
            summary = import_service_discovery_provider_records(records)
            stored = _database_state(include_update_times=False)
            self.assertEqual(import_service_discovery_provider_records(records), summary)
            self.assertEqual(load_service_discovery_providers_from_db(), records)
            self.assertEqual(_database_state(include_update_times=False), stored)
        self.assertEqual(sync._catalogue_write_watermark()[0], 0)
        self.assertFalse(ProviderPublication.objects.exists())
        self._search(code=503)
        with override_settings(MDC_API_V2_ENABLED=False):
            sync.rebuild_service_discovery_catalogue()
            revision = self._revision()
        self.assertEqual(self._revision(), revision)
        self._search()
        print(f"20E.4.1 offline import {summary}; atomic rollback; no history; rebuild before authority at empty watermark {revision}", flush=True)

    def test_full_approved_option_b_graph_prepared_with_api_v2_off(self):
        self._register_approved_spur_fixture()
        expected = _fixture("consumer/spur_gear_response.json")
        self.assertEqual(self._search(), expected)
        before = self._revision()
        self._put(Graph())
        with override_settings(MDC_API_V2_ENABLED=False):
            sync.rebuild_service_discovery_catalogue()
            self.assertEqual(self._revision(), before)
        self.assertEqual(self._search(), expected)
        print(f"20E.4.1 v2-off rebuild, exact marker and unchanged approved full Option B body at {before}", flush=True)

    def _register_approved_spur_fixture(self):
        response = self.client.post("/api/provider-publication", _example("spur_gear"), format="json", **_V2)
        self.assertEqual(response.status_code, 201, response.json())


def _database_state(*, include_update_times=True):
    return tuple(
        [
            {key: value for key, value in row.items() if include_update_times or key != "updated_at"}
            for row in model.objects.order_by("pk").values()
        ]
        for model in (Provider, Offering, ProviderCertification, ProviderPublication, CatalogueSyncEvent)
    )


class OfflineImportBoundaryTests(TestCase):
    def setUp(self):
        self.records = load_service_discovery_providers()

    @offline_bootstrap_settings()
    def test_default_and_operational_imports_fail_closed_via_service_and_cli(self):
        before = _database_state()
        for config, reason in [
            ({"MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED": False}, "disabled"),
            *[
                ({name: value}, "offline configuration")
                for name, value in (
                    ("MDC_API_V2_ENABLED", True),
                    ("MDC_PROVIDER_PUBLICATION_ENABLED", True),
                    ("MDC_CATALOG_SYNC_ENABLED", True),
                    ("MDC_CATALOG_AUTO_SYNC_ENABLED", True),
                    ("MDC_AUTHORITATIVE_PREVIEW_PROOF", True),
                    ("SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT", _QUERY),
                    ("SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT", _GRAPH),
                )
            ],
        ]:
            with self.subTest(config=config), override_settings(**config):
                with self.assertRaisesMessage(ServiceDiscoveryImportError, reason):
                    import_service_discovery_provider_records(self.records)
                with self.assertRaisesMessage(CommandError, reason):
                    call_command("import_service_discovery_providers")
                self.assertEqual(_database_state(), before)

    @offline_bootstrap_settings()
    def test_import_rejects_all_operational_lineage_including_redacted_v1(self):
        for status, event_status, operation, version in (
            ("persisted", None, "create", "2.0"),
            ("sync_pending", "pending", "update", "2.0"),
            ("sync_failed", "failed", "update", "2.0"),
            ("synced", "succeeded", "create", "2.0"),
            ("synced", "succeeded", "delete", "1.0"),
        ):
            with self.subTest(status=status, operation=operation, version=version):
                publication = ProviderPublication.objects.create(
                    provider_id_snapshot="task20e41_history", status=status,
                    operation=operation, contract_version=version,
                )
                if event_status:
                    CatalogueSyncEvent.objects.create(
                        publication=publication, entity_type="provider",
                        entity_id=publication.provider_id_snapshot,
                        operation="delete" if operation == "delete" else "upsert",
                        status=event_status,
                    )
                before = _database_state()
                with self.assertRaisesMessage(ServiceDiscoveryImportError, "publication history"):
                    import_service_discovery_provider_records(self.records)
                with self.assertRaisesMessage(CommandError, "publication history"):
                    call_command("import_service_discovery_providers")
                self.assertEqual(_database_state(), before)
                publication.delete()
