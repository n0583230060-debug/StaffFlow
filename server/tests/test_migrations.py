"""Every migration goes up and back down on an empty database (.claude/rules/database.md)."""

from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, text

from app.infrastructure.db.session import make_engine
from app.infrastructure.settings import get_settings
from tests.db import (
    database_name,
    downgrade,
    drop_database,
    migrate,
    public_tables,
    recreate_database,
)

NAME = database_name("test_migrations")


@pytest.fixture
def empty_database() -> Iterator[Engine]:
    url = recreate_database(NAME)
    engine = make_engine(url)
    yield engine
    engine.dispose()
    drop_database(NAME)


def extensions(engine: Engine) -> set[str]:
    with engine.connect() as conn:
        return {r[0] for r in conn.execute(text("SELECT extname FROM pg_extension"))}


def head(engine: Engine) -> list[str]:
    with engine.connect() as conn:
        return [r[0] for r in conn.execute(text("SELECT version_num FROM alembic_version"))]


def test_migrations_go_up_and_down_on_an_empty_database(empty_database: Engine) -> None:
    url = empty_database.url

    migrate(url)
    assert "btree_gist" in extensions(empty_database)
    assert head(empty_database) == ["0002"]

    downgrade(url)
    assert "btree_gist" not in extensions(empty_database)
    assert public_tables(empty_database) == {"alembic_version"}
    assert head(empty_database) == []

    # and up again, so a downgrade leaves nothing behind that blocks the next upgrade
    migrate(url)
    assert head(empty_database) == ["0002"]


def test_a_database_that_already_exists_gets_the_tables_and_keeps_its_data(
    empty_database: Engine,
) -> None:
    url = empty_database.url
    migrate(url, "0001")
    with empty_database.begin() as conn:
        conn.execute(text("CREATE TABLE kept AS SELECT 1 AS n"))

    migrate(url)

    assert {"kept", "staff", "audit_log"} <= public_tables(empty_database)
    app_engine = make_engine(get_settings().app_database_url(NAME))
    with app_engine.connect() as conn:
        assert conn.scalar(text("SELECT count(*) FROM staff")) == 0
    app_engine.dispose()
