"""Focused verification of the private demo through its real same-origin Next relay."""
import argparse
from copy import deepcopy
import http.cookiejar
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import build_opener, HTTPCookieProcessor, ProxyHandler, Request
from uuid import uuid4

from local_demo import DATASET, STATE, docker, manage, verify_private

ORIGIN = "http://localhost:3000"
PROVIDER = "demo20f_brackets"
PRIMARY = PROVIDER + "_primary"
FLEXIBLE = PROVIDER + "_flexible"
GEAR = "demo20f_protected_spur_manufacturing"
CONTROL = "demo20f_control_bracket_manufacturing"
PUB = "provider-publication"
results = []

class Client:
    def __init__(self):
        self.open = build_opener(ProxyHandler({}), HTTPCookieProcessor(http.cookiejar.CookieJar())).open

    def request(self, method, path, body=None, etag=None, origin=ORIGIN, headers=None):
        send_headers = {"Accept": "application/json", "Origin": origin, **(headers or {})}
        if etag:
            send_headers["If-Match"] = etag
        if body is not None:
            send_headers["Content-Type"] = "application/json"
        request = Request(ORIGIN + path, data=json.dumps(body).encode() if body is not None else None,
                          headers=send_headers, method=method)
        try:
            response = self.open(request, timeout=50)
        except HTTPError as error:
            response = error
        with response:
            payload = response.read()
            value = json.loads(payload) if "application/json" in response.headers.get("Content-Type", "") else None
            return response.status, value, response.headers.get("ETag")

    def login(self, code, role):
        status, value, _ = self.request("POST", "/api/mdc-local-session", {"code": code})
        assert status == 200 and value["identity"]["role"] == role, "Local identity mismatch."

    def call(self, check, method, path, status=200, **args):
        observed, data, tag = self.request(method, "/api/mdc/" + path, **args)
        if observed != status:
            raise AssertionError(f"{check}: expected {status}, got {observed}: {data}")
        results.append({"check": check, "http": observed, **({"code": data["error"]["code"]} if data and "error" in data else {})})
        return data, tag

def offering(identity, horizontal, vertical):
    return {
        "offering_id": identity, "offering_name": "Flexible bracket production" if identity == FLEXIBLE else "Primary bracket production",
        "service_category": "precision_metal_parts", "part_family": "metal_part",
        "supported_part_types": [{"part_type": "bracket"}],
        "part_type_capabilities": {"bracket": {
            "horizontal_flange_length_mm": {"min": 10, "max": horizontal},
            "vertical_flange_length_mm": {"min": 10, "max": vertical},
            "number_of_holes": {"min": 0, "max": 8},
        }},
        "generic_capabilities": {"materials": [{"material": "steel", "available_grades": ["42CrMo4"]}]},
    }

def search(client, check, horizontal=130, vertical=None, expected=(), gear=None, unavailable=False):
    selection = "spur_gear" if gear is not None else "bracket"
    scoped = {"horizontal_flange_length_mm": {"exact": horizontal}}
    if vertical is not None:
        scoped["vertical_flange_length_mm"] = {"exact": vertical}
    if gear is not None:
        requirements = {"part_family_specifications": {"module": {"exact": gear}}}
    else:
        requirements = {"part_type_specifications": scoped, "generic_requirements": {
            "certifications": ["AS9100_D", "ISO9001_2015"]}}
    payload = {
        "contract_version": "2.0", "request_id": "req-" + str(uuid4()), "consumer_id": "demo20f_actor_consumer",
        "service_category": "precision_gears" if gear is not None else "precision_metal_parts",
        "part_type": selection, "part_family": "gear" if gear is not None else "metal_part", "requirements": requirements
    }
    value, _ = client.call(check, "POST", "service-discovery/search", status=503 if unavailable else 200, body=payload)
    if unavailable:
        assert value["error"]["code"] == "service_discovery_search_unavailable"
    else:
        assert value["request_id"] == payload["request_id"] and value["result_count"] == len(expected), (check, value)
        assert sorted(item["offering_id"] for item in value["results"]) == sorted(expected), (check, value)
        assert all("match" not in item and "gear_quality" not in item.get("family_capabilities", {}) for item in value["results"])
        results[-1]["offering_ids"] = sorted(expected)

def strong(tag):
    assert isinstance(tag, str) and tag.startswith('"') and tag.endswith('"')

def fingerprints():
    return docker("exec", "mdc20f-db", "psql", "-U", "mdc20f_setup", "-d", DATASET, "-Atc",
        "select offering_id || ':' || md5(row_to_json(providers_offering)::text) from providers_offering "
        "where offering_id in ('demo20f_protected_spur_manufacturing','demo20f_control_bracket_manufacturing') order by offering_id").splitlines()

def run(clean_checkpoint=False):
    verify_private()
    codes = json.loads((STATE / "enrollment-codes.json").read_text())
    anonymous = Client()
    anonymous.call("Anonymous relay request denied", "GET", "catalog/filters", status=401)
    for page in ("demo", "demo/consumer-search", "demo/provider", "demo/admin-audit"):
        assert anonymous.request("GET", "/" + page)[0] == 200
        results.append({"check": "Compiled localhost page " + page, "http": 200})
    consumer, provider, admin = Client(), Client(), Client()
    for role, client in [("consumer", consumer), ("provider", provider), ("admin", admin)]:
        client.login(codes[role][0], role)
        results.append({"check": f"Signed local session for {role}", "http": 200})
    consumer.call("Wrong origin denied", "POST", "service-discovery/search", status=403, body={}, origin="http://example.invalid")
    consumer.call("Explicit v1 local mutation request denied", "POST", PUB, status=400,
                  body={"contract_version": "1.0"})
    registry, _ = consumer.call("Restricted registry", "GET", "catalog/filters")
    assert registry["registry_version"] == "2.0-gear-quality-restricted"
    assert len(registry["part_types"]) == 16 and not registry["gear_quality_standards"]
    assert "module" in registry["family_profiles"]["gear"]["fields"]
    assert "spline_module" in registry["part_type_profiles"]["splined_shaft"]["fields"]
    assert "horizontal_flange_length_mm" in registry["part_type_profiles"]["bracket"]["fields"]
    assert "gear_quality" not in registry["field_definitions"]
    assert all("gear_quality" not in p["fields"] for p in list(registry["family_profiles"].values())
               + list(registry["part_type_profiles"].values()))

    initial = fingerprints()
    assert len(initial) == 2, initial
    ppath = "providers/" + PROVIDER
    opath = "offerings/" + PRIMARY
    fpath = "offerings/" + FLEXIBLE
    gear_path = "offerings/" + GEAR
    if clean_checkpoint:
        checkpoint, tag = admin.call("Read the exact interrupted synthetic registration", "GET", ppath)
        assert checkpoint["provider_name"] == "Synthetic Bracket Manufacturing"
        assert checkpoint["status"] == "active" and {row["offering_id"] for row in checkpoint["offerings"]} == {PRIMARY}
        receipt, _ = admin.call("Clear only the interrupted synthetic test registration", "DELETE", ppath, etag=tag)
        assert receipt["status"] == "completed" and receipt["provider_id"] == PROVIDER

    good = {
        "provider_id": PROVIDER, "provider_name": "Synthetic Bracket Manufacturing", "country": "Finland",
        "certifications": [{"code": "AS9100_D"}, {"code": "ISO9001_2015"}], "offerings": [offering(PRIMARY, 140, 75)],
    }
    search(consumer, "Initial certified bracket result", expected=())
    search(consumer, "Protected spur Module 4", gear=4, expected=(GEAR,))
    search(consumer, "Contradictory Module 99", gear=99)
    consumer.call("Consumer publication denied", "POST", PUB, status=403, body=good)
    provider.call("Provider foreign provider read denied", "GET", "providers/demo20f_protected_spur", status=403)
    provider.call("Provider foreign offering update denied", "PATCH", gear_path, status=403,
                  body={"offering_name": "Unauthorized change"}, etag='"stale"')
    provider.call("Spoofed actor cannot authorize provider status", "PATCH", ppath, status=403,
                  body={"status": "suspended"}, etag='"stale"', headers={"X-MDC-Actor-Id": "demo20f_actor_admin"})
    bad_quality = {"request_id": "quality-test", "consumer_id": "demo20f_actor_consumer", "service_category": "precision_gears",
                   "part_family": "gear", "part_type": "spur_gear",
                   "requirements": {"part_family_specifications": {"gear_quality": {"standard": "DIN", "max_class": 5}}}}
    value, _ = consumer.call("Mandatory gear quality rejected", "POST", "service-discovery/search", status=400, body=bad_quality)
    assert value["errors"][0]["field"].endswith("gear_quality")
    declaration = deepcopy(good)
    declaration["offerings"][0]["family_capabilities"] = {"gear_quality": None}
    value, _ = provider.call("Explicit gear quality declaration rejected", "POST", PUB + "/validation", status=400, body=declaration)
    assert not value["valid"]
    value, _ = provider.call("Provider validation does not persist", "POST", PUB + "/validation", body=good)
    assert value["valid"] is True
    provider.call("Validated provider is still absent", "GET", ppath, status=404)
    value, ptag = provider.call("Registration completed", "POST", PUB, status=201, body=good)
    assert value["status"] == "completed" and value["offering_ids"] == [PRIMARY]
    strong(ptag)
    search(consumer, "Registration immediately discoverable", expected=(PRIMARY,))
    value, ptag2 = provider.call("Provider PATCH completed", "PATCH", ppath, body={"provider_name": "Synthetic Bracket Engineering"}, etag=ptag)
    assert value["status"] == "completed" and ptag2 != ptag
    strong(ptag2)
    provider.call("Stale provider revision rejected", "PATCH", ppath, status=412, body={"provider_name": "Stale edit"}, etag=ptag)
    provider.call("Missing provider revision rejected", "PATCH", ppath, status=428, body={"provider_name": "Missing token"})
    search(consumer, "Provider PATCH remains discoverable", expected=(PRIMARY,))
    value, atag = provider.call("Add offering completed", "POST", ppath + "/offerings", status=201, body=offering(FLEXIBLE, 160, 75))
    assert value["status"] == "completed" and value["offering_id"] == FLEXIBLE
    strong(atag)
    search(consumer, "Both offerings visible after add", expected=(PRIMARY, FLEXIBLE))
    search(consumer, "170 by 80 excluded before PATCH", horizontal=170, vertical=80)
    value, atag2 = provider.call("Offering PATCH completed", "PATCH", fpath, etag=atag,
        body={"part_type_capabilities": {"bracket": {"horizontal_flange_length_mm": {"min": 10, "max": 180},
                                                    "vertical_flange_length_mm": {"min": 10, "max": 90}}}})
    assert value["status"] == "completed" and atag2 != atag
    strong(atag2)
    search(consumer, "Only flexible offering qualifies after capability PATCH", horizontal=170, vertical=80, expected=(FLEXIBLE,))
    provider.call("Provider hard-delete offering denied", "DELETE", fpath, status=403, etag=atag2)
    value, gear_tag = admin.call("Protected gear read suppresses quality", "GET", gear_path)
    assert "gear_quality" not in value.get("family_capabilities", {})
    value, _ = admin.call("Protected offering deletion denied", "DELETE", gear_path, status=403, etag=gear_tag)
    assert value["error"]["code"] == "restricted_gear_quality_evidence"

    _, latest = provider.call("Latest provider aggregate ETag", "GET", ppath)
    control = STATE / "controls/deny-put"
    assert not control.exists(), "A previous fault injection remains active."
    control.touch(exist_ok=False)
    try:
        pending, etag = provider.call("Graph Store failure returns committed pending receipt", "PATCH", ppath, status=503, etag=latest,
                     body={"provider_name": "Recovered Synthetic Bracket Engineering"})
        assert pending["status"] == "publication_pending" and "publication_id" not in pending and not etag
        assert pending["error"]["code"] == "catalogue_publication_incomplete"
        data, _ = provider.call("Pending database change committed", "GET", ppath)
        assert data["provider_name"] == "Recovered Synthetic Bracket Engineering"
        search(consumer, "Pending catalogue revision cannot serve stale discovery", unavailable=True)
        publication = docker("exec", "mdc20f-db", "psql", "-U", "mdc20f_setup", "-d", DATASET, "-Atc",
                             "select id from providers_providerpublication where status='sync_failed'")
        assert str(__import__("uuid").UUID(publication)) == publication
    finally:
        control.unlink(missing_ok=True)
    manage("recovery.env", "sync_service_discovery_catalogue", "--publication-id", publication)
    results.append({"check": "Recovered original publication without mutation replay", "publication_id": publication})
    search(consumer, "Recovered catalogue can serve supported discovery", expected=(PRIMARY, FLEXIBLE))
    _, current = admin.call("Admin reads scoped provider revision before status update", "GET", ppath)
    value, tag = admin.call("Admin suspension completed", "PATCH", ppath, etag=current, body={"status": "suspended"})
    assert value["status"] == "completed"
    search(consumer, "Suspended provider excluded")
    admin.call("Admin reactivation of unprotected provider", "PATCH", ppath, etag=tag, body={"status": "active"})
    search(consumer, "Reactivated provider discoverable", expected=(PRIMARY, FLEXIBLE))
    _, etag = admin.call("Admin reads current flexible offering revision", "GET", fpath)
    value, deleted_tag = admin.call("Admin offering DELETE completed", "DELETE", fpath, etag=etag)
    assert value["status"] == "completed" and not deleted_tag
    search(consumer, "Deleted flexible removed from discovery", expected=(PRIMARY,))
    _, etag = admin.call("Admin reads current provider revision for deletion", "GET", ppath)
    value, deleted_tag = admin.call("Admin provider DELETE completed", "DELETE", ppath, etag=etag)
    assert value["status"] == "completed" and not deleted_tag
    search(consumer, "Deleted provider removed from discovery")
    search(consumer, "Unrelated spur remains discoverable", gear=4, expected=(GEAR,))
    assert fingerprints() == initial, "An unrelated synthetic record changed."
    revision = manage("recovery.env", "shell", "-c",
        "from apps.providers.catalogue_sync_service import verify_current_catalogue_visibility; "
        "print(verify_current_catalogue_visibility(require_v2_projection=True))").strip().splitlines()[-1]
    assert len(revision) == 64
    return {"result": "pass", "checks": results, "final_revision": revision, "unrelated_offering_fingerprints": initial}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean-checkpoint", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.clean_checkpoint), indent=2))
