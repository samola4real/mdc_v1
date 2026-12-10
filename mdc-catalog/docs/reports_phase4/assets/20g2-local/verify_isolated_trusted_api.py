"""Run the Task 20G.2 proof on disposable internal Docker targets."""

from contextlib import ExitStack
from io import BytesIO
from pathlib import Path
import json
import secrets
import subprocess
from tempfile import TemporaryDirectory
import time
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[5]
ASSETS = Path(__file__).resolve().parent
FRONTEND = ROOT / "mdc-catalog/demo-frontend"
SCOPE = "task20g2-local"
API = "b5bf42a1588bd307ca3378a5d2e4f0f78899a68f"
SEEDS = "15210377210ecaea24bb25f8ec0a93ca08cf5161"
DATASET = "mdc20g2_validation"
DATA = "mdc20g2-data"
ORIGIN = "mdc20g2-origin"
DB = "mdc20g2-db"
FUSEKI = "mdc20g2-fuseki"
GATEWAY = "mdc20g2-query"
BACKEND = "mdc20g2-backend"
APP_IMAGE = "mdc-g1-packaging-verification:32014-d288f703"
NODE = "node:22-alpine"
POSTGRES = "postgres:16-alpine"
JENA = "stain/jena-fuseki:latest"
VOLUMES = ("mdc20g2-postgres", "mdc20g2-fuseki-data")
CONTAINERS = (DB, FUSEKI, GATEWAY, BACKEND, "mdc20g2-bootstrap", "mdc20g2-proof")
BASELINE = ("mdc20f-ingress", "mdc20f-ui", "mdc20f-db", "mdc20f-fuseki", "mdc20f-graph-gateway", "mdc20f-backend")
TABLES = tuple("providers_" + name for name in (
    "provider", "offering", "providercertification", "providerpublication", "cataloguesyncevent", "cataloguesynclease"
))


def docker(*args, input_text=None, allow_failure=False, timeout=150):
    run = subprocess.run(["docker", *args], input=input_text, text=True, capture_output=True, timeout=timeout)
    if run.returncode and not allow_failure:
        raise RuntimeError(f"Task Docker operation {args[0]} failed with status {run.returncode}.")
    return run.stdout.strip() if not run.returncode else None


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=30)


def mounting(source, target):
    return f"type=bind,source={Path(source).resolve()},target={target},readonly"


def labels(kind, name):
    fmt = "{{json .Config.Labels}}" if kind == "container" else "{{json .Labels}}"
    current = docker(kind, "inspect", "--format", fmt, name, allow_failure=True)
    return None if current is None else json.loads(current) or {}


def remove_task_resource(kind, name):
    current = labels(kind, name)
    if current is None:
        return
    if current.get("mdc.scope") != SCOPE:
        raise RuntimeError(f"Cleanup stopped for unrecognized {kind} {name}.")
    docker(kind, "rm", *(["-f"] if kind == "container" else []), name)


def fresh(stack, kind, name, *options):
    if labels(kind, name) is not None:
        raise RuntimeError(f"Fresh-task requirement failed for {kind} {name}.")
    if kind == "container":
        docker(kind, "create", "--pull", "never", "--label", f"mdc.scope={SCOPE}", "--name", name, *options)
    else:
        docker(kind, "create", "--label", f"mdc.scope={SCOPE}", *options, name)
    stack.callback(remove_task_resource, kind, name)
    if labels(kind, name).get("mdc.scope") != SCOPE:
        raise RuntimeError(f"Task identity could not be verified for {kind} {name}.")


def task_networks(name, expected):
    networks = json.loads(docker("inspect", "--format", "{{json .NetworkSettings.Networks}}", name))
    if set(networks) != set(expected) or docker("port", name):
        raise RuntimeError(f"Unexpected ingress or network membership for {name}.")
    for network in expected:
        if labels("network", network).get("mdc.scope") != SCOPE or docker(
            "network", "inspect", "--format", "{{.Internal}}", network
        ) != "true":
            raise RuntimeError("The test would use a non-isolated network.")


def wait_for(check, description):
    for _ in range(35):
        if check():
            return
        time.sleep(1)
    raise RuntimeError(f"Readiness timeout: {description}.")


def env_file(state, filename, values):
    path = state / filename
    path.write_text("".join(f"{key}={value}\n" for key, value in values.items()), encoding="utf-8")
    return path


def database(sql):
    return docker("exec", "-i", DB, "psql", "-v", "ON_ERROR_STOP=1", "-U", "mdc20g2_setup", "-d", DATASET,
                  "-Atq", input_text=sql)


def db_fingerprint():
    queries = [
        f"SELECT '{table}' || ':' || count(*) || ':' || md5(coalesce(string_agg(to_jsonb(entry)::text, ',' ORDER BY to_jsonb(entry)::text), '')) FROM public.{table} entry;"
        for table in TABLES
    ]
    return database("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;\n" + "\n".join(queries) + "\nCOMMIT;").splitlines()


def graph_fingerprint():
    script = f"""
const values = new URLSearchParams({{query:'SELECT ?s ?p ?o WHERE {{ ?s ?p ?o }} ORDER BY ?s ?p ?o'}});
const response = await fetch('http://127.0.0.1:3032/{DATASET}/sparql', {{
    method:'POST', headers:{{Accept:'application/sparql-results+json'}}, body:values
}});
if (!response.ok) process.exit(1);
const rows = (await response.json()).results.bindings;
const {{createHash}} = await import('node:crypto');
console.log(JSON.stringify({{count:rows.length,sha256:createHash('sha256').update(JSON.stringify(rows)).digest('hex')}}));
"""
    return json.loads(docker("exec", GATEWAY, "node", "--input-type=module", "-e", script))


def prepare_source(state):
    checkout = state / "source"
    with ZipFile(BytesIO(git("archive", "--format=zip", API, "mdc-catalog/backend"))) as archive:
        archive.extractall(checkout)
    fixtures = state / "fixtures"
    fixtures.mkdir()
    for previous, provider, suffix in (
        ("example_bracket", "g2alpha", "bracket"), ("example_spur_gear", "g2alpha_partner", "spur")
    ):
        source = f"{SEEDS}:mdc-catalog/docs/reports_phase4/G1_staging_inputs/providers/{previous}.yaml"
        fixture = json.loads(git("show", source).decode())
        fixture["provider"]["provider_id"] = provider
        for offering in fixture["offerings"]:
            offering["provider_id"] = provider
            offering["offering_id"] = f"{provider}_{suffix}"
        (fixtures / f"{provider}.yaml").write_text(json.dumps(fixture), encoding="utf-8")

    draft_source = f"{API}:mdc-catalog/docs/contracts_v2/Marketplace/examples/provider/bracket.json"
    draft = json.loads(git("show", draft_source).decode())
    draft["provider_id"] = "g2alpha"
    draft["offerings"][0]["offering_id"] = "g2alpha_new_draft"
    (state / "validation.json").write_text(json.dumps(draft), encoding="utf-8")
    return checkout, fixtures


def verify_reader_grants():
    operation_checks = [
        f"has_table_privilege('mdc20g2_reader','public.{table}','{verb}')"
        for table in TABLES for verb in ("INSERT", "UPDATE", "DELETE", "TRUNCATE")
    ]
    permission = database("BEGIN READ ONLY; SELECT (" + " OR ".join(operation_checks) + ")::text; COMMIT;")
    if permission != "false":
        raise RuntimeError("Reader has a write privilege on an isolated catalogue table.")
    return "SELECT-only catalogue role"


def evidence():
    cmd = (
        "from apps.providers.catalogue_sync_service import verify_current_catalogue_visibility; "
        "print(verify_current_catalogue_visibility(require_v2_projection=True))"
    )
    revision = docker("exec", BACKEND, "python", "manage.py", "shell", "-c", cmd).splitlines()[-1]
    if len(revision) != 64 or set(revision) - set("0123456789abcdef"):
        raise RuntimeError("The matched catalogue revision and projection marker were not verified.")
    return {"postgres": db_fingerprint(), "fuseki": graph_fingerprint(), "reader": verify_reader_grants(),
            "authoritative_revision": revision}


def run(state):
    if not (FRONTEND / "node_modules/jose").is_dir():
        raise RuntimeError("The existing locked frontend dependencies are required for the proof container.")
    for image in (APP_IMAGE, NODE, POSTGRES, JENA):
        if not docker("image", "inspect", "--format", "{{.Id}}", image, allow_failure=True):
            raise RuntimeError(f"Required cached image unavailable: {image}. No pulls were attempted.")
    if any(labels("container", name) is not None for name in CONTAINERS):
        raise RuntimeError("A task proof container already exists. Verify before retrying.")
    preserve = lambda: docker("inspect", "--format", "{{.Id}} {{.State.Running}}", *BASELINE)
    retained = preserve()
    checkout, fixtures = prepare_source(state)

    setup, reader, op, bearer, django = [secrets.token_urlsafe(34) for _ in range(5)]
    (state / "bearer").write_text(bearer, encoding="utf-8")
    pg = env_file(state, "postgres.env", {"POSTGRES_USER": "mdc20g2_setup", "POSTGRES_PASSWORD": setup, "POSTGRES_DB": DATASET})
    fuseki_acl = state / "shiro.ini"
    fuseki_acl.write_text(f"""[main]
ssl.enabled = false
plainMatcher = org.apache.shiro.authc.credential.SimpleCredentialsMatcher
iniRealm.credentialsMatcher = $plainMatcher
[users]
syntheticsetup = {op}, admin
[roles]
[urls]
/{DATASET}/sparql = anon
/** = authcBasic, roles[admin]
""", encoding="utf-8")
    datasource = f"postgresql://mdc20g2_setup:{setup}@{DB}:5432/{DATASET}"
    query = f"http://{GATEWAY}:3032/{DATASET}"
    graph_store = f"http://{FUSEKI}:3030/{DATASET}"
    base = {
        "DJANGO_SETTINGS_MODULE": "config.settings_local", "DJANGO_DEBUG": "False",
        "DJANGO_ALLOWED_HOSTS": BACKEND, "DJANGO_SECRET_KEY": django,
        "MDC_API_V2_ENABLED": "True", "MDC_API_V2_RESTRICT_GEAR_QUALITY": "True",
        "MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED": "True", "MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED": "True",
        "MDC_PROVIDER_CONCURRENCY_REQUIRED": "True", "MDC_PROVIDER_VALIDATION_ENABLED": "True",
        "MDC_PROVIDER_PUBLICATION_ENABLED": "False", "MDC_DEMO_API_ENABLED": "False",
        "MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED": "False", "MDC_CATALOG_SYNC_ENABLED": "True",
        "MDC_CATALOG_AUTO_SYNC_ENABLED": "True", "CORS_ALLOWED_ORIGINS": "", "CSRF_TRUSTED_ORIGINS": ""
    }
    setup_env = env_file(state, "setup.env", {
        **base, "DATABASE_URL": datasource, "MDC_API_V2_ENABLED": "False",
        "MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED": "True",
        "SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT": graph_store + "/sparql",
        "SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT": graph_store + "/data?default",
        "SERVICE_DISCOVERY_FUSEKI_USERNAME": "syntheticsetup", "SERVICE_DISCOVERY_FUSEKI_PASSWORD": op
    })
    runtime_env = env_file(state, "reader.env", {
        **base, "DATABASE_URL": f"postgresql://mdc20g2_reader:{reader}@{DB}:5432/{DATASET}",
        "SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT": query + "/sparql",
        "SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT": query + "/data?default",
        "MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN": bearer
    })

    def backend_args(config):
        return ["--env-file", str(config), "--env", "PYTHONPATH=/g1/dependencies:/catalogue/backend",
                "--mount", mounting(checkout / "mdc-catalog", "/catalogue"),
                "--mount", mounting(fixtures, "/synthetic-fixtures"), "--workdir", "/catalogue/backend"]

    def launch(stack, name, networks, *args):
        fresh(stack, "container", name, "--network", networks[0], *args)
        task_networks(name, networks[:1])
        docker("start", name)
        for network in networks[1:]:
            docker("network", "connect", network, name)
        task_networks(name, networks)

    wsgi = """from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer, make_server
from config.wsgi import application
class ThreadedServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True
make_server('0.0.0.0', 8000, application, server_class=ThreadedServer).serve_forever()
"""
    init = """set -eu
MDC_CATALOG_SYNC_ENABLED=False MDC_CATALOG_AUTO_SYNC_ENABLED=False python manage.py migrate --noinput
MDC_CATALOG_SYNC_ENABLED=False MDC_CATALOG_AUTO_SYNC_ENABLED=False SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT='' SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT='' python manage.py import_service_discovery_providers --directory /synthetic-fixtures
MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED=False python manage.py sync_service_discovery_catalogue --rebuild
"""
    proof = None
    with ExitStack() as stack:
        for network in (DATA, ORIGIN):
            fresh(stack, "network", network, "--internal")
        for volume in VOLUMES:
            fresh(stack, "volume", volume)
        docker("run", "--rm", "--pull", "never", "--network", "none", "--label", f"mdc.scope={SCOPE}",
               "--user", "0:0", "--entrypoint", "chown",
               "--mount", f"type=volume,source={VOLUMES[1]},target=/task-volume", JENA, "100:101", "/task-volume")
        launch(stack, DB, [DATA], "--env-file", str(pg), "--mount",
               f"type=volume,source={VOLUMES[0]},target=/var/lib/postgresql/data", POSTGRES)
        launch(stack, FUSEKI, [ORIGIN], "--mount", mounting(fuseki_acl, "/fuseki/shiro.ini"),
               "--mount", f"type=volume,source={VOLUMES[1]},target=/fuseki/databases",
               "--entrypoint", "/jena-fuseki/fuseki-server", JENA, "--tdb2", "--loc=/fuseki/databases", "--update", f"/{DATASET}")
        launch(stack, GATEWAY, [DATA, ORIGIN], "--mount", mounting(ASSETS / "query_gateway.mjs", "/gateway.mjs"),
               NODE, "node", "/gateway.mjs")
        wait_for(lambda: docker("exec", DB, "pg_isready", "-h", "127.0.0.1", "-U", "mdc20g2_setup", "-d", DATASET,
                               allow_failure=True), "PostgreSQL")
        wait_for(lambda: docker("exec", GATEWAY, "node", "-e",
                               f"fetch('http://127.0.0.1:3032/{DATASET}/sparql',{{method:'POST',body:new URLSearchParams({{query:'ASK {{?s ?p ?o}}'}})}}).then(r=>{{if(!r.ok)process.exit(1);console.log('ready')}})",
                               allow_failure=True) == "ready", "Fuseki query gateway")
        if database("SELECT current_database() || ':' || current_user || ':' || (SELECT count(*) FROM pg_tables WHERE schemaname='public');") != f"{DATASET}:mdc20g2_setup:0":
            raise RuntimeError("The exact empty setup target was not verified.")
        launch(stack, "mdc20g2-bootstrap", [DATA, ORIGIN], *backend_args(setup_env),
               "--entrypoint", "sh", APP_IMAGE, "-c", "sleep infinity")
        bootstrap = subprocess.run(
            ["docker", "exec", "mdc20g2-bootstrap", "sh", "-c", init],
            capture_output=True, text=True, timeout=180,
        )
        if bootstrap.returncode:
            diagnostics = bootstrap.stdout + "\n" + bootstrap.stderr
            for value in (setup, reader, op, bearer, django):
                diagnostics = diagnostics.replace(value, "[redacted]")
            raise RuntimeError("Isolated setup failed.\n" + "\n".join(diagnostics.splitlines()[-35:]))
        remove_task_resource("container", "mdc20g2-bootstrap")
        setup_env.unlink()
        database(f"""CREATE ROLE mdc20g2_reader LOGIN PASSWORD '{reader}' NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION;
REVOKE TEMP ON DATABASE {DATASET} FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO mdc20g2_reader;
GRANT SELECT ON {','.join('public.' + table for table in TABLES)} TO mdc20g2_reader;
ALTER ROLE mdc20g2_reader SET default_transaction_read_only TO on;
ALTER ROLE mdc20g2_setup PASSWORD NULL;""")
        if database("BEGIN READ ONLY; SELECT count(*) || ':' || (SELECT count(*) FROM providers_offering) FROM providers_provider; COMMIT;") != "2:2":
            raise RuntimeError("Unexpected isolated fixture counts.")
        launch(stack, BACKEND, [DATA], *backend_args(runtime_env), "--entrypoint", "python", APP_IMAGE, "-c", wsgi)
        task_networks(BACKEND, [DATA])
        task_networks(FUSEKI, [ORIGIN])
        if docker("exec", GATEWAY, "node", "-e",
                  f"fetch('http://127.0.0.1:3032/{DATASET}/data?default').then(r=>console.log(r.status))") != "404":
            raise RuntimeError("The runtime graph route is not query-only.")

        wait_for(lambda: docker("exec", GATEWAY, "node", "-e",
                               f"fetch('http://{BACKEND}:8000/api/health').then(r=>{{if(!r.ok)process.exit(1);console.log('ready')}})",
                               allow_failure=True) == "ready", "read-only backend")
        before = evidence()
        if before["fuseki"]["count"] <= 0:
            raise RuntimeError("The isolated default graph is empty.")
        launch(stack, "mdc20g2-proof", [DATA],
               "--mount", mounting(FRONTEND / "src", "/workspace/mdc-catalog/demo-frontend/src"),
               "--mount", mounting(FRONTEND / "node_modules", "/workspace/mdc-catalog/demo-frontend/node_modules"),
               "--mount", mounting(FRONTEND / "package.json", "/workspace/mdc-catalog/demo-frontend/package.json"),
               "--mount", mounting(ASSETS / "verify_trusted_api.mjs",
                                   "/workspace/mdc-catalog/docs/reports_phase4/assets/20g2-local/verify_trusted_api.mjs"),
               "--mount", mounting(state / "bearer", "/run/mdc20g2-bearer"),
               "--mount", mounting(state / "validation.json", "/run/mdc20g2-validation.json"),
               "--env", "MDC20G2_BOUNDARY=task20g2-local", NODE, "node",
               "/workspace/mdc-catalog/docs/reports_phase4/assets/20g2-local/verify_trusted_api.mjs")
        proof_exit = docker("wait", "mdc20g2-proof", timeout=150)
        after = evidence()
        if before != after:
            raise RuntimeError("Isolated PostgreSQL or Fuseki fingerprints changed during the proof.")
        if proof_exit != "0":
            # The fixture program emits no request payloads, actor tokens or secrets.
            logs = subprocess.run(["docker", "logs", "--tail", "18", "mdc20g2-proof"],
                                  capture_output=True, text=True, timeout=30, check=True)
            diagnostics = (logs.stdout + "\n" + logs.stderr).replace(bearer, "[redacted]").strip()
            raise RuntimeError("Isolated HTTP matrix failed. " + diagnostics)
        proof = json.loads(docker("logs", "mdc20g2-proof").splitlines()[-1])
        proof["before"] = before
        proof["after"] = after
    proof["retained_task20f_unchanged"] = preserve() == retained
    if not proof["retained_task20f_unchanged"]:
        raise RuntimeError("Task 20F resource identities or running state changed.")
    return proof


if __name__ == "__main__":
    with TemporaryDirectory(prefix="mdc20g2-isolated-") as directory:
        print(json.dumps(run(Path(directory)), indent=2))
