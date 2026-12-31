"""All settings, read only from environment variables. Each variable is listed in .env.example."""

from enum import StrEnum
from functools import lru_cache
from pathlib import Path
from typing import Annotated

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

# on a developer machine the variables come from .env in the project root. in Docker that file
# is not mounted, and compose passes the variables instead
_ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"

Filled = Annotated[str, Field(min_length=1)]
FilledSecret = Annotated[SecretStr, Field(min_length=1)]


class Environment(StrEnum):
    """10.7"""

    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """What the api and the worker get. The password of the table owner is not here (10.8)."""

    model_config = SettingsConfigDict(
        env_file=_ROOT_ENV,
        extra="ignore",
        frozen=True,
        # an error about one setting would otherwise print the others, passwords included
        hide_input_in_errors=True,
    )

    # docker-compose.yml, which is only for development, says so. whoever says nothing is in
    # production, so a development command never runs there by mistake
    app_env: Environment = Environment.PRODUCTION
    postgres_db: str
    app_db_user: Filled
    app_db_password: FilledSecret
    db_host: str = "localhost"
    db_port: int = 5432

    def app_database_url(self, database: str | None = None) -> URL:
        """The running server. It does not own the tables, so row-level security applies."""
        return self._url(self.app_db_user, self.app_db_password, database)

    def _url(self, user: str, password: SecretStr, database: str | None) -> URL:
        return URL.create(
            "postgresql+psycopg",
            username=user,
            password=password.get_secret_value(),
            host=self.db_host,
            port=self.db_port,
            database=database or self.postgres_db,
        )


class OwnerSettings(Settings):
    """Only for migrations and tests: adds the table owner."""

    postgres_user: str
    postgres_password: SecretStr

    def owner_database_url(self, database: str | None = None) -> URL:
        return self._url(self.postgres_user, self.postgres_password, database)


@lru_cache
def get_settings() -> Settings:
    return Settings()


@lru_cache
def get_owner_settings() -> OwnerSettings:
    return OwnerSettings()
