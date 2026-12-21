# Nightcap EQEmu MCP

The [server](nightcap-eqemu/server.py) offers eight read-only tools over stdio. [Routing instructions](nightcap-eqemu/skills/eqemu-lookup/SKILL.md) describe what each can establish. Connections use local configuration. No profiles, credentials, snapshots or external service addresses are included.

## Verify without connecting to a realm

From the engineering branch use a separate Python 3.11+ virtual environment. Activate it and run

~~~sh
cd plugins/nightcap-eqemu
python -m pip install -r requirements.txt
python -B -m unittest discover -s tests -q
python -B tests/smoke_mcp.py
~~~

The smoke test creates temporary local fixtures, disables all database profiles, checks discovery, exercises known and unknown cache keys, and verifies missing data stays unavailable. The production label only changes guidance. Nothing reloads.

## Configure a local host

Use `python -B configure.py` in the plugin folder to create an ignored local .mcp.json pointing to the active interpreter and server. It refuses to overwrite an existing file. Alternatively register the server directly with a compatible host.

~~~sh
codex mcp add nightcap-eqemu -- /absolute/path/to/venv/python /absolute/path/to/plugins/nightcap-eqemu/server.py
~~~

The plugin uses the repository root by default. For meaningful source and binding searches supply NIGHTCAP_WORKSPACE pointing to an authorized game checkout. The working directory must permit the local lookup cache. Missing source trees can give empty results. The QA tool reads a separately reviewed local summary and checks file fingerprints before returning status.

Optional database content tools require an operator-managed NIGHTCAP_DB_CONFIG outside Git. Each explicitly selected profile requires host, port, user, database and password_env. Use a separate authorized read-only identity and approved connection policy. Do not publish profile files or user data. Local and production are distinct targets. Do not infer one from the other.

The [policy](nightcap-eqemu/reload_policy.json) documents reload guidance. The [lookup implementation](nightcap-eqemu/core.py) and [QA status reader](nightcap-eqemu/qa_snapshot.py) separate content, source and saved evidence.
