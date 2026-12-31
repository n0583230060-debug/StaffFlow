"""Opening sessions, and the one place where every save fills the shared fields."""

import uuid

from sqlalchemy import URL, Connection, Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.orm.exc import StaleDataError
from sqlalchemy.orm.session import JoinTransactionMode

from app.application.clock import Clock
from app.domain.errors import AppError, ErrorCode, ErrorKind
from app.infrastructure.db.base import Entity

CLOCK = "clock"
ACTOR = "actor_id"


def make_engine(url: URL) -> Engine:
    return create_engine(url, pool_pre_ping=True)


def make_session_factory(
    bind: Engine | Connection,
    clock: Clock,
    join_transaction_mode: JoinTransactionMode = "conditional_savepoint",
) -> sessionmaker[Session]:
    """Tests bind to a connection inside a transaction, and pass create_savepoint."""
    return sessionmaker(bind=bind, info={CLOCK: clock}, join_transaction_mode=join_transaction_mode)


def set_actor(session: Session, actor_id: uuid.UUID | None) -> None:
    """Who is saving. Empty for changes the system makes."""
    session.info[ACTOR] = actor_id


@event.listens_for(Session, "before_flush")
def _fill_shared_fields(session: Session, *_: object) -> None:
    clock = session.info.get(CLOCK)
    if clock is None:
        raise RuntimeError("a session must be made by make_session_factory, with a Clock")
    now = clock.now()
    actor = session.info.get(ACTOR)
    for obj in session.new:
        if isinstance(obj, Entity):
            obj.created_at = obj.updated_at = now
            obj.created_by = obj.updated_by = actor
    for obj in session.dirty:
        if isinstance(obj, Entity) and session.is_modified(obj):
            obj.updated_at = now
            obj.updated_by = actor


def flush(session: Session) -> None:
    """Writes the changes. Someone else saved the row in the meantime: CONCURRENCY_CONFLICT.

    Call it before every commit: a bare commit flushes too, and its conflict would answer 500.
    On a conflict the whole unit of work is rolled back, not only the stale row.
    """
    try:
        session.flush()
    except StaleDataError:
        session.rollback()
        raise AppError(ErrorCode.CONCURRENCY_CONFLICT, ErrorKind.CONFLICT) from None
