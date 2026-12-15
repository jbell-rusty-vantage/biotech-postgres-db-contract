"""Exercise the wrapper with synthetic manifests and in-process component doubles."""

from __future__ import annotations

import builtins
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from biotech_postgres_db_contract import cli

ROOT = Path(__file__).resolve().parents[1]


def test_no_sql_or_generic_mechanics_remain():
    assert not list(ROOT.joinpath("src").rglob("*.sql"))
    modules = sorted(
        p.name for p in ROOT.joinpath("src", "biotech_postgres_db_contract").glob("*.py")
    )
    assert modules == ["__init__.py", "cli.py"]


VERBS = (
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
VALID = """[target]
app = "biotech"
application_id = "biotech"
database_url_env = "BIOTECH_DB_ADMIN_DSN"
"""


@pytest.fixture
def workspace(monkeypatch, tmp_path):
    checkout = tmp_path / "biotech" / "biotech-postgres-db-contract"
    deployment = tmp_path / "platform" / "agentic-mission-control" / "deployments" / "biotech"
    deployment.mkdir(parents=True)
    checkout.mkdir(parents=True)
    monkeypatch.setattr(cli, "REPOSITORY_ROOT", checkout)
    monkeypatch.delenv("BIOTECH_DB_DEPLOYMENT_DIR", raising=False)
    monkeypatch.chdir(tmp_path)
    return deployment


@pytest.fixture
def current(monkeypatch):
    def main(argv=None):
        pytest.fail("never invoke the component")

    monkeypatch.setitem(sys.modules, "mission_control_db_contract.cli", SimpleNamespace(main=main))
    monkeypatch.setattr(cli.metadata, "version", lambda name: "1.0.0")
    monkeypatch.setattr(cli, "load_env_file", lambda: pytest.fail("never read .env"))


@pytest.mark.parametrize("command", [*VERBS, "status"])
def test_local_help(command, current, capsys):
    with pytest.raises(SystemExit) as exit_info:
        cli.main([command, "--help"])
    assert exit_info.value.code == 0
    assert f"usage: biotech-db {command}" in capsys.readouterr().out


@pytest.mark.parametrize("command", VERBS)
def test_current_interface_blocks_before_env_or_delegation(command, current, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["biotech-db", command, "--target", "sensitive"])
    assert cli.main() == 2
    assert json.loads(capsys.readouterr().out) == {
        "status": "blocked",
        "mutations": [],
        "reason": "DEPLOYMENT_CLI_UNSUPPORTED",
    }


def test_superseded_lock_does_not_bypass_interface_check(current, capsys):
    lock = ROOT / "component.lock.json"
    assert (
        json.loads(lock.read_text(encoding="utf-8"))["status"] == "blocked_missing_common_release"
    )
    assert cli.main(["verify", "--lock", str(lock)]) == 2
    assert json.loads(capsys.readouterr().out)["reason"] == "DEPLOYMENT_CLI_UNSUPPORTED"


def test_deployment_discovery_and_override(monkeypatch, tmp_path, workspace):
    assert cli.default_deployment_dir() == workspace.resolve()
    monkeypatch.setenv("BIOTECH_DB_DEPLOYMENT_DIR", str(tmp_path))
    assert cli.default_deployment_dir() == tmp_path.resolve()


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        (None, "missing"),
        ("[target", "unreadable_or_invalid"),
        ('target = "sensitive"', "missing_target_table"),
        (VALID.replace("biotech", "other", 1), "wrong_application"),
        (VALID.replace("BIOTECH_DB_ADMIN_DSN", "sensitive"), "wrong_database_url_env"),
        (VALID, "fields_match"),
    ],
)
def test_status_reports_only_workspace_fields(
    content, expected, workspace, current, monkeypatch, capsys
):
    if content is not None:
        (workspace / "target.toml").write_text(content, encoding="utf-8")
    monkeypatch.setenv("BIOTECH_DB_DEPLOYMENT_DIR", "sensitive")
    monkeypatch.setenv("BIOTECH_DB_ADMIN_DSN", "sensitive")
    monkeypatch.setattr(sys, "argv", ["biotech-db", "status"])
    assert cli.main() == 0
    assert json.loads(capsys.readouterr().out) == {
        "status": "offline",
        "plane": "biotech-db",
        "component_distribution_version": "1.0.0",
        "legacy_interface": "blocked",
        "reason": "DEPLOYMENT_CLI_UNSUPPORTED",
        "workspace_target": expected,
        "workspace_release_lock_present": False,
        "database_release": "unobserved",
        "mutations": [],
    }


@pytest.mark.parametrize(
    ("missing", "expected"),
    [
        ("mission_control_db_contract", "COMPONENT_NOT_FOUND"),
        ("psycopg", "COMPONENT_IMPORT_FAILED"),
    ],
)
def test_import_failure_keeps_status_and_refusal(missing, expected, workspace, monkeypatch, capsys):
    original = builtins.__import__

    def fail_import(name, *args, **kwargs):
        if name == "mission_control_db_contract.cli":
            raise ModuleNotFoundError("sensitive", name=missing)
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fail_import)
    assert cli.main(["status"]) == 0
    assert json.loads(capsys.readouterr().out)["reason"] == expected
    assert cli.main(["inspect"]) == 2
    assert json.loads(capsys.readouterr().out)["reason"] == expected


def test_kwargs_alone_do_not_prove_target_support(monkeypatch):
    def catch_all(argv=None, **kwargs):
        pytest.fail("never invoke a catch-all")

    monkeypatch.setitem(
        sys.modules, "mission_control_db_contract.cli", SimpleNamespace(main=catch_all)
    )
    assert cli.component_cli() == (None, "DEPLOYMENT_CLI_UNSUPPORTED")


def test_legacy_double_only_delegates_non_status_commands(monkeypatch, workspace, capsys):
    calls = []

    def legacy(argv=None, *, prog, default_deployment_dir):
        calls.append((argv, prog, default_deployment_dir))
        return 7

    monkeypatch.setitem(
        sys.modules, "mission_control_db_contract.cli", SimpleNamespace(main=legacy)
    )
    monkeypatch.setattr(cli, "load_env_file", lambda: calls.append("env"))
    monkeypatch.setattr(sys, "argv", ["biotech-db", "status"])
    (workspace / "release.lock.json").touch()
    assert cli.main() == 0
    report = json.loads(capsys.readouterr().out)
    assert report["legacy_interface"] == "signature_matches"
    assert report["workspace_release_lock_present"] is True
    assert cli.main(["status", "--target", "sensitive"]) == 2
    assert json.loads(capsys.readouterr().out)["reason"] == "STATUS_TAKES_NO_ARGUMENTS"
    assert calls == []
    assert cli.main(["inspect"]) == 7
    monkeypatch.setattr(sys, "argv", ["biotech-db", "inspect"])
    assert cli.main() == 7
    assert calls == [
        (["inspect"], "biotech-db", workspace.resolve()),
        "env",
        (None, "biotech-db", workspace.resolve()),
    ]


def test_env_file_loads_biotech_db_names_only_and_process_env_wins(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "# comment\n\nBIOTECH_DB_ADMIN_DSN='postgresql://fake:fake@127.0.0.1:5432/postgres'\n"
        "export BIOTECH_DB_PROJECT_REF=fakeref\nBIOTECH_DB_RUNTIME_DSN=from-file\nOTHER_NAME=ignored\n"
        "MC_BIOTECH_MIGRATION_DATABASE_URL=old\n",
        encoding="utf-8",
    )
    environ = {"BIOTECH_DB_RUNTIME_DSN": "from-process"}
    names = cli.load_env_file(env_file, environ)
    assert names == ["BIOTECH_DB_ADMIN_DSN", "BIOTECH_DB_PROJECT_REF"]
    assert environ["BIOTECH_DB_ADMIN_DSN"] == "postgresql://fake:fake@127.0.0.1:5432/postgres"
    assert environ["BIOTECH_DB_RUNTIME_DSN"] == "from-process"
    assert "OTHER_NAME" not in environ and "MC_BIOTECH_MIGRATION_DATABASE_URL" not in environ


def test_missing_env_file_is_not_an_error(tmp_path):
    assert cli.load_env_file(tmp_path / "absent.env", {}) == []


def test_environment_registry_matches_example_and_guide():
    names = {
        "BIOTECH_DB_ADMIN_DSN",
        "BIOTECH_DB_PROJECT_REF",
        "BIOTECH_DB_DEPLOYMENT_DIR",
        "BIOTECH_DB_AGENT_SERVER_DSN",
    }
    registry = (ROOT / "config/env.registry.yaml").read_text(encoding="utf-8")
    assert set(re.findall(r"- name: (\w+)", registry)) == names
    example = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert set(re.findall(r"^(?:# )?(BIOTECH_DB_\w+)=$", example, re.M)) == names
    guide = (ROOT / "docs/ENVIRONMENT.md").read_text(encoding="utf-8")
    assert all(name in guide for name in names)
