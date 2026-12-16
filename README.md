# Biotech Postgres database contract

**Offline diagnostics work. Legacy deployment is blocked with current Mission Control (MC).** The `biotech-postgres-db-contract` 0.2.0 distribution exposes `biotech-db`. This public repository tracks the Biotech Supabase/PostgreSQL plane `biotech-db` on main. It contains no SQL, product schema or generic installer.

## Check a checkout

From the repository root with Python 3.12 or newer, run the [offline commands](AGENTS.md#run). A standalone clone can produce the report without installing anything. [Packaging](pyproject.toml) uses an editable MC sibling in the BellLabs layout, so normal dependency resolution needs that checkout. In an already prepared environment, `biotech-db status` reports on its own interpreter.

Status exits 0 when it prints the diagnostic. It imports the component if available, inspects the callable and reads fixed workspace metadata. It never calls the MC CLI, loads a credential file, follows a deployment override or opens a database session.

| Report | Meaning and next check |
|---|---|
| `COMPONENT_NOT_FOUND` | The interpreter cannot find the component. Check which environment you selected. |
| `COMPONENT_IMPORT_FAILED` | The component entry point or a dependency could not load. Check the installed dependency set against [uv.lock](uv.lock). |
| `DEPLOYMENT_CLI_UNSUPPORTED` | The component cannot take the legacy keyword arguments. Stop. Changing credentials or the target cannot restore that API. |
| `signature_matches` | The entry point takes both keywords. This says nothing about target authorization, compatibility of releases or readiness to deploy. |
| `workspace_target` | [Target field checks](docs/ENVIRONMENT.md) only, independent of the import result. |
| `workspace_release_lock_present` | File presence only. The current MC checkout lacks this legacy file. |
| `database_release` | Always `unobserved`. A package version, target file or historical receipt cannot establish the live release. |

## Why the wrapper refuses

The old `mission-db` callable accepted `main(argv, *, prog, default_deployment_dir)`. MC commit `93a98043` replaced it with the [component CLI](../../platform/agentic-mission-control/packages/mission-control-db-contract/src/mission_control_db_contract/cli.py) at the same distribution version, 1.0.0. Its `mc-db-contract` entry point takes only `argv`. Component installation takes a version and URL variable name. Its check command opens a live connection using a supplied URL or the local stack's admin URL by default. A supplied URL could point to Biotech or another plane. Target identity requires independent evidence. Neither implements the old deployment contract. MC commit `7bd23949` also removed the Biotech deployment release lock.

Only the status command and its own help always stay local. Top-level help is local when MC is missing or incompatible. With a compatible entry point, console help can load .env and delegates to MC.

With current MC, help for the 13 [legacy verbs](src/biotech_postgres_db_contract/cli.py) is generated locally. Any attempt to use those operations, including inspect, stops with JSON status `blocked`, `mutations: []` and exit 2 before target or lock validation. [Tests](tests/test_thin_consumer.py) use doubles for both interfaces. They establish refusal and argument forwarding, without proving installer behavior, target approval or live compatibility.

## Ownership and history

The November 7, 2026 decision assigns this repository the Biotech Postgres application boundary and responsibility for pinning components. MC owns its SQL. Knowledge Services (KS) owns its operational evidence tables. No aggregate is implemented here. AI Engineer has its own contract and plane. Biotech Knowledge Services (BKS) owns Neo4j and has a [separate installer script](../biotech-knowledge-services/scripts/install-biotech.mjs). Its legacy pins do not supply the missing contract here.

The November 7 README recorded MC 1.9.0 on a disposable installation through BKS, attestations for 1.7.0 through 1.9.0 and an old deployment lock at 1.3.0. This was historical evidence on that target only. [component.lock.json](component.lock.json) is an even earlier blocked placeholder. Retain it as a fixture. The [runtime](installation/runtime-persistence.toml) and [storage](installation/storage-buckets.json) notes describe blocked or unapplied work.
