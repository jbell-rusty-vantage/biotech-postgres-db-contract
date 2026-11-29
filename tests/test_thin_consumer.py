"""The Biotech consumer only delegates; generic proofs live in mission-control-db-contract."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from biotech_postgres_db_contract import cli

ROOT = Path(__file__).resolve().parents[1]


def test_no_sql_or_generic_mechanics_remain():
    assert not list(ROOT.joinpath("src").rglob("*.sql"))
    modules = sorted(p.name for p in ROOT.joinpath("src", "biotech_postgres_db_contract").glob("*.py"))
    assert modules == ["__init__.py", "cli.py"]


def test_default_deployment_is_the_authoritative_biotech_manifest():
    directory = cli.default_deployment_dir()
    assert directory is not None
    assert directory.parts[-3:] == ("agentic-mission-control", "deployments", "biotech")
    assert (directory / "target.toml").is_file()
    assert directory == (ROOT.parents[1] / "platform" / "agentic-mission-control" / "deployments" / "biotech").resolve()


@pytest.mark.parametrize(
    "command",
    ["inspect", "plan", "apply", "verify", "seed-plan", "seed-apply", "runtime-plan",
     "runtime-apply", "snapshot", "compare", "qualify", "release-build", "lock"],
)
def test_help_is_delegated(command, capsys):
    with pytest.raises(SystemExit) as exit_info:
        cli.main([command, "--help"])
    assert exit_info.value.code == 0
    assert f"usage: biotech-db {command}" in capsys.readouterr().out


def test_unapproved_biotech_target_holds_with_exit_2(capsys):
    # The lead's authoritative target still holds operator placeholders; nothing connects.
    assert cli.main(["inspect"]) == 2
    document = json.loads(capsys.readouterr().out)
    assert document["status"] == "blocked" and document["mutations"] == []


def test_superseded_lock_is_retained_but_rejected(capsys):
    lock = ROOT / "component.lock.json"
    assert json.loads(lock.read_text(encoding="utf-8"))["status"] == "blocked_missing_common_release"
    code = cli.main(["verify", "--lock", str(lock), "--release-root", str(ROOT / "nonexistent"),
                     "--reader-version", "r", "--writer-version", "w"])
    assert code == 2
    assert "blocked" in capsys.readouterr().out


def test_deployment_override_keeps_precedence(monkeypatch, tmp_path):
    monkeypatch.setenv("BIOTECH_DB_DEPLOYMENT_DIR", str(tmp_path))
    assert cli.default_deployment_dir() == tmp_path.resolve()


def test_source_deployment_discovery_is_independent_of_cwd(monkeypatch, tmp_path):
    monkeypatch.delenv("BIOTECH_DB_DEPLOYMENT_DIR", raising=False)
    monkeypatch.chdir(tmp_path)
    assert cli.default_deployment_dir() == (
        ROOT.parents[1] / "platform" / "agentic-mission-control" / "deployments" / "biotech"
    ).resolve()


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


def test_explicit_argv_never_reads_the_repository_env_file(monkeypatch):
    called = []
    monkeypatch.setattr(cli, "load_env_file", lambda *a, **k: called.append(1))
    monkeypatch.setattr(cli, "mission_db_main", lambda *a, **k: 0)
    assert cli.main(["inspect"]) == 0 and called == []
    assert cli.main() == 0 and called == [1]
