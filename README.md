# Biotech Postgres database contract

Repository: public [`jbell-rusty-vantage/biotech-postgres-db-contract`](https://github.com/jbell-rusty-vantage/biotech-postgres-db-contract), `main` only.
Distribution `biotech-postgres-db-contract` 0.2.0, import `biotech_postgres_db_contract`, CLI `biotech-db`.

This is the contract for the Biotech Supabase/PostgreSQL database (plane `biotech-db`). Biotech knowledge itself is a
Neo4j graph owned by [`biotech-knowledge-services`](https://github.com/jbell-rusty-vantage/biotech-knowledge-services)
(BKS) and is not stored here.

## Direction (accepted 2026-11-07; nothing designed or applied yet)

Like `aiengineer/agent-engineer-db-contract` for AI Engineer, this repository becomes the owner of the **whole** Biotech
Postgres database:

- **Biotech's own schema**: users/accounts, product and research-request tables. It is to be designed in the upcoming
  Biotech schema discussion; no table, migration or type exists yet.
- **Mission Control's and Knowledge Services' tables**, installed as pinned components (their SQL stays owned by
  [`agentic-mission-control`](https://github.com/jbell-rusty-vantage/agentic-mission-control) and
  [`agent-knowledge-services`](https://github.com/jbell-rusty-vantage/agent-knowledge-services); this repository pins and
  installs releases, it does not fork them).
- Mission Control's Biotech port writes only Mission Control's own tables. Biotech knowledge stays in Neo4j (BKS).

## Today: a thin `biotech-db` -> `mission-db` wrapper

`biotech-db <command>` is exactly `mission-db <command>` from `mission-control-db-contract`
(`../../platform/agentic-mission-control/packages/mission-control-db-contract`), with the default deployment directory
`../../platform/agentic-mission-control/deployments/biotech/` (its `target.toml` and `release.lock.json`). Override with
`--deployment-dir`, `--target`/`--lock` or `BIOTECH_DB_DEPLOYMENT_DIR`. This package contains no SQL and no generic
installer mechanics. It needs the BellLabs workspace layout: `pyproject.toml` resolves `mission-control-db-contract`
from that sibling path, so a standalone clone does not install yet.

State (read-only `biotech-db inspect`, 2026-11-07): `biotech-db` itself has applied nothing. The Biotech project does
carry Mission Control's common tables (`mission_control`, `mission_control_search`; installation identity active at
component 1.9.0; attestations for 1.7.0, 1.8.0 and 1.9.0), installed and upgraded by BKS's root installer
(`scripts/install-biotech.mjs`) during the Sprint OC disposable reinstalls from 2026-10-28, not by this package. The deployment's `release.lock.json` still pins component 1.3.0, so `biotech-db plan`/`apply` do not describe
the installed state until the lock is updated. This is installer evidence on a disposable target, not qualification.

Other files:

- `component.lock.json` is **superseded**: an earlier "no common release" placeholder that the installer rejects. It is
  kept only because `tests/test_thin_consumer.py` proves that rejection; remove both together.
- `installation/runtime-persistence.toml` and `installation/storage-buckets.json` are non-authoritative notes (vendor
  Agent Server binding, blocked; the three private buckets). Inputs to the schema discussion, not applied state.

## Commands

```powershell
uv sync --locked
uv run biotech-db --help
uv run biotech-db inspect
uv run biotech-db plan   --reader-version mission-control-runtime/1 --writer-version mission-control-runtime/1 --out plan.json
uv run biotech-db apply  --reader-version mission-control-runtime/1 --writer-version mission-control-runtime/1 --confirm-target <project_ref>:<installation_uuid> --expected-plan-digest <plan_digest>
uv run biotech-db verify --reader-version mission-control-runtime/1 --writer-version mission-control-runtime/1
```

All commands (`inspect`, `plan`, `apply`, `verify`, `seed-plan`, `seed-apply`, `runtime-plan`, `runtime-apply`,
`snapshot`, `compare`, `qualify`, `release-build`, `lock`) and their gates are documented in
`mission-control-db-contract`. Run as the console command, `biotech-db` loads the git-ignored `.env` and connects to
the database named by the target: `inspect` is read-only; `apply` mutates only behind its confirmation and plan-digest
gates. Credentials are only ever environment-variable NAMES in the target manifest (`BIOTECH_DB_ADMIN_DSN`; see
[docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)).

## Validation

```powershell
uv run --with pytest pytest tests -p no:cacheprovider -q   # delegation, help, hold and .env-loading proofs (no network)
uv run --with ruff ruff check src tests
```

The integrity, two-database install, drift, rollback, protected snapshot, seed and runtime proofs live in
`mission-control-db-contract/tests` (disposable PostgreSQL 17 + pgvector clusters).
