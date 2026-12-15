# Biotech Postgres database contract

## What it is and the plan in force

`biotech-db` is a thin wrapper. **Legacy deployment is blocked.** It expects the former `mission-db` entry point to accept `prog` and `default_deployment_dir`. Mission Control (MC) now supplies `mc-db-contract` with `main(argv)`. Both distributions say 1.0.0. With current MC, even inspect returns `DEPLOYMENT_CLI_UNSUPPORTED`, exit 2 and no mutations, before reading credentials or calling MC.

Use [private BellLabs GitHub Issues](https://github.com/jbell-rusty-vantage/belllabs-design/issues) for internal work. Search by `biotech/biotech-postgres-db-contract` or use a known issue number in `jbell-rusty-vantage/belllabs-design`. Keep private issue text out of public repositories.

Check completed issues and pushed main against [Biotech decision context](../../belllabs-design/biotech/CONTEXT.md) in BellLabs. The 7 November ownership decision assigns this repository the Biotech Postgres boundary. No product schema, SQL migrations or aggregate installer exist here.

## Run

From the checkout with Python 3.12+. Help and status work without installation.

| Task | Offline command or boundary |
|---|---|
| Up | No service or stack here. |
| Run | `python -I -B src/biotech_postgres_db_contract/cli.py --help` lists the local diagnostic and blocked verbs with current or missing MC. |
| Status | `python -I -B src/biotech_postgres_db_contract/cli.py status` reports the selected interpreter's component interface and fixed sibling files. Exit 0 means the report ran. |
| Check | With pytest and Ruff available, run `python -B -m pytest tests -p no:cacheprovider -q` and `ruff check --no-cache src tests`. A bare clone supplies neither tool. |

## Database and stack

The named plane is **biotech-db** (Biotech Supabase/PostgreSQL). No live store is selected by status. MC's [target](../../platform/agentic-mission-control/deployments/biotech/target.toml) names a production identity and `BIOTECH_DB_ADMIN_DSN`. Its sibling release lock is absent. The database release is **unobserved**. Biotech Knowledge Services (BKS) owns Neo4j.

## Find

[Feature map](features/README.md) · [wrapper](src/biotech_postgres_db_contract/cli.py) · [tests](tests/test_thin_consumer.py) · [package and editable sibling](pyproject.toml)

## Read

[Compatibility and historical evidence](README.md) · [environment](docs/ENVIRONMENT.md) · [variable registry](config/env.registry.yaml)

## Neighbours

In BellLabs read [MC's guide](../../platform/agentic-mission-control/AGENTS.md) and [component CLI](../../platform/agentic-mission-control/packages/mission-control-db-contract/src/mission_control_db_contract/cli.py) before changing delegation. [KS](../../platform/agent-knowledge-services/AGENTS.md) owns its evidence component. [BKS](../biotech-knowledge-services/AGENTS.md) owns the graph. The [AI Engineer contract](../../aiengineer/agent-engineer-db-contract/AGENTS.md) is a separate aggregate, never a fallback.

## Rules

Keep component SQL with its owner. Never translate legacy arguments into local-stack commands. Preserve exact pins, explicit task authorization and installer confirmation gates for any deployment work. Protect local environments and ignored artifacts. Never commit secrets or PHI. Publish verified work on main only.

## History

[Repository origins](docs/REPOSITORY-HISTORY.md) · [superseded placeholder](component.lock.json) · [blocked runtime note](installation/runtime-persistence.toml) · [unapplied bucket notes](installation/storage-buckets.json). None establishes deployed state.
