"""Copies the permissions from the code into their table. Runs after the migrations, on every run,
so the table always matches the code.

The roles of a network are written once, when it is opened. A permission that is added to a role
later needs a migration that adds it to role_permission in the networks that already exist."""

import uuid

from sqlalchemy import Connection, inspect
from sqlalchemy.dialects.postgresql import insert

from app.application.clock import Clock
from app.domain.permission import DESCRIPTIONS
from app.infrastructure.db.models import Permission


def sync_permissions(connection: Connection, clock: Clock) -> None:
    """Adds what is missing and updates a description that changed. Never deletes: roles of
    networks may still link to a code."""
    table = Permission.__table__
    # after a downgrade the table is not there
    if not inspect(connection).has_table(Permission.__tablename__):
        return
    now = clock.now()
    rows = [
        {
            "id": uuid.uuid7(),
            "code": code.value,
            "description": description,
            "created_at": now,
            "updated_at": now,
            "version": 1,
        }
        for code, description in DESCRIPTIONS.items()
    ]
    # not through a session: the table owner writes this table, and it belongs to no network
    new = insert(Permission).values(rows)
    connection.execute(
        new.on_conflict_do_update(
            index_elements=[table.c.code],
            set_={
                "description": new.excluded.description,
                "updated_at": new.excluded.updated_at,
                "version": table.c.version + 1,
            },
            where=table.c.description != new.excluded.description,
        )
    )
