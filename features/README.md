# Biotech Postgres wrapper

[Interface mismatch and legacy delegate directory](../README.md) · [Wrapper source](../src/biotech_postgres_db_contract/cli.py) · [Refusal and configuration tests](../tests/test_thin_consumer.py)

`status` checks the fixed MC sibling and ignores overrides. Current MC lacks `prog` and `default_deployment_dir`, so legacy operations exit 2 with `DEPLOYMENT_CLI_UNSUPPORTED` before delegation. A compatible delegate would receive the first existing directory from `BIOTECH_DB_DEPLOYMENT_DIR`, then MC’s Biotech deployment relative to the source root, then relative to the working directory, or `None` if all are absent.

**Help and status.** `status` and `status --help` stay local. Top-level `--help` is local with missing or incompatible MC. With a compatible entry point, console help can load `.env` and delegates to MC.

**Live checks.** MC’s separate `check` opens a database connection. It uses a supplied URL or falls back to the local stack’s admin URL. A supplied URL could reach Biotech or another plane. Verify the target identity independently. Never use this as an offline diagnostic.
