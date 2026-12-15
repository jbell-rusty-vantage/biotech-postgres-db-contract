"""Offline Biotech Postgres diagnostics and guarded legacy mission-db delegation."""

from __future__ import annotations

import argparse
import inspect
import json
import os
import sys
import tomllib
from collections.abc import Callable, MutableMapping, Sequence
from importlib import metadata
from pathlib import Path

LEGACY_COMMANDS = (
    "inspect",
    "plan",
    "apply",
    "verify",
    "seed-plan",
    "seed-apply",
    "runtime-plan",
    "runtime-apply",
    "snapshot",
    "compare",
    "qualify",
    "release-build",
    "lock",
)

RELATIVE_DEPLOYMENT = (
    Path("..") / ".." / "platform" / "agentic-mission-control" / "deployments" / "biotech"
)
REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
ENV_PREFIX = "BIOTECH_DB_"


def load_env_file(
    path: Path | None = None, environ: MutableMapping[str, str] | None = None
) -> list[str]:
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
            line = line[len("export ") :].lstrip()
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
    candidates.append(REPOSITORY_ROOT / RELATIVE_DEPLOYMENT)
    candidates.append(Path.cwd() / RELATIVE_DEPLOYMENT)
    for candidate in candidates:
        if candidate.is_dir():
            return candidate.resolve()
    return None


def component_cli() -> tuple[Callable[..., int] | None, str | None]:
    """Inspect the importable interface. Both generations call themselves 1.0.0."""
    try:
        from mission_control_db_contract.cli import main as entry
    except ModuleNotFoundError as exc:
        if exc.name == "mission_control_db_contract":
            return None, "COMPONENT_NOT_FOUND"
        return None, "COMPONENT_IMPORT_FAILED"
    except (ImportError, OSError, SyntaxError):
        return None, "COMPONENT_IMPORT_FAILED"

    try:
        signature = inspect.signature(entry)
        signature.bind(None, prog="biotech-db", default_deployment_dir=None)
    except (TypeError, ValueError):
        return None, "DEPLOYMENT_CLI_UNSUPPORTED"
    # A generic **kwargs catch-all is no evidence of target handling.
    if any(
        name not in signature.parameters
        or signature.parameters[name].kind == inspect.Parameter.VAR_KEYWORD
        for name in ("prog", "default_deployment_dir")
    ):
        return None, "DEPLOYMENT_CLI_UNSUPPORTED"
    return entry, None


def target_check(path: Path) -> str:
    """Check only the public fields the wrapper expects. Never echo file contents."""
    try:
        with path.open("rb") as stream:
            document = tomllib.load(stream)
    except FileNotFoundError:
        return "missing"
    except (OSError, ValueError):
        return "unreadable_or_invalid"
    target = document.get("target")
    if not isinstance(target, dict):
        return "missing_target_table"
    if target.get("app") != "biotech" or target.get("application_id") != "biotech":
        return "wrong_application"
    if target.get("database_url_env") != "BIOTECH_DB_ADMIN_DSN":
        return "wrong_database_url_env"
    return "fields_match"


def offline_status(reason: str | None) -> int:
    # Inspect only the fixed sibling. No credential file or operator-supplied path.
    directory = REPOSITORY_ROOT / RELATIVE_DEPLOYMENT
    try:
        version = metadata.version("mission-control-db-contract")
    except metadata.PackageNotFoundError:
        version = None
    print(
        json.dumps(
            {
                "status": "offline",
                "plane": "biotech-db",
                "component_distribution_version": version,
                "legacy_interface": "blocked" if reason else "signature_matches",
                "reason": reason,
                "workspace_target": target_check(directory / "target.toml"),
                "workspace_release_lock_present": (directory / "release.lock.json").is_file(),
                "database_release": "unobserved",
                "mutations": [],
            }
        )
    )
    return 0


def local_help(args: list[str]) -> None:
    parser = argparse.ArgumentParser(
        prog="biotech-db",
        description="Offline diagnostics. Legacy deployments unavailable with this component.",
    )
    commands = parser.add_subparsers()
    commands.add_parser("status", help="report interface and workspace files without connecting")
    for verb in LEGACY_COMMANDS:
        commands.add_parser(verb, help="blocked", description=parser.description)
    parser.parse_args(args)


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    entry, reason = component_cli()
    if args[:1] == ["status"]:
        if args == ["status"]:
            return offline_status(reason)
        if args[1:] in (["--help"], ["-h"]):
            local_help(args)
        reason = "STATUS_TAKES_NO_ARGUMENTS"
    elif entry is None and ("--help" in args or "-h" in args):
        local_help(args)
    if reason:
        print(json.dumps({"status": "blocked", "mutations": [], "reason": reason}))
        return 2

    if argv is None:
        load_env_file()
    return entry(argv, prog="biotech-db", default_deployment_dir=default_deployment_dir())


if __name__ == "__main__":
    raise SystemExit(main())
