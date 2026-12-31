"""10.7: settings come only from environment variables, read in one place."""

import pytest
from pydantic import ValidationError

from app.infrastructure.settings import Environment, OwnerSettings, Settings

ENV = {
    "POSTGRES_DB": "gan",
    "POSTGRES_USER": "gan_owner",
    "POSTGRES_PASSWORD": "made-up",
    "APP_DB_USER": "gan_app",
    "APP_DB_PASSWORD": "other-secret",
    "DB_HOST": "db",
    "DB_PORT": "5433",
}


def set_env(monkeypatch: pytest.MonkeyPatch, env: dict[str, str]) -> None:
    for name, value in env.items():
        monkeypatch.setenv(name, value)


def test_settings_are_read_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    set_env(monkeypatch, ENV)

    settings = OwnerSettings(_env_file=None)

    url = settings.owner_database_url()
    assert (url.host, url.port, url.database, url.username) == ("db", 5433, "gan", "gan_owner")
    assert url.password == "made-up"
    assert settings.owner_database_url("gan_test").database == "gan_test"
    app_url = settings.app_database_url()
    assert (app_url.username, app_url.password) == ("gan_app", "other-secret")


def test_the_server_runs_without_the_password_of_the_table_owner(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    set_env(monkeypatch, ENV)
    monkeypatch.delenv("POSTGRES_USER")
    monkeypatch.delenv("POSTGRES_PASSWORD")

    assert Settings(_env_file=None).app_database_url().username == "gan_app"


def test_an_environment_that_was_not_said_is_production(monkeypatch: pytest.MonkeyPatch) -> None:
    set_env(monkeypatch, ENV)
    monkeypatch.delenv("APP_ENV", raising=False)

    assert Settings(_env_file=None).app_env is Environment.PRODUCTION


@pytest.mark.parametrize("name", ["POSTGRES_USER", "APP_DB_USER", "APP_DB_PASSWORD"])
def test_a_missing_setting_stops_the_migrations(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    set_env(monkeypatch, ENV)
    monkeypatch.delenv(name)

    with pytest.raises(ValidationError) as error:
        OwnerSettings(_env_file=None)

    # the error names the setting, and does not print the others
    assert name.lower() in str(error.value).lower()
    assert "other-secret" not in str(error.value)


def test_an_empty_password_stops_the_server(monkeypatch: pytest.MonkeyPatch) -> None:
    set_env(monkeypatch, {**ENV, "APP_DB_PASSWORD": ""})

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_the_passwords_are_not_shown_when_settings_are_printed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    set_env(monkeypatch, ENV)

    settings = OwnerSettings(_env_file=None)

    for secret in ("made-up", "other-secret"):
        assert secret not in repr(settings)
        assert secret not in str(settings.owner_database_url())
        assert secret not in str(settings.app_database_url())
