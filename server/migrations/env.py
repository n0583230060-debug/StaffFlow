"""Runs the migrations as the table owner. Tests pass their own database in config.attributes."""

from alembic import context
from sqlalchemy import URL

import app.infrastructure.db.models  # noqa: F401  every table, for autogenerate
from app.infrastructure.clock import SystemClock
from app.infrastructure.db.app_role import ensure_app_role
from app.infrastructure.db.base import Base
from app.infrastructure.db.permission_table import sync_permissions
from app.infrastructure.db.session import make_engine
from app.infrastructure.settings import get_owner_settings

config = context.config


def database_url() -> URL:
    given = config.attributes.get("url")
    return given if isinstance(given, URL) else get_owner_settings().owner_database_url()


def run() -> None:
    settings = get_owner_settings()
    engine = make_engine(database_url())
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            # before the migrations, because they give this user access to the tables
            ensure_app_role(
                connection, settings.app_db_user, settings.app_db_password.get_secret_value()
            )
            context.run_migrations()
            sync_permissions(connection, SystemClock())
    engine.dispose()


if context.is_offline_mode():
    raise SystemExit("offline migrations are not used here")
run()
