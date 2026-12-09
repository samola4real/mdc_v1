"""Rehearse the Fuseki writer ACL with disposable loopback Docker resources."""
import base64
import hashlib
import json
from pathlib import Path
import secrets
import subprocess
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

FUSEKI = "stain/jena-fuseki:latest"
NODE = "node:22-alpine"
DATASET = "mdc_g42r2a"
SCOPE = "mdc.scope=g42r2a-isolated"
MARKER = b"<urn:g42r2a:item> <urn:g42r2a:status> <urn:g42r2a:published> .\n"
QUERY = "SELECT ?s ?p ?o WHERE { ?s ?p ?o } ORDER BY ?s ?p ?o"
MIME = "application/sparql-results+json"
ROOT = Path(__file__).resolve().parent
FILTER = ROOT.parent / "16f-r3-permanent-cloudflare-docker/docker/validation-routes.cjs"

def docker(*args, check=True):
    result = subprocess.run(["docker", *args], capture_output=True, text=True, timeout=60)
    if check and result.returncode:
        # Docker receives paths and public settings only. Authentication stays out of argv.
        raise RuntimeError(f"Docker {args[0]} failed: {result.stderr.strip()[:400]}")
    return result.stdout.strip()

def acl(users):
    assignments = "\n".join(f"{name} = {secret}, {role}" for name, (secret, role) in users.items())
    return f"""[main]
ssl.enabled = false
plainMatcher = org.apache.shiro.authc.credential.SimpleCredentialsMatcher
iniRealm.credentialsMatcher = $plainMatcher

[users]
{assignments}

[roles]
mdcValidationWriter = mdc-validation-graph:update
mdcValidationRecovery = mdc-validation-graph:read, mdc-validation-graph:update

[urls]
/{DATASET}/sparql = anon
/{DATASET}/data = authcBasic, rest[mdc-validation-graph]
/$/ = authcBasic, roles[admin]
/$/** = authcBasic, roles[admin]
/** = authcBasic, roles[admin]
"""

def tdb_config():
    return f"""@prefix fuseki: <http://jena.apache.org/fuseki#> .
@prefix tdb2: <http://jena.apache.org/2016/tdb#> .
@prefix : <urn:g42r2a:> .

:primary a fuseki:Service ;
  fuseki:name "{DATASET}" ;
  fuseki:serviceQuery "sparql" ;
  fuseki:serviceReadWriteGraphStore "data" ;
  fuseki:serviceUpdate "update" ;
  fuseki:dataset :primaryData .
:primaryData a tdb2:DatasetTDB2 ; tdb2:location "/store/primary" .

:other a fuseki:Service ;
  fuseki:name "mdc_g42r2a_other" ;
  fuseki:serviceQuery "sparql" ;
  fuseki:serviceReadWriteGraphStore "data" ;
  fuseki:dataset :otherData .
:otherData a tdb2:DatasetTDB2 ; tdb2:location "/store/other" .
"""

def bind(host, destination, readonly=False):
    return f"type=bind,source={host},target={destination}" + (",readonly" if readonly else "")

def make_request(base, method, path, auth=None, body=None, media=None):
    if not base.startswith("http://127.0.0.1:"):
        raise ValueError("The rehearsal gateway must be on loopback")
    headers = {"Accept": "text/turtle" if method in {"GET", "HEAD"} else MIME}
    if auth:
        headers["Authorization"] = "Basic " + base64.b64encode(f"{auth[0]}:{auth[1]}".encode()).decode()
    if media:
        headers["Content-Type"] = media
    request = Request(base + path, data=body, headers=headers, method=method)
    try:
        with urlopen(request, timeout=6) as response:
            return response.status, response.read()
    except HTTPError as error:
        return error.code, error.read()

def record(evidence, label, observed, allowed):
    evidence.append({"check": label, "observed": observed, "expected": list(allowed)})
    if observed not in allowed:
        raise AssertionError(f"{label}: got {observed}, expected {allowed}")

def run(temporary):
    suffix = secrets.token_hex(4)
    origin = f"g42r2a-origin-{suffix}"
    gateway = f"g42r2a-gateway-{suffix}"
    edge = f"g42r2a-edge-{suffix}"
    back = f"g42r2a-private-{suffix}"
    containers = []
    networks = []
    writer, recovery, admin = "writer", "recovery", "operator"
    users = {name: (secrets.token_urlsafe(27), role)
             for name, role in [(writer, "mdcValidationWriter"),
                                (recovery, "mdcValidationRecovery"), (admin, "admin")]}
    old_writer = writer, users[writer][0]
    recovery_auth = recovery, users[recovery][0]
    evidence = []
    data = f"/{DATASET}/data?default"
    query = f"/{DATASET}/sparql"
    query_body = urlencode({"query": QUERY}).encode()

    def request(method, path, auth=None, body=None, media=None):
        return make_request(base, method, path, auth, body, media)

    def verify_query(label, expected):
        status, content = request("POST", query, body=query_body, media="application/x-www-form-urlencoded")
        record(evidence, label, status, (200,))
        result = json.loads(content)["results"]["bindings"]
        assert [row["s"]["value"] for row in result] == expected, label
        return hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()

    def ready():
        for _ in range(35):
            try:
                status, _ = request("POST", query, body=query_body, media="application/x-www-form-urlencoded")
                if status == 200:
                    return
            except (TimeoutError, URLError):
                pass
            time.sleep(1)
        raise RuntimeError("Isolated SPARQL gateway did not become ready")

    try:
        for image, image_prefix in ((FUSEKI, "b1d0c96f19ad"), (NODE, "1314fb30ec37")):
            image_id = docker("image", "inspect", "--format", "{{.Id}}", image)
            if not image_id.removeprefix("sha256:").startswith(image_prefix):
                raise RuntimeError(f"Cached image identity changed for {image}")

        private_store = temporary / "store"
        (private_store / "primary").mkdir(parents=True)
        (private_store / "other").mkdir()
        settings_path = temporary / "shiro.ini"
        settings_path.write_text(acl(users), encoding="utf-8")
        config_path = temporary / "fuseki.ttl"
        config_path.write_text(tdb_config(), encoding="utf-8")
        filter_path = temporary / "filter.cjs"
        filter_path.write_text(FILTER.read_text(encoding="utf-8")
                               .replace("/mdc_validation/", f"/{DATASET}/")
                               .replace("'mdc-fuseki-validation'", repr(origin)), encoding="utf-8")

        for net_name, extra in ((edge, []), (back, ["--internal"])):
            networks.append(docker("network", "create", "--label", SCOPE, *extra, net_name))
        containers.append(docker("run", "-d", "--pull", "never", "--label", SCOPE, "--name", origin,
                                 "--network", back, "--mount", bind(settings_path, "/fuseki/shiro.ini", True),
                                 "--mount", bind(config_path, "/g42r2a/config.ttl", True),
                                 "--mount", bind(private_store, "/store"),
                                 "--entrypoint", "/jena-fuseki/fuseki-server", FUSEKI,
                                 "--config=/g42r2a/config.ttl"))
        containers.append(docker("run", "-d", "--pull", "never", "--label", SCOPE, "--name", gateway,
                                 "--network", edge, "--publish", "127.0.0.1::3032",
                                 "--mount", bind(filter_path, "/lab/filter.cjs", True), NODE, "node", "/lab/filter.cjs"))
        docker("network", "connect", back, gateway)
        assert not docker("port", origin), "Raw origin unexpectedly has a published port"
        address = docker("port", gateway, "3032/tcp")
        assert address.startswith("127.0.0.1:") and address.split(":")[1].isdigit()
        base = "http://" + address
        ready()

        graph_payload = (MARKER, "text/turtle")
        record(evidence, "Anonymous default-graph write", request("PUT", data, None, *graph_payload)[0], (401,))
        record(evidence, "Wrong password default-graph write",
               request("PUT", data, (writer, secrets.token_urlsafe(16)), *graph_payload)[0], (401,))
        record(evidence, "Writer default-graph Turtle PUT", request("PUT", data, old_writer, *graph_payload)[0], (200, 201, 204))
        graph_digest = verify_query("Anonymous SPARQL sees exact published fixture", ["urn:g42r2a:item"])
        for method in ("GET", "HEAD"):
            record(evidence, f"Writer {method} cannot read Graph Store", request(method, data, old_writer)[0], (401, 403))
            record(evidence, f"Recovery {method} retains Graph Store access", request(method, data, recovery_auth)[0], (200,))
        record(evidence, "Recovery default-graph PUT retained", request("PUT", data, recovery_auth, *graph_payload)[0], (200, 201, 204))
        for label, method, path, media in (
            ("DELETE default graph", "DELETE", data, None),
            ("POST default graph", "POST", data, "text/turtle"),
            ("PUT wrong content type", "PUT", data, "application/json"),
            ("PUT named graph", "PUT", f"/{DATASET}/data?graph=urn:other", "text/turtle"),
            ("PUT non-exact default query", "PUT", f"/{DATASET}/data?default&graph=urn:other", "text/turtle"),
            ("Update endpoint", "POST", f"/{DATASET}/update", "application/sparql-update"),
            ("Administration", "GET", "/$/datasets", None),
            ("Unrelated dataset", "PUT", "/mdc_g42r2a_other/data?default", "text/turtle"),
        ):
            status, _ = request(method, path, old_writer, MARKER if method in {"PUT", "POST"} else None, media)
            record(evidence, label, status, (404,))

        update = urlencode({"update": "INSERT DATA { <urn:g42r2a:blocked> <urn:p> <urn:o> }"}).encode()
        status, _ = request("POST", query, body=update, media="application/x-www-form-urlencoded")
        record(evidence, "SPARQL query path rejects update form field", status, (400, 405, 415))

        probe_src = """
const http = require('node:http');
const [origin, address, gateway] = process.argv.slice(1);
function reach(host, port) {
    return new Promise(resolve => {
        const req = http.request({host, port, path: '/', timeout: 2000},
            response => { response.resume(); resolve(true); });
        req.on('timeout', () => req.destroy());
        req.on('error', () => resolve(false));
        req.end();
    });
}
Promise.all([reach(origin, 3030), reach(address, 3030), reach(gateway, 3032)])
  .then(values => console.log(JSON.stringify(values)));
"""
        ip = docker("inspect", "--format", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}", origin)
        probe_name = f"g42r2a-probe-{suffix}"
        probe_id = docker("create", "--pull", "never", "--label", SCOPE, "--name", probe_name,
                          "--network", edge, NODE, "node", "-e", probe_src, origin, ip, gateway)
        containers.append(probe_id)
        visible = json.loads(docker("start", "-a", probe_id))
        record(evidence, "Connector-side reachability [raw DNS, raw IP, gateway]", visible, ([False, False, True],))

        private_probe = """
const http = require('node:http');
const fs = require('node:fs');
const { origin, credentials, paths } = JSON.parse(fs.readFileSync(0, 'utf8'));
Promise.all(paths.map(([who, path]) => new Promise((resolve, reject) => {
    const authorization = 'Basic ' + Buffer.from(credentials[who].join(':')).toString('base64');
    const req = http.get({host: origin, port: 3030, path, headers: {authorization}, timeout: 5000},
        response => { response.resume(); resolve(response.statusCode); });
    req.on('timeout', () => req.destroy());
    req.on('error', reject);
}))).then(statuses => console.log(JSON.stringify(statuses))).catch(() => { process.exitCode = 1; });
"""
        private_cases = [
            (writer, "/$/datasets", "Origin independently denies writer administration", (401, 403)),
            (writer, f"/{DATASET}/update", "Origin independently denies writer update route", (401, 403)),
            (writer, "/mdc_g42r2a_other/data?default", "Origin denies writer unrelated dataset", (401, 403)),
            (admin, "/$/datasets", "Private administrator retains authorized access", (200,)),
        ]
        probe_input = json.dumps({
            "origin": origin,
            "credentials": {name: [name, users[name][0]] for name in (writer, admin)},
            "paths": [[user, path] for user, path, _, _ in private_cases],
        })
        result = subprocess.run(["docker", "exec", "-i", gateway, "node", "-e", private_probe],
                                input=probe_input, capture_output=True, text=True, timeout=15)
        if result.returncode:
            raise RuntimeError("Private authorization probe did not complete")
        private_statuses = json.loads(result.stdout)
        for (_, _, label, expected), observed in zip(private_cases, private_statuses, strict=True):
            record(evidence, label, observed, expected)

        del users[writer]
        # Rewrite the existing bind-mounted inode before restart to exercise revocation with TDB2 intact.
        settings_path.write_text(acl(users), encoding="utf-8")
        docker("restart", origin)
        ready()
        record(evidence, "Revoked writer cannot PUT", request("PUT", data, old_writer, *graph_payload)[0], (401,))
        assert verify_query("Graph fingerprint after revocation", ["urn:g42r2a:item"]) == graph_digest
        record(evidence, "Recovery GET after revocation", request("GET", data, recovery_auth)[0], (200,))
        record(evidence, "Recovery PUT after revocation", request("PUT", data, recovery_auth, *graph_payload)[0], (200, 201, 204))
        assert verify_query("Graph unchanged after recovery PUT", ["urn:g42r2a:item"]) == graph_digest
        return {"result": "pass", "graph_fingerprint_sha256": graph_digest, "checks": evidence}
    finally:
        for container in reversed(containers):
            current = docker("inspect", "--format", "{{.Id}} {{json .Config.Labels}}", container).split(" ", 1)
            assert current[0] == container and json.loads(current[1]).get("mdc.scope") == "g42r2a-isolated"
            docker("rm", "-f", container)
        for network in reversed(networks):
            current = docker("network", "inspect", "--format", "{{.Id}} {{json .Labels}}", network).split(" ", 1)
            assert current[0] == network and json.loads(current[1]).get("mdc.scope") == "g42r2a-isolated"
            docker("network", "rm", network)

if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="mdc-g42r2a-") as directory:
        print(json.dumps(run(Path(directory)), indent=2))
