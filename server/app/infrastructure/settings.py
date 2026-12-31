"""All settings, read only from environment variables. Each variable is listed in .env.example."""

from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

# on a developer machine the variables come from .env in the project root. in Docker that file
# is not mounted, and compose passes the variables instead
_ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=_ROOT_ENV, extra="ignore", frozen=True)

    postgres_db: str
    postgres_user: str
    postgres_password: SecretStr
    db_host: str = "localhost"
    db_port: int = 5432

    def owner_database_url(self, database: str | None = None) -> URL:
        """The table owner. Migrations and tests use it, the running server does not."""
        return URL.create(
            "postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.db_host,
            port=self.db_port,
            database=database or self.postgres_db,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
