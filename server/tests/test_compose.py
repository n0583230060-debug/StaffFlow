"""1a-04: who gets which password in docker compose, and that migrations run before the server."""

from pathlib import Path
from typing import Any

import pytest
import yaml

COMPOSE = Path(__file__).resolve().parents[2] / "docker-compose.yml"
SERVICES: dict[str, Any] = yaml.safe_load(COMPOSE.read_text(encoding="utf-8"))["services"]


@pytest.mark.parametrize("name", ["api", "worker"])
def test_the_server_does_not_get_the_password_of_the_table_owner(name: str) -> None:
    service = SERVICES[name]

    assert "env_file" not in service
    assert "POSTGRES_PASSWORD" not in str(service)
    assert "POSTGRES_USER" not in str(service)
    assert "APP_DB_PASSWORD" in service["environment"]


def test_only_the_development_compose_file_says_that_this_is_development() -> None:
    # 1a-05: nothing to add to .env. where it is not said, the server is in production
    assert SERVICES["api"]["environment"]["APP_ENV"] == "development"


def test_the_database_log_leaves_out_the_values_of_a_refused_row() -> None:
    # 10.7: identity numbers are never logged
    assert "log_error_verbosity=terse" in SERVICES["db"]["command"]


@pytest.mark.parametrize("name", ["api", "worker"])
def test_the_server_starts_only_after_the_migrations_succeeded(name: str) -> None:
    waits_for = SERVICES[name]["depends_on"]["migrate"]["condition"]

    assert waits_for == "service_completed_successfully"
    assert SERVICES["migrate"]["command"] == ["alembic", "upgrade", "head"]
