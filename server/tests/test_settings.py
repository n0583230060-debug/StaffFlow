"""10.7: settings come only from environment variables, read in one place."""

import pytest
from pydantic import ValidationError

from app.infrastructure.settings import Settings

ENV = {
    "POSTGRES_DB": "gan",
    "POSTGRES_USER": "gan_owner",
    "POSTGRES_PASSWORD": "made-up",
    "DB_HOST": "db",
    "DB_PORT": "5433",
}


def set_env(monkeypatch: pytest.MonkeyPatch, env: dict[str, str]) -> None:
    for name, value in env.items():
        monkeypatch.setenv(name, value)


def test_settings_are_read_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    set_env(monkeypatch, ENV)

    settings = Settings(_env_file=None)

    url = settings.owner_database_url()
    assert (url.host, url.port, url.database, url.username) == ("db", 5433, "gan", "gan_owner")
    assert url.password == "made-up"
    assert settings.owner_database_url("gan_test").database == "gan_test"


def test_a_missing_setting_stops_the_server(monkeypatch: pytest.MonkeyPatch) -> None:
    set_env(monkeypatch, ENV)
    monkeypatch.delenv("POSTGRES_USER")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_the_password_is_not_shown_when_settings_are_printed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    set_env(monkeypatch, ENV)

    settings = Settings(_env_file=None)

    assert "made-up" not in repr(settings)
    assert "made-up" not in str(settings.owner_database_url())
