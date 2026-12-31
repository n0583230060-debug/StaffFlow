"""What a route asks for. A route that touches data takes DbSession and nothing else opens one."""

from collections.abc import Iterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session, sessionmaker

from app.application.current_organization import find_organization
from app.infrastructure.clock import SystemClock
from app.infrastructure.db.organization_directory import SqlOrganizationDirectory
from app.infrastructure.db.session import make_engine, make_session_factory, set_organization
from app.infrastructure.settings import get_settings


@lru_cache
def get_session_factory() -> sessionmaker[Session]:
    """One for the whole server. Tests replace it."""
    return make_session_factory(make_engine(get_settings().app_database_url()), SystemClock())


def get_session(
    request: Request, factory: Annotated[sessionmaker[Session], Depends(get_session_factory)]
) -> Iterator[Session]:
    """A session that works in the network of this address. What was not committed is dropped."""
    with factory() as session:
        host = request.url.hostname or ""
        set_organization(session, find_organization(host, SqlOrganizationDirectory(session)))
        yield session


DbSession = Annotated[Session, Depends(get_session)]
