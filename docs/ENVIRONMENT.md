# Environment (database variables)

Names only. Source: `config/env.registry.yaml`; values: `BellLabs/.secrets/biotech-db.env` (owner-held, never committed). No aliases; `MC_BIOTECH_MIGRATION_DATABASE_URL`, `DATABASE_DIRECT` and `BIOTECH_AGENT_SERVER_DATABASE_URL` are no longer used.

Loading: the `biotech-db` command (entry point `main()` with no `argv`) reads `<repository root>/.env` first, standard library only. Only keys starting with `BIOTECH_DB_` are taken, an existing process variable always wins, a missing file is fine, and values are never printed. Calls with an explicit `argv` (tests, embedding) do not read `.env`. Copy `.env.example`.

| Name | Read by | Unset means |
| --- | --- | --- |
| `BIOTECH_DB_ADMIN_DSN` | `mission-db`, via `database_url_env` in `platform/agentic-mission-control/deployments/biotech/target.toml` (must name exactly this variable) | `inspect`/`plan`/`apply`/`verify` cannot reach the database and exit non-zero (the target also still holds operator placeholders) |
| `BIOTECH_DB_PROJECT_REF` | nothing in this package (declared in the shared `.env`) | no effect |
| `BIOTECH_DB_DEPLOYMENT_DIR` | `cli.py` `default_deployment_dir` | falls back to the source-checkout path, then `cwd` |
| `BIOTECH_DB_AGENT_SERVER_DSN` | nothing; named by `installation/runtime-persistence.toml` (blocked, non-authoritative) | no effect |

The owner's `BellLabs/.secrets/biotech-db.env` also holds `BIOTECH_DB_RUNTIME_DSN`, `_URL`, `_PUBLISHABLE_KEY`, `_SECRET_KEY`, `_JWKS_URL` and `_LEGACY_JWT_SECRET` for other consumers (Biotech Knowledge Services reads the URL, key and JWKS values under `BKS_BIOTECH_DB_*` names); this package does not read them. Do not copy them into this repository's `.env` unless a reader is added here.
