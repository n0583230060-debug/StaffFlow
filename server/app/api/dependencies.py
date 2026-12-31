"""What a route asks for. A route that touches data takes DbSession and nothing else opens one."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session, sessionmaker

from app.application.current_organization import find_organization
from app.infrastructure.db.organization_directory import SqlOrganizationDirectory
from app.infrastructure.db.session import get_session_factory, set_organization


def get_session(
    request: Request, factory: Annotated[sessionmaker[Session], Depends(get_session_factory)]
) -> Iterator[Session]:
    """A session that works in the network of this address. What was not committed is dropped."""
    with factory() as session:
        host = request.url.hostname or ""
        set_organization(session, find_organization(host, SqlOrganizationDirectory(session)))
        yield session


DbSession = Annotated[Session, Depends(get_session)]
