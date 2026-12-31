"""Shared fixtures. Database tests run on a real PostgreSQL, each inside a transaction that is
rolled back at the end, so no test sees what another one wrote.

They log in as the server's own database user, so row-level security works in every test."""

import uuid
from collections.abc import Callable, Iterator
from datetime import datetime

import pytest
from sqlalchemy import Connection, Engine
from sqlalchemy.orm import Session, sessionmaker

from app.application.clock import ISRAEL
from app.infrastructure.db.session import (
    flush,
    make_engine,
    make_session_factory,
    set_organization,
)
from app.infrastructure.settings import get_settings
from tests.db import database_name, migrate, recreate_database
from tests.support import ORG_A, ORG_B, FixedClock, make_organization

type OpenSession = Callable[[uuid.UUID | None], Session]


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(datetime(2026, 9, 1, 8, 0, tzinfo=ISRAEL))


@pytest.fixture(scope="session")
def owner_engine() -> Iterator[Engine]:
    """A fresh test database with every migration, made once per test run."""
    url = recreate_database(database_name())
    migrate(url)
    engine = make_engine(url)
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def engine(owner_engine: Engine) -> Iterator[Engine]:
    """The same database, as the running server sees it."""
    engine = make_engine(get_settings().app_database_url(owner_engine.url.database))
    yield engine
    engine.dispose()


@pytest.fixture
def connection(engine: Engine) -> Iterator[Connection]:
    with engine.connect() as conn:
        transaction = conn.begin()
        yield conn
        transaction.rollback()


@pytest.fixture
def session_factory(connection: Connection, clock: FixedClock) -> sessionmaker[Session]:
    """Takes the place of the server's own factory, inside the test's transaction."""
    # a commit inside the test only releases a savepoint, so the rollback above still undoes it
    return make_session_factory(connection, clock, join_transaction_mode="create_savepoint")


@pytest.fixture
def open_session(session_factory: sessionmaker[Session]) -> Iterator[OpenSession]:
    """Opens a session in a network, or in none. All of them share the test's transaction, so
    close or commit one before using the next."""
    opened: list[Session] = []

    def open_one(organization_id: uuid.UUID | None) -> Session:
        session = session_factory()
        opened.append(session)
        if organization_id is not None:
            set_organization(session, organization_id)
        return session

    yield open_one
    for session in reversed(opened):
        session.close()


@pytest.fixture
def two_organizations(open_session: OpenSession) -> None:
    for organization_id, slug in ((ORG_A, "network-a"), (ORG_B, "network-b")):
        with open_session(organization_id) as session:
            session.add(make_organization(organization_id, slug))
            flush(session)
            session.commit()


@pytest.fixture
def db(open_session: OpenSession, two_organizations: None) -> Session:
    """Works in network A. Network B exists too."""
    return open_session(ORG_A)
