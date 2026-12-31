"""Runs the migrations as the table owner. Tests pass their own database in config.attributes."""

from alembic import context
from sqlalchemy import URL

from app.infrastructure.db.base import Base
from app.infrastructure.db.session import make_engine
from app.infrastructure.settings import get_settings

config = context.config


def database_url() -> URL:
    given = config.attributes.get("url")
    return given if isinstance(given, URL) else get_settings().owner_database_url()


def run() -> None:
    engine = make_engine(database_url())
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    raise SystemExit("offline migrations are not used here")
run()
