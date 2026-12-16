# Biotech Postgres wrapper

[Interface mismatch and legacy delegate directory](../README.md) · [Wrapper source](../src/biotech_postgres_db_contract/cli.py) · [Refusal and configuration tests](../tests/test_thin_consumer.py)

`status` checks the fixed MC sibling and ignores overrides. Current MC lacks `prog` and `default_deployment_dir`, so legacy operations exit 2 with `DEPLOYMENT_CLI_UNSUPPORTED` before delegation. A compatible delegate would receive the first existing directory from `BIOTECH_DB_DEPLOYMENT_DIR`, then MC’s Biotech deployment relative to the source root, then relative to the working directory, or `None` if all are absent.
