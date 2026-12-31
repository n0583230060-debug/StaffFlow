"""Shared fixtures. Database tests run on a real PostgreSQL, each inside a transaction that is
rolled back at the end, so no test sees what another one wrote."""

from collections.abc import Iterator
from datetime import datetime

import pytest
from sqlalchemy import Connection, Engine
from sqlalchemy.orm import Session

from app.application.clock import ISRAEL
from app.infrastructure.db.session import make_engine, make_session_factory
from tests.db import database_name, migrate, recreate_database
from tests.support import FixedClock


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(datetime(2026, 9, 1, 8, 0, tzinfo=ISRAEL))


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    """A fresh test database with every migration, made once per test run."""
    url = recreate_database(database_name())
    migrate(url)
    engine = make_engine(url)
    yield engine
    engine.dispose()


@pytest.fixture
def connection(engine: Engine) -> Iterator[Connection]:
    with engine.connect() as conn:
        transaction = conn.begin()
        yield conn
        transaction.rollback()


@pytest.fixture
def db(connection: Connection, clock: FixedClock) -> Iterator[Session]:
    # a commit inside the test only releases a savepoint, so the rollback above still undoes it
    factory = make_session_factory(connection, clock, join_transaction_mode="create_savepoint")
    with factory() as session:
        yield session
