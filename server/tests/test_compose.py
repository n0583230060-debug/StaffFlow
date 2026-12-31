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


@pytest.mark.parametrize("name", ["api", "worker"])
def test_the_server_starts_only_after_the_migrations_succeeded(name: str) -> None:
    waits_for = SERVICES[name]["depends_on"]["migrate"]["condition"]

    assert waits_for == "service_completed_successfully"
    assert SERVICES["migrate"]["command"] == ["alembic", "upgrade", "head"]
