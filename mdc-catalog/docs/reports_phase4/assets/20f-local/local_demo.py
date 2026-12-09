"""Provision and run the authorized, local-only Task 20F demonstration."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import secrets
import subprocess
import time
import zipfile

ROOT = Path(__file__).resolve().parents[5]
CATALOG = ROOT / "mdc-catalog"
FRONT = CATALOG / "demo-frontend"
STATE = Path(os.environ["LOCALAPPDATA"]) / "MaaSAI" / "mdc20f-local"
SCOPE = "mdc.scope=task20f-local"
API = "72d0a83610fefb9429eac2f508b048b4f6b932c2"
SEED = "15210377210ecaea24bb25f8ec0a93ca08cf5161"
BACK_IMAGE = "mdc-g1-packaging-verification:32014-d288f703"
NODE = "node:22-alpine"
PG = "postgres:16-alpine"
FUSEKI = "stain/jena-fuseki:latest"
DATASET = "mdc20f_demo"
SYNTHETIC_PROVIDERS = {"example_spur_gear": "demo20f_protected_spur", "example_bracket": "demo20f_control_bracket"}
GRANTS = {
    "provider": ("INSERT, DELETE", "provider_name,country,status,custom_provider_fields,updated_at"),
    "offering": ("INSERT, DELETE", "offering_name,is_active,supported_part_types,family_capabilities,part_type_capabilities,generic_capabilities,custom_offering_fields,custom_capability_fields,updated_at"),
    "providercertification": ("INSERT, DELETE", "sequence_index,source_type,confidence,source_note,source_note_present"),
    "providerpublication": ("INSERT", "status,completed_at,provider_id,submitted_payload,normalized_payload,validation_errors,submitted_by_external_id"),
    "cataloguesyncevent": ("INSERT", "status,attempt_count,last_error,processed_at"),
    "cataloguesynclease": ("INSERT", "owner_token,expires_at,updated_at"),
}

def docker(*args, input=None, check=True):
    result = subprocess.run(["docker", *args], input=input, text=True, capture_output=True, timeout=180)
    if result.returncode and check:
        # Keep database connection strings, URLs with credentials and application bodies out of the console.
        raise RuntimeError(f"Docker {args[0]} failed for the task resource (exit {result.returncode}).")
    return result.stdout.strip()

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=30)

def target_exists(kind, name):
    return bool(docker(kind, "inspect", "--format", "{{.Name}}", name, check=False))

def check_label(kind, name):
    template = "{{json .Config.Labels}}" if kind == "container" else "{{json .Labels}}"
    labels = json.loads(docker(kind, "inspect", "--format", template, name))
    if (labels or {}).get("mdc.scope") != "task20f-local":
        raise RuntimeError(f"Unexpected resource ownership for {name}.")

def add_network(name, internal=True):
    if not target_exists("network", name):
        docker("network", "create", "--label", SCOPE, *(["--internal"] if internal else []), name)
    check_label("network", name)
    if docker("network", "inspect", "--format", "{{.Internal}}", name) != str(internal).lower():
        raise RuntimeError(f"Network isolation differs for {name}.")

def add_volume(name):
    if not target_exists("volume", name):
        docker("volume", "create", "--label", SCOPE, name)
    check_label("volume", name)

def bind(path, target, private=True):
    return f"type=bind,source={path.resolve()},target={target}" + (",readonly" if private else "")

def write_env(name, values):
    (STATE / name).write_bytes("".join(f"{key}={value}\n" for key, value in values.items()).encode())

def remove_container(name):
    if target_exists("container", name):
        check_label("container", name)
        if docker("inspect", "--format", "{{.State.Running}}", name) == "true":
            docker("stop", "--time", "20", name)
        docker("rm", name)

def run_service(name, *args):
    if target_exists("container", name):
        raise RuntimeError(f"Resource already exists: {name}. Run the scoped stop first.")
    docker("run", "-d", "--pull", "never", "--label", SCOPE, "--name", name, *args)
    check_label("container", name)

def wait_for(check, label):
    for _ in range(45):
        if check():
            return
        time.sleep(1)
    raise RuntimeError(f"{label} did not become ready.")

def net_peers(name):
    return json.loads(docker("inspect", "--format", "{{json .NetworkSettings.Networks}}", name))

def verify_private():
    expected = {
        "mdc20f-db": {"mdc20f-data"}, "mdc20f-fuseki": {"mdc20f-origin"},
        "mdc20f-graph-gateway": {"mdc20f-data", "mdc20f-origin"},
    }
    for name in ("mdc20f-backend", "mdc20f-ui", "mdc20f-ingress"):
        if target_exists("container", name):
            expected[name] = {
                "mdc20f-backend": {"mdc20f-app", "mdc20f-data"},
                "mdc20f-ui": {"mdc20f-app"}, "mdc20f-ingress": {"mdc20f-browser", "mdc20f-app"}
            }[name]
    for name, networks in expected.items():
        check_label("container", name)
        if set(net_peers(name)) != networks:
            raise RuntimeError(f"Unexpected network set: {name}")
        ports = docker("port", name)
        if ports != ("3000/tcp -> 127.0.0.1:3000" if name == "mdc20f-ingress" else ""):
            raise RuntimeError(f"Unexpected published port: {name}")
    for net in ("mdc20f-data", "mdc20f-origin", "mdc20f-app"):
        check_label("network", net)
        if docker("network", "inspect", "--format", "{{.Internal}}", net) != "true":
            raise RuntimeError(f"The network {net} must be internal.")

def prepare_files():
    STATE.mkdir(parents=True, exist_ok=False)
    archive = git("archive", "--format=zip", API, "mdc-catalog/backend")
    with zipfile.ZipFile(io.BytesIO(archive)) as source:
        source.extractall(STATE / "source")
    if (STATE / "source/mdc-catalog/.env").exists():
        raise RuntimeError("Unexpected environment file in exact backend export.")
    fixtures = STATE / "fixtures"
    fixtures.mkdir()
    for old, new in SYNTHETIC_PROVIDERS.items():
        raw = git("show", f"{SEED}:mdc-catalog/docs/reports_phase4/G1_staging_inputs/providers/{old}.yaml")
        body = json.loads(raw.decode("utf-8"))
        body["provider"]["provider_id"] = new
        for offering in body["offerings"]:
            offering["provider_id"] = new
            offering["offering_id"] = new + "_manufacturing"
        (fixtures / (new + ".yaml")).write_bytes(json.dumps(body, indent=2).encode())
    owner, runtime, graph, recovery, operator, bearer = [secrets.token_urlsafe(34) for _ in range(6)]
    write_env("postgres.env", {"POSTGRES_USER": "mdc20f_setup", "POSTGRES_PASSWORD": owner, "POSTGRES_DB": DATASET})
    setup_dsn = f"postgresql://mdc20f_setup:{owner}@mdc20f-db:5432/{DATASET}"
    runtime_dsn = f"postgresql://mdc20f_runtime:{runtime}@mdc20f-db:5432/{DATASET}"
    base = {
        "DJANGO_SETTINGS_MODULE": "config.settings_local", "DJANGO_DEBUG": "False",
        "DJANGO_ALLOWED_HOSTS": "mdc20f-backend", "DJANGO_SECRET_KEY": secrets.token_hex(32),
        "CORS_ALLOWED_ORIGINS": "", "CSRF_TRUSTED_ORIGINS": "", "FUSEKI_QUERY_ENDPOINT": "", "FUSEKI_UPDATE_ENDPOINT": "",
        "MDC_API_V2_RESTRICT_GEAR_QUALITY": "True", "MDC_DEMO_API_ENABLED": "False",
        "MDC_PROVIDER_LIFECYCLE_AUTH_REQUIRED": "True", "MDC_PROVIDER_LIFECYCLE_ACTOR_REQUIRED": "True",
        "MDC_PROVIDER_CONCURRENCY_REQUIRED": "True", "MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED": "False",
        "MDC_RESTRICTED_LIFECYCLE_ADMIN_ACTORS": "demo20f_actor_admin",
        "MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN": bearer,
        "MDC_PROVIDER_VALIDATION_ENABLED": "True", "MDC_API_V2_ENABLED": "True",
        "SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT": f"http://mdc20f-graph-gateway:3032/{DATASET}/sparql",
        "SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT": f"http://mdc20f-graph-gateway:3032/{DATASET}/data?default",
        "MDC_CATALOG_SYNC_ENABLED": "True", "MDC_CATALOG_AUTO_SYNC_ENABLED": "True"
    }
    write_env("bootstrap.env", {**base, "DATABASE_URL": setup_dsn,
        "MDC_API_V2_ENABLED": "False", "MDC_PROVIDER_PUBLICATION_ENABLED": "False", "MDC_OFFLINE_BOOTSTRAP_IMPORT_ENABLED": "True",
        "MDC_CATALOG_SYNC_ENABLED": "False", "MDC_CATALOG_AUTO_SYNC_ENABLED": "False",
        "SERVICE_DISCOVERY_FUSEKI_QUERY_ENDPOINT": "", "SERVICE_DISCOVERY_FUSEKI_GRAPH_STORE_ENDPOINT": ""})
    write_env("rebuild.env", {**base, "DATABASE_URL": setup_dsn, "MDC_API_V2_ENABLED": "False", "MDC_PROVIDER_PUBLICATION_ENABLED": "False",
        "SERVICE_DISCOVERY_FUSEKI_USERNAME": "mdc20f_recovery", "SERVICE_DISCOVERY_FUSEKI_PASSWORD": recovery})
    write_env("backend.env", {**base, "DATABASE_URL": runtime_dsn, "MDC_PROVIDER_PUBLICATION_ENABLED": "True",
        "SERVICE_DISCOVERY_FUSEKI_USERNAME": "mdc20f_graph_writer", "SERVICE_DISCOVERY_FUSEKI_PASSWORD": graph})
    write_env("recovery.env", {**base, "DATABASE_URL": runtime_dsn, "MDC_PROVIDER_PUBLICATION_ENABLED": "False",
        "SERVICE_DISCOVERY_FUSEKI_USERNAME": "mdc20f_recovery", "SERVICE_DISCOVERY_FUSEKI_PASSWORD": recovery})
    (STATE / "shiro.ini").write_bytes(f"""[main]
ssl.enabled = false
plainMatcher = org.apache.shiro.authc.credential.SimpleCredentialsMatcher
iniRealm.credentialsMatcher = $plainMatcher
[users]
mdc20f_graph_writer = {graph}, writer
mdc20f_recovery = {recovery}, recovery
operator = {operator}, admin
[roles]
writer = mdc20f-graph:update
recovery = mdc20f-graph:read, mdc20f-graph:update
[urls]
/{DATASET}/sparql = anon
/{DATASET}/data = authcBasic, rest[mdc20f-graph]
/** = authcBasic, roles[admin]
""".encode())
    gateway_source = (CATALOG / "docs/reports_phase4/assets/16f-r3-permanent-cloudflare-docker/docker/validation-routes.cjs").read_text(encoding="utf-8")
    gateway_source = gateway_source.replace("mdc_validation", DATASET).replace("'mdc-fuseki-validation'", "'mdc20f-fuseki'")
    gateway_source = gateway_source.replace("const { createServer", "const { existsSync } = require('node:fs');\nconst { createServer")
    gateway_source = gateway_source.replace("    const headers = {};", """    if (graph && incoming.method === 'PUT' && existsSync('/controls/deny-put')) {
        reject(incoming, outgoing, 403);
        return;
    }
    const headers = {};""")
    (STATE / "gateway.cjs").write_bytes(gateway_source.encode())
    (STATE / "controls").mkdir()
    (STATE / "ingress.cjs").write_bytes((Path(__file__).parent / "ingress.cjs").read_bytes())
    # Temporary setup SQL is stored under the operator's private state root only.
    statements = [f"CREATE ROLE mdc20f_runtime LOGIN PASSWORD '{runtime}' NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION;",
        f"REVOKE TEMP ON DATABASE {DATASET} FROM PUBLIC;", f"GRANT CONNECT ON DATABASE {DATASET} TO mdc20f_runtime;",
        "GRANT USAGE ON SCHEMA public TO mdc20f_runtime;"]
    statements.extend(f"GRANT SELECT, {other}, UPDATE ({columns}) ON public.providers_{table} TO mdc20f_runtime;"
                      for table, (other, columns) in GRANTS.items())
    (STATE / "grants.sql").write_bytes("\n".join(statements).encode())

def data_services():
    for net in ("mdc20f-app", "mdc20f-data", "mdc20f-origin"):
        add_network(net)
    add_volume("mdc20f_postgres_data")
    add_volume("mdc20f_fuseki_data")
    docker("run", "--rm", "--pull", "never", "--network", "none", "--label", SCOPE, "--user", "0:0",
           "--mount", "type=volume,source=mdc20f_fuseki_data,target=/task-volume",
           "--entrypoint", "chown", FUSEKI, "100:101", "/task-volume")
    run_service("mdc20f-db", "--network", "mdc20f-data", "--env-file", str(STATE / "postgres.env"),
                "--mount", "type=volume,source=mdc20f_postgres_data,target=/var/lib/postgresql/data", PG)
    run_service("mdc20f-fuseki", "--network", "mdc20f-origin", "--mount", bind(STATE / "shiro.ini", "/fuseki/shiro.ini"),
                "--mount", "type=volume,source=mdc20f_fuseki_data,target=/fuseki/databases",
                "--entrypoint", "/jena-fuseki/fuseki-server", FUSEKI, "--tdb2", "--loc=/fuseki/databases", "--update", f"/{DATASET}")
    run_service("mdc20f-graph-gateway", "--network", "mdc20f-data", "--mount", bind(STATE / "gateway.cjs", "/gateway.cjs"),
                "--mount", bind(STATE / "controls", "/controls"), NODE, "node", "/gateway.cjs")
    docker("network", "connect", "mdc20f-origin", "mdc20f-graph-gateway")
    verify_private()
    wait_for(lambda: "accepting connections" in docker("exec", "mdc20f-db", "pg_isready", "-h", "127.0.0.1",
             "-U", "mdc20f_setup", "-d", DATASET, check=False), "Task PostgreSQL")
    wait_for(lambda: docker("exec", "mdc20f-graph-gateway", "node", "-e",
             f"fetch('http://127.0.0.1:3032/{DATASET}/sparql',{{method:'POST',body:new URLSearchParams({{query:'ASK {{?s ?p ?o}}'}})}}).then(r=>console.log(r.status))",
             check=False) == "200", "Task Fuseki")

def backend_args(config):
    return ["--env-file", str(STATE / config), "--env", "PYTHONPATH=/g1/dependencies:/catalogue/backend", "--mount", bind(STATE / "source/mdc-catalog", "/catalogue"),
            "--mount", bind(STATE / "fixtures", "/demo-fixtures"), "--workdir", "/catalogue/backend",
            "--entrypoint", "python", BACK_IMAGE]

def manage(config, *args):
    return docker("run", "--rm", "--pull", "never", "--label", SCOPE, "--network", "mdc20f-data",
                  *backend_args(config), "manage.py", *args)

def bootstrap():
    verify_private()
    current = docker("exec", "mdc20f-db", "psql", "-U", "mdc20f_setup", "-d", DATASET, "-Atc",
                     "select current_database() || ':' || current_user || ':' || (select count(*) from pg_tables where schemaname='public')")
    if current != f"{DATASET}:mdc20f_setup:0":
        raise RuntimeError("The exact empty PostgreSQL target could not be established.")
    manage("bootstrap.env", "migrate", "--noinput")
    manage("bootstrap.env", "import_service_discovery_providers", "--directory", "/demo-fixtures")
    docker("exec", "-i", "mdc20f-db", "psql", "-v", "ON_ERROR_STOP=1", "-U", "mdc20f_setup", "-d", DATASET,
           input=(STATE / "grants.sql").read_text())
    manage("rebuild.env", "sync_service_discovery_catalogue", "--rebuild")
    counts = docker("exec", "mdc20f-db", "psql", "-U", "mdc20f_setup", "-d", DATASET, "-Atc",
                    "select count(*) || ':' || (select count(*) from providers_offering) || ':' || "
                    "(select count(*) from providers_providerpublication) from providers_provider")
    if counts != "2:2:0":
        raise RuntimeError("Unexpected synthetic catalogue counts.")
    docker("exec", "mdc20f-db", "psql", "-U", "mdc20f_setup", "-d", DATASET, "-c", "ALTER ROLE mdc20f_setup PASSWORD NULL")
    for filename in ("grants.sql", "bootstrap.env", "rebuild.env"):
        (STATE / filename).unlink()
    verify_private()
    print("Verified isolated Task 20F seed: 2 providers, 2 offerings, 0 audit rows; authoritative rebuild completed.")

def prepare():
    prepare_files()
    data_services()
    bootstrap()

def start_backend():
    verify_private()
    revision = manage("recovery.env", "shell", "-c",
        "from apps.providers.catalogue_sync_service import verify_current_catalogue_visibility; "
        "print(verify_current_catalogue_visibility(require_v2_projection=True))").splitlines()[-1]
    if len(revision) != 64 or any(character not in "0123456789abcdef" for character in revision):
        raise RuntimeError("The authoritative catalogue revision was not verified.")
    print("Verified authoritative revision before starting the private writer: " + revision)
    # Django runserver itself reads django_migrations, which the tested writer cannot read.
    # Run the accepted WSGI entry point with a private threaded standard-library listener.
    listener = """from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer, make_server
from config.wsgi import application
class ThreadedServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True
make_server('0.0.0.0', 8000, application, server_class=ThreadedServer).serve_forever()
"""
    run_service("mdc20f-backend", "--network", "mdc20f-data", *backend_args("backend.env"), "-c", listener)
    docker("network", "connect", "mdc20f-app", "mdc20f-backend")
    verify_private()

def activate_ui():
    if not (FRONT / ".next/standalone/server.js").is_file():
        raise RuntimeError("Build the isolated frontend before starting the UI.")
    add_network("mdc20f-browser", internal=False)
    run_service("mdc20f-ingress", "--network", "mdc20f-browser", "--publish", "127.0.0.1:3000:3000",
                "--mount", bind(STATE / "ingress.cjs", "/ingress.cjs"), NODE, "node", "/ingress.cjs")
    docker("network", "connect", "mdc20f-app", "mdc20f-ingress")
    address = net_peers("mdc20f-ingress")["mdc20f-app"]["IPAddress"]
    token = next(line.split("=", 1)[1] for line in (STATE / "backend.env").read_text().splitlines()
                 if line.startswith("MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN="))
    codes = {role: [secrets.token_urlsafe(33) for _ in range(6)] for role in ("consumer", "provider", "admin")}
    (STATE / "enrollment-codes.json").write_bytes(json.dumps(codes, indent=2).encode())
    write_env("frontend.env", {
        "PORT": "3000", "HOSTNAME": "0.0.0.0", "NODE_ENV": "production",
        "NEXT_TELEMETRY_DISABLED": "1", "MDC_LOCAL_DEMO_ENABLED": "True",
        "MDC_LOCAL_DEMO_ORIGIN": "http://localhost:3000", "MDC_LOCAL_DEMO_BACKEND_URL": "http://mdc20f-backend:8000",
        "MDC_LOCAL_DEMO_INGRESS_IPV4": address, "MDC_LOCAL_DEMO_SESSION_KEY": secrets.token_hex(32),
        "MDC_PROVIDER_LIFECYCLE_SERVICE_TOKEN": token, "MDC_LOCAL_DEMO_CODES": json.dumps(codes, separators=(",", ":"))
    })
    run_service("mdc20f-ui", "--network", "mdc20f-app", "--env-file", str(STATE / "frontend.env"),
                "--mount", bind(FRONT / ".next/standalone", "/app"), "--workdir", "/app", NODE, "node", "server.js")
    verify_private()
    print("Task 20F localhost ingress owns port 3000. Use the private enrollment-codes file.")

def stop():
    for name in ("mdc20f-ingress", "mdc20f-ui", "mdc20f-backend", "mdc20f-graph-gateway", "mdc20f-fuseki", "mdc20f-db"):
        remove_container(name)
    for name in ("enrollment-codes.json", "frontend.env"):
        (STATE / name).unlink(missing_ok=True)
    (STATE / "controls/deny-put").unlink(missing_ok=True)
    print("Task containers stopped. Synthetic volumes and reusable settings retained.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["prepare", "data", "bootstrap", "backend", "ui", "stop", "verify", "recover"])
    parser.add_argument("--publication-id")
    opts = parser.parse_args()
    if opts.action == "recover":
        import uuid
        publication = str(uuid.UUID(opts.publication_id))
        verify_private()
        print(manage("recovery.env", "sync_service_discovery_catalogue", "--publication-id", publication))
    else:
        {"prepare": prepare, "data": data_services, "bootstrap": bootstrap, "backend": start_backend,
         "ui": activate_ui, "stop": stop, "verify": verify_private}[opts.action]()

if __name__ == "__main__":
    main()
