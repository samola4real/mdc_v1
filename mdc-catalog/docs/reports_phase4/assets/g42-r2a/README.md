# Fuseki writer ACL rehearsal

`shiro-writer-scope.ini.example` gives the exact production rule order and permission names for a later approval. Merge the proposal with the active ACL only after the owner confirms the existing recovery and query consumers. The file contains neither secrets nor a complete replacement for the existing runtime configuration.

The rehearsal starts a dedicated Fuseki 5.1.0 instance with two synthetic datasets and two task-specific Docker networks. It reuses the tracked R3 route filter with only the dataset and upstream host replaced. The only published port is the filter on randomly allocated loopback. A container on the connector-side network tests that the raw origin is unreachable by name and private address. This rehearsal does not connect to Cloudflare, Vercel, Neon or shared Docker networks.

Run `python rehearse_writer_acl.py` from this directory, or launch it by path with a Python interpreter that can run Docker CLI commands. It requires the already cached Fuseki and Node images shown in the script and uses the Python standard library. The command creates disposable credentials and tears down its labelled containers, networks and files on exit. Keep Docker available locally. Do not mount operational settings, reuse operational credentials or publish the raw Fuseki port.

The rehearsed authorizer is at the origin. The exact default-graph query string is enforced at the gateway because Shiro URL matching does not check the query string. The network boundary prevents the externally reachable connector from reaching the origin directly.
