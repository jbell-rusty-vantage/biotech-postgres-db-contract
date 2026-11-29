# Biotech Postgres database contract

Read [README.md](README.md) and `pyproject.toml`. This repository is the Biotech Postgres database contract (plane
`biotech-db`), published at `jbell-rusty-vantage/biotech-postgres-db-contract` (public, `main` only).

**Direction (accepted 2026-11-07; no schema designed or applied):** this repository becomes the owner of the whole
Biotech Postgres database, like `../../aiengineer/agent-engineer-db-contract` for AI Engineer: Biotech's own schema
(users/accounts, product and research-request tables, designed in the upcoming schema discussion) plus Mission Control's
and Knowledge Services' tables installed as pinned components. Mission Control's Biotech port writes only its own
tables. Biotech knowledge stays in Neo4j, owned by `../biotech-knowledge-services`; never add graph contracts here.

**Today:** the package is `biotech-db`, a thin wrapper around `mission-db`. Common Mission Control SQL, release
mechanics and runtime persistence authority live in `../../platform/agentic-mission-control/packages/mission-control-db-contract`;
the deployment target is `../../platform/agentic-mission-control/deployments/biotech`. Do not copy component SQL here; pin and
install component releases. `component.lock.json` is superseded (kept only for the rejection test). README state lines
are dated observations, not live evidence: verify target/lock/installed state without printing credential values.

Read `src/biotech_postgres_db_contract/cli.py` and the common component's instructions before implementation changes.
`biotech-db` run as a console command reads `.env` and connects; `apply`, `seed-apply`, `runtime-apply` and `lock`
change state and need an explicit task authorization plus the installer's confirmation gates. Preserve `.venv` and
ignored artifacts. Never commit secrets or PHI.

## Environment

The admin DSN is `BIOTECH_DB_ADMIN_DSN` (must equal `database_url_env` in the Biotech `target.toml`); `BIOTECH_DB_PROJECT_REF` is declared; `BIOTECH_DB_DEPLOYMENT_DIR` is a path override.
The `biotech-db` command reads a git-ignored root `.env` for `BIOTECH_DB_*` names only (process env wins; values never printed or committed).
Registry and details: `config/env.registry.yaml`, `docs/ENVIRONMENT.md`; there are no aliases for older names.

## Validation

```powershell
uv run --with pytest pytest tests -p no:cacheprovider -q
uv run --with ruff ruff check src tests
```
