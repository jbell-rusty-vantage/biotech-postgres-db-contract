# Biotech Postgres environment

No credentials or configuration are needed for offline status, local help or refusal with current MC. [Registry](../config/env.registry.yaml) and [example](../.env.example) contain names only. Never commit credentials.

## What status checks

[The wrapper](../src/biotech_postgres_db_contract/cli.py) checks the fixed [MC target](../../../platform/agentic-mission-control/deployments/biotech/target.toml) relative to this source tree. A standalone clone can report `missing`. An invalid or inaccessible file yields `unreadable_or_invalid`. The TOML must contain a target table with both app and application_id equal to biotech and database_url_env equal to BIOTECH_DB_ADMIN_DSN. Failures report `missing_target_table`, `wrong_application` or `wrong_database_url_env`.

`fields_match` covers only these fields. No project identity, approval, credentials, lock contents or database state are verified. Status ignores deployment overrides. MC's own admin variable is separate.

## Legacy environment handling

Only console delegation to an entry point accepting both legacy keywords loads a repository-root `.env` in a source checkout. Explicit argv skips it. The loader accepts the entire `BIOTECH_DB_` prefix, honors process variables first, handles export and surrounding quotes, and performs no interpolation. There are no legacy aliases.

| Name | Role |
|---|---|
| `BIOTECH_DB_ADMIN_DSN` | Required name in MC's target. Status checks the spelling only. No connection here with current MC. |
| `BIOTECH_DB_PROJECT_REF` | Declared for shared configuration. No wrapper logic consumes it. |
| `BIOTECH_DB_DEPLOYMENT_DIR` | Legacy default discovery considers an existing override first, then the source-relative and working-directory-relative MC deployment directories. A missing directory can fall through. Never infer a selected target from this variable. |
| `BIOTECH_DB_AGENT_SERVER_DSN` | Named only in the [blocked vendor note](../installation/runtime-persistence.toml). |

Other consumers' environment files, runtime credentials and keys stay outside this repository.
