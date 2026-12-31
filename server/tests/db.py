"""Test databases on the real PostgreSQL. Never the development database itself."""

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import URL, Engine, text
from sqlalchemy.exc import OperationalError

from app.infrastructure.db.session import make_engine
from app.infrastructure.settings import get_owner_settings

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def database_url(name: str) -> URL:
    return get_owner_settings().owner_database_url(name)


def database_name(suffix: str = "test") -> str:
    return f"{get_owner_settings().postgres_db}_{suffix}"


def recreate_database(name: str) -> URL:
    """Drops the database if it is there and makes an empty one. Only for test databases."""
    assert name.endswith(("_test", "_test_migrations")), name
    admin = make_engine(database_url("postgres")).execution_options(isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as conn:
            conn.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
            conn.execute(text(f'CREATE DATABASE "{name}"'))
    except OperationalError:
        pytest.fail("PostgreSQL is not reachable. Start it with: docker compose up -d db")
    finally:
        admin.dispose()
    return database_url(name)


def drop_database(name: str) -> None:
    admin = make_engine(database_url("postgres")).execution_options(isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
    admin.dispose()


def alembic_config(url: URL) -> Config:
    config = Config(str(ALEMBIC_INI))
    config.attributes["url"] = url
    return config


def migrate(url: URL, target: str = "head") -> None:
    command.upgrade(alembic_config(url), target)


def downgrade(url: URL, target: str = "base") -> None:
    command.downgrade(alembic_config(url), target)


def public_tables(engine: Engine) -> set[str]:
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'"))
        return {r[0] for r in rows}
