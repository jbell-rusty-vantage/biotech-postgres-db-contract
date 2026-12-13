"""``biotech-db``: delegates every command to ``mission_control_db_contract.cli``.

The only Biotech-specific input is the default deployment directory
(``BellLabs/platform/agentic-mission-control/deployments/biotech``) supplying ``target.toml`` and
``release.lock.json``. Override with ``--deployment-dir``/``--target``/``--lock`` or the
``BIOTECH_DB_DEPLOYMENT_DIR`` environment variable. No SQL or generic mechanics here.

Environment: when run as the ``biotech-db`` command (``main()`` with no ``argv``), the repository-root ``.env`` is read
for ``BIOTECH_DB_*`` names only; the process environment wins and no value is ever printed. The admin DSN the installer
needs is ``BIOTECH_DB_ADMIN_DSN`` (the ``database_url_env`` of the Biotech ``target.toml``). See docs/ENVIRONMENT.md.
"""

from __future__ import annotations

import argparse
import inspect
import json
import os
import sys
from collections.abc import MutableMapping, Sequence
from pathlib import Path

from mission_control_db_contract.cli import main as mission_db_main

RELATIVE_DEPLOYMENT = Path("..") / ".." / "platform" / "agentic-mission-control" / "deployments" / "biotech"
REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
ENV_PREFIX = "BIOTECH_DB_"


def load_env_file(path: Path | None = None, environ: MutableMapping[str, str] | None = None) -> list[str]:
    """Load ``KEY=value`` lines whose KEY starts with ``BIOTECH_DB_`` into ``environ`` (default ``os.environ``).

    Existing variables win. Comments, blank lines, ``export`` prefixes and one pair of surrounding quotes are
    handled; there is no interpolation. Returns the NAMES set (never values). A missing file is not an error.
    """
    target = os.environ if environ is None else environ
    file = REPOSITORY_ROOT / ".env" if path is None else path
    try:
        text = file.read_text(encoding="utf-8-sig")
    except OSError:
        return []
    loaded: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export "):].lstrip()
        key, separator, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if not separator or not key.startswith(ENV_PREFIX) or key in target:
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        target[key] = value
        loaded.append(key)
    return loaded


def default_deployment_dir() -> Path | None:
    configured = os.environ.get("BIOTECH_DB_DEPLOYMENT_DIR")
    candidates = [Path(configured)] if configured else []
    # Editable/source checkout: <Biotech>/biotech-postgres-db-contract/src/<package>/cli.py
    candidates.append(Path(__file__).resolve().parents[2] / RELATIVE_DEPLOYMENT)
    candidates.append(Path.cwd() / RELATIVE_DEPLOYMENT)
    for candidate in candidates:
        if candidate.is_dir():
            return candidate.resolve()
    return None


def main(argv: Sequence[str] | None = None) -> int:
    # The component package retained its distribution version when the deployment
    # API was removed. Never forward legacy arguments to a default local stack.
    try:
        inspect.signature(mission_db_main).bind(argv, prog="biotech-db", default_deployment_dir=None)
    except TypeError:
        args = list(sys.argv[1:] if argv is None else argv)
        if "--help" in args or "-h" in args:
            parser = argparse.ArgumentParser(
                prog="biotech-db",
                description="Legacy deployments unavailable with this MC component.",
            )
            commands = parser.add_subparsers()
            for verb in (
                "inspect", "plan", "apply", "verify", "seed-plan", "seed-apply", "runtime-plan",
                "runtime-apply", "snapshot", "compare", "qualify", "release-build", "lock",
            ):
                commands.add_parser(verb, description=parser.description)
            parser.parse_args(args)
        print(json.dumps({"status": "blocked", "mutations": [],
                          "reason": "DEPLOYMENT_CLI_UNSUPPORTED"}))
        return 2
    if argv is None:  # the console command; explicit argv (tests, embedding) never touches .env
        load_env_file()
    return mission_db_main(argv, prog="biotech-db", default_deployment_dir=default_deployment_dir())


if __name__ == "__main__":
    raise SystemExit(main())
